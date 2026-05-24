"""
Art Alerter — searches for art exhibitions by watched artists and sends a monthly email digest.
"""
import datetime
import json
import logging
import os
import time

import anthropic

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

MODEL = "claude-sonnet-4-6"
ARTISTS_FILE = "artists.txt"
CONFIG_FILE = "config.json"
LOG_FILE = "art_alerter.log"
LOOKAHEAD_DAYS = 90  # ~3 months
REQUEST_DELAY_SECONDS = 60  # conservative; accuracy over speed
RECIPIENT_EMAIL = "joseph.bertino@gmail.com"

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Tool definition
# ---------------------------------------------------------------------------

REPORT_EXHIBITIONS_TOOL = {
    "name": "report_exhibitions",
    "description": "Report the current and upcoming art exhibitions found for this artist.",
    "input_schema": {
        "type": "object",
        "properties": {
            "exhibitions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "Exhibition title",
                        },
                        "venue": {
                            "type": "string",
                            "description": "Name of the gallery or museum",
                        },
                        "city": {
                            "type": "string",
                            "description": "City where the venue is located",
                        },
                        "state": {
                            "type": "string",
                            "description": "State where the venue is located",
                        },
                        "dates": {
                            "type": "string",
                            "description": (
                                "Dates exactly as listed, e.g. 'January – March 2027', "
                                "'Opens May 15, 2027', 'On view now'"
                            ),
                        },
                        "url": {
                            "type": "string",
                            "description": "URL for more information about the exhibition",
                        },
                    },
                    "required": ["title", "venue", "city", "state", "dates"],
                },
            }
        },
        "required": ["exhibitions"],
    },
}

# ---------------------------------------------------------------------------
# ExhibitionFinder
# ---------------------------------------------------------------------------

def _build_system_prompt(today: datetime.date, cutoff: datetime.date) -> str:
    return f"""You are an art exhibition research assistant. Today's date is {today.strftime('%B %d, %Y')}.

Your task: Search the web for current and upcoming art exhibitions featuring the given artist.

This includes ALL exhibition types:
- Solo exhibitions dedicated to the artist
- Group exhibitions and thematic shows where the artist is a featured participant
- Museum surveys or retrospectives that prominently feature the artist's work
- Art fairs or gallery presentations that include the artist's work

INCLUSION CRITERIA — include an exhibition if ANY of the following are true:
- It is currently on view (opened before today and has not yet closed)
- It opens within the next 3 months (by {cutoff.strftime('%B %d, %Y')})
- The listed dates are a range and today falls within that range
- No end date is listed but the exhibition appears to be current or upcoming based on context
- When in doubt about whether an exhibition is still running, include it

EXCLUSION CRITERIA — never include:
- Exhibitions you are confident ended before today ({today.strftime('%B %d, %Y')})
- Exhibitions outside the allowed geographic areas below

GEOGRAPHIC CONSTRAINT — only include exhibitions at venues in:
- New York State (NYC, Long Island, Hudson Valley, Upstate NY, etc.)
- Connecticut
- New Jersey
- Philadelphia, Pennsylvania

After searching, call the report_exhibitions tool with your findings.
If you find no qualifying exhibitions, call report_exhibitions with an empty list."""


class ExhibitionFinder:
    def __init__(self, config: dict):
        self.client = anthropic.Anthropic(api_key=config["anthropic_api_key"])

    def search(self, artist_name: str) -> list[dict]:
        today = datetime.date.today()
        cutoff = today + datetime.timedelta(days=LOOKAHEAD_DAYS)

        try:
            response = self.client.messages.create(
                model=MODEL,
                max_tokens=4096,
                system=[
                    {
                        "type": "text",
                        "text": _build_system_prompt(today, cutoff),
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                tools=[
                    {
                        "type": "web_search_20250305",
                        "name": "web_search",
                        "max_uses": 5,
                    },
                    REPORT_EXHIBITIONS_TOOL,
                ],
                messages=[
                    {
                        "role": "user",
                        "content": f"Search for current and upcoming art exhibitions by {artist_name}.",
                    }
                ],
            )

            if response.stop_reason != "tool_use":
                logger.warning(
                    f"{artist_name} — Claude did not call report_exhibitions "
                    f"(stop_reason={response.stop_reason}), skipping"
                )
                return []

            report_block = next(
                (
                    b for b in response.content
                    if hasattr(b, "name") and b.name == "report_exhibitions"
                ),
                None,
            )
            if report_block is None:
                logger.warning(
                    f"{artist_name} — report_exhibitions block not found in response, skipping"
                )
                return []

            exhibitions = report_block.input.get("exhibitions", [])
            for exhibition in exhibitions:
                exhibition["artist"] = artist_name

            return exhibitions

        except anthropic.APIStatusError as e:
            logger.error(f"{artist_name} → API error {e.status_code}: {e.message}")
            return []
        except anthropic.APIConnectionError as e:
            logger.error(f"{artist_name} → connection error: {e}")
            return []
        except Exception as e:
            logger.error(f"{artist_name} → unexpected error: {e}")
            return []


# ---------------------------------------------------------------------------
# Unit 3: Email Builder
# ---------------------------------------------------------------------------

def build_html_email(exhibitions: list[dict]) -> str | None:
    if not exhibitions:
        return None

    today_str = datetime.date.today().strftime("%B %d, %Y")
    month_str = datetime.date.today().strftime("%B %Y")
    count = len(exhibitions)

    # Group by artist, preserving encounter order
    by_artist: dict[str, list[dict]] = {}
    for ex in exhibitions:
        by_artist.setdefault(ex["artist"], []).append(ex)

    artist_sections = []
    for artist, shows in by_artist.items():
        show_blocks = []
        for ex in shows:
            url = ex.get("url", "").strip()
            if url:
                more_info = f'<a href="{url}" style="color: #0047bb;">{url}</a>'
            else:
                more_info = f'{ex["venue"]}'

            show_blocks.append(f"""
        <div style="margin: 15px 0; padding: 15px; background: #f9f9f9; border-left: 3px solid #0047bb;">
          <div style="font-size: 17px; font-weight: bold; margin-bottom: 6px;">{ex["title"]}</div>
          <div style="margin-bottom: 4px;"><strong>Venue:</strong> {ex["venue"]}, {ex["city"]}, {ex["state"]}</div>
          <div style="margin-bottom: 4px;"><strong>Dates:</strong> {ex["dates"]}</div>
          <div><strong>More info:</strong> {more_info}</div>
        </div>""")

        artist_sections.append(f"""
      <div style="margin-bottom: 35px;">
        <h2 style="font-size: 20px; color: #1a1a1a; border-bottom: 1px solid #ccc; padding-bottom: 6px; margin-bottom: 0;">
          {artist}
        </h2>
        {"".join(show_blocks)}
      </div>""")

    return f"""<!DOCTYPE html>
<html>
<body style="font-family: Georgia, serif; max-width: 680px; margin: 0 auto; padding: 24px; color: #333;">
  <h1 style="font-size: 24px; color: #1a1a1a; border-bottom: 3px solid #0047bb; padding-bottom: 10px; margin-bottom: 4px;">
    🎨 Art Exhibition Alert
  </h1>
  <p style="color: #888; font-size: 13px; margin-top: 4px; margin-bottom: 28px;">
    {month_str} &nbsp;·&nbsp; {count} exhibition(s) found
  </p>

  {"".join(artist_sections)}

  <p style="color: #bbb; font-size: 11px; border-top: 1px solid #eee; padding-top: 12px; margin-top: 20px;">
    Generated by Art Alerter on {today_str}
  </p>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Unit 4: EmailSender
# ---------------------------------------------------------------------------

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


class EmailSender:
    def __init__(self, config: dict):
        self.gmail_address = config["gmail_address"]
        self.app_password = config["gmail_app_password"]

    def send(self, html: str | None, exhibition_count: int) -> None:
        if html is None:
            logger.info("No exhibitions found — skipping email")
            return

        month_str = datetime.date.today().strftime("%B %Y")
        subject = f"🎨 Art Exhibition Alert — {exhibition_count} show(s) | {month_str}"

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = RECIPIENT_EMAIL
        msg["To"] = RECIPIENT_EMAIL
        msg.attach(MIMEText(html, "html"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(self.gmail_address, self.app_password)
            server.send_message(msg)

        logger.info(f"Email sent — subject: {subject}")


# ---------------------------------------------------------------------------
# Unit 5: Orchestration
# ---------------------------------------------------------------------------

def load_artists(path: str) -> list[str]:
    if not os.path.exists(path):
        logger.error(f"Artists file not found: {path}")
        return []
    with open(path, encoding="utf-8") as f:
        artists = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]
    if not artists:
        logger.error(f"No artists found in {path}")
    return artists


def load_config(path: str) -> dict:
    if not os.path.exists(path):
        logger.error(
            f"Config file not found: {path} — copy config.json.example and fill in your credentials"
        )
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main() -> None:
    logger.info("=" * 60)
    logger.info("Art Alerter — run started")
    logger.info("=" * 60)

    config = load_config(CONFIG_FILE)
    if not config:
        return

    artists = load_artists(ARTISTS_FILE)
    if not artists:
        return

    logger.info(f"Loaded {len(artists)} artist(s) from {ARTISTS_FILE}")

    finder = ExhibitionFinder(config)
    sender = EmailSender(config)
    all_exhibitions: list[dict] = []
    failed: list[str] = []

    for i, artist in enumerate(artists):
        if i > 0:
            logger.info(f"Waiting {REQUEST_DELAY_SECONDS}s before next request...")
            time.sleep(REQUEST_DELAY_SECONDS)

        exhibitions = finder.search(artist)
        if exhibitions:
            logger.info(f"{artist} → {len(exhibitions)} exhibition(s)")
            all_exhibitions.extend(exhibitions)
        else:
            logger.info(f"{artist} → 0 exhibition(s)")

    logger.info("-" * 60)
    logger.info(
        f"Run complete — {len(all_exhibitions)} total exhibition(s) across "
        f"{len(artists) - len(failed)} artist(s) searched"
    )

    html = build_html_email(all_exhibitions)

    try:
        sender.send(html, len(all_exhibitions))
    except Exception as e:
        logger.error(f"Failed to send email: {e}")

    logger.info("=" * 60)


if __name__ == "__main__":
    main()

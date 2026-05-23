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

Your task: Search the web for current and upcoming art exhibitions by the given artist.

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

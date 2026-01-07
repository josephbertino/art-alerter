"""
Art Alerter - Agent that searches for art exhibitions
and sends email digests of findings.
"""
import re
import time
import csv
import json
import logging
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, List

from templates import create_html_email_body, get_model_system_prompt

try:
    from anthropic import Anthropic
except ImportError:
    # Package not installed - will be handled gracefully in ExhibitionFinder
    Anthropic = None

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s|%(levelname)s|%(message)s',
    handlers=[logging.FileHandler('art_alerter.log'), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


# MODEL = "claude-sonnet-4-20250514"
# MODEL = "claude-haiku-4-5-20251001" 
MODEL = "claude-sonnet-4-5-20250929"


class ExhibitionFinder:
    """Finds exhibitions for artists using Anthropic Claude AI."""

    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        self.api_key = self.config.get('anthropic_api_key', '')

        if Anthropic and self.api_key:
            self.client = Anthropic(api_key=self.api_key)
        else:
            self.client = None
            if not Anthropic:
                logger.error(
                    "Anthropic SDK not available. Please install anthropic package."
                )
            elif not self.api_key:
                logger.error("Anthropic API key not found in config.json")

    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from JSON file."""
        if not os.path.exists(config_path):
            logger.error(f"Config file not found: {config_path}")
            return {}

        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return {}

    def search_exhibitions(self, artist_name: str) -> List[Dict[str, str]]:
        """
        Use Claude AI API to search for current and upcoming exhibitions for an artist.
        Returns a list of exhibition dictionaries.
        """
        if not self.client:
            logger.error("Anthropic Claude not available. Please check your API key.")
            return []

        try:
            logger.info(f"Searching for exhibitions by: {artist_name}")

            response = self.client.messages.create(
                model=MODEL,
                max_tokens=4096,
                tools=[{
                    "type": "web_search_20250305",
                    "name": "web_search",
                    "max_uses": 5,
                }],
                system=[
                    {
                        "type": "text",
                        "text": get_model_system_prompt(),
                        "cache_control": {"type": "ephemeral"} 
                    },
                ],
                messages=[
                    {
                        "role": "user",
                        "content": f"Please search the internet for current and upcoming art exhibitions (including retrospectives) by the artist {artist_name}."
                    },
                ],
            )

            # Extract text from response
            # When thinking is enabled, content may include ThinkingBlock and TextBlock
            # We need to find the TextBlock(s) to extract the text
            response_text = ""
            for block in response.content:
                if hasattr(block, 'text'):
                    response_text += block.text
            
            response_text = response_text.strip()

            # Parse JSON response
            try:
                # Try to extract JSON if there's any extra text
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    response_text = json_match.group(0)

                result = json.loads(response_text)
                exhibitions = result.get('exhibitions', [])

                # Add artist name to each exhibition
                for exh in exhibitions:
                    exh['artist'] = artist_name

                logger.info(f"Found {len(exhibitions)} exhibition(s) for {artist_name}")
                return exhibitions

            except json.JSONDecodeError as e:
                logger.error(f"Error parsing Claude response as JSON: {e}")
                logger.error(f"Response was: {response_text[:500]}")
                return []

        except Exception as e:
            logger.error(f"Error searching for exhibitions by {artist_name}: {e}")
            return []


class EmailSender:
    """Handles sending email digests via Gmail SMTP."""

    def __init__(self, config: Dict):
        self.email = config.get('email', '')
        self.gmail_app_password = config.get('gmail_app_password', '')

    def send_digest(self, exhibitions: List[Dict[str, str]]):
        """Send email digest of exhibitions."""
        if not exhibitions:
            logger.info("No exhibitions found. Skipping email.")
            return

        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = (
                f"🎨 Art Exhibition Alert - {len(exhibitions)} Exhibition(s) Found!"
            )
            msg['From'] = self.email
            msg['To'] = self.email

            # Create email body
            html_body = self._create_email_body(exhibitions)
            text_body = self._create_text_body(exhibitions)

            msg.attach(MIMEText(text_body, 'plain'))
            msg.attach(MIMEText(html_body, 'html'))

            # Send email
            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.starttls()
                server.login(
                    self.email, self.gmail_app_password
                )
                server.send_message(msg)

            logger.info(f"Email sent successfully to {self.email}")

        except Exception as e:
            logger.error(f"Error sending email: {e}")
            raise

    def _create_email_body(self, exhibitions: List[Dict[str, str]]) -> str:
        """Create HTML email body."""
        return create_html_email_body(exhibitions)

    def _create_text_body(self, exhibitions: List[Dict[str, str]]) -> str:
        """Create plain text email body."""
        text = f"🎨 Art Exhibition Alert!\n\n"
        text += f"Exciting news! I found {len(exhibitions)} exhibition(s) you might be interested in!\n\n"
        text += "=" * 60 + "\n\n"

        for exh in exhibitions:
            text += f"Artist: {exh['artist']}\n"
            text += f"Exhibition: {exh['title']}\n"
            text += f"Venue: {exh['venue']}\n"
            text += f"Location: {exh['location']}\n"
            text += f"Dates: {exh['dates']}\n"
            text += f"Link: {exh['link']}\n"
            text += "\n" + "-" * 60 + "\n\n"

        text += "Happy gallery hopping! 🎉\n\n"
        text += "This email was automatically generated by your Art Alerter agent.\n"

        return text


def read_artists_from_csv(csv_path: str) -> List[str]:
    """Read artist names from CSV file."""
    artists = []
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if row and row[0].strip():  # Skip empty rows
                    artists.append(row[0].strip())
        logger.info(f"Loaded {len(artists)} artists from {csv_path}")
        return artists
    except Exception as e:
        logger.error(f"Error reading CSV file: {e}")
        return []


def main():
    """Main function to run the art alerter."""
    logger.info("=" * 60)
    logger.info("Art Alerter - Starting search for exhibitions")
    logger.info("=" * 60)

    # Configuration
    csv_path = "artists.csv"
    config_path = "config.json"

    # Read artists
    artists = read_artists_from_csv(csv_path)
    if not artists:
        logger.error("No artists found in CSV file. Exiting.")
        return

    # Find exhibitions
    finder = ExhibitionFinder(config_path)

    all_exhibitions = []

    # for artist in artists:
    for artist in artists:
        try:
            exhibitions = finder.search_exhibitions(artist)
            all_exhibitions.extend(exhibitions)
            logger.info(f"Found {len(exhibitions)} exhibition(s) for {artist}")
        except Exception as e:
            logger.error(f"Error searching for exhibitions for {artist}: {e}")
            continue
        time.sleep(60) # wait 60 seconds between requests

    # Send email digest
    if all_exhibitions:
        logger.info(f"Total exhibitions found: {len(all_exhibitions)}")
        sender = EmailSender(finder.config)
        sender.send_digest(all_exhibitions)
    else:
        logger.info("No exhibitions found. No email will be sent.")

    logger.info("Art Alerter - Completed")


if __name__ == "__main__":
    main()

import csv
import json
import logging
import os
from typing import Dict, List

from templates import get_model_system_prompt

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


class FileUploader:
    """Finds exhibitions for artists using Anthropic Claude AI."""

    model = "claude-haiku-4-5-20251001"
    tools = [
        {
            "type": "web_search_20250305",
            "name": "web_search",
            "max_uses": 3,
        }
    ]
    system = [
        {
            "type": "text",
            "text": get_model_system_prompt(),
            "cache_control": {"type": "ephemeral"}
        }
    ]

    def __init__(self, config_path: str = "config.json"):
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
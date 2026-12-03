"""A small application for exercising configuration-driven source tracing."""
import json
import os
from pathlib import Path

from handlers import write_audit, write_preview


HANDLERS = {
    "preview": write_preview,
    "audit": write_audit,
}


def process(message, output_dir, config_path=None):
    if config_path is None:
        config_path = Path(__file__).with_name("profiles.json")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    profile = os.environ.get("REPORT_PROFILE", "local")
    action = config["profiles"][profile]
    return HANDLERS[action](message, output_dir)

"""Central configuration: paths, palette, labels."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = Path(
    os.environ.get("CYBERDASH_DATA_PATH", ROOT / "data" / "known_exploited_vulnerabilities.csv")
)
if not DATA_PATH.is_absolute():
    DATA_PATH = ROOT / DATA_PATH

KEV_CSV_URL = (
    "https://www.cisa.gov/sites/default/files/csv/known_exploited_vulnerabilities.csv"
)
SOURCE_PAGE = "https://www.cisa.gov/known-exploited-vulnerabilities-catalog"

# Design tokens -------------------------------------------------------------
INK = "#14213D"        # text, primary series
PAPER = "#EEF2F6"      # page background
PANEL = "#FFFFFF"
GRID = "#D9E0E8"
MUTED = "#5B6B80"
BASE = "#2A6F97"       # baseline series (steel blue)
SIGNAL = "#E4572E"     # ransomware / emphasis
AMBER = "#F2A541"
FONT_BODY = "IBM Plex Sans, system-ui, sans-serif"
FONT_DISPLAY = "Source Serif 4, Georgia, serif"

FONTS_URL = (
    "https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600"
    "&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap"
)

# Plain-language names for the weakness types (CWEs) that show up most often.
CWE_NAMES = {
    "CWE-20": "Improper input validation",
    "CWE-22": "Path traversal",
    "CWE-77": "Command injection",
    "CWE-78": "OS command injection",
    "CWE-79": "Cross-site scripting",
    "CWE-89": "SQL injection",
    "CWE-94": "Code injection",
    "CWE-119": "Memory buffer errors",
    "CWE-120": "Classic buffer overflow",
    "CWE-122": "Heap buffer overflow",
    "CWE-190": "Integer overflow",
    "CWE-200": "Information exposure",
    "CWE-264": "Permissions & access control",
    "CWE-269": "Improper privilege management",
    "CWE-284": "Improper access control",
    "CWE-287": "Improper authentication",
    "CWE-288": "Authentication bypass",
    "CWE-306": "Missing authentication",
    "CWE-352": "Cross-site request forgery",
    "CWE-362": "Race condition",
    "CWE-400": "Resource exhaustion",
    "CWE-416": "Use after free",
    "CWE-434": "Unrestricted file upload",
    "CWE-476": "Null pointer dereference",
    "CWE-502": "Unsafe deserialization",
    "CWE-787": "Out-of-bounds write",
    "CWE-798": "Hard-coded credentials",
    "CWE-843": "Type confusion",
    "CWE-863": "Incorrect authorization",
    "CWE-918": "Server-side request forgery",
    "CWE-1321": "Prototype pollution",
}

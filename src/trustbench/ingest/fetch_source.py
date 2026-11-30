import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

RAW_DIR = Path("data/raw")

ARTICLES_FILE = RAW_DIR / "eu_ai_act_articles_subset.txt"
RECITALS_FILE = RAW_DIR / "eu_ai_act_recitals_subset.txt"
PROVENANCE_FILE = RAW_DIR / "eu_ai_act_subset.provenance.json"

DOC_ID = "eu_ai_act_2024_1689"
REGULATION_ID = "Regulation (EU) 2024/1689"

ARTICLES_SOURCE_URL = "https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02024R1689-20260727"
ARTICLES_SOURCE_LABEL = "Regulation (EU) 2024/1689, consolidated 27.07.2026"

RECITALS_SOURCE_URL = "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R1689"
RECITALS_SOURCE_LABEL = "Regulation (EU) 2024/1689, original enactment, 12.7.2024"


def fetch() -> tuple[list[tuple[str, str]], dict]:
    articles_text = ARTICLES_FILE.read_text(encoding="utf-8")
    recitals_text = RECITALS_FILE.read_text(encoding="utf-8")

    combined = articles_text + recitals_text
    checksum = hashlib.sha256(combined.encode("utf-8")).hexdigest()

    provenance = {
        "doc_id": DOC_ID,
        "source_url": ARTICLES_SOURCE_URL,
        "regulation_id": REGULATION_ID,
        "consolidated_version": "27.07.2026 (articles); 12.7.2024 (recitals)",
        "fetch_timestamp": datetime.now(timezone.utc).isoformat(),
        "checksum": checksum,
    }
    PROVENANCE_FILE.write_text(json.dumps(provenance, indent=2))

    sources = [
        (articles_text, ARTICLES_SOURCE_LABEL),
        (recitals_text, RECITALS_SOURCE_LABEL),
    ]

    print(
        f"Loaded {ARTICLES_FILE} ({len(articles_text)} chars) and "
        f"{RECITALS_FILE} ({len(recitals_text)} chars), checksum {checksum[:12]}..."
    )
    return sources, provenance


if __name__ == "__main__":
    fetch()
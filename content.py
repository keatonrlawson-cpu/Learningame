import re
import json
import html
from dataclasses import dataclass
from typing import List
from pathlib import Path

CUSTOM_CONTENT_PATH = Path(__file__).parent / "custom_content.json"


@dataclass
class QAPair:
    question: str
    answer: str
    source: str


def strip_html(raw: str) -> str:
    # Remove style/script blocks entirely (content included)
    text = re.sub(r'<style[^>]*>.*?</style>', '', raw, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
    # Strip cloze markers: {{c1::answer}} or {{c1::answer::hint}} -> answer
    text = re.sub(r'\{\{c\d+::(.*?)(?:::.*?)?\}\}', r'\1', text)
    # Replace block-level tags with newlines
    text = re.sub(r'<br\s*/?>', '\n', text, flags=re.IGNORECASE)
    text = re.sub(r'</?(?:div|p)[^>]*>', '\n', text, flags=re.IGNORECASE)
    # Strip all remaining HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    # Unescape HTML entities
    text = html.unescape(text)
    # Normalize whitespace: strip each line, drop empty lines
    lines = [ln.strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    return '\n'.join(lines)


def normalize_for_comparison(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text


def load_deck_cards(deck_name: str) -> List[QAPair]:
    from aqt import mw
    card_ids = mw.col.find_cards(f'deck:"{deck_name}"')
    pairs = []
    for cid in card_ids:
        card = mw.col.get_card(cid)
        note = card.note()
        fields = note.fields
        if len(fields) < 2:
            continue
        q = strip_html(fields[0])
        a = strip_html(fields[1])
        if q and a:
            pairs.append(QAPair(question=q, answer=a, source=f"deck:{deck_name}"))
    return pairs


def load_custom_content() -> List[QAPair]:
    if not CUSTOM_CONTENT_PATH.exists():
        return []
    try:
        data = json.loads(CUSTOM_CONTENT_PATH.read_text(encoding='utf-8'))
        return [
            QAPair(question=item['q'], answer=item['a'], source='custom')
            for item in data
            if isinstance(item, dict) and 'q' in item and 'a' in item
        ]
    except (json.JSONDecodeError, KeyError):
        return []


def save_custom_content(pairs: List[QAPair]) -> None:
    data = [{'q': p.question, 'a': p.answer} for p in pairs]
    CUSTOM_CONTENT_PATH.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding='utf-8'
    )


from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

POLICY_FILE = BASE_DIR / "policies" / "commission_policy.md"


def load_policy_document():
    """
    Read the commission policy document.
    """

    if not POLICY_FILE.exists():
        raise FileNotFoundError(
            f"Policy document not found: {POLICY_FILE}"
        )

    return POLICY_FILE.read_text(encoding="utf-8")


def split_into_chunks(text, chunk_size=700, overlap=100):
    """
    Split text into smaller chunks with overlapping content.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be non-negative and smaller than chunk_size."
        )

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def load_and_split_policy():
    """
    Load the policy and return its text chunks.
    """

    policy_text = load_policy_document()

    return split_into_chunks(policy_text)

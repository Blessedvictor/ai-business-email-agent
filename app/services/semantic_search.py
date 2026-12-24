from functools import lru_cache
import json
from pathlib import Path

from fastembed import TextEmbedding
import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import EmailMessage


# ==========================================
# 1. VECTOR STORE CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
VECTOR_DB_PATH = PROJECT_ROOT / "data" / "vector_store"
VECTORS_FILE = VECTOR_DB_PATH / "vectors.npz"
METADATA_FILE = VECTOR_DB_PATH / "metadata.json"
COLLECTION_NAME = "email_messages"


def _load_store() -> tuple[dict[str, np.ndarray], dict[str, dict]]:
    """Load persisted email vectors and metadata from disk."""
    VECTOR_DB_PATH.mkdir(parents=True, exist_ok=True)
    vectors: dict[str, np.ndarray] = {}
    metadata: dict[str, dict] = {}

    if VECTORS_FILE.exists():
        with np.load(VECTORS_FILE) as data:
            for key in data.files:
                vectors[key] = data[key].astype(np.float32)

    if METADATA_FILE.exists():
        metadata = json.loads(METADATA_FILE.read_text(encoding="utf-8"))

    return vectors, metadata


def _save_store(
    vectors: dict[str, np.ndarray],
    metadata: dict[str, dict],
) -> None:
    """Persist email vectors and metadata to disk."""
    VECTOR_DB_PATH.mkdir(parents=True, exist_ok=True)
    if vectors:
        np.savez(VECTORS_FILE, **vectors)
    elif VECTORS_FILE.exists():
        VECTORS_FILE.unlink()

    METADATA_FILE.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _normalize(vec: np.ndarray) -> np.ndarray:
    norm = float(np.linalg.norm(vec))
    return vec / norm if norm > 0 else vec


# ==========================================
# 2. EMBEDDING MODEL
# ==========================================


@lru_cache(maxsize=1)
def get_embedding_model() -> TextEmbedding:
    return TextEmbedding(model_name="BAAI/bge-small-en-v1.5")


def generate_embedding(text: str) -> list[float]:
    model = get_embedding_model()
    vectors = list(model.embed([text]))
    return vectors[0].tolist()


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    model = get_embedding_model()
    vectors = list(model.embed(texts))
    return [vector.tolist() for vector in vectors]


# ==========================================
# 3. PREPARE EMAIL CONTENT & METADATA
# ==========================================


def prepare_email_document(email: EmailMessage) -> str:
    return f"""
Subject: {email.subject}
Sender: {email.sender}
Recipient: {email.recipient}
Email direction: {email.direction}
Message content: {email.body}
""".strip()


def prepare_email_metadata(email: EmailMessage) -> dict:
    return {
        "record_type": "email",
        "email_id": int(email.id),
        "sender": str(email.sender),
        "recipient": str(email.recipient),
        "subject": str(email.subject),
        "direction": str(email.direction),
        "received_at": (
            email.received_at.isoformat() if email.received_at else ""
        ),
    }


# ==========================================
# 4. INDEX EMAILS INTO VECTOR STORE
# ==========================================


def index_email_batch(emails: list[EmailMessage]) -> int:
    if not emails:
        return 0

    documents = [prepare_email_document(email) for email in emails]
    embeddings = generate_embeddings(documents)

    vectors, metadata = _load_store()
    for email, emb in zip(emails, embeddings):
        key = str(email.id)
        vectors[key] = _normalize(np.asarray(emb, dtype=np.float32))
        metadata[key] = prepare_email_metadata(email)

    _save_store(vectors, metadata)
    return len(emails)


def delete_from_vector_store(email_ids: list[int]) -> None:
    """Remove deleted email IDs from the persistent vector store."""
    vectors, metadata = _load_store()
    changed = False
    for email_id in email_ids:
        key = str(email_id)
        if key in vectors:
            del vectors[key]
            changed = True
        if key in metadata:
            del metadata[key]
            changed = True
    if changed:
        _save_store(vectors, metadata)


# ==========================================
# 5. INDEX ONE / ALL EMAILS
# ==========================================


def index_one_email(db: Session, email_id: int):
    email = db.get(EmailMessage, email_id)
    if email is None:
        return None

    index_email_batch([email])
    return {
        "email_id": email_id,
        "status": "indexed",
    }


def index_all_emails(db: Session, batch_size: int = 64):
    statement = select(EmailMessage).order_by(EmailMessage.id.asc())
    emails = db.scalars(statement).all()
    total_indexed = 0

    for start in range(0, len(emails), batch_size):
        batch = emails[start:start + batch_size]
        total_indexed += index_email_batch(batch)

    vectors, _ = _load_store()
    return {
        "status": "completed",
        "indexed": total_indexed,
        "vector_database_total": len(vectors),
    }


# ==========================================
# 6. SEMANTIC SEARCH
# ==========================================


def semantic_search_emails(
    db: Session,
    query: str,
    limit: int = 10,
):
    vectors, _ = _load_store()
    if not vectors:
        return []

    query_vec = _normalize(
        np.asarray(generate_embedding(query), dtype=np.float32)
    )

    scored: list[tuple[int, float]] = []
    for key, vec in vectors.items():
        similarity = float(np.dot(vec, query_vec))
        distance = max(0.0, 1.0 - similarity)
        scored.append((int(key), distance))

    scored.sort(key=lambda item: item[1])
    top_hits = scored[:limit]
    if not top_hits:
        return []

    email_ids = [email_id for email_id, _ in top_hits]
    statement = select(EmailMessage).where(EmailMessage.id.in_(email_ids))
    emails = db.scalars(statement).all()
    email_map = {email.id: email for email in emails}

    ranked_results = []
    for email_id, distance in top_hits:
        original_email = email_map.get(email_id)
        if original_email is None:
            continue
        ranked_results.append(
            {
                "email": original_email,
                "distance": float(distance),
            }
        )

    return ranked_results


# ==========================================
# 7. VECTOR DATABASE STATISTICS
# ==========================================


def get_search_statistics():
    vectors, _ = _load_store()
    return {
        "collection": COLLECTION_NAME,
        "indexed_emails": len(vectors),
        "storage_path": str(VECTOR_DB_PATH),
    }

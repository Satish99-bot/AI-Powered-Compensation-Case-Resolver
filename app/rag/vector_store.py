
from pathlib import Path
from functools import lru_cache

import chromadb
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parents[2]

CHROMA_PATH = BASE_DIR / "data" / "chroma_db"

COLLECTION_NAME = "commission_policy"

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embedding_model():
    """
    Load the embedding model once and reuse it.
    """

    print("Loading embedding model...")

    return SentenceTransformer(EMBEDDING_MODEL_NAME)


def get_chroma_collection():
    """
    Connect to the persistent ChromaDB database.
    """

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    return collection


def store_policy_chunks(chunks):
    """
    Convert policy chunks into embeddings
    and store them in ChromaDB.
    """

    if not chunks:
        raise ValueError("No policy chunks provided.")

    model = get_embedding_model()

    embeddings = model.encode(
        chunks,
        convert_to_numpy=True
    ).tolist()

    ids = [
        f"commission_policy_chunk_{index}"
        for index in range(len(chunks))
    ]

    metadatas = [
        {
            "source": "commission_policy.md",
            "chunk_index": index
        }
        for index in range(len(chunks))
    ]

    collection = get_chroma_collection()

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return collection.count()


def search_policy(query, n_results=3):
    """
    Find policy chunks relevant to a question.
    """

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    collection = get_chroma_collection()

    if collection.count() == 0:
        raise ValueError(
            "No policy documents found. Ingest the policy first."
        )

    model = get_embedding_model()

    query_embedding = model.encode(
        query,
        convert_to_numpy=True
    ).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    return results


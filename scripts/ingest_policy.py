
from app.rag.document_loader import load_and_split_policy
from app.rag.vector_store import store_policy_chunks


def main():
    print("\nCOMMISSION POLICY INGESTION")
    print("=" * 45)

    print("\nLoading commission policy...")

    chunks = load_and_split_policy()

    print(f"Total chunks loaded: {len(chunks)}")

    print("\nGenerating embeddings and storing in ChromaDB...")

    total_stored = store_policy_chunks(chunks)

    print(f"\nSuccessfully stored {total_stored} policy chunks.")

    print("\nPolicy ingestion completed!")
    print("=" * 45)


if __name__ == "__main__":
    main()

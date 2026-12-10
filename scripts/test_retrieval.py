
from app.rag.vector_store import search_policy


def main():
    question = "What is the minimum monthly sales requirement?"

    print("\nRAG POLICY RETRIEVAL TEST")
    print("=" * 50)

    print(f"\nQuestion: {question}")

    results = search_policy(question)

    documents = results["documents"][0]
    distances = results["distances"][0]
    metadatas = results["metadatas"][0]

    print("\nRETRIEVED POLICY INFORMATION")
    print("-" * 50)

    for index, document in enumerate(documents):
        print(f"\nResult {index + 1}")
        print(f"Source: {metadatas[index]['source']}")
        print(f"Similarity distance: {distances[index]:.4f}")
        print(f"Content:\n{document}")

    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()

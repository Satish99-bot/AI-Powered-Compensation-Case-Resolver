from app.rag.document_loader import split_into_chunks


def test_split_into_chunks():
    text = "A" * 1500

    chunks = split_into_chunks(
        text,
        chunk_size=700,
        overlap=100
    )

    assert len(chunks) == 3
    assert len(chunks[0]) == 700
    assert len(chunks[1]) == 700
    assert len(chunks[2]) == 300


def test_empty_document():
    chunks = split_into_chunks("")

    assert chunks == []
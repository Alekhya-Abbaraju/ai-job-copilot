from app.services import chunk_text

def test_chunk_text_empty():
    assert chunk_text("   ") == []

def test_chunk_text_splits_and_preserves_content():
    text = "word " * 500
    chunks = chunk_text(text)
    assert len(chunks) > 1
    assert all(chunks)
    assert "word" in " ".join(chunks)

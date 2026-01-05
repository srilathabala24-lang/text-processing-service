
from src.processor import TextStreamProcessor


def test_tokenization_across_chunks():
    processor = TextStreamProcessor()
    stream_id = processor.create_stream()

    accepted, _ = processor.add_chunk(stream_id, "Hello wor")
    assert accepted
    accepted, _ = processor.add_chunk(stream_id, "ld this is a test")
    assert accepted

    stats = processor.get_stats(stream_id)
    assert stats is not None
    # Expected tokens: Hello, world, this, is, a, test
    assert stats.word_count == 6
    assert "hello" in stats.unique_words
    assert "world" in stats.unique_words

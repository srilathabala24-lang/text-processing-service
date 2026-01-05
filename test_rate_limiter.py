
from src.rate_limiter import TokenBucketRateLimiter


def test_rate_limiter_blocks_excess():
    limiter = TokenBucketRateLimiter(normal_rate_per_minute=10, high_rate_per_minute=20)
    stream_id = "test_stream"
    limiter.register_stream(stream_id)

    text = "one two three four five six seven eight nine ten eleven"
    ok_first = limiter.consume(stream_id, text, "normal")
    ok_second = limiter.consume(stream_id, text, "normal")

    assert ok_first is True
    assert ok_second is False

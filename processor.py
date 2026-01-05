
from __future__ import annotations

import re
import threading
import uuid
from dataclasses import dataclass, field
from typing import Dict, Set, Optional, Tuple, List

from .filter import ContentFilter, ContentFlag
from .rate_limiter import TokenBucketRateLimiter


WORD_REGEX = re.compile(r"\w+")


@dataclass
class StreamStats:
    word_count: int = 0
    unique_words: Set[str] = field(default_factory=set)
    total_word_length: int = 0
    flags: List[ContentFlag] = field(default_factory=list)
    partial_tail: str = ""  # carries over partial word between chunks

    @property
    def avg_word_length(self) -> float:
        if self.word_count == 0:
            return 0.0
        return self.total_word_length / float(self.word_count)


class TextStreamProcessor:
    """
    Manages multiple logical text streams and maintains statistics per stream.
    """

    def __init__(
        self,
        default_rate_limit_per_minute: int = 1000,
        high_priority_rate_limit_per_minute: int = 2000,
    ) -> None:
        self._streams: Dict[str, StreamStats] = {}
        self._locks: Dict[str, threading.Lock] = {}
        self._content_filter = ContentFilter()
        self._rate_limiter = TokenBucketRateLimiter(
            normal_rate_per_minute=default_rate_limit_per_minute,
            high_rate_per_minute=high_priority_rate_limit_per_minute,
        )
        self._global_lock = threading.Lock()

    def create_stream(self) -> str:
        stream_id = str(uuid.uuid4())
        with self._global_lock:
            self._streams[stream_id] = StreamStats()
            self._locks[stream_id] = threading.Lock()
            self._rate_limiter.register_stream(stream_id)
        return stream_id

    def delete_stream(self, stream_id: str) -> None:
        with self._global_lock:
            self._streams.pop(stream_id, None)
            self._locks.pop(stream_id, None)
            self._rate_limiter.unregister_stream(stream_id)

    def add_chunk(self, stream_id: str, text: str, priority: str = "normal") -> Tuple[bool, str]:
        if stream_id not in self._streams:
            return False, f"Stream {stream_id} not found"

        if not self._rate_limiter.consume(stream_id, text, priority):
            return False, "Rate limit exceeded for this stream"

        lock = self._locks[stream_id]
        with lock:
            stats = self._streams[stream_id]
            full_text = stats.partial_tail + text

            tokens, tail = self._tokenize_with_tail(full_text)
            stats.partial_tail = tail

            for token in tokens:
                stats.word_count += 1
                stats.unique_words.add(token.lower())
                stats.total_word_length += len(token)

            flags = self._content_filter.scan(full_text)
            stats.flags.extend(flags)

        return True, "Chunk processed"

    def _tokenize_with_tail(self, text: str) -> Tuple[List[str], str]:
        tokens: List[str] = []
        tail = ""

        matches = list(WORD_REGEX.finditer(text))
        for i, match in enumerate(matches):
            word = match.group(0)
            start, end = match.span()

            is_last = i == len(matches) - 1
            if is_last and end == len(text) and text and text[-1].isalnum():
                tail = word
            else:
                tokens.append(word)

        return tokens, tail

    def get_stats(self, stream_id: str) -> Optional[StreamStats]:
        if stream_id not in self._streams:
            return None
        stats = self._streams[stream_id]
        return StreamStats(
            word_count=stats.word_count,
            unique_words=set(stats.unique_words),
            total_word_length=stats.total_word_length,
            flags=list(stats.flags),
            partial_tail=stats.partial_tail,
        )

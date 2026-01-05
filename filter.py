
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Pattern, Dict


@dataclass
class ContentFlag:
    rule_name: str
    message: str
    confidence: float
    span: str


class ContentFilter:
    """
    Simple rule-based content filter.
    """

    def __init__(self) -> None:
        self.wordlist_rules: Dict[str, List[str]] = {
            "profanity": ["badword1", "badword2"],
        }
        self.regex_rules: Dict[str, Pattern[str]] = {
            "suspicious_number_sequence": re.compile(r"\b\d{16}\b"),
        }

    def scan(self, text: str) -> List[ContentFlag]:
        text_lower = text.lower()
        flags: List[ContentFlag] = []

        for rule_name, words in self.wordlist_rules.items():
            for w in words:
                if w in text_lower:
                    flags.append(
                        ContentFlag(
                            rule_name=rule_name,
                            message=f"Matched word '{w}'",
                            confidence=0.8,
                            span=w,
                        )
                    )

        for rule_name, pattern in self.regex_rules.items():
            for match in pattern.finditer(text):
                span_text = match.group(0)
                flags.append(
                    ContentFlag(
                        rule_name=rule_name,
                        message=f"Pattern match for rule '{rule_name}'",
                            confidence=0.9,
                            span=span_text,
                    )
                )

        return flags

"""Remove sensitive details from ticket notes before anything is sent to an AI model.

Every match is replaced with a numbered placeholder such as [USER_1] or [IP_2],
so the same value always maps to the same placeholder inside one ticket.
"""

import re
from dataclasses import dataclass, field

# Order matters: more specific patterns run first.
PATTERNS = [
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("URL", re.compile(r"\bhttps?://[^\s)]+", re.IGNORECASE)),
    ("IP", re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")),
    ("MAC", re.compile(r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b")),
    ("PHONE", re.compile(r"(?<!\w)(?:\+?966|0)5\d(?:[\s-]?\d){7}(?!\w)")),
    # BitLocker recovery keys: 8 groups of 6 digits
    ("RECOVERY_KEY", re.compile(r"\b\d{6}(?:-\d{6}){7}\b")),
    ("PATH", re.compile(r"\b[A-Za-z]:\\(?:[^\\\s]+\\)*[^\\\s]*|\\\\[^\s]+")),
    # DOMAIN\user and user names after common labels
    ("USER", re.compile(r"\b[A-Za-z0-9_-]+\\[A-Za-z0-9._-]+\b")),
    # Asset tags / hostnames such as LT-12345, PC123456, WKS-ABQ-0042
    ("HOST", re.compile(r"\b(?:[A-Z]{2,5}-){1,2}[A-Z0-9]{3,8}\b|\b(?:PC|LT|WS|DT)\d{4,}\b")),
    ("TICKET", re.compile(r"\b(?:INC|REQ|RITM|CHG|WO)\d{5,}\b", re.IGNORECASE)),
]


LABELED_USER = re.compile(r"(?i)\buser(?:name)?\s*[:=]\s*([A-Za-z][A-Za-z0-9._-]{2,})")


@dataclass
class RedactionResult:
    text: str
    found: dict = field(default_factory=dict)  # placeholder -> original value

    @property
    def summary(self) -> dict:
        counts = {}
        for ph in self.found:
            kind = ph.strip("[]").rsplit("_", 1)[0]
            counts[kind] = counts.get(kind, 0) + 1
        return counts


def redact(text: str) -> RedactionResult:
    found: dict[str, str] = {}
    seen: dict[str, str] = {}
    counters: dict[str, int] = {}

    def make_sub(kind):
        def sub(m):
            value = m.group(0).strip()
            if not value or (value.startswith("[") and value.endswith("]")):
                return m.group(0)
            if value not in seen:
                counters[kind] = counters.get(kind, 0) + 1
                ph = f"[{kind}_{counters[kind]}]"
                seen[value] = ph
                found[ph] = value
            lead = m.group(0)[: len(m.group(0)) - len(m.group(0).lstrip())]
            return lead + seen[value]
        return sub

    for kind, pattern in PATTERNS:
        text = pattern.sub(make_sub(kind), text)

    # Names written after a label ("user: jsmith") are removed everywhere they appear.
    for name in set(LABELED_USER.findall(text)):
        if not name.startswith("["):
            text = re.sub(rf"(?<![\w\\]){re.escape(name)}(?!\w)", make_sub("USER"), text)
    return RedactionResult(text=text, found=found)

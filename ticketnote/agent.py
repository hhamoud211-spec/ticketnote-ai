"""Turn rough ticket notes into a clean knowledge-base article."""

import re
from dataclasses import dataclass

from .providers import PROVIDERS
from .redact import redact

SYSTEM_PROMPT = """You are an IT support knowledge-base writer.
You receive a technician's rough notes about a ticket they resolved. Write a short,
reusable knowledge-base article in Markdown with exactly these sections:

# <Short, searchable title>
**Category:** <one of: Windows, Microsoft 365, Network/VPN, Security/Encryption, Printer, Hardware/Drivers, Application, Account/Access, Other>
## Problem
## Symptoms
## Root cause
## Fix (step by step)
## Prevention
## Keywords

Rules:
- Use only facts in the notes. If the root cause is not stated, write "Not confirmed" and list likely causes as possibilities.
- Steps must be numbered, short and in the order a technician would do them.
- Keep placeholders such as [USER_1] or [HOST_2] exactly as they are. Never guess real names.
- Plain, clear English. No filler.
"""

SECTIONS = ["Problem", "Symptoms", "Root cause", "Fix (step by step)", "Prevention", "Keywords"]

CATEGORY_HINTS = [
    ("Security/Encryption", r"bitlocker|recovery key|tpm|encrypt"),
    ("Network/VPN", r"vpn|globalprotect|wifi|wi-fi|dns|network|proxy"),
    ("Printer", r"printer|print|spooler|toner"),
    ("Microsoft 365", r"outlook|teams|onedrive|office|excel|word|sharepoint|m365"),
    ("Hardware/Drivers", r"driver|usb|camera|audio|display|monitor|bios|dock|reader"),
    ("Account/Access", r"password|locked|account|login|sign[- ]in|mfa"),
    ("Windows", r"windows|update|blue screen|bsod|profile|slow"),
]


@dataclass
class Article:
    markdown: str
    redacted_input: str
    redaction_summary: dict
    provider: str


def _category(text: str) -> str:
    low = text.lower()
    for name, pat in CATEGORY_HINTS:
        if re.search(pat, low):
            return name
    return "Other"


def _offline_article(notes: str) -> str:
    """Rule-based fallback so the tool can be demoed without any API key."""
    lines = [l.strip(" -•*\t") for l in notes.splitlines() if l.strip()]
    buckets = {s: [] for s in SECTIONS}
    rules = [
        ("Symptoms", r"^(symptom|error|issue|user (said|reported|says)|reported|getting|cannot|can't|unable)"),
        ("Root cause", r"^(cause|root cause|because|found|turned out|reason)"),
        ("Fix (step by step)", r"^(fix|fixed|did|step|ran|run|restart|reinstall|install|cleared|updated|reset|removed|added|suspend|unlock|re-?enabled|enabled|disabled|changed|checked)"),
        ("Prevention", r"^(prevent|next time|tip|note|avoid)"),
    ]
    for line in lines:
        # skip contact/ID lines that hold nothing but placeholders
        rest = re.sub(r"\[[A-Z_]+_\d+\]|\b(user|host|ip|email|mobile|phone|ticket|called)\b|[(),:]", "", line, flags=re.I)
        if len(re.findall(r"[A-Za-z]{3,}", rest)) < 2:
            continue
        body = re.sub(r"^[A-Za-z ]{2,20}:\s*", "", line) if re.match(r"^[A-Za-z ]{2,20}:", line) else line
        for section, pat in rules:
            if re.search(pat, line, re.IGNORECASE):
                buckets[section].append(body)
                break
        else:
            buckets["Problem"].append(body)

    title = buckets["Problem"][0] if buckets["Problem"] else (lines[0] if lines else "Untitled issue")
    title = title.rstrip(".")[:80]
    out = [f"# {title}", f"**Category:** {_category(notes)}", ""]
    for s in SECTIONS[:-1]:
        out.append(f"## {s}")
        items = buckets[s] or (["Not confirmed"] if s == "Root cause" else ["Not recorded"])
        if s == "Fix (step by step)":
            out += [f"{i}. {x}" for i, x in enumerate(items, 1)]
        else:
            out += [f"- {x}" for x in items]
        out.append("")
    words = {}
    for w in re.findall(r"[A-Za-z][A-Za-z0-9-]{2,}", notes):
        if (w.lower() in {"bitlocker", "vpn", "globalprotect", "outlook", "teams", "onedrive",
                                     "printer", "driver", "bios", "windows", "spooler", "dock", "password",
                                     "dns", "nslookup", "manage-bde", "pangps", "firmware"} or w in {"TPM", "DNS", "BIOS"}):
            words.setdefault(w.lower(), w)
    words = sorted(words.values(), key=str.lower)
    out += ["## Keywords", ", ".join(words) or "—", "", "_Generated in offline demo mode (no AI model)._"]
    return "\n".join(out)


def build_article(notes: str, provider: str = "offline", model: str | None = None) -> Article:
    r = redact(notes)
    if provider == "offline":
        md = _offline_article(r.text)
    else:
        fn = PROVIDERS[provider]
        md = fn(SYSTEM_PROMPT, f"Technician notes:\n\n{r.text}", **({"model": model} if model else {}))
    return Article(markdown=md.strip() + "\n", redacted_input=r.text,
                   redaction_summary=r.summary, provider=provider)

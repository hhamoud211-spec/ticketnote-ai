# TicketNote AI

Turn rough IT ticket notes into clean, searchable knowledge-base articles, with sensitive data removed before anything reaches an AI model.

**Try it in your browser:** https://hhamoud211-spec.github.io/ticketnote-ai/

> Personal project by Hamoud AlSaad. All examples use made-up data.

## The problem

After fixing a ticket, the useful part (what was wrong and how it was fixed) usually stays in a technician's head or in a one-line closing note. The next technician who meets the same issue starts from zero. Writing proper documentation takes time, so it gets skipped.

## What it does

1. **Redacts first.** User names, emails, phone numbers, IP and MAC addresses, hostnames and asset tags, file paths, ticket numbers and BitLocker recovery keys are replaced with placeholders such as `[USER_1]` or `[HOST_1]`. Only the redacted text is sent to the model.
2. **Writes the article.** The notes become a Markdown article with a fixed structure: Problem, Symptoms, Root cause, Fix (step by step), Prevention and Keywords, plus a category.
3. **Works with any model.** Claude, ChatGPT or Gemini through their APIs, or an offline mode that needs no key (useful for demos and for testing the redaction).

```
rough notes ──► redaction ──► AI model (Claude / ChatGPT / Gemini) ──► KB article (.md)
                    │
                    └── offline mode: rule-based article, no data leaves the machine
```

## Quick start

Python 3.10+ with no extra packages.

```bash
# offline demo (no API key)
python -m ticketnote examples/bitlocker.txt examples/vpn.txt --show-redacted

# with a model
export ANTHROPIC_API_KEY=...   # or OPENAI_API_KEY / GEMINI_API_KEY
python -m ticketnote examples/vpn.txt --provider claude --out kb
```

Articles are saved in the `kb/` folder (or the folder given with `--out`).

## Example

Input (`examples/vpn.txt`):

```
GlobalProtect VPN stuck on "connecting" for a remote user
user: aahmed  host PC204518 IP 10.20.30.44
found home router DNS was blocking the portal address
fix: set adapter DNS to automatic, flushed DNS with ipconfig /flushdns
...
```

What the model receives:

```
user: [USER_1]  host [HOST_1] IP [IP_1]
```

Output: see `examples/output/`.

## Tests

```bash
python -m pytest -q
```

The tests check that every sensitive value in the examples is removed, that technical details (commands, product names) are kept, and that the article has all its sections.

## Project layout

```
ticketnote/
  redact.py      sensitive-data redaction
  agent.py       prompt, offline writer, build_article()
  providers.py   Claude, OpenAI and Gemini clients (standard library only)
  __main__.py    command line
examples/        made-up tickets and generated articles
tests/           pytest tests
```

## Roadmap

- Search across saved articles before writing a new one, to avoid duplicates
- Arabic output option
- Simple web page to paste notes and copy the article

## Note

Redaction is pattern-based and is a safety net, not a guarantee. Review the redacted text (`--show-redacted`) before using a cloud model with real tickets, and follow your organization's rules on AI tools.

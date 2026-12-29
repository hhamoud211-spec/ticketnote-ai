import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from ticketnote import build_article, redact  # noqa: E402

EX = pathlib.Path(__file__).resolve().parents[1] / "examples"


def test_sensitive_values_removed():
    notes = (EX / "bitlocker.txt").read_text()
    r = redact(notes)
    for secret in ["jsmith", "john.smith@example.com", "0551234567", "LT-48213", "INC0098123",
                   "123456-234567-345678-456789-567890-678901-789012-890123"]:
        assert secret not in r.text, secret
    # technical facts must survive
    for keep in ["BitLocker", "manage-bde", "TPM", "Suspend-BitLocker"]:
        assert keep in r.text, keep


def test_same_value_same_placeholder():
    r = redact("user: bob called. bob again. IP 10.0.0.1 and 10.0.0.1")
    assert r.text.count("[IP_1]") == 2


def test_vpn_redaction():
    r = redact((EX / "vpn.txt").read_text())
    for secret in ["aahmed", "PC204518", "10.20.30.44"]:
        assert secret not in r.text, secret


def test_offline_article_has_sections():
    art = build_article((EX / "vpn.txt").read_text(), "offline")
    for s in ["## Problem", "## Symptoms", "## Root cause", "## Fix (step by step)", "## Prevention"]:
        assert s in art.markdown
    assert "Network/VPN" in art.markdown
    assert "10.20.30.44" not in art.markdown

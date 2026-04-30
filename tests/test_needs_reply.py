from datetime import datetime

from outlook_checker.emails import Email
from outlook_checker.needs_reply import analyze_needs_reply


def _make_email(**kwargs):
    defaults = dict(
        id="1", subject="Test", sender_name="Alice", sender_email="alice@example.com",
        received_at=datetime.now(), body_preview="", body_text="",
        to_recipients=[], cc_recipients=[], conversation_id="conv1",
        importance="normal", is_direct=False, has_user_replied=False,
        needs_reply=False, reply_score=0.0, reply_reasons=[],
    )
    defaults.update(kwargs)
    return Email(**defaults)


def test_noreply_sender_excluded():
    email = _make_email(sender_email="noreply@example.com", is_direct=True)
    needs, score, reasons = analyze_needs_reply(email, "me@example.com")
    assert not needs
    assert score == 0.0


def test_newsletter_excluded():
    email = _make_email(
        is_direct=True,
        body_text="Click here to unsubscribe from this mailing list.",
    )
    needs, score, reasons = analyze_needs_reply(email, "me@example.com")
    assert not needs
    assert score == 0.0


def test_direct_with_question_needs_reply():
    email = _make_email(
        is_direct=True,
        to_recipients=["me@example.com"],
        body_text="Could you review this PR? Thanks.",
    )
    needs, score, reasons = analyze_needs_reply(email, "me@example.com")
    assert needs
    assert score >= 0.5
    assert "Direct recipient" in reasons
    assert "Contains question" in reasons


def test_cc_only_low_score():
    email = _make_email(
        is_direct=False,
        cc_recipients=["me@example.com"],
        body_text="FYI, the report is ready.",
    )
    needs, score, reasons = analyze_needs_reply(email, "me@example.com")
    assert not needs
    assert score < 0.5


def test_high_importance_direct_with_action():
    email = _make_email(
        is_direct=True,
        to_recipients=["me@example.com"],
        importance="high",
        body_text="Action required: please respond by EOD.",
    )
    needs, score, reasons = analyze_needs_reply(email, "me@example.com")
    assert needs
    assert score >= 0.7


def test_already_replied_lowers_score():
    email = _make_email(
        is_direct=True,
        to_recipients=["me@example.com"],
        has_user_replied=True,
        body_text="Can you check this?",
    )
    needs, score, _ = analyze_needs_reply(email, "me@example.com")
    assert score < 0.8

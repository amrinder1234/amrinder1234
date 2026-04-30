from datetime import datetime

from outlook_checker.drafts import generate_draft
from outlook_checker.emails import Email


def _make_email(**kwargs):
    defaults = dict(
        id="1", subject="Test Subject", sender_name="Alice Smith",
        sender_email="alice@example.com", received_at=datetime.now(),
        body_preview="", body_text="", to_recipients=[], cc_recipients=[],
        conversation_id="conv1", importance="normal", is_direct=True,
        has_user_replied=False, needs_reply=True, reply_score=0.6, reply_reasons=[],
    )
    defaults.update(kwargs)
    return Email(**defaults)


def test_question_draft_includes_questions():
    email = _make_email(body_text="Could you review the PR? When is the deadline?")
    draft = generate_draft(email)
    assert "Alice" in draft
    assert "Test Subject" in draft
    assert "review the PR?" in draft


def test_meeting_draft():
    email = _make_email(body_text="Please join the meeting tomorrow to discuss the project.")
    draft = generate_draft(email)
    assert "available" in draft.lower()
    assert "Alice" in draft


def test_action_draft():
    email = _make_email(body_text="Action required: submit the report by EOD.")
    draft = generate_draft(email)
    assert "take care of" in draft.lower() or "understood" in draft.lower()


def test_acknowledgment_draft():
    email = _make_email(
        body_text="Just wanted to let you know the deployment was successful.",
        needs_reply=False, reply_score=0.0, conversation_id="",
    )
    draft = generate_draft(email)
    assert "noted" in draft.lower() or "thank you" in draft.lower()


def test_followup_draft():
    email = _make_email(
        body_text="Any updates on this?",
        has_user_replied=False,
        reply_score=0.6,
        conversation_id="conv123",
    )
    draft = generate_draft(email)
    assert "Alice" in draft

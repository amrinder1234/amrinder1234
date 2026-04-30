import re

NOREPLY_PATTERNS = {"noreply", "no-reply", "notifications", "mailer-daemon", "donotreply"}

QUESTION_PATTERNS = re.compile(
    r"\b(could you|can you|would you|please|when will|what is|do you|are you|"
    r"have you|is there|let me know|thoughts\??|feedback\??|any update)\b",
    re.IGNORECASE,
)

ACTION_KEYWORDS = re.compile(
    r"\b(action required|please respond|rsvp|deadline|by eod|urgent|asap|"
    r"waiting for your|need your input|your thoughts|follow up|time.?sensitive)\b",
    re.IGNORECASE,
)


def _is_noreply_sender(email):
    local = email.sender_email.split("@")[0].lower()
    return any(p in local for p in NOREPLY_PATTERNS)


def _is_newsletter(email):
    text = email.body_text.lower()
    return "unsubscribe" in text or "list-unsubscribe" in text


def _score_direct_recipient(email):
    return 0.30 if email.is_direct else 0.0


def _score_contains_question(email):
    text = email.body_text
    if "?" not in text:
        return 0.0
    if QUESTION_PATTERNS.search(text):
        return 0.25
    return 0.15


def _score_unanswered(email):
    return 0.0 if email.has_user_replied else 0.25


def _score_high_importance(email):
    return 0.10 if email.importance == "high" else 0.0


def _score_action_keywords(email):
    return 0.10 if ACTION_KEYWORDS.search(email.body_text) else 0.0


def analyze_needs_reply(email, user_email):
    if _is_noreply_sender(email):
        return False, 0.0, ["Automated sender"]
    if _is_newsletter(email):
        return False, 0.0, ["Newsletter"]
    if not email.is_direct:
        cc_only_penalty = True
    else:
        cc_only_penalty = False

    scores = {}
    scores["Direct recipient"] = _score_direct_recipient(email)
    scores["Contains question"] = _score_contains_question(email)
    scores["Unanswered thread"] = _score_unanswered(email)
    scores["High importance"] = _score_high_importance(email)
    scores["Action keywords"] = _score_action_keywords(email)

    total = sum(scores.values())
    reasons = [k for k, v in scores.items() if v > 0]

    return total >= 0.5, total, reasons


def check_user_replied(client, email, user_email):
    if not email.conversation_id:
        return False
    senders = client.get_conversation_senders(email.conversation_id)
    return user_email.lower() in senders


def analyze_emails(client, emails, user_email, threshold=0.5):
    conversation_cache = {}

    for email in emails:
        preliminary_score = (
            _score_direct_recipient(email)
            + _score_contains_question(email)
            + _score_high_importance(email)
            + _score_action_keywords(email)
        )
        if preliminary_score >= 0.25 and email.conversation_id:
            if email.conversation_id not in conversation_cache:
                conversation_cache[email.conversation_id] = check_user_replied(
                    client, email, user_email
                )
            email.has_user_replied = conversation_cache[email.conversation_id]

        needs, score, reasons = analyze_needs_reply(email, user_email)
        email.needs_reply = score >= threshold
        email.reply_score = score
        email.reply_reasons = reasons

    return emails

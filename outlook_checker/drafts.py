import re


def _clean_subject(subject):
    return re.sub(r"^(re|fw|fwd)\s*:\s*", "", subject, flags=re.IGNORECASE).strip()


def _extract_questions(text):
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return [s.strip() for s in sentences if s.strip().endswith("?")][:2]


def _detect_category(email):
    text = email.body_text.lower()
    has_question = "?" in email.body_text
    if has_question:
        return "question"
    if any(kw in text for kw in ("meeting", "schedule", "calendar", "availability", "invite")):
        return "meeting"
    if any(kw in text for kw in ("deadline", "action required", "task", "deliverable", "by eod")):
        return "action"
    if email.has_user_replied is False and email.needs_reply and email.conversation_id:
        return "followup"
    return "acknowledgment"


def generate_draft(email):
    topic = _clean_subject(email.subject)
    category = _detect_category(email)
    questions = _extract_questions(email.body_text)

    if category == "meeting":
        return (
            f"Hi {email.sender_name.split()[0] if email.sender_name else 'there'},\n\n"
            f"Thank you for the invite regarding \"{topic}\". "
            f"I'm available at [time]. Please let me know if this works.\n\n"
            f"Best regards"
        )

    if category == "action":
        return (
            f"Hi {email.sender_name.split()[0] if email.sender_name else 'there'},\n\n"
            f"Understood. I'll take care of \"{topic}\" and follow up "
            f"by [deadline]. Please let me know if there's anything else needed.\n\n"
            f"Best regards"
        )

    if category == "followup":
        return (
            f"Hi {email.sender_name.split()[0] if email.sender_name else 'there'},\n\n"
            f"Apologies for the delayed response regarding \"{topic}\". "
            f"[Your response here].\n\n"
            f"Best regards"
        )

    if category == "question":
        draft = f"Hi {email.sender_name.split()[0] if email.sender_name else 'there'},\n\n"
        draft += f"Thank you for reaching out regarding \"{topic}\".\n\n"
        if questions:
            draft += "Regarding your question"
            draft += "s" if len(questions) > 1 else ""
            draft += ":\n"
            for q in questions:
                draft += f"  > {q}\n"
            draft += "\n[Your answer here].\n\n"
        else:
            draft += "[Your response here].\n\n"
        draft += "Best regards"
        return draft

    return (
        f"Hi {email.sender_name.split()[0] if email.sender_name else 'there'},\n\n"
        f"Thank you for the update regarding \"{topic}\". I've noted this.\n\n"
        f"Best regards"
    )

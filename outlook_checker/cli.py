import argparse
import sys

from outlook_checker.auth import force_auth
from outlook_checker.display import console, display_draft, display_emails, display_needs_reply, display_summary
from outlook_checker.drafts import generate_draft
from outlook_checker.emails import fetch_unread_emails
from outlook_checker.graph_client import GraphClient
from outlook_checker.needs_reply import analyze_emails


def cmd_auth(args):
    force_auth()
    console.print("[green]Authentication successful.[/green]")


def cmd_unread(args):
    client = GraphClient()
    emails = fetch_unread_emails(client, top=args.top)
    display_emails(emails, full_preview=args.full_preview)


def cmd_needs_reply(args):
    client = GraphClient()
    user_email = client.get_user_email()
    emails = fetch_unread_emails(client, top=args.top)
    emails = analyze_emails(client, emails, user_email, threshold=args.threshold)
    display_needs_reply(emails)
    flagged = sum(1 for e in emails if e.needs_reply)
    display_summary(len(emails), flagged)


def cmd_draft(args):
    client = GraphClient()
    user_email = client.get_user_email()
    emails = fetch_unread_emails(client, top=args.top)
    emails = analyze_emails(client, emails, user_email)

    if args.message_id:
        targets = [e for e in emails if e.id == args.message_id]
        if not targets:
            console.print(f"[red]No email found with ID: {args.message_id}[/red]")
            sys.exit(1)
    elif args.all_flagged:
        targets = [e for e in emails if e.needs_reply]
        if not targets:
            console.print("[green]No emails flagged as needing a reply.[/green]")
            return
    else:
        console.print("[red]Specify --message-id or --all-flagged[/red]")
        sys.exit(1)

    for email in targets:
        draft_text = generate_draft(email)
        display_draft(email, draft_text)
        if args.save_drafts:
            draft_id = client.create_draft_reply(email.id, draft_text)
            if draft_id:
                console.print(f"[green]Draft saved to Outlook Drafts folder.[/green]")
            else:
                console.print(f"[red]Failed to save draft.[/red]")


def main():
    parser = argparse.ArgumentParser(
        prog="outlook_checker",
        description="Check Outlook emails, find those needing replies, and generate drafts.",
    )
    subparsers = parser.add_subparsers(dest="command")

    auth_parser = subparsers.add_parser("auth", help="Force re-authentication")
    auth_parser.set_defaults(func=cmd_auth)

    unread_parser = subparsers.add_parser("unread", help="List unread emails")
    unread_parser.add_argument("--top", type=int, default=25, help="Number of emails to fetch")
    unread_parser.add_argument("--full-preview", action="store_true", help="Show full email body preview")
    unread_parser.set_defaults(func=cmd_unread)

    reply_parser = subparsers.add_parser("needs-reply", help="Flag emails needing a reply")
    reply_parser.add_argument("--top", type=int, default=25, help="Number of emails to fetch")
    reply_parser.add_argument("--threshold", type=float, default=0.5, help="Reply score threshold (0.0-1.0)")
    reply_parser.set_defaults(func=cmd_needs_reply)

    draft_parser = subparsers.add_parser("draft", help="Generate draft replies")
    draft_parser.add_argument("--top", type=int, default=25, help="Number of emails to fetch")
    draft_parser.add_argument("--message-id", help="Draft reply for a specific email ID")
    draft_parser.add_argument("--all-flagged", action="store_true", help="Draft replies for all flagged emails")
    draft_parser.add_argument("--save-drafts", action="store_true", help="Save drafts to Outlook Drafts folder")
    draft_parser.set_defaults(func=cmd_draft)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)
    args.func(args)

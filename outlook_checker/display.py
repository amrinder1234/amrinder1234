from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def display_emails(emails, full_preview=False):
    if not emails:
        console.print("[yellow]No unread emails found.[/yellow]")
        return

    table = Table(title=f"Unread Emails ({len(emails)})", show_lines=True)
    table.add_column("#", style="dim", width=4)
    table.add_column("From", style="cyan", max_width=25)
    table.add_column("Subject", style="bold", max_width=40)
    table.add_column("Date", style="green", width=18)
    table.add_column("Preview", max_width=60)

    for i, email in enumerate(emails, 1):
        preview = email.body_text[:500] if full_preview else email.body_preview[:150]
        preview = preview.replace("\n", " ").strip()
        date_str = email.received_at.strftime("%Y-%m-%d %H:%M")
        sender = email.sender_name or email.sender_email
        table.add_row(str(i), sender, email.subject, date_str, preview)

    console.print(table)


def display_needs_reply(emails):
    flagged = [e for e in emails if e.needs_reply]
    if not flagged:
        console.print("[green]No emails need a reply right now.[/green]")
        return

    console.print(f"\n[bold red]{len(flagged)} email(s) likely need a reply:[/bold red]\n")

    for i, email in enumerate(flagged, 1):
        score_pct = int(email.reply_score * 100)
        if score_pct >= 80:
            color = "red"
        elif score_pct >= 60:
            color = "yellow"
        else:
            color = "green"

        reasons_str = ", ".join(email.reply_reasons)
        sender = email.sender_name or email.sender_email
        date_str = email.received_at.strftime("%Y-%m-%d %H:%M")

        content = (
            f"[bold]From:[/bold] {sender}\n"
            f"[bold]Subject:[/bold] {email.subject}\n"
            f"[bold]Date:[/bold] {date_str}\n"
            f"[bold]Score:[/bold] [{color}]{score_pct}%[/{color}]\n"
            f"[bold]Reasons:[/bold] {reasons_str}\n"
            f"[bold]Preview:[/bold] {email.body_preview[:200]}"
        )
        console.print(Panel(content, title=f"#{i}", border_style=color))


def display_draft(email, draft_text):
    sender = email.sender_name or email.sender_email
    console.print(Panel(
        f"[bold]Replying to:[/bold] {sender} — {email.subject}\n\n{draft_text}",
        title="Draft Reply",
        border_style="blue",
    ))


def display_summary(total, flagged_count):
    console.print(
        f"\n[bold]Summary:[/bold] Found {total} unread email(s). "
        f"{flagged_count} likely need a reply."
    )

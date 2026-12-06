import csv
import datetime
import os
from pathlib import Path

from crewai.tools import tool

# Project ka root folder (sahulat_faq/), chahe code kahin se chalaya jaye
ROOT = Path(__file__).resolve().parents[3]
FAQ_PATH = ROOT / "data" / "sahulat_policies_faq.md"
TICKETS_PATH = ROOT / "tickets.csv"

TOOL_LOG = []  # Streamlit UI mein tool calls dikhane ke liye


@tool("search_faq")
def search_faq(query: str) -> str:
    """Search the Sahulat policies FAQ. Pass short English keywords
    (for example 'refund policy' or 'cancel booking'). Returns the most relevant sections."""
    TOOL_LOG.append({"tool": "search_faq", "input": query})
    try:
        text = FAQ_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return "ERROR: FAQ file not found."
    sections = text.split("\n#")
    words = query.lower().split()
    scored = sorted(sections, key=lambda s: sum(w in s.lower() for w in words), reverse=True)
    return "\n---\n".join(scored[:2])


@tool("create_ticket")
def create_ticket(customer_name: str, issue: str) -> str:
    """Create a support ticket when the FAQ cannot solve the problem or the issue is serious.
    Needs the customer's name (use 'Unknown' if not given) and a short description of the issue."""
    TOOL_LOG.append({"tool": "create_ticket", "input": f"{customer_name}: {issue}"})
    now = datetime.datetime.now()
    ticket_id = f"T{now:%m%d%H%M%S}"
    new_file = not os.path.exists(TICKETS_PATH)
    with open(TICKETS_PATH, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["ticket_id", "time", "customer", "issue", "status"])
        w.writerow([ticket_id, now, customer_name, issue, "open"])
    return f"Ticket {ticket_id} created."
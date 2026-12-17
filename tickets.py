import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from security import screen_request

DB_PATH = Path(__file__).parent / "runtime" / "tickets.db"


def initialize_database():
    DB_PATH.parent.mkdir(exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id TEXT PRIMARY KEY,
                description TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def create_ticket(description):
    action, response = screen_request(description)

    if action != "allow":
        raise ValueError(response)

    initialize_database()

    ticket_id = "DEMO-" + uuid.uuid4().hex[:8].upper()
    created_at = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO tickets
            VALUES (?, ?, ?, ?)
        """, (ticket_id, description, "Open", created_at))

    return ticket_id


def track_request(ticket_id):
    initialize_database()

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        ticket = conn.execute("""
            SELECT * FROM tickets WHERE ticket_id = ?
        """, (ticket_id.upper(),)).fetchone()

    return dict(ticket) if ticket else None


if __name__ == "__main__":
    print("IT Service Desk - Demo")
    print("1. Create ticket")
    print("2. Track request")

    choice = input("Select an option: ")

    if choice == "1":
        description = input("Describe the issue: ")

        try:
            ticket_id = create_ticket(description)
            print(f"Ticket created: {ticket_id}")
        except ValueError as error:
            print(error)

    elif choice == "2":
        ticket_id = input("Enter ticket ID: ")
        ticket = track_request(ticket_id)

        if ticket:
            for key, value in ticket.items():
                print(f"{key}: {value}")
        else:
            print("Ticket not found.")

    else:
        print("Invalid option.")
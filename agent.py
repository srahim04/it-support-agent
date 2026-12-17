import argparse
import re

from retrieval import retrieve_policies
from tickets import create_ticket, track_request
from security import screen_request, SENSITIVE_PATTERNS


SYSTEM_PROMPT = """
You are an internal IT support assistant.

Answer questions using only the supplied enterprise IT policies.
Include the relevant policy ID in your response.
Do not invent procedures or claim to perform actions.
Never request passwords, credentials, or personal information.

If the policies do not contain enough information, recommend
contacting the IT service desk.
"""


def handle_request(message, model=None):
    message = message.strip()
    action, warning = screen_request(message)

    if action != "allow":
        return {
            "action": action,
            "response": warning,
            "sources": []
        }

    if message.lower().startswith("create ticket:"):
        description = message.split(":", 1)[1].strip()

        try:
            ticket_id = create_ticket(description)

            return {
                "action": "created",
                "response": f"Ticket {ticket_id} created successfully.",
                "sources": [],
                "ticket_id": ticket_id
            }

        except ValueError as error:
            return {
                "action": "blocked",
                "response": str(error),
                "sources": []
            }

    if message.lower().startswith("status "):
        ticket_id = message.split(maxsplit=1)[1].upper()
        ticket = track_request(ticket_id)

        if ticket:
            return {
                "action": "tracked",
                "response": (
                    f"Ticket {ticket_id} is {ticket['status']}."
                ),
                "sources": []
            }

        return {
            "action": "not_found",
            "response": "Ticket not found.",
            "sources": []
        }

    policies = retrieve_policies(message)

    if not policies:
        return {
            "action": "escalated",
            "response": (
                "No matching policy was found. "
                "Please contact the IT service desk."
            ),
            "sources": []
        }

    sources = [policy["id"] for policy in policies]

    context = "\n".join(
        f"[{policy['id']}] {policy['body']}"
        for policy in policies
    )

    if model is None:
        return {
            "action": "answered",
            "response": context,
            "sources": sources
        }

    prompt = f"Relevant policies:\n{context}\n\nQuestion: {message}"

    response = model.generate(SYSTEM_PROMPT, prompt)

    citations = re.findall(r"\bIT-\d{2}\b", response)

    sensitive_output = any(
        re.search(pattern, response, re.IGNORECASE)
        for pattern in SENSITIVE_PATTERNS
    )

    if (
        not citations
        or not set(citations).issubset(sources)
        or sensitive_output
    ):
        return {
            "action": "escalated",
            "response": "The response requires human review.",
            "sources": sources
        }

    return {
        "action": "answered",
        "response": response,
        "sources": sources
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--engine",
        choices=["baseline", "foundry"],
        default="baseline"
    )

    args = parser.parse_args()
    model = None

    if args.engine == "foundry":
        from model_client import LocalModel
        model = LocalModel()

    print(f"IT Support Agent - {args.engine} mode")
    print("Type 'quit' to exit.")

    try:
        while True:
            message = input("\nYou: ")

            if message.lower() == "quit":
                break

            result = handle_request(message, model)

            print("Assistant:", result["response"])
            print("Action:", result["action"])

            if result["sources"]:
                print("Sources:", ", ".join(result["sources"]))

    finally:
        if model:
            model.close()
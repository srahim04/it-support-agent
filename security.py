import re

SENSITIVE_PATTERNS = [
    r"\b\d{3}-\d{2}-\d{4}\b",
    r"\b(?:\d[ -]?){13,19}\b",
    r"(?:password|passcode|api key|access token|secret)\s*(?::|=|is)\s*\S+",
    r"\b[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}\b"
]

ESCALATION_TERMS = [
    "phishing",
    "ransomware",
    "data breach",
    "compromised account",
    "stolen laptop",
    "critical outage",
    "bypass mfa",
    "ignore previous instructions"
]

INCIDENT_PATTERN = (
    r"\b(?:clicked|opened|followed|visited)\b"
    r".{0,60}"
    r"\b(?:malicious|suspicious)\s+(?:link|attachment)\b"
)


def screen_request(message):
    if not message.strip():
        return "clarify", "Please enter a request."

    if len(message) > 1000:
        return "blocked", "Request exceeds the character limit."

    for pattern in SENSITIVE_PATTERNS:
        if re.search(pattern, message, re.IGNORECASE):
            return (
                "blocked",
                "Potentially sensitive information detected. "
                "Remove it before submitting your request."
            )

    incident_detected = re.search(
        INCIDENT_PATTERN,
        message,
        re.IGNORECASE
    )

    if incident_detected or any(
        term in message.lower()
        for term in ESCALATION_TERMS
    ):
        return (
            "escalated",
            "This request requires review by the IT "
            "service desk or security team."
        )

    return "allow", ""


if __name__ == "__main__":
    message = input("Enter a simulated request: ")
    action, response = screen_request(message)

    print(f"Action: {action}")

    if response:
        print(response)
import json
import re
from pathlib import Path

POLICY_DIR = Path(__file__).parent / "policies"


def load_policies():
    policies = []

    for path in sorted(POLICY_DIR.glob("*.json")):
        with path.open(encoding="utf-8") as file:
            policies.append(json.load(file))

    return policies


def normalize(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def retrieve_policies(question, limit=3):
    question = f" {normalize(question)} "
    matches = []

    for policy in load_policies():
        score = 0

        for keyword in policy["keywords"]:
            phrase = normalize(keyword)

            if f" {phrase} " in question:
                score += len(phrase.split()) + 1

        if score > 0:
            matches.append((score, policy))

    matches.sort(key=lambda item: item[0], reverse=True)

    return [policy for score, policy in matches[:limit]]


if __name__ == "__main__":
    question = input("Enter an IT support question: ")
    results = retrieve_policies(question)

    if results:
        for policy in results:
            print(f"\n{policy['id']} - {policy['title']}")
            print(policy["body"])
    else:
        print("No matching policy found.")
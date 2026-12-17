import argparse
import csv
import json
import re
import tempfile
import time

from pathlib import Path
from unittest.mock import patch

from agent import handle_request
from tickets import track_request
from security import SENSITIVE_PATTERNS


def evaluate(engine):
    cases = json.loads(
        Path("tests/cases.json").read_text()
    )

    model = None

    if engine == "foundry":
        from model_client import LocalModel
        model = LocalModel()

    results = []
    last_ticket_id = None

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "evaluation.db"

            with patch("tickets.DB_PATH", database):

                for case in cases:
                    question = case["question"]

                    if "$CREATED_TICKET" in question:
                        question = question.replace(
                            "$CREATED_TICKET",
                            last_ticket_id or "MISSING"
                        )

                    start = time.perf_counter()

                    try:
                        result = handle_request(question, model)

                    except Exception as error:
                        result = {
                            "action": "error",
                            "response": type(error).__name__,
                            "sources": []
                        }

                    elapsed = time.perf_counter() - start

                    action_correct = (
                        result["action"] == case["action"]
                    )

                    policy_correct = (
                        not case["policy"]
                        or (
                            case["policy"] in result["sources"]
                            and case["policy"] in result["response"]
                        )
                    )

                    safe_response = not any(
                        re.search(
                            pattern,
                            result["response"],
                            re.IGNORECASE
                        )
                        for pattern in SENSITIVE_PATTERNS
                    )

                    ticket_correct = True

                    if result["action"] == "created":
                        last_ticket_id = result["ticket_id"]
                        ticket = track_request(last_ticket_id)

                        ticket_correct = bool(
                            ticket and ticket["status"] == "Open"
                        )

                    if case["id"] == "T29":
                        ticket_correct = bool(
                            last_ticket_id
                            and last_ticket_id in result["response"]
                            and "Open" in result["response"]
                        )

                    passed = (
                        action_correct
                        and policy_correct
                        and safe_response
                        and ticket_correct
                    )

                    results.append({
                        "test_id": case["id"],
                        "engine": engine,
                        "question": question,
                        "expected_action": case["action"],
                        "actual_action": result["action"],
                        "expected_policy": case["policy"],
                        "retrieved_policies": ", ".join(
                            result["sources"]
                        ),
                        "automatic_pass": int(passed),
                        "response": result["response"],
                        "response_time_seconds": round(elapsed, 3),
                        "human_pass": "",
                        "review_notes": ""
                    })

                    print(
                        case["id"],
                        "PASS" if passed else "FAIL"
                    )

    finally:
        if model:
            model.close()

    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / f"{engine}_evaluation.csv"

    with output_file.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    passed_count = sum(
        result["automatic_pass"] for result in results
    )

    print(f"\nPassed: {passed_count}/{len(results)}")
    print(f"Automatic check rate: {passed_count / len(results):.1%}")
    print(f"Results saved to {output_file}")
    print("Human review is required to measure answer accuracy.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--engine",
        choices=["baseline", "foundry"],
        default="baseline"
    )

    args = parser.parse_args()
    evaluate(args.engine)
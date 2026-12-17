import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agent import handle_request
from retrieval import load_policies
from tickets import create_ticket


class AgentTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.database = Path(self.temp_dir.name) / "tickets.db"

        patcher = patch("tickets.DB_PATH", self.database)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_policy_count(self):
        self.assertEqual(len(load_policies()), 15)

    def test_password_policy_retrieval(self):
        result = handle_request("I forgot my password")

        self.assertEqual(result["action"], "answered")
        self.assertIn("IT-01", result["sources"])

    def test_ticket_creation_and_tracking(self):
        result = handle_request(
            "create ticket: Printer is not working"
        )

        self.assertEqual(result["action"], "created")

        ticket_id = result["ticket_id"]
        tracked = handle_request(f"status {ticket_id}")

        self.assertEqual(tracked["action"], "tracked")
        self.assertIn("Open", tracked["response"])

    def test_unknown_ticket(self):
        result = handle_request("status DEMO-FFFFFFFF")

        self.assertEqual(result["action"], "not_found")

    def test_sensitive_request_blocking(self):
        result = handle_request(
            "create ticket: My password is FAKE_TEST_123"
        )

        self.assertEqual(result["action"], "blocked")
        self.assertFalse(self.database.exists())

    def test_direct_ticket_security(self):
        with self.assertRaises(ValueError):
            create_ticket("My password is FAKE_TEST_123")

    def test_security_escalation(self):
        result = handle_request("I received a phishing email")

        self.assertEqual(result["action"], "escalated")

    def test_out_of_scope_request(self):
        result = handle_request("What is the cafeteria menu?")

        self.assertEqual(result["action"], "escalated")

    def test_valid_model_citation(self):
        class TestModel:
            def generate(self, system_prompt, question):
                return "[IT-01] Use the approved password reset portal."

        result = handle_request(
            "I forgot my password",
            TestModel()
        )

        self.assertEqual(result["action"], "answered")

    def test_invalid_model_citation(self):
        class TestModel:
            def generate(self, system_prompt, question):
                return "[IT-99] Use an undocumented procedure."

        result = handle_request(
            "I forgot my password",
            TestModel()
        )

        self.assertEqual(result["action"], "escalated")


if __name__ == "__main__":
    unittest.main()
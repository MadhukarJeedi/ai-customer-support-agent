import tempfile
import unittest
from pathlib import Path

from backend.memory.session_manager import SessionManager


class SessionManagerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        database_path = Path(self.temp_directory.name) / "sessions.db"
        self.manager = SessionManager(str(database_path))

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_messages_persist_when_manager_is_recreated(self) -> None:
        self.manager.create_session("CUSTOMER001")
        self.assertTrue(
            self.manager.add_message(
                "CUSTOMER001",
                "user",
                "What is the status of ORD1001?",
            )
        )
        self.assertTrue(
            self.manager.add_message(
                "CUSTOMER001",
                "assistant",
                "ORD1001 has shipped.",
            )
        )

        recreated = SessionManager(self.manager.database_path)
        history = recreated.get_history("CUSTOMER001")

        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["role"], "user")
        self.assertEqual(history[1]["role"], "assistant")
        self.assertIn("timestamp", history[0])

    def test_clear_session_removes_history(self) -> None:
        self.manager.create_session("CUSTOMER002")
        self.manager.add_message("CUSTOMER002", "user", "Hello")

        result = self.manager.clear_session("CUSTOMER002")

        self.assertTrue(result["success"])
        self.assertEqual(self.manager.get_history("CUSTOMER002"), [])

    def test_invalid_message_role_is_rejected(self) -> None:
        self.assertFalse(
            self.manager.add_message("CUSTOMER003", "system", "Not allowed")
        )


if __name__ == "__main__":
    unittest.main()

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SERVICE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVICE_ROOT))

from API import assistant, inquiry
from Database import store


class AssistantTests(unittest.TestCase):
    def test_product_page_context_selects_usage_entry(self):
        knowledge = [
            {"id": "t-mc1-5-kg", "title": "LUMERIS T-MC1", "keywords": "polish", "answer": "Overview"},
            {"id": "t-mc1-5-kg-use", "title": "How to use LUMERIS T-MC1", "keywords": "application steps", "answer": "Steps"},
        ]
        with patch.object(store, "all_knowledge", return_value=knowledge):
            ranked = assistant._rank_knowledge(
                "How do I use this?",
                "/product/help/t-mc1-5-kg",
            )

        self.assertEqual(ranked[0][1]["id"], "t-mc1-5-kg-use")

    def test_service_questions_match_site_service_knowledge(self):
        examples = [
            ("Do you provide marble polishing services?", "service-marble-polishing"),
            ("Can you clean dirty grout on ceramic tiles?", "service-tile-cleaning"),
            ("Can you repair a chip in my stone counter?", "service-crack-chip-repair"),
            ("What services do you offer?", "service_catalog"),
        ]
        with patch.object(store, "all_knowledge", return_value=[]):
            for question, expected_id in examples:
                with self.subTest(question=question):
                    ranked = assistant._rank_knowledge(question)
                    self.assertTrue(ranked)
                    self.assertGreaterEqual(ranked[0][0], 3.0)
                    self.assertEqual(ranked[0][1]["id"], expected_id)

    def test_service_questions_outrank_product_entries(self):
        examples = [
            ("How do you seal natural stone?", "service-sealing-protection"),
            ("How do I restore a stained limestone surface?", "service-stone-restoration"),
        ]
        for question, expected_id in examples:
            with self.subTest(question=question):
                ranked = assistant._rank_knowledge(question)
                self.assertTrue(ranked)
                self.assertEqual(ranked[0][1]["id"], expected_id)

    def test_service_question_is_answered_without_local_model(self):
        with patch.object(store, "log_message"), patch.object(
            store, "history", return_value=[]
        ), patch.object(assistant.llm, "generate", return_value=None):
            result = assistant.respond("session_12345", "How do you seal natural stone?")

        self.assertTrue(result["answered"])
        self.assertEqual(result["actions"], [])
        self.assertIn("penetrating sealer", result["reply"])
        self.assertEqual(
            result["link"],
            "https://www.technoshineph.com/services/sealing-protection",
        )

    def test_unknown_question_offers_human_handoff(self):
        with patch.object(store, "all_knowledge", return_value=[]), patch.object(
            store, "log_message"
        ):
            result = assistant.respond("session_12345", "What time is the office open?")

        self.assertFalse(result["answered"])
        self.assertEqual(result["actions"], ["open_inquiry"])

    def test_contact_question_offers_inquiry_form(self):
        knowledge = [
            {
                "id": "contact",
                "category": "contact",
                "title": "Contact Technoshine",
                "keywords": "contact reach team human representative",
                "answer": "You can contact our team here.",
            }
        ]
        with patch.object(store, "all_knowledge", return_value=knowledge), patch.object(
            store, "log_message"
        ), patch.object(store, "history", return_value=[]), patch.object(
            assistant.llm, "generate", return_value=None
        ):
            result = assistant.respond("session_12345", "How can I contact your team?")

        self.assertEqual(result["actions"], ["open_inquiry"])

    def test_current_question_is_not_duplicated_in_model_history(self):
        history = [
            {"role": "user", "message": "What is LUMERIS?"},
            {"role": "assistant", "message": "It is a marble polish."},
            {"role": "user", "message": "How do I use it?"},
        ]
        with patch.object(store, "history", return_value=history), patch.object(
            assistant.llm, "generate", return_value="Apply as directed."
        ) as generate:
            assistant._model_reply(
                "session_12345",
                "How do I use it?",
                [{"title": "Product use", "answer": "Approved instructions."}],
            )

        model_messages = generate.call_args.args[0]
        self.assertEqual(model_messages[-2]["message"], "It is a marble polish.")
        self.assertEqual(model_messages[-1]["content"], "How do I use it?")

    def test_inquiry_requires_consent_before_saving(self):
        with patch.object(store, "save_inquiry") as save_inquiry:
            result = inquiry.submit("session_12345", {
                "name": "Pat Example",
                "email": "pat@example.com",
                "details": "Please advise about a marble floor.",
                "consent": False,
            })

        self.assertFalse(result["ok"])
        self.assertIn("consent", result["errors"])
        save_inquiry.assert_not_called()

    def test_valid_inquiry_is_saved_then_notified(self):
        with patch.object(store, "save_inquiry", return_value=7) as save_inquiry:
            with patch("API.inquiry.notifier.notify", return_value=True) as notify:
                result = inquiry.submit("session_12345", {
                    "name": "Pat Example",
                    "email": "PAT@example.com",
                    "phone": "",
                    "service": "Marble restoration",
                    "details": "Please advise about a marble floor.",
                    "consent": True,
                    "is_quote": True,
                    "website": "",
                })

        self.assertTrue(result["ok"])
        self.assertEqual(result["delivery_status"], "sent")
        self.assertEqual(save_inquiry.call_args.args[2], "pat@example.com")
        notify.assert_called_once()


if __name__ == "__main__":
    unittest.main()

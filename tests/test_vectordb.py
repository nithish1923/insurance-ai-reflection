import os
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from db import vectordb


class VectorStoreSessionTests(unittest.TestCase):
    def setUp(self):
        self.session_a = {}
        self.session_b = {}
        self.client = Mock()
        self.client.embeddings.create.return_value = SimpleNamespace(
            data=[SimpleNamespace(embedding=[1.0, 0.0])]
        )

    def test_duplicate_content_is_embedded_once_per_session(self):
        with patch.object(vectordb.st, "session_state", self.session_a), patch.object(vectordb, "_get_client", return_value=self.client):
            vectordb.store_policy("policy wording", "policy.pdf")
            vectordb.store_policy("policy wording", "policy.pdf")
        self.assertEqual(self.client.embeddings.create.call_count, 1)
        self.assertEqual(len(self.session_a["policy_documents"]), 1)

    def test_sessions_do_not_share_policy_documents(self):
        with patch.object(vectordb.st, "session_state", self.session_a), patch.object(vectordb, "_get_client", return_value=self.client):
            vectordb.store_policy("policy for session A", "a.pdf")
        with patch.object(vectordb.st, "session_state", self.session_b):
            documents, embeddings, hashes = vectordb._session_store()
            self.assertEqual(documents, [])
            self.assertEqual(embeddings, [])
            self.assertEqual(hashes, set())

    def test_empty_policy_is_rejected(self):
        with patch.object(vectordb.st, "session_state", self.session_a):
            with self.assertRaises(ValueError):
                vectordb.store_policy("  ", "empty.pdf")


if __name__ == "__main__":
    unittest.main()

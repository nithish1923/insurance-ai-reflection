import os
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

# The module creates an OpenAI client at import time.
os.environ.setdefault("OPENAI_API_KEY", "test-key")

from db import vectordb


class VectorStoreTests(unittest.TestCase):
    def setUp(self):
        vectordb.documents.clear()
        vectordb.embeddings.clear()
        vectordb.indexed_policy_hashes.clear()

    def test_split_text_returns_chunks(self):
        chunks = vectordb.split_text("one two three four five", chunk_size=2)
        self.assertEqual(chunks, ["one two", "three four", "five"])

    def test_store_policy_does_not_reembed_identical_content(self):
        mock_client = Mock()
        mock_client.embeddings.create.return_value = SimpleNamespace(
            data=[SimpleNamespace(embedding=[1.0, 0.0])]
        )

        with patch.object(vectordb, "client", mock_client):
            vectordb.store_policy("policy wording", "policy.pdf")
            vectordb.store_policy("policy wording", "policy.pdf")

        self.assertEqual(mock_client.embeddings.create.call_count, 1)
        self.assertEqual(len(vectordb.documents), 1)
        self.assertEqual(len(vectordb.embeddings), 1)


if __name__ == "__main__":
    unittest.main()

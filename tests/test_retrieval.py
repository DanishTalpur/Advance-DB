import unittest
from pathlib import Path
from vector_database import DocumentSearch, load_sections


class FakeCollection:
    def __init__(self, distance):
        self.distance = distance

    def query(self, **kwargs):
        return {"ids": [["test"]], "distances": [[self.distance]],
                "documents": [["Human creativity involves imagination."]],
                "metadatas": [[{"source": "human_ai_collaboration.md"}]]}


class RetrievalTests(unittest.TestCase):
    def test_document_ingestion(self):
        docs = Path(__file__).resolve().parents[1] / "docs"
        sections = load_sections(docs)
        self.assertEqual(len(sections), 15)
        self.assertEqual(len({s[0] for s in sections}), 15)
        self.assertEqual(len({s[2] for s in sections}), 3)

    def test_relevant_result(self):
        result = DocumentSearch(FakeCollection(0.2)).search("What is creativity?")
        self.assertEqual(result["source"], "human_ai_collaboration.md")
        self.assertAlmostEqual(result["similarity"], 0.8)

    def test_irrelevant_result(self):
        result = DocumentSearch(FakeCollection(0.9)).search("Unrelated question")
        self.assertIsNone(result["source"])

    def test_empty_question(self):
        result = DocumentSearch(FakeCollection(0.2)).search("   ")
        self.assertIsNone(result["similarity"])


if __name__ == "__main__":
    unittest.main()

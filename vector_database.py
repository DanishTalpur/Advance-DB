"""Markdown ingestion and cosine-similarity retrieval."""
from pathlib import Path
import re
import threading


def load_sections(directory):
    """Keep each Markdown level-two heading with its complete section."""
    sections = []
    for file in sorted(Path(directory).glob("*.md")):
        raw = file.read_text(encoding="utf-8-sig")
        for i, section in enumerate(re.split(r"(?m)(?=^## )", raw)):
            section = section.strip()
            if section and any(
                line.strip() and not line.lstrip().startswith("#")
                for line in section.splitlines()
            ):
                sections.append((f"{file.stem}_{i}", section, file.name))
    if not sections:
        raise RuntimeError("No Markdown document content found in docs/")
    return sections


class DocumentSearch:
    def __init__(self, collection, cutoff=0.30):
        self.collection = collection
        self.cutoff = cutoff
        self.lock = threading.Lock()

    @classmethod
    def build(cls, docs_path, database_path):
        import chromadb
        from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

        sections = load_sections(docs_path)
        embedding = SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        client = chromadb.PersistentClient(path=str(database_path))
        name = "creativity_docs"
        # Rebuild only this project's collection so changed docs are indexed.
        names = [getattr(c, "name", c) for c in client.list_collections()]
        if name in names:
            client.delete_collection(name)
        collection = client.create_collection(
            name=name,
            embedding_function=embedding,
            metadata={"hnsw:space": "cosine"},
        )
        collection.add(
            ids=[item[0] for item in sections],
            documents=[item[1] for item in sections],
            metadatas=[{"source": item[2]} for item in sections],
        )
        return cls(collection)

    def search(self, question):
        question = question.strip()
        if not question:
            return {"answer": "Please enter a question.", "source": None,
                    "similarity": None}
        with self.lock:
            results = self.collection.query(
                query_texts=[question], n_results=1,
                include=["documents", "metadatas", "distances"],
            )
        if not results["ids"][0]:
            return {"answer": "No relevant information found.",
                    "source": None, "similarity": None}
        similarity = 1.0 - results["distances"][0][0]
        if similarity < self.cutoff:
            return {"answer": "No relevant information found.",
                    "source": None, "similarity": round(similarity, 3)}
        return {"answer": results["documents"][0][0],
                "source": results["metadatas"][0][0]["source"],
                "similarity": round(similarity, 3)}

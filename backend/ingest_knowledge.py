
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

# --------------------------------
# PATH CONFIGURATION
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent

KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
DB_PATH = BASE_DIR / "medical_knowledge"

# --------------------------------
# CHROMA DB
# --------------------------------

client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_or_create_collection(
    name="medical_knowledge",
    metadata={"hnsw:space": "cosine"}
)

# --------------------------------
# EMBEDDING MODEL
# --------------------------------

model = SentenceTransformer("all-MiniLM-L6-v2")


# --------------------------------
# STRUCTURE-AWARE CHUNKING
# --------------------------------

def split_into_chunks(text: str):

    sections = text.split("---")

    chunks = []

    for section in sections:

        section = section.strip()

        if not section:
            continue

        metadata = {}

        for line in section.splitlines():

            if ":" in line:

                key, value = line.split(":", 1)

                metadata[key.strip().lower()] = value.strip()

        parameter = metadata.get("parameter")

        if not parameter:
            continue

        chunks.append({
            "content": section,
            "parameter": parameter,
            "test": metadata.get("test", "Unknown"),
            "unit": metadata.get("unit", "Not specified")
        })

    return chunks


# --------------------------------
# INGEST KNOWLEDGE
# --------------------------------

def ingest_knowledge():

    txt_files = list(KNOWLEDGE_DIR.glob("*.txt"))

    if not txt_files:
        print("No knowledge files found!")
        return

    for file_path in txt_files:

        print(f"\nProcessing: {file_path.name}")

        try:
            text = file_path.read_text(encoding="utf-8")

        except UnicodeDecodeError:
            text = file_path.read_text(encoding="cp1252")

        if not text.strip():
            print("Skipping empty file")
            continue

        chunks = split_into_chunks(text)

        if not chunks:
            print("No parameter sections found!")
            continue

        documents = [
            chunk["content"] for chunk in chunks
        ]

        embeddings = model.encode(
            documents,
            normalize_embeddings=True
        ).tolist()

        ids = [
            f"{file_path.stem}_{i}"
            for i in range(len(chunks))
        ]

        metadatas = [
            {
                "source": file_path.name,
                "chunk_number": i,
                "parameter": chunk["parameter"],
                "test": chunk["test"],
                "unit": chunk["unit"]
            }
            for i, chunk in enumerate(chunks)
        ]

        collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(f"Stored {len(chunks)} parameter chunks")

    print("\nKnowledge ingestion completed!")
    print("Total chunks:", collection.count())


if __name__ == "__main__":
    ingest_knowledge()

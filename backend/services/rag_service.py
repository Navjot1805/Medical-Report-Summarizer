
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer


# --------------------------------
# DATABASE CONFIGURATION
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "medical_knowledge"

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
# GET KNOWLEDGE PARAMETERS
# --------------------------------

def get_knowledge_parameters():

    results = collection.get(
        include=["metadatas"]
    )

    parameters = set()

    for metadata in results["metadatas"]:

        parameter = metadata.get("parameter")

        if parameter:
            parameters.add(parameter)

    return sorted(parameters)


# --------------------------------
# NORMALIZE TEXT
# --------------------------------

def normalize_text(text: str):

    return "".join(
        character.lower()
        for character in text
        if character.isalnum()
    )


# --------------------------------
# EXTRACT PARAMETERS FROM REPORT
# --------------------------------

def extract_report_parameters(report_text: str):

    knowledge_parameters = get_knowledge_parameters()

    extracted_parameters = []

    for line in report_text.splitlines():

        line = line.strip()

        if not line:
            continue

        # Match report lines with knowledge-base parameters
        for parameter in knowledge_parameters:

            parameter_name = parameter.split("(")[0].strip()

            normalized_parameter = normalize_text(parameter_name)
            normalized_line = normalize_text(line)

            if normalized_parameter in normalized_line:

                # Extract value from the report line
                if ":" in line:
                    value = line.split(":", 1)[1].strip()

                else:
                    value = line

                extracted_parameters.append({
                    "parameter": parameter,
                    "value": value
                })

                break

    return extracted_parameters


# --------------------------------
# GENERATE SEARCH QUERY
# --------------------------------

def generate_search_query(parameter: str, value: str):

    query = (
        f"{parameter}. "
        f"Find its normal reference range, meaning, "
        f"and medical interpretation of the reported value: {value}."
    )

    return query


# --------------------------------
# RETRIEVE KNOWLEDGE FOR REPORT
# --------------------------------

def retrieve_report_context(report_text: str, top_k: int = 3):

    if not report_text or not report_text.strip():
        raise ValueError("Report text cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if collection.count() == 0:
        print("Knowledge base is empty!")
        return []

    # Step 1: Identify report parameters

    report_parameters = extract_report_parameters(report_text)

    if not report_parameters:
        print("No matching report parameters found.")
        return []

    retrieved_chunks = []
    seen_chunks = set()

    # Step 2: Generate a query for every parameter

    for item in report_parameters:

        parameter = item["parameter"]
        value = item["value"]

        query = generate_search_query(parameter, value)

        print("\nGenerated query:", query)

        # Step 3: Convert query into embedding

        query_embedding = model.encode(
            query,
            normalize_embeddings=True
        ).tolist()

        # Step 4: Search matching parameter in ChromaDB

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where={"parameter": parameter},
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        documents = results["documents"][0] or []
        metadatas = results["metadatas"][0] or []
        distances = results["distances"][0] or []

        # Step 5: Collect unique results

        for document, metadata, distance in zip(
            documents, metadatas, distances
        ):

            chunk_id = (
                metadata.get("source"),
                metadata.get("chunk_number")
            )

            if chunk_id in seen_chunks:
                continue

            seen_chunks.add(chunk_id)

            retrieved_chunks.append({
                "parameter": parameter,
                "reported_value": value,
                "content": document,
                "source": metadata.get("source", "Unknown"),
                "distance": distance
            })

    return retrieved_chunks


# --------------------------------
# BUILD CONTEXT FOR LLM
# --------------------------------

def build_context(retrieved_chunks):

    if not retrieved_chunks:
        return "No relevant medical knowledge found."

    context = []

    for index, chunk in enumerate(retrieved_chunks, start=1):

        reference = f"""
Reference {index}

Parameter: {chunk['parameter']}
Reported Value: {chunk['reported_value']}
Source: {chunk['source']}

Medical Knowledge:
{chunk['content']}
"""

        context.append(reference)

    return "\n".join(context)


# --------------------------------
# TEST
# --------------------------------

if __name__ == "__main__":

    sample_report = """
    Hemoglobin: 10.2 g/dL
    WBC: 12000 cells/µL
    Platelet Count: 250000 /µL
    MCV: 75 fL
    """

    print("\n========== REPORT RAG TEST ==========\n")

    chunks = retrieve_report_context(sample_report)

    for chunk in chunks:

        print("\n" + "=" * 60)

        print("Parameter:", chunk["parameter"])
        print("Reported Value:", chunk["reported_value"])
        print("Distance:", round(chunk["distance"], 4))
        print("Content:", chunk["content"])

    print("\n========== COMBINED CONTEXT ==========\n")

    print(build_context(chunks))

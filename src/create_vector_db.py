
import json
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

# 1. Locate and load the JSON dataset
project_folder = Path(__file__).resolve().parent.parent
json_path = project_folder / "data" / "schemes.json"

with open(json_path, "r", encoding="utf-8") as file:
    schemes = json.load(file)

# 2. Convert scheme records into LangChain Documents
documents = []

for scheme in schemes:
    content = f"""
Scheme Name: {scheme.get('scheme_name', '')}
Department: {scheme.get('Concerned Department', '')}
Beneficiaries: {scheme.get('Beneficiaries', '')}
Benefits: {scheme.get('Types of Benefits', '')}
Funding Pattern: {scheme.get('Funding Pattern', '')}
Eligibility and Description: {scheme.get('Description', '')}
How to Apply: {scheme.get('How To avail', '')}
"""

    metadata = {
        "scheme_name": scheme.get("scheme_name", ""),
        "department": scheme.get("Concerned Department", ""),
        "source_url": scheme.get("source_url", "")
    }

    documents.append(
        Document(page_content=content, metadata=metadata)
    )

# 3. Split documents into chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = text_splitter.split_documents(documents)

# 4. Connect to Ollama embedding model
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

# 5. Create FAISS vector database
vector_db = FAISS.from_documents(
    documents=chunks,
    embedding=embeddings
)

# 6. Save the vector database
vector_db_path = project_folder / "vector_db"
vector_db.save_local(str(vector_db_path))

print("Vector database created successfully!")
print("Total schemes:", len(documents))
print("Total chunks:", len(chunks))
print("Vector database location:", vector_db_path)

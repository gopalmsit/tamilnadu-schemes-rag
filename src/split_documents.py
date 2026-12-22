
import json
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 1. Load the JSON dataset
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

# 3. Create the text splitter
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

# 4. Split documents into chunks
chunks = text_splitter.split_documents(documents)

# 5. Display results
print("Total original documents:", len(documents))
print("Total chunks created:", len(chunks))

print("\nFIRST CHUNK")
print("=" * 50)
print(chunks[0].page_content)

print("\nFIRST CHUNK METADATA")
print(chunks[0].metadata)

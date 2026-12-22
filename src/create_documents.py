
import json
from pathlib import Path
from langchain_core.documents import Document

# 1. Locate the JSON file
project_folder = Path(__file__).resolve().parent.parent
json_path = project_folder / "data" / "schemes.json"

# 2. Load scheme data
with open(json_path, "r", encoding="utf-8") as file:
    schemes = json.load(file)

# 3. Convert each scheme into a LangChain Document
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

    document = Document(
        page_content=content,
        metadata=metadata
    )

    documents.append(document)

# 4. Display results
print("Total LangChain Documents:", len(documents))

print("\nFIRST DOCUMENT")
print("=" * 50)
print(documents[0].page_content)

print("\nFIRST DOCUMENT METADATA")
print(documents[0].metadata)

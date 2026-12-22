
from pathlib import Path

from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

# 1. Locate the saved FAISS database
project_folder = Path(__file__).resolve().parent.parent
vector_db_path = project_folder / "vector_db"

# 2. Connect to the same embedding model
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

# 3. Load the saved vector database
vector_db = FAISS.load_local(
    str(vector_db_path),
    embeddings,
    allow_dangerous_deserialization=True
)

# 4. Ask a sample question
question = "Which scheme provides training to farmers?"

# 5. Search for the most relevant scheme
results = vector_db.similarity_search(
    question,
    k=3
)

# 6. Display the search results
print("QUESTION:", question)
print("\nRETRIEVED SCHEMES")
print("=" * 50)

for i, document in enumerate(results, start=1):
    print(f"\nResult {i}")
    print("Scheme:", document.metadata.get("scheme_name"))
    print("Department:", document.metadata.get("department"))
    print("Source:", document.metadata.get("source_url"))
    print("Content:", document.page_content[:400])

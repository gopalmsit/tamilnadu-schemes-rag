
from pathlib import Path

from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_community.vectorstores import FAISS


# 1. Locate the project and FAISS database
project_folder = Path(__file__).resolve().parent.parent
vector_db_path = project_folder / "vector_db"


# 2. Load embedding model
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)


# 3. Load FAISS database
vector_db = FAISS.load_local(
    str(vector_db_path),
    embeddings,
    allow_dangerous_deserialization=True
)


# 4. Create retriever
retriever = vector_db.as_retriever(
    search_kwargs={"k": 3}
)


# 5. Load Ollama language model
llm = ChatOllama(
    model="qwen2.5:0.5b",
    temperature=0
)


# 6. Get user question
print("=" * 50)
print("TAMIL NADU GOVERNMENT SCHEMES - RAG CHATBOT")
print("=" * 50)

question = input("\nEnter your question: ")


# 7. Retrieve relevant documents
docs = retriever.invoke(question)

context = "\n\n".join(
    doc.page_content for doc in docs
)

sources = list(dict.fromkeys(
    doc.metadata.get("source_url", "")
    for doc in docs
    if doc.metadata.get("source_url")
))


# 8. Prepare prompt AFTER creating context
prompt = f"""
You are a Tamil Nadu Government Schemes assistant.

LANGUAGE RULES:
1. English question: answer in English.
2. Tamil question: answer in Tamil.
3. Tanglish question: understand it and answer in Tamil.
4. Use simple language.

ACCURACY RULES:
1. Answer using ONLY the supplied context.
2. Never invent or guess information.
3. Answer only about the scheme asked.
4. For minimum age, use only "Minimum Age (Age From)".
5. For maximum age, use only "Maximum Age (Age To)".
6. If a field says "Not specified in source",
   clearly say it is not specified.
7. Never use unrelated details as an answer.
8. If information is unavailable, say:
   "The available scheme information does not specify this."

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""


# 9. Generate answer
response = llm.invoke(prompt)


# 10. Display answer
print("\nANSWER:")
print(response.content)


# 11. Display sources
print("\nSOURCES:")

for source in sources:
    print(source)

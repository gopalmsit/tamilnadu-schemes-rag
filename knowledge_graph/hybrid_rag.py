
import json
import pickle
from pathlib import Path
from functools import lru_cache

from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_community.vectorstores import FAISS


# 1. PROJECT PATHS
PROJECT_FOLDER = Path(__file__).resolve().parent.parent

VECTOR_DB_PATH = PROJECT_FOLDER / "vector_db"
GRAPH_PATH = PROJECT_FOLDER / "knowledge_graph" / "schemes_graph.pkl"
JSON_PATH = PROJECT_FOLDER / "data" / "schemes.json"


# 2. LOAD ALL RAG COMPONENTS ONCE
@lru_cache(maxsize=1)
def load_hybrid_rag():

    print("Loading vector database...")

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text"
    )

    vector_db = FAISS.load_local(
        str(VECTOR_DB_PATH),
        embeddings,
        allow_dangerous_deserialization=True
    )

    print("Loading knowledge graph...")

    with open(GRAPH_PATH, "rb") as file:
        graph = pickle.load(file)

    with open(JSON_PATH, "r", encoding="utf-8") as file:
        schemes = json.load(file)

    llm = ChatOllama(
        model="qwen2.5:0.5b",
        temperature=0
    )

    return graph, vector_db, schemes, llm


# 3. KNOWLEDGE GRAPH SEARCH
def graph_search(question, graph, schemes):

    question_clean = question.lower()
    graph_results = []

    # Search scheme names
    for scheme in schemes:

        scheme_name = str(
            scheme.get("scheme_name", "")
        ).strip()

        if not scheme_name:
            continue

        if scheme_name.lower() in question_clean:

            graph_results.append(
                f"Scheme: {scheme_name}"
            )

            for source, target, data in graph.edges(data=True):

                if source == scheme_name:

                    graph_results.append(
                        f"{source} --{data.get('relationship', '')}--> {target}"
                    )

    # Search department-related questions
    for node, attributes in graph.nodes(data=True):

        if attributes.get("node_type") == "Department":

            if node.lower() in question_clean:

                for source, target, data in graph.edges(data=True):

                    if (
                        target == node
                        and data.get("relationship") == "BELONGS_TO"
                    ):

                        graph_results.append(
                            f"Scheme: {source}"
                        )

    # Search beneficiary-related questions
    for node, attributes in graph.nodes(data=True):

        if attributes.get("node_type") == "Beneficiary":

            if node.lower() in question_clean:

                for source, target, data in graph.edges(data=True):

                    if (
                        target == node
                        and data.get("relationship") == "BENEFITS"
                    ):

                        graph_results.append(
                            f"Scheme benefiting {node}: {source}"
                        )

    return list(dict.fromkeys(graph_results))


# 4. VECTOR DATABASE SEARCH
def vector_search(question, vector_db):

    docs = vector_db.similarity_search(
        question,
        k=5
    )

    results = []
    sources = []

    for doc in docs:

        scheme_name = doc.metadata.get(
            "scheme_name", "Unknown scheme"
        )

        source_url = doc.metadata.get(
            "source_url", ""
        )

        results.append(
            f"""
Scheme: {scheme_name}
Information: {doc.page_content}
Source: {source_url}
"""
        )

        if source_url and source_url not in sources:
            sources.append(source_url)

    return results, sources


# 5. HYBRID RAG ANSWER
def hybrid_rag_answer(question, language="English"):

    graph, vector_db, schemes, llm = load_hybrid_rag()

    graph_results = graph_search(
        question,
        graph,
        schemes
    )

    vector_results, sources = vector_search(
        question,
        vector_db
    )

    graph_context = "\n".join(graph_results)
    vector_context = "\n".join(vector_results)

    context = f"""
KNOWLEDGE GRAPH RESULTS:

{graph_context}

VECTOR DATABASE RESULTS:

{vector_context}
"""

    if language == "English":
        language_instruction = "Answer only in simple English."
    else:
        language_instruction = (
            "Answer only in Tamil script. "
            "Do not use Tanglish. Use simple Tamil."
        )

    prompt = f"""
You are a Tamil Nadu Government Schemes assistant.

LANGUAGE:
{language_instruction}

STRICT RULES:

1. Use only the supplied context.
2. Do not invent or guess information.
3. Do not mix details from different schemes.
4. Use Knowledge Graph relationships to identify
   related schemes and their connections.
5. Use Vector Database information for scheme details.
6. Do not treat a missing detail as a confirmed fact.
7. If information is missing, clearly say it is not
   specified in the available source.
8. Keep the answer concise and relevant.

CONTEXT:

{context}

QUESTION:

{question}

ANSWER:
"""

    response = llm.invoke(prompt)

    return response.content, sources


# 6. TERMINAL TEST
if __name__ == "__main__":

    print("\n===================================")
    print("TAMIL NADU GOVERNMENT SCHEMES")
    print("HYBRID RAG CHATBOT")
    print("===================================")

    # Load components before accepting questions
    load_hybrid_rag()

    while True:

        question = input(
            "\nAsk your question (type exit to stop): "
        )

        if question.lower().strip() == "exit":
            print("Chatbot stopped.")
            break

        answer, sources = hybrid_rag_answer(question)

        print("\nANSWER:")
        print(answer)

        if sources:
            print("\nSOURCES:")
            for source in sources:
                print("-", source)

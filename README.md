# Tamil Nadu Government Schemes – Hybrid RAG Chatbot

An AI-powered chatbot that helps users explore and understand Tamil Nadu Government Schemes using **Retrieval-Augmented Generation (RAG)** and **Knowledge Graphs**.

## Project Overview

This project uses government scheme information to answer users' questions in a conversational format.

It combines vector-based retrieval and knowledge graph retrieval to find relevant information and generate useful answers.

## Key Features

- Search and retrieve information about Tamil Nadu Government Schemes.
- Hybrid retrieval using FAISS and a Knowledge Graph.
- Conversational chatbot interface built with Streamlit.
- Supports English and Tamil interaction.
- Provides scheme information and source details.
- Uses local Ollama models for embeddings and response generation.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming language |
| LangChain | RAG application framework |
| Streamlit | Chatbot user interface |
| FAISS | Vector database |
| NetworkX | Knowledge Graph |
| Ollama | Local AI models |
| nomic-embed-text | Text embeddings |
| qwen2.5:0.5b | Language model |

## Project Structure

```text
tamilnadu-schemes-rag/
│
├── data/
│   └── schemes.json
│
├── knowledge_graph/
│   ├── graph_builder.py
│   ├── graph_query.py
│   ├── hybrid_rag.py
│   └── schemes_graph.pkl
│
├── src/
│   ├── create_documents.py
│   ├── create_vector_db.py
│   ├── extract_all_schemes.py
│   ├── extract_scheme_links.py
│   ├── rag_chain.py
│   └── split_documents.py
│
├── vector_db/
│   ├── index.faiss
│   └── index.pkl
│
├── app.py
├── .gitignore
└── README.md
```

## RAG Architecture

1. **Data Collection:** Collect scheme information from the Tamil Nadu Government website.
2. **Data Processing:** Convert scheme information into documents.
3. **Text Chunking:** Split documents into smaller chunks.
4. **Embeddings:** Generate embeddings using Ollama's `nomic-embed-text`.
5. **Vector Storage:** Store embeddings in FAISS.
6. **Knowledge Graph:** Build relationships between schemes and related information.
7. **Hybrid Retrieval:** Retrieve relevant information using vector search and graph search.
8. **Answer Generation:** Use the Qwen model to generate answers.
9. **User Interface:** Display responses through Streamlit.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/gopalmsit/tamilnadu-schemes-rag.git
cd tamilnadu-schemes-rag
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
venv\Scripts\Activate
```

### 3. Install project dependencies

Install the Python packages required by the project. Refer to the source imports and add the required packages to your environment.

### 4. Install Ollama models

Make sure Ollama is installed and running.

```bash
ollama pull nomic-embed-text
ollama pull qwen2.5:0.5b
```

### 5. Run the Streamlit application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal

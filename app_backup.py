
import streamlit as st
from pathlib import Path
import json

from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_community.vectorstores import FAISS


# 1. PAGE CONFIGURATION
st.set_page_config(
    page_title="Tamil Nadu Government Schemes",
    page_icon="🏛️",
    layout="centered"
)

st.title("🏛️ Tamil Nadu Government Schemes")
st.caption("AI-powered Government Schemes Assistant")


# 2. LANGUAGE SELECTION
language = st.selectbox(
    "Choose your language / மொழியைத் தேர்ந்தெடுக்கவும்",
    ["English", "தமிழ் (Tamil)"]
)


# 3. PROJECT PATHS
project_folder = Path(__file__).resolve().parent

vector_db_path = project_folder / "vector_db"
json_path = project_folder / "data" / "schemes.json"


# 4. LOAD RAG COMPONENTS
@st.cache_resource
def load_rag():

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text"
    )

    vector_db = FAISS.load_local(
        str(vector_db_path),
        embeddings,
        allow_dangerous_deserialization=True
    )

    llm = ChatOllama(
        model="qwen2.5:0.5b",
        temperature=0
    )

    with open(json_path, "r", encoding="utf-8") as file:
        schemes = json.load(file)

    return vector_db, llm, schemes


vector_db, llm, schemes = load_rag()


# 5. FIND EXACT SCHEME NAME

def find_exact_scheme(question):

    question_clean = question.lower().strip()

    # English scheme names
    for scheme in schemes:

        scheme_name = str(
            scheme.get("scheme_name", "")
        ).strip()

        if scheme_name and scheme_name.lower() in question_clean:
            return scheme_name

    # Tamil aliases
    tamil_aliases = {
        "Training to Farmers": [
            "விவசாயிகளுக்கான பயிற்சி",
            "விவசாயிகளுக்கான பயிற்சித் திட்டம்",
            "விவசாயிகளுக்கான பயிற்சி திட்டம்",
            "விவசாயிகள் பயிற்சித் திட்டம்"
        ]
    }

    for scheme_name, aliases in tamil_aliases.items():

        for alias in aliases:

            if alias in question_clean:
                return scheme_name

    return None



# 6. CHECK APPLICATION QUESTIONS
def is_application_question(question):

    keywords = [
        "apply",
        "application",
        "how to get",
        "how do i get",
        "where to apply",
        "how can i apply",
        "விண்ணப்ப",
        "விண்ணப்பிப்பது",
        "எப்படி விண்ணப்ப"
    ]

    question_clean = question.lower()

    return any(
        keyword in question_clean
        for keyword in keywords
    )


# 7. GET APPLICATION INFORMATION DIRECTLY FROM JSON
def get_application_info(scheme_name):

    for scheme in schemes:

        current_name = str(
            scheme.get("scheme_name", "")
        ).strip()

        if current_name.lower() == scheme_name.lower():

            application_info = str(
                scheme.get("How To avail", "")
            ).strip()

            source_url = str(
                scheme.get("source_url", "")
            ).strip()

            return application_info, source_url

    return "", ""


# 8. RETRIEVE RELEVANT DOCUMENTS
def retrieve_documents(question):

    exact_scheme = find_exact_scheme(question)

    # Scheme-specific question
    if exact_scheme:

        docs = vector_db.similarity_search(
            question,
            k=5,
            filter={
                "scheme_name": exact_scheme
            }
        )

        return docs

    # General question
    docs = vector_db.similarity_search(
        question,
        k=10
    )

    # Keep only one document per scheme
    unique_docs = []
    seen_schemes = set()

    for doc in docs:

        scheme_name = doc.metadata.get(
            "scheme_name", ""
        )

        if scheme_name and scheme_name not in seen_schemes:

            unique_docs.append(doc)
            seen_schemes.add(scheme_name)

    return unique_docs[:5]


# 9. CHAT SESSION
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# 10. CLEAR CHAT
if st.button("🗑️ Clear Chat"):

    st.session_state.messages = []
    st.session_state.pending_question = None

    st.rerun()


# 11. SUGGESTED QUESTIONS
st.subheader("Suggested Questions")

suggested_questions = [
    "Which schemes are available for farmers?",
    "Who can benefit from the Farmers Training scheme?",
    "What benefits are provided?",
    "How can I apply for a government scheme?"
]

col1, col2 = st.columns(2)

with col1:

    if st.button(
        suggested_questions[0],
        use_container_width=True
    ):
        st.session_state.pending_question = suggested_questions[0]
        st.rerun()

    if st.button(
        suggested_questions[2],
        use_container_width=True
    ):
        st.session_state.pending_question = suggested_questions[2]
        st.rerun()


with col2:

    if st.button(
        suggested_questions[1],
        use_container_width=True
    ):
        st.session_state.pending_question = suggested_questions[1]
        st.rerun()

    if st.button(
        suggested_questions[3],
        use_container_width=True
    ):
        st.session_state.pending_question = suggested_questions[3]
        st.rerun()


st.divider()


# 12. DISPLAY CHAT HISTORY
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# 13. GET USER QUESTION
typed_question = st.chat_input(
    "Ask about Tamil Nadu Government Schemes..."
)

question = typed_question

if st.session_state.pending_question:

    question = st.session_state.pending_question
    st.session_state.pending_question = None


# 14. GENERATE ANSWER
if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Finding scheme information..."):

            exact_scheme = find_exact_scheme(question)

            docs = []
            sources = []

            # CASE 1: APPLICATION QUESTION WITHOUT SCHEME NAME
            if is_application_question(question) and not exact_scheme:

                if language == "English":

                    answer = (
                        "Please specify the government scheme "
                        "you are interested in. I can then provide "
                        "the application information available "
                        "for that particular scheme."
                    )

                else:

                    answer = (
                        "நீங்கள் எந்த அரசுத் திட்டத்திற்கு "
                        "விண்ணப்பிக்க விரும்புகிறீர்கள் என்பதைத் "
                        "தயவுசெய்து குறிப்பிடவும். அந்தத் திட்டத்திற்கான "
                        "விண்ணப்ப விவரங்களை வழங்குகிறேன்."
                    )


            # CASE 2: APPLICATION QUESTION WITH EXACT SCHEME NAME
            elif is_application_question(question) and exact_scheme:

                application_info, source_url = get_application_info(
                    exact_scheme
                )

                if application_info:

                    if language == "English":

                        answer = (
                            f"**Application information for "
                            f"{exact_scheme}:**\n\n"
                            f"{application_info}"
                        )

                    else:

                        answer = (
                            f"**{exact_scheme} திட்டத்திற்கான "
                            f"விண்ணப்ப விவரங்கள்:**\n\n"
                            f"{application_info}"
                        )

                else:

                    if language == "English":

                        answer = (
                            f"The application instructions for "
                            f"**{exact_scheme}** are not specified "
                            f"in the available government source."
                        )

                    else:

                        answer = (
                            f"**{exact_scheme}** திட்டத்திற்கான "
                            f"விண்ணப்ப வழிமுறைகள் கிடைக்கக்கூடிய "
                            f"அரசு மூலத்தில் குறிப்பிடப்படவில்லை."
                        )

                if source_url:
                    sources.append(source_url)


            # CASE 3: NORMAL RAG QUESTION
            else:

                docs = retrieve_documents(question)

                if not docs:

                    if language == "English":

                        answer = (
                            "The available scheme information "
                            "does not specify this."
                        )

                    else:

                        answer = (
                            "கிடைக்கக்கூடிய திட்டத் தகவல்களில் "
                            "இதற்கான விவரம் குறிப்பிடப்படவில்லை."
                        )

                else:

                    # Prepare context
                    context_parts = []

                    for index, doc in enumerate(docs, start=1):

                        scheme_name = doc.metadata.get(
                            "scheme_name", "Unknown scheme"
                        )

                        context_parts.append(
                            f"""
DOCUMENT {index}
SCHEME NAME: {scheme_name}

SOURCE INFORMATION:
{doc.page_content}
"""
                        )

                    context = "\n\n".join(context_parts)

                    # Language instructions
                    if language == "English":

                        language_instruction = """
                        Answer only in English.
                        Use simple and clear English.
                        """

                    else:

                        language_instruction = """
                        Answer only in Tamil script.
                        Do not use Tanglish.
                        Use simple, easy-to-understand Tamil.
                        """

                    # RAG prompt
                    prompt = f"""
You are a Tamil Nadu Government Schemes assistant.

LANGUAGE INSTRUCTIONS:
{language_instruction}

STRICT ACCURACY RULES:

1. Answer using ONLY the supplied government scheme context.
2. Never invent, assume, or guess information.
3. Do not mix information from different schemes.
4. Identify the scheme name when answering scheme-specific questions.
5. Do not confuse beneficiary numbers with age limits.
6. Do not confuse financial assistance with eligibility.
7. For application questions, use only application
   instructions explicitly present in the relevant scheme document.
8. Never generate generic application steps.
9. Never create examples using unrelated schemes.
10. If the requested information is missing, clearly state
    that it is not specified in the source.
11. Do not claim a total number of schemes unless the
    supplied context supports that exact number.
12. Keep the answer concise and relevant to the question.

GOVERNMENT SCHEME CONTEXT:

{context}

USER QUESTION:

{question}

ANSWER:
"""

                    response = llm.invoke(prompt)

                    answer = response.content

                    # Collect source URLs
                    sources = list(dict.fromkeys(
                        doc.metadata.get("source_url", "")
                        for doc in docs
                        if doc.metadata.get("source_url")
                    ))

            # DISPLAY ANSWER
            st.markdown(answer)

            # DISPLAY SOURCES
            if sources:

                st.markdown("**Sources:**")

                for source in sources:

                    st.markdown(
                        f"- [{source}]({source})"
                    )

    # SAVE ASSISTANT RESPONSE
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


import streamlit as st
import json
from pathlib import Path

from knowledge_graph.hybrid_rag import hybrid_rag_answer


# 1. PAGE CONFIGURATION
st.set_page_config(
    page_title="Tamil Nadu Government Schemes",
    page_icon="🏛️",
    layout="centered"
)

st.title("🏛️ Tamil Nadu Government Schemes")
st.caption("AI-powered Hybrid RAG Government Schemes Assistant")


# 2. LANGUAGE SELECTION
language = st.selectbox(
    "Choose your language / மொழியைத் தேர்ந்தெடுக்கவும்",
    ["English", "தமிழ் (Tamil)"]
)


# 3. PROJECT PATHS
project_folder = Path(__file__).resolve().parent

json_path = project_folder / "data" / "schemes.json"


# 4. LOAD ORIGINAL SCHEME DATA
@st.cache_data
def load_schemes():

    with open(json_path, "r", encoding="utf-8") as file:
        return json.load(file)


schemes = load_schemes()


# 5. FIND EXACT SCHEME NAME
def find_exact_scheme(question):

    question_clean = question.lower().strip()

    for scheme in schemes:

        scheme_name = str(
            scheme.get("scheme_name", "")
        ).strip()

        if scheme_name and scheme_name.lower() in question_clean:
            return scheme_name

    # Tamil scheme aliases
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

            if alias in question:
                return scheme_name

    return None


# 6. APPLICATION QUESTION DETECTION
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


# 7. GET APPLICATION INFORMATION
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


# 8. CHAT SESSION
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# 9. CLEAR CHAT
if st.button("🗑️ Clear Chat"):

    st.session_state.messages = []
    st.session_state.pending_question = None

    st.rerun()


# 10. SUGGESTED QUESTIONS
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


# 11. DISPLAY CHAT HISTORY
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# 12. GET USER QUESTION
typed_question = st.chat_input(
    "Ask about Tamil Nadu Government Schemes..."
)

question = typed_question

if st.session_state.pending_question:

    question = st.session_state.pending_question
    st.session_state.pending_question = None


# 13. PROCESS USER QUESTION
if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner(
            "Searching Knowledge Graph and Vector Database..."
        ):

            sources = []

            exact_scheme = find_exact_scheme(question)

            try:

                # APPLICATION QUESTIONS
                if is_application_question(question):

                    if not exact_scheme:

                        if language == "English":

                            answer = (
                                "Please specify the government scheme "
                                "you are interested in."
                            )

                        else:

                            answer = (
                                "நீங்கள் எந்த அரசுத் திட்டத்திற்கு "
                                "விண்ணப்பிக்க விரும்புகிறீர்கள் "
                                "என்பதைக் குறிப்பிடவும்."
                            )

                    else:

                        application_info, source_url = (
                            get_application_info(exact_scheme)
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
                                    f"Application instructions for "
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

                # NORMAL HYBRID RAG QUESTIONS
                else:

                    answer, sources = hybrid_rag_answer(
                        question,
                        language=language
                    )

                # DISPLAY ANSWER
                st.markdown(answer)

                # DISPLAY SOURCES
                if sources:

                    st.markdown("**Sources:**")

                    for source in dict.fromkeys(sources):

                        st.markdown(
                            f"- [{source}]({source})"
                        )

            except Exception as error:

                if language == "English":

                    answer = (
                        "Sorry, something went wrong while processing "
                        "your question. Please check whether Ollama "
                        "and the required RAG files are available."
                    )

                else:

                    answer = (
                        "மன்னிக்கவும். உங்கள் கேள்வியைச் செயல்படுத்தும்போது "
                        "பிழை ஏற்பட்டுள்ளது. Ollama மற்றும் RAG கோப்புகள் "
                        "சரியாக உள்ளனவா எனச் சரிபார்க்கவும்."
                    )

                st.error(str(error))
                st.markdown(answer)

    # SAVE ASSISTANT RESPONSE
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

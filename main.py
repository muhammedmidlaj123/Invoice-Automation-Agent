import streamlit as st
import google.generativeai as genai
import PyPDF2

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="PDF Expert 🗃️", page_icon="🧾", layout="wide")

# --- API SETUP ---
try:
    api_key = st.secrets["GOOGLE_API_KEY"]
    genai.configure(api_key=api_key)
except Exception as e:
    st.error("⚠️ API Key Error. Please check .streamlit/secrets.toml")
    st.stop()


# --- THE BRAIN (GEMINI FUNCTION) ---
def get_gemini_response(prompt_text):
    # FIXED: Use the correct model name
    model = genai.GenerativeModel('gemini-2.5-flash')
    response = model.generate_content(prompt_text)
    return response.text


# --- UI LAYOUT ---
st.title("🧾 PDF Expert Analyst")
st.markdown("Upload a PDF document, and I will answer your questions based on it.")

# 1. SIDEBAR: UPLOAD
with st.sidebar:
    st.header("Upload Document")
    uploaded_file = st.file_uploader("Choose a PDF...", type="pdf")

# 2. MAIN LOGIC
if uploaded_file is not None:

    # --- ENGINE START: EXTRACT TEXT FROM PDF ---
    raw_text = ""
    try:
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        for page in pdf_reader.pages:
            raw_text += page.extract_text()

        # Show success stats
        st.success("✅ PDF Loaded Successfully")
        st.caption(f"I have read {len(raw_text)} characters from this file.")

    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        st.stop()

    # --- INTERFACE: ASK QUESTION ---
    col1, col2 = st.columns(2)

    with col1:
        st.info("👇 Ask a question about the document:")
        user_question = st.text_input("Example: 'What is the total amount?' or 'Summarize this'")

        submit = st.button("Get Answer 🚀")

    if submit and user_question:
        with col2:
            st.subheader("AI Analysis")
            with st.spinner("Thinking..."):

                # The "Strict Professional" Prompt
                # The "Concise Recruiter" Prompt
                input_prompt = f"""
                                You are a strict Technical Recruiter. Review the document below.

                                DOCUMENT TEXT:
                                {raw_text}

                                USER QUESTION:
                                {user_question}

                                STRICT FORMATTING RULES:
                                1. NO PARAGRAPHS. Use bullet points only.
                                2. MAX 2 SENTENCES per point. Keep it short.
                                3. USE A TABLE for the "Skill Assessment".

                                OUTPUT FORMAT:

                                ### 📄 Executive Summary
                                * (One punchy sentence about who they are)
                                * (One sentence on what they are looking for)

                                ### 🛠️ Skill Scorecard (Table)
                                | Skill Category | Detected Skills | Rating (1-5 based on evidence) |
                                | :--- | :--- | :--- |
                                | **Languages** | ... | ... |
                                | **AI/ML** | ... | ... |
                                | **Tools** | ... | ... |

                                ### ⚖️ Final Verdict
                                * **✅ Strengths:** (3 bullet points max)
                                * **⚠️ Missing/Improve:** (3 bullet points max - e.g. SQL, Pandas)
                                """
                try:
                    response_text = get_gemini_response(input_prompt)
                    st.write(response_text)
                except Exception as e:
                    st.error(f"AI Error: {e}")

else:
    # Default State (No file uploaded yet)
    st.info("👈 Please upload a PDF file from the sidebar to begin.")
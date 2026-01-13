import streamlit as st
import google.generativeai as genai
from PIL import Image
import json

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="AI Invoice Extractor", page_icon="🧾", layout="wide")

# --- API SETUP ---
try:
    api_key = st.secrets["GOOGLE_API_KEY"]
    genai.configure(api_key=api_key)
except FileNotFoundError:
    st.error("⚠️ API Key missing! Please set up .streamlit/secrets.toml")
    st.stop()


# --- THE BRAIN (GEMINI FUNCTION) ---
def get_gemini_response(image, prompt):
    # We use the 'flash' model for speed
    model = genai.GenerativeModel('gemini-2.5-flash')
    response = model.generate_content([prompt, image])
    return response.text


# --- UI LAYOUT ---
st.title("🧾 AI Invoice Automator")
st.markdown("Upload an invoice image, and I will extract the details automatically.")

# 1. SIDEBAR: UPLOAD
with st.sidebar:
    st.header("Upload Invoice")
    uploaded_file = st.file_uploader("Choose an invoice image...", type=["jpg", "jpeg", "png"])
    submit = st.button("Extract Data 🚀")

# 2. MAIN AREA
col1, col2 = st.columns(2)

if uploaded_file is not None:
    # Prepare Image
    image = Image.open(uploaded_file)

    with col1:
        st.subheader("Original Invoice")
        st.image(image, caption="Uploaded Image", use_column_width=True)

    # 3. EXTRACTION LOGIC
    if submit:
        with col2:
            st.subheader("Extracted Details")
            with st.spinner("Analyzing document..."):

                # The Instruction for the AI
                input_prompt = """
                You are an expert in reading invoices. 
                Please look at the uploaded image and extract the following details into a clean JSON format:
                - Invoice Number
                - Date
                - Vendor Name (Company)
                - Total Amount
                - Tax Amount (if visible)

                Just return the JSON. Do not add any extra text or markdown formatting like ```json.
                """

                try:
                    # Get response
                    response_text = get_gemini_response(image, input_prompt)

                    # Clean the response (sometimes AI adds ```json at start)
                    cleaned_text = response_text.replace("```json", "").replace("```", "").strip()

                    # Convert String to Real JSON Data
                    data = json.loads(cleaned_text)

                    # Display as a nice interactive table
                    st.success("✅ Extraction Complete!")
                    st.json(data)

                except Exception as e:
                    st.error(f"Error extracting data: {e}")
                    st.text("Raw Response for debugging:")
                    st.text(response_text)

else:
    # Default State
    st.info("👈 Please upload an invoice image from the sidebar to start.")
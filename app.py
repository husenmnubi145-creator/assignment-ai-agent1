import streamlit as st
import tempfile
import os
from google import genai
from google.genai import types

# 1. Mpangilio wa ukurasa wa Web
st.set_page_config(page_title="Assignment AI Agent", page_icon="🎓", layout="centered")
st.title("🎓 Assignment AI Agent")
st.caption("Pakia notes zako (PDF) pembeni au uliza swali lako moja kwa moja hapa chini.")

# 2. Unganisha na Gemini API
API_KEY = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY)

system_instruction = """
You are an expert university Assignment Assistant.
Always reply in the exact same language used by the user (English if the prompt is in English, Swahili if the prompt is in Swahili).
Provide clear, accurate, well-structured, step-by-step academic answers.
If the question involves programming, mathematics, or engineering, explain the logic clearly before presenting the final solution.
"""

# 3. Sehemu ya Pembeni (Sidebar) ya kupakia PDF
with st.sidebar:
    st.header("📄 Nyaraka za Masomo")
    uploaded_pdf = st.file_uploader("Chagua faili la PDF (Notes/Assignment)", type=["pdf"])

    if uploaded_pdf is not None:
        if "uploaded_file_name" not in st.session_state or st.session_state.uploaded_file_name != uploaded_pdf.name:
            with st.spinner("Inasoma faili lako la PDF..."):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                    tmp_file.write(uploaded_pdf.read())
                    tmp_path = tmp_file.name

                gemini_file = client.files.upload(file=tmp_path)
                st.session_state.gemini_file = gemini_file
                st.session_state.uploaded_file_name = uploaded_pdf.name
                os.remove(tmp_path)
            st.success(f"Imepakiwa: {uploaded_pdf.name}")
    else:
        st.session_state.gemini_file = None
        st.session_state.uploaded_file_name = None

    if st.button("Futa Mazungumzo (Clear Chat)"):
        st.session_state.messages = []
        st.rerun()

# 4. Tunza historia ya mazungumzo kwenye session
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 5. Sehemu ya kuandika swali
if prompt := st.chat_input("Andika swali lako la assignment hapa..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    contents = []
    if st.session_state.get("gemini_file"):
        contents.append(st.session_state.gemini_file)
    contents.append(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Agent anafikiri..."):
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.3
                )
            )
            st.markdown(response.text)
            st.session_state.messages.append({"role": "assistant", "content": response.text})
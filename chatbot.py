
import streamlit as st
import sys

st.set_page_config(page_title="IRCTC AI", page_icon="🚆")

st.title("IRCTC AI - Import Test")

st.write("Python version:", sys.version)

try:
    import google
    st.success("Google package imported successfully")

    from google import genai
    st.success("Google GenAI imported successfully!")

    st.write("GenAI module:", genai.__file__)

except Exception as e:
    st.error(f"Import failed: {type(e).__name__}: {e}")

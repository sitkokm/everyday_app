import streamlit as st
from pathlib import Path
import config

def load_css(path: str):
    full_path = f"{config.STYLES_PATH}/{path}"
    css = Path(full_path).read_text()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
import streamlit as st
from common.config import load_settings

st.set_page_config(page_title="SignalForge Aegis", layout="wide")
st.title("SignalForge Aegis")

settings = load_settings()
st.metric("Autonomy Tier", settings.broker.autonomy_tier)
st.metric("Primary Model", settings.models.primary_reasoner)
st.write("Run state, signals, and experiments will appear here as the packages mature.")

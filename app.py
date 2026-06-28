"""
JARVIS Assistant — Streamlit × n8n Integration
Connects to the n8n Chat Trigger webhook for Weather, Forex, YouTube & News.
"""

import streamlit as st
import requests
import uuid
import time
import re

# ─── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="J.A.R.V.I.S. Assistant",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ─── Load Custom CSS ────────────────────────────────────────────────────────────
def load_css():
    with open("style.css", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

try:
    load_css()
except FileNotFoundError:
    pass  # CSS file not found; continue with defaults

# ─── Configuration ──────────────────────────────────────────────────────────────
# n8n Chat Trigger endpoint format:
#   Production : http://<host>:5678/webhook/<webhookId>/chat
#   Test mode  : http://<host>:5678/webhook-test/<webhookId>/chat

DEFAULT_WEBHOOK_ID = st.secrets.get("N8N_WEBHOOK_ID", "jarvis-chat-trigger-0001")
DEFAULT_BASE_URL   = st.secrets.get("N8N_BASE_URL", "https://satoru115.app.n8n.cloud")

# ─── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div style="text-align:center; padding: 1rem 0;">
            <span style="font-size: 3rem;">🤖</span>
            <h2 style="margin:0; background: linear-gradient(135deg, #00d4ff, #7b2ff7);
                -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                font-family: 'Inter', sans-serif;">J.A.R.V.I.S.</h2>
            <p style="color: #888; font-size: 0.85rem; margin-top: 0.25rem;">
                Just A Rather Very Intelligent System
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()

    n8n_base_url = st.text_input(
        "n8n Base URL",
        value=DEFAULT_BASE_URL,
        help="Base URL of your n8n instance (e.g. http://localhost:5678)",
    )
    webhook_id = st.text_input(
        "Webhook ID",
        value=DEFAULT_WEBHOOK_ID,
        help="The webhookId from your Chat Trigger node.",
    )
    use_test = st.toggle("Use Test Webhook", value=False, help="Toggle between /webhook-test/ and /webhook/")

    webhook_segment = "webhook-test" if use_test else "webhook"
    N8N_CHAT_URL = f"{n8n_base_url.rstrip('/')}/{webhook_segment}/{webhook_id}/chat"

    st.divider()
    st.caption("🔗 Active Endpoint")
    st.code(N8N_CHAT_URL, language="text")

    st.divider()

    st.markdown("#### 🛠️ Available Tools")
    tools = {
        "🌦️ Weather":  "Current weather & 3-day forecast",
        "💱 Forex":     "Live currency conversion",
        "▶️ YouTube":   "Search & find videos",
        "📰 News":      "Latest headlines on any topic",
    }
    for icon_name, desc in tools.items():
        st.markdown(f"**{icon_name}** — {desc}")

    st.divider()
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()


# ─── Session State ──────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())


# ─── Helper: Call n8n Chat Trigger ──────────────────────────────────────────────
def call_jarvis(user_message: str) -> str:
    """
    POST to the n8n Chat Trigger endpoint.
    Expected payload : {"chatInput": "...", "sessionId": "..."}
    Expected response: {"output": "..."} (or {"text": "..."} in some versions)
    """
    payload = {
        "chatInput": user_message,
        "sessionId": st.session_state.session_id,
    }

    try:
        resp = requests.post(
            N8N_CHAT_URL,
            json=payload,
            timeout=120,  # some tool chains take a while
            headers={"Content-Type": "application/json"},
        )
        resp.raise_for_status()
        data = resp.json()

        # n8n chat trigger can return the answer in different keys
        answer = (
            data.get("output")
            or data.get("text")
            or data.get("response")
            or str(data)
        )
        return answer

    except requests.exceptions.ConnectionError:
        return "⚠️ **Connection failed.** Make sure n8n is running and the webhook URL is correct."
    except requests.exceptions.Timeout:
        return "⏳ **Request timed out.** The workflow is taking too long — try again or check n8n logs."
    except requests.exceptions.HTTPError as e:
        return f"🚫 **HTTP Error {e.response.status_code}**: {e.response.text[:300]}"
    except Exception as e:
        return f"❌ **Unexpected error:** {e}"


# ─── Chat Header ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="text-align: center; padding: 1.5rem 0 1rem;">
        <h1 style="margin:0; font-size: 2rem;
            background: linear-gradient(135deg, #00d4ff 0%, #7b2ff7 100%);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
            font-family: 'Inter', sans-serif;">
            J.A.R.V.I.S. Assistant
        </h1>
        <p style="color: #999; font-size: 0.9rem; margin-top: 0.25rem;">
            Powered by n8n · Grok · Open-Meteo · YouTube · NewsAPI · Frankfurter
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── Welcome message ────────────────────────────────────────────────────────────
if not st.session_state.messages:
    st.markdown(
        """
        <div style="background: linear-gradient(135deg, rgba(0,212,255,0.08), rgba(123,47,247,0.08));
                    border: 1px solid rgba(0,212,255,0.15); border-radius: 12px;
                    padding: 1.5rem; margin-bottom: 1rem; text-align: center;">
            <p style="font-size: 1.1rem; margin: 0 0 0.75rem; color: #ccc;">
                👋 Hello! I'm <strong>JARVIS</strong>. Try asking me things like:
            </p>
            <div style="display: flex; flex-wrap: wrap; gap: 0.5rem; justify-content: center;">
                <code style="padding: 6px 12px; border-radius: 8px; font-size: 0.85rem;
                    background: rgba(0,212,255,0.12); color: #00d4ff;">
                    What's the weather in Hyderabad?
                </code>
                <code style="padding: 6px 12px; border-radius: 8px; font-size: 0.85rem;
                    background: rgba(123,47,247,0.12); color: #b07bff;">
                    Convert 100 USD to INR
                </code>
                <code style="padding: 6px 12px; border-radius: 8px; font-size: 0.85rem;
                    background: rgba(0,212,255,0.12); color: #00d4ff;">
                    Find Believer by Imagine Dragons on YouTube
                </code>
                <code style="padding: 6px 12px; border-radius: 8px; font-size: 0.85rem;
                    background: rgba(123,47,247,0.12); color: #b07bff;">
                    Latest AI news
                </code>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ─── Render Chat History ────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    avatar = "🧑‍💻" if msg["role"] == "user" else "🤖"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# ─── Chat Input ─────────────────────────────────────────────────────────────────
if prompt := st.chat_input("Ask JARVIS anything…"):
    # Display user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    # Call n8n and stream the response
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("JARVIS is thinking…"):
            response = call_jarvis(prompt)
        st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})

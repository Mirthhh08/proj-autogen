"""
Streamlit UI for Fible.ai - Real-time Podcast Generation with Llama.
"""
import streamlit as st
import requests
import websocket
import json
import threading
import time
from typing import Dict, Any, List, Optional
from datetime import datetime

# Configure Streamlit page
st.set_page_config(
    page_title="Fible.ai - AI Podcast Generator (Llama Edition)",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .podcast-message {
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 10px;
        border-left: 4px solid;
    }
    .host-message {
        background-color: #e3f2fd;
        border-left-color: #1976d2;
    }
    .guest-message {
        background-color: #f3e5f5;
        border-left-color: #7b1fa2;
    }
    .status-message {
        background-color: #fff3e0;
        border-left-color: #f57c00;
        font-style: italic;
    }
    .conversation-container {
        max-height: 600px;
        overflow-y: auto;
        padding: 1rem;
        background-color: #fafafa;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []

if 'conversation_id' not in st.session_state:
    st.session_state.conversation_id = None

if 'is_generating' not in st.session_state:
    st.session_state.is_generating = False

if 'ws_connection' not in st.session_state:
    st.session_state.ws_connection = None

# Configuration
API_BASE_URL = "http://localhost:8000"
WS_URL = "ws://localhost:8000/ws/podcast"


def make_api_request(endpoint: str, method: str = "GET", data: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
    """Make API request to the FastAPI backend."""

    try:
        url = f"{API_BASE_URL}{endpoint}"

        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        else:
            st.error(f"Unsupported HTTP method: {method}")
            return None

        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None

    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to Fible.ai backend. Make sure the FastAPI server is running on port 8000.")
        return None
    except Exception as e:
        st.error(f"Request error: {str(e)}")
        return None


def add_message_to_history(speaker: str, content: str, timestamp: str = None):
    """Add a message to the conversation history."""

    if timestamp is None:
        timestamp = datetime.now().strftime("%H:%M:%S")

    st.session_state.conversation_history.append({
        "speaker": speaker,
        "content": content,
        "timestamp": timestamp
    })


def display_conversation():
    """Display the conversation history."""

    if not st.session_state.conversation_history:
        st.info("🎙️ Conversation will appear here once started...")
        return

    st.markdown('<div class="conversation-container">', unsafe_allow_html=True)

    for message in st.session_state.conversation_history:
        speaker = message["speaker"]
        content = message["content"]
        timestamp = message["timestamp"]

        if speaker == "Host":
            css_class = "host-message"
            emoji = "🎤"
        elif speaker == "Guest":
            css_class = "guest-message"
            emoji = "👤"
        else:
            css_class = "status-message"
            emoji = "ℹ️"

        st.markdown(f"""
        <div class="podcast-message {css_class}">
            <strong>{emoji} {speaker}</strong> <small>({timestamp})</small><br>
            {content}
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def handle_websocket_message(ws, message):
    """Handle incoming WebSocket messages."""

    try:
        data = json.loads(message)
        message_type = data.get("type")

        if message_type == "message":
            speaker = data.get("speaker", "Unknown")
            content = data.get("content", "")
            timestamp = datetime.now().strftime("%H:%M:%S")

            add_message_to_history(speaker, content, timestamp)
            st.rerun()

        elif message_type == "status":
            status_msg = data.get("message", "Processing...")
            add_message_to_history("System", status_msg)
            st.rerun()

        elif message_type == "conversation_started":
            st.session_state.conversation_id = data.get("conversation_id")
            add_message_to_history("System", "🎬 Podcast conversation started!")
            st.rerun()

        elif message_type == "conversation_ended":
            add_message_to_history("System", "✅ Podcast conversation completed!")
            st.session_state.is_generating = False
            st.rerun()

        elif message_type == "conversation_error":
            error_msg = data.get("error", "Unknown error")
            add_message_to_history("System", f"❌ Error: {error_msg}")
            st.session_state.is_generating = False
            st.rerun()

    except Exception as e:
        st.error(f"Error processing WebSocket message: {str(e)}")


def connect_websocket(context: str):
    """Connect to WebSocket and start podcast generation."""

    def on_message(ws, message):
        handle_websocket_message(ws, message)

    def on_error(ws, error):
        st.error(f"WebSocket error: {str(error)}")
        st.session_state.is_generating = False

    def on_close(ws, close_status_code, close_msg):
        st.session_state.is_generating = False

    def on_open(ws):
        start_message = {
            "type": "start_podcast",
            "context": context
        }
        ws.send(json.dumps(start_message))

    try:
        ws = websocket.WebSocketApp(
            WS_URL,
            on_open=on_open,
            on_message=on_message,
            on_error=on_error,
            on_close=on_close
        )

        st.session_state.ws_connection = ws

        ws_thread = threading.Thread(target=ws.run_forever)
        ws_thread.daemon = True
        ws_thread.start()

        return True

    except Exception as e:
        st.error(f"Failed to connect WebSocket: {str(e)}")
        return False


def main():
    """Main Streamlit application."""

    # Header
    st.markdown('<h1 class="main-header">🎙️ Fible.ai</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">AI-Powered Real-time Podcast Generation (Llama Edition)</p>', unsafe_allow_html=True)

    # Check backend status
    health = make_api_request("/health")

    if health:
        if health.get("ollama_available"):
            st.success("✅ Ollama is running and ready!")
        else:
            st.error("❌ Ollama is not available. Please start Ollama and ensure a model is downloaded.")
            st.info("Run: `ollama pull llama3.2:3b` to download the default model.")

    # Sidebar
    with st.sidebar:
        st.header("📝 Podcast Configuration")

        # Context input
        context = st.text_area(
            "Podcast Topic/Context",
            height=150,
            placeholder="Enter the topic or context for your podcast conversation. For example: 'The future of artificial intelligence and its impact on society'",
            help="Provide a clear topic that both AI agents will discuss."
        )

        st.header("🎮 Controls")

        # Generate button
        if st.button("🎬 Generate Podcast", type="primary", disabled=st.session_state.is_generating):
            if not context.strip():
                st.error("Please enter a topic or context for the podcast!")
            else:
                st.session_state.conversation_history = []
                st.session_state.is_generating = True

                success = connect_websocket(context.strip())

                if not success:
                    st.warning("WebSocket connection failed. Using REST API fallback...")

                    response = make_api_request(
                        "/api/v1/podcast/create",
                        method="POST",
                        data={"context": context.strip()}
                    )

                    if response and response.get("success"):
                        st.session_state.conversation_id = response.get("conversation_id")
                        st.success("Podcast generation started!")
                        add_message_to_history("System", "🎬 Podcast generation started via API")
                    else:
                        st.session_state.is_generating = False

        # Clear button
        if st.button("🗑️ Clear Conversation"):
            st.session_state.conversation_history = []
            st.session_state.conversation_id = None
            st.rerun()

        st.header("📊 Status")

        if st.session_state.is_generating:
            st.success("🔴 Generating...")
        else:
            st.info("⚪ Idle")

        if st.session_state.conversation_id:
            st.info(f"Conversation ID: {st.session_state.conversation_id[:8]}...")

        # Connection status
        if health:
            if health.get("status") == "healthy":
                st.success("✅ Backend Connected")
            else:
                st.warning("⚠️ Backend Degraded")
                st.caption(f"Ollama: {'✅' if health.get('ollama_available') else '❌'}")
        else:
            st.error("❌ Backend Disconnected")

    # Main content area
    col1, col2 = st.columns([3, 1])

    with col1:
        st.header("💬 Live Conversation")
        display_conversation()

    with col2:
        st.header("📈 Statistics")

        stats = make_api_request("/api/v1/podcast/stats")
        if stats:
            st.metric("Active Conversations", stats.get("active_conversations", 0))
            st.metric("Total Connections", stats.get("total_connections", 0))
            st.metric("Active Sessions", stats.get("active_sessions", 0))

        if st.session_state.conversation_history:
            total_messages = len(st.session_state.conversation_history)
            host_messages = len([m for m in st.session_state.conversation_history if m["speaker"] == "Host"])
            guest_messages = len([m for m in st.session_state.conversation_history if m["speaker"] == "Guest"])

            st.subheader("Current Conversation")
            st.metric("Total Messages", total_messages)
            st.metric("Host Messages", host_messages)
            st.metric("Guest Messages", guest_messages)

    # Footer
    st.markdown("---")
    st.markdown(
        '<p style="text-align: center; color: #888;">Built with ❤️ using FastAPI, Llama models, and Streamlit</p>',
        unsafe_allow_html=True
    )

    # Auto-refresh when generating
    if st.session_state.is_generating:
        time.sleep(2)
        st.rerun()


if __name__ == "__main__":
    main()

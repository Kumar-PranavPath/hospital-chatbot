
import streamlit as st
import html
from chatbot import chatbot_response

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Hospital Assistant",
    page_icon=None,
    layout="centered",
    initial_sidebar_state="collapsed"
)

# --------------------------------------------------
# DARK THEME STYLING
# --------------------------------------------------

st.markdown("""
<style>

/* Main application */
.stApp,
[data-testid="stAppViewContainer"] {
    background-color: #212121 !important;
    color: #ECECEC !important;
}

.block-container {
    max-width: 850px;
    padding-top: 2rem;
    padding-bottom: 7rem;
}

/* Hide Streamlit decoration */
#MainMenu,
footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

/* Header */
.header {
    background: #2B2B2B;
    border: 1px solid #3A3A3A;
    border-radius: 14px;
    padding: 24px 28px;
    margin-bottom: 32px;
}

.header-label {
    color: #A3A3A3;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin-bottom: 9px;
}

.header-title {
    color: #F5F5F5;
    font-size: 28px;
    font-weight: 700;
    margin: 0;
}

.header-subtitle {
    color: #A3A3A3;
    font-size: 13px;
    margin-top: 8px;
}

/* Conversation */
.chat-area {
    max-width: 760px;
    margin: 0 auto;
}

/* Message rows */
.message-row {
    display: flex;
    width: 100%;
    margin-bottom: 18px;
}

.assistant-row {
    justify-content: flex-start;
}

.user-row {
    justify-content: flex-end;
}

/* Both message bubbles share the same appearance */
.message-bubble {
    max-width: 75%;
    padding: 13px 17px;
    background: #303030;
    color: #ECECEC;
    border: 1px solid #3C3C3C;
    border-radius: 17px;
    font-size: 14px;
    line-height: 1.65;
    overflow-wrap: anywhere;
    white-space: normal;
}

/* Consistent shape for both sides */
.assistant-bubble,
.user-bubble {
    border-radius: 17px;
}

/* Input area */
[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {
    background: #212121 !important;
    box-shadow: none !important;
    border: none !important;
}

[data-testid="stBottomBlockContainer"] {
    max-width: 850px;
    margin: 0 auto;
    padding-top: 12px !important;
}

/* Input container */
[data-testid="stChatInput"] {
    background: #303030 !important;
    border: 1px solid #414141 !important;
    border-radius: 15px !important;
    box-shadow: none !important;
    outline: none !important;
}

/* Remove coloured focus lines */
[data-testid="stChatInput"]:focus-within {
    border: 1px solid #414141 !important;
    box-shadow: none !important;
    outline: none !important;
}

/* Text input */
[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: #ECECEC !important;
    font-size: 14px !important;
    caret-color: #ECECEC !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #999999 !important;
}

/* Send button */
[data-testid="stChatInput"] button {
    background: #454545 !important;
    border: none !important;
    border-radius: 10px !important;
    box-shadow: none !important;
}

[data-testid="stChatInput"] button:hover {
    background: #555555 !important;
}

[data-testid="stChatInput"] button svg {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}

/* Footer */
.footer {
    text-align: center;
    color: #777777;
    font-size: 11px;
    padding: 20px 0;
}

/* Mobile */
@media (max-width: 600px) {
    .block-container {
        padding: 1rem 0.8rem 7rem;
    }

    .header {
        padding: 20px;
    }

    .header-title {
        font-size: 24px;
    }

    .message-bubble {
        max-width: 85%;
        font-size: 14px;
    }
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="header">
    <div class="header-label">PATIENT SUPPORT PORTAL</div>
    <div class="header-title">Hospital Assistant</div>
    <div class="header-subtitle">
        Your digital assistant for hospital information
        and appointment management.
    </div>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# INITIALIZE CHAT HISTORY
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Welcome to Hospital Assistant.\n\n"
                "I can help you with hospital information, "
                "doctor availability, appointment booking, "
                "and appointment cancellation.\n\n"
                "How may I assist you today?"
            )
        }
    ]


# --------------------------------------------------
# DISPLAY MESSAGES
# --------------------------------------------------

st.markdown(
    '<div class="chat-area">',
    unsafe_allow_html=True
)

for message in st.session_state.messages:

    role = message["role"]
    content = html.escape(str(message["content"]))

    # Preserve line breaks
    content = content.replace("\n", "<br>")

    if role == "user":
        row_class = "user-row"
        bubble_class = "user-bubble"
    else:
        row_class = "assistant-row"
        bubble_class = "assistant-bubble"

    st.markdown(
        f"""
        <div class="message-row {row_class}">
            <div class="message-bubble {bubble_class}">
                {content}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("</div>", unsafe_allow_html=True)



# --------------------------------------------------
# USER INPUT AND EXIT HANDLING
# --------------------------------------------------

if st.session_state.get("chat_ended", False):

    st.info("Your conversation has ended.")

    if st.button("Start New Conversation"):
        # Clear all conversation and chatbot states
        st.session_state.clear()
        st.rerun()

else:

    user_input = st.chat_input("Message Hospital Assistant...")

    if user_input:

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        # Commands to end the conversation
        exit_commands = {
            "exit",
            "quit",
            "bye",
            "goodbye",
            "end chat",
            "stop"
        }

        if user_input.strip().lower() in exit_commands:

            response = (
                "Your conversation has ended. "
                "Thank you for using Hospital Assistant. "
                "Have a good day!"
            )

            st.session_state.chat_ended = True

        else:

            try:
                response = chatbot_response(
                    user_input,
                    st.session_state
                )

                response = str(response)

            except Exception as error:
                st.error(
                    "Something went wrong while processing your message."
                )
                st.exception(error)
                st.stop()

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="footer">
    Hospital Assistant | Patient Support Portal
</div>
""", unsafe_allow_html=True)

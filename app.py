import streamlit as st
import agent
import json
import speech_recognition as sr
import time

st.set_page_config(page_title="Dynamics 365 Agent", page_icon="🤖")

st.title("Dynamics 365 Deal Intake Agent")

# Sidebar for Config
with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input("OpenAI API Key (Optional)", type="password")
    st.info("If no API key is provided, the agent runs in 'Mock Mode' (Test Scenario).")

# Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Voice Input Functionality
def transcribe_speech():
    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            with st.spinner("Listening..."):
                audio = r.listen(source, timeout=5)
                text = r.recognize_google(audio)
                return text
    except sr.RequestError:
        return "API unavailable"
    except sr.UnknownValueError:
        return "Unable to recognize speech"
    except Exception as e:
        return f"Error: {e}"

# Input Area
col1, col2 = st.columns([6, 1])

with col1:
    user_input = st.chat_input("Describe the deal...")

with col2:
    if st.button("🎤", help="Record Voice Command"):
        # This requires PyAudio/PortAudio which might be tricky in some environments
        # Fallback or strict error handling is needed
        try:
            voice_text = transcribe_speech()
            if voice_text and "Error" not in voice_text:
                user_input = voice_text
                st.success(f"Heard: {voice_text}")
            else:
                st.error(f"Voice Error: {voice_text}")
        except Exception as e:
             st.error("Microphone access failed. Ensure PyAudio is installed.")

if user_input:
    # User Message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Agent Processing
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        message_placeholder.markdown("Thinking...")
        
        try:
            # Call Agent Logic
            response_json, logs = agent.process_request(user_input, api_key)
            
            # Format Output
            final_msg = response_json.get("final_confirmation_message", "Action completed.")
            
            # Display Plan Details
            with st.expander("View Action Plan & Logs"):
                st.json(response_json)
                st.code("\n".join(logs))
            
            message_placeholder.markdown(final_msg)
            
            st.session_state.messages.append({"role": "assistant", "content": final_msg})
            
        except Exception as e:
            error_msg = f"An error occurred: {str(e)}"
            message_placeholder.error(error_msg)

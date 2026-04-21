# Dynamics 365 Deal Intake Agent

This is a Python-based agent that automates deal entry into Microsoft Dynamics 365.

## Prerequisites

- Python 3.8+
- Microsoft Dynamics 365 Account

## Setup

1.  **Install Dependencies**:
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    playwright install chromium
    ```

2.  **Configure Credentials**:
    - The agent looks for a `credentials.enc` file.
    - For this demo, modify `tools.py` to use your real credentials or implement the decryption logic.
    - Alternatively, set environment variables or edit `agent.py` directly for testing (not recommended for production).

## Usage

1.  **Run the Chat Interface (Recommended)**:
    ```bash
    source .venv/bin/activate
    streamlit run app.py
    ```
    - Opens a web interface for Text and Voice interaction.
    - Supports "Mock Mode" by default. Enter an OpenAI API Key in the sidebar to enable real intelligence (feature placeholder).

2.  **Run the Agent via CLI**:
    ```bash
    source .venv/bin/activate
    python agent.py
    ```

2.  **Customizing Input**:
    - The agent currently mocks 2 scenarios:
      1. **"Create deal..."**: Runs the 'Acme' creation flow.
      2. **"Close deal..."**: Runs the 'Close as Won' flow.
    - To use a real LLM, you would need to integrate with an API (e.g., OpenAI, Azure OpenAI) and pass the `system_prompt.md` and user input to it.

## Files

- `agent.py`: Main entry point. Defines the flow and mock LLM response.
- `tools.py`: Implements the Playwright automation for Dynamics 365.
- `system_prompt.md`: The prompt used to instruct the LLM (or the agent logic).
- `credentials.enc`: Placeholder for encrypted credentials.

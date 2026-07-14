# Autonomous Gmail Assistant

An intelligent, autonomous email agent that monitors your Gmail inbox, filters out clutter, and drafts professional replies using a Large Language Model (LLM).

## 🚀 Features

- **Continuous Polling**: 
Monitors your inbox every 30 seconds for new unread messages.
- **Intelligent Triage**: 
Automatically skips newsletters, marketing, OTPs, receipts, and system notifications.
- **Autonomous Drafting**:
    - **No Hallucinations**: 
    Never invents facts or uses placeholders (e.g., `[insert date]`).
    - **Context Aware**: 
    Only uses information explicitly provided in the email thread.
    - **Professional Persona**: 
    Signed as "abinash" with a concise, polite tone.
- **Robustness**: 
Automatic re-authentication and error handling to ensure 24/7 operation.

## 🛠️ Tech Stack

- **Python 3.14+**
- **Gmail API**: For reading and sending emails.
- **Groq (llama-3.3-70b-versatile)**: For high-speed, intelligent triage and drafting.
- **LangChain**: For LLM orchestration.

## 📋 Prerequisites

1. **Google Cloud Project**:
    - Enable the **Gmail API**.
    - Create an **OAuth 2.0 Client ID** (Desktop Application).
    - Download the `credentials.json` file and place it in the root directory.
2. **Groq API Key**:
    - Get an API key from [Groq Console](https://console.groq.com/).

## ⚙️ Setup

1. **Clone the repository**:
   ```bash
   git clone <repo-url>
   cd gmail_agent
   ```

2. **Set up a virtual environment**:
   ```bash
   python -m venv agent
   On Linux/MacOS : source agent/bin/activate  
   On Windows : agent\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: Ensure you have `google-auth-oauthlib`, `google-api-python-client`, `langchain-groq`, and `python-dotenv` installed.)*

4. **Configure Environment Variables**:
   Create a `.env` file in the root directory:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

## 🚀 Running the Agent

```bash
python main.py
```

- On the first run, a browser window will open for Google authentication.
- A `token.pickle` file will be created to save your session.
- The agent will start polling the inbox. Press `Ctrl+C` to stop.

## 📂 File Structure

- `main.py`: The main loop and orchestrator.
- `llm.py`: Triage logic and prompt engineering for email drafting.
- `gmail_auth.py`: OAuth2 authentication and service initialization.
- `gmail_utils.py`: Gmail API wrappers for fetching, sending, and marking emails.
- `gmail_auth.py`: OAuth2 authentication logic.

## 🛡️ Triage Rules

The agent is trained to **SKIP**:
- Newsletters & Marketing
- System Notifications & OTPs
- Receipts & Order Confirmations
- Automated status reports

It will **REPLY** to:
- Direct questions
- Requests for information or action
- Customer or business inquiries

## 📝 License
MIT

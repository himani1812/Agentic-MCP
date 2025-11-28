# 🧠 Agentic MCP: Calculator, Drawing, and Email Agent

This project demonstrates an **Agentic workflow** using the **MCP (Multi-Tool Communication Protocol)**. The agent, powered by the **Gemini model**, is capable of solving complex, multi-step problems by sequentially calling various local tools, including mathematical functions, image drawing, and sending emails via the Gmail API.

## 🚀 Key Components

1.  **`talk2mcp.py`**: The local server that defines and hosts the available tools (Calculator, Drawing, Email).
2.  **`agent.py`**: The client that connects to the MCP server, queries the Gemini model for the next action, and executes the tool calls suggested by the model.
3.  **Gmail API Integration**: Enables the agent to send real emails, requiring **OAuth 2.0 configuration**.

-----

## 🛠️ Setup and Installation

### 1\. Project Structure

Ensure your project directory is organized as follows. The files marked with `*` are generated during the setup process.

````
agentic-mcp/
├── .env
├── talk2mcp.py
├── agent.py
├── credentials.json
└── token.pickle* ```

### 2. Dependencies

Install all necessary Python packages using the following command. You may need to create a `requirements.txt` file first.

```bash
pip install google-genai google-api-python-client google-auth-oauthlib google-auth-httplib2 python-dotenv Pillow
````

### 3\. API Key Configuration

Create a file named **`.env`** in your project root and add your Gemini API key:

```ini
# .env file
GEMINI_API_KEY="YOUR_GEMINI_API_KEY_HERE"
```

-----

## 📧 Gmail API Configuration (Crucial for `send_email`)

The `send_email` tool relies on a global `service` object, which is created by authenticating your Python script using **Google OAuth 2.0**.

### A. Google Cloud Console Setup

1.  **Create/Select a Project:** Go to the [Google Cloud Console](https://console.cloud.google.com/) and create a project.
2.  **Enable API:** In the **APIs & Services \> Library**, search for and **Enable the Gmail API**.
3.  **Configure OAuth Consent Screen:**
      * Set the **User Type** (e.g., **External**).
      * In the **Scopes** section, add the following scope, which is sufficient for sending emails:
        `https://www.googleapis.com/auth/gmail.send`
4.  **Create Credentials:**
      * Go to **APIs & Services \> Credentials**.
      * Click **+ Create Credentials** and choose **OAuth client ID**.
      * For **Application type**, select **Desktop app**.
      * Click **Download JSON** and **rename the file to `credentials.json`**. Place this file in your project root directory.

### B. Initial Authentication Run

The `service` object is initialized in your `talk2mcp.py` file. You must run the server once to complete the required interactive authentication flow.

1.  **Run the Server:**
    ```bash
    python talk2mcp.py
    ```
2.  **Browser Login:** A web browser window will automatically open, prompting you to log in with your Google account and grant the application permission to send emails.
3.  **Token Generation:** After successful authorization, a file named **`token.pickle`** will be generated. This file stores the credentials and allows your script to authenticate automatically on future runs.

If you see the output `Gmail API service authenticated successfully.`, the `service` object is globally defined, and the `send_email` tool is ready to use.

-----

## 🏃 Running the Agent

The agent execution requires running the MCP server and the Agent client concurrently. The `agent.py` script automatically manages the `talk2mcp.py` process via `stdio_client`.

### 1\. Start the Agent Client

Execute the main script:

```bash
python agent.py
```

### 2\. Example Multi-Step Query

The agent is instructed to chain the tools. The example query is set in `agent.py` to:

1.  Call `draw_image_with_text` to create an image.
2.  Call `send_email` to report the completion of the task.

The agent will operate in a loop, generating one function call per iteration until the final answer is reached.

### 3\. Verification

  * **Image Output:** An image file (e.g., `final_drawing.png`) will be saved in your project root.
  * **Email Output:** Check the inbox of the email address specified in the query (`report@example.com` in the example). A message with the subject "Agent Task: Drawing Completion" should be present.

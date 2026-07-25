# Simple Pydantic AI Agent

This is a simple conversational agent built with [Pydantic AI](https://pydantic.dev) and [Gradio](https://gradio.app/). 
It uses OpenAI's `gpt-5-mini` model and is configured to answer in a short and concise manner.

## Setup Instructions

### 1. Create a Virtual Environment (Recommended)
It is best practice to use a virtual environment for Python projects.

```bash
python -m venv venv

# On Windows (Command Prompt):
venv\Scripts\activate

# On Windows (PowerShell):
.\venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

### 2. Install Dependencies
Install all required packages from `requirements.txt`.

```bash
pip install -r requirements.txt
```

### 3. Add Your API Key
Open the `.env` file and replace `your_openai_api_key_here` with your actual OpenAI API key.

```text
OPENAI_API_KEY=sk-proj-xxxx...
```

### 4. Run the Application
Start the Gradio frontend by running the following command:

```bash
python app.py
```

### 5. Open the Web Interface
Once running, Gradio will provide a local URL (usually `http://127.0.0.1:7860`). Open that URL in your web browser to start chatting with your agent!

# Deep Research Agent

A multi-agent AI system built with [Pydantic AI](https://pydantic.dev) and [Gradio](https://gradio.app/). This project takes a stock ticker (e.g., `NVDA`) or a free-text query and performs structured, parallelized web research using DuckDuckGo to synthesize a comprehensive, citation-backed report.

## Architecture

The system utilizes a 3-stage multi-agent orchestration pipeline:

1. **Discovery Agent**: 
   - Detects user intent and resolves the entity's full name and context.
   - Generates 3-4 distinct, non-overlapping research angles (e.g., "SWOT analysis", "latest quarterly results").
2. **Deep Dive Agent (Parallelized)**: 
   - Takes each research angle and independently searches the web using the `duckduckgo_search_tool`.
   - Extracts hard facts, figures, risks, and forward-looking milestones, ensuring every claim is tied to a source URL and title.
   - *These agents run asynchronously in parallel*, drastically reducing research time.
3. **Synthesis Agent**: 
   - Aggregates the structured outputs from all Deep Dive Agents.
   - Synthesizes the data into a polished Markdown report including an Executive Summary, Evidence Bullets, Risks/Uncertainties, and a "What to watch" list.

## Features
- **Strict Structured Outputs**: Leverages Pydantic `BaseModel`s (`DiscoveryResult`, `ExtractedFact`, `DeepDiveResult`) to ensure LLM outputs are reliably structured.
- **Parallel Async Execution**: Uses `asyncio.gather` to perform deep web research concurrently.
- **Interactive UI**: Gradio web interface with a real-time progress bar tracking the multi-step orchestration.

## Setup Instructions

### 1. Create a Virtual Environment (Recommended)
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
Install all required packages from `requirements.txt`, which includes the duckduckgo search tool extension.

```bash
pip install -r requirements.txt
```

### 3. Add Your API Key
Open the `.env` file and replace `your_openai_api_key_here` with your actual OpenAI API key. The agent defaults to using OpenAI's models (e.g., `gpt-5-mini` or equivalent).

```text
OPENAI_API_KEY=sk-proj-xxxx...
```

### 4. Run the Application
Start the Gradio frontend by running the following command:

```bash
python app.py
```

### 5. Open the Web Interface
Once running, Gradio will provide a local URL (usually `http://127.0.0.1:7860`). Open that URL in your web browser. Enter a stock ticker or company name to begin deep research!
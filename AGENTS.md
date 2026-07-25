# Deep Research Agent

A single-file Python app (`app.py`) built with [Gradio](https://gradio.app/) and
[Pydantic AI](https://ai.pydantic.dev/). It runs a multi-step, parallel web-research
workflow (discovery → parallel deep dives → synthesis) using OpenAI models and the
DuckDuckGo search tool, exposed through a Gradio `ChatInterface`.

## Cursor Cloud specific instructions

- Dependencies are installed into a local virtualenv at `venv/` (created by the update
  script). Run everything through `./venv/bin/python` / `./venv/bin/pip`.
- `OPENAI_API_KEY` is **required at import time**, not just at request time: `app.py`
  constructs the Pydantic AI `Agent` objects at module load, so `python app.py` fails
  immediately with a `UserError` if the key is unset. Set it in the environment (Secrets)
  before running or testing anything.
- The DuckDuckGo tool depends on the `ddgs` package, which the bare `pydantic-ai`
  requirement does not pull in. It is listed in `requirements.txt` and also installed by
  the update script.
- Run the app in dev mode with `./venv/bin/python app.py`. It serves on
  `http://127.0.0.1:7860`. Set `GRADIO_SERVER_NAME=0.0.0.0` to expose it on all
  interfaces. Gradio does not hot-reload by default; restart the process after edits (or
  use `gradio app.py` for auto-reload).
- There is no test suite and no linter configured in this repo (no `pytest`, `ruff`,
  `flake8`, or config files). "Running tests/lint" currently amounts to import/launch
  smoke checks.
- A real end-to-end research query makes live OpenAI API calls and outbound DuckDuckGo
  web requests, so it needs both a valid `OPENAI_API_KEY` and network egress.

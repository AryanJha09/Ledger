
## System Requirements
- Python 3.11+
- macOS / Linux (Windows supported but not primary target)
- [Ollama](https://ollama.com) with the models listed in `README.md`, for the real-model experiments

## Core Python Dependencies
- langgraph
- pydantic
- numpy
- pandas
- tqdm
- loguru

## Analysis & Experimentation
- scipy
- scikit-learn
- matplotlib
- seaborn

## Development & Utilities
- python-dotenv
- typing-extensions

## Notes
- No external (cloud) LLM APIs are required; models run locally through Ollama.
- A mock agent (`agents/mock_agent.py`) is included for pipeline testing only. Reported results come from the real models.
- Exact versions may be pinned in `requirements.txt` or `pyproject.toml` as the project stabilizes.

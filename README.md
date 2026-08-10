# Smolagents Multi-Agent Consulting Assistant

A multi-agent system built with HuggingFace's smolagents framework. A manager agent orchestrates two specialized sub-agents — one for internal knowledge base retrieval and one for live web search — using a manager/worker pattern with a Gradio UI frontend.

Built as part of an applied AI engineering curriculum and extended for portfolio use.

---

## What It Does

- **Manager agent** receives user queries and decides which sub-agent to route to
- **RAG agent** searches internal PDF documents using keyword-based retrieval — for questions about services, pricing, and company information
- **Web agent** searches the internet via DuckDuckGo — for current external information not in company documents
- **Gradio UI** provides an interactive chat interface, no frontend code required

---

## Architecture

```
User Query
    │
    ▼
Manager Agent (gpt-4o-mini)
    ├── rag_agent → get_information() → knowledge_base/ PDFs
    └── web_agent → DuckDuckGoSearchTool() → Live web search
```

**Key decisions:**
- `ToolCallingAgent` over `CodeAgent` — controlled, predictable tool calls vs arbitrary code execution
- `max_steps` defined on every agent — constrains autonomy, prevents runaway loops
- Manager agent has no direct tool access — pure orchestration, enforces clean separation of concerns
- RAG agent description instructs manager to always try internal knowledge first before going to the web
- Custom `get_information` tool with stop-word filtering — lightweight retrieval without a vector DB dependency

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent Framework | HuggingFace smolagents |
| LLM | OpenAI GPT-4o-mini via OpenAIServerModel |
| Web Search | DuckDuckGoSearchTool (built-in) |
| PDF Retrieval | pypdf + custom keyword scoring |
| Frontend | Gradio (GradioUI) |
| Multi-Agent Pattern | Manager / Worker |

---

## Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/stephon189/smolagents-multi-agent.git
cd smolagents-multi-agent
```

### 2. Create and activate a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set your OpenAI API key
```bash
# Windows (Command Prompt)
set OPENAI_API_KEY=your_key_here

# Mac/Linux
export OPENAI_API_KEY=your_key_here
```

### 5. Add your documents
Place PDF files into the `knowledge_base/` folder. See `knowledge_base/README.md` for details.

### 6. Run the agent
```bash
python app.py
```

The Gradio UI will launch at `http://localhost:7860`

---

## Project Structure

```
smolagents-multi-agent/
├── app.py                      # Main agent logic and orchestration
├── tools/
│   ├── __init__.py
│   └── final_answer.py         # Custom FinalAnswerTool
├── knowledge_base/
│   └── README.md               # Add your PDFs here
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## How It Compares to the LlamaIndex RAG Agent

This project and the [LlamaIndex RAG Agent](https://github.com/stephon189/llamaindex-rag-agent) solve a similar problem with different approaches:

| | LlamaIndex Agent | Smolagents Multi-Agent |
|---|---|---|
| Framework | LlamaIndex | HuggingFace smolagents |
| Retrieval | ChromaDB + embeddings | Keyword scoring over PDFs |
| Agent pattern | Single agent + tools | Manager / worker multi-agent |
| External search | No | Yes (DuckDuckGo) |
| Frontend | Terminal output | Gradio UI |
| Memory | Context object (stateful) | Stateless per session |

---

## Author

**Stephon Lewis** — AI Implementation Consultant | Identity & Access Management  
[stephonlewis.dev](https://stephonlewis.dev) · [LinkedIn](https://linkedin.com/in/stephonalewis) · [GitHub](https://github.com/stephon189)

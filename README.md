# MCP Chat

MCP Chat is a command-line interface application that enables interactive chat capabilities with AI models through the Anthropic API. The application supports document retrieval, command-based prompts, and extensible tool integrations via the MCP (Model Control Protocol) architecture.

## Prerequisites

- Python 3.9+
- Anthropic API Key

## Setup

### Step 1: Configure the environment variables

1. Create or edit the `.env` file in the project root and verify that the following variables are set correctly:

```
ANTHROPIC_API_KEY=""  # Enter your Anthropic API secret key
```

### Step 2: Install dependencies

#### Option 1: Setup with uv (Recommended)

[uv](https://github.com/astral-sh/uv) is a fast Python package installer and resolver.

1. Install uv, if not already installed:

```bash
pip install uv
```

2. Create and activate a virtual environment:

```bash
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:

```bash
uv pip install -e .
```

4. Run the project

```bash
uv run main.py
```

#### Option 2: Setup without uv

1. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install anthropic python-dotenv prompt-toolkit "mcp[cli]==1.8.0"
```

3. Run the project

```bash
python main.py
```

## Switching from Claude (Anthropic) to Ollama (remote)

Right now this codebase is Claude-specific (`core/claude.py` and direct Anthropic types in chat layers). To switch to Ollama remote models, make these changes:

1. Add an Ollama client service (new file like `core/ollama.py`) that mirrors the methods used by `Chat`:
   - `chat(...)`
   - `add_user_message(...)`
   - `add_assistant_message(...)`
   - `text_from_message(...)`
2. Refactor `core/chat.py` and `core/cli_chat.py` to depend on a provider-agnostic protocol/interface instead of importing Anthropic-only classes.
3. Update `main.py` to select provider via env vars (e.g., `LLM_PROVIDER=anthropic|ollama`).
4. Add Ollama env vars to `.env` docs:

```bash
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://<ollama-host>:11434
OLLAMA_MODEL=llama3.1:8b
# Optional if your remote gateway requires auth:
OLLAMA_API_KEY=
```

5. If using the OpenAI-compatible endpoint (`/v1/chat/completions`), add the OpenAI SDK dependency and point `base_url` to your Ollama server.
6. Map tool-call format:
   - Anthropic tool blocks (`tool_use`) differ from OpenAI/Ollama tool calls (`tool_calls`).
   - Update `ToolManager.execute_tool_requests(...)` integration so provider outputs are normalized before execution.
7. Keep MCP client code unchanged (`mcp_client.py` / `mcp_server.py`), since only the LLM transport/provider needs swapping.

### Minimal migration strategy

- First, introduce a small abstraction layer (`LLMService`) and adapt `Claude` to it.
- Then add `OllamaService` implementing the same interface.
- Finally switch selection in `main.py` by environment variable.

This lets you keep all CLI behavior and MCP tool plumbing while only replacing model provider logic.

## Usage

### Basic Interaction

Simply type your message and press Enter to chat with the model.

### Document Retrieval

Use the @ symbol followed by a document ID to include document content in your query:

```
> Tell me about @deposition.md
```

### Commands

Use the / prefix to execute commands defined in the MCP server:

```
> /summarize deposition.md
```

Commands will auto-complete when you press Tab.

## Development

### Adding New Documents

Edit the `mcp_server.py` file to add new documents to the `docs` dictionary.

### Implementing MCP Features

To fully implement the MCP features:

1. Complete the TODOs in `mcp_server.py`
2. Implement the missing functionality in `mcp_client.py`

### Linting and Typing Check

There are no lint or type checks implemented.

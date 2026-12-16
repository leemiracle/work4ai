<!-- source: DeepWiki mcp.deepwiki.com · repo abi/screenshot-to-code · page 7 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [frontend/package.json](frontend/package.json)
- [frontend/src/lib/stacks.ts](frontend/src/lib/stacks.ts)
- [frontend/vite.config.ts](frontend/vite.config.ts)
- [frontend/yarn.lock](frontend/yarn.lock)

</details>



This guide provides practical instructions for developers working on the Screenshot-to-Code codebase. It covers essential workflows including development environment setup, testing procedures, configuration management, and common extension patterns.

For detailed subsystem documentation, see:
- **Development Setup** (page 7.1): Complete installation and tooling setup
- **Testing** (page 7.2): Test execution and writing test cases
- **Configuration and Environment** (page 7.3): Environment variables and feature flags

## Quick Start

### Minimal Setup

**Backend:**
```bash
cd backend
echo "OPENAI_API_KEY=sk-your-key" > .env
poetry install
poetry shell
poetry run uvicorn main:app --reload --port 7001
```

**Frontend:**
```bash
cd frontend
yarn install
yarn dev
```

Access the application at `http://localhost:5173`.

**Mock Mode (no API credits):**
```bash
MOCK=true poetry run uvicorn main:app --reload --port 7001
```

Sources: [README.md:48-77](), [backend/pyproject.toml:9-26](), [frontend/package.json:6-14]()

### Prerequisites

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Node.js | >=14.18.0 | Frontend build tooling |
| Python | ^3.10 | Backend runtime |
| Poetry | Latest | Python dependency management |
| Yarn | Latest | Node.js dependency management |
| API Keys | OpenAI/Anthropic/Google | LLM access |

Sources: [frontend/package.json:77-79](), [backend/pyproject.toml:10]()

## Development Workflow

### Typical Development Cycle

**Development Cycle Diagram**

```mermaid
graph LR
    Edit["Edit Code"] --> Run["Run Dev Servers
    uvicorn --reload
    vite dev"]
    Run --> Test["Test Changes
    pytest / yarn test"]
    Test --> Debug["Debug Issues
    MOCK=true mode
    Chrome DevTools"]
    Debug --> Commit["Commit
    pre-commit hooks run"]
    Commit --> Edit
    
    style Run fill:#f9f9f9
    style Test fill:#f9f9f9
    style Commit fill:#f9f9f9
```

The `--reload` flag on `uvicorn` enables hot-reloading of Python code. Vite provides hot module replacement (HMR) for the frontend. Changes to most files are reflected immediately without server restarts.

Sources: [README.md:56-77](), [frontend/vite.config.ts:1-33]()

### File Organization

**Key Directories and Entry Points**

```mermaid
graph TB
    subgraph "Frontend Structure"
        FE_Main["frontend/src/main.tsx"] --> App["frontend/src/App.tsx"]
        App --> Stores["frontend/src/stores/
        useAppStore.ts
        useProjectStore.ts"]
        App --> Components["frontend/src/components/"]
        App --> Lib["frontend/src/lib/
        stacks.ts
        models.ts"]
    end
    
    subgraph "Backend Structure"
        BE_Main["backend/main.py"] --> Routes["backend/routes/"]
        BE_Main --> LLM["backend/llm.py
        stream_openai_response()
        stream_claude_response()
        stream_gemini_response()"]
        BE_Main --> Prompts["backend/prompts/
        __init__.py (assemble_prompt)
        types.py (Stack, Llm)"]
        BE_Main --> Config["backend/config.py
        NUM_VARIANTS
        API keys"]
    end
```

Sources: [frontend/package.json:1-80](), [backend/pyproject.toml:1-36]()

## Extending the System

### Adding a New Technology Stack

To add a new technology stack (e.g., Angular, Svelte):

**Step 1: Update Type Definitions**

Both locations must be updated simultaneously:

```typescript
// frontend/src/lib/stacks.ts
export enum Stack {
  // ... existing stacks
  ANGULAR_TAILWIND = "angular_tailwind",
}

export const STACK_DESCRIPTIONS: {
  [key in Stack]: { components: string[]; inBeta: boolean };
} = {
  // ... existing descriptions
  angular_tailwind: { components: ["Angular", "Tailwind"], inBeta: true },
};
```

```python
# backend/prompts/types.py
Stack = Literal[
    # ... existing stacks
    "angular_tailwind",
]

class SystemPrompts(TypedDict):
    # ... existing prompts
    angular_tailwind: str
```

**Step 2: Create Prompt Template**

Add a system prompt in `backend/prompts/__init__.py` or a dedicated file that defines how the LLM should generate code for this stack. The prompt should specify framework-specific patterns, component structure, and best practices.

**Step 3: Test Stack**

Use the evaluation system to test the new stack:
```bash
cd backend
poetry run python -m evals.runner --stack angular_tailwind
```

Sources: [frontend/src/lib/stacks.ts:1-24]()

### Adding a New LLM Provider

To integrate a new LLM provider (e.g., Cohere, AI21):

**Step 1: Create Streaming Function**

Add a new streaming function in `backend/llm.py`:

```python
async def stream_cohere_response(
    messages: list,
    api_key: str,
    callback: Callable[[str], Awaitable[None]],
    model: str,
    # ... other parameters
) -> str:
    # Implement streaming logic similar to existing functions
    pass
```

**Step 2: Add Model Selection**

Update model selection logic to route to the new provider. Add the model names to `backend/config.py` if needed.

**Step 3: Update Frontend Model Options**

Add the new model to the frontend model selection UI, typically in a models configuration file.

**Step 4: Handle Provider-Specific Features**

Different providers have different capabilities (vision, function calling, etc.). Update the prompt assembly logic to handle provider-specific features.

Sources: [backend/pyproject.toml:14-26]()

### Debugging Techniques

**Backend Debugging**

| Technique | Implementation | Use Case |
|-----------|----------------|----------|
| Mock Mode | `MOCK=true uvicorn main:app --reload` | Test without API calls |
| Logging | Add `print()` statements in middleware | Trace request flow |
| Breakpoints | Use `import pdb; pdb.set_trace()` | Interactive debugging |
| API Testing | Use `curl` or Postman with endpoints | Test REST endpoints |

**Frontend Debugging**

| Technique | Tool | Use Case |
|-----------|------|----------|
| React DevTools | Browser extension | Inspect component state |
| Console logging | `console.log()` in components | Trace data flow |
| Network tab | Chrome DevTools | Monitor WebSocket messages |
| Zustand DevTools | Browser extension | Inspect store state |

**WebSocket Debugging**

Monitor WebSocket traffic in Chrome DevTools:
1. Open DevTools → Network tab
2. Filter by "WS" (WebSocket)
3. Select the `/generate-code` connection
4. View Messages tab to see real-time traffic

Sources: [README.md:73-77](), [frontend/vite.config.ts:13-16]()

## Testing Overview

The application includes multiple testing strategies. Detailed testing documentation is available in **Testing** (page 7.2).

### Quick Test Execution

**Backend unit tests:**
```bash
cd backend
poetry run pytest
```

**Frontend tests:**
```bash
cd frontend
yarn test
```

**End-to-end tests:**
```bash
cd frontend
yarn test # Puppeteer-based E2E tests
```

### Test Categories

| Test Type | Framework | Location | Purpose |
|-----------|-----------|----------|---------|
| Backend Unit | pytest | `backend/tests/` | Test individual functions |
| Frontend Unit | Jest | `frontend/src/**/*.test.ts` | Test React components |
| E2E | Puppeteer | `frontend/` | Test full user workflows |
| Evaluation | Custom | `backend/evals/` | Compare model outputs |

See **Testing** (page 7.2) for detailed testing procedures and guidelines.

Sources: [frontend/package.json:13-14](), [frontend/package.json:69](), [backend/pyproject.toml:28-31]()

## Configuration Overview

Configuration details are covered in **Configuration and Environment** (page 7.3). Key configuration areas include:

### Essential Environment Variables

**Backend (`backend/.env`):**
- `OPENAI_API_KEY`: OpenAI API access
- `ANTHROPIC_API_KEY`: Anthropic Claude access
- `GOOGLE_AI_STUDIO_API_KEY`: Google Gemini access
- `MOCK`: Enable mock mode for testing

**Frontend (`frontend/.env.local`):**
- `VITE_WS_BACKEND_URL`: WebSocket endpoint URL
- `VITE_HTTP_BACKEND_URL`: HTTP API endpoint URL

### Configuration Files

| File | Purpose | Key Settings |
|------|---------|--------------|
| `backend/config.py` | Runtime configuration | `NUM_VARIANTS`, feature flags |
| `frontend/vite.config.ts` | Build configuration | Port, proxy, plugins |
| `backend/pyproject.toml` | Dependencies | Python packages, versions |
| `frontend/package.json` | Dependencies | Node packages, scripts |

See **Configuration and Environment** (page 7.3) for complete configuration documentation.

Sources: [README.md:51-95](), [frontend/vite.config.ts:1-33]()

## Common Development Tasks

### Adding a New AI Model

To integrate a new AI model:

1. Create a new streaming function in the LLM abstraction layer
2. Implement the API client for the new model
3. Add the model option in the frontend UI
4. Create model-specific prompt templates
5. Update the WebSocket handler to support the new model

### Adding a New Technology Stack

To add a new technology stack:

1. Update both `frontend/src/lib/stacks.ts` and `backend/prompts/types.py` with the new stack
2. Create system prompts specific to the new stack
3. Add the stack to the frontend dropdown options with appropriate descriptions
4. Test the stack with various screenshots to ensure proper code generation

```mermaid
graph TD
    subgraph "Adding New Stack Process"
        Start["Identify New Stack"] --> FEUpdate["Update frontend/src/lib/stacks.ts:
        1. Add to Stack enum
        2. Add to STACK_DESCRIPTIONS"]
        FEUpdate --> BEUpdate["Update backend/prompts/types.py:
        1. Add to SystemPrompts TypedDict
        2. Add to Stack Literal type"]
        BEUpdate --> CreatePrompt["Create stack-specific prompt template"]
        CreatePrompt --> TestStack["Test with sample screenshots"]
        TestStack --> Iterate["Iterate on prompt template"]
        Iterate -->|Until quality is good| Done["Submit PR"]
    end
```

Sources: [frontend/src/lib/stacks.ts:1-23](), [backend/prompts/types.py:1-22]()

### Project Workflow Diagrams

```mermaid
graph TD
    subgraph "Developer Workflow"
        Clone["Clone Repository"] --> Setup["Setup Environment
        1. Install Node.js & Python
        2. Setup API keys"]
        Setup --> FESetup["Frontend Setup
        yarn install
        yarn dev"]
        Setup --> BESetup["Backend Setup
        poetry install
        poetry shell
        poetry run uvicorn main:app --reload"]
        FESetup --> Dev["Development"]
        BESetup --> Dev
        Dev --> Test["Run Tests
        Frontend: yarn test
        Backend: pytest"]
        Test --> Commit["Commit Changes
        (pre-commit hooks run)"]
        Commit --> PR["Create Pull Request"]
    end
```

Sources: [README.md:41-96](), [frontend/package.json:6-13](), [backend/pyproject.toml:26-28](), [backend/.pre-commit-config.yaml:1-25]()

## Troubleshooting

Common development issues and their solutions:

| Issue | Solution |
|-------|----------|
| Backend setup errors | Check Python version (3.10+) and ensure Poetry is installed correctly |
| OpenAI API errors | Verify API key format and validity in `.env` file |
| Frontend connection errors | Ensure backend is running and VITE_WS_BACKEND_URL is correct |
| UTF-8 errors with .env | On Windows, open the .env file with notepad++ and set encoding to UTF-8 |
| Proxy configuration | Set OPENAI_BASE_URL in backend/.env with a URL that includes "v1" in the path |

Sources: [README.md:91-98]()

## Additional Resources

- [System Architecture](#2): Detailed overview of the system architecture
- [Frontend Architecture](#3): In-depth explanation of the frontend components
- [Backend Architecture](#4): Comprehensive documentation of the backend systems
- [Evaluation System](#5): Guide to the evaluation and comparison tools

---


<!-- source: DeepWiki mcp.deepwiki.com · repo emcie-co/parlant · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/demo.gif](docs/demo.gif)
- [docs/parlant-testing.gif](docs/parlant-testing.gif)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/parlant/bin/client.py](src/parlant/bin/client.py)
- [src/parlant/core/engines/alpha/relational_resolver.py](src/parlant/core/engines/alpha/relational_resolver.py)
- [src/parlant/core/journey_guideline_projection.py](src/parlant/core/journey_guideline_projection.py)
- [src/parlant/core/version.py](src/parlant/core/version.py)
- [src/parlant/sdk.py](src/parlant/sdk.py)
- [tests/core/stable/engines/alpha/test_relational_resolver.py](tests/core/stable/engines/alpha/test_relational_resolver.py)
- [tests/sdk/test_guidelines.py](tests/sdk/test_guidelines.py)
- [tests/sdk/test_journeys.py](tests/sdk/test_journeys.py)
- [tests/sdk/test_tools.py](tests/sdk/test_tools.py)
- [uv.lock](uv.lock)

</details>



This page provides a quick-start guide for installing Parlant, creating your first agent, defining behavioral guidelines, and running the server to process conversational interactions. For detailed information about core concepts and terminology, see [Core Concepts](). For comprehensive architectural details, see [System Architecture]().

## Installation

Parlant requires Python 3.10 or later (up to 3.14). Install via pip:

```bash
pip install parlant
```

**Sources:** [pyproject.toml:11](), [README.md:84-85]()

### Python Version Requirements

The package is constrained to `>=3.10,<3.15` due to compatibility requirements with underlying dependencies including torch and triton.

**Sources:** [pyproject.toml:11]()

### Optional Extras

Parlant supports multiple NLP providers and storage backends through optional dependencies:

| Extra | Purpose | Install Command |
|-------|---------|----------------|
| `chroma` | ChromaDB vector database | `pip install parlant[chroma]` |
| `qdrant` | Qdrant vector database | `pip install parlant[qdrant]` |
| `anthropic` | Anthropic AI models | `pip install parlant[anthropic]` |
| `openai` | OpenAI models (included by default) | Base installation |
| `litellm` | Multi-provider LLM proxy | `pip install parlant[litellm]` |
| `gemini` | Google Gemini models | `pip install parlant[gemini]` |

**Sources:** [pyproject.toml:71-109]()

## Server Initialization

Parlant can be started in two ways: programmatically via the Python SDK or through the CLI server.

### Option 1: SDK Server (Recommended for Development)

The `parlant.sdk.Server` class provides an async context manager that initializes all required components:

```python
import parlant.sdk as p

async with p.Server() as server:
    # Server is running, create agents and interact
    agent = await server.create_agent(
        name="Customer Support",
        description="Handles customer inquiries"
    )
```

The `Server` class manages:
- Document database initialization ([JSONFileDocumentDatabase]())
- Vector database setup (ChromaDB or Qdrant)
- NLP service configuration ([NLPService]())
- FastAPI application lifecycle
- Background task orchestration

**Sources:** [src/parlant/sdk.py:2234-2327](), [README.md:90-94]()

### Option 2: CLI Server (Production)

For production deployments, use the `parlant-server` CLI:

```bash
parlant-server run --port 8080 --host 0.0.0.0
```

**Available CLI options:**

| Flag | Purpose | Default |
|------|---------|---------|
| `-p, --port` | Server port | 8080 |
| `--host` | Bind address | 127.0.0.1 |
| `--home` | Data directory | `~/.parlant` |
| `--migrate` | Auto-migrate schemas | False |

The CLI entry point is defined in [pyproject.toml:68]() as `parlant-server = "parlant.bin.server:main"`.

**Sources:** [pyproject.toml:68](), [src/parlant/bin/client.py:67-68]()

### Server Architecture Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        SDK["p.Server<br/>(parlant.sdk.Server)"]
        CLI["parlant-server<br/>(parlant.bin.server.main)"]
    end
    
    subgraph "Server Initialization"
        Container["lagom.Container<br/>(Dependency Injection)"]
    end
    
    subgraph "Core Services"
        FastAPI["FastAPI Application<br/>(src/parlant/sdk.py:2285)"]
        Application["Application Facade<br/>(parlant.core.application.Application)"]
        NLPService["NLPService<br/>(parlant.core.nlp.service.NLPService)"]
    end
    
    subgraph "Storage Layer"
        DocDB["JSONFileDocumentDatabase<br/>(parlant.adapters.db.json_file)"]
        VectorDB["VectorDatabase<br/>(Transient/Chroma/Qdrant)"]
    end
    
    SDK --> Container
    CLI --> Container
    Container --> FastAPI
    Container --> Application
    Container --> NLPService
    Container --> DocDB
    Container --> VectorDB
```

**Sources:** [src/parlant/sdk.py:2234-2327](), [src/parlant/sdk.py:70-90]()

## Creating Your First Agent

An `Agent` represents a conversational AI entity with a name, description, and behavioral configuration. Agents are created through the `Server.create_agent()` method:

```python
agent = await server.create_agent(
    name="Support Agent",
    description="Handles customer support for an airline",
    max_engine_iterations=3,
    composition_mode=p.CompositionMode.FLUID
)
```

**Agent Configuration Parameters:**

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `name` | `str` | Agent identifier | Required |
| `description` | `str` | Agent purpose | Optional |
| `max_engine_iterations` | `int` | Max re-evaluation cycles | 2 |
| `composition_mode` | `CompositionMode` | Response strategy | FLUID |

The `composition_mode` determines message generation strategy:
- `FLUID`: Free-form LLM generation with revision loop [src/parlant/core/agents.py:94]().
- `STRICT`: Pre-approved template selection only [src/parlant/core/agents.py:94]().

**Sources:** [src/parlant/sdk.py:2349-2366](), [src/parlant/core/agents.py:94-96]()

## Defining Guidelines and Journeys

### Guidelines
Guidelines are condition-action pairs that define agent behavior. When the condition matches the conversation state, the action enters the LLM's context.

```python
guideline = await agent.create_guideline(
    condition="customer asks about flight delays",
    action="check delay status and provide specific flight information"
)
```

**Sources:** [src/parlant/sdk.py:2478-2517](), [README.md:105-109]()

### Journeys (SOPs)
Journeys represent structured Standard Operating Procedures (SOPs). Note that `conditions` were renamed to `triggers` to better reflect their role as activation signals [CHANGELOG.md:18]().

```python
journey = await agent.create_journey(
    title="Greeting the customer",
    triggers=["the customer greets you"],
    description="1. Offer the customer a Pepsi"
)
```

**Sources:** [tests/sdk/test_journeys.py:37-41](), [CHANGELOG.md:18]()

### Guideline Relationships
Guidelines can be prioritized or made dependent on each other. Relationships are resolved by the `RelationalResolver` [src/parlant/core/engines/alpha/relational_resolver.py:15-34]().

```python
await high_priority.prioritize_over(low_priority)
await step_2.depend_on(step_1)
```

**Sources:** [tests/sdk/test_guidelines.py:52](), [tests/sdk/test_guidelines.py:110]()

### Behavioral Configuration Diagram

```mermaid
graph TD
    Agent["Agent<br/>(parlant.core.agents.Agent)"]
    Guideline["Guideline<br/>(parlant.core.guidelines.Guideline)"]
    Journey["Journey<br/>(parlant.core.journeys.Journey)"]
    Relationship["Relationship<br/>(parlant.core.relationships.Relationship)"]
    
    Agent -->|owns| Guideline
    Agent -->|owns| Journey
    Guideline -->|source/target| Relationship
    Journey -->|source/target| Relationship
    
    RelResolver["RelationalResolver<br/>(src/parlant/core/engines/alpha/relational_resolver.py)"]
    RelResolver -->|evaluates| Relationship
```

**Sources:** [src/parlant/core/engines/alpha/relational_resolver.py:15-34](), [src/parlant/sdk.py:3141-3162]()

## Starting a Conversation

Conversations occur within `Session` objects, which track interaction history between a customer and an agent.

### Creating a Session and Sending Messages

```python
customer = await server.create_customer(name="John Doe")
session = await agent.create_session(customer=customer)

response = await session.send_message(
    message="What's the status of flight AA123?"
)
print(response.text)
```

**Sources:** [src/parlant/sdk.py:2567-2595](), [src/parlant/sdk.py:2741-2789]()

## Complete Example

```python
import parlant.sdk as p

async def main():
    async with p.Server() as server:
        agent = await server.create_agent(name="Assistant")
        
        # Define behavior
        await agent.create_guideline(
            condition="customer greets you",
            action="greet them warmly"
        )
        
        # Create session and converse
        customer = await server.create_customer(name="Alice")
        session = await agent.create_session(customer=customer)
        
        response = await session.send_message("Hello!")
        print(f"Agent: {response.text}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
```

**Sources:** [README.md:87-119](), [tests/sdk/test_journeys.py:32-41]()

## NLP Provider Configuration

Parlant supports multiple NLP providers through environment variables or SDK configuration:

| Provider | Key Required | SDK Factory |
|----------|--------------|-------------|
| OpenAI | `OPENAI_API_KEY` | `p.NLPServices.openai` |
| Anthropic | `ANTHROPIC_API_KEY` | `p.NLPServices.anthropic` |
| Gemini | `GOOGLE_API_KEY` | `p.NLPServices.gemini` |
| Azure | `AZURE_OPENAI_API_KEY` | `p.NLPServices.azure` |

**Sources:** [src/parlant/sdk.py:312-538](), [pyproject.toml:76-109]()

---


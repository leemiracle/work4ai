# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py)
- [docs/banner/unwind_black.png](docs/banner/unwind_black.png)
- [docs/gallery/ai-fraud-investigation.png](docs/gallery/ai-fraud-investigation.png)
- [docs/gallery/ai-home-renovation.png](docs/gallery/ai-home-renovation.png)
- [docs/gallery/always-on-hn-briefing.png](docs/gallery/always-on-hn-briefing.png)
- [docs/gallery/insurance-claim-live-team.png](docs/gallery/insurance-claim-live-team.png)
- [docs/gallery/project-graveyard.png](docs/gallery/project-graveyard.png)
- [docs/gallery/self-improving-agent-skills.png](docs/gallery/self-improving-agent-skills.png)

</details>



The `awesome-llm-apps` repository is a curated collection of over 100 open-source AI applications, including agents, agent skills, and Retrieval-Augmented Generation (RAG) systems [README.md:9-11](). It serves as a comprehensive reference for building production-ready LLM applications using frameworks like Claude, Gemini, GPT, DeepSeek, and Llama [README.md:13-15]().

This page provides a high-level introduction to the repository's purpose, structure, and core application types. For setup instructions, see [Getting Started](#1.2). For a deep dive into directory organization, see [Repository Structure](#1.1).

## Purpose and Scope

The repository aims to bridge the gap between "Natural Language Space" (user goals) and "Code Entity Space" (executable agents and tools). It provides end-to-end tested implementations under the Apache-2.0 license [README.md:11](). The scope ranges from single-file "Starter" agents to complex "Always-On" background systems and "Generative UI" components.

## Core Application Categories

The repository is organized into several distinct categories based on architectural complexity and use case:

| Category | Description | Key Technologies |
| :--- | :--- | :--- |
| **Agent Skills** | Deterministic, modular tools for coding agents [README.md:82-84](). | Python, SKILL.md specs |
| **Starter AI Agents** | Single-file agents for quick prototyping [README.md:93-95](). | Streamlit, OpenAI, Gemini |
| **Advanced AI Agents** | Systems with memory, tools, and multi-step reasoning [README.md:110-112](). | Google ADK, OpenAI Agents SDK |
| **RAG Systems** | Implementations of Agentic, Corrective, and Local RAG. | Qdrant, PgVector, LangGraph |
| **MCP AI Agents** | Agents using Model Context Protocol for tool standardization. | MCP, E2B, Mastra |
| **Always-On Agents** | Background-running scheduled agents [README.md:53-55](). | Google ADK, Cloud Scheduler |
| **Generative UI** | Agents that render interactive UI components. | CopilotKit, Shadcn, Next.js |

**Sources:** [README.md:80-120]()

## Architectural Highlights

The repository demonstrates sophisticated patterns for stateful interaction and multi-model orchestration. A prime example is the **Research Planner & Executor**, which utilizes the Gemini Interactions API to manage complex workflows.

### Case Study: Gemini Interactions API Workflow
This system demonstrates bridging high-level research goals to specific code executions across multiple models.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Goal["User Research Goal"]
    end

    subgraph "Code Entity Space (research_planner_executor_agent.py)"
        Phase1["Phase 1: Planning<br/>client.interactions.create(model='gemini-3-flash-preview')"]
        TaskParser["parse_tasks() function"]
        Phase2["Phase 2: Execution<br/>client.interactions.create(agent='deep-research-pro-preview-12-2025')"]
        Waiter["wait_for_completion() loop"]
        Phase3["Phase 3: Synthesis<br/>client.interactions.create(model='gemini-3-pro-preview')"]
        Visualizer["client.models.generate_content(model='gemini-3-pro-image-preview')"]
    end

    Goal --> Phase1
    Phase1 --> TaskParser
    TaskParser --> Phase2
    Phase2 --> Waiter
    Waiter --> Phase3
    Phase3 --> Visualizer
```
**Sources:** [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:1-103](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md:15-42]()

## Technology Stack

The applications leverage a modern AI stack focused on interoperability and performance:

*   **Orchestration Frameworks:** Google Agent Development Kit (ADK), OpenAI Agents SDK, Agno, and LangGraph.
*   **Vector Databases:** Qdrant, ChromaDB, and PgVector for high-performance retrieval.
*   **UI Layers:** Streamlit for rapid prototyping and CopilotKit for integrated Generative UI.
*   **Protocols:** Model Context Protocol (MCP) for standardized tool-use.

### System Integration Map
The following diagram maps high-level system components to the specific code entities that implement them.

```mermaid
graph LR
    subgraph "Application Logic"
        Agent["LlmAgent / SequentialAgent"]
        Memory["Mem0 / session_state"]
        Tools["FunctionNode / MCP Tools"]
    end

    subgraph "Infrastructure"
        DB["Qdrant / PgVector"]
        Models["Gemini / GPT / DeepSeek"]
    end

    Agent --> Memory
    Agent --> Tools
    Agent --> DB
    Agent --> Models

    style Agent stroke-width:2px
    style DB stroke-dasharray: 5 5
```
**Sources:** [README.md:1-20](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:39-40]()

## Child Pages

For detailed information on specific areas of the repository, please refer to the following child pages:

*   **[Repository Structure](#1.1):** Detailed breakdown of directory organization into AI Agents, RAG, MCP, Voice, and Generative UI categories.
*   **[Getting Started](#1.2):** Step-by-step instructions for environment setup, dependency installation, and running your first agent.

**Sources:** [README.md:80-120]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py)
- [docs/gallery/ai-fraud-investigation.png](docs/gallery/ai-fraud-investigation.png)
- [docs/gallery/ai-home-renovation.png](docs/gallery/ai-home-renovation.png)
- [docs/gallery/always-on-hn-briefing.png](docs/gallery/always-on-hn-briefing.png)
- [docs/gallery/insurance-claim-live-team.png](docs/gallery/insurance-claim-live-team.png)
- [docs/gallery/project-graveyard.png](docs/gallery/project-graveyard.png)
- [docs/gallery/self-improving-agent-skills.png](docs/gallery/self-improving-agent-skills.png)

</details>



## Purpose and Scope

This document describes the organization of the `awesome-llm-apps` repository, explaining how projects are categorized into directories, what conventions are followed, and how to navigate the codebase. This repository serves as a comprehensive collection of over 100 open-source AI agents, RAG systems, and specialized LLM applications [README.md:9-11]().

## Repository Organization

The repository follows a hierarchical structure organized by application complexity and functional category. Each top-level directory contains related projects with similar architectural patterns or use cases.

### Top-Level Directory Layout

```mermaid
graph TB
    Root["awesome_llm_apps/"]
    
    Root --> AgentSkills["agent_skills/<br/>Modular LLM tools"]
    Root --> StarterAgents["starter_ai_agents/<br/>Basic single-file apps"]
    Root --> AdvancedAgents["advanced_ai_agents/<br/>Production-style systems"]
    Root --> RAG["rag_tutorials/<br/>Retrieval architectures"]
    Root --> MCP["mcp_ai_agents/<br/>Model Context Protocol"]
    Root --> Voice["voice_ai_agents/<br/>Voice-enabled agents"]
    Root --> AlwaysOn["always_on_agents/<br/>Scheduled background agents"]
    Root --> GenUI["generative_ui_agents/<br/>Interactive UI components"]
    Root --> AdvancedApps["advanced_llm_apps/<br/>Memory & optimization"]
    Root --> Tutorials["ai_agent_framework_crash_course/<br/>Framework tutorials"]
    
    AdvancedAgents --> SingleAgent["single_agent_apps/"]
    AdvancedAgents --> MultiAgent["multi_agent_apps/"]
    AdvancedAgents --> GameAgent["autonomous_game_playing_agent_apps/"]
    
    MultiAgent --> AgentTeams["agent_teams/"]
    
    Tutorials --> GoogleADK["google_adk_crash_course/"]
    Tutorials --> OpenAISDK["openai_sdk_crash_course/"]
```

**Sources:** [README.md:80-228]()

---

## Category Descriptions

### Agent Skills (`agent_skills/`)
Deterministic, drop-in tools designed for LLM-based coding agents. These skills follow a specific `SKILL.md` architecture and are designed for one-command installation [README.md:82-85]().

| Skill Directory | Code Entity / Purpose |
|-----------------|-----------------------|
| `project-graveyard/` | Autopsies abandoned side projects [README.md:86]() |
| `scope-creep-detector/` | Analyzes diffs for intent growth [README.md:87]() |
| `commit-archaeologist/` | Reconstructs code history intent [README.md:88]() |
| `dependency-doctor/` | Audits dependency manifests [README.md:89]() |
| `self-improving-agent-skills/` | Uses Gemini + ADK to optimize skills [README.md:91]() |

**Sources:** [README.md:82-92](), [docs/gallery/self-improving-agent-skills.png:1]()

### Starter AI Agents (`starter_ai_agents/`)
Single-file agents that run with minimal setup, ideal for educational purposes and rapid prototyping [README.md:93-95]().

- **Creative/Lifestyle:** Blog-to-podcast [README.md:97](), Breakup recovery [README.md:98](), Meme generator via browser [README.md:101]().
- **Data/Finance:** CSV analysis [README.md:99](), xAI finance agent via Grok [README.md:106]().
- **Research:** OpenAI Agents SDK research agent [README.md:107](), Web scraping agent [README.md:108]().

**Sources:** [README.md:93-109]()

### Advanced AI Agents (`advanced_ai_agents/`)
Production-style agents featuring sophisticated tools, memory, and multi-step reasoning [README.md:110-112]().

#### Single Agent Pipeline Example
The Research Agent demonstrates a multi-phase stateful workflow using the Google Interactions API [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md:1-4]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        Goal["'Research B2B SaaS'"]
        Report["'Executive Report'"]
    end

    subgraph "Code Entity Space"
        client["genai.Client"]
        Phase1["client.interactions.create(model='gemini-3-flash-preview')"]
        Phase2["client.interactions.create(agent='deep-research-pro-preview-12-2025')"]
        Phase3["client.interactions.create(model='gemini-3-pro-preview')"]
        Infographic["client.models.generate_content(model='gemini-3-pro-image-preview')"]
    end

    Goal --> Phase1
    Phase1 -- "interaction.id" --> Phase2
    Phase2 -- "previous_interaction_id" --> Phase3
    Phase3 --> Infographic
    Infographic --> Report
```

**Sources:** [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:44-83](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md:7-13]()

### RAG Systems (`rag_tutorials/`)
A suite of Retrieval-Augmented Generation implementations ranging from basic chains to autonomous agentic systems [README.md:165-167]().

- **Patterns:** Corrective RAG (LangGraph + Web Fallback) [README.md:170](), Database Routing (Multi-DB) [README.md:180](), Knowledge Graph RAG (Neo4j) [README.md:183]().
- **Local Implementations:** Deepseek Local RAG [README.md:172](), Local RAG with Agno framework [README.md:176]().

**Sources:** [README.md:165-183]()

### MCP AI Agents (`mcp_ai_agents/`)
Agents utilizing the Model Context Protocol (MCP) for standardized tool integration across diverse services [README.md:158-159]().

| MCP Agent | Service Integration |
|-----------|---------------------|
| `browser_mcp_agent/` | Playwright for browser control [README.md:160]() |
| `github_mcp_agent/` | Natural language repo queries [README.md:161]() |
| `notion_mcp_agent/` | Notion page manipulation [README.md:162]() |
| `ai_travel_planner_mcp_agent_team/` | Airbnb, Maps, and Gmail [README.md:163]() |

**Sources:** [README.md:158-164]()

### Voice & Always-On Agents
- **Voice Agents:** Includes the Insurance Claim Live Agent Team which uses Gemini Live API and WebSockets for real-time voice intake [README.md:153](), [docs/gallery/insurance-claim-live-team.png:1]().
- **Always-On Agents:** Background agents like the Hacker News Briefing Agent [README.md:141]() and Release Radar [README.md:142]() that run on schedules via Cloud Scheduler [README.md:141]().

**Sources:** [README.md:140-142](), [README.md:152-157]()

---

## Common Implementation Patterns

### Standard Project Layout
Most projects follow a modular structure to ensure maintainability and clarity.

```mermaid
graph TB
    subgraph "Project Directory"
        Main["streamlit_app.py / main.py<br/>(Entry point)"]
        Reqs["requirements.txt<br/>(Dependencies)"]
        Doc["README.md<br/>(Technical guide)"]
        Env[".env.example<br/>(Config template)"]
    end

    subgraph "Core Components"
        AgentDef["Agent / Team Definition<br/>(Framework specific)"]
        Tools["Tool Definitions<br/>(Python functions)"]
        UI["UI Layout<br/>(Streamlit / Next.js)"]
    end

    Main --> AgentDef
    Main --> Tools
    Main --> UI
```

**Sources:** [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:1-40](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt:1-4]()

### Framework Usage
The repository leverages several key frameworks for agent orchestration:
1. **Agno:** Used extensively for AgentOS UI and general agent orchestration [README.md:123]().
2. **Google ADK:** Powers production-style agents like the Home Renovation Agent [README.md:114]() and Always-On agents [README.md:141]().
3. **OpenAI Agents SDK:** Used for multi-agent topic research and deep research applications [README.md:107](), [README.md:116]().
4. **LangGraph:** Orchestrates stateful RAG workflows like Corrective RAG [README.md:170]().

**Sources:** [README.md:114-170](), [README.md:214-228]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/skill-evals.yml](.github/workflows/skill-evals.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/test_session_state.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/test_session_state.py)
- [rag_tutorials/rag_agent_cohere/README.md](rag_tutorials/rag_agent_cohere/README.md)
- [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py](rag_tutorials/rag_agent_cohere/rag_agent_cohere.py)
- [rag_tutorials/rag_agent_cohere/requirements.txt](rag_tutorials/rag_agent_cohere/requirements.txt)

</details>



This page provides general instructions for setting up and running any project in the `awesome-llm-apps` repository. It covers the common workflow for cloning, installing dependencies, configuring API keys, and launching applications across all project categories.

## Purpose and Scope

This document covers:
- Repository cloning and navigation.
- Dependency installation patterns (Python/Node.js).
- API key configuration for different LLM providers.
- Running Streamlit and other UI frameworks.
- Common troubleshooting steps.

This is a general guide applicable to all projects. Each project directory contains a project-specific `README.md` with additional setup details.

---

## Repository Structure and Navigation

The repository is organized into categories based on agent architecture and functionality.

**Code Entity to System Mapping**
The following diagram maps high-level system categories to their respective root directories in the codebase.

| Category | Directory Path | Code Entry Point (Common) |
| :--- | :--- | :--- |
| **Starter Agents** | `starter_ai_agents/` | `app.py` or `[agent_name].py` |
| **Advanced Agents** | `advanced_ai_agents/` | `research_planner_executor_agent.py` |
| **RAG Systems** | `rag_tutorials/` | `rag_agent_cohere.py` |
| **MCP Agents** | `mcp_ai_agents/` | `agent.py` |
| **Voice Agents** | `voice_ai_agents/` | `main.py` |
| **Agent Skills** | `agent_skills/` | `SKILL.md` |

**Directory Relationship Diagram**
```mermaid
graph TB
    Root["awesome-llm-apps/"]
    
    Root --> StarterAgents["starter_ai_agents/"]
    Root --> AdvancedAgents["advanced_ai_agents/"]
    Root --> RAG["rag_tutorials/"]
    Root --> MCP["mcp_ai_agents/"]
    Root --> Voice["voice_ai_agents/"]
    Root --> Skills["agent_skills/"]
    
    StarterAgents --> SA1["ai_travel_agent/"]
    StarterAgents --> SA2["xai_finance_agent/"]
    
    AdvancedAgents --> SingleAgent["single_agent_apps/"]
    AdvancedAgents --> MultiAgent["multi_agent_apps/"]
    
    SingleAgent --> AA1["research_agent_gemini_interaction_api/"]
    
    RAG --> R1["rag_agent_cohere/"]
    RAG --> R2["gemini_agentic_rag/"]
    
    Skills --> SK1["project-graveyard/"]
    Skills --> SK2["dependency-doctor/"]
    
    style Root stroke-width:2px
    style Skills stroke-dasharray: 5 5
```
Sources: [README.md:80-201](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md:60-62]()

---

## Basic Setup Workflow

All projects follow a standard workflow for setup and execution. The specific dependencies and configuration vary by project, but the process remains consistent.

### Step 1: Clone the Repository
```bash
git clone https://github.com/Shubhamsaboo/awesome-llm-apps.git
cd awesome-llm-apps
```
Sources: [README.md:72-73]()

### Step 2: Navigate to Project Directory
Navigate to the specific project you want to run. Each directory is designed to be self-contained.
```bash
# Example: Navigate to a RAG tutorial
cd rag_tutorials/rag_agent_cohere
```
Sources: [rag_tutorials/rag_agent_cohere/README.md:52-53]()

### Step 3: Install Dependencies
Most projects use a `requirements.txt` file. It is highly recommended to use a virtual environment (`venv`).
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```
Sources: [README.md:74](), [rag_tutorials/rag_agent_cohere/requirements.txt:1-14]()

**Common Dependency Stack**
| Framework | Package Name | Typical Use Case |
| :--- | :--- | :--- |
| **Streamlit** | `streamlit` | UI and Session State management [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:22-33]() |
| **LangChain** | `langchain` | RAG chains and Document Loaders [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:3-6]() |
| **LangGraph** | `langgraph` | Stateful multi-agent orchestration [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:13]() |
| **Google GenAI** | `google-genai` | Gemini Interactions API and Models [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt:1]() |
| **Qdrant** | `qdrant-client` | Vector database for RAG [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:7-8]() |

---

## API Key Configuration

Applications in this repository generally use two patterns for API key management:

### Pattern 1: Runtime UI Input (Streamlit)
Many apps, such as the `research_planner_executor_agent`, use the Streamlit sidebar to capture keys at runtime. These are stored in `st.session_state`.
[advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:27-39]()

```python
with st.sidebar:
    api_key = st.text_input("🔑 Google API Key", type="password")
client = genai.Client(api_key=api_key) if api_key else None
```

### Pattern 2: Environment Variables
For production-style agents or CLI tools, keys are expected in a `.env` file or exported to the shell.
```bash
export OPENAI_API_KEY="sk-..."
export COHERE_API_KEY="your-key"
```
Sources: [.gitignore:7-8](), [rag_tutorials/rag_agent_cohere/README.md:32-45]()

---

## Running Applications

### Streamlit Applications
The majority of apps are built with Streamlit. To run them:
```bash
streamlit run [filename].py
```
Sources: [README.md:75](), [rag_tutorials/rag_agent_cohere/README.md:61]()

**Application Execution Logic**
The following diagram shows the data flow from UI input to LLM execution in a typical project like `rag_agent_cohere.py`.

```mermaid
sequenceDiagram
    participant User
    participant Streamlit as "Streamlit (UI/SessionState)"
    participant Logic as "process_query / process_document"
    participant LLM as "LLM Provider (Cohere/Gemini)"
    participant DB as "Vector DB (Qdrant/Chroma)"

    User->>Streamlit: Upload PDF / Enter API Key
    Streamlit->>Logic: process_document(file)
    Logic->>DB: vector_store.add_documents(texts)
    User->>Streamlit: Enter Query
    Streamlit->>Logic: process_query(vectorstore, query)
    Logic->>DB: Similarity Search
    Logic->>LLM: chat_model.invoke(prompt + context)
    LLM-->>Logic: Response
    Logic-->>Streamlit: Update st.session_state.chat_history
    Streamlit-->>User: Display Answer
```
Sources: [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:95-139](), [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:181-185]()

### Agent Skills (npx)
Specialized "Agent Skills" can be added directly to local coding agents using `npx`.
```bash
npx skills add https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/agent_skills/project-graveyard
```
Sources: [README.md:63-65]()

---

## Troubleshooting & CI

### Deterministic Evals
The repository includes automated testing for skills to ensure security and functionality. These are located in `.github/workflows/skill-evals.yml`.
- **Linting**: Checks `SKILL.md` against specifications [ .github/workflows/skill-evals.yml:45-55]().
- **Security**: Scans for supply-chain injection patterns [ .github/workflows/skill-evals.yml:59-67]().
- **Deterministic Evals**: Runs Python test scripts in `agent_skills/evals/*/test_*.py` [ .github/workflows/skill-evals.yml:25-34]().

### Common Fixes
- **YouTube Transcripts**: If using `chat_youtube.py`, ensure `youtube-transcript-api>=1.2.0` is installed, as older versions (v0.6.3) are deprecated [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md:5-22]().
- **Session State**: If UI resets unexpectedly, check `init_session_state()` calls to ensure keys like `chat_history` are initialized [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:22-33]().

Sources: [.github/workflows/skill-evals.yml:1-79](), [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md:1-109]()

---

# Page: Advanced AI Agents

# Advanced AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md](advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md)
- [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/ai_Self-Evolving_agent.py](advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/ai_Self-Evolving_agent.py)
- [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/requirements.txt](advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/README.md](advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/README.md)
- [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/multi_agent_trust_layer.py](advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/multi_agent_trust_layer.py)
- [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/requirements.txt](advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_agent_governance/README.md](advanced_ai_agents/single_agent_apps/ai_agent_governance/README.md)
- [advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py](advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py)
- [advanced_ai_agents/single_agent_apps/ai_agent_governance/requirements.txt](advanced_ai_agents/single_agent_apps/ai_agent_governance/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md](advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/__init__.py](advanced_ai_agents/single_agent_apps/ai_consultant_agent/__init__.py)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/agent.py](advanced_ai_agents/single_agent_apps/ai_consultant_agent/agent.py)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py](advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/requirements.txt](advanced_ai_agents/single_agent_apps/ai_consultant_agent/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py](advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py)
- [advanced_ai_agents/single_agent_apps/windows_use_autonomous_agent/README.md](advanced_ai_agents/single_agent_apps/windows_use_autonomous_agent/README.md)
- [advanced_llm_apps/thinkpath_chatbot_app/README.md](advanced_llm_apps/thinkpath_chatbot_app/README.md)
- [starter_ai_agents/openai_research_agent/README.md](starter_ai_agents/openai_research_agent/README.md)
- [starter_ai_agents/openai_research_agent/research_agent.py](starter_ai_agents/openai_research_agent/research_agent.py)
- [starter_ai_agents/web_scraping_ai_agent/README.md](starter_ai_agents/web_scraping_ai_agent/README.md)
- [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py](starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py)
- [starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py](starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py)
- [starter_ai_agents/web_scraping_ai_agent/requirements.txt](starter_ai_agents/web_scraping_ai_agent/requirements.txt)

</details>



## Purpose and Scope

This document covers sophisticated single-agent and multi-agent applications that demonstrate production-ready AI agent architectures with complex workflows, stateful execution, and advanced capabilities. These agents go beyond simple query-response patterns to implement multi-phase pipelines, background execution, model orchestration, and autonomous decision-making.

For basic AI agent patterns and tutorials, see [Starter AI Agents](#10). For retrieval-augmented generation systems, see [RAG Systems](#3). For standardized tool integration patterns, see [MCP AI Agents](#4).

## Child Pages

*   [Research Agent with Gemini Interactions API](#2.1) — Multi-phase research agent using Google's Interactions API for planning, execution, and synthesis with automatic infographic generation.
*   [Investment and Finance Agents](#2.2) — Financial analysis agents using OpenAI and xAI models with YFinance integration.
*   [Web Scraping Agent](#2.3) — AI-powered web scraping with local library and cloud SDK implementations using `ScrapeGraphAI`.
*   [Specialized Single Agents](#2.4) — Range of specialized applications including `ai_consultant_agent`, customer support with memory, and fraud investigation.
*   [Multi-Agent Teams and Coordination](#2.5) — Systems where multiple specialized agents coordinate, including SEO audit, home renovation, and agent governance patterns.
*   [Autonomous and Game-Playing Agents](#2.6) — Autonomous agents including 3D PyGame, Chess, and the `ai_Self-Evolving_agent`.
*   [Earnings Call Analyst and News Agents](#2.7) — ADK-based earnings call analyst and the Beifong news/podcast multi-agent system.

**Sources:** [advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md:1-17](), [starter_ai_agents/web_scraping_ai_agent/README.md:1-10]()

## Key Characteristics

Advanced AI Agents in this repository are distinguished by several architectural patterns:

| Characteristic | Description | Example Implementation |
| :--- | :--- | :--- |
| **Multi-Phase Workflows** | Sequential execution of specialized tasks with state passing | Research Agent: Plan → Research → Synthesize |
| **Stateful Memory** | Context preservation across sessions using vector stores | `CustomerSupportAIAgent` with `Mem0` and `Qdrant` |
| **Model Mixing** | Different LLMs optimized for specific phases | `ai_Self-Evolving_agent`: `gpt-4o-mini` (gen) + Claude (verify) |
| **Policy Governance** | Deterministic sandboxing and action validation | `FilesystemPolicy` and `NetworkPolicy` in governance layer |
| **Self-Evolution** | Automatic workflow generation from natural language goals | `WorkFlowGenerator` in the self-evolving agent |

**Sources:** [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py:19-40](), [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md:11-17](), [advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py:88-187]()

## Core Implementation Patterns

### Multi-Model & Multi-Agent Orchestration
Advanced systems often separate generation from verification or use specialized agents for different domains.

```mermaid
graph TD
    subgraph SelfEvolvingSystem["ai_Self-Evolving_agent"]
        Goal["Natural Language Goal"] --> WFG["WorkFlowGenerator"]
        WFG --> AM["AgentManager"]
        AM --> WF["WorkFlow (GPT-4o-mini)"]
        WF --> CV["CodeVerification (Claude via LiteLLM)"]
        CV --> FinalCode["Final index.html"]
    end

    subgraph ConsultantSystem["ai_consultant_agent"]
        UserQuery["Business Query"] --> LlmAgent["LlmAgent (Gemini-2.5-Flash)"]
        LlmAgent --> PXS["perplexity_search"]
        LlmAgent --> MDA["analyze_market_data"]
        LlmAgent --> SRA["generate_strategic_recommendations"]
    end
    
    style SelfEvolvingSystem fill:none
    style ConsultantSystem fill:none
```
**Sources:** [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md:45-51](), [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:10-13](), [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:87-194]()

### Governance and Trust Layers
To ensure safety in advanced agents, the repository includes patterns for intercepting agent actions and enforcing policies.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Policy as "Governance Layer (PolicyRule)"
    participant Tool as "Protected Tool (e.g. Filesystem)"
    
    Agent->>Policy: Request Action (e.g. write_file)
    Note over Policy: FilesystemPolicy.evaluate()
    alt Path Allowed
        Policy->>Tool: Execute Action
        Tool-->>Agent: Success
    else Path Denied
        Policy-->>Agent: PolicyResult (Decision.DENY)
    end
```
**Sources:** [advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py:37-134](), [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/multi_agent_trust_layer.py:100-164]()

## Featured System: AI Consultant Agent (Google ADK)

The AI Consultant Agent demonstrates the use of the **Google Agent Development Kit (ADK)** to build a multi-tool business advisor. It utilizes `LlmAgent` from `google.adk.agents` and integrates real-time search via Perplexity.

### System Components
*   **Perplexity Search Tool**: Conducts real-time web research using the "sonar" model [advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md:82]().
*   **Market Analysis Tool**: `analyze_market_data` processes queries to generate `MarketInsight` objects [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:79-133]().
*   **Strategy Tool**: `generate_strategic_recommendations` creates implementation roadmaps [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:135-192]().

**Sources:** [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:10-13](), [advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md:9-16]()

## Featured System: Web Scraping Agent (ScrapeGraphAI)

This agent uses `ScrapeGraphAI` to turn unstructured web content into structured data using natural language prompts.

| Implementation | Description | Pros/Cons |
| :--- | :--- | :--- |
| `ai_scrapper.py` | Uses `SmartScraperGraph` with OpenAI API | Fast, high quality, but has API costs |
| `local_ai_scrapper.py` | Uses local LLMs (Ollama/Llama) | Free, private, but hardware dependent |

**Sources:** [starter_ai_agents/web_scraping_ai_agent/README.md:12-25](), [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:29-37]()

## Technology Stack Overview

| Category | Components Used |
| :--- | :--- |
| **Agent Frameworks** | `google-adk`, `OpenAI Agents SDK`, `EvoAgentX`, `ScrapeGraphAI` |
| **Models** | `gemini-2.5-flash`, `gpt-4o-mini`, `Claude`, `Llama 3.2` |
| **Memory/Storage** | `Mem0`, `Qdrant` (Local), `InMemorySessionService` |
| **Interface** | `Streamlit`, `adk web` |

**Sources:** [advanced_ai_agents/single_agent_apps/ai_consultant_agent/requirements.txt:1-4](), [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py:21-32](), [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md:26-30]()

---

# Page: Research Agent with Gemini Interactions API

# Research Agent with Gemini Interactions API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py)

</details>



## Purpose and Scope

This page documents the Research Agent implementation that demonstrates Google's Interactions API capabilities through a multi-phase research workflow. The system showcases stateful conversation chaining, model mixing, background execution, and automatic visualization generation. For other RAG-based research systems, see [Gemini Agentic RAG](#3.1).

The Research Agent orchestrates three distinct phases: research planning with task decomposition, deep web research execution, and synthesis with automatic infographic generation. Each phase chains to the next via the `previous_interaction_id` parameter, maintaining context across the entire workflow without manual context window management.

Sources: [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md:1-13](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:1-40]()

## System Overview

The Research Agent implements a stateful, multi-model pipeline where each phase uses a specialized Gemini model optimized for its task. The system manages conversation state through Google's Interactions API, enabling context preservation across phase boundaries.

**Core Components:**

| Component | Model / Agent Identifier | Purpose |
|-----------|-------|---------|
| Planning Engine | `gemini-3-flash-preview` | Decomposes research goals into numbered tasks |
| Research Executor | `deep-research-pro-preview-12-2025` | Executes comprehensive web research with citations |
| Synthesis Engine | `gemini-3-pro-preview` | Generates structured executive reports |
| Visualization Generator | `gemini-3-pro-image-preview` | Creates whiteboard-style TL;DR infographics |

**Key Characteristics:**

- **Stateful**: Uses `previous_interaction_id` to chain phases [research_planner_executor_agent.py:60]().
- **Asynchronous**: Phase 2 executes in background with progress tracking [research_planner_executor_agent.py:12-18]().
- **Model-Optimized**: Each phase uses specialized model variant [README.md:46-53]().
- **Storage-Enabled**: All interactions persisted with `store=True` [research_planner_executor_agent.py:47]().

Sources: [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md:44-53](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:1-103]()

## Multi-Phase Architecture

### Phase Flow Diagram

```mermaid
graph TB
    User["User: Research Goal Input"]
    
    subgraph Phase1["Phase 1: Planning"]
        P1Input["research_goal text"]
        P1Model["gemini-3-flash-preview"]
        P1Tools["google_search tool"]
        P1Output["Numbered task list (5-8 items)"]
        P1State["st.session_state.plan_id"]
    end
    
    subgraph Phase2["Phase 2: Deep Research"]
        P2Input["selected tasks subset"]
        P2Agent["deep-research-pro-preview-12-2025"]
        P2Prev["previous_interaction_id=plan_id"]
        P2BG["background=True"]
        P2Output["Research results with sources"]
        P2State["st.session_state.research_id"]
    end
    
    subgraph Phase3["Phase 3: Synthesis"]
        P3InputA["research_text"]
        P3ModelA["gemini-3-pro-preview"]
        P3PrevA["previous_interaction_id=research_id"]
        P3OutputA["Executive report"]
        
        P3InputB["synthesis_text"]
        P3ModelB["gemini-3-pro-image-preview"]
        P3OutputB["TL;DR infographic image"]
    end
    
    User --> P1Input
    P1Input --> P1Model
    P1Model --> P1Tools
    P1Tools --> P1Output
    P1Output --> P1State
    
    P1State --> P2Input
    P2Input --> P2Agent
    P2Agent --> P2Prev
    P2Agent --> P2BG
    P2Prev --> P2Output
    P2BG --> P2Output
    P2Output --> P2State
    
    P2State --> P3InputA
    P3InputA --> P3ModelA
    P3ModelA --> P3PrevA
    P3PrevA --> P3OutputA
    
    P3OutputA --> P3InputB
    P3InputB --> P3ModelB
    P3ModelB --> P3OutputB
```

Sources: [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md:15-26](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:42-101]()

### Phase 1: Planning Engine

The planning phase generates a structured research plan from natural language goals. It uses the lightweight `gemini-3-flash-preview` model with `google_search` tool access [research_planner_executor_agent.py:47]().

**Implementation:**
The interaction is created using `client.interactions.create` [research_planner_executor_agent.py:47](). The system parses output using `parse_tasks()` which extracts numbered items via regex pattern `r'^(\d+)[\.\)\-]\s*(.+?)'` [research_planner_executor_agent.py:8-10]().

**Task Parsing:**

```mermaid
graph LR
    RawText["Raw model output text"]
    Regex["re.finditer(r'^(\d+)[\.\)\-]\s*(.+?)')"]
    TaskList["List of {'num': str, 'text': str}"]
    
    RawText --> Regex
    Regex --> TaskList
```

Sources: [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:44-49](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:8-10]()

### Phase 2: Deep Research Execution

Phase 2 executes selected research tasks using the specialized `deep-research-pro-preview-12-2025` agent [research_planner_executor_agent.py:60](). Unlike standard models, this agent is invoked with the `agent` parameter rather than `model` [README.md:95]().

**Unique Characteristics:**
- **Background Execution**: `background=True` enables async processing [research_planner_executor_agent.py:60]().
- **Context Chaining**: References Phase 1 via `previous_interaction_id=st.session_state.plan_id` [research_planner_executor_agent.py:60]().
- **Extended Duration**: May run 2-5 minutes for comprehensive research [README.md:94]().

**Background Execution Monitor:**
The `wait_for_completion()` function polls interaction status every 3 seconds using `client.interactions.get(iid)`, updating the Streamlit progress bar [research_planner_executor_agent.py:12-18]().

Sources: [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:57-64](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:12-18]()

### Phase 3: Synthesis and Visualization

Phase 3 generates a final report and a visual summary.

**Synthesis Sub-Phase:**
Uses `gemini-3-pro-preview` via Interactions API with context chaining to the research results [research_planner_executor_agent.py:74]().

**Visualization Sub-Phase:**
Uses `gemini-3-pro-image-preview` via the standard `client.models.generate_content` API [research_planner_executor_agent.py:80-81](). The infographic is extracted from the response candidates' parts as `inline_data.data` [research_planner_executor_agent.py:84-86]().

Sources: [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:71-89]()

## Stateful Conversation Management

### Interaction Chain Architecture

```mermaid
graph TB
    I1["client.interactions.create(model='gemini-3-flash-preview')"]
    I2["client.interactions.create(agent='deep-research-pro-preview-12-2025')"]
    I3["client.interactions.create(model='gemini-3-pro-preview')"]
    
    SS1["st.session_state.plan_id"]
    SS2["st.session_state.research_id"]
    SS3["st.session_state.synthesis_text"]
    
    I1 -->|"i.id"| SS1
    SS1 -->|"previous_interaction_id"| I2
    
    I2 -->|"i.id"| SS2
    SS2 -->|"previous_interaction_id"| I3
    
    I3 --> SS3
    
    Note1["Context automatically preserved\nby Interactions API"]
    Note1 -.-> I2
    Note1 -.-> I3
```

The system maintains state through Streamlit `st.session_state` which stores IDs and outputs between reruns [research_planner_executor_agent.py:24-25]().

**Session State Keys:**

| Key | Type | Purpose |
|-----|------|---------|
| `plan_id` | str | Interaction ID from Phase 1 [research_planner_executor_agent.py:48]() |
| `plan_text` | str | Raw planning output [research_planner_executor_agent.py:48]() |
| `tasks` | list | Parsed task dictionaries [research_planner_executor_agent.py:48]() |
| `research_id` | str | Interaction ID from Phase 2 [research_planner_executor_agent.py:62]() |
| `research_text` | str | Research results [research_planner_executor_agent.py:62]() |
| `synthesis_text` | str | Final report [research_planner_executor_agent.py:75]() |
| `infographic` | bytes | PNG image data [research_planner_executor_agent.py:86]() |

Sources: [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:24-25](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md:11]()

## Model Selection and Orchestration

### Model Capabilities Matrix

```mermaid
graph LR
    subgraph Input["Input Characteristics"]
        Simple["Simple decomposition\nFast response needed"]
        Complex["Complex synthesis\nLarge context"]
        Visual["Visual output\nImage generation"]
        Research["Web research\nMulti-source aggregation"]
    end
    
    subgraph Models["Model Selection"]
        Flash["gemini-3-flash-preview"]
        Pro["gemini-3-pro-preview"]
        ProImage["gemini-3-pro-image-preview"]
        DeepResearch["deep-research-pro-preview-12-2025"]
    end
    
    Simple --> Flash
    Complex --> Pro
    Visual --> ProImage
    Research --> DeepResearch
```

**API Method Differences:**
- **Interactions API**: Used for Phases 1, 2, and 3a via `client.interactions.create` [research_planner_executor_agent.py:47, 60, 74]().
- **Standard API**: Used for Phase 3b via `client.models.generate_content` [research_planner_executor_agent.py:80]().

Sources: [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md:44-53](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:47-81]()

## Background Execution Pattern

### Execution Flow

```mermaid
stateDiagram-v2
    [*] --> Submit: User submits research tasks
    Submit --> Create: client.interactions.create(background=True)
    Create --> Polling: wait_for_completion(client, i.id)
    
    state Polling {
        [*] --> Check: client.interactions.get(iid)
        Check --> InProgress: interaction.status == 'in_progress'
        InProgress --> Sleep: Update progress (3s)
        Sleep --> Check
        
        Check --> Complete: interaction.status != 'in_progress'
        Complete --> [*]
    }
    
    Polling --> Display: Return completed interaction
    Display --> [*]
```

The `wait_for_completion` function handles the polling logic, ensuring the UI remains responsive while the research agent performs its tasks [research_planner_executor_agent.py:12-18]().

Sources: [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:12-18](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:57-64]()

## User Interface Components

### Streamlit UI Flow

The interface is built using Streamlit [research_planner_executor_agent.py:21](). It uses a progressive disclosure pattern where each section is rendered only after the previous step's data is available in `st.session_state` [research_planner_executor_agent.py:52, 66, 70, 91]().

**Key UI Elements:**
- **Research Goal Input**: `st.text_area` for initial input [research_planner_executor_agent.py:43]().
- **Task Selection**: Dynamic checkboxes generated from `st.session_state.tasks` [research_planner_executor_agent.py:54]().
- **Progress Monitoring**: `st.progress` and `st.empty` (for status text) used within the polling loop [research_planner_executor_agent.py:13]().
- **Final Report**: Rendered using `st.markdown` with an `st.download_button` for markdown export [research_planner_executor_agent.py:92-101]().

Sources: [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:21-103]()

## Data Flow and Processing

### Helper Functions

The application utilizes two main helper functions for data extraction:
1. **`get_text(outputs)`**: Iterates through interaction outputs, checking for the `text` attribute and joining results [research_planner_executor_agent.py:6]().
2. **`parse_tasks(text)`**: Uses `re.finditer` to identify numbered tasks in the model's response and returns a list of dictionaries [research_planner_executor_agent.py:8-10]().

Sources: [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:6-10]()

### Error Handling

The implementation wraps major API calls in `try-except` blocks to handle network or model errors gracefully, displaying them via `st.error` [research_planner_executor_agent.py:49, 64, 76](). For the optional infographic generation, it uses `st.warning` to allow the main report synthesis to proceed even if image generation fails [research_planner_executor_agent.py:88]().

Sources: [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:46-89]()

---

# Page: Investment and Finance Agents

# Investment and Finance Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/multi_agent_apps/multi_agent_researcher/README.md](advanced_ai_agents/multi_agent_apps/multi_agent_researcher/README.md)
- [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/README.md](advanced_ai_agents/single_agent_apps/ai_customer_support_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_deep_research_agent/README.md](advanced_ai_agents/single_agent_apps/ai_deep_research_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_health_fitness_agent/README.md](advanced_ai_agents/single_agent_apps/ai_health_fitness_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_investment_agent/README.md](advanced_ai_agents/single_agent_apps/ai_investment_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py](advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py)
- [advanced_ai_agents/single_agent_apps/ai_investment_agent/requirements.txt](advanced_ai_agents/single_agent_apps/ai_investment_agent/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_journalist_agent/README.md](advanced_ai_agents/single_agent_apps/ai_journalist_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_meeting_agent/README.md](advanced_ai_agents/single_agent_apps/ai_meeting_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_movie_production_agent/README.md](advanced_ai_agents/single_agent_apps/ai_movie_production_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_personal_finance_agent/README.md](advanced_ai_agents/single_agent_apps/ai_personal_finance_agent/README.md)
- [starter_ai_agents/xai_finance_agent/README.md](starter_ai_agents/xai_finance_agent/README.md)
- [starter_ai_agents/xai_finance_agent/requirements.txt](starter_ai_agents/xai_finance_agent/requirements.txt)
- [starter_ai_agents/xai_finance_agent/xai_finance_agent.py](starter_ai_agents/xai_finance_agent/xai_finance_agent.py)

</details>



## Purpose and Scope

This document covers AI agents designed for financial analysis and investment research. These agents leverage Large Language Models (LLMs) to analyze stock data, generate investment reports, and provide actionable financial insights. The repository includes two implementations:

1.  **AI Investment Agent** (Advanced): A specialized investment analyst using OpenAI GPT-5.2 with `YFinanceTools` integration [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:1-27]().
2.  **xAI Finance Agent** (Starter): A general-purpose finance agent using xAI Grok-4 with web search capabilities [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:1-23]().

Both implementations use the `agno` framework and `AgentOS` for orchestration and UI generation [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:2-5](), [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:2-6]().

Sources: [advanced_ai_agents/single_agent_apps/ai_investment_agent/README.md:1-6](), [starter_ai_agents/xai_finance_agent/README.md:1-4]()

---

## System Overview

### Application Comparison

| Feature | AI Investment Agent | xAI Finance Agent |
| :--- | :--- | :--- |
| **Location** | `advanced_ai_agents/single_agent_apps/ai_investment_agent/` | `starter_ai_agents/xai_finance_agent/` |
| **LLM Provider** | OpenAI GPT-5.2 | xAI Grok-4 Fast |
| **Primary Tools** | `YFinanceTools` | `YFinanceTools`, `DuckDuckGoTools` |
| **Focus** | Investment analysis and stock research | General financial data with web search |
| **Complexity** | Advanced, specialized instructions | Starter, simple configuration |
| **Output Format** | Markdown tables with actionable insights | Tables for numerical data, bullet points for text |

Sources: [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:8-20](), [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:9-16]()

### High-Level Architecture

```mermaid
graph TB
    subgraph "AI_Investment_Agent_Advanced"
        User1["User Query"]
        InvestAgent["Agent (name: AI Investment Agent)"]
        GPT52["OpenAIChat (id: gpt-5.2-2025-12-11)"]
        YFinance1["YFinanceTools"]
        AgentOS1["AgentOS Web UI"]
        
        User1 --> AgentOS1
        AgentOS1 --> InvestAgent
        InvestAgent --> GPT52
        InvestAgent --> YFinance1
        YFinance1 --> YahooAPI1["Yahoo Finance API"]
        GPT52 --> Response1["Investment Report (Markdown Tables)"]
        Response1 --> AgentOS1
    end
    
    subgraph "xAI_Finance_Agent_Starter"
        User2["User Query"]
        FinanceAgent["Agent (name: xAI Finance Agent)"]
        Grok["xAI (id: grok-4-1-fast)"]
        YFinance2["YFinanceTools"]
        DDG["DuckDuckGoTools"]
        AgentOS2["AgentOS Web UI"]
        
        User2 --> AgentOS2
        AgentOS2 --> FinanceAgent
        FinanceAgent --> Grok
        FinanceAgent --> YFinance2
        FinanceAgent --> DDG
        YFinance2 --> YahooAPI2["Yahoo Finance API"]
        DDG --> WebSearch["Web Search"]
        Grok --> Response2["Financial Analysis (Tables & Bullets)"]
        Response2 --> AgentOS2
    end
```

Sources: [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:1-27](), [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:1-23]()

---

## AI Investment Agent (Advanced)

### Code Entity Architecture

```mermaid
graph LR
    subgraph "investment_agent_py"
        AgentInstance["agent = Agent()"]
        ModelConfig["model = OpenAIChat()"]
        ToolsConfig["tools = [YFinanceTools()]"]
        OSConfig["agent_os = AgentOS()"]
        AppInstance["app = agent_os.get_app()"]
        ServerCall["agent_os.serve()"]
        
        AgentInstance --> ModelConfig
        AgentInstance --> ToolsConfig
        OSConfig --> AgentInstance
        OSConfig --> AppInstance
        AppInstance --> ServerCall
    end
    
    subgraph "Agno_Framework_Classes"
        AgentClass["agno.agent.Agent"]
        OpenAIChatClass["agno.models.openai.OpenAIChat"]
        YFinanceClass["agno.tools.yfinance.YFinanceTools"]
        AgentOSClass["agno.os.AgentOS"]
        
        AgentInstance -.->|"instantiates"| AgentClass
        ModelConfig -.->|"instantiates"| OpenAIChatClass
        ToolsConfig -.->|"instantiates"| YFinanceClass
        OSConfig -.->|"instantiates"| AgentOSClass
    end
    
    subgraph "Configuration_Parameters"
        NameParam["name: AI Investment Agent"]
        DescParam["description: investment analyst"]
        InstructionsParam["instructions: [3 items]"]
        DebugParam["debug_mode: True"]
        MarkdownParam["markdown: True"]
        
        AgentInstance --> NameParam
        AgentInstance --> DescParam
        AgentInstance --> InstructionsParam
        AgentInstance --> DebugParam
        AgentInstance --> MarkdownParam
    end
```

Sources: [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:1-27]()

### Implementation Details

The AI Investment Agent is implemented in a single file at [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:1-27](). The agent is instantiated with specific configuration parameters:

**Agent Configuration:**

```python
agent = Agent(
    name="AI Investment Agent",
    model=OpenAIChat(id="gpt-5.2-2025-12-11"),
    tools=[YFinanceTools()],
    description="You are an investment analyst that researches stock prices, analyst recommendations, and stock fundamentals.",
    instructions=[...],
    debug_mode=True,
    markdown=True,
)
```

**Key Configuration Elements:**

| Parameter | Value | Purpose |
| :--- | :--- | :--- |
| `name` | "AI Investment Agent" | Agent identifier in AgentOS [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:9]() |
| `model` | `OpenAIChat(id="gpt-5.2-2025-12-11")` | Uses OpenAI's GPT-5.2 model [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:10]() |
| `tools` | `[YFinanceTools()]` | Access to Yahoo Finance stock data [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:11]() |
| `description` | Investment analyst role definition | Shapes agent behavior and responses [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:12]() |
| `instructions` | 3-item list | Formatting and content guidelines [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:13-17]() |
| `debug_mode` | `True` | Enables detailed logging [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:18]() |
| `markdown` | `True` | Enables markdown formatting in responses [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:19]() |

Sources: [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:8-20]()

### Agent Instructions

The agent receives three specific instructions that govern its output format and analysis approach:

1.  **Markdown Formatting**: `"Format your response using markdown and use tables to display data where possible."` [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:14]()
2.  **Comparative Analysis**: `"When comparing stocks, provide detailed analysis including price trends, fundamentals, and analyst recommendations."` [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:15]()
3.  **Actionable Insights**: `"Always provide actionable insights for investors."` [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:16]()

Sources: [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:13-17]()

---

## xAI Finance Agent (Starter)

### Code Entity Architecture

```mermaid
graph LR
    subgraph "xai_finance_agent_py"
        AgentInstance["agent = Agent()"]
        ModelConfig["model = xAI()"]
        ToolsList["tools = [...]"]
        YFTool["YFinanceTools()"]
        DDGTool["DuckDuckGoTools()"]
        OSConfig["agent_os = AgentOS()"]
        AppInstance["app = agent_os.get_app()"]
        ServerCall["agent_os.serve()"]
        
        AgentInstance --> ModelConfig
        AgentInstance --> ToolsList
        ToolsList --> YFTool
        ToolsList --> DDGTool
        OSConfig --> AgentInstance
        OSConfig --> AppInstance
        AppInstance --> ServerCall
    end
    
    subgraph "Agno_Framework_Classes"
        AgentClass["agno.agent.Agent"]
        xAIClass["agno.models.xai.xAI"]
        YFinanceClass["agno.tools.yfinance.YFinanceTools"]
        DDGClass["agno.tools.duckduckgo.DuckDuckGoTools"]
        AgentOSClass["agno.os.AgentOS"]
        
        AgentInstance -.->|"instantiates"| AgentClass
        ModelConfig -.->|"instantiates"| xAIClass
        YFTool -.->|"instantiates"| YFinanceClass
        DDGTool -.->|"instantiates"| DDGClass
        OSConfig -.->|"instantiates"| AgentOSClass
    end
    
    subgraph "Configuration_Parameters"
        NameParam["name: xAI Finance Agent"]
        ModelIDParam["id: grok-4-1-fast"]
        InstructionsParam["instructions: [1 item]"]
        DebugParam["debug_mode: True"]
        MarkdownParam["markdown: True"]
        
        AgentInstance --> NameParam
        ModelConfig --> ModelIDParam
        AgentInstance --> InstructionsParam
        AgentInstance --> DebugParam
        AgentInstance --> MarkdownParam
    end
```

Sources: [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:1-23]()

### Implementation Details

The xAI Finance Agent is implemented at [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:1-23](). It uses xAI's Grok model and includes web search capabilities:

**Agent Configuration:**

```python
agent = Agent(
    name="xAI Finance Agent",
    model = xAI(id="grok-4-1-fast"),
    tools=[DuckDuckGoTools(), YFinanceTools()],
    instructions = ["Always use tables to display financial/numerical data. For text data use bullet points and small paragraphs."],
    debug_mode = True,
    markdown = True,
)
```

**Key Differences from Investment Agent:**

| Aspect | xAI Finance Agent | AI Investment Agent |
| :--- | :--- | :--- |
| Model | `xAI(id="grok-4-1-fast")` [xai_finance_agent.py:11]() | `OpenAIChat(id="gpt-5.2-2025-12-11")` [investment_agent.py:10]() |
| Tools | `YFinanceTools()`, `DuckDuckGoTools()` [xai_finance_agent.py:12]() | `YFinanceTools()` [investment_agent.py:11]() |
| Instructions | 1 formatting instruction [xai_finance_agent.py:13]() | 3 detailed instructions [investment_agent.py:13-17]() |
| Purpose | General finance with web search | Specialized investment analysis |

Sources: [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:8-16](), [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:8-20]()

---

## Data Flow and Tool Invocation

### Request Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant AgentOS
    participant Agent
    participant LLM
    participant YFinanceTools
    participant YahooAPI
    
    User->>AgentOS: "Compare AAPL and MSFT"
    AgentOS->>Agent: Process query
    Agent->>LLM: Query with tools available
    LLM->>Agent: Plan: Need stock data
    Agent->>YFinanceTools: get_stock_price("AAPL")
    YFinanceTools->>YahooAPI: API Request
    YahooAPI-->>YFinanceTools: Price data
    YFinanceTools-->>Agent: Formatted data
    Agent->>YFinanceTools: get_stock_price("MSFT")
    YFinanceTools->>YahooAPI: API Request
    YahooAPI-->>YFinanceTools: Price data
    YFinanceTools-->>Agent: Formatted data
    Agent->>LLM: Generate analysis with data
    LLM-->>Agent: Markdown comparison table
    Agent-->>AgentOS: Formatted response
    AgentOS-->>User: Display in UI
```

Sources: [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:8-20](), [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:8-16]()

---

## Configuration and Deployment

### Dependencies

**AI Investment Agent Requirements** [advanced_ai_agents/single_agent_apps/ai_investment_agent/requirements.txt:1-3]():
*   `agno>=2.2.10`
*   `openai`
*   `yfinance`

**xAI Finance Agent Requirements** [starter_ai_agents/xai_finance_agent/requirements.txt:1-3]():
*   `agno>=2.2.10`
*   `duckduckgo-search`
*   `yfinance`

### Environment Variables

*   **AI Investment Agent**: Requires `OPENAI_API_KEY` [advanced_ai_agents/single_agent_apps/ai_investment_agent/README.md:32]().
*   **xAI Finance Agent**: Requires `XAI_API_KEY` [starter_ai_agents/xai_finance_agent/README.md:33]().

### Running the Agents

Both agents are served via `AgentOS` [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:23-27](), [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:19-23]():

```python
# UI for finance agent
agent_os = AgentOS(agents=[agent])
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="xai_finance_agent:app", reload=True)
```

The `serve` method launches a web interface accessible via the browser for interacting with the agent [advanced_ai_agents/single_agent_apps/ai_investment_agent/README.md:40](), [starter_ai_agents/xai_finance_agent/README.md:41]().

Sources: [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py:23-27](), [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:19-23]()

---

# Page: Web Scraping Agent

# Web Scraping Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md](advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md)
- [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/ai_Self-Evolving_agent.py](advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/ai_Self-Evolving_agent.py)
- [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/requirements.txt](advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/requirements.txt)
- [advanced_ai_agents/single_agent_apps/windows_use_autonomous_agent/README.md](advanced_ai_agents/single_agent_apps/windows_use_autonomous_agent/README.md)
- [advanced_llm_apps/thinkpath_chatbot_app/README.md](advanced_llm_apps/thinkpath_chatbot_app/README.md)
- [starter_ai_agents/openai_research_agent/README.md](starter_ai_agents/openai_research_agent/README.md)
- [starter_ai_agents/openai_research_agent/research_agent.py](starter_ai_agents/openai_research_agent/research_agent.py)
- [starter_ai_agents/web_scraping_ai_agent/README.md](starter_ai_agents/web_scraping_ai_agent/README.md)
- [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py](starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py)
- [starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py](starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py)
- [starter_ai_agents/web_scraping_ai_agent/requirements.txt](starter_ai_agents/web_scraping_ai_agent/requirements.txt)

</details>



## Purpose and Scope

This document describes the Web Scraping Agent, an AI-powered web scraping system that extracts structured data from websites using natural language prompts. The agent leverages **ScrapeGraph AI** technology to transform unstructured web content into structured data without requiring custom parsing logic or CSS selectors.

The system provides two distinct implementation approaches:
1.  **Local Library (Cloud LLM)**: Uses the `scrapegraphai` Python library with cloud-hosted models (e.g., OpenAI).
2.  **Local Library (Local LLM)**: Uses the `scrapegraphai` library with locally hosted models via Ollama (e.g., Llama 3.2).

**Sources:** [starter_ai_agents/web_scraping_ai_agent/README.md:1-7]()

---

## System Architecture

The Web Scraping Agent implements parallel architectures that share the same conceptual approach but differ in the execution environment of the Large Language Model (LLM). Both variants accept a website URL and a natural language extraction prompt, returning structured JSON data.

### Implementation Variants

"Natural Language to Code Entity Space" Mapping:
```mermaid
graph TB
    User["User Input:<br/>URL + Natural Language Prompt"]
    
    subgraph LocalLibraryCloudLLM["Local Library + Cloud LLM"]
        App1["ai_scrapper.py<br/>Streamlit Interface"]
        Config1["graph_config<br/>dict"]
        Graph1["SmartScraperGraph<br/>(scrapegraphai.graphs)"]
        LLM1["OpenAI API<br/>gpt-4o / gpt-5"]
    end
    
    subgraph LocalLibraryLocalLLM["Local Library + Local LLM"]
        App2["local_ai_scrapper.py<br/>Streamlit Interface"]
        Config2["graph_config<br/>dict"]
        Graph2["SmartScraperGraph<br/>(scrapegraphai.graphs)"]
        LLM2["Ollama<br/>llama3.2"]
        Embed2["Ollama Embeddings<br/>nomic-embed-text"]
    end
    
    User --> App1
    User --> App2
    
    App1 --> Graph1
    Graph1 --> LLM1
    
    App2 --> Graph2
    Graph2 --> LLM2
    Graph2 --> Embed2
    
    Graph1 --> Results1["Structured JSON Result"]
    Graph2 --> Results2["Structured JSON Result"]
```

**Sources:** [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:3-38](), [starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py:3-37]()

---

## Local Library Implementation

The local implementation uses the `scrapegraphai` library to perform web scraping operations. The logic is encapsulated in `SmartScraperGraph`, which orchestrates the scraping and extraction pipeline.

### Cloud-LLM Configuration (`ai_scrapper.py`)

The configuration structure defined in `ai_scrapper.py` specifies the OpenAI API settings:
- **`llm.api_key`**: OpenAI API authentication token provided via `st.text_input` [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:10-20]().
- **`llm.model`**: Selected model, either `gpt-4o` or `gpt-5` [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:13-21]().

### Local-LLM Configuration (`local_ai_scrapper.py`)

For fully local execution, the `graph_config` uses **Ollama** as the backend:
- **LLM**: `ollama/llama3.2` running at `http://localhost:11434` [starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py:12-15]().
- **Embeddings**: `ollama/nomic-embed-text` [starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py:18-19]().
- **Format**: Explicitly set to `json` to ensure structured output from the local model [starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py:14]().

**Sources:** [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:18-23](), [starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py:10-22]()

---

## Data Flow and Processing Pipeline

The following diagram illustrates how user input transforms into structured output through the `SmartScraperGraph` lifecycle:

```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit (ai_scrapper.py / local_ai_scrapper.py)
    participant SSG as SmartScraperGraph
    participant Provider as LLM Provider (OpenAI / Ollama)
    participant Scraper as ScrapeGraphAI Core
    
    User->>UI: Enter URL + Prompt
    UI->>SSG: Initialize(prompt, source, config)
    User->>UI: Click "Scrape"
    UI->>SSG: run()
    
    SSG->>Scraper: Fetch HTML/Markdown
    Scraper-->>SSG: Parsed Content
    
    SSG->>Provider: Send Content + Extraction Prompt
    Provider-->>SSG: Structured Data (JSON)
    
    SSG-->>UI: Result Object
    UI-->>User: st.write(result)
```

### Processing Stages

1.  **Input Collection**: Streamlit captures the target `url` and the `user_prompt` describing what to extract [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:25-27]().
2.  **Graph Initialization**: An instance of `SmartScraperGraph` is created, binding the prompt, source URL, and the `graph_config` [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:30-34]().
3.  **Execution**: The `smart_scraper_graph.run()` method is invoked, which internally handles the request, parsing, and LLM interaction [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:37]().
4.  **Result Rendering**: The final JSON result is displayed in the UI using `st.write()` [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:38]().

**Sources:** [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:25-38](), [starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py:24-37]()

---

## Use Cases and Examples

The agent is designed for four primary categories of extraction, as defined in the project documentation:

| Use Case | Example Prompt |
| :--- | :--- |
| **E-commerce** | "Extract product names, prices, and availability" [starter_ai_agents/web_scraping_ai_agent/README.md:59]() |
| **Content Aggregation** | "Extract article title, author, date, and main content" [starter_ai_agents/web_scraping_ai_agent/README.md:65]() |
| **Competitive Intel** | "Extract pricing, features, and updates" [starter_ai_agents/web_scraping_ai_agent/README.md:71]() |
| **Lead Generation** | "Find company names, emails, and phone numbers" [starter_ai_agents/web_scraping_ai_agent/README.md:77]() |

**Sources:** [starter_ai_agents/web_scraping_ai_agent/README.md:56-78]()

---

## Implementation Details

### Dependencies
The agent requires the following core libraries:
- `scrapegraphai`: The underlying scraping and graph orchestration framework.
- `playwright`: Used by ScrapeGraphAI for browser automation and rendering.
- `streamlit`: Used for the frontend interface.

**Sources:** [starter_ai_agents/web_scraping_ai_agent/requirements.txt:1-3]()

### Comparison of Local vs. Cloud LLM

| Feature | `ai_scrapper.py` (Cloud) | `local_ai_scrapper.py` (Local) |
| :--- | :--- | :--- |
| **LLM Backend** | OpenAI (GPT-4o/5) | Ollama (Llama 3.2) |
| **Cost** | API Usage Fees | Free (Hardware cost only) |
| **Privacy** | Data sent to OpenAI | Data stays local |
| **Setup** | API Key required | Ollama + Model download required |

**Sources:** [starter_ai_agents/web_scraping_ai_agent/README.md:16-24](), [starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py:10-22]()

---

# Page: Specialized Single Agents

# Specialized Single Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/README.md](advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/README.md)
- [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/multi_agent_trust_layer.py](advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/multi_agent_trust_layer.py)
- [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/requirements.txt](advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_agent_governance/README.md](advanced_ai_agents/single_agent_apps/ai_agent_governance/README.md)
- [advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py](advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py)
- [advanced_ai_agents/single_agent_apps/ai_agent_governance/requirements.txt](advanced_ai_agents/single_agent_apps/ai_agent_governance/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md](advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/__init__.py](advanced_ai_agents/single_agent_apps/ai_consultant_agent/__init__.py)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/agent.py](advanced_ai_agents/single_agent_apps/ai_consultant_agent/agent.py)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py](advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/requirements.txt](advanced_ai_agents/single_agent_apps/ai_consultant_agent/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py](advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py)
- [advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/README.md](advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/ai_email_gtm_reachout.py](advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/ai_email_gtm_reachout.py)
- [advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/requirements.txt](advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/README.md](advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/fraud_investigation_agent.py](advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/fraud_investigation_agent.py)
- [advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/requirements.txt](advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_health_fitness_agent/health_agent.py](advanced_ai_agents/single_agent_apps/ai_health_fitness_agent/health_agent.py)
- [advanced_ai_agents/single_agent_apps/ai_health_fitness_agent/requirements.txt](advanced_ai_agents/single_agent_apps/ai_health_fitness_agent/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_journalist_agent/journalist_agent.py](advanced_ai_agents/single_agent_apps/ai_journalist_agent/journalist_agent.py)
- [advanced_ai_agents/single_agent_apps/ai_journalist_agent/requirements.txt](advanced_ai_agents/single_agent_apps/ai_journalist_agent/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_personal_finance_agent/finance_agent.py](advanced_ai_agents/single_agent_apps/ai_personal_finance_agent/finance_agent.py)
- [advanced_ai_agents/single_agent_apps/ai_personal_finance_agent/requirements.txt](advanced_ai_agents/single_agent_apps/ai_personal_finance_agent/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_recipe_meal_planning_agent/README.md](advanced_ai_agents/single_agent_apps/ai_recipe_meal_planning_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_recipe_meal_planning_agent/ai_recipe_meal_planning_agent.py](advanced_ai_agents/single_agent_apps/ai_recipe_meal_planning_agent/ai_recipe_meal_planning_agent.py)
- [advanced_ai_agents/single_agent_apps/ai_recipe_meal_planning_agent/requirements.txt](advanced_ai_agents/single_agent_apps/ai_recipe_meal_planning_agent/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_startup_insight_fire1_agent/README.md](advanced_ai_agents/single_agent_apps/ai_startup_insight_fire1_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_startup_insight_fire1_agent/ai_startup_insight_fire1_agent.py](advanced_ai_agents/single_agent_apps/ai_startup_insight_fire1_agent/ai_startup_insight_fire1_agent.py)
- [advanced_ai_agents/single_agent_apps/ai_startup_insight_fire1_agent/requirements.txt](advanced_ai_agents/single_agent_apps/ai_startup_insight_fire1_agent/requirements.txt)

</details>



This section documents a collection of specialized single-agent applications designed for niche domains such as forensic auditing, business consulting, GTM (Go-To-Market) outreach, and investigative journalism. These agents leverage frameworks like **Agno**, **Google ADK**, and **Mem0** to perform complex, multi-step tasks that require domain-specific logic, real-time web research, and persistent memory.

## 1. AI Fraud Investigation Agent (Surelock Homes)

The **Surelock Homes** agent is an autonomous forensic auditor designed to detect anomalies in subsidized childcare provider records by cross-referencing licensing data with physical building constraints [advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/fraud_investigation_agent.py:1-4](). It operates on the principle that building codes are physical laws—if a building's square footage cannot legally accommodate its licensed capacity, it is flagged for investigation [advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/fraud_investigation_agent.py:59-64]().

### Implementation Details
The agent utilizes seven specialized tools to gather and analyze data:
*   **Socrata API**: Fetches Cook County property records including building square footage and lot size [advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/fraud_investigation_agent.py:32-36]().
*   **IL DCFS Scraper**: Queries the Illinois Department of Children and Family Services for provider licensing status and capacity [advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/fraud_investigation_agent.py:38-39]().
*   **Google Maps/Street View**: Conducts visual analysis to verify if an address matches the business type [advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/README.md:59-62]().
*   **Building Code Math**: Implements Illinois DCFS Title 89, Part 407 requirements (35 usable sq ft per child) [advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/fraud_investigation_agent.py:95-101]().

### Fraud Investigation Data Flow
The following diagram maps the investigation logic to the specific data sources and calculations used in the code.

**Diagram: Forensic Audit Workflow**
```mermaid
graph TD
    subgraph "External Data Space"
        Socrata["Socrata API (Cook County)"]
        DCFS["IL DCFS Sunshine Portal"]
        GMap["Google Maps API"]
    end

    subgraph "Code Entity Space"
        Search["Provider Search Tool"]
        Prop["Property Analysis Tool"]
        Math["Capacity Calculation (Part 407)"]
        Narrator["Agent.narrate_thinking()"]
    end

    DCFS --> Search
    Socrata --> Prop
    Search --> Math
    Prop --> Math
    GMap --> Narrator

    Math -- "building_sqft * 0.65 / 35" --> Result["Max Legal Capacity"]
    Result -- "Comparison with License" --> Narrator
```
Sources: [advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/fraud_investigation_agent.py:32-40](), [advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent/README.md:51-67]()

---

## 2. AI Consultant Agent

Built using the **Google ADK (Agent Development Kit)**, this agent provides market analysis and strategic recommendations [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:10-13](). It integrates **Perplexity AI** for real-time web research to ensure insights are based on current market conditions [advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md:11-14]().

### Key Components
*   **LlmAgent**: Orchestrates the consultation using the `gemini-2.5-flash` model [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:10-17]().
*   **analyze_market_data**: Simulates or processes search results to generate `MarketInsight` objects containing findings and confidence scores [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:87-133]().
*   **generate_strategic_recommendations**: Transforms insights into actionable items with priority levels and timelines [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:135-192]().

Sources: [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:10-20](), [advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md:80-88]()

---

## 3. AI Email GTM Reachout Agent

This agent automates the B2B sales funnel by discovering companies, finding decision-makers, and generating hyper-personalized cold emails [advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/README.md:6-7]().

### Technical Architecture
The system uses a `Workflow` pattern to sequence discovery and personalization [advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/ai_email_gtm_reachout.py:14]().
*   **Discovery**: Uses `ExaTools` to find companies based on industry categories (e.g., SaaS, E-commerce, Fintech) [advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/ai_email_gtm_reachout.py:11-194]().
*   **Templates**: Utilizes `DEPARTMENT_TEMPLATES` to tailor messaging for GTM, HR, Engineering, or Product roles [advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/ai_email_gtm_reachout.py:56-191]().
*   **Personalization**: Implements three levels (Basic, Medium, Deep) that adjust the depth of research included in the email [advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/README.md:130-134]().

Sources: [advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/ai_email_gtm_reachout.py:11-191](), [advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent/README.md:10-38]()

---

## 4. AI Customer Support Agent with Memory

This application demonstrates the use of **Mem0** for long-term user state retention in a customer support context [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py:3-9]().

### Memory Management
The `CustomerSupportAIAgent` class manages a connection to a **Qdrant** vector store [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py:18-32]().
*   **Memory Retrieval**: `memory.search()` is called before generating a response to pull relevant past interactions [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py:45]().
*   **Context Injection**: Past interactions are formatted into the system prompt to provide the LLM with "memory" of previous orders or issues [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py:48-59]().
*   **Synthetic Data**: The `generate_synthetic_data` function populates the memory with realistic order histories and preferences for testing [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py:82-125]().

Sources: [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py:18-69](), [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py:82-125]()

---

## 5. AI Journalist Agent

The Journalist Agent uses a `Team` of specialized agents to research and write New York Times-style articles [advanced_ai_agents/single_agent_apps/ai_journalist_agent/journalist_agent.py:12-13]().

### Team Structure
| Agent Name | Role | Tools Used |
| :--- | :--- | :--- |
| **Searcher** | Generates search terms and finds relevant URLs | `SerpApiTools` [advanced_ai_agents/single_agent_apps/ai_journalist_agent/journalist_agent.py:22-39]() |
| **Writer** | Extracts text and drafts the article (min 15 paragraphs) | `Newspaper4kTools` [advanced_ai_agents/single_agent_apps/ai_journalist_agent/journalist_agent.py:42-62]() |
| **Editor** | Orchestrates the team and refines the final draft | `Team` Orchestrator [advanced_ai_agents/single_agent_apps/ai_journalist_agent/journalist_agent.py:67-83]() |

**Diagram: Journalist Team Orchestration**
```mermaid
graph LR
    User["User Query"] --> Editor["Editor (Team)"]
    Editor --> Searcher["Searcher (Agent)"]
    Searcher -- "10 Relevant URLs" --> Editor
    Editor --> Writer["Writer (Agent)"]
    Writer -- "get_article_text()" --> Source["Web Content"]
    Source --> Writer
    Writer -- "Draft Article" --> Editor
    Editor -- "Final Polish" --> User
```
Sources: [advanced_ai_agents/single_agent_apps/ai_journalist_agent/journalist_agent.py:22-83]()

---

## 6. Agent Governance and Trust Layers

These components provide a security and compliance wrapper around single agents to prevent unauthorized actions [advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py:4-12]().

### Policy Enforcement
The `PolicyEngine` evaluates proposed actions against deterministic rules:
*   **FilesystemPolicy**: Restricts file access to allowed paths and blocks sensitive directories [advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py:88-134]().
*   **NetworkPolicy**: Implements domain allowlisting for API calls [advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py:137-186]().
*   **RateLimitPolicy**: Prevents resource exhaustion by limiting actions per minute [advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py:189-212]().

### Trust Scoring
The `Multi-Agent Trust Layer` tracks agent behavior via `TrustScore` [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/multi_agent_trust_layer.py:76-96]().
*   **Trust Levels**: Agents are categorized from `SUSPENDED` to `TRUSTED` based on a 0-1000 score [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/multi_agent_trust_layer.py:37-56]().
*   **Delegation Scope**: Defines what an agent can do when authority is delegated, including `allowed_actions` and `max_tokens` [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/multi_agent_trust_layer.py:100-137]().

Sources: [advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py:88-212](), [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/multi_agent_trust_layer.py:37-137]()

---

# Page: Multi-Agent Teams and Coordination

# Multi-Agent Teams and Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_competitor_intelligence_agent_team/README.md](advanced_ai_agents/multi_agent_apps/agent_teams/ai_competitor_intelligence_agent_team/README.md)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_finance_agent_team/README.md](advanced_ai_agents/multi_agent_apps/agent_teams/ai_finance_agent_team/README.md)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_game_design_agent_team/README.md](advanced_ai_agents/multi_agent_apps/agent_teams/ai_game_design_agent_team/README.md)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_legal_agent_team/README.md](advanced_ai_agents/multi_agent_apps/agent_teams/ai_legal_agent_team/README.md)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_real_estate_agent_team/ai_real_estate_agent_team.py](advanced_ai_agents/multi_agent_apps/agent_teams/ai_real_estate_agent_team/ai_real_estate_agent_team.py)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_real_estate_agent_team/local_ai_real_estate_agent_team.py](advanced_ai_agents/multi_agent_apps/agent_teams/ai_real_estate_agent_team/local_ai_real_estate_agent_team.py)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_real_estate_agent_team/requirements.txt](advanced_ai_agents/multi_agent_apps/agent_teams/ai_real_estate_agent_team/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_recruitment_agent_team/README.md](advanced_ai_agents/multi_agent_apps/agent_teams/ai_recruitment_agent_team/README.md)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_recruitment_agent_team/ai_recruitment_agent_team.py](advanced_ai_agents/multi_agent_apps/agent_teams/ai_recruitment_agent_team/ai_recruitment_agent_team.py)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_recruitment_agent_team/requirements.txt](advanced_ai_agents/multi_agent_apps/agent_teams/ai_recruitment_agent_team/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/README.md](advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/README.md)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/__init__.py](advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/__init__.py)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/agent.py](advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/agent.py)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/requirements.txt](advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_services_agency/README.md](advanced_ai_agents/multi_agent_apps/agent_teams/ai_services_agency/README.md)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_services_agency/agency.py](advanced_ai_agents/multi_agent_apps/agent_teams/ai_services_agency/agency.py)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_services_agency/requirements.txt](advanced_ai_agents/multi_agent_apps/agent_teams/ai_services_agency/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_teaching_agent_team/requirements.txt](advanced_ai_agents/multi_agent_apps/agent_teams/ai_teaching_agent_team/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_teaching_agent_team/teaching_agent_team.py](advanced_ai_agents/multi_agent_apps/agent_teams/ai_teaching_agent_team/teaching_agent_team.py)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_travel_planner_agent_team/client/app/plan/page.tsx](advanced_ai_agents/multi_agent_apps/agent_teams/ai_travel_planner_agent_team/client/app/plan/page.tsx)
- [advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_coding_agent_team/README.md](advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_coding_agent_team/README.md)
- [advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_coding_agent_team/ai_coding_agent_o3.py](advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_coding_agent_team/ai_coding_agent_o3.py)
- [advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_coding_agent_team/requirements.txt](advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_coding_agent_team/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_design_agent_team/README.md](advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_design_agent_team/README.md)
- [advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_design_agent_team/design_agent_team.py](advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_design_agent_team/design_agent_team.py)
- [advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_design_agent_team/requirements.txt](advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_design_agent_team/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/ai_aqi_analysis_agent/ai_aqi_analysis_agent_gradio.py](advanced_ai_agents/multi_agent_apps/ai_aqi_analysis_agent/ai_aqi_analysis_agent_gradio.py)
- [advanced_ai_agents/multi_agent_apps/ai_aqi_analysis_agent/ai_aqi_analysis_agent_streamlit.py](advanced_ai_agents/multi_agent_apps/ai_aqi_analysis_agent/ai_aqi_analysis_agent_streamlit.py)
- [advanced_ai_agents/multi_agent_apps/ai_aqi_analysis_agent/requirements.txt](advanced_ai_agents/multi_agent_apps/ai_aqi_analysis_agent/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/ai_domain_deep_research_agent/README.md](advanced_ai_agents/multi_agent_apps/ai_domain_deep_research_agent/README.md)
- [advanced_ai_agents/multi_agent_apps/ai_domain_deep_research_agent/ai_domain_deep_research_agent.py](advanced_ai_agents/multi_agent_apps/ai_domain_deep_research_agent/ai_domain_deep_research_agent.py)
- [advanced_ai_agents/multi_agent_apps/ai_domain_deep_research_agent/requirements.txt](advanced_ai_agents/multi_agent_apps/ai_domain_deep_research_agent/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/ai_email_gtm_outreach_agent/ai_email_gtm_outreach_agent.py](advanced_ai_agents/multi_agent_apps/ai_email_gtm_outreach_agent/ai_email_gtm_outreach_agent.py)
- [advanced_ai_agents/multi_agent_apps/ai_email_gtm_outreach_agent/requirements.txt](advanced_ai_agents/multi_agent_apps/ai_email_gtm_outreach_agent/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/ai_financial_coach_agent/ai_financial_coach_agent.py](advanced_ai_agents/multi_agent_apps/ai_financial_coach_agent/ai_financial_coach_agent.py)
- [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/README.md](advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/README.md)
- [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/__init__.py](advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/__init__.py)
- [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/agent.py](advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/agent.py)
- [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/tools.py](advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/tools.py)
- [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/.env.example](advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/.env.example)
- [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/README.md](advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/README.md)
- [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/.gitignore](advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/.gitignore)
- [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/next-env.d.ts](advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/next-env.d.ts)
- [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/package-lock.json](advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/package-lock.json)
- [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/package.json](advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/package.json)
- [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/src/app/globals.css](advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/src/app/globals.css)
- [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/src/app/page.tsx](advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/src/app/page.tsx)
- [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/tsconfig.json](advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/frontend/tsconfig.json)
- [advanced_ai_agents/multi_agent_apps/devpulse_ai/README.md](advanced_ai_agents/multi_agent_apps/devpulse_ai/README.md)
- [advanced_ai_agents/multi_agent_apps/devpulse_ai/agents/__init__.py](advanced_ai_agents/multi_agent_apps/devpulse_ai/agents/__init__.py)
- [advanced_ai_agents/multi_agent_apps/devpulse_ai/agents/relevance_agent.py](advanced_ai_agents/multi_agent_apps/devpulse_ai/agents/relevance_agent.py)
- [advanced_ai_agents/multi_agent_apps/devpulse_ai/agents/risk_agent.py](advanced_ai_agents/multi_agent_apps/devpulse_ai/agents/risk_agent.py)
- [advanced_ai_agents/multi_agent_apps/devpulse_ai/agents/signal_collector.py](advanced_ai_agents/multi_agent_apps/devpulse_ai/agents/signal_collector.py)
- [advanced_ai_agents/multi_agent_apps/devpulse_ai/agents/synthesis_agent.py](advanced_ai_agents/multi_agent_apps/devpulse_ai/agents/synthesis_agent.py)
- [advanced_ai_agents/multi_agent_apps/devpulse_ai/main.py](advanced_ai_agents/multi_agent_apps/devpulse_ai/main.py)
- [advanced_ai_agents/multi_agent_apps/devpulse_ai/requirements.txt](advanced_ai_agents/multi_agent_apps/devpulse_ai/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/devpulse_ai/streamlit_app.py](advanced_ai_agents/multi_agent_apps/devpulse_ai/streamlit_app.py)
- [advanced_ai_agents/multi_agent_apps/devpulse_ai/verify.py](advanced_ai_agents/multi_agent_apps/devpulse_ai/verify.py)
- [advanced_ai_agents/multi_agent_apps/multi_agent_researcher/requirements.txt](advanced_ai_agents/multi_agent_apps/multi_agent_researcher/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/multi_agent_researcher/research_agent.py](advanced_ai_agents/multi_agent_apps/multi_agent_researcher/research_agent.py)
- [advanced_ai_agents/multi_agent_apps/multi_agent_researcher/research_agent_llama3.py](advanced_ai_agents/multi_agent_apps/multi_agent_researcher/research_agent_llama3.py)
- [advanced_ai_agents/multi_agent_apps/product_launch_intelligence_agent/README.md](advanced_ai_agents/multi_agent_apps/product_launch_intelligence_agent/README.md)
- [advanced_ai_agents/multi_agent_apps/product_launch_intelligence_agent/product_launch_intelligence_agent.py](advanced_ai_agents/multi_agent_apps/product_launch_intelligence_agent/product_launch_intelligence_agent.py)
- [advanced_ai_agents/multi_agent_apps/product_launch_intelligence_agent/requirements.txt](advanced_ai_agents/multi_agent_apps/product_launch_intelligence_agent/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/trust_gated_agent_team/README.md](advanced_ai_agents/multi_agent_apps/trust_gated_agent_team/README.md)
- [advanced_ai_agents/multi_agent_apps/trust_gated_agent_team/requirements.txt](advanced_ai_agents/multi_agent_apps/trust_gated_agent_team/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/trust_gated_agent_team/trust_gated_agents.py](advanced_ai_agents/multi_agent_apps/trust_gated_agent_team/trust_gated_agents.py)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/app/page.tsx](advanced_llm_apps/multimodal_video_moment_finder/frontend/app/page.tsx)
- [rag_tutorials/agentic_rag_math_agent/config/.env.example](rag_tutorials/agentic_rag_math_agent/config/.env.example)

</details>



Multi-agent systems in this repository leverage specialized coordination patterns to decompose complex problems into manageable tasks handled by expert agents. These systems utilize frameworks like **Google ADK**, **Agno**, and **CopilotKit** to manage state, tool execution, and inter-agent communication.

## Coordination Patterns

The codebase implements three primary coordination patterns:

1.  **Coordinator/Dispatcher**: A root agent analyzes the request and routes it to specific specialists or sub-pipelines [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/agent.py:1-10]().
2.  **Sequential Pipeline**: Agents operate in a fixed order, where the output of one agent serves as the context for the next [advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/agent.py:4-8]().
3.  **Collaborative Team**: Multiple agents work in parallel or iteratively, sharing a global state or toolset to produce a unified output [advanced_ai_agents/multi_agent_apps/product_launch_intelligence_agent/product_launch_intelligence_agent.py:112-129]().

### Code-to-Entity Mapping: Home Renovation Multi-Agent System
The Home Renovation Planner demonstrates the **Coordinator/Dispatcher** pattern combined with a **Sequential Pipeline**.

| System Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Root Coordinator** | `SequentialAgent` | Manages the flow between specialized agents [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/agent.py:120-124](). |
| **Visual Assessor** | `LlmAgent` | Analyzes layout and condition from photos [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/README.md:21-24](). |
| **Design Planner** | `LlmAgent` | Specifies materials, colors, and fixtures [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/README.md:26-29](). |
| **Project Coordinator** | `LlmAgent` | Generates the roadmap and triggers rendering tools [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/README.md:31-34](). |

**Sources:** [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/agent.py:1-124](), [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/README.md:17-35]()

---

## SEO Audit and Competitive Analysis

The SEO Audit team utilizes a sequential workflow to perform technical scraping, competitive research, and advisory synthesis.

### Data Flow Diagram: SEO Audit Team
This diagram maps the natural language intent to the specific `LlmAgent` instances and their associated `AgentTool` definitions.

```mermaid
graph TD
    User["User Input (URL)"] --> Audit["Page Auditor (LlmAgent)"]
    Audit -- "Uses firecrawl_scrape" --> FC["FirecrawlTools (MCPToolset)"]
    FC --> Audit
    Audit -- "AuditResults & TargetKeywords" --> SERP["SERP Analyst (LlmAgent)"]
    SERP -- "Uses google_search" --> GS["search_executor_agent (LlmAgent)"]
    GS --> SERP
    SERP -- "SerpAnalysis" --> Advisor["Optimization Advisor (LlmAgent)"]
    Advisor -- "Final Report" --> Output["Markdown SEO Report"]

    subgraph "Code Entity Space"
        Audit
        SERP
        Advisor
        GS
        FC
    end
```

**Implementation Details:**
*   **Page Auditor**: Scrapes the target URL using the `firecrawl_toolset` [advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/agent.py:139-152](). It outputs structured data defined by `AuditResults` and `TargetKeywords` [advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/agent.py:39-85]().
*   **SERP Analyst**: Receives keywords from the auditor and executes competitive analysis via the `google_search_tool` [advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/agent.py:171]().
*   **Optimization Advisor**: Synthesizes the previous outputs into `OptimizationRecommendation` objects [advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/agent.py:125-132]().

**Sources:** [advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team/agent.py:4-171]()

---

## Negotiation Battle Simulator

This system simulates a real-time negotiation between two agents (Buyer and Seller) managed by a "Battle Master" orchestrator.

### Negotiation Logic and State Management
The system uses **AG-UI** to stream agent actions and tool calls to a reactive frontend [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/README.md:9-14]().

```mermaid
sequenceDiagram
    participant BM as Battle Master (Orchestrator)
    participant B as Buyer Agent
    participant S as Seller Agent
    participant FE as Next.js Frontend (AG-UI)

    BM->>BM: configure_negotiation()
    BM->>B: buyer_make_offer()
    B-->>FE: Stream Action (AG-UI Protocol)
    B->>BM: Offer Price
    BM->>S: seller_respond()
    S-->>FE: Stream Action (AG-UI Protocol)
    S->>BM: Counter-Offer
    BM->>BM: Check for 'Deal' or 'Walkaway'
```

**Key Components:**
*   **Personalities**: 8 unique profiles (e.g., "Shark Steve", "Cool-Hand Casey") with distinct negotiation styles [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/README.md:100-117]().
*   **Tools**: `buyer_make_offer` and `seller_respond` are the core functions that drive the turn-based interaction [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/README.md:43-47]().
*   **Frontend Integration**: Uses **CopilotKit** to sync agent state bidirectionally with the UI [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/README.md:14-25]().

**Sources:** [advanced_ai_agents/multi_agent_apps/ai_negotiation_battle_simulator/README.md:1-200]()

---

## Domain Research and Governance

The Deep Research Agent coordinates research by generating sub-questions and executing targeted searches.

### Deep Research Workflow
1.  **Question Generation**: The `Question Generator` agent breaks a topic into 5 specific yes/no research questions [advanced_ai_agents/multi_agent_apps/ai_domain_deep_research_agent/ai_domain_deep_research_agent.py:82-91]().
2.  **Parallel Research**: The `research_question` function initializes a new `Agent` for each question, utilizing `PERPLEXITYAI_PERPLEXITY_AI_SEARCH` and `COMPOSIO_SEARCH_TAVILY_SEARCH` tools [advanced_ai_agents/multi_agent_apps/ai_domain_deep_research_agent/ai_domain_deep_research_agent.py:118-126]().
3.  **Synthesis**: The `Report Compiler` agent uses the `GOOGLEDOCS_CREATE_DOCUMENT_MARKDOWN` tool to generate a final McKinsey-style report in Google Docs [advanced_ai_agents/multi_agent_apps/ai_domain_deep_research_agent/ai_domain_deep_research_agent.py:136-162]().

### Signal Intelligence (DevPulseAI)
DevPulseAI implements a governance-style pipeline for technical signal processing:
*   **SignalCollector**: Normalizes raw data from GitHub, ArXiv, and HackerNews [advanced_ai_agents/multi_agent_apps/devpulse_ai/streamlit_app.py:106-142]().
*   **RelevanceAgent**: Scores signals for technical importance [advanced_ai_agents/multi_agent_apps/devpulse_ai/streamlit_app.py:148-150]().
*   **RiskAgent**: Assesses security risks and concerns [advanced_ai_agents/multi_agent_apps/devpulse_ai/streamlit_app.py:153-155]().
*   **SynthesisAgent**: Generates an executive summary and actionable recommendations [advanced_ai_agents/multi_agent_apps/devpulse_ai/streamlit_app.py:158-167]().

**Sources:** [advanced_ai_agents/multi_agent_apps/ai_domain_deep_research_agent/ai_domain_deep_research_agent.py:80-162](), [advanced_ai_agents/multi_agent_apps/devpulse_ai/streamlit_app.py:100-170]()

---

## Summary of Agent Roles in Multi-Agent Teams

| App Name | Orchestrator Framework | Agent Roles |
| :--- | :--- | :--- |
| **Product Launch Intel** | Agno Team | `Product Launch Analyst`, `Market Sentiment Specialist`, `Launch Metrics Specialist` [advanced_ai_agents/multi_agent_apps/product_launch_intelligence_agent/product_launch_intelligence_agent.py:46-110]() |
| **Home Renovation** | Google ADK | `Visual Assessor`, `Design Planner`, `Project Coordinator`, `InfoAgent` [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/agent.py:111-140]() |
| **AI Services Agency** | OpenAI Schema | `CEO`, `CTO`, `Product Manager`, `Developer`, `Client Success` [advanced_ai_agents/multi_agent_apps/agent_teams/ai_services_agency/README.md:11-37]() |
| **Design Agent Team** | Agno | `vision_agent`, `ux_agent`, `market_agent` [advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_design_agent_team/design_agent_team.py:17-61]() |

**Sources:** [advanced_ai_agents/multi_agent_apps/product_launch_intelligence_agent/product_launch_intelligence_agent.py:46-110](), [advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent/agent.py:111-140](), [advanced_ai_agents/multi_agent_apps/agent_teams/ai_services_agency/README.md:11-37](), [advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_design_agent_team/design_agent_team.py:17-61]()

---

# Page: Autonomous and Game-Playing Agents

# Autonomous and Game-Playing Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1/ai_3dpygame_r1.py](advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1/ai_3dpygame_r1.py)
- [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1/requirements.txt](advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1/requirements.txt)
- [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/README.md](advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/README.md)
- [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/app.py](advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/app.py)
- [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/requirements.txt](advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md](advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md)
- [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/ai_Self-Evolving_agent.py](advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/ai_Self-Evolving_agent.py)
- [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/requirements.txt](advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_system_architect_r1/ai_system_architect_r1.py](advanced_ai_agents/single_agent_apps/ai_system_architect_r1/ai_system_architect_r1.py)
- [advanced_ai_agents/single_agent_apps/windows_use_autonomous_agent/README.md](advanced_ai_agents/single_agent_apps/windows_use_autonomous_agent/README.md)
- [advanced_llm_apps/thinkpath_chatbot_app/README.md](advanced_llm_apps/thinkpath_chatbot_app/README.md)
- [starter_ai_agents/openai_research_agent/README.md](starter_ai_agents/openai_research_agent/README.md)
- [starter_ai_agents/openai_research_agent/research_agent.py](starter_ai_agents/openai_research_agent/research_agent.py)
- [starter_ai_agents/web_scraping_ai_agent/README.md](starter_ai_agents/web_scraping_ai_agent/README.md)
- [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py](starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py)
- [starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py](starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py)
- [starter_ai_agents/web_scraping_ai_agent/requirements.txt](starter_ai_agents/web_scraping_ai_agent/requirements.txt)

</details>



This section documents autonomous agents capable of independent task execution, including game-playing agents (3D PyGame, Tic-Tac-Toe), GUI automation for Windows, and self-evolving agentic workflows. These applications demonstrate the shift from simple request-response cycles to agents that can reason, plan, and interact with external environments or their own internal logic to achieve complex goals.

## 3D PyGame Visualizer with DeepSeek R1

The **AI 3D Visualizer** is a dual-model autonomous system that generates PyGame code using DeepSeek R1's reasoning capabilities and executes it in a browser-based environment using an automation agent.

### Implementation Logic
The system uses a "Reasoning + Extraction + Execution" pipeline:
1.  **Reasoning**: `deepseek-reasoner` generates the logic and code for the visualization based on a user prompt [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1/ai_3dpygame_r1.py:77-84]().
2.  **Extraction**: An `AgnoAgent` (using `gpt-4o`) extracts raw Python code from the reasoning trace [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1/ai_3dpygame_r1.py:94-110]().
3.  **Autonomous Execution**: A `browser-use` agent suite automates the interaction with [Trinket.io](https://trinket.io/features/pygame).

### Browser Automation Workflow
The `run_pygame_on_trinket` function orchestrates four distinct browser agents to perform the visualization [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1/ai_3dpygame_r1.py:128-178]():
*   `agent1`: Navigates to the PyGame editor.
*   `coder`: Clears the editor and pastes the `extracted_code`.
*   `executor`: Clicks the "Run" button.
*   `viewer`: Monitors the output for 10 seconds.

### Data Flow: Natural Language to Browser Action
The following diagram illustrates how the user's natural language query is transformed into a live 3D visualization.

**3D PyGame Visualization Pipeline**
```mermaid
graph TD
    UserQuery["User Query (Natural Language)"] --> DS_Reasoner["deepseek-reasoner (OpenAI Client)"]
    DS_Reasoner --> ReasoningTrace["reasoning_content"]
    
    subgraph "Extraction Phase"
        ReasoningTrace --> Agno_Extractor["AgnoAgent (openai_agent)"]
        Agno_Extractor --> ExtractedCode["extracted_code (Raw Python)"]
    end
    
    subgraph "Browser Execution (browser-use)"
        ExtractedCode --> CoderAgent["Coder Agent (Agent Task)"]
        CoderAgent --> TrinketEditor["Trinket.io Code Editor"]
        TrinketEditor --> ExecutorAgent["Executor Agent"]
        ExecutorAgent --> PyGameOutput["Live Visualization"]
    end
```
Sources: [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1/ai_3dpygame_r1.py:65-178]()

---

## Agentic Tic-Tac-Toe

This application facilitates a competitive environment where two AI agents, potentially powered by different LLMs (OpenAI, Anthropic, Google, Groq), play Tic-Tac-Toe against each other [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/app.py:67-76]().

### Core Components
*   **TicTacToeBoard**: A utility class (imported from `utils.py`) that maintains the 3x3 grid state and validates moves [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/app.py:134]().
*   **get_tic_tac_toe_players**: A factory function that instantiates two `AgnoAgent` objects configured with specific player personas (X and O) [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/app.py:128-133]().
*   **Referee Logic**: The system acts as a master agent, passing the board state to the current player, receiving a move, and updating the state [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/README.md:71-77]().

### Game Execution Loop
The game is managed via Streamlit session state, allowing for pausing and resuming [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/app.py:141-146](). It uses `nest_asyncio` to handle the asynchronous agent calls within the Streamlit lifecycle [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/app.py:20]().

Sources: [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/app.py:1-161](), [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent/README.md:69-84]()

---

## Self-Evolving AI Agent

Built on the **EvoAgentX** framework, this application transforms a single high-level goal into a functioning program by automatically generating and refining its own multi-agent workflow [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md:3-6]().

### Key Architecture Entities
*   **WorkFlowGenerator**: Analyzes the natural language goal and designs the necessary agents and sequence of steps [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md:13]().
*   **AgentManager**: Instantiates the agents defined by the generator [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md:14]().
*   **CodeVerification**: A cross-model verification step. If `gpt-4o-mini` generates the code, a separate pass (e.g., Anthropic Claude) reviews and repairs the output [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md:15]().

### Workflow Evolution
The system does not rely on hand-coded agent interactions. Instead, it follows a self-correcting cycle:
1.  **Plan**: `WorkFlowGenerator` creates a graph.
2.  **Execute**: `WorkFlow` runs the graph via `AgentManager`.
3.  **Refine**: `CodeVerification` identifies bugs and triggers repairs [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md:45-51]().

**Self-Evolving Workflow Diagram**
```mermaid
graph LR
    Goal["Natural Language Goal"] --> WFG["WorkFlowGenerator"]
    WFG --> WF_Graph["Workflow Graph (Agents/Steps)"]
    WF_Graph --> AM["AgentManager (gpt-4o-mini)"]
    AM --> InitialCode["Generated Code"]
    InitialCode --> CV["CodeVerification (Claude)"]
    CV -- "Bugs Found" --> AM
    CV -- "Verified" --> FinalOutput["Final index.html"]
```
Sources: [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md:1-58]()

---

## Windows GUI Automation Agent

The **Windows Use Autonomous Agent** leverages the `browser-use` pattern adapted for desktop environments. It allows an LLM to "see" the Windows GUI and interact with native applications through mouse clicks and keyboard events.

*   **Technology Stack**: Uses the `browser-use` framework's underlying interaction logic applied to desktop coordinates.
*   **Capabilities**: Can open local applications, manipulate files, and perform cross-app workflows (e.g., "Open Excel, copy data, and paste into a browser form").

Sources: [advanced_ai_agents/single_agent_apps/windows_use_autonomous_agent/README.md]()

---

## Web Scraping Autonomous Agent

This agent utilizes **ScrapeGraphAI** to convert websites into structured data using natural language prompts, bypassing the need for manual selector/Xpath definition [starter_ai_agents/web_scraping_ai_agent/README.md:6]().

### Core Class: SmartScraperGraph
The `SmartScraperGraph` class is the primary interface for autonomous scraping. It takes a `prompt`, a `source` (URL), and a `config` (LLM details) to execute the extraction [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:30-34]().

### Execution Modes
*   **Cloud Mode**: Uses `gpt-4o` or `gpt-5` via OpenAI API [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:13-23]().
*   **Local Mode**: Uses local models (e.g., via Ollama) to ensure data privacy and zero API costs [starter_ai_agents/web_scraping_ai_agent/README.md:16-19]().

Sources: [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:1-38](), [starter_ai_agents/web_scraping_ai_agent/README.md:82-89]()

---

# Page: Earnings Call Analyst and News Agents

# Earnings Call Analyst and News Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/services/social_media_service.py](advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/services/social_media_service.py)
- [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/browser_crawler.py](advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/browser_crawler.py)
- [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/social/x_post_extractor.py](advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/social/x_post_extractor.py)
- [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/social/x_scraper.py](advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/social/x_scraper.py)
- [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/utils/crawl_url.py](advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/utils/crawl_url.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/.env.example](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/.env.example)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/README.md](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/README.md)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/__init__.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/__init__.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/adk_runtime.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/adk_runtime.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/agent.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/agent.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/assets/earnings-call-analyst-agent-architecture.png](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/assets/earnings-call-analyst-agent-architecture.png)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/app.js](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/app.js)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/index.html](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/index.html)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/server.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/server.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/research.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/research.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/tests/test_core_contracts.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/tests/test_core_contracts.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/youtube_ingest.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/youtube_ingest.py)

</details>



This section documents specialized agentic systems designed for financial and news intelligence. It covers the **Earnings Call Analyst Agent**, a production-grade workspace that synchronizes AI insights with YouTube playback, and the **Beifong News and Podcast system**, which provides multi-agent pipelines for social media scraping, news crawling, and content synthesis.

## Earnings Call Analyst Agent

The Earnings Call Analyst Agent transforms YouTube earnings call videos into an interactive analyst workspace. It utilizes the Google Agent Development Kit (ADK) to orchestrate research and signal detection, anchoring every insight to specific timestamps in the call transcript [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/README.md:1-5]().

### System Architecture and Data Flow

The system operates through a sequential pipeline: ingestion, research, and analysis.

1.  **Ingestion**: Extracts video metadata and retrieves transcripts. If YouTube captions are unavailable, it triggers an ADK-powered audio transcription fallback [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/youtube_ingest.py:135-145]().
2.  **Research**: Builds a "Research Pack" containing company identity (ticker, peers), SEC filing context, and recent market news [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/server.py:163-164]().
3.  **Analysis**: The `root_agent` (an `LlmAgent`) processes transcript chunks and research context to generate high-signal "Analyst Cards" [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/agent.py:26-36]().

#### Data Flow Diagram
The following diagram illustrates the transition from raw YouTube data to the structured `AnalysisSession` used by the frontend.

**Earnings Call Analyst Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        YT_URL["YouTube URL"]
        YT_CAP["YouTube Captions"]
        AUD_FALL["Audio Stream (Fallback)"]
    end

    subgraph "Code Entity Space"
        SERVER["server.py: _run_session"]
        INGEST["youtube_ingest.py: load_transcript"]
        ADK_TRANS["youtube_ingest.py: transcribe_audio_with_adk"]
        RES_BUILD["research.py: build_research_pack"]
        AGENT_INS["agent.py: generate_insights"]
        ROOT_AGENT["agent.py: root_agent (LlmAgent)"]
        SCHEMAS["schemas.py: AnalysisSession"]
    end

    YT_URL --> SERVER
    SERVER --> INGEST
    INGEST -- "No Captions" --> ADK_TRANS
    ADK_TRANS --> ROOT_AGENT
    INGEST --> RES_BUILD
    RES_BUILD --> AGENT_INS
    AGENT_INS --> ROOT_AGENT
    ROOT_AGENT --> SCHEMAS
    SCHEMAS --> SERVER
```
Sources: [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/server.py:135-187](), [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/youtube_ingest.py:135-150](), [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/agent.py:41-52]()

### Analyst Signal Detection

The agent identifies six specific categories of investor signals, defined in the frontend `SIGNALS` constant and enforced by the `root_agent` instructions [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/app.js:1-38](), [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/agent.py:30-35]().

| Signal Agent | Focus Area |
| :--- | :--- |
| `numbers_reconciler` | Financial metrics, guidance changes, and margin pressure. |
| `cfo_tone` | Confidence shifts, hedging, or defensive language. |
| `peer_context` | Sector-wide vs company-specific performance read-throughs. |
| `surprise_detector` | Market-moving statements or contradictions of prior guidance. |
| `filing_grounder` | Anchoring transcript claims to actual SEC filings. |
| `market_narrator` | General context and source validation. |

Sources: [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/agent.py:81-86](), [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/app.js:1-38]()

### ADK Runtime Integration

The application uses a custom ADK runtime wrapper to manage asynchronous agent execution and session persistence.

*   **`run_adk_agent_content_async`**: This function initializes the `google.adk.runners.Runner` and `InMemorySessionService` to execute agent logic [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/adk_runtime.py:23-42]().
*   **Time Realignment**: Because LLM-generated quotes might not perfectly match transcript boundaries, the `_realign_event_times` function snaps generated insights to the nearest actual caption segment to ensure playback synchronization [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/agent.py:51](), [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/tests/test_core_contracts.py:98-121]().

Sources: [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/adk_runtime.py:23-63](), [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/agent.py:41-52]()

---

## Beifong News and Podcast Agents

The Beifong system is a multi-agent framework designed for large-scale information gathering and synthesis, specifically targeting social media and web news for podcast generation.

### Social Media Scraping (X/Twitter)

The system includes a robust X (formerly Twitter) scraper that uses Playwright to crawl profiles and extract structured post data.

*   **`crawl_x_profile`**: Manages the browser lifecycle, handles infinite scrolling, and queues posts for sentiment analysis [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/social/x_scraper.py:8-26]().
*   **`x_post_extractor`**: A BeautifulSoup-based parser that identifies ads, extracts user handles, timestamps, engagement metrics (likes, retweets), and media URLs [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/social/x_post_extractor.py:30-66]().
*   **Sentiment Batching**: Posts are processed in batches (default size 5) using `analyze_posts_sentiment` to categorize content and determine emotional tone [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/social/x_scraper.py:57-69]().

### Web Crawling and Content Parsing

Beifong employs a dual-strategy for web ingestion:

1.  **Lightweight Ingestion**: The `get_web_data` utility uses `requests` and `BeautifulSoup` to quickly extract metadata (OG tags, Twitter cards) and raw HTML [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/utils/crawl_url.py:64-70]().
2.  **Heavyweight Scraping**: The `PlaywrightScraper` class provides a headless browser environment for JavaScript-heavy sites, integrated with `newspaper4k` for clean article text extraction [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/browser_crawler.py:8-19](), [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/browser_crawler.py:119-130]().

### Data Management Service

The `SocialMediaService` acts as the primary interface for the frontend, providing paginated access to stored posts with complex filtering by platform, sentiment, and date ranges [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/services/social_media_service.py:12-23]().

**Beifong Ingestion Pipeline**
```mermaid
graph LR
    subgraph "External Sources"
        X_PRO["X Profile"]
        WEB_URL["Web Article"]
    end

    subgraph "Scraping Layer"
        X_SCRAPE["x_scraper.py: crawl_x_profile"]
        PW_SCRAPE["browser_crawler.py: PlaywrightScraper"]
    end

    subgraph "Processing Layer"
        X_EXT["x_post_extractor.py: x_post_extractor"]
        NEWS_PARSE["browser_crawler.py: _parse_with_newspaper"]
        SENT_AGENT["x_agent.py: analyze_posts_sentiment"]
    end

    subgraph "Persistence"
        DB["db_service.py: social_media_db"]
    end

    X_PRO --> X_SCRAPE
    WEB_URL --> PW_SCRAPE
    X_SCRAPE --> X_EXT
    X_EXT --> SENT_AGENT
    SENT_AGENT --> DB
    PW_SCRAPE --> NEWS_PARSE
    NEWS_PARSE --> DB
```
Sources: [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/social/x_scraper.py:8-91](), [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/tools/browser_crawler.py:19-33](), [advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents/beifong/services/social_media_service.py:24-61]()

---

# Page: RAG Systems

# RAG Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_tutorials/agentic_rag_math_agent/rag/query_router.py](rag_tutorials/agentic_rag_math_agent/rag/query_router.py)
- [rag_tutorials/ai_blog_search/README.md](rag_tutorials/ai_blog_search/README.md)
- [rag_tutorials/ai_blog_search/app.py](rag_tutorials/ai_blog_search/app.py)
- [rag_tutorials/ai_blog_search/requirements.txt](rag_tutorials/ai_blog_search/requirements.txt)
- [rag_tutorials/corrective_rag/README.md](rag_tutorials/corrective_rag/README.md)
- [rag_tutorials/corrective_rag/corrective_rag.py](rag_tutorials/corrective_rag/corrective_rag.py)
- [rag_tutorials/corrective_rag/requirements.txt](rag_tutorials/corrective_rag/requirements.txt)
- [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py](rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py)
- [rag_tutorials/rag_database_routing/README.md](rag_tutorials/rag_database_routing/README.md)
- [rag_tutorials/rag_database_routing/rag_database_routing.py](rag_tutorials/rag_database_routing/rag_database_routing.py)
- [rag_tutorials/rag_database_routing/requirements.txt](rag_tutorials/rag_database_routing/requirements.txt)
- [starter_ai_agents/ai_medical_imaging_agent/ai_medical_imaging.py](starter_ai_agents/ai_medical_imaging_agent/ai_medical_imaging.py)
- [starter_ai_agents/ai_medical_imaging_agent/requirements.txt](starter_ai_agents/ai_medical_imaging_agent/requirements.txt)

</details>



## Purpose and Scope

This document covers the various Retrieval-Augmented Generation (RAG) implementations in the repository. RAG is a technique that enhances LLM responses by retrieving relevant information from external knowledge sources (documents, databases, web pages) and incorporating that context into the generation process.

The repository contains multiple RAG strategies ranging from basic retrieval to advanced corrective and agentic approaches. This page provides an overview of common patterns and architectural components. For detailed information on specific implementations, see:
- [Gemini Agentic RAG](#3.1) — Document the agentic RAG system using Gemini models with query rewriting, web search fallback, and Qdrant vector storage.
- [Database Routing RAG](#3.2) — Explain the intelligent query routing system across multiple specialized databases with vector similarity and LLM-based routing strategies.
- [Deepseek Local RAG](#3.3) — Cover the fully local RAG agent using Deepseek models via Ollama with Qdrant vector storage.
- [Corrective and Hybrid RAG](#3.4) — Document the corrective RAG system with LangGraph workflow, relevance grading, query transformation, and web search fallback, plus hybrid search implementation.
- [Cohere RAG Agent](#3.5) — Explain the RAG agent using Cohere models with LangGraph for orchestration and web search fallback.
- [Local RAG with Agno](#3.6) — Document the fully local RAG implementation using Agno framework, Ollama for LLM/embeddings, and Qdrant.
- [Autonomous RAG](#3.7) — Cover the autonomous RAG system with PgVector integration and web search augmentation.
- [RAG with Reasoning](#3.8) — Document RAG systems that incorporate explicit reasoning steps and thinking processes.
- [Multimodal and Knowledge Graph RAG](#3.9) — Document Vision RAG, multimodal agentic RAG, and Knowledge Graph RAG with Neo4j.
- [Specialized RAG Implementations](#3.10) — Cover PydanticAI typed RAG, Contextual AI RAG, and diagnostic clinics.

**Sources:** README.md of various RAG subdirectories.

---

## Core RAG Architecture

All RAG systems in the repository follow a common pipeline with three primary phases: document ingestion, retrieval, and generation.

### Basic RAG Flow

```mermaid
graph TB
    subgraph Ingestion["Document Ingestion Phase"]
        Docs["Document Sources<br/>(PDFs, URLs, Text)"]
        Loader["Document Loaders<br/>PyPDFLoader, WebBaseLoader"]
        Splitter["Text Splitter<br/>RecursiveCharacterTextSplitter"]
        Embedder["Embedding Model<br/>GoogleGenerativeAIEmbeddings, OpenAIEmbeddings"]
        VectorDB["Vector Store<br/>QdrantVectorStore, QdrantClient"]
        
        Docs --> Loader
        Loader --> Splitter
        Splitter --> Embedder
        Embedder --> VectorDB
    end
    
    subgraph Retrieval["Retrieval Phase"]
        Query["User Query"]
        QueryEmbed["Query Embedding<br/>embed_query()"]
        Retriever["Retriever<br/>similarity_search_with_score()"]
        RetrievedDocs["Retrieved Documents<br/>with metadata"]
        
        Query --> QueryEmbed
        QueryEmbed --> VectorDB
        VectorDB --> Retriever
        Retriever --> RetrievedDocs
    end
    
    subgraph Generation["Generation Phase"]
        Context["Context Assembly<br/>join page_content"]
        LLM["Language Model<br/>Gemini, Claude, GPT-4o"]
        Response["Final Response<br/>with sources"]
        
        RetrievedDocs --> Context
        Query --> Context
        Context --> LLM
        LLM --> Response
    end
```

**Sources:** [rag_tutorials/ai_blog_search/app.py:6-28](), [rag_tutorials/rag_database_routing/rag_database_routing.py:5-23](), [rag_tutorials/corrective_rag/corrective_rag.py:7-22]()

---

## RAG Implementation Strategies

The repository demonstrates multiple RAG strategies, each optimized for different use cases:

| Strategy | Key Features | Vector Store | LLM Provider | Framework |
|----------|-------------|--------------|--------------|-----------|
| **Gemini Agentic RAG** | Query rewriting, web search fallback | Qdrant | Google Gemini | Agno / LangGraph |
| **Database Routing RAG** | Routing across specialized DBs (Products, Support, Finance) | Qdrant | OpenAI | LangChain / Agno |
| **Corrective RAG** | Relevance grading, query transformation | Qdrant | Claude / OpenAI | LangGraph |
| **Knowledge Graph RAG** | Multi-hop reasoning and verifiable citations | Neo4j | Ollama (Llama) | Custom / Streamlit |
| **Math Agent RAG** | Guardrails and academic validation | Qdrant | OpenAI | LlamaIndex / DSPy |

**Sources:** [rag_tutorials/rag_database_routing/rag_database_routing.py:42-68](), [rag_tutorials/corrective_rag/README.md:1-12](), [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:1-10]()

---

## Intelligent Routing Pattern

The Database Routing RAG implementation uses a sophisticated routing mechanism to select between specialized document collections.

### Routing Architecture

```mermaid
graph TB
    UserQuery["User Query"]
    
    subgraph RouterAgent["Router Agent (Agno)"]
        RA_Model["OpenAIChat(gpt-4o)"]
        RA_Logic["route_query() logic"]
    end
    
    subgraph Collections["Qdrant Collections"]
        DB_Prod["products_collection"]
        DB_Supp["support_collection"]
        DB_Fin["finance_collection"]
    end
    
    subgraph Fallback["Fallback Mechanism"]
        DDG["DuckDuckGoSearchRun"]
        LG_Agent["LangGraph Fallback Agent"]
    end
    
    UserQuery --> RouterAgent
    RouterAgent -->|"Similarity > Threshold"| Collections
    RouterAgent -->|"No Match / Ambiguous"| Fallback
    Collections --> Response["Final Answer"]
    Fallback --> Response
```

The system initializes three distinct collections: `products_collection`, `support_collection`, and `finance_collection` [rag_tutorials/rag_database_routing/rag_database_routing.py:52-68](). The `route_query` function performs a similarity search across all databases and compares relevance scores [rag_tutorials/rag_database_routing/rag_database_routing.py:158-180](). If scores are below a `confidence_threshold` of 0.5, it falls back to a routing agent or web search [rag_tutorials/rag_database_routing/rag_database_routing.py:181-190]().

**Sources:** [rag_tutorials/rag_database_routing/rag_database_routing.py:42-180]()

---

## Corrective RAG Workflow

The Corrective RAG implementation uses LangGraph to manage a stateful workflow that validates retrieved information before generating a response.

### LangGraph State Machine

```mermaid
graph TD
    START((Start)) --> Agent[agent node]
    Agent --> Action{Action?}
    Action -->|"retrieve"| GradeDocs[grade_documents]
    GradeDocs --> Decision{Relevant?}
    Decision -->|"yes"| Generate[generate node]
    Decision -->|"no"| Rewrite[rewrite node]
    Rewrite --> WebSearch[web_search node]
    WebSearch --> Generate
    Generate --> END((End))
```

The `grade_documents` function [rag_tutorials/ai_blog_search/app.py:104-160]() uses a binary scorer to assess relevance. If the document is graded "no", the system triggers the `rewrite` node [rag_tutorials/ai_blog_search/app.py:184-210]() to optimize the query and then performs a `web_search` using `TavilySearchResults` [rag_tutorials/corrective_rag/corrective_rag.py:85-153]().

**Sources:** [rag_tutorials/ai_blog_search/app.py:104-210](), [rag_tutorials/corrective_rag/corrective_rag.py:85-153]()

---

## Knowledge Graph and Reasoning

Advanced implementations utilize structured data for multi-hop reasoning. The `KnowledgeGraphManager` class [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:75-167]() interacts with Neo4j to manage entities and relationships.

### Graph Data Model

| Class | Attributes | Purpose |
|-------|------------|---------|
| `Entity` | `id`, `name`, `type`, `description` | Nodes in the graph [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:33-41]() |
| `Relationship` | `source`, `target`, `type` | Edges between entities [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:44-51]() |
| `Citation` | `claim`, `source_doc`, `confidence` | Verifiable attribution [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:54-61]() |

The `extract_entities_with_llm` function [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:173-203]() uses models like `llama3.2` to parse text into these structured components, enabling multi-hop reasoning via Cypher queries like `MATCH path = (start:Entity)-[*1..{hops}]-(related:Entity)` [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:132]().

**Sources:** [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:32-203]()

---

## Key Components and Code Entities

### Vector Store Management

The repository primarily uses **Qdrant** for vector storage. The initialization pattern involves creating a `QdrantClient` [rag_tutorials/rag_database_routing/rag_database_routing.py:81-84]() and ensuring collections exist with correct `VectorParams` (e.g., size 1536 for OpenAI or 768 for Gemini) [rag_tutorials/rag_database_routing/rag_database_routing.py:95-98](), [rag_tutorials/ai_blog_search/app.py:81-84]().

### Document Processing

Documents are processed using `RecursiveCharacterTextSplitter` [rag_tutorials/rag_database_routing/rag_database_routing.py:125-129]() with typical settings of `chunk_size=1000` and `chunk_overlap=200`. Loaders include `PyPDFLoader` for files and `WebBaseLoader` for URLs [rag_tutorials/corrective_rag/corrective_rag.py:156-175]().

### Guardrails and Validation

The `answer_math_question` implementation [rag_tutorials/agentic_rag_math_agent/rag/query_router.py:92-149]() demonstrates the use of input and output validators. It checks queries against an `InputValidator` [rag_tutorials/agentic_rag_math_agent/rag/query_router.py:95]() and final answers against an `OutputValidator` [rag_tutorials/agentic_rag_math_agent/rag/query_router.py:142](), falling back to web search if validation fails.

**Sources:** [rag_tutorials/rag_database_routing/rag_database_routing.py:81-129](), [rag_tutorials/agentic_rag_math_agent/rag/query_router.py:92-149]()

---

# Page: Gemini Agentic RAG

# Gemini Agentic RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_tutorials/gemini_agentic_rag/README.md](rag_tutorials/gemini_agentic_rag/README.md)
- [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py](rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py)
- [rag_tutorials/gemini_agentic_rag/requirements.txt](rag_tutorials/gemini_agentic_rag/requirements.txt)
- [rag_tutorials/qwen_local_rag/README.md](rag_tutorials/qwen_local_rag/README.md)
- [rag_tutorials/qwen_local_rag/qwen_local_rag_agent.py](rag_tutorials/qwen_local_rag/qwen_local_rag_agent.py)
- [rag_tutorials/qwen_local_rag/requirements.txt](rag_tutorials/qwen_local_rag/requirements.txt)

</details>



This document describes the agentic RAG (Retrieval-Augmented Generation) system that combines Google's Gemini models with intelligent query rewriting, adaptive search strategies, and vector-based document retrieval. The system automatically falls back to web search when local document retrieval yields insufficient results.

For other RAG implementations in this repository, see [Database Routing RAG](#3.2) for multi-database routing strategies, [Deepseek Local RAG](#3.3) for fully local implementations, and [Corrective and Hybrid RAG](#3.4) for LangGraph-based corrective workflows.

**Sources:** [rag_tutorials/gemini_agentic_rag/README.md:1-31](), [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:1-65]()

---

## System Overview

The Gemini Agentic RAG system implements a three-agent architecture for intelligent question answering:

1. **Query Rewriter Agent**: Reformulates user queries for improved retrieval precision using `gemini-exp-1206`.
2. **RAG Agent**: Generates answers from retrieved context using the `gemini-2.0-flash-thinking-exp-01-21` model.
3. **Web Search Agent**: Performs web search as a fallback mechanism using `ExaTools` when document retrieval is insufficient.

The system uses Qdrant Cloud for vector storage, supports PDF and web URL ingestion, and provides configurable similarity thresholds for retrieval quality control.

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:9-17](), [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:229-294](), [rag_tutorials/gemini_agentic_rag/README.md:5-31]()

---

## Architecture and Data Flow

### High-Level System Architecture

```mermaid
graph TB
    subgraph Input["Document Ingestion"]
        PDF["PDF Files"]
        URL["Web URLs"]
    end
    
    subgraph Processing["Document Processing"]
        PyPDFLoader["PyPDFLoader"]
        WebBaseLoader["WebBaseLoader"]
        TextSplitter["RecursiveCharacterTextSplitter<br/>chunk_size=1000<br/>overlap=200"]
    end
    
    subgraph Embedding["Embedding Layer"]
        GeminiEmbedder["GeminiEmbedder<br/>text-embedding-004<br/>768 dimensions"]
    end
    
    subgraph Storage["Vector Storage"]
        QdrantClient["QdrantClient<br/>collection: gemini-thinking-agent-agno"]
        QdrantVectorStore["QdrantVectorStore<br/>Distance: COSINE"]
    end
    
    subgraph Agents["Agent Layer"]
        QueryRewriter["get_query_rewriter_agent<br/>gemini-exp-1206"]
        WebSearchAgent["get_web_search_agent<br/>gemini-exp-1206<br/>ExaTools"]
        RAGAgent["get_rag_agent<br/>gemini-2.0-flash-thinking-exp-01-21"]
    end
    
    subgraph UI["User Interface"]
        StreamlitUI["Streamlit Application<br/>st.session_state management"]
    end
    
    PDF --> PyPDFLoader
    URL --> WebBaseLoader
    PyPDFLoader --> TextSplitter
    WebBaseLoader --> TextSplitter
    TextSplitter --> GeminiEmbedder
    GeminiEmbedder --> QdrantVectorStore
    QdrantVectorStore --> QdrantClient
    
    StreamlitUI --> QueryRewriter
    QueryRewriter --> QdrantVectorStore
    QdrantVectorStore --> RAGAgent
    QueryRewriter --> WebSearchAgent
    WebSearchAgent --> RAGAgent
    RAGAgent --> StreamlitUI
```

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:20-35](), [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:119-226](), [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:229-294]()

---

### Query Processing Flow

```mermaid
graph TD
    UserQuery["st.chat_input<br/>prompt"]
    
    RewriteStep["get_query_rewriter_agent<br/>Reformulate query"]
    RewrittenQuery["rewritten_query<br/>Enhanced search terms"]
    
    CheckForce{"st.session_state.force_web_search<br/>toggle enabled?"}
    CheckVectorStore{"st.session_state.vector_store<br/>exists?"}
    
    Retrieval["vector_store.as_retriever<br/>search_type: similarity_score_threshold"]
    CheckDocs{"docs<br/>found?"}
    
    WebSearch["get_web_search_agent<br/>ExaTools search"]
    
    GenerateResponse["get_rag_agent<br/>Generate answer"]
    
    DisplayResponse["st.write_stream<br/>+ sources expander"]
    
    UserQuery --> RewriteStep
    RewriteStep --> RewrittenQuery
    RewrittenQuery --> CheckForce
    
    CheckForce -->|"Yes"| WebSearch
    CheckForce -->|"No"| CheckVectorStore
    
    CheckVectorStore -->|"Yes"| Retrieval
    CheckVectorStore -->|"No"| WebSearch
    
    Retrieval --> CheckDocs
    CheckDocs -->|"Yes<br/>context from docs"| GenerateResponse
    CheckDocs -->|"No"| WebSearch
    
    WebSearch --> GenerateResponse
    GenerateResponse --> DisplayResponse
```

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:376-471]()

---

## Core Components

### GeminiEmbedder Class

The `GeminiEmbedder` class implements the LangChain `Embeddings` interface to use Google's `text-embedding-004` model for document and query embedding.

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `__init__` | `model_name` (default: `"models/text-embedding-004"`) | None | Initializes Gemini API with configuration |
| `embed_documents` | `texts: List[str]` | `List[List[float]]` | Batch embeds multiple text documents |
| `embed_query` | `text: str` | `List[float]` | Embeds a single query text using `task_type="retrieval_document"` |

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:20-35]()

---

### Document Processing Pipeline

```mermaid
graph LR
    subgraph PDFPath["PDF Processing Flow"]
        PDFInput["PDF file"]
        TempFile["tempfile.NamedTemporaryFile<br/>suffix=.pdf"]
        PyPDF["PyPDFLoader<br/>load()"]
        PDFMeta["Metadata Addition<br/>source_type: pdf<br/>file_name<br/>timestamp"]
    end
    
    subgraph WebPath["Web Processing Flow"]
        URLInput["URL string"]
        WebLoader["WebBaseLoader<br/>bs4.SoupStrainer<br/>content classes"]
        WebMeta["Metadata Addition<br/>source_type: url<br/>url<br/>timestamp"]
    end
    
    subgraph Common["Common Processing"]
        Splitter["RecursiveCharacterTextSplitter<br/>chunk_size=1000<br/>chunk_overlap=200"]
        Chunks["Document chunks<br/>with metadata"]
    end
    
    PDFInput --> TempFile
    TempFile --> PyPDF
    PyPDF --> PDFMeta
    PDFMeta --> Splitter
    
    URLInput --> WebLoader
    WebLoader --> WebMeta
    WebMeta --> Splitter
    
    Splitter --> Chunks
```

**Key Functions:**

- **`process_pdf(file)`**: Processes uploaded PDF files using `PyPDFLoader`, adds source metadata, and splits into chunks. [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:135-159]()
- **`process_web(url)`**: Processes web URLs using `WebBaseLoader` with BeautifulSoup content extraction targeting specific CSS classes like `post-content` and `main`. [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:161-189]()

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:135-189]()

---

### Vector Store Management

#### Initialization and Collection Creation

The system uses Qdrant Cloud with the following configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `COLLECTION_NAME` | `"gemini-thinking-agent-agno"` | Unique collection identifier |
| Vector Size | 768 | Matches `text-embedding-004` dimensions |
| Distance Metric | `Distance.COSINE` | Cosine similarity for retrieval |
| Timeout | 60 seconds | Client timeout setting |

**Key Functions:**

- **`init_qdrant()`**: Initializes `QdrantClient` with URL and API key from `st.session_state`. [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:119-132]()
- **`create_vector_store(client, texts)`**: Creates collection if needed and initializes `QdrantVectorStore` with `GeminiEmbedder`. [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:193-226]()

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:38](), [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:119-226]()

---

#### Retrieval Strategy

The retrieval uses `similarity_score_threshold` search type to filter out low-relevance documents. Users can adjust `st.session_state.similarity_threshold` (default: 0.7) via the Streamlit sidebar.

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:108-115](), [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:398-413]()

---

## Agent Implementation

### Agent Architecture

The system uses three specialized Agno `Agent` instances:

```mermaid
graph TB
    subgraph QueryRewriterAgent["Query Rewriter Agent"]
        QRModel["Gemini Model:<br/>gemini-exp-1206"]
        QRInstructions["Instructions:<br/>- Analyze user question<br/>- Rewrite for specificity<br/>- Expand acronyms"]
    end
    
    subgraph WebSearchAgent["Web Search Agent"]
        WSModel["Gemini Model:<br/>gemini-exp-1206"]
        WSTools["Tools:<br/>ExaTools<br/>num_results: 5"]
    end
    
    subgraph RAGAgentDef["RAG Agent"]
        RAGModel["Gemini Model:<br/>gemini-2.0-flash-thinking-exp-01-21"]
        RAGInstructions["Instructions:<br/>- Focus on document context<br/>- Cite specific details"]
    end
```

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:229-294]()

---

### Query Rewriter Agent

The `get_query_rewriter_agent()` function creates an agent that reformulates queries for improved retrieval precision. It is instructed to return **only** the rewritten query without explanations.

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:229-252]()

---

### Web Search Agent

The `get_web_search_agent()` function creates an agent equipped with `ExaTools`. It is triggered when `st.session_state.force_web_search` is active or when local retrieval fails to find relevant documents.

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:254-272](), [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:417-430]()

---

### RAG Agent

The `get_rag_agent()` function creates the main response generation agent using `Gemini(id="gemini-2.0-flash-thinking-exp-01-21")`. It synthesizes context from both vector search and web results into a coherent answer.

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:274-294](), [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:432-448]()

---

## User Interface Implementation

### Session State Management

The Streamlit application maintains the following critical session state variables:

| Variable | Purpose |
|----------|---------|
| `google_api_key` | Gemini API key for models and embeddings |
| `vector_store` | Active `QdrantVectorStore` instance |
| `history` | Chat history for the conversation |
| `similarity_threshold` | Minimum score for document retrieval |
| `use_web_search` | Boolean toggle for fallback capability |

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:44-65]()

---

### Interface Layout

The sidebar includes API configuration for Google and Qdrant, a slider for `similarity_threshold`, and web search settings. The main area features a chat interface with a "Force Web Search" toggle and expanders for viewing the `rewritten_query` and retrieved document sources.

**Sources:** [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:67-116](), [rag_tutorials/gemini_agentic_rag/agentic_rag_gemini.py:376-471]()

---

## Configuration and Setup

### Required API Keys

| Service | Source | Purpose |
|---------|--------|---------|
| Google AI | [AI Studio](https://aistudio.google.com/apikey) | Gemini models and embeddings |
| Qdrant Cloud | [Qdrant Cloud](https://cloud.qdrant.io/) | Vector storage |
| Exa AI | [Exa AI](https://exa.ai) | Web search fallback |

**Sources:** [rag_tutorials/gemini_agentic_rag/README.md:33-52]()

---

### Dependencies

The system requires the following packages:

| Package | Version |
|---------|---------|
| `agno` | Latest |
| `exa-py` | Latest |
| `qdrant-client` | 1.12.1 |
| `langchain-qdrant` | 0.2.0 |
| `langchain-community` | 0.3.13 |
| `streamlit` | 1.41.1 |

**Sources:** [rag_tutorials/gemini_agentic_rag/requirements.txt:1-6]()

---

# Page: Database Routing RAG

# Database Routing RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_tutorials/rag_database_routing/README.md](rag_tutorials/rag_database_routing/README.md)
- [rag_tutorials/rag_database_routing/rag_database_routing.py](rag_tutorials/rag_database_routing/rag_database_routing.py)
- [rag_tutorials/rag_database_routing/requirements.txt](rag_tutorials/rag_database_routing/requirements.txt)
- [starter_ai_agents/ai_medical_imaging_agent/ai_medical_imaging.py](starter_ai_agents/ai_medical_imaging_agent/ai_medical_imaging.py)
- [starter_ai_agents/ai_medical_imaging_agent/requirements.txt](starter_ai_agents/ai_medical_imaging_agent/requirements.txt)

</details>



## Purpose and Scope

This document covers the Database Routing RAG system, an intelligent query routing implementation that directs questions to specialized databases (products, support, finance) using multi-stage routing: vector similarity search, LLM-based routing with Agno agents, and web search fallback with LangGraph. The system demonstrates advanced query classification, multi-database RAG orchestration, and comprehensive fallback strategies.

For other agentic RAG patterns, see page 3.1 (Gemini Agentic RAG). For corrective RAG mechanisms, see page 3.4 (Corrective and Hybrid RAG).

## System Architecture

The Database Routing RAG system implements a three-tier architecture with intelligent query routing, specialized vector databases, and multiple fallback strategies. The system uses vector similarity as the primary routing mechanism, falling back to LLM-based routing when confidence is low, and ultimately to web search when no database is suitable.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        StreamlitUI["main() Line 285"]
        ConfigSidebar["st.sidebar Lines 291-333"]
        UploadTabs["st.tabs Lines 339-361"]
        QueryInput["st.text_input Line 366"]
    end
    
    subgraph Routing["Routing Layer - Three Stages"]
        RouteQuery["route_query(question) Lines 158-206"]
        VectorSim["db.similarity_search_with_score() Line 168"]
        AgnoRouter["create_routing_agent() Lines 136-156"]
        WebFallback["_handle_web_fallback() Lines 262-284"]
    end
    
    subgraph Databases["Database Layer - Qdrant Collections"]
        ProductsDB["products_collection Line 56"]
        SupportDB["support_collection Line 61"]
        FinanceDB["finance_collection Line 66"]
    end
    
    subgraph Processing["Document Processing"]
        ProcessDoc["process_document(file) Lines 112-135"]
        TextSplit["RecursiveCharacterTextSplitter Lines 125-128"]
        OpenAIEmbed["OpenAIEmbeddings Line 77"]
    end
    
    subgraph Generation["Answer Generation"]
        QueryDB["query_database(db, question) Lines 228-261"]
        RetrievalChain["create_retrieval_chain() Line 251"]
        FallbackAgent["create_fallback_agent() Lines 208-226"]
        DuckDuckGo["DuckDuckGoSearchRun Line 214"]
    end
    
    StreamlitUI --> RouteQuery
    UploadTabs --> ProcessDoc
    ProcessDoc --> TextSplit
    TextSplit --> OpenAIEmbed
    OpenAIEmbed --> ProductsDB
    OpenAIEmbed --> SupportDB
    OpenAIEmbed --> FinanceDB
    
    RouteQuery --> VectorSim
    VectorSim -->|"confidence >= 0.5"| QueryDB
    VectorSim -->|"confidence < 0.5"| AgnoRouter
    AgnoRouter -->|"no valid route"| WebFallback
    
    VectorSim --> ProductsDB
    VectorSim --> SupportDB
    VectorSim --> FinanceDB
    
    ProductsDB --> QueryDB
    SupportDB --> QueryDB
    FinanceDB --> QueryDB
    QueryDB --> RetrievalChain
    
    WebFallback --> FallbackAgent
    FallbackAgent --> DuckDuckGo
```

Sources: [rag_tutorials/rag_database_routing/rag_database_routing.py:1-388](), [rag_tutorials/rag_database_routing/README.md:1-73]()

## Database Collections and Routing Configuration

The system uses three specialized Qdrant collections defined through the `CollectionConfig` dataclass and `COLLECTIONS` dictionary. Each collection is accessed via session state in `st.session_state.databases[db_type]`.

### Collection Configuration

| Database Type | Collection Name | Description | Use Cases |
|---------------|----------------|-------------|-----------|
| `products` | `products_collection` | Product details, specifications, features | Product manuals, feature queries, specifications |
| `support` | `support_collection` | Customer support, FAQ, guides | Troubleshooting, help documentation, customer service |
| `finance` | `finance_collection` | Financial data, revenue, costs, liabilities | Financial reports, pricing, investment information |

### Database Type System and Storage

```mermaid
graph TB
    subgraph TypeDefinition["Type System - Line 42"]
        DatabaseTypeLiteral["DatabaseType = Literal"]
        CollectionConfigClass["@dataclass CollectionConfig Lines 45-49"]
    end
    
    subgraph Collections["COLLECTIONS Dict - Lines 52-68"]
        ProductsConfig["COLLECTIONS['products']<br/>CollectionConfig"]
        SupportConfig["COLLECTIONS['support']<br/>CollectionConfig"]
        FinanceConfig["COLLECTIONS['finance']<br/>CollectionConfig"]
    end
    
    subgraph SessionState["st.session_state.databases Dict"]
        ProductsQdrant["databases['products']<br/>Qdrant instance"]
        SupportQdrant["databases['support']<br/>Qdrant instance"]
        FinanceQdrant["databases['finance']<br/>Qdrant instance"]
    end
    
    subgraph QdrantStorage["Qdrant Cloud Collections"]
        ProductsColl["products_collection<br/>VectorParams size=1536 Line 88"]
        SupportColl["support_collection<br/>VectorParams size=1536"]
        FinanceColl["finance_collection<br/>VectorParams size=1536"]
    end
    
    DatabaseTypeLiteral --> Collections
    CollectionConfigClass --> Collections
    
    ProductsConfig --> ProductsQdrant
    SupportConfig --> SupportQdrant
    FinanceConfig --> FinanceQdrant
    
    ProductsQdrant --> ProductsColl
    SupportQdrant --> SupportColl
    FinanceQdrant --> FinanceColl
```

Sources: [rag_tutorials/rag_database_routing/rag_database_routing.py:42-68](), [rag_tutorials/rag_database_routing/rag_database_routing.py:89-104]()

## Document Processing Pipeline

The document processing pipeline handles PDF upload, text extraction, chunking, and vector storage. Documents are processed via `process_document(file)` and stored in the appropriate Qdrant collection based on user selection in the UI tabs.

### Processing Flow - Code Entity Mapping

```mermaid
graph TD
    subgraph Upload["Upload - Lines 344-361"]
        FileUploader["st.file_uploader(key=f'upload_{collection_type}')"]
        TempFile["tempfile.NamedTemporaryFile(suffix='.pdf')"]
    end
    
    subgraph ProcessDoc["process_document() - Lines 112-135"]
        PDFLoader["PyPDFLoader(tmp_path)"]
        LoaderLoad["loader.load() -> List[Document]"]
        RecursiveSplitter["RecursiveCharacterTextSplitter<br/>chunk_size=1000<br/>chunk_overlap=200"]
        SplitDocs["text_splitter.split_documents(documents)"]
    end
    
    subgraph Embedding["Embedding - Lines 77, 359-360"]
        OpenAIEmbed["st.session_state.embeddings<br/>OpenAIEmbeddings(model='text-embedding-3-small')"]
        AddDocs["db.add_documents(all_texts)"]
    end
    
    subgraph Storage["Storage - Lines 100-104"]
        DatabasesDict["st.session_state.databases[collection_type]"]
        QdrantColl["Qdrant collection_name<br/>vectors_config: size=1536, distance=COSINE"]
    end
    
    FileUploader --> TempFile
    TempFile --> PDFLoader
    PDFLoader --> LoaderLoad
    LoaderLoad --> RecursiveSplitter
    RecursiveSplitter --> SplitDocs
    SplitDocs --> OpenAIEmbed
    OpenAIEmbed --> AddDocs
    AddDocs --> DatabasesDict
    DatabasesDict --> QdrantColl
```

### Processing Configuration

| Parameter | Value | Code Location |
|-----------|-------|---------------|
| Chunk Size | 1000 characters | [rag_tutorials/rag_database_routing/rag_database_routing.py:126]() |
| Chunk Overlap | 200 characters | [rag_tutorials/rag_database_routing/rag_database_routing.py:127]() |
| Embedding Model | `text-embedding-3-small` | [rag_tutorials/rag_database_routing/rag_database_routing.py:77]() |
| Vector Dimension | 1536 | [rag_tutorials/rag_database_routing/rag_database_routing.py:88]() |
| Distance Metric | Cosine (`Distance.COSINE`) | [rag_tutorials/rag_database_routing/rag_database_routing.py:97]() |

Sources: [rag_tutorials/rag_database_routing/rag_database_routing.py:112-135](), [rag_tutorials/rag_database_routing/rag_database_routing.py:77](), [rag_tutorials/rag_database_routing/rag_database_routing.py:88-104](), [rag_tutorials/rag_database_routing/rag_database_routing.py:344-361]()

## Multi-Stage Query Routing

The system implements a three-stage routing mechanism through the `route_query(question: str)` function. The routing proceeds from vector similarity to LLM-based classification to web search fallback.

### Three-Stage Routing Flow - Code Implementation

```mermaid
graph TD
    subgraph Stage1["Stage 1: Vector Similarity - Lines 161-184"]
        QueryInput["question: str parameter"]
        IterateDatabases["for db_type, db in st.session_state.databases.items()"]
        SimilaritySearch["db.similarity_search_with_score(question, k=3)"]
        AvgScore["avg_score = sum(score) / len(results)"]
        ConfidenceCheck{"best_score >= 0.5<br/>confidence_threshold?"}
    end
    
    subgraph Stage2["Stage 2: LLM Routing - Lines 186-199"]
        CreateAgent["routing_agent = create_routing_agent()"]
        AgnoModel["Agent(model=OpenAIChat(id='gpt-4o'))"]
        AgentRun["response = routing_agent.run(question)"]
        ExtractDB["db_type = response.content.strip().lower()"]
        ValidateDB{"db_type in COLLECTIONS?"}
    end
    
    subgraph Stage3["Stage 3: Web Fallback - Lines 201-202, 262-284"]
        ReturnNone["return None"]
        HandleFallback["_handle_web_fallback(question)"]
        CreateFallbackAgent["create_fallback_agent(st.session_state.llm)"]
        LangGraphReact["create_react_agent(model, tools)"]
        WebSearch["DuckDuckGoSearchRun(num_results=5)"]
    end
    
    QueryInput --> IterateDatabases
    IterateDatabases --> SimilaritySearch
    SimilaritySearch --> AvgScore
    AvgScore --> ConfidenceCheck
    
    ConfidenceCheck -->|"Yes: return best_db_type"| RouteSuccess["Return DatabaseType"]
    ConfidenceCheck -->|"No: st.warning('Low confidence')"| CreateAgent
    
    CreateAgent --> AgnoModel
    AgnoModel --> AgentRun
    AgentRun --> ExtractDB
    ExtractDB --> ValidateDB
    
    ValidateDB -->|"Yes: st.success('Using LLM routing')"| RouteSuccess
    ValidateDB -->|"No: st.warning('No suitable database')"| ReturnNone
    
    ReturnNone --> HandleFallback
    HandleFallback --> CreateFallbackAgent
    CreateFallbackAgent --> LangGraphReact
    LangGraphReact --> WebSearch
```

### Agno Routing Agent Configuration - `create_routing_agent()`

The routing agent at [rag_tutorials/rag_database_routing/rag_database_routing.py:136-156]() implements strict classification logic using the `agno.agent.Agent` class and `agno.models.openai.OpenAIChat` model:

```python
Agent(
    model=OpenAIChat(id="gpt-4o", api_key=st.session_state.openai_api_key),
    description="You are a query routing expert...",
    instructions=[
        "1. For questions about products, features, specifications... → return 'products'",
        "2. For questions about help, guidance, troubleshooting... → return 'support'",
        "3. For questions about costs, revenue, pricing... → return 'finance'",
        "4. Return ONLY the database name, no other text or explanation",
        "5. If you're not confident about the routing, return an empty response"
    ]
)
```

### Routing Thresholds and Confidence

| Threshold | Value | Purpose | Code Reference |
|-----------|-------|---------|----------------|
| `confidence_threshold` | `0.5` | Minimum similarity score to use vector routing | Line 181 |
| Similarity search `k` | `3` | Number of documents to retrieve per database | Line 170 |
| LLM validation | `db_type in COLLECTIONS` | Ensure LLM returns valid database name | Line 197 |

Sources: [rag_tutorials/rag_database_routing/rag_database_routing.py:158-206](), [rag_tutorials/rag_database_routing/rag_database_routing.py:136-156]()

## Answer Generation with LangChain Retrieval Chain

The `query_database(db: Qdrant, question: str)` function implements LangChain's retrieval chain pattern to generate contextual answers from the selected database.

### Retrieval Chain Implementation - Code Flow

```mermaid
graph TB
    subgraph QueryDB["query_database() - Lines 228-261"]
        InputParams["Parameters: db (Qdrant), question (str)"]
        AsRetriever["retriever = db.as_retriever<br/>search_type='similarity'<br/>search_kwargs={'k': 4}"]
        GetDocs["relevant_docs = retriever.get_relevant_documents(question)"]
    end
    
    subgraph PromptChain["Chain Construction - Lines 240-251"]
        ChatPrompt["ChatPromptTemplate.from_messages([<br/>('system', '...helpful AI assistant...')<br/>('human', 'context: {context}')<br/>('human', 'Question: {input}')])"]
        StuffChain["combine_docs_chain = create_stuff_documents_chain<br/>(st.session_state.llm, retrieval_qa_prompt)"]
        RetrievalChain["retrieval_chain = create_retrieval_chain<br/>(retriever, combine_docs_chain)"]
    end
    
    subgraph Invoke["Chain Invocation - Line 253"]
        InvokeChain["response = retrieval_chain.invoke({'input': question})"]
        ReturnAnswer["return response['answer'], relevant_docs"]
    end
    
    subgraph ErrorHandling["Error Handling - Lines 256-260"]
        NoDocsError["raise ValueError('No relevant documents found')"]
        CatchException["except Exception as e"]
        ErrorReturn["return 'I encountered an error...', []"]
    end
    
    InputParams --> AsRetriever
    AsRetriever --> GetDocs
    GetDocs --> ChatPrompt
    ChatPrompt --> StuffChain
    StuffChain --> RetrievalChain
    RetrievalChain --> InvokeChain
    InvokeChain --> ReturnAnswer
    
    GetDocs -->|"if not relevant_docs"| NoDocsError
    NoDocsError --> CatchException
    CatchException --> ErrorReturn
```

### LangChain Components Used

| Component | Implementation | Purpose | Code Location |
|-----------|---------------|---------|---------------|
| `Retriever` | `db.as_retriever(search_kwargs={"k": 4})` | Document retrieval with k=4 | Line 231-234 |
| `ChatPromptTemplate` | System + human messages | Structured prompt with context | Lines 240-249 |
| `create_stuff_documents_chain` | Document combination | Combine retrieved docs into context | Line 250 |
| `create_retrieval_chain` | Full RAG chain | Connect retrieval to generation | Line 251 |
| LLM | `st.session_state.llm` (`ChatOpenAI`) | Answer generation | Line 250 |

Sources: [rag_tutorials/rag_database_routing/rag_database_routing.py:228-261]()

## Web Search Fallback Mechanism

The system provides web search fallback via `_handle_web_fallback(question)` when no suitable database is found (`route_query` returns `None`). This uses LangGraph's ReAct agent pattern with DuckDuckGo search.

### Fallback Flow - LangGraph Implementation

```mermaid
graph TB
    subgraph Trigger["Fallback Trigger - Lines 373-376"]
        RouteReturnsNone["collection_type = route_query(question)<br/>if collection_type is None"]
        CallFallback["answer, relevant_docs = _handle_web_fallback(question)"]
    end
    
    subgraph HandleFallback["_handle_web_fallback() - Lines 262-284"]
        ShowInfo["st.info('No relevant documents found. Searching web...')"]
        CreateAgent["fallback_agent = create_fallback_agent(st.session_state.llm)"]
    end
    
    subgraph CreateFallback["create_fallback_agent() - Lines 208-226"]
        DefineWebResearch["def web_research(query: str) -> str:<br/>    search = DuckDuckGoSearchRun(num_results=5)<br/>    return search.run(query)"]
        CreateReactAgent["agent = create_react_agent(<br/>    model=chat_model,<br/>    tools=[web_research],<br/>    debug=False)"]
    end
    
    subgraph InvokeFallback["Agent Invocation - Lines 267-283"]
        AgentInput["agent_input = {<br/>    'messages': [HumanMessage(content=f'Research...')],<br/>    'is_last_step': False<br/>}"]
        AgentInvoke["response = fallback_agent.invoke(<br/>    agent_input,<br/>    config={'recursion_limit': 100})"]
        ExtractResponse["answer = response['messages'][-1].content"]
        ReturnWeb["return f'Web Search Result:\\n{answer}', []"]
    end
    
    subgraph ErrorRecovery["Error Recovery - Lines 280-283"]
        CatchError["except Exception"]
        GeneralLLM["fallback_response = st.session_state.llm.invoke(question).content"]
        ReturnGeneral["return f'Web search unavailable. General response: ...'"]
    end
    
    RouteReturnsNone --> CallFallback
    CallFallback --> ShowInfo
    ShowInfo --> CreateAgent
    CreateAgent --> DefineWebResearch
    DefineWebResearch --> CreateReactAgent
    CreateReactAgent --> AgentInput
    AgentInput --> AgentInvoke
    AgentInvoke --> ExtractResponse
    ExtractResponse --> ReturnWeb
    
    AgentInvoke -->|"Exception"| CatchError
    CatchError --> GeneralLLM
    GeneralLLM --> ReturnGeneral
```

### Fallback Configuration

| Component | Implementation | Purpose | Code Location |
|-----------|---------------|---------|---------------|
| Search Tool | `DuckDuckGoSearchRun(num_results=5)` | Web search with 5 results | Line 214 |
| Agent Type | `create_react_agent(model, tools, debug=False)` | LangGraph ReAct pattern | Lines 222-224 |
| Recursion Limit | `config={"recursion_limit": 100}` | Max agent iterations | Line 275 |
| Error Fallback | `st.session_state.llm.invoke(question)` | General LLM if search fails | Line 282 |

Sources: [rag_tutorials/rag_database_routing/rag_database_routing.py:262-284](), [rag_tutorials/rag_database_routing/rag_database_routing.py:208-226](), [rag_tutorials/rag_database_routing/rag_database_routing.py:373-376]()

## Session State and Initialization

The application uses Streamlit session state via `init_session_state()` and `initialize_models()` for persistent configuration and model initialization.

### Session State Variables - Code Mapping

| Session State Key | Type | Initialization | Usage |
|-------------------|------|----------------|-------|
| `st.session_state.openai_api_key` | `str` | Line 28: `""` | Lines 76, 141 for API auth |
| `st.session_state.qdrant_url` | `str` | Line 30: `""` | Line 82 for Qdrant connection |
| `st.session_state.qdrant_api_key` | `str` | Line 32: `""` | Line 83 for Qdrant auth |
| `st.session_state.embeddings` | `OpenAIEmbeddings` | Line 34: `None` | Line 77: `OpenAIEmbeddings(model="text-embedding-3-small")` |
| `st.session_state.llm` | `ChatOpenAI` | Line 36: `None` | Line 78: `ChatOpenAI(temperature=0)` |
| `st.session_state.databases` | `Dict[DatabaseType, Qdrant]` | Line 38: `{}` | Lines 89-104: populated per collection |

### Initialization Flow - `initialize_models()`

```mermaid
graph TB
    subgraph CheckCreds["Credential Check - Lines 72-75"]
        CheckKeys["if openai_api_key and qdrant_url and qdrant_api_key"]
        SetEnv["os.environ['OPENAI_API_KEY'] = st.session_state.openai_api_key"]
    end
    
    subgraph InitModels["Model Initialization - Lines 77-78"]
        InitEmbed["st.session_state.embeddings = OpenAIEmbeddings(model='text-embedding-3-small')"]
        InitLLM["st.session_state.llm = ChatOpenAI(temperature=0)"]
    end
    
    subgraph QdrantSetup["Qdrant Setup - Lines 81-99"]
        CreateClient["client = QdrantClient(url, api_key)"]
        TestConnection["client.get_collections()"]
        ForEachDB["for db_type, config in COLLECTIONS.items()"]
        TryGetColl["try: client.get_collection(config.collection_name)"]
        CreateColl["except: client.create_collection(<br/>    collection_name=config.collection_name,<br/>    vectors_config=VectorParams(size=1536, distance=Distance.COSINE))"]
    end
    
    subgraph PopulateDatabases["Populate databases Dict - Lines 100-104"]
        CreateQdrant["st.session_state.databases[db_type] = Qdrant(<br/>    client=client,<br/>    collection_name=config.collection_name,<br/>    embeddings=st.session_state.embeddings)"]
        ReturnTrue["return True"]
    end
    
    subgraph ErrorHandling["Error Handling - Lines 107-110"]
        CatchException["except Exception as e"]
        ShowError["st.error(f'Failed to connect to Qdrant: {str(e)}')"]
        ReturnFalse["return False"]
    end
    
    CheckKeys --> SetEnv
    SetEnv --> InitEmbed
    InitEmbed --> InitLLM
    InitLLM --> CreateClient
    CreateClient --> TestConnection
    TestConnection --> ForEachDB
    ForEachDB --> TryGetColl
    TryGetColl --> CreateColl
    CreateColl --> CreateQdrant
    CreateQdrant --> ReturnTrue
    
    TestConnection -->|"Exception"| CatchException
    CatchException --> ShowError
    ShowError --> ReturnFalse
```

Sources: [rag_tutorials/rag_database_routing/rag_database_routing.py:25-40](), [rag_tutorials/rag_database_routing/rag_database_routing.py:70-110]()

## Integration Dependencies

The system integrates multiple external services and frameworks for comprehensive RAG functionality.

### Technology Stack

| Component | Library | Purpose |
|-----------|---------|---------|
| **Vector Database** | `qdrant-client==1.12.1` | Document storage and similarity search |
| **LLM Provider** | `langchain-openai==0.2.14` | Embeddings and chat completions |
| **RAG Framework** | `langchain==0.3.12` | Retrieval and generation chains |
| **Agent Framework** | `agno` | Query routing agent |
| **Web Search** | `langgraph==0.2.53`, `duckduckgo-search>=6.4.2` | Fallback search |
| **UI Framework** | `streamlit>=1.29.0` | Web interface |
| **Document Processing** | `pypdf>=4.0.0` | PDF text extraction |

Sources: [rag_tutorials/rag_database_routing/requirements.txt:1-11]()

---

# Page: Deepseek Local RAG

# Deepseek Local RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_tutorials/deepseek_local_rag_agent/README.md](rag_tutorials/deepseek_local_rag_agent/README.md)
- [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py](rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py)
- [rag_tutorials/deepseek_local_rag_agent/requirements.txt](rag_tutorials/deepseek_local_rag_agent/requirements.txt)
- [rag_tutorials/vision_rag/README.md](rag_tutorials/vision_rag/README.md)
- [rag_tutorials/vision_rag/requirements.txt](rag_tutorials/vision_rag/requirements.txt)
- [rag_tutorials/vision_rag/vision_rag.py](rag_tutorials/vision_rag/vision_rag.py)

</details>



This page documents the fully local RAG (Retrieval-Augmented Generation) agent implementation using Deepseek models via Ollama, with Qdrant vector storage and Agno framework orchestration. The system provides dual operation modes: simple local chat and advanced RAG-enhanced interactions with document processing and web search fallback capabilities.

For other RAG implementations, see [Gemini Agentic RAG](#3.1), [Database Routing RAG](#3.2), and [Corrective and Hybrid RAG](#3.4). For other local model implementations, see [Local RAG with Agno](#3.6).

## System Overview

The Deepseek Local RAG agent is a Streamlit-based application that combines local language models with retrieval-augmented generation. It uses Deepseek reasoning models (via Ollama) for text generation, Snowflake Arctic embeddings for vector representations, and Qdrant Cloud for vector storage. The system supports PDF and web page ingestion, intelligent document retrieval with configurable similarity thresholds, and automatic fallback to web search when local documents are insufficient.

**Architecture Diagram**

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["Streamlit UI<br/>(deepseek_rag_agent.py:41-526)"]
        Sidebar["Sidebar Configuration<br/>(lines 71-369)"]
        ChatInput["Chat Input<br/>(line 322)"]
        History["Session State<br/>st.session_state.history"]
    end
    
    subgraph "Agent Layer"
        RAGAgent["get_rag_agent()<br/>DeepSeek RAG Agent<br/>(lines 279-301)"]
        WebAgent["get_web_search_agent()<br/>Web Search Agent<br/>(lines 259-276)"]
    end
    
    subgraph "Model Layer"
        DeepseekModel["Ollama(id=model_version)<br/>deepseek-r1:1.5b/7b"]
        LlamaModel["Ollama(id='llama3.2')<br/>for web search"]
        ArcticEmbed["OllamaEmbedderr<br/>snowflake-arctic-embed<br/>(lines 19-33)"]
    end
    
    subgraph "Document Processing"
        PDFProcessor["process_pdf()<br/>(lines 167-190)"]
        WebProcessor["process_web()<br/>(lines 193-221)"]
        TextSplitter["RecursiveCharacterTextSplitter<br/>chunk_size=1000"]
    end
    
    subgraph "Vector Storage"
        QdrantClient["init_qdrant()<br/>QdrantClient<br/>(lines 146-163)"]
        VectorStore["QdrantVectorStore<br/>collection: test-deepseek-r1<br/>(lines 243-257)"]
        Retriever["similarity_score_threshold<br/>retriever<br/>(lines 395-401)"]
    end
    
    subgraph "External Services"
        Ollama["Ollama Service<br/>Local LLM Server"]
        QdrantCloud["Qdrant Cloud<br/>Vector Database"]
        ExaAPI["ExaTools<br/>Web Search API<br/>(lines 264-268)"]
    end
    
    UI --> ChatInput
    UI --> Sidebar
    ChatInput --> RAGAgent
    ChatInput --> WebAgent
    
    RAGAgent --> DeepseekModel
    WebAgent --> LlamaModel
    WebAgent --> ExaAPI
    
    PDFProcessor --> TextSplitter
    WebProcessor --> TextSplitter
    TextSplitter --> VectorStore
    
    VectorStore --> QdrantClient
    VectorStore --> ArcticEmbed
    VectorStore --> Retriever
    
    DeepseekModel --> Ollama
    LlamaModel --> Ollama
    QdrantClient --> QdrantCloud
    
    Retriever --> RAGAgent
    History --> UI
```

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:1-526]()

## Dual Operation Modes

The system operates in two distinct modes controlled by the `st.session_state.rag_enabled` toggle [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:90-90]().

### Local Chat Mode

When RAG is disabled (`rag_enabled=False`), the system provides direct interaction with the Deepseek model without document retrieval. This mode still supports optional web search via the force toggle [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:465-523]().

**Key Components:**
- Direct prompt handling [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:465-523]()
- Optional web search integration [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:474-482]()
- Thinking process extraction using regex pattern `` [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:499-507]()

### RAG Mode

When RAG is enabled (`rag_enabled=True`), the system activates the full retrieval pipeline with document processing, vector search, and intelligent fallback strategies [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:377-463]().

**Enabled Features:**
- Document upload and processing (PDF and web URLs) [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:332-360]()
- Vector storage with Qdrant [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:225-257]()
- Similarity-based retrieval with configurable thresholds [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:111-117]()
- Automatic web search fallback when no relevant documents found [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:406-412]()
- Source attribution in responses [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:453-460]()

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:66-67, 90-91, 328-370, 377-463]()

## Document Processing Pipeline

The system supports two document input types: PDF files and web URLs. Both are processed into chunked text segments with metadata.

**Document Processing Flow**

```mermaid
graph LR
    subgraph "Input Sources"
        PDF["PDF Upload<br/>st.file_uploader<br/>(line 333)"]
        URL["Web URL<br/>st.text_input<br/>(line 334)"]
    end
    
    subgraph "Loaders"
        PyPDFLoader["PyPDFLoader<br/>(line 172)"]
        WebBaseLoader["WebBaseLoader<br/>bs4.SoupStrainer<br/>(lines 196-202)"]
    end
    
    subgraph "Processing"
        Metadata["Add Metadata<br/>source_type, file_name/url<br/>timestamp<br/>(lines 177-181, 208-212)"]
        Splitter["RecursiveCharacterTextSplitter<br/>chunk_size: 1000<br/>overlap: 200<br/>(lines 183-186, 214-217)"]
    end
    
    subgraph "Storage Check"
        VectorCheck{"st.session_state<br/>.vector_store<br/>exists?"}
        AddDocs["add_documents()<br/>(lines 344, 356)"]
        CreateStore["create_vector_store()<br/>(lines 346, 358)"]
    end
    
    subgraph "Qdrant Operations"
        CreateCollection["Create Collection<br/>test-deepseek-r1<br/>VectorParams<br/>(lines 230-236)"]
        InitVectorStore["QdrantVectorStore<br/>with OllamaEmbedderr<br/>(lines 243-247)"]
        Upload["Upload Documents<br/>(line 251)"]
    end
    
    PDF --> PyPDFLoader
    URL --> WebBaseLoader
    
    PyPDFLoader --> Metadata
    WebBaseLoader --> Metadata
    
    Metadata --> Splitter
    
    Splitter --> VectorCheck
    VectorCheck -->|"Exists"| AddDocs
    VectorCheck -->|"New"| CreateStore
    
    CreateStore --> CreateCollection
    CreateCollection --> InitVectorStore
    InitVectorStore --> Upload
```

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:167-221, 225-257, 336-360]()

### PDF Processing

The `process_pdf()` function handles PDF document ingestion [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:167-190]():

| Step | Implementation | Location |
|------|---------------|----------|
| 1. Save uploaded file | `tempfile.NamedTemporaryFile` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:170-171]() |
| 2. Load PDF | `PyPDFLoader(tmp_file.name)` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:172-172]() |
| 3. Add metadata | `source_type="pdf"`, `file_name`, `timestamp` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:177-181]() |
| 4. Split text | `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:183-186]() |
| 5. Return chunks | List of Document objects | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:187-187]() |

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:167-190]()

### Web Page Processing

The `process_web()` function extracts content from URLs [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:193-221]():

| Step | Implementation | Location |
|------|---------------|----------|
| 1. Configure loader | `WebBaseLoader` with `bs4.SoupStrainer` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:196-202]() |
| 2. Parse content | Target classes: `post-content`, `post-title`, `main` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:199-201]() |
| 3. Add metadata | `source_type="url"`, `url`, `timestamp` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:208-212]() |
| 4. Split text | `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:214-217]() |
| 5. Return chunks | List of Document objects | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:218-218]() |

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:193-221]()

## Embedding and Vector Storage

The system uses a custom embedding wrapper and Qdrant for vector storage.

### OllamaEmbedderr Class

The `OllamaEmbedderr` class wraps the Agno `OllamaEmbedder` to comply with LangChain's `Embeddings` interface [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:19-33]():

```mermaid
classDiagram
    class Embeddings {
        <<interface>>
        +embed_documents(texts)
        +embed_query(text)
    }
    
    class OllamaEmbedderr {
        -OllamaEmbedder embedder
        +__init__(model_name)
        +embed_documents(texts) List~List~float~~
        +embed_query(text) List~float~
    }
    
    class OllamaEmbedder {
        +id: str
        +dimensions: int
        +get_embedding(text)
    }
    
    Embeddings <|-- OllamaEmbedderr
    OllamaEmbedderr --> OllamaEmbedder : uses
```

**Implementation Details:**
- Default model: `snowflake-arctic-embed` [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:20-20]()
- Embedding dimensions: `1024` [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:27-27]()
- Batch processing: iterates through texts calling `embed_query()` [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:30-30]()

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:19-33]()

### Qdrant Configuration

| Component | Value | Purpose |
|-----------|-------|---------|
| Collection name | `test-deepseek-r1` | Constant identifier [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:37-37]() |
| Vector size | `1024` | Matches Arctic embeddings [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:233-233]() |
| Distance metric | `Distance.COSINE` | Similarity calculation [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:234-234]() |
| Timeout | `60` seconds | Client connection [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:159-159]() |

The `init_qdrant()` function initializes the client with credentials from session state [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:146-163](), while `create_vector_store()` handles collection creation and document upload [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:225-257]().

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:37, 146-163, 225-257]()

## Query Execution Flow

The system implements an intelligent query execution strategy with multiple fallback mechanisms.

**Query Processing Decision Tree**

```mermaid
graph TD
    UserInput["User Input<br/>(line 371)"]
    RAGCheck{"rag_enabled?<br/>(line 377)"}
    
    subgraph "RAG Mode Flow"
        Rewrite["Query Evaluation<br/>(lines 380-388)"]
        ForceCheck{"force_web_search<br/>toggle?<br/>(line 393)"}
        
        DocSearch["Document Search<br/>similarity_score_threshold<br/>(lines 395-405)"]
        DocsFound{"docs found?<br/>(line 403)"}
        
        WebEnabled{"use_web_search<br/>enabled?<br/>(line 412)"}
        WebSearch["Web Search<br/>get_web_search_agent<br/>(lines 415-423)"]
        
        BuildContext["Build Context<br/>(line 404 or 418)"]
        GenerateRAG["Generate Response<br/>get_rag_agent<br/>(lines 429-440)"]
        ShowSources["Show Document Sources<br/>(lines 453-460)"]
    end
    
    subgraph "Simple Mode Flow"
        SimpleCheck{"force_web_search?<br/>(line 474)"}
        SimpleWeb["Web Search<br/>(lines 476-482)"]
        GenerateSimple["Generate Response<br/>with thinking extraction<br/>(lines 494-520)"]
    end
    
    UserInput --> RAGCheck
    RAGCheck -->|"True"| Rewrite
    RAGCheck -->|"False"| SimpleCheck
    
    Rewrite --> ForceCheck
    ForceCheck -->|"False"| DocSearch
    ForceCheck -->|"True"| WebSearch
    
    DocSearch --> DocsFound
    DocsFound -->|"Yes"| BuildContext
    DocsFound -->|"No"| WebEnabled
    
    WebEnabled -->|"True"| WebSearch
    WebEnabled -->|"False"| GenerateRAG
    
    WebSearch --> BuildContext
    BuildContext --> GenerateRAG
    GenerateRAG --> ShowSources
    
    SimpleCheck -->|"True"| SimpleWeb
    SimpleCheck -->|"False"| GenerateSimple
    SimpleWeb --> GenerateSimple
```

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:371-523]()

### Similarity Search with Threshold

The retriever configuration enables filtering by similarity score [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:395-401]():

```mermaid
graph LR
    Query["User Query"]
    Retriever["vector_store.as_retriever<br/>search_type:<br/>'similarity_score_threshold'"]
    Config["search_kwargs:<br/>k=5<br/>score_threshold=0.7"]
    Filter["Filter Results<br/>by threshold"]
    Results["Retrieved Documents"]
    
    Query --> Retriever
    Retriever --> Config
    Config --> Filter
    Filter --> Results
```

**Configuration Parameters:**
- `k`: Maximum 5 documents returned [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:398-398]()
- `score_threshold`: Configurable via slider (0.0-1.0, default 0.7) [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:111-117]()
- Higher threshold = stricter relevance filtering

When no documents meet the threshold, the system automatically triggers web search fallback if enabled [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:406-407]().

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:111-117, 395-407]()

## Agent Configurations

The system uses two distinct agents for different purposes.

### RAG Agent

The main `get_rag_agent()` creates a DeepSeek-based reasoning agent [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:279-301]():

| Property | Value | Purpose |
|----------|-------|---------|
| Name | `"DeepSeek RAG Agent"` | Agent identifier |
| Model | `Ollama(id=st.session_state.model_version)` | Deepseek-r1:1.5b or 7b [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:283-283]() |
| Instructions | Analysis and synthesis guidelines | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:284-297]() |
| `show_tool_calls` | `True` | Display tool invocations |
| `markdown` | `True` | Render markdown responses |

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:279-301]()

### Web Search Agent

The `get_web_search_agent()` creates a specialized agent for web retrieval [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:259-276]():

| Property | Value | Purpose |
|----------|-------|---------|
| Name | `"Web Search Agent"` | Agent identifier |
| Model | `Ollama(id="llama3.2")` | Lighter model for search [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:263-263]() |
| Tools | `ExaTools` with API key | Web search capability [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:264-268]() |
| Instructions | Search and summarize guidelines | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:269-273]() |

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:259-276, 134]()

## Session State Management

The application uses Streamlit's session state to maintain user data across interactions [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:44-67]():

| State Variable | Type | Purpose | Default | Location |
|---------------|------|---------|---------|----------|
| `qdrant_api_key` | str | Qdrant authentication | `""` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:46-47]() |
| `model_version` | str | Selected Deepseek model | `"deepseek-r1:1.5b"` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:50-51]() |
| `vector_store` | QdrantVectorStore | Vector store instance | `None` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:52-53]() |
| `history` | List[dict] | Chat message history | `[]` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:56-57]() |
| `rag_enabled` | bool | RAG mode toggle | `True` | [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:66-67]() |

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:44-67]()

## Response Generation

The system generates responses differently based on mode and available context.

### RAG Mode Response Generation

**Context Building:**
1. Document search results concatenated [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:404-404]()
2. Web search results formatted with prefix [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:418-418]()
3. Full prompt constructed with context and original question [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:432-435]()

**Response Display:**
- Assistant message with content [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:449-450]()
- Expandable source citations with metadata [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:453-460]()

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:404, 418, 427-463]()

### Local Chat Mode Response Generation

**Thinking Process Extraction:**
1. Regex pattern matches `<think>` tags [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:499-499]()
2. Extracts thinking content using `re.search()` [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:500-500]()
3. Displays thinking process in expandable section [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:517-519]()

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:497-520]()

## Setup Requirements

### Ollama Models

Models must be pulled before running [rag_tutorials/deepseek_local_rag_agent/README.md:43-55]():

```bash
ollama pull deepseek-r1:1.5b
ollama pull snowflake-arctic-embed
ollama pull llama3.2
```

Sources: [rag_tutorials/deepseek_local_rag_agent/README.md:43-55]()

## Execution Flow Summary

```mermaid
sequenceDiagram
    participant User
    participant StreamlitUI
    participant DocumentProcessor
    participant QdrantVectorStore
    participant RAGAgent
    participant Ollama
    
    User->>StreamlitUI: Upload PDF
    StreamlitUI->>DocumentProcessor: process_pdf()
    DocumentProcessor->>QdrantVectorStore: create_vector_store()
    QdrantVectorStore->>Ollama: Embed (snowflake-arctic-embed)
    Ollama-->>QdrantVectorStore: Vectors
    
    User->>StreamlitUI: Submit query
    StreamlitUI->>QdrantVectorStore: Retrieve docs
    QdrantVectorStore-->>StreamlitUI: Context
    StreamlitUI->>RAGAgent: Generate response
    RAGAgent->>Ollama: deepseek-r1 inference
    Ollama-->>RAGAgent: Response
    RAGAgent-->>StreamlitUI: Final text + sources
    StreamlitUI-->>User: Display
```

Sources: [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:167-523]()

---

# Page: Corrective and Hybrid RAG

# Corrective and Hybrid RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_tutorials/agentic_rag_math_agent/rag/query_router.py](rag_tutorials/agentic_rag_math_agent/rag/query_router.py)
- [rag_tutorials/ai_blog_search/README.md](rag_tutorials/ai_blog_search/README.md)
- [rag_tutorials/ai_blog_search/app.py](rag_tutorials/ai_blog_search/app.py)
- [rag_tutorials/ai_blog_search/requirements.txt](rag_tutorials/ai_blog_search/requirements.txt)
- [rag_tutorials/autonomous_rag/autorag.py](rag_tutorials/autonomous_rag/autorag.py)
- [rag_tutorials/corrective_rag/README.md](rag_tutorials/corrective_rag/README.md)
- [rag_tutorials/corrective_rag/corrective_rag.py](rag_tutorials/corrective_rag/corrective_rag.py)
- [rag_tutorials/corrective_rag/requirements.txt](rag_tutorials/corrective_rag/requirements.txt)
- [rag_tutorials/hybrid_search_rag/README.md](rag_tutorials/hybrid_search_rag/README.md)
- [rag_tutorials/hybrid_search_rag/main.py](rag_tutorials/hybrid_search_rag/main.py)
- [rag_tutorials/hybrid_search_rag/requirements.txt](rag_tutorials/hybrid_search_rag/requirements.txt)
- [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py](rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py)
- [rag_tutorials/llama3.1_local_rag/llama3.1_local_rag.py](rag_tutorials/llama3.1_local_rag/llama3.1_local_rag.py)
- [rag_tutorials/llama3.1_local_rag/requirements.txt](rag_tutorials/llama3.1_local_rag/requirements.txt)
- [rag_tutorials/local_hybrid_search_rag/README.md](rag_tutorials/local_hybrid_search_rag/README.md)
- [rag_tutorials/local_hybrid_search_rag/local_main.py](rag_tutorials/local_hybrid_search_rag/local_main.py)
- [rag_tutorials/local_hybrid_search_rag/requirements.txt](rag_tutorials/local_hybrid_search_rag/requirements.txt)

</details>



This document covers two advanced RAG implementations that address common retrieval challenges: **Corrective RAG** and **Hybrid RAG**. Both systems implement sophisticated strategies to improve answer quality beyond basic semantic retrieval.

**Corrective RAG** uses a multi-stage workflow with LangGraph to validate retrieved documents, transform queries, and fallback to web search when local documents are insufficient. **Hybrid RAG** combines semantic vector search with keyword-based search and reranking to improve retrieval precision.

For basic RAG implementations, see [Local RAG with Agno](#3.6). For agentic RAG with query rewriting, see [Gemini Agentic RAG](#3.1). For intelligent routing across multiple databases, see [Database Routing RAG](#3.2).

**Scope**: This page documents the corrective RAG system in [rag_tutorials/corrective_rag/]() and the hybrid search RAG system in [rag_tutorials/hybrid_search_rag/]().

## Corrective RAG System

The corrective RAG system implements a self-correcting retrieval pipeline that evaluates document relevance and adaptively improves retrieval through query transformation and web search fallback.

### LangGraph Workflow Architecture

```mermaid
graph TB
    Start["Entry Point"] --> Retrieve["retrieve()<br/>Qdrant Vector Search"]
    Retrieve --> Grade["grade_documents()<br/>Claude Relevance Assessment"]
    Grade --> Decision{"decide_to_generate()<br/>Check run_web_search"}
    
    Decision -->|"run_web_search == 'Yes'"| Transform["transform_query()<br/>Query Rewriting"]
    Decision -->|"run_web_search == 'No'"| Generate["generate()<br/>Claude Answer Generation"]
    
    Transform --> WebSearch["web_search()<br/>Tavily API"]
    WebSearch --> Generate
    Generate --> End["END"]
    
    subgraph State["GraphState"]
        Question["question: str"]
        Documents["documents: List[Document]"]
        RunSearch["run_web_search: str"]
        Generation["generation: str"]
    end
```

**Diagram: Corrective RAG LangGraph Workflow**

Sources: [rag_tutorials/corrective_rag/corrective_rag.py:406-430]()

### Core Components and State Management

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `GraphState` | `TypedDict` with `keys: Dict[str, any]` | State container passed between nodes |
| `retrieve()` | [rag_tutorials/corrective_rag/corrective_rag.py:229-238]() | Retrieves documents from Qdrant using `retriever.get_relevant_documents()` |
| `grade_documents()` | [rag_tutorials/corrective_rag/corrective_rag.py:280-336]() | Uses Claude to score documents as "yes"/"no" for relevance |
| `transform_query()` | [rag_tutorials/corrective_rag/corrective_rag.py:339-371]() | Rewrites query to improve semantic search |
| `web_search()` | [rag_tutorials/corrective_rag/corrective_rag.py:84-152]() | Fallback to `TavilySearchResults` when documents irrelevant |
| `generate()` | [rag_tutorials/corrective_rag/corrective_rag.py:241-278]() | Final answer generation using Claude with retrieved context |
| `decide_to_generate()` | [rag_tutorials/corrective_rag/corrective_rag.py:374-385]() | Routing function checking `run_web_search` flag |

The workflow uses LangGraph's `StateGraph` to orchestrate node execution with conditional edges based on document relevance scores.

Sources: [rag_tutorials/corrective_rag/corrective_rag.py:225-430]()

### Document Grading Mechanism

```mermaid
sequenceDiagram
    participant G as grade_documents()
    participant C as Claude 4.5 Sonnet
    participant D as Document
    
    loop For each retrieved document
        G->>C: Send prompt with document + question
        C->>G: Return JSON: {"score": "yes/no"}
        
        alt score == "yes"
            G->>G: Add to filtered_docs
            Note over G: Keep document
        else score == "no"
            G->>G: Set run_web_search = "Yes"
            Note over G: Trigger query transformation
        end
    end
    
    G->>G: Return filtered_docs + run_web_search flag
```

**Diagram: Document Relevance Grading Flow**

The `grade_documents()` function uses a prompt template at [rag_tutorials/corrective_rag/corrective_rag.py:290-301]() that instructs Claude to return only `{"score": "yes"}` or `{"score": "no"}`. The function parses the JSON response and sets the `run_web_search` flag if any documents are irrelevant.

Sources: [rag_tutorials/corrective_rag/corrective_rag.py:280-336]()

### Technology Stack

| Layer | Technology | Configuration |
|-------|-----------|---------------|
| **LLM** | `ChatAnthropic` | `model="claude-sonnet-4-5"`, `temperature=0`, `max_tokens=1000` |
| **Embeddings** | `OpenAIEmbeddings` | `model="text-embedding-3-small"` |
| **Vector DB** | Qdrant | Cloud or local deployment via `QdrantClient` |
| **Web Search** | Tavily API | `TavilySearchResults` with `max_results=3`, `search_depth="advanced"` |
| **Orchestration** | LangGraph | `StateGraph` with conditional edges |
| **UI** | Streamlit | Session state for API keys and document processing |

Sources: [rag_tutorials/corrective_rag/corrective_rag.py:1-27](), [rag_tutorials/corrective_rag/README.md:50-58]()

### Query Transformation Strategy

The `transform_query()` function uses a prompt that analyzes "core semantic meaning and intent" to generate a "search-optimized version" of the query. This rewriting happens only when `decide_to_generate()` returns `"transform_query"`, which occurs when documents are graded as irrelevant.

```python
# Prompt at corrective_rag.py:347-354
prompt = PromptTemplate(
    template="""Generate a search-optimized version of this question by 
    analyzing its core semantic meaning and intent.
    \n ------- \n
    {question}
    \n ------- \n
    Return only the improved question with no additional text:""",
    input_variables=["question"],
)
```

The transformed query is then passed to `web_search()` which uses Tavily API to retrieve external content, appending results as a `Document` with metadata `{"source": "tavily_search"}`.

Sources: [rag_tutorials/corrective_rag/corrective_rag.py:339-371](), [rag_tutorials/corrective_rag/corrective_rag.py:84-152]()

## Hybrid RAG System

The hybrid RAG system uses the RAGLite framework to combine semantic vector search with keyword-based search, applying reranking for improved retrieval precision.

### RAGLite Pipeline Architecture

```mermaid
graph LR
    Query["User Query"] --> HybridSearch["hybrid_search()<br/>Vector + Keyword"]
    HybridSearch --> ChunkIDs["chunk_ids, scores"]
    ChunkIDs --> Retrieve["retrieve_chunks()<br/>Fetch from DB"]
    Retrieve --> Chunks["Raw Chunks"]
    Chunks --> Rerank["rerank_chunks()<br/>Cohere Reranker"]
    Rerank --> TopChunks["Top Ranked Chunks"]
    
    TopChunks --> CheckEmpty{"chunks.length > 0?"}
    CheckEmpty -->|Yes| RAG["rag()<br/>Claude with Context"]
    CheckEmpty -->|No| Fallback["handle_fallback()<br/>Claude without Context"]
    
    RAG --> Answer["Streaming Answer"]
    Fallback --> Answer
    
    subgraph RAGLiteConfig
        LLM["llm: claude-3-opus"]
        Embedder["embedder: text-embedding-3-large"]
        Reranker["reranker: Cohere"]
        DB["db_url: PostgreSQL/SQLite"]
    end
```

**Diagram: Hybrid RAG Pipeline with Fallback**

Sources: [rag_tutorials/hybrid_search_rag/main.py:79-100](), [rag_tutorials/hybrid_search_rag/main.py:102-120]()

### Core Functions and Flow

| Function | Location | Purpose |
|----------|----------|---------|
| `initialize_config()` | [rag_tutorials/hybrid_search_rag/main.py:23-56]() | Creates `RAGLiteConfig` with API keys and model settings |
| `process_document()` | [rag_tutorials/hybrid_search_rag/main.py:58-77]() | Calls `insert_document()` from RAGLite to chunk and embed PDFs |
| `perform_search()` | [rag_tutorials/hybrid_search_rag/main.py:79-100]() | Three-stage: `hybrid_search()` → `retrieve_chunks()` → `rerank_chunks()` |
| `handle_fallback()` | [rag_tutorials/hybrid_search_rag/main.py:102-120]() | Direct Claude API call when no relevant documents found |
| `rag()` | RAGLite library | Main RAG function with streaming response generation |

The system uses `st.session_state.my_config` to store the `RAGLiteConfig` instance across Streamlit reruns.

Sources: [rag_tutorials/hybrid_search_rag/main.py:1-215]()

### Hybrid Search Implementation

```mermaid
flowchart TD
    Input["Query String"] --> HS["hybrid_search()<br/>num_results=10"]
    
    HS --> VectorSearch["Semantic Search<br/>text-embedding-3-large"]
    HS --> KeywordSearch["Keyword Search<br/>BM25/Full-Text"]
    
    VectorSearch --> Combine["Score Combination"]
    KeywordSearch --> Combine
    
    Combine --> ChunkIDs["Top 10 chunk_ids"]
    ChunkIDs --> RC["retrieve_chunks()"]
    RC --> RawChunks["Full Chunk Content"]
    
    RawChunks --> Rerank["rerank_chunks()<br/>Cohere Reranker"]
    Rerank --> Filtered["Top 5 chunks<br/>for context"]
```

**Diagram: Hybrid Search Components**

The `hybrid_search()` function from RAGLite combines:
1. **Semantic search**: Uses OpenAI embeddings (`text-embedding-3-large`) with cosine similarity
2. **Keyword search**: BM25 or full-text search depending on database backend
3. **Score fusion**: Combines scores from both methods

After retrieval, `rerank_chunks()` applies Cohere's reranker to select the most relevant chunks for context.

Sources: [rag_tutorials/hybrid_search_rag/main.py:79-100](), [rag_tutorials/hybrid_search_rag/README.md:6-20]()

### RAGLiteConfig Setup

```mermaid
classDiagram
    class RAGLiteConfig {
        +str db_url
        +str llm
        +str embedder
        +bool embedder_normalize
        +int chunk_max_size
        +int embedder_sentence_window_size
        +Reranker reranker
    }
    
    class Reranker {
        +str model: "cohere"
        +str api_key
        +str lang: "en"
    }
    
    RAGLiteConfig --> Reranker
    
    note for RAGLiteConfig "Initialized in\ninitialize_config()"
```

**Diagram: RAGLiteConfig Structure**

Configuration parameters:
- `db_url`: PostgreSQL connection string (recommended: Neon) or SQLite path
- `llm`: `"claude-3-opus-20240229"` for generation
- `embedder`: `"text-embedding-3-large"` with `embedder_normalize=True`
- `chunk_max_size`: `2000` characters per chunk
- `embedder_sentence_window_size`: `2` sentences for context window
- `reranker`: `Reranker("cohere", api_key=cohere_key, lang="en")`

Sources: [rag_tutorials/hybrid_search_rag/main.py:23-56]()

### Fallback Strategy

When `perform_search()` returns an empty list or `len(reranked_chunks) == 0`, the system calls `handle_fallback()` which bypasses RAG entirely and uses Claude's general knowledge:

```python
# From main.py:102-120
def handle_fallback(query: str) -> str:
    client = anthropic.Anthropic(api_key=st.session_state.user_env["ANTHROPIC_API_KEY"])
    system_prompt = """You are a helpful AI assistant. When you don't know something, 
    be honest about it. Provide clear, concise, and accurate responses. If the question 
    is not related to any specific document, use your general knowledge to answer."""
    
    message = client.messages.create(
        model="claude-3-sonnet-20240229",
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": query}],
        temperature=0.7
    )
    return message.content[0].text
```

This provides a graceful degradation when documents don't contain relevant information.

Sources: [rag_tutorials/hybrid_search_rag/main.py:102-120](), [rag_tutorials/hybrid_search_rag/main.py:186-190]()

## Comparison and Use Cases

### Architectural Differences

| Aspect | Corrective RAG | Hybrid RAG |
|--------|---------------|------------|
| **Orchestration** | LangGraph state machine | RAGLite linear pipeline |
| **Search Strategy** | Pure semantic (Qdrant) | Hybrid semantic + keyword |
| **Validation** | Document grading with Claude | Reranking with Cohere |
| **Fallback** | Web search (Tavily) | Direct LLM query |
| **State Management** | `GraphState` TypedDict | Function parameters |
| **Query Optimization** | Explicit query transformation | Implicit via hybrid search |
| **Complexity** | High (6 nodes, conditional edges) | Medium (3-stage pipeline) |

### State Machine vs Pipeline

```mermaid
graph TB
    subgraph Corrective["Corrective RAG (LangGraph)"]
        direction TB
        C1["retrieve"] --> C2["grade_documents"]
        C2 --> C3{"decide_to_generate"}
        C3 -->|Relevant| C4["generate"]
        C3 -->|Irrelevant| C5["transform_query"]
        C5 --> C6["web_search"]
        C6 --> C4
    end
    
    subgraph Hybrid["Hybrid RAG (RAGLite)"]
        direction TB
        H1["hybrid_search"] --> H2["retrieve_chunks"]
        H2 --> H3["rerank_chunks"]
        H3 --> H4{"len > 0?"}
        H4 -->|Yes| H5["rag with context"]
        H4 -->|No| H6["fallback without context"]
    end
```

**Diagram: Control Flow Comparison**

**Corrective RAG** uses a state machine with branching logic and backtracking (query transformation), making it suitable for scenarios where retrieval quality is uncertain and iterative refinement is valuable.

**Hybrid RAG** uses a linear pipeline with a single fallback decision point, making it simpler and faster for scenarios where hybrid search + reranking provides sufficient accuracy.

Sources: [rag_tutorials/corrective_rag/corrective_rag.py:406-430](), [rag_tutorials/hybrid_search_rag/main.py:79-100]()

### Use Case Selection

**Choose Corrective RAG when:**
- Document corpus is incomplete or specialized
- Need explicit validation of retrieval quality
- Want to augment local knowledge with web search
- Require transparency in relevance judgments
- Building systems where correctness is critical

**Choose Hybrid RAG when:**
- Need to balance semantic and keyword matching
- Have comprehensive document coverage
- Want simpler implementation with fewer moving parts
- Prefer reranking over grading
- Building general-purpose Q&A systems

Sources: [rag_tutorials/corrective_rag/README.md:1-12](), [rag_tutorials/hybrid_search_rag/README.md:1-10]()

## Implementation Details

### Document Processing

**Corrective RAG** document ingestion flow:
```python
# From corrective_rag.py:174-222
1. Load document via WebBaseLoader/PyPDFLoader/TextLoader
2. Split with RecursiveCharacterTextSplitter (chunk_size=500, overlap=100)
3. Create/delete Qdrant collection "rag-qdrant"
4. Create Qdrant vectorstore with OpenAI embeddings
5. Add documents via vectorstore.add_documents()
6. Create retriever from vectorstore
```

**Hybrid RAG** document ingestion flow:
```python
# From main.py:58-77
1. Save uploaded file to temporary path
2. Call insert_document(Path(file_path), config=my_config)
3. RAGLite handles chunking (chunk_max_size=2000)
4. RAGLite generates embeddings and stores in PostgreSQL/SQLite
5. Delete temporary file
```

Sources: [rag_tutorials/corrective_rag/corrective_rag.py:155-222](), [rag_tutorials/hybrid_search_rag/main.py:58-77]()

### API Key Configuration

Both systems use Streamlit session state for API key management:

**Corrective RAG** configuration (sidebar):
- `st.session_state.anthropic_api_key` - Claude 4.5 Sonnet
- `st.session_state.openai_api_key` - Embeddings
- `st.session_state.tavily_api_key` - Web search
- `st.session_state.qdrant_url` - Vector database URL
- `st.session_state.qdrant_api_key` - Vector database credentials

**Hybrid RAG** configuration (sidebar):
- OpenAI API key - Embeddings
- Anthropic API key - Claude 3 Opus/Sonnet
- Cohere API key - Reranking
- Database URL - PostgreSQL or SQLite connection string

Both validate required keys before allowing document upload and querying.

Sources: [rag_tutorials/corrective_rag/corrective_rag.py:31-61](), [rag_tutorials/hybrid_search_rag/main.py:129-149]()

### Dependencies and Requirements

**Corrective RAG** dependencies:
```
langchain==0.3.12
langgraph==0.2.53
qdrant-client==1.12.1
langchain-openai==0.2.14
langchain-anthropic==0.3.0
tavily-python==0.5.0
streamlit==1.41.1
tenacity==8.5.0
```

**Hybrid RAG** dependencies:
```
raglite==0.2.1
pydantic==2.10.1
sqlalchemy>=2.0.0
psycopg2-binary>=2.9.9
openai>=1.0.0
cohere>=4.37
rerankers==0.6.0
spacy>=3.7.0
streamlit
anthropic
```

Hybrid RAG additionally requires the spaCy sentence model: `xx_sent_ud_sm-3.7.0`

Sources: [rag_tutorials/corrective_rag/requirements.txt](), [rag_tutorials/hybrid_search_rag/requirements.txt](), [rag_tutorials/hybrid_search_rag/README.md:49-52]()

### Error Handling and Retries

**Corrective RAG** uses the `tenacity` library for retry logic on web search:
```python
# From corrective_rag.py:80-82
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def execute_tavily_search(tool, query):
    return tool.invoke({"query": query})
```

The `web_search()` function also includes comprehensive error handling with Streamlit progress indicators and graceful degradation when Tavily API fails.

**Hybrid RAG** wraps all major operations in try-except blocks, logging errors and returning empty results or fallback responses. The `handle_fallback()` function provides a final safety net when all retrieval attempts fail.

Sources: [rag_tutorials/corrective_rag/corrective_rag.py:80-152](), [rag_tutorials/hybrid_search_rag/main.py:79-120]()

---

# Page: Cohere RAG Agent

# Cohere RAG Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.gitignore](.gitignore)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/test_session_state.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/test_session_state.py)
- [rag_tutorials/rag_agent_cohere/README.md](rag_tutorials/rag_agent_cohere/README.md)
- [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py](rag_tutorials/rag_agent_cohere/rag_agent_cohere.py)
- [rag_tutorials/rag_agent_cohere/requirements.txt](rag_tutorials/rag_agent_cohere/requirements.txt)

</details>



This document describes the Cohere RAG Agent, a Retrieval-Augmented Generation system that uses Cohere's `command-r7b-12-2024` model with LangGraph orchestration and web search fallback capabilities. The system processes PDF documents, stores embeddings in Qdrant, and provides intelligent question-answering with automatic fallback to web search when document retrieval yields insufficient results.

For other RAG implementations with different strategies, see [Gemini Agentic RAG](#3.1), [Database Routing RAG](#3.2), and [Corrective and Hybrid RAG](#3.4).

Sources: [rag_tutorials/rag_agent_cohere/README.md:1-29](), [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:1-320]()

## System Architecture

The Cohere RAG Agent implements a two-tier retrieval strategy: primary document-based RAG with similarity threshold filtering, and fallback to LangGraph-orchestrated web search when document retrieval fails. The system uses Qdrant cloud for vector storage and Streamlit for the user interface.

```mermaid
graph TB
    User["User Interface<br/>(Streamlit)"]
    Upload["Document Upload<br/>PDF file"]
    Query["User Query<br/>chat_input"]
    
    Upload --> ProcessDoc["process_document()<br/>PyPDFLoader + TextSplitter"]
    ProcessDoc --> CreateVector["create_vector_stores()<br/>QdrantVectorStore"]
    CreateVector --> Qdrant[("Qdrant Cloud<br/>Collection: cohere_rag<br/>VectorParams(size=1024)")]
    
    Query --> ProcessQuery["process_query()<br/>Main orchestration"]
    ProcessQuery --> Retriever["as_retriever()<br/>similarity_score_threshold<br/>k=10, threshold=0.7"]
    Qdrant --> Retriever
    
    Retriever --> Decision{"Relevant docs<br/>found?"}
    
    Decision -->|"Yes"| RAGChain["create_retrieval_chain()<br/>create_stuff_documents_chain()<br/>langchain-ai/retrieval-qa-chat"]
    Decision -->|"No"| FallbackAgent["create_fallback_agent()<br/>create_react_agent()<br/>DuckDuckGoSearchRun"]
    
    RAGChain --> Response["Answer + Sources"]
    FallbackAgent --> WebSearch["Web Research<br/>tool: web_research"]
    WebSearch --> Response
    
    Response --> PostProcess["post_process()<br/>Summarization if > 500 chars"]
    PostProcess --> User
    
    User --> SessionState["st.session_state<br/>vectorstore<br/>chat_history<br/>api_keys"]
```

**Diagram: System Architecture - Component Interaction Flow**

Sources: [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:95-233]()

## Core Components

### Document Processing Pipeline

The document processing pipeline converts uploaded PDFs into vector embeddings stored in Qdrant. The system uses `PyPDFLoader` for PDF parsing and `RecursiveCharacterTextSplitter` for chunking.

```mermaid
graph LR
    FileUploader["st.file_uploader<br/>type=['pdf']"] --> TempFile["tempfile.NamedTemporaryFile<br/>suffix='.pdf'"]
    TempFile --> Loader["PyPDFLoader(tmp_path)"]
    Loader --> Documents["documents = loader.load()"]
    
    Documents --> Splitter["RecursiveCharacterTextSplitter<br/>chunk_size=1000<br/>chunk_overlap=200"]
    Splitter --> Texts["texts: List[Document]"]
    
    Texts --> VectorStore["create_vector_stores(texts)"]
    VectorStore --> Collection["QdrantClient.create_collection<br/>COLLECTION_NAME='cohere_rag'"]
    Collection --> Embed["CohereEmbeddings<br/>model='embed-english-v3.0'"]
    Embed --> Store["QdrantVectorStore.add_documents"]
```

**Diagram: Document Processing Pipeline - from PDF to Vector Storage**

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `process_document(file)` | Loads and splits PDF into chunks | Uses `tempfile.NamedTemporaryFile` [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:97]() |
| `create_vector_stores(texts)` | Creates Qdrant collection and adds documents | `COLLECTION_NAME="cohere_rag"`, `VectorParams(size=1024)` [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:113-120]() |

Sources: [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:95-139]()

### Vector Storage Configuration

The system uses Qdrant cloud with specific configuration for Cohere embeddings. The collection is created with 1024-dimensional vectors using cosine distance.

```python
# Collection configuration at rag_agent_cohere.py:119-121
client.create_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(size=1024,
                             distance=Distance.COSINE))

# Embedding initialization at rag_agent_cohere.py:84-85
embedding = CohereEmbeddings(model="embed-english-v3.0",
                            cohere_api_key=st.session_state.cohere_api_key)
```

| Configuration | Value | Location |
|--------------|-------|----------|
| Collection Name | `"cohere_rag"` | [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:113]() |
| Vector Dimension | 1024 | [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:120]() |
| Distance Metric | COSINE | [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:121]() |
| Embedding Model | `embed-english-v3.0` | [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:84]() |

Sources: [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:84-85](), [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:113-139]()

### Query Processing with Dual Strategy

The `process_query()` function implements the core two-tier strategy: document retrieval with threshold filtering, followed by web search fallback.

```mermaid
graph TD
    Query["process_query(vectorstore, query)"]
    Query --> Retriever["retriever = vectorstore.as_retriever()<br/>search_type='similarity_score_threshold'<br/>k=10, score_threshold=0.7"]
    
    Retriever --> GetDocs["get_relevant_documents(query)"]
    GetDocs --> CheckDocs{"len(relevant_docs)<br/>> 0?"}
    
    CheckDocs -->|"Yes: Documents found"| PullPrompt["hub.pull('langchain-ai/retrieval-qa-chat')"]
    PullPrompt --> CreateChain["create_stuff_documents_chain<br/>(chat_model, retrieval_qa_prompt)"]
    CreateChain --> RetrievalChain["create_retrieval_chain<br/>(retriever, combine_docs_chain)"]
    RetrievalChain --> InvokeRAG["retrieval_chain.invoke({'input': query})"]
    InvokeRAG --> ReturnDocs["return response['answer'], relevant_docs"]
    
    CheckDocs -->|"No: Below threshold"| InfoMsg["st.info('No relevant documents found.<br/>Searching web...')"]
    InfoMsg --> CreateAgent["create_fallback_agent(chat_model)<br/>Returns: create_react_agent"]
    CreateAgent --> AgentInput["AgentState:<br/>messages=[HumanMessage],<br/>is_last_step=False"]
    AgentInput --> InvokeAgent["fallback_agent.invoke<br/>(agent_input, config)"]
    InvokeAgent --> ExtractMsg["Extract last_message.content<br/>from response['messages']"]
    ExtractMsg --> ReturnWeb["return 'Web Search Result: ...' , []"]
```

**Diagram: Query Processing - Dual-Strategy Decision Flow**

The retriever uses a similarity score threshold of 0.7, meaning documents must have at least 70% similarity to be considered relevant [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:189](). When this threshold is not met, the system transitions to web search.

Sources: [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:181-232]()

### LangGraph Fallback Agent

The fallback agent uses LangGraph's `create_react_agent` function to orchestrate web search when document retrieval fails. The agent includes rate limiting for DuckDuckGo API calls via the `RateLimitedDuckDuckGo` class.

```mermaid
graph TB
    CreateFallback["create_fallback_agent(chat_model)"]
    CreateFallback --> DefineFunc["Define: web_research(query)<br/>Inner function"]
    
    DefineFunc --> SearchTool["DuckDuckGoSearchRun(num_results=5)"]
    SearchTool --> ToolList["tools = [web_research]"]
    
    ToolList --> CreateReact["create_react_agent<br/>(model=chat_model,<br/>tools=tools,<br/>debug=False)"]
    
    CreateReact --> AgentReturn["Returns: LangGraph Agent"]
    
    subgraph "Rate Limiting"
        RateLimited["RateLimitedDuckDuckGo"]
        RateLimited --> Retry["@retry decorator<br/>wait_exponential<br/>stop_after_attempt(3)"]
        Retry --> Sleep["sleep(2) between requests<br/>sleep(5) on rate limit"]
    end
```

**Diagram: Fallback Agent Creation - LangGraph ReAct Agent with Web Search**

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Agent Type | `create_react_agent` | ReAct pattern for reasoning and action [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:175]() |
| Tool | `web_research(query)` | Wrapper around `DuckDuckGoSearchRun` [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:164-171]() |
| Rate Limiting | `RateLimitedDuckDuckGo` | Prevents API rate limit errors with `tenacity` retries [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:147-159]() |
| State Schema | `AgentState` | Defines messages and `is_last_step` fields [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:142-145]() |

Sources: [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:141-179]()

### Chat Model and Embeddings Configuration

The system uses Cohere's latest models with specific configurations for deterministic output.

```python
# Chat model initialization at rag_agent_cohere.py:87-91
chat_model = ChatCohere(model="command-r7b-12-2024",
                       temperature=0.1,
                       max_tokens=512,
                       verbose=True,
                       cohere_api_key=st.session_state.cohere_api_key)
```

| Model | Purpose | Configuration |
|-------|---------|---------------|
| `command-r7b-12-2024` | Chat and RAG generation | `temperature=0.1`, `max_tokens=512` [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:87-91]() |
| `embed-english-v3.0` | Document and query embeddings | 1024-dimensional vectors [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:84]() |

Sources: [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:84-91]()

## Session State Management

The application uses Streamlit's session state to manage persistent data across reruns.

```mermaid
graph TB
    InitSession["init_session_state()"]
    InitSession --> CheckKeys["Check if keys exist in<br/>st.session_state"]
    
    CheckKeys --> Keys["api_keys_submitted: bool<br/>chat_history: List[dict]<br/>vectorstore: QdrantVectorStore<br/>qdrant_api_key: str<br/>qdrant_url: str"]
    
    Sidebar["sidebar_api_form()"]
    Sidebar --> FormCheck{"api_keys_submitted?"}
    FormCheck -->|"True"| ShowSuccess["Display verified status<br/>+ Reset button"]
    FormCheck -->|"False"| ShowForm["Display credential form:<br/>cohere_key, qdrant_key, qdrant_url"]
    
    ShowForm --> Submit["Submit Credentials"]
    Submit --> Validate["QdrantClient.get_collections()<br/>Validate connection"]
    Validate -->|"Success"| SetState["Set session state keys<br/>api_keys_submitted = True"]
    Validate -->|"Failure"| Error["st.error('Qdrant connection failed')"]
    
    SetState --> Rerun["st.rerun()"]
```

**Diagram: Session State Initialization and API Credential Flow**

| Session Key | Type | Purpose |
|------------|------|---------|
| `api_keys_submitted` | `bool` | Tracks credential verification status [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:24]() |
| `chat_history` | `List` | Stores conversation messages [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:26]() |
| `vectorstore` | `QdrantVectorStore` | Cached vector store instance [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:28]() |

Sources: [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:22-66]()

## Data Flow Pattern

The sequence below illustrates the end-to-end processing from document ingestion to response generation.

```mermaid
sequenceDiagram
    participant U as User
    participant UI as Streamlit UI
    participant PD as process_document()
    participant CVS as create_vector_stores()
    participant Q as Qdrant Cloud
    participant PQ as process_query()
    participant R as Retriever
    participant RC as RAG Chain
    participant FA as Fallback Agent
    participant DG as DuckDuckGo
    
    U->>UI: Upload PDF file
    UI->>PD: file.getvalue()
    PD->>PD: PyPDFLoader.load()
    PD->>PD: RecursiveCharacterTextSplitter
    PD-->>UI: texts: List[Document]
    
    UI->>CVS: texts
    CVS->>Q: create_collection("cohere_rag")
    CVS->>Q: add_documents(texts)
    Q-->>CVS: Success
    CVS-->>UI: vectorstore
    
    U->>UI: Ask question
    UI->>PQ: vectorstore, query
    PQ->>R: as_retriever(threshold=0.7)
    R->>Q: similarity_search
    Q-->>R: relevant_docs
    
    alt Documents found (score >= 0.7)
        R-->>PQ: relevant_docs
        PQ->>RC: create_retrieval_chain()
        RC-->>PQ: response['answer']
        PQ-->>UI: answer, sources
    else No relevant documents
        R-->>PQ: []
        PQ->>FA: create_fallback_agent()
        FA->>DG: web_research(query)
        DG-->>FA: search results
        FA-->>PQ: agent response
        PQ-->>UI: web answer, []
    end
    
    UI-->>U: Display answer + sources
```

**Diagram: End-to-End Data Flow - Document Upload to Query Response**

Sources: [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:95-295]()

## Post-Processing and Response Formatting

The `post_process()` function handles answer summarization for long responses and formats source citations for the UI.

```python
# Post-processing logic at rag_agent_cohere.py:234-248
def post_process(answer, sources):
    answer = answer.strip()
    
    # Summarize long answers
    if len(answer) > 500:
        summary_prompt = f"Summarize the following answer in 2-3 sentences: {answer}"
        summary = chat_model.invoke(summary_prompt).content
        answer = f"{summary}\n\nFull Answer: {answer}"
    
    # Format sources with truncation
    formatted_sources = []
    for i, source in enumerate(sources, 1):
        formatted_source = f"{i}. {source.page_content[:200]}..."
        formatted_sources.append(formatted_source)
    
    return answer, formatted_sources
```

Sources: [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:234-248]()

## User Interface Components

The Streamlit UI provides document upload, chat interface, and data management controls.

| UI Element | Function | Location |
|-----------|----------|----------|
| `st.file_uploader` | PDF document upload | [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:252]() |
| `st.chat_input` | User query input | [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:269]() |
| `st.chat_message` | Display chat history | [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:265-267]() |
| `st.expander` | Show retrieved document sources | [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:280-283]() |
| `st.button` | Reset credentials or clear chat | [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:40, 296, 311]() |

Sources: [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:250-320]()

## Dependencies and Requirements

The system relies on specific versions of LangChain and Cohere libraries to ensure compatibility with the `command-r7b-12-2024` model.

| Package | Version | Purpose |
|---------|---------|---------|
| `langchain-cohere` | 0.3.2 | Cohere model integration [rag_tutorials/rag_agent_cohere/requirements.txt:4]() |
| `langchain-qdrant` | 0.2.0 | Qdrant vector store integration [rag_tutorials/rag_agent_cohere/requirements.txt:5]() |
| `langgraph` | 0.2.53 | ReAct agent orchestration [rag_tutorials/rag_agent_cohere/requirements.txt:14]() |
| `cohere` | 5.11.4 | Cohere Python SDK [rag_tutorials/rag_agent_cohere/requirements.txt:6]() |
| `duckduckgo-search` | >=6.4.2 | Web search functionality [rag_tutorials/rag_agent_cohere/requirements.txt:8]() |

Sources: [rag_tutorials/rag_agent_cohere/requirements.txt:1-14]()

---

# Page: Local RAG with Agno

# Local RAG with Agno

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_tutorials/local_rag_agent/README.md](rag_tutorials/local_rag_agent/README.md)
- [rag_tutorials/local_rag_agent/local_rag_agent.py](rag_tutorials/local_rag_agent/local_rag_agent.py)
- [rag_tutorials/local_rag_agent/requirements.txt](rag_tutorials/local_rag_agent/requirements.txt)

</details>



## Purpose and Scope

This document covers the local RAG implementation that features a fully self-contained Retrieval-Augmented Generation system using Llama 3.2 via Ollama, Qdrant vector database, and the Agno framework. Unlike other RAG implementations in the repository that use external API services (OpenAI, Google Gemini) and Streamlit UIs, this system operates entirely locally with no external dependencies. The system demonstrates the Agno v2.0 `Knowledge` class for document management and serves the agent through the `AgentOS` web interface. [rag_tutorials/local_rag_agent/README.md:1-15]()

For other RAG implementations using different architectures, see [RAG Systems](#3). For Agno framework patterns across multiple systems, see [Agno Framework Usage](#12.1).

## Architecture Overview

The system follows a simple RAG pattern with fully local components, eliminating external API dependencies.

```mermaid
graph TB
    subgraph "User Interface Layer"
        AgentOS_UI["AgentOS Interface<br/>agno.os.AgentOS"]
    end
    
    subgraph "Agent Layer"
        LocalAgent["agent<br/>agno.agent.Agent"]
    end
    
    subgraph "LLM Layer"
        OllamaLLM["Ollama<br/>id: llama3.2<br/>agno.models.ollama.Ollama"]
    end
    
    subgraph "Knowledge Management"
        KnowledgeBase["knowledge_base<br/>agno.knowledge.knowledge.Knowledge"]
        PDFSource["ThaiRecipes.pdf<br/>External URL"]
    end
    
    subgraph "Vector Storage"
        QdrantDB["vector_db<br/>agno.vectordb.qdrant.Qdrant"]
        OllamaEmb["OllamaEmbedder<br/>model: openhermes<br/>agno.knowledge.embedder.ollama.OllamaEmbedder"]
    end
    
    AgentOS_UI --> LocalAgent
    LocalAgent --> OllamaLLM
    LocalAgent --> KnowledgeBase
    KnowledgeBase --> QdrantDB
    QdrantDB --> OllamaEmb
    KnowledgeBase -.-> PDFSource
```

**Sources**: [rag_tutorials/local_rag_agent/local_rag_agent.py:1-42](), [rag_tutorials/local_rag_agent/README.md:1-52]()

## Core Components and Dependencies

The system relies on a minimal dependency stack optimized for local execution. [rag_tutorials/local_rag_agent/requirements.txt:1-4]()

| Component | Package | Version | Purpose |
|-----------|---------|---------|---------|
| Agent Framework | `agno` | >=2.2.10 | Agent orchestration, knowledge management, AgentOS interface |
| Vector Database | `qdrant-client` | Latest | Local vector storage and similarity search |
| LLM Backend | `ollama` | Latest | Local LLM inference (Llama 3.2 and OpenHermes embeddings) |
| PDF Processing | `pypdf` | Latest | Document parsing for knowledge ingestion |

All components run locally without external API calls, ensuring privacy and eliminating latency from network requests. [rag_tutorials/local_rag_agent/README.md:9-14]()

## Vector Database Configuration

The system uses Qdrant as the vector database with the `OllamaEmbedder` for embedding generation. [rag_tutorials/local_rag_agent/local_rag_agent.py:12-17]()

```mermaid
graph LR
    subgraph "Code Entity Space"
        CollName["collection_name<br/>'thai-recipe-index'"]
        
        VectorDBObj["vector_db<br/>Qdrant class instance"]
        
        QdrantParams["Qdrant Config<br/>url: 'http://localhost:6333/'"]
        
        EmbedderObj["OllamaEmbedder<br/>agno.knowledge.embedder.ollama"]
    end
    
    CollName --> VectorDBObj
    EmbedderObj --> VectorDBObj
    QdrantParams --> VectorDBObj
```

The Qdrant instance is configured at [rag_tutorials/local_rag_agent/local_rag_agent.py:10-17]():
- **Collection**: `"thai-recipe-index"` - Stores document embeddings.
- **URL**: `"http://localhost:6333/"` - Local Qdrant server endpoint.
- **Embedder**: `OllamaEmbedder()` - Uses the `openhermes` model via Ollama for generating embeddings. [rag_tutorials/local_rag_agent/README.md:38-42]()

The Qdrant server must be running in a Docker container before launching the agent: [rag_tutorials/local_rag_agent/README.md:31-36]()
```bash
docker pull qdrant/qdrant
docker run -p 6333:6333 qdrant/qdrant
```

**Sources**: [rag_tutorials/local_rag_agent/local_rag_agent.py:10-17](), [rag_tutorials/local_rag_agent/README.md:27-36]()

## Knowledge Base Management

The `Knowledge` class from Agno v2.0 handles document ingestion and management. [rag_tutorials/local_rag_agent/local_rag_agent.py:20-22]()

The knowledge base is initialized with the Qdrant vector database and content is added via the `add_content` method. [rag_tutorials/local_rag_agent/local_rag_agent.py:25-27]()

```python
# Add content to the knowledge base
knowledge_base.add_content(
    url="https://phi-public.s3.amazonaws.com/recipes/ThaiRecipes.pdf"
)
```

**Important Note**: The `add_content()` call should be commented out after the first run to avoid reprocessing the same document on subsequent executions. [rag_tutorials/local_rag_agent/local_rag_agent.py:24-24](), [rag_tutorials/local_rag_agent/README.md:51-53]()

**Sources**: [rag_tutorials/local_rag_agent/local_rag_agent.py:19-27](), [rag_tutorials/local_rag_agent/README.md:47-48]()

## Agent Configuration

The `Agent` class integrates the LLM model and knowledge base for RAG operations. [rag_tutorials/local_rag_agent/local_rag_agent.py:30-34]()

| Configuration Parameter | Value | Description |
|------------------------|-------|-------------|
| `name` | `"Local RAG Agent"` | Agent identifier displayed in AgentOS UI |
| `model` | `Ollama(id="llama3.2")` | Local Llama 3.2 model via Ollama |
| `knowledge` | `knowledge_base` | Knowledge instance with Qdrant-backed vector storage |

When a query is received, the agent:
1. Uses the `knowledge_base` to retrieve relevant document chunks via vector similarity search. [rag_tutorials/local_rag_agent/local_rag_agent.py:33-33]()
2. Passes the retrieved context and query to the `Ollama(id="llama3.2")` model. [rag_tutorials/local_rag_agent/local_rag_agent.py:32-32]()
3. Generates a response grounded in the retrieved documents.

**Prerequisites**: Ollama must be installed locally with the required models: [rag_tutorials/local_rag_agent/README.md:38-42]()
```bash
ollama pull llama3.2      # LLM for generation
ollama pull openhermes    # Embedder model
```

**Sources**: [rag_tutorials/local_rag_agent/local_rag_agent.py:29-34](), [rag_tutorials/local_rag_agent/README.md:34-42]()

## AgentOS Web Interface

This system uses the `AgentOS` web interface for interaction, which serves the agent through a local URL. [rag_tutorials/local_rag_agent/local_rag_agent.py:37-42]()

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'How do I make Pad Thai?'"]
        Response["Recipe steps from PDF"]
    end

    subgraph "Code Entity Space"
        AgentOS_App["agent_os.get_app()"]
        ServeCmd["agent_os.serve(app='local_rag_agent:app')"]
        AgentInstance["agent = Agent(...)"]
    end

    UserQuery --> AgentOS_App
    AgentOS_App --> AgentInstance
    AgentInstance --> Response
    ServeCmd -.-> AgentOS_App
```

The AgentOS interface is configured as follows: [rag_tutorials/local_rag_agent/local_rag_agent.py:36-42]()

```python
# UI for RAG agent
agent_os = AgentOS(agents=[agent])
app = agent_os.get_app()

# Run the AgentOS app
if __name__ == "__main__":
    agent_os.serve(app="local_rag_agent:app", reload=True)
```

**Key Characteristics**:
- **Framework**: Built-in Agno AgentOS server. [rag_tutorials/local_rag_agent/local_rag_agent.py:7-7]()
- **Default Port**: Typically accessible at `http://localhost:7777`. [rag_tutorials/local_rag_agent/README.md:49-49]()
- **Hot Reload**: Enabled via `reload=True` for development. [rag_tutorials/local_rag_agent/local_rag_agent.py:42-42]()

**Sources**: [rag_tutorials/local_rag_agent/local_rag_agent.py:36-42](), [rag_tutorials/local_rag_agent/README.md:45-49]()

## Setup and Execution Workflow

The complete setup process requires initializing local services before running the agent. [rag_tutorials/local_rag_agent/README.md:17-50]()

1. **Clone and Install**: Clone the repo and install `requirements.txt`. [rag_tutorials/local_rag_agent/README.md:19-29]()
2. **Start Vector DB**: Run Qdrant via Docker on port 6333. [rag_tutorials/local_rag_agent/README.md:31-36]()
3. **Prepare Models**: Pull `llama3.2` and `openhermes` via Ollama. [rag_tutorials/local_rag_agent/README.md:38-42]()
4. **Run Application**: Execute `python local_rag_agent.py`. [rag_tutorials/local_rag_agent/README.md:44-46]()
5. **Access UI**: Navigate to the URL provided in the console. [rag_tutorials/local_rag_agent/README.md:49-49]()

**First Run Considerations**:
- The `knowledge_base.add_content()` call processes the Thai Recipes PDF. [rag_tutorials/local_rag_agent/local_rag_agent.py:25-27]()
- Embeddings are persisted in the Qdrant collection `"thai-recipe-index"`. [rag_tutorials/local_rag_agent/local_rag_agent.py:10-10]()
- Subsequent runs should comment out the ingestion line to skip reprocessing. [rag_tutorials/local_rag_agent/README.md:51-53]()

**Sources**: [rag_tutorials/local_rag_agent/README.md:13-50](), [rag_tutorials/local_rag_agent/local_rag_agent.py:24-27]()

---

# Page: Autonomous RAG

# Autonomous RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_tutorials/autonomous_rag/README.md](rag_tutorials/autonomous_rag/README.md)
- [rag_tutorials/autonomous_rag/autorag.py](rag_tutorials/autonomous_rag/autorag.py)
- [rag_tutorials/hybrid_search_rag/README.md](rag_tutorials/hybrid_search_rag/README.md)
- [rag_tutorials/hybrid_search_rag/main.py](rag_tutorials/hybrid_search_rag/main.py)
- [rag_tutorials/hybrid_search_rag/requirements.txt](rag_tutorials/hybrid_search_rag/requirements.txt)
- [rag_tutorials/llama3.1_local_rag/llama3.1_local_rag.py](rag_tutorials/llama3.1_local_rag/llama3.1_local_rag.py)
- [rag_tutorials/llama3.1_local_rag/requirements.txt](rag_tutorials/llama3.1_local_rag/requirements.txt)
- [rag_tutorials/local_hybrid_search_rag/README.md](rag_tutorials/local_hybrid_search_rag/README.md)
- [rag_tutorials/local_hybrid_search_rag/local_main.py](rag_tutorials/local_hybrid_search_rag/local_main.py)
- [rag_tutorials/local_hybrid_search_rag/requirements.txt](rag_tutorials/local_hybrid_search_rag/requirements.txt)

</details>



## Purpose and Scope

This document covers the Autonomous RAG system, a Retrieval-Augmented Generation implementation that autonomously decides when to retrieve information from a vector database versus performing web searches. The system uses OpenAI's GPT-4o model with PgVector for document storage and DuckDuckGo for web search augmentation.

The application is built using the `agno` framework (formerly `phi`), which provides the orchestration layer for the agent, knowledge base, and storage components.

**Sources:** [rag_tutorials/autonomous_rag/README.md:1-50](), [rag_tutorials/autonomous_rag/autorag.py:4-11]()

## System Overview

The Autonomous RAG system implements a knowledge-augmented chatbot that automatically determines the appropriate information source for answering user queries. Unlike traditional RAG systems that always query a vector database, this implementation employs autonomous decision-making to choose between:

1. **Knowledge Base Retrieval**: Querying embedded documents stored in PgVector.
2. **Web Search**: Using DuckDuckGo for real-time information.
3. **Hybrid Approach**: Combining both sources when needed.

The system provides persistent storage for conversations and uploaded documents using a PostgreSQL backend, enabling contextual interactions across sessions.

**Sources:** [rag_tutorials/autonomous_rag/README.md:7-15](), [rag_tutorials/autonomous_rag/autorag.py:35-59]()

## Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        StreamlitUI["Streamlit App<br/>(autorag.py)"]
    end
    
    subgraph "Intelligence Layer [agno.agent.Agent]"
        AgentInstance["auto_rag_agent<br/>(Agent)"]
        GPT4o["OpenAIChat<br/>(gpt-4o-mini)"]
    end
    
    subgraph "Knowledge & Tools"
        PDFReader["PDFReader<br/>(agno.document.reader)"]
        PgVectorDB[("PgVector<br/>(auto_rag_docs collection)")]
        WebSearch["DuckDuckGoTools<br/>(agno.tools)"]
    end
    
    subgraph "Persistence Layer"
        PostgresStorage["PostgresAgentStorage<br/>(auto_rag_storage table)"]
    end
    
    StreamlitUI -->|"setup_assistant()"| AgentInstance
    AgentInstance -->|"uses"| GPT4o
    
    StreamlitUI -->|"add_document()"| PDFReader
    PDFReader -->|"load_documents()"| PgVectorDB
    
    AgentInstance -->|"search_knowledge=True"| PgVectorDB
    AgentInstance -->|"tools"| WebSearch
    AgentInstance -->|"storage"| PostgresStorage
    
    GPT4o -->|"Autonomous Decision"| PgVectorDB
    GPT4o -->|"Autonomous Decision"| WebSearch
```

**Diagram: Autonomous RAG System Architecture**

The architecture is centered around the `Agent` class from the `agno` library, which coordinates the model, storage, and knowledge base.

**Sources:** [rag_tutorials/autonomous_rag/autorag.py:21-59](), [rag_tutorials/autonomous_rag/autorag.py:62-80]()

## Core Components

### PgVector Database Configuration

The system uses PostgreSQL with the PgVector extension as the vector database backend. The database is accessed via a connection string: `postgresql+psycopg://ai:ai@localhost:5532/ai` [rag_tutorials/autonomous_rag/autorag.py:17-17]().

| Parameter | Value | Code Entity |
|-----------|-------|-------------|
| Host | localhost | `DB_URL` |
| Port | 5532 | `DB_URL` |
| Database Name | ai | `DB_URL` |
| Collection | auto_rag_docs | `PgVector(collection=...)` |
| Embedder | text-embedding-ada-002 | `OpenAIEmbedder` |

**Sources:** [rag_tutorials/autonomous_rag/README.md:31-44](), [rag_tutorials/autonomous_rag/autorag.py:17-17](), [rag_tutorials/autonomous_rag/autorag.py:42-46]()

### Document Processing and Retrieval

The `PDFReader` class extracts content from uploaded files [rag_tutorials/autonomous_rag/autorag.py:73-74](). These are then loaded into the `PDFUrlKnowledgeBase` which manages the `PgVector` vector store [rag_tutorials/autonomous_rag/autorag.py:41-48]().

```mermaid
sequenceDiagram
    participant U as User
    participant ST as Streamlit (main)
    participant AG as Agent (auto_rag_agent)
    participant KB as PDFUrlKnowledgeBase
    participant DB as PgVector
    
    U->>ST: Upload PDF
    ST->>AG: add_document(agent, file)
    AG->>KB: load_documents(docs, upsert=True)
    KB->>DB: OpenAIEmbedder.embed()
    DB->>DB: Store Vectors
    Note over U,DB: Retrieval Flow
    U->>ST: Ask Question
    ST->>AG: query_assistant(agent, question)
    AG->>KB: Search (num_documents=3)
    KB->>DB: Vector Similarity Search
    DB-->>AG: Context Chunks
    AG-->>U: Final Response
```

**Diagram: Document Ingestion and Retrieval Flow**

**Sources:** [rag_tutorials/autonomous_rag/autorag.py:41-48](), [rag_tutorials/autonomous_rag/autorag.py:62-80](), [rag_tutorials/autonomous_rag/autorag.py:82-91]()

### Autonomous Decision Logic

The agent is configured with specific instructions to guide its autonomous behavior:
1. "Search your knowledge base first." [rag_tutorials/autonomous_rag/autorag.py:51-51]()
2. "If not found, search the internet." [rag_tutorials/autonomous_rag/autorag.py:52-52]()
3. "Provide clear and concise answers." [rag_tutorials/autonomous_rag/autorag.py:53-53]()

The `Agent` uses the `DuckDuckGoTools()` for web search [rag_tutorials/autonomous_rag/autorag.py:49-49]() and has `search_knowledge=True` enabled to automatically query the `PgVector` database [rag_tutorials/autonomous_rag/autorag.py:56-56]().

**Sources:** [rag_tutorials/autonomous_rag/autorag.py:37-59]()

## Implementation Details

### Key Functions

| Function | File:Lines | Description |
|----------|------------|-------------|
| `setup_assistant` | [rag_tutorials/autonomous_rag/autorag.py:21-59]() | Initializes the `Agent` with `PostgresAgentStorage`, `PDFUrlKnowledgeBase`, and `DuckDuckGoTools`. Uses `@st.cache_resource` for performance. |
| `add_document` | [rag_tutorials/autonomous_rag/autorag.py:62-80]() | Uses `PDFReader` to parse a `BytesIO` stream and upserts the content into the agent's knowledge base. |
| `query_assistant` | [rag_tutorials/autonomous_rag/autorag.py:82-91]() | Executes `agent.run(question)` and joins the response stream into a single string. |
| `main` | [rag_tutorials/autonomous_rag/autorag.py:94-141]() | Handles Streamlit UI, API key input, file uploads, and the chat loop. |

**Sources:** [rag_tutorials/autonomous_rag/autorag.py:21-141]()

### Persistence and Storage

The system uses `PostgresAgentStorage` with the table name `auto_rag_storage` [rag_tutorials/autonomous_rag/autorag.py:40-40](). This persists:
- **Assistant Data**: Metadata about the agent instance.
- **Conversation History**: Full logs of user queries and agent responses.

**Sources:** [rag_tutorials/autonomous_rag/autorag.py:40-40](), [rag_tutorials/autonomous_rag/README.md:15-15]()

## Setup and Configuration

### Database Setup

The system requires a PgVector-enabled PostgreSQL instance. A pre-configured Docker command is provided:

```bash
docker run -d \
  -e POSTGRES_DB=ai \
  -e POSTGRES_USER=ai \
  -e POSTGRES_PASSWORD=ai \
  -e PGDATA=/var/lib/postgresql/data/pgdata \
  -v pgvolume:/var/lib/postgresql/data \
  -p 5532:5432 \
  --name pgvector \
  phidata/pgvector:16
```

**Sources:** [rag_tutorials/autonomous_rag/README.md:31-44]()

### Application Launch

1. **Install Dependencies**: `pip install -r requirements.txt` [rag_tutorials/autonomous_rag/README.md:28-29]()
2. **Set Environment**: Ensure OpenAI API key is available (provided via Streamlit sidebar) [rag_tutorials/autonomous_rag/autorag.py:115-121]()
3. **Run**: `streamlit run autorag.py` [rag_tutorials/autonomous_rag/README.md:48-49]()

**Sources:** [rag_tutorials/autonomous_rag/README.md:19-49]()

---

# Page: RAG with Reasoning

# RAG with Reasoning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_tutorials/agentic_rag_gpt5/README.md](rag_tutorials/agentic_rag_gpt5/README.md)
- [rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py](rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py)
- [rag_tutorials/agentic_rag_gpt5/requirements.txt](rag_tutorials/agentic_rag_gpt5/requirements.txt)
- [rag_tutorials/agentic_rag_with_reasoning/README.md](rag_tutorials/agentic_rag_with_reasoning/README.md)
- [rag_tutorials/agentic_rag_with_reasoning/rag_reasoning_agent.py](rag_tutorials/agentic_rag_with_reasoning/rag_reasoning_agent.py)
- [rag_tutorials/agentic_rag_with_reasoning/requirements.txt](rag_tutorials/agentic_rag_with_reasoning/requirements.txt)

</details>



## Overview

RAG with Reasoning refers to retrieval-augmented generation systems that incorporate explicit thinking steps, multi-agent coordination, and specialized reasoning models to improve the accuracy and transparency of the response generation process. Unlike standard RAG, which directly maps retrieved context to an answer, these systems utilize intermediate "thought" phases to analyze information, verify sources, and reformulate queries.

This page documents two primary implementations within the repository:
1. **Agentic RAG with Reasoning**: A system using the Agno framework with Gemini 2.5 Flash and OpenAI embeddings that displays a real-time thinking process.
2. **Agentic RAG with GPT-5**: A high-performance implementation utilizing OpenAI's latest models and LanceDB for efficient semantic retrieval.

**Sources:** [rag_tutorials/agentic_rag_with_reasoning/README.md:1-27](), [rag_tutorials/agentic_rag_gpt5/README.md:1-17]()

---

## Agentic RAG with Reasoning

This implementation focuses on transparency by providing a side-by-side view of the agent's internal reasoning process and the final answer. It uses `ReasoningTools` to force the model to think step-by-step before answering.

### Core Architecture

```mermaid
graph TD
    User["User Query"]
    UI["Streamlit Interface<br/>rag_reasoning_agent.py"]
    AgentObj["Agent (agno.agent)"]
    ReasoningTools["ReasoningTools<br/>(agno.tools.reasoning)"]
    GeminiModel["Gemini 2.5 Flash<br/>(agno.models.google)"]
    KB["Knowledge Base<br/>(agno.knowledge)"]
    LanceDB["LanceDB<br/>(tmp/lancedb)"]
    OpenAIEmbed["OpenAIEmbedder<br/>(text-embedding-3-small)"]

    User --> UI
    UI --> AgentObj
    AgentObj --> ReasoningTools
    ReasoningTools --> GeminiModel
    AgentObj --> KB
    KB --> LanceDB
    LanceDB --> OpenAIEmbed
    GeminiModel -->|"Streaming Reasoning"| UI
    GeminiModel -->|"Final Answer + Citations"| UI
```

**Diagram: Reasoning Pipeline and Data Flow**

### Implementation Details

The system is built on the Agno framework and utilizes a combination of Google and OpenAI models:
- **Language Model**: `gemini-2.5-flash` is used for processing queries and generating reasoning traces [rag_tutorials/agentic_rag_with_reasoning/rag_reasoning_agent.py:80-83]().
- **Embeddings**: `OpenAIEmbedder` handles the vectorization of web content [rag_tutorials/agentic_rag_with_reasoning/rag_reasoning_agent.py:68-70]().
- **Reasoning**: The `ReasoningTools(add_instructions=True)` component is injected into the agent to enable step-by-step analysis [rag_tutorials/agentic_rag_with_reasoning/rag_reasoning_agent.py:86]().

The agent is configured with specific instructions to prioritize knowledge search and source attribution:
```python
instructions=[
    "Include sources in your response.",
    "Always search your knowledge before answering the question.",
]
```
[rag_tutorials/agentic_rag_with_reasoning/rag_reasoning_agent.py:87-90]()

### Knowledge Management

The `Knowledge` class manages the lifecycle of document ingestion. Web URLs are added dynamically and stored in a local LanceDB instance [rag_tutorials/agentic_rag_with_reasoning/rag_reasoning_agent.py:63-73]().

| Function/Variable | Location | Role |
|:---|:---|:---|
| `load_knowledge()` | [rag_reasoning_agent.py:61]() | Initializes `Knowledge` base with `LanceDb` and `OpenAIEmbedder`. |
| `load_agent()` | [rag_reasoning_agent.py:77]() | Creates the `Agent` with `ReasoningTools` and `Gemini` model. |
| `knowledge.add_content()` | [rag_reasoning_agent.py:100]() | Ingests content from URLs into the vector database. |
| `agent.run(stream=True)` | [rag_reasoning_agent.py:184]() | Executes the agent loop with event streaming enabled. |

**Sources:** [rag_tutorials/agentic_rag_with_reasoning/rag_reasoning_agent.py:53-103](), [rag_tutorials/agentic_rag_with_reasoning/README.md:87-109]()

---

## Agentic RAG with GPT-5

This application demonstrates an advanced RAG pattern using the latest OpenAI model (`gpt-5`) for high-quality response generation and semantic understanding.

### System Architecture

```mermaid
graph LR
    subgraph "Frontend"
        ST["Streamlit UI<br/>agentic_rag_gpt5.py"]
    end
    
    subgraph "Agent Logic"
        AG["Agent Class"]
        LLM["OpenAIChat<br/>(id='gpt-5')"]
    end

    subgraph "Storage & Retrieval"
        KB_GPT["UrlKnowledge"]
        LDB["LanceDb<br/>(table='agentic_rag_docs')"]
        EMB["OpenAIEmbedder"]
    end

    ST --> AG
    AG --> LLM
    AG --> KB_GPT
    KB_GPT --> LDB
    LDB --> EMB
```

**Diagram: GPT-5 Agentic RAG Components**

### Key Components

The architecture relies on high-efficiency retrieval and structured response generation:
1. **Model**: `OpenAIChat(id="gpt-5")` provides the core intelligence [rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:87-90]().
2. **Vector Store**: `LanceDb` is used with local storage at `tmp/lancedb` for fast similarity searches [rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:72-73]().
3. **Knowledge Source**: Defaults to Agno's documentation but supports dynamic URL addition via the sidebar [rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:62-109]().

### Data Processing Flow

1. **Ingestion**: URLs are processed by `UrlKnowledge`, converted into chunks, and embedded via `OpenAIEmbedder` [rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:68-80]().
2. **Search**: When a query is received, the agent performs a `SearchType.vector` search against the LanceDB table `agentic_rag_docs` [rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:73-74]().
3. **Generation**: The agent is instructed to "Always search your knowledge before answering" and provide answers in markdown format [rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:94-99]().

**Sources:** [rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:1-111](), [rag_tutorials/agentic_rag_gpt5/README.md:64-80]()

---

## Comparison of Reasoning Implementations

| Feature | Agentic RAG with Reasoning | Agentic RAG with GPT-5 |
|:---|:---|:---|
| **Primary LLM** | Gemini 2.5 Flash | GPT-5 |
| **Reasoning Display** | Explicit (ReasoningTools) | Implicit (Model-based) |
| **Vector DB** | LanceDB (`agno_docs`) | LanceDB (`agentic_rag_docs`) |
| **Embeddings** | OpenAI | OpenAI |
| **Key Capability** | Real-time thinking traces | High-fidelity synthesis |
| **UI Framework** | Streamlit | Streamlit |

**Sources:** [rag_tutorials/agentic_rag_with_reasoning/rag_reasoning_agent.py:61-92](), [rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:67-100]()

---

# Page: Multimodal and Knowledge Graph RAG

# Multimodal and Knowledge Graph RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_tutorials/agentic_rag_math_agent/rag/query_router.py](rag_tutorials/agentic_rag_math_agent/rag/query_router.py)
- [rag_tutorials/ai_blog_search/README.md](rag_tutorials/ai_blog_search/README.md)
- [rag_tutorials/ai_blog_search/app.py](rag_tutorials/ai_blog_search/app.py)
- [rag_tutorials/ai_blog_search/requirements.txt](rag_tutorials/ai_blog_search/requirements.txt)
- [rag_tutorials/corrective_rag/README.md](rag_tutorials/corrective_rag/README.md)
- [rag_tutorials/corrective_rag/corrective_rag.py](rag_tutorials/corrective_rag/corrective_rag.py)
- [rag_tutorials/corrective_rag/requirements.txt](rag_tutorials/corrective_rag/requirements.txt)
- [rag_tutorials/deepseek_local_rag_agent/README.md](rag_tutorials/deepseek_local_rag_agent/README.md)
- [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py](rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py)
- [rag_tutorials/deepseek_local_rag_agent/requirements.txt](rag_tutorials/deepseek_local_rag_agent/requirements.txt)
- [rag_tutorials/knowledge_graph_rag_citations/Dockerfile](rag_tutorials/knowledge_graph_rag_citations/Dockerfile)
- [rag_tutorials/knowledge_graph_rag_citations/README.md](rag_tutorials/knowledge_graph_rag_citations/README.md)
- [rag_tutorials/knowledge_graph_rag_citations/docker-compose.yml](rag_tutorials/knowledge_graph_rag_citations/docker-compose.yml)
- [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py](rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py)
- [rag_tutorials/knowledge_graph_rag_citations/requirements.txt](rag_tutorials/knowledge_graph_rag_citations/requirements.txt)
- [rag_tutorials/multimodal_agentic_rag/README.md](rag_tutorials/multimodal_agentic_rag/README.md)
- [rag_tutorials/multimodal_agentic_rag/assets/multimodal-agentic-rag-architecture.png](rag_tutorials/multimodal_agentic_rag/assets/multimodal-agentic-rag-architecture.png)
- [rag_tutorials/multimodal_agentic_rag/backend/agentic_rag_agent/__init__.py](rag_tutorials/multimodal_agentic_rag/backend/agentic_rag_agent/__init__.py)
- [rag_tutorials/multimodal_agentic_rag/backend/agentic_rag_agent/agent.py](rag_tutorials/multimodal_agentic_rag/backend/agentic_rag_agent/agent.py)
- [rag_tutorials/multimodal_agentic_rag/backend/app_state.py](rag_tutorials/multimodal_agentic_rag/backend/app_state.py)
- [rag_tutorials/multimodal_agentic_rag/backend/rag_store.py](rag_tutorials/multimodal_agentic_rag/backend/rag_store.py)
- [rag_tutorials/multimodal_agentic_rag/backend/requirements.txt](rag_tutorials/multimodal_agentic_rag/backend/requirements.txt)
- [rag_tutorials/multimodal_agentic_rag/backend/server.py](rag_tutorials/multimodal_agentic_rag/backend/server.py)
- [rag_tutorials/multimodal_agentic_rag/frontend/index.html](rag_tutorials/multimodal_agentic_rag/frontend/index.html)
- [rag_tutorials/vision_rag/README.md](rag_tutorials/vision_rag/README.md)
- [rag_tutorials/vision_rag/requirements.txt](rag_tutorials/vision_rag/requirements.txt)
- [rag_tutorials/vision_rag/vision_rag.py](rag_tutorials/vision_rag/vision_rag.py)

</details>



This section documents advanced Retrieval-Augmented Generation (RAG) patterns that extend beyond simple text retrieval. It covers **Vision RAG** for visual question answering using multimodal embeddings, **Multimodal Agentic RAG** for full-stack applications, and **Knowledge Graph RAG** for complex multi-hop reasoning with verifiable citations.

## 1. Vision RAG with Cohere Embed-4

Vision RAG enables querying visual content like charts, infographics, and PDF pages without explicit OCR. The implementation uses Cohere's `embed-v4.0` for multimodal embeddings and Google's Gemini for visual reasoning [rag_tutorials/vision_rag/vision_rag.py:60-76]().

### Implementation Workflow
1.  **Image Processing**: Images and PDF pages are converted to base64 strings [rag_tutorials/vision_rag/vision_rag.py:95-124]().
2.  **Multimodal Embedding**: Cohere `embed-v4.0` generates dense vectors for images (`input_type="search_document"`) and text queries (`input_type="search_query"`) [rag_tutorials/vision_rag/vision_rag.py:128-145]().
3.  **Similarity Search**: Cosine similarity identifies the most relevant visual context [rag_tutorials/vision_rag/README.md:56-63]().
4.  **Visual Reasoning**: The retrieved image and the user query are passed to `gemini-2.5-flash` for final answer generation [rag_tutorials/vision_rag/vision_rag.py:270-290]().

**Vision RAG Data Flow**
```mermaid
graph TD
    UserQuery["User Query (Text)"] --> QueryEmb["Cohere Embed-4 (search_query)"]
    PDF["PDF Document"] --> PDFProc["PyMuPDF (fitz)"]
    PDFProc --> PageImg["Page Images (Base64)"]
    PageImg --> DocEmb["Cohere Embed-4 (search_document)"]
    DocEmb --> VectorStore["Similarity Search"]
    QueryEmb --> VectorStore
    VectorStore --> TopImage["Top-1 Relevant Image"]
    TopImage --> Gemini["Gemini 2.5 Flash"]
    UserQuery --> Gemini
    Gemini --> FinalAnswer["Context-Aware Answer"]
```
**Sources:** [rag_tutorials/vision_rag/vision_rag.py:128-145](), [rag_tutorials/vision_rag/README.md:52-68]()

---

## 2. Knowledge Graph RAG with Neo4j

Knowledge Graph RAG (KG-RAG) addresses the limitations of vector-based RAG by enabling multi-hop reasoning and providing verifiable citations through structured relationships [rag_tutorials/knowledge_graph_rag_citations/README.md:5-16]().

### Core Components
*   **KnowledgeGraphManager**: Manages the Neo4j driver and Cypher queries for entity/relationship storage and retrieval [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:75-167]().
*   **Entity Extraction**: Uses an LLM (e.g., `llama3.2`) to extract structured `Entity` and `Relationship` objects from raw text [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:173-203]().
*   **Provenance Tracking**: Every entity and relationship is stored with `source_doc` and `source_chunk` metadata to enable verifiable citations [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:32-60]().

### Multi-Hop Reasoning
The system performs multi-hop traversal using the `find_related_entities` function, which searches within $N$ hops of a starting entity to build a comprehensive context for the LLM [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:127-143]().

**KG-RAG System Architecture**
```mermaid
graph LR
    subgraph "Extraction Phase"
        Doc["Raw Document"] --> LLM_Ext["extract_entities_with_llm"]
        LLM_Ext --> Entities["Entity Objects"]
        LLM_Ext --> Rels["Relationship Objects"]
    end

    subgraph "Storage"
        Entities --> Neo4j["Neo4j Graph DB"]
        Rels --> Neo4j
    end

    subgraph "Retrieval & Citation"
        Query["User Query"] --> SemSearch["semantic_search"]
        SemSearch --> StartNodes["Start Entities"]
        StartNodes --> MultiHop["find_related_entities (N-Hops)"]
        MultiHop --> Context["Context + Provenance"]
        Context --> Gen["generate_answer_with_citations"]
        Gen --> Final["Answer with [1][2] Citations"]
    end
```
**Sources:** [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:75-143](), [rag_tutorials/knowledge_graph_rag_citations/README.md:59-99]()

---

## 3. Corrective RAG (CRAG) Implementation

Corrective RAG adds a self-correction layer to the RAG pipeline using LangGraph. It evaluates the relevance of retrieved documents and triggers a web search fallback if the local knowledge is insufficient [rag_tutorials/corrective_rag/README.md:1-11]().

### Key Logic Gates
1.  **Grade Documents**: A binary classifier (Claude 4.5 Sonnet) assesses if the retrieved chunks are relevant to the query [rag_tutorials/corrective_rag/corrective_rag.py:300-350]().
2.  **Query Transformation**: If documents are irrelevant, the system rewrites the query for better retrieval [rag_tutorials/corrective_rag/corrective_rag.py:353-380]().
3.  **Web Search Fallback**: The `web_search` node utilizes the `TavilySearchResults` tool to fetch external data when local retrieval fails [rag_tutorials/corrective_rag/corrective_rag.py:85-153]().

**Corrective RAG Workflow (LangGraph)**
```mermaid
graph TD
    START --> Retrieve["retrieve_node"]
    Retrieve --> Grade["grade_documents_node"]
    Grade -- "Relevant" --> Generate["generate_node"]
    Grade -- "Not Relevant" --> Transform["transform_query_node"]
    Transform --> Web["web_search_node"]
    Web --> Generate
    Generate --> END
```
**Sources:** [rag_tutorials/corrective_rag/corrective_rag.py:13-25](), [rag_tutorials/corrective_rag/README.md:50-59]()

---

## 4. Technical Summary Table

| Feature | Vision RAG | Knowledge Graph RAG | Corrective RAG |
| :--- | :--- | :--- | :--- |
| **Primary Model** | Gemini 2.5 Flash | Llama 3.2 (via Ollama) | Claude 4.5 Sonnet |
| **Embedding** | Cohere Embed-4 | N/A (Text Match/LLM Ext) | OpenAI Embeddings |
| **Storage** | In-memory/Local | Neo4j (Graph) | Qdrant (Vector) |
| **Key Capability** | Visual search without OCR | Multi-hop reasoning | Web search fallback |
| **Orchestration** | Streamlit | Custom `KnowledgeGraphManager` | LangGraph `StateGraph` |

**Sources:** [rag_tutorials/vision_rag/vision_rag.py:43-56](), [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:75-82](), [rag_tutorials/corrective_rag/corrective_rag.py:70-79]()

---

# Page: Specialized RAG Implementations

# Specialized RAG Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_tutorials/agentic_rag_embedding_gemma/README.md](rag_tutorials/agentic_rag_embedding_gemma/README.md)
- [rag_tutorials/agentic_rag_embedding_gemma/agentic_rag_embeddinggemma.py](rag_tutorials/agentic_rag_embedding_gemma/agentic_rag_embeddinggemma.py)
- [rag_tutorials/agentic_rag_embedding_gemma/agno.png](rag_tutorials/agentic_rag_embedding_gemma/agno.png)
- [rag_tutorials/agentic_rag_embedding_gemma/google.png](rag_tutorials/agentic_rag_embedding_gemma/google.png)
- [rag_tutorials/agentic_rag_embedding_gemma/ollama.png](rag_tutorials/agentic_rag_embedding_gemma/ollama.png)
- [rag_tutorials/agentic_rag_embedding_gemma/requirements.txt](rag_tutorials/agentic_rag_embedding_gemma/requirements.txt)
- [rag_tutorials/agentic_typed_rag_pydanticai/.env.example](rag_tutorials/agentic_typed_rag_pydanticai/.env.example)
- [rag_tutorials/agentic_typed_rag_pydanticai/README.md](rag_tutorials/agentic_typed_rag_pydanticai/README.md)
- [rag_tutorials/agentic_typed_rag_pydanticai/agent.py](rag_tutorials/agentic_typed_rag_pydanticai/agent.py)
- [rag_tutorials/agentic_typed_rag_pydanticai/app.py](rag_tutorials/agentic_typed_rag_pydanticai/app.py)
- [rag_tutorials/agentic_typed_rag_pydanticai/assets/screenshot-placeholder.svg](rag_tutorials/agentic_typed_rag_pydanticai/assets/screenshot-placeholder.svg)
- [rag_tutorials/agentic_typed_rag_pydanticai/rag.py](rag_tutorials/agentic_typed_rag_pydanticai/rag.py)
- [rag_tutorials/agentic_typed_rag_pydanticai/requirements.txt](rag_tutorials/agentic_typed_rag_pydanticai/requirements.txt)
- [rag_tutorials/agentic_typed_rag_pydanticai/test_typed_rag.py](rag_tutorials/agentic_typed_rag_pydanticai/test_typed_rag.py)
- [rag_tutorials/contextualai_rag_agent/README.md](rag_tutorials/contextualai_rag_agent/README.md)
- [rag_tutorials/contextualai_rag_agent/contextualai_rag_agent.py](rag_tutorials/contextualai_rag_agent/contextualai_rag_agent.py)
- [rag_tutorials/contextualai_rag_agent/requirements.txt](rag_tutorials/contextualai_rag_agent/requirements.txt)
- [rag_tutorials/rag_chain/README.md](rag_tutorials/rag_chain/README.md)
- [rag_tutorials/rag_chain/app.py](rag_tutorials/rag_chain/app.py)
- [rag_tutorials/rag_chain/requirements.txt](rag_tutorials/rag_chain/requirements.txt)
- [rag_tutorials/rag_failure_diagnostics_clinic/README.md](rag_tutorials/rag_failure_diagnostics_clinic/README.md)

</details>



This section documents advanced and specialized Retrieval-Augmented Generation (RAG) patterns that go beyond basic vector search. These implementations focus on typed safety, local embedding optimization, failure diagnostics, and streamlined LangChain sequences.

## 1. Typed Agentic RAG (PydanticAI)

The Typed Agentic RAG implementation uses `PydanticAI` to enforce strict data schemas for both retrieval tools and model outputs. Unlike standard RAG, every response is a validated `Answer` object containing exact source quotes and confidence scores [rag_tutorials/agentic_typed_rag_pydanticai/agent.py:42-49]().

### Data Flow and Validation
The system employs a "deterministic refusal gate." Before the LLM is even called, a preflight search is performed. If the best cosine similarity score from the `InMemoryVectorStore` is below a defined `min_relevance` threshold, the system returns a refusal immediately [rag_tutorials/agentic_typed_rag_pydanticai/agent.py:201-218]().

### Key Components
- **`RagDependencies`**: A dataclass used for dependency injection, carrying the vector store and search parameters into the agent's context [rag_tutorials/agentic_typed_rag_pydanticai/agent.py:94-100]().
- **`retrieve` Tool**: A typed tool that returns `RetrievalEvidence`, which includes chunks and their associated scores [rag_tutorials/agentic_typed_rag_pydanticai/agent.py:146-149]().
- **`Answer` Model**: Enforces that any "answered" response must contain at least one citation [rag_tutorials/agentic_typed_rag_pydanticai/agent.py:58-64]().
- **`InMemoryVectorStore`**: A NumPy-based cosine index designed for session-scoped corpora with support for `OpenAIEmbeddingBackend` or a local `HashingEmbeddingBackend` [rag_tutorials/agentic_typed_rag_pydanticai/rag.py:246-252]().

### PydanticAI RAG Architecture
This diagram shows the relationship between the `Agent`, its `RunContext`, and the typed models.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query"]
        FinalAnswer["Validated Answer (Text + Citations)"]
    end

    subgraph "Code Entity Space"
        AgentObj["Agent[RagDependencies, Answer]"]
        Store["InMemoryVectorStore"]
        Tool["retrieve_evidence()"]
        ModelAnswer["Answer (Pydantic Model)"]
        Validation["validate_grounded_answer()"]
    end

    UserQuery --> AgentObj
    AgentObj -- "injects" --> Store
    AgentObj -- "calls" --> Tool
    Tool -- "queries" --> Store
    Tool -- "returns" --> Evidence["RetrievalEvidence"]
    Evidence --> AgentObj
    AgentObj -- "generates" --> ModelAnswer
    ModelAnswer --> Validation
    Validation -- "checks quotes against" --> Store
    Validation --> FinalAnswer
```
Sources: [rag_tutorials/agentic_typed_rag_pydanticai/agent.py:118-123](), [rag_tutorials/agentic_typed_rag_pydanticai/agent.py:146-149](), [rag_tutorials/agentic_typed_rag_pydanticai/agent.py:201-218](), [rag_tutorials/agentic_typed_rag_pydanticai/rag.py:246-252]()

---

## 2. Agentic RAG with EmbeddingGemma

This implementation demonstrates a 100% local agentic RAG system using Google’s `EmbeddingGemma` model via Ollama for vectorization and `LanceDB` for storage [rag_tutorials/agentic_rag_embedding_gemma/agentic_rag_embeddinggemma.py:90-100]().

### Implementation Details
- **Embedder**: `OllamaEmbedder` using `embeddinggemma:latest` with 768 dimensions [rag_tutorials/agentic_rag_embedding_gemma/agentic_rag_embeddinggemma.py:22-22]().
- **Orchestration**: Built on the `Agno` framework, where an `Agent` is configured with a `Knowledge` base that manages PDF content addition [rag_tutorials/agentic_rag_embedding_gemma/agentic_rag_embeddinggemma.py:41-52]().
- **Storage**: Uses `LanceDb` with `SearchType.vector` for efficient local retrieval [rag_tutorials/agentic_rag_embedding_gemma/agentic_rag_embeddinggemma.py:18-23]().

Sources: [rag_tutorials/agentic_rag_embedding_gemma/agentic_rag_embeddinggemma.py:15-25](), [rag_tutorials/agentic_rag_embedding_gemma/agentic_rag_embeddinggemma.py:41-52]()

---

## 3. RAG Chain Basics (PharmaQuery)

The `rag_chain` implementation (PharmaQuery) provides a foundational template for building RAG pipelines using LangChain Expression Language (LCEL) [rag_tutorials/rag_chain/app.py:124-126]().

### The Chain Lifecycle
1. **Ingestion**: Documents are loaded via `PyPDFLoader` [rag_tutorials/rag_chain/app.py:60]().
2. **Splitting**: Uses `SentenceTransformersTokenTextSplitter` for semantic-aware chunking [rag_tutorials/rag_chain/app.py:68-72]().
3. **Retrieval**: A `Chroma` vector store acts as the retriever using similarity search [rag_tutorials/rag_chain/app.py:95]().
4. **Augmentation**: The `rag_chain` connects the retriever, a prompt template, and `ChatGoogleGenerativeAI` [rag_tutorials/rag_chain/app.py:115-125]().

### PharmaQuery Data Flow
```mermaid
graph LR
    subgraph "Ingestion Pipeline"
        PDF["PDF File"] --> Loader["PyPDFLoader"]
        Loader --> Splitter["SentenceTransformersTokenTextSplitter"]
        Splitter --> ChromaDB["Chroma (pharma_database)"]
    end

    subgraph "Inference Chain (LCEL)"
        Query["User Query"] --> Retriever["db.as_retriever"]
        Retriever --> Format["format_docs()"]
        Format --> Prompt["ChatPromptTemplate"]
        Query --> Pass["RunnablePassthrough"]
        Pass --> Prompt
        Prompt --> LLM["ChatGoogleGenerativeAI"]
        LLM --> Parser["StrOutputParser"]
    end
```
Sources: [rag_tutorials/rag_chain/app.py:60-76](), [rag_tutorials/rag_chain/app.py:124-126](), [rag_tutorials/rag_chain/app.py:95-122]()

---

## 4. RAG Failure Diagnostics Clinic

The Failure Diagnostics Clinic is a framework-agnostic tool designed to triage RAG incidents by classifying them into reusable failure patterns [rag_tutorials/rag_failure_diagnostics_clinic/README.md:1-10]().

### Diagnostic Patterns
The clinic identifies 12 primary patterns (P01–P12), including:
- **P01**: Retrieval hallucination (answer contradicts documents) [rag_tutorials/rag_failure_diagnostics_clinic/README.md:51]().
- **P02**: Chunk boundary bug (facts split across segments) [rag_tutorials/rag_failure_diagnostics_clinic/README.md:52]().
- **P03**: Embedding mismatch (semantic vs vector distance drift) [rag_tutorials/rag_failure_diagnostics_clinic/README.md:53]().
- **P05**: Query rewriting misalignment [rag_tutorials/rag_failure_diagnostics_clinic/README.md:55]().

### Operational Workflow
The clinic script builds a system prompt containing these patterns, takes a bug description, and outputs a JSON report (`rag_failure_report.json`) containing the primary pattern ID, reasoning, and a proposed structural fix [rag_tutorials/rag_failure_diagnostics_clinic/README.md:74-86]().

Sources: [rag_tutorials/rag_failure_diagnostics_clinic/README.md:42-62](), [rag_tutorials/rag_failure_diagnostics_clinic/README.md:74-86]()

---

## 5. Contextual AI RAG

The `contextualai_rag_agent` focuses on integrating specialized AI platforms for RAG tasks. It utilizes specific requirements to handle contextual information retrieval and response generation, ensuring that the agent maintains the necessary context from the source documents throughout the conversation.

Sources: [rag_tutorials/contextualai_rag_agent/README.md:1-5](), [rag_tutorials/contextualai_rag_agent/requirements.txt:1-5]()

---

# Page: MCP AI Agents

# MCP AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md](mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py](mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt](mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt)
- [mcp_ai_agents/browser_mcp_agent/README.md](mcp_ai_agents/browser_mcp_agent/README.md)
- [mcp_ai_agents/browser_mcp_agent/main.py](mcp_ai_agents/browser_mcp_agent/main.py)
- [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml](mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml)
- [mcp_ai_agents/browser_mcp_agent/mcp_agent.secrets.yaml.example](mcp_ai_agents/browser_mcp_agent/mcp_agent.secrets.yaml.example)
- [mcp_ai_agents/github_mcp_agent/README.md](mcp_ai_agents/github_mcp_agent/README.md)
- [mcp_ai_agents/github_mcp_agent/github_agent.py](mcp_ai_agents/github_mcp_agent/github_agent.py)
- [mcp_ai_agents/github_mcp_agent/requirements.txt](mcp_ai_agents/github_mcp_agent/requirements.txt)

</details>



This document covers AI agents that use the **Model Context Protocol (MCP)** for standardized tool integration. MCP provides a uniform interface for AI agents to access external services, APIs, and data sources through protocol-compliant servers.

For general MCP integration patterns, see [MCP Protocol Integration](#12.3).

## Overview

MCP AI Agents demonstrate a standardization approach where external services are accessed through MCP servers rather than direct API calls. The repository contains primary implementations for travel planning, GitHub repository analysis, and browser automation.

These implementations leverage frameworks like `agno` and `mcp-agent` to establish connections to MCP servers.

```mermaid
graph TB
    subgraph "MCP Agent Architecture"
        User["User Query"]
        Agent["Agent<br/>(Agno / mcp-agent)"]
        MCP_Core["MCP Protocol Interface"]
        
        subgraph "MCP Servers"
            Server1["Airbnb MCP<br/>(NPM)"]
            Server2["Google Maps MCP<br/>(NPM)"]
            Server3["GitHub MCP<br/>(Docker)"]
            Server4["Playwright MCP<br/>(NPM)"]
        end
        
        subgraph "External Services"
            API1["Airbnb API"]
            API2["Google Maps API"]
            API3["GitHub API"]
            API4["Web Browser"]
        end
        
        User --> Agent
        Agent --> MCP_Core
        MCP_Core --> Server1
        MCP_Core --> Server2
        MCP_Core --> Server3
        MCP_Core --> Server4
        Server1 --> API1
        Server2 --> API2
        Server3 --> API3
        Server4 --> API4
    end
```

**MCP Agent Architecture Pattern**

Sources: [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-81](), [mcp_ai_agents/github_mcp_agent/github_agent.py:74-87](), [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:11-15]()

## Travel Planner and GitHub Agents {#4.1}

These agents use the `agno` framework to connect to specialized MCP servers for domain-specific tasks.

### Travel Planner Agent
The Travel Planner demonstrates multi-MCP integration using `MultiMCPTools` at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-81](). It connects to:
- **Airbnb MCP**: For real-time accommodation data and pricing.
- **Google Maps MCP**: For distance calculations and travel times.

The agent is defined as an `Agent` class at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:87-125](), utilizing `gpt-4o` to synthesize information from these protocol-compliant tools into a detailed itinerary. It also includes a utility `generate_ics_content` at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:15-62]() to export plans to calendar format.

### GitHub Agent
The GitHub agent uses a Docker-based MCP server. It configures `StdioServerParameters` at [mcp_ai_agents/github_mcp_agent/github_agent.py:74-87]() to run the official `ghcr.io/github/github-mcp-server` image. This allows the agent to perform natural language queries against repository issues, PRs, and health metrics using standard MCP tool calls.

For details, see [Travel Planner and GitHub Agents](#4.1).

Sources: [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:1-125](), [mcp_ai_agents/github_mcp_agent/github_agent.py:74-104]()

## Notion and Multi-MCP Agents {#4.2}

These implementations focus on productivity and complex service orchestration. They demonstrate how MCP can bridge disparate platforms like Notion with other data sources simultaneously.

*Note: Specific child page content for Notion is covered in the detailed implementation section.*

For details, see [Notion and Multi-MCP Agents](#4.2).

## Browser Automation Agent {#4.3}

The Browser MCP Agent uses the `mcp-agent` framework and `Playwright` to provide natural language control over a web browser.

### Component Interaction

```mermaid
graph LR
    User["Streamlit UI<br/>main.py"]
    App["MCPApp<br/>main.py:43"]
    Agent["Agent 'browser'<br/>main.py:61"]
    LLM["OpenAIAugmentedLLM<br/>main.py:76"]
    Playwright["Playwright MCP Server<br/>@playwright/mcp"]

    User --> App
    App --> Agent
    Agent --> LLM
    Agent --> Playwright
    Playwright --> Browser["Headless Browser"]
```

**Browser Agent Logic Flow**

The agent is initialized in `setup_agent` at [mcp_ai_agents/browser_mcp_agent/main.py:53-87]() and configured via `mcp_agent.config.yaml` at [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:11-15](). It can perform actions such as clicking, scrolling, and extracting information from pages.

A notable feature is the support for local models via **Ollama**. By overriding the `openai` block in the configuration at [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:28-30](), the agent can communicate with a local `llama3.2` instance using an OpenAI-compatible endpoint.

For details, see [Browser Automation Agent](#4.3).

Sources: [mcp_ai_agents/browser_mcp_agent/main.py:40-87](), [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:1-30]()

## Integration Patterns

### Connection Management
MCP connections in this repository follow two main patterns:
1. **Context Manager**: Used in the GitHub agent at [mcp_ai_agents/github_mcp_agent/github_agent.py:89](), ensuring the server lifecycle is tied to the code block.
2. **Manual Lifecycle**: Used in the Travel Planner at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:84](), where `connect()` is called explicitly to manage multiple concurrent server streams.

### Protocol Comparison

| Feature | Agno Implementation | mcp-agent Implementation |
| :--- | :--- | :--- |
| **Server Config** | `StdioServerParameters` | `mcp_agent.config.yaml` |
| **Tool Class** | `MCPTools` / `MultiMCPTools` | `Agent(server_names=[...])` |
| **Async Support** | `asyncio.run` / `await` | `asyncio` loop in session state |

Sources: [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-84](), [mcp_ai_agents/github_mcp_agent/github_agent.py:74-89](), [mcp_ai_agents/browser_mcp_agent/main.py:40-76]()

---

# Page: Travel Planner and GitHub Agents

# Travel Planner and GitHub Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md](mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py](mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt](mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt)
- [mcp_ai_agents/github_mcp_agent/README.md](mcp_ai_agents/github_mcp_agent/README.md)
- [mcp_ai_agents/github_mcp_agent/github_agent.py](mcp_ai_agents/github_mcp_agent/github_agent.py)
- [mcp_ai_agents/github_mcp_agent/requirements.txt](mcp_ai_agents/github_mcp_agent/requirements.txt)

</details>



This document covers two MCP (Model Context Protocol) agent implementations that demonstrate different integration patterns: the AI Travel Planner using multi-server MCP coordination and the GitHub Agent using Docker-based MCP server execution. For other MCP implementations including Notion integration and browser automation, see [Notion and Multi-MCP Agents]() and [Browser Automation Agent](). For information on the MCP architecture pattern overall, see [MCP AI Agents]().

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md:1-134](), [mcp_ai_agents/github_mcp_agent/README.md:1-79]()

## Purpose and Scope

These two applications demonstrate distinct MCP integration approaches within the Agno framework:

| Application | MCP Pattern | Primary Use Case | Key Technologies |
|-------------|-------------|------------------|------------------|
| AI Travel Planner | Multi-server stdio | Travel itinerary generation with real-time accommodation and maps data | `MultiMCPTools`, Airbnb MCP, Google Maps MCP |
| GitHub Agent | Docker-based single server | Repository analysis via natural language queries | `MCPTools`, `StdioServerParameters`, official GitHub MCP Server |

Both implementations use Streamlit for UI and OpenAI models for agent intelligence, but differ fundamentally in their MCP server orchestration strategies.

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:64-125](), [mcp_ai_agents/github_mcp_agent/github_agent.py:66-104]()

## AI Travel Planner Architecture

### Multi-MCP Server Coordination

The travel planner demonstrates simultaneous coordination of multiple MCP servers using `MultiMCPTools`:

```mermaid
graph TB
    subgraph "Streamlit UI Layer"
        UI["app.py<br/>Streamlit Interface"]
        SessionState["st.session_state<br/>{itinerary}"]
        APIKeys["Sidebar Config<br/>openai_api_key<br/>google_maps_key"]
    end
    
    subgraph "Agent Orchestration"
        TravelAgent["Agent<br/>name='Travel Planner'<br/>model=OpenAIChat(gpt-4o)"]
        RunFunc["run_mcp_travel_planner()<br/>async function"]
    end
    
    subgraph "MCP Integration Layer"
        MultiMCP["MultiMCPTools<br/>timeout_seconds=60"]
        AirbnbCmd["npx -y @openbnb/mcp-server-airbnb"]
        GMapsCmd["npx @gongrzhe/server-travelplanner-mcp"]
        GoogleSearch["GoogleSearchTools()"]
    end
    
    subgraph "MCP Servers (Node.js)"
        AirbnbServer["Airbnb MCP Server<br/>@openbnb/mcp-server-airbnb<br/>listings, pricing, availability"]
        GMapsServer["Google Maps MCP<br/>@gongrzhe/server-travelplanner-mcp<br/>distances, directions, locations"]
    end
    
    subgraph "Calendar Export"
        ICSGen["generate_ics_content()<br/>icalendar.Calendar"]
        DayPattern["day_pattern regex<br/>Day (\d+)"]
    end
    
    UI --> APIKeys
    UI --> RunFunc
    RunFunc --> TravelAgent
    TravelAgent --> MultiMCP
    TravelAgent --> GoogleSearch
    
    MultiMCP --> AirbnbCmd
    MultiMCP --> GMapsCmd
    AirbnbCmd --> AirbnbServer
    GMapsCmd --> GMapsServer
    
    TravelAgent --> SessionState
    SessionState --> ICSGen
    ICSGen --> DayPattern
```

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:64-125](), [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:15-62]()

### Core Components

#### MultiMCPTools Configuration

The `MultiMCPTools` instance in `run_mcp_travel_planner` coordinates multiple MCP servers with shared environment variables:

[mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-81]()
```python
        mcp_tools = MultiMCPTools(
            [
            "npx -y @openbnb/mcp-server-airbnb --ignore-robots-txt",
            "npx @gongrzhe/server-travelplanner-mcp",
            ],      
            env={
                "GOOGLE_MAPS_API_KEY": google_maps_key,
            },
            timeout_seconds=60,
        )   
```

The system calls `await mcp_tools.connect()` at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:84]() to establish stdio connections to both Node.js-based MCP servers before agent execution.

#### Agent Instructions

The `Agent` instance at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:87]() receives extensive instructions that enforce direct response generation without clarification questions. Key instruction elements include:

- **Constraint**: "Never ask questions or request clarification - always generate a complete itinerary" [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:106]()
- **Maps Usage**: "Use Google Maps MCP extensively to calculate distances between ALL locations and provide travel times" [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:110]()
- **Accommodation**: "Find suitable accommodation options within the budget using Airbnb MCP with real prices and availability" [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:108]()

The agent combines three tool sources: `tools=[mcp_tools, GoogleSearchTools()]` at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:121](), enabling access to Airbnb listings, Google Maps services, and web search simultaneously.

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-125]()

### Calendar Export System

The `generate_ics_content` function transforms itinerary text into iCalendar format:

```mermaid
graph LR
    subgraph "ICS Generation Pipeline"
        Input["plan_text: str<br/>start_date: datetime"]
        Regex["day_pattern.findall()<br/>r'Day (\d+)[:\s]+(.*?)'"]
        EventLoop["for day_num, day_content<br/>in days"]
        EventCreate["Event()<br/>summary<br/>description<br/>dtstart/dtend"]
        CalAdd["cal.add_component(event)"]
        Output["cal.to_ical()<br/>returns bytes"]
    end
    
    Input --> Regex
    Regex --> EventLoop
    EventLoop --> EventCreate
    EventCreate --> CalAdd
    CalAdd --> Output
```

If no day pattern is detected, the function creates a single all-day event with the entire content at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:37-44](). Otherwise, it processes each matched day, calculating dates with `start_date + timedelta(days=day_num - 1)` and creating all-day events at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:47-60]().

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:15-62]()

## GitHub Agent Architecture

### Docker-Based MCP Server Pattern

The GitHub agent uses Docker containerization for MCP server execution via `StdioServerParameters`:

```mermaid
graph TB
    subgraph "Streamlit Application"
        UI["github_agent.py<br/>st.set_page_config"]
        Sidebar["Sidebar<br/>openai_key<br/>github_token<br/>env vars"]
        QueryInput["Text Inputs<br/>repo: owner/repo<br/>query: str<br/>query_type: selectbox"]
    end
    
    subgraph "Agent Execution Layer"
        RunAgent["run_github_agent(message)<br/>async function"]
        TimeoutWrapper["asyncio.wait_for()<br/>timeout=120.0"]
    end
    
    subgraph "MCP Integration"
        ServerParams["StdioServerParameters<br/>command='docker'<br/>args=['run', '-i', '--rm']"]
        EnvConfig["env={<br/>GITHUB_PERSONAL_ACCESS_TOKEN,<br/>GITHUB_TOOLSETS<br/>}"]
        MCPContext["async with MCPTools(server_params)"]
    end
    
    subgraph "Docker Container"
        DockerRun["docker run -i --rm<br/>-e GITHUB_PERSONAL_ACCESS_TOKEN<br/>-e GITHUB_TOOLSETS"]
        GitHubMCP["ghcr.io/github/github-mcp-server<br/>Official GitHub MCP Server<br/>repos, issues, pull_requests"]
    end
    
    subgraph "Agent Configuration"
        Agent["Agent<br/>tools=[mcp_tools]<br/>markdown=True"]
        Instructions["Provide organized insights<br/>Focus on facts and data<br/>Use markdown formatting<br/>Present data in tables"]
        Response["RunOutput<br/>response.content"]
    end
    
    UI --> Sidebar
    UI --> QueryInput
    QueryInput --> RunAgent
    Sidebar --> RunAgent
    
    RunAgent --> ServerParams
    RunAgent --> EnvConfig
    ServerParams --> MCPContext
    EnvConfig --> MCPContext
    
    MCPContext --> DockerRun
    DockerRun --> GitHubMCP
    
    MCPContext --> Agent
    Agent --> Instructions
    Agent --> TimeoutWrapper
    TimeoutWrapper --> Response
    Response --> UI
```

**Sources:** [mcp_ai_agents/github_mcp_agent/github_agent.py:66-110]()

### Core Implementation

#### StdioServerParameters Configuration

The `run_github_agent` function at [mcp_ai_agents/github_mcp_agent/github_agent.py:66]() constructs Docker execution parameters:

[mcp_ai_agents/github_mcp_agent/github_agent.py:74-87]()
```python
        server_params = StdioServerParameters(
            command="docker",
            args=[
                "run", "-i", "--rm",
                "-e", "GITHUB_PERSONAL_ACCESS_TOKEN",
                "-e", "GITHUB_TOOLSETS",
                "ghcr.io/github/github-mcp-server"
            ],
            env={
                **os.environ,
                "GITHUB_PERSONAL_ACCESS_TOKEN": os.getenv('GITHUB_TOKEN'),
                "GITHUB_TOOLSETS": "repos,issues,pull_requests"
            }
        )
```

The `--rm` flag ensures container cleanup after execution. The `-i` flag maintains stdin open for stdio communication. Environment variable spreading (`**os.environ`) passes through existing variables while explicitly defining `GITHUB_PERSONAL_ACCESS_TOKEN` and `GITHUB_TOOLSETS`.

#### Async Context Manager Pattern

The `MCPTools` integration uses an async context manager to handle connection lifecycle:

[mcp_ai_agents/github_mcp_agent/github_agent.py:89-104]()
```python
        async with MCPTools(server_params=server_params) as mcp_tools:
            agent = Agent(
                tools=[mcp_tools],
                instructions=dedent("""\
                    You are a GitHub assistant. Help users explore repositories and their activity.
                    - Provide organized, concise insights about the repository
                    - Focus on facts and data from the GitHub API
                    - Use markdown formatting for better readability
                    - Present numerical data in tables when appropriate
                    - Include links to relevant GitHub pages when helpful
                """),
                markdown=True,
            )
            
            response: RunOutput = await asyncio.wait_for(agent.arun(message), timeout=120.0)
            return response.content
```

The context manager automatically handles Docker container startup and stdio connection establishment. The 120-second timeout at [mcp_ai_agents/github_mcp_agent/github_agent.py:103]() prevents indefinite hangs during complex repository queries.

**Sources:** [mcp_ai_agents/github_mcp_agent/github_agent.py:66-104]()

## Comparison: Multi-MCP vs Docker-Based MCP

```mermaid
graph TB
    subgraph "Travel Planner: MultiMCPTools Pattern"
        TPA["Agent with MultiMCPTools"]
        TPA --> TMCP1["npx @openbnb/mcp-server-airbnb"]
        TPA --> TMCP2["npx @gongrzhe/server-travelplanner-mcp"]
        TPA --> TMCP3["GoogleSearchTools (non-MCP)"]
        
        TMCP1 --> TServ1["Airbnb API<br/>stdio connection"]
        TMCP2 --> TServ2["Google Maps API<br/>stdio connection"]
        
        TConn["await mcp_tools.connect()"]
        TConn --> TPA
    end
    
    subgraph "GitHub Agent: Docker-Based MCP Pattern"
        GHA["Agent with MCPTools"]
        GHA --> GDocker["docker run -i --rm<br/>StdioServerParameters"]
        
        GDocker --> GContainer["ghcr.io/github/github-mcp-server<br/>containerized MCP server"]
        GContainer --> GServ["GitHub API"]
        
        GContext["async with MCPTools()"]
        GContext --> GHA
    end
```

| Aspect | Travel Planner | GitHub Agent |
|--------|----------------|--------------|
| **MCP Tool Class** | `MultiMCPTools` [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72]() | `MCPTools` [mcp_ai_agents/github_mcp_agent/github_agent.py:89]() |
| **Server Count** | 2 MCP servers + 1 direct tool | 1 MCP server |
| **Connection Method** | stdio via `npx` commands | stdio via Docker container |
| **Lifecycle Management** | Manual `connect()` | Async context manager |
| **Timeout Configuration** | `timeout_seconds=60` | `asyncio.wait_for(timeout=120.0)` |

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-84](), [mcp_ai_agents/github_mcp_agent/github_agent.py:74-103]()

## Dependencies and Configuration

### Travel Planner Requirements

The application requires `agno` for agent orchestration and `icalendar` for export functionality:
- `agno>=2.2.10`
- `icalendar`
- `google-search-results` (for `GoogleSearchTools`)

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt:1-5]()

### GitHub Agent Requirements

The GitHub agent requires the `mcp` library for `StdioServerParameters` and `agno` for the agent framework:
- `agno>=2.2.10`
- `mcp>=0.1.0`
- `openai>=1.0.0`

**Sources:** [mcp_ai_agents/github_mcp_agent/requirements.txt:1-4]()

## Error Handling and Resilience

### Travel Planner Strategy

The Travel Planner uses a success indicator based on tool output:
- It checks if Airbnb data was successfully retrieved and notifies the user: "Your travel itinerary is ready with Airbnb data!" [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md:112]()
- It falls back to general knowledge if the MCP connection fails: "Used general knowledge for accommodation suggestions" [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md:113]()

### GitHub Agent Strategy

The GitHub Agent implements robust error catching in `run_github_agent`:
- **Validation**: Checks for missing tokens before starting [mcp_ai_agents/github_mcp_agent/github_agent.py:67-71]().
- **Timeout**: Catches `asyncio.TimeoutError` and returns a specific message [mcp_ai_agents/github_mcp_agent/github_agent.py:106-107]().
- **General Exceptions**: Catches all other exceptions and returns the string representation [mcp_ai_agents/github_mcp_agent/github_agent.py:108-109]().

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md:111-115](), [mcp_ai_agents/github_mcp_agent/github_agent.py:66-109]()

---

# Page: Notion and Multi-MCP Agents

# Notion and Multi-MCP Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_ai_agents/multi_mcp_agent/README.md](mcp_ai_agents/multi_mcp_agent/README.md)
- [mcp_ai_agents/multi_mcp_agent/multi_mcp_agent.py](mcp_ai_agents/multi_mcp_agent/multi_mcp_agent.py)
- [mcp_ai_agents/multi_mcp_agent/requirements.txt](mcp_ai_agents/multi_mcp_agent/requirements.txt)
- [mcp_ai_agents/multi_mcp_agent_router/README.md](mcp_ai_agents/multi_mcp_agent_router/README.md)
- [mcp_ai_agents/multi_mcp_agent_router/agent_forge.py](mcp_ai_agents/multi_mcp_agent_router/agent_forge.py)
- [mcp_ai_agents/multi_mcp_agent_router/requirements.txt](mcp_ai_agents/multi_mcp_agent_router/requirements.txt)
- [mcp_ai_agents/notion_mcp_agent/README.md](mcp_ai_agents/notion_mcp_agent/README.md)
- [mcp_ai_agents/notion_mcp_agent/notion_mcp_agent.py](mcp_ai_agents/notion_mcp_agent/notion_mcp_agent.py)
- [mcp_ai_agents/notion_mcp_agent/requirements.txt](mcp_ai_agents/notion_mcp_agent/requirements.txt)

</details>



## Purpose and Scope

This page documents three MCP-based agent implementations that demonstrate different integration patterns: the **Notion MCP Agent** using single-server stdio communication, the **Multi-MCP Intelligent Assistant** coordinating multiple MCP servers simultaneously via the Agno framework, and the **Multi-MCP Agent Router** (Agent Forge) which uses a specialized routing pattern to dispatch queries to domain-specific agents with limited tool scopes. These systems showcase both terminal-based and web-based (Streamlit) natural language interfaces for external service integration through the Model Context Protocol.

## Notion MCP Agent Architecture

The Notion MCP Agent provides a terminal-based interface for interacting with Notion pages using natural language. It demonstrates the single-server MCP pattern with stdio-based communication.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Terminal Interface [notion_mcp_agent.py:113-121]"
        UserInput["Natural Language Input"]
        AcliApp["agent.acli_app()<br/>user_id, session_id<br/>stream=True, markdown=True"]
        Output["Streamed Markdown Response"]
    end
    
    subgraph "Agent Instance [notion_mcp_agent.py:75-107]"
        AgentClass["Agent<br/>from agno.agent"]
        AgentConfig["name='NotionDocsAgent'<br/>model=OpenAIChat(id='gpt-4o')<br/>tools=[mcp_tools]<br/>retries=3"]
        Instructions["instructions=dedent(f'''...')<br/>Embedded page_id: {page_id}"]
        MemoryConfig["db=SqliteDb(db_file='agno.db')<br/>enable_user_memories=True<br/>add_history_to_context=True<br/>num_history_runs=5"]
    end
    
    subgraph "MCP Layer [notion_mcp_agent.py:60-71]"
        MCPToolsClass["MCPTools<br/>from agno.tools.mcp"]
        ServerParams["StdioServerParameters<br/>from mcp"]
        ServerConfig["command='npx'<br/>args=['-y', '@notionhq/notion-mcp-server']<br/>env={'OPENAPI_MCP_HEADERS': json.dumps(...)}"]
        ContextMgr["async with MCPTools(server_params)"]
    end
    
    subgraph "External MCP Server"
        NpxCmd["npx -y @notionhq/notion-mcp-server"]
        NotionAPI["Notion API<br/>Bearer {NOTION_API_KEY}<br/>Notion-Version: 2022-06-28"]
    end
    
    subgraph "Session State [notion_mcp_agent.py:52-55]"
        UserID["user_id = f'user_{uuid.uuid4().hex[:8]}'"]
        SessionID["session_id = f'session_{uuid.uuid4().hex[:8]}'"]
    end
    
    UserInput --> AcliApp
    AcliApp --> AgentClass
    AgentClass --> AgentConfig
    AgentClass --> Instructions
    AgentClass --> MCPToolsClass
    AgentClass --> MemoryConfig
    MCPToolsClass --> ServerParams
    ServerParams --> ServerConfig
    ContextMgr --> MCPToolsClass
    ServerConfig --> NpxCmd
    NpxCmd --> NotionAPI
    AgentClass --> Output
    UserID --> AcliApp
    SessionID --> AcliApp
```

**Sources:** [mcp_ai_agents/notion_mcp_agent/notion_mcp_agent.py:1-124]()

### Single-Server MCP Configuration

The Notion agent uses `MCPTools` with `StdioServerParameters` for single-server communication:

| Configuration Element | Implementation | Line Reference |
|----------------------|----------------|----------------|
| MCP Tool Class | `MCPTools` | [notion_mcp_agent.py:9]() |
| Server Parameters | `StdioServerParameters` | [notion_mcp_agent.py:60-68]() |
| Command Execution | `npx -y @notionhq/notion-mcp-server` | [notion_mcp_agent.py:61-62]() |
| Authentication | Bearer token in `OPENAPI_MCP_HEADERS` | [notion_mcp_agent.py:64-67]() |
| Connection Management | `async with MCPTools()` context manager | [notion_mcp_agent.py:71]() |

**Sources:** [mcp_ai_agents/notion_mcp_agent/notion_mcp_agent.py:60-68]()

## Multi-MCP Intelligent Assistant Architecture

The Multi-MCP Agent demonstrates coordinating multiple MCP servers simultaneously, providing unified access to GitHub, Perplexity, Calendar, and Gmail through a single conversational interface.

### Multi-Server Architecture Diagram

```mermaid
graph TB
    subgraph "Agent Instance [multi_mcp_agent.py:71-133]"
        AgentClass["Agent<br/>from agno.agent"]
        AgentConfig["name='MultiMCPAgent'<br/>model=OpenAIChat(id='gpt-4o')<br/>tools=[mcp_tools]<br/>debug_mode=True"]
        InstructionsBlock["instructions=dedent(f'''...<br/>User ID: {user_id}<br/>Session ID: {session_id}<br/>Active Services: GitHub, Notion, Perplexity, Calendar<br/>''')"]
        MemoryConfig["db=SqliteDb(db_file='tmp/multi_mcp_agent.db')<br/>enable_user_memories=True<br/>add_history_to_context=True<br/>num_history_runs=10"]
    end
    
    subgraph "Multi-MCP Layer [multi_mcp_agent.py:56-67]"
        McpServersList["mcp_servers: list[str] = [<br/>'npx -y @modelcontextprotocol/server-github',<br/>'npx -y @chatmcp/server-perplexity-ask',<br/>'npx @gongrzhe/server-calendar-autoauth-mcp',<br/>'npx @gongrzhe/server-gmail-autoauth-mcp'<br/>]"]
        EnvDict["env: dict = {<br/>**os.environ,<br/>'GITHUB_PERSONAL_ACCESS_TOKEN': GITHUB_TOKEN,<br/>'PERPLEXITY_API_KEY': PERPLEXITY_API_KEY<br/>}"]
        MultiMCPToolsClass["MultiMCPTools<br/>from agno.tools.mcp"]
        AsyncContext["async with MultiMCPTools(mcp_servers, env=env)"]
    end
    
    subgraph "MCP Servers"
        GitHubServer["@modelcontextprotocol/server-github"]
        PerplexityServer["@chatmcp/server-perplexity-ask"]
        CalendarServer["@gongrzhe/server-calendar-autoauth-mcp"]
        GmailServer["@gongrzhe/server-gmail-autoauth-mcp"]
    end
    
    EnvDict --> AsyncContext
    McpServersList --> AsyncContext
    AsyncContext --> MultiMCPToolsClass
    MultiMCPToolsClass --> AgentConfig
    AgentClass --> AgentConfig
    AgentClass --> InstructionsBlock
    AgentClass --> MemoryConfig
    MultiMCPToolsClass --> GitHubServer
    MultiMCPToolsClass --> PerplexityServer
    MultiMCPToolsClass --> CalendarServer
    MultiMCPToolsClass --> GmailServer
```

**Sources:** [mcp_ai_agents/multi_mcp_agent/multi_mcp_agent.py:1-158]()

### Multi-Server Coordination Implementation

The `MultiMCPTools` class enables simultaneous connection to multiple MCP servers:

| Server | Package | Purpose |
|--------|---------|---------|
| GitHub | `@modelcontextprotocol/server-github` | Repository management, issues, PRs |
| Perplexity | `@chatmcp/server-perplexity-ask` | Real-time web search |
| Calendar | `@gongrzhe/server-calendar-autoauth-mcp` | Event scheduling, availability |
| Gmail | `@gongrzhe/server-gmail-autoauth-mcp` | Email management |

**Sources:** [mcp_ai_agents/multi_mcp_agent/multi_mcp_agent.py:56-67]()

## Multi-MCP Agent Router (Agent Forge)

The Multi-MCP Agent Router demonstrates a "Specialist" pattern where a router classifies user intent and dispatches the query to a specific agent equipped only with relevant tools.

### Specialist Routing Architecture

```mermaid
graph TD
    subgraph "Routing Logic [agent_forge.py:121-138]"
        UserQuery["User Query"]
        Classify["classify_query(query)"]
        Keywords["Keywords: security, bug, revit, etc."]
    end

    subgraph "Specialized Agents [agent_forge.py:39-118]"
        CodeReviewer["Agent: 'Code Reviewer'<br/>Tools: GitHub, Filesystem"]
        SecurityAuditor["Agent: 'Security Auditor'<br/>Tools: GitHub, Fetch"]
        Researcher["Agent: 'Researcher'<br/>Tools: Fetch, Filesystem"]
        BimEngineer["Agent: 'BIM Engineer'<br/>Tools: Filesystem"]
    end

    subgraph "MCP Connection [agent_forge.py:150-183]"
        ConnectSrv["connect_mcp_servers(agent)"]
        StdioClient["stdio_client(params)"]
        SessionMap["session_map[tool_name] = session"]
    end

    UserQuery --> Classify
    Classify --> Keywords
    Keywords -->|Route| CodeReviewer
    Keywords -->|Route| SecurityAuditor
    Keywords -->|Route| Researcher
    Keywords -->|Route| BimEngineer
    
    CodeReviewer --> ConnectSrv
    ConnectSrv --> StdioClient
    StdioClient --> SessionMap
```

**Sources:** [mcp_ai_agents/multi_mcp_agent_router/agent_forge.py:39-183]()

### Specialist Definitions

Agents are defined as `Agent` dataclasses with unique system prompts and server configurations:

| Agent Key | Name | MCP Servers | System Prompt Focus |
|-----------|------|-------------|---------------------|
| `code_reviewer` | Code Reviewer | `github`, `filesystem` | Bugs, anti-patterns, maintainability |
| `security_auditor` | Security Auditor | `github`, `fetch` | OWASP Top 10, secrets, injection |
| `researcher` | Researcher | `fetch`, `filesystem` | Synthesis, citations, web content |
| `bim_engineer` | BIM Engineer | `filesystem` | Revit API, building codes, AIA standards |

**Sources:** [mcp_ai_agents/multi_mcp_agent_router/agent_forge.py:39-118]()

### Query Routing Logic

The `classify_query` function uses keyword matching to determine the target agent:

- **Security**: "vulnerability", "injection", "xss", "auth" [agent_forge.py:125-126]()
- **Code**: "review", "refactor", "lint", "pull request" [agent_forge.py:127-128]()
- **BIM**: "revit", "bim", "floor plan", "construction" [agent_forge.py:129-130]()
- **Default**: "researcher" [agent_forge.py:138]()

**Sources:** [mcp_ai_agents/multi_mcp_agent_router/agent_forge.py:121-138]()

## Implementation Pattern Comparison

### Single vs Multi-Server MCP Integration

| Aspect | Single-Server (Notion) | Multi-Server (Multi-MCP) | Agent Router (Forge) |
|--------|------------------------|--------------------------|----------------------|
| Tool Class | `MCPTools` | `MultiMCPTools` | `ClientSession` (Direct) |
| Config Type | `StdioServerParameters` | `list[str]` commands | `dict` in `Agent` dataclass |
| Interface | Terminal (`acli_app`) | Terminal (`acli_app`) | Streamlit UI |
| Routing | None (Single Agent) | None (Unified Agent) | Intent-based Dispatcher |
| Persistence | `SqliteDb` | `SqliteDb` | Session State (Streamlit) |

**Sources:** [mcp_ai_agents/notion_mcp_agent/notion_mcp_agent.py:9-71](), [mcp_ai_agents/multi_mcp_agent/multi_mcp_agent.py:7-67](), [mcp_ai_agents/multi_mcp_agent_router/agent_forge.py:150-183]()

### Memory Persistence Architecture

Both Agno-based agents implement memory persistence using `SqliteDb`:

- **Notion Agent**: Uses `agno.db` [notion_mcp_agent.py:73]().
- **Multi-MCP Agent**: Uses `tmp/multi_mcp_agent.db` [multi_mcp_agent.py:64]().
- **Context Retention**: Both use `enable_user_memories=True` and `add_history_to_context=True` [notion_mcp_agent.py:104-105](), [multi_mcp_agent.py:130-131]().

**Sources:** [mcp_ai_agents/notion_mcp_agent/notion_mcp_agent.py:73-107](), [mcp_ai_agents/multi_mcp_agent/multi_mcp_agent.py:64-133]()

## Dependencies and Requirements

### Core Dependencies

| Package | Version | Usage |
|---------|---------|-------|
| `agno` | `>=2.2.10` | Agent orchestration (Notion/Multi-MCP) |
| `mcp` | `>=0.1.0` | Protocol implementation |
| `anthropic` | `>=0.40.0` | LLM Provider (Agent Forge) |
| `streamlit` | `>=1.28.0` | UI Framework (Agent Forge) |
| `sqlalchemy` | - | DB backend for Agno memory |

**Sources:** [mcp_ai_agents/notion_mcp_agent/requirements.txt:1-5](), [mcp_ai_agents/multi_mcp_agent/requirements.txt:1-5](), [mcp_ai_agents/multi_mcp_agent_router/requirements.txt:1-4]()

---

# Page: Browser Automation Agent

# Browser Automation Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/multi_agent_apps/ai_financial_coach_agent/requirements.txt](advanced_ai_agents/multi_agent_apps/ai_financial_coach_agent/requirements.txt)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent/requirements.txt](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent/requirements.txt)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/requirements.txt](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/requirements.txt)
- [mcp_ai_agents/browser_mcp_agent/README.md](mcp_ai_agents/browser_mcp_agent/README.md)
- [mcp_ai_agents/browser_mcp_agent/main.py](mcp_ai_agents/browser_mcp_agent/main.py)
- [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml](mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml)
- [mcp_ai_agents/browser_mcp_agent/mcp_agent.secrets.yaml.example](mcp_ai_agents/browser_mcp_agent/mcp_agent.secrets.yaml.example)
- [mcp_ai_agents/browser_mcp_agent/requirements.txt](mcp_ai_agents/browser_mcp_agent/requirements.txt)
- [starter_ai_agents/ai_meme_generator_agent_browseruse/requirements.txt](starter_ai_agents/ai_meme_generator_agent_browseruse/requirements.txt)
- [starter_ai_agents/mixture_of_agents/requirements.txt](starter_ai_agents/mixture_of_agents/requirements.txt)
- [starter_ai_agents/openai_research_agent/requirements.txt](starter_ai_agents/openai_research_agent/requirements.txt)

</details>



## Purpose and Scope

This document describes the Browser MCP Agent, a Streamlit-based application that enables natural language control of web browsers using the Model Context Protocol (MCP) and the [MCP-Agent](https://github.com/lastmile-ai/mcp-agent) framework. The agent interprets user commands and translates them into browser automation actions via Playwright.

A key feature of this implementation is its flexibility; while it defaults to OpenAI's models, it can be configured to run against local models via Ollama by modifying the `mcp_agent.config.yaml` to point to an OpenAI-compatible endpoint [mcp_ai_agents/browser_mcp_agent/README.md:59-82]().

**Sources:** [mcp_ai_agents/browser_mcp_agent/README.md:1-124](), [mcp_ai_agents/browser_mcp_agent/main.py:1-181]()

---

## System Architecture

The Browser Automation Agent uses a layered architecture that bridges natural language inputs to browser-level interactions via the MCP protocol.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Streamlit_UI"
        UI["main.py<br/>Streamlit Application"]
        SessionState["st.session_state<br/>- mcp_app<br/>- browser_agent<br/>- llm<br/>- mcp_context"]
    end
    
    subgraph "MCP_Agent_Framework"
        MCPApp["MCPApp<br/>name='streamlit_mcp_agent'"]
        Agent["Agent<br/>name='browser'<br/>server_names=['playwright']"]
        AugmentedLLM["OpenAIAugmentedLLM<br/>model='gpt-4o-mini'"]
    end
    
    subgraph "MCP_Server_Layer"
        PlaywrightServer["Playwright MCP Server<br/>npx @playwright/mcp@latest"]
        BrowserEngine["Playwright<br/>Headless Browser"]
    end
    
    subgraph "External_Services"
        OpenAIAPI["LLM Provider<br/>OpenAI or Ollama"]
    end
    
    UI --> MCPApp
    MCPApp --> Agent
    Agent --> AugmentedLLM
    Agent --> PlaywrightServer
    AugmentedLLM --> OpenAIAPI
    PlaywrightServer --> BrowserEngine
    UI --> SessionState
    SessionState --> Agent
    SessionState --> AugmentedLLM
```

**Sources:** [mcp_ai_agents/browser_mcp_agent/main.py:40-87](), [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:11-15](), [mcp_ai_agents/browser_mcp_agent/README.md:116-124]()

---

## Core Components

### MCPApp and Agent Initialization

The application uses the MCP-Agent framework's `MCPApp` class as the primary orchestrator. The `MCPApp` instance manages the lifecycle of MCP server connections and provides context management for agent operations.

| Component | Class/Type | Role |
|-----------|------------|------|
| App Container | `MCPApp` | Manages MCP server lifecycle and context [mcp_ai_agents/browser_mcp_agent/main.py:43]() |
| Browser Agent | `Agent` | Interprets commands and coordinates tool calls [mcp_ai_agents/browser_mcp_agent/main.py:61-72]() |
| LLM Interface | `OpenAIAugmentedLLM` | Provides LLM inference with tool calling [mcp_ai_agents/browser_mcp_agent/main.py:76]() |
| MCP Server | Playwright MCP | Exposes browser automation tools via `npx @playwright/mcp@latest` [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:13-15]() |

The `Agent` class is configured with specific instructions and server bindings at [mcp_ai_agents/browser_mcp_agent/main.py:61-72](). Key configuration includes:

- **name**: `"browser"` - identifier for the agent instance.
- **instruction**: System prompt defining behavior and capabilities (e.g., navigating, extracting information, taking screenshots).
- **server_names**: `["playwright"]` - binds to the Playwright MCP server defined in config.

**Sources:** [mcp_ai_agents/browser_mcp_agent/main.py:40-87](), [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:11-15]()

---

## Initialization Flow

The agent initialization follows a one-time setup pattern to avoid recreating MCP connections on every command execution. This is managed by the `setup_agent()` function.

### Initialization Sequence Diagram

```mermaid
sequenceDiagram
    participant UI as "Streamlit UI (main.py)"
    participant State as "st.session_state"
    participant Setup as "setup_agent()"
    participant MCPApp as "MCPApp"
    participant Agent as "Agent('browser')"
    participant LLM as "OpenAIAugmentedLLM"
    participant MCP as "Playwright MCP Server"
    
    UI->>State: Check initialized flag
    State-->>UI: False (first run)
    UI->>Setup: Call setup_agent()
    Setup->>State: Get mcp_app instance
    Setup->>MCPApp: mcp_app.run()
    MCPApp-->>Setup: Return context manager
    Setup->>MCPApp: __aenter__() on context
    MCPApp->>MCP: Start npx @playwright/mcp
    MCP-->>MCPApp: Server ready
    MCPApp-->>Setup: mcp_agent_app
    Setup->>Agent: Create Agent instance
    Setup->>Agent: initialize()
    Agent->>MCP: List available tools
    MCP-->>Agent: Tool definitions
    Setup->>Agent: attach_llm(OpenAIAugmentedLLM)
    Agent->>LLM: Create LLM instance
    LLM-->>Agent: LLM interface
    Agent-->>Setup: LLM instance
    Setup->>State: Store browser_agent, llm
    Setup->>State: Set initialized=True
    Setup-->>UI: Initialization complete
```

The initialization occurs in [mcp_ai_agents/browser_mcp_agent/main.py:53-87]() and includes:

1. **Context Creation**: `mcp_app.run()` creates an async context manager [mcp_ai_agents/browser_mcp_agent/main.py:57]().
2. **Context Entry**: `__aenter__()` starts the MCP server subprocess [mcp_ai_agents/browser_mcp_agent/main.py:58]().
3. **Agent Creation**: `Agent` instance with playwright server binding [mcp_ai_agents/browser_mcp_agent/main.py:61-72]().
4. **Agent Initialization**: `initialize()` discovers available tools [mcp_ai_agents/browser_mcp_agent/main.py:75]().
5. **LLM Attachment**: `attach_llm(OpenAIAugmentedLLM)` binds the LLM interface [mcp_ai_agents/browser_mcp_agent/main.py:76]().

**Sources:** [mcp_ai_agents/browser_mcp_agent/main.py:53-87]()

---

## Command Execution Pattern

User commands flow through a multi-stage processing pipeline that converts natural language to browser actions.

### Command Execution Flow

```mermaid
graph LR
    UserInput["User Text Input<br/>st.text_area()"]
    RunButton["Run Command Button<br/>on_click=start_run"]
    ProcessingFlag["is_processing=True<br/>st.session_state"]
    Spinner["st.spinner()<br/>'Processing...'"]
    RunAgent["run_mcp_agent(query)"]
    LLMGenerate["llm.generate_str()<br/>RequestParams"]
    ToolCalls["MCP Tool Execution<br/>Playwright actions"]
    Result["Response Text<br/>last_result"]
    Display["st.markdown()<br/>Render response"]
    
    UserInput --> RunButton
    RunButton --> ProcessingFlag
    ProcessingFlag --> Spinner
    Spinner --> RunAgent
    RunAgent --> LLMGenerate
    LLMGenerate --> ToolCalls
    ToolCalls --> Result
    Result --> Display
```

The execution function `run_mcp_agent()` at [mcp_ai_agents/browser_mcp_agent/main.py:90-118]() handles:

1. **Credential Validation**: Checks for `OPENAI_API_KEY` or `mcp_agent.secrets.yaml` [mcp_ai_agents/browser_mcp_agent/main.py:95-102]().
2. **Agent Setup**: Ensures agent is initialized via `setup_agent()` [mcp_ai_agents/browser_mcp_agent/main.py:106-108]().
3. **LLM Generation**: Calls `llm.generate_str()` with `use_history=True` and `maxTokens=10000` [mcp_ai_agents/browser_mcp_agent/main.py:112-115]().

**Sources:** [mcp_ai_agents/browser_mcp_agent/main.py:90-118](), [mcp_ai_agents/browser_mcp_agent/main.py:139-151]()

---

## Configuration Management

The agent uses a two-file configuration pattern separating structure from secrets.

### Configuration Structure

#### mcp_agent.config.yaml
Defines the engine, logging, and MCP server command [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:1-20]().

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| `execution_engine` | Async runtime | `asyncio` [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:1]() |
| `mcp.servers` | Server definitions | `playwright` using `npx @playwright/mcp@latest` [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:13-15]() |
| `openai` | Model defaults | `gpt-4o-mini` or local `llama3.2` [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:20-30]() |

#### mcp_agent.secrets.yaml
Stores sensitive credentials. For Ollama, a dummy key is used as the `base_url` in the config handles routing [mcp_ai_agents/browser_mcp_agent/mcp_agent.secrets.yaml.example:1-7]().

**Sources:** [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:1-31](), [mcp_ai_agents/browser_mcp_agent/mcp_agent.secrets.yaml.example:1-8]()

---

## Session State Management

Streamlit's stateless execution model requires persisting the MCP context and agent instances in `st.session_state` [mcp_ai_agents/browser_mcp_agent/main.py:41-50]().

| Variable | Purpose |
|----------|---------|
| `mcp_app` | Persistent `MCPApp` instance. |
| `browser_agent` | Persistent `Agent` instance to avoid re-discovery of tools. |
| `llm` | Persistent `OpenAIAugmentedLLM` instance. |
| `loop` | Persistent `asyncio` event loop for running async tasks in Streamlit [mcp_ai_agents/browser_mcp_agent/main.py:48](). |

**Sources:** [mcp_ai_agents/browser_mcp_agent/main.py:41-51]()

---

## Dependencies and Requirements

### Python Dependencies
From [mcp_ai_agents/browser_mcp_agent/requirements.txt:1-3]():
- `streamlit>=1.28.0`
- `mcp-agent>=0.0.14`
- `openai>=1.0.0`

### External Dependencies
- **Node.js and npm**: Required to run the Playwright MCP server via `npx` [mcp_ai_agents/browser_mcp_agent/README.md:21-23]().
- **Playwright**: The underlying browser engine [mcp_ai_agents/browser_mcp_agent/README.md:22]().

**Sources:** [mcp_ai_agents/browser_mcp_agent/requirements.txt:1-3](), [mcp_ai_agents/browser_mcp_agent/README.md:18-44]()

---

# Page: Voice AI Agents

# Voice AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [always_on_agents/release_radar_agent/README.md](always_on_agents/release_radar_agent/README.md)
- [always_on_agents/release_radar_agent/__init__.py](always_on_agents/release_radar_agent/__init__.py)
- [always_on_agents/release_radar_agent/agent.py](always_on_agents/release_radar_agent/agent.py)
- [always_on_agents/release_radar_agent/delivery.py](always_on_agents/release_radar_agent/delivery.py)
- [always_on_agents/release_radar_agent/radar.py](always_on_agents/release_radar_agent/radar.py)
- [always_on_agents/release_radar_agent/ranker.py](always_on_agents/release_radar_agent/ranker.py)
- [always_on_agents/release_radar_agent/requirements.txt](always_on_agents/release_radar_agent/requirements.txt)
- [always_on_agents/release_radar_agent/scheduler_api.py](always_on_agents/release_radar_agent/scheduler_api.py)
- [always_on_agents/release_radar_agent/tests/eval/eval_config.yaml](always_on_agents/release_radar_agent/tests/eval/eval_config.yaml)
- [always_on_agents/release_radar_agent/tests/unit/test_radar.py](always_on_agents/release_radar_agent/tests/unit/test_radar.py)
- [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py](voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py)
- [voice_ai_agents/insurance_claim_live_agent_team/.env.example](voice_ai_agents/insurance_claim_live_agent_team/.env.example)
- [voice_ai_agents/insurance_claim_live_agent_team/README.md](voice_ai_agents/insurance_claim_live_agent_team/README.md)
- [voice_ai_agents/insurance_claim_live_agent_team/__init__.py](voice_ai_agents/insurance_claim_live_agent_team/__init__.py)
- [voice_ai_agents/insurance_claim_live_agent_team/agent.py](voice_ai_agents/insurance_claim_live_agent_team/agent.py)
- [voice_ai_agents/insurance_claim_live_agent_team/assets/insurance-claim-live-agent-team-architecture.png](voice_ai_agents/insurance_claim_live_agent_team/assets/insurance-claim-live-agent-team-architecture.png)
- [voice_ai_agents/insurance_claim_live_agent_team/examples.py](voice_ai_agents/insurance_claim_live_agent_team/examples.py)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/app.js](voice_ai_agents/insurance_claim_live_agent_team/live_demo/app.js)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/index.html](voice_ai_agents/insurance_claim_live_agent_team/live_demo/index.html)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py](voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/styles.css](voice_ai_agents/insurance_claim_live_agent_team/live_demo/styles.css)
- [voice_ai_agents/insurance_claim_live_agent_team/policies.py](voice_ai_agents/insurance_claim_live_agent_team/policies.py)
- [voice_ai_agents/insurance_claim_live_agent_team/requirements.txt](voice_ai_agents/insurance_claim_live_agent_team/requirements.txt)

</details>



Voice AI Agents represent the intersection of real-time audio processing and agentic reasoning. These systems move beyond simple text-to-speech by implementing low-latency voice pipelines that can handle natural conversation, extract structured data from spoken narratives, and execute complex business logic in real-time.

## Overview

The voice agents in this repository leverage high-performance models like `gemini-3.1-flash-live-preview` and OpenAI's Realtime API to provide fluid, human-like interactions. Key architectural patterns include:

*   **Real-time WebSocket Transport**: Managing full-duplex audio streams between the browser and the model [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:21-25]().
*   **Structured Extraction**: Converting unstructured speech into validated Pydantic models during the conversation [voice_ai_agents/insurance_claim_live_agent_team/agent.py:10-16]().
*   **Deterministic Business Logic**: Augmenting LLM responses with hard-coded rules for safety, routing, and compliance [voice_ai_agents/insurance_claim_live_agent_team/policies.py:1-21]().

### Voice Pipeline Architecture

The following diagram illustrates how the system bridges the "Natural Language Space" (audio/text) to the "Code Entity Space" (ADK graphs and structured schemas).

**Voice-to-Graph Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Audio/Text"]
        Transcript["Live Transcript"]
    end

    subgraph "Code Entity Space"
        WS["WebSocket (server.py)"]
        LiveModel["Gemini Live API"]
        RootAgent["ADK root_agent (agent.py)"]
        FunctionNode["FunctionNode (agent.py)"]
        ClaimSchema["ClaimNarrative (schemas.py)"]
    end

    User -->|Stream| WS
    WS <-->|Bidi Audio| LiveModel
    LiveModel -->|Text Delta| Transcript
    WS -->|On Turn End| RootAgent
    RootAgent --> FunctionNode
    FunctionNode -->|Update State| ClaimSchema
```
Sources: [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:54-60](), [voice_ai_agents/insurance_claim_live_agent_team/agent.py:146-153](), [voice_ai_agents/insurance_claim_live_agent_team/README.md:58-74]()

---

## Insurance Claim Live Agent Team

This implementation focuses on a **First Notice of Loss (FNOL)** workflow. It allows a claimant to describe an incident naturally while the system builds a structured claim packet in real-time.

*   **Engine**: Uses the Google ADK `SequentialAgent` to coordinate extraction, classification, and validation [voice_ai_agents/insurance_claim_live_agent_team/agent.py:10-13]().
*   **Safety Gates**: Implements deterministic checks for injuries or hazards using regex-based logic before proceeding to handoff [voice_ai_agents/insurance_claim_live_agent_team/policies.py:128-152]().
*   **Handoff**: Generates an "adjuster-ready" markdown packet containing all extracted facts and missing evidence [voice_ai_agents/insurance_claim_live_agent_team/agent.py:206-214]().

For details, see [Insurance Claim Live Agent Team](#5.1).

**Claim Extraction Logic**
| Component | Responsibility | Code Entity |
| :--- | :--- | :--- |
| **Workflow State** | Holds claim facts and validation | `build_initial_workflow_state` [agent.py:107]() |
| **Extraction** | Messy speech to structured JSON | `gemini-3-flash-preview` [agent.py:55]() |
| **Business Rules** | Validates required fields | `validate_required_claim_fields` [policies.py:25]() |
| **Safety Gate** | Flags emergency signals | `fraud_signal_and_safety_gate` [policies.py:23]() |

Sources: [voice_ai_agents/insurance_claim_live_agent_team/agent.py:107-131](), [voice_ai_agents/insurance_claim_live_agent_team/README.md:43-51]()

---

## Customer Support and Audio Tour Voice Agents

These agents demonstrate the use of the OpenAI Realtime API and RAG-augmented voice pipelines.

*   **Customer Support**: Integrates `Firecrawl` for documentation ingestion and `Qdrant` for vector storage to provide voice-based support grounded in technical docs [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:4-9]().
*   **Audio Tour**: Focuses on narrative-driven voice responses with specific voice personality settings [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:75-82]().

For details, see [Customer Support and Audio Tour Voice Agents](#5.2).

**RAG Voice Pipeline**
```mermaid
graph LR
    subgraph "Frontend (Streamlit)"
        UI["st.session_state"]
        Audio["Audio Output"]
    end

    subgraph "Backend Services"
        Qdrant["QdrantClient"]
        Firecrawl["FirecrawlApp"]
        OpenAI["AsyncOpenAI (TTS)"]
    end

    subgraph "Processing"
        Proc["processor_agent"]
        TTS["tts_agent"]
    end

    Firecrawl -->|Crawl| Qdrant
    UI -->|Query| Proc
    Qdrant -->|Context| Proc
    Proc --> TTS
    TTS --> OpenAI
    OpenAI --> Audio
```
Sources: [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:132-150](), [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:118-125]()

---

# Page: Insurance Claim Live Agent Team

# Insurance Claim Live Agent Team

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voice_ai_agents/insurance_claim_live_agent_team/.env.example](voice_ai_agents/insurance_claim_live_agent_team/.env.example)
- [voice_ai_agents/insurance_claim_live_agent_team/README.md](voice_ai_agents/insurance_claim_live_agent_team/README.md)
- [voice_ai_agents/insurance_claim_live_agent_team/__init__.py](voice_ai_agents/insurance_claim_live_agent_team/__init__.py)
- [voice_ai_agents/insurance_claim_live_agent_team/agent.py](voice_ai_agents/insurance_claim_live_agent_team/agent.py)
- [voice_ai_agents/insurance_claim_live_agent_team/assets/insurance-claim-live-agent-team-architecture.png](voice_ai_agents/insurance_claim_live_agent_team/assets/insurance-claim-live-agent-team-architecture.png)
- [voice_ai_agents/insurance_claim_live_agent_team/examples.py](voice_ai_agents/insurance_claim_live_agent_team/examples.py)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/app.js](voice_ai_agents/insurance_claim_live_agent_team/live_demo/app.js)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/index.html](voice_ai_agents/insurance_claim_live_agent_team/live_demo/index.html)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py](voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/styles.css](voice_ai_agents/insurance_claim_live_agent_team/live_demo/styles.css)
- [voice_ai_agents/insurance_claim_live_agent_team/policies.py](voice_ai_agents/insurance_claim_live_agent_team/policies.py)
- [voice_ai_agents/insurance_claim_live_agent_team/requirements.txt](voice_ai_agents/insurance_claim_live_agent_team/requirements.txt)

</details>



The **Insurance Claim Live Agent Team** is a voice-first First Notice of Loss (FNOL) system. It enables claimants to report insurance claims through natural conversation while an AI team builds a structured claim packet in real time. The system leverages the **Gemini Live API** for low-latency voice-to-voice interaction and the **Google Agent Development Kit (ADK)** to orchestrate a multi-stage claim processing graph.

## System Architecture

The application is split into a real-time voice transport layer and a structured business logic layer.

*   **Voice Transport Layer:** Managed by `server.py` and `app.js`. It handles WebSockets, audio streaming, and session management using `gemini-3.1-flash-live-preview` [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:62-63]().
*   **Business Logic Layer:** Orchestrated by `agent.py`. It uses a `SequentialAgent` graph to normalize, classify, and validate claims [voice_ai_agents/insurance_claim_live_agent_team/agent.py:223-231]().

### Data Flow Overview

The following diagram illustrates the transition from Natural Language Space (the claimant's voice) to Code Entity Space (the ADK graph and structured schemas).

**Figure 1: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Claimant)"
        A["Voice Input / Audio Stream"]
        B["Typed Text Fallback"]
    end

    subgraph "Transport & Orchestration (server.py)"
        C["WebSocket (live_demo/server.py)"]
        D["IntakeSession Class"]
        E["run_claim_workflow()"]
    end

    subgraph "Code Entity Space (agent.py & policies.py)"
        F["SequentialAgent (root_agent)"]
        G["ClaimNarrative (Pydantic Schema)"]
        H["validate_required_claim_fields()"]
        I["build_claim_intake_packet()"]
    end

    A --> C
    B --> C
    C --> D
    D -- "Transcript" --> E
    E --> F
    F -- "Extraction" --> G
    G --> H
    H --> I
    I -- "Markdown Handoff" --> C
```
Sources: [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:54-60](), [voice_ai_agents/insurance_claim_live_agent_team/agent.py:10-14](), [voice_ai_agents/insurance_claim_live_agent_team/README.md:58-74]()

---

## ADK Graph Implementation

The core logic resides in `agent.py`, where the `root_agent` is defined as a `SequentialAgent`. This graph ensures that every time a claimant provides new information, the entire claim state is re-evaluated deterministically.

### Key Components

| Component | Class/Function | Purpose |
| :--- | :--- | :--- |
| **Root Orchestrator** | `root_agent` | A `SequentialAgent` that runs the pipeline of extraction and validation [voice_ai_agents/insurance_claim_live_agent_team/agent.py:223-231](). |
| **LLM Extractor** | `LlmAgent` | Uses `gemini-3-flash-preview` to map raw text to the `ClaimNarrative` schema [voice_ai_agents/insurance_claim_live_agent_team/agent.py:55, 224](). |
| **Deterministic Nodes** | `FunctionNode` | Wraps Python functions to perform rule-based checks (e.g., coverage, fraud) [voice_ai_agents/insurance_claim_live_agent_team/agent.py:146-162](). |
| **State Management** | `InMemorySessionService` | Maintains the claim state across turns [voice_ai_agents/insurance_claim_live_agent_team/agent.py:234](). |

**Figure 2: Sequential Workflow Execution**
```mermaid
sequenceDiagram
    participant S as server.py
    participant R as root_agent (SequentialAgent)
    participant E as LlmAgent (Extraction)
    participant V as FunctionNode (Validation)
    participant P as FinalPacketNode

    S->>R: run_claim_workflow(transcript)
    R->>E: Process raw text
    E-->>R: Update 'normalized_claim'
    R->>V: validate_required_claim_fields()
    V-->>R: Update 'field_validation'
    R->>P: build_claim_intake_packet()
    P-->>S: Return Final Markdown & State
```
Sources: [voice_ai_agents/insurance_claim_live_agent_team/agent.py:146-231](), [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:54-59]()

---

## Insurance Policies and Rules

The system applies domain-specific rules defined in `policies.py`. These rules are deterministic and do not rely on LLM inference for critical decisions like document requirements or safety escalations.

### Deterministic Logic
*   **Document Checklist:** The function `generate_document_checklist` looks up required documents based on the `claim_type` (e.g., `home_water_damage` vs `auto_collision`) [voice_ai_agents/insurance_claim_live_agent_team/policies.py:37-75]().
*   **Safety Gate:** `fraud_signal_and_safety_gate` uses regex patterns to identify urgent safety concerns like "neck pain" or "ambulance" while ignoring negated mentions like "no injuries" [voice_ai_agents/insurance_claim_live_agent_team/policies.py:128-150]().
*   **Field Validation:** `validate_required_claim_fields` checks for the presence of 6 blocking fields: name, policy number, contact, date, location, and description [voice_ai_agents/insurance_claim_live_agent_team/policies.py:77-84]().

Sources: [voice_ai_agents/insurance_claim_live_agent_team/policies.py:1-200]()

---

## Real-Time WebSocket Communication

The `server.py` file implements the FastAPI backend that bridges the browser to the Gemini Live API.

### Session Lifecycle
1.  **Initialization:** The frontend calls `/api/sessions` to create an `IntakeSession` [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:246-258]().
2.  **Voice Stream:** A WebSocket connection at `/ws/intake/{session_id}` handles bi-directional PCM audio [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:284-300]().
3.  **Turn Completion:** When the agent finishes speaking, `server.py` triggers `run_claim_workflow()` to update the structured UI [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:441-450]().

### Audio Handling
The client sends base64 encoded audio chunks. The server utilizes `genai.Client().aio.live.connect` to communicate with Gemini's real-time multimodal endpoint [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:317-320]().

Sources: [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:284-450](), [voice_ai_agents/insurance_claim_live_agent_team/live_demo/app.js:18-31]()

---

## Key Schemas

The system relies on Pydantic models in `schemas.py` to ensure type safety and structured output.

*   **ClaimNarrative:** The primary data structure for extracted facts [voice_ai_agents/insurance_claim_live_agent_team/agent.py:30]().
*   **ClaimIntakePacket:** The final object containing the handoff summary and the generated Markdown for the adjuster [voice_ai_agents/insurance_claim_live_agent_team/agent.py:29]().
*   **FraudSafetyGate:** Contains flags for SIU (Special Investigation Unit) signals and emergency escalations [voice_ai_agents/insurance_claim_live_agent_team/agent.py:34]().

Sources: [voice_ai_agents/insurance_claim_live_agent_team/agent.py:27-52]()

---

# Page: Customer Support and Audio Tour Voice Agents

# Customer Support and Audio Tour Voice Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1/README.md](advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1/README.md)
- [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_chess_agent/README.md](advanced_ai_agents/autonomous_game_playing_agent_apps/ai_chess_agent/README.md)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_teaching_agent_team/README.md](advanced_ai_agents/multi_agent_apps/agent_teams/ai_teaching_agent_team/README.md)
- [always_on_agents/release_radar_agent/README.md](always_on_agents/release_radar_agent/README.md)
- [always_on_agents/release_radar_agent/__init__.py](always_on_agents/release_radar_agent/__init__.py)
- [always_on_agents/release_radar_agent/agent.py](always_on_agents/release_radar_agent/agent.py)
- [always_on_agents/release_radar_agent/delivery.py](always_on_agents/release_radar_agent/delivery.py)
- [always_on_agents/release_radar_agent/radar.py](always_on_agents/release_radar_agent/radar.py)
- [always_on_agents/release_radar_agent/ranker.py](always_on_agents/release_radar_agent/ranker.py)
- [always_on_agents/release_radar_agent/requirements.txt](always_on_agents/release_radar_agent/requirements.txt)
- [always_on_agents/release_radar_agent/scheduler_api.py](always_on_agents/release_radar_agent/scheduler_api.py)
- [always_on_agents/release_radar_agent/tests/eval/eval_config.yaml](always_on_agents/release_radar_agent/tests/eval/eval_config.yaml)
- [always_on_agents/release_radar_agent/tests/unit/test_radar.py](always_on_agents/release_radar_agent/tests/unit/test_radar.py)
- [starter_ai_agents/ai_breakup_recovery_agent/README.md](starter_ai_agents/ai_breakup_recovery_agent/README.md)
- [starter_ai_agents/ai_breakup_recovery_agent/ai_breakup_recovery_agent.py](starter_ai_agents/ai_breakup_recovery_agent/ai_breakup_recovery_agent.py)
- [starter_ai_agents/ai_breakup_recovery_agent/requirements.txt](starter_ai_agents/ai_breakup_recovery_agent/requirements.txt)
- [starter_ai_agents/ai_data_visualisation_agent/README.md](starter_ai_agents/ai_data_visualisation_agent/README.md)
- [starter_ai_agents/ai_startup_trend_analysis_agent/README.md](starter_ai_agents/ai_startup_trend_analysis_agent/README.md)
- [voice_ai_agents/ai_audio_tour_agent/README.md](voice_ai_agents/ai_audio_tour_agent/README.md)
- [voice_ai_agents/customer_support_voice_agent/README.md](voice_ai_agents/customer_support_voice_agent/README.md)
- [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py](voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py)
- [voice_ai_agents/voice_rag_openaisdk/rag_voice.py](voice_ai_agents/voice_rag_openaisdk/rag_voice.py)
- [voice_ai_agents/voice_rag_openaisdk/requirements.txt](voice_ai_agents/voice_rag_openaisdk/requirements.txt)

</details>



This page documents the implementation of voice-enabled AI agents that utilize the OpenAI Realtime API, Text-to-Speech (TTS) capabilities, and Retrieval-Augmented Generation (RAG) to provide interactive audio experiences. These systems bridge the gap between static documentation and conversational voice interfaces.

## 1. Customer Support Voice Agent

The Customer Support Voice Agent is a sophisticated pipeline that crawls documentation, indexes it into a vector database, and provides voice-powered responses using a multi-agent team architecture [voice_ai_agents/customer_support_voice_agent/README.md:6-19]().

### System Architecture and Data Flow

The application follows a linear pipeline:
1.  **Ingestion**: Crawls URLs using `FirecrawlApp` [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:150-164]().
2.  **Indexing**: Generates embeddings via `TextEmbedding` and stores them in `QdrantClient` [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:133-147]().
3.  **Retrieval & Generation**: A `processor_agent` retrieves context to answer queries [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:236-250]().
4.  **Audio Synthesis**: A `tts_agent` converts the text response into audio [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:252-270]().

### Code Entity Space Mapping

The following diagram maps the high-level voice pipeline to specific classes and functions in the codebase.

**Customer Support Voice Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Voice/Text Query"]
        VoiceResponse["Audio Playback"]
    end

    subgraph "Code Entity Space: customer_support_voice_agent.py"
        UI["Streamlit UI"]
        QA["process_query()"]
        Search["search_docs()"]
        Crawl["crawl_documentation()"]
    end

    subgraph "Storage & Processing"
        Qdrant["Qdrant Vector DB"]
        FC["Firecrawl API"]
        OAI["OpenAI TTS/GPT-4o"]
    end

    UserQuery --> UI
    UI --> QA
    QA --> Search
    Search --> Qdrant
    Crawl --> FC
    FC --> Qdrant
    QA --> OAI
    OAI --> VoiceResponse
```
Sources: [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:41-131](), [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:218-285]()

### Key Implementation Details

| Component | Entity | Role |
| :--- | :--- | :--- |
| **Crawler** | `FirecrawlApp` | Scrapes documentation into Markdown/HTML formats [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:150-164](). |
| **Vector DB** | `QdrantClient` | Manages semantic search collections with Cosine distance [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:133-147](). |
| **Processor Agent** | `Agent` | Formats the retrieved documentation into a conversational response [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:202-211](). |
| **TTS Agent** | `Agent` | Handles the `AsyncOpenAI` audio generation with specific voice profiles like `coral` or `shimmer` [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:252-270](). |

Sources: [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:133-211]()

## 2. AI Audio Tour Agent

The Audio Tour Agent leverages similar voice patterns but focuses on location-based or exhibit-based storytelling. It uses RAG to ensure that the "tour guide" stays grounded in the specific facts of the tour location.

### Voice RAG Implementation Pattern

The core logic for RAG-augmented voice resides in `rag_voice.py`. Unlike standard text RAG, the voice RAG pattern must account for the latency of the TTS step.

**Voice RAG Execution Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant R as rag_voice.py
    participant V as Qdrant Vector Store
    participant LLM as OpenAI GPT-4o
    participant TTS as OpenAI Audio API

    U->>R: Input Question
    R->>V: Vector Search (Query Embedding)
    V-->>R: Relevant Context Chunks
    R->>LLM: Augmented Prompt (Context + Question)
    LLM-->>R: Text Response
    R->>TTS: text_to_speech_conversion()
    TTS-->>R: Audio Stream/File
    R->>U: Play Audio Response
```
Sources: [voice_ai_agents/voice_rag_openaisdk/rag_voice.py:1-50](), [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:218-285]()

### Audio Processing Functions

The system manages temporary audio files to ensure a smooth user experience in the Streamlit interface:
- **`generate_audio()`**: Uses the OpenAI `audio.speech.create` method to generate high-fidelity MP3 files [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:252-270]().
- **`tempfile.NamedTemporaryFile`**: Used to store audio snippets before playback to prevent disk clutter [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:273-280]().

## 3. Configuration and Voice Profiles

The applications support a wide range of OpenAI TTS voices, allowing developers to customize the "personality" of the agent [voice_ai_agents/customer_support_voice_agent/README.md:18-19]().

### Available Voice Profiles
The `selected_voice` parameter in the `st.session_state` allows switching between:
- **Neutral/Professional**: `alloy`, `ash`, `ballad`
- **Warm/Engaging**: `coral`, `sage`, `shimmer`
- **Deep/Authoritative**: `onyx`, `echo`

Sources: [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:76-82](), [voice_ai_agents/customer_support_voice_agent/README.md:18-19]()

## 4. Technical Comparison

| Feature | Customer Support Agent | Audio Tour Agent |
| :--- | :--- | :--- |
| **Orchestration** | `agents.Runner` | OpenAI SDK Direct |
| **Context Source** | Web Crawling (Firecrawl) | Local Documents/Knowledge Base |
| **Vector DB** | Qdrant | Qdrant |
| **Model** | GPT-4o | GPT-4o-mini / GPT-4o |
| **Primary Goal** | Problem Solving | Narrative Storytelling |

Sources: [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py:9-10](), [voice_ai_agents/voice_rag_openaisdk/rag_voice.py:1-20]()

---

# Page: Always-On Agents

# Always-On Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [always_on_agents/always_on_hn_briefing_agent/README.md](always_on_agents/always_on_hn_briefing_agent/README.md)
- [always_on_agents/always_on_hn_briefing_agent/__init__.py](always_on_agents/always_on_hn_briefing_agent/__init__.py)
- [always_on_agents/always_on_hn_briefing_agent/agent.py](always_on_agents/always_on_hn_briefing_agent/agent.py)
- [always_on_agents/always_on_hn_briefing_agent/assets/always-on-hn-briefing-agent.png](always_on_agents/always_on_hn_briefing_agent/assets/always-on-hn-briefing-agent.png)
- [always_on_agents/always_on_hn_briefing_agent/delivery.py](always_on_agents/always_on_hn_briefing_agent/delivery.py)
- [always_on_agents/always_on_hn_briefing_agent/requirements.txt](always_on_agents/always_on_hn_briefing_agent/requirements.txt)
- [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py](always_on_agents/always_on_hn_briefing_agent/scheduler_api.py)
- [always_on_agents/always_on_hn_briefing_agent/scout.py](always_on_agents/always_on_hn_briefing_agent/scout.py)
- [always_on_agents/always_on_hn_briefing_agent/tests/eval/eval_config.yaml](always_on_agents/always_on_hn_briefing_agent/tests/eval/eval_config.yaml)
- [always_on_agents/always_on_hn_briefing_agent/tests/unit/test_scheduler_api.py](always_on_agents/always_on_hn_briefing_agent/tests/unit/test_scheduler_api.py)
- [always_on_agents/release_radar_agent/README.md](always_on_agents/release_radar_agent/README.md)
- [always_on_agents/release_radar_agent/__init__.py](always_on_agents/release_radar_agent/__init__.py)
- [always_on_agents/release_radar_agent/agent.py](always_on_agents/release_radar_agent/agent.py)
- [always_on_agents/release_radar_agent/delivery.py](always_on_agents/release_radar_agent/delivery.py)
- [always_on_agents/release_radar_agent/radar.py](always_on_agents/release_radar_agent/radar.py)
- [always_on_agents/release_radar_agent/ranker.py](always_on_agents/release_radar_agent/ranker.py)
- [always_on_agents/release_radar_agent/requirements.txt](always_on_agents/release_radar_agent/requirements.txt)
- [always_on_agents/release_radar_agent/scheduler_api.py](always_on_agents/release_radar_agent/scheduler_api.py)
- [always_on_agents/release_radar_agent/tests/eval/eval_config.yaml](always_on_agents/release_radar_agent/tests/eval/eval_config.yaml)
- [always_on_agents/release_radar_agent/tests/unit/test_radar.py](always_on_agents/release_radar_agent/tests/unit/test_radar.py)
- [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py](voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py)

</details>



Always-On Agents are background-running, scheduled systems designed to operate continuously without direct user intervention. Unlike interactive chat agents, these systems are typically triggered by time-based events (cron jobs) or external signals to perform repetitive monitoring, analysis, and delivery tasks.

In this codebase, always-on agents are implemented using the **Google Agent Development Kit (ADK)** for their core logic and **FastAPI** to provide HTTP and Pub/Sub hooks for cloud-native scheduling.

## Core Architecture

The always-on agents follow a standardized "Scout and Deliver" pattern. They scan external data sources (GitHub, Hacker News), rank the findings based on engineering relevance, and deliver structured briefs via email or webhooks.

### Always-On Agent Execution Flow
The following diagram illustrates how the scheduler interacts with the code entities to produce a briefing.

"Always-On Agent Workflow"
```mermaid
graph TD
    subgraph "External Triggers"
        A["Cloud Scheduler"] -- "HTTP POST" --> B["scheduler_api.py"]
        C["Pub/Sub Push"] -- "JSON Envelope" --> B
    end

    subgraph "Logic Layer"
        B --> D["run_scheduled_scout / run_scheduled_radar"]
        D --> E["Scout/Radar Logic"]
        E --> F["Ranker/Signal Processing"]
    end

    subgraph "Delivery Layer"
        F --> G["delivery.py"]
        G --> H["Gmail API"]
        G --> I["Webhook (Slack/Jira/etc)"]
    end

    style B stroke-width:2px
    style D stroke-width:2px
```
Sources: [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:102-116](), [always_on_agents/release_radar_agent/scheduler_api.py:109-122]()

## Key Implementations

The repository currently features two primary always-on implementations focused on engineering intelligence.

### Hacker News Briefing Agent
The **Hacker News Briefing Agent** (AgentScout) monitors Hacker News for high-signal stories specifically related to AI agents, MCP, and LLM applications. It uses a ranking algorithm to score stories by relevance, points, and comments, filtering out noise to provide a concise daily summary.

- **Endpoints**: Provides `/agent-scout/trigger` and `/agent-scout/pubsub` for integration with automated schedulers [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:93-116]().
- **Delivery**: Supports multipart email (Text/HTML) via Gmail OAuth or JSON payloads to custom webhooks [always_on_agents/always_on_hn_briefing_agent/delivery.py:24-48]().

For details, see [Hacker News Briefing Agent](#6.1).

### Release Radar Agent
The **Release Radar Agent** is a dependency monitoring system that tracks GitHub releases for libraries defined in `requirements.txt` or `package.json`. It focuses on "Impact Ranking," highlighting breaking changes, security fixes, and major upgrades while ignoring routine patch noise.

- **Manifest Parsing**: Automatically extracts dependency names and versions from standard manifest files [always_on_agents/release_radar_agent/radar.py:128-138]().
- **Signal Filtering**: Uses a ranker to classify release notes into categories like `breaking change`, `security fix`, or `major version` [always_on_agents/release_radar_agent/delivery.py:93-118]().

For details, see [Release Radar Agent](#6.2).

## Implementation Patterns

### Scheduler API Integration
Both agents utilize a `scheduler_api.py` file that exposes a FastAPI `app`. This allows the agents to be deployed as lightweight containers (e.g., on Google Cloud Run) and triggered via simple HTTP requests.

| Feature | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Dry Run Guard** | `dry_run` flag | Prevents accidental delivery during testing [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:51-64]() |
| **Pub/Sub Support** | `pubsub_trigger` | Decodes base64 envelopes from message queues [always_on_agents/release_radar_agent/scheduler_api.py:109-122]() |
| **Delivery Logic** | `send_brief` | Handles provider selection (Gmail vs Webhook) [always_on_agents/always_on_hn_briefing_agent/delivery.py:24-48]() |

### Data Flow: From Code to Delivery
This diagram maps the internal Python classes and functions to the delivery output.

"Natural Language to Code Mapping"
```mermaid
graph LR
    subgraph "Code Entity Space"
        DP["Dependency (Class)"]
        RC["ReleaseCandidate (Class)"]
        RB["render_brief (Function)"]
        SG["send_gmail (Function)"]
    end

    subgraph "Natural Language Space"
        M["'requirements.txt'"] -- "parsed into" --> DP
        GR["'GitHub Release'"] -- "mapped to" --> RC
        RC -- "formatted by" --> RB
        RB -- "emailed via" --> SG
        SG -- "Subject:" --> SBJ["'Release Radar Briefing'"]
    end
```
Sources: [always_on_agents/release_radar_agent/radar.py:36-58](), [always_on_agents/release_radar_agent/delivery.py:58-71](), [always_on_agents/release_radar_agent/delivery.py:201-212]()

Sources:
- [always_on_agents/always_on_hn_briefing_agent/README.md:1-27]()
- [always_on_agents/release_radar_agent/README.md:1-27]()
- [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:23-50]()
- [always_on_agents/release_radar_agent/radar.py:16-28]()

---

# Page: Hacker News Briefing Agent

# Hacker News Briefing Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [always_on_agents/always_on_hn_briefing_agent/README.md](always_on_agents/always_on_hn_briefing_agent/README.md)
- [always_on_agents/always_on_hn_briefing_agent/__init__.py](always_on_agents/always_on_hn_briefing_agent/__init__.py)
- [always_on_agents/always_on_hn_briefing_agent/agent.py](always_on_agents/always_on_hn_briefing_agent/agent.py)
- [always_on_agents/always_on_hn_briefing_agent/assets/always-on-hn-briefing-agent.png](always_on_agents/always_on_hn_briefing_agent/assets/always-on-hn-briefing-agent.png)
- [always_on_agents/always_on_hn_briefing_agent/delivery.py](always_on_agents/always_on_hn_briefing_agent/delivery.py)
- [always_on_agents/always_on_hn_briefing_agent/requirements.txt](always_on_agents/always_on_hn_briefing_agent/requirements.txt)
- [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py](always_on_agents/always_on_hn_briefing_agent/scheduler_api.py)
- [always_on_agents/always_on_hn_briefing_agent/scout.py](always_on_agents/always_on_hn_briefing_agent/scout.py)
- [always_on_agents/always_on_hn_briefing_agent/tests/eval/eval_config.yaml](always_on_agents/always_on_hn_briefing_agent/tests/eval/eval_config.yaml)
- [always_on_agents/always_on_hn_briefing_agent/tests/unit/test_scheduler_api.py](always_on_agents/always_on_hn_briefing_agent/tests/unit/test_scheduler_api.py)

</details>



The **Hacker News Briefing Agent** (AgentScout) is an "always-on" background service built with the **Google Agent Development Kit (ADK)** [always_on_agents/always_on_hn_briefing_agent/README.md:1-3](). It is designed to monitor Hacker News (HN) for high-signal stories related to AI agents, Model Context Protocol (MCP), and LLM application development [always_on_agents/always_on_hn_briefing_agent/README.md:9-13](). The system supports both interactive usage via ADK Web and scheduled execution via a FastAPI-based scheduler API for delivery through Gmail or webhooks [always_on_agents/always_on_hn_briefing_agent/README.md:44-75]().

## System Architecture

The agent operates as a pipeline that transitions from raw web data to ranked engineering briefs. It utilizes a `LlmAgent` to provide a natural language interface for manual requests while exposing a specialized `scheduler_api` for automated triggers [always_on_agents/always_on_hn_briefing_agent/agent.py:23-46]().

### Code Entity Space to Natural Language Space

The following diagram maps the technical implementation details to the logical stages of the briefing process.

**Briefing Agent Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Give me today's brief'"]
        BriefOutput["Daily Engineering Brief"]
    end

    subgraph "Code Entity Space"
        root_agent["root_agent (LlmAgent)"]
        preview_func["preview_agent_builder_brief()"]
        run_ambient["run_ambient_scout()"]
        HNParser["HNFrontPageParser (HTMLParser)"]
        Delivery["send_brief()"]
    end

    UserPrompt --> root_agent
    root_agent -- "calls" --> preview_func
    preview_func -- "wraps" --> run_ambient
    run_ambient -- "scrapes via" --> HNParser
    run_ambient -- "returns" --> BriefOutput
    
    subgraph "Scheduler Path"
        Trigger["/agent-scout/trigger"]
        PubSub["/agent-scout/pubsub"]
    end
    
    Trigger --> run_ambient
    PubSub --> run_ambient
    run_ambient --> Delivery
```
**Sources:** [always_on_agents/always_on_hn_briefing_agent/agent.py:23-46](), [always_on_agents/always_on_hn_briefing_agent/scout.py:68-81](), [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:93-116]()

## Briefing Pipeline

The core logic resides in `scout.py`, which handles data ingestion, filtering, and ranking.

### 1. Ingestion and Parsing
The system uses `HNFrontPageParser`, a custom `HTMLParser` implementation, to scrape the Hacker News front page without external heavy dependencies [always_on_agents/always_on_hn_briefing_agent/scout.py:68-81](). It extracts story IDs, titles, URLs, points, and comment counts [always_on_agents/always_on_hn_briefing_agent/scout.py:102-132]().

### 2. Signal Ranking
Stories are filtered using `AGENT_KEYWORDS` (e.g., "mcp", "agentic", "orchestration") and "noise" words are removed [always_on_agents/always_on_hn_briefing_agent/scout.py:23-38](). The `_score_story` function calculates a relevance score based on:
*   **Keyword Hits**: 16 points per match [always_on_agents/always_on_hn_briefing_agent/scout.py:164]().
*   **Discussion Density**: Up to 50 points based on comment count [always_on_agents/always_on_hn_briefing_agent/scout.py:165]().
*   **Popularity**: Up to 50 points based on story points [always_on_agents/always_on_hn_briefing_agent/scout.py:166]().
*   **Freshness**: Bonus based on front-page rank position [always_on_agents/always_on_hn_briefing_agent/scout.py:167]().

### 3. Data Flow Diagram
This diagram illustrates the internal data transformation from a raw HTTP request to a delivered brief.

**Data Flow Architecture**
```mermaid
flowchart LR
    Request["Scheduler Payload"] --> API["scheduler_api.py:run_scheduled_scout"]
    API --> Scout["scout.py:run_ambient_scout"]
    
    subgraph "Processing"
        Scout --> Fetch["HN Fetch/Sample"]
        Fetch --> Parse["HNFrontPageParser"]
        Parse --> Score["_score_story"]
        Score --> Render["Brief (Dataclass)"]
    end
    
    Render --> DeliveryLogic{"dry_run == false?"}
    DeliveryLogic -- "Yes" --> Delivery["delivery.py:send_brief"]
    DeliveryLogic -- "No" --> Return["Return JSON to Caller"]
    
    Delivery --> Gmail["Gmail API"]
    Delivery --> Webhook["Webhook POST"]
```
**Sources:** [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:51-80](), [always_on_agents/always_on_hn_briefing_agent/scout.py:163-168](), [always_on_agents/always_on_hn_briefing_agent/delivery.py:24-49]()

## Scheduler API

The `scheduler_api.py` file exposes a FastAPI application designed for integration with **Cloud Scheduler** or **Google Cloud Pub/Sub** [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:23-26]().

### Endpoints
| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/agent-scout/dry-run` | GET | Returns a preview of the brief without triggering delivery [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:88-90](). |
| `/agent-scout/trigger` | POST | Standard HTTP trigger for scheduled runs [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:93-99](). |
| `/agent-scout/pubsub` | POST | Decodes base64-encoded Pub/Sub messages from Cloud Scheduler [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:102-116](). |

### Configuration and Delivery
Delivery is opt-in and controlled via environment variables. The `send_brief` function determines the provider based on `AGENTSCOUT_DELIVERY` or available configuration [always_on_agents/always_on_hn_briefing_agent/delivery.py:24-49]().

*   **Gmail**: Requires OAuth2 credentials including `CLIENT_ID`, `CLIENT_SECRET`, and `REFRESH_TOKEN` [always_on_agents/always_on_hn_briefing_agent/delivery.py:15-21](). It sends a multipart message with both text and HTML versions [always_on_agents/always_on_hn_briefing_agent/delivery.py:93-98]().
*   **Webhook**: Sends a JSON payload containing the subject, text, HTML, and raw story data to `AGENTSCOUT_WEBHOOK_URL` [always_on_agents/always_on_hn_briefing_agent/delivery.py:156-163]().

**Sources:** [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:1-117](), [always_on_agents/always_on_hn_briefing_agent/delivery.py:1-203]()

## Testing and Evaluation
The codebase includes unit tests for the scheduler API and an evaluation configuration for the ADK agent.
*   **Unit Tests**: `test_scheduler_api.py` validates payload decoding, dry-run defaults, and missing configuration handling [always_on_agents/always_on_hn_briefing_agent/tests/unit/test_scheduler_api.py:1-87]().
*   **Agent Eval**: `eval_config.yaml` defines test cases to ensure the LLM correctly calls `preview_agent_builder_brief` and avoids making false claims about sending emails when in interactive mode [always_on_agents/always_on_hn_briefing_agent/tests/eval/eval_config.yaml:1-21]().

**Sources:** [always_on_agents/always_on_hn_briefing_agent/tests/unit/test_scheduler_api.py:1-87](), [always_on_agents/always_on_hn_briefing_agent/tests/eval/eval_config.yaml:1-21]()

---

# Page: Release Radar Agent

# Release Radar Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [always_on_agents/release_radar_agent/README.md](always_on_agents/release_radar_agent/README.md)
- [always_on_agents/release_radar_agent/__init__.py](always_on_agents/release_radar_agent/__init__.py)
- [always_on_agents/release_radar_agent/agent.py](always_on_agents/release_radar_agent/agent.py)
- [always_on_agents/release_radar_agent/delivery.py](always_on_agents/release_radar_agent/delivery.py)
- [always_on_agents/release_radar_agent/radar.py](always_on_agents/release_radar_agent/radar.py)
- [always_on_agents/release_radar_agent/ranker.py](always_on_agents/release_radar_agent/ranker.py)
- [always_on_agents/release_radar_agent/requirements.txt](always_on_agents/release_radar_agent/requirements.txt)
- [always_on_agents/release_radar_agent/scheduler_api.py](always_on_agents/release_radar_agent/scheduler_api.py)
- [always_on_agents/release_radar_agent/tests/eval/eval_config.yaml](always_on_agents/release_radar_agent/tests/eval/eval_config.yaml)
- [always_on_agents/release_radar_agent/tests/unit/test_radar.py](always_on_agents/release_radar_agent/tests/unit/test_radar.py)
- [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py](voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py)

</details>



The **Release Radar Agent** is an "always-on" dependency monitoring system designed to audit software manifests (`requirements.txt` or `package.json`) and alert developers to high-impact changes. Unlike standard dependency bots that notify on every patch, Release Radar uses a signal-based ranking system to surface only breaking changes, security fixes, deprecations, and major version upgrades while filtering out routine maintenance noise [always_on_agents/release_radar_agent/README.md:1-5]().

## System Overview

The agent operates in two primary modes:
1.  **Interactive Mode**: Powered by the Google Agent Development Kit (ADK), allowing users to query dependency status via natural language [always_on_agents/release_radar_agent/agent.py:28-52]().
2.  **Scheduled Service**: A FastAPI-based service that can be triggered by Cloud Scheduler or Pub/Sub to deliver periodic briefs via Gmail or Webhooks [always_on_agents/release_radar_agent/scheduler_api.py:25-28]().

### Data Flow and Code Architecture

The following diagram illustrates the transition from the "Natural Language Space" (user intent) to the "Code Entity Space" (execution logic).

**Intent to Execution Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Give me today's dependency brief'"]
        ScheduleIntent["Scheduled Cron Trigger"]
    end

    subgraph "Code Entity Space"
        direction LR
        LlmAgent["LlmAgent (agent.py)"]
        SchedulerAPI["scheduler_api.py"]
        RadarCore["run_release_radar (radar.py)"]
        Ranker["rank_releases (ranker.py)"]
        Delivery["send_brief (delivery.py)"]
    end

    UserIntent -->|calls tool| LlmAgent
    LlmAgent -->|invokes| RadarCore
    ScheduleIntent -->|POST /trigger| SchedulerAPI
    SchedulerAPI -->|invokes| RadarCore
    RadarCore --> Ranker
    RadarCore --> Delivery
```
Sources: [always_on_agents/release_radar_agent/agent.py:28-52](), [always_on_agents/release_radar_agent/scheduler_api.py:100-106](), [always_on_agents/release_radar_agent/radar.py:211-225]()

## Core Components

### 1. Manifest Parsing and GitHub Integration
The agent identifies dependencies by parsing `requirements.txt` for Python projects or `package.json` for Node.js projects. It extracts the current version and attempts to resolve the corresponding GitHub repository [always_on_agents/release_radar_agent/radar.py:128-139]().

*   **`parse_manifest(path)`**: Detects file type and routes to `_parse_requirements` or `_parse_package_json` [always_on_agents/release_radar_agent/radar.py:128-139]().
*   **`KNOWN_GITHUB_REPOS`**: A hardcoded map for common libraries like `pydantic`, `fastapi`, and `langchain` to ensure high-accuracy repository matching [always_on_agents/release_radar_agent/radar.py:16-28]().

### 2. Signal-Based Ranking
The `ranker.py` module is the intelligence core. It classifies release notes by searching for specific "signal terms" [always_on_agents/release_radar_agent/ranker.py:14-31]().

| Signal | Score | Keywords |
| :--- | :--- | :--- |
| **Security Fix** | 100 | "vulnerability", "cve-", "security advisory" |
| **Breaking Change** | 90 | "breaking:", "migration required", "backward compatible" |
| **Yanked Release** | 85 | "yanked", "withdrawn", "do not use" |
| **Major Version** | 70 | (Calculated via semantic versioning delta) |
| **Deprecation** | 60 | "deprecated", "will be removed" |

Sources: [always_on_agents/release_radar_agent/ranker.py:14-39]()

### 3. Execution Pipeline
The `run_release_radar` function orchestrates the full lifecycle of a brief generation [always_on_agents/release_radar_agent/radar.py:211-253]().

**Pipeline Logic**
```mermaid
sequenceDiagram
    participant S as Scheduler/Agent
    participant R as radar.py
    participant G as GitHub API
    participant RK as ranker.py
    participant D as delivery.py

    S->>R: run_release_radar(live=True)
    R->>R: parse_manifest()
    R->>G: fetch_recent_releases(repo)
    G-->>R: List[ReleaseData]
    R->>RK: rank_releases(candidates)
    Note over RK: Filter routine patches<br/>Score by SIGNAL_TERMS
    RK-->>R: List[RankedRelease]
    R->>D: render_brief(releases)
    D-->>S: Brief (Text/HTML)
```
Sources: [always_on_agents/release_radar_agent/radar.py:211-253](), [always_on_agents/release_radar_agent/ranker.py:108-124](), [always_on_agents/release_radar_agent/delivery.py:58-66]()

## Scheduled Delivery

The `scheduler_api.py` provides endpoints for automated execution. It supports a `dry_run` mode by default to prevent accidental spam [always_on_agents/release_radar_agent/scheduler_api.py:53-78]().

### Delivery Providers
The system supports two primary delivery methods, controlled by environment variables:
*   **Gmail**: Uses Google OAuth2 and the Gmail API. Requires `RELEASE_RADAR_GMAIL_REFRESH_TOKEN` [always_on_agents/release_radar_agent/delivery.py:182-198]().
*   **Webhook**: Sends a JSON payload containing the rendered brief to a configured URL [always_on_agents/release_radar_agent/delivery.py:228-243]().

### API Endpoints
*   `GET /release-radar/dry-run`: Previews the brief without sending it [always_on_agents/release_radar_agent/scheduler_api.py:86-97]().
*   `POST /release-radar/trigger`: Standard trigger for scheduled tasks [always_on_agents/release_radar_agent/scheduler_api.py:100-106]().
*   `POST /release-radar/pubsub`: Specialized hook for Google Cloud Pub/Sub push envelopes [always_on_agents/release_radar_agent/scheduler_api.py:109-122]().

Sources: [always_on_agents/release_radar_agent/scheduler_api.py:81-122](), [always_on_agents/release_radar_agent/delivery.py:159-180]()

## Configuration and Setup

The agent relies on environment variables for its "always-on" behavior:

| Variable | Description |
| :--- | :--- |
| `RELEASE_RADAR_MANIFEST` | Absolute path to the dependency file to monitor [always_on_agents/release_radar_agent/README.md:63](). |
| `RELEASE_RADAR_LIVE_GITHUB` | Set to `true` to fetch real data from GitHub [always_on_agents/release_radar_agent/README.md:64](). |
| `RELEASE_RADAR_DELIVERY` | Set to `gmail` or `webhook` [always_on_agents/release_radar_agent/README.md:106](). |
| `RELEASE_RADAR_GITHUB_TOKEN` | Optional token to avoid GitHub API rate limits [always_on_agents/release_radar_agent/README.md:65](). |

Sources: [always_on_agents/release_radar_agent/README.md:60-122]()

---

# Page: Generative UI Agents

# Generative UI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generative_ui_agents/ai-dashboard-canvas-agent/README.md](generative_ui_agents/ai-dashboard-canvas-agent/README.md)
- [generative_ui_agents/ai-dashboard-canvas-agent/agent/agent.py](generative_ui_agents/ai-dashboard-canvas-agent/agent/agent.py)
- [generative_ui_agents/ai-dashboard-canvas-agent/package.json](generative_ui_agents/ai-dashboard-canvas-agent/package.json)
- [generative_ui_agents/ai-dashboard-canvas-agent/pnpm-lock.yaml](generative_ui_agents/ai-dashboard-canvas-agent/pnpm-lock.yaml)
- [generative_ui_agents/ai-dashboard-canvas-agent/src/components/chat/layout/user-message.tsx](generative_ui_agents/ai-dashboard-canvas-agent/src/components/chat/layout/user-message.tsx)
- [generative_ui_agents/ai-deep-research-agent/README.md](generative_ui_agents/ai-deep-research-agent/README.md)
- [generative_ui_agents/ai-deep-research-agent/agent/agent.py](generative_ui_agents/ai-deep-research-agent/agent/agent.py)
- [generative_ui_agents/ai-deep-research-agent/agent/tools.py](generative_ui_agents/ai-deep-research-agent/agent/tools.py)
- [generative_ui_agents/ai-financial-coach-agent/README.md](generative_ui_agents/ai-financial-coach-agent/README.md)
- [generative_ui_agents/ai-financial-coach-agent/agent/main.py](generative_ui_agents/ai-financial-coach-agent/agent/main.py)
- [generative_ui_agents/ai-mcp-app-builder/.env.example](generative_ui_agents/ai-mcp-app-builder/.env.example)
- [generative_ui_agents/ai-mcp-app-builder/README.md](generative_ui_agents/ai-mcp-app-builder/README.md)
- [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/copilotkit/route.ts](generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/copilotkit/route.ts)
- [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts](generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts)
- [generative_ui_agents/ai-mcp-app-builder/render.yaml](generative_ui_agents/ai-mcp-app-builder/render.yaml)
- [generative_ui_agents/ai-shadcn-component-generator/README.md](generative_ui_agents/ai-shadcn-component-generator/README.md)
- [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py](generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py)
- [generative_ui_agents/generative-ui-starter-project/README.md](generative_ui_agents/generative-ui-starter-project/README.md)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/README.md](generative_ui_agents/mcp-apps-generative-ui-showcase/README.md)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/package.json](generative_ui_agents/mcp-apps-generative-ui-showcase/package.json)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/pnpm-lock.yaml](generative_ui_agents/mcp-apps-generative-ui-showcase/pnpm-lock.yaml)

</details>



Generative UI Agents represent a shift from plain-text LLM interactions to interactive, component-based user interfaces. These agents leverage frameworks like **CopilotKit**, **AG-UI**, and **Google ADK** to render live charts, dashboards, and even entire sandboxed applications directly within the user's workspace.

## High-Level Architecture

Generative UI applications in this repository typically follow a multi-tier architecture where the agent orchestrates UI state and tool execution, while the frontend dynamically mounts components based on agent instructions.

### Natural Language to UI Execution Space

The following diagram illustrates how natural language intents are translated into specific code entities and UI components across the stack.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Create a tech portfolio'"]
    end

    subgraph "Agent Logic (Python/TypeScript)"
        Agent["MastraAgent / LangGraphAgent"]
        ToolCall["tools/call: create-portfolio"]
        UIResource["_meta['ui/resourceUri']"]
    end

    subgraph "UI Rendering (React/Next.js)"
        CK_Runtime["CopilotRuntime"]
        AG_UI["AG-UI Protocol"]
        Iframe["Sandboxed Iframe (MCP App)"]
        Shadcn["Shadcn/UI Components"]
    end

    UserIntent --> Agent
    Agent --> ToolCall
    ToolCall --> UIResource
    UIResource --> CK_Runtime
    CK_Runtime --> AG_UI
    AG_UI --> Iframe
    AG_UI --> Shadcn
```
**Sources:** [generative_ui_agents/mcp-apps-generative-ui-showcase/README.md:59-75](), [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts:84-98]()

## Core Implementation Patterns

### 1. Canvas-Based Collaboration
Unlike standard chatbots, these agents often operate on a persistent **Canvas**. The agent treats UI elements (KPIs, charts, panels) as addressable artifacts that it can place, update, and rearrange across multiple conversation turns.

*   **Frameworks:** Google ADK, CopilotKit, AG-UI.
*   **Key Concept:** The agent writes into a sidecar workspace rather than just streaming text.
*   **For details, see [Dashboard Canvas and Financial Coach Agents](#7.1).**

### 2. Runtime App Generation
A more advanced pattern involves the agent authoring entire applications at runtime. The system provisions a sandbox (e.g., E2B) to host a new MCP (Model Context Protocol) server generated by the agent, which then renders as a functional UI.

*   **Technologies:** E2B Sandboxes, Mastra, `mcp-use-server`.
*   **Key Concept:** The "component" emitted by the agent is a complete, sandboxed application.
*   **For details, see [MCP App Builder and Shadcn Component Generator](#7.2).**

### 3. Shared Agent State
In these implementations, the UI state (such as a Kanban board or a research filesystem) is hosted within the agent's memory (e.g., LangGraph state) and synchronized bidirectionally with the React frontend using hooks like `useAgent()`.

*   **Technologies:** LangGraph, CopilotKit `useAgent()`, A2UI.
*   **Key Concept:** Bidirectional state sync ensures the user and the agent are working on the same data structures.
*   **For details, see [Generative UI Starter and Deep Research Agent](#7.3).**

## System Entity Mapping

This diagram maps system-level concepts to the specific code implementations found in the `generative_ui_agents` directory.

```mermaid
graph LR
    subgraph "Code Entity Space"
        direction LR
        subgraph "Backend Agents"
            ADK["Google ADK Agent"]
            LG["LangGraph Agent"]
            MA["Mastra Agent"]
        end

        subgraph "Middleware & Runtime"
            CKR["CopilotRuntime"]
            AGUIM["AG-UI Middleware"]
            E2B["E2B Sandbox"]
        end

        subgraph "Frontend Components"
            A2UI["A2UI Declarative UI"]
            Shad["Shadcn Primitives"]
            MCP_App["MCP UI Resource"]
        end
    end

    ADK -- "streams to" --> CKR
    LG -- "uses" --> AGUIM
    MA -- "provisions" --> E2B
    CKR -- "renders" --> A2UI
    AGUIM -- "mounts" --> Shad
    E2B -- "serves" --> MCP_App
```
**Sources:** [generative_ui_agents/ai-dashboard-canvas-agent/README.md:7-9](), [generative_ui_agents/ai-deep-research-agent/README.md:62-78](), [generative_ui_agents/ai-mcp-app-builder/README.md:3-7](), [generative_ui_agents/generative-ui-starter-project/README.md:95-100]()

## Project Categories

| Category | Key Implementations | Primary Stack |
| :--- | :--- | :--- |
| **Persistent Workspaces** | AI Dashboard Canvas, Financial Coach | Google ADK, CopilotKit, Next.js |
| **On-the-Fly Apps** | AI MCP App Builder, Shadcn Generator | E2B, Mastra, LangGraph, Shadcn/UI |
| **Stateful Collaboration** | Generative UI Starter, Deep Research | LangGraph, Tavily, A2UI |

---

### Sub-Pages
*   **[Dashboard Canvas and Financial Coach Agents](#7.1)**: Persistent canvas agents using Google ADK and CopilotKit.
*   **[MCP App Builder and Shadcn Component Generator](#7.2)**: Dynamic runtime app generation and schema-driven UI composition.
*   **[Generative UI Starter and Deep Research Agent](#7.3)**: Shared state patterns, A2UI declarative rendering, and deep research workflows.

---

# Page: Dashboard Canvas and Financial Coach Agents

# Dashboard Canvas and Financial Coach Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generative_ui_agents/ai-dashboard-canvas-agent/README.md](generative_ui_agents/ai-dashboard-canvas-agent/README.md)
- [generative_ui_agents/ai-dashboard-canvas-agent/package.json](generative_ui_agents/ai-dashboard-canvas-agent/package.json)
- [generative_ui_agents/ai-dashboard-canvas-agent/pnpm-lock.yaml](generative_ui_agents/ai-dashboard-canvas-agent/pnpm-lock.yaml)
- [generative_ui_agents/ai-dashboard-canvas-agent/src/components/chat/layout/user-message.tsx](generative_ui_agents/ai-dashboard-canvas-agent/src/components/chat/layout/user-message.tsx)
- [generative_ui_agents/ai-financial-coach-agent/README.md](generative_ui_agents/ai-financial-coach-agent/README.md)
- [generative_ui_agents/ai-mcp-app-builder/README.md](generative_ui_agents/ai-mcp-app-builder/README.md)
- [generative_ui_agents/ai-shadcn-component-generator/README.md](generative_ui_agents/ai-shadcn-component-generator/README.md)
- [generative_ui_agents/generative-ui-starter-project/README.md](generative_ui_agents/generative-ui-starter-project/README.md)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/README.md](generative_ui_agents/mcp-apps-generative-ui-showcase/README.md)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/package.json](generative_ui_agents/mcp-apps-generative-ui-showcase/package.json)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/pnpm-lock.yaml](generative_ui_agents/mcp-apps-generative-ui-showcase/pnpm-lock.yaml)

</details>



This section documents two specialized Generative UI applications: the **AI Dashboard Canvas Agent** and the **AI Financial Coach**. Both applications leverage **CopilotKit**, **AG-UI**, and Google's **Agent Development Kit (ADK)** to move beyond text-based chat into persistent, interactive visual surfaces.

## AI Dashboard Canvas Agent

The AI Dashboard Canvas Agent implements an "agentic canvas" pattern. Unlike standard chatbots that stream text, this agent treats the UI as a persistent workspace where it can place, update, and rearrange live charts and metrics [generative_ui_agents/ai-dashboard-canvas-agent/README.md:7-9]().

### Implementation Overview
The system is built as a monorepo consisting of a **Next.js** frontend and a **Python-based ADK agent** [generative_ui_agents/ai-dashboard-canvas-agent/package.json:6-13]().

*   **Frontend**: Uses `CopilotKit` for the chat interface and `AG-UI` for the agent-to-UI protocol [generative_ui_agents/ai-dashboard-canvas-agent/README.md:7-9]().
*   **Backend**: An ADK agent that processes natural language and executes tool calls to modify the canvas state [generative_ui_agents/ai-dashboard-canvas-agent/README.md:61-62]().
*   **Visualizations**: Built using `recharts` for live data rendering [generative_ui_agents/ai-dashboard-canvas-agent/package.json:39-39]().

### Data Flow and Message Handling
The application uses a custom message rendering logic to handle complex content parts in the CopilotKit chat bubble, ensuring that both plain text and structured tool outputs are displayed correctly.

**Dashboard Canvas System Flow**
```mermaid
graph TD
    User["User Interface (Next.js)"] -- "Natural Language" --> CK["CopilotKit Runtime"]
    CK -- "JSON-RPC (AG-UI)" --> ADK["ADK Agent (Python)"]
    ADK -- "Tool Call: Update Chart" --> CK
    CK -- "State Sync" --> Canvas["Persistent Canvas (Recharts)"]
    
    subgraph "Natural Language Space"
        User
    end
    
    subgraph "Code Entity Space"
        CK["@copilotkit/runtime"]
        ADK["ADK Agent Server"]
        Canvas["src/app/page.tsx"]
    end
```
Sources: [generative_ui_agents/ai-dashboard-canvas-agent/README.md:7-9](), [generative_ui_agents/ai-dashboard-canvas-agent/src/app/page.tsx:58-62](), [generative_ui_agents/ai-dashboard-canvas-agent/src/components/chat/layout/user-message.tsx:7-21]()

### Key Functions
| Entity | Location | Purpose |
| :--- | :--- | :--- |
| `UserBubble` | `src/components/chat/layout/user-message.tsx:23-32` | Renders user messages in the sidebar, handling union types of content parts. |
| `toText` | `src/components/chat/layout/user-message.tsx:7-21` | Coerces complex `message.content` parts (strings or objects) into a displayable text string. |
| `dev:agent` | `package.json:8-8` | Script to launch the ADK agent server via `run-agent.sh`. |

Sources: [generative_ui_agents/ai-dashboard-canvas-agent/src/components/chat/layout/user-message.tsx:7-32](), [generative_ui_agents/ai-dashboard-canvas-agent/package.json:8-8]()

---

## AI Financial Coach Agent

The AI Financial Coach is a multi-agent system designed to analyze budgets, plan savings, and build debt-payoff strategies [generative_ui_agents/ai-financial-coach-agent/README.md:1-3](). It uses a "tool-rendered components" pattern where agent actions result in interactive UI cards materializing in a dedicated report tab [generative_ui_agents/ai-financial-coach-agent/README.md:7-8]().

### Agent Orchestration
The system utilizes a top-level "Coach" agent that routes user turns to specific functional tools [generative_ui_agents/ai-financial-coach-agent/README.md:7-8]():
1.  **Profile Update**: Extracts financial data (income, expenses) from natural language.
2.  **Phase Execution**: Runs individual modules for Budget, Savings, or Debt.
3.  **Full Sequence**: Orchestrates a complete Budget → Savings → Debt analysis.

### Technical Stack
*   **Orchestration**: Google ADK (Agent Development Kit) [generative_ui_agents/ai-financial-coach-agent/README.md:3-3]().
*   **UI Framework**: Next.js with Tailwind CSS [generative_ui_agents/ai-financial-coach-agent/README.md:3-3]().
*   **Communication**: AG-UI protocol for streaming status pills and rendering cards [generative_ui_agents/ai-financial-coach-agent/README.md:7-8]().

**Financial Coach Agent Logic**
```mermaid
graph LR
    User["User Input"] --> Coach["Coach Agent (ADK)"]
    Coach --> Router{"Tool Router"}
    Router --> B["Budget Tool"]
    Router --> S["Savings Tool"]
    Router --> D["Debt Tool"]
    
    B -- "Render Card" --> UI["Report Tab (Next.js)"]
    S -- "Render Card" --> UI
    D -- "Render Card" --> UI
    
    subgraph "Code Entity Space"
        Coach["ADK Agent"]
        UI["src/app/page.tsx"]
        B["agent/src/budget_tool.py"]
        S["agent/src/savings_tool.py"]
        D["agent/src/debt_tool.py"]
    end
```
Sources: [generative_ui_agents/ai-financial-coach-agent/README.md:3-8](), [generative_ui_agents/ai-financial-coach-agent/README.md:70-75]()

### Development and Deployment
The project includes automated setup scripts for the Python environment to ensure consistent ADK agent execution.

| Script | Purpose |
| :--- | :--- |
| `install:agent` | Sets up a Python `.venv` and installs ADK dependencies [generative_ui_agents/ai-financial-coach-agent/README.md:31-34](). |
| `dev` | Concurrently starts the Next.js UI and the ADK agent server [generative_ui_agents/ai-financial-coach-agent/README.md:60-60](). |
| `dev:debug` | Starts servers with verbose logging enabled [generative_ui_agents/ai-financial-coach-agent/README.md:61-61](). |

Sources: [generative_ui_agents/ai-financial-coach-agent/README.md:31-67]()

## Shared Generative UI Patterns

Both agents share a common architectural pattern for bridging the LLM's reasoning with the React frontend:

1.  **Shared State**: In systems like the `generative-ui-starter-project`, state lives in the agent and syncs bidirectionally via `useAgent()` [generative_ui_agents/generative-ui-starter-project/README.md:5-5]().
2.  **A2UI (Agent-to-User Interface)**: A declarative specification where the agent sends JSON descriptions of UI components which the frontend renders using a pre-defined **Catalog** [generative_ui_agents/generative-ui-starter-project/README.md:89-99]().
3.  **Operations**: The agent returns `a2ui.render(operations=[...])` from a tool, which the AG-UI middleware streams to the client [generative_ui_agents/generative-ui-starter-project/README.md:99-99]().

Sources: [generative_ui_agents/generative-ui-starter-project/README.md:5-99]()

---

# Page: MCP App Builder and Shadcn Component Generator

# MCP App Builder and Shadcn Component Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generative_ui_agents/ai-dashboard-canvas-agent/README.md](generative_ui_agents/ai-dashboard-canvas-agent/README.md)
- [generative_ui_agents/ai-dashboard-canvas-agent/agent/agent.py](generative_ui_agents/ai-dashboard-canvas-agent/agent/agent.py)
- [generative_ui_agents/ai-deep-research-agent/README.md](generative_ui_agents/ai-deep-research-agent/README.md)
- [generative_ui_agents/ai-deep-research-agent/agent/agent.py](generative_ui_agents/ai-deep-research-agent/agent/agent.py)
- [generative_ui_agents/ai-deep-research-agent/agent/tools.py](generative_ui_agents/ai-deep-research-agent/agent/tools.py)
- [generative_ui_agents/ai-financial-coach-agent/README.md](generative_ui_agents/ai-financial-coach-agent/README.md)
- [generative_ui_agents/ai-financial-coach-agent/agent/main.py](generative_ui_agents/ai-financial-coach-agent/agent/main.py)
- [generative_ui_agents/ai-mcp-app-builder/.env.example](generative_ui_agents/ai-mcp-app-builder/.env.example)
- [generative_ui_agents/ai-mcp-app-builder/README.md](generative_ui_agents/ai-mcp-app-builder/README.md)
- [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/copilotkit/route.ts](generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/copilotkit/route.ts)
- [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts](generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts)
- [generative_ui_agents/ai-mcp-app-builder/render.yaml](generative_ui_agents/ai-mcp-app-builder/render.yaml)
- [generative_ui_agents/ai-shadcn-component-generator/README.md](generative_ui_agents/ai-shadcn-component-generator/README.md)
- [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py](generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py)
- [generative_ui_agents/generative-ui-starter-project/README.md](generative_ui_agents/generative-ui-starter-project/README.md)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/README.md](generative_ui_agents/mcp-apps-generative-ui-showcase/README.md)

</details>



This section documents two advanced Generative UI applications: the **AI MCP App Builder**, which generates live, sandboxed Model Context Protocol (MCP) applications at runtime, and the **AI Shadcn Component Generator**, which composes interactive UI components from a structured design system.

## 1. AI MCP App Builder

The AI MCP App Builder is a generative UI platform that allows users to describe an application in natural language and receive a live, sandboxed instance in response. Unlike traditional Gen UI that selects from pre-built components, this system authors brand-new MCP applications at runtime [generative_ui_agents/ai-mcp-app-builder/README.md:5-7]().

### 1.1 Core Architecture
The system utilizes a monorepo structure combining a Next.js frontend, a Mastra-powered agent, and E2B sandboxes [generative_ui_agents/ai-mcp-app-builder/README.md:7-8]().

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Frontend** | Next.js + CopilotKit | Chat interface and dynamic MCP UI rendering [generative_ui_agents/ai-mcp-app-builder/README.md:62-62](). |
| **Agent** | Mastra | Provisions E2B sandboxes and manages MCP tool calls [generative_ui_agents/ai-mcp-app-builder/README.md:7-8](). |
| **Sandbox** | E2B | Secure, isolated environment running the `mcp-use-server` template [generative_ui_agents/ai-mcp-app-builder/README.md:57-58](). |
| **Protocol** | MCP (SEP-1865) | Standardized communication between agent and generated UI [generative_ui_agents/mcp-apps-generative-ui-showcase/README.md:5-7](). |

### 1.2 Data Flow: App Generation and Execution
The following diagram illustrates the transition from a user's natural language request to a functional, sandboxed application.

**MCP App Provisioning Flow**
```mermaid
graph TD
    User["User (Prompt: 'Build a Kanban board')"] --> NextJS["Next.js (apps/web)"]
    NextJS --> Mastra["MastraAgent (apps/web/app/api/mastra-agent/route.ts)"]
    Mastra --> E2B["E2BWorkspaceProvider (lib/workspace/e2b)"]
    E2B --> Sandbox["E2B Sandbox (mcp-use-server-template)"]
    Sandbox --> MCP_Server["Generated MCP Server"]
    MCP_Server -- "ui/resourceUri" --> CopilotKit["CopilotKit Runtime"]
    CopilotKit -- "Render Iframe" --> NextJS
```
**Sources:** [generative_ui_agents/ai-mcp-app-builder/README.md:7-8](), [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts:6-17](), [generative_ui_agents/mcp-apps-generative-ui-showcase/README.md:63-75]().

### 1.3 Key Implementation Details
*   **Dynamic UI Rendering:** The agent calls a tool, and `MCPAppsMiddleware` intercepts the call to fetch an HTML resource defined in the tool's `_meta["ui/resourceUri"]` [generative_ui_agents/mcp-apps-generative-ui-showcase/README.md:7-8]().
*   **CSP-Safe Proxying:** The `executeProxiedMcpRequest` function in the Mastra agent handles fetching HTML for widgets. It extracts internal origins from `<base>` tags and rewrites them to external endpoints to satisfy Content Security Policy (CSP) requirements [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts:115-168]().
*   **Sandbox Configuration:** The environment variable `E2B_TEMPLATE` defines the base image for the runtime app, while `E2B_REPO_URL` allows cloning a repository into the sandbox if a template is not pre-built [generative_ui_agents/ai-mcp-app-builder/README.md:54-58]().

**Sources:** [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts:115-189](), [generative_ui_agents/mcp-apps-generative-ui-showcase/README.md:77-98]().

---

## 2. AI Shadcn Component Generator

The AI Shadcn Component Generator (also known as "Shadify") allows users to generate interactive React components using the `shadcn/ui` design system. The agent composes these from a structured schema, providing a live preview and exportable code [generative_ui_agents/ai-shadcn-component-generator/README.md:5-9]().

### 2.1 Schema-Driven Composition
The core innovation is passing the full `shadcn` component schema as context to the LLM. This allows the model to understand the primitives (cards, charts, forms) and their valid properties [generative_ui_agents/ai-shadcn-component-generator/README.md:9-10]().

### 2.2 System Architecture
The application is organized into three services within a `pnpm` monorepo [generative_ui_agents/ai-shadcn-component-generator/README.md:21-32]():

| Service | Path | Implementation |
| :--- | :--- | :--- |
| **UI** | `apps/ui` | React + Vite; handles rendering and code export. |
| **Runtime** | `apps/runtime` | Hono + CopilotKit; routes messages to the agent. |
| **Agent** | `apps/agent` | FastAPI + LangGraph; reasoning and tool use. |

### 2.3 Agent Implementation
The agent is built using `langchain.agents.create_agent` and integrated with `CopilotKitMiddleware` to stream structured UI instructions [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py:30-44]().

**Component Generation Data Flow**
```mermaid
graph LR
    User["User Prompt"] --> UI["React UI (apps/ui)"]
    UI --> Runtime["CopilotKit Runtime (apps/runtime)"]
    Runtime --> Agent["LangGraph Agent (apps/agent/main.py)"]
    Agent -- "Structured UI Tree" --> Middleware["apply_structured_output_schema"]
    Middleware -- "AG-UI Protocol" --> UI
    UI -- "Mount React Component" --> Preview["Live Preview"]
```
**Sources:** [generative_ui_agents/ai-shadcn-component-generator/README.md:23-25](), [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py:13-15](), [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py:30-44]().

### 2.4 Technical Components
*   **`apply_structured_output_schema`**: A middleware that ensures the agent's output conforms to the React component tree expected by the frontend [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py:15-15]().
*   **`BoundedMemorySaver`**: Manages conversation state across turns with thread-based isolation [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py:36-36]().
*   **`LangGraphAGUIAgent`**: Wraps the LangGraph state machine for exposure via a FastAPI endpoint using the AG-UI protocol [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py:48-56]().

**Sources:** [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py:1-56](), [generative_ui_agents/ai-shadcn-component-generator/README.md:11-17]().

---

# Page: Generative UI Starter and Deep Research Agent

# Generative UI Starter and Deep Research Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generative_ui_agents/ai-dashboard-canvas-agent/agent/agent.py](generative_ui_agents/ai-dashboard-canvas-agent/agent/agent.py)
- [generative_ui_agents/ai-dashboard-canvas-agent/package.json](generative_ui_agents/ai-dashboard-canvas-agent/package.json)
- [generative_ui_agents/ai-dashboard-canvas-agent/pnpm-lock.yaml](generative_ui_agents/ai-dashboard-canvas-agent/pnpm-lock.yaml)
- [generative_ui_agents/ai-dashboard-canvas-agent/src/components/chat/layout/user-message.tsx](generative_ui_agents/ai-dashboard-canvas-agent/src/components/chat/layout/user-message.tsx)
- [generative_ui_agents/ai-deep-research-agent/README.md](generative_ui_agents/ai-deep-research-agent/README.md)
- [generative_ui_agents/ai-deep-research-agent/agent/agent.py](generative_ui_agents/ai-deep-research-agent/agent/agent.py)
- [generative_ui_agents/ai-deep-research-agent/agent/tools.py](generative_ui_agents/ai-deep-research-agent/agent/tools.py)
- [generative_ui_agents/ai-financial-coach-agent/agent/main.py](generative_ui_agents/ai-financial-coach-agent/agent/main.py)
- [generative_ui_agents/ai-mcp-app-builder/.env.example](generative_ui_agents/ai-mcp-app-builder/.env.example)
- [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/copilotkit/route.ts](generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/copilotkit/route.ts)
- [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts](generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts)
- [generative_ui_agents/ai-mcp-app-builder/render.yaml](generative_ui_agents/ai-mcp-app-builder/render.yaml)
- [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py](generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/package.json](generative_ui_agents/mcp-apps-generative-ui-showcase/package.json)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/pnpm-lock.yaml](generative_ui_agents/mcp-apps-generative-ui-showcase/pnpm-lock.yaml)

</details>



This section documents the technical implementation of Generative UI (GenUI) systems that bridge stateful AI agents with interactive frontend components. It specifically covers the **AI Deep Research Agent**, the **Generative UI Starter** patterns, and the integration of **CopilotKit** with **LangGraph** and **AG-UI**.

## Overview of Generative UI Architecture

Generative UI allows an agent to render interactive components (cards, dashboards, filesystems) directly in the user interface rather than returning static text. This repository utilizes a shared-state pattern where the agent's internal logic and the frontend's visual state are synchronized in real-time.

### Key Frameworks
*   **CopilotKit**: Provides the runtime and React hooks (`useCoAgent`, `useDefaultTool`) for synchronizing state between the UI and the AI backend [generative_ui_agents/ai-deep-research-agent/README.md:3-7]().
*   **LangGraph (Python)**: Handles the complex, stateful multi-step reasoning and tool orchestration [generative_ui_agents/ai-deep-research-agent/agent/agent.py:84-90]().
*   **AG-UI**: A protocol for declarative UI components that allows the agent to "emit" UI layouts and widgets [generative_ui_agents/ai-deep-research-agent/README.md:3-7]().

---

## AI Deep Research Agent

The Deep Research Agent is a specialized system that plans, searches the web using Tavily, and writes findings to a virtual filesystem. It renders each tool call as a live card in a sidecar workspace pane.

### System Workflow
1.  **Planning**: The agent uses `write_todos` to create an actionable research roadmap [generative_ui_agents/ai-deep-research-agent/agent/agent.py:29-30]().
2.  **Research Execution**: It calls the `research(query)` tool, which spawns an internal sub-agent in an isolated thread [generative_ui_agents/ai-deep-research-agent/agent/tools.py:83-89]().
3.  **Filesystem Persistence**: Results are written to a virtual filesystem via `write_file` (e.g., `/reports/final_report.md`) [generative_ui_agents/ai-deep-research-agent/agent/agent.py:32-32]().
4.  **UI Sync**: The frontend React state mirrors this virtual filesystem using `useDefaultTool` to avoid type mismatches between Python dictionaries and TypeScript arrays [generative_ui_agents/ai-deep-research-agent/README.md:7-7]().

### Thread Isolation for Sub-Agents
To prevent internal sub-agent logs and raw tool data from "leaking" into the main chat stream, the `research` tool implements a `ThreadPoolExecutor` [generative_ui_agents/ai-deep-research-agent/agent/tools.py:172-175](). This breaks LangChain callback propagation at the OS level, ensuring the main `astream_events()` only sees the final synthesis [generative_ui_agents/ai-deep-research-agent/agent/tools.py:87-89]().

### Data Flow Diagram: Deep Research Agent
The following diagram illustrates how natural language requests trigger specific code entities across the Python backend and Next.js frontend.

```mermaid
graph TD
    User["User Natural Language Input"] -- "HTTP Request" --> CK_Runtime["CopilotRuntime (Next.js)"]
    CK_Runtime -- "POST /api/copilotkit" --> LG_Agent["LangGraphHttpAgent (Python)"]
    
    subgraph "Python Code Entity Space"
        LG_Agent -- "Triggers" --> RA["research_assistant (agent.py)"]
        RA -- "call" --> WT["write_todos (tools.py)"]
        RA -- "call" --> RES["research tool (tools.py)"]
        RES -- "Isolated Thread" --> TPE["ThreadPoolExecutor"]
        TPE -- "Invoke" --> TAV["TavilyClient (tools.py)"]
    end
    
    subgraph "Frontend Code Entity Space"
        RA -- "State Sync" --> MS["CopilotKitMiddleware"]
        MS -- "SSE Stream" --> WSC["Workspace Component"]
        WSC -- "Render" --> TC["Tool Card (AG-UI)"]
    end

    Sources["Sources: [generative_ui_agents/ai-deep-research-agent/agent/agent.py:80-90](), [generative_ui_agents/ai-deep-research-agent/agent/tools.py:172-180](), [generative_ui_agents/ai-deep-research-agent/README.md:62-78]()"]
```

---

## Generative UI Starter Patterns

The repository provides several starter patterns for implementing GenUI, ranging from dashboard creation to component generation.

### 1. Dashboard Canvas Pattern
The **AI Dashboard Canvas Agent** uses the Google Agent Development Kit (ADK) to populate live charts into a persistent canvas.
*   **State Initialization**: The `on_before_agent` callback initializes the dashboard state in the `CallbackContext` before the model runs [generative_ui_agents/ai-dashboard-canvas-agent/agent/agent.py:17-21]().
*   **Coordination**: A `DashboardAgent` coordinates with a specialized `SearchAgent` (using `google_search`) to gather data before rendering visual components [generative_ui_agents/ai-dashboard-canvas-agent/agent/agent.py:23-44]().

### 2. A2UI Declarative Pattern (Shadcn Generator)
The **AI Shadcn Component Generator** demonstrates the "Agent-to-UI" (A2UI) pattern where the agent is instructed to wrap UI components specifically in `Card` components for layout [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py:37-43]().
*   **System Prompt Constraint**: The agent is explicitly told to only wrap UI components into cards and use rows for side-by-side layouts, ensuring a clean visual structure [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py:38-40]().

### 3. Shared State Plumbing (Financial Coach)
The **Financial Coach Agent** utilizes a shared state injector pattern. A `_make_state_injector` function builds a `before_model_callback` that prepends the current user's financial state to the system instructions [generative_ui_agents/ai-financial-coach-agent/agent/main.py:138-162]().

### Comparison of Generative UI Starter Implementations

| Project | Backend Framework | UI Strategy | Primary Tooling |
| :--- | :--- | :--- | :--- |
| **Deep Research** | LangGraph (Python) | Sidecar Workspace | Tavily, Filesystem |
| **Dashboard Canvas** | Google ADK | Persistent Canvas | Google Search |
| **Shadcn Generator** | LangGraph | Inline Shadcn Cards | OpenAI GPT-5.5 |
| **Financial Coach** | Google ADK | Structured Payoff Cards | Pydantic Schemas |

---

## Technical Implementation: MCP App Builder

The **AI MCP App Builder** is an advanced GenUI implementation that generates sandboxed apps at runtime. It uses the Model Context Protocol (MCP) and E2B sandboxes to execute generated code safely.

### CSP-Safe Rendering
To render generated HTML safely in sandboxed iframes, the system implements a custom middleware (`MCPAppsMiddlewareFixBase`) that:
1.  Strips `<base>` tags which violate Content Security Policy (CSP) [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/copilotkit/route.ts:106-107]().
2.  Rewrites internal origin references (e.g., from the E2B sandbox) to the external server origin [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/copilotkit/route.ts:108-110]().

### Process Flow: Runtime App Generation
```mermaid
sequenceDiagram
    participant U as User
    participant A as MastraAgent (Next.js)
    participant E as E2B Sandbox
    participant M as MCP Server

    U->>A: "Create a price chart widget"
    A->>A: provision_workspace()
    A->>E: Start Sandbox
    A->>E: write_file("widget.tsx", code)
    E-->>A: Workspace Endpoint
    A->>M: add_mcp_server(endpoint)
    A-->>U: Render MCPAppsActivityRenderer (GenUI)
```
**Sources**: [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/copilotkit/route.ts:135-160](), [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts:191-198]()

---

# Page: Agent Skills Framework

# Agent Skills Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_skills/README.md](agent_skills/README.md)
- [agent_skills/advisor-orchestrator-worker/README.md](agent_skills/advisor-orchestrator-worker/README.md)
- [agent_skills/advisor-orchestrator-worker/SKILL.md](agent_skills/advisor-orchestrator-worker/SKILL.md)
- [agent_skills/advisor-orchestrator-worker/references/advisor-consult.md](agent_skills/advisor-orchestrator-worker/references/advisor-consult.md)
- [agent_skills/advisor-orchestrator-worker/references/fallbacks.md](agent_skills/advisor-orchestrator-worker/references/fallbacks.md)
- [agent_skills/advisor-orchestrator-worker/references/worker-brief.md](agent_skills/advisor-orchestrator-worker/references/worker-brief.md)
- [agent_skills/dependency-doctor/README.md](agent_skills/dependency-doctor/README.md)
- [agent_skills/dependency-doctor/SKILL.md](agent_skills/dependency-doctor/SKILL.md)
- [agent_skills/dependency-doctor/references/dependency-pitfalls.md](agent_skills/dependency-doctor/references/dependency-pitfalls.md)
- [agent_skills/dependency-doctor/scripts/dep_doctor.py](agent_skills/dependency-doctor/scripts/dep_doctor.py)
- [agent_skills/evals/advisor-orchestrator-worker/evals.json](agent_skills/evals/advisor-orchestrator-worker/evals.json)
- [agent_skills/evals/advisor-orchestrator-worker/trigger-cases.json](agent_skills/evals/advisor-orchestrator-worker/trigger-cases.json)
- [agent_skills/evals/dependency-doctor/evals.json](agent_skills/evals/dependency-doctor/evals.json)
- [agent_skills/evals/dependency-doctor/test_dep_doctor.py](agent_skills/evals/dependency-doctor/test_dep_doctor.py)
- [agent_skills/evals/dependency-doctor/trigger-cases.json](agent_skills/evals/dependency-doctor/trigger-cases.json)
- [agent_skills/project-graveyard/README.md](agent_skills/project-graveyard/README.md)
- [agent_skills/project-graveyard/scripts/graveyard.py](agent_skills/project-graveyard/scripts/graveyard.py)

</details>



The **Agent Skills Framework** provides a modular system for extending LLM-based coding agents (such as Claude Code, Codex, and Cursor) with deterministic, drop-in tools. Unlike simple prompt-based instructions, these skills combine specialized agent reasoning with local scripts and researched references to perform verifiable, high-precision tasks [agent_skills/README.md:1-15]().

## Modular Architecture

A skill is defined as a self-contained directory containing a `SKILL.md` manifest, which specifies the agent's instructions, execution logic, and tool requirements [agent_skills/README.md:5-6]().

### Core Components
*   **SKILL.md**: The entry point for agent discovery. It defines when the skill should be triggered and the logic for using its associated scripts [agent_skills/advisor-orchestrator-worker/SKILL.md:1-20]().
*   **Deterministic Scripts**: Local code (often Python or Bash) that performs the heavy lifting, ensuring work is grounded in reality rather than model hallucinations [agent_skills/README.md:11-13]().
*   **Evaluation Harnesses**: Every skill includes an executable evaluation in the `evals/` directory to verify performance against real inputs before deployment [agent_skills/README.md:57-58]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language intent from a user is mapped to specific code entities within the framework.

**Intent to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Request" -->|"Trigger Detection"| "Intent Pattern"
    end

    subgraph "Code Entity Space"
        "Intent Pattern" -->|"Loads"| SKILL_MD["SKILL.md (Manifest)"]
        SKILL_MD -->|"Executes"| SCRIPTS["Local Scripts (e.g., dep_doctor.py, graveyard.py)"]
        SKILL_MD -->|"Consults"| REFS["References (e.g., dependency-pitfalls.md)"]
        SCRIPTS -->|"Validates"| EVALS["Evals (e.g., test_graveyard.py)"]
    end

    style SKILL_MD stroke-dasharray: 5 5
```
Sources: [agent_skills/README.md:5-15](), [agent_skills/dependency-doctor/SKILL.md:1-18](), [agent_skills/project-graveyard/README.md:65-73]()

---

## 8.1 Core Skills: Dependency Doctor and Project Graveyard

These skills focus on forensic analysis of local environments and project history.

*   **Dependency Doctor**: Audits manifests (`requirements.txt`, `pyproject.toml`, `package.json`) for "footguns" like standard-library shadowing, obsolete backports, and unpinned dependencies [agent_skills/dependency-doctor/SKILL.md:4-11](). It uses a deterministic engine in `dep_doctor.py` [agent_skills/dependency-doctor/scripts/dep_doctor.py:1-7]().
*   **Project Graveyard**: Scans local directories for abandoned git repositories to diagnose "cause of death" (e.g., "deploy fear" or "shiny object syndrome") [agent_skills/project-graveyard/README.md:7-13](). It identifies projects with a "pulse" that are candidates for resurrection [agent_skills/project-graveyard/scripts/graveyard.py:5-12]().

For details, see [Core Skills: Dependency Doctor and Project Graveyard](#8.1).

**Sources:** [agent_skills/dependency-doctor/README.md:1-7](), [agent_skills/project-graveyard/README.md:1-15]()

---

## 8.2 Advisor-Orchestrator-Worker and Scope Creep Detector

This tier focuses on multi-model coordination and project management.

*   **Advisor-Orchestrator-Worker**: Orchestrates a three-tier team. An **Orchestrator** (the primary agent) splits tasks into stateless briefs for cheap **Workers** (e.g., Gemini 3.5 Flash) and consults an expensive **Advisor** (e.g., Claude Fable 5) for strategy and taste passes [agent_skills/advisor-orchestrator-worker/README.md:1-15]().
*   **Scope Creep Detector**: Analyzes diffs against stated intent to flag unrelated file changes and recommend splits [agent_skills/README.md:25]().
*   **Commit Archaeologist**: Reconstructs the intent behind specific code regions by analyzing local git history [agent_skills/README.md:22]().

**Model Team Orchestration Logic**
```mermaid
sequenceDiagram
    participant O as "Orchestrator (SKILL.md)"
    participant A as "Advisor (Claude CLI/API)"
    participant W as "Workers (agy CLI/API)"

    O->>A: "Consult: Review Plan (advisor-consult.md)"
    A-->>O: "Strategy Critique"
    O->>W: "Dispatch: Parallel Subtasks (worker-brief.md)"
    W-->>O: "Stateless Results"
    O->>O: "Verify & Synthesize"
    O->>A: "Consult: Taste Pass"
    A-->>O: "Final Risks/Approval"
```
Sources: [agent_skills/advisor-orchestrator-worker/SKILL.md:81-115](), [agent_skills/advisor-orchestrator-worker/README.md:11-15]()

For details, see [Advisor-Orchestrator-Worker and Scope Creep Detector](#8.2).

---

## 8.3 Thinking Out Loud and Self-Improving Agent Skills

These skills enhance the transparency and evolution of the agent itself.

*   **Thinking Out Loud**: Provides a scannable brief of what the agent "heard" before it acts, particularly useful for voice-based interactions where guesses are quarantined and reversals flagged [agent_skills/README.md:27]().
*   **Self-Improving Agent Skills**: A meta-skill that uses the Google Agent Development Kit (ADK) and Gemini to automatically optimize other agent skills based on performance data [agent_skills/README.md:26]().

For details, see [Thinking Out Loud and Self-Improving Agent Skills](#8.3).

**Sources:** [agent_skills/README.md:26-28]()

---

## Installation and Compatibility

Skills are compatible with any agent supporting the `SKILL.md` format. They can be installed via the `skills` CLI [agent_skills/README.md:31-38]():

```bash
npx skills add https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/agent_skills/<skill-name>
```

| Agent | Default Skills Directory |
| :--- | :--- |
| **Claude Code** | `~/.claude/skills/` |
| **Codex** | `~/.codex/skills/` |
| **Cursor** | `~/.cursor/skills/` |
| **Antigravity** | `.agents/skills/` (Project-local) |

**Sources:** [agent_skills/README.md:41-51]()

---

# Page: Core Skills: Dependency Doctor and Project Graveyard

# Core Skills: Dependency Doctor and Project Graveyard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_skills/README.md](agent_skills/README.md)
- [agent_skills/dependency-doctor/README.md](agent_skills/dependency-doctor/README.md)
- [agent_skills/dependency-doctor/SKILL.md](agent_skills/dependency-doctor/SKILL.md)
- [agent_skills/dependency-doctor/references/dependency-pitfalls.md](agent_skills/dependency-doctor/references/dependency-pitfalls.md)
- [agent_skills/dependency-doctor/scripts/dep_doctor.py](agent_skills/dependency-doctor/scripts/dep_doctor.py)
- [agent_skills/evals/dependency-doctor/evals.json](agent_skills/evals/dependency-doctor/evals.json)
- [agent_skills/evals/dependency-doctor/test_dep_doctor.py](agent_skills/evals/dependency-doctor/test_dep_doctor.py)
- [agent_skills/evals/dependency-doctor/trigger-cases.json](agent_skills/evals/dependency-doctor/trigger-cases.json)
- [agent_skills/project-graveyard/README.md](agent_skills/project-graveyard/README.md)
- [agent_skills/project-graveyard/scripts/graveyard.py](agent_skills/project-graveyard/scripts/graveyard.py)

</details>



The **Agent Skills** framework provides modular, deterministic tools designed for LLM-based coding agents (such as Claude Code, Cursor, and Codex) that follow the `SKILL.md` architecture [agent_skills/README.md:1-5](). Unlike text-only prompts, these skills utilize local scripts to perform "forensic" analysis on a user's machine [agent_skills/README.md:9-15]().

This page documents two core diagnostic skills: **Dependency Doctor**, which audits package manifests for common "footguns," and **Project Graveyard**, which analyzes local git history to identify patterns in abandoned side projects.

## 1. Dependency Doctor

The Dependency Doctor skill is a local developer tool designed to autopsy dependency manifests (`requirements.txt`, `pyproject.toml`, and `package.json`) for surface-level issues like standard-library shadowing, obsolete backports, and unpinned entries [agent_skills/dependency-doctor/SKILL.md:2-11]().

### 1.1 Technical Architecture and Data Flow
The skill operates primarily offline using a standalone Python script, `dep_doctor.py`, which relies solely on the Python standard library [agent_skills/dependency-doctor/README.md:19-20](). It only accesses the network (PyPI.org) if the user explicitly opts into the `--online` check for yanked releases [agent_skills/dependency-doctor/SKILL.md:117-122]().

#### Data Flow: Manifest Auditing
The diagram below illustrates how the LLM agent interacts with the `dep_doctor.py` script to process a manifest.

**Dependency Doctor Process Flow**
```mermaid
graph TD
    User["User Prompt"] -- "Trigger" --> Agent["LLM Agent"]
    Agent -- "Executes with --json" --> Script["dep_doctor.py"]
    
    subgraph "dep_doctor.py Logic"
        Script --> Parser["load_manifest()"]
        Parser --> R_Parser["load_requirements()"]
        Parser --> P_Parser["load_pyproject()"]
        Parser --> J_Parser["load_package_json()"]
        
        R_Parser & P_Parser & J_Parser --> Diagnosis["Diagnosis Engine"]
        Diagnosis --> ShadowCheck["Check stdlib-shadowing"]
        Diagnosis --> BackportCheck["Check abandoned-backport"]
        Diagnosis --> PinCheck["Check unpinned"]
    end
    
    Diagnosis -- "JSON Report" --> Agent
    Agent -- "Natural Language Explanation" --> User
```
Sources: [agent_skills/dependency-doctor/SKILL.md:61-88](), [agent_skills/dependency-doctor/scripts/dep_doctor.py:181-194]()

### 1.2 Key Functions and Classes
| Function | Role |
| :--- | :--- |
| `load_manifest(path)` | Dispatches the correct parser based on filename (`package.json`, `pyproject.toml`, etc.) [agent_skills/dependency-doctor/scripts/dep_doctor.py:181-194](). |
| `parse_python_requirement()` | Extracts package names, specs, and markers from PEP 508 strings [agent_skills/dependency-doctor/scripts/dep_doctor.py:61-77](). |
| `line_locator(text)` | A closure that maps package names to their specific line numbers in the source text for accurate reporting [agent_skills/dependency-doctor/scripts/dep_doctor.py:79-104](). |
| `BACKPORTS` | A constant dictionary containing known obsolete packages like `dataclasses`, `enum34`, and `pathlib` for Python 3.x [agent_skills/dependency-doctor/scripts/dep_doctor.py:30-42](). |

### 1.3 Evaluation Harness
The skill includes a deterministic evaluation script `test_dep_doctor.py` located in `agent_skills/evals/dependency-doctor/` [agent_skills/dependency-doctor/README.md:44-48](). This script writes temporary manifests and asserts that the JSON output correctly identifies:
* **High Severity**: `stdlib-shadowing`, `abandoned-backport`, and `conflicting-constraints` [agent_skills/evals/dependency-doctor/test_dep_doctor.py:104-112]().
* **Medium Severity**: `unpinned` and `duplicate-constraint` [agent_skills/evals/dependency-doctor/test_dep_doctor.py:110-111]().

---

## 2. Project Graveyard

Project Graveyard is a forensic tool that scans a developer's machine for "dead" projects (defined as 45+ days of inactivity) and autopsies their git history to determine the cause of death [agent_skills/project-graveyard/README.md:1-12]().

### 2.1 Forensic Analysis Logic
The skill distinguishes between "Living," "Dead," and "Unversioned" projects [agent_skills/project-graveyard/scripts/graveyard.py:5-7](). It identifies specific "Causes of Death" based on file changes and commit metadata.

**Code Entity to Cause of Death Mapping**
```mermaid
graph LR
    subgraph "Git Metadata Space"
        C1["Last commits touch 'stripe' or 'billing'"]
        C2["First commit of Repo B near last commit of Repo A"]
        C3["60%+ file changes are in CONFIG_FILES"]
        C4["20+ commits but no DEPLOY_MARKERS"]
    end

    subgraph "Logic in graveyard.py"
        C1 --> D1["'payments wall'"]
        C2 --> D2["'shiny object'"]
        C3 --> D3["'boilerplate wall'"]
        C4 --> D4["'deploy fear'"]
    end
```
Sources: [agent_skills/project-graveyard/README.md:19-30](), [agent_skills/project-graveyard/scripts/graveyard.py:35-49]()

### 2.2 Implementation Details
The core logic resides in `scripts/graveyard.py`, which uses only standard library `subprocess` calls to interface with `git` [agent_skills/project-graveyard/scripts/graveyard.py:1-19]().

* **Repository Discovery**: `find_repos(roots)` walks directory trees up to a depth of 4 to find `.git` folders while skipping common noise directories like `node_modules` or `.venv` [agent_skills/project-graveyard/scripts/graveyard.py:64-93]().
* **Unversioned Detection**: `find_unversioned()` identifies folders containing `PROJECT_MARKERS` (e.g., `package.json`, `go.mod`) that lack a git repository [agent_skills/project-graveyard/scripts/graveyard.py:100-126]().
* **Pulse Ranking**: The script ranks projects by how close they are to being "shipped" based on the presence of `README` files, tests, and deployment configurations [agent_skills/project-graveyard/scripts/graveyard.py:157-163]().

### 2.3 Resurrection Protocol
When an agent uses this skill, it follows a specific protocol defined in `SKILL.md`:
1. **Autopsy**: Presents the "epitaph" for each project based on git evidence [agent_skills/project-graveyard/README.md:33]().
2. **World-check**: Researches if new SDKs or cheaper models have made the project easier to complete since its "death" [agent_skills/project-graveyard/README.md:34]().
3. **Resurrection**: Generates a $\le$ 7-step plan to reach a "shipped" state [agent_skills/project-graveyard/README.md:35]().

### 2.4 Evaluation and Testing
The evaluation suite `test_graveyard.py` performs 16 checks in approximately 10 seconds to verify the classifier's accuracy against synthetic git histories [agent_skills/project-graveyard/README.md:59-61]().

Sources:
* [agent_skills/README.md:19-27]()
* [agent_skills/project-graveyard/README.md:1-76]()
* [agent_skills/project-graveyard/scripts/graveyard.py:1-163]()
* [agent_skills/dependency-doctor/SKILL.md:1-150]()
* [agent_skills/dependency-doctor/scripts/dep_doctor.py:1-201]()
* [agent_skills/evals/dependency-doctor/test_dep_doctor.py:1-204]()

---

# Page: Advisor-Orchestrator-Worker and Scope Creep Detector

# Advisor-Orchestrator-Worker and Scope Creep Detector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_skills/advisor-orchestrator-worker/README.md](agent_skills/advisor-orchestrator-worker/README.md)
- [agent_skills/advisor-orchestrator-worker/SKILL.md](agent_skills/advisor-orchestrator-worker/SKILL.md)
- [agent_skills/advisor-orchestrator-worker/references/advisor-consult.md](agent_skills/advisor-orchestrator-worker/references/advisor-consult.md)
- [agent_skills/advisor-orchestrator-worker/references/fallbacks.md](agent_skills/advisor-orchestrator-worker/references/fallbacks.md)
- [agent_skills/advisor-orchestrator-worker/references/worker-brief.md](agent_skills/advisor-orchestrator-worker/references/worker-brief.md)
- [agent_skills/commit-archaeologist/README.md](agent_skills/commit-archaeologist/README.md)
- [agent_skills/commit-archaeologist/SKILL.md](agent_skills/commit-archaeologist/SKILL.md)
- [agent_skills/commit-archaeologist/references/reading-git-history.md](agent_skills/commit-archaeologist/references/reading-git-history.md)
- [agent_skills/commit-archaeologist/scripts/archaeologist.py](agent_skills/commit-archaeologist/scripts/archaeologist.py)
- [agent_skills/evals/advisor-orchestrator-worker/evals.json](agent_skills/evals/advisor-orchestrator-worker/evals.json)
- [agent_skills/evals/advisor-orchestrator-worker/trigger-cases.json](agent_skills/evals/advisor-orchestrator-worker/trigger-cases.json)
- [agent_skills/evals/commit-archaeologist/evals.json](agent_skills/evals/commit-archaeologist/evals.json)
- [agent_skills/evals/commit-archaeologist/test_archaeologist.py](agent_skills/evals/commit-archaeologist/test_archaeologist.py)
- [agent_skills/evals/commit-archaeologist/trigger-cases.json](agent_skills/evals/commit-archaeologist/trigger-cases.json)
- [agent_skills/evals/scope-creep-detector/evals.json](agent_skills/evals/scope-creep-detector/evals.json)
- [agent_skills/evals/scope-creep-detector/test_scope_creep.py](agent_skills/evals/scope-creep-detector/test_scope_creep.py)
- [agent_skills/evals/scope-creep-detector/trigger-cases.json](agent_skills/evals/scope-creep-detector/trigger-cases.json)
- [agent_skills/scope-creep-detector/README.md](agent_skills/scope-creep-detector/README.md)
- [agent_skills/scope-creep-detector/SKILL.md](agent_skills/scope-creep-detector/SKILL.md)
- [agent_skills/scope-creep-detector/references/scope-signals.md](agent_skills/scope-creep-detector/references/scope-signals.md)
- [agent_skills/scope-creep-detector/scripts/scope_creep.py](agent_skills/scope-creep-detector/scripts/scope_creep.py)

</details>



This section documents a suite of advanced agent skills designed for complex multi-model orchestration and forensic code analysis. The primary focus is the **Advisor-Orchestrator-Worker** pattern, which breaks the single-model bottleneck by coordinating a tiered team of specialized LLMs. Complementing this are the **Scope Creep Detector** and **Commit Archaeologist**, deterministic tools that provide agents with the ability to audit changes against intent and reconstruct the historical rationale behind codebases.

## Advisor-Orchestrator-Worker (AOW)

The Advisor-Orchestrator-Worker skill [agent_skills/advisor-orchestrator-worker/SKILL.md:2-9]() transforms a standard coding agent into a manager of a three-tier model team. This pattern is optimized for tasks that are too large for a single pass or require massive parallel execution, such as competitive research or large-scale refactors [agent_skills/advisor-orchestrator-worker/README.md:3-7]().

### The Three-Tier Architecture

The system utilizes specialized roles to balance cost, speed, and reasoning depth:

| Role | Responsibility | Default Model | Key Constraint |
| :--- | :--- | :--- | :--- |
| **Orchestrator** | Frames criteria, plans waves, verifies results, and synthesizes final output. | GPT-5.6 (July 2026) | Never performs worker-level grunt work [agent_skills/advisor-orchestrator-worker/SKILL.md:24-26](). |
| **Worker** | Executes self-contained subtasks in parallel. Has tool access (web/file). | Gemini 3.5 Flash | Stateless; no shared context between workers [agent_skills/advisor-orchestrator-worker/README.md:14-14](). |
| **Advisor** | Strategic critic. Reviews plans before execution and drafts before shipping. | Claude Fable 5 | Never executes code; provides judgment only [agent_skills/advisor-orchestrator-worker/SKILL.md:71-76](). |

### Operational Workflow

The AOW skill follows a strict seven-step loop to ensure reliability and prevent context leaks [agent_skills/advisor-orchestrator-worker/SKILL.md:81-115]():

1.  **Frame**: Define the deliverable and 3-5 checkable success criteria.
2.  **Plan**: Decompose the task into parallelizable "waves" of subtasks.
3.  **Plan Review**: Mandatory consult with the **Advisor** using `references/advisor-consult.md`.
4.  **Delegate**: Dispatch **Workers** via the `agy` CLI or Gemini API.
5.  **Verify**: Every worker result is checked against its specific acceptance criteria. Results are marked `PASS`, `FIX`, or `ESCALATE`.
6.  **Synthesize**: Assemble verified components into the final deliverable.
7.  **Taste Pass**: Final **Advisor** review for risk and quality.

### Data Flow and Orchestration

The Orchestrator manages worker execution through bash-based subshells to ensure isolation. Briefs are written to temporary files to avoid shell-injection vulnerabilities [agent_skills/advisor-orchestrator-worker/SKILL.md:38-42]().

**AOW Implementation and Data Flow**

```mermaid
graph TD
    subgraph "Orchestrator Space (Host Agent)"
        A["Frame & Plan"] --> B["Advisor Consult #1"]
        B --> C["Wave Dispatcher"]
        C --> D["Verification Engine"]
        D -->|FIX| C
        D -->|PASS| E["Synthesis"]
        E --> F["Advisor Consult #2"]
        F --> G["Final Deliverable"]
    end

    subgraph "Worker Space (Parallel Execution)"
        C -->|temp file brief| W1["Worker 1 (agy)"]
        C -->|temp file brief| W2["Worker 2 (agy)"]
        C -->|temp file brief| W3["Worker 3 (Gemini API)"]
        W1 -->|output file| D
        W2 -->|output file| D
        W3 -->|output file| D
    end

    subgraph "Advisor Space (Strategic Review)"
        B -.->|stdin| ADV["Advisor (claude CLI)"]
        F -.->|stdin| ADV
        ADV -.->|300 word limit| B
        ADV -.->|300 word limit| F
    end
```

Sources: [agent_skills/advisor-orchestrator-worker/SKILL.md:34-115](), [agent_skills/advisor-orchestrator-worker/README.md:23-26](), [agent_skills/advisor-orchestrator-worker/references/worker-brief.md:1-26]()

---

## Scope Creep Detector

The Scope Creep Detector is a deterministic tool used to audit git diffs against a stated intent [agent_skills/scope-creep-detector/README.md:3-6](). It identifies unrelated changes that often accumulate during development, such as accidental CI edits or new dependencies.

### Key Detection Logic

The tool uses `scripts/scope_creep.py` to parse unified diffs and classify hunks based on several signals:
*   **Keyword Overlap**: Compares path names and hunk content against the "intent" string [agent_skills/scope-creep-detector/SKILL.md:93-95]().
*   **Dependency Auditing**: Detects changes in `package.json`, `requirements.txt`, and `pyproject.toml` [agent_skills/scope-creep-detector/scripts/scope_creep.py:196-218]().
*   **API Renames**: Flags changes to public function or class declarations [agent_skills/scope-creep-detector/SKILL.md:96-96]().
*   **Config/CI Edits**: Monitors `.github/`, `Dockerfile`, and build files [agent_skills/scope-creep-detector/scripts/scope_creep.py:173-183]().

### Integration Pattern

The agent runs the script locally and interprets the JSON output to provide a "Keep, Split, or Justify" recommendation [agent_skills/scope-creep-detector/SKILL.md:103-114]().

**Scope Creep Detection Pipeline**

```mermaid
graph LR
    subgraph "Input Space"
        INTENT["One-line Intent"]
        DIFF["Git Diff (Working/Staged/Base)"]
    end

    subgraph "Code Entity: scripts/scope_creep.py"
        PARSER["parse_diff()"]
        TOKEN["tokenize()"]
        CLASS["Classifiers"]
        
        DIFF --> PARSER
        INTENT --> TOKEN
        PARSER --> CLASS
        TOKEN --> CLASS
    end

    subgraph "Output Space"
        JSON["JSON Report"]
        REC["Keep/Split/Justify Table"]
        CLASS --> JSON
        JSON --> REC
    end
```

Sources: [agent_skills/scope-creep-detector/SKILL.md:17-101](), [agent_skills/scope-creep-detector/scripts/scope_creep.py:73-147](), [agent_skills/scope-creep-detector/README.md:29-35]()

---

## Commit Archaeologist

While `git blame` identifies *who* changed a line, the **Commit Archaeologist** reconstructs *why* the change exists [agent_skills/commit-archaeologist/README.md:3-4](). It performs forensic analysis of local git history to provide agents with context on "temporary" workarounds or linked issues.

### Forensic Capabilities

The core logic resides in `scripts/archaeologist.py`, which implements:
*   **Intent Classification**: Categorizes commits as `feat`, `fix`, `refactor`, `hotfix`, `revert`, or `merge` based on message patterns [agent_skills/commit-archaeologist/scripts/archaeologist.py:130-145]().
*   **Signal Detection**: Scans for issue references (e.g., `#123`), `TODO` tags, and keywords like "workaround" or "temporary" [agent_skills/commit-archaeologist/scripts/archaeologist.py:169-188]().
*   **Co-change Analysis**: Detects files that are frequently modified alongside the target file to identify hidden architectural coupling [agent_skills/commit-archaeologist/README.md:42-50]().

### Command Execution

Agents invoke the skill to analyze specific line ranges:
`python3 archaeologist.py <REPO> <FILE> --lines <A-B> --json` [agent_skills/commit-archaeologist/scripts/archaeologist.py:5-8]().

| Function | Purpose |
| :--- | :--- |
| `history_hashes()` | Retrieves the sequence of commits affecting a specific line range [agent_skills/commit-archaeologist/scripts/archaeologist.py:109-127](). |
| `classify_message()` | Determines the nature of the change (e.g., Bug Fix vs. Refactor) [agent_skills/commit-archaeologist/scripts/archaeologist.py:130-145](). |
| `intent_signals()` | Extracts evidence of reverts, workarounds, or issue links [agent_skills/commit-archaeologist/scripts/archaeologist.py:169-188](). |

Sources: [agent_skills/commit-archaeologist/README.md:3-10](), [agent_skills/commit-archaeologist/scripts/archaeologist.py:19-27](), [agent_skills/commit-archaeologist/scripts/archaeologist.py:109-200]()

---

# Page: Thinking Out Loud and Self-Improving Agent Skills

# Thinking Out Loud and Self-Improving Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/skill-evals.yml](.github/workflows/skill-evals.yml)
- [agent_skills/evals/thinking-out-loud/evals.json](agent_skills/evals/thinking-out-loud/evals.json)
- [agent_skills/evals/thinking-out-loud/trigger-cases.json](agent_skills/evals/thinking-out-loud/trigger-cases.json)
- [agent_skills/self-improving-agent-skills/README.md](agent_skills/self-improving-agent-skills/README.md)
- [agent_skills/thinking-out-loud/README.md](agent_skills/thinking-out-loud/README.md)
- [agent_skills/thinking-out-loud/SKILL.md](agent_skills/thinking-out-loud/SKILL.md)
- [agent_skills/thinking-out-loud/references/echo-format.md](agent_skills/thinking-out-loud/references/echo-format.md)

</details>



This page documents two advanced capabilities within the Agent Skills framework: the **Thinking Out Loud** skill for transparent reasoning and audit traces, and the **Self-Improving Agent Skills** system, a multi-agent environment designed to iteratively optimize agent prompts and performance.

## 1. Thinking Out Loud Skill

The **Thinking Out Loud** skill acts as a communication contract between a user and a coding agent, specifically designed for long, messy, or voice-dictated inputs [agent_skills/thinking-out-loud/README.md:1-7](). It prevents the common failure mode where an LLM confidently fills gaps or ignores mid-ramble reversals, leading to incorrect work that is only discovered much later [agent_skills/thinking-out-loud/SKILL.md:26-34]().

### Core Implementation Principles
The skill enforces a strict protocol before any technical work begins:
*   **Act on Nothing**: The agent is prohibited from editing files, writing code, or creating plans until a structured "echo brief" is approved [agent_skills/thinking-out-loud/SKILL.md:60-61]().
*   **Quarantined Inferences**: The agent must separate its own guesses and inferences from the user's explicit words to ensure the user verifies what the model *believes*, not just what it *doubts* [agent_skills/thinking-out-loud/SKILL.md:46-49]().
*   **Reversal Tracking**: Mid-message reversals (e.g., "actually no, scrap that") are logged in a ledger rather than being silently averaged [agent_skills/thinking-out-loud/SKILL.md:65-66]().

### Echo Brief Structure
The output format is a dense, scannable markdown template designed to be audited in seconds [agent_skills/thinking-out-loud/references/echo-format.md:3-4]().

| Section | Content Description |
| :--- | :--- |
| **Mission** | A single sentence capturing the ultimate goal [agent_skills/thinking-out-loud/SKILL.md:97-98](). |
| **Locked** | A list of explicit decisions and constraints, marking top priorities [agent_skills/thinking-out-loud/SKILL.md:99-100](). |
| **Open** | Questions raised by the ramble that remain unanswered [agent_skills/thinking-out-loud/SKILL.md:101](). |
| **Ledger** | A log of "Flipped" positions and "Parked" tangents [agent_skills/thinking-out-loud/SKILL.md:102-103](). |
| **My Additions** | A list of "Inferred" and "Guessed" items added by the model [agent_skills/thinking-out-loud/SKILL.md:104-106](). |

### Operational Modes
1.  **Direct Echo**: Triggered by voice preambles (e.g., "switching to speech recognition") or unpunctuated streams [agent_skills/evals/thinking-out-loud/trigger-cases.json:12-22]().
2.  **Capture Mode**: Used for multi-message rambles. The agent replies only with "Listening..." until a sentinel like "done" is received [agent_skills/thinking-out-loud/SKILL.md:133-148]().
3.  **Targeted Interview**: An optional follow-up where the agent asks one question at a time (max 5) based only on the "Open" or "Guessed" sections [agent_skills/thinking-out-loud/SKILL.md:121-132]().

**Sources:**
*   [agent_skills/thinking-out-loud/README.md]()
*   [agent_skills/thinking-out-loud/SKILL.md]()
*   [agent_skills/thinking-out-loud/references/echo-format.md]()
*   [agent_skills/evals/thinking-out-loud/trigger-cases.json]()
*   [agent_skills/evals/thinking-out-loud/evals.json]()

---

## 2. Self-Improving Agent Skills System

The **Self-Improving Agent Skills** system is an automated optimization pipeline that uses a multi-agent team to refine skill prompts. It is built using the **Google ADK (Agent Development Kit)** and **Gemini** [agent_skills/self-improving-agent-skills/README.md:3-5]().

### Multi-Agent Architecture
The system employs three specialized ADK agents that collaborate in an iterative loop to improve a skill's performance against test scenarios [agent_skills/self-improving-agent-skills/README.md:10-16]().

**Agent Roles and Logic Flow**
```mermaid
graph TD
    subgraph "ADK Multi-Agent Team"
        Executor["Executor Agent"]
        Analyst["Analyst Agent"]
        Mutator["Mutator Agent"]
    end

    Start["Skill Zip Upload"] --> Executor
    Executor -- "Generates" --> Scenarios["Test Scenarios & Evals"]
    Scenarios -- "Baseline Run" --> Executor
    
    subgraph "Optimization Loop"
        Executor -- "Scores Failures" --> Analyst
        Analyst -- "Mutation Strategy (JSON)" --> Mutator
        Mutator -- "Surgical Prompt Fix" --> Executor
        Executor -- "Re-evaluates" --> Check{Score Improved?}
        Check -- "Yes" --> Keep["Keep Change"]
        Check -- "No" --> Revert["Revert Change"]
    end
    
    Keep --> Final["Improved SKILL.md"]
    Revert --> Final
```
**Sources:**
*   [agent_skills/self-improving-agent-skills/README.md:10-34]()

### Backend and Frontend Integration
The application is split into a FastAPI backend and a Next.js frontend, communicating via Server-Sent Events (SSE) for real-time updates [agent_skills/self-improving-agent-skills/README.md:37-59]().

**System Component Mapping**
| System Name | Code Entity / File | Responsibility |
| :--- | :--- | :--- |
| **Optimization Engine** | `adk_optimizer.py` | Orchestrates the Executor, Analyst, and Mutator agents [agent_skills/self-improving-agent-skills/README.md:41](). |
| **REST API** | `app.py` | Handles file uploads, SSE streaming, and session management [agent_skills/self-improving-agent-skills/README.md:40](). |
| **Agent Implementation** | `Google ADK` | Provides the framework for structured output and agent coordination [agent_skills/self-improving-agent-skills/README.md:58](). |
| **Frontend UI** | `src/components/` | React components for Upload, Config, and Results steps [agent_skills/self-improving-agent-skills/README.md:46](). |

**Sources:**
*   [agent_skills/self-improving-agent-skills/README.md:37-60]()

### Optimization Logic
The system follows a specific mutation strategy to ensure targeted improvements:
1.  **Analysis**: The `Analyst` agent uses Pydantic `output_schema` to return structured JSON identifying root causes [agent_skills/self-improving-agent-skills/README.md:22]().
2.  **Strategies**: The `Analyst` picks from strategies such as `add_example`, `add_constraint`, `restructure`, or `add_edge_case` [agent_skills/self-improving-agent-skills/README.md:29]().
3.  **Mutation**: The `Mutator` agent applies exactly **one** surgical change to the `SKILL.md` prompt per round [agent_skills/self-improving-agent-skills/README.md:23-30]().
4.  **Verification**: The `Executor` re-runs the skill. Changes are only committed if the pass rate improves [agent_skills/self-improving-agent-skills/README.md:31-33]().

**Sources:**
*   [agent_skills/self-improving-agent-skills/README.md:17-34]()

---

## 3. Skill Evaluation and CI/CD

All skills, including Thinking Out Loud, are subjected to deterministic evaluations and linting via GitHub Actions to ensure they adhere to the `SKILL.md` specification and security standards.

**CI/CD Pipeline Flow**
```mermaid
graph LR
    subgraph "GitHub Actions (.github/workflows/skill-evals.yml)"
        Lint["skill_lint.py (Strict)"]
        Eval["test_*.py (Deterministic)"]
        Scan["skill_scanner.py (Security)"]
        Trigger["run_trigger_evals.py"]
    end

    PR["Pull Request (agent_skills/**)"] --> Lint
    PR --> Eval
    PR --> Scan
    PR --> Trigger
    
    Lint -- "Validates" --> SkillMD["SKILL.md Spec"]
    Eval -- "Executes" --> EvalsJSON["evals.json"]
    Trigger -- "Tests" --> TriggerJSON["trigger-cases.json"]
```

**Key CI Components:**
*   **Skill Linting**: Validates every skill against the standard `SKILL.md` YAML frontmatter and structure [ .github/workflows/skill-evals.yml:45-56]().
*   **Trigger Routing**: Ensures that "positive" triggers (actual rambles) are correctly distinguished from "near-misses" (structured documents or short requests) [ .github/workflows/skill-evals.yml:69-79]().
*   **Security Scanning**: Scans for supply-chain vulnerabilities and prompt injection patterns in new skills [ .github/workflows/skill-evals.yml:58-67]().

**Sources:**
*   [.github/workflows/skill-evals.yml:1-79]()
*   [agent_skills/evals/thinking-out-loud/trigger-cases.json]()

---

# Page: AI Agent Framework Crash Courses

# AI Agent Framework Crash Courses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md](ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_3_tool_execution_callbacks/README.md](ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_3_tool_execution_callbacks/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md](ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/README.md](ai_agent_framework_crash_course/google_adk_crash_course/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/1_personal_assistant_agent/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/1_personal_assistant_agent/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/2_1_support_ticket_agent/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/2_1_support_ticket_agent/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_1_execution_methods/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_1_execution_methods/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_2_conversation_management/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_2_conversation_management/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration/requirements.txt)

</details>



This section provides a structured learning path for two major AI agent orchestration frameworks: the **Google Agent Development Kit (ADK)** and the **OpenAI Agents SDK**. These courses are designed to transition developers from basic single-agent setups to complex, multi-agent production systems.

## Overview

The crash courses are organized into progressive modules that cover the lifecycle of agent development, including:
*   **Foundations**: Starter agents and basic LLM interactions.
*   **Structure**: Type-safe outputs using Pydantic and structured data validation.
*   **Capabilities**: Tool use, external API integration, and Model Context Protocol (MCP).
*   **State Management**: Persistent sessions, memory banks, and conversation history.
*   **Orchestration**: Multi-agent patterns such as sequential pipelines, loops, and parallel execution.

### Framework Comparison

| Feature | Google ADK | OpenAI Agents SDK |
| :--- | :--- | :--- |
| **Primary Model** | Gemini (e.g., `gemini-3-flash-preview`) | OpenAI GPT-4o / o1 |
| **Orchestration** | Graph-based and Sequential | Handoffs and Delegations |
| **Persistence** | `DatabaseSessionService` (SQLite/Cloud) | Built-in Session Management |
| **Extension** | Plugins and Callbacks | Tracing and Observability |

---

## Google ADK Crash Course

The Google ADK course focuses on a modular, model-agnostic approach to building agents optimized for the Gemini ecosystem. It emphasizes flexible orchestration where workflows can be defined as deterministic pipelines or dynamic LLM-driven routes [ai_agent_framework_crash_course/google_adk_crash_course/README.md:8-18]().

### ADK Core Architecture
The framework relies on a structured lifecycle for managing interactions, state, and memory.

**ADK Session Runtime Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'I want to go to Paris'"]
    end

    subgraph "Code Entity Space"
        SessionInit["Session Creation"]
        SessionSvc["InMemorySessionService"]
        StateObj["State & Memory"]
        EventLog["Event Type: user_input"]
        
        SessionInit --> SessionSvc
        SessionSvc --> StateObj
        UserPrompt -.-> EventLog
        EventLog --> StateObj
    end
```
Sources: [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md:95-125]()

For a detailed breakdown of all 9 modules, including tool use and multi-agent patterns, see the **[Google ADK Crash Course](#9.1)**.

---

## OpenAI Agents SDK Crash Course

The OpenAI Agents SDK course covers the development of agents using OpenAI's native orchestration library. It highlights advanced features like **Handoffs** (transferring control between specialized agents) and **Voice** (real-time audio interaction) [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime/requirements.txt:1-3]().

### Orchestration and Observability
The SDK provides native support for tracing agent execution and managing context across complex handoff scenarios.

**Agent Handoff and Tracing Pattern**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Request["'Talk to billing'"]
    end

    subgraph "Code Entity Space"
        AgentA["Agent(name='Support')"]
        Handoff["handoff_to_billing()"]
        AgentB["Agent(name='Billing')"]
        Tracing["openai-agents[tracing]"]

        Request -.-> AgentA
        AgentA --> Handoff
        Handoff --> AgentB
        AgentA -.-> Tracing
        AgentB -.-> Tracing
    end
```
Sources: [ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/requirements.txt:1-5](), [ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/requirements.txt:1-4]()

For details on session management, guardrails, and voice implementation, see the **[OpenAI Agents SDK Crash Course](#9.2)**.

---

## Learning Path Summary

| Level | Google ADK Modules | OpenAI SDK Modules |
| :--- | :--- | :--- |
| **Basics** | Starter Agent, Model Agnostic | Starter Agent, Execution Methods |
| **Intermediate** | Structured Output, Tool Use | Structured Output, Context Management |
| **Advanced** | Memory, Callbacks, Plugins | Handoffs, Multi-Agent Orchestration |
| **Production** | Multi-Agent Patterns (Loop/Parallel) | Tracing, Voice, Guardrails |

Sources: [ai_agent_framework_crash_course/google_adk_crash_course/README.md:24-70](), [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md:130-141]()

---

# Page: Google ADK Crash Course

# Google ADK Crash Course

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/multi_agent_apps/ai_email_gtm_outreach_agent/README.md](advanced_ai_agents/multi_agent_apps/ai_email_gtm_outreach_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md](ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_3_tool_execution_callbacks/README.md](ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_3_tool_execution_callbacks/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md](ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/7_plugins/.env.example](ai_agent_framework_crash_course/google_adk_crash_course/7_plugins/.env.example)
- [ai_agent_framework_crash_course/google_adk_crash_course/7_plugins/README.md](ai_agent_framework_crash_course/google_adk_crash_course/7_plugins/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/7_plugins/agent.py](ai_agent_framework_crash_course/google_adk_crash_course/7_plugins/agent.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/7_plugins/app.py](ai_agent_framework_crash_course/google_adk_crash_course/7_plugins/app.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/7_plugins/requirements.txt](ai_agent_framework_crash_course/google_adk_crash_course/7_plugins/requirements.txt)
- [ai_agent_framework_crash_course/google_adk_crash_course/8_simple_multi_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/8_simple_multi_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/8_simple_multi_agent/multi_agent_researcher/.env.example](ai_agent_framework_crash_course/google_adk_crash_course/8_simple_multi_agent/multi_agent_researcher/.env.example)
- [ai_agent_framework_crash_course/google_adk_crash_course/8_simple_multi_agent/multi_agent_researcher/__init__.py](ai_agent_framework_crash_course/google_adk_crash_course/8_simple_multi_agent/multi_agent_researcher/__init__.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/8_simple_multi_agent/multi_agent_researcher/agent.py](ai_agent_framework_crash_course/google_adk_crash_course/8_simple_multi_agent/multi_agent_researcher/agent.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/8_simple_multi_agent/requirements.txt](ai_agent_framework_crash_course/google_adk_crash_course/8_simple_multi_agent/requirements.txt)
- [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/agent.py](ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/agent.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_2_loop_agent/.env.example](ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_2_loop_agent/.env.example)
- [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_2_loop_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_2_loop_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_2_loop_agent/agent.py](ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_2_loop_agent/agent.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_2_loop_agent/app.py](ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_2_loop_agent/app.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_3_parallel_agent/.env.example](ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_3_parallel_agent/.env.example)
- [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_3_parallel_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_3_parallel_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_3_parallel_agent/agent.py](ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_3_parallel_agent/agent.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_3_parallel_agent/app.py](ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_3_parallel_agent/app.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/README.md](ai_agent_framework_crash_course/google_adk_crash_course/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/README.md](ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/multi_agent_web_researcher/.env.example](ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/multi_agent_web_researcher/.env.example)
- [ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/multi_agent_web_researcher/__init__.py](ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/multi_agent_web_researcher/__init__.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/multi_agent_web_researcher/research_agent.yaml](ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/multi_agent_web_researcher/research_agent.yaml)
- [ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/multi_agent_web_researcher/root_agent.yaml](ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/multi_agent_web_researcher/root_agent.yaml)
- [ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/multi_agent_web_researcher/summary_agent.yaml](ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/multi_agent_web_researcher/summary_agent.yaml)
- [ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/requirements.txt](ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/agent.py](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/agent.py)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/agent.py](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/agent.py)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/1_personal_assistant_agent/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/1_personal_assistant_agent/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/2_1_support_ticket_agent/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/2_1_support_ticket_agent/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_1_execution_methods/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_1_execution_methods/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_2_conversation_management/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_2_conversation_management/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_3_run_configuration/agent.py](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_3_run_configuration/agent.py)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/agent_runner.py](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/agent_runner.py)

</details>



The Google Agent Development Kit (ADK) is a modular, model-agnostic framework designed for developing and deploying AI agents. It is optimized for the Gemini ecosystem but supports flexible orchestration through workflow agents and dynamic routing [ai_agent_framework_crash_course/google_adk_crash_course/README.md:8-18](). This page documents the technical implementation of the 9-module tutorial series, covering foundational concepts through advanced multi-agent patterns.

## 1. Core Agent Implementation

The foundational building block of the ADK is the `LlmAgent` class, which encapsulates the model configuration, system instructions, and available tools. Agents are executed via a `Runner`, which manages the application lifecycle and session state [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py:18-30]().

### Model Agnostic Design
While optimized for Gemini (e.g., `gemini-3-flash-preview`), ADK is designed to be model-agnostic, supporting integrations with OpenAI and Anthropic Claude [ai_agent_framework_crash_course/google_adk_crash_course/README.md:31-34]().

### Structured Output
ADK leverages Pydantic schemas to ensure type-safe responses. This is critical for applications like customer support ticket generation or email validation where data consistency is required [ai_agent_framework_crash_course/google_adk_crash_course/README.md:35-38]().

## 2. Tool Use and MCP Integration

ADK supports built-in tools (search, code execution), custom Python functions, and third-party integrations [ai_agent_framework_crash_course/google_adk_crash_course/README.md:39-42]().

### Model Context Protocol (MCP)
The `MCPToolset` class acts as a bridge between ADK agents and external MCP servers. It automatically discovers tools and translates them into ADK-compatible formats using either Standard I/O or Server-Sent Events (SSE) [ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md:31-49]().

### ADK-to-Code Mapping: Tools
| Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| Custom Tool | `@function_tool` | [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/agent.py:36-37]() |
| MCP Bridge | `MCPToolset` | [ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md:126-130]() |
| Search Tool | `google_search` | [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/agent.py:6]() |
| Agent as Tool | `AgentTool` | [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/agent.py:46]() |

**Sources:** [ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md:13-36](), [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/agent.py:15-47]()

## 3. Memory and Session Management

Memory in ADK is handled through session services that track conversation history and state [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md:15-18]().

*   **InMemorySessionService**: Used for temporary, non-persistent interactions [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md:132-136]().
*   **DatabaseSessionService**: Provides persistence using SQLite or other databases. It stores `conversation_history` and `state` across program restarts [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py:13-15](), [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py:44-49]().

### Session Runtime Flow
The `Runner` uses `runner.run_async` to process messages within a specific `session_id`. The service retrieves or creates the session state before the LLM processes the `new_message` [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py:32-63]().

### Diagram: Session Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["'My name is Bob'"]
    end

    subgraph "Code Entity Space"
        DS["DatabaseSessionService"]
        R["Runner"]
        LA["LlmAgent"]
        SQL["sqlite:///sessions.db"]
    end

    UserMsg --> R
    R -- "get_session(user_id, session_id)" --> DS
    DS -- "SELECT state" --> SQL
    SQL -- "JSON state" --> DS
    DS -- "conversation_history" --> R
    R -- "run_async(new_message)" --> LA
    LA -- "Final Response" --> R
    R -- "Update State" --> DS
    DS -- "INSERT/UPDATE" --> SQL
```
**Sources:** [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py:12-69](), [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md:98-126]()

## 4. Callbacks and Plugins

Callbacks allow developers to hook into the agent lifecycle without modifying core logic [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md:8-11]().

*   **Lifecycle Callbacks**: `on_start` and `on_end` monitor agent initialization and cleanup [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md:105-120]().
*   **LLM Callbacks**: `on_llm_request` and `on_llm_response` track token usage and model performance [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md:122-137]().
*   **Tool Callbacks**: `on_tool_start` and `on_tool_end` monitor function parameters and execution results [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md:139-155]().

Plugins extend this by managing cross-cutting concerns like global analytics, error handling, and request modification [ai_agent_framework_crash_course/google_adk_crash_course/README.md:54-58]().

**Sources:** [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md:37-39](), [ai_agent_framework_crash_course/google_adk_crash_course/README.md:49-58]()

## 5. Multi-Agent Patterns

ADK supports sophisticated coordination between specialized agents through defined orchestration patterns.

### Sequential Pattern
The `SequentialAgent` executes a deterministic pipeline where the output of one sub-agent becomes the input for the next [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/README.md:67]().

**Implementation Example:**
A Business Intelligence team consisting of:
1.  `market_researcher` (uses `search_agent` tool) [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/agent.py:33-47]()
2.  `swot_analyzer` [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/agent.py:49-61]()
3.  `strategy_formulator` [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/agent.py:63-75]()
4.  `implementation_planner` [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/agent.py:77-89]()

These are orchestrated by a single `SequentialAgent` named `business_intelligence_team` [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/agent.py:92-101]().

### Loop and Parallel Patterns
*   **Loop Agent**: Iterative refinement with an explicit stop condition, such as a tweet crafting loop [ai_agent_framework_crash_course/google_adk_crash_course/README.md:68]().
*   **Parallel Agent**: Executes multiple sub-agents concurrently and merges their results for final synthesis [ai_agent_framework_crash_course/google_adk_crash_course/README.md:69]().

### Diagram: Multi-Agent Workflow (Sequential)
```mermaid
graph LR
    subgraph "Orchestrator: SequentialAgent"
        direction TB
        A["market_researcher"]
        B["swot_analyzer"]
        C["strategy_formulator"]
        D["implementation_planner"]
    end

    subgraph "Tools"
        ST["search_agent (AgentTool)"]
        GS["google_search"]
    end

    Input["Topic"] --> A
    A -- "AgentTool" --> ST
    ST -- "google_adk.tools" --> GS
    A -- "Market Data" --> B
    B -- "SWOT Matrix" --> C
    C -- "Strategic Plan" --> D
    D --> Output["Final Roadmap"]
```
**Sources:** [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/agent.py:91-101](), [ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent/agent.py:15-47]()

---

# Page: OpenAI Agents SDK Crash Course

# OpenAI Agents SDK Crash Course

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/agent.py](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/agent.py)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/agent.py](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/agent.py)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_3_run_configuration/agent.py](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_3_run_configuration/agent.py)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/agent_runner.py](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/agent_runner.py)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/5_context_management/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/5_context_management/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/6_guardrails_validation/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/6_guardrails_validation/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration/requirements.txt)

</details>



This page documents the 11-module OpenAI Agents SDK tutorial series, a comprehensive guide to building, orchestrating, and deploying AI agents using OpenAI's specialized framework. The course covers the lifecycle of agent development from basic starters to complex multi-agent systems with safety guardrails and voice capabilities.

## 1. Core Architecture and Starter Agents

The OpenAI Agents SDK is built around the `Agent` class, which encapsulates instructions, tools, and model configuration. The execution is handled by the `Runner` class, which manages the interaction loop between the user and the agent.

### Data Flow: Basic Agent Execution
The following diagram illustrates the transition from natural language input to the SDK's execution entities.

**Agent Execution Lifecycle**
```mermaid
graph TD
    User["User Input (Natural Language)"] --> Runner["Runner.run() / Runner.run_async()"]
    Runner --> AgentInstance["Agent Object (instructions, model)"]
    AgentInstance --> LLM["OpenAI LLM (GPT-4o/o1)"]
    LLM --> ToolCheck{"Tool Call Needed?"}
    ToolCheck -- "Yes" --> ToolExec["Function Execution"]
    ToolExec --> LLM
    ToolCheck -- "No" --> FinalResponse["Final Agent Output"]
    FinalResponse --> User
```
**Sources:** [ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/requirements.txt:1-4](), [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/agent_runner.py:1-20]()

## 2. Structured Output and Tool Use

Agents can be constrained to return data in specific formats using Pydantic models. This is achieved by setting the `output_type` attribute on the `Agent` class.

*   **Structured Output**: Uses Pydantic models to define the schema of the agent's response [ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/requirements.txt:4-5]().
*   **Tool Integration**: Agents can be provided with a list of functions in the `tools` parameter. The SDK handles the conversion of Python type hints into JSON schema for the LLM.

**Sources:** [ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/README.md:1-20](), [ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/requirements.txt:4-5]()

## 3. Execution Methods and Context Management

The SDK provides multiple ways to execute agents depending on the application's needs:
1.  **Synchronous**: `Runner.run()` for simple scripts.
2.  **Asynchronous**: `Runner.run_async()` for streaming and high-concurrency environments.
3.  **Configurable**: `RunConfig` allows for overriding model parameters (temperature, max tokens) at runtime [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_3_run_configuration/agent.py:1-15]().

Context management is handled via the `ctx` object passed to tools and guardrails, allowing agents to access stateful information about the current execution [ai_agent_framework_crash_course/openai_sdk_crash_course/5_context_management/README.md:1-10]().

**Sources:** [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/README.md:1-15](), [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/agent_runner.py:1-20]()

## 4. Guardrails and Validation

Guardrails are automated safety mechanisms that validate inputs and outputs. They are implemented using decorators: `@input_guardrail` and `@output_guardrail` [ai_agent_framework_crash_course/openai_sdk_crash_course/6_guardrails_validation/README.md:26-54]().

### Guardrail Tripwire System
If a guardrail determines a violation, it triggers a "tripwire" which halts execution and raises a specific exception.

| Guardrail Type | Decorator | Exception Raised |
| :--- | :--- | :--- |
| **Input** | `@input_guardrail` | `InputGuardrailTripwireTriggered` |
| **Output** | `@output_guardrail` | `OutputGuardrailTripwireTriggered` |

**Guardrail Logic Flow**
```mermaid
graph LR
    Input["'Solve 2x+5=15'"] --> IG["@input_guardrail (homework_detector)"]
    IG -- "Violation Found" --> Tripwire["GuardrailFunctionOutput(tripwire_triggered=True)"]
    Tripwire --> Error["Raise InputGuardrailTripwireTriggered"]
    IG -- "Safe" --> AgentProc["Agent Processing"]
    AgentProc --> OG["@output_guardrail (safety_check)"]
    OG -- "Safe" --> Success["Final Response"]
```
**Sources:** [ai_agent_framework_crash_course/openai_sdk_crash_course/6_guardrails_validation/README.md:14-54](), [ai_agent_framework_crash_course/openai_sdk_crash_course/6_guardrails_validation/README.md:162-171]()

## 5. Sessions and Persistence

While the OpenAI Agents SDK manages ephemeral session state, persistent memory across restarts requires integration with a database. The pattern involves using a `DatabaseSessionService` (as seen in ADK patterns) or custom session handlers to store conversation history [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py:12-23]().

Key components:
*   **Session ID**: Unique identifier for a conversation thread [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py:34-40]().
*   **Session State**: A dictionary or database record containing `conversation_history` [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py:44-49]().

**Sources:** [ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions/README.md:1-10](), [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/agent.py:12-49]()

## 6. Multi-Agent Orchestration and Handoffs

Complex tasks are handled by multiple specialized agents. The SDK supports two primary patterns:
1.  **Handoffs**: An agent explicitly transfers control to another agent using a tool [ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/README.md:1-10]().
2.  **Orchestration**: A lead agent coordinates several worker agents to complete a multi-step workflow [ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration/README.md:1-10]().

**Sources:** [ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/requirements.txt:1-5](), [ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration/requirements.txt:1-4]()

## 7. Voice Agents

The SDK supports voice interaction through three distinct patterns:
*   **Static**: Processing pre-recorded audio files [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/README.md:1-10]().
*   **Streamed**: Real-time audio streaming with low latency [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/README.md:1-10]().
*   **Realtime API**: Direct integration with OpenAI's Realtime API for high-fidelity voice-to-voice interaction [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime/README.md:1-10]().

**Sources:** [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/requirements.txt:1-7](), [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/requirements.txt:1-7](), [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime/requirements.txt:1-3]()

## 8. Tracing and Observability

Observability is implemented to track agent performance, tool execution, and guardrail triggers. This involves logging the `RunContext` and monitoring events emitted during `Runner.run_async()` [ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/README.md:1-10]().

**Sources:** [ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/requirements.txt:1-4]()

---

# Page: Starter AI Agents

# Starter AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_llm_apps/chat_with_X_tutorials/chat_with_research_papers/chat_arxiv_llama3.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_research_papers/chat_arxiv_llama3.py)
- [advanced_llm_apps/cursor_ai_experiments/multi_agent_researcher.py](advanced_llm_apps/cursor_ai_experiments/multi_agent_researcher.py)
- [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_app.py](advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_app.py)
- [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_demo.py](advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_demo.py)
- [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py](starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py)
- [starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py](starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py)
- [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py](starter_ai_agents/ai_music_generator_agent/music_generator_agent.py)
- [starter_ai_agents/ai_music_generator_agent/requirements.txt](starter_ai_agents/ai_music_generator_agent/requirements.txt)
- [starter_ai_agents/ai_travel_agent/README.MD](starter_ai_agents/ai_travel_agent/README.MD)
- [starter_ai_agents/ai_travel_agent/local_travel_agent.py](starter_ai_agents/ai_travel_agent/local_travel_agent.py)
- [starter_ai_agents/ai_travel_agent/requirements.txt](starter_ai_agents/ai_travel_agent/requirements.txt)
- [starter_ai_agents/ai_travel_agent/travel_agent.py](starter_ai_agents/ai_travel_agent/travel_agent.py)

</details>



The **Starter AI Agents** section provides a collection of simple, single-file applications designed to introduce developers to various AI agent patterns. These applications cover diverse use cases ranging from creative media generation to automated data analysis and travel planning.

These starters primarily leverage the **Agno** (formerly Phidata) framework to orchestrate LLMs, tools, and user interfaces via **Streamlit**.

## High-Level Architecture

The starter agents generally follow a "Model-Tool-UI" pattern. The LLM acts as the reasoning engine, connected to specialized tools (e.g., Google Search, DuckDB, or ModelsLab), and presented through a Streamlit frontend.

### Natural Language to Code Mapping
The following diagram illustrates how natural language user requests are mapped to specific code entities within the starter agent implementations.

| Natural Language Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Travel Researcher** | `Agent(name="Researcher", ...)` | [starter_ai_agents/ai_travel_agent/travel_agent.py:76-95]() |
| **Data Analyst** | `Agent(system_message="You are an expert data analyst.", ...)` | [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:82-87]() |
| **Music Generator** | `Agent(name="ModelsLab Music Agent", ...)` | [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:23-40]() |
| **Sandbox Execution** | `Sandbox(api_key=...)` | [starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py:150-150]() |

### Starter Agent Workflow
The diagram below demonstrates the standard execution flow for a multi-agent starter application, such as the Travel Planner.

```mermaid
graph TD
    User["User Input (Streamlit)"] --> Researcher["researcher (Agent)"]
    Researcher --> Serp["SerpApiTools"]
    Serp --> Results["research_results (RunOutput)"]
    Results --> Planner["planner (Agent)"]
    Planner --> Itinerary["st.session_state.itinerary"]
    Itinerary --> ICS["generate_ics_content()"]
    ICS --> Download["st.download_button"]

    subgraph "Logic Layer"
    Researcher
    Planner
    end

    subgraph "Tooling"
    Serp
    ICS
    end
```
**Sources:** [starter_ai_agents/ai_travel_agent/travel_agent.py:76-158](), [starter_ai_agents/ai_travel_agent/local_travel_agent.py:12-59]()

## Sub-Topic Overview

The starter agents are categorized into two main groups based on their functional focus:

### Creative and Lifestyle Agents
These agents focus on generating media and providing lifestyle support. They demonstrate how to integrate multimodal tools and external APIs for creative outputs.
*   **Music Generation:** Uses `ModelsLabTools` to generate MP3 files from text prompts [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:27-27]().
*   **Multimodal Reasoning:** Starter implementations for vision and audio-based tasks.

For details, see [Creative and Lifestyle Agents](#10.1).

### Data, Finance, and Research Agents
These agents focus on utility, information retrieval, and structured data processing.
*   **Data Analysis:** Uses `DuckDbTools` and `PandasTools` to query uploaded CSV/Excel files via SQL [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:73-87]().
*   **Data Visualization:** Integrates the `e2b_code_interpreter` to execute generated Python code in a secure sandbox for chart generation [starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py:15-21]().
*   **Travel Planning:** A two-agent system (Researcher and Planner) that generates itineraries and exports them to `.ics` calendar format [starter_ai_agents/ai_travel_agent/travel_agent.py:76-115]().
*   **Research:** Basic agents using `ArxivTools` to query scientific papers [advanced_llm_apps/chat_with_X_tutorials/chat_with_research_papers/chat_arxiv_llama3.py:5-15]().

For details, see [Data, Finance, and Research Agents](#10.2).

## Implementation Summary

| Agent Type | Primary Framework | Tools Used | Model Options |
| :--- | :--- | :--- | :--- |
| **Travel** | Agno | `SerpApiTools`, `icalendar` | GPT-4o, Llama-3.2 (Local) |
| **Data Analyst** | Agno | `DuckDbTools`, `PandasTools` | GPT-4o |
| **Data Viz** | Custom/Together | `e2b_code_interpreter` | Llama-3.1-405B, DeepSeek V3 |
| **Music** | Agno | `ModelsLabTools` | GPT-4o |
| **Researcher** | CrewAI | Search, Writing, Editing Tasks | GPT-4o-mini |

**Sources:** [starter_ai_agents/ai_travel_agent/travel_agent.py:7-9](), [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:5-8](), [starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py:14-15](), [advanced_llm_apps/cursor_ai_experiments/multi_agent_researcher.py:2-3]()

---

# Page: Creative and Lifestyle Agents

# Creative and Lifestyle Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1/README.md](advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1/README.md)
- [advanced_ai_agents/autonomous_game_playing_agent_apps/ai_chess_agent/README.md](advanced_ai_agents/autonomous_game_playing_agent_apps/ai_chess_agent/README.md)
- [advanced_ai_agents/multi_agent_apps/agent_teams/ai_teaching_agent_team/README.md](advanced_ai_agents/multi_agent_apps/agent_teams/ai_teaching_agent_team/README.md)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_research_papers/chat_arxiv_llama3.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_research_papers/chat_arxiv_llama3.py)
- [advanced_llm_apps/cursor_ai_experiments/multi_agent_researcher.py](advanced_llm_apps/cursor_ai_experiments/multi_agent_researcher.py)
- [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_app.py](advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_app.py)
- [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_demo.py](advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_demo.py)
- [starter_ai_agents/ai_blog_to_podcast_agent/blog_to_podcast_agent.py](starter_ai_agents/ai_blog_to_podcast_agent/blog_to_podcast_agent.py)
- [starter_ai_agents/ai_blog_to_podcast_agent/requirements.txt](starter_ai_agents/ai_blog_to_podcast_agent/requirements.txt)
- [starter_ai_agents/ai_breakup_recovery_agent/README.md](starter_ai_agents/ai_breakup_recovery_agent/README.md)
- [starter_ai_agents/ai_breakup_recovery_agent/ai_breakup_recovery_agent.py](starter_ai_agents/ai_breakup_recovery_agent/ai_breakup_recovery_agent.py)
- [starter_ai_agents/ai_breakup_recovery_agent/requirements.txt](starter_ai_agents/ai_breakup_recovery_agent/requirements.txt)
- [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py](starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py)
- [starter_ai_agents/ai_data_visualisation_agent/README.md](starter_ai_agents/ai_data_visualisation_agent/README.md)
- [starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py](starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py)
- [starter_ai_agents/ai_meme_generator_agent_browseruse/README.md](starter_ai_agents/ai_meme_generator_agent_browseruse/README.md)
- [starter_ai_agents/ai_music_generator_agent/README.md](starter_ai_agents/ai_music_generator_agent/README.md)
- [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py](starter_ai_agents/ai_music_generator_agent/music_generator_agent.py)
- [starter_ai_agents/ai_music_generator_agent/requirements.txt](starter_ai_agents/ai_music_generator_agent/requirements.txt)
- [starter_ai_agents/ai_startup_trend_analysis_agent/README.md](starter_ai_agents/ai_startup_trend_analysis_agent/README.md)
- [starter_ai_agents/multimodal_ai_agent/README.md](starter_ai_agents/multimodal_ai_agent/README.md)
- [starter_ai_agents/multimodal_ai_agent/multimodal_reasoning_agent.py](starter_ai_agents/multimodal_ai_agent/multimodal_reasoning_agent.py)
- [starter_ai_agents/multimodal_ai_agent/requirements.txt](starter_ai_agents/multimodal_ai_agent/requirements.txt)
- [voice_ai_agents/ai_audio_tour_agent/README.md](voice_ai_agents/ai_audio_tour_agent/README.md)
- [voice_ai_agents/customer_support_voice_agent/README.md](voice_ai_agents/customer_support_voice_agent/README.md)

</details>



This page documents a suite of starter AI agents designed for creative expression and lifestyle management. These applications leverage various modalities—including audio generation, browser automation for meme creation, content transformation (blog-to-podcast), and emotional support—to demonstrate the versatility of the Agno framework and integrated third-party APIs.

## Music Generator Agent

The **ModelsLab Music Generator** is a Streamlit-based application that utilizes the `ModelsLabTools` to generate instrumental music tracks from natural language descriptions [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:18-19]().

### Technical Implementation
The agent is configured with `gpt-4o` as the reasoning engine and uses `ModelsLabTools` for the heavy lifting of media generation [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:23-27]().

*   **Tool Configuration**: The `ModelsLabTools` is initialized with `wait_for_completion=True` and `file_type=FileType.MP3` to ensure the agent receives a ready-to-use audio URL [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:27-27]().
*   **Prompt Engineering**: The system instructions guide the LLM to expand user input into detailed musical parameters, including genre, tempo, mood, and structure [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:29-37]().
*   **Data Flow**: 
    1. User submits a prompt via `st.text_area` [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:19-19]().
    2. Agent executes `agent.run(prompt)` [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:48-48]().
    3. The tool returns a `RunOutput` containing an audio URL [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:54-54]().
    4. The application downloads the binary content using `requests.get(url)` and saves it locally using a `uuid4` filename [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:55-72]().

**Sources:**
- [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:1-94]()
- [starter_ai_agents/ai_music_generator_agent/README.md:1-44]()

## AI Meme Generator (Browser-Use)

This agent automates the creation of memes by directly interacting with the Imgflip website using browser automation [starter_ai_agents/ai_meme_generator_agent_browseruse/README.md:1-5]().

### Workflow and Capabilities
The system supports multiple LLMs including Claude 3.5 Sonnet, GPT-4o, and Deepseek v3 [starter_ai_agents/ai_meme_generator_agent_browseruse/README.md:7-10](). It performs the following sequence:
1.  **Template Selection**: Searches imgflip.com for templates matching the user's prompt [starter_ai_agents/ai_meme_generator_agent_browseruse/README.md:13-15]().
2.  **Caption Generation**: Extracts action verbs and metaphors to generate contextually relevant top/bottom text [starter_ai_agents/ai_meme_generator_agent_browseruse/README.md:16-21]().
3.  **Automation**: Uses `playwright` to manipulate the DOM, insert text, and trigger the "Generate" button [starter_ai_agents/ai_meme_generator_agent_browseruse/README.md:13-17, 48-50]().

**Sources:**
- [starter_ai_agents/ai_meme_generator_agent_browseruse/README.md:1-57]()

## Blog-to-Podcast Converter

This agent transforms written content into spoken audio, simulating a conversational podcast summary [starter_ai_agents/ai_blog_to_podcast_agent/blog_to_podcast_agent.py:11-12]().

### Implementation Details
The application uses a two-stage pipeline:
1.  **Scraping and Summarization**: An Agno `Agent` equipped with `FirecrawlTools` scrapes the provided URL and generates a conversational summary limited to 2000 characters [starter_ai_agents/ai_blog_to_podcast_agent/blog_to_podcast_agent.py:35-46]().
2.  **Speech Synthesis**: The summary is passed to the `ElevenLabs` client. It uses the `eleven_multilingual_v2` model and a specific `voice_id` ("JBFqnCBsd6RMkjVDRZzb") to generate the MP3 stream [starter_ai_agents/ai_blog_to_podcast_agent/blog_to_podcast_agent.py:51-58]().

### Data Flow Diagram: Blog to Podcast
Title: Content Transformation Workflow
```mermaid
graph TD
    User["User (Streamlit UI)"] -- "Blog URL" --> Agent["Agno Agent (Blog Summarizer)"]
    Agent -- "firecrawl.scrape_url()" --> Firecrawl["Firecrawl API"]
    Firecrawl -- "Markdown Content" --> Agent
    Agent -- "Summarize (GPT-4o)" --> Summary["Podcast Script"]
    Summary -- "text_to_speech.convert()" --> ElevenLabs["ElevenLabs API"]
    ElevenLabs -- "Audio Chunks" --> UI["st.audio (Podcast)"]
```
**Sources:**
- [starter_ai_agents/ai_blog_to_podcast_agent/blog_to_podcast_agent.py:1-87]()

## Specialized Lifestyle Agents

### Breakup Recovery Agent
Designed as an emotional support companion, this agent provides personalized recovery plans based on the user's relationship context. It uses structured prompts to offer empathetic guidance and actionable steps for healing.
**Sources:**
- [starter_ai_agents/ai_breakup_recovery_agent/ai_breakup_recovery_agent.py]()

### Multimodal Reasoning Agent
This agent leverages vision-capable models (like GPT-4o) to analyze images and text simultaneously. It is capable of describing visual scenes, identifying objects, and performing complex reasoning that requires both visual and textual context.
**Sources:**
- [starter_ai_agents/multimodal_ai_agent/multimodal_reasoning_agent.py]()

## System Architecture: Code Entity Space

The following diagram maps the high-level functional requirements to specific code entities and external integrations across the Creative Agent suite.

Title: Creative Agent Code Mapping
```mermaid
graph LR
    subgraph "Agno Framework Entities"
        AgentClass["Agent (agno.agent)"]
        RunOutput["RunOutput (agno.run.agent)"]
    end

    subgraph "External Tool Classes"
        MLTools["ModelsLabTools"]
        FCTools["FirecrawlTools"]
        ArxivTools["ArxivTools"]
    end

    subgraph "App Implementations"
        MusicApp["music_generator_agent.py"]
        PodcastApp["blog_to_podcast_agent.py"]
        ArxivApp["chat_arxiv_llama3.py"]
    end

    MusicApp --> AgentClass
    MusicApp --> MLTools
    PodcastApp --> AgentClass
    PodcastApp --> FCTools
    ArxivApp --> AgentClass
    ArxivApp --> ArxivTools
    
    AgentClass --> RunOutput
```

### Key Functions and Classes

| File Path | Class/Function | Role |
|:---|:---|:---|
| `agno/agent.py` | `Agent` | Core orchestrator for LLM interactions and tool execution. |
| `agno/tools/models_labs.py` | `ModelsLabTools` | Interface for generating audio and media via ModelsLab API [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:27](). |
| `elevenlabs` | `ElevenLabs.text_to_speech` | Converts text summaries into podcast-quality audio [starter_ai_agents/ai_blog_to_podcast_agent/blog_to_podcast_agent.py:54](). |
| `agno/tools/firecrawl.py` | `FirecrawlTools` | Handles web scraping and content extraction for the blog agent [starter_ai_agents/ai_blog_to_podcast_agent/blog_to_podcast_agent.py:38](). |

**Sources:**
- [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:1-40]()
- [starter_ai_agents/ai_blog_to_podcast_agent/blog_to_podcast_agent.py:1-58]()
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_research_papers/chat_arxiv_llama3.py:1-15]()

---

# Page: Data, Finance, and Research Agents

# Data, Finance, and Research Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py](advanced_ai_agents/single_agent_apps/ai_investment_agent/investment_agent.py)
- [advanced_ai_agents/single_agent_apps/ai_investment_agent/requirements.txt](advanced_ai_agents/single_agent_apps/ai_investment_agent/requirements.txt)
- [rag_tutorials/rag_database_routing/README.md](rag_tutorials/rag_database_routing/README.md)
- [rag_tutorials/rag_database_routing/rag_database_routing.py](rag_tutorials/rag_database_routing/rag_database_routing.py)
- [rag_tutorials/rag_database_routing/requirements.txt](rag_tutorials/rag_database_routing/requirements.txt)
- [starter_ai_agents/ai_data_analysis_agent/requirements.txt](starter_ai_agents/ai_data_analysis_agent/requirements.txt)
- [starter_ai_agents/ai_life_insurance_advisor_agent/README.md](starter_ai_agents/ai_life_insurance_advisor_agent/README.md)
- [starter_ai_agents/ai_life_insurance_advisor_agent/life_insurance_advisor_agent.py](starter_ai_agents/ai_life_insurance_advisor_agent/life_insurance_advisor_agent.py)
- [starter_ai_agents/ai_life_insurance_advisor_agent/requirements.txt](starter_ai_agents/ai_life_insurance_advisor_agent/requirements.txt)
- [starter_ai_agents/ai_medical_imaging_agent/ai_medical_imaging.py](starter_ai_agents/ai_medical_imaging_agent/ai_medical_imaging.py)
- [starter_ai_agents/ai_medical_imaging_agent/requirements.txt](starter_ai_agents/ai_medical_imaging_agent/requirements.txt)
- [starter_ai_agents/ai_startup_trend_analysis_agent/requirements.txt](starter_ai_agents/ai_startup_trend_analysis_agent/requirements.txt)
- [starter_ai_agents/ai_startup_trend_analysis_agent/startup_trends_agent.py](starter_ai_agents/ai_startup_trend_analysis_agent/startup_trends_agent.py)
- [starter_ai_agents/ai_travel_agent/README.MD](starter_ai_agents/ai_travel_agent/README.MD)
- [starter_ai_agents/ai_travel_agent/local_travel_agent.py](starter_ai_agents/ai_travel_agent/local_travel_agent.py)
- [starter_ai_agents/ai_travel_agent/requirements.txt](starter_ai_agents/ai_travel_agent/requirements.txt)
- [starter_ai_agents/ai_travel_agent/travel_agent.py](starter_ai_agents/ai_travel_agent/travel_agent.py)
- [starter_ai_agents/xai_finance_agent/README.md](starter_ai_agents/xai_finance_agent/README.md)
- [starter_ai_agents/xai_finance_agent/requirements.txt](starter_ai_agents/xai_finance_agent/requirements.txt)
- [starter_ai_agents/xai_finance_agent/xai_finance_agent.py](starter_ai_agents/xai_finance_agent/xai_finance_agent.py)

</details>



This section documents a suite of specialized starter agents designed for data analysis, financial advisory, medical research, and travel planning. These applications demonstrate the integration of Large Language Models (LLMs) with external tools like vector databases, financial APIs, sandboxed code execution environments, and web search engines to perform complex, domain-specific tasks.

## 1. RAG Agent with Database Routing

The Database Routing agent implements an advanced Retrieval-Augmented Generation (RAG) pattern that intelligently directs user queries to specialized document stores. It employs a three-stage routing logic to ensure high precision in information retrieval across Product, Support, and Finance domains.

### Technical Implementation
*   **Vector Storage**: Uses `Qdrant` for managing three distinct collections: `products_collection`, `support_collection`, and `finance_collection` [rag_tutorials/rag_database_routing/rag_database_routing.py:51-68]().
*   **Routing Logic**: The system uses a hybrid approach. It first performs a similarity search across all databases to compare relevance scores [rag_tutorials/rag_database_routing/rag_database_routing.py:158-180](). If scores are ambiguous, an `agno` `Agent` configured as a `routing_agent` analyzes the query to select the correct `DatabaseType` [rag_tutorials/rag_database_routing/rag_database_routing.py:136-156]().
*   **Fallback Mechanism**: If the confidence threshold is not met (default 0.5), the system utilizes a `langgraph` agent equipped with `DuckDuckGoSearchRun` to perform web research [rag_tutorials/rag_database_routing/rag_database_routing.py:18-19](), [rag_tutorials/rag_database_routing/README.md:16-17]().

### Data Flow: Query Routing
```mermaid
graph TD
    User["User Query"] --> RouterAgent["agno Agent (Router)"]
    RouterAgent -->|Classify| DBType{"Database Type?"}
    DBType -->|'products'| ProdDB["Qdrant: products_collection"]
    DBType -->|'support'| SuppDB["Qdrant: support_collection"]
    DBType -->|'finance'| FinDB["Qdrant: finance_collection"]
    
    ProdDB --> RAG["LangChain RAG Chain"]
    SuppDB --> RAG
    FinDB --> RAG
    
    RAG -->|No Results| Fallback["LangGraph + DuckDuckGo Search"]
    Fallback --> FinalResponse["Final Answer"]
    RAG -->|Success| FinalResponse
```
**Sources:** [rag_tutorials/rag_database_routing/rag_database_routing.py:136-180](), [rag_tutorials/rag_database_routing/README.md:58-76]()

---

## 2. Financial and Investment Agents

These agents leverage real-time financial data and web search to provide market insights and policy advice.

### 2.1 xAI Finance Agent
A streamlined agent utilizing the `xAI` `grok-4-1-fast` model to provide financial analysis.
*   **Tooling**: Integrated with `YFinanceTools` for stock market data and `DuckDuckGoTools` for news [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:12]().
*   **Formatting**: The agent is strictly instructed to use tables for numerical data and bullet points for text to ensure readability [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:13]().

### 2.2 Life Insurance Coverage Advisor
A sophisticated advisor that combines deterministic financial modeling with web research to estimate term-life insurance needs.
*   **Sandboxed Math**: Uses `E2BTools` to execute Python code in a secure sandbox (`run_python_code`) to calculate coverage using a discounted cash-flow model [starter_ai_agents/ai_life_insurance_advisor_agent/life_insurance_advisor_agent.py:171-187]().
*   **Web Research**: Employs `FirecrawlTools` for live searching and crawling of insurance products [starter_ai_agents/ai_life_insurance_advisor_agent/life_insurance_advisor_agent.py:173-180]().
*   **Logic**: The agent computes recommended coverage based on `annual_income`, `total_debt`, `available_savings`, and `existing_life_insurance` [starter_ai_agents/ai_life_insurance_advisor_agent/life_insurance_advisor_agent.py:130-142]().

**Sources:** [starter_ai_agents/xai_finance_agent/xai_finance_agent.py:1-24](), [starter_ai_agents/ai_life_insurance_advisor_agent/life_insurance_advisor_agent.py:165-195]()

---

## 3. AI Travel Planner

The Travel Planner uses a multi-agent orchestration pattern to automate the vacation planning lifecycle, from initial research to calendar synchronization.

### System Architecture
The application coordinates two specialized agents:
1.  **Researcher**: Uses `SerpApiTools` to generate search terms and identify top-rated activities and accommodations [starter_ai_agents/ai_travel_agent/travel_agent.py:76-95]().
2.  **Planner**: Consumes the research output to generate a structured itinerary [starter_ai_agents/ai_travel_agent/travel_agent.py:94-115]().

### Calendar Integration
The system includes a utility function `generate_ics_content` that uses the `icalendar` library to parse the LLM's text output and generate a `.ics` file [starter_ai_agents/ai_travel_agent/travel_agent.py:12-59](). It uses regex patterns to identify "Day X" markers in the text to create discrete calendar events [starter_ai_agents/ai_travel_agent/travel_agent.py:31-32]().

### Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["'Plan a 5-day trip to Tokyo'"]
        ResearchText["'List of hotels and shrines...'"]
        ItineraryText["'Day 1: Visit Senso-ji...'"]
    end

    subgraph "Code Entity Space"
        Agent1["researcher: Agent"]
        Agent2["planner: Agent"]
        Tool1["SerpApiTools"]
        Func1["generate_ics_content()"]
        Class1["Calendar (icalendar)"]
    end

    UserReq --> Agent1
    Agent1 -->|uses| Tool1
    Tool1 --> ResearchText
    ResearchText --> Agent2
    Agent2 --> ItineraryText
    ItineraryText --> Func1
    Func1 -->|instantiates| Class1
```
**Sources:** [starter_ai_agents/ai_travel_agent/travel_agent.py:76-158](), [starter_ai_agents/ai_travel_agent/README.MD:42-58]()

---

## 4. Specialized Data & Research Agents

### 4.1 AI Data Analysis Agent
This agent focuses on structured data manipulation using `pandas` and `duckdb`. It is designed to handle CSV/Excel datasets and perform SQL-based analysis via LLM tool-calling [starter_ai_agents/ai_data_analysis_agent/requirements.txt:1-6]().

### 4.2 AI Medical Imaging Agent
A research-oriented agent that integrates `google-generativeai` (Gemini) for multimodal analysis of medical images, combined with `duckduckgo-search` to cross-reference visual findings with current medical literature [starter_ai_agents/ai_medical_imaging_agent/requirements.txt:1-5]().

### 4.3 Startup Trend Analysis Agent
Focuses on market intelligence by scraping and analyzing startup ecosystems to identify emerging trends and investment opportunities [starter_ai_agents/ai_startup_trend_analysis_agent/requirements.txt:1-3]().

### Agent Comparison Table

| Agent | LLM / Framework | Primary Tools | Key Output |
| :--- | :--- | :--- | :--- |
| **Travel Planner** | GPT-4o / Agno | `SerpApiTools` | `.ics` Calendar File |
| **Finance Agent** | Grok / Agno | `YFinanceTools` | Financial Tables |
| **Insurance Advisor** | GPT-5 / Agno | `E2BTools`, `Firecrawl` | Coverage JSON |
| **Data Analyst** | OpenAI / Agno | `DuckDB`, `Pandas` | SQL Results / Charts |
| **RAG Router** | GPT-4o / LangChain | `Qdrant`, `DuckDuckGo` | Domain-specific Answers |

**Sources:** [starter_ai_agents/ai_travel_agent/travel_agent.py:7-9](), [starter_ai_agents/ai_life_insurance_advisor_agent/life_insurance_advisor_agent.py:7-10](), [rag_tutorials/rag_database_routing/rag_database_routing.py:8-23]()

---

# Page: Advanced LLM Applications

# Advanced LLM Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py](advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py)
- [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py](advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py)
- [advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py](advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py)
- [advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py](advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py)
- [advanced_llm_apps/multimodal_video_moment_finder/.gitignore](advanced_llm_apps/multimodal_video_moment_finder/.gitignore)
- [advanced_llm_apps/multimodal_video_moment_finder/README.md](advanced_llm_apps/multimodal_video_moment_finder/README.md)
- [advanced_llm_apps/multimodal_video_moment_finder/assets/architecture_diagram.png](advanced_llm_apps/multimodal_video_moment_finder/assets/architecture_diagram.png)
- [advanced_llm_apps/multimodal_video_moment_finder/assets/hero_banner.png](advanced_llm_apps/multimodal_video_moment_finder/assets/hero_banner.png)
- [advanced_llm_apps/multimodal_video_moment_finder/backend/requirements.txt](advanced_llm_apps/multimodal_video_moment_finder/backend/requirements.txt)
- [advanced_llm_apps/multimodal_video_moment_finder/backend/server.py](advanced_llm_apps/multimodal_video_moment_finder/backend/server.py)
- [advanced_llm_apps/multimodal_video_moment_finder/backend/video_store.py](advanced_llm_apps/multimodal_video_moment_finder/backend/video_store.py)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/.gitignore](advanced_llm_apps/multimodal_video_moment_finder/frontend/.gitignore)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/README.md](advanced_llm_apps/multimodal_video_moment_finder/frontend/README.md)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/app/favicon.ico](advanced_llm_apps/multimodal_video_moment_finder/frontend/app/favicon.ico)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/app/globals.css](advanced_llm_apps/multimodal_video_moment_finder/frontend/app/globals.css)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/app/layout.tsx](advanced_llm_apps/multimodal_video_moment_finder/frontend/app/layout.tsx)

</details>



This section covers sophisticated Large Language Model (LLM) application patterns that extend beyond simple prompt-response cycles or basic agents. These applications leverage persistent memory, multimodal inputs (images and video), and advanced optimization techniques to provide production-grade utility.

## LLM Apps with Memory

Memory-augmented applications solve the "statelessness" of LLMs by providing a persistent storage layer for user preferences, past interactions, and domain-specific knowledge. These apps primarily utilize the `Mem0` framework integrated with `Qdrant` as a vector database to store and retrieve relevant context based on user identity.

### Key Patterns
*   **User-Centric Storage**: Storing memories tied to a specific `user_id` [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:31-40]().
*   **Contextual Injection**: Searching memory for relevant past information before generating a response [advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:36-44]().
*   **Multi-Model Shared Memory**: Maintaining a consistent memory layer even when switching between different LLMs like GPT-4o and Claude 3.5 Sonnet [advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py:30-45]().

**Featured Tutorials:**
*   **AI Travel Agent**: Remembers user vacation preferences and past destinations [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:6-7]().
*   **arXiv Research Agent**: Uses `MultiOn` for web browsing and `Mem0` to remember a researcher's field of interest [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py:7-24]().

For implementation details, see **[LLM Apps with Memory](#11.1)**.

Sources: [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:1-102](), [advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py:1-94](), [advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:1-75](), [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py:1-65]()

---

## Multimodal and Optimization Tools

The repository includes cutting-edge multimodal applications that process video and images natively, as well as tools for optimizing LLM context and performance.

### Multimodal Video Moment Finder
This application allows users to search through video content using either text descriptions or image screenshots without requiring manual transcription or OCR [advanced_llm_apps/multimodal_video_moment_finder/README.md:7-9](). It uses `gemini-embedding-2-preview` to map both images and text into a shared vector space [advanced_llm_apps/multimodal_video_moment_finder/README.md:14-19]().

**System Architecture:**
The following diagram illustrates the data flow from video ingestion to multimodal retrieval.

**Multimodal Ingestion and Search Flow**
```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        UI["page.tsx"] -- "POST /upload-video" --> API
        UI -- "POST /find-moment" --> API
    end

    subgraph "Backend (FastAPI)"
        API["server.py"] -- "calls" --> VS["VideoStore (video_store.py)"]
        VS -- "ffmpeg" --> Frames["Extracted Frames (1fps)"]
        VS -- "gemini-embedding-2" --> Embeds["Vector Embeddings"]
        Embeds -- "persist" --> DB[("ChromaDB")]
    end

    subgraph "Natural Language & Visual Space"
        UserQuery["Text: 'Person on stage'"] -- "Embed" --> QueryVec["Query Vector"]
        UserImg["Image Screenshot"] -- "Embed" --> QueryVec
        QueryVec -- "Cosine Similarity" --> DB
    end
```
Sources: [advanced_llm_apps/multimodal_video_moment_finder/README.md:11-29](), [advanced_llm_apps/multimodal_video_moment_finder/backend/server.py:52-125]()

### Optimization and Fine-Tuning
Beyond application logic, this section covers:
*   **Context Optimization**: Tools like `Headroom` for managing token limits.
*   **Fine-Tuning**: Tutorials for adapting models like Gemma 3 and Llama 3.2 to specific tasks.
*   **Critique Loops**: Implementing GPT/OSS loops where one model critiques and another improves the output.

For details, see **[Multimodal and Optimization Tools](#11.3)**.

---

## Chat-with-X Tutorials

A suite of specialized RAG (Retrieval-Augmented Generation) applications designed to interact with specific data sources. These tutorials demonstrate how to ingest, chunk, and query various document types.

| Application | Data Source | Key Technology |
| :--- | :--- | :--- |
| **Chat with PDF** | Local PDF files | Vector Embeddings |
| **Chat with YouTube** | Video Transcripts | YouTube Data API |
| **Chat with GitHub** | Source Code | Repository Crawling |
| **Chat with Gmail** | Email Threads | Google Workspace API |
| **Chat with Research** | Academic Papers | arXiv API / PDF parsing |

For details, see **[Chat-with-X Tutorials](#11.2)**.

---

## Code Entity Mapping

The following diagram maps the logical components of a memory-augmented application to the specific code entities used in the repository.

**Memory-Augmented Application Logic**
```mermaid
graph LR
    subgraph "Logic Layer"
        Config["config (dict)"] -- "initializes" --> MemObj["Memory.from_config()"]
        Prompt["full_prompt"] -- "includes" --> Context["relevant_memories"]
    end

    subgraph "Code Entities"
        MemObj -- "search()" --> SearchFunc["memory.search(query, user_id)"]
        MemObj -- "add()" --> AddFunc["memory.add(answer, user_id)"]
        SearchFunc -- "queries" --> Qdrant["qdrant (provider)"]
    end

    subgraph "User Interface"
        ST["Streamlit App"] -- "displays" --> History["st.session_state.messages"]
    end

    SearchFunc [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:70]
    AddFunc [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:98]
    Qdrant [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:19]
```
Sources: [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:16-100](), [advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:16-62]()

---

# Page: LLM Apps with Memory

# LLM Apps with Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py](advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py)
- [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py](advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py)
- [advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py](advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py)
- [advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py](advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py)

</details>



The applications documented here leverage **Mem0** to provide a persistent, personalized memory layer for Large Language Models. Unlike standard context windows that reset after each session, these applications utilize a vector-based memory system (typically powered by **Qdrant**) to store, retrieve, and update user preferences, past interactions, and domain-specific knowledge across multiple sessions.

## Architecture Overview

The memory-augmented applications follow a common architectural pattern where user queries are first used to search the memory store for relevant context before being sent to the LLM.

### Memory Data Flow
The following diagram illustrates how user interactions are processed and stored using the `mem0.Memory` class.

**Diagram: Memory Augmentation Workflow**
```mermaid
graph TD
    User["User Interface (Streamlit)"] -- "prompt" --> Search["memory.search()"]
    Search -- "vector query" --> Qdrant[("Qdrant Vector Store")]
    Qdrant -- "relevant_memories" --> Context["Context Assembly"]
    Context -- "full_prompt" --> LLM["LLM (GPT-4o / Claude)"]
    LLM -- "answer" --> User
    LLM -- "answer" --> Store["memory.add()"]
    User -- "prompt" --> Store
    Store -- "persist" --> Qdrant
```
**Sources:** [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:69-99](), [advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py:51-82]()

---

## Core Implementation Details

### Memory Configuration
All applications in this category initialize `Mem0` using a configuration dictionary that specifies the vector store provider and connection details.

| Application | Vector Store Provider | Host/Port | Collection/Model |
|:---|:---|:---|:---|
| Travel Agent | `qdrant` | `localhost:6333` | Default |
| Personalized Memory | `qdrant` | `localhost:6333` | `llm_app_memory` |
| ArXiv Agent | `qdrant` | `localhost:6333` | `gpt-4o-mini` |

**Sources:** [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:17-26](), [advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:17-28](), [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py:14-23]()

### Key Memory Operations
The codebase utilizes three primary methods from the `Memory` class:
1.  **`memory.search(query, user_id)`**: Retrieves contextually relevant snippets from the vector store based on the current user input [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:70]().
2.  **`memory.add(text, user_id, metadata)`**: Persists new information (user prompts or AI responses) into the long-term memory [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:98-99]().
3.  **`memory.get_all(user_id)`**: Fetches the entire memory history for administrative viewing or debugging [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:40]().

---

## Specialized Applications

### AI Travel Agent with Memory
This application functions as a persistent travel assistant. It stores user preferences (e.g., "I prefer window seats") and past destinations to provide tailored recommendations in subsequent chats.

*   **Prompt Construction**: The app prepends "Relevant past information" retrieved from `memory.search()` to the user's current `prompt` [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:71-78]().
*   **Metadata Tracking**: It distinguishes between roles by passing `metadata={"role": "user"}` or `metadata={"role": "assistant"}` during the `memory.add()` call [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:98-99]().

### Multi-LLM Shared Memory
This implementation demonstrates memory portability across different LLM providers. A user can interact with **OpenAI GPT-4o** and then switch to **Claude 3.5 Sonnet** while maintaining the same context.

*   **Provider Integration**: Uses the `litellm` library for Claude interactions [advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py:5-45]().
*   **Unified Interface**: Both `client.chat.completions.create` (OpenAI) and `completion` (LiteLLM/Claude) consume the same `full_prompt` enriched by the shared `memory` object [advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py:61-76]().

### ArXiv Agent with Memory
This agent combines long-term memory with web browsing capabilities via the **MultiOn** client to research academic papers.

*   **Contextual Search**: It retrieves user background and interests from memory to refine the search command sent to `multion.browse()` [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py:56-58]().
*   **Structured Processing**: The `process_with_gpt4` function transforms raw search results from ArXiv into a clean Markdown table [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py:31-52]().

**Diagram: ArXiv Agent Entity Mapping**
```mermaid
graph LR
    subgraph "Streamlit UI"
        Input["search_query"]
        Btn["'Search for Papers' Button"]
    end

    subgraph "Logic & External Services"
        Mem["memory.search()"]
        MOn["multion.browse()"]
        GPT["process_with_gpt4()"]
    end

    Input --> Mem
    Mem -- "user_background" --> MOn
    MOn -- "raw_result" --> GPT
    GPT -- "markdown_table" --> Input
```
**Sources:** [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py:29-59]()

---

## Technical Summary Table

| Feature | Implementation | File Path |
|:---|:---|:---|
| **Memory Provider** | `Mem0` (Memory class) | [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:3]() |
| **Vector Database** | `Qdrant` (Localhost:6333) | [advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:17-25]() |
| **LLM Orchestration** | `OpenAI` & `litellm` | [advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py:3-5]() |
| **Web Interaction** | `MultiOn` Client | [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py:4]() |
| **State Management** | `st.session_state` | [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:30-35]() |

**Sources:** [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py](), [advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py](), [advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py](), [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py]()

---

# Page: Chat-with-X Tutorials

# Chat-with-X Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.gitignore](.gitignore)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_gmail/README.md](advanced_llm_apps/chat_with_X_tutorials/chat_with_gmail/README.md)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/test_session_state.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/test_session_state.py)
- [advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/.env.example](advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/.env.example)
- [advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/.gitignore](advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/.gitignore)
- [advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/README.md](advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/README.md)
- [advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/docs/images/streaming-ai-chatbot.gif](advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/docs/images/streaming-ai-chatbot.gif)
- [advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/motia-workbench.json](advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/motia-workbench.json)
- [advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/package.json](advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/package.json)
- [advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/steps/ai-response.step.ts](advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/steps/ai-response.step.ts)
- [advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/steps/chat-api.step.ts](advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/steps/chat-api.step.ts)
- [advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/steps/conversation.stream.ts](advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/steps/conversation.stream.ts)
- [advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/tsconfig.json](advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/tsconfig.json)
- [advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/types.d.ts](advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/types.d.ts)
- [rag_tutorials/rag_agent_cohere/README.md](rag_tutorials/rag_agent_cohere/README.md)
- [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py](rag_tutorials/rag_agent_cohere/rag_agent_cohere.py)
- [rag_tutorials/rag_agent_cohere/requirements.txt](rag_tutorials/rag_agent_cohere/requirements.txt)

</details>



This section covers a suite of advanced LLM applications designed to interact with various data sources, including PDF documents, YouTube videos, Gmail inboxes, and real-time streaming interfaces. These applications leverage Retrieval-Augmented Generation (RAG) and specialized APIs to transform static content into interactive conversational experiences.

## Chat with YouTube Videos

The YouTube chat application uses the `youtube-transcript-api` to extract text from videos and `embedchain` to manage the RAG pipeline. It supports standard YouTube URLs and Shorts, provided they have accessible transcripts (auto-generated or manual).

### Implementation Details
The system follows a specific flow for data ingestion and retrieval:
1.  **Extraction**: The `extract_video_id` function parses the URL to retrieve the unique identifier `[advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py:16-22]()`.
2.  **Transcript Fetching**: The `fetch_video_data` function instantiates the `YouTubeTranscriptApi` and attempts to retrieve transcripts in English variants (`en`, `en-US`, `en-GB`) before falling back to any available language `[advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py:24-67]()`.
3.  **Vector Storage**: The `embedchain_bot` function configures an `App` using OpenAI for LLM/embeddings and `Chroma` as the vector database `[advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py:7-14]()`.

### System Data Flow
The following diagram illustrates the interaction between the YouTube API, the local vector store, and the LLM.

**YouTube Chat Architecture**
```mermaid
graph TD
    User["User Input (URL)"] --> Extractor["extract_video_id()"]
    Extractor --> YTApi["YouTubeTranscriptApi.fetch()"]
    YTApi --> TextProcessor["Transcript Text"]
    TextProcessor --> EC["embedchain_bot (App)"]
    EC --> DB[("Chroma DB")]
    EC --> LLM["OpenAI GPT-4"]
    UserQuery["User Question"] --> EC
    LLM --> Response["AI Response"]
    
    subgraph "Logic Entities"
        Extractor
        EC
    end
```
**Sources:** `[advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py:7-96]()`, `[advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md:17-37]()`.

---

## Agentic RAG with Cohere and Qdrant

This application implements an advanced RAG pattern using Cohere's `command-r7b-12-2024` model and `Qdrant` cloud for vector storage. It features a "Corrective" mechanism where the agent falls back to web search if the document retrieval does not meet relevance thresholds.

### Key Components
-   **Vector Store**: Uses `QdrantVectorStore` with `embed-english-v3.0` embeddings `[rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:84-85, 127-129]()`.
-   **Orchestration**: Utilizes `langgraph`'s `create_react_agent` to manage the decision-making process between document retrieval and web search `[rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:175-179]()`.
-   **Fallback Tool**: A `RateLimitedDuckDuckGo` class wraps the search tool to handle API throttling via `tenacity` retries `[rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:147-159]()`.

### Code-to-System Mapping
This diagram maps specific Python functions and classes to the RAG workflow.

**Cohere Agentic RAG Flow**
```mermaid
graph LR
    subgraph "Ingestion"
        PDF["PyPDFLoader"] --> Split["RecursiveCharacterTextSplitter"]
        Split --> Store["QdrantVectorStore.add_documents()"]
    end

    subgraph "Execution"
        Query["User Query"] --> Proc["process_query()"]
        Proc --> RAG["Retriever"]
        RAG -- "Low Confidence" --> Tool["RateLimitedDuckDuckGo.run()"]
        RAG -- "High Confidence" --> Gen["create_stuff_documents_chain"]
        Tool --> Gen
        Gen --> Out["Final Answer"]
    end
```
**Sources:** `[rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:95-179]()`, `[rag_tutorials/rag_agent_cohere/README.md:24-29]()`.

---

## Chat with Gmail Inbox

This implementation allows users to query their Gmail inbox using RAG. It requires a `credentials.json` from the Google Cloud Console with the Gmail API enabled `[advanced_llm_apps/chat_with_X_tutorials/chat_with_gmail/README.md:28-34]()`.

### Workflow
1.  **Authentication**: The app uses OAuth2 to connect to the user's Gmail account.
2.  **Indexing**: Email headers and bodies are retrieved, chunked, and stored in a vector database.
3.  **Querying**: When a user asks a question (e.g., "When is my flight to SF?"), the system retrieves relevant email snippets and passes them to the LLM context.

**Sources:** `[advanced_llm_apps/chat_with_X_tutorials/chat_with_gmail/README.md:1-13]()`.

---

## Streaming AI Chatbot (Motia)

Built with the Motia framework, this application demonstrates a modern streaming architecture for real-time AI interactions.

### API and Stream Handling
The application defines a structured API for handling messages and a stream for maintaining conversation state:
-   **Chat API**: Defined in `ChatApi` route `[advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/steps/chat-api.step.ts:10-22]()`. It receives a message and a `conversationId`.
-   **State Management**: The handler uses `streams.conversation.set` to persist both the user message and the initial assistant response state `[advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/steps/chat-api.step.ts:34-46]()`.
-   **Event Emission**: The `emit` function triggers the `chat-message` topic, which initiates the AI response generation flow `[advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/steps/chat-api.step.ts:48-55]()`.

### Configuration
The application uses Zod for schema validation of inputs and responses:
| Component | Schema Reference |
| :--- | :--- |
| Input | `inputSchema` (message, conversationId) `[advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/steps/chat-api.step.ts:5-8]()` |
| Response | `conversationSchema` `[advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/steps/chat-api.step.ts:19]()` |

**Sources:** `[advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot/steps/chat-api.step.ts:1-66]()`.

---

# Page: Multimodal and Optimization Tools

# Multimodal and Optimization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_llm_apps/gpt_oss_critique_improvement_loop/README.md](advanced_llm_apps/gpt_oss_critique_improvement_loop/README.md)
- [advanced_llm_apps/gpt_oss_critique_improvement_loop/requirements.txt](advanced_llm_apps/gpt_oss_critique_improvement_loop/requirements.txt)
- [advanced_llm_apps/gpt_oss_critique_improvement_loop/streamlit_app.py](advanced_llm_apps/gpt_oss_critique_improvement_loop/streamlit_app.py)
- [advanced_llm_apps/llm_finetuning_tutorials/gemma3_finetuning/README.md](advanced_llm_apps/llm_finetuning_tutorials/gemma3_finetuning/README.md)
- [advanced_llm_apps/llm_finetuning_tutorials/gemma3_finetuning/finetune_gemma3.py](advanced_llm_apps/llm_finetuning_tutorials/gemma3_finetuning/finetune_gemma3.py)
- [advanced_llm_apps/llm_finetuning_tutorials/gemma3_finetuning/requirements.txt](advanced_llm_apps/llm_finetuning_tutorials/gemma3_finetuning/requirements.txt)
- [advanced_llm_apps/llm_finetuning_tutorials/llama3.2_finetuning/finetune_llama3.2.py](advanced_llm_apps/llm_finetuning_tutorials/llama3.2_finetuning/finetune_llama3.2.py)
- [advanced_llm_apps/llm_optimization_tools/README.md](advanced_llm_apps/llm_optimization_tools/README.md)
- [advanced_llm_apps/llm_optimization_tools/headroom_context_optimization/README.md](advanced_llm_apps/llm_optimization_tools/headroom_context_optimization/README.md)
- [advanced_llm_apps/llm_optimization_tools/headroom_context_optimization/headroom_demo.py](advanced_llm_apps/llm_optimization_tools/headroom_context_optimization/headroom_demo.py)
- [advanced_llm_apps/llm_optimization_tools/headroom_context_optimization/requirements.txt](advanced_llm_apps/llm_optimization_tools/headroom_context_optimization/requirements.txt)
- [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/README.md](advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/README.md)
- [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/quick_test.py](advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/quick_test.py)
- [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/requirements.txt](advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/requirements.txt)
- [advanced_llm_apps/multimodal_video_moment_finder/.gitignore](advanced_llm_apps/multimodal_video_moment_finder/.gitignore)
- [advanced_llm_apps/multimodal_video_moment_finder/README.md](advanced_llm_apps/multimodal_video_moment_finder/README.md)
- [advanced_llm_apps/multimodal_video_moment_finder/assets/architecture_diagram.png](advanced_llm_apps/multimodal_video_moment_finder/assets/architecture_diagram.png)
- [advanced_llm_apps/multimodal_video_moment_finder/assets/hero_banner.png](advanced_llm_apps/multimodal_video_moment_finder/assets/hero_banner.png)
- [advanced_llm_apps/multimodal_video_moment_finder/backend/requirements.txt](advanced_llm_apps/multimodal_video_moment_finder/backend/requirements.txt)
- [advanced_llm_apps/multimodal_video_moment_finder/backend/server.py](advanced_llm_apps/multimodal_video_moment_finder/backend/server.py)
- [advanced_llm_apps/multimodal_video_moment_finder/backend/video_store.py](advanced_llm_apps/multimodal_video_moment_finder/backend/video_store.py)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/.gitignore](advanced_llm_apps/multimodal_video_moment_finder/frontend/.gitignore)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/README.md](advanced_llm_apps/multimodal_video_moment_finder/frontend/README.md)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/app/favicon.ico](advanced_llm_apps/multimodal_video_moment_finder/frontend/app/favicon.ico)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/app/globals.css](advanced_llm_apps/multimodal_video_moment_finder/frontend/app/globals.css)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/app/layout.tsx](advanced_llm_apps/multimodal_video_moment_finder/frontend/app/layout.tsx)
- [advanced_llm_apps/resume_job_matcher/README.md](advanced_llm_apps/resume_job_matcher/README.md)
- [advanced_llm_apps/resume_job_matcher/app.py](advanced_llm_apps/resume_job_matcher/app.py)
- [advanced_llm_apps/resume_job_matcher/requirements.txt](advanced_llm_apps/resume_job_matcher/requirements.txt)

</details>



This section documents advanced applications that leverage multimodal embeddings for video search, sophisticated context optimization techniques to reduce LLM operational costs, and specialized fine-tuning workflows for state-of-the-art models.

## Multimodal Video Moment Finder

The Multimodal Video Moment Finder allows users to locate specific scenes within a video using either text descriptions or image queries (screenshots). It utilizes native cross-modal embeddings, meaning it does not rely on intermediate text transcriptions or OCR to understand visual content [advanced_llm_apps/multimodal_video_moment_finder/README.md:7-19]().

### System Architecture
The application follows a split-panel architecture with a FastAPI backend and a Next.js frontend.

**Video Moment Finder Data Flow**
```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        UI["page.tsx"]
        UP_COMP["Upload Component"]
        SEARCH_COMP["Search Interface"]
    end

    subgraph "Backend (FastAPI)"
        SERVER["server.py"]
        STORE["video_store.py"]
        FFMPEG["ffmpeg (1fps)"]
    end

    subgraph "External Services"
        GEMINI_EMB["gemini-embedding-2-preview"]
        GEMINI_FLASH["gemini-3-flash-preview"]
        CHROMA["ChromaDB"]
    end

    UP_COMP -->|"/upload-video"| SERVER
    SERVER --> STORE
    STORE -->|Extract Frames| FFMPEG
    STORE -->|Generate Embeddings| GEMINI_EMB
    STORE -->|Frame Descriptions| GEMINI_FLASH
    STORE -->|Persist Vectors| CHROMA
    
    SEARCH_COMP -->|"/find-moment (Image/Text)"| SERVER
    SERVER -->|Cosine Similarity| CHROMA
    CHROMA -->|Timestamps| UI
```
Sources: [advanced_llm_apps/multimodal_video_moment_finder/README.md:21-46](), [advanced_llm_apps/multimodal_video_moment_finder/backend/server.py:1-101]()

### Key Implementation Details
*   **Frame Extraction**: Uses `ffmpeg` to extract frames at a rate of 1 frame per second (1fps) [advanced_llm_apps/multimodal_video_moment_finder/README.md:13-25]().
*   **Native Embedding**: Employs `gemini-embedding-2-preview` to map both images and text into the same vector space, enabling cross-modal retrieval without captions [advanced_llm_apps/multimodal_video_moment_finder/README.md:109-112]().
*   **Storage**: Indexed frames and their corresponding embeddings are stored in `ChromaDB` [advanced_llm_apps/multimodal_video_moment_finder/README.md:23]().

## LLM Optimization Tools

Optimization tools focus on reducing the token footprint of LLM interactions, which directly impacts latency and API costs.

### Headroom Context Optimization
Headroom is a context optimization layer that reduces token usage by 50-90% by intelligently compressing tool outputs and logs while preserving the "needle" in the haystack [advanced_llm_apps/llm_optimization_tools/headroom_context_optimization/README.md:3-11]().

**Headroom Logic & Integration**
```mermaid
graph LR
    subgraph "Headroom Components"
        SC["SmartCrusher"]
        CA["CacheAligner"]
        RW["RollingWindow"]
        CCR["Compress-Cache-Retrieve"]
    end

    INPUT["Large Tool Output (Logs/JSON)"] --> SC
    SC -->|Statistical Compression| OPT_CTX["Optimized Context"]
    CA -->|Prefix Stabilization| OPT_CTX
    OPT_CTX --> LLM["LLM (GPT-4o/Claude)"]
    
    LLM -->|Request Details| CCR
    CCR -->|Retrieve Original| INPUT
```
Sources: [advanced_llm_apps/llm_optimization_tools/headroom_context_optimization/README.md:18-27](), [advanced_llm_apps/llm_optimization_tools/headroom_context_optimization/headroom_demo.py:70-111]()

#### Core Features
*   **SmartCrusher**: A statistical compressor that keeps the first/last items (for context/recency) and anomalies (non-INFO logs or errors) while discarding redundant boilerplate [advanced_llm_apps/llm_optimization_tools/headroom_context_optimization/headroom_demo.py:74-91]().
*   **CacheAligner**: Stabilizes prompt prefixes to maximize provider-side caching hits for OpenAI and Anthropic [advanced_llm_apps/llm_optimization_tools/headroom_context_optimization/README.md:21]().
*   **CCR (Compress-Cache-Retrieve)**: A reversible compression pattern where the LLM can request the full original data if the compressed version is insufficient [advanced_llm_apps/llm_optimization_tools/headroom_context_optimization/README.md:26]().

### Toonify Token Optimization
Toonify provides a mechanism for further token reduction through specialized formatting and pruning strategies [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/README.md:1-5]().

## Fine-Tuning Tutorials

The repository provides minimal, runnable examples for Parameter-Efficient Fine-Tuning (PEFT) using the `Unsloth` framework, which optimizes memory usage and speed.

### Llama 3.2 and Gemma 3 Workflows
Both tutorials utilize `FastLanguageModel` for 4-bit quantization and LoRA (Low-Rank Adaptation) [advanced_llm_apps/llm_finetuning_tutorials/llama3.2_finetuning/finetune_llama3.2.py:9-21]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Framework** | `unsloth`, `trl` (SFTTrainer) |
| **Quantization** | 4-bit Loading |
| **Adapters** | LoRA (Targeting `q_proj`, `k_proj`, `v_proj`, `o_proj`, etc.) |
| **Dataset** | `FineTome-100k` (ShareGPT format) |
| **Template** | Native chat templates via `get_chat_template` |

Sources: [advanced_llm_apps/llm_finetuning_tutorials/llama3.2_finetuning/finetune_llama3.2.py:1-63](), [advanced_llm_apps/llm_finetuning_tutorials/gemma3_finetuning/README.md:1-33]()

## GPT/OSS Critique-Improvement Loop

This application implements a feedback loop where an LLM (GPT-4o or an Open Source alternative) critiques its own output or the output of another model to iteratively improve performance.

*   **Workflow**: The system generates an initial response, passes it to a "Critique" agent, and then uses those suggestions to refine the final output [advanced_llm_apps/gpt_oss_critique_improvement_loop/README.md:1-10]().
*   **Interface**: A Streamlit-based UI allows users to compare results between pure GPT-4o and the Critique-refined versions [advanced_llm_apps/gpt_oss_critique_improvement_loop/streamlit_app.py:1-50]().

Sources: [advanced_llm_apps/gpt_oss_critique_improvement_loop/README.md:1-15](), [advanced_llm_apps/gpt_oss_critique_improvement_loop/streamlit_app.py:1-50]()

## Resume and Job Matcher

A specialized utility for job seekers that uses local LLMs via Ollama to analyze the alignment between a resume and a job description [advanced_llm_apps/resume_job_matcher/app.py:1-18]().

*   **Extraction**: Uses `PyMuPDF` (`fitz`) to extract text from PDF uploads [advanced_llm_apps/resume_job_matcher/app.py:21-33]().
*   **Analysis**: Sends a prompt containing the resume and job text to a local `llama3` instance via the Ollama API (`/api/generate`) [advanced_llm_apps/resume_job_matcher/app.py:48-71]().
*   **Output**: Generates a **Fit Score**, highlights strengths, and provides actionable recommendations [advanced_llm_apps/resume_job_matcher/app.py:57-61]().

Sources: [advanced_llm_apps/resume_job_matcher/app.py:1-93](), [advanced_llm_apps/resume_job_matcher/README.md:1-27]()

---

# Page: Implementation Patterns

# Implementation Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md](mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py](mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt](mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt)
- [mcp_ai_agents/github_mcp_agent/README.md](mcp_ai_agents/github_mcp_agent/README.md)
- [mcp_ai_agents/github_mcp_agent/github_agent.py](mcp_ai_agents/github_mcp_agent/github_agent.py)
- [mcp_ai_agents/github_mcp_agent/requirements.txt](mcp_ai_agents/github_mcp_agent/requirements.txt)

</details>



## Purpose and Scope

This page documents common implementation patterns, architectural decisions, and best practices observed across the awesome-llm-apps repository. It provides a technical overview of how different frameworks, tools, and APIs are integrated to build LLM applications. For specific deep-dives, see:
- [Agno Framework Usage](#12.1) for agent orchestration patterns.
- [LangChain and LangGraph Integration](#12.2) for RAG chains and workflows.
- [MCP Protocol Integration](#12.3) for standardized tool integration.
- [Vector Database Patterns](#12.4) for retrieval infrastructure.
- [Streamlit UI Development](#12.5) for user interface patterns.
- [Google ADK Agent Patterns](#12.6) for production-grade agent lifecycles.

## Framework Ecosystem Overview

The repository demonstrates four primary architectural approaches: agent-based applications using Agno, RAG pipelines using LangChain/LangGraph, production agents using Google ADK, and standardized tool systems using MCP.

```mermaid
graph TB
    subgraph "Agent Applications (Agno)"
        AgnoAgent["Agent<br/>(agno.agent.Agent)"]
        AgnoTools["Tool Integration<br/>MCPTools/MultiMCPTools"]
        AgnoMemory["SqliteDb<br/>(agno.db.sqlite)"]
        AgnoModel["OpenAIChat/ChatModel<br/>(agno.models)"]
        
        AgnoAgent --> AgnoTools
        AgnoAgent --> AgnoMemory
        AgnoAgent --> AgnoModel
    end
    
    subgraph "RAG Applications (LangChain)"
        LCRetriever["Retriever<br/>(vectorstore.as_retriever)"]
        LCChain["Chain/RunnableSequence<br/>(langchain_core)"]
        LCPrompt["PromptTemplate<br/>(langchain_core.prompts)"]
        LGGraph["StateGraph<br/>(langgraph.graph)"]
        
        LCRetriever --> LCChain
        LCPrompt --> LCChain
        LGGraph --> LCRetriever
    end

    subgraph "Google ADK Ecosystem"
        ADKRunner["Runner<br/>(adk.Runner)"]
        ADKAgent["Agent<br/>(adk.LlmAgent/SequentialAgent)"]
        ADKNode["FunctionNode"]
        
        ADKRunner --> ADKAgent
        ADKAgent --> ADKNode
    end
    
    subgraph "UI Layer (Streamlit)"
        STSession["st.session_state"]
        STChat["st.chat_message/st.chat_input"]
        STSidebar["st.sidebar"]
        
        STSession --> STChat
    end
    
    AgnoAgent -.-> STChat
    LCChain -.-> STChat
    ADKRunner -.-> STChat
```

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:87-125](), [rag_tutorials/corrective_rag/corrective_rag.py:406-428](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:44-49]()

## Configuration Management Patterns

Applications consistently use a combination of environment variables, session state, and sidebar configuration.

| Pattern | Used By | Configuration Storage | Example Implementation |
|---------|---------|----------------------|------------------------|
| **Environment Variables** | MCP Agents, Single Agents | `.env` files, `os.getenv()` | `OPENAI_API_KEY`, `GOOGLE_MAPS_API_KEY` |
| **Streamlit Session State** | RAG Apps, UI Apps | `st.session_state` dictionary | `st.session_state.plan_id`, `st.session_state.research_text` |
| **Sidebar Forms** | Interactive Apps | `st.sidebar` + `st.form` | API key inputs, model selection dropdowns |

### Session State Initialization Pattern

The standardized pattern for session state management:

```mermaid
graph LR
    InitFunc["init_session_state()"]
    CheckKey["Check if key<br/>in st.session_state"]
    SetDefaults["Set default values<br/>for all state keys"]
    
    InitFunc --> CheckKey
    CheckKey -->|Not found| SetDefaults
    CheckKey -->|Found| Skip["Skip initialization"]
```

**Implementation Examples:**

[advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:24-25]() demonstrates initialization with multi-phase state:
```python
for k in ["plan_id", "plan_text", "tasks", "research_id", "research_text", "synthesis_text", "infographic"]:
    if k not in st.session_state: st.session_state[k] = [] if k == "tasks" else None
```

**Sources:** [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:24-25](), [mcp_ai_agents/github_mcp_agent/github_agent.py:15-26]()

## Agent Initialization Patterns

### Agno Agent Pattern

The standard pattern for creating Agno agents with tools and memory:

[mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:87-125]() shows the complete agent initialization:
- `Agent(model=OpenAIChat(...), tools=[mcp_tools, GoogleSearchTools()])` for agent creation.
- `instructions` as a list of specific constraints [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:105-120]().
- `markdown=True` for formatted output.

### Gemini Interactions API Pattern

A stateful, multi-phase research pattern using Google's GenAI SDK:

```mermaid
graph TD
    Start["User Goal"]
    Phase1["[Phase 1] Gemini 3 Flash<br/>interactions.create(model=...)"]
    StorePlan["Store interaction.id<br/>as plan_id"]
    Phase2["[Phase 2] Deep Research Agent<br/>interactions.create(agent=...)"]
    ChainCtx["previous_interaction_id=plan_id"]
    Phase3["[Phase 3] Synthesis<br/>Gemini 3 Pro"]
    
    Start --> Phase1
    Phase1 --> StorePlan
    StorePlan --> Phase2
    Phase2 --> ChainCtx
    ChainCtx --> Phase3
```

**Implementation Details:**
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:47-48]() creates the initial plan.
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:60-62]() chains the research to the plan using `previous_interaction_id`.

**Sources:** [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:42-101]()

## MCP Integration Pattern

Model Context Protocol (MCP) integration follows a consistent async pattern for connecting tools to agents.

[mcp_ai_agents/github_mcp_agent/github_agent.py:74-89]() shows single server setup via Docker:
```python
server_params = StdioServerParameters(
    command="docker",
    args=["run", "-i", "--rm", "-e", "GITHUB_PERSONAL_ACCESS_TOKEN", "ghcr.io/github/github-mcp-server"],
    env={...}
)
async with MCPTools(server_params=server_params) as mcp_tools:
    agent = Agent(tools=[mcp_tools], ...)
```

[mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-84]() demonstrates multi-server setup via NPX:
```python
mcp_tools = MultiMCPTools(
    ["npx -y @openbnb/mcp-server-airbnb", "npx @gongrzhe/server-travelplanner-mcp"],
    env={"GOOGLE_MAPS_API_KEY": google_maps_key},
    timeout_seconds=60
)
await mcp_tools.connect()
```

**Sources:** [mcp_ai_agents/github_mcp_agent/github_agent.py:74-104](), [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-84]()

## Data Processing and Export Patterns

### Calendar and Document Generation
Applications often provide structured exports like ICS files for calendar integration.

[mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:15-62]() demonstrates parsing LLM text into `icalendar` components:
- Uses `re.finditer` to extract "Day X" patterns.
- Creates `Event` objects with `dtstart` and `dtend`.
- Returns `cal.to_ical()` bytes for download.

### Async Progress Tracking
For long-running tasks (like Deep Research), applications use polling loops.

[advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:12-18]() implements a `wait_for_completion` helper:
- Polls `client.interactions.get(iid)`.
- Updates `st.progress()` based on elapsed time.
- Breaks loop when `interaction.status != "in_progress"`.

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:15-62](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:12-18]()

## Common Dependency Patterns

Based on `requirements.txt` files:

| Application Type | Core Dependencies | Example |
|-----------------|-------------------|---------|
| **Agno Agents** | `agno`, `openai`, `mcp` | [mcp_ai_agents/github_mcp_agent/requirements.txt:1-4]() |
| **Google GenAI** | `google-genai`, `streamlit` | [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt:1-2]() |
| **MCP Integration** | `mcp`, `agno` | [mcp_ai_agents/github_mcp_agent/requirements.txt:2-3]() |
| **Utilities** | `icalendar`, `google-search-results` | [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt:4-5]() |

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt:1-5](), [mcp_ai_agents/github_mcp_agent/requirements.txt:1-4]()

---

# Page: Agno Framework Usage

# Agno Framework Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md](mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py](mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt](mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt)
- [mcp_ai_agents/github_mcp_agent/README.md](mcp_ai_agents/github_mcp_agent/README.md)
- [mcp_ai_agents/github_mcp_agent/github_agent.py](mcp_ai_agents/github_mcp_agent/github_agent.py)
- [mcp_ai_agents/github_mcp_agent/requirements.txt](mcp_ai_agents/github_mcp_agent/requirements.txt)
- [rag_tutorials/deepseek_local_rag_agent/README.md](rag_tutorials/deepseek_local_rag_agent/README.md)
- [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py](rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py)
- [rag_tutorials/deepseek_local_rag_agent/requirements.txt](rag_tutorials/deepseek_local_rag_agent/requirements.txt)
- [rag_tutorials/rag_database_routing/README.md](rag_tutorials/rag_database_routing/README.md)
- [rag_tutorials/rag_database_routing/rag_database_routing.py](rag_tutorials/rag_database_routing/rag_database_routing.py)
- [rag_tutorials/rag_database_routing/requirements.txt](rag_tutorials/rag_database_routing/requirements.txt)
- [rag_tutorials/vision_rag/README.md](rag_tutorials/vision_rag/README.md)
- [rag_tutorials/vision_rag/requirements.txt](rag_tutorials/vision_rag/requirements.txt)
- [rag_tutorials/vision_rag/vision_rag.py](rag_tutorials/vision_rag/vision_rag.py)
- [starter_ai_agents/ai_medical_imaging_agent/ai_medical_imaging.py](starter_ai_agents/ai_medical_imaging_agent/ai_medical_imaging.py)
- [starter_ai_agents/ai_medical_imaging_agent/requirements.txt](starter_ai_agents/ai_medical_imaging_agent/requirements.txt)

</details>



## Purpose and Scope

This document details the implementation patterns for the Agno framework across the repository. Agno is a primary agent framework used for agent orchestration, tool integration (including MCP), and AgentOS UI generation. It appears in diverse applications including financial analysis, local RAG systems, and complex multi-tool travel planners.

For LangChain/LangGraph patterns, see [12.2](). For MCP protocol integration patterns, see [12.3](). For vector database usage, see [12.4]().

## Core Architecture

### Component Hierarchy

```mermaid
graph TB
    subgraph "Application Layer"
        AgentOS["AgentOS / Streamlit UI"]
        App["FastAPI App (agent_os.get_app)"]
    end
    
    subgraph "Agent Layer"
        Agent["Agent Class"]
        Instructions["instructions: List[str]"]
        Description["description: str"]
        Role["role: str"]
    end
    
    subgraph "Model Layer"
        OpenAIChat["OpenAIChat"]
        Ollama["Ollama (Deepseek/Llama)"]
        xAI["xAI"]
    end
    
    subgraph "Tool Layer"
        MCP["MCPTools / MultiMCPTools"]
        Search["GoogleSearchTools / ExaTools"]
        Finance["YFinanceTools"]
    end
    
    subgraph "Knowledge Layer"
        Knowledge["Knowledge Base"]
        VectorDB["Qdrant / PgVector"]
        Embedder["OllamaEmbedder / OpenAIEmbeddings"]
    end
    
    AgentOS --> Agent
    AgentOS --> App
    Agent --> OpenAIChat
    Agent --> Ollama
    Agent --> MCP
    Agent --> Search
    Agent --> Knowledge
    Knowledge --> VectorDB
    VectorDB --> Embedder
```

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:87-125](), [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:7-16](), [rag_tutorials/rag_database_routing/rag_database_routing.py:136-156]()

### Agent Configuration Pattern

The `Agent` class in `agno.agent` is the central entity. It is configured with specific roles, models, and toolsets to perform autonomous tasks.

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Identifier for the agent (e.g., "Travel Planner") |
| `model` | `Model` | The LLM implementation (OpenAIChat, Ollama, etc.) |
| `tools` | `List[Tool]` | List of tool instances the agent can invoke |
| `instructions`| `List[str]` | Strategic directives for agent behavior |
| `markdown` | `bool` | Whether to format output as Markdown |

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:87-125](), [mcp_ai_agents/github_mcp_agent/github_agent.py:90-101]()

## Model Integrations

### Supported Model Providers

| Provider | Class | Import Path | Implementation Example |
|----------|-------|-------------|-------------------------|
| OpenAI | `OpenAIChat` | `agno.models.openai` | `OpenAIChat(id="gpt-4o", api_key=...)` |
| Ollama | `Ollama` | `agno.models.ollama` | `Ollama(id="deepseek-r1:7b")` |
| xAI | `xAI` | `agno.models.xai` | `xAI(id="grok-beta")` |

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:8,90](), [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:8](), [rag_tutorials/rag_database_routing/rag_database_routing.py:13,139]()

## Tool Integration Patterns

### MCP (Model Context Protocol) Integration

Agno provides first-class support for MCP, allowing agents to connect to external servers (like GitHub or Airbnb) via standard protocols.

```mermaid
graph LR
    subgraph "Agno Agent Space"
        Agent["Agent(tools=[mcp_tools])"]
        MCPTools["MCPTools / MultiMCPTools"]
    end
    
    subgraph "External Tool Space"
        GitHub["ghcr.io/github/github-mcp-server"]
        Airbnb["@openbnb/mcp-server-airbnb"]
        GMap["server-travelplanner-mcp"]
    end
    
    Agent --> MCPTools
    MCPTools -- "Stdio/Docker" --> GitHub
    MCPTools -- "npx" --> Airbnb
    MCPTools -- "npx" --> GMap
```

**Sources:** [mcp_ai_agents/github_mcp_agent/github_agent.py:74-91](), [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-81]()

### Tool Implementation Details

1. **Single MCP Server**: Uses `StdioServerParameters` and `MCPTools` context manager [mcp_ai_agents/github_mcp_agent/github_agent.py:74-89]().
2. **Multiple MCP Servers**: Uses `MultiMCPTools` to aggregate several servers into a single toolset for an agent [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-81]().
3. **Standard Tools**: Integration of built-in Agno tools like `GoogleSearchTools` [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:121]().

## Knowledge and RAG Patterns

### Local RAG with Ollama and Qdrant

Agno facilitates local RAG by integrating `OllamaEmbedder` with vector databases like `Qdrant`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'Explain Deepseek R1'"]
    end
    
    subgraph "Code Entity Space"
        OEmbed["OllamaEmbedder(id='snowflake-arctic-embed')"]
        QClient["QdrantClient"]
        AAgent["Agent(model=Ollama(id='deepseek-r1'))"]
    end
    
    UserQuery --> AAgent
    AAgent --> OEmbed
    OEmbed --> QClient
    QClient --> AAgent
```

**Sources:** [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:16,27](), [rag_tutorials/deepseek_local_rag_agent/README.md:33-38]()

### Intelligent Query Routing

Agno agents are used as "Routers" to classify queries before passing them to specialized RAG chains.

| Router Function | Implementation | Logic |
|-----------------|----------------|-------|
| `create_routing_agent` | `Agent(model=OpenAIChat(...))` | Analyzes question to return 'products', 'support', or 'finance' |
| Routing Rules | `instructions=[...]` | Strict rules: "For costs... return 'finance'" |

**Sources:** [rag_tutorials/rag_database_routing/rag_database_routing.py:136-156]()

## UI and Orchestration Patterns

### AgentOS vs. Streamlit

The repository demonstrates two primary ways to expose Agno agents:

1. **AgentOS UI**: Automatically generates a management UI using `agent_os.get_app()` and `agent_os.serve()`.
2. **Streamlit Integration**: Manually orchestrating the agent lifecycle within a Streamlit app using `asyncio.run(agent.arun(message))` [mcp_ai_agents/github_mcp_agent/github_agent.py:103-125]().

### Streamlit Execution Flow

```mermaid
graph TD
    subgraph "Streamlit UI (app.py)"
        Input["st.text_area('Query')"]
        Button["st.button('Run Query')"]
    end
    
    subgraph "Agno Orchestration (run_github_agent)"
        Params["StdioServerParameters"]
        MCP["async with MCPTools(...)"]
        AAgent["Agent(tools=[mcp_tools])"]
        Run["await agent.arun(message)"]
    end
    
    Button --> Params
    Params --> MCP
    MCP --> AAgent
    AAgent --> Run
    Run --> Input
```

**Sources:** [mcp_ai_agents/github_mcp_agent/github_agent.py:66-104](), [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:64-125]()

## Dependency Management

Agno applications require the core `agno` package along with provider-specific libraries.

| Application Type | Key Dependencies |
|------------------|------------------|
| MCP Agents | `agno`, `openai`, `mcp` |
| Local RAG | `agno`, `ollama`, `qdrant-client`, `pypdf` |
| Routing RAG | `agno`, `langchain`, `langgraph`, `qdrant-client` |

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt:2](), [rag_tutorials/deepseek_local_rag_agent/requirements.txt:1-4](), [rag_tutorials/rag_database_routing/requirements.txt:1-8]()

---

# Page: LangChain and LangGraph Integration

# LangChain and LangGraph Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.gitignore](.gitignore)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/test_session_state.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/test_session_state.py)
- [rag_tutorials/agentic_rag_math_agent/rag/query_router.py](rag_tutorials/agentic_rag_math_agent/rag/query_router.py)
- [rag_tutorials/ai_blog_search/README.md](rag_tutorials/ai_blog_search/README.md)
- [rag_tutorials/ai_blog_search/app.py](rag_tutorials/ai_blog_search/app.py)
- [rag_tutorials/ai_blog_search/requirements.txt](rag_tutorials/ai_blog_search/requirements.txt)
- [rag_tutorials/autonomous_rag/autorag.py](rag_tutorials/autonomous_rag/autorag.py)
- [rag_tutorials/corrective_rag/README.md](rag_tutorials/corrective_rag/README.md)
- [rag_tutorials/corrective_rag/corrective_rag.py](rag_tutorials/corrective_rag/corrective_rag.py)
- [rag_tutorials/corrective_rag/requirements.txt](rag_tutorials/corrective_rag/requirements.txt)
- [rag_tutorials/hybrid_search_rag/README.md](rag_tutorials/hybrid_search_rag/README.md)
- [rag_tutorials/hybrid_search_rag/main.py](rag_tutorials/hybrid_search_rag/main.py)
- [rag_tutorials/hybrid_search_rag/requirements.txt](rag_tutorials/hybrid_search_rag/requirements.txt)
- [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py](rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py)
- [rag_tutorials/llama3.1_local_rag/llama3.1_local_rag.py](rag_tutorials/llama3.1_local_rag/llama3.1_local_rag.py)
- [rag_tutorials/llama3.1_local_rag/requirements.txt](rag_tutorials/llama3.1_local_rag/requirements.txt)
- [rag_tutorials/local_hybrid_search_rag/README.md](rag_tutorials/local_hybrid_search_rag/README.md)
- [rag_tutorials/local_hybrid_search_rag/local_main.py](rag_tutorials/local_hybrid_search_rag/local_main.py)
- [rag_tutorials/local_hybrid_search_rag/requirements.txt](rag_tutorials/local_hybrid_search_rag/requirements.txt)
- [rag_tutorials/rag_agent_cohere/README.md](rag_tutorials/rag_agent_cohere/README.md)
- [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py](rag_tutorials/rag_agent_cohere/rag_agent_cohere.py)
- [rag_tutorials/rag_agent_cohere/requirements.txt](rag_tutorials/rag_agent_cohere/requirements.txt)

</details>



This page documents the usage of LangChain and LangGraph frameworks across RAG implementations in the repository. LangChain provides building blocks for document processing, retrieval chains, and prompt templates, while LangGraph adds workflow orchestration capabilities with state management and conditional routing. Together, they enable sophisticated RAG pipelines with fallback mechanisms and multi-stage processing.

## Framework Distribution

The repository contains multiple systems using LangChain and LangGraph, with implementations often combining both frameworks for enhanced capabilities. Key examples include the Corrective RAG Agent [rag_tutorials/corrective_rag/README.md:1-2]() and the Cohere RAG Agent [rag_tutorials/rag_agent_cohere/README.md:1-3]().

**LangChain and LangGraph System Overview**

```mermaid
graph TB
    subgraph "LangChain & LangGraph Systems"
        CorrRAG["Corrective RAG Agent<br/>corrective_rag.py"]
        CohereRAG["Cohere RAG Agent<br/>rag_agent_cohere.py"]
        BlogSearch["AI Blog Search<br/>app.py"]
        KG_RAG["Knowledge Graph RAG<br/>knowledge_graph_rag.py"]
    end
    
    subgraph "Core Components"
        Chains["Retrieval & Doc Chains<br/>create_retrieval_chain"]
        Loaders["Document Loaders<br/>PyPDFLoader, WebBaseLoader"]
        Workflows["State Graphs<br/>StateGraph, ToolNode"]
        Agents["ReAct Agents<br/>create_react_agent"]
    end
    
    CorrRAG --> Workflows
    CohereRAG --> Agents
    BlogSearch --> Workflows
    KG_RAG --> Chains
    
    style CorrRAG fill:#f9f9f9
    style CohereRAG fill:#f9f9f9
```

**Sources**: [rag_tutorials/corrective_rag/corrective_rag.py:1-25](), [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:1-20](), [rag_tutorials/ai_blog_search/app.py:1-26]()

## LangChain Core Components

LangChain provides modular components for building RAG applications, focusing on document processing, embedding generation, and retrieval chains.

### Document Loading and Processing

Document loaders and text splitters convert raw files into processable chunks for vector storage.

```mermaid
graph LR
    subgraph "Document Sources"
        PDF["PyPDFLoader<br/>Local or URL"]
        Web["WebBaseLoader<br/>URL Parsing"]
        Text["TextLoader<br/>Local Files"]
    end
    
    subgraph "Processing Logic"
        Splitter["RecursiveCharacterTextSplitter<br/>chunk_size: 1000<br/>chunk_overlap: 200"]
        Docs["Document Chunks"]
    end
    
    PDF --> Splitter
    Web --> Splitter
    Text --> Splitter
    Splitter --> Docs
```

**Implementation Details**:
- **Recursive Splitting**: Standardized across apps using `chunk_size=1000` and `chunk_overlap=200` [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:103-104]().
- **Smart Loading**: `load_documents` functions differentiate between binary PDFs and HTML bodies to prevent "decoded garbage" in the vector store [rag_tutorials/corrective_rag/corrective_rag.py:156-175]().

**Sources**: [rag_tutorials/corrective_rag/corrective_rag.py:156-175](), [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:95-111]()

### Retrieval and Generation Chains

Chains coordinate document retrieval with LLM generation to produce grounded answers.

| Chain Component | Role | Implementation |
|:---|:---|:---|
| `create_stuff_documents_chain` | Combines retrieved docs into a single prompt context | [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:9]() |
| `create_retrieval_chain` | Links a retriever to a document chain for end-to-end RAG | [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:10]() |
| `create_retriever_tool` | Converts a vector store into a tool for agent use | [rag_tutorials/ai_blog_search/app.py:8]() |

**Sources**: [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:9-10](), [rag_tutorials/ai_blog_search/app.py:8]()

## LangGraph Workflow Orchestration

LangGraph extends LangChain with stateful workflows, enabling multi-stage RAG pipelines with conditional routing.

### State Graph Architecture

Workflows are defined using `StateGraph`, which manages the transitions between nodes based on the application's `AgentState`.

```mermaid
graph TB
    subgraph "AI Blog Search Workflow"
        START --> AgentNode["agent node<br/>ChatGoogleGenerativeAI"]
        AgentNode --> Condition{"tools_condition"}
        Condition -->|"retrieve"| ToolNode["retriever tool<br/>QdrantVectorStore"]
        ToolNode --> GradeDocs["grade_documents<br/>Relevance Check"]
        GradeDocs -->|"relevant"| Generate["generate<br/>Final Answer"]
        GradeDocs -->|"not relevant"| Rewrite["rewrite<br/>Query Transformation"]
        Rewrite --> AgentNode
        Generate --> END
    end
```

**State Definition**: Workflows use `TypedDict` to maintain message history and metadata across nodes [rag_tutorials/ai_blog_search/app.py:99-100]().

**Sources**: [rag_tutorials/ai_blog_search/app.py:99-234](), [rag_tutorials/corrective_rag/corrective_rag.py:406-430]()

### Node Implementation Patterns

Nodes are Python functions that receive the current state and return updates.

- **Agent Node**: Invokes the LLM to decide whether to call tools or generate a response [rag_tutorials/ai_blog_search/app.py:163-181]().
- **Grading Node**: Uses structured output (e.g., Pydantic `grade` model) to assess document relevance [rag_tutorials/ai_blog_search/app.py:118-160]().
- **Transformation Node**: Rewrites queries to improve retrieval when initial results are irrelevant [rag_tutorials/ai_blog_search/app.py:184-214]().

**Sources**: [rag_tutorials/ai_blog_search/app.py:118-214]()

## Corrective RAG Pattern

The Corrective RAG implementation [rag_tutorials/corrective_rag/corrective_rag.py]() uses a specialized LangGraph workflow to ensure answer quality through verification and fallback.

### Workflow Logic
1. **Retrieve**: Fetch documents from `QdrantVectorStore` [rag_tutorials/corrective_rag/corrective_rag.py:10]().
2. **Grade**: Filter documents for relevance using a specialized LLM prompt [rag_tutorials/corrective_rag/corrective_rag.py:280-336]().
3. **Decide**: If documents are insufficient, trigger `transform_query` and `web_search` [rag_tutorials/corrective_rag/corrective_rag.py:365-385]().
4. **Fallback**: Use `TavilySearchResults` to find information online when local documents fail [rag_tutorials/corrective_rag/corrective_rag.py:85-153]().

**Sources**: [rag_tutorials/corrective_rag/corrective_rag.py:85-385]()

## Knowledge Graph RAG Integration

Beyond vector-based RAG, the repository includes Knowledge Graph (KG) RAG implementations using Neo4j and local LLMs via Ollama [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:1-10]().

### KG RAG Components
- **Entity Extraction**: Uses LLMs to identify entities and relationships from raw text [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:173-203]().
- **Multi-hop Reasoning**: Queries Neo4j to find related entities within $N$ hops to build a context path [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:127-143]().
- **Verifiable Citations**: Returns answers with explicit source attribution and reasoning traces [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:54-70]().

**Sources**: [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:54-203]()

## Summary of Key Classes and Functions

| Entity | File Path | Purpose |
|:---|:---|:---|
| `StateGraph` | [rag_tutorials/ai_blog_search/app.py:23]() | Orchestrates workflow nodes and edges |
| `create_react_agent` | [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:13]() | Prebuilt agent pattern for tool usage |
| `QdrantVectorStore` | [rag_tutorials/ai_blog_search/app.py:2]() | LangChain wrapper for Qdrant storage |
| `KnowledgeGraphManager` | [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:75]() | Manages Neo4j interactions for KG-RAG |
| `RecursiveCharacterTextSplitter` | [rag_tutorials/corrective_rag/corrective_rag.py:7]() | Chunks documents while maintaining semantic context |

**Sources**: [rag_tutorials/ai_blog_search/app.py:2-23](), [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:13](), [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:75](), [rag_tutorials/corrective_rag/corrective_rag.py:7]()

---

# Page: MCP Protocol Integration

# MCP Protocol Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md](mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py](mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt](mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt)
- [mcp_ai_agents/browser_mcp_agent/README.md](mcp_ai_agents/browser_mcp_agent/README.md)
- [mcp_ai_agents/browser_mcp_agent/main.py](mcp_ai_agents/browser_mcp_agent/main.py)
- [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml](mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml)
- [mcp_ai_agents/browser_mcp_agent/mcp_agent.secrets.yaml.example](mcp_ai_agents/browser_mcp_agent/mcp_agent.secrets.yaml.example)
- [mcp_ai_agents/github_mcp_agent/README.md](mcp_ai_agents/github_mcp_agent/README.md)
- [mcp_ai_agents/github_mcp_agent/github_agent.py](mcp_ai_agents/github_mcp_agent/github_agent.py)
- [mcp_ai_agents/github_mcp_agent/requirements.txt](mcp_ai_agents/github_mcp_agent/requirements.txt)
- [mcp_ai_agents/multi_mcp_agent/README.md](mcp_ai_agents/multi_mcp_agent/README.md)
- [mcp_ai_agents/multi_mcp_agent/multi_mcp_agent.py](mcp_ai_agents/multi_mcp_agent/multi_mcp_agent.py)
- [mcp_ai_agents/multi_mcp_agent/requirements.txt](mcp_ai_agents/multi_mcp_agent/requirements.txt)
- [mcp_ai_agents/notion_mcp_agent/README.md](mcp_ai_agents/notion_mcp_agent/README.md)
- [mcp_ai_agents/notion_mcp_agent/notion_mcp_agent.py](mcp_ai_agents/notion_mcp_agent/notion_mcp_agent.py)
- [mcp_ai_agents/notion_mcp_agent/requirements.txt](mcp_ai_agents/notion_mcp_agent/requirements.txt)

</details>



This document explains the Model Context Protocol (MCP) integration pattern used across multiple AI agents in the repository. MCP standardizes how AI agents connect to external tools and services through a client-server architecture. This pattern enables consistent, reliable integration with services like Airbnb, GitHub, Notion, Google Maps, and browser automation via Playwright.

For information about specific MCP-based agents, see [Travel Planner and GitHub Agents](#4.1), [Notion and Multi-MCP Agents](#4.2), and [Browser Automation Agent](#4.3).

## MCP Protocol Overview

The Model Context Protocol defines a standardized communication layer between AI agents and external services. Instead of building custom integrations for each service, agents communicate with MCP servers that expose tool capabilities through a uniform interface.

### System Architecture: Natural Language to Tool Execution

This diagram bridges the user's natural language intent to the specific code entities that manage MCP connections.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["'Search GitHub for bugs' or<br/>'Browse to example.com'"]
    end

    subgraph "Code Entity Space (Agno & MCP-Agent)"
        direction TB
        AgentEntity["Agent<br/>(agno.agent.Agent or<br/>mcp_agent.agents.agent.Agent)"]
        
        subgraph "Standardized Tool Interface"
            MCPClient["MCPTools / MultiMCPTools<br/>(agno.tools.mcp)"]
            OpenAIAugmented["OpenAIAugmentedLLM<br/>(mcp_agent.workflows.llm)"]
        end
        
        subgraph "Process Management"
            StdioParams["StdioServerParameters<br/>(mcp.StdioServerParameters)"]
            MCPAppEntity["MCPApp<br/>(mcp_agent.app.MCPApp)"]
        end
    end

    subgraph "External Tool Space (MCP Servers)"
        PlaywrightServer["Playwright MCP Server<br/>(@playwright/mcp)"]
        GitHubServer["GitHub MCP Server<br/>(ghcr.io/github/github-mcp-server)"]
    end

    UserIntent --> AgentEntity
    AgentEntity --> MCPClient
    AgentEntity --> OpenAIAugmented
    MCPClient --> StdioParams
    OpenAIAugmented --> MCPAppEntity
    StdioParams --> GitHubServer
    MCPAppEntity --> PlaywrightServer
```

Sources: [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-81](), [mcp_ai_agents/github_mcp_agent/github_agent.py:74-87](), [mcp_ai_agents/browser_mcp_agent/main.py:6-9](), [mcp_ai_agents/browser_mcp_agent/main.py:43-46]()

**Key Benefits:**
- **Standardization**: Uniform interface for diverse services.
- **Isolation**: MCP servers run as separate processes (Docker or Node.js) with independent lifecycles.
- **Local Model Support**: Frameworks like `mcp-agent` allow routing MCP tool calls to local models via OpenAI-compatible endpoints like Ollama [mcp_ai_agents/browser_mcp_agent/README.md:59-61]().

## Implementation Frameworks

The repository demonstrates MCP integration using two primary frameworks: **Agno** (formerly Phidata) and **MCP-Agent**.

### 1. Agno Framework Integration
Agno uses `MCPTools` and `MultiMCPTools` to wrap MCP servers as standard agent tools.

#### MCPTools - Single Server Connection
Used for focused agents like the GitHub repository analyzer [mcp_ai_agents/github_mcp_agent/github_agent.py:89]().

```python
server_params = StdioServerParameters(
    command="docker",
    args=["run", "-i", "--rm", "ghcr.io/github/github-mcp-server"],
    env={...}
)
async with MCPTools(server_params=server_params) as mcp_tools:
    agent = Agent(tools=[mcp_tools])
```

#### MultiMCPTools - Multiple Server Connections
Used for complex agents like the Travel Planner which connects to Airbnb and Google Maps simultaneously [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-81]().

```python
mcp_tools = MultiMCPTools(
    [
        "npx -y @openbnb/mcp-server-airbnb --ignore-robots-txt",
        "npx @gongrzhe/server-travelplanner-mcp",
    ],      
    env={"GOOGLE_MAPS_API_KEY": google_maps_key},
    timeout_seconds=60,
)
await mcp_tools.connect()
```

Sources: [mcp_ai_agents/github_mcp_agent/github_agent.py:74-89](), [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-84]()

### 2. MCP-Agent Framework Integration
The `mcp-agent` framework (used in the Browser Agent) provides a more declarative configuration-driven approach.

#### Configuration-Driven Tools
Instead of defining server parameters in code, servers are defined in `mcp_agent.config.yaml` [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:11-15]().

```yaml
mcp:
  servers:
    playwright:
      command: "npx"
      args: ["@playwright/mcp@latest"]
```

#### Agent Initialization Flow
The Browser Agent initializes an `MCPApp` context before attaching an LLM to the agent [mcp_ai_agents/browser_mcp_agent/main.py:53-87]().

```mermaid
sequenceDiagram
    participant Main as main.py
    participant App as MCPApp
    participant Agent as Agent (mcp_agent)
    participant LLM as OpenAIAugmentedLLM

    Main->>App: MCPApp(name="streamlit_mcp_agent")
    Main->>App: __aenter__()
    Main->>Agent: Agent(name="browser", server_names=["playwright"])
    Main->>Agent: initialize()
    Agent->>App: Fetch server config
    Main->>Agent: attach_llm(OpenAIAugmentedLLM)
    Agent-->>LLM: Created
```

Sources: [mcp_ai_agents/browser_mcp_agent/main.py:43-76](), [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:11-15]()

## Server Configuration Patterns

### StdioServerParameters Structure
`StdioServerParameters` defines the process lifecycle for the MCP server.

| Parameter | Type | Purpose | Example Values |
|-----------|------|---------|----------------|
| `command` | `str` | Executable to run | `"docker"`, `"npx"` |
| `args` | `List[str]` | CLI arguments | `["run", "-i", "--rm", ...]` |
| `env` | `Dict[str, str]` | Environment variables | `{"GITHUB_TOKEN": "..."}` |

Sources: [mcp_ai_agents/github_mcp_agent/github_agent.py:74-87](), [mcp_ai_agents/notion_mcp_agent/notion_mcp_agent.py:60-68]()

### Browser Automation Pattern (Playwright)
The Browser MCP Agent uses the `@playwright/mcp` server to allow natural language control of a real browser [mcp_ai_agents/browser_mcp_agent/README.md:5-14]().

**Key Capabilities:**
- **Navigation**: `Go to URL`, `Go back` [mcp_ai_agents/browser_mcp_agent/README.md:101-102]().
- **Interaction**: `Click button`, `Scroll`, `Fill form` [mcp_ai_agents/browser_mcp_agent/README.md:105-106]().
- **Extraction**: `Take screenshot`, `Summarize content` [mcp_ai_agents/browser_mcp_agent/README.md:109-111]().

Sources: [mcp_ai_agents/browser_mcp_agent/README.md:5-111](), [mcp_ai_agents/browser_mcp_agent/main.py:61-70]()

## Connection Lifecycle Management

### Async Context Manager vs. Manual Connect
The repository demonstrates two ways to manage the persistent connection to the MCP server.

**Pattern 1: Async Context Manager (Automatic)**
Used in the GitHub Agent [mcp_ai_agents/github_mcp_agent/github_agent.py:89-104]().
```python
async with MCPTools(server_params=server_params) as mcp_tools:
    # Tools are connected here
    response = await agent.arun(message)
# Tools are automatically closed here
```

**Pattern 2: Manual Session State (Persistent)**
Used in the Browser Agent with Streamlit to keep the browser session alive across user queries [mcp_ai_agents/browser_mcp_agent/main.py:41-50]().
```python
if 'initialized' not in st.session_state:
    st.session_state.mcp_app = MCPApp(...)
    # Connection persists in st.session_state
```

Sources: [mcp_ai_agents/github_mcp_agent/github_agent.py:89-104](), [mcp_ai_agents/browser_mcp_agent/main.py:41-50]()

## Authentication and Environment Variables

MCP servers receive credentials through environment variables. The repository utilizes three patterns for passing these:

1.  **Direct Injection**: Passing specific keys into the `env` dictionary of `StdioServerParameters` [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:77-79]().
2.  **Environment Spreading**: Using `**os.environ` to pass all local variables to the sub-process [mcp_ai_agents/github_mcp_agent/github_agent.py:82-86]().
3.  **JSON Headers**: Passing structured auth data via `OPENAPI_MCP_HEADERS` (used for Notion) [mcp_ai_agents/notion_mcp_agent/notion_mcp_agent.py:64-67]().

### API Key Requirements

| Agent | Required Keys | Usage |
|-------|---------------|-------|
| **Travel Planner** | `OPENAI_API_KEY`, `GOOGLE_MAPS_API_KEY` | Model access and Maps MCP auth [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md:44-46]() |
| **GitHub Agent** | `OPENAI_API_KEY`, `GITHUB_TOKEN` | Model access and GitHub API auth [mcp_ai_agents/github_mcp_agent/github_agent.py:18-26]() |
| **Browser Agent** | `OPENAI_API_KEY` (or Ollama) | Command interpretation [mcp_ai_agents/browser_mcp_agent/README.md:46-51]() |

Sources: [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md:44-46](), [mcp_ai_agents/github_mcp_agent/github_agent.py:18-26](), [mcp_ai_agents/browser_mcp_agent/README.md:46-51]()

---

# Page: Vector Database Patterns

# Vector Database Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_tutorials/agentic_rag_math_agent/rag/query_router.py](rag_tutorials/agentic_rag_math_agent/rag/query_router.py)
- [rag_tutorials/ai_blog_search/README.md](rag_tutorials/ai_blog_search/README.md)
- [rag_tutorials/ai_blog_search/app.py](rag_tutorials/ai_blog_search/app.py)
- [rag_tutorials/ai_blog_search/requirements.txt](rag_tutorials/ai_blog_search/requirements.txt)
- [rag_tutorials/corrective_rag/README.md](rag_tutorials/corrective_rag/README.md)
- [rag_tutorials/corrective_rag/corrective_rag.py](rag_tutorials/corrective_rag/corrective_rag.py)
- [rag_tutorials/corrective_rag/requirements.txt](rag_tutorials/corrective_rag/requirements.txt)
- [rag_tutorials/deepseek_local_rag_agent/README.md](rag_tutorials/deepseek_local_rag_agent/README.md)
- [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py](rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py)
- [rag_tutorials/deepseek_local_rag_agent/requirements.txt](rag_tutorials/deepseek_local_rag_agent/requirements.txt)
- [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py](rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py)
- [rag_tutorials/rag_database_routing/README.md](rag_tutorials/rag_database_routing/README.md)
- [rag_tutorials/rag_database_routing/rag_database_routing.py](rag_tutorials/rag_database_routing/rag_database_routing.py)
- [rag_tutorials/rag_database_routing/requirements.txt](rag_tutorials/rag_database_routing/requirements.txt)
- [rag_tutorials/vision_rag/README.md](rag_tutorials/vision_rag/README.md)
- [rag_tutorials/vision_rag/requirements.txt](rag_tutorials/vision_rag/requirements.txt)
- [rag_tutorials/vision_rag/vision_rag.py](rag_tutorials/vision_rag/vision_rag.py)
- [starter_ai_agents/ai_medical_imaging_agent/ai_medical_imaging.py](starter_ai_agents/ai_medical_imaging_agent/ai_medical_imaging.py)
- [starter_ai_agents/ai_medical_imaging_agent/requirements.txt](starter_ai_agents/ai_medical_imaging_agent/requirements.txt)

</details>



This document covers the vector database integration patterns used across the RAG implementations in the repository. It focuses on the technical implementation details for **Qdrant**, **ChromaDB**, and **PgVector**, including collection management, embedding strategies, and intelligent routing.

## Purpose and Scope

This page documents the technical patterns for integrating vector databases in RAG applications, including:

- **Vector database selection and configuration** (Qdrant, Chroma, PgVector)
- **Collection management** (creation, indexing, storage)
- **Embedding storage and retrieval** strategies
- **Distance metrics** and similarity search configuration
- **Cloud vs. local deployment** patterns
- **Client initialization** and connection management

## Vector Database Distribution

The repository demonstrates multiple vector database implementations, with Qdrant being the most prevalent for production-grade tutorials:

| Database | Deployment Mode | Primary Use Cases |
|----------|-----------------|-------------------|
| **Qdrant** | Cloud + Local | Production RAG, agentic workflows, multi-collection routing |
| **Chroma** | Local | Development, prototyping |
| **PgVector** | Self-hosted | Autonomous RAG with PostgreSQL-based systems |

**Sources:** [rag_tutorials/rag_database_routing/README.md:50-56](), [rag_tutorials/deepseek_local_rag_agent/README.md:57-64](), [rag_tutorials/corrective_rag/README.md:50-59]()

---

## Qdrant Integration Patterns

### Cloud-Based Qdrant Architecture

**Cloud Qdrant Client Initialization**

```mermaid
graph TB
    subgraph "Streamlit Session State"
        State["st.session_state"]
        InitState["init_session_state()"]
    end
    
    subgraph "Model & Client Setup"
        InitModels["initialize_models()"]
        QClient["QdrantClient<br/>(url, api_key)"]
        EmbedModel["OpenAIEmbeddings<br/>(text-embedding-3-small)"]
    end
    
    subgraph "Collection Lifecycle"
        GetColl["client.get_collection()"]
        CreateColl["client.create_collection()"]
        VParams["VectorParams<br/>(size=1536, distance=COSINE)"]
    end
    
    subgraph "LangChain Integration"
        LC_Qdrant["Qdrant<br/>(langchain_community.vectorstores)"]
    end
    
    InitState --> State
    State --> InitModels
    InitModels --> QClient
    InitModels --> EmbedModel
    QClient --> GetColl
    GetColl -- "If missing" --> CreateColl
    CreateColl --> VParams
    VParams --> LC_Qdrant
    EmbedModel --> LC_Qdrant
```

**Database Routing RAG Pattern:**
The system initializes Qdrant using session state variables and validates connectivity before proceeding with collection mapping [rag_tutorials/rag_database_routing/rag_database_routing.py:70-110]().

```python
def initialize_models():
    """Initialize OpenAI models and Qdrant client"""
    if (st.session_state.openai_api_key and 
        st.session_state.qdrant_url and 
        st.session_state.qdrant_api_key):
        
        st.session_state.embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        
        client = QdrantClient(
            url=st.session_state.qdrant_url,
            api_key=st.session_state.qdrant_api_key
        )
        # Test connection
        client.get_collections()
```

**Sources:** [rag_tutorials/rag_database_routing/rag_database_routing.py:25-110]()

---

### Local Qdrant Architecture (Deepseek RAG)

For local RAG implementations, Qdrant is often paired with local embedding models via Ollama [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:19-35]().

**Local RAG Data Flow:**

```mermaid
graph LR
    subgraph "Local Inference"
        Ollama["Ollama Service"]
        Embedder["OllamaEmbedderr<br/>(snowflake-arctic-embed)"]
    end
    
    subgraph "Vector Storage"
        QClient["QdrantClient<br/>(timeout=60)"]
        VS["QdrantVectorStore<br/>(langchain_qdrant)"]
    end
    
    subgraph "Document Processing"
        Splitter["RecursiveCharacterTextSplitter<br/>(chunk_size=1000)"]
    end
    
    Splitter --> Embedder
    Embedder --> VS
    VS --> QClient
```

**Custom Ollama Embedder Pattern:**
To bridge Agno's `OllamaEmbedder` with LangChain-based vector stores, a wrapper class is implemented [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:19-35]():

```python
class OllamaEmbedderr(Embeddings):
    def __init__(self, model_name="snowflake-arctic-embed"):
        self.embedder = OllamaEmbedder(id=model_name, dimensions=1024)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self.embed_query(text) for text in texts]

    def embed_query(self, text: str) -> List[float]:
        return self.embedder.get_embedding(text)
```

**Sources:** [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:19-35](), [rag_tutorials/deepseek_local_rag_agent/README.md:43-55]()

---

### Multi-Collection Routing Pattern

In advanced RAG systems, queries are routed to specialized collections based on semantic intent [rag_tutorials/rag_database_routing/rag_database_routing.py:52-68]().

**Collection Configuration Pattern:**
```python
@dataclass
class CollectionConfig:
    name: str
    description: str
    collection_name: str

COLLECTIONS: Dict[DatabaseType, CollectionConfig] = {
    "products": CollectionConfig(
        name="Product Information",
        description="Product details, specifications, and features",
        collection_name="products_collection"
    ),
    "support": CollectionConfig(
        name="Customer Support & FAQ",
        collection_name="support_collection"
    ),
    "finance": CollectionConfig(
        name="Financial Information",
        collection_name="finance_collection"
    )
}
```

**Routing Strategy:**
The system uses a `route_query` function that performs a `similarity_search_with_score` across all available databases and compares average scores to determine the best match [rag_tutorials/rag_database_routing/rag_database_routing.py:158-185]().

**Sources:** [rag_tutorials/rag_database_routing/rag_database_routing.py:45-68](), [rag_tutorials/rag_database_routing/rag_database_routing.py:158-185]()

---

## Intelligent Query Routing Architecture

**Route Query Flow with Fallback Strategy:**

```mermaid
graph TB
    subgraph "Query Analysis"
        Input["User Question"]
        SimSearch["similarity_search_with_score<br/>(k=3)"]
    end
    
    subgraph "Routing Logic"
        ScoreComp{"avg_score > 0.5?"}
        AgnoRouter["create_routing_agent()<br/>(Agno Agent)"]
    end
    
    subgraph "Execution Path"
        QueryDB["query_database()"]
        WebFallback["_handle_web_fallback()<br/>(DuckDuckGo/Tavily)"]
    end
    
    Input --> SimSearch
    SimSearch --> ScoreComp
    ScoreComp -- "Yes" --> QueryDB
    ScoreComp -- "No" --> AgnoRouter
    AgnoRouter -- "Decision" --> QueryDB
    AgnoRouter -- "Uncertain" --> WebFallback
```

**Fallback Mechanisms:**
1. **Vector Similarity:** Primary check using average scores [rag_tutorials/rag_database_routing/rag_database_routing.py:174]().
2. **LLM Routing:** Secondary check using an Agno `Agent` as a "routing expert" [rag_tutorials/rag_database_routing/rag_database_routing.py:136-156]().
3. **Web Search:** Final fallback using `DuckDuckGoSearchRun` or `TavilySearchResults` [rag_tutorials/rag_database_routing/rag_database_routing.py:208-226](), [rag_tutorials/corrective_rag/corrective_rag.py:85-153]().

**Sources:** [rag_tutorials/rag_database_routing/rag_database_routing.py:136-226](), [rag_tutorials/corrective_rag/corrective_rag.py:85-153]()

---

## Multimodal and Graph Patterns

### Vision RAG Pattern (Cohere Embed-4)
For visual document retrieval, the system uses `cohere.ClientV2` with the `embed-v4.0` model [rag_tutorials/vision_rag/vision_rag.py:128-145]().

- **Input Type:** `search_document`
- **Embedding Type:** `float`
- **Processing:** PDF pages are converted to base64 images and embedded directly without OCR [rag_tutorials/vision_rag/vision_rag.py:150-185]().

**Sources:** [rag_tutorials/vision_rag/vision_rag.py:128-185]()

### Knowledge Graph RAG Pattern (Neo4j)
The `KnowledgeGraphManager` class handles entity and relationship storage in Neo4j to support multi-hop reasoning [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:75-167]().

**Key Functions:**
- `add_entity(entity)`: Uses Cypher `MERGE` to create unique nodes [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:89-107]().
- `find_related_entities(entity_name, hops)`: Executes path-finding queries across N-hops [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:127-143]().
- `semantic_search(query)`: Matches entities based on property keywords [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:145-167]().

**Sources:** [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py:75-167]()

---

## Summary of Configuration Constants

| Parameter | Qdrant (Standard) | Qdrant (Local) | Vision RAG |
|-----------|-------------------|----------------|------------|
| **Distance** | `Distance.COSINE` | `Distance.COSINE` | N/A (Cohere) |
| **Vector Size** | 1536 (OpenAI) | 1024 (Snowflake) | 1024 (Cohere) |
| **Chunk Size** | 1000 | 1000 | N/A (Per Page) |
| **Chunk Overlap** | 200 | 200 | N/A |
| **Timeout** | N/A | 60s | N/A |

**Sources:** [rag_tutorials/rag_database_routing/rag_database_routing.py:88-97](), [rag_tutorials/deepseek_local_rag_agent/deepseek_rag_agent.py:27-159](), [rag_tutorials/vision_rag/vision_rag.py:131-136]()

---

# Page: Streamlit UI Development

# Streamlit UI Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.gitignore](.gitignore)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_research_papers/chat_arxiv_llama3.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_research_papers/chat_arxiv_llama3.py)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/FIX_SUMMARY.md)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py)
- [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/test_session_state.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/test_session_state.py)
- [advanced_llm_apps/cursor_ai_experiments/multi_agent_researcher.py](advanced_llm_apps/cursor_ai_experiments/multi_agent_researcher.py)
- [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_app.py](advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_app.py)
- [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_demo.py](advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_demo.py)
- [mcp_ai_agents/browser_mcp_agent/README.md](mcp_ai_agents/browser_mcp_agent/README.md)
- [mcp_ai_agents/browser_mcp_agent/main.py](mcp_ai_agents/browser_mcp_agent/main.py)
- [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml](mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml)
- [mcp_ai_agents/browser_mcp_agent/mcp_agent.secrets.yaml.example](mcp_ai_agents/browser_mcp_agent/mcp_agent.secrets.yaml.example)
- [rag_tutorials/rag_agent_cohere/README.md](rag_tutorials/rag_agent_cohere/README.md)
- [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py](rag_tutorials/rag_agent_cohere/rag_agent_cohere.py)
- [rag_tutorials/rag_agent_cohere/requirements.txt](rag_tutorials/rag_agent_cohere/requirements.txt)
- [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py](starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py)
- [starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py](starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py)
- [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py](starter_ai_agents/ai_music_generator_agent/music_generator_agent.py)
- [starter_ai_agents/ai_music_generator_agent/requirements.txt](starter_ai_agents/ai_music_generator_agent/requirements.txt)

</details>



## Purpose and Scope

This document covers Streamlit UI development patterns used across the applications in the repository. Streamlit serves as the primary frontend framework, providing rapid prototyping capabilities for RAG systems, multi-agent applications, and MCP agents. The repository utilizes Streamlit for session-based state management, asynchronous execution handling, and interactive component rendering.

---

## Application Architecture Overview

### Streamlit Application Structure

```mermaid
graph TB
    subgraph "Streamlit Application"
        PageConfig["st.set_page_config()<br/>title, icon, layout"]
        SessionState["st.session_state<br/>Persistent Data Store"]
        Sidebar["st.sidebar<br/>Configuration & Settings"]
        MainArea["Main Content Area"]
        
        subgraph "Initialization Phase"
            InitState["init_session_state()"]
            InitModels["initialize_models() / setup_agent()"]
        end
        
        subgraph "Sidebar Components"
            APIForm["API Key Inputs"]
            ConfigInputs["Configuration Settings"]
            ActionButtons["Clear/Reset Buttons"]
        end
        
        subgraph "Main Area Components"
            FileUpload["st.file_uploader()"]
            Tabs["st.tabs()"]
            Expanders["st.expander()"]
            ChatInterface["Chat Interface / Text Area"]
            StatusMsgs["Status Messages / Spinners"]
        end
        
        PageConfig --> InitState
        InitState --> SessionState
        SessionState --> Sidebar
        SessionState --> MainArea
        
        Sidebar --> APIForm
        Sidebar --> ConfigInputs
        Sidebar --> ActionButtons
        
        MainArea --> FileUpload
        MainArea --> Tabs
        MainArea --> Expanders
        MainArea --> ChatInterface
        MainArea --> StatusMsgs
    end
```

**Sources:** [mcp_ai_agents/browser_mcp_agent/main.py:12-51](), [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:22-82](), [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:45-58]()

---

## Session State Management

### Session State Initialization Pattern

All Streamlit applications use a dedicated initialization block or function to set up session state variables. This ensures that persistent objects (like agent instances or event loops) are not recreated on every script rerun.

```mermaid
graph LR
    subgraph "st.session_state Initialization"
        Check["'key' not in<br/>st.session_state"]
        Init["st.session_state.key = value"]
        Skip["Use existing value"]
        
        Check -->|False| Skip
        Check -->|True| Init
    end
    
    subgraph "Code Entities (mcp_ai_agents/browser_mcp_agent/main.py)"
        loop["st.session_state.loop<br/>asyncio.new_event_loop()"]
        mcp_app["st.session_state.mcp_app<br/>MCPApp instance"]
        initialized["st.session_state.initialized<br/>Boolean flag"]
        is_processing["st.session_state.is_processing<br/>Execution lock"]
    end
```

| Application | Session State Variables | Purpose |
|------------|------------------------|---------|
| Browser MCP Agent | `mcp_app`, `mcp_context`, `browser_agent`, `loop`, `is_processing` | Manages the `asyncio` loop and persistent MCP agent context [mcp_ai_agents/browser_mcp_agent/main.py:41-51]() |
| Cohere RAG Agent | `api_keys_submitted`, `chat_history`, `vectorstore`, `qdrant_url` | Manages vector store connections and conversation history [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:22-33]() |
| YouTube Chat | `app`, `current_video_url`, `transcript_loaded`, `chat_history` | Stores `embedchain.App` instance and transcript metadata [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py:135-146]() |
| Data Analyst Agent | `openai_key`, `generated_code` | Persists API credentials and generated SQL/Python logic [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:51-52]() |

**Sources:** [mcp_ai_agents/browser_mcp_agent/main.py:41-51](), [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:22-33](), [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py:135-146]()

---

## Async Execution Patterns

### Integrating Asyncio with Streamlit

Because many agent frameworks (like `mcp-agent`) rely on `asyncio`, the UI must bridge the synchronous Streamlit lifecycle with asynchronous execution. The repository uses a pattern of storing a `new_event_loop` in session state and calling `run_until_complete`.

```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit (main.py)
    participant State as st.session_state
    participant Loop as asyncio Loop
    participant Agent as MCP Agent

    User->>UI: Clicks "Run Command"
    UI->>State: Set is_processing = True
    UI->>UI: st.rerun()
    UI->>Loop: loop.run_until_complete(run_mcp_agent)
    Loop->>Agent: await llm.generate_str()
    Agent-->>Loop: Response
    Loop-->>UI: Result
    UI->>State: last_result = Result
    UI->>State: is_processing = False
    UI->>UI: st.rerun()
    UI->>User: Display Response
```

**Implementation Details:**
- **Initialization:** An event loop is created once and stored: `st.session_state.loop = asyncio.new_event_loop()` [mcp_ai_agents/browser_mcp_agent/main.py:48]().
- **Execution:** The main logic is wrapped in an `async` function (e.g., `run_mcp_agent`) and executed via `st.session_state.loop.run_until_complete()` [mcp_ai_agents/browser_mcp_agent/main.py:141]().
- **UI Locking:** The `is_processing` flag disables buttons during execution to prevent concurrent loop access [mcp_ai_agents/browser_mcp_agent/main.py:134]().

**Sources:** [mcp_ai_agents/browser_mcp_agent/main.py:41-51](), [mcp_ai_agents/browser_mcp_agent/main.py:139-146]()

---

## Sidebar and Configuration Patterns

### API Credential Management

Applications often use `st.sidebar` to collect API keys, providing immediate validation before allowing the user to proceed.

```python
# Sidebar validation pattern from rag_agent_cohere.py:34-66
def sidebar_api_form():
    with st.sidebar:
        st.header("API Credentials")
        if st.session_state.api_keys_submitted:
            st.success("API credentials verified")
            if st.button("Reset Credentials"):
                st.session_state.clear()
                st.rerun()
            return True
        
        with st.form("api_credentials"):
            cohere_key = st.text_input("Cohere API Key", type="password")
            # ... other inputs ...
            if st.form_submit_button("Submit Credentials"):
                # Connection logic here
                st.session_state.api_keys_submitted = True
                st.rerun()
```

**Sources:** [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:34-66](), [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:12-15](), [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:48-55]()

---

## Data Visualization and Comparison

### The Comparison Pattern (Toonify)

For optimization tools, Streamlit is used to display side-by-side metrics and cost projections using `st.columns` and `st.metric`.

| Component | Usage | Source |
|-----------|-------|--------|
| `st.metric` | Displays size reduction, token savings, and cost delta | [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_app.py:165-172]() |
| `st.code` | Shows JSON vs. TOON format side-by-side | [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_app.py:179-184]() |
| `st.tabs` | Organizes Comparison, Custom Data, and Benchmarks | [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_app.py:88]() |

**Sources:** [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_app.py:148-186]()

---

## File Handling and Media

### Document and Media Processing

Streamlit's `st.file_uploader` and media components are integrated with agent tools to handle diverse data types.

- **Data Analysis:** `st.file_uploader` accepts CSV/Excel, which is then processed via `Pandas` and loaded into `DuckDB` [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:11-39]().
- **Music Generation:** The UI uses `st.audio` to play generated `.mp3` files and `st.download_button` for user export [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:76-84]().
- **RAG Systems:** `PyPDFLoader` is used in conjunction with `tempfile` to handle uploaded documents before vectorization [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:95-111]().

**Sources:** [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:58-79](), [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:70-84](), [rag_tutorials/rag_agent_cohere/rag_agent_cohere.py:95-111]()

---

## Summary of UI Components

| Category | Streamlit Function | Code Entity / Use Case |
|----------|-------------------|------------------------|
| **Feedback** | `st.spinner` | `with st.spinner("Generating music... 🎵")` [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:46]() |
| **Input** | `st.text_area` | User prompts for agents [mcp_ai_agents/browser_mcp_agent/main.py:37]() |
| **Display** | `st.dataframe` | Interactive preview of uploaded data [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:67]() |
| **Layout** | `st.expander` | Instructions and "How to use" guides [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py:102]() |
| **Navigation** | `st.sidebar` | Example commands and API settings [mcp_ai_agents/browser_mcp_agent/main.py:19]() |

**Sources:** [mcp_ai_agents/browser_mcp_agent/main.py:19-37](), [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:46](), [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:67](), [advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos/chat_youtube.py:102]()

---

# Page: Google ADK Agent Patterns

# Google ADK Agent Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/.env.example](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/.env.example)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/README.md](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/README.md)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/__init__.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/__init__.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/adk_runtime.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/adk_runtime.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/agent.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/agent.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/assets/earnings-call-analyst-agent-architecture.png](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/assets/earnings-call-analyst-agent-architecture.png)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/app.js](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/app.js)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/index.html](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/index.html)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/server.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/live_demo/server.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/research.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/research.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/tests/test_core_contracts.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/tests/test_core_contracts.py)
- [advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/youtube_ingest.py](advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent/youtube_ingest.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md](ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_3_tool_execution_callbacks/README.md](ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_3_tool_execution_callbacks/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md](ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/README.md](ai_agent_framework_crash_course/google_adk_crash_course/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/1_personal_assistant_agent/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/1_personal_assistant_agent/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/2_1_support_ticket_agent/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/2_1_support_ticket_agent/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_1_execution_methods/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_1_execution_methods/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_2_conversation_management/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_2_conversation_management/README.md)
- [always_on_agents/always_on_hn_briefing_agent/README.md](always_on_agents/always_on_hn_briefing_agent/README.md)
- [always_on_agents/always_on_hn_briefing_agent/__init__.py](always_on_agents/always_on_hn_briefing_agent/__init__.py)
- [always_on_agents/always_on_hn_briefing_agent/agent.py](always_on_agents/always_on_hn_briefing_agent/agent.py)
- [always_on_agents/always_on_hn_briefing_agent/assets/always-on-hn-briefing-agent.png](always_on_agents/always_on_hn_briefing_agent/assets/always-on-hn-briefing-agent.png)
- [always_on_agents/always_on_hn_briefing_agent/delivery.py](always_on_agents/always_on_hn_briefing_agent/delivery.py)
- [always_on_agents/always_on_hn_briefing_agent/requirements.txt](always_on_agents/always_on_hn_briefing_agent/requirements.txt)
- [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py](always_on_agents/always_on_hn_briefing_agent/scheduler_api.py)
- [always_on_agents/always_on_hn_briefing_agent/scout.py](always_on_agents/always_on_hn_briefing_agent/scout.py)
- [always_on_agents/always_on_hn_briefing_agent/tests/eval/eval_config.yaml](always_on_agents/always_on_hn_briefing_agent/tests/eval/eval_config.yaml)
- [always_on_agents/always_on_hn_briefing_agent/tests/unit/test_scheduler_api.py](always_on_agents/always_on_hn_briefing_agent/tests/unit/test_scheduler_api.py)
- [voice_ai_agents/insurance_claim_live_agent_team/.env.example](voice_ai_agents/insurance_claim_live_agent_team/.env.example)
- [voice_ai_agents/insurance_claim_live_agent_team/README.md](voice_ai_agents/insurance_claim_live_agent_team/README.md)
- [voice_ai_agents/insurance_claim_live_agent_team/__init__.py](voice_ai_agents/insurance_claim_live_agent_team/__init__.py)
- [voice_ai_agents/insurance_claim_live_agent_team/agent.py](voice_ai_agents/insurance_claim_live_agent_team/agent.py)
- [voice_ai_agents/insurance_claim_live_agent_team/assets/insurance-claim-live-agent-team-architecture.png](voice_ai_agents/insurance_claim_live_agent_team/assets/insurance-claim-live-agent-team-architecture.png)
- [voice_ai_agents/insurance_claim_live_agent_team/examples.py](voice_ai_agents/insurance_claim_live_agent_team/examples.py)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/app.js](voice_ai_agents/insurance_claim_live_agent_team/live_demo/app.js)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/index.html](voice_ai_agents/insurance_claim_live_agent_team/live_demo/index.html)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py](voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/styles.css](voice_ai_agents/insurance_claim_live_agent_team/live_demo/styles.css)
- [voice_ai_agents/insurance_claim_live_agent_team/policies.py](voice_ai_agents/insurance_claim_live_agent_team/policies.py)
- [voice_ai_agents/insurance_claim_live_agent_team/requirements.txt](voice_ai_agents/insurance_claim_live_agent_team/requirements.txt)

</details>



The Google Agent Development Kit (ADK) is a modular framework optimized for Gemini models, designed to build production-grade AI agents with structured workflows and persistent state management [ai_agent_framework_crash_course/google_adk_crash_course/README.md:8-10](). This page documents the core architectural patterns used across the repository's production implementations, specifically focusing on graph-based orchestration, deterministic nodes, and session lifecycles.

## 1. Core Architectural Components

The ADK architecture centers on a session-based execution model where agents interact with a shared state.

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Agent Base** | `BaseAgent` | The abstract base class for all functional units in ADK [voice_ai_agents/insurance_claim_live_agent_team/agent.py:10-10](). |
| **LLM Node** | `LlmAgent` | An agent that uses a generative model to process natural language or produce structured output [voice_ai_agents/insurance_claim_live_agent_team/agent.py:10-10](). |
| **Deterministic Node** | `FunctionNode` | A custom wrapper for Python functions that interact with the ADK session state [voice_ai_agents/insurance_claim_live_agent_team/agent.py:146-162](). |
| **Orchestrator** | `SequentialAgent` | Manages a deterministic pipeline of sub-agents [voice_ai_agents/insurance_claim_live_agent_team/agent.py:10-10](). |
| **Session Service** | `InMemorySessionService` | Manages the persistence of agent state and event history during a run [voice_ai_agents/insurance_claim_live_agent_team/agent.py:14-14](). |
| **Runner** | `Runner` | The execution engine that triggers agent logic within a specific session [voice_ai_agents/insurance_claim_live_agent_team/agent.py:13-13](). |

### Sources:
- [voice_ai_agents/insurance_claim_live_agent_team/agent.py:10-162]()
- [ai_agent_framework_crash_course/google_adk_crash_course/README.md:8-18]()

---

## 2. ADK Runner Lifecycle and Data Flow

The `Runner` orchestrates the interaction between the application's external triggers (e.g., a FastAPI endpoint) and the internal agent graph.

### ADK Execution Flow Diagram
This diagram maps the transition from "Natural Language Space" (User Input) to "Code Entity Space" (ADK Classes).

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Message / Voice Turn"]
    end

    subgraph "Code Entity Space (ADK Framework)"
        API["FastAPI / server.py"]
        RN["Runner (google.adk.runners)"]
        SS["InMemorySessionService"]
        AG["SequentialAgent (root_agent)"]
        CTX["InvocationContext"]
    end

    User -- "POST /api/message" --> API
    API -- "runner.run(agent_id, session_id)" --> RN
    RN -- "get_session(session_id)" --> SS
    SS -- "Load State" --> RN
    RN -- "run(ctx)" --> AG
    AG -- "Updates ctx.session.state" --> CTX
    CTX -- "Yields Events" --> RN
    RN -- "Return Final State" --> API
    API -- "JSON Response" --> User
```

**Implementation Details:**
- **Session Retrieval**: The `Runner` uses a `session_id` to look up the current conversation context in the `InMemorySessionService` [voice_ai_agents/insurance_claim_live_agent_team/agent.py:228-233]().
- **Context Injection**: During execution, the `Runner` creates an `InvocationContext` which provides the agent access to the current `session.state` [voice_ai_agents/insurance_claim_live_agent_team/agent.py:157-160]().
- **State Deltas**: Agents emit `Event` objects containing `state_delta` updates, which are merged back into the primary session state [voice_ai_agents/insurance_claim_live_agent_team/agent.py:138-144]().

### Sources:
- [voice_ai_agents/insurance_claim_live_agent_team/agent.py:138-235]()
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:22-59]()

---

## 3. Hybrid Graph Patterns: LLM + FunctionNodes

Production agents in this repo use a hybrid pattern where LLMs handle unstructured extraction, while `FunctionNodes` enforce deterministic business logic.

### Entity Mapping: Insurance Claim Workflow
The following diagram demonstrates how the `insurance_claim_live_agent_team` uses ADK to bridge raw conversation to a structured insurance packet.

```mermaid
graph LR
    subgraph "Unstructured Space"
        Transcript["Claimant Transcript"]
    end

    subgraph "ADK Graph (agent.py)"
        Node1["LlmAgent: extract_claim_facts"]
        Node2["FunctionNode: validate_claim_handler"]
        Node3["FunctionNode: fraud_safety_handler"]
        Node4["FinalPacketNode: final_packet_handler"]
    end

    subgraph "Deterministic Output"
        Packet["ClaimIntakePacket (Pydantic)"]
        MD["final_markdown"]
    end

    Transcript --> Node1
    Node1 -- "Update: normalized_claim" --> Node2
    Node2 -- "Update: field_validation" --> Node3
    Node3 -- "Update: fraud_safety_gate" --> Node4
    Node4 --> Packet
    Node4 --> MD
```

**Key Code Entities:**
- **`FunctionNode`**: A specialized `BaseAgent` subclass that executes a Python `handler`. It is used for tasks like `validate_required_claim_fields` [voice_ai_agents/insurance_claim_live_agent_team/agent.py:146-162]().
- **`SequentialAgent`**: Acts as the `root_agent`, defining the linear execution order of the extraction and validation nodes [voice_ai_agents/insurance_claim_live_agent_team/agent.py:218-225]().
- **State Keys**: Nodes communicate by writing to specific keys in `ctx.session.state`, such as `normalized_claim`, `field_validation`, and `claim_classification` [voice_ai_agents/insurance_claim_live_agent_team/agent.py:123-129]().

### Sources:
- [voice_ai_agents/insurance_claim_live_agent_team/agent.py:146-225]()
- [voice_ai_agents/insurance_claim_live_agent_team/policies.py:20-34]()

---

## 4. Session and State Management

ADK distinguishes between **Events** (the history of what happened) and **State** (the current snapshot of data).

### State Persistence Patterns
1. **In-Memory**: Used for real-time applications like the `insurance_claim_live_agent_team`, where session state is volatile and exists only for the duration of the server process [voice_ai_agents/insurance_claim_live_agent_team/agent.py:14-14]().
2. **Persistent (SQLite)**: Used for long-running agents where context must survive restarts. This involves the `DatabaseSessionService` [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md:137-141]().

### Session Initialization
The framework requires an initial state to be defined before the first runner execution. In the insurance agent, this is handled by `build_initial_workflow_state()`, which populates the session with a `blank_claim()` and default classifications [voice_ai_agents/insurance_claim_live_agent_team/agent.py:107-131]().

### Sources:
- [voice_ai_agents/insurance_claim_live_agent_team/agent.py:76-131]()
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md:15-58]()

---

## 5. Multi-Agent Coordination Patterns

The ADK framework supports several multi-agent orchestration patterns documented in the crash course and used in advanced apps.

| Pattern | Description | Implementation |
| :--- | :--- | :--- |
| **Sequential** | Deterministic pipeline (A -> B -> C). | `SequentialAgent` [ai_agent_framework_crash_course/google_adk_crash_course/README.md:67-67](). |
| **Loop** | Iterative refinement until an exit condition is met. | `LoopAgent` with a max iteration limit or exit tool [ai_agent_framework_crash_course/google_adk_crash_course/README.md:68-68](). |
| **Parallel** | Concurrent execution of sub-agents with a merge step. | `ParallelAgent` [ai_agent_framework_crash_course/google_adk_crash_course/README.md:69-69](). |

### Sources:
- [ai_agent_framework_crash_course/google_adk_crash_course/README.md:60-70]()
- [voice_ai_agents/insurance_claim_live_agent_team/agent.py:218-225]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py)
- [agent_skills/README.md](agent_skills/README.md)
- [agent_skills/advisor-orchestrator-worker/README.md](agent_skills/advisor-orchestrator-worker/README.md)
- [agent_skills/advisor-orchestrator-worker/SKILL.md](agent_skills/advisor-orchestrator-worker/SKILL.md)
- [agent_skills/advisor-orchestrator-worker/references/advisor-consult.md](agent_skills/advisor-orchestrator-worker/references/advisor-consult.md)
- [agent_skills/advisor-orchestrator-worker/references/fallbacks.md](agent_skills/advisor-orchestrator-worker/references/fallbacks.md)
- [agent_skills/advisor-orchestrator-worker/references/worker-brief.md](agent_skills/advisor-orchestrator-worker/references/worker-brief.md)
- [agent_skills/dependency-doctor/README.md](agent_skills/dependency-doctor/README.md)
- [agent_skills/dependency-doctor/SKILL.md](agent_skills/dependency-doctor/SKILL.md)
- [agent_skills/dependency-doctor/references/dependency-pitfalls.md](agent_skills/dependency-doctor/references/dependency-pitfalls.md)
- [agent_skills/dependency-doctor/scripts/dep_doctor.py](agent_skills/dependency-doctor/scripts/dep_doctor.py)
- [agent_skills/evals/advisor-orchestrator-worker/evals.json](agent_skills/evals/advisor-orchestrator-worker/evals.json)
- [agent_skills/evals/advisor-orchestrator-worker/trigger-cases.json](agent_skills/evals/advisor-orchestrator-worker/trigger-cases.json)
- [agent_skills/evals/dependency-doctor/evals.json](agent_skills/evals/dependency-doctor/evals.json)
- [agent_skills/evals/dependency-doctor/test_dep_doctor.py](agent_skills/evals/dependency-doctor/test_dep_doctor.py)
- [agent_skills/evals/dependency-doctor/trigger-cases.json](agent_skills/evals/dependency-doctor/trigger-cases.json)
- [agent_skills/project-graveyard/README.md](agent_skills/project-graveyard/README.md)
- [agent_skills/project-graveyard/scripts/graveyard.py](agent_skills/project-graveyard/scripts/graveyard.py)
- [ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md](ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_3_tool_execution_callbacks/README.md](ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_3_tool_execution_callbacks/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md](ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/README.md](ai_agent_framework_crash_course/google_adk_crash_course/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/1_personal_assistant_agent/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/1_personal_assistant_agent/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/2_1_support_ticket_agent/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/2_1_support_ticket_agent/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_1_execution_methods/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_1_execution_methods/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_2_conversation_management/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_2_conversation_management/README.md)
- [generative_ui_agents/ai-dashboard-canvas-agent/README.md](generative_ui_agents/ai-dashboard-canvas-agent/README.md)
- [generative_ui_agents/ai-financial-coach-agent/README.md](generative_ui_agents/ai-financial-coach-agent/README.md)
- [generative_ui_agents/ai-mcp-app-builder/README.md](generative_ui_agents/ai-mcp-app-builder/README.md)
- [generative_ui_agents/ai-shadcn-component-generator/README.md](generative_ui_agents/ai-shadcn-component-generator/README.md)
- [generative_ui_agents/generative-ui-starter-project/README.md](generative_ui_agents/generative-ui-starter-project/README.md)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/README.md](generative_ui_agents/mcp-apps-generative-ui-showcase/README.md)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md](mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py](mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt](mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt)
- [mcp_ai_agents/github_mcp_agent/README.md](mcp_ai_agents/github_mcp_agent/README.md)
- [mcp_ai_agents/github_mcp_agent/github_agent.py](mcp_ai_agents/github_mcp_agent/github_agent.py)
- [mcp_ai_agents/github_mcp_agent/requirements.txt](mcp_ai_agents/github_mcp_agent/requirements.txt)
- [rag_tutorials/agentic_rag_math_agent/rag/query_router.py](rag_tutorials/agentic_rag_math_agent/rag/query_router.py)
- [rag_tutorials/ai_blog_search/README.md](rag_tutorials/ai_blog_search/README.md)
- [rag_tutorials/ai_blog_search/app.py](rag_tutorials/ai_blog_search/app.py)
- [rag_tutorials/ai_blog_search/requirements.txt](rag_tutorials/ai_blog_search/requirements.txt)
- [rag_tutorials/corrective_rag/README.md](rag_tutorials/corrective_rag/README.md)
- [rag_tutorials/corrective_rag/corrective_rag.py](rag_tutorials/corrective_rag/corrective_rag.py)
- [rag_tutorials/corrective_rag/requirements.txt](rag_tutorials/corrective_rag/requirements.txt)
- [rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py](rag_tutorials/knowledge_graph_rag_citations/knowledge_graph_rag.py)
- [voice_ai_agents/insurance_claim_live_agent_team/.env.example](voice_ai_agents/insurance_claim_live_agent_team/.env.example)
- [voice_ai_agents/insurance_claim_live_agent_team/README.md](voice_ai_agents/insurance_claim_live_agent_team/README.md)
- [voice_ai_agents/insurance_claim_live_agent_team/__init__.py](voice_ai_agents/insurance_claim_live_agent_team/__init__.py)
- [voice_ai_agents/insurance_claim_live_agent_team/agent.py](voice_ai_agents/insurance_claim_live_agent_team/agent.py)
- [voice_ai_agents/insurance_claim_live_agent_team/assets/insurance-claim-live-agent-team-architecture.png](voice_ai_agents/insurance_claim_live_agent_team/assets/insurance-claim-live-agent-team-architecture.png)
- [voice_ai_agents/insurance_claim_live_agent_team/examples.py](voice_ai_agents/insurance_claim_live_agent_team/examples.py)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/app.js](voice_ai_agents/insurance_claim_live_agent_team/live_demo/app.js)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/index.html](voice_ai_agents/insurance_claim_live_agent_team/live_demo/index.html)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py](voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py)
- [voice_ai_agents/insurance_claim_live_agent_team/live_demo/styles.css](voice_ai_agents/insurance_claim_live_agent_team/live_demo/styles.css)
- [voice_ai_agents/insurance_claim_live_agent_team/policies.py](voice_ai_agents/insurance_claim_live_agent_team/policies.py)
- [voice_ai_agents/insurance_claim_live_agent_team/requirements.txt](voice_ai_agents/insurance_claim_live_agent_team/requirements.txt)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used across the `awesome-llm-apps` repository. It provides technical definitions and pointers to the implementation files and functions that govern these concepts.

## Core Agent Concepts

### Agent Skills
A modular, folder-based unit of functionality that can be dynamically loaded by a coding agent (e.g., Claude Code, Cursor). Each skill must contain a `SKILL.md` file for discovery and instruction, and deterministic scripts for execution [agent_skills/README.md:3-15](). Skills in this repository are designed to be "evidence-over-vibes," meaning they perform checkable work via code rather than just providing text prompts [agent_skills/README.md:9-15]().

### ADK (Agent Development Kit)
A framework by Google used for building production-grade agents. It supports structured outputs, stateful conversations, and multi-agent patterns like `SequentialAgent` and `FunctionNode` [README.md:120-125](). It is heavily utilized in complex workflows like the Insurance Claim Team [voice_ai_agents/insurance_claim_live_agent_team/agent.py:1-50]().

### MCP (Model Context Protocol)
A standardized protocol for connecting AI models to external tools and data sources. The repository uses `MultiMCPTools` to connect agents to servers like Airbnb and Google Maps [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-84]().

---

## The Three-Tier Model Team
The repository introduces a specific architectural pattern for complex task orchestration using three distinct roles.

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **Orchestrator** | The primary agent that frames the task, plans waves, and verifies worker output. | [agent_skills/advisor-orchestrator-worker/SKILL.md:24-33]() |
| **Worker** | A stateless, cheap model (e.g., Gemini 3.5 Flash) that executes specific subtasks in parallel. | [agent_skills/advisor-orchestrator-worker/SKILL.md:36-43]() |
| **Advisor** | A high-reasoning model (e.g., Claude Fable) used only for plan review and "taste" passes. | [agent_skills/advisor-orchestrator-worker/SKILL.md:71-76]() |

### Orchestration Data Flow
The following diagram illustrates the "Code Entity Space" of the `advisor-orchestrator-worker` skill, showing how bash commands and file system entities manage the multi-model lifecycle.

**Title: Advisor-Orchestrator-Worker Execution Flow**
```mermaid
graph TD
    subgraph "Orchestrator Logic (SKILL.md)"
        A["frame_task()"] --> B["plan_review()"]
        B --> C["delegate_wave()"]
        C --> D["verify_results()"]
        D --> E["taste_pass()"]
    end

    subgraph "Code Entity Space"
        B -- "cat consult.md | claude" --> AdvisorCLI["Advisor (claude CLI)"]
        C -- "agy -p $(cat brief.md)" --> WorkerCLI["Worker (agy CLI)"]
        WorkerCLI -- "> $out_file" --> VerifyStep["verify_results()"]
        VerifyStep -- "PASS/FIX/ESCALATE" --> C
    end

    subgraph "Fallback Space"
        WorkerCLI -- "Missing CLI" --> GemAPI["Gemini API Fallback"]
        AdvisorCLI -- "Missing CLI" --> AnthAPI["Anthropic API Fallback"]
    end
```
Sources: [agent_skills/advisor-orchestrator-worker/SKILL.md:34-80](), [agent_skills/advisor-orchestrator-worker/references/fallbacks.md:1-50]()

---

## Domain Specific Jargon

### Autopsy (Dependency/Project)
In the context of `dependency-doctor` and `project-graveyard`, an autopsy is a forensic analysis of a manifest or git history to determine why a project "died" or why dependencies are "rotting" [agent_skills/dependency-doctor/README.md:3-7]().

*   **Project Graveyard Autopsy:** Uses `git log` metadata to detect "Cause of Death" signals like "payments wall" or "shiny object" [agent_skills/project-graveyard/scripts/graveyard.py:19-30]().
*   **Dependency Doctor Autopsy:** Inspects `requirements.txt` or `package.json` for "footguns" like standard-library shadowing [agent_skills/dependency-doctor/SKILL.md:90-100]().

### Commitment Boundary
A specific point in an agent's loop where it must stop autonomous execution and escalate to a higher-reasoning model or the user. Examples include subtask verification failing twice or structural plan changes [agent_skills/advisor-orchestrator-worker/SKILL.md:116-122]().

### Degraded Mode
An execution state where a missing tool or API key forces the Orchestrator to temporarily assume a different role (e.g., performing worker tasks itself) while explicitly labeling the output as `[DEGRADED]` [agent_skills/advisor-orchestrator-worker/SKILL.md:88-94]().

### FNOL (First Notice of Loss)
A domain term used in the insurance claim agent. It refers to the initial report made to an insurance provider following a loss or theft [voice_ai_agents/insurance_claim_live_agent_team/README.md:1-10](). The implementation uses a `Live Intake` WebSocket to process this in real-time [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:21-26]().

---

## Technical Implementation Mapping

The following diagram maps Natural Language concepts used by users (e.g., "Check my dependencies") to the specific code entities and scripts that execute them.

**Title: Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Why did my project die?'"]
        NL2["'Check for dependency rot'"]
        NL3["'Plan a trip to Paris'"]
    end

    subgraph "Code Entity Space"
        NL1 --> Script1["scripts/graveyard.py"]
        NL2 --> Script2["scripts/dep_doctor.py"]
        NL3 --> Function1["run_mcp_travel_planner()"]
    end

    subgraph "Logic & Storage"
        Script1 --> Logic1["find_repos()"]
        Script1 --> Logic2["read_repo()"]
        Script2 --> Logic3["offline_diagnosis()"]
        Function1 --> Tool1["MultiMCPTools"]
    end
```
Sources: [agent_skills/project-graveyard/scripts/graveyard.py:64-130](), [agent_skills/dependency-doctor/scripts/dep_doctor.py:1-50](), [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:64-125]()

---

## Summary Table of Key Classes & Functions

| Entity Name | Location | Description |
| :--- | :--- | :--- |
| `IntakeSession` | [voice_ai_agents/.../server.py:80-86]() | Dataclass managing the state and transcript of a live voice insurance claim. |
| `generate_ics_content` | [mcp_ai_agents/.../app.py:15-62]() | Converts an LLM-generated text itinerary into a standard calendar file. |
| `sh` | [agent_skills/.../graveyard.py:51-61]() | A robust wrapper for `subprocess.run` that handles UTF-8 decoding and emoji in git logs. |
| `MultiMCPTools` | [mcp_ai_agents/.../app.py:72-81]() | Agno framework class used to aggregate multiple MCP servers into a single toolset. |
| `run_claim_workflow` | [voice_ai_agents/.../server.py:58-59]() | Entry point for executing the ADK-based claim processing graph. |

Sources: [voice_ai_agents/insurance_claim_live_agent_team/live_demo/server.py:80-86](), [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:15-81](), [agent_skills/project-graveyard/scripts/graveyard.py:51-61]()
<!-- source: DeepWiki mcp.deepwiki.com · repo 666ghj/MiroFish · page 1 MiroFish Overview · fetched 2026-11-19 -->

# MiroFish Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ZH.md](README-ZH.md)
- [README.md](README.md)
- [backend/tests/test_simulation_prepare_failure.py](backend/tests/test_simulation_prepare_failure.py)
- [locales/en.json](locales/en.json)
- [locales/zh.json](locales/zh.json)
- [static/image/QQ群.png](static/image/QQ群.png)
- [static/image/shanda_logo.png](static/image/shanda_logo.png)
- [static/image/武大模拟演示封面.png](static/image/武大模拟演示封面.png)
- [static/image/红楼梦模拟推演封面.jpg](static/image/红楼梦模拟推演封面.jpg)

</details>



## Purpose and Scope

This page provides a high-level introduction to **MiroFish**, outlining its core purpose as a universal swarm intelligence and predictive simulation engine, the five-stage simulation lifecycle, the underlying technology stack, and how the decoupled frontend and backend applications integrate. For deep technical implementation details, refer to the designated child sections: [Getting Started & Configuration](#1.1), [System Architecture](#1.2), and [Repository Tooling & CI](#1.3).

Sources: [README.md:27-41]()

---

## ⚡ Core Purpose & Vision

**MiroFish** is a next-generation AI prediction engine powered by multi-agent technology. By ingesting real-world seed materials—such as breaking news, policy drafts, or financial signals—MiroFish automatically constructs a high-fidelity parallel digital world [README.md:27-30](). Within this space, thousands of autonomous agents with independent personalities, long-term memory, and behavioral logic interact and undergo social evolution [README.md:27-30](). 

MiroFish serves dual purposes:
- **Macro Level**: Acts as a risk-free rehearsal laboratory for decision-makers to test policies and public relations [README.md:36-38]().
- **Micro Level**: Provides a creative sandbox for individual users to explore alternative narratives and novel endings [README.md:36-39]().

Sources: [README.md:27-41]()

---

## 🔄 The Five-Stage Simulation Lifecycle

MiroFish organizes its prediction pipeline into five sequential phases, mapping natural language objectives into structured agent interactions:

1. **Graph Building (`Step1GraphBuild.vue`)**: Extracts entities, relationships, and ontology from source documents to construct a knowledge graph via GraphRAG [locales/en.json:53-54]().
2. **Environment Setup (`Step2EnvSetup.vue`)**: Generates agent personas, platform configurations, and initializes simulation parameters [locales/en.json:55-56]().
3. **Simulation Execution (`Step3Simulation.vue`)**: Runs dual-platform parallel simulations across simulated social networks with dynamic temporal memory updates [locales/en.json:57-58]().
4. **Report Generation (`Step4Report.vue`)**: Utilizes `ReportAgent` and specialized tools to analyze simulation outcomes and generate predictive reports [locales/en.json:59-60]().
5. **Deep Interaction (`Step5Interaction.vue`)**: Offers a workbench allowing users to chat directly with any simulated agent or converse with the `ReportAgent` [locales/en.json:61-62]().

Sources: [README.md:86-93](), [locales/en.json:52-62]()

---

## 🛠 Tech Stack

MiroFish combines modern web frontend frameworks with a robust Python backend and cloud memory layers:

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Frontend** | Vue.js 3, Vite, D3.js | Interactive step wizard and graph visualization (`GraphPanel`) [locales/en.json:78]() |
| **Backend** | Python 3.11+, Flask | REST API, service orchestration, and blueprint architecture [backend/tests/test_simulation_prepare_failure.py:5-12]() |
| **Package Management** | `uv`, `npm` | Fast Python environment setup and Node package resolution [README.md:100-145]() |
| **Simulation Engine** | [OASIS](https://github.com/camel-ai/oasis) | Multi-agent social simulation framework driver [README.md:193]() |
| **Memory Layer** | Zep Cloud | GraphRAG storage, temporal episodes, and Zep entity reading [README.md:125-128](), [backend/tests/test_simulation_prepare_failure.py:13]() |
| **LLM Orchestration** | OpenAI-compatible SDK | Integrates with models like `qwen-plus` and GPT-4o [README.md:118-123]() |

Sources: [README.md:100-128](), [README.md:193](), [backend/tests/test_simulation_prepare_failure.py:5-13]()

---

## 🏗 System Architecture & Integration

The system architecture bridges the user's natural language input space with concrete Python classes, REST endpoints, and external cloud services.

### Diagram: Natural Language to Code Entity Space (System Integration)

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        U["User Natural Language Prompt"] -->|"Upload PDF/MD/TXT"| FE["Frontend SPA (Vue.js)"]
    end

    subgraph "Frontend_Code_Entities"
        FE -->|"HTTP REST API"| Router["Flask App Router (create_app)"]
    end

    subgraph "Backend_Blueprint_Domain"
        Router --> GraphBP["Graph Blueprint API (/api/graph)"]
        Router --> SimBP["Simulation Blueprint API (/api/simulation)"]
        Router --> ReportBP["Report Blueprint API (/api/report)"]
    end

    subgraph "Backend_Service_Space"
        GraphBP --> GBuilder["GraphBuilderService"]
        SimBP --> SManager["SimulationManager"]
        SimBP --> SRunner["SimulationRunner"]
        SManager --> OGen["OasisProfileGenerator"]
        SManager --> CGen["SimulationConfigGenerator"]
    end

    subgraph "External_Cloud_Space"
        GBuilder -->|"GraphRAG Storage"| Zep["Zep Cloud API"]
        SRunner -->|"LLM Inference"| LLM["OpenAI Compatible LLMClient"]
    end
```
Sources: [README.md:117-128](), [backend/tests/test_simulation_prepare_failure.py:5-13]()

### Diagram: Simulation Pipeline Execution Flow

```mermaid
sequenceDiagram
    participant User as "User (Browser)"
    participant Mgr as "SimulationManager"
    participant Zep as "ZepEntityReader"
    participant Runner as "SimulationRunner"

    User->>Mgr: "POST /api/simulation/prepare"
    Mgr->>Zep: "filter_defined_entities()"
    Zep-->>Mgr: "FilteredEntities Collection"
    Mgr->>Mgr: "Generate twitter_profiles.csv & config.json"
    Mgr-->>User: "Preparation Complete"

    User->>Runner: "POST /api/simulation/start"
    Runner->>Runner: "Spawn run_parallel_simulation.py"
    loop "Execution Rounds"
        Runner->>Zep: "ZepGraphMemoryUpdater.sync()"
    end
    Runner-->>User: "Simulation Completed / Terminal State"
```
Sources: [backend/tests/test_simulation_prepare_failure.py:34-102]()

---

## 📖 Major Child Sections

For comprehensive technical details, please explore the child pages:

- **[Getting Started & Configuration](#1.1)** — Step-by-step setup: cloning, installing dependencies with `npm` and `uv`, configuring environment variables (`.env`, `backend/app/config.py`), running the dev server, and Docker Compose deployment [README.md:96-178]().
- **[System Architecture](#1.2)** — Decoupled Node.js frontend (port 3000) and Python/Flask backend (port 5001), the three API blueprint domains (`graph`, `simulation`, `report`), OASIS engine integration, and Zep Cloud memory layers [README.md:154-156]().
- **[Repository Tooling & CI](#1.3)** — Covers GitHub Actions workflows (`docker-image.yml`, `update-star-history.yml`), star-history scripts under `scripts/` and `tests/`, localization files under `locales/`, and static assets [README.md:195-203]().

Sources: [README.md:96-203]()

---


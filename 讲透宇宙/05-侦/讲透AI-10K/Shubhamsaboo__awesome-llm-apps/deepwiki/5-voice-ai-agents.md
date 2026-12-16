<!-- source: DeepWiki mcp.deepwiki.com · repo Shubhamsaboo/awesome-llm-apps · page 5 Voice AI Agents · fetched 2026-11-19 -->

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


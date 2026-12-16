<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PsyDI · page 1 PsyDI Overview · fetched 2026-12-07 -->

# PsyDI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/banner.png](assets/banner.png)
- [assets/benchmark.png](assets/benchmark.png)
- [assets/psydi_pipeline.png](assets/psydi_pipeline.png)

</details>



PsyDI is a multi-modal and interactive chatbot designed for psychological assessment [README.md:8-10](). Its primary objective is to explore a user's cognitive style through interactive analysis of multimodal inputs—such as music, social media posts, and visual projective tests—to determine their Myers-Briggs Type Indicator (MBTI) [README.md:10-10]().

The system moves beyond static questionnaires by employing an iterative refinement loop. It utilizes a specialized **Score Model** to evaluate user inputs and dynamically generates questions to resolve ambiguities in the user's personality profile [README.zh.md:113-115]().

## System Components

The PsyDI ecosystem consists of three main technical pillars that work in tandem to deliver the assessment experience:

1.  **Frontend (Next.js):** A React-based web interface that handles user interactions, music searching via NeteaseCloud, and real-time chat streaming.
2.  **Assessment Engine (TypeScript):** Located in `app/psydi.ts`, this orchestrates the state machine, managing the transition between assessment phases and communicating with the backend [app/psydi.ts:32-34]().
3.  **Backend Mini-Agent (Python):** A standalone agent that integrates the LLM (e.g., DeepSeek) and the Reward Model (Score Model) to perform the heavy lifting of personality evaluation and question generation [backend/psydi_mini_agent.py:12-14]().

### High-Level Interaction Flow

The following diagram illustrates the relationship between the user, the frontend orchestration, and the backend intelligence.

**Diagram: System Entity Interaction**
```mermaid
graph TD
    User["User"] -- "Multimodal Input (Music/Text)" --> Frontend["Next.js Frontend"]
    Frontend -- "API Requests" --> PsyDI_Engine["PsyDI Engine (app/psydi.ts)"]
    PsyDI_Engine -- "get_question / get_result" --> Backend_Agent["PsyDIMiniAgent (Python)"]
    
    subgraph "Backend Intelligence"
        Backend_Agent -- "Evaluate MBTI" --> RewardModel["RewardModel (PsyDI-RM)"]
        Backend_Agent -- "Generate Response" --> LLM["LLM API (DeepSeek/OpenAI)"]
    end

    RewardModel -- "Score Table" --> Backend_Agent
    LLM -- "Chat Content" --> Backend_Agent
    Backend_Agent -- "JSON Response" --> PsyDI_Engine
```
Sources: [README.zh.md:86-91](), [app/psydi.ts:32-60](), [backend/psydi_mini_agent.py:12-30]()

## From Natural Language to Code Entities

PsyDI bridges the gap between natural language interaction and structured psychological data. User inputs (Natural Language Space) are processed into a `Score Table` (Code Entity Space) which tracks the probability of each MBTI type [README.zh.md:117-118]().

**Diagram: Data Transformation Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["User Posts / Music Tags"]
        Chat["Dialogue Turns"]
    end

    subgraph "Code Entity Space"
        RM["RewardModel.update_table()"]
        Table["MBTI Score Table (0-100)"]
        State["PsyDI.phase (1, 2, 3)"]
    end

    Input -- "post_user_posts" --> RM
    RM -- "Calculates Probability" --> Table
    Chat -- "post_user_answer" --> RM
    Table -- "Determines Next Turn" --> State
```
Sources: [README.zh.md:123-125](), [backend/psydi_mini_agent.py:102-115](), [app/psydi.ts:130-150]()

## Key Features

*   **Multimodal Input:** Users provide initial context through music (via `NeteaseCloud` integration) and text tags [README.zh.md:62-64]().
*   **Iterative Refinement:** The system identifies the two most likely MBTI types and generates questions specifically designed to distinguish between them [README.zh.md:123-125]().
*   **Comprehensive Reporting:** Final results include a detailed personality analysis and a customized generated figure [README.md:10-10]().
*   **Extensible Backend:** The Python mini-agent supports any OpenAI-compatible LLM and can be run in `DEBUG` mode with a `FakeRewardModel` [backend/psydi_mini_agent.py:220-225]().

## Child Pages

For more detailed technical information, please refer to the following sub-pages:

*   **[System Architecture and Pipeline](#1.1):** Detailed breakdown of the three assessment phases and the MBTI refinement loop.
*   **[Getting Started and Configuration](#1.2):** Instructions for setting up environment variables (`API_KEY`, `REWARD_MODEL_PATH`) and running the project locally.

Sources: [README.md:1-40](), [README.zh.md:1-130](), [backend/psydi_mini_agent.py:1-40]()

---


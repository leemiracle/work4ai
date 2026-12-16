<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PsyDI · page 4 Backend Python Mini-Agent · fetched 2026-12-07 -->

# Backend Python Mini-Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/llm.py](backend/llm.py)
- [backend/prompt.txt](backend/prompt.txt)
- [backend/psydi_mini_agent.py](backend/psydi_mini_agent.py)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/reward_model_inference.py](backend/reward_model_inference.py)

</details>



The Backend Python Mini-Agent is a standalone implementation of the PsyDI assessment logic designed for local development, testing, and demonstration purposes. It encapsulates the core MBTI inference engine, the reward model, and the LLM-driven dialogue loop within a Python environment, mirroring the behavior of the production TypeScript/Next.js infrastructure.

### System Overview

The mini-agent operates by processing a user's initial social media "posts" to establish a baseline MBTI personality profile. It then engages in a multi-turn dialogue to refine this profile using a combination of a specialized Reward Model and a Large Language Model (LLM).

The architecture is centered around the `PsyDIMiniAgent` class [backend/psydi_mini_agent.py:10-10](), which orchestrates the interaction between the following components:
*   **LLM API**: Handles the generation of personality-probing questions and the final MBTI summary [backend/llm.py:7-7]().
*   **Reward Model**: Evaluates text inputs against the Jungian 8-dimensions and MBTI types to score personality alignment [backend/reward_model_inference.py:30-30]().
*   **State Management**: Maintains a "type table" (probability distribution across 16 MBTI types) and dialogue history [backend/psydi_mini_agent.py:26-32]().

### Backend Logic Flow

The following diagram illustrates how the Python classes bridge natural language inputs (user posts/answers) to the internal code entities and scoring tables.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPosts["User Social Media Posts"]
        LLMQuestion["MBTI Probing Question"]
        UserAnswer["User's Choice (A/B/C/D)"]
        FinalDesc["Final Self-Description"]
    end

    subgraph "Code Entity Space (backend/)"
        Agent["PsyDIMiniAgent (psydi_mini_agent.py)"]
        RM["RewardModel (reward_model_inference.py)"]
        LLM["LLMAPI (llm.py)"]
        Table["self.table (MBTI Score Dict)"]
    end

    UserPosts -->|"init_table()"| Agent
    Agent -->|"init_table()"| RM
    RM -->|"norm.cdf() scores"| Table
    Table -->|"choose_post_to_ask()"| Agent
    Agent -->|"call()"| LLM
    LLM --> LLMQuestion
    UserAnswer -->|"get_question()"| Agent
    FinalDesc -->|"update_table()"| Agent
    Agent -->|"update_function()"| RM
    RM -->|"updated probabilities"| Table
```
Sources: [backend/psydi_mini_agent.py:10-10](), [backend/reward_model_inference.py:30-30](), [backend/llm.py:7-7](), [backend/reward_model_inference.py:80-108]()

### Core Orchestration

The `PsyDIMiniAgent` manages the assessment lifecycle through the `run()` method [backend/psydi_mini_agent.py:69-97](). It performs the following sequence:
1.  **Initialization**: Converts raw text posts into an initial `type_table` using the Reward Model [backend/psydi_mini_agent.py:45-48]().
2.  **Post Selection**: Identifies which of the user's initial posts is most "informative" for distinguishing between the top predicted MBTI types [backend/psydi_mini_agent.py:52-59]().
3.  **Dialogue Loop**: Generates questions via the `LLMAPI` [backend/llm.py:13-28](), captures user input, and repeats for up to 5 turns [backend/psydi_mini_agent.py:80-86]().
4.  **Final Update**: Once the LLM generates a "Self-Description" block, the agent performs a final update to the MBTI score table [backend/psydi_mini_agent.py:93-97]().

For a deep dive into the state machine and the loop logic, see [PsyDIMiniAgent Orchestration](#4.1).

### Intelligence Layer

The intelligence of the mini-agent is split between deterministic scoring and generative conversation:

| Component | Responsibility | Key File |
| :--- | :--- | :--- |
| **Reward Model** | MBTI dimension scoring (E/I, N/S, F/T, J/P) using a Llama-based classifier. | `reward_model_inference.py` |
| **LLM API** | Prompting for personality-probing questions using `prompt.txt`. | `llm.py` |
| **Fake Reward Model** | A mock component used when `DEBUG=true` to bypass GPU requirements. | `reward_model_inference.py` |

The `RewardModel` utilizes a `LlamaForSequenceClassification` model [backend/reward_model_inference.py:65-74]() to output 4-dimensional logits, which are then mapped to the 16 MBTI types via a cumulative distribution function (CDF) [backend/reward_model_inference.py:98-105]().

For details on the scoring algorithms and LLM configuration, see [Reward Model and LLM Integration](#4.2).

**System Integration Diagram**
```mermaid
sequenceDiagram
    participant CLI as Terminal/Main
    participant Agent as PsyDIMiniAgent
    participant RM as RewardModel
    participant LLM as LLMAPI

    CLI->>Agent: run(init_post_list)
    Agent->>RM: init_table(post_list)
    RM-->>Agent: type_table (16 scores)
    
    loop Dialogue Turns (max_turn=5)
        Agent->>LLM: call(history)
        LLM-->>Agent: question + options
        Agent->>CLI: print(question)
        CLI->>Agent: input(answer)
    end

    Agent->>RM: update_table(description)
    RM-->>Agent: final_type_table
    Agent->>CLI: print(final_results)
```
Sources: [backend/psydi_mini_agent.py:69-97](), [backend/reward_model_inference.py:110-136](), [backend/llm.py:13-28]()

---


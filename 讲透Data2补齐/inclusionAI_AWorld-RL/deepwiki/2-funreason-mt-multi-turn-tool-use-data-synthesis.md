<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AWorld-RL · page 2 FunReason-MT: Multi-Turn Tool-Use Data Synthesis · fetched 2026-11-22 -->

# FunReason-MT: Multi-Turn Tool-Use Data Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EnvTuning/assets/introduction.png](EnvTuning/assets/introduction.png)
- [EnvTuning/assets/pipeline.png](EnvTuning/assets/pipeline.png)
- [FunReason-MT/pipeline.png](FunReason-MT/pipeline.png)
- [FunReason/assets/Fun_per.png](FunReason/assets/Fun_per.png)
- [FunReason/assets/Fun_pipline.png](FunReason/assets/Fun_pipline.png)
- [README.md](README.md)

</details>



FunReason-MT is a specialized data synthesis framework designed to address the scarcity of high-quality, multi-turn function-calling (FC) data for training Large Language Models (LLMs). While traditional single-turn tool-use data is abundant, real-world agentic tasks often require complex reasoning across multiple interactions, error recovery, and handling inter-dependent API calls [README.md:31-32]().

The framework extends the original **FunReason** (Automated Data Refinement and Self-Refinement Multiscale Loss) [README.md:39-40]() by introducing a multi-phase pipeline that synthesizes trajectories involving sophisticated tool logic and hard failure cases.

## High-Level Synthesis Pipeline

FunReason-MT operates as a structured pipeline that bridges abstract API definitions with concrete, executable multi-turn dialogues. It transforms static environment configurations into dynamic training samples.

### Natural Language to Code Entity Mapping
The following diagram illustrates how the synthesis process bridges user-facing natural language goals with the underlying code entities used in the `AWorld-RL` framework.

**Diagram: Pipeline Entity Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["User Intent (Hard Query)"]
        Thought["Reasoning Chain (Chain-of-Thought)"]
    end

    subgraph "Code Entity Space"
        DirectedSampler["Directed Sampler (Phase I)"]
        ToolingAgent["Tooling Agent (Phase II)"]
        QueryingAgent["Querying Agent (Phase II)"]
        EnvAPI["Environment API Graph"]
        
        subgraph "AWorld Framework Components"
            BFCL_Env["BFCL Simulated Environment"]
            ExecutionManager["ExecutionManager"]
        end
    end

    UserGoal -.-> QueryingAgent
    EnvAPI --> DirectedSampler
    DirectedSampler --> ToolingAgent
    ToolingAgent --> BFCL_Env
    QueryingAgent --> Thought
    Thought --> ExecutionManager
```
**Sources:** [README.md:43-47](), [FunReason-MT/pipeline.png]()

---

## Key Components

### 2.1 FunReason-MT Pipeline Phases
The synthesis process is divided into three distinct phases to ensure diversity and technical correctness:

1.  **Phase I: Environment-API Graph Interactions**: Utilizes a **Directed Sampler** to navigate the dependencies between different APIs, ensuring that generated tasks require sequences of calls (e.g., fetching a user ID before updating a profile).
2.  **Phase II: Advanced Tool and Hard Query Synthesis**: Employs a **Tooling Agent** to generate complex API schemas and a **Querying Agent** to formulate "Hard Queries"—requests that are intentionally ambiguous or require specific error handling.
3.  **Phase III: Guided Iterative Chain**: Uses **Reasoning** and **Critiquing Agents** to refine the interaction trajectories, ensuring the agent's logic matches the environment's feedback.

For details, see [FunReason-MT Pipeline Phases](#2.1).

### 2.2 FunReason Baseline and HardGen Extension
FunReason-MT is built upon the foundational **FunReason** framework, which introduced **Self-Refinement Multiscale Loss** to improve function-calling precision [README.md:91-93](). 

The **HardGen** extension specifically focuses on "From Failure to Mastery," generating hard failure samples where the model must recover from incorrect API outputs or invalid parameters [README.md:29-30](). This data is critical for training agents that do not hallucinate when an API call fails.

For details, see [FunReason Baseline and HardGen Extension](#2.2).

---

## Technical Overview: Data Flow
The following diagram maps the internal logic of the synthesis pipeline to the repository's architecture.

**Diagram: FunReason-MT Data Flow**
```mermaid
graph LR
    Config["API Definitions (JSON/YAML)"] --> P1["Phase I: DirectedSampler"]
    P1 --> P2["Phase II: Tooling/Querying Agents"]
    P2 --> P3["Phase III: Reasoning/Critiquing Loop"]
    
    subgraph "Refinement Engine"
        P3 --> Check["BFCL Multi-turn Checker"]
        Check -- "Fail" --> P3
    end
    
    Check -- "Success" --> FinalData["Final SFT/RL Dataset"]
    FinalData --> Training["EnvTuning Stage 1-3"]
```
**Sources:** [README.md:51-65](), [FunReason-MT/pipeline.png](), [EnvTuning/assets/pipeline.png]()

### Comparison of Frameworks
| Feature | FunReason (Original) | FunReason-MT | HardGen Extension |
| :--- | :--- | :--- | :--- |
| **Turn Count** | Single-turn | Multi-turn | Multi-turn |
| **Core Tech** | Self-Refinement Loss | 3-Phase Pipeline | Failure Injection |
| **Primary Goal** | FC Accuracy | Trajectory Complexity | Robustness/Recovery |
| **Environment** | Static | Simulated (BFCL) | Adversarial |

**Sources:** [README.md:10-15](), [README.md:31-33](), [README.md:39-40]()

---


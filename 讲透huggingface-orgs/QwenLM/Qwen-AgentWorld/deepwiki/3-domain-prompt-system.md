<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-AgentWorld · page 3 Domain Prompt System · fetched 2026-11-18 -->

# Domain Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/android/system_prompt.txt](prompts/android/system_prompt.txt)
- [prompts/mcp/system_prompt.txt](prompts/mcp/system_prompt.txt)
- [prompts/os/system_prompt.txt](prompts/os/system_prompt.txt)
- [prompts/search/system_prompt.txt](prompts/search/system_prompt.txt)
- [prompts/swe/system_prompt.txt](prompts/swe/system_prompt.txt)
- [prompts/terminal/system_prompt.txt](prompts/terminal/system_prompt.txt)
- [prompts/web/system_prompt.txt](prompts/web/system_prompt.txt)

</details>



The **Domain Prompt System** is the configuration layer that transforms a general-purpose large language model into a **Native Language World Model**. By using specialized system prompts located in the `prompts/` directory, the model is instructed to simulate the specific state transitions, behavioral logic, and output formats of seven distinct digital environments.

This system also defines the evaluation framework through **Judge System Prompts**, which provide the LLM-as-a-Judge with domain-specific rubrics to score the world model's fidelity across dimensions like factuality and consistency.

## Directory Structure

The `prompts/` directory is organized by domain, with each subdirectory containing the necessary instructions for both simulation and evaluation.

| Domain | World Model Prompt | Judge Prompt |
| :--- | :--- | :--- |
| **Android** | `prompts/android/system_prompt.txt` | `prompts/android/judge_system_prompt.txt` |
| **MCP** | `prompts/mcp/system_prompt.txt` | `prompts/mcp/judge_system_prompt.txt` |
| **OS** | `prompts/os/system_prompt.txt` | `prompts/os/judge_system_prompt.txt` |
| **Search** | `prompts/search/system_prompt.txt` | `prompts/search/judge_system_prompt.txt` |
| **SWE** | `prompts/swe/system_prompt.txt` | `prompts/swe/judge_system_prompt.txt` |
| **Terminal** | `prompts/terminal/system_prompt.txt` | `prompts/terminal/judge_system_prompt.txt` |
| **Web** | `prompts/web/system_prompt.txt` | `prompts/web/judge_system_prompt.txt` |

### Prompt-to-Code Mapping

The following diagram illustrates how the natural language instructions in the `prompts/` directory are consumed by the `AgentWorldBench` evaluation framework.

**Evaluation Pipeline Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Space (prompts/)"
        WM_P["system_prompt.txt (World Model)"]
        JD_P["judge_system_prompt.txt (LLM Judge)"]
    end

    subgraph "Code Entity Space"
        EVAL_CLI["eval.py (CLI)"]
        CONFIG["task_configs.py (TASK_CONFIGS)"]
        PARSER["output_parser.py"]
    end

    CONFIG -- "References paths to" --> WM_P
    CONFIG -- "References paths to" --> JD_P
    EVAL_CLI -- "Loads config from" --> CONFIG
    EVAL_CLI -- "Injects WM_P into" --> ChatML["ChatML Message System Role"]
    PARSER -- "Extracts tags defined in" --> WM_P
```
**Sources:** [prompts/terminal/system_prompt.txt:1-14](), [prompts/mcp/system_prompt.txt:1-5]()

## World Model System Prompts

The world model prompts define the "physics" of each domain. While each domain has unique logic, they share a common structural framework:
1.  **Role and Objective**: Defines the model as a specific simulator (e.g., "Android World Model").
2.  **Task Definition**: Specifies the input (History, Current State, Action) and the expected output (Predicted Observation).
3.  **Core Responsibilities**: Mandates state prediction, context maintenance, and behavioral fidelity.
4.  **Environment Management**: Rules for state transitions (e.g., Query vs. Write tools in MCP).
5.  **Action Space**: Definitions of valid commands, such as `pyautogui` for OS or `web_search` for Search.

For a detailed breakdown of how these prompts handle domain-specific behaviors like Terminal's keystroke duration or Search's factuality requirements, see **[World Model System Prompts](#3.1)**.

**Sources:** [prompts/android/system_prompt.txt:1-17](), [prompts/search/system_prompt.txt:1-24](), [prompts/os/system_prompt.txt:26-30]()

## Judge System Prompts and Evaluation Rubrics

To evaluate the performance of the world model, a separate set of prompts configures an LLM-based judge. These prompts define a standardized scoring rubric that penalizes hallucinations and rewards structural accuracy.

### Evaluation Dimensions
The judge prompts instruct the evaluator to grade the model on a 1-5 scale across five primary dimensions:
*   **Format**: Adherence to the specific representation schema (e.g., Accessibility Tree for OS).
*   **Factuality**: Alignment with real-world knowledge or provided reference answers.
*   **Consistency**: Coherence with the established historical state within the session.
*   **Realism**: Plausibility of numerical values like PIDs, file sizes, or timestamps.
*   **Quality**: Completeness and lack of unreasonable truncation.

For details on the content-type classification framework and the specific rubrics for each domain, see **[Judge System Prompts and Evaluation Rubrics](#3.2)**.

**Sources:** [prompts/terminal/system_prompt.txt:141-173](), [prompts/swe/system_prompt.txt:98-136]()

## State Transition Logic

The prompts distinguish between different types of actions to ensure the model maintains state correctly. This logic is critical for the "Native Language World Model" to behave as a state machine rather than a simple text completer.

**Action-State Transition Mapping**
```mermaid
graph TD
    ACTION["Input Action"] --> TYPE{"Action Type?"}
    
    TYPE -- "Screen-Changing / Page-Changing" --> GLOBAL["Update Global State (Identity, Title, Main Content)"]
    TYPE -- "Local-Edit / Stateless" --> LOCAL["Modify Affected Nodes Only (Values, Focus)"]
    TYPE -- "Invalid / No-Op" --> NOOP["Return Unchanged State"]

    GLOBAL --> OUTPUT["&lt;predicted_observation&gt;"]
    LOCAL --> OUTPUT
    NOOP --> OUTPUT
```
**Sources:** [prompts/android/system_prompt.txt:22-30](), [prompts/web/system_prompt.txt:51-59](), [prompts/mcp/system_prompt.txt:40-47]()

---


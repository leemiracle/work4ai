<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/reasoning-bank · page 4 Prompt Engineering Reference · fetched 2026-11-24 -->

# Prompt Engineering Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WebArena/induce_memory.py](WebArena/induce_memory.py)
- [WebArena/prompts/autoeval_prompts.py](WebArena/prompts/autoeval_prompts.py)
- [WebArena/prompts/memory_instruction.py](WebArena/prompts/memory_instruction.py)
- [third_party/src/minisweagent/memory/induce_memory.py](third_party/src/minisweagent/memory/induce_memory.py)
- [third_party/src/minisweagent/memory/instruction.py](third_party/src/minisweagent/memory/instruction.py)

</details>



This page provides a consolidated reference for the prompt templates used throughout ReasoningBank. These templates drive the core "Self-Evolving" loop by defining how trajectories are evaluated, how memories are induced from those evaluations, and how agents interact with the environment.

The prompting system is divided into three primary categories:
1.  **Memory Induction**: Prompts used to transform raw trajectories into structured reasoning insights.
2.  **Automated Evaluation**: Prompts used by the LLM-as-a-judge to determine task success/failure.
3.  **Agent Interaction**: Legacy and modern templates for structuring agent observations and actions.

### Prompt System Architecture

The following diagrams illustrate how different prompt entities interact within the ReasoningBank pipeline to bridge the gap between execution data and structured knowledge.

**Memory Loop Prompt Flow**
```mermaid
graph TD
    subgraph "Execution Phase"
        A["Agent (Legacy/Default)"] -- "Uses" --> B["PromptTemplate"]
    end

    subgraph "Evaluation Phase"
        C["Trajectory Log"] --> D["build_text_eval_prompt"]
        C --> E["build_vision_eval_prompt"]
        D & E --> F["LLM Evaluator"]
    end

    subgraph "Induction Phase"
        F -- "Success" --> G["SUCCESSFUL_SI"]
        F -- "Failure" --> H["FAILED_SI"]
        F -- "Multiple Runs" --> I["PARALLEL_SI / PARALLEL_AWM_SI"]
        G & H & I --> J["Memory Item (.jsonl)"]
    end

    J -- "Retrieval via select_memory" --> A
```
Sources: [WebArena/prompts/autoeval_prompts.py:110-143](), [WebArena/prompts/memory_instruction.py:15-130](), [third_party/src/minisweagent/memory/induce_memory.py:26-32]()

**Code Entity Mapping: Induction Logic**
```mermaid
graph LR
    subgraph "Natural Language Prompts"
        S1["SUCCESSFUL_SI"]
        F1["FAILED_SI"]
        A1["AWM_INSTRUCTION"]
    end

    subgraph "Code Entities"
        I1["induce_memory.py"]
        L1["llm_client.one_step_chat"]
        E1["extract_think_and_action"]
    end

    I1 --> E1
    E1 -- "Formats Trajectory" --> L1
    S1 & F1 & A1 -- "Passed as system_msg" --> L1
```
Sources: [WebArena/induce_memory.py:25-47](), [WebArena/induce_memory.py:160-175](), [third_party/src/minisweagent/memory/induce_memory.py:69-111]()

---

### Memory Induction Prompts

Memory induction is the process of extracting generalizable insights from agent trajectories. The system uses different templates depending on the outcome of the task and whether it is analyzing a single trajectory or a batch of trajectories (scaling).

*   **Single Trajectory Reflection**: Uses `SUCCESSFUL_SI` to extract "how-to" insights and `FAILED_SI` to derive "preventative" strategies [WebArena/prompts/memory_instruction.py:15-61]().
*   **Self-Contrast Reasoning**: `PARALLEL_SI` is used when multiple trajectories for the same task are available, allowing the model to compare successful vs. failed paths to identify critical decision points [WebArena/prompts/memory_instruction.py:63-90]().
*   **Action Workflow Modeling (AWM)**: `PARALLEL_AWM_SI` and `AWM_INSTRUCTION` focus on extracting reusable sub-routines (e.g., "Find all orders") rather than high-level reasoning [WebArena/prompts/memory_instruction.py:92-147]().
*   **Runtime Verification**: `SEQUENTIAL_PROMPT` is used during test-time scaling to force the agent to re-examine its own trajectory and correct inconsistencies [WebArena/prompts/memory_instruction.py:132-137]().
*   **SWE-Bench Variants**: The coding domain uses tailored versions of `SUCCESSFUL_SI` and `FAILED_SI` that focus on repository-level issue resolution [third_party/src/minisweagent/memory/instruction.py:16-62]().

For details on the specific Markdown output formats and induction logic, see [Memory Induction Prompts](#4.1).

**Sources**: [WebArena/prompts/memory_instruction.py:15-147](), [third_party/src/minisweagent/memory/instruction.py:16-62](), [WebArena/induce_memory.py:159-175]()

---

### Automated Evaluation Prompts

The autoeval system replaces manual labeling by using an LLM to judge the final state of a trajectory. It categorizes tasks into three types: **Information seeking**, **Site navigation**, and **Content modification** [WebArena/prompts/autoeval_prompts.py:115-118]().

The evaluation prompts are designed to output a three-tier status schema:
*   `task-possible-bot-success`: The goal was met.
*   `task-possible-bot-fail`: The goal was not met, but was achievable.
*   `task-impossible`: The environment or query prevented success (e.g., product out of stock) [WebArena/prompts/autoeval_prompts.py:47-50]().

Key functions include:
*   `build_text_eval_prompt`: Evaluates based on AXTree/DOM text and action history [WebArena/prompts/autoeval_prompts.py:110-138]().
*   `build_vision_eval_prompt`: Evaluates using screenshots and visual context [WebArena/prompts/autoeval_prompts.py:141-145]().
*   `build_naive_last_frame_eval_prompt`: A simplified evaluator that only looks at the final state [WebArena/prompts/autoeval_prompts.py:30-57]().
*   `extract_content`: A utility to parse specific tags like "Info:" from evaluator responses [WebArena/prompts/autoeval_prompts.py:90-107]().

For details on the evaluation logic and the task categories, see [Automated Evaluation Prompts](#4.2).

**Sources**: [WebArena/prompts/autoeval_prompts.py:30-145]()

---

### Legacy Agent Prompt Templates

The legacy WebArena agents use a structured `PromptTemplate` class to manage chat-based interactions across different models. This system ensures that `SystemMessage`, `HumanMessage`, and `AIMessage` objects are formatted correctly for specific model requirements (e.g., StarChat's `<|system|>` tokens).

**Legacy Template Mapping**
| Model Prefix | Template Type | Syntax Example |
| :--- | :--- | :--- |
| `starcoder` | `STARCHAT_PROMPT_TEMPLATE` | `<|user|>\n{input}<|end|>` |
| `starchat` | `STARCHAT_PROMPT_TEMPLATE` | `<|assistant|>\n{input}<|end|>` |

The `PromptTemplate.construct_prompt` method handles the concatenation of message history and ensures the `prompt_end` string (e.g., `<|assistant|>`) is appended to trigger the model's response.

**Sources**: [WebArena/agents/legacy/utils/prompt_templates.py:27-102]()

---


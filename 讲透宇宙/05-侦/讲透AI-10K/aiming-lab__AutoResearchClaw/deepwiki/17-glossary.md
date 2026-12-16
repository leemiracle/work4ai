<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 17 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.researchclaw.example.yaml](config.researchclaw.example.yaml)
- [docs/README_CN.md](docs/README_CN.md)
- [researchclaw/cli.py](researchclaw/cli.py)
- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/experiment/docker_sandbox.py](researchclaw/experiment/docker_sandbox.py)
- [researchclaw/llm/__init__.py](researchclaw/llm/__init__.py)
- [researchclaw/llm/acp_client.py](researchclaw/llm/acp_client.py)
- [researchclaw/llm/client.py](researchclaw/llm/client.py)
- [researchclaw/pipeline/_helpers.py](researchclaw/pipeline/_helpers.py)
- [researchclaw/pipeline/executor.py](researchclaw/pipeline/executor.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/pipeline/stage_impls/_paper_writing.py](researchclaw/pipeline/stage_impls/_paper_writing.py)
- [researchclaw/templates/converter.py](researchclaw/templates/converter.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_cli.py](tests/test_rc_cli.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used throughout the **AutoResearchClaw** pipeline.

## Core Concepts

### The 23-Stage Pipeline
The fundamental architectural unit of AutoResearchClaw. It represents the complete sequence of operations from an initial research topic to a finalized LaTeX paper. The pipeline is divided into 8 phases (A-H) and executed sequentially by the `PipelineRunner`.
*   **Implementation**: Managed by the `execute_pipeline` function (referenced in [researchclaw/pipeline/runner.py:18-26]()).
*   **State Management**: Each stage transitions through `StageStatus` (PENDING, RUNNING, DONE, FAILED, PAUSED, BLOCKED_APPROVAL) defined in [researchclaw/pipeline/stages.py:24-29]().
*   **Sequence**: The full order is defined in the `STAGE_SEQUENCE` constant [researchclaw/pipeline/stages.py:100-123]().

### Stage Contract
A formal definition of the required inputs and outputs for a specific pipeline stage. Contracts ensure data integrity as artifacts pass between stages.
*   **Implementation**: Defined as `StageContract` in [researchclaw/pipeline/contracts.py:30-35]().
*   **Output Files**: Specifies which files must exist after a stage completes, such as `paper_draft.md` for Stage 17 [researchclaw/pipeline/contracts.py:40-48]().

### Gate Stage
Specific points in the pipeline (Stages 5, 9, 20) where execution pauses for human approval or automated quality assessment (HITL).
*   **Configuration**: Defined in `SecurityConfig.hitl_required_stages` [researchclaw/config.py:210-210]().
*   **Behavior**: Managed via the `gate_required` check in the executor [researchclaw/pipeline/executor.py:28-29]().

**Sources**: [researchclaw/pipeline/runner.py:1-26](), [researchclaw/pipeline/stages.py:1-123](), [researchclaw/pipeline/contracts.py:1-50](), [researchclaw/config.py:1-210](), [researchclaw/pipeline/executor.py:1-50]().

---

## LLM & Agent Terms

### ACP (Agent Client Protocol)
A protocol used to communicate with stateful external agents (like Claude Code or Codex) that can execute CLI commands and maintain session context across steps.
*   **Client**: `ACPClient` handles persistent named sessions via `acpx` [researchclaw/llm/acp_client.py:61-67]().
*   **Configuration**: Managed via `AcpConfig` including `acpx_command` and `session_name` [researchclaw/config.py:183-191]().

### Domain-Specific Agents
Specialized execution agents that handle complex research tasks outside the standard ML sandbox.
*   **ColliderAgent**: Handles high-energy physics simulations (Lagrangian to MadGraph5) [researchclaw/config.py:105-105]().
*   **BiologyAgent**: Executes genome-scale metabolic modeling via COBRApy [researchclaw/config.py:106-106]().
*   **StatAgent**: Conducts statistical simulation studies [researchclaw/config.py:107-107]().

### Prompt Manager
The central system for loading, rendering, and overriding LLM prompts. It allows users to customize the "personality" and "logic" of the 23 stages via YAML without touching Python code.
*   **Implementation**: `PromptManager` class in [researchclaw/prompts.py:87-101]().
*   **Variable Substitution**: Uses a custom `_render` function to handle `{variable}` templates while ignoring JSON braces [researchclaw/prompts.py:51-64]().

**Sources**: [researchclaw/llm/acp_client.py:1-128](), [researchclaw/config.py:100-205](), [researchclaw/prompts.py:1-101]().

---

## Experiment & Execution Terms

### Sandbox Mode
A local execution environment for experiment code that uses AST (Abstract Syntax Tree) validation and import whitelisting to ensure safety.
*   **Whitelisting**: Only specific packages like `numpy`, `torch`, and `sklearn` are allowed by default [researchclaw/config.py:219-227]().

### Docker Mode
A containerized execution environment providing high isolation and hardware-aware (GPU) passthrough for experiments. It uses a three-phase model (pip install, setup, run).
*   **Implementation**: `DockerSandbox` in [researchclaw/experiment/docker_sandbox.py:93-115]().
*   **Network Policies**: Supports `none`, `setup_only`, `pip_only`, and `full` to control data leakage [researchclaw/experiment/docker_sandbox.py:104-109]().

### Experiment Harness
A Python script (`experiment_harness.py`) injected into every experiment run to capture stdout metrics and save them into a structured `results.json`.
*   **Implementation**: Injected via `_inject_harness` in [researchclaw/experiment/docker_sandbox.py:131-131]().
*   **Parsing**: The executor uses `_parse_metrics_from_stdout` to extract values for the paper's results section [researchclaw/pipeline/executor.py:90-90]().

**Sources**: [researchclaw/config.py:215-245](), [researchclaw/experiment/docker_sandbox.py:1-150](), [researchclaw/pipeline/executor.py:60-100]().

---

## Learning & Evolution Terms

### Evolution Store / Overlay
A persistent storage system for "lessons" learned from both successful and failed pipeline runs.
*   **Injection**: Lessons are retrieved and injected into future prompts via the `evolution_overlay` in `PromptManager.for_stage` [researchclaw/prompts.py:132-154]().
*   **Logic**: Lessons are extracted using `extract_lessons` [researchclaw/evolution.py:16-16]().

### MetaClaw Bridge
The integration layer that connects AutoResearchClaw to the MetaClaw ecosystem for cross-run learning.
*   **Configuration**: `OpenClawBridgeConfig` settings [researchclaw/config.py:173-180]().
*   **Functionality**: Enables automated setup and session management via external AI assistants [README.md:10-11]().

**Sources**: [researchclaw/prompts.py:132-154](), [researchclaw/evolution.py:1-20](), [researchclaw/config.py:170-182](), [README.md:1-30]().

---

## Technical Architecture Diagrams

### From Natural Language to Code Entities
This diagram maps high-level research concepts to the specific implementation modules.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Research Topic"]
        B["Literature Search"]
        C["Experiment Execution"]
        D["Paper Writing"]
    end

    subgraph "Code Entity Space"
        A -->|Initializes| E["_execute_topic_init"]
        E -.->|Implemented in| E1["researchclaw/pipeline/stage_impls/_topic.py"]
        
        B -->|Orchestrated by| F["_execute_literature_collect"]
        F -.->|Found in| F1["researchclaw/pipeline/stage_impls/_literature.py"]
        
        C -->|Managed by| G["DockerSandbox / SshRemoteConfig"]
        G -.->|Defined in| G1["researchclaw/experiment/docker_sandbox.py"]
        G -.->|Configured in| G2["researchclaw/config.py"]
        
        D -->|Drafted by| H["_execute_paper_draft"]
        H -.->|Found in| H1["researchclaw/pipeline/stage_impls/_paper_writing.py"]
    end
```
**Sources**: [researchclaw/pipeline/executor.py:103-175](), [researchclaw/experiment/docker_sandbox.py:93-115](), [researchclaw/config.py:232-249]().

### Data Flow: Stage Execution & Artifacts
This diagram illustrates the internal sequence within the `PipelineRunner` and `PipelineExecutor`.

**Execution Flow Detail**
```mermaid
sequenceDiagram
    participant R as PipelineRunner
    participant E as PipelineExecutor
    participant PM as PromptManager
    participant LLM as LLMClient
    participant SB as DockerSandbox
    participant KB as KnowledgeBase

    R->>E: execute_stage(stage, config)
    E->>PM: for_stage(stage_name, topic, context)
    PM-->>E: RenderedPrompt
    
    alt is LLM-based Stage
        E->>LLM: chat(messages, json_mode=True)
        LLM-->>E: LLMResponse
    else is Experiment Stage
        E->>SB: run_project(project_dir, entry_point)
        SB-->>E: SandboxResult
    end
    
    E-->>R: StageResult
    R->>KB: write_stage_to_kb(run_dir, result)
    R->>R: _write_checkpoint(run_dir, stage)
```
**Sources**: [researchclaw/pipeline/runner.py:18-88](), [researchclaw/pipeline/executor.py:1-200](), [researchclaw/prompts.py:132-154](), [researchclaw/llm/client.py:179-207](), [researchclaw/experiment/docker_sandbox.py:135-144]().

---

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **ACP** | Agent Client Protocol | Communication with stateful CLI agents [researchclaw/config.py:183-191]() |
| **HITL** | Human-In-The-Loop | Required approvals for security stages [researchclaw/config.py:210-210]() |
| **S2** | Semantic Scholar | Literature data provider API [researchclaw/config.py:202-202]() |
| **AST** | Abstract Syntax Tree | Used for Python code safety validation [researchclaw/pipeline/executor.py:32-34]() |
| **SHM** | Shared Memory | Docker resource configuration for ML [researchclaw/config.py:245-245]() |
| **HEP** | High Energy Physics | Domain specialist agents for physics [researchclaw/pipeline/stage_impls/_review_publish.py:178-179]() |

**Sources**: [researchclaw/config.py:1-260](), [researchclaw/pipeline/executor.py:1-50](), [researchclaw/pipeline/stage_impls/_review_publish.py:170-180]().
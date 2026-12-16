<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 7 Resources Servers and Verifiers · fetched 2026-12-07 -->

# Resources Servers and Verifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/officeqa_pro/tests/test_prepare.py](benchmarks/officeqa_pro/tests/test_prepare.py)
- [fern/versions/latest/pages/agent-server/nooa-history-replay.mdx](fern/versions/latest/pages/agent-server/nooa-history-replay.mdx)
- [fern/versions/latest/pages/agent-server/nooa-swe-networking.mdx](fern/versions/latest/pages/agent-server/nooa-swe-networking.mdx)
- [fern/versions/latest/pages/build-verifiers/multi-reward-verification.mdx](fern/versions/latest/pages/build-verifiers/multi-reward-verification.mdx)
- [fern/versions/latest/pages/build-verifiers/verification-patterns/equivalence-match.mdx](fern/versions/latest/pages/build-verifiers/verification-patterns/equivalence-match.mdx)
- [fern/versions/latest/pages/build-verifiers/verification-patterns/index.mdx](fern/versions/latest/pages/build-verifiers/verification-patterns/index.mdx)
- [fern/versions/latest/pages/data/jsonl/prepare-validate.mdx](fern/versions/latest/pages/data/jsonl/prepare-validate.mdx)
- [fern/versions/latest/pages/environment-tutorials/resources-server-apis.mdx](fern/versions/latest/pages/environment-tutorials/resources-server-apis.mdx)
- [fern/versions/latest/pages/environment-tutorials/web-session-lifecycle.mdx](fern/versions/latest/pages/environment-tutorials/web-session-lifecycle.mdx)
- [fern/versions/latest/pages/evaluation/benchmarks.mdx](fern/versions/latest/pages/evaluation/benchmarks.mdx)
- [fern/versions/latest/pages/infrastructure/engineering-notes/system-design.mdx](fern/versions/latest/pages/infrastructure/engineering-notes/system-design.mdx)
- [nemo_gym/data/dataset_preparation.py](nemo_gym/data/dataset_preparation.py)
- [nemo_gym/data/task_data.py](nemo_gym/data/task_data.py)
- [nemo_gym/environment/assets.py](nemo_gym/environment/assets.py)
- [nemo_gym/environment/benchmarks.py](nemo_gym/environment/benchmarks.py)
- [nemo_gym/environment/discovery.py](nemo_gym/environment/discovery.py)
- [nemo_gym/environment/validation.py](nemo_gym/environment/validation.py)
- [resources_servers/critpt_custom_grader/tests/test_agentic_recipe.py](resources_servers/critpt_custom_grader/tests/test_agentic_recipe.py)
- [resources_servers/deepswe_external1/tests/test_config.py](resources_servers/deepswe_external1/tests/test_config.py)
- [resources_servers/example_tool_call_multireward/README.md](resources_servers/example_tool_call_multireward/README.md)
- [resources_servers/example_tool_call_multireward/app.py](resources_servers/example_tool_call_multireward/app.py)
- [resources_servers/example_tool_call_multireward/configs/example_tool_call_multireward.yaml](resources_servers/example_tool_call_multireward/configs/example_tool_call_multireward.yaml)
- [resources_servers/example_tool_call_multireward/create_examples.py](resources_servers/example_tool_call_multireward/create_examples.py)
- [resources_servers/example_tool_call_multireward/data/.gitignore](resources_servers/example_tool_call_multireward/data/.gitignore)
- [resources_servers/example_tool_call_multireward/data/example.jsonl](resources_servers/example_tool_call_multireward/data/example.jsonl)
- [resources_servers/example_tool_call_multireward/data/example_metrics.json](resources_servers/example_tool_call_multireward/data/example_metrics.json)
- [resources_servers/example_tool_call_multireward/data/example_rollouts.jsonl](resources_servers/example_tool_call_multireward/data/example_rollouts.jsonl)
- [resources_servers/example_tool_call_multireward/tests/__init__.py](resources_servers/example_tool_call_multireward/tests/__init__.py)
- [responses_api_agents/nooa_agent/benchmarks/measure_replay.py](responses_api_agents/nooa_agent/benchmarks/measure_replay.py)
- [responses_api_agents/nooa_agent/tests/test_model_failures.py](responses_api_agents/nooa_agent/tests/test_model_failures.py)
- [tests/unit_tests/data/tasks/harbor/test_harbor_run_summary.py](tests/unit_tests/data/tasks/harbor/test_harbor_run_summary.py)
- [tests/unit_tests/data/test_task_materialization.py](tests/unit_tests/data/test_task_materialization.py)
- [tests/unit_tests/environment/test_assets.py](tests/unit_tests/environment/test_assets.py)
- [tests/unit_tests/environment/test_benchmarks.py](tests/unit_tests/environment/test_benchmarks.py)
- [tests/unit_tests/environment/test_discovery.py](tests/unit_tests/environment/test_discovery.py)
- [tests/unit_tests/environment/test_environment_validation.py](tests/unit_tests/environment/test_environment_validation.py)

</details>



## Purpose and Scope

Resources servers define task environments, implement tool execution endpoints, and house verification logic to score agent behavior. Working alongside [Agent Servers and Harnesses](#4) and [Model Servers](#5), resources servers maintain isolated state across parallel rollouts and establish the simulation boundary [fern/versions/latest/pages/environment-tutorials/resources-server-apis.mdx:7-19]().

This page serves as a high-level parent overview for resources servers and verifiers. For in-depth technical details, implementation guides, and domain-specific catalogs, refer to the child pages:
- [Resources Server Catalog](#7.1) — Catalog of servers organized by problem domain [fern/versions/latest/pages/evaluation/benchmarks.mdx:72-97]().
- [Verification Patterns](#7.2) — Taxonomy of verification strategies [fern/versions/latest/pages/build-verifiers/verification-patterns/index.mdx:7-27]().
- [LLM-as-Judge and Rubric Grading](#7.3) — Judge infrastructure and rubric grading configurations [fern/versions/latest/pages/build-verifiers/verification-patterns/llm-as-judge.mdx:8-21]().
- [Coding and SWE Resources Servers](#7.4) — Software engineering, terminal, and code generation servers [fern/versions/latest/pages/evaluation/benchmarks.mdx:79-81]().
- [Tool, Browser and Agentic Resources Servers](#7.5) — Interactive tool-use and browser agent environments [fern/versions/latest/pages/evaluation/benchmarks.mdx:85-88]().
- [Creating a Resources Server](#7.6) — Authoring guide and contribution checklist [fern/versions/latest/pages/build-verifiers/multi-reward-verification.mdx:41-48]().

---

## Architecture and Code Entity Mapping

Resources servers implement REST APIs consumed by agent harnesses during rollout generation. Each server exposes dataset definitions, tool routes, and a scoring endpoint [fern/versions/latest/pages/environment-tutorials/resources-server-apis.mdx:21-36]().

### Diagram: Architecture and Code Mapping for Resources Servers
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Server["Resources Server"]
        NL_Task["Task Data Schema"]
        NL_Verify["Verification Logic"]
    end

    subgraph "Code_Entity_Space"
        CE_Server["BaseResourcesServer / SimpleResourcesServer"]
        CE_Task["nemo_gym.data.task_data.TaskData"]
        CE_Verify["async def verify()"]
    end

    NL_Server --> CE_Server
    NL_Task --> CE_Task
    NL_Verify --> CE_Verify
```
Sources: [nemo_gym/data/task_data.py:5-10](), [resources_servers/deepswe_external1/tests/test_config.py:79-82]()

---

## Execution and Verification Flow

During an episode, the agent harness initializes a session via the resources server, executes intermediate actions or tool calls, and submits the final trajectory for scoring [fern/versions/latest/pages/environment-tutorials/resources-server-apis.mdx:68-82]().

### Diagram: Episode Execution and Verification Protocol
```mermaid
sequenceDiagram
    participant Agent as "Agent Server (simple_agent)"
    participant Res as "Resources Server (app.py)"
    Agent->>Res: "POST /seed_session"
    Res-->>Agent: "Session initialized"
    loop "Agent Execution Loop"
        Agent->>Res: "POST /tools/{name}"
        Res-->>Agent: "Tool observation"
    end
    Agent->>Res: "POST /verify"
    Res-->>Agent: "BaseVerifyResponse / reward"
```
Sources: [fern/versions/latest/pages/environment-tutorials/resources-server-apis.mdx:70-80]()

---

## Catalog and Domain Overview

NeMo Gym organizes resources servers and associated benchmarks across multiple capability domains. Each domain addresses specific reasoning, verification, and interaction paradigms:

- **Math & Science**: Equivalence matching, formal proof verification (Lean4), and step-by-step reasoning check systems [fern/versions/latest/pages/evaluation/benchmarks.mdx:76-78](). For details, see [Resources Server Catalog](#7.1).
- **Coding & SWE**: Execution sandboxes, test-suite runners, and patch application harnesses for software engineering tasks [fern/versions/latest/pages/evaluation/benchmarks.mdx:79-81](). For details, see [Coding and SWE Resources Servers](#7.4).
- **Knowledge & Reasoning**: Multi-hop QA, factual recall, and science benchmark integration [fern/versions/latest/pages/evaluation/benchmarks.mdx:83-84](). For details, see [Resources Server Catalog](#7.1).
- **Tool Use & Agentic**: Interactive environments, web navigation, and API orchestration tools [fern/versions/latest/pages/evaluation/benchmarks.mdx:85-88](). For details, see [Tool, Browser and Agentic Resources Servers](#7.5).
- **Instruction Following & Safety**: Constraint validation, safety rubrics, and over-refusal checks [fern/versions/latest/pages/evaluation/benchmarks.mdx:90-91](). For details, see [LLM-as-Judge and Rubric Grading](#7.3).

Sources: [fern/versions/latest/pages/evaluation/benchmarks.mdx:72-91]()

---

## Verification and Scoring Strategies

Verifiers compute scalar rewards or multi-reward objective vectors upon trajectory completion [fern/versions/latest/pages/build-verifiers/multi-reward-verification.mdx:29-38](). The framework supports string matching, execution-based validation, heuristic rubrics, and LLM-as-Judge evaluations [fern/versions/latest/pages/build-verifiers/verification-patterns/index.mdx:7-27]().

For comprehensive documentation on authoring custom verifiers, multi-reward components, and judge panels, see [Verification Patterns](#7.2) and [LLM-as-Judge and Rubric Grading](#7.3).

Sources: [fern/versions/latest/pages/build-verifiers/verification-patterns/index.mdx:7-27](), [fern/versions/latest/pages/build-verifiers/multi-reward-verification.mdx:29-38]()

---


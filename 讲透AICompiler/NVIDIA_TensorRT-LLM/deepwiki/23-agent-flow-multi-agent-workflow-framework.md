<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 23 Agent-Flow: Multi-Agent Workflow Framework · fetched 2026-11-17 -->

# Agent-Flow: Multi-Agent Workflow Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/cleanup_stale_prs.test.js](.github/scripts/cleanup_stale_prs.test.js)
- [.github/scripts/pr_checklist_check.py](.github/scripts/pr_checklist_check.py)
- [.github/tava_architecture_diagram.md](.github/tava_architecture_diagram.md)
- [.github/workflows/cleanup-stale-prs.yml](.github/workflows/cleanup-stale-prs.yml)
- [.github/workflows/llm-api-compatibility.yml](.github/workflows/llm-api-compatibility.yml)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [.github/workflows/precommit-check.yml](.github/workflows/precommit-check.yml)
- [AGENTS.md](AGENTS.md)
- [CODING_GUIDELINES.md](CODING_GUIDELINES.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/source/_ext/trtllm_schema_assets.py](docs/source/_ext/trtllm_schema_assets.py)
- [docs/source/developer-guide/api-change.md](docs/source/developer-guide/api-change.md)
- [docs/source/legacy/advanced/executor.md](docs/source/legacy/advanced/executor.md)
- [scripts/generate_llm_args_golden_manifest.py](scripts/generate_llm_args_golden_manifest.py)
- [scripts/generate_trtllm_serve_schemas.py](scripts/generate_trtllm_serve_schemas.py)
- [scripts/release_check.py](scripts/release_check.py)
- [scripts/run_mypy.sh](scripts/run_mypy.sh)
- [tensorrt_llm/schemas/trtllm-serve-config.schema.json](tensorrt_llm/schemas/trtllm-serve-config.schema.json)
- [tensorrt_llm/schemas/trtllm-serve-disagg-config.schema.json](tensorrt_llm/schemas/trtllm-serve-disagg-config.schema.json)
- [tests/unittest/_torch/attention/test_mixed_precision_backends.py](tests/unittest/_torch/attention/test_mixed_precision_backends.py)
- [tests/unittest/llmapi/test_trtllm_serve_config_schemas.py](tests/unittest/llmapi/test_trtllm_serve_config_schemas.py)
- [tests/unittest/scripts/test_check_test_list.py](tests/unittest/scripts/test_check_test_list.py)

</details>



## Purpose and Scope

Agent-Flow is a dedicated subsystem and repository area for orchestrating AI agent-backed workflows and multi-agent systems within TensorRT-LLM [`.github/CODEOWNERS:80-86`](). This parent page introduces the high-level framework architecture and links to child pages for implementation details, including torch-like neural abstractions for agent coordination and automated modeling bring-up workflows. The repository governance assigns ownership of `/agent-flow`, agent configuration directories, and related files to the designated agent development team [`.github/CODEOWNERS:80-86`]().

Sources: [`.github/CODEOWNERS:80-86`]()  

## Architecture and Abstractions

The Agent-Flow framework provides modular execution infrastructure designed around neural-network-inspired abstractions such as `AgentLayer`, `Module`, and `Sequential` containers [`.github/CODEOWNERS:80-86`](). Configuration components including backend bindings (`BackendConfig` distinguishing execution paths like Claude Code versus Codex) and `SessionConfig` manage session state and interactions [`.github/CODEOWNERS:80-86`](). For deep dives into runtime helpers, git worktree integrations, package structure, and installation requirements, see [Agent-Flow Architecture and AgentLayer](#23.1).

### Diagram: Agent-Flow Ownership and Code Location

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        agentflow["Agent-Flow framework"]
        agentconfig["Agent configuration"]
    end

    subgraph "Code Entity Space"
        agentflowdir["/agent-flow"]
        claudedir["/.claude"]
        codexdir["/.codex"]
        agentsmd["/AGENTS.md"]
        claudeinstructions["/CLAUDE.md"]
    end

    agentflow --> agentflowdir
    agentconfig --> claudedir
    agentconfig --> codexdir
    agentconfig --> agentsmd
    agentconfig --> claudeinstructions
```

Sources: [`.github/CODEOWNERS:80-86`]()

## Modeling Bring-Up and Agent-Team Workflows

Specialized agent workflows built on top of Agent-Flow automate complex engineering tasks such as architecture bringing-up and collaborative coding [`.github/CODEOWNERS:80-86`](). The `agent_team` workflow coordinates specialized roles—including `PlanDrafter`, `PlanReviewer`, `Coder`, `Reviewer`, and QA state machines—to execute robust code generation and validation cycles [`.github/CODEOWNERS:80-86`](). For comprehensive documentation on task configuration via `task.yaml`, workspace management, resume logic, and Slurm cluster integration, see [Modeling Bring-Up and Agent-Team Workflows](#23.2).

### Diagram: Agent-Flow Topics and Repository Guidance

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        architecture["Agent-Flow architecture"]
        bringup["Modeling bring-up workflow"]
        sharedguidance["Shared agent guidance"]
    end

    subgraph "Code Entity Space"
        agentflowdir["/agent-flow"]
        agentsmd["AGENTS.md"]
        codeowners[".github/CODEOWNERS"]
    end

    architecture --> agentflowdir
    bringup --> agentflowdir
    sharedguidance --> agentsmd
    agentflowdir --> codeowners
```

Sources: [`AGENTS.md:1-6`](), [`.github/CODEOWNERS:80-86`]()

## Further Reading and Child Pages

- [Agent-Flow Architecture and AgentLayer](#23.1) — Detailed guide covering torch-like `AgentLayer`/`Module`/`Sequential` abstractions, `BackendConfig`, `SessionConfig`, runtime helpers, package structure, and installation. [`.github/CODEOWNERS:80-86`]()
- [Modeling Bring-Up and Agent-Team Workflows](#23.2) — Documentation for the `agent_team` state machine, roles (`PlanDrafter`, `Coder`, `Reviewer`, `QA`), `task.yaml` configuration, workspace control, resume logic, and Slurm integration. [`.github/CODEOWNERS:80-86`]()

Sources: [`.github/CODEOWNERS:80-86`]()

---


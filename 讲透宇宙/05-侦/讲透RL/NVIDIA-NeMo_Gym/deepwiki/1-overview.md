<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/add-benchmark/references/patterns.md](.agents/skills/add-benchmark/references/patterns.md)
- [.github/actions/classify-changes/action.yml](.github/actions/classify-changes/action.yml)
- [.github/workflows/component-locks.yml](.github/workflows/component-locks.yml)
- [.github/workflows/retry-full-test-suite.yml](.github/workflows/retry-full-test-suite.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [ATTRIBUTIONS.md](ATTRIBUTIONS.md)
- [README.md](README.md)
- [benchmarks/bird_interact/Dockerfile](benchmarks/bird_interact/Dockerfile)
- [benchmarks/bird_interact/agent_role.sql](benchmarks/bird_interact/agent_role.sql)
- [docker/Dockerfile](docker/Dockerfile)
- [environment_servers/bird_interact/adk_prompts.py](environment_servers/bird_interact/adk_prompts.py)
- [fern/docs.yml](fern/docs.yml)
- [fern/versions/latest/pages/about/architecture.mdx](fern/versions/latest/pages/about/architecture.mdx)
- [fern/versions/latest/pages/about/concepts/environments.mdx](fern/versions/latest/pages/about/concepts/environments.mdx)
- [fern/versions/latest/pages/about/concepts/evaluation.mdx](fern/versions/latest/pages/about/concepts/evaluation.mdx)
- [fern/versions/latest/pages/about/concepts/index.mdx](fern/versions/latest/pages/about/concepts/index.mdx)
- [fern/versions/latest/pages/about/ecosystem.mdx](fern/versions/latest/pages/about/ecosystem.mdx)
- [fern/versions/latest/pages/about/index.mdx](fern/versions/latest/pages/about/index.mdx)
- [fern/versions/latest/pages/build-verifiers/index.mdx](fern/versions/latest/pages/build-verifiers/index.mdx)
- [fern/versions/latest/pages/contribute/index.mdx](fern/versions/latest/pages/contribute/index.mdx)
- [fern/versions/latest/pages/data/index.mdx](fern/versions/latest/pages/data/index.mdx)
- [fern/versions/latest/pages/environment-tutorials/index.mdx](fern/versions/latest/pages/environment-tutorials/index.mdx)
- [fern/versions/latest/pages/environment-tutorials/integrate-external-environments.mdx](fern/versions/latest/pages/environment-tutorials/integrate-external-environments.mdx)
- [fern/versions/latest/pages/environment-tutorials/multi-step-environment.mdx](fern/versions/latest/pages/environment-tutorials/multi-step-environment.mdx)
- [fern/versions/latest/pages/environment-tutorials/real-world-environment/generating-training-data.mdx](fern/versions/latest/pages/environment-tutorials/real-world-environment/generating-training-data.mdx)
- [fern/versions/latest/pages/environment-tutorials/real-world-environment/index.mdx](fern/versions/latest/pages/environment-tutorials/real-world-environment/index.mdx)
- [fern/versions/latest/pages/environment-tutorials/real-world-environment/resources-server-implementation.mdx](fern/versions/latest/pages/environment-tutorials/real-world-environment/resources-server-implementation.mdx)
- [fern/versions/latest/pages/environment-tutorials/single-step-environment.mdx](fern/versions/latest/pages/environment-tutorials/single-step-environment.mdx)
- [fern/versions/latest/pages/environment-tutorials/stateful-environment.mdx](fern/versions/latest/pages/environment-tutorials/stateful-environment.mdx)
- [fern/versions/latest/pages/evaluation/environment-list.mdx](fern/versions/latest/pages/evaluation/environment-list.mdx)
- [fern/versions/latest/pages/get-started/installation.mdx](fern/versions/latest/pages/get-started/installation.mdx)
- [fern/versions/latest/pages/get-started/prerequisites.mdx](fern/versions/latest/pages/get-started/prerequisites.mdx)
- [fern/versions/latest/pages/get-started/quickstart.mdx](fern/versions/latest/pages/get-started/quickstart.mdx)
- [fern/versions/latest/pages/infrastructure/deployment-topology.mdx](fern/versions/latest/pages/infrastructure/deployment-topology.mdx)
- [fern/versions/latest/pages/infrastructure/engineering-notes/aiohttp-vs-httpx.mdx](fern/versions/latest/pages/infrastructure/engineering-notes/aiohttp-vs-httpx.mdx)
- [fern/versions/latest/pages/infrastructure/engineering-notes/index.mdx](fern/versions/latest/pages/infrastructure/engineering-notes/index.mdx)
- [fern/versions/latest/pages/infrastructure/index.mdx](fern/versions/latest/pages/infrastructure/index.mdx)
- [fern/versions/latest/pages/infrastructure/scale-cpu-work-with-ray.mdx](fern/versions/latest/pages/infrastructure/scale-cpu-work-with-ray.mdx)
- [fern/versions/latest/pages/reference/faq.mdx](fern/versions/latest/pages/reference/faq.mdx)
- [fern/versions/latest/pages/reference/rl-framework-compatibility.mdx](fern/versions/latest/pages/reference/rl-framework-compatibility.mdx)
- [fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/about-workplace-assistant.mdx](fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/about-workplace-assistant.mdx)
- [fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/index.mdx](fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/index.mdx)
- [fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/multi-node-training.mdx](fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/multi-node-training.mdx)
- [fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/setup.mdx](fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/setup.mdx)
- [fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/single-node-training.mdx](fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/single-node-training.mdx)
- [fern/versions/latest/pages/training-tutorials/offline-training-w-rollouts.mdx](fern/versions/latest/pages/training-tutorials/offline-training-w-rollouts.mdx)
- [fern/versions/main.yml](fern/versions/main.yml)
- [fern/versions/v0.3.0/pages/get-started/installation.mdx](fern/versions/v0.3.0/pages/get-started/installation.mdx)
- [fern/versions/v0.3.0/pages/reference/cli-commands.mdx](fern/versions/v0.3.0/pages/reference/cli-commands.mdx)
- [fern/versions/v0.3.0/pages/reference/rl-framework-compatibility.mdx](fern/versions/v0.3.0/pages/reference/rl-framework-compatibility.mdx)
- [fern/versions/v0.3.0/pages/training-tutorials/nemo-rl-grpo/multi-node-training.mdx](fern/versions/v0.3.0/pages/training-tutorials/nemo-rl-grpo/multi-node-training.mdx)
- [fern/versions/v0.3.0/pages/training-tutorials/nemo-rl-grpo/setup.mdx](fern/versions/v0.3.0/pages/training-tutorials/nemo-rl-grpo/setup.mdx)
- [nemo_gym/__init__.py](nemo_gym/__init__.py)
- [nemo_gym/package_info.py](nemo_gym/package_info.py)
- [pyproject.toml](pyproject.toml)
- [resources_servers/osworld/pyproject.toml](resources_servers/osworld/pyproject.toml)
- [resources_servers/vlm_eval_kit/pyproject.toml](resources_servers/vlm_eval_kit/pyproject.toml)
- [responses_api_agents/osworld_agent/pyproject.toml](responses_api_agents/osworld_agent/pyproject.toml)
- [responses_api_agents/osworld_agent/tests/test_dependency_policy.py](responses_api_agents/osworld_agent/tests/test_dependency_policy.py)
- [responses_api_agents/osworld_agent/uv.lock](responses_api_agents/osworld_agent/uv.lock)
- [responses_api_agents/osworld_agent/uv.toml](responses_api_agents/osworld_agent/uv.toml)
- [scripts/ci/is_retryable_full_suite_failure.sh](scripts/ci/is_retryable_full_suite_failure.sh)
- [scripts/ci/reclaim_runner_disk.sh](scripts/ci/reclaim_runner_disk.sh)
- [tests/unit_tests/test_product_description.py](tests/unit_tests/test_product_description.py)
- [tests/unit_tests/tooling/test_ci_checkout.py](tests/unit_tests/tooling/test_ci_checkout.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

NeMo Gym is open-source infrastructure for evaluating and improving AI agents. It provides standardized tooling for running agents on tasks, scoring every attempt with verifiers, and reusing collected rollouts for Supervised Fine-Tuning (SFT) and Reinforcement Learning (RL) training [README.md:11-19](). 

This overview introduces the core server component model, sandboxing architecture, evaluation pipeline, and links to detailed child pages. For definitions of core concepts, see [Key Terminology](#1.1). For repository structure and component discovery rules, see [Repository Layout and Component Model](#1.2). For integration into the broader NeMo Framework and RL training loops, see [Ecosystem and Integration](#1.3).

Sources: [README.md:11-19](), [pyproject.toml:20-55]()

---

## Server Component Model

NeMo Gym separates orchestration, inference, environment sequencing, and task verification into independent FastAPI servers communicating over HTTP. This decoupled model allows agents, models, tools, and verifiers to be developed and scaled independently.

### Natural Language Space to Code Entity Space: Server Roles
```mermaid
graph TB
    subgraph "Agent Server (responses_api_agents/)"
        Agent["<b>SimpleResponsesAPIAgent</b><br/>Orchestrates tool loops<br/>(responses_api_agents/simple_agent/app.py)"]
    end
    
    subgraph "Model Server (responses_api_models/)"
        Model["<b>SimpleModelServer</b><br/>Exposes OpenAI inference<br/>(responses_api_models/openai_model/app.py)"]
    end
    
    subgraph "Resources Server (resources_servers/)"
        Resource["<b>BaseResourcesServer</b><br/>Provides tools and verification<br/>(resources_servers/*/app.py)"]
    end

    subgraph "Environment Server (environment_servers/)"
        Env["<b>BaseEnvironmentServer</b><br/>Sequences episodes & sandboxes<br/>(environment_servers/*/app.py)"]
    end
    
    Env -->|"manages session"| Agent
    Agent -->|"POST /v1/chat/completions"| Model
    Agent -->|"POST /execute_tool"| Resource
    Agent -->|"POST /verify"| Resource
```

- **Agent Servers**: Adapt external agent harnesses (such as Claude Code, Codex, OpenClaw, or custom agents) to manage multi-step reasoning loops and tool execution [README.md:34-54]().
- **Model Servers**: Expose OpenAI-compatible inference endpoints backed by local vLLM engines or hosted providers [README.md:34]().
- **Resources Servers**: Supply domain-specific task data, tool definitions, and verification logic (`verify()`, LLM-as-judge) [README.md:46]().
- **Environment Servers**: Sequence episode lifecycles (seed, activate, verify, cleanup) and manage trial sandboxes [README.md:58-62]().

For detailed server contracts, see [Repository Layout and Component Model](#1.2).

Sources: [README.md:31-63](), [nemo_gym/__init__.py:60-91]()

---

## Sandboxing and Evaluation Pipeline

NeMo Gym isolates code execution and agent interactions using a provider-neutral sandbox layer (supporting OpenSandbox, Docker, Enroot, and E2B) [README.md:39](). Each evaluation run initializes sandboxes with specific network rules, file mounts, and resource leases.

### Natural Language Space to Code Entity Space: Evaluation Pipeline
```mermaid
sequenceDiagram
    participant CLI as gym eval run<br/>(nemo_gym/cli.py)
    participant Supervisor as ServerSupervisor<br/>(nemo_gym/server_utils.py)
    participant Env as Environment Server<br/>(environment_servers/)
    participant Agent as Agent Server<br/>(responses_api_agents/)
    participant Sandbox as AsyncSandbox<br/>(nemo_gym/sandbox/)
    
    CLI->>Supervisor: Start servers & allocate ports
    Supervisor->>Env: POST /seed_session
    Env->>Sandbox: Provision sandbox & mount assets
    Env->>Agent: Run episode turn sequence
    Agent->>Sandbox: Execute code / tools
    Env->>Sandbox: Invoke verifier / tests
    Env-->>CLI: Return rollout record & reward
```

The evaluation pipeline coordinates parallel workers, tracks run health via `RunManifest` digests, computes aggregate metrics, and exports structured JSONL trajectories ready for RL training frameworks.

Sources: [README.md:38-40](), [README.md:56-63]()

---

## Child Pages & Detailed Reference

For deeper technical documentation, explore the repository's child pages:

1. **[Key Terminology](#1.1)** — Core definitions for tasks, rollouts, harnesses, adapters, verifiers, rewards, sandboxes, sidecars, and leases.
2. **[Repository Layout and Component Model](#1.2)** — Mapping `nemo_gym/`, `responses_api_agents/`, `responses_api_models/`, `environment_servers/`, `resources_servers/`, and component discovery via `component_search_roots` [nemo_gym/__init__.py:60-91]().
3. **[Ecosystem and Integration](#1.3)** — Integration with NeMo Framework, training frameworks (NeMo RL, Unsloth, VeRL, Miles), model providers, and Harbor task formats [README.md:37-50]().

Sources: [README.md:29-50](), [nemo_gym/__init__.py:60-91]()

---


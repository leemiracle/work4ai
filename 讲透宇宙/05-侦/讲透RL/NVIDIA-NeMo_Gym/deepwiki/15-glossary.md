<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 15 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/classify-changes/action.yml](.github/actions/classify-changes/action.yml)
- [.github/workflows/component-locks.yml](.github/workflows/component-locks.yml)
- [.github/workflows/retry-full-test-suite.yml](.github/workflows/retry-full-test-suite.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [ATTRIBUTIONS.md](ATTRIBUTIONS.md)
- [README.md](README.md)
- [benchmarks/lmarena_v2/config.yaml](benchmarks/lmarena_v2/config.yaml)
- [benchmarks/lmarena_v3/config.yaml](benchmarks/lmarena_v3/config.yaml)
- [benchmarks/vision_arena_v1/config.yaml](benchmarks/vision_arena_v1/config.yaml)
- [docker/Dockerfile](docker/Dockerfile)
- [environment_servers/bird_interact/adk_prompts.py](environment_servers/bird_interact/adk_prompts.py)
- [environment_servers/single_agent_turn/tests/test_failure_report_policy.py](environment_servers/single_agent_turn/tests/test_failure_report_policy.py)
- [fern/versions/latest/pages/about/concepts/key-terminology.mdx](fern/versions/latest/pages/about/concepts/key-terminology.mdx)
- [fern/versions/latest/pages/about/ecosystem.mdx](fern/versions/latest/pages/about/ecosystem.mdx)
- [fern/versions/latest/pages/about/index.mdx](fern/versions/latest/pages/about/index.mdx)
- [fern/versions/latest/pages/environment-tutorials/checkpointable-resources-server.mdx](fern/versions/latest/pages/environment-tutorials/checkpointable-resources-server.mdx)
- [fern/versions/latest/pages/evaluation/resume.mdx](fern/versions/latest/pages/evaluation/resume.mdx)
- [fern/versions/latest/pages/evaluation/rollout-health.mdx](fern/versions/latest/pages/evaluation/rollout-health.mdx)
- [fern/versions/latest/pages/infrastructure/engineering-notes/aiohttp-vs-httpx.mdx](fern/versions/latest/pages/infrastructure/engineering-notes/aiohttp-vs-httpx.mdx)
- [fern/versions/latest/pages/infrastructure/sandbox/compose.mdx](fern/versions/latest/pages/infrastructure/sandbox/compose.mdx)
- [fern/versions/latest/pages/infrastructure/sandbox/index.mdx](fern/versions/latest/pages/infrastructure/sandbox/index.mdx)
- [fern/versions/latest/pages/infrastructure/sandbox/opensandbox.mdx](fern/versions/latest/pages/infrastructure/sandbox/opensandbox.mdx)
- [fern/versions/latest/pages/observability/rollout-evidence.mdx](fern/versions/latest/pages/observability/rollout-evidence.mdx)
- [fern/versions/latest/pages/reference/cli-commands.mdx](fern/versions/latest/pages/reference/cli-commands.mdx)
- [nemo_gym/__init__.py](nemo_gym/__init__.py)
- [nemo_gym/agents/__init__.py](nemo_gym/agents/__init__.py)
- [nemo_gym/agents/agent_outcome.py](nemo_gym/agents/agent_outcome.py)
- [nemo_gym/agents/base_responses_api_agent.py](nemo_gym/agents/base_responses_api_agent.py)
- [nemo_gym/artifacts/exporters/atif.py](nemo_gym/artifacts/exporters/atif.py)
- [nemo_gym/artifacts/exporters/base.py](nemo_gym/artifacts/exporters/base.py)
- [nemo_gym/cli/env.py](nemo_gym/cli/env.py)
- [nemo_gym/cli/eval.py](nemo_gym/cli/eval.py)
- [nemo_gym/cli/main.py](nemo_gym/cli/main.py)
- [nemo_gym/config/__init__.py](nemo_gym/config/__init__.py)
- [nemo_gym/config/secret_utils.py](nemo_gym/config/secret_utils.py)
- [nemo_gym/core/__init__.py](nemo_gym/core/__init__.py)
- [nemo_gym/core/failure_kinds.py](nemo_gym/core/failure_kinds.py)
- [nemo_gym/package_info.py](nemo_gym/package_info.py)
- [nemo_gym/rollouts/health/checks.py](nemo_gym/rollouts/health/checks.py)
- [nemo_gym/rollouts/provenance.py](nemo_gym/rollouts/provenance.py)
- [nemo_gym/rollouts/rollout_collection.py](nemo_gym/rollouts/rollout_collection.py)
- [nemo_gym/rollouts/rollout_recovery.py](nemo_gym/rollouts/rollout_recovery.py)
- [nemo_gym/rollouts/rollout_store.py](nemo_gym/rollouts/rollout_store.py)
- [nemo_gym/sandbox/__init__.py](nemo_gym/sandbox/__init__.py)
- [nemo_gym/sandbox/adapters/docker_compose.py](nemo_gym/sandbox/adapters/docker_compose.py)
- [nemo_gym/sandbox/api.py](nemo_gym/sandbox/api.py)
- [nemo_gym/sandbox/config.py](nemo_gym/sandbox/config.py)
- [nemo_gym/sandbox/providers/__init__.py](nemo_gym/sandbox/providers/__init__.py)
- [nemo_gym/sandbox/providers/base.py](nemo_gym/sandbox/providers/base.py)
- [nemo_gym/sandbox/providers/opensandbox/configs/opensandbox.yaml](nemo_gym/sandbox/providers/opensandbox/configs/opensandbox.yaml)
- [nemo_gym/sandbox/providers/opensandbox/provider.py](nemo_gym/sandbox/providers/opensandbox/provider.py)
- [nemo_gym/server_runtime/owned_sandboxes.py](nemo_gym/server_runtime/owned_sandboxes.py)
- [nemo_gym/utils/path_utils.py](nemo_gym/utils/path_utils.py)
- [pyproject.toml](pyproject.toml)
- [resources_servers/arena/README.md](resources_servers/arena/README.md)
- [resources_servers/arena/app.py](resources_servers/arena/app.py)
- [resources_servers/arena/tests/test_app.py](resources_servers/arena/tests/test_app.py)
- [resources_servers/arena/tests/test_judge_recovery.py](resources_servers/arena/tests/test_judge_recovery.py)
- [resources_servers/osworld/pyproject.toml](resources_servers/osworld/pyproject.toml)
- [resources_servers/swebench/sandbox_session_checkpoints.py](resources_servers/swebench/sandbox_session_checkpoints.py)
- [resources_servers/swebench/testing/checkpoint_conformance.py](resources_servers/swebench/testing/checkpoint_conformance.py)
- [resources_servers/swebench/tests/test_sandbox_session_checkpoints.py](resources_servers/swebench/tests/test_sandbox_session_checkpoints.py)
- [resources_servers/vlm_eval_kit/pyproject.toml](resources_servers/vlm_eval_kit/pyproject.toml)
- [responses_api_agents/osworld_agent/pyproject.toml](responses_api_agents/osworld_agent/pyproject.toml)
- [responses_api_agents/osworld_agent/tests/test_dependency_policy.py](responses_api_agents/osworld_agent/tests/test_dependency_policy.py)
- [responses_api_agents/osworld_agent/uv.lock](responses_api_agents/osworld_agent/uv.lock)
- [responses_api_agents/osworld_agent/uv.toml](responses_api_agents/osworld_agent/uv.toml)
- [responses_api_models/openai_model/tests/test_upstream_status_forwarding.py](responses_api_models/openai_model/tests/test_upstream_status_forwarding.py)
- [scripts/ci/is_retryable_full_suite_failure.sh](scripts/ci/is_retryable_full_suite_failure.sh)
- [scripts/ci/reclaim_runner_disk.sh](scripts/ci/reclaim_runner_disk.sh)
- [tests/unit_tests/agents/test_agent_sessions.py](tests/unit_tests/agents/test_agent_sessions.py)
- [tests/unit_tests/agents/test_base_responses_api_agent.py](tests/unit_tests/agents/test_base_responses_api_agent.py)
- [tests/unit_tests/config/test_secret_utils.py](tests/unit_tests/config/test_secret_utils.py)
- [tests/unit_tests/eval/recovery/test_judge_no_verdict_trial_kind.py](tests/unit_tests/eval/recovery/test_judge_no_verdict_trial_kind.py)
- [tests/unit_tests/eval/test_compare.py](tests/unit_tests/eval/test_compare.py)
- [tests/unit_tests/eval/test_judge_only_settle_receipt.py](tests/unit_tests/eval/test_judge_only_settle_receipt.py)
- [tests/unit_tests/eval/test_rejudge_before_strict_rejection.py](tests/unit_tests/eval/test_rejudge_before_strict_rejection.py)
- [tests/unit_tests/eval/test_rejudge_complete_only.py](tests/unit_tests/eval/test_rejudge_complete_only.py)
- [tests/unit_tests/rollouts/test_rollout_collection.py](tests/unit_tests/rollouts/test_rollout_collection.py)
- [tests/unit_tests/rollouts/test_rollout_health.py](tests/unit_tests/rollouts/test_rollout_health.py)
- [tests/unit_tests/rollouts/test_rollout_records.py](tests/unit_tests/rollouts/test_rollout_records.py)
- [tests/unit_tests/rollouts/test_rollout_recovery.py](tests/unit_tests/rollouts/test_rollout_recovery.py)
- [tests/unit_tests/rollouts/test_rollout_store.py](tests/unit_tests/rollouts/test_rollout_store.py)
- [tests/unit_tests/sandbox/test_opensandbox_provider.py](tests/unit_tests/sandbox/test_opensandbox_provider.py)
- [tests/unit_tests/sandbox/test_opensandbox_sidecars.py](tests/unit_tests/sandbox/test_opensandbox_sidecars.py)
- [tests/unit_tests/sandbox/test_sandbox.py](tests/unit_tests/sandbox/test_sandbox.py)
- [tests/unit_tests/sandbox/test_sandbox_sidecars.py](tests/unit_tests/sandbox/test_sandbox_sidecars.py)
- [tests/unit_tests/server_runtime/test_checkpoint_sandbox.py](tests/unit_tests/server_runtime/test_checkpoint_sandbox.py)
- [tests/unit_tests/server_runtime/test_owned_sandboxes.py](tests/unit_tests/server_runtime/test_owned_sandboxes.py)
- [tests/unit_tests/test_product_description.py](tests/unit_tests/test_product_description.py)
- [tests/unit_tests/test_public_api_facades.py](tests/unit_tests/test_public_api_facades.py)
- [tests/unit_tests/tooling/test_ci_checkout.py](tests/unit_tests/tooling/test_ci_checkout.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions, implementation details, data flow patterns, and code pointers for codebase-specific terms, jargon, abbreviations, and system entities across NeMo Gym.

---

## 1. Architecture and Server Components

NeMo Gym relies on a decoupled, multi-server architecture where specialized servers handle agents, models, environments, and resources.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserTask["User Task / Query"]
        AgentLoop["Agent Interaction Loop"]
        ScoredOutcome["Verification Reward"]
    end

    subgraph "Code Entity Space"
        AgentServer["Agent Server<br/>(responses_api_agents/)"]
        ModelServer["Model Server<br/>(responses_api_models/)"]
        EnvServer["Environment Server<br/>(environment_servers/)"]
        ResServer["Resources Server పాత్ర<br/>(resources_servers/)"]

        AgentServer -- "POST /v1/responses" --> ModelServer
        EnvServer -- "seed_session() / verify()" --> ResServer
        AgentServer -- "Interacts with" --> EnvServer
    end

    UserTask -.-> AgentServer
    AgentLoop -.-> ModelServer
    ScoredOutcome -.-> ResServer
```
Sources: [fern/versions/latest/pages/about/concepts/key-terminology.mdx:1-65](), [nemo_gym/cli/env.py:80-95]()

### Core Definitions

- **Task Folder**: A standardized directory structure containing task specifications (such as `task.toml`, `instruction.md`, `environment/`, and `tests/`) in the Harbor format. It embeds its own verifier, allowing execution without a separate resources server [fern/versions/latest/pages/about/concepts/key-terminology.mdx:45-48]().
- **Agent Harness**: The core execution logic wrapping external agent frameworks or custom code loops (`responses_api_agents/`). It manages conversation history, stop conditions, and tool interactions [fern/versions/latest/pages/about/concepts/key-terminology.mdx:20-27]().
- **Adapter**: Translates between external agent protocols or message formats and NeMo Gym's standardized Responses API [nemo_gym/agents/base_responses_api_agent.py:1-50]().
- **Agent Server**: An HTTP server exposing endpoints like `/v1/responses` or `/v1/agent_sessions` to manage the agent lifecycle [fern/versions/latest/pages/about/concepts/key-terminology.mdx:34]().
- **Model Server**: An inference server wrapping local weights or remote providers (e.g., vLLM, OpenAI), exposing OpenAI-compatible endpoints with training metadata extraction [fern/versions/latest/pages/about/concepts/key-terminology.mdx:36]().
- **Environment Server**: Coordinates an episode by sequencing session initialization, agent execution, verification, and cleanup (`environment_servers/`) [fern/versions/latest/pages/about/concepts/key-terminology.mdx:60]().
- **Resources Server**: Exposes domain-specific task datasets, tool implementations, and verification hooks (`resources_servers/`) [fern/versions/latest/pages/about/concepts/key-terminology.mdx:35]().
- **Verifier**: The component responsible for scoring a task attempt and calculating a numerical reward [fern/versions/latest/pages/about/concepts/key-terminology.mdx:62]().
- **Model Context Protocol (MCP)**: A standardized protocol exposed by NeMo Gym resources servers (`nemo_gym/server_runtime/mcp_auto_exposure.py`) to give agents secure, structured tool access [pyproject.toml:144-146]().

Sources: [fern/versions/latest/pages/about/concepts/key-terminology.mdx:20-65](), [nemo_gym/agents/base_responses_api_agent.py:1-50](), [pyproject.toml:144-146]()

---

## 2. Execution, Sandboxing, and Resource Management

Sandboxing and resource management ensure isolated, reproducible task execution across diverse container or process backends.

```mermaid
graph LR
    subgraph "Natural Language Space"
        SandboxIntent["Isolate Untrusted Execution"]
        LeaseAllocation["Lease Resources for Attempt"]
    end

    subgraph "Code Entity Space"
        SandboxAPI["AsyncSandbox / Sandbox<br/>(nemo_gym/sandbox/api.py)"]
        OpenSandboxProvider["OpenSandbox / Docker Provider<br/>(nemo_gym/sandbox/providers/opensandbox/provider.py)"]
        SidecarContainer["Sidecar Container<br/>(SandboxSpec.sidecars)"]

        SandboxAPI --> OpenSandboxProvider
        OpenSandboxProvider --> SidecarContainer
    end

    SandboxIntent -.-> SandboxAPI
    LeaseAllocation -.-> OpenSandboxProvider
```
Sources: [nemo_gym/sandbox/api.py:1-50](), [nemo_gym/sandbox/providers/base.py:73-94](), [nemo_gym/sandbox/providers/opensandbox/provider.py:1-177]()

### Execution Primitives

- **Sandbox Owner / Lend / Borrow**: Ownership and sharing semantics governing sandbox lifecycles. An owner allocates a sandbox; lenders lease or grant temporary access (`SandboxAccess`) to subtasks or auxiliary verifiers [nemo_gym/sandbox/api.py:1-60]().
- **Lease**: A time-bounded allocation ticket managed by sandbox providers to prevent leaked resources during stuck agent runs [nemo_gym/sandbox/providers/opensandbox/provider.py:1-125]().
- **Sidecar**: An auxiliary container attached to a sandbox via `SandboxSpec.sidecars`, sharing a placement group or network bridge to handle logging, telemetry, or auxiliary services [fern/versions/latest/pages/about/concepts/key-terminology.mdx:64]().
- **Network Rule**: Security policies (`NetworkRule`) enforcing egress/ingress restrictions, such as allowlist-based routing inside sandboxes [nemo_gym/sandbox/providers/base.py:73-94]().
- **Shard**: A partitioned subset of tests or evaluation tasks distributed across parallel CI workers or Slurm job arrays [.github/workflows/unit-tests.yml:35-101]().

Sources: [nemo_gym/sandbox/api.py:1-60](), [nemo_gym/sandbox/providers/base.py:73-94](), [nemo_gym/sandbox/providers/opensandbox/provider.py:1-125](), [.github/workflows/unit-tests.yml:35-101]()

---

## 3. Rollouts, Verification, and Training Signals

Rollouts represent the data artifacts captured during agent-environment interactions, serving as inputs for reinforcement learning and evaluation.

### Data & Verification Concepts

- **Rollout / Trajectory**: The complete recorded trace of an agent interaction, including input prompts, step-by-step reasoning, tool invocations, and verification rewards [fern/versions/latest/pages/about/concepts/key-terminology.mdx:49]().
- **Reward**: A scalar value (typically between `0.0` and `1.0`) quantifying task success, used for evaluation metrics and RL policy optimization [fern/versions/latest/pages/about/concepts/key-terminology.mdx:63]().
- **Reinforcement Learning from Verifiable Reward (RLVR)**: Training paradigms where rewards are computed automatically via programmatic verifiers or test suites rather than human annotation [README.md:11-19]().
- **Run Manifest**: A persistent file (`RunManifest`) tracking the exact digest, configuration identity, and completion status of evaluation runs to enable resume-in-place workflows [nemo_gym/rollouts/rollout_recovery.py:167-182]().
- **Failure Sidecar**: A companion JSONL file (`_failures.jsonl`) recording failed or truncated rollout attempts, ensuring crash recovery without corrupting primary logs [nemo_gym/rollouts/rollout_collection.py:69-126]().
- **Rollout Verdict**: Final evaluation outcome records (`rollout_verdicts.jsonl`) summarizing whether individual task rollouts passed or failed validation checks [nemo_gym/cli/eval.py:42-43]().
- **Token Capture**: The subsystem (`nemo_gym/models/token_capture/`) that records prompt token IDs, generation token IDs, and log probabilities for on-policy RL training [tests/unit_tests/rollouts/test_rollout_collection.py:94-106]().
- **Observation Bundle**: Structured observations (`SandboxObservation`, `NG_AGENT_OBSERVATIONS_KEY`) passed back to the agent after tool execution or environment interaction [tests/unit_tests/rollouts/test_rollout_collection.py:115-165]().

Sources: [fern/versions/latest/pages/about/concepts/key-terminology.mdx:49-63](), [nemo_gym/rollouts/rollout_collection.py:69-126](), [nemo_gym/rollouts/rollout_recovery.py:167-182](), [nemo_gym/cli/eval.py:42-43](), [tests/unit_tests/rollouts/test_rollout_collection.py:94-165]()

---

## 4. Scaling, Serving, and Advanced Infrastructures

Advanced production and scaling mechanisms govern high-concurrency evaluation, model serving optimizations, and safety controls.

### Infrastructure & Pipeline Terms

- **Turn Priority**: Scheduling or priority handling for multi-turn agent interactions and model requests under high-load conditions.
- **Prefill-Decode (PD) Disaggregation**: Architectural separation of model inference workloads into dedicated prefill (prompt processing) and decode (token generation) worker pools for optimal GPU utilization [README.md:56-62]().
- **Mooncake**: High-performance KV-cache transfer and storage infrastructure integrated with vLLM/Megatron serving backends for accelerated rollout generation [README.md:56-62]().
- **Guardwords**: Automated safety filters and content restriction mechanisms checked during CI/CD pipelines to prevent policy violations [README.md:75-76]().
- **Harness Conformance**: Automated compliance test suites (`scripts/harness_conformance/`) verifying that external agent harnesses correctly implement required NeMo Gym protocols [fern/versions/latest/pages/about/concepts/key-terminology.mdx:49]().
- **Agent Training Interchange Format (ATIF)**: Standardized artifact export format (`nemo_gym/artifacts/exporters/`) for packaging rollout evidence and metrics for downstream training platforms [README.md:48-50]().
- **Switchyard**: Intelligent routing and fallback layer (`switchyard`) managing model provider selection, retry policies, and session affinity across heterogeneous inference endpoints [README.md:67-74]().

Sources: [README.md:48-74](), [fern/versions/latest/pages/about/concepts/key-terminology.mdx:49]()
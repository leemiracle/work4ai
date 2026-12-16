<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 14 Troubleshooting · fetched 2026-12-07 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/add-benchmark/SKILL.md](.agents/skills/add-benchmark/SKILL.md)
- [.agents/skills/pr-review/SKILL.md](.agents/skills/pr-review/SKILL.md)
- [.github/autobot/review-config.yml](.github/autobot/review-config.yml)
- [.github/workflows/claude-review.yml](.github/workflows/claude-review.yml)
- [.github/workflows/close-inactive-issue-pr.yml](.github/workflows/close-inactive-issue-pr.yml)
- [benchmarks/librispeech_pc/manifest.yaml](benchmarks/librispeech_pc/manifest.yaml)
- [fern/versions/latest/pages/contribute/environments/adding-a-benchmark.mdx](fern/versions/latest/pages/contribute/environments/adding-a-benchmark.mdx)
- [fern/versions/latest/pages/contribute/environments/new-environment.mdx](fern/versions/latest/pages/contribute/environments/new-environment.mdx)
- [fern/versions/latest/pages/reference/configuration.mdx](fern/versions/latest/pages/reference/configuration.mdx)
- [fern/versions/latest/pages/troubleshooting/configuration.mdx](fern/versions/latest/pages/troubleshooting/configuration.mdx)
- [nemo_gym/config/config_types.py](nemo_gym/config/config_types.py)
- [nemo_gym/environment/capabilities_and_domains.yaml](nemo_gym/environment/capabilities_and_domains.yaml)
- [nemo_gym/environment/manifest.py](nemo_gym/environment/manifest.py)
- [nemo_gym/environment/publication.py](nemo_gym/environment/publication.py)
- [nemo_gym/environment/scaffold.py](nemo_gym/environment/scaffold.py)
- [resources_servers/asr_with_pc/configs/asr_with_pc.yaml](resources_servers/asr_with_pc/configs/asr_with_pc.yaml)
- [tests/unit_tests/environment/test_environment_manifest.py](tests/unit_tests/environment/test_environment_manifest.py)
- [tests/unit_tests/environment/test_environment_publication.py](tests/unit_tests/environment/test_environment_publication.py)
- [tests/unit_tests/environment/test_environment_scaffold.py](tests/unit_tests/environment/test_environment_scaffold.py)

</details>



This page provides a high-level overview of common failure modes and diagnostics across configuration, server startup, sandboxing, and evaluation runs in NeMo Gym. NeMo Gym validates configurations before launching servers, initializes isolated virtual environments via `uv`, provisions secure execution sandboxes, and orchestrates multi-turn evaluation episodes. When faults occur, errors are classified into configuration/startup anomalies and runtime/sandbox failures.

For detailed diagnostic guides, see the following child pages:
- [Configuration and Startup Issues](#14.1) — Diagnosing config validation errors, missing server references, port conflicts, dependency/venv failures, and supervisor startup problems.
- [Run and Sandbox Failures](#14.2) — Interpreting failure kinds, model failure observations, unhealthy rollouts, sandbox OOM/lease expiry evidence, stuck harness sessions, and orchestration job failures.

---

## 14.1 Configuration and Startup Issues

Configuration and startup issues encompass errors encountered before or during server initialization (`gym env start` or `gym eval run --no-serve`). NeMo Gym parses YAML configuration files and `env.yaml`, merges them using OmegaConf, and validates the resulting structure against Pydantic models defined in `nemo_gym.config.config_types.py` [nemo_gym/config/config_types.py:1-40](). 

Common failure modes include missing required configuration keys (raising `ConfigMissingValuesError`), invalid server references (raising `ServerRefNotFoundError`), unresolvable `config_paths`, malformed `head_server` declarations, and port binding conflicts [fern/versions/latest/pages/troubleshooting/configuration.mdx:15-146](). Additionally, server startup invokes `uv` to provision isolated virtual environments per server component [fern/versions/latest/pages/reference/configuration.mdx:33-40](). If cache locks time out (`uv_lock_timeout_seconds`) or component roots violate `NEMO_GYM_ALLOWED_COMPONENT_ROOTS`, the supervisor terminates startup and surfaces actionable errors.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ConfigInput["User Configs & env.yaml"]
        ValidationStep["Config Validation"]
        ServerInit["Server Supervisor Startup"]
    end

    subgraph "Code Entity Space"
        Parser["GlobalConfigDictParser"]
        Types["nemo_gym.config.config_types<br/>(ConfigMissingValuesError)"]
        Supervisor["ServerSupervisor"]
        Venv["uv Virtual Environment"]
    end

    ConfigInput --> Parser
    Parser --> Types
    Types -->|"validate schema"| ValidationStep
    ValidationStep -->|"spawn subprocess"| Supervisor
    Supervisor --> Venv

    Types -.->|"Missing keys"| Err1["ConfigMissingValuesError"]
    Types -.->|"Bad reference"| Err2["ServerRefNotFoundError"]
    Supervisor -.->|"Timeout / Port clash"| Err3["Startup Error"]

    Sources: [nemo_gym/config/config_types.py:169-187](), [fern/versions/latest/pages/troubleshooting/configuration.mdx:15-146]()
```

For details, see [Configuration and Startup Issues](#14.1).

**Sources:** [nemo_gym/config/config_types.py:169-187](), [fern/versions/latest/pages/troubleshooting/configuration.mdx:15-146](), [fern/versions/latest/pages/reference/configuration.mdx:33-40]()

---

## 14.2 Run and Sandbox Failures

Once servers are running and evaluation rollouts commence (`gym eval run`), failures may occur during interaction loops, agent harness execution, model inference, or sandbox verification. These runtime anomalies include agent crashes, unhealthy trajectory rollouts, sandbox out-of-memory (OOM) events, lease expirations under `AsyncSandbox`, stuck harness sessions, and downstream orchestration job failures.

Execution environments isolate untrusted code and agent actions within provider-neutral sandboxes [fern/versions/latest/pages/contribute/environments/new-environment.mdx:5-10](). When a sandbox runs out of memory or its lease expires, the environment server captures the exception, records failure kinds and failure reasons, and emits diagnostic sidecars rather than corrupting aggregate metrics.

```mermaid
graph TD
    subgraph "Natural Language Space"
        RunExecution["Episode Rollout Execution"]
        SandboxOps["Sandbox Provisioning & Leases"]
        Verification["Verifier Scoring"]
    end

    subgraph "Code Entity Space"
        RolloutHelper["RolloutCollectionHelper"]
        AsyncSandbox["nemo_gym.sandbox.AsyncSandbox"]
        Verifier["verify() implementation"]
    end

    RunExecution --> RolloutHelper
    RolloutHelper -->|"acquire lease"| AsyncSandbox
    AsyncSandbox -->|"execute action"| Verification

    AsyncSandbox -.->|"OOM / Lease expiry"| ErrSandbox["Sandbox Lease Expiry / OOM"]
    Verifier -.->|"Exception / Mask"| ErrVerify["Failure Kind & Reason"]

    Sources: [.agents/skills/add-benchmark/SKILL.md:120-135](), [fern/versions/latest/pages/contribute/environments/new-environment.mdx:5-10]()
```

For details, see [Run and Sandbox Failures](#14.2).

**Sources:** [.agents/skills/add-benchmark/SKILL.md:120-135](), [fern/versions/latest/pages/contribute/environments/new-environment.mdx:5-10]()

---


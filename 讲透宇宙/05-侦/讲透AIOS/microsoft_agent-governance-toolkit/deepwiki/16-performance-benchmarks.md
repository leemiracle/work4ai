<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 16 Performance Benchmarks · fetched 2026-11-16 -->

# Performance Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-hypervisor/pyproject.toml](agent-governance-python/agent-hypervisor/pyproject.toml)
- [agent-governance-python/agent-mcp-governance/pyproject.toml](agent-governance-python/agent-mcp-governance/pyproject.toml)
- [agent-governance-python/agent-mesh/pyproject.toml](agent-governance-python/agent-mesh/pyproject.toml)
- [agent-governance-python/agent-os/pyproject.toml](agent-governance-python/agent-os/pyproject.toml)
- [agent-governance-python/agent-primitives/pyproject.toml](agent-governance-python/agent-primitives/pyproject.toml)
- [agent-governance-python/agent-rag-governance/pyproject.toml](agent-governance-python/agent-rag-governance/pyproject.toml)
- [agent-governance-python/agent-sre/pyproject.toml](agent-governance-python/agent-sre/pyproject.toml)
- [policy-engine/Cargo.lock](policy-engine/Cargo.lock)
- [policy-engine/sdk/python/Cargo.toml](policy-engine/sdk/python/Cargo.toml)
- [policy-engine/sdk/python/build.rs](policy-engine/sdk/python/build.rs)

</details>



The Agent Governance Toolkit (AGT) is engineered for high-throughput, low-latency environments where governance checks must not become the bottleneck for agentic workflows. Performance testing focuses on the overhead added to the "hot path" of agent execution: policy evaluation, kernel interception, framework adapters, and audit logging.

## Executive Summary

The primary design goal is to ensure that governance enforcement is 1,000–10,000× faster than a typical LLM API round-trip (which ranges from 200ms to 2000ms). Benchmarks confirm that policy enforcement adds **< 0.1 ms** per action.

| Metric | Performance | Throughput |
| :--- | :--- | :--- |
| **Policy Evaluation (10 Rules)** | **0.012 ms** (p50) | ~76K ops/sec |
| **Kernel Enforcement (Allow)** | **0.103 ms** (p50) | ~9.7K ops/sec |
| **Concurrent Throughput (1k Agents)** | **~47K ops/sec** | Sustained Scaling |
| **Audit Write Overhead** | **~2 µs** | ~285K ops/sec |
| **Circuit Breaker Check** | **0.0005 ms** | ~1.83M ops/sec |
| **Adapter Overhead (e.g., OpenAI)** | **0.005 ms** | ~166K ops/sec |
| **Prompt Defense Scan (Static)** | **< 5 ms** | Deterministic Regex |

**Bottom Line:** Governance overhead is invisible to end users, representing a negligible fraction of end-to-end latency in LLM workflows.

Sources: [agent-governance-python/agent-mesh/pyproject.toml:104-109](), [agent-governance-python/agent-os/pyproject.toml:114-116]()

---

## 1. Policy Evaluation Latency

The policy engine, specifically the evaluation path within the Agent Control Specification (ACS) and the `PolicyEvaluator`, is the core enforcement path. Latency scales linearly with rule count, but even complex policies maintain sub-millisecond p99 latency.

| Benchmark | ops/sec | p50 (ms) | p95 (ms) |
| :--- | :---: | :---: | :---: |
| Single rule evaluation | 84,489 | 0.011 | 0.014 |
| 10-rule policy | 76,406 | 0.012 | 0.017 |
| 100-rule policy | 32,025 | 0.030 | 0.039 |

**Implementation Detail:** The evaluation logic is designed to be stateless and deterministic. ACS leverages Rust for high-performance evaluation, with bindings for Python (`agent_control_specification_py`), Node.js (`agent-control-specification-node`), and .NET [policy-engine/Cargo.lock:12-13](), [policy-engine/Cargo.lock:90-91]().

### Policy Evaluation Hot Path
The following diagram maps the performance-critical path from the framework adapter to the policy engine entities.

"Policy Evaluation Hot Path"
```mermaid
graph TD
    subgraph "Framework_Space"
        A["FrameworkAdapter"] -- "pre_execute()" --> B["GovernancePolicy"]
    end

    subgraph "Core_Policy_Engine"
        B -- "evaluate()" --> C["PolicyEvaluator"]
        C -- "Dispatch" --> D["PolicyConfig"]
    end

    subgraph "Code_Entities"
        PE_Class["agent_control_specification_core::PolicyEngine"]
        PC_Enum["agent_control_specification_core::PolicyDecision"]
        M_Struct["agent_control_specification_core::Manifest"]
        NR_Client["agent_control_specification_py::NativeRuntimeClient"]
    end

    C --- PE_Class
    D --- PC_Enum
    B --- M_Struct
    A --- NR_Client
```
Sources: [policy-engine/sdk/python/Cargo.toml:1-15](), [policy-engine/Cargo.lock:43-45]()

---

## 2. Kernel Throughput and Scaling

The kernel execution path includes policy evaluation, audit logging, and context management. Throughput is stable at ~47K ops/sec even when scaling to 1,000 concurrent agents.

| Concurrency | Total ops | Wall time (s) | ops/sec |
| :--- | :---: | :---: | :---: |
| 50 agents | 10,000 | 0.216 | 46,329 |
| 500 agents | 50,000 | 1.085 | 46,089 |
| **1,000 agents** | **100,000** | **2.124** | **47,085** |

The `agent_os_kernel` package maintains high performance by minimizing transitive dependencies and using optimized libraries like `pynacl` and `cryptography` for identity verification [agent-governance-python/agent-os/pyproject.toml:53-54]().

Sources: [agent-governance-python/agent-os/pyproject.toml:5-14](), [agent-governance-python/agent-os/pyproject.toml:35-57]()

---

## 3. Agent SRE and Observability

Reliability engineering operations, including fault injection and SLO tracking, are designed to run alongside every agent action with minimal overhead.

| Operation | Component | p50 (µs) | p99 (µs) |
| :--- | :--- | :---: | :---: |
| SLI Recording | `SLO` / `ObjectiveEvaluation` | 2.40 | 11.10 |
| Circuit Breaker Check | `CircuitBreaker` | 0.50 | 1.00 |
| Chaos Injection | `ChaosExperiment` | 1.20 | 6.60 |

The `agent_sre` package utilizes `opentelemetry-sdk` for efficient telemetry export, ensuring that observability does not significantly impact agent latency [agent-governance-python/agent-sre/pyproject.toml:41-43]().

"SRE and Observability Data Flow"
```mermaid
graph TD
    subgraph "SRE_Runtime"
        A["AgentAction"] -- "record_task()" --> B["SloEngine"]
        A -- "check()" --> C["CircuitBreaker"]
        A -- "inject()" --> D["ChaosExperiment"]
    end

    subgraph "Code_Entities"
        SLO_Class["agent_sre::SloEngine"]
        CB_Class["agent_sre::CircuitBreaker"]
        EB_Class["agent_sre::ErrorBudgetTracker"]
        OTEL_Exp["opentelemetry_exporter_otlp_proto_grpc"]
    end

    B --- SLO_Class
    C --- CB_Class
    B --- EB_Class
    B --- OTEL_Exp
```
Sources: [agent-governance-python/agent-sre/pyproject.toml:32-46](), [policy-engine/Cargo.lock:81-83]()

---

## 4. Benchmark Suite

The toolkit includes a dedicated suite of benchmarking scripts for regression testing and performance validation.

### Available Benchmarks
- **bench_policy**: Measures `PolicyEngine` latency and manifest load times using the `criterion` crate in Rust [policy-engine/Cargo.lock:48-48]().
- **bench_kernel**: Measures kernel throughput and concurrency scaling.
- **bench_audit**: Measures `AuditLogger` write and hash-chain performance.
- **bench_chaos**: Measures fault injection and SRE primitive overhead.
- **injection_benchmark**: Measures the efficacy and overhead of prompt injection detection using a 280-row synthetic corpus.
- **AgentDojo ACS Benchmark**: A harness for measuring ACS behavior on banking agent tasks, validating the impact of policies on agent success rates.

### Prompt Injection Evaluation Fixture
The toolkit includes a standalone prompt-injection evaluation fixture. This fixture provides a reproducible corpus and harness for inspecting prompt-injection detectors on labeled synthetic examples.

#### Optional Embedding Evidence Signal
An **optional, default-off** embedding evidence signal is available for retrieval-time access control and injection detection.
- **Dependency**: The Python implementation requires the `embedding` extra, providing `fastembed` [agent-governance-python/agent-os/pyproject.toml:61-63]().
- **Role**: It acts as an evidence signal only, providing a nearest-neighbor margin based on cosine similarity without blocking execution directly.

"Prompt Defense Evaluation Flow"
```mermaid
graph TD
    A["System Prompt"] -- "evaluate()" --> B["PromptInjectionDetector"]
    B -- "Match Regex/Canary" --> C["DefenseRule"]
    B -- "Embedding Check" --> D["FastEmbedSignal"]
    C -- "Check Threshold" --> E["Finding"]
    E -- "Aggregate" --> F["Report"]

    subgraph "Code_Entities"
        PID_Class["agent_control_specification_core::PromptInjectionDetector"]
        FE_Extra["agent_os_kernel[embedding]"]
        RAG_Gov["agent-rag-governance::RAGGovernor"]
    end

    B --- PID_Class
    D --- FE_Extra
    F --- RAG_Gov
```
Sources: [agent-governance-python/agent-os/pyproject.toml:61-63](), [agent-governance-python/agent-rag-governance/pyproject.toml:34-36](), [policy-engine/Cargo.lock:43-57]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/OpenShell · page 10 Advanced Features and Examples · fetched 2026-11-19 -->

# Advanced Features and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/rust/tests/upload_create.rs](e2e/rust/tests/upload_create.rs)
- [examples/multi-agent-notepad/.gitignore](examples/multi-agent-notepad/.gitignore)
- [examples/multi-agent-notepad/README.md](examples/multi-agent-notepad/README.md)
- [examples/multi-agent-notepad/demo.sh](examples/multi-agent-notepad/demo.sh)
- [examples/multi-agent-notepad/policy.template.yaml](examples/multi-agent-notepad/policy.template.yaml)
- [examples/multi-agent-notepad/prompts/synthesis.md](examples/multi-agent-notepad/prompts/synthesis.md)
- [examples/multi-agent-notepad/prompts/worker.md](examples/multi-agent-notepad/prompts/worker.md)
- [examples/multi-agent-notepad/runner.sh](examples/multi-agent-notepad/runner.sh)

</details>



This page serves as a high-level overview of OpenShell's advanced capabilities, specialized runtime configurations, and the `examples/` catalog. These features extend basic sandbox creation and policy enforcement to support transparent LLM inference routing, bidirectional file synchronization, hardware acceleration, bring-your-own-container (BYOC) images, cloud provider integrations, and manifest-driven agent orchestrations.

For detailed technical documentation, refer to the child pages:
- [Inference Routing (inference.local)](#10.1)
- [File Sync, Port Forwarding and Services](#10.2)
- [GPU Support](#10.3)
- [Custom and Community Sandbox Images](#10.4)
- [Examples and Tutorials](#10.5)
- [Cloud Provider Integrations](#10.6)
- [Agent Launcher System (scripts/agents)](#10.7)

---

## Overview of Advanced Capabilities

OpenShell organizes its advanced runtime extensions into distinct subsystems that handle interception, state synchronization, hardware acceleration, and declarative provisioning.

Title: OpenShell Advanced Features Architecture
```mermaid
graph TD
    subgraph "Natural Language Space: User & Agents"
        User["UserOrAgentRequest"]
        Prompt["PromptAndTaskDefinition"]
    end

    subgraph "Code Entity Space: Gateway & Runtime"
        CLI["openshell CLI"] --> Gateway["openshell-gateway Server"]
        Gateway --> Router["openshell-router gRPC"]
        Gateway --> Driver["ComputeDriverInterface"]
    end

    subgraph "Advanced Subsystems"
        Router --> Inf["Inference Routing (inference.local)"]
        Driver --> GPU["GPU Acceleration (NVIDIA Container Toolkit/CDI)"]
        Driver --> Sync["File Sync & Tar-Over-SSH Upload/Download"]
        Gateway --> Prov["Provider Registry & Credentials (providers/)"]
        Gateway --> Ex["Examples Catalog (examples/)"]
    end

    User --> CLI
    Prompt --> Ex
```
Sources: [examples/multi-agent-notepad/demo.sh:141-156](), [e2e/rust/tests/upload_create.rs:24-50]()

---

## 10.1 Inference Routing (inference.local)

OpenShell provides transparent inference interception for LLM workloads. Sandboxed applications communicate with LLM providers using the internal hostname `inference.local`, avoiding direct exposure of API keys or authentication tokens inside the container filesystem.

For full implementation details, protocol detection, privacy routing, and credential injection, see [Inference Routing (inference.local)](#10.1).

Title: Inference Interception and Routing Flow
```mermaid
sequenceDiagram
    participant Agent as "SandboxProcess (/usr/bin/codex)"
    participant Supervisor as "openshell-supervisor (L7 Interceptor)"
    participant Router as "openshell-router (Backend Dispatch)"
    participant Provider as "ProviderStore (Credential Store)"

    Agent->>Supervisor: "HTTPS POST inference.local/v1/chat/completions"
    Supervisor->>Supervisor: "detect_inference_pattern()"
    Supervisor->>Router: "proxy_with_candidates(ResolvedRoute)"
    Router->>Provider: "resolve_credential_placeholder()"
    Provider-->>Router: "Inject API Token / SigV4"
    Router->>Remote: "Dispatch Upstream Request"
    Remote-->>Agent: "Streaming Response"
```
Sources: [examples/multi-agent-notepad/runner.sh:180-189]()

---

## 10.2 File Sync, Port Forwarding and Services

OpenShell provides robust mechanisms for managing sandbox files and network services, supporting bidirectional file movement, automatic workspace synchronization, and TCP port forwarding.

For complete documentation on tar-over-SSH workflows, `--sync` flags, and service exposure, see [File Sync, Port Forwarding and Services](#10.2).

Title: File Upload and Synchronization Mapping
```mermaid
graph LR
    subgraph "Host Environment"
        LocalDir["LocalPath (/project)"]
        CLI["openshell sandbox create --upload"]
    end

    subgraph "Transport & Sandbox Boundary"
        CLI --> Tar["Tar-Over-SSH Stream"]
        Tar --> Supervisor["openshell-supervisor"]
    end

    subgraph "Sandbox Container Filesystem"
        Supervisor --> RemoteDir["RemotePath (/sandbox/data)"]
    end
```
Sources: [e2e/rust/tests/upload_create.rs:24-50]()

---

## 10.3 GPU Support

GPU-enabled sandboxes allow AI agents to execute hardware-accelerated workloads such as local model inference and tensor computations. OpenShell integrates with the NVIDIA Container Toolkit, Container Device Interface (CDI), and RuntimeClass mechanisms.

For detailed information on VFIO passthrough, device selection, and end-to-end GPU validation, see [GPU Support](#10.3).

Sources: [examples/multi-agent-notepad/demo.sh:158-165]()

---

## 10.4 Custom and Community Sandbox Images

OpenShell supports Bring Your Own Container (BYOC) workflows, allowing users to execute sandboxes using custom OCI images from any compatible registry via the `--from` flag.

For details on image resolution, security hardening, and E2E coverage, see [Custom and Community Sandbox Images](#10.4).

Sources: [examples/multi-agent-notepad/demo.sh:162-165]()

---

## 10.5 Examples and Tutorials

The `examples/` directory contains reference implementations demonstrating complex multi-agent workflows, policy management, and sandbox orchestration. A primary reference implementation is the **Multi-Agent Shared Notepad Demo** (`examples/multi-agent-notepad/`), which coordinates multiple parallel coding agents using a GitHub repository as durable shared memory [examples/multi-agent-notepad/README.md:6-7]().

Title: Multi-Agent Shared Notepad Architecture
```mermaid
graph TD
    subgraph "Natural Language Space: Agent Tasks"
        WorkerPrompt["prompts/worker.md"] --> WorkerAgent["Worker Agent Sandbox"]
        SynthPrompt["prompts/synthesis.md"] --> SynthAgent["Synthesis Agent Sandbox"]
    end

    subgraph "Code Entity Space: Integration & Storage"
        WorkerAgent --> RunnerScript["runner.sh (worker() / put_contents())"]
        SynthAgent --> RunnerScript
        RunnerScript --> GitHubAPI["GitHub REST API (/repos/OWNER/REPO/contents/runs/)"]
    end

    subgraph "Policy & Providers"
        PolicyTemplate["policy.template.yaml"] --> NetPolicy["Network Policy Enforcement"]
        ProvCreate["demo.sh (create_providers())"] --> TokenStore["Provider OAuth Store"]
    end
```

For a complete catalog of policy quickstarts, jupyter sandboxes, local inference demos, and CTF tutorials, see [Examples and Tutorials](#10.5).

Sources: [examples/multi-agent-notepad/demo.sh:1-165](), [examples/multi-agent-notepad/README.md:1-170](), [examples/multi-agent-notepad/runner.sh:1-212](), [examples/multi-agent-notepad/policy.template.yaml:1-67]()

---

## 10.6 Cloud Provider Integrations

OpenShell provides native integration with cloud services, supporting AWS Signature Version 4 (SigV4) for Bedrock and S3, Google Cloud credential injection and metadata forwarding, and Vertex AI routing. Providers are centrally defined using the declarative YAML registry under `providers/`.

For configuration schemas and credential refresh workflows, see [Cloud Provider Integrations](#10.6).

Sources: [examples/multi-agent-notepad/demo.sh:141-156]()

---

## 10.7 Agent Launcher System (scripts/agents)

The manifest-driven agent launcher system simplifies the orchestration of complex AI agent runs. It combines declarative `agent.yaml` specifications, shell execution harnesses (`run.sh`), and specialized review agents like the Gator review agent.

For details on manifest schemas, execution modes, and runtime harnesses, see [Agent Launcher System (scripts/agents)](#10.7).

Sources: [examples/multi-agent-notepad/runner.sh:1-22]()

---


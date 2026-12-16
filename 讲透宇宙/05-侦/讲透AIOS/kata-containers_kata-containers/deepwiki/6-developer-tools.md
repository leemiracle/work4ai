<!-- source: DeepWiki mcp.deepwiki.com · repo kata-containers/kata-containers · page 6 Developer Tools · fetched 2026-11-16 -->

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docs/Licensing-strategy.md](docs/Licensing-strategy.md)
- [docs/Unit-Test-Advice.md](docs/Unit-Test-Advice.md)
- [docs/code-pr-advice.md](docs/code-pr-advice.md)
- [docs/how-to/how-to-run-docker-with-kata.md](docs/how-to/how-to-run-docker-with-kata.md)
- [docs/presentations/README.md](docs/presentations/README.md)
- [docs/presentations/unit-testing/README.md](docs/presentations/unit-testing/README.md)
- [docs/presentations/unit-testing/kata-containers-unit-testing.md](docs/presentations/unit-testing/kata-containers-unit-testing.md)
- [src/agent/Makefile](src/agent/Makefile)
- [src/dragonball/Makefile](src/dragonball/Makefile)
- [src/libs/Makefile](src/libs/Makefile)
- [src/tools/agent-ctl/Makefile](src/tools/agent-ctl/Makefile)
- [src/tools/kata-ctl/.gitignore](src/tools/kata-ctl/.gitignore)
- [src/tools/kata-ctl/Makefile](src/tools/kata-ctl/Makefile)
- [src/tools/kata-ctl/README.md](src/tools/kata-ctl/README.md)
- [src/tools/kata-ctl/src/ops/version.rs.in](src/tools/kata-ctl/src/ops/version.rs.in)
- [src/tools/trace-forwarder/Makefile](src/tools/trace-forwarder/Makefile)
- [tools/osbuilder/.gitignore](tools/osbuilder/.gitignore)
- [tools/osbuilder/Makefile](tools/osbuilder/Makefile)
- [tools/osbuilder/dracut/add_libs.sh](tools/osbuilder/dracut/add_libs.sh)
- [tools/packaging/.gitignore](tools/packaging/.gitignore)
- [utils.mk](utils.mk)

</details>



The Kata Containers repository includes a suite of developer-facing tools designed to inspect the runtime environment, exercise the guest agent API, and generate security policies for confidential computing. These tools are primarily written in Rust and are located within the `src/tools/` directory.

### Tooling Overview

The developer tools bridge the gap between the host infrastructure and the guest VM environment. They facilitate debugging, performance monitoring, and security configuration.

| Tool | Primary Purpose | Key Components |
| :--- | :--- | :--- |
| `kata-ctl` | System diagnostics and sandbox operations | `check.rs`, `env_ops.rs`, `volume_ops.rs` |
| `agent-ctl` | Direct interaction with `kata-agent` gRPC/ttrpc | `client.rs`, `ttrpc` |
| `genpolicy` | OPA policy generation for Confidential Containers | `rules.rego`, `policy.rs`, `yaml.rs` |
| `trace-forwarder` | OpenTelemetry tracing for guest components | `Makefile` |
| `log-parser` | Aid in analyzing logs from the Kata runtime | `kata-log-parser` |

#### Code Entity Map: Tooling Distribution
This diagram shows how the developer tools relate to the core Kata components and where their logic resides.

```mermaid
graph TD
    subgraph "Host Space"
        KCTL["kata-ctl (src/tools/kata-ctl)"]
        GPOL["genpolicy (src/tools/genpolicy)"]
        ACTL["agent-ctl (src/tools/agent-ctl)"]
        TF["trace-forwarder (src/tools/trace-forwarder)"]
        LP["log-parser (src/tools/log-parser)"]
    end

    subgraph "Guest VM"
        AGENT["kata-agent (src/agent)"]
        POLICY["OPA Engine (agent-policy feature)"]
    end

    KCTL -- "inspects" --> HOST_OS["Host Kernel/CPU"]
    ACTL -- "ttrpc/vsock" --> AGENT
    GPOL -- "generates" --> REGO["rules.rego"]
    REGO -- "embedded in" --> POLICY
    GPOL -- "pulls" --> REGISTRY["Container Registry"]
    TF -- "forwards traces from" --> AGENT
    LP -- "parses logs from" --> AGENT

    style KCTL stroke-dasharray: 5 5
    style GPOL stroke-dasharray: 5 5
    style ACTL stroke-dasharray: 5 5
    style TF stroke-dasharray: 5 5
    style LP stroke-dasharray: 5 5
```
Sources: [Makefile:18-22](), [src/agent/Makefile:36-42](), [src/tools/kata-ctl/Makefile:10](), [src/tools/agent-ctl/Makefile:12]()

---

### kata-ctl
`kata-ctl` is the primary CLI utility for managing and inspecting the Kata Containers environment. It provides subcommands for checking host compatibility, retrieving environment information, and performing operations on active sandboxes. The tool is implemented in Rust and its build process is defined in its dedicated Makefile [src/tools/kata-ctl/Makefile]().

*   **System Checks**: Validates CPU flags (e.g., VMX/SVM) and KVM usability across different architectures.
*   **Environment Inspection**: Aggregates versioning info, kernel versions, and distribution details.
*   **Sandbox Operations**: Supports `exec` into running sandboxes and volume management.

For details, see [kata-ctl](#6.1).

**Key Entities:**
*   `check_cpu_flags`: Validates required hardware features [src/tools/kata-ctl/src/check.rs:78-85]().
*   `check_kvm_is_usable_generic`: Validates `/dev/kvm` access and API version [src/tools/kata-ctl/src/check.rs:105-160]().
*   `KATA_CTL_VERSION`: Environment variable used to embed version information into the binary [src/tools/kata-ctl/Makefile:22]().

Sources: [src/tools/kata-ctl/src/check.rs:1-160](), [src/tools/kata-ctl/src/ops/version.rs.in:1-10](), [src/tools/kata-ctl/Makefile:1-74]()

---

### agent-ctl and Tracing Tools
`agent-ctl` allows developers to bypass the standard container runtime (CRI) and send requests directly to the `kata-agent` running inside the guest VM. This is essential for testing new agent APIs or debugging low-level communication issues over `vsock`. The `trace-forwarder` and `log-parser` tools complement `agent-ctl` by providing mechanisms for observability.

*   **API Exercising**: Supports sending gRPC/ttrpc messages defined in the Kata protocols.
*   **Tracing**: The `trace-forwarder` tool is included to collect OpenTelemetry data from the guest and forward it to host-based collectors.
*   **Metrics**: The repository also includes tools for exporting vsock-based metrics, such as `vsock-exporter`.

For details, see [agent-ctl and Tracing Tools](#6.2).

**Key Entities:**
*   `ttrpc`: The transport protocol used for agent communication [src/tools/agent-ctl/Makefile:12]().
*   `kata-agent-ctl`: The binary name for the agent controller [src/tools/agent-ctl/Makefile:12]().
*   `trace-forwarder`: A tool listed in the main Makefile [Makefile:20]().

Sources: [src/tools/agent-ctl/Makefile:1-34](), [Makefile:18-21]()

---

### genpolicy Tool
`genpolicy` is a specialized tool for Confidential Containers (CoCo). It automates the creation of Open Policy Agent (OPA) policies by analyzing Kubernetes YAML resources and container images. The `AGENT_POLICY` feature in the `kata-agent` Makefile [src/agent/Makefile:36-42]() indicates the agent's capability to enforce these policies.

*   **Resource Analysis**: Parses `Pod`, `Deployment`, `DaemonSet`, and other K8s types to determine required permissions.
*   **Image Inspection**: Pulls container manifests from registries to extract `User`, `Env`, and `WorkingDir` metadata.
*   **Rego Generation**: Produces a `rules.rego` file that the `kata-agent` uses to enforce security boundaries at runtime.

For details, see [genpolicy Tool](#6.3).

#### Logic Flow: Policy Generation
This diagram maps the `genpolicy` internal logic to the code structures used to process Kubernetes resources.

```mermaid
graph LR
    subgraph "Input Processing"
        YAML["YAML File"] --> YP["yaml::new_k8s_resource"]
        YP --> K8S["Trait: K8sResource"]
    end

    subgraph "Metadata Retrieval"
        K8S --> REG["registry::Container::new"]
        REG -- "fetch" --> OCI["OCI Registry"]
    end

    subgraph "Policy Assembly"
        K8S --> PD["struct PolicyData"]
        REG --> PD
        REGO_BASE["rules.rego"] --> PD
    end

    PD --> OUTPUT["Final Policy (ConfigMap/Annotation)"]

    linkStyle 0,1,2,3,4,5,6,7 stroke-width:2px;
```
Sources: [src/tools/genpolicy/src/yaml.rs:136-218](), [src/tools/genpolicy/src/registry.rs:128-155](), [src/tools/genpolicy/src/policy.rs:49-67]()

**Key Entities:**
*   `K8sResource`: A trait implemented by types like `Pod`, `Deployment`, and `Job` [src/tools/genpolicy/src/yaml.rs:46-113]().
*   `AgentPolicy`: The central structure holding resources, config maps, and Rego rules [src/tools/genpolicy/src/policy.rs:31-47]().
*   `rules.rego`: The default OPA policy definitions [src/tools/genpolicy/rules.rego:1-60]().
*   `AGENT_POLICY`: Makefile variable to enable the policy feature in the agent [src/agent/Makefile:36-42]().

Sources: [src/tools/genpolicy/src/policy.rs:1-100](), [src/tools/genpolicy/src/yaml.rs:1-200](), [src/tools/genpolicy/rules.rego:1-100](), [src/agent/Makefile:36-42]()

---


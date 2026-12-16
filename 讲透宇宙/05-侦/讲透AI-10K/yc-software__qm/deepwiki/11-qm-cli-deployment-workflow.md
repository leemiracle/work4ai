<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 11 QM CLI & Deployment Workflow · fetched 2026-11-19 -->

# QM CLI & Deployment Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-cli.yml](.github/workflows/publish-cli.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [cli/README.md](cli/README.md)
- [test/release-workflows.test.ts](test/release-workflows.test.ts)

</details>



The QM CLI (`@yc-software/qm`) is the control-plane tool responsible for managing the lifecycle of a QM deployment [cli/README.md:1-31](). It enforces a strict **deployment directory contract**, ensuring that infrastructure, configuration, and agent capabilities (skills and tools) are versioned together and portable across different cloud providers [cli/README.md:3-6]().

The CLI bridges the **Natural Language Space** (where an agent or operator requests a deployment update) and the **Code Entity Space** (where Terraform modules are rendered, container images are pinned, and secrets are provisioned) [cli/README.md:8-19]().

Sources: [cli/README.md:1-34]()

## The Deployment Directory Contract

A QM deployment is defined by a specific directory structure. This directory is typically a standalone Git repository that pins the CLI version and contains all necessary configuration to reproduce the environment [cli/README.md:3-6]().

### Directory Schema
A standard deployment directory includes:
- `qm.config.jsonc`: The normative, non-secret configuration file [cli/README.md:38-38]().
- `package.json`: Pins the `@yc-software/qm` package version to ensure deterministic execution [cli/README.md:57-59]().
- `infra/`: Contains provider-specific infrastructure code (e.g., Terraform for AWS) [cli/README.md:53-53]().
- `sandbox/`: Definitions for agent tools and skills [cli/README.md:47-51]().
- `deployment.md`: An agent-consumable runbook for managing the deployment [cli/README.md:41-41]().

### Workflow Overview
The typical operator workflow involves initializing the directory, configuring secrets, and then using `up` to synchronize the state to the cloud [cli/README.md:8-19]().

```mermaid
graph TD
    subgraph "Local Environment"
        A["qm init"] --> B["qm setup / .env"]
        B --> C["qm check"]
        C --> D["qm plan"]
    end

    subgraph "Cloud Provider (AWS/Fly/Docker)"
        D --> E["qm up"]
        E --> F["Running Services (Core, UI, etc.)"]
        F --> G["qm status / logs"]
    end

    subgraph "Agent Interaction"
        H["Agent Skill: deploy-qm"] -- "triggers" --> D
    end
    
    Sources: [cli/README.md:8-19]()
```

Sources: [cli/README.md:35-83]()

## CLI Architecture & Command Registry

The CLI is a zero-dependency Node.js application that shells out to external tools such as Docker, Flyctl, the AWS CLI, and Git [cli/README.md:120-123](). 

### Core Commands
The CLI exposes a robust command registry ranging from local validation (`check`, `doctor`) to cloud orchestration (`up`, `down`, `rollback`) [cli/README.md:89-110]().

| Command | Purpose |
| :--- | :--- |
| `init` | Scaffolds a new deployment directory for a specific target [cli/README.md:92-92]() |
| `check` | Validates `qm.config.jsonc`, tools, and skills without network access [cli/README.md:63-63]() |
| `infra` | Manages provider-specific infrastructure rendering and builds [cli/README.md:95-95]() |
| `up` | Builds images and applies the deployment configuration to the target cloud provider [cli/README.md:64-64]() |
| `sandbox` | Validates and builds the agent execution environment [cli/README.md:108-108]() |

### Contract Export
The CLI provides a programmatic export via `@yc-software/qm/contract` [cli/README.md:136-140](). This allows other tools or CI suites to parse `qm.config.jsonc` and validate conformance against the schema version [cli/README.md:136-144]().

Sources: [cli/README.md:89-123](), [.github/workflows/publish-cli.yml:1-30]()

## From Natural Language to Deployment Code

The deployment workflow bridges high-level organizational requirements with concrete code entities and cloud infrastructure resources [cli/README.md:3-6]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["'Deploy QM to AWS for ACME org'"]
        Skill["Skill: deploy-qm"]
    end

    subgraph "Code Entity Space"
        Config["qm.config.jsonc"]
        Manifest["cli/manifest.json"]
        Provider["backends/registry.ts"]
        TF["infra/terraform.tfvars"]
    end

    User --> Skill
    Skill -- "executes" --> Config
    Config -- "referenced by" --> Provider
    Provider -- "pins digests from" --> Manifest
    Provider -- "renders" --> TF
    
    Sources: [cli/README.md:3-6](), [cli/manifest.json:1-10]()
```

Sources: [cli/README.md:1-34](), [cli/manifest.json:1-10]()

## Child Pages

For detailed technical specifications, refer to the following child pages:

- [CLI Commands & Contract](#11.1) — Covers the full command reference (from `init` to `rollback`), the `qm.config.jsonc` schema, and how contract versioning ensures compatibility between the CLI and the deployment directory [cli/README.md:35-144]().
- [Cloud Backends: Docker, Fly.io, AWS & Porter](#11.2) — Details the provider-specific logic, including Fly.io machine management, AWS ECS Fargate task definitions, RDS snapshotting logic during `up` [cli/README.md:66-79](), and the backend registry.
- [Deployment Skill & Reference Guides](#11.3) — Explains how the agent uses the `deploy-qm` skill to manage its own infrastructure, along with reference guides for configuring SMTP/Resend for email and Slack connector settings [cli/README.md:41-46]().

---
**Sources:**
- [cli/README.md:1-146]()
- [.github/workflows/publish-cli.yml:1-30]()
- [cli/manifest.json:1-10]()

---


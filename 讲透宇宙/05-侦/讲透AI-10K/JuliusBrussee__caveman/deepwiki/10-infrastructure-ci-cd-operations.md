<!-- source: DeepWiki mcp.deepwiki.com · repo JuliusBrussee/caveman · page 10 Infrastructure, CI/CD & Operations · fetched 2026-11-19 -->

# Infrastructure, CI/CD & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/agent-conformance.yml](.github/workflows/agent-conformance.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/engine-ci.yml](.github/workflows/engine-ci.yml)
- [.github/workflows/middleware-canary.yml](.github/workflows/middleware-canary.yml)
- [.github/workflows/middleware-conformance.yml](.github/workflows/middleware-conformance.yml)
- [.github/workflows/middleware-python.yml](.github/workflows/middleware-python.yml)
- [.github/workflows/provider-catalog.yml](.github/workflows/provider-catalog.yml)
- [.github/workflows/release-packages.yml](.github/workflows/release-packages.yml)
- [.github/workflows/release-smoke.yml](.github/workflows/release-smoke.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/supply-chain.yml](.github/workflows/supply-chain.yml)

</details>



This page provides an overview of the infrastructure, continuous integration pipelines, deployment manifests, security posture, and operations supporting the `caveman` monorepo. The project relies on a comprehensive suite of GitHub Actions workflows, cross-platform release builders, multi-environment deployments, and strict security controls to maintain reliability across its TypeScript, Python, and Go codebases.

For detailed information, see the respective child pages:
- [CI Workflows & Agent Conformance](#10.1)
- [Deployment & Supabase Backend](#10.2)
- [Security & Privacy](#10.3)
- [Contributing & Documentation Site](#10.4)

---

## 10.1. CI Workflows & Agent Conformance

The `.github/workflows/` directory houses automated pipelines that validate core engine compilation, multi-OS installer logic, framework middleware compatibility, and agent protocol conformance. Workflows such as `ci.yml` [.github/workflows/ci.yml:1-40](), `engine-ci.yml` [.github/workflows/engine-ci.yml:1-30](), and `agent-conformance.yml` [.github/workflows/agent-conformance.yml:1-45]() enforce strict pre-merge gates.

The agent conformance pipeline verifies that all shipped agent profiles match pinned binary probes and track upstream version drift [.github/workflows/agent-conformance.yml:57-110](). Other automated lanes handle OpenSSF Scorecard evaluation [.github/workflows/scorecard.yml:1-20](), CodeQL security analysis [.github/workflows/codeql.yml:1-25](), dependency supply-chain audits [.github/workflows/supply-chain.yml:1-35](), and nightly canary tests for TypeScript and Python framework adapters [.github/workflows/middleware-python.yml:138-150](), [.github/workflows/middleware-canary.yml:1-25]().

Title: "CI Pipeline and Agent Conformance Architecture"
```mermaid
graph TD
    subgraph "Natural Language & Config Source"
        A["agents/agents.json"]
        B["go.mod"]
        C["packages/cli/src/agents.generated.ts"]
    end

    subgraph "CI Workflow Entity Space"
        D["agent-conformance.yml"]
        E["engine-ci.yml"]
        F["ci.yml"]
        G["supply-chain.yml"]
    end

    subgraph "Execution & Validation Targets"
        H["agent-compression-conformance.runtime.mjs"]
        I["go build ./... & go test ./..."]
        J["setup-real.e2e.mjs"]
        K["govulncheck & pip-audit"]
    end

    A --> D
    C --> D
    B --> E
    D -- "Probes Shipped Profiles" --> H
    E -- "Runs Go Engine Tests" --> I
    F -- "Cross-OS First-Run e2e" --> J
    G -- "Scans Vulnerabilities" --> K
```
Sources: [.github/workflows/agent-conformance.yml:1-110](), [.github/workflows/engine-ci.yml:1-31](), [.github/workflows/ci.yml:1-78](), [.github/workflows/supply-chain.yml:1-42]()

For deep dives into workflow triggers, pinned binary probes, drift reporting, release-packages, and middleware canaries, see [CI Workflows & Agent Conformance](#10.1).

---

## 10.2. Deployment & Supabase Backend

Server-side operations, containerized proxy runtimes, and telemetry ingestion functions are managed via the `deploy/` and `supabase/` directories. The repository supplies Docker Compose specifications, high-availability Kubernetes manifests, and AWS ECS configurations to support scalable deployments of the `caveman-proxy` gateway.

The Supabase backend folder contains database migrations and serverless edge functions designed for handling cloud-sync blocks, user session data, and CLI telemetry ingestion under strict consent controls.

Title: "Deployment & Backend Service Topology"
```mermaid
graph LR
    subgraph "Deployment Manifests"
        A["deploy/docker-compose.yml"]
        B["deploy/kubernetes/"]
        C["deploy/aws-ecs/"]
    end

    subgraph "Runtime & Backend Entities"
        D["proxy/cmd/caveman-proxy"]
        E["supabase/migrations/"]
        F["supabase/functions/"]
    end

    A -- "Spawns Container" --> D
    B -- "Orchestrates Pods" --> D
    C -- "Deploys Service" --> D
    E -- "Applies Schema" --> F
    F -- "Ingests Telemetry" --> D
```
Sources: [.github/workflows/engine-ci.yml:51-51](), [proxy/cmd/caveman-proxy]()

For complete details on container orchestration, migration scripts, and edge function configurations, see [Deployment & Supabase Backend](#10.2).

---

## 10.3. Security & Privacy

Security constraints, threat modeling, and telemetry privacy rules are defined in `SECURITY.md` alongside codebase-level protection mechanisms. The architecture implements strict Server-Side Request Forgery (SSRF) guards, sensitive payload redaction routines, and secure home directory Access Control Lists (ACLs) to protect local credentials.

Binary releases are cryptographically signed and verified during automated distribution, ensuring supply-chain integrity from compilation to local installation. Telemetry collection adheres to an explicit consent model, maintaining user privacy posture across all host integrations.

Title: "Security Guard and Redaction Pipeline"
```mermaid
graph TD
    subgraph "Input Vectors"
        A["LLM Prompt / User Input"]
        B["CLI Telemetry Payload"]
    end

    subgraph "Security & Privacy Code Space"
        C["shared/platform (ssrf.go/redact.go)"]
        D["SECURITY.md Threat Model"]
        E["Owned Installs & Secure ACLs"]
    end

    subgraph "Protected Output"
        F["Redacted Secure Request"]
        G["Consent-Gated Telemetry"]
    end

    A --> C
    C --> F
    B --> D
    D --> E
    E --> G
```
Sources: [shared/platform/]()

For comprehensive vulnerability reporting procedures, credential handling specs, and privacy controls, see [Security & Privacy](#10.3).

---

## 10.4. Contributing & Documentation Site

Community contributions are managed via the `CONTRIBUTING.md` guidelines and issue templates, enforcing a strict "Single Source of Truth" editing rule where master prompt definitions and agent templates reside in primary source trees before propagation.

The documentation site (`docs/`) contains technical references, architecture asset charts, and guide materials deployed automatically via GitHub Pages. Automated link checkers and build tests ensure reference integrity across documentation versions.

Title: "Documentation & Contribution Workflow"
```mermaid
graph TD
    subgraph "Authoring Space"
        A["CONTRIBUTING.md"]
        B["docs/ Technical Reference"]
        C["skills/ Source Files"]
    end

    subgraph "Automation & Verification"
        D["GitHub Actions Sync Rules"]
        E["GitHub Pages Deployment"]
        F["Doc Link Verification"]
    end

    A --> C
    C --> D
    D --> B
    B --> F
    F --> E
```
Sources: [CONTRIBUTING.md:1-48]()

For information on the contribution workflow, DCO sign-offs, split-licensing (MIT vs BSL-1.1), and documentation maintenance, see [Contributing & Documentation Site](#10.4).

---


<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 14 Deployment · fetched 2026-11-16 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clusterfuzzlite/build.sh](.clusterfuzzlite/build.sh)
- [.dockerignore](.dockerignore)
- [.gitattributes](.gitattributes)
- [.github/workflows/cflite.yml](.github/workflows/cflite.yml)
- [Dockerfile](Dockerfile)
- [agent-governance-python/agentmesh-integrations/openshell-skill/README.md](agent-governance-python/agentmesh-integrations/openshell-skill/README.md)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/__init__.py](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/__init__.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/cli.py](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/cli.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/skill.py](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/skill.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/tests/test_skill.py](agent-governance-python/agentmesh-integrations/openshell-skill/tests/test_skill.py)
- [docker-compose.yml](docker-compose.yml)
- [docs/compliance/nist-rfi-2026-00206.md](docs/compliance/nist-rfi-2026-00206.md)
- [docs/deployment/README.md](docs/deployment/README.md)
- [docs/deployment/azure-foundry-agent-service.md](docs/deployment/azure-foundry-agent-service.md)
- [docs/deployment/openclaw-sidecar.md](docs/deployment/openclaw-sidecar.md)
- [docs/integrations/openshell.md](docs/integrations/openshell.md)
- [docs/tutorials/34-maf-integration.md](docs/tutorials/34-maf-integration.md)
- [examples/openshell-governed/README.md](examples/openshell-governed/README.md)
- [examples/openshell-governed/demo.py](examples/openshell-governed/demo.py)
- [examples/openshell-governed/policies/sandbox-policy.yaml](examples/openshell-governed/policies/sandbox-policy.yaml)
- [scripts/docker/dev-entrypoint.sh](scripts/docker/dev-entrypoint.sh)
- [scripts/docker/run-tests.sh](scripts/docker/run-tests.sh)

</details>



This page provides a high-level overview of the deployment strategies for the Agent Governance Toolkit. The toolkit is designed to be flexible, supporting cloud-native orchestrators, serverless environments, and managed AI services. It can be deployed as a standalone sidecar to intercept traffic or as in-process middleware for deeper integration.

## Deployment Patterns

The toolkit supports three primary architectural patterns for production deployment [docs/deployment/README.md:48-72]().

| Pattern | Implementation | Use Case |
| :--- | :--- | :--- |
| **Sidecar** | Kubernetes Pod / Container Group | Intercepting tool calls and API traffic for existing agents (e.g., OpenClaw) without code changes [docs/deployment/openclaw-sidecar.md:3-3](). |
| **Middleware** | In-process Library Integration | Native integration with frameworks like Azure AI Foundry or Microsoft Agent Framework (MAF) [docs/tutorials/34-maf-integration.md:113-149](). |
| **Serverless** | Azure Container Apps / AWS Fargate | Scale-to-zero scenarios and simpler operational overhead [docs/deployment/README.md:83-87](). |

### Architecture Mapping: Natural Language to Code Entities

The following diagram maps high-level deployment concepts to the specific code entities and services that implement them.

**Deployment Entity Mapping**
```mermaid
graph TD
    subgraph "Deployment_Scenarios"
        AKS_Sidecar["AKS Sidecar"] --> agentmesh_platform["agentmesh-platform"]
        Foundry_Service["Azure AI Foundry Agent Service"] --> maf_adapter["maf_adapter.py"]
        OpenClaw_Governed["OpenClaw Governed"] --> Governance_Sidecar["Governance Sidecar"]
    end

    subgraph "Code_Entities"
        agentmesh_platform --> AuditLogger["agentmesh.AuditLogger"]
        maf_adapter --> GovernancePolicyMiddleware["GovernancePolicyMiddleware"]
        Governance_Sidecar --> Sidecar_API["FastAPI Sidecar API"]
    end

    subgraph "Infrastructure"
        AuditLogger --> SignedAuditEntry["SignedAuditEntry"]
        GovernancePolicyMiddleware --> PolicyDocument["PolicyDocument"]
        Sidecar_API --> Uvicorn["Uvicorn Server"]
    end
```
Sources: [docs/deployment/README.md:20-43](), [docs/deployment/openclaw-sidecar.md:43-66](), [docs/tutorials/34-maf-integration.md:20-22](), [docs/tutorials/34-maf-integration.md:119-123]()

---

## Azure Deployment Options

The toolkit is optimized for the Azure ecosystem, leveraging Managed Identities and Azure Monitor for secure, observable operations.

### 1. Azure Kubernetes Service (AKS)
This is the recommended path for enterprise production workloads. Governance is typically deployed as a **Sidecar** container within the same Pod as the AI Agent. This allows the governance layer to intercept traffic to enforce policies before they reach external APIs [docs/deployment/openclaw-sidecar.md:43-66]().
*   **Best For:** Multi-agent systems, high availability, and full infrastructure control [docs/deployment/README.md:78-81]().
*   **Audit Logging:** Supports tamper-evident logs via `AuditTrailMiddleware` [docs/tutorials/34-maf-integration.md:122-122]() or the `agentmesh` audit chain.
*   For details, see [Azure Deployment (AKS, Container Apps, Foundry)](#14.1).

### 2. Azure AI Foundry Agent Service
Integrates directly into the Microsoft Agent Framework (MAF) as in-process middleware. It provides governance layers to protect agents within the Foundry ecosystem [docs/tutorials/34-maf-integration.md:24-35]().
*   **Best For:** Teams already using Azure AI Foundry who want zero-sidecar overhead [docs/deployment/README.md:88-92]().
*   **Components:** Includes `GovernancePolicyMiddleware`, `CapabilityGuardMiddleware`, and `AuditTrailMiddleware` [docs/tutorials/34-maf-integration.md:119-123]().
*   For details, see [Azure Deployment (AKS, Container Apps, Foundry)](#14.1).

### 3. Azure Container Apps (ACA)
A serverless approach that supports "scale-to-zero." The toolkit can run as an init container or a sidecar within a Container App environment [docs/deployment/README.md:20-20]().
*   **Best For:** Rapid prototyping and unpredictable workloads [docs/deployment/README.md:83-87]().
*   For details, see [Azure Deployment (AKS, Container Apps, Foundry)](#14.1).

**Cloud Service Interaction**
```mermaid
graph LR
    AI_Agent["AI Agent"] -- "Tool Call" --> Sidecar_Execute["/api/v1/execute"]
    Sidecar_Execute -- "Check Policy" --> GovernancePolicyMiddleware["GovernancePolicyMiddleware"]
    GovernancePolicyMiddleware -- "Log" --> AuditTrailMiddleware["AuditTrailMiddleware"]
    
    subgraph "Azure_Resources"
        GovernancePolicyMiddleware -.-> Azure_Key_Vault["Azure Key Vault"]
        AuditTrailMiddleware -.-> Azure_Monitor["Azure Monitor"]
    end
```
Sources: [docs/deployment/openclaw-sidecar.md:89-101](), [docs/tutorials/34-maf-integration.md:119-130](), [docs/deployment/README.md:67-70]()

---

## Specialized Runtimes

### OpenClaw Sidecar
The toolkit provides a specific configuration for securing **OpenClaw** autonomous agents. The governance sidecar acts as a critical guardrail, enforcing prompt injection detection and governed execution via a dedicated sidecar API [docs/deployment/openclaw-sidecar.md:29-37]().
*   **Deployment:** Usually via Docker Compose for local testing or AKS for production [docs/deployment/openclaw-sidecar.md:79-100]().
*   **Integration:** Requires explicit calls from the agent orchestration layer to the sidecar's `/api/v1/execute` and `/api/v1/detect/injection` endpoints [docs/deployment/openclaw-sidecar.md:103-107]().

### NVIDIA OpenShell Integration
Deploy the toolkit alongside **NVIDIA OpenShell** sandboxes. While OpenShell provides runtime isolation (filesystem, network, syscalls), the toolkit provides identity, trust scoring, and policy decisions [docs/integrations/openshell.md:3-5]().
*   **Interaction:** Governance decides *who can* act via `GovernanceSkill` [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/skill.py:21-25](); OpenShell enforces *where* they can act [docs/integrations/openshell.md:152-159]().

---

## CI/CD and Containerization

The toolkit provides standardized `Dockerfile` and `docker-compose.yml` configurations to ensure consistent environments across dev, test, and production [Dockerfile:1-132]().

*   **Multi-Stage Builds:** The `Dockerfile` uses stages to separate base dependencies, development tools, and testing environments [Dockerfile:6-129]().
*   **Native SDKs:** The build process includes compiling the Rust-based Agent Control Specification (ACS) Python SDK using `maturin` [Dockerfile:98-113]().
*   **Local Development:** `docker-compose.yml` defines `dev`, `test`, and `dashboard` services, ensuring proper UID/GID mapping for host volumes [docker-compose.yml:1-55]().
*   **Fuzzing:** Supply chain security is maintained through weekly batch fuzzing via `ClusterFuzzLite` [.github/workflows/cflite.yml:26-27](), with custom build scripts for the Python governance packages [.clusterfuzzlite/build.sh:16-24]().

---

## Infrastructure and Configuration

### Kubernetes & Helm
Production deployments use Helm to manage the lifecycle of the AgentMesh components.
*   **Images:** Sidecar images are built using `Dockerfile.sidecar` (found in `agent-os/`) and pushed to private registries [docs/deployment/openclaw-sidecar.md:160-168]().
*   **Policies:** Policies are typically loaded from a `ConfigMap` and mounted to the sidecar [docs/deployment/openclaw-sidecar.md:170-179]().
*   For details, see [Kubernetes and Helm Configuration](#14.2).

### Local Development
For local testing, a `docker-compose.yml` is provided for the OpenClaw sidecar, defining the `governance-sidecar` service with built-in health checks [docs/deployment/openclaw-sidecar.md:128-150]().

---

## Related Pages
- [Azure Deployment (AKS, Container Apps, Foundry)](#14.1) — Detailed Azure implementation guides.
- [Kubernetes and Helm Configuration](#14.2) — Helm chart values and operator setup.

Sources: [docs/deployment/README.md:1-92](), [docs/deployment/openclaw-sidecar.md:1-183](), [docs/integrations/openshell.md:1-174](), [docs/tutorials/34-maf-integration.md:1-215](), [Dockerfile:1-132](), [docker-compose.yml:1-55](), [.clusterfuzzlite/build.sh:1-30]()

---


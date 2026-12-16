<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 19 Enterprise · fetched 2026-11-13 -->

# Enterprise

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/enterprise/api/authentication.mdx](docs/enterprise/api/authentication.mdx)
- [docs/enterprise/changelog.mdx](docs/enterprise/changelog.mdx)
- [docs/enterprise/integrations/aws-bedrock.mdx](docs/enterprise/integrations/aws-bedrock.mdx)
- [docs/enterprise/on-premise.mdx](docs/enterprise/on-premise.mdx)
- [packages/cli/src/__tests__/tracking.test.ts](packages/cli/src/__tests__/tracking.test.ts)

</details>



Context7 Enterprise is designed to convert your internal organizational knowledge into high-quality, structured context optimized for LLMs. It enables engineering teams to provide both human developers and autonomous coding agents with accurate, always up-to-date documentation while maintaining strict security and compliance standards.

## High-Level Enterprise Architecture

The Enterprise offering bridges the gap between private infrastructure and the Context7 ecosystem. It encapsulates the core parsing and indexing services within private or restricted environments, allowing organizations to retain full control over their documentation data.

### Code Entities and System Components Mapping

The diagram below maps natural language system names and concepts to specific code entities, container components, and deployment constructs:

```mermaid
graph TD

  subgraph "Public Services"
    D1["context7.com Dashboard (License Validation, Library Claiming)"]
    D2["GitHub Container Registry (ghcr.io)"]
    D3["context7.json (Library Claiming Config)"]
  end

  subgraph "Enterprise Infrastructure"
    E1["Kubernetes StatefulSet or Docker Container"]
    E2["Persistent Volume (/data) — SQLite DB & LanceDB Vectors"]
    E3["Enterprise Docker Image (ghcr.io/context7/enterprise:latest)"]

    subgraph "Running Container"
      C1["SQLite Database\n(config & library metadata)"]
      C2["LanceDB Vector Store\n(local embeddings storage)"]
      C3["MCP Server (/mcp endpoint)"]
      C4["REST API (/api)"]
      C5["Setup Wizard & Web UI (Port 3000)"]
    end
  end

  D1 -- Claims Ownership --> D3
  D1 -- Issues License & Registry Token --> D2
  D2 -- docker login & pull --> E3
  E1 -- Runs --> E3
  E1 -- Mounts Volume --> E2
  E3 -- Reads/Writes --> C1 & C2 & C3 & C4 & C5
  D3 -- Verification --> D1
```

This architecture shows that licensed Enterprise instances run a container or pod from the official image, which manages local storage of parsed docs and vectors. The MCP server and REST APIs are exposed for AI clients to query within the organization's private network. Library ownership and license validation flows connect back to the public Context7 service [docs/enterprise/on-premise.mdx:7-8]().

Sources: [docs/enterprise/on-premise.mdx:7-8]()

---

### Bridging Natural Language to Code Entities — Context7 Enterprise Core

```mermaid
graph LR

  NLP["Natural Language Space"] -->|MCP Protocol| MCP["MCP Server (/mcp)"]
  MCP -->|REST API Calls| API["REST API (/api)"]
  API -->|Reads/Writes| SQL["SQLite DB (config, library metadata)"]
  SQL -->|Supports| LIC["License Management & Validation"]
  API -->|Indexing & Search| VEC["LanceDB Vector Store (local embeddings)"]

  MCP -. "Used By" .-> CLIENT["AI Clients (Cursor, Claude Code, Opencode, etc)"]

  LIC -->|Issues| REG["Registry Tokens (for Docker/K8s images)"]
  REG -->|Authenticate| DOCKER["Docker Images at ghcr.io/context7/enterprise"]

```

This flow clarifies how client requests (natural language or MCP protocol) are served by Context7's internal components running inside the enterprise deployment. Licensing and claiming link the instance to Upstash's public registry and cloud [docs/enterprise/on-premise.mdx:28-30]().

Sources: [docs/enterprise/on-premise.mdx:28-30]()

---

## Enterprise Overview

Context7 Enterprise targets organizations needing enhanced security, compliance, and scale for their documentation context services. It offers features such as SOC 2 compliance, SSO, and unlimited seats.

For detailed information, see [Enterprise Overview](#19.1).

Sources: []()

---

## On-Premise Deployment

Enterprise customers can deploy the entire Context7 parsing, indexing, and querying stack on their own infrastructure. This setup guarantees that all source code, parsed documentation, and vector embeddings remain behind your firewall [docs/enterprise/on-premise.mdx:7-8]().

Key components included:
- Full Context7 parsing and indexing pipeline [docs/enterprise/on-premise.mdx:11-11]().
- Local vector storage (no external vector database dependencies) [docs/enterprise/on-premise.mdx:12-12]().
- Built-in MCP server supporting any MCP-compatible AI client [docs/enterprise/on-premise.mdx:13-13]().
- Web UI management console and REST API compatible with the public Context7 API [docs/enterprise/on-premise.mdx:14-15]().

**High-Level Data Flow in On-Premise Setup:**

```mermaid
flowchart LR
  subgraph "Customer Infrastructure"
    P["Context7 Parsing Pipeline"]
    V[("LanceDB (Vector Store)")]
    S[("SQLite (Metadata & Config)")]
    M["MCP and REST API Server"]
  end

  subgraph "AI Clients"
    C["Cursor, Claude Code, Opencode, etc."]
  end

  subgraph "External Services"
    G["Private GitHub/GitLab Repos"]
    L["LLM Providers (OpenAI, Anthropic, Gemini, AWS Bedrock)"]
  end

  G --> P
  P --> S
  P --> V
  C <--> M
  M <--> L
```

After initial license activation, setup is completed via a web-based wizard guiding AI provider, embedding provider, and git access token configuration [docs/enterprise/on-premise.mdx:47-57](). The on-premise deployment supports AWS Bedrock for Anthropic Claude inference, Amazon Titan embeddings, reranking, and source-code documentation [docs/enterprise/changelog.mdx:10-11](), [docs/enterprise/integrations/aws-bedrock.mdx:7-7]().

For instructions, see [On-Premise Deployment](#19.2).

Sources: [docs/enterprise/on-premise.mdx:7-57](), [docs/enterprise/changelog.mdx:10-11](), [docs/enterprise/integrations/aws-bedrock.mdx:7-7]()

---

## Deployment Options

Enterprise customers have flexible deployment methods consistent with modern infrastructure practices:

### Docker Compose Setup
Use a `docker-compose.yml` configuration to quickly deploy Context7 with a single container and a persistent `context7-data` Docker volume. The volume is critical for storing the SQLite database and LanceDB vector data. Authentication to the GitHub Container Registry (ghcr.io) uses license-based registry tokens.

For details, see [Docker Compose Setup](#19.3).

### Kubernetes Deployment
Enterprise deployment on Kubernetes involves running Context7 as a single-replica StatefulSet. PersistentVolumeClaims (PVC) provide stable storage across pod restarts. The on-premise image can also be run as multiple replicas behind a load balancer, backed by a shared PostgreSQL database and a shared vector store [docs/enterprise/changelog.mdx:21-22]().

For details, see [Kubernetes Deployment and Scaling](#19.4).

Sources: [docs/enterprise/changelog.mdx:21-22]()

---

## Enterprise Teamspace Policies and Library Access

Teamspaces unify organizational usage by providing:

- **Member Management:** Invite members via the dashboard and assign roles (`admin` or `member`) with specific permissions [docs/enterprise/api/authentication.mdx:50-51]().
- **Usage Monitoring:** Real-time metrics for API requests, parsing tokens, and seat count help track team consumption.
- **Library Claiming:** Owners can claim libraries by hosting a `context7.json` file containing a unique `public_key` in the repository root or website.
- **Policies:** Fine-grained controls allow restricting access to source types, quality filters, and library allow/deny lists. This includes library access control, allowing restriction of which libraries each user can query over the MCP server and REST API, scoped to their single sign-on groups or individual users, with a workspace-wide allow-by-default or restrict-by-default posture [docs/enterprise/changelog.mdx:18-20](). Namespace access rules can also govern libraries under a path [docs/enterprise/changelog.mdx:19-19]().

For details, see [Enterprise Teamspace Policies and Library Access](#19.5).

Sources: [docs/enterprise/api/authentication.mdx:50-51](), [docs/enterprise/changelog.mdx:18-20]()

---

## Advanced Enterprise Features

The following features provide deeper integration and security for large organizations:

- **SSO (Microsoft Entra ID & OIDC):** Support for secure single sign-on with Microsoft Entra ID (Azure AD) or any OIDC-compatible provider (Okta, Keycloak, Auth0) [docs/enterprise/changelog.mdx:117-117](). For details, see [Microsoft Entra ID SSO](#19.6) and [OIDC SSO](#19.8).
- **Enterprise-Managed Auth (Entra):** Routing Context7 MCP traffic through Entra ID enterprise-managed authorization with On-Behalf-Of / ID-JAG flows. For details, see [Enterprise-Managed Auth (Entra)](#19.7).
- **Okta Enterprise-Managed Auth:** Centralized authorization for MCP servers via Okta Cross-App Access (ID-JAG flow). For details, see [Okta Enterprise-Managed Auth](#19.9).
- **Git and Confluence Integrations:** Connections to private GitHub Enterprise Server [docs/enterprise/changelog.mdx:87-87](), other Git providers (SSH/HTTPS) like Gerrit, Gitea, and self-hosted Bitbucket [docs/enterprise/changelog.mdx:48-51](), Confluence Cloud and Data Center [docs/enterprise/changelog.mdx:86-86](), and AWS Bedrock. For details, see [Git and Confluence Integrations](#19.10).
- **GitOps and Automatic Repository Updates:** Declarative management of indexed repositories from `repos.yaml` with reconciliation, webhooks, schedules, and automatic update settings [docs/enterprise/changelog.mdx:116-116](). For details, see [GitOps and Automatic Repository Updates](#19.11).
- **Backup and Restore:** Scheduled or on-demand backups of SQLite DB, vector index, and encryption key to local or S3 storage; restore procedures. For details, see [Backup and Restore](#19.12).
- **Library Import (Airgapped):** Transferring pre-parsed documentation bundles to airgapped instances via `/import-libraries` and re-embedding [docs/enterprise/changelog.mdx:78-78](). For details, see [Library Import (Airgapped)](#19.13).
- **Enterprise API Reference:** On-premise/enterprise REST API: authentication, search, context, parse endpoints, and the `openapi-enterprise.json` spec. For details, see [Enterprise API Reference](#19.14).
- **On-Premise Changelog:** Release notes for the Context7 On-Premise Docker image by version. For details, see [On-Premise Changelog](#19.15).

Sources: [docs/enterprise/changelog.mdx:18-22](), [docs/enterprise/changelog.mdx:48-51](), [docs/enterprise/changelog.mdx:78-78](), [docs/enterprise/changelog.mdx:86-87](), [docs/enterprise/changelog.mdx:116-117]()

---

# Summary

Context7 Enterprise offers a comprehensive solution to bring the power of up-to-date code documentation and knowledge context within your organization's secure infrastructure. It integrates tightly with modern identity systems (SSO), supports robust team governance, and provides flexible deployment options (Docker, Kubernetes). The CLI's `trackEvent` function ensures that telemetry is only sent to the hosted Context7 service and not to custom deployments [packages/cli/src/__tests__/tracking.test.ts:40-46]().

For detailed technical instructions, refer to the child pages listed in the navigation.

Sources: [packages/cli/src/__tests__/tracking.test.ts:40-46]()

---


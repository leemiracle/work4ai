<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 17 Dashboard · fetched 2026-11-13 -->

# Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/dashboard/api-keys-card.png](docs/images/dashboard/api-keys-card.png)
- [docs/images/dashboard/members-tab.png](docs/images/dashboard/members-tab.png)
- [docs/images/dashboard/usage-stats.png](docs/images/dashboard/usage-stats.png)
- [docs/images/dashboard/user-dropdown.png](docs/images/dashboard/user-dropdown.png)

</details>



The Context7 dashboard is the web-based administrative interface accessible at `https://context7.com/dashboard`. It functions as a unified control center for managing API keys, monitoring usage, administrating teamspaces, and configuring documentation policies and rules. The dashboard empowers developers and teams to configure and optimize their Context7 integration efficiently.

This page offers a high-level overview of the dashboard's capabilities and how various features relate within the Context7 ecosystem. For detailed explanations and technical aspects, please consult the respective child pages linked below.

---

## System Overview

The Context7 dashboard acts as a bridge between backend services and client environments, managing identity, authorization, and usage data. It facilitates API key generation which is used for client authentication, presents real-time usage analytics, and supports team collaboration features such as role management and policy configuration.

The web dashboard interacts with OAuth 2.0/JWT for user authentication and with the API key service for issuing keys (prefixed `ctx7sk-`). It collects consumption data supporting billing and quota management. The API keys are then configured in client environments (via configuration files like `mcp.json`, `.env`), enabling authenticated communication with the MCP server for documentation queries.

```mermaid
graph TD
    subgraph "Web_Layer"
        Dash["Web Dashboard<br/>context7.com/dashboard"]
    end

    subgraph "Identity_Auth"
        Auth["OAuth 2.0 / JWT"]
        Keys["API Key Service"]
    end

    subgraph "Consumption"
        Usage["Usage Metrics Engine"]
        Billing["Stripe / Billing Logic"]
    end

    subgraph "Client_Space"
        MCP["MCP Server / SDK"]
        Config["mcp.json / .env"]
    end

    Dash --> Auth
    Auth --> Keys
    Keys -- "Generates ctx7sk-*" --> Dash
    Dash --> Usage
    Usage --> Billing
    
    Dash -. "User Copies Key" .-> Config
    Config --> MCP
    MCP -- "Authenticates" --> Keys
```
**Diagram 1: Dashboard Integration and Data Flow**

Sources: [docs/api-guide.mdx:6-14](), [docs/howto/api-keys.mdx:1-32](), [docs/resources/developer.mdx:38-42]()

---

## API Keys Management

API keys are the fundamental credential mechanism within Context7, used to authenticate client requests to the backend services. The dashboard enables management of these keys with a security-first approach:

- **Key format**: Secret keys always start with the prefix `ctx7sk-` [docs/howto/api-keys.mdx:22-22]().
- **One-time visibility**: Keys are revealed only once on creation to prevent leakage [docs/howto/api-keys.mdx:21-23]().
- **Rotation and revocation**: Compromised keys can be immediately revoked via the dashboard to maintain security integrity [docs/howto/api-keys.mdx:36-45]().

These keys authenticate calls from various MCP clients, such as local MCP servers, CLI tools, and SDK libraries.

For implementation details and lifecycle instructions, see [Authentication Configuration](#3.6).

Sources: [docs/howto/api-keys.mdx:1-50](), [docs/api-guide.mdx:6-15]()

---

## Usage Metrics

Context7's dashboard provides comprehensive resource consumption visibility important for cost control and usage optimization:

| Metric | Description |
| :--- | :--- |
| **Requests** | Total number of API calls made to Context7, shown against plan quotas [docs/howto/usage.mdx:14-16](). |
| **Parsing Tokens** | Tokens processed when parsing private source documentation (Pro/Enterprise). Only charged for changed content [docs/howto/usage.mdx:18-24](). |
| **Seats** | Number of members in the teamspace, billed monthly per plan [docs/howto/usage.mdx:26-28](). |
| **Cost** | Total monthly cost in USD with component breakdown [docs/howto/usage.mdx:30-32](). |

Monitoring these metrics ensures efficient prompt design and resource allocation according to plan quotas.

For detailed explanations, data interpretation, and reporting periods by plan, refer to [Usage Metrics](#17.1).

Sources: [docs/howto/usage.mdx:1-40](), [docs/openapi.json:102-185]()

---

## Teamspace Management

Teams leveraging Context7 can collaborate through Teamspaces in the dashboard, enabling shared access to API keys, billing, and documentation policies:

- **Role-Based Access Control**: Roles include **Owner**, **Admin**, and **Developer**. Permissions range from viewing dashboards to managing private sources [docs/howto/teamspace.mdx:27-35]().
- **Member Invitations**: Invite members by email; they gain access upon signing in [docs/howto/teamspace.mdx:37-51]().
- **Plan Limits**: Free plans are personal; Pro supports up to 10 members, and Enterprise is unlimited [docs/howto/teamspace.mdx:61-67]().

Teamspaces help centralize management and enhance scalability for organizational usage.

See [Teamspace Management](#17.2) for step-by-step guides and role capabilities.

Sources: [docs/howto/teamspace.mdx:1-67]()

---

## Teamspace Policies and Rules

Context7 supports fine-grained configuration of documentation access and quality via policies and rules managed through the dashboard.

- **Policies** enable control over source type access, quality filters, and library allowlists/denylists [docs/api-guide.mdx:24-25]().
- **Rules** (a Pro feature) allow injecting global or library-specific context into all queries. For example, a `context7.json` can define rules that appear as recommendations in the documentation context [docs/library-owners.mdx:72-73]().

These enhance governance, security, and retrieval accuracy across the team environment.

For in-depth details, visit [Teamspace Policies](#17.3) and [Teamspace Rules](#17.4).

Sources: [docs/api-guide.mdx:24-25](), [docs/library-owners.mdx:72-73]()

---

## Private Sources Management

The dashboard facilitates adding and managing private documentation sources such as repositories on GitHub, GitLab, Bitbucket, Confluence, and OpenAPI specifications [docs/howto/private-sources.mdx:6-8](). This feature is available on Pro and Enterprise plans.

Private sources are securely ingested and parsed. Users can also enable **Generate docs** to have Context7 create documentation from source code for repositories with minimal written docs [docs/howto/private-sources.mdx:30-32]().

See [Private Sources](#17.5) for complete instructions on onboarding and maintaining these sources.

Sources: [docs/howto/private-sources.mdx:1-97]()

---

## Code Entity to Dashboard Mapping

The following diagram visualizes how key system entities map to dashboard components, connecting technical terms from the MCP protocol and API with dashboard management capabilities:

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        SK["`ctx7sk-...` (API Key)"]
        LIB["`libraryId` (e.g., /vercel/next.js)"]
        TOK["Parsing Tokens"]
        MET["Metrics (Daily/Total)"]
    end

    subgraph "Dashboard_Management"
        KM["API Keys Card"]
        LM["Library Admin Page"]
        UM["Overview Tab (Usage Stats)"]
        TM["Members Tab"]
        PM["Policies Interface"]
        PS["Sources Tab"]
    end

    SK --- KM
    LIB --- LM
    TOK --- UM
    MET --- UM
    TM -.-> PM
    TM -.-> PS
```
**Diagram 2: Mapping between Code Entities and Dashboard Interfaces**

Sources: [docs/api-guide.mdx:33-53](), [docs/howto/api-keys.mdx:22-22](), [docs/howto/usage.mdx:10-32](), [docs/howto/claiming-libraries.mdx:122-131]()

---

## Related Pages

To explore the dashboard's features in detail, see these child pages:

- **[Usage Metrics](#17.1):** Real-time monitoring of requests, parsing tokens, and cost breakdown.
- **[Teamspace Management](#17.2):** Inviting members, assigning roles (Owner, Admin, Developer), and managing seats.
- **[Teamspace Policies](#17.3):** Setting access controls, source type filters, and library permission controls.
- **[Teamspace Rules](#17.4):** Adding global or library-specific rules that enrich all documentation context sent to team members.
- **[Private Sources](#17.5):** Administration of private repositories and sources, including GitHub, GitLab, Bitbucket, Confluence, and OpenAPI specs.

---

This overview should assist your understanding of the Context7 dashboard as the central management console facilitating secure, efficient, and collaborative use of Context7 across individual developers and teams.

Sources:
- [docs/api-guide.mdx:1-175]()
- [docs/howto/api-keys.mdx:1-50]()
- [docs/howto/usage.mdx:1-40]()
- [docs/howto/teamspace.mdx:1-67]()
- [docs/howto/private-sources.mdx:1-97]()
- [docs/howto/claiming-libraries.mdx:1-173]()
- [docs/openapi.json:102-185]()

---


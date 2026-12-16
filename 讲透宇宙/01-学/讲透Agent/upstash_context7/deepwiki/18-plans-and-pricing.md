<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 18 Plans and Pricing · fetched 2026-11-13 -->

# Plans and Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adding-libraries.mdx](docs/adding-libraries.mdx)
- [docs/contact.mdx](docs/contact.mdx)
- [docs/installation.mdx](docs/installation.mdx)
- [docs/overview.mdx](docs/overview.mdx)
- [docs/plans-pricing.mdx](docs/plans-pricing.mdx)
- [docs/resources/troubleshooting.mdx](docs/resources/troubleshooting.mdx)
- [packages/mcp/src/lib/auth/auth-prompt.ts](packages/mcp/src/lib/auth/auth-prompt.ts)

</details>



## Purpose and Scope

This document provides a technical overview of Context7's subscription plans and pricing structure. It summarizes the differences among the Free, Pro, Team, and Enterprise plans, focusing on API usage limits, access to private repositories, team collaboration features, and enterprise-grade security options.

The pricing model is designed to accommodate diverse users—from individual developers working with public documentation to organizations requiring private repository access, team collaboration, and on-premise deployments. Plan enforcement and usage tracking are managed through the Context7 Dashboard [docs/overview.mdx:48-50]().

For detailed feature comparisons and pricing, see the child page [Plan Comparison](#18.1). For billing management and spending limits, see [Billing and Spending Limits](#18.2).

**Sources:** [docs/plans-pricing.mdx:1-5](), [docs/overview.mdx:48-50]()

---

## Subscription Plans Overview

Context7 offers tiered subscription plans that determine user access to documentation sources, API quotas, and collaborative features.

### Feature Comparison Matrix

| Feature | Free | Pro | Team | Enterprise |
|---|---|---|---|---|
| **Public Repositories** | Unlimited | Unlimited | Unlimited | Unlimited |
| **Private Repositories** | No | Yes [docs/adding-libraries.mdx:29-31]() | Yes | Yes |
| **Team Seats** | 1 (Personal) | 1 (Personal) | Up to 10 | Unlimited |
| **Search/Query Rate Limit** | Daily Reset | Monthly Reset | Monthly Reset | Custom |
| **Parsing Tokens Quota** | N/A | Included | Included | Custom |
| **SSO / SAML Integration** | No | No | No | Yes |
| **Support Level** | Community | Email | Priority | Dedicated SLA |

**Sources:** [docs/plans-pricing.mdx:1-5](), [docs/adding-libraries.mdx:29-31]()

---

## Data Flow and Plan Enforcement

Plan enforcement is implemented at the Context7 backend API layer. When an MCP client (such as Cursor or Claude Code) issues documentation queries, the API key provided authenticates the user and associates requests with a subscription plan.

### Request Flow and Usage Tracking

```mermaid
sequenceDiagram
    participant Client as "MCP Client (e.g. Cursor, Claude)"
    participant MCP as "@upstash/context7-mcp"
    participant API as "Context7 Backend API"
    participant DB as "User & Plan Database"

    Client->>MCP: Invoke tool: query-docs(libraryId, query)
    MCP->>API: GET /v2/context (with CONTEXT7_API_KEY)
    API->>DB: Retrieve plan and limits for API Key
    DB-->>API: Plan: Pro, Status: Active
    API->>API: Increment Usage Metric (Requests)
    alt If usage exceeds limits
        API-->>MCP: 429 Too Many Requests (RateLimit)
        MCP-->>Client: Error: Rate limit exceeded
    else Within limits
        API-->>MCP: 200 OK with documentation data
        MCP-->>Client: Deliver documentation content
    end
```

The API key (starting with `ctx7sk`) is required to unlock higher rate limits and private repository access [docs/resources/troubleshooting.mdx:167-170](). The `maybeElicitAuthSignIn` function [packages/mcp/src/lib/auth/auth-prompt.ts:76-78]() can prompt anonymous users to sign in for higher rate limits.

**Sources:** [docs/resources/troubleshooting.mdx:165-183](), [packages/mcp/src/lib/auth/auth-prompt.ts:76-78]()

---

## Detailed Plan Specifications

### Free Plan
The Free plan provides unlimited access to public repositories with basic quota limits.
- **Target users:** Individual developers using open-source libraries.
- **Restrictions:** No private source indexing [docs/adding-libraries.mdx:29-31]().
- **Reporting:** Metrics display daily usage and reset every 24 hours.

### Pro Plan
The Pro plan enables single users to index and query private repositories.
- **Features:** Private GitHub/GitLab/Bitbucket ingestion, higher API rate limits, and parsing token quotas.
- **Reporting:** Metrics display monthly usage resetting on the billing date.

### Team Plan
The Team plan facilitates collaboration via **Teamspaces**.
- **Shared Quotas:** Only the teamspace owner needs a paid plan; invited members benefit from the team's limits.
- **Roles:** Supports Owner, Admin, and Developer roles with varying permissions.
- **Management:** Centralized member invites and role assignment via the dashboard.

### Enterprise Plan
The Enterprise plan provides advanced security and compliance.
- **Security:** SOC 2 Type II certified infrastructure, SSO (SAML, OAuth, OIDC).
- **Deployment:** On-premise deployment options and professional support with response time SLAs.
- **Compliance:** GDPR compliance and ISO 27001 certification in progress.

**Sources:** [docs/adding-libraries.mdx:29-31]()

---

## Bridging Natural Language and Code Entities

### Diagram 1: Plan-Based Access Control in Backend

```mermaid
graph LR
    subgraph "Client Side"
        MCP_PKG["@upstash/context7-mcp"]
        ENV_KEY["CONTEXT7_API_KEY"]
    end

    subgraph "Backend Enforcement"
        V2_CTX["GET /v2/context"]
        LIMIT_LOGIC["Usage Monitoring (Requests/Tokens)"]
        AUTH_VAL["API Key Validation (ctx7sk_...)"]
    end

    ENV_KEY -->|Auth Header| V2_CTX
    MCP_PKG -->|Invokes| V2_CTX
    V2_CTX --> AUTH_VAL
    AUTH_VAL --> LIMIT_LOGIC
    LIMIT_LOGIC -->|Check Plan| RESULT["Success or 429/402 Error"]
```

- `CONTEXT7_API_KEY` is the standard environment variable used by the MCP server and SDKs.
- `GET /v2/context` is the primary endpoint for documentation retrieval where plan enforcement occurs.

**Sources:** [docs/resources/troubleshooting.mdx:167-170]()

### Diagram 2: Teamspace and Role Entity Relationship

```mermaid
graph TD
    subgraph "Dashboard Entity Space"
        TEAM["Teamspace (Pro/Enterprise)"]
        OWNER["Role: Owner"]
        ADMIN["Role: Admin"]
        DEV["Role: Developer"]
    end

    subgraph "Permission Set"
        M_KEYS["Manage API Keys"]
        M_MEMB["Manage Members"]
        M_PRIV["Manage Private Sources"]
        V_DASH["View Dashboard"]
    end

    TEAM --> OWNER
    TEAM --> ADMIN
    TEAM --> DEV

    OWNER --> M_KEYS & M_MEMB & M_PRIV & V_DASH
    ADMIN --> M_KEYS & M_MEMB & M_PRIV & V_DASH
    DEV --> M_KEYS & V_DASH
```

- Roles like `Owner`, `Admin`, and `Developer` define the granular permissions within a Teamspace.
- Private source management is restricted to Admin and Owner roles.

**Sources:** No direct code citations for this diagram in the provided files, but it represents common team management concepts.

---

## Summary and Next Steps

This page gives a high-level technical overview of Context7's subscription plans and how they govern access, rate limits, collaboration, and security.

- For full plan details and pricing comparison charts, refer to [Plan Comparison](#18.1).
- For managing payments, billing, and usage quotas, see [Billing and Spending Limits](#18.2).
- For enterprise deployment and advanced security features, see the [Enterprise](#19) section.

**Sources:** [docs/plans-pricing.mdx:1-5]()

---


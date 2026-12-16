<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 22 Security and Privacy · fetched 2026-11-13 -->

# Security and Privacy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [docs/security/best-practices.mdx](docs/security/best-practices.mdx)
- [docs/security/compliance-and-reporting.mdx](docs/security/compliance-and-reporting.mdx)
- [docs/security/data-privacy.mdx](docs/security/data-privacy.mdx)
- [docs/security/data-safety.mdx](docs/security/data-safety.mdx)
- [docs/security/infrastructure.mdx](docs/security/infrastructure.mdx)
- [docs/security/overview.mdx](docs/security/overview.mdx)

</details>



This document provides a high-level overview of Context7’s security practices, privacy architecture, authentication mechanisms, and compliance standards. It explains how user data is handled, what information is transmitted, and how the Context7 infrastructure protects your data. For detailed guidance on specific security topics, see the referenced child pages.

## Scoping: Child Pages
For details on specific implementation areas, see the following child pages:
- **[Authentication and API Keys](#22.1)** — API key format (`ctx7sk` prefix), storage best practices, and rotation policies.
- **[OAuth 2.0 and JWT Validation](#22.2)** — OAuth flow, JWKS validation, Vercel Marketplace JWT, Enterprise SSO, and RFC 9728 compliance.
- **[Data Privacy](#22.3)** — Privacy-first architecture, what data is sent vs kept local, SOC 2 compliance, and prompt injection protection.
- **[Private Repository Access](#22.4)** — Adding private repos via OAuth connections or gitToken, access control, and plan requirements.
- **[Infrastructure Security](#22.5)** — SOC 2 Type II compliance, Upstash-managed infrastructure, DDoS protection, rate limiting, and secure development practices.
- **[Data Safety and Prompt Injection](#22.6)** — Layered malicious content detection and classifier pipeline for prompt injection and malware patterns.

---

## Privacy Architecture Overview

Context7 follows a privacy-first design approach where sensitive user data remains within the user’s local environment. The system enforces strict boundaries between the "Natural Language Space" where developers and AI assistants operate, and the "Code Entity Space" inside Context7’s backend infrastructure.

### Data Flow with Privacy Boundaries

The following diagram illustrates these boundaries and the flow of data from the user’s environment through MCP clients to the Context7 backend services.

```mermaid
flowchart TB
    subgraph "LocalEnvironment[Local Environment (Private)]"
        User["User"]
        IDE["IDE / AI Assistant<br/>(Cursor, Claude Code, VS Code)"]
        OriginalPrompt["Original Prompt<br/>+ Source Code<br/>+ Conversation History"]
        MCPClient["MCP Client"]
    end

    subgraph "PrivacyBoundary[Privacy Boundary]"
        QueryFormulation["Query Formulation<br/>Strip sensitive data"]
    end
    
    subgraph "Context7Infrastructure[Context7 Infrastructure (SOC 2 Compliant)]"
        MCPServer["@upstash/context7-mcp<br/>packages/mcp/src/index.ts"]
        RestAPI["REST API<br/>/v2/libs/search & /v2/context"]
        VectorDB[("Upstash Vector DB<br/>Documentation Only")]
        LLMRerank["LLM Reranking<br/>OpenAI / Google Gemini / Anthropic"]
    end

    User -->|"Writes code & enters prompt"| IDE
    IDE -->|"Processes locally"| OriginalPrompt
    OriginalPrompt -->|"Stays local – never transmitted"| QueryFormulation
    QueryFormulation -->|"Formulated search query<br/>(no sensitive data)"| MCPClient

    MCPClient -->|"Query + Library Name/ID"| MCPServer
    MCPServer -->|"Authenticated Request"| RestAPI
    RestAPI -->|"Vector search for docs"| VectorDB
    RestAPI -->|"Query for reranking"| LLMRerank
    LLMRerank -->|"Ranked results"| RestAPI
    RestAPI -->|"Documentation context"| MCPServer
    MCPServer -->|"Docs only"| MCPClient
    MCPClient -->|"Inject into prompt context"| IDE
```
**Sources:** [docs/security/data-privacy.mdx:10-18](), [docs/security/data-privacy.mdx:38-40](), [docs/security/data-privacy.mdx:48-50](), [docs/security/data-privacy.mdx:58-60](), [docs/security/overview.mdx:11-12]()

### Data Retention and Transmission

Context7 is designed with data minimization in mind. Your original prompts, source code, and conversation history remain local to your AI assistant and are never transmitted to Context7. Only formulated search queries and necessary metadata are sent to the Context7 API.

| Data Type | Transmitted | Retention | Purpose |
|---|---|---|---|
| **Original prompts** | ❌ No | N/A | Remains local with the AI assistant |
| **Source code** | ❌ No | N/A | Remains local |
| **Conversation history** | ❌ No | N/A | Remains local |
| **Formulated query** | ✅ Yes | Stored anonymously | Documentation reranking, benchmarking, quality improvement |
| **Library name / ID** | ✅ Yes | Transient | Library identification |
| **API key** | ✅ Yes | Encrypted at rest | Authentication, rate limiting |
| **MCP client name and version** | ✅ Yes | Transient | Analytics |
| **Transport type** | ✅ Yes | Transient | Operational metrics |
| **Client IP address** | ✅ Yes | Short-lived authenticated AES-256-GCM assertion | Rate limiting |

For details, see [Data Privacy](#22.3).
**Sources:** [docs/security/data-privacy.mdx:10-18](), [docs/security/data-privacy.mdx:20-27](), [docs/security/data-privacy.mdx:36-45](), [docs/security/data-privacy.mdx:113-117]()

---

## Authentication and Access Control

Context7 supports robust authentication and access control mechanisms to protect APIs and private resources.

### Authentication Methods and Code Layers

The diagram below connects natural language clients and authentication flows with related code entities and endpoints.

```mermaid
flowchart TB
    subgraph "ClientSpace[Client Space]"
        CLI["@upstash/context7-cli"]
        SDK["@upstash/context7-sdk"]
        MCP["@upstash/context7-mcp"]
    end

    subgraph "AuthenticationLogic[Authentication Logic]"
        APIKeyAuth["API Key Validation<br/>prefix: ctx7sk_"]
        OAuthFlow["OAuth 2.0 Flow<br/>RFC 9728 Compliance"]
        JWKSValidation["JWKS Validation<br/>RS256 Signature Check"]
    end

    subgraph "BackendServices[Backend Services]"
        AuthService["Upstash Auth Service"]
        AuthorizeEndpoint["/mcp/oauth/authorize"]
        TokenEndpoint["/mcp/oauth/token"]
    end

    CLI -->|"Authorization: Bearer"| APIKeyAuth
    SDK -->|"Authorization: Bearer"| APIKeyAuth
    MCP -->|"OAuth handshake"| OAuthFlow

    APIKeyAuth --> AuthService
    OAuthFlow --> AuthorizeEndpoint
    AuthorizeEndpoint --> TokenEndpoint
    TokenEndpoint --> JWKSValidation
```
**Sources:** [docs/security/overview.mdx:13-14](), [docs/security/best-practices.mdx:9-16]()

---

## Malicious Content Detection

Context7 employs a **layered malicious content detection system** to protect against prompt injection and malware patterns in indexed documentation.

```mermaid
graph TD
    A[Indexed Documentation] --> B{Classifier Tailored for Context7};
    B -- "Identifies suspicious content" --> C{Additional Checks};
    C -- "Flagged content" --> D[Continuous Monitoring & Review];
    D -- "Evolving attack methods" --> B;
    B -- "Regular Updates" --> E[Updated Detection Logic];
    E --> B;
    D -- "Safe to consume" --> F[AI Coding Agents & Developers];
```
**Title: Malicious Content Detection Pipeline**
**Sources:** [docs/security/data-safety.mdx:6-19]()

This system ensures that documentation retrieved through Context7 is safe to consume by both human developers and AI coding agents. For details, see [Data Safety and Prompt Injection](#22.6).
**Sources:** [docs/security/data-safety.mdx:19]()

---

## Infrastructure Security

Context7 runs on **SOC 2 compliant infrastructure** provided and managed by Upstash.

- **SOC 2 Type II Certified**: The underlying infrastructure undergoes regular security audits and assessments.
- **Managed by Upstash**: Benefits from 24/7 monitoring, automated security patching, DDoS protection, and redundant backups.
- **Upstash Security Practices**: Includes encryption at rest and in transit (TLS 1.2+), VPC isolation, RBAC, comprehensive audit logging, and incident response procedures.
- **Rate Limiting and Abuse Prevention**: IP-based and API key-based rate limiting, with automatic detection and blocking of abusive patterns.
- **Secure Development Practices**: Incorporates regular security code reviews, automated dependency scanning, and secure CI/CD pipelines.

For details, see [Infrastructure Security](#22.5).
**Sources:** [docs/security/infrastructure.mdx:9-56]()

---

## Compliance and Reporting

Context7 inherits Upstash's compliance certifications, including SOC 2 Type II and GDPR compliance. ISO 27001 certification is in progress.

### Reporting Vulnerabilities
If you discover a security vulnerability, report it via GitHub's [private vulnerability reporting feature](https://github.com/upstash/context7/security/advisories/new) or email [context7@upstash.com](mailto:context7@upstash.com). Do not disclose issues publicly until they are addressed. We aim to acknowledge reports within 48 hours and resolve critical vulnerabilities within 30 days.
**Sources:** [SECURITY.md:13-33](), [docs/security/compliance-and-reporting.mdx:8-16]()

### Open Source Transparency
The Context7 MCP server is open source, allowing for community auditing and contributions, ensuring transparent implementation and practices.
**Sources:** [docs/security/compliance-and-reporting.mdx:20-27]()

---

**Last updated:** March 2026

---


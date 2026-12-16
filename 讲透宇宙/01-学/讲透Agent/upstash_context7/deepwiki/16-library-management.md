<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 16 Library Management · fetched 2026-11-13 -->

# Library Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [context7.json](context7.json)
- [docs/howto/private-sources.mdx](docs/howto/private-sources.mdx)
- [docs/library-owners.mdx](docs/library-owners.mdx)

</details>



This page provides a high-level overview of managing libraries in the Context7 system. It covers the full lifecycle of libraries including submission, configuration, ownership verification, freshness updates, and administrative controls. Context7 transforms your repositories, websites, and OpenAPI specs into structured, LLM-optimized documentation contexts to enable AI-assisted coding with accurate, up-to-date information.

For detailed technical workflows and configuration guidelines, please refer to the listed child pages below. This document outlines how these pieces fit together in the broader library management landscape.

---

## Library Lifecycle and State

Libraries in Context7 advance through a defined ingestion and quality assurance pipeline that culminates in making their parsed documentation available for retrieval in AI coding environments.

```mermaid
title Library Ingestion Lifecycle in Context7

stateDiagram-v2
    [*] --> Initial: "Submitted via POST /v2/add/*"
    Initial --> Processing: "Worker processes library"
    Processing --> Finalized: "Parsed, deduplicated, indexed"
    Processing --> Error: "Parsing or indexing failure"
    Finalized --> Processing: "Manual or automatic refresh via /v1/refresh"
    Error --> Processing: "Manual retry triggered"
    Finalized --> Deleted: "Library removal via admin"
    Deleted --> [*]

    note right of Initial
        Library metadata record created
    end note

    note right of Processing
        Includes parsing,
        deduplication, and indexing
    end note
```

**Library States**

| State | Description |
| :---------- | :--------------------------------------------------------------- |
| `Initial` | Library record created; parsing not yet started. |
| `Processing`| Library content is being crawled, cloned, parsed, and indexed. |
| `Finalized` | Library is fully indexed and ready to serve documentation queries.|
| `Error` | Parsing/indexing failed due to issues like invalid config or network errors. |

This pipeline ensures libraries are indexed and ready for retrieval by tools like `query-docs`.

Sources: [docs/openapi.json:55-60]()

---

## Management Interfaces

Context7 provides three primary mechanisms to manage libraries:

### 1. Programmatic Submission via Public API

Libraries can be added programmatically by calling Context7’s REST API endpoints. Supported source types include GitHub, GitLab, Bitbucket repositories, OpenAPI specifications, websites, and `llms.txt` files.

- **Endpoints**: `POST /api/v2/add/repo/{provider}`, `POST /api/v2/add/openapi`, `POST /api/v2/add/website`, etc.
- See [Adding Libraries](#16.1) for detailed instructions on API usage and source-specific submission.

Sources: [docs/howto/private-sources.mdx:20-26]()

### 2. Configuration-as-Code Using `context7.json`

Library configuration lives in a `context7.json` file placed at the root of the source repository. This JSON file controls metadata, parsing rules, and inclusion/exclusion scopes.

- **Folders**: Specific paths to include via `folders` or exclude via `excludeFolders`.
- **Metadata**: Suggested `projectTitle` and `description`.
- **Versions**: Support for `previousVersions` (git tags) and `branchVersions`.

Sources: [docs/library-owners.mdx:26-51](), [docs/library-owners.mdx:60-80]()

### 3. Web Admin Panel for Claimed Libraries

Once ownership is claimed, library owners gain access to a web-based admin panel. The admin panel provides a user-friendly UI to:

- Edit settings through a user interface instead of committing file changes.
- Manage multiple versions of your library documentation.
- Get higher rate limits for refresh operations.
- Monitor usage metrics (total and daily requests).

See [Claiming Libraries](#16.5) and [Library Admin Panel](#16.6) for details.

Sources: [docs/library-owners.mdx:10-19]()

---

## Library Freshness and Updates

Maintaining up-to-date documentation is critical for accuracy in AI-assisted coding.

Context7 automatically schedules library refreshes based on popularity thresholds. Additionally, refreshes can be triggered manually via the `/v1/refresh` API endpoint or the [GitHub Actions](#20.1) to immediately update the indexed content after a push.

For in-depth mechanics of freshness management and refresh triggers, see the child page [Library Freshness and Updates](#16.2).

Sources: [docs/howto/private-sources.mdx:43-55]()

---

## Trust, Verification, and Ownership

To enhance reliability, Context7 offers a verification system. Verified libraries receive higher search rankings and a trust badge.

Only verified owners can claim a library, gaining exclusive administrative control. Ownership claiming is verified via the library's admin page on context7.com. The claiming process unlocks advanced management features and team collaboration capabilities.

```mermaid
title Verification and Ownership Flow in Context7

graph TD
  AutoVerification["Automatic Refresh based on Popularity"]
  ManualRefresh["Manual Refresh via /v1/refresh"]
  VerifiedBadge["Verified Badge & Higher Search Ranking"]
  OwnerClaim["Ownership Claim via Admin Page"]
  UnlockAdmin["Admin Panel Access & Higher Limits"]

  AutoVerification --> VerifiedBadge
  ManualRefresh --> VerifiedBadge
  VerifiedBadge --> OwnerClaim
  OwnerClaim --> UnlockAdmin
```

See [Library Verification](#16.3) and [Claiming Libraries](#16.5) for complete information.

Sources: [docs/library-owners.mdx:10-19]()

---

## AI Agent Rules

Library owners can define `rules` inside their `context7.json` configuration file that coding agents should follow when utilizing the library documentation.

These rules appear as recommendations in the documentation context provided to coding agents, ensuring better code generation adhering to best practices.

Sources: [docs/library-owners.mdx:72-73]()

---

## Integration Diagram: Natural Language Space vs Code Entity Space

```mermaid
title Mapping Library Management Concepts to Code Artifacts

graph LR
  subgraph Natural_Language_Space["Natural Language Space"]
    NL_AddingLibs["Adding Libraries"]
    NL_Freshness["Library Freshness & Updates"]
    NL_AI_Rules["AI Agent Rules"]
    NL_Claiming["Claiming Libraries"]
    NL_AdminPanel["Library Admin Panel"]
  end

  subgraph Code_Entity_Space["Code Entity Space"]
    API_AddLib["POST /v2/add/*"]
    API_Refresh["POST /v1/refresh"]
    CFG_Context7Json["context7.json"]
    Admin_UI["context7.com/{owner}/{repo}/admin"]
    AI_Rules_Field["rules[] field in context7.json"]
    Metric_API["GET /v2/libs/metrics"]
    PublicKey_Field["public_key in context7.json"]
  end

  NL_AddingLibs --> API_AddLib
  NL_Freshness --> API_Refresh
  NL_AI_Rules --> AI_Rules_Field
  NL_Claiming --> PublicKey_Field
  NL_AdminPanel --> Admin_UI
  NL_AdminPanel --> Metric_API
```
Sources: [docs/library-owners.mdx:72-73](), [context7.json:3-4]()

---

## Child Pages and Further Reading

- [Adding Libraries](#16.1) — Submitting libraries via API endpoints or web interface for different source types.
- [Library Freshness and Updates](#16.2) — How Context7 automatically refreshes documentation and manual refresh triggers.
- [Library Verification](#16.3) — Getting a library verified for higher search ranking and trust badges.
- [AI Agent Rules](#16.4) — Defining library-specific rules for coding agents in `context7.json`.
- [Claiming Libraries](#16.5) — Verification process for library ownership.
- [Library Admin Panel](#16.6) — Using the dashboard for library configuration and metrics.
- [Chat Widget](#16.7) — Embedding an AI-powered chat assistant on documentation sites.

---

## Summary

Library Management in Context7 orchestrates multiple aspects to ensure developers and AI agents receive fresh, trustworthy documentation. By combining programmatic submission, configuration-as-code, and administrative interfaces, Context7 balances automation and manual oversight.

Sources Summary:
- [context7.json:1-4]()
- [docs/howto/private-sources.mdx:1-97]()
- [docs/library-owners.mdx:1-147]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo AnthonyDavidAdams/substack-api-reference · page 6 OpenAPI Specification · fetched 2026-11-16 -->

# OpenAPI Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openapi.yaml](openapi.yaml)

</details>



The `openapi.yaml` file serves as the machine-readable source of truth for the Substack Unofficial API Reference. It provides a formal definition of the internal JSON API used by the Substack web application, covering **125 operations** and **51 schemas** across **26 functional tags** [openapi.yaml:1-105]().

This specification is generated from 14 rounds of network traffic capture and is intended to facilitate the creation of typed clients and automated API explorations [openapi.yaml:7-11]().

## Machine-Readable Architecture

The specification bridges the gap between the natural language descriptions found in the documentation and the concrete code entities required for implementation.

### From Concepts to Code Entities
The following diagram maps high-level Substack concepts to the specific OpenAPI schemas and host variables defined in the specification.

**Concept to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Profile"]
        Pub["Publication Settings"]
        Draft["Content Draft"]
        Analytics["Post Stats"]
    end

    subgraph "Code Entity Space (openapi.yaml)"
        S_Profile["[components/schemas/UserProfileSelf]"]
        S_Pub["[components/schemas/Publication]"]
        S_Draft["[components/schemas/Draft]"]
        S_Stats["[components/schemas/PostStats]"]
        
        V_Subdomain["[variables/subdomain]"]
        V_Host["[servers/url]"]
    end

    User --> S_Profile
    Pub --> S_Pub
    Draft --> S_Draft
    Analytics --> S_Stats

    S_Pub -.-> V_Subdomain
    V_Subdomain -.-> V_Host
```
Sources: [openapi.yaml:43-52](), [openapi.yaml:150-224]()

## Two-Host Server Model

A critical feature of the Substack API is its split-host architecture. The OpenAPI spec models this using the `servers` array with a template variable for publication-specific requests [openapi.yaml:43-52]().

| Host Type | URL Pattern | Responsibility |
| :--- | :--- | :--- |
| **Account Host** | `https://substack.com` | Global identity, profile, inbox, and discovery [openapi.yaml:44-45](). |
| **Publication Host** | `https://{subdomain}.substack.com` | Writing, drafting, subscribers, and analytics [openapi.yaml:46-51](). |

For implementation details on how the `subdomain` variable is handled in generated code, see **[Generating Typed Clients from openapi.yaml](#6.2)**.

## Key Schemas and Design

The specification defines 51 schemas that represent the core data models of the Substack ecosystem. These schemas handle complex requirements, such as the `publicationUserId` (distinct from the global `userId`) which is mandatory for byline references when creating content [openapi.yaml:169-174]().

**API Schema Relationships**
```mermaid
graph LR
    subgraph "Identity"
        UPS["UserProfileSelf"]
        PU["PublicationUser"]
    end

    subgraph "Content"
        D["Draft"]
        P["Publication"]
    end

    UPS -- "contains many" --> PU
    PU -- "references" --> P
    D -- "requires byline from" --> PU
```
Sources: [openapi.yaml:150-182]()

For a deep dive into specific schemas like `PostStats` (31 fields) or the stringified JSON requirements for `welcome_email_content`, see **[Spec Design & Key Schemas](#6.1)** [openapi.yaml:216-221]().

## Security Definition

The API uses session-based authentication. The OpenAPI spec defines this as a `cookieAuth` security scheme targeting the `connect.sid` cookie [openapi.yaml:108-117]().

*   **Type:** `apiKey`
*   **In:** `cookie`
*   **Name:** `connect.sid`
*   **Description:** Supports both `connect.sid` and `substack.sid`. Values are typically URL-encoded with an `s%3A` prefix [openapi.yaml:112-116]().

## Child Pages

*   **[Spec Design & Key Schemas](#6.1)**: Detailed breakdown of the major schemas (SubstackProfile, SubstackPublication, PostStats) and the modeling of the two-host architecture.
*   **[Generating Typed Clients from openapi.yaml](#6.2)**: Practical guide to using `openapi-generator-cli` and `openapi-typescript` to produce SDKs in TypeScript, Python, and Go.

Sources: [openapi.yaml:1-118]()

---


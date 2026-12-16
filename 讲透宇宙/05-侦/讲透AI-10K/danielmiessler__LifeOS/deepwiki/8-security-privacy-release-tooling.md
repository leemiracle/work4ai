<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · page 8 Security, Privacy & Release Tooling · fetched 2026-11-19 -->

# Security, Privacy & Release Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/security.yml](.github/workflows/security.yml)
- [LifeOS/Tools/Redact.ts](LifeOS/Tools/Redact.ts)

</details>





> Overview of privacy-by-design: the system/user boundary, containment zones, the six-layer security model, and the shadow release pipeline.

LifeOS is built on a **privacy-by-design** philosophy that strictly separates private user data (the "Kai" space) from the public open-source distribution (the "PAI" space). This page provides a high-level overview of the mechanisms used to enforce these boundaries, including containment zones, automated data classification, the six-layer security model, and the multi-stage release pipeline.

## The Kai-to-PAI Boundary & Data Classification

The core challenge of LifeOS development is that the system is built *by* the AI *for* the user's private life, yet must remain safe for public release. We manage this through a strict directional flow between the private production environment (**Kai Space**) and the public open-source repository (**PAI Space**) [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:32-67]().

To regulate data egress and processing, LifeOS classifies every piece of data into four distinct classes—**RESTRICTED**, **CONFIDENTIAL**, **INTERNAL**, and **PUBLIC**—and routes them to inference sources based on trust levels via `maxClassForRoute()` in `LIFEOS/TOOLS/models.ts` and `hooks/EgressClassGuard.hook.ts` [LifeOS/install/LIFEOS/DOCUMENTATION/Security/DataClassification.md:18-63]().

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:32-67](), [LifeOS/install/LIFEOS/DOCUMENTATION/Security/DataClassification.md:18-63]()

## Containment Zones & Privacy Architecture

Privacy is enforced through **Containment Zones**, which define exactly where sensitive data is allowed to reside and how the AI is permitted to interact with it at runtime and write-time [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:10-38]().

- **Zone Inventory**: The system maintains a central registry of sensitive zones in `hooks/lib/containment-zones.ts`, covering `user-data`, `config-secrets`, `runtime-memory`, `private-skills`, and `private-infra` [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:28-38]().
- **SystemFileGuard**: A runtime hook (`SystemFileGuard.hook.ts`) that intercepts tool use to prevent the AI from accidentally reading or writing to protected zones during development [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:10-11]().

For details on the implementation of these guards, forbidden path patterns, DLP schema, and exception whitelists, see **[Containment Zones & Privacy Architecture](#8.1)**.

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:10-38]()

## The Six-Layer Security Model & Safety Hooks

Security in LifeOS is enforced across six distinct layers to defend different system surfaces against unauthorized access, prompt injection, and accidental data exposure [LifeOS/install/LIFEOS/DOCUMENTATION/Security/SecurityModel.md:23-35]():

1.  **Structural**: No public endpoints for datastores (D1/R2/KV) [LifeOS/install/LIFEOS/DOCUMENTATION/Security/SecurityModel.md:29-29]().
2.  **Constitutional**: System prompt rules governing DA behavior (`LIFEOS_SYSTEM_PROMPT.md`) [LifeOS/install/LIFEOS/DOCUMENTATION/Security/README.md:15-15]().
3.  **Native Deny**: Permission denylist for catastrophic operations in `settings.json` [LifeOS/install/LIFEOS/DOCUMENTATION/Security/README.md:16-16]().
4.  **Deterministic Hooks**: `PreToolUse` and `PostToolUse` hooks (e.g., `Safety.hook.ts`, `EgressClassGuard.hook.ts`) [LifeOS/install/LIFEOS/DOCUMENTATION/Security/README.md:17-17]().
5.  **App / Edge Auth**: Per-route authentication on all Workers and the Pulse dashboard [LifeOS/install/LIFEOS/DOCUMENTATION/Security/SecurityModel.md:33-33]().
6.  **Release / Containment**: Shadow Release gates and content scrubbing [LifeOS/install/LIFEOS/DOCUMENTATION/Security/SecurityModel.md:34-34]().

The unified safety hook (`hooks/Safety.hook.ts`) combines command classification and external content tagging using shared logic from `hooks/lib/safety-classifier.ts` [LifeOS/install/LIFEOS/DOCUMENTATION/Security/README.md:9-18]().

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Security/SecurityModel.md:23-35](), [LifeOS/install/LIFEOS/DOCUMENTATION/Security/README.md:9-18]()

## Security Rings & Vigil Policy Enforcement

The **Security Rings** subsystem (`Rings.ts`) classifies operations based on their privilege level, forming a hierarchy of trust and access. This system works in conjunction with the VIGIL Policy/Decision gating mechanism to enforce granular security policies. Operations are evaluated against defined policies, and decisions are rendered and replayed to ensure adherence to security protocols.

For a detailed explanation of the `Rings.ts` subsystem, `policy.ts`, templates, and their interaction with VIGIL, see **[Security Rings & Vigil Policy Enforcement](#8.3)**.

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Security/SecurityModel.md:34-34]()

## Release Pipeline & Security Gates

To ensure no private data leaks from the developer's private environment into the public repository, LifeOS uses an automated **Shadow Release Pipeline** managed by `ShadowRelease.ts` [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:43-54](). This pipeline is a two-stage public release process.

The pipeline clones the private environment into an isolated shadow zone, strips all protected directories, executes over 18 validation gates, and runs backup-restore routines before publishing to the public PAI repository [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:43-54](). A critical component of this is the `leak-scan.ts` script, which scans for sensitive content, including private paths, hosts, and identity/customer terms, using a `SENSITIVE_TERMS` secret [.github/workflows/security.yml:48-55](). This is complemented by `gitleaks` for secret scanning [.github/workflows/security.yml:18-33](). The `Redact.ts` module provides deterministic scrubbing for sensitive information like home paths, names, voice IDs, and various secret shapes (tokens, API keys, emails, LAN IPs) before any data leaves a LifeOS install [LifeOS/Tools/Redact.ts:1-10, 68-81]().

For a deep dive into the gates, leak-scan allowlists, sanitization logic, and the `BackupRestore.ts` tool, see **[Shadow Release Pipeline & Security Gates](#8.2)**.

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:43-54](), [.github/workflows/security.yml:18-33](), [.github/workflows/security.yml:48-55](), [LifeOS/Tools/Redact.ts:1-10, 68-81]()

---

## Security Tooling Architecture

### Privacy Enforcement Mapping (Natural Language to Code Entity)
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A[""Never share my credentials""]
        B[""Don't leak API keys""]
        C[""Keep MEMORY private""]
        D[""Only send health data to trusted LLMs""]
    end

    subgraph "Code_Entity_Space"
        A --> P1["config-secrets zone"]
        B --> P2["SECRET_SHAPES (Redact.ts)"]
        C --> P3["runtime-memory zone"]
        D --> P4["RESTRICTED data class"]

        subgraph "hooks/lib/containment-zones.ts"
            P1 & P3 --> CZ["CONTAINMENT_ZONES"]
        end

        subgraph "LifeOS/Tools/Redact.ts"
            P2 --> RS["SECRET_SHAPES"]
        end

        subgraph "ShadowRelease.ts"
            RS --> RG["Release Gates"]
            CZ --> RG
        end

        subgraph "hooks/EgressClassGuard.hook.ts"
            P4 --> EGC["maxClassForRoute()"]
        end

        RG --> R["Public PAI Release"]
        CZ --> SG["SystemFileGuard.hook.ts"]
        EGC --> OPR["OpenRouter.ts blockade"]
    end
```
Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:28-38](), [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:70-72](), [LifeOS/install/LIFEOS/DOCUMENTATION/Security/DataClassification.md:63-63](), [LifeOS/install/LIFEOS/DOCUMENTATION/Security/DataClassification.md:81-81](), [LifeOS/Tools/Redact.ts:68-81]()

### Release Pipeline Flow
```mermaid
sequenceDiagram
    participant K as Kai_Private_Dev
    participant S as ShadowRelease.ts
    participant C as containment-zones.ts
    participant V as validate-protected.ts
    participant L as leak-scan.ts
    participant G as gitleaks
    participant R as Redact.ts
    participant P as PAI_Public_Repo

    K->>S: Trigger ShadowRelease --create
    S->>C: Load Zone Inventory
    S->>S: Apply G1-G21 Gates (Delete MEMORY, Scrub PII)
    S->>L: Run leak-scan.ts (SENSITIVE_TERMS)
    S->>G: Run gitleaks
    S->>R: Apply Redact.ts (scrub sensitive data)
    S->>V: Run validate-protected.ts
    V-->>S: Validation Success
    S->>P: Push to danielmiessler/LifeOS
```
Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:10-11](), [LifeOS/install/LIFEOS/DOCUMENTATION/Tools/Containment.md:43-54](), [.github/workflows/security.yml:18-33](), [.github/workflows/security.yml:48-55](), [LifeOS/Tools/Redact.ts:1-10, 68-81]()

### Redaction Process
```mermaid
graph TD
    A["Input Text"] --> B{Redact.ts::redact(input, ctx)}
    B --> C{Identify Home Directory}
    C --> D["Replace Home Paths with '~'"]
    D --> E{Identify SECRET_SHAPES}
    E --> F["Replace Secrets with '<kind>'"]
    F --> G{Identify Voice IDs}
    G --> H["Replace Voice IDs with '<voice-id>'"]
    H --> I{Identify Names (Principal, DA, User)}
    I --> J["Replace Names with '<name>' / '<user>'"]
    J --> K{Identify Hostnames}
    K --> L["Replace Hostnames with '<host>'"]
    L --> M["Redacted Text"]
    M --> N{Redact.ts::leaks(text, ctx)}
    N --> O["List of Unredacted Leaks"]
```
Sources: [LifeOS/Tools/Redact.ts:88-108](), [LifeOS/Tools/Redact.ts:121-131]()

---


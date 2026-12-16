<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · page 7 User Context & Identity · fetched 2026-11-19 -->

# User Context & Identity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LifeOS/Tools/RenderIdentity.ts](LifeOS/Tools/RenderIdentity.ts)
- [LifeOS/Tools/ScaffoldUser.ts](LifeOS/Tools/ScaffoldUser.ts)

</details>



The **User Context & Identity** system is the foundation of LifeOS, providing the necessary data to transform a generic LLM into a deeply personalized Digital Assistant (DA). This system resides primarily within the `USER/` directory and is responsible for defining who the user is (the Principal), who the assistant is (the DA), and the philosophical framework (**TELOS**) that governs their interaction.

This data is loaded at session start and governed by the system/user separation contract enforced via installation tools like `ScaffoldUser.ts` and `RenderIdentity.ts`, ensuring that every recommendation, action, and thought process is aligned with the user's specific worldview and goals.

## Identity Architecture

The system distinguishes between two primary identities: the **Principal** (the human user) and the **Digital Assistant** (the AI entity). These identities are defined in Markdown, JSON, and TOML files that serve as the source of truth for the system's personality and behavioral constraints. The separation between system templates and user data is maintained via dedicated tools.

### The Identity Stack

| Component | File/Directory | Role |
| :--- | :--- | :--- |
| **Principal Identity** | `USER/PRINCIPAL/PRINCIPAL_IDENTITY.md` | Defines the user's name, role, location, and worldview. |
| **DA Identity** | `USER/DIGITAL_ASSISTANT/DA_IDENTITY.md` | Defines the DA's name, voice ID, personality, and writing style. |
| **TELOS** | `USER/TELOS/` | The philosophical spine (Mission, Goals, Beliefs, Wisdom, Challenges, Models). |
| **Credentials** | `USER/CONFIG/LIFEOS_CONFIG.toml` | Private store for API keys and sensitive integration configuration. |
| **Settings Overlay** | `USER/CONFIG/settings.user.json` | Deep-merge overlay for system-level settings and permissions. |

### Identity Ingestion & Separation Flow

This diagram illustrates how natural language identity files in the `USER/` directory are mapped and managed across the system/user boundary by code entities like `ScaffoldUser.ts` and `RenderIdentity.ts`.

**Identity Ingestion & Separation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (\"USER/\")"
        PI["PRINCIPAL_IDENTITY.md"]
        DI["DA_IDENTITY.md"]
        T_DIR["TELOS/ Directory"]
        SUJ["settings.user.json"]
    end

    subgraph "Code Entity Space (\"LifeOS Runtime & Tools\")"
        SU["ScaffoldUser.ts"]
        RI["RenderIdentity.ts"]
        MS["MergeSettings.ts"]
        SS["SessionStart Hook"]
    end

    PI --> RI
    DI --> RI
    T_DIR --> SS
    SUJ --> MS
    SU -->|"copyMissing"| RI
    RI -->|"substituteTree"| SS
```
Sources: [LifeOS/Tools/RenderIdentity.ts:104-120](), [LifeOS/Tools/ScaffoldUser.ts:10-23]()

---

## Principal Identity & TELOS

The **Principal Identity** defines the static attributes of the user, while **TELOS** provides the dynamic philosophical framework. TELOS functions as the algorithm's operational North Star, ensuring that recommendations align with the user's long-term objectives.

*   **Principal Identity:** Contains the core profile of the user, including professional context and communication preferences. These are processed by `RenderIdentity.ts` to fill placeholders across the LifeOS tree [LifeOS/Tools/RenderIdentity.ts:3-20]().
*   **TELOS System:** A structured directory containing Mission, Goals, Beliefs, Wisdom, Challenges, and Mental Models.
*   **User Scaffolding:** Initialized via `ScaffoldUser.ts` which copies missing template files into the user's private data home without overwriting existing user content [LifeOS/Tools/ScaffoldUser.ts:10-14]().

For a deep dive into the mission-driven architecture, see [Principal Identity & TELOS](#7.1).

Sources: [LifeOS/Tools/ScaffoldUser.ts:10-14](), [LifeOS/Tools/RenderIdentity.ts:3-20]()

---

## DA Identity & Skill Customizations

The **DA Identity** defines the AI assistant's persona, including voice configurations and behavioral overrides. `RenderIdentity.ts` uses values from `LIFEOS_CONFIG.toml` to substitute placeholders like `{{DA_NAME}}` and `{{PRIMARY_VOICE_ID}}` across the system [LifeOS/Tools/RenderIdentity.ts:48-52]().

### Skill Customizations & Overrides
LifeOS uses a merge-on-runtime strategy for customizations. While public skills provide base functionality, the `USER/SKILLCUSTOMIZATIONS/` directory allows users to override or extend these skills with private data without modifying the core codebase.

### Configuration & Credentials
The system manages sensitive data and links through explicit contracts:
1.  **LIFEOS_CONFIG.toml:** Located in `USER/CONFIG/`, this file acts as the primary typed credentials store for system integrations. `RenderIdentity.ts` resolves identity variables from this file [LifeOS/Tools/RenderIdentity.ts:108-108]().
2.  **Identity Rendering Contract:** Managed by `RenderIdentity.ts`, which fills identity placeholders across LifeOS-owned roots like `hooks`, `commands`, and `LIFEOS/ALGORITHM` [LifeOS/Tools/RenderIdentity.ts:37-45]().

### Configuration & Context Overlay Mapping

This diagram illustrates how configuration files in Natural Language/TOML Space map to runtime load procedures in Code Entity Space.

**Configuration & Context Overlay Mapping**
```mermaid
graph LR
    subgraph "Natural Language & Config Space"
        SUJ["settings.user.json"]
        LC_TOML["LIFEOS_CONFIG.toml"]
        DA_ID["DA_IDENTITY.md"]
    end

    subgraph "Code Entity Space (\"Tools & Runtime\")"
        MS["MergeSettings.ts"]
        RI["RenderIdentity.ts"]
        SU["ScaffoldUser.ts"]
    end

    SUJ --> MS
    LC_TOML --> RI
    DA_ID --> RI
```
Sources: [LifeOS/Tools/RenderIdentity.ts:108-108](), [LifeOS/Tools/ScaffoldUser.ts:50-65]()

For details on configuring your DA's personality and managing credentials, see [DA Identity & Skill Customizations](#7.2).

Sources: [LifeOS/Tools/RenderIdentity.ts:48-52](), [LifeOS/Tools/RenderIdentity.ts:37-45]()

---

## Relationship to the LifeOS Algorithm

User context is injected into the LifeOS Algorithm during session initialization. By scaffolding the `USER/` directory and executing setup tools like `ScaffoldUser.ts` and `RenderIdentity.ts`, the system enforces a strict system/user separation contract.

1.  **Separation & Scaffolding:** `ScaffoldUser.ts` provisions user files safely [LifeOS/Tools/ScaffoldUser.ts:10-14](), and `RenderIdentity.ts` fills identity placeholders across the system [LifeOS/Tools/RenderIdentity.ts:3-20]().
2.  **Context Injection:** Runtime hooks read identity and TELOS files to tailor assistant behavior to the specific Principal and DA.
3.  **Execution:** The algorithm evaluates proposed actions against the user's stored identity constraints and goals.

Sources: [LifeOS/Tools/RenderIdentity.ts:3-20](), [LifeOS/Tools/ScaffoldUser.ts:10-14]()

---


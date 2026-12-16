<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 5 Design Systems · fetched 2026-11-19 -->

# Design Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/runtimes/defs/codex.ts](apps/daemon/src/runtimes/defs/codex.ts)
- [apps/daemon/src/runtimes/detection.ts](apps/daemon/src/runtimes/detection.ts)
- [apps/daemon/src/runtimes/local-profiles.ts](apps/daemon/src/runtimes/local-profiles.ts)
- [apps/daemon/src/runtimes/types.ts](apps/daemon/src/runtimes/types.ts)
- [apps/daemon/tests/runtimes/codex-resume-args.test.ts](apps/daemon/tests/runtimes/codex-resume-args.test.ts)
- [apps/daemon/tests/runtimes/detection-resilience.test.ts](apps/daemon/tests/runtimes/detection-resilience.test.ts)
- [apps/daemon/tests/runtimes/probe-ghost-cli.test.ts](apps/daemon/tests/runtimes/probe-ghost-cli.test.ts)
- [apps/daemon/tests/runtimes/registry-and-args.test.ts](apps/daemon/tests/runtimes/registry-and-args.test.ts)
- [apps/web/src/components/DesignSystemFlow.tsx](apps/web/src/components/DesignSystemFlow.tsx)
- [apps/web/src/components/DesignSystemsTab.tsx](apps/web/src/components/DesignSystemsTab.tsx)
- [apps/web/src/components/MissingBrandFontsBanner.tsx](apps/web/src/components/MissingBrandFontsBanner.tsx)
- [apps/web/src/components/workspace/SideChatTab.tsx](apps/web/src/components/workspace/SideChatTab.tsx)
- [apps/web/src/runtime/in-project-link.ts](apps/web/src/runtime/in-project-link.ts)
- [apps/web/src/styles/design-system-flow.css](apps/web/src/styles/design-system-flow.css)
- [apps/web/tests/components/AssistantMessage.linkClick.test.tsx](apps/web/tests/components/AssistantMessage.linkClick.test.tsx)
- [apps/web/tests/components/DesignSystemFlow.test.tsx](apps/web/tests/components/DesignSystemFlow.test.tsx)
- [apps/web/tests/components/DesignSystemsTab.test.tsx](apps/web/tests/components/DesignSystemsTab.test.tsx)
- [apps/web/tests/components/FileWorkspace.design-system.test.tsx](apps/web/tests/components/FileWorkspace.design-system.test.tsx)
- [apps/web/tests/components/FileWorkspace.sideChatLinkRouting.test.tsx](apps/web/tests/components/FileWorkspace.sideChatLinkRouting.test.tsx)
- [apps/web/tests/components/MissingBrandFontsBanner.test.tsx](apps/web/tests/components/MissingBrandFontsBanner.test.tsx)
- [apps/web/tests/components/workspace/SideChatTab.test.tsx](apps/web/tests/components/workspace/SideChatTab.test.tsx)
- [apps/web/tests/runtime/in-project-link.test.ts](apps/web/tests/runtime/in-project-link.test.ts)
- [design-systems/_schema/AGENTS.md](design-systems/_schema/AGENTS.md)
- [design-systems/_schema/manifest.schema.ts](design-systems/_schema/manifest.schema.ts)
- [packages/contracts/esbuild.config.mjs](packages/contracts/esbuild.config.mjs)
- [packages/contracts/src/api/registry.ts](packages/contracts/src/api/registry.ts)
- [packages/contracts/tests/package-runtime.test.ts](packages/contracts/tests/package-runtime.test.ts)
- [scripts/check-design-system-manifests.ts](scripts/check-design-system-manifests.ts)

</details>



The **Design Systems** subsystem enables defining, managing, and applying visual and interaction design languages for generated artifacts in Open Design. It relies principally on a portable Markdown-based format, `DESIGN.md`, which captures brand and style guidelines in natural language and tokenized values. This allows the AI agent to reskin any Skill’s output by injecting active design system constraints into the prompt stack.

For comprehensive technical details, see the child pages:
- [DESIGN.md Schema & Integration](#5.1)
- [Bundled Design Systems Catalog](#5.2)

---

## The DESIGN.md Concept

A `DESIGN.md` file serves as the canonical, human-readable specification of a design system. Rather than traditional code-centric style libraries, Open Design enforces a structured format to cover the full design language with prose, structured tokens, and example components.

Each compliant `DESIGN.md` organizes design information into distinct sections covering atmosphere, color, typography, spacing, layout, components, motion, voice, and anti-patterns.

Sources: [design-systems/README.md:99-112](), [apps/web/src/runtime/design-md-parse.ts:1-20]()

---

## The Project Shape (v0.8.0+)

Design systems are treated as portable packages with a structured **project shape**. This includes machine-readable manifests and derived assets that ensure the agent and the renderer stay in sync.

- `manifest.json`: Owns stable discovery metadata, provenance, and declared package paths [design-systems/README.md:17-46]().
- `tokens.css`: The canonical compiled semantic-token stylesheet containing the CSS variables injected into artifacts [design-systems/README.md:20-20]().
- `components.html`: A standalone HTML fixture illustrating the system's styled components [design-systems/README.md:69-69]().
- `components.manifest.json`: A derived component/token index used to inform the agent about available UI patterns [design-systems/README.md:70-70]().
- `design-tokens.json`: An optional machine-readable JSON representation of the tokens [design-systems/README.md:71-71]().

Sources: [design-systems/README.md:7-96](), [scripts/check-design-system-manifests.ts:1-155](), [design-systems/_schema/AGENTS.md:31-50]()

---

## Resolution and Injection by the Daemon

The daemon resolves design systems by scanning the `design-systems/` (bundled) and `user-design-systems/` (custom) directories. It handles visibility logic via `server-services.ts`, ensuring team-shared systems are accessible to authorized members [apps/daemon/src/design-systems/server-services.ts:88-143]().

When a generation job starts, the daemon injects the `DESIGN.md` prose and the `tokens.css` variables into the agent's context. The `DesignSystemFlow` component in the frontend orchestrates the creation and management of design systems, including handling GitHub imports and managing generation jobs [apps/web/src/components/DesignSystemFlow.tsx:1-178]().

### Design System Resolution Pipeline
```mermaid
graph TD
    subgraph "FilesystemSpace[Natural Language Space]"
        A["design-systems/stripe/DESIGN.md"]
        B["design-systems/stripe/tokens.css"]
        C["design-systems/stripe/manifest.json"]
    end

    subgraph "DaemonLogic[Daemon Logic apps/daemon/src/routes/design-systems.ts]"
        D["listAllDesignSystems"]
        E["readAvailableDesignSystem"]
        F["renderDesignSystemPreview"]
        G["syncUserDesignSystemAssetsFromWorkspace"]
        H["createDesignSystemDraft"]
        I["updateDesignSystemDraft"]
        J["fetchDesignSystemGenerationJob"]
    end

    subgraph "CodeEntitySpace[Code Entity Space Prompt Stack]"
        K["DESIGN_SYSTEM_PROMPT"]
        L["tokens.css"]
        M["components.manifest.json"]
    end

    A --> E
    C --> D
    B --> L
    E --> K
    D --> F
    G --> B
    H --> D
    I --> D
    J --> D
```

Sources: [apps/daemon/src/routes/design-systems.ts:61-150](), [apps/daemon/src/design-systems/server-services.ts:145-188](), [apps/web/src/components/DesignSystemFlow.tsx:1-178]()

---

## Resolution and Prompt Injection

The daemon plays a crucial role in resolving design systems and injecting their content into the agent's prompt. This process ensures that the AI agent is aware of the design system's constraints and guidelines during artifact generation.

### Design System Resolution and Prompt Injection Flow
```mermaid
graph TD
    subgraph "Frontend (apps/web)"
        A[("DesignSystemFlow / DesignSystemsTab")] --> B{User Selects Design System}
        B --> C[("createDesignSystemDraft / updateDesignSystemDraft")]
    end

    subgraph "Daemon (apps/daemon)"
        C --> D[("registry.ts:createDesignSystemDraft")]
        D --> E[("design-systems/server-services.ts:resolveDesignSystem")]
        E --> F[("design-systems/server-services.ts:readDesignSystemContent")]
        F --> G[("prompts/prompt-composition.ts:injectDesignSystem")]
        G --> H[("runtimes/types.ts:RuntimeAgentDef.buildArgs")]
    end

    subgraph "Agent CLI"
        H --> I[("Agent CLI Process")]
    end

    subgraph "Design System Files"
        J["DESIGN.md"]
        K["tokens.css"]
        L["manifest.json"]
    end

    J --> F
    K --> F
    L --> E

    G -- "Injects prose and tokens" --> H
    H -- "Receives structured prompt" --> I
```

The `DesignSystemFlow` component [apps/web/src/components/DesignSystemFlow.tsx:1-178]() and `DesignSystemsTab` [apps/web/src/components/DesignSystemsTab.tsx:1-200]() in the frontend are responsible for user interaction, allowing users to select, create, and manage design systems. The daemon's `registry.ts` and `design-systems/server-services.ts` modules handle the backend logic for resolving and reading design system content. The `prompt-composition.ts` module then injects this content into the agent's prompt, which is finally consumed by the agent CLI via `RuntimeAgentDef.buildArgs` [apps/daemon/src/runtimes/types.ts:156-159]().

Sources: [apps/web/src/components/DesignSystemFlow.tsx:1-178](), [apps/web/src/components/DesignSystemsTab.tsx:1-200](), [apps/daemon/src/runtimes/types.ts:156-159](), [packages/contracts/esbuild.config.mjs:26-28]()

---

## The 150+ Bundled Design Systems Catalog

Open Design ships with a vast catalog of built-in systems organized by category in the UI to help users select the appropriate aesthetic for their project [design-systems/README.md:7-7]().

| Category | Description | Key Examples |
| :--- | :--- | :--- |
| **Starter** | Hand-authored base systems | Neutral Modern, Atelier Zero, Kami |
| **AI & LLM** | Modern AI brand aesthetics | Claude, Mistral, xAI |
| **Developer Tools** | Developer-centric interfaces | Vercel, GitHub, Cursor |
| **Productivity & SaaS** | Productivity and enterprise tools | Linear, Notion, Slack |
| **Fintech & Crypto** | Financial and crypto styles | Stripe, Coinbase |

The `DesignSystemsTab` component manages filtering, state, and rendering of these systems [apps/web/src/components/DesignSystemsTab.tsx:77-124]().

### Association of System Categories to Code Identifiers
```mermaid
graph LR
    subgraph "SystemCatalog[System Catalog]"
        S1["NeutralModern"]
        S2["Stripe"]
        S3["Linear"]
    end

    subgraph "CodeIdentifiers[Code Identifiers apps/web/src/components/DesignSystemsTab.tsx]"
        C1["id: default"]
        C2["category: Fintech & Crypto"]
        C3["category: Productivity & SaaS"]
        C4["DesignSystemCollection: official"]
    end

    S1 --- C1
    S2 --- C2
    S3 --- C3
    S1 & S2 & S3 --- C4
```

Sources: [apps/web/src/components/DesignSystemsTab.tsx:77-124](), [design-systems/README.md:77-88]()

---

## Related Child Pages

- **[DESIGN.md Schema & Integration](#5.1)** — The 9-section format, tokens.css and components manifest contracts, daemon parsing and prompt injection, DesignSystemFlow/DesignSystemsTab UI, generation jobs, GitHub import, and missing-brand-font handling.
- **[Bundled Design Systems Catalog](#5.2)** — Catalog of the bundled systems under design-systems/ organized by category, the _schema/ definition, preview/source/system directory shape, and the hand-authored starters (default, warm-editorial, atelier-zero, kami).

Sources: [design-systems/README.md:1-144](), [apps/web/src/components/DesignSystemsTab.tsx:1-200]()

---


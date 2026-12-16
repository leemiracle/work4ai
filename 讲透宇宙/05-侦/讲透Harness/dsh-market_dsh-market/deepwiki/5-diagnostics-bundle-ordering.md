<!-- source: DeepWiki mcp.deepwiki.com · repo dsh-market/dsh-market · page 5 Diagnostics & Bundle Ordering · fetched 2026-11-13 -->

# Diagnostics & Bundle Ordering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.js](client/client.js)
- [src/check.ts](src/check.ts)
- [src/client/Diagnostics.tsx](src/client/Diagnostics.tsx)
- [src/order.ts](src/order.ts)
- [tests/check.spec.ts](tests/check.spec.ts)
- [tests/client/diagnostics-panels.spec.tsx](tests/client/diagnostics-panels.spec.tsx)

</details>



The **Diagnostics & Bundle Ordering** system provides a comprehensive analysis of the active DSH profile's health and composition. It detects boot-breaking conflicts, such as duplicate loader entry IDs or multi-version core package shadowing, and manages the relative load order of community plugins using a constraint-based system.

### System Overview

The diagnostics system is split between a server-side analysis engine (`src/check.ts`) and a client-side UI (`src/client/Diagnostics.tsx`). The analysis engine simulates the `@deepseek-ai/dsh-app-boot` sequence to predict exactly how the profile will behave at runtime.

#### Data Flow: Analysis to UI
The following diagram illustrates how the system transitions from raw filesystem data to the structured `CheckReport` displayed in the browser.

**Profile Analysis Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User views Diagnostics Tab"]
        Report["Check Report UI"]
    end

    subgraph "Code Entity Space"
        Analyze["analyzeProfile() in src/check.ts"]
        Compose["composeLayers() simulation"]
        Route["GET /dsh-market/check"]
        ReactComp["Diagnostics Component"]
    end

    User --> ReactComp
    ReactComp -- "fetch()" --> Route
    Route -- "invokes" --> Analyze
    Analyze -- "reads" --> PJSON["package.json"]
    Analyze -- "reads" --> Patch["cordis.patch.yml"]
    Analyze --> Compose
    Compose -- "returns" --> ReportData["CheckReport Object"]
    ReportData --> ReactComp
    ReactComp --> Report
```
Sources: [src/check.ts:141-157](), [src/client/Diagnostics.tsx:183-190](), [src/check.ts:27-32]()

---

### Profile Composition Analysis

The core of the diagnostics system is `analyzeProfile`, which builds a `CheckReport`. This report identifies several classes of issues:
*   **Bundle Stack Resolution**: Classifies bundles as `official` (in-box) or `community` (installed via market). [src/check.ts:50-55]()
*   **Duplicate IDs**: Detects when multiple layers try to insert the same loader ID, which causes DSH boot failures. [src/check.ts:85-90]()
*   **Shadowing Names**: Identifies different plugins using the same registration name. [src/check.ts:118-130]()
*   **Core Shadowing**: Detects if a plugin has accidentally bundled a core package like `@deepseek-ai/dsh`, which can break tool calls. [src/check.ts:13-18]()

For details on the simulation engine and SemVer resolution, see [Profile Composition Analysis](#5.1).

---

### Bundle Load Order & Trial Validation

DSH plugins often have inter-dependencies that require a specific load order. The market provides a UI for reordering community bundles, backed by a constraint solver.

*   **Constraint Rules**: Plugins declare `before` and `after` requirements in their `package.json` under `dsh.bundle.order`. [src/order.ts:47-53]()
*   **Kahn's Algorithm**: The system can suggest a valid order that satisfies all declared rules using topological sorting. [src/order.ts:208-215]()
*   **Trial Validation**: Before writing to the profile's `package.json`, the system validates the new order to ensure no rules are violated. [src/order.ts:166-180]()

**Ordering Logic Integration**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UI["Drag & Drop UI"]
        Apply["Apply Order Button"]
    end

    subgraph "Code Entity Space"
        Order["src/order.ts"]
        Suggest["suggestOrder()"]
        Validate["validateOrder()"]
        Write["writeFileAtomic()"]
        POST["POST /dsh-market/bundle-order"]
    end

    UI -- "Local Draft" --> UI
    Apply -- "Trigger" --> POST
    POST -- "Calls" --> Validate
    Validate -- "If OK" --> Write
    Suggest -- "Auto-fix" --> UI
```
Sources: [src/order.ts:166-167](), [src/order.ts:32-36](), [tests/client/diagnostics-panels.spec.tsx:139-140]()

For details on the ordering algorithm and atomic manifest writes, see [Bundle Load Order & Trial Validation](#5.2).

---

### AI Fix & Diagnostic Prompts

For complex issues that cannot be resolved automatically (e.g., peer dependency mismatches or multi-version conflicts), the market includes an **AI Fix** feature.

*   **Prompt Generation**: Converts the `CheckReport` into a structured Markdown prompt optimized for LLMs.
*   **Clipboard Integration**: Uses the Clipboard API to allow users to paste the diagnostic data directly into an AI assistant. [src/client/Diagnostics.tsx:5-6]()
*   **Conservative Scope**: The generated prompts include instructions to minimize changes to the profile's stability.

For details on the prompt templates and agent instructions, see [AI Fix & Diagnostic Prompts](#5.3).

---

### Diagnostic Interface Components

The `Diagnostics` component in `src/client/Diagnostics.tsx` organizes findings into collapsible sections.

| Section | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Bundle Stack** | `BundleLayer` | Shows the resolved load order and source of every layer. |
| **Conflicts** | `DuplicateId` | Lists IDs that will cause the host to crash on boot. |
| **Ordering** | `OrderConflict` | Interactive panel for resolving `before`/`after` violations. |
| **Environment** | `MultiVersion` | Detects duplicated core libraries in `pnpm-lock.yaml`. |

Sources: [src/client/Diagnostics.tsx:22-100](), [src/check.ts:141-157]()

---


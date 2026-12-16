<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/design.md · extra page Built-in Rules Reference · fetched 2026-11-19 -->

# Built-in Rules Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/linter/linter/rules/broken-ref.ts](packages/cli/src/linter/linter/rules/broken-ref.ts)
- [packages/cli/src/linter/linter/rules/contrast-ratio.ts](packages/cli/src/linter/linter/rules/contrast-ratio.ts)
- [packages/cli/src/linter/linter/rules/levenshtein.test.ts](packages/cli/src/linter/linter/rules/levenshtein.test.ts)
- [packages/cli/src/linter/linter/rules/levenshtein.ts](packages/cli/src/linter/linter/rules/levenshtein.ts)
- [packages/cli/src/linter/linter/rules/missing-typography.test.ts](packages/cli/src/linter/linter/rules/missing-typography.test.ts)
- [packages/cli/src/linter/linter/rules/missing-typography.ts](packages/cli/src/linter/linter/rules/missing-typography.ts)
- [packages/cli/src/linter/linter/rules/omitted.ts](packages/cli/src/linter/linter/rules/omitted.ts)
- [packages/cli/src/linter/linter/rules/orphaned-tokens.test.ts](packages/cli/src/linter/linter/rules/orphaned-tokens.test.ts)
- [packages/cli/src/linter/linter/rules/orphaned-tokens.ts](packages/cli/src/linter/linter/rules/orphaned-tokens.ts)
- [packages/cli/src/linter/linter/rules/section-order.ts](packages/cli/src/linter/linter/rules/section-order.ts)
- [packages/cli/src/linter/linter/rules/token-like-ignored.ts](packages/cli/src/linter/linter/rules/token-like-ignored.ts)
- [packages/cli/src/linter/linter/rules/token-summary.ts](packages/cli/src/linter/linter/rules/token-summary.ts)
- [packages/cli/src/linter/linter/rules/unknown-key.test.ts](packages/cli/src/linter/linter/rules/unknown-key.test.ts)
- [packages/cli/src/linter/linter/rules/unknown-key.ts](packages/cli/src/linter/linter/rules/unknown-key.ts)

</details>



This page provides a detailed technical reference for the eleven built-in linting rules provided by the `@google/design.md` CLI. These rules are executed during the `lint` command to validate the structural integrity, accessibility, and completeness of a `DESIGN.md` file.

The linter operates on the `DesignSystemState` produced by the `ModelHandler` [packages/cli/src/linter/model/handler.ts](). Each rule is defined as a `RuleDescriptor` [packages/cli/src/linter/linter/rules/types.ts]() containing a `run` function that returns an array of `RuleFinding` objects.

## Rule Execution Pipeline

The following diagram illustrates how rules interact with the resolved design system state and the symbol table to generate findings.

**Linter Rule Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space: Model"
        A["DesignSystemState"] --> B["colors: Map"]
        A --> C["typography: Map"]
        A --> D["components: Map"]
        A --> E["symbolTable: Map"]
        A --> U["unknownKeys: string[]"]
    end

    subgraph "Natural Language Space: Built-in Rules"
        F["broken-ref"]
        G["contrast-ratio"]
        H["orphaned-tokens"]
        I["missing-primary"]
        UK["unknown-key"]
        TLI["token-like-ignored"]
        OM["omitted"]
    end

    B & D & E --> F
    B & D --> G
    E & D --> H
    B --> I
    U --> UK
    U --> TLI
    A --> OM

    F --> J["RuleFinding (Error)"]
    G --> K["RuleFinding (Warning)"]
    H --> L["RuleFinding (Warning)"]
    I --> M["RuleFinding (Warning)"]
    UK --> N["RuleFinding (Warning)"]
    TLI --> O["RuleFinding (Warning)"]
    OM --> P["RuleFinding (Info/Warning)"]

    style J stroke-dasharray: 5 5
    style K stroke-dasharray: 5 5
```
Sources: [packages/cli/src/linter/linter/rules/types.ts:1-56](), [packages/cli/src/linter/model/spec.ts:1-100]()

---

## 1. broken-ref
**Default Severity:** `error` (for unresolved refs) / `warning` (for unknown sub-tokens)

Checks for references within component definitions that do not resolve to a valid token in the design system. It also validates that the keys used in component definitions are recognized sub-tokens.

*   **Logic:** Iterates through `state.components` and checks the `unresolvedRefs` list populated by the `ModelHandler` [packages/cli/src/linter/linter/rules/broken-ref.ts:24-31]().
*   **Sub-token Validation:** Compares component property keys against `VALID_COMPONENT_SUB_TOKENS` [packages/cli/src/linter/linter/rules/broken-ref.ts:34-42]().

| Finding Type | Path | Message Example |
| :--- | :--- | :--- |
| **Error** | `components.button` | "Reference {colors.accent} does not resolve to any defined token." |
| **Warning** | `components.card.padding` | "'padding' is not a recognized component sub-token." |

Sources: [packages/cli/src/linter/linter/rules/broken-ref.ts:1-53](), [packages/cli/src/linter/linter/rules/broken-ref.test.ts:19-55]()

---

## 2. contrast-ratio
**Default Severity:** `warning`

Validates that `backgroundColor` and `textColor` pairs defined within components meet the WCAG AA minimum contrast ratio of **4.5:1**.

*   **Implementation:** For every component, it extracts `backgroundColor` and `textColor`. It uses the `contrastRatio` utility [packages/cli/src/linter/model/handler.ts]() to calculate the luminance difference between the two resolved colors [packages/cli/src/linter/linter/rules/contrast-ratio.ts:25-44]().

**Contrast Check Logic**
```mermaid
graph LR
    subgraph "Code Entity Space: contrast-ratio.ts"
        A["contrastCheck()"] --> B["resolveToColor()"]
        B --> C["contrastRatio(bg, text)"]
        C --> D{"ratio < 4.5?"}
        D -- "Yes" --> E["RuleFinding"]
    end
```
Sources: [packages/cli/src/linter/linter/rules/contrast-ratio.ts:1-60](), [packages/cli/src/linter/linter/rules/contrast-ratio.test.ts:19-42]()

---

## 3. orphaned-tokens
**Default Severity:** `warning`

Identifies color tokens that are defined in the `colors` section but never referenced by any component. This helps maintain a lean design system.

*   **MD3 Family Awareness:** The rule avoids flagging tokens that belong to a referenced Material Design 3 family. For example, if `primary` is used, its siblings like `on-primary` or `primary-container` are considered "in-use" [packages/cli/src/linter/linter/rules/orphaned-tokens.ts:76-85]().
*   **Logic:** 
    1.  Aggregates all values used in `state.components`.
    2.  Looks up those values in the `state.symbolTable` to find their canonical paths [packages/cli/src/linter/linter/rules/orphaned-tokens.ts:63-74]().
    3.  Filters out standard MD3 families (`primary`, `secondary`, `surface`, etc.) [packages/cli/src/linter/linter/rules/orphaned-tokens.ts:46-54]().
    4.  Compares remaining used paths against the keys in `state.colors` [packages/cli/src/linter/linter/rules/orphaned-tokens.ts:88-98]().

Sources: [packages/cli/src/linter/linter/rules/orphaned-tokens.ts:1-108](), [packages/cli/src/linter/linter/rules/orphaned-tokens.test.ts:37-134]()

---

## 4. missing-primary
**Default Severity:** `warning`

Ensures that if a `colors` section exists, a token named `primary` is defined. The `primary` color is critical for downstream agents to generate themed variants (e.g., primary-container, on-primary).

Sources: [packages/cli/src/linter/linter/rules/missing-primary.ts:1-37]()

---

## 5. missing-typography
**Default Severity:** `warning`

Warns when a design system defines colors but lacks a `typography` section. Without explicit typography, implementation agents will fall back to default fonts, losing design intent.

*   **Logic:** Checks if `state.typography.size === 0` while `state.colors.size > 0`. The rule stays silent if `typography` is explicitly listed in the `omitted` frontmatter field [packages/cli/src/linter/linter/rules/missing-typography.ts:23-35]().

Sources: [packages/cli/src/linter/linter/rules/missing-typography.ts:1-44](), [packages/cli/src/linter/linter/rules/missing-typography.test.ts:44-50]()

---

## 6. missing-sections
**Default Severity:** `info`

Notes when optional YAML sections like `spacing` or `rounded` are absent. This is treated as `info` rather than a `warning` because design systems may intentionally omit these.

Sources: [packages/cli/src/linter/linter/rules/missing-sections.ts:1-44]()

---

## 7. section-order
**Default Severity:** `warning`

Validates that the Markdown H2 sections follow the canonical order defined in the specification.

Sources: [packages/cli/src/linter/linter/rules/section-order.ts]()

---

## 8. token-summary
**Default Severity:** `info`

Provides a high-level count of all tokens defined in the system.

Sources: [packages/cli/src/linter/linter/rules/token-summary.ts]()

---

## 9. unknown-key
**Default Severity:** `warning`

Detects potential typos in top-level YAML frontmatter keys by comparing unknown keys against the official schema (`colors`, `typography`, `spacing`, etc.).

*   **Algorithm:** Uses the **Levenshtein distance** algorithm [packages/cli/src/linter/linter/rules/levenshtein.ts:16-30]() to calculate the edit distance between strings.
*   **Threshold:** Only warns if the distance is $\le 2$ (e.g., `colours` $\rightarrow$ `colors` is distance 1) [packages/cli/src/linter/linter/rules/unknown-key.ts:21-54]().
*   **Performance:** Short-circuits the calculation if the length difference between the two strings already exceeds the threshold [packages/cli/src/linter/linter/rules/unknown-key.ts:41]().

Sources: [packages/cli/src/linter/linter/rules/unknown-key.ts:1-66](), [packages/cli/src/linter/linter/rules/unknown-key.test.ts:23-61]()

---

## 10. token-like-ignored
**Default Severity:** `warning`

Warns when an unrecognized top-level key contains data that looks like design tokens (e.g., hex colors, CSS dimensions). These keys are ignored by exporters and should be moved under a valid schema key.

*   **Token-like Heuristics:** A map is "token-like" if it contains leaf values matching `HEX_COLOR_RE` or `CSS_DIMENSION_RE`, or if it uses typography property keys like `fontFamily` or `fontSize` [packages/cli/src/linter/linter/rules/token-like-ignored.ts:40-72]().
*   **Logic:** Iterates through `state.unknownKeys` and inspects their values using `isTokenLikeMap` [packages/cli/src/linter/linter/rules/token-like-ignored.ts:79-98]().

Sources: [packages/cli/src/linter/linter/rules/token-like-ignored.ts:1-108]()

---

## 11. omitted
**Default Severity:** `info` / `warning`

Validates the `omitted` frontmatter field, which allows authors to explicitly declare that a section is missing.

*   **Findings:**
    *   **Info:** Emitted when a section is correctly declared as omitted [packages/cli/src/linter/linter/rules/omitted.ts:55-62]().
    *   **Warning (unknown-omission):** Emitted if the section name in the `omitted` list is not a valid schema section [packages/cli/src/linter/linter/rules/omitted.ts:30-37]().
    *   **Warning (redundant-omission):** Emitted if a section is listed as omitted but tokens for that section are actually defined in the YAML [packages/cli/src/linter/linter/rules/omitted.ts:41-54]().

Sources: [packages/cli/src/linter/linter/rules/omitted.ts:1-74]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo chuspeeism/dashi-ppt-skill · page 4 Prop Contracts & Validation · fetched 2026-11-19 -->

# Prop Contracts & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs](skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs)
- [skills/dashi-ppt/project/scripts/write-safe-props.mjs](skills/dashi-ppt/project/scripts/write-safe-props.mjs)
- [skills/dashi-ppt/project/src/prop-contract-core.mjs](skills/dashi-ppt/project/src/prop-contract-core.mjs)

</details>



The Prop Contract system is the governance layer that mediates between the LLM (Agent) and the React-based slide components. It ensures that any data written into `goal.json` adheres to the structural, numeric, and content constraints defined by the theme layouts. This system prevents the agent from "hallucinating" non-existent props or exceeding the visual capacity of a slide.

### Relationship Between Natural Language & Code Entities

The following diagram illustrates how the abstract "Prop Contract" bridges the gap between the Agent's natural language intent and the concrete code entities that enforce validation.

**Prop Contract Mediation Flow**
```mermaid
graph TD
  subgraph "Natural Language Space (Agent)"
    A["Agent Intent (JSON)"]
    B["Fill Plan (Instructions)"]
  end

  subgraph "Code Entity Space (System)"
    C["createContract"]
    D["defaultProps"]
    E["controls"]
    F["validateGoalSpec"]
    G["normalizeSlidePropsForContract"]
  end

  A -->|Validated by| F
  B -->|Derived from| C
  C -->|Reads| D
  C -->|Reads| E
  F -->|Invokes| G
  G -->|Matches against| C
```
**Sources:** [skills/dashi-ppt/project/src/prop-contract-core.mjs:45-75](), [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-29]()

---

## 4.1 Prop Contract Core
The core module defines the schema of a "Contract." A contract is derived from a layout's `defaultProps` and its `controls` (interactive GUI elements defined in the theme). It establishes rules for:
*   **Array Bindings**: Mapping count variables (e.g., `itemCount`) to data arrays (e.g., `items[]`) using `COUNT_ARRAY_BINDINGS` [skills/dashi-ppt/project/src/prop-contract-core.mjs:15-41]().
*   **Content Identification**: Distinguishing between content fields (text/media) and non-content fields (styles/IDs) via `NON_CONTENT_FIELD_PATTERN` [skills/dashi-ppt/project/src/prop-contract-core.mjs:11-11]().
*   **Media Detection**: Identifying media-related keys using `MEDIA_ARRAY_KEYS` [skills/dashi-ppt/project/src/prop-contract-core.mjs:9-9]().

For details, see [Prop Contract Core](#4.1).

**Sources:** [skills/dashi-ppt/project/src/prop-contract-core.mjs:1-136]()

---

## 4.2 Copy Budgets & Fill Plan
Before an agent writes content, the system generates a **Fill Plan**. This plan calculates "Copy Budgets"—character limits based on the visual layout's design.
*   **Copy Key Roots**: The system identifies which top-level props are "fillable" by filtering out decorative or control-only keys [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:32-51]().
*   **Visual-Width Folding**: The logic accounts for CJK characters and visual density to provide the agent with a realistic `charLength` budget [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-29]().
*   **Path Expansion**: Complex nested objects (e.g., `copy.points[].t`) are flattened into paths that the agent can target directly [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:55-110]().

For details, see [Copy Budgets & Fill Plan](#4.2).

**Sources:** [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-110]()

---

## 4.3 Goal Spec & Props Validation
Validation occurs at multiple stages to ensure the integrity of the deck.
*   **Structural Validation**: `validate-goal-spec.mjs` checks for layout existence, media usage, and allowed HTML tags [skills/dashi-ppt/project/scripts/write-safe-props.mjs:105-117]().
*   **Normalization**: `write-safe-props.mjs` acts as a "safe-write" utility. It can salvage slides by stripping invalid fields while keeping valid ones, or even switch a layout if the agent provides more media items than the current layout can hold [skills/dashi-ppt/project/scripts/write-safe-props.mjs:154-174]().
*   **Runtime Enforcement**: `normalizeSlidePropsForContract` is used during rendering to throw errors if the final props violate the contract's numeric bounds or types [skills/dashi-ppt/project/src/prop-contract-core.mjs:77-135]().

For details, see [Goal Spec & Props Validation](#4.3).

**Sources:** [skills/dashi-ppt/project/scripts/write-safe-props.mjs:37-131](), [skills/dashi-ppt/project/src/prop-contract-core.mjs:77-135]()

---

### System Entity Mapping

This table maps internal system concepts to the code entities that implement them.

| System Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Contract Generator** | `createContract` | Analyzes a React component to produce a JSON contract. |
| **Property Normalizer** | `normalizeSlidePropsForContract` | Coerces agent output into the format expected by React components. |
| **Budget Calculator** | `getCopyBudgets` | Determines how many characters an agent can fit into a text field. |
| **Media Slot Resolver** | `getPreferredMediaSlot` | Finds a layout that matches the agent's provided image/video count. |
| **Safe Writer** | `write-safe-props.mjs` | CLI entry point for validating and saving `goal.json`. |

**Sources:** [skills/dashi-ppt/project/src/prop-contract-core.mjs:145-149](), [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-29](), [skills/dashi-ppt/project/scripts/write-safe-props.mjs:71-81]()

---


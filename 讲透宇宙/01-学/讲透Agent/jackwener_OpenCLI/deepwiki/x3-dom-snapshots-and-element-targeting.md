<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · extra page DOM Snapshots and Element Targeting · fetched 2026-11-13 -->

# DOM Snapshots and Element Targeting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/design/browser-agent-runtime.md](docs/design/browser-agent-runtime.md)
- [docs/design/mercury-fix-mvp.md](docs/design/mercury-fix-mvp.md)
- [extension/manifest.json](extension/manifest.json)
- [extension/package-lock.json](extension/package-lock.json)
- [extension/package.json](extension/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [skills/opencli-browser/SKILL.md](skills/opencli-browser/SKILL.md)
- [src/browser/base-page.test.ts](src/browser/base-page.test.ts)
- [src/browser/base-page.ts](src/browser/base-page.ts)
- [src/browser/compound.test.ts](src/browser/compound.test.ts)
- [src/browser/compound.ts](src/browser/compound.ts)
- [src/browser/dom-helpers.test.ts](src/browser/dom-helpers.test.ts)
- [src/browser/dom-helpers.ts](src/browser/dom-helpers.ts)
- [src/browser/dom-snapshot.test.ts](src/browser/dom-snapshot.test.ts)
- [src/browser/dom-snapshot.ts](src/browser/dom-snapshot.ts)
- [src/browser/find.test.ts](src/browser/find.test.ts)
- [src/browser/find.ts](src/browser/find.ts)
- [src/browser/html-tree.test.ts](src/browser/html-tree.test.ts)
- [src/browser/html-tree.ts](src/browser/html-tree.ts)
- [src/browser/target-errors.test.ts](src/browser/target-errors.test.ts)
- [src/browser/target-errors.ts](src/browser/target-errors.ts)
- [src/browser/target-resolver.test.ts](src/browser/target-resolver.test.ts)
- [src/browser/target-resolver.ts](src/browser/target-resolver.ts)
- [src/cli.test.ts](src/cli.test.ts)
- [src/cli.ts](src/cli.ts)
- [src/help.test.ts](src/help.test.ts)
- [src/help.ts](src/help.ts)
- [src/pipeline/steps/intercept.ts](src/pipeline/steps/intercept.ts)
- [src/pipeline/steps/tap.ts](src/pipeline/steps/tap.ts)

</details>



## Purpose and Scope

This page details the observation, element targeting, and action execution mechanisms in OpenCLI's browser subsystem (`src/browser/`). It covers how web pages are converted into structured accessibility and HTML snapshots, how unique `BrowserRef` identifiers are assigned, how the `target-resolver` maps selectors or semantic traits to live elements, how stale references are recovered, and how actions use either native Chrome DevTools Protocol (CDP) input dispatch or synthetic DOM operations across frames and compound components.

Sources: `src/browser/base-page.ts:1-181]`, `src/browser/ax-snapshot.ts:1-30]`, `src/browser/target-resolver.ts:1-50]()`

---

## 1. Observation Subsystem: AX-Tree Snapshots and BrowserRef Refs

OpenCLI exposes page structure to AI agents and pipeline steps by serializing the browser's accessibility (AX) tree and Document Object Model (DOM). The observation engine creates compact hierarchical text representations tagged with stable short identifiers known as `BrowserRef` refs.

The core data structures and mapping functions reside in `src/browser/ax-snapshot.ts` and `src/browser/dom-snapshot.ts`. When an agent requests a page state via `opencli browser state --source ax`, the daemon requests the AX tree from Chrome via CDP, translates nodes into structured records, and injects `[data-opencli-ref]` attributes into the DOM elements to bind visual nodes to their accessibility counterparts.

```mermaid
graph TD
    A["Chrome CDP Access"] --> B["buildAxSnapshotFromTrees() src/browser/ax-snapshot.ts"]
    B --> C["AxSnapshotTree Collection"]
    C --> D["BrowserRef Mapping src/browser/ax-snapshot.ts"]
    D --> E["Interactive Element State"]
    
    sub: "Code Entity Space"
    click["findAxRefReplacement()"] -.-> D
    ax["BrowserRef"] -.-> D
```
*Figure 1: Observation pipeline bridging CDP accessibility trees to `BrowserRef` handles.*

Sources: `src/browser/ax-snapshot.ts:1-45]`, `src/browser/base-page.ts:167-185]()`

---

## 2. DOM-Snapshot and HTML-Tree Builders

Page content extraction and distillation rely on dedicated snapshot builders. `src/browser/dom-snapshot.ts` runs scripts inside the browser context to gather form state, interactive elements, and layout attributes, while `src/browser/html-tree.ts` constructs clean DOM subtrees for readability processing and markdown conversion.

- `generateSnapshotJs` (`src/browser/dom-snapshot.ts`): Scrapes the document, computes visibility, trims redundant wrappers, and emits a compact JSON tree.
- `getFormStateJs` (`src/browser/dom-snapshot.ts`): Captures inputs, textareas, selects, and checkboxes along with their current values.
- `src/browser/html-tree.ts`: Converts raw DOM nodes into structured text trees used by extraction commands and article downloaders.

```mermaid
graph TD
    DOM["Browser DOM"] --> Gen["generateSnapshotJs() src/browser/dom-snapshot.ts"]
    DOM --> Form["getFormStateJs() src/browser/dom-snapshot.ts"]
    DOM --> Html["src/browser/html-tree.ts"]
    Gen --> Output["Compact Agent-Readable Snapshot"]
    Form --> Output
    Html --> Reader["Readability / Markdown Pipeline"]

    sub: "Code Entity Space"
    GenFn["generateSnapshotJs"] -.-> Gen
    FormFn["getFormStateJs"] -.-> Form
```
*Figure 2: DOM builders translating raw browser markup into structured intermediate representations.*

Sources: `src/browser/dom-snapshot.ts:1-60]`, `src/browser/html-tree.ts:1-50]()`

---

## 3. Element Targeting: target-resolver, find, and Cascading Match Levels

When an agent or pipeline step executes an action like `click` or `type`, OpenCLI does not rely solely on raw CSS selectors. Instead, it uses `src/browser/target-resolver.ts` and `src/browser/find.ts` to resolve targets via a cascading match hierarchy defined by `TargetMatchLevel`.

The resolution helper `runResolve` (`src/browser/base-page.ts`) invokes `resolveTargetJs` (`src/browser/target-resolver.ts`) with semantic flags (`--role`, `--name`, `--label`, `--text`, `--testid`), raw CSS selectors, or `BrowserRef` tags.

```mermaid
graph TD
    Input["Command Target Specifier ref / selector / role"] --> Resolve["runResolve() src/browser/base-page.ts"]
    Resolve --> Script["resolveTargetJs() src/browser/target-resolver.ts"]
    Script --> MatchExact["Match Level: exact"]
    Script --> MatchStable["Match Level: stable"]
    Script --> MatchReidentified["Match Level: reidentified"]
    MatchExact --> Success["ResolveSuccess"]
    MatchStable --> Success
    MatchReidentified --> Success
    Script -->|Failure| Err["TargetError src/browser/target-errors.ts"]

    sub: "Code Entity Space"
    res["runResolve"] -.-> Resolve
    tjs["resolveTargetJs"] -.-> Script
    ter["TargetError"] -.-> Err
```
*Figure 3: Target resolution flow and cascading match levels handled by `target-resolver.ts`.*

`TargetMatchLevel` values indicate how the element was matched:
1. `exact`: Direct match on `[data-opencli-ref]` or exact selector hit.
2. `stable`: Structural fallback when attributes shifted slightly.
3. `reidentified`: Semantic re-matching using roles, text content, or bounding box proximity when the original ref is stale.

Sources: `src/browser/base-page.ts:124-142]`, `src/browser/target-resolver.ts:1-60]`, `src/browser/target-errors.ts:1-35]()`

---

## 4. Stale-Ref Recovery Mechanisms

Because web applications mutate DOM trees dynamically, elements observed during an earlier `state` command can become stale. OpenCLI handles this via `findAxRefReplacement()` (`src/browser/ax-snapshot.ts`) and the re-identification tier of `target-resolver.ts`.

When a target lookup fails because an element reference no longer exists in the DOM, the resolver:
- Inspects the recorded accessibility tree node properties (role, name, text signature).
- Searches the live DOM for elements satisfying the same semantic fingerprint.
- Automatically updates the reference mapping and completes the action if a unique high-confidence replacement is found. Otherwise, it throws a structured `TargetError` with candidate suggestions.

Sources: `src/browser/ax-snapshot.ts:12-28]`, `src/browser/target-resolver.ts:40-90]`, `src/browser/target-errors.ts:1-40]()`

---

## 5. Action Dispatch: Native CDP Input vs Synthetic DOM Clicks

OpenCLI distinguishes between untrusted synthetic JavaScript actions (e.g., `element.click()`) and trusted native input dispatch via the Chrome DevTools Protocol (`Input.dispatchMouseEvent`, `Input.dispatchKeyEvent`).

In `src/browser/base-page.ts` and `src/browser/dom-helpers.ts`:
- **Native CDP Clicks**: Coordinates are resolved via bounding client rects (`boundingRectResolvedJs`), and CDP dispatches mouse down/up events at the precise center point. Hit-testing verifies that no overlay element intercepts the click.
- **Synthetic JS Fallback**: If CDP transport is unavailable or restricted by browser state, `clickResolvedJs` falls back to `el.click()`.
- **Text Insertion & Rich Editors**: Text input uses CDP `Input.insertText` or dispatches keystrokes via `pressKeyJs`, supporting `contenteditable` hosts and custom React/Vue input event handlers.

```mermaid
graph TD
    Action["Action Dispatch click / typeText"] --> Page["BasePage subclasses src/browser/base-page.ts"]
    Page --> CheckCapability{"CDP Transport Available?"}
    CheckCapability -->|Yes| CDP["Native CDP Input dispatchMouseEvent / insertText"]
    CheckCapability -->|No| JS["Synthetic Fallback el.click() / evaluate()"]
    CDP --> HitTest["Hit-Test Overlay Verification src/browser/target-resolver.ts"]
    HitTest --> Complete["Action Executed"]
    JS --> Complete

    sub: "Code Entity Space"
    bp["BasePage"] -.-> Page
    dh["pressKeyJs"] -.-> JS
    tr["boundingRectResolvedJs"] -.-> HitTest
```
*Figure 4: Decision tree between native CDP input dispatch and synthetic DOM actions.*

Sources: `src/browser/base-page.ts:150-185]`, `src/browser/dom-helpers.ts:1-45]`, `src/browser/target-resolver.ts:25-55]()`

---

## 6. Compound and Frame Handling

Complex web applications encapsulate widgets inside Shadow DOM boundaries or nested `<iframe>` elements. OpenCLI handles frames and compound components through `src/browser/compound.ts` and frame traversal utilities in `src/browser/base-page.ts`.

- **Compound Components**: `src/browser/compound.ts` resolves composite selectors (e.g., dropdowns, date pickers, multi-part buttons) by querying parent containers and piercing shadow roots when necessary.
- **Frame Traversal**: `BasePage` methods inspect frame trees reported by CDP (`Page.getFrameTree`), allowing commands like `opencli browser eval --frame <name>` or targeted interaction steps to execute scripts inside isolated cross-origin or same-origin frames.

Sources: `src/browser/compound.ts:1-50]`, `src/browser/base-page.ts:100-150]()`

---


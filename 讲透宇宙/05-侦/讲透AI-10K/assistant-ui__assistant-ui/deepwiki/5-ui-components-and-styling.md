<!-- source: DeepWiki mcp.deepwiki.com · repo assistant-ui/assistant-ui · page 5 UI Components and Styling · fetched 2026-11-19 -->

# UI Components and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/docs/samples/accordion.radix.tsx](apps/docs/components/docs/samples/accordion.radix.tsx)
- [apps/docs/components/docs/samples/assistant-modal.radix.tsx](apps/docs/components/docs/samples/assistant-modal.radix.tsx)
- [apps/docs/components/docs/samples/attachment.radix.tsx](apps/docs/components/docs/samples/attachment.radix.tsx)
- [apps/docs/components/docs/samples/attachment.tsx](apps/docs/components/docs/samples/attachment.tsx)
- [apps/docs/components/docs/samples/badge.radix.tsx](apps/docs/components/docs/samples/badge.radix.tsx)
- [apps/docs/components/docs/samples/model-selector.tsx](apps/docs/components/docs/samples/model-selector.tsx)
- [apps/docs/components/examples/base.tsx](apps/docs/components/examples/base.tsx)
- [apps/docs/components/examples/clone-thread-shell.tsx](apps/docs/components/examples/clone-thread-shell.tsx)
- [apps/docs/content/docs/runtimes/eve/quickstart.mdx](apps/docs/content/docs/runtimes/eve/quickstart.mdx)
- [apps/docs/content/docs/ui/meta.json](apps/docs/content/docs/ui/meta.json)
- [apps/docs/content/docs/ui/model-selector.mdx](apps/docs/content/docs/ui/model-selector.mdx)
- [apps/docs/lib/xulux/demo-downloads/create-demo-zip.ts](apps/docs/lib/xulux/demo-downloads/create-demo-zip.ts)
- [apps/docs/lib/xulux/demo-downloads/manifest.test.ts](apps/docs/lib/xulux/demo-downloads/manifest.test.ts)
- [apps/docs/lib/xulux/demo-downloads/manifest.ts](apps/docs/lib/xulux/demo-downloads/manifest.ts)
- [apps/docs/lib/xulux/demo-downloads/package-versions.ts](apps/docs/lib/xulux/demo-downloads/package-versions.ts)
- [apps/registry/app/globals.css](apps/registry/app/globals.css)
- [apps/registry/scripts/build-registry.test.mjs](apps/registry/scripts/build-registry.test.mjs)
- [apps/registry/scripts/build-registry.ts](apps/registry/scripts/build-registry.ts)
- [apps/registry/src/registry.ts](apps/registry/src/registry.ts)
- [apps/registry/src/schema.ts](apps/registry/src/schema.ts)
- [apps/registry/templates/eve/app/page.tsx](apps/registry/templates/eve/app/page.tsx)
- [packages/ui/src/components/assistant-ui/attachment.radix.tsx](packages/ui/src/components/assistant-ui/attachment.radix.tsx)
- [packages/ui/src/components/assistant-ui/attachment.tsx](packages/ui/src/components/assistant-ui/attachment.tsx)
- [packages/ui/src/components/assistant-ui/logos.tsx](packages/ui/src/components/assistant-ui/logos.tsx)
- [packages/ui/src/components/assistant-ui/model-selector.radix.tsx](packages/ui/src/components/assistant-ui/model-selector.radix.tsx)
- [packages/ui/src/components/assistant-ui/model-selector.tsx](packages/ui/src/components/assistant-ui/model-selector.tsx)
- [packages/ui/src/components/assistant-ui/thread.tsx](packages/ui/src/components/assistant-ui/thread.tsx)
- [packages/ui/src/components/ui/base/popover.tsx](packages/ui/src/components/ui/base/popover.tsx)
- [packages/ui/src/components/ui/radix/popover.tsx](packages/ui/src/components/ui/radix/popover.tsx)
- [templates/minimal/components/assistant-ui/attachment.tsx](templates/minimal/components/assistant-ui/attachment.tsx)
- [templates/minimal/components/assistant-ui/thread.tsx](templates/minimal/components/assistant-ui/thread.tsx)

</details>



The UI layer of `assistant-ui` is designed with a "headless-first" philosophy, providing a clear separation between state logic and visual representation. It consists of a primitive component system for building custom interfaces from scratch and a pre-built component registry for rapid development using a `shadcn/ui`-inspired workflow. This architecture extends across platforms, including web (React), terminal (React Ink), and mobile (React Native).

## Component Hierarchy

The UI is organized into three distinct tiers:

1.  **Primitives**: Headless components in `@assistant-ui/react` that manage state, accessibility, and event handling without providing styles [packages/ui/src/components/assistant-ui/thread.tsx:29-45]().
2.  **Pre-built Components**: Styled implementations of these primitives (e.g., `Thread`, `Message`, `Composer`) available via the component registry [apps/docs/content/docs/ui/meta.json:1-38]().
3.  **Theming**: A CSS variable-based system for customizing the look and feel across all components [packages/ui/src/components/assistant-ui/thread.tsx:148-153]().

### Visual to Code Mapping

The following diagram maps common chat UI elements to their corresponding code entities in the primitive system.

**Chat UI Entity Mapping**
```mermaid
graph TD
    subgraph "Visual UI Space"
        V_Thread["Chat Window"]
        V_Message["Chat Bubble"]
        V_Input["Text Input Area"]
        V_Actions["Copy/Reload Buttons"]
        V_Reasoning["AI Thinking Process"]
        V_Model["Model Selector"]
        V_Attachment["Attachment Preview"]
    end

    subgraph "Code Entity Space (@assistant-ui/react & UI)"
        ThreadRoot["ThreadPrimitive.Root"]
        ThreadViewport["ThreadPrimitive.Viewport"]
        MessageRoot["MessagePrimitive.Root"]
        GroupedParts["MessagePrimitive.GroupedParts"]
        ComposerRoot["ComposerPrimitive.Root"]
        ComposerInput["ComposerPrimitive.Input"]
        ActionBarRoot["ActionBarPrimitive.Root"]
        ModelSelector["ModelSelector"]
        AttachmentRoot["AttachmentPrimitive.Root"]
    end

    V_Thread --> ThreadRoot
    V_Thread --> ThreadViewport
    V_Message --> MessageRoot
    V_Message --> GroupedParts
    V_Input --> ComposerRoot
    V_Input --> ComposerInput
    V_Actions --> ActionBarRoot
    V_Reasoning --> GroupedParts
    V_Model --> ModelSelector
    V_Attachment --> AttachmentRoot
```
Sources: [packages/ui/src/components/assistant-ui/thread.tsx:146-159](), [packages/ui/src/components/assistant-ui/thread.tsx:202-211](), [templates/minimal/components/assistant-ui/thread.tsx:194-205](), [packages/ui/src/components/assistant-ui/model-selector.tsx:179-241](), [packages/ui/src/components/assistant-ui/attachment.tsx:178-186]()

## Primitive Component Architecture
Primitives are the building blocks of the library. They use a namespaced pattern (e.g., `ThreadPrimitive.*`, `MessagePrimitive.*`) and typically support the `asChild` prop for slot-based composition [templates/minimal/components/assistant-ui/thread.tsx:146-156](). These primitives connect directly to the runtime state via the `useAuiState` hook [packages/ui/src/components/assistant-ui/thread.tsx:44-45]().

For details, see [Primitive Component Architecture](#5.1).

## Thread Display Components
The `ThreadPrimitive` namespace handles the high-level chat container, including the scrollable viewport, message list rendering, and auto-scroll behavior [packages/ui/src/components/assistant-ui/thread.tsx:146-199](). It manages viewport anchors and "scroll to bottom" affordances [packages/ui/src/components/assistant-ui/thread.tsx:156-189]().

For details, see [Thread Display Components](#5.2).

## Message Display Components
`MessagePrimitive` components are responsible for rendering individual chat turns. They handle the logic of rendering message "parts," such as text, tool calls, and reasoning steps [packages/ui/src/components/assistant-ui/thread.tsx:30-45](). The system supports advanced grouping of adjacent parts via `MessagePrimitive.GroupedParts` and the `groupPartByType` utility [packages/ui/src/components/assistant-ui/thread.tsx:37-38]().

**Message Content Rendering Logic**
```mermaid
graph TD
    subgraph "Logic Layer"
        GP["groupPartByType()"]
        MGP["MessagePrimitive.GroupedParts"]
    end

    subgraph "Part Components"
        TP["MarkdownText"]
        TCP["ToolFallback"]
        RP["Reasoning"]
        GUI["GenerativeUIRender"]
    end

    MGP -->|groupBy| GP
    MGP -->|case 'text'| TP
    MGP -->|case 'tool-call'| TCP
    MGP -->|case 'reasoning'| RP
    MGP -->|case 'generative-ui'| GUI
```
Sources: [packages/ui/src/components/assistant-ui/thread.tsx:11-24](), [packages/ui/src/components/assistant-ui/thread.tsx:37-45]()

For details, see [Message Display Components](#5.3).

## Composer and Input Components
The `ComposerPrimitive` provides the interface for user input, including text areas, file attachments, and submission controls [templates/minimal/components/assistant-ui/thread.tsx:194-205](). It includes `ComposerPrimitive.AttachmentDropzone` for handling drag-and-drop interactions [templates/minimal/components/assistant-ui/thread.tsx:197-200]() and components for handling file attachments in the composer [packages/ui/src/components/assistant-ui/attachment.tsx:138-141]().

For details, see [Composer and Input Components](#5.4).

## Action Bars and Toolbars
`ActionBarPrimitive` and `BranchPickerPrimitive` provide contextual interactions such as "Copy," "Reload," and "Edit," as well as UI for navigating between AI response branches [packages/ui/src/components/assistant-ui/thread.tsx:30-34]().

For details, see [Action Bars and Toolbars](#5.5).

## Pre-built Components and Registry
`assistant-ui` provides a registry of pre-styled components that can be added via the CLI [apps/docs/content/docs/ui/model-selector.mdx:24](). The registry build process handles transforming internal monorepo imports to standard `@/*` paths for external projects [apps/registry/scripts/build-registry.ts:66-71]().

| Component | Purpose | Registry Item Name |
| :--- | :--- | :--- |
| `Thread` | Full chat interface | `thread` [apps/docs/content/docs/ui/meta.json:9]() |
| `MarkdownText` | Styled markdown renderer | `markdown` [apps/docs/content/docs/ui/meta.json:21]() |
| `Reasoning` | Collapsible "thought" chain | `reasoning` [apps/docs/content/docs/ui/meta.json:26]() |
| `ModelSelector` | Model picker with reasoning effort levels | `model-selector` [apps/docs/content/docs/ui/meta.json:24]() |
| `Attachment` | File upload/preview UI | `attachment` [apps/docs/content/docs/ui/meta.json:13]() |
| `Reasoning panel` | Collapsible trace of reasoning steps | `elements-reasoning-panel` [apps/registry/src/registry.ts:127-135]() |
| `Streaming text` | Tokens landing softly in the UI | `elements-streaming-text` [apps/registry/src/registry.ts:137-143]() |

Sources: [apps/docs/content/docs/ui/meta.json:9-37](), [apps/registry/src/registry.ts:79-226](), [apps/docs/content/docs/ui/model-selector.mdx:24]()

For details, see [Pre-built Components and Registry](#5.6).

## Styling and Theming
The styling system uses CSS variables and Tailwind CSS. Components define layout variables like `--thread-max-width` and `--composer-bg` for easy customization [packages/ui/src/components/assistant-ui/thread.tsx:148-153](). The library also provides shared design language recipes for "surfaces," "ink," and "motion" [apps/registry/src/registry.ts:80-97]().

For details, see [Styling and Theming](#5.7).

---


<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 12 UI Component Libraries · fetched 2026-11-19 -->

# UI Component Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/kilo-ui/src/components/agent-avatar-identity.test.ts](packages/kilo-ui/src/components/agent-avatar-identity.test.ts)
- [packages/kilo-ui/src/components/agent-avatar-identity.ts](packages/kilo-ui/src/components/agent-avatar-identity.ts)
- [packages/kilo-ui/src/components/agent-avatar.css](packages/kilo-ui/src/components/agent-avatar.css)
- [packages/kilo-ui/src/components/agent-avatar.tsx](packages/kilo-ui/src/components/agent-avatar.tsx)
- [packages/kilo-ui/src/components/basic-tool.css](packages/kilo-ui/src/components/basic-tool.css)
- [packages/kilo-ui/src/components/basic-tool.tsx](packages/kilo-ui/src/components/basic-tool.tsx)
- [packages/kilo-ui/src/components/board-message.css](packages/kilo-ui/src/components/board-message.css)
- [packages/kilo-ui/src/components/board-message.tsx](packages/kilo-ui/src/components/board-message.tsx)
- [packages/kilo-ui/src/components/collapsible.css](packages/kilo-ui/src/components/collapsible.css)
- [packages/kilo-ui/src/components/message-part.css](packages/kilo-ui/src/components/message-part.css)
- [packages/kilo-ui/src/components/message-part.tsx](packages/kilo-ui/src/components/message-part.tsx)
- [packages/kilo-ui/src/components/shell-rolling-results.tsx](packages/kilo-ui/src/components/shell-rolling-results.tsx)
- [packages/kilo-ui/src/context/board-navigation.tsx](packages/kilo-ui/src/context/board-navigation.tsx)
- [packages/kilo-ui/src/stories/icon.stories.tsx](packages/kilo-ui/src/stories/icon.stories.tsx)
- [packages/kilo-ui/src/stories/message-part.stories.tsx](packages/kilo-ui/src/stories/message-part.stories.tsx)
- [packages/kilo-ui/tests/grep-target.spec.ts](packages/kilo-ui/tests/grep-target.spec.ts)
- [packages/kilo-vscode/src/kilo-provider/background-process.ts](packages/kilo-vscode/src/kilo-provider/background-process.ts)
- [packages/kilo-vscode/tests/fixtures/board-tool-render.tsx](packages/kilo-vscode/tests/fixtures/board-tool-render.tsx)
- [packages/kilo-vscode/tests/fixtures/native-tool-render.tsx](packages/kilo-vscode/tests/fixtures/native-tool-render.tsx)
- [packages/kilo-vscode/tests/fixtures/run.ts](packages/kilo-vscode/tests/fixtures/run.ts)
- [packages/kilo-vscode/tests/question-resolve-stability.spec.ts](packages/kilo-vscode/tests/question-resolve-stability.spec.ts)
- [packages/kilo-vscode/tests/unit/frame-queue.test.ts](packages/kilo-vscode/tests/unit/frame-queue.test.ts)
- [packages/kilo-vscode/tests/unit/kilo-ui-contract.test.ts](packages/kilo-vscode/tests/unit/kilo-ui-contract.test.ts)
- [packages/kilo-vscode/tests/unit/task-tool-hydration.test.ts](packages/kilo-vscode/tests/unit/task-tool-hydration.test.ts)
- [packages/kilo-vscode/webview-ui/src/components/chat/AgentStack.tsx](packages/kilo-vscode/webview-ui/src/components/chat/AgentStack.tsx)
- [packages/kilo-vscode/webview-ui/src/components/chat/AssistantMessage.tsx](packages/kilo-vscode/webview-ui/src/components/chat/AssistantMessage.tsx)
- [packages/kilo-vscode/webview-ui/src/components/chat/TaskToolExpanded.tsx](packages/kilo-vscode/webview-ui/src/components/chat/TaskToolExpanded.tsx)
- [packages/kilo-vscode/webview-ui/src/components/chat/VscodeToolOverrides.tsx](packages/kilo-vscode/webview-ui/src/components/chat/VscodeToolOverrides.tsx)
- [packages/kilo-vscode/webview-ui/src/components/chat/run-boundary.ts](packages/kilo-vscode/webview-ui/src/components/chat/run-boundary.ts)
- [packages/kilo-vscode/webview-ui/src/components/chat/task-tool-state.ts](packages/kilo-vscode/webview-ui/src/components/chat/task-tool-state.ts)
- [packages/kilo-vscode/webview-ui/src/context/frame-queue.ts](packages/kilo-vscode/webview-ui/src/context/frame-queue.ts)
- [packages/kilo-vscode/webview-ui/src/stories/tool-call-lab.stories.tsx](packages/kilo-vscode/webview-ui/src/stories/tool-call-lab.stories.tsx)
- [packages/kilo-vscode/webview-ui/src/styles/chat-layout.css](packages/kilo-vscode/webview-ui/src/styles/chat-layout.css)
- [packages/kilo-vscode/webview-ui/src/styles/tool-overrides.css](packages/kilo-vscode/webview-ui/src/styles/tool-overrides.css)
- [packages/ui/src/components/basic-tool.css](packages/ui/src/components/basic-tool.css)
- [packages/ui/src/components/basic-tool.tsx](packages/ui/src/components/basic-tool.tsx)
- [packages/ui/src/components/collapsible.css](packages/ui/src/components/collapsible.css)
- [packages/ui/src/components/collapsible.tsx](packages/ui/src/components/collapsible.tsx)
- [packages/ui/src/components/markdown.css](packages/ui/src/components/markdown.css)
- [packages/ui/src/components/markdown.tsx](packages/ui/src/components/markdown.tsx)
- [packages/ui/src/components/message-part.css](packages/ui/src/components/message-part.css)
- [packages/ui/src/components/message-part.tsx](packages/ui/src/components/message-part.tsx)
- [packages/ui/src/components/motion-spring.tsx](packages/ui/src/components/motion-spring.tsx)
- [packages/ui/src/components/session-review.css](packages/ui/src/components/session-review.css)
- [packages/ui/src/components/session-review.tsx](packages/ui/src/components/session-review.tsx)
- [packages/ui/src/components/session-turn.css](packages/ui/src/components/session-turn.css)
- [packages/ui/src/components/session-turn.tsx](packages/ui/src/components/session-turn.tsx)
- [packages/ui/src/components/shell-submessage-motion.stories.tsx](packages/ui/src/components/shell-submessage-motion.stories.tsx)
- [packages/ui/src/components/sticky-accordion-header.css](packages/ui/src/components/sticky-accordion-header.css)
- [packages/ui/src/components/text-reveal.css](packages/ui/src/components/text-reveal.css)
- [packages/ui/src/components/text-reveal.stories.tsx](packages/ui/src/components/text-reveal.stories.tsx)
- [packages/ui/src/components/text-reveal.tsx](packages/ui/src/components/text-reveal.tsx)
- [packages/ui/src/components/thinking-heading.stories.tsx](packages/ui/src/components/thinking-heading.stories.tsx)
- [packages/ui/src/components/timeline-playground.stories.tsx](packages/ui/src/components/timeline-playground.stories.tsx)
- [packages/ui/src/components/tool-count-summary.css](packages/ui/src/components/tool-count-summary.css)
- [packages/ui/src/components/tool-status-title.tsx](packages/ui/src/components/tool-status-title.tsx)
- [packages/ui/src/context/data.tsx](packages/ui/src/context/data.tsx)
- [packages/ui/src/context/marked.tsx](packages/ui/src/context/marked.tsx)
- [packages/ui/src/hooks/create-auto-scroll.tsx](packages/ui/src/hooks/create-auto-scroll.tsx)
- [packages/ui/src/pierre/index.ts](packages/ui/src/pierre/index.ts)
- [packages/ui/src/pierre/worker.ts](packages/ui/src/pierre/worker.ts)

</details>



This page provides an overview of the shared SolidJS UI packages in the kilocode codebase: `@opencode-ai/ui`, `session-ui`, `kilo-ui`, and `kilo-web-ui`, along with the storybook development workspace. These packages deliver user interface primitives, shared contexts, theming systems, and higher-level application components that are reused across the various frontends including the VS Code extension, web console, and terminal UI (TUI).

As a PARENT page, it focuses on the high-level architecture and relationships between these UI libraries. Deep technical details and component-level documentations are covered in dedicated child pages:
- [Session Turn and Message Rendering](#12.1)
- [Primitives, Lists, and Dialogs](#12.2)
- [Theming System](#12.3)
- [Internationalization](#12.4)

---

## Package Overview and Dependency Flow

The UI component packages are organized as Bun workspaces. They separate core UI primitives, branded components, and specialized dashboard widgets to support different deployment targets in a modular and maintainable way.

| Package        | Path                   | NPM Name               | Role                                                       |
|----------------|------------------------|------------------------|------------------------------------------------------------|
| `ui`           | `packages/ui`          | `@opencode-ai/ui`      | Base primitives, components, contexts, hooks               |
| `session-ui`   | `packages/session-ui`  | (internal)             | Session-related UI components (parallel to `ui`)            |
| `kilo-ui`      | `packages/kilo-ui`     | `@kilocode/kilo-ui`    | Kilo-branded complex widgets and components                  |
| `kilo-web-ui`  | `packages/kilo-web-ui` | `@kilocode/kilo-web-ui`| Specialized components for Kilo Web Console and dashboards  |
| `storybook`    | `packages/storybook`   | `@kilocode/storybook`  | Interactive component development and visual testing workspace|

The dependency graph below illustrates how these packages relate and connect to various frontends:

**Natural Language to Code Entity Space: UI Dependency Graph**
```mermaid
graph TD
  sdk["@kilocode/sdk/v2"]
  ui["@opencode-ai/ui\n(packages/ui)"]
  session_ui["session-ui\n(packages/session-ui)"]
  kilo_ui["@kilocode/kilo-ui\n(packages/kilo-ui)"]
  kilo_web_ui["@kilocode/kilo-web-ui\n(packages/kilo-web-ui)"]
  storybook["@kilocode/storybook\n(packages/storybook)"]

  subgraph "Frontends"
    vscode["kilo-vscode\n(VS Code Webview)"]
    tui["opencode CLI\n(packages/tui)"]
    console["kilo-console\n(packages/kilo-console)"]
  end

  sdk --> ui
  ui --> session_ui
  ui --> kilo_ui
  kilo_ui --> kilo_web_ui
  kilo_ui --> storybook
  ui --> storybook

  kilo_ui --> vscode
  ui --> tui
  kilo_web_ui --> console
```

This graph indicates the core `@opencode-ai/ui` package as foundational. The `session-ui` package parallels some UI features in `ui` specialized for session rendering, while `kilo-ui` builds on `ui` to add Kilo-brand specific components, which are further specialized by `kilo-web-ui` for the web console. The Storybook workspace enhances component development and testing across these packages, particularly `ui` and `kilo-ui`.

Sources:  
[packages/ui/src/components/message-part.tsx:18-36](),  
[packages/ui/src/components/session-turn.tsx:1-16](),  
[packages/kilo-ui/src/components/message-part.tsx:17-36]()  

---

## Component Architecture

All UI packages are built with **SolidJS**, leveraging its fine-grained reactivity primitives like `createSignal`, `createMemo`, and the context system. This reactive model is optimized for efficient UI updates under high-frequency streaming of AI-generated message parts.

Key architectural primitives shared across packages include:

- **`PART_MAPPING`**: A registry mapping message part types (e.g., text, tool output, file attachments) to SolidJS components that render these parts, enabling extensible and composable message rendering [packages/ui/src/components/message-part.tsx:190]().

- **`createAutoScroll`**: A reactive scroll management hook that automatically anchors viewing to the bottom while allowing user scroll interruptions, critical to smooth conversation streaming experiences [packages/ui/src/hooks/create-auto-scroll.tsx]().

- **Styled components and CSS Variables**: Styling utilizes CSS custom properties, scoped data attributes like `data-component` and `data-slot`, enabling consistent theming, light/dark mode support, and recompilable style encapsulation. Stylesheets like `message-part.css` and `session-turn.css` implement UI layout and omnipresent component styling [packages/ui/src/components/message-part.css:1-20](), [packages/ui/src/components/session-turn.css:1-231]().

These patterns and components are reused and overridden appropriately in the downstream packages, such as `kilo-ui` and `kilo-web-ui`.

Sources:  
[packages/ui/src/components/message-part.tsx:12-190](),  
[packages/ui/src/components/session-turn.tsx:11-25]()  

---

## Session Turn and Message Rendering

Rendering the conversation session history is central to the UI structure. The `SessionTurn` component encapsulates a logical prompt-response turn sequence, handling user prompts, streaming assistant replies, tool outputs, and diffs.

- It manages message selection, parts extraction, and action handlers like fork or revert.  
- Messages are composed of multiple parts (text, tool output, reasoning) that are delegated to specialized components via `Message` and `AssistantParts`.  
- The `PART_MAPPING` registry resolves parts dynamically to rendering components.  
- Deferred mounting of tool content (via `BasicTool` and `GenericTool`) optimizes initial rendering cost during complex sessions.  
- The `SessionTurn` also integrates a `createAutoScroll` hook to manage scrolling behavior during streaming updates.

**Natural Language to Code Entity Space: Message Rendering Flow**
```mermaid
graph TD
  SessionTurn["SessionTurn\n(packages/ui/src/components/session-turn.tsx)"]
  Message["Message\n(packages/ui/src/components/message-part.tsx)"]
  AssistantParts["AssistantParts\n(packages/ui/src/components/message-part.tsx)"]
  PART_MAPPING["PART_MAPPING\n(packages/ui/src/components/message-part.tsx)"]
  createAutoScroll["createAutoScroll\n(packages/ui/src/hooks/create-auto-scroll.tsx)"]
  BasicTool["BasicTool / GenericTool\n(packages/ui/src/components/basic-tool.tsx)"]

  SessionTurn --> Message
  Message --> AssistantParts
  AssistantParts --> PART_MAPPING
  PART_MAPPING --> BasicTool
  SessionTurn --> createAutoScroll
```

This high-level message rendering flow is implemented in parallel across packages `ui`, `session-ui`, and `kilo-ui` to support different UI frontends while sharing core rendering logic and performance optimizations.

For comprehensive coverage of these components, including tool renderers, deferred mount queues, diff workers, paced markdown rendering, and shared data contexts, see the child page [Session Turn and Message Rendering](#12.1).

Sources:  
[packages/ui/src/components/message-part.tsx:158-190](),  
[packages/ui/src/components/session-turn.tsx:152-230]()  

---

## Primitives, Lists, and Dialogs

The base UI packages provide fundamental reusable primitives such as buttons, selects, tabs, icons, icon-buttons, popovers, and dropdown menus. These are composable building blocks for richer UI components.

Higher-level abstractions like filterable lists and dialog systems enable consistent modal and overlay management. Context providers such as `DialogProvider` and hooks like `useDialog` manage the global dialog state and interactions.

These primitives and UI helpers are exported primarily by `@opencode-ai/ui` and enriched in the branded `kilo-ui` package.

For details on these primitives, commons lists, dialog components, and related hooks (`useFilteredList`), consult [Primitives, Lists, and Dialogs](#12.2).

Sources:  
[packages/ui/src/components/message-part.tsx:35]()  

---

## Theming System

The UI packages implement a sophisticated CSS variable-based theming layer allowing dynamic application of light and dark modes, custom color themes, and integration with tailwind CSS utilities.

- Themes are applied via data attributes on the `<html>` element to cascade color, surface, and border tokens consistently.  
- Specialized style overrides like `vscode-bridge.css` ensure tight visual integration in IDE environments.  
- The system supports Tailwind integration with custom classes and responsive design.  
- Themes propagate seamlessly across all UI packages, providing consistent brand identity and accessibility.

For full details covering color tokens, theme switching, stylesheets structure and overrides, see [Theming System](#12.3).

Sources:  
[packages/kilo-ui/src/components/message-part.css:184-200]()  

---

## Internationalization

All user-facing text strings in the UI are localized using an internationalization (i18n) dictionary structure.

- The `useI18n` hook and `t` translation function support dynamic locale switching and string interpolation.  
- Language packs are distributed across `packages/ui/src/i18n`, with overrides and extensions supplied in `kilo-i18n`, `kilo-vscode` webviews, agent-manager dictionaries, JetBrains plugin bundles, and root-level `translations/` READMEs.  
- This ensures consistent multilingual support across all UIs.

More information about the i18n dict structure and locales can be found in [Internationalization](#12.4).

Sources:  
[packages/ui/src/components/message-part.tsx:36-37]()  

---

The shared SolidJS UI component libraries form a critical foundation of the kilocode frontends, enabling performant, themed, internationalized, and modular user interfaces across desktop, web, and terminal environments.

For in-depth coverage of each major area, please refer to the linked child pages.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo steven-tey/novel · page 2 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/components/tailwind/advanced-editor.tsx
- apps/web/components/tailwind/extensions.ts
- apps/web/components/tailwind/generative/ai-completion-command.tsx
- apps/web/components/tailwind/slash-command.tsx
- apps/web/components/tailwind/ui/popover.tsx
- apps/web/components/tailwind/ui/scroll-area.tsx
- package.json
- packages/headless/CHANGELOG.md
- packages/headless/package.json
- packages/headless/src/components/editor-command-item.tsx
- packages/headless/src/components/editor-command.tsx
- packages/headless/src/components/editor.tsx
- packages/headless/src/components/index.ts
- packages/headless/src/extensions/index.ts
- packages/headless/src/utils/atoms.ts
- pnpm-lock.yaml

</details>



This document provides a comprehensive overview of the Novel editor system's architecture, detailing how different components interact and the design patterns employed. Novel is a Notion-style WYSIWYG editor with AI-powered autocompletions built on the Tiptap editor framework.

For information about specific features like AI integration or slash commands, see the [Features](#3) page. For development guidance, refer to the [Development Guide](#5) page.

## Repository Structure

Novel is organized as a monorepo using pnpm workspaces, structured for modular development and clear separation of concerns.

```mermaid
graph TD
    Novel["Novel Editor Repository"]
    
    Novel --> Packages["Packages"]
    Novel --> Apps["Apps"]
    Novel --> BuildSystem["Build System"]
    
    Packages --> HeadlessPackage["packages/headless"]
    Packages --> TSConfig["packages/tsconfig"]
    
    Apps --> WebApp["apps/web"]
    Apps --> DocsApp["apps/docs"]
    
    BuildSystem --> Turbo["turbo.json"]
    BuildSystem --> PNPM["pnpm-lock.yaml"]
    BuildSystem --> Changesets[".changeset"]
    
    HeadlessPackage --> Components["Components"]
    HeadlessPackage --> Extensions["Extensions"]
    HeadlessPackage --> Plugins["Plugins"]
    HeadlessPackage --> Utils["Utilities"]
    
    WebApp --> AppPages["Pages & Routes"]
    WebApp --> TailwindComponents["Tailwind Components"]
    WebApp --> API["API Routes"]
```

The key elements of the repository are:

- **packages/headless**: The core editor functionality, implemented as a headless UI component library without styling opinions
- **packages/tsconfig**: Shared TypeScript configuration
- **apps/web**: A demo application showcasing the editor with Tailwind CSS styling
- **apps/docs**: Documentation for the Novel editor

Sources: [package.json](), [packages/headless/package.json](), [pnpm-lock.yaml]()

## Core Component Architecture

Novel is built on Tiptap (which itself is built on ProseMirror), following a component-based architecture that emphasizes modularity and extensibility.

```mermaid
graph TD
    HeadlessPackage["packages/headless"]
    
    HeadlessPackage --> Components["Components"]
    HeadlessPackage --> Extensions["Extensions"]
    HeadlessPackage --> Plugins["Plugins"]
    
    Components --> EditorRoot["EditorRoot (State Provider)"]
    Components --> EditorContent["EditorContent (Tiptap Wrapper)"]
    Components --> EditorBubble["EditorBubble (Floating Menu)"]
    Components --> EditorCommand["EditorCommand (Command UI)"]
    
    Extensions --> StarterKit["StarterKit"]
    Extensions --> AIHighlight["AIHighlight"]
    Extensions --> SlashCommand["SlashCommand"]
    Extensions --> ImageResizer["ImageResizer"]
    Extensions --> Twitter["Twitter"]
    Extensions --> Mathematics["Mathematics"]
    
    Plugins --> UploadImages["UploadImagesPlugin"]
    
    EditorRoot --> JotaiStore["Jotai Store"]
    EditorRoot --> CommandTunnel["Command Tunnel"]
    
    EditorContent --> TiptapEditor["Tiptap Editor Instance"]
    
    SlashCommand --> CommandSuggestion["Suggestion API"]
```

### Key Components

#### EditorRoot

`EditorRoot` is the parent component that provides the Jotai store and command tunnel context. It establishes the foundation for state management and command handling:

```typescript
export const EditorRoot: FC<EditorRootProps> = ({ children }) => {
  const tunnelInstance = useRef(tunnel()).current;

  return (
    <Provider store={novelStore}>
      <EditorCommandTunnelContext.Provider value={tunnelInstance}>{children}</EditorCommandTunnelContext.Provider>
    </Provider>
  );
};
```

#### EditorContent

`EditorContent` wraps Tiptap's `EditorProvider` and renders the actual editor content:

```typescript
export const EditorContent = forwardRef<HTMLDivElement, EditorContentProps>(
  ({ className, children, initialContent, ...rest }, ref) => (
    <div ref={ref} className={className}>
      <EditorProvider {...rest} content={initialContent}>
        {children}
      </EditorProvider>
    </div>
  ),
);
```

#### EditorCommand

`EditorCommand` powers the slash command interface, implementing a command palette that appears when a user types '/'.

Sources: [packages/headless/src/components/editor.tsx:19-46](), [packages/headless/src/components/editor-command.tsx](), [packages/headless/src/components/index.ts]()

## Extension System

Novel leverages Tiptap's extension system to add functionality to the editor in a modular way:

```mermaid
graph TD
    Extensions["Novel Extensions"]
    
    Extensions --> Core["Core Tiptap Extensions"]
    Extensions --> Custom["Custom Novel Extensions"]
    
    Core --> StarterKit["StarterKit"]
    Core --> Underline["TiptapUnderline"]
    Core --> Link["TiptapLink"]
    Core --> Image["TiptapImage"]
    Core --> CodeBlock["CodeBlockLowlight"]
    
    Custom --> SlashCommand["SlashCommand"]
    Custom --> Twitter["Twitter"]
    Custom --> Mathematics["Mathematics"]
    Custom --> AIHighlight["AIHighlight"]
    Custom --> ImageResizer["ImageResizer"]
    Custom --> CustomKeymap["CustomKeymap"]
    
    StarterKit --> BasicFormatting["Basic Formatting"]
    StarterKit --> Headings["Headings"]
    StarterKit --> Lists["Lists"]
    
    SlashCommand --> SuggestionAPI["Suggestion API"]
    SlashCommand --> CommandItems["Command Items"]
```

### Core Extensions

These extensions come from Tiptap and provide essential editor functionality:

- **StarterKit**: A collection of essential extensions (paragraphs, headings, bold, italic, etc.)
- **TiptapLink**: Adds support for hyperlinks
- **TiptapImage**: Adds support for images
- **CodeBlockLowlight**: Provides syntax highlighting for code blocks
- **CharacterCount**: Tracks character and word count

### Custom Extensions

Novel adds several custom extensions to enhance functionality:

- **SlashCommand**: Implements the '/' command palette
- **Twitter**: Enables embedding tweets
- **Mathematics**: Adds KaTeX-powered mathematical equations
- **AIHighlight**: Highlights AI-generated text
- **ImageResizer**: Adds image resizing capabilities 
- **CustomKeymap**: Provides custom keyboard shortcuts

Sources: [packages/headless/src/extensions/index.ts:1-88](), [apps/web/components/tailwind/extensions.ts:1-184]()

## Command System Architecture

The command system is a central feature of Novel, providing an intuitive interface for inserting and manipulating content:

```mermaid
sequenceDiagram
    participant User
    participant EditorContent as "EditorContent"
    participant SlashCmd as "SlashCommand Extension"
    participant EditorCommand as "EditorCommand Component"
    participant TiptapEditor as "Tiptap Editor"
    
    User->>EditorContent: Types "/"
    EditorContent->>SlashCmd: Activates slash command
    SlashCmd->>EditorCommand: Shows command palette
    User->>EditorCommand: Selects command item
    EditorCommand->>TiptapEditor: Executes command function
    TiptapEditor->>EditorContent: Updates content
```

### Command Components

The command system consists of these key components:

- **EditorCommand**: The command palette container
- **EditorCommandList**: The list of available commands
- **EditorCommandItem**: An individual command option
- **EditorCommandEmpty**: Shown when no results match the query

### Command Tunnel

Novel uses a tunnel pattern for command handling, allowing commands to be dispatched from anywhere in the component tree:

```typescript
export const EditorCommandTunnelContext = createContext({} as ReturnType<typeof tunnel>);
```

This pattern enables the command palette to be rendered at the root level while receiving commands from deeply nested components.

### Slash Command Implementation

The slash command functionality is implemented as a Tiptap extension that integrates with the command components:

```typescript
export const slashCommand = Command.configure({
  suggestion: {
    items: () => suggestionItems,
    render: renderItems,
  },
});
```

Sources: [packages/headless/src/components/editor-command.tsx:1-90](), [packages/headless/src/components/editor-command-item.tsx:1-40](), [apps/web/components/tailwind/slash-command.tsx:1-188]()

## State Management

Novel uses Jotai for lightweight, atomic state management:

```mermaid
graph TD
    StateManagement["State Management"]
    
    StateManagement --> JotaiStore["Jotai Store (novelStore)"]
    StateManagement --> Atoms["Jotai Atoms"]
    
    Atoms --> QueryAtom["queryAtom (command query)"]
    Atoms --> RangeAtom["rangeAtom (selection range)"]
    
    JotaiStore --> EditorRoot["EditorRoot (Provider)"]
    EditorRoot --> Components["Editor Components"]
    
    Components --> EditorCommand["EditorCommand"]
    Components --> EditorBubble["EditorBubble"]
    Components --> Others["Other Components"]
```

The key state atoms are:

```typescript
export const queryAtom = atom("");
export const rangeAtom = atom<Range | null>(null);
```

These atoms are used to track:
- The current query text in the command palette
- The current selection range in the editor

The global store is provided to all components through `EditorRoot`:

```typescript
<Provider store={novelStore}>
  <EditorCommandTunnelContext.Provider value={tunnelInstance}>
    {children}
  </EditorCommandTunnelContext.Provider>
</Provider>
```

Sources: [packages/headless/src/utils/atoms.ts](), [packages/headless/src/components/editor.tsx:19-27]()

## UI Component Integration

In practical usage, Novel's components are assembled into a cohesive UI structure:

```mermaid
graph TD
    TailwindAdvancedEditor["TailwindAdvancedEditor"]
    
    TailwindAdvancedEditor --> EditorRoot["EditorRoot"]
    EditorRoot --> EditorContent["EditorContent"]
    EditorContent --> TiptapEditor["Tiptap Editor Instance"]
    
    EditorContent --> CommandInterface["Command Interface"]
    CommandInterface --> EditorCommand["EditorCommand"]
    EditorCommand --> CommandList["EditorCommandList"]
    CommandList --> CommandItems["EditorCommandItems"]
    
    EditorContent --> FormattingToolbar["Formatting Toolbar"]
    FormattingToolbar --> GenerativeMenu["GenerativeMenuSwitch"]
    FormattingToolbar --> NodeSelector["NodeSelector"]
    FormattingToolbar --> LinkSelector["LinkSelector"]
    FormattingToolbar --> MathSelector["MathSelector"]
    FormattingToolbar --> TextButtons["TextButtons"]
    FormattingToolbar --> ColorSelector["ColorSelector"]
    
    EditorContent --> ImageResizer["ImageResizer"]
```

The `TailwindAdvancedEditor` component demonstrates how to assemble Novel's components with Tailwind styling:

1. `EditorRoot` provides state management context
2. `EditorContent` renders the editor instance
3. `EditorCommand` handles slash commands
4. Various selectors and buttons provide formatting options
5. `ImageResizer` adds image manipulation capabilities

Sources: [apps/web/components/tailwind/advanced-editor.tsx:35-142]()

## Data Flow

The data flow in Novel follows a unidirectional pattern:

```mermaid
flowchart TD
    UserInput["User Input"] --> EditorState["Editor State"]
    EditorState --> CommandsExtensions["Commands & Extensions"]
    CommandsExtensions --> StateUpdate["State Update"]
    StateUpdate --> RenderUI["UI Rendering"]
    RenderUI --> UserView["User View"]
    
    EditorState -.-> LocalStorage["Local Storage"]
    EditorState -.-> APIs["API Endpoints"]
    APIs -.-> EditorState
```

### State Updates and Persistence

Changes to the editor content can be debounced and persisted:

```typescript
const debouncedUpdates = useDebouncedCallback(async (editor: EditorInstance) => {
  const json = editor.getJSON();
  setCharsCount(editor.storage.characterCount.words());
  window.localStorage.setItem("html-content", highlightCodeblocks(editor.getHTML()));
  window.localStorage.setItem("novel-content", JSON.stringify(json));
  window.localStorage.setItem("markdown", editor.storage.markdown.getMarkdown());
  setSaveStatus("Saved");
}, 500);
```

When using the editor, event handlers can be configured:

```typescript
editorProps={{
  handleDOMEvents: {
    keydown: (_view, event) => handleCommandNavigation(event),
  },
  handlePaste: (view, event) => handleImagePaste(view, event, uploadFn),
  handleDrop: (view, event, _slice, moved) => handleImageDrop(view, event, moved, uploadFn),
  attributes: {
    class: "prose prose-lg dark:prose-invert prose-headings:font-title font-default focus:outline-none max-w-full",
  },
}}
onUpdate={({ editor }) => {
  debouncedUpdates(editor);
  setSaveStatus("Unsaved");
}}
```

Sources: [apps/web/components/tailwind/advanced-editor.tsx:56-99]()

## Build and Release Process

Novel uses a modern build and release pipeline:

```mermaid
flowchart TD
    Development["Local Development"] -->|"pnpm dev"| Build
    Development -->|"pnpm lint"| CodeQuality
    
    CodeQuality["Code Quality Checks"] -->|"Biome"| Build
    
    Build["Build Process"] -->|"tsup"| Packaging
    
    Packaging["Packaging"] -->|"changeset"| VersionManagement
    
    VersionManagement["Version Management"] -->|"Update CHANGELOG.md"| ReleasePrep
    
    ReleasePrep["Release Preparation"] --> Publish["Publish Packages"]
```

The build and release process involves:

1. Local development with `pnpm dev`
2. Code quality checks using Biome
3. Building with `tsup` (TypeScript build tool)
4. Version management with changesets
5. Release preparation and publishing

The project defines scripts for managing this process:

| Script | Purpose |
|--------|---------|
| `pnpm dev` | Start development servers |
| `pnpm build` | Build all packages |
| `pnpm lint` | Run linting checks |
| `pnpm typecheck` | Run TypeScript type checking |
| `pnpm changeset` | Create a new changeset |
| `pnpm version:packages` | Update package versions |
| `pnpm publish:packages` | Publish packages to npm |

Sources: [package.json:4-18](), [packages/headless/package.json:13-19](), [packages/headless/CHANGELOG.md]()

## Summary

Novel's architecture is built on a foundation of modular components, powerful extensions, and a flexible command system. The separation between the headless package and specific implementations allows for maximum flexibility while providing a rich editing experience.

The core strengths of this architecture include:

1. **Modularity**: Components and extensions can be used independently
2. **Flexibility**: The headless approach allows for custom styling and integration
3. **Extensibility**: New functionality can be added through the extension system
4. **Command System**: The slash command interface provides an intuitive user experience
5. **AI Integration**: Built-in support for AI-powered features

This architecture enables developers to create powerful, customized editing experiences while leveraging the solid foundation provided by Novel.

---


# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- apps/web/.gitignore
- apps/web/next.config.js
- package.json
- packages/headless/CHANGELOG.md
- packages/headless/package.json
- pnpm-lock.yaml

</details>



Novel is an open-source Notion-style WYSIWYG editor with AI-powered autocompletions. This document provides an architectural overview of the Novel editor system, its core components, and key features. It serves as a starting point for understanding the codebase structure and how the different parts work together.

Sources: [README.md:1-34](), [packages/headless/package.json:1-5]()

## Repository Structure

Novel is organized as a monorepo with multiple packages and applications:

```mermaid
flowchart TD
    subgraph "Novel Repository"
        subgraph "Packages"
            Headless["packages/headless<br>(Core Editor Library)"]
            TSConfig["packages/tsconfig<br>(TypeScript Configuration)"]
        end
        
        subgraph "Applications"
            WebApp["apps/web<br>(Demo Application)"]
            DocsApp["apps/docs<br>(Documentation)"]
        end
        
        subgraph "Build System"
            Turbo["turbo.json"]
            PNPM["pnpm-workspace.yaml"]
            Changesets[".changeset"]
        end
        
        Headless --> WebApp
        TSConfig --> WebApp
        TSConfig --> Headless
    end
```

The repository consists of:
- **packages/headless**: The core editor package that contains the editor components, extensions, and utilities
- **packages/tsconfig**: Shared TypeScript configuration
- **apps/web**: A Next.js application that showcases the editor
- **apps/docs**: Documentation for the editor

Sources: [package.json:1-72](), [packages/headless/package.json:1-82](), [README.md:75-86]()

## Core Architecture

Novel is built on top of [Tiptap](https://tiptap.dev/), a headless editor framework based on [ProseMirror](https://prosemirror.net/). It also integrates with OpenAI for AI-powered features.

```mermaid
flowchart TD
    subgraph "Novel Editor Architecture"
        subgraph "Core Components"
            EditorRoot["EditorRoot<br>(Root Component)"]
            EditorContent["EditorContent<br>(Editor Instance)"]
            EditorBubble["EditorBubble<br>(Floating Menu)"]
            EditorCommand["EditorCommand<br>(Slash Commands)"]
        end
        
        subgraph "Extensions"
            StarterKit["StarterKit"]
            SlashCommand["SlashCommand"]
            AIHighlight["AIHighlight"]
            ImageExt["Image Extensions"]
            OtherExt["Other Extensions"]
        end
        
        subgraph "State Management"
            JotaiStore["Jotai Store"]
            TunnelRat["Tunnel Rat<br>(Command Tunnel)"]
        end
        
        subgraph "External Integrations"
            TiptapCore["Tiptap Core"]
            OpenAI["OpenAI API"]
            BlobStorage["Vercel Blob Storage"]
        end
        
        EditorRoot --> JotaiStore
        EditorRoot --> EditorContent
        EditorContent --> TiptapCore
        EditorContent --> Extensions
        EditorBubble --> EditorContent
        EditorCommand --> EditorContent
        EditorCommand --> TunnelRat
        
        Extensions --> TiptapCore
        SlashCommand --> EditorCommand
        AIHighlight --> OpenAI
        ImageExt --> BlobStorage
    end
```

The architecture consists of:
- **Core Components**: EditorRoot, EditorContent, EditorBubble, EditorCommand
- **Extensions**: Custom and built-in Tiptap extensions for functionality
- **State Management**: Using Jotai for state management and Tunnel Rat for communicating between components
- **External Integrations**: Tiptap, OpenAI, and Vercel Blob Storage

Sources: [packages/headless/package.json:25-54](), [README.md:75-86]()

## Key Components

### Editor Components

Novel's editor is composed of four main components:

1. **EditorRoot**: The root component that sets up the editor context and state management using Jotai.
   
2. **EditorContent**: Renders the actual Tiptap editor instance and manages the editor lifecycle.
   
3. **EditorBubble**: A floating menu that appears when text is selected, providing formatting options.
   
4. **EditorCommand**: Handles slash commands and other command-based interactions.

```mermaid
flowchart TD
    subgraph "Component Hierarchy"
        EditorRoot["EditorRoot"]
        EditorContent["EditorContent"]
        EditorBubble["EditorBubble"]
        EditorCommand["EditorCommand"]
        
        Selectors["Selector Components<br>(Node, Link, Text, Color, AI)"]
        CommandList["Command List"]
        
        EditorRoot --> EditorContent
        EditorRoot --> EditorBubble
        EditorRoot --> EditorCommand
        EditorBubble --> Selectors
        EditorCommand --> CommandList
    end
```

These components work together to provide a cohesive editing experience:
- **EditorRoot** creates the context for all other components
- **EditorContent** contains the actual editable area
- **EditorBubble** provides contextual formatting tools
- **EditorCommand** offers command-based interactions

Sources: [packages/headless/package.json:25-54]()

### Extension System

Novel extends Tiptap's functionality through extensions:

```mermaid
flowchart TD
    subgraph "Extension System"
        Extensions["Novel Extensions"]
        
        subgraph "Core Extensions"
            StarterKit["StarterKit"]
            Underline["Underline"]
            Link["Link"]
            Image["Image"]
            CodeBlock["CodeBlock"]
            Placeholder["Placeholder"]
        end
        
        subgraph "Custom Extensions"
            SlashCommand["SlashCommand"]
            AIHighlight["AIHighlight"]
            Twitter["Twitter"]
            Mathematics["Mathematics"]
            ImageResizer["ImageResizer"]
        end
        
        Extensions --> CoreExtensions["Core Extensions"]
        Extensions --> CustomExtensions["Custom Extensions"]
        
        CoreExtensions --> StarterKit
        CoreExtensions --> Underline
        CoreExtensions --> Link
        CoreExtensions --> Image
        CoreExtensions --> CodeBlock
        CoreExtensions --> Placeholder
        
        CustomExtensions --> SlashCommand
        CustomExtensions --> AIHighlight
        CustomExtensions --> Twitter
        CustomExtensions --> Mathematics
        CustomExtensions --> ImageResizer
    end
```

Notable extensions include:
- **SlashCommand**: Provides a command palette similar to Notion
- **AIHighlight**: Enables AI-powered text highlighting and suggestions
- **Twitter**: Embeds tweets within the editor
- **Mathematics**: Support for mathematical equations using KaTeX
- **ImageResizer**: Allows resizing and manipulating images

Sources: [packages/headless/package.json:25-54]()

## AI Integration

Novel integrates with OpenAI to provide AI-powered features:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Editor as "Novel Editor"
    participant API as "API Endpoints"
    participant OpenAI as "OpenAI API"
    
    User->>Editor: Trigger AI completion (++)
    Editor->>API: Request completion
    API->>OpenAI: Send prompt to OpenAI
    
    Note over API,OpenAI: Rate limiting & validation
    
    OpenAI->>API: Stream response
    API->>Editor: Stream text to editor
    Editor->>User: Display AI-generated text
    
    User->>Editor: Select text
    User->>Editor: Use AI selector
    Editor->>API: Send selected text for improvement
    API->>OpenAI: Request improvement
    OpenAI->>API: Return improved text
    API->>Editor: Insert improved text
    Editor->>User: Display improved text
```

AI features include:
- **Text Completion**: Type `++` to trigger AI completion
- **Text Improvement**: Highlight text and use AI to improve, expand, or shorten it
- **Contextual Generation**: AI-generated content based on surrounding text

The AI integration uses the Vercel AI SDK and OpenAI's API to provide these features.

Sources: [README.md:1-34](), [apps/web/next.config.js:1-52]()

## Image Handling

Novel provides robust image handling capabilities:

```mermaid
flowchart TD
    subgraph "Image Handling"
        Upload["Image Upload"]
        Resize["Image Resize"]
        Store["Image Storage"]
        
        subgraph "Upload Methods"
            Paste["Paste"]
            Drop["Drag & Drop"]
            Command["Slash Command"]
        end
        
        subgraph "Storage Options"
            Blob["Vercel Blob"]
            Custom["Custom Upload Handler"]
        end
        
        Upload --> Paste
        Upload --> Drop
        Upload --> Command
        
        Upload --> Store
        Resize --> Upload
        
        Store --> Blob
        Store --> Custom
    end
```

Key image features:
- **Upload**: Support for paste, drag-and-drop, and command-based uploads
- **Resize**: Ability to resize and manipulate images within the editor
- **Storage**: Integration with Vercel Blob and support for custom storage solutions

Sources: [README.md:46-52](), [packages/headless/package.json:25-54]()

## Technology Stack

Novel is built with modern web technologies:

| Component | Technology |
|-----------|------------|
| Framework | Next.js |
| Editor Base | Tiptap/ProseMirror |
| AI Integration | OpenAI, Vercel AI SDK |
| State Management | Jotai |
| Storage | Vercel Blob |
| Build System | Turborepo, pnpm |
| Styling | TailwindCSS |

This stack provides a solid foundation for a performant, extensible editor with AI capabilities.

Sources: [README.md:75-86](), [packages/headless/package.json:25-54](), [package.json:1-72]()

## Cross-Platform Support

While Novel is primarily built for React, the community has developed adaptors for other frameworks:

- Svelte: https://novel.sh/svelte
- Vue: https://novel.sh/vue
- VSCode Extension: https://novel.sh/vscode

These adaptors extend Novel's reach beyond the React ecosystem.

Sources: [README.md:62-73](), [apps/web/next.config.js:1-52]()

## Getting Started

For those looking to use or contribute to Novel, the repository includes comprehensive setup instructions. Key environment variables for development include:

- `OPENAI_API_KEY`: Required for AI functionality
- `BLOB_READ_WRITE_TOKEN`: For Vercel Blob integration (image uploads)

The development environment can be set up with:

```
pnpm i
pnpm dev
```

Sources: [README.md:46-60]()

## License

Novel is licensed under the Apache-2.0 license, making it available for both personal and commercial use.

Sources: [README.md:102-104](), [packages/headless/package.json:4]()

---

# Page: Architecture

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

# Page: Packages and Repository Structure

# Packages and Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- apps/web/.gitignore
- apps/web/next.config.js
- package.json
- packages/headless/CHANGELOG.md
- packages/headless/package.json
- pnpm-lock.yaml

</details>



This document outlines the organization of the Novel editor codebase, the purpose of each package, and how they relate to each other. It provides a comprehensive reference for understanding the repository's architecture.

## Repository Overview

Novel is structured as a monorepo managed with pnpm workspaces. This architecture allows for better organization of the codebase and more efficient dependency management across multiple packages and applications.

```mermaid
graph TD
    subgraph "Novel Repository"
        Root["Root"]
        Packages["packages/"]
        Apps["apps/"]
        
        Root --> Packages
        Root --> Apps
        
        subgraph "Packages"
            Headless["headless/ (Core editor)"]
            TSConfig["tsconfig/ (Shared TS config)"]
        end
        
        subgraph "Applications"
            Web["web/ (Demo application)"]
            Docs["docs/ (Documentation site)"]
        end
    end
```

Sources: [package.json:1-72](), [pnpm-lock.yaml:1-30](), [.gitignore:1-52]()

## Root Directory Structure

The root directory contains configuration files for the monorepo as a whole:

| File | Purpose |
|------|---------|
| `package.json` | Defines workspace and common scripts |
| `pnpm-lock.yaml` | Lock file for package dependencies |
| `turbo.json` | Configuration for Turborepo build system |
| `.changeset/` | Configuration for versioning and changelogs |
| `.gitignore` | Git ignore patterns |
| `README.md` | Project documentation |

The root `package.json` defines common scripts that operate across all packages:

```
build        - Builds all packages
dev          - Runs development servers
format       - Runs code formatter
lint         - Runs linter
clean        - Cleans build artifacts
typecheck    - Runs TypeScript type checking
```

Sources: [package.json:4-18]()

## Packages

The repository contains two main packages under the `packages/` directory:

### packages/headless

This is the core editor package published to npm as `novel`. It contains the WYSIWYG editor implementation and all its extensions.

```mermaid
graph TD
    subgraph "packages/headless (novel)"
        EditorCore["Editor Core"]
        Extensions["Extensions"]
        Plugins["Plugins"]
        Utils["Utilities"]
        
        EditorCore --> Components["React Components"]
        EditorCore --> TiptapIntegration["Tiptap Integration"]
        
        Extensions --> SlashCommand["SlashCommand"]
        Extensions --> AIHighlight["AIHighlight"]
        Extensions --> ImageResizer["ImageResizer"]
        Extensions --> Mathematics["Mathematics"]
        Extensions --> Twitter["Twitter Embeds"]
        Extensions --> CodeBlock["Code Block"]
        
        Plugins --> UploadImages["UploadImagesPlugin"]
        
        Utils --> AIUtils["AI Utilities"]
        Utils --> TextGeneration["Text Generation"]
    end
```

Key details about the headless package:

- **Published name**: `novel`
- **Version**: 1.0.0
- **Package type**: ESM with CommonJS compatibility
- **License**: Apache-2.0
- **Build system**: tsup
- **Peer dependencies**: React >=18

The package exports both ES modules and CommonJS formats:
```
main: dist/index.cjs
module: dist/index.js
types: dist/index.d.ts
```

Notable dependencies:

| Category | Key Dependencies |
|----------|-----------------|
| Editor Foundation | @tiptap/core, @tiptap/react, @tiptap/starter-kit |
| Extensions | @tiptap/extension-* (multiple extensions) |
| State Management | jotai, tunnel-rat |
| Command Interface | cmdk |
| Special Content | katex, react-tweet |
| UI Features | tippy.js, react-moveable |
| Markdown | react-markdown, tiptap-markdown |

Sources: [packages/headless/package.json:1-82](), [packages/headless/CHANGELOG.md:1-320]()

### packages/tsconfig

A shared TypeScript configuration package used by other packages in the monorepo to ensure consistent TypeScript settings.

This package is referenced as a workspace dependency in both the headless package and the web application:

```
"tsconfig": "workspace:*"
```

Sources: [packages/headless/package.json:61](), [pnpm-lock.yaml:272-275]()

## Applications

The repository contains two applications under the `apps/` directory:

### apps/web

A Next.js application that demonstrates the Novel editor in action. This serves as both a showcase and a development environment for testing the editor.

```mermaid
graph TD
    subgraph "apps/web"
        NextApp["Next.js Application"]
        NovelIntegration["Novel Integration"]
        AIFeatures["AI Features"]
        UIComponents["UI Components"]
        
        NextApp --> Pages["Pages"]
        NextApp --> APIRoutes["API Routes"]
        
        NovelIntegration --> EditorInstance["Editor Instance"]
        
        AIFeatures --> OpenAI["OpenAI Integration"]
        AIFeatures --> VercelAISDK["Vercel AI SDK"]
        AIFeatures --> Upstash["Upstash Ratelimit"]
        
        UIComponents --> RadixUI["Radix UI Components"]
        UIComponents --> TailwindCSS["TailwindCSS"]
    end
```

Key dependencies:
- Local `novel` package (workspace:^)
- Next.js 15.1.4
- OpenAI API for AI features
- Vercel AI SDK for streaming completions
- Radix UI for component primitives
- TailwindCSS for styling

The app also includes redirects for documentation, GitHub repository, and community resources.

Sources: [apps/web/next.config.js:1-52](), [pnpm-lock.yaml:37-162]()

### apps/docs

A documentation site for Novel that contains guides, API references, and examples (mentioned in the high-level architecture diagram).

## Build and Release Pipeline

Novel uses a modern build and release pipeline with several tools:

```mermaid
flowchart TD
    Development["Local Development"] -->|"pnpm dev"| DevProcess["Development Process"]
    Development -->|"pnpm build"| BuildProcess["Build Process"]
    Development -->|"pnpm lint"| LintProcess["Lint Process"]
    
    BuildProcess -->|"turbo build"| TurboBuild["Turbo Build System"]
    TurboBuild --> BuildHeadless["Build headless package"]
    TurboBuild --> BuildWeb["Build web app"]
    TurboBuild --> BuildDocs["Build docs"]
    
    BuildHeadless -->|"tsup"| CompiledFiles["Compiled JS/TS Files"]
    
    ReleaseProcess["Release Process"] -->|"pnpm changeset"| Changeset["Create Changeset"]
    ReleaseProcess -->|"pnpm version:packages"| Version["Update Version"]
    ReleaseProcess -->|"pnpm publish:packages"| Publish["Publish to npm"]
    
    Version --> UpdateChangelog["Update CHANGELOG.md"]
```

The pipeline uses:
- **pnpm**: Fast, disk space efficient package manager
- **Turbo**: High-performance build system for JavaScript/TypeScript monorepos
- **tsup**: TypeScript build tool (used by headless package)
- **Changesets**: For versioning and changelog management
- **Biome**: For linting and formatting

Sources: [package.json:4-31](), [packages/headless/package.json:13-19]()

## Dependencies Between Packages and Applications

```mermaid
graph TD
    subgraph "Workspace Dependencies"
        Web["apps/web"]
        Docs["apps/docs"]
        Headless["packages/headless"]
        TSConfig["packages/tsconfig"]
        
        Web -->|"imports novel"| Headless
        Web -->|"uses tsconfig"| TSConfig
        Docs -->|"may import novel"| Headless
        Docs -->|"may use tsconfig"| TSConfig
        Headless -->|"uses tsconfig"| TSConfig
    end
    
    subgraph "External Usage"
        ExternalApp["External React App"]
        ExternalApp -->|"npm install novel"| PublishedPackage["novel (npm)"]
    end
    
    Headless -->|"published as"| PublishedPackage
```

Key relationships:
- The `web` app imports the `headless` package locally via workspace reference
- Both `web` and `headless` use the shared `tsconfig` package
- The `headless` package is published to npm as `novel`
- External applications can install and use the published `novel` package

Sources: [pnpm-lock.yaml:108-111](), [packages/headless/package.json:1-3]()

## Development Workflow

The development workflow in the Novel repository follows these patterns:

1. **Local development**: Run `pnpm dev` to start development servers for all packages and applications
2. **Making changes**: Update code in the respective package or application
3. **Building**: Run `pnpm build` to build all packages and applications
4. **Type checking**: Run `pnpm typecheck` to check TypeScript types
5. **Linting and formatting**: Run `pnpm lint` and `pnpm format` to ensure code quality
6. **Releasing**: Use changesets to manage versions and publish packages

Sources: [package.json:4-18](), [README.md:55-60]()

## Conclusion

The Novel repository is organized as a monorepo with a clear separation between packages and applications. The core editor functionality is contained in the `headless` package, which is published to npm as `novel`. The `web` application demonstrates the editor in action, while the `docs` application provides documentation. This structure allows for efficient development and testing while maintaining a clean package for end users.

Sources: [package.json:1-72](), [packages/headless/package.json:1-82](), [README.md:1-105]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/headless/src/components/editor-bubble.tsx
- packages/headless/src/components/editor-command-item.tsx
- packages/headless/src/components/editor-command.tsx
- packages/headless/src/components/editor.tsx
- packages/headless/src/components/index.ts
- packages/headless/src/extensions/twitter.tsx
- packages/headless/src/index.ts
- packages/headless/src/utils/atoms.ts
- packages/headless/src/utils/store.ts
- turbo.json

</details>



This document explains the core editor components provided by Novel's headless package and how they interact to create a rich text editing experience. These components serve as the foundation for building a complete editor interface. For information about the extension system that adds functionality to these core components, see [Extension System](#2.3).

## Component Overview

The Novel editor is built around a set of core React components that work together to provide a modular, customizable editing experience. These components handle different aspects of the editor's functionality, from rendering the actual editor to managing commands and UI elements.

```mermaid
graph TD
    A["EditorRoot"] --> B["EditorContent"]
    A --> C["EditorBubble"]
    A --> D["EditorCommand"]
    D --> E["EditorCommandList"]
    D --> F["EditorCommandItem"]
```

Sources: [packages/headless/src/components/index.ts:5-9](), [packages/headless/src/index.ts:3-15]()

## Component Hierarchy and State Management

The Novel editor uses a hierarchical component structure with Jotai for state management and a tunnel pattern for command handling.

```mermaid
graph TD
    A["EditorRoot"] -->|"Provides context"| B["Jotai Store (novelStore)"]
    A -->|"Provides context"| C["Command Tunnel"]
    B --- D["queryAtom"]
    B --- E["rangeAtom"]
    A -->|"Contains"| F["EditorContent"]
    A -->|"Contains"| G["EditorBubble"]
    A -->|"Contains"| H["EditorCommand"]
    F -->|"Renders"| I["Tiptap EditorProvider"]
    G -->|"Uses"| J["Tiptap BubbleMenu"]
    H -->|"Uses"| K["CMDK Command"]
    K -->|"Reads/Writes"| D
    K -->|"Reads"| E
```

Sources: [packages/headless/src/components/editor.tsx:19-27](), [packages/headless/src/utils/store.ts:1-5](), [packages/headless/src/utils/atoms.ts:1-6]()

## Core Components in Detail

### 1. EditorRoot

`EditorRoot` is the top-level component that initializes the editor environment. It provides two critical contexts to its children:

1. **Jotai Store Provider**: Provides the shared state management using `novelStore`
2. **Command Tunnel Context**: Creates a tunnel for command handling across components

```typescript
// EditorRoot usage example
<EditorRoot>
  <EditorContent>
    <EditorBubble>
      {/* Bubble menu content */}
    </EditorBubble>
    <EditorCommand>
      {/* Command menu content */}
    </EditorCommand>
  </EditorContent>
</EditorRoot>
```

Sources: [packages/headless/src/components/editor.tsx:19-27]()

### 2. EditorContent

`EditorContent` is a wrapper around Tiptap's `EditorProvider` that renders the actual editor interface. It accepts all the props that `EditorProvider` accepts, with the addition of:

- `initialContent`: The initial JSON content for the editor
- `className`: CSS class for styling the editor container
- `children`: Additional React children to render inside the editor container

```typescript
// EditorContent props
interface EditorContentProps {
  readonly children?: ReactNode;
  readonly className?: string;
  readonly initialContent?: JSONContent;
  // Plus all EditorProvider props except 'content'
}
```

Sources: [packages/headless/src/components/editor.tsx:29-45]()

### 3. EditorBubble

`EditorBubble` creates a floating bubble menu that appears when text is selected in the editor. It's built on top of Tiptap's `BubbleMenu` component and provides additional functionality:

- Shows only when text is selected and the editor is editable
- Doesn't show when an image is selected or when using node selection (for drag handles)
- Supports updating the bubble position and placement
- Prevents blur events from propagating (to maintain focus)

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant EditorBubble
    participant BubbleMenu
    
    User->>Editor: Selects text
    Editor->>EditorBubble: Selection event
    EditorBubble->>EditorBubble: shouldShow() check
    alt Not empty selection && Editor is editable && Not a node selection
        EditorBubble->>BubbleMenu: Show bubble menu
        BubbleMenu->>User: Display formatting options
    else
        EditorBubble->>BubbleMenu: Hide bubble menu
    end
```

Sources: [packages/headless/src/components/editor-bubble.tsx:1-72]()

### 4. EditorCommand System

The command system consists of several components that work together to implement the slash command functionality:

#### EditorCommand

`EditorCommand` is the main component that renders a command menu using the [CMDK](https://cmdk.paco.me/) library. It:

1. Uses the command tunnel to render at the right position
2. Manages command input and query state
3. Handles keyboard navigation events

#### EditorCommandItem

`EditorCommandItem` represents a single command in the command menu. It:

1. Receives the current editor instance and selection range
2. Executes a command when selected
3. Extends the CMDK `CommandItem` with editor-specific functionality

#### EditorCommandOut

`EditorCommandOut` is used internally to synchronize the slash command state. It:

1. Receives query and range information from the editor
2. Updates the global Jotai state
3. Sets up keyboard navigation event handlers

```mermaid
graph TD
    A["EditorCommand"] -->|"Uses"| B["Command Tunnel"]
    A -->|"Reads/Writes"| C["queryAtom"]
    
    D["EditorCommandOut"] -->|"Writes"| C
    D -->|"Writes"| E["rangeAtom"]
    D -->|"Sets up"| F["Keyboard Navigation"]
    
    G["EditorCommandItem"] -->|"Reads"| E
    G -->|"Executes command on"| H["Editor Instance"]
```

Sources: [packages/headless/src/components/editor-command.tsx:1-90](), [packages/headless/src/components/editor-command-item.tsx:1-40]()

## State Management

Novel uses [Jotai](https://jotai.org/) for state management with two primary atoms:

1. **queryAtom**: Stores the current query string for slash commands
2. **rangeAtom**: Stores the current selection range where a command would be applied

These atoms are provided through the `novelStore` created by `EditorRoot` and accessed by various components:

| Atom | Purpose | Used By |
|------|---------|---------|
| `queryAtom` | Stores command query text | `EditorCommand`, `EditorCommandOut` |
| `rangeAtom` | Stores selection range | `EditorCommandOut`, `EditorCommandItem` |

Sources: [packages/headless/src/utils/atoms.ts:1-6](), [packages/headless/src/utils/store.ts:1-5]()

## Data Flow and Component Communication

The Novel editor uses a combination of React context, Jotai atoms, and the tunnel pattern to facilitate communication between components.

```mermaid
sequenceDiagram
    participant User
    participant EditorContent
    participant EditorCommandOut
    participant JotaiStore
    participant EditorCommand
    participant EditorCommandItem
    
    User->>EditorContent: Types "/"
    EditorContent->>EditorCommandOut: Sends query="/" and range
    EditorCommandOut->>JotaiStore: Updates queryAtom and rangeAtom
    JotaiStore->>EditorCommand: Notifies of state change
    EditorCommand->>User: Shows command menu
    User->>EditorCommand: Selects command
    EditorCommand->>EditorCommandItem: Triggers onCommand
    EditorCommandItem->>EditorContent: Executes command on editor
    EditorContent->>User: Updates content
```

Sources: [packages/headless/src/components/editor-command.tsx:1-90](), [packages/headless/src/components/editor-command-item.tsx:1-40]()

## Extensions and Core Components

While core components provide the structure and basic functionality, extensions add specific editing features. Extensions like `Twitter` (shown below) demonstrate how Novel extends the editor with custom functionality:

```mermaid
graph TD
    A["Core Components"] -->|"Provide structure"| B["EditorContent"]
    C["Extensions"] -->|"Add functionality to"| B
    C -->|"Examples"| D["Twitter Extension"]
    D -->|"Adds"| E["Tweet Node"]
    D -->|"Provides"| F["setTweet Command"]
    D -->|"Handles"| G["Tweet URL Pasting"]
```

Sources: [packages/headless/src/extensions/twitter.tsx:1-154]()

## Integration Example

Here's how the core components work together in a typical implementation:

```typescript
// Example integration of core components
<EditorRoot>
  <EditorContent
    initialContent={initialContent}
    extensions={[
      // Extensions that add functionality
      StarterKit,
      SlashCommand,
      AIHighlight,
      // ...more extensions
    ]}
    className="editor-container"
  >
    <EditorBubble>
      {/* Bubble menu content for formatting */}
      <EditorBubbleItem>Bold</EditorBubbleItem>
      <EditorBubbleItem>Italic</EditorBubbleItem>
    </EditorBubble>
    
    <EditorCommand>
      <EditorCommandList>
        <EditorCommandItem onCommand={({ editor }) => 
          editor.commands.insertContent('Hello')
        }>
          Insert Hello
        </EditorCommandItem>
        {/* More command items */}
      </EditorCommandList>
    </EditorCommand>
  </EditorContent>
</EditorRoot>
```

Sources: [packages/headless/src/components/index.ts:1-10](), [packages/headless/src/index.ts:1-71]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/components/tailwind/advanced-editor.tsx
- apps/web/components/tailwind/extensions.ts
- apps/web/components/tailwind/generative/ai-completion-command.tsx
- apps/web/components/tailwind/slash-command.tsx
- apps/web/components/tailwind/ui/popover.tsx
- apps/web/components/tailwind/ui/scroll-area.tsx
- apps/web/lib/content.ts
- apps/web/lib/utils.ts
- apps/web/styles/fonts.ts
- packages/headless/src/extensions/index.ts

</details>



This document describes the extension system used in Novel, detailing how Tiptap extensions are integrated, customized, and utilized to provide the rich editing capabilities of the Novel editor. The extension system forms a critical part of Novel's architecture, enabling features like slash commands, AI integration, custom nodes, and formatting options.

For information about the overall architecture, see [Architecture](#2) and for details about implementing custom extensions, see [Custom Extensions](#5.3).

## Introduction to Extension System

The Novel editor builds upon the Tiptap framework, which uses a composable extension system to enable editor functionality. Extensions in this context are self-contained modules that add specific features, nodes, marks, or behaviors to the editor. They can range from simple text formatting tools to complex components like image uploaders or AI integration.

```mermaid
flowchart TD
    subgraph "Novel Editor"
        EdRoot["EditorRoot"]
        EdContent["EditorContent"]
        EdCommand["EditorCommand"]
        
        TiptapEditor["Tiptap Editor Instance"]
        
        Extensions["Extension System"]
        
        Plugins["Plugins"]
        
        EdRoot --> EdContent
        EdContent --> TiptapEditor
        TiptapEditor --> Extensions
        TiptapEditor --> Plugins
    end
    
    subgraph "Extension Types"
        CoreExt["Core Tiptap Extensions"]
        CustomExt["Novel Custom Extensions"]
        
        Extensions --> CoreExt
        Extensions --> CustomExt
    end
    
    subgraph "Core Extensions"
        StarterKit["StarterKit"]
        TextStyle["TextStyle"]
        Image["TiptapImage"]
        Link["TiptapLink"]
        Underline["TiptapUnderline"]
    end
    
    subgraph "Custom Extensions"
        SlashCmd["SlashCommand"]
        AIHighlight["AIHighlight"]
        ImageResizer["ImageResizer"]
        Twitter["Twitter"]
        Mathematics["Mathematics"]
        CustomKeymap["CustomKeymap"]
    end
    
    CoreExt --> StarterKit
    CoreExt --> TextStyle
    CoreExt --> Image
    CoreExt --> Link
    CoreExt --> Underline
    
    CustomExt --> SlashCmd
    CustomExt --> AIHighlight
    CustomExt --> ImageResizer
    CustomExt --> Twitter
    CustomExt --> Mathematics
    CustomExt --> CustomKeymap
```

Sources: [packages/headless/src/extensions/index.ts:1-88](), [apps/web/components/tailwind/extensions.ts:1-184]()

## Core Extension Architecture

The extension system in Novel is divided into two main categories:

1. **Core Tiptap Extensions**: Standard extensions provided by the Tiptap framework that handle basic editing functionalities
2. **Novel Custom Extensions**: Custom extensions developed specifically for Novel to provide unique features

Extensions are composed together and passed to the editor instance when initializing. Each extension can be configured with custom settings to modify its behavior.

```mermaid
flowchart TD
    subgraph "Extension System Architecture"
        Extensions["Extensions"]
        
        Extensions --> CoreTiptap["Core Tiptap Extensions"]
        Extensions --> NovelCustom["Novel Custom Extensions"]
        
        CoreTiptap --> StarterKit["StarterKit (Base Features)"]
        CoreTiptap --> ContentNodes["Content Node Extensions"]
        CoreTiptap --> Marks["Mark Extensions"]
        
        NovelCustom --> SpecialFeatures["Special Feature Extensions"]
        NovelCustom --> UIFeatures["UI Feature Extensions"]
        
        ContentNodes --> Image["Image"]
        ContentNodes --> HRule["HorizontalRule"]
        ContentNodes --> CodeBlock["CodeBlock"]
        ContentNodes --> TaskList["TaskList"]
        
        Marks --> Link["Link"]
        Marks --> TextStyle["TextStyle"]
        Marks --> Underline["Underline"]
        Marks --> Color["Color"]
        Marks --> Highlight["Highlight"]
        
        SpecialFeatures --> Twitter["Twitter Embeds"]
        SpecialFeatures --> Youtube["YouTube Embeds"]
        SpecialFeatures --> Math["Mathematics (LaTeX)"]
        SpecialFeatures --> AIHighlight["AI Highlight"]
        
        UIFeatures --> SlashCommand["Slash Command"]
        UIFeatures --> ImageResizer["Image Resizer"]
        UIFeatures --> CustomKeymap["Custom Keyboard Shortcuts"]
    end
```

Sources: [packages/headless/src/extensions/index.ts:1-88](), [apps/web/components/tailwind/extensions.ts:1-184]()

## Extension Types and Functionality

The Novel editor includes several types of extensions, each serving different purposes:

### Core Extensions

These extensions provide fundamental editing functionality and are mostly imported from the Tiptap framework.

| Extension | Purpose | Source |
|-----------|---------|--------|
| StarterKit | Bundle of essential extensions (headings, paragraphs, bold, italic, etc.) | Tiptap |
| Color | Text color manipulation | Tiptap |
| TextStyle | Text styling capabilities | Tiptap |
| Highlight | Text highlighting with multiple colors | Tiptap |
| TiptapLink | Hyperlink handling | Tiptap |
| TiptapImage | Basic image handling | Tiptap |
| TiptapUnderline | Underline formatting | Tiptap |
| TaskList/TaskItem | Checkable todo lists | Tiptap |
| HorizontalRule | Horizontal divider lines | Tiptap |
| Placeholder | Placeholder text | Tiptap |

### Novel Custom Extensions

These extensions are developed specifically for Novel to provide unique features:

| Extension | Purpose | Source |
|-----------|---------|--------|
| SlashCommand | Command menu triggered by typing "/" | Novel |
| AIHighlight | AI-powered text highlighting and suggestions | Novel |
| ImageResizer | Interactive image resizing capability | Novel |
| Twitter | Twitter embed functionality | Novel |
| Mathematics | LaTeX math expressions support | Novel |
| Youtube | YouTube video embedding | Novel |
| CustomKeymap | Custom keyboard shortcuts | Novel |
| UpdatedImage | Enhanced image handling | Novel |

Sources: [packages/headless/src/extensions/index.ts:1-88](), [apps/web/components/tailwind/extensions.ts:1-184]()

## Extension Implementation

Extensions in Novel follow the Tiptap extension pattern. They can be configured when they are initialized and are then combined into an array to be passed to the editor.

### Core Extension Implementation

Many core extensions are used directly from Tiptap with custom configuration:

```mermaid
flowchart LR
    subgraph "Extension Configuration Flow"
        Import["Import Extension"]
        Configure["Configure Extension"]
        Export["Export Configured Extension"]
        Use["Use in Editor"]
        
        Import --> Configure
        Configure --> Export
        Export --> Use
    end
```

For example, the Placeholder extension is configured to show different placeholders based on the node type:

```typescript
const PlaceholderExtension = Placeholder.configure({
  placeholder: ({ node }) => {
    if (node.type.name === "heading") {
      return `Heading ${node.attrs.level}`;
    }
    return "Press '/' for commands";
  },
  includeChildren: true,
});
```

Sources: [packages/headless/src/extensions/index.ts:25-33]()

### Custom Extension Implementation

Novel defines several custom extensions to provide specialized functionality. These extensions often extend Tiptap's core extensions or create entirely new ones.

For example, the HorizontalRule extension is extended to add custom input rules:

```typescript
const Horizontal = HorizontalRule.extend({
  addInputRules() {
    return [
      new InputRule({
        find: /^(?:---|—-|___\s|\*\*\*\s)$/u,
        handler: ({ state, range }) => {
          const attributes = {};
          const { tr } = state;
          const start = range.from;
          const end = range.to;
          tr.insert(start - 1, this.type.create(attributes)).delete(tr.mapping.map(start), tr.mapping.map(end));
        },
      }),
    ];
  },
});
```

Sources: [packages/headless/src/extensions/index.ts:44-61]()

## Using Extensions in Novel

Extensions are combined into an array and passed to the `EditorContent` component. The main implementation is in the `advanced-editor.tsx` file:

```mermaid
flowchart TD
    subgraph "Extension Usage Flow"
        DefExt["Define Extensions Array"]
        PassEditor["Pass to EditorContent Component"]
        InitEditor["Initialize Editor with Extensions"]
        RenderFeatures["Render Editor with Features"]
        
        DefExt --> PassEditor
        PassEditor --> InitEditor
        InitEditor --> RenderFeatures
    end
```

In the TailwindAdvancedEditor component, extensions are imported and used like this:

```typescript
const extensions = [...defaultExtensions, slashCommand];

// Later in the component:
<EditorContent
  initialContent={initialContent}
  extensions={extensions}
  // Other props...
/>
```

Sources: [apps/web/components/tailwind/advanced-editor.tsx:33-86]()

## Extension Configuration with Tailwind

Novel provides a way to configure extensions with Tailwind CSS styles, which is implemented in `extensions.ts`:

```mermaid
flowchart TD
    subgraph "Tailwind Extension Configuration"
        Import["Import Base Extensions"]
        AddTW["Add Tailwind Classes"]
        Config["Configure Extension Properties"]
        Export["Export as defaultExtensions"]
        
        Import --> AddTW
        AddTW --> Config
        Config --> Export
    end
```

For instance, the Link extension is configured with Tailwind classes:

```typescript
const tiptapLink = TiptapLink.configure({
  HTMLAttributes: {
    class: cx(
      "text-muted-foreground underline underline-offset-[3px] hover:text-primary transition-colors cursor-pointer",
    ),
  },
});
```

Sources: [apps/web/components/tailwind/extensions.ts:33-39]()

## Key Custom Extensions

### Slash Command Extension

The Slash Command extension provides a command palette when typing `/` in the editor:

```mermaid
flowchart TD
    subgraph "Slash Command Extension"
        Type["/Type Slash"]
        Show["Show Command Menu"]
        Select["Select Command"]
        Execute["Execute Action"]
        
        Type --> Show
        Show --> Select
        Select --> Execute
    end
    
    subgraph "Implementation Components"
        SuggItems["Suggestion Items"]
        RenderFunc["Render Function"]
        CommandConf["Command Configuration"]
        
        SuggItems --> CommandConf
        RenderFunc --> CommandConf
    end
```

The slash command is configured using the `Command` extension from Novel with custom suggestion items:

```typescript
export const slashCommand = Command.configure({
  suggestion: {
    items: () => suggestionItems,
    render: renderItems,
  },
});
```

The suggestion items define the available commands and their actions:

```typescript
export const suggestionItems = createSuggestionItems([
  {
    title: "Text",
    description: "Just start typing with plain text.",
    searchTerms: ["p", "paragraph"],
    icon: <Text size={18} />,
    command: ({ editor, range }) => {
      editor.chain().focus().deleteRange(range).toggleNode("paragraph", "paragraph").run();
    },
  },
  // Other items...
]);
```

Sources: [apps/web/components/tailwind/slash-command.tsx:1-188](), [apps/web/components/tailwind/advanced-editor.tsx:33]()

### Image Handling Extensions

Novel includes several extensions for handling images:

1. **TiptapImage**: Basic image support from Tiptap
2. **UpdatedImage**: Enhanced image capabilities
3. **ImageResizer**: Interactive image resizing

For example, the TiptapImage extension is configured with Tailwind classes and enhanced with the UploadImagesPlugin:

```typescript
const tiptapImage = TiptapImage.extend({
  addProseMirrorPlugins() {
    return [
      UploadImagesPlugin({
        imageClass: cx("opacity-40 rounded-lg border border-stone-200"),
      }),
    ];
  },
}).configure({
  allowBase64: true,
  HTMLAttributes: {
    class: cx("rounded-lg border border-muted"),
  },
});
```

Sources: [apps/web/components/tailwind/extensions.ts:41-54]()

### Special Content Extensions

Novel includes extensions for specialized content types:

1. **Twitter**: Embeds tweets
2. **Youtube**: Embeds YouTube videos
3. **Mathematics**: Renders LaTeX mathematical expressions

The Mathematics extension, for example, is configured to use KaTeX for rendering:

```typescript
const mathematics = Mathematics.configure({
  HTMLAttributes: {
    class: cx("text-foreground rounded p-1 hover:bg-accent cursor-pointer"),
  },
  katexOptions: {
    throwOnError: false,
  },
});
```

Sources: [apps/web/components/tailwind/extensions.ts:140-147](), [packages/headless/src/extensions/index.ts:16-17]()

## Putting it All Together

In Novel, extensions are combined and passed to the editor to create a cohesive editing experience. The `defaultExtensions` array in `extensions.ts` collects all the configured extensions:

```typescript
export const defaultExtensions = [
  starterKit,
  placeholder,
  tiptapLink,
  tiptapImage,
  updatedImage,
  taskList,
  taskItem,
  horizontalRule,
  aiHighlight,
  codeBlockLowlight,
  youtube,
  twitter,
  mathematics,
  characterCount,
  TiptapUnderline,
  markdownExtension,
  HighlightExtension,
  TextStyle,
  Color,
  CustomKeymap,
  GlobalDragHandle,
];
```

These extensions are then used in the editor component to enable the various features of the Novel editor.

Sources: [apps/web/components/tailwind/extensions.ts:162-184](), [apps/web/components/tailwind/advanced-editor.tsx:33]()

## Extension Interaction Diagram

The following diagram illustrates how extensions interact with other components in the Novel editor:

```mermaid
sequenceDiagram
    participant User
    participant Editor as "EditorContent"
    participant Extensions as "Extensions"
    participant Tiptap as "Tiptap Core"
    participant DOM as "DOM"
    
    User->>Editor: Type or interact
    Editor->>Tiptap: Process input
    Tiptap->>Extensions: Apply extensions
    
    alt Formatting (TextStyle, Color, etc.)
        Extensions->>Tiptap: Apply marks
        Tiptap->>DOM: Update content with marks
    else Content (Image, Twitter, etc.)
        Extensions->>Tiptap: Create nodes
        Tiptap->>DOM: Render specialized nodes
    else Commands (SlashCommand)
        Extensions->>Editor: Show command menu
        User->>Editor: Select command
        Editor->>Extensions: Execute command
        Extensions->>Tiptap: Modify content
        Tiptap->>DOM: Update view
    end
    
    DOM->>User: Show formatted/updated content
```

Sources: [apps/web/components/tailwind/advanced-editor.tsx:72-139](), [packages/headless/src/extensions/index.ts:1-88]()

## Summary

The extension system in Novel provides a flexible and powerful way to add and customize editor functionality. By leveraging Tiptap's extension architecture and adding custom extensions, Novel creates a rich editing experience with features like slash commands, AI integration, and specialized content types. Developers can further extend this system by creating their own extensions or configuring existing ones to match their needs.

---

# Page: Features

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/.env.example
- apps/web/app/api/generate/route.ts
- apps/web/app/page.tsx
- apps/web/components/tailwind/advanced-editor.tsx
- apps/web/components/tailwind/extensions.ts
- apps/web/components/tailwind/generative/ai-completion-command.tsx
- apps/web/components/tailwind/slash-command.tsx
- apps/web/components/tailwind/ui/command.tsx
- apps/web/components/tailwind/ui/popover.tsx
- apps/web/components/tailwind/ui/scroll-area.tsx
- apps/web/package.json
- packages/headless/src/extensions/index.ts

</details>



This document provides a comprehensive overview of the key features available in the Novel editor. Novel is a rich text editor built on Tiptap that combines powerful editing capabilities with AI-assisted writing features. This page covers the core functionality, AI integration, slash commands, image handling, and special content types supported by the editor.

For information about the overall architecture of Novel, see [Architecture](#2).

## Core Editing Features

Novel provides a rich text editing experience with a wide range of formatting options and content types:

| Feature Category | Capabilities |
| --------------- | ------------ |
| Text Formatting | Bold, italic, underline, highlighting, text color |
| Text Structures | Paragraphs, headings (H1-H3), blockquotes |
| Lists | Bullet lists, numbered lists, task lists (checkboxes) |
| Media | Images, YouTube videos, Twitter embeds |
| Code | Code blocks with syntax highlighting |
| Special Content | Mathematics/LaTeX, horizontal rules |

The editor is built on Tiptap's extension system, with custom extensions added to enhance functionality.

```mermaid
flowchart TD
    subgraph "Novel Editor Core Features"
        Editor["EditorContent Component"]
        Editor --> Formatting["Text Formatting"]
        Editor --> Structure["Text Structure"]
        Editor --> Lists["Lists"]
        Editor --> Media["Media Content"]
        Editor --> Code["Code Blocks"]
        Editor --> Special["Special Content"]
        
        Formatting --> Bold["Bold"]
        Formatting --> Italic["Italic"] 
        Formatting --> Underline["Underline"]
        Formatting --> Highlight["Highlight"]
        Formatting --> Color["Text Color"]
        
        Structure --> Paragraph["Paragraph"]
        Structure --> Heading["Headings (H1-H3)"]
        Structure --> Quote["Blockquote"]
        
        Lists --> Bullet["Bullet Lists"]
        Lists --> Numbered["Numbered Lists"]
        Lists --> Task["Task Lists"]
        
        Media --> Image["Images"]
        Media --> YouTube["YouTube Embeds"]
        Media --> Tweet["Twitter Embeds"]
        
        Code --> Syntax["Syntax Highlighting"]
        
        Special --> Math["Mathematics/LaTeX"]
        Special --> HR["Horizontal Rule"]
    end
```

Sources: [packages/headless/src/extensions/index.ts:1-88](), [apps/web/components/tailwind/extensions.ts:1-184]()

## AI Integration

Novel integrates with OpenAI to provide AI-assisted writing capabilities, allowing users to generate and transform text with various AI operations.

### AI Capabilities

The editor supports several AI operations:

| Operation | Description |
| --------- | ----------- |
| Continue | Continues existing text based on context |
| Improve | Enhances existing text for clarity and quality |
| Shorter | Shortens text while preserving meaning |
| Longer | Expands text with additional details |
| Fix | Corrects grammar and spelling errors |
| Zap | Custom text transformations based on commands |

### AI Implementation

The AI features are implemented via:

1. API endpoint for text generation (`/api/generate`)
2. AI selectors and UI components for user interaction
3. AI highlight extension for visual feedback
4. AI completion commands for applying generated text

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Novel Editor"
    participant API as "/api/generate"
    participant OpenAI as "OpenAI API"
    
    User->>Editor: Select text + Choose AI operation
    Editor->>API: Send request with text and operation
    API->>API: Rate limit check
    API->>OpenAI: Send prompt to OpenAI
    OpenAI->>API: Stream response
    API->>Editor: Stream response to editor
    Editor->>User: Show AI suggestions
    User->>Editor: Accept/reject suggestion
```

The AI integration works through several key components:

```mermaid
flowchart TD
    subgraph "AI Integration System"
        AISelector["GenerativeMenuSwitch"]
        AISelector --> AIOperations["AI Operations UI"]
        AISelector --> StreamText["streamText Function"]
        
        AIOperations --> Continue["Continue Text"]
        AIOperations --> Improve["Improve Text"]
        AIOperations --> Shorter["Make Shorter"]
        AIOperations --> Longer["Make Longer"]
        AIOperations --> Fix["Fix Grammar/Spelling"]
        
        APIEndpoint["/api/generate Endpoint"]
        AIHighlight["AIHighlight Extension"]
        
        AIOperations --> APIEndpoint
        APIEndpoint --> OpenAI["OpenAI API (gpt-4o-mini)"]
        OpenAI --> Response["AI Response"]
        Response --> AIHighlight
        Response --> AICompletion["AI Completion Command"]
        
        AICompletion --> Replace["Replace Selection"]
        AICompletion --> Insert["Insert Below"]
        AICompletion --> Discard["Discard"]
    end
```

Sources: [apps/web/app/api/generate/route.ts:1-129](), [apps/web/components/tailwind/generative/ai-completion-command.tsx:1-66]()

## Slash Commands

Novel features a powerful slash command system that provides a quick way to insert various content types and apply formatting. Users can trigger the command palette by typing `/` in the editor.

### Available Commands

The slash command system includes commands for:

- Text formatting (paragraphs, headings)
- Lists (bullet, numbered, to-do)
- Media (images, YouTube videos, Twitter embeds)
- Special content (quotes, code blocks)
- Miscellaneous (feedback form)

```mermaid
flowchart TD
    subgraph "Slash Command System"
        SlashTrigger["/ Keystroke"]
        SlashTrigger --> CommandPalette["Command Palette"]
        
        CommandPalette --> TextCommands["Text Commands"]
        CommandPalette --> ListCommands["List Commands"]
        CommandPalette --> MediaCommands["Media Commands"]
        CommandPalette --> SpecialCommands["Special Commands"]
        
        TextCommands --> Paragraph["Text/Paragraph"]
        TextCommands --> H1["Heading 1"]
        TextCommands --> H2["Heading 2"]
        TextCommands --> H3["Heading 3"]
        
        ListCommands --> BulletList["Bullet List"]
        ListCommands --> NumberedList["Numbered List"]
        ListCommands --> TodoList["To-do List"]
        
        MediaCommands --> ImageUpload["Image Upload"]
        MediaCommands --> YouTubeEmbed["YouTube Video"]
        MediaCommands --> TwitterEmbed["Twitter Embed"]
        
        SpecialCommands --> Quote["Quote"]
        SpecialCommands --> CodeBlock["Code Block"]
        SpecialCommands --> Feedback["Send Feedback"]
    end
```

### Implementation

The slash command system is implemented through:

1. The `Command` extension that connects to Tiptap
2. A suggestion system with predefined items
3. UI components for rendering the command palette

Each command executes a specific editor operation when selected, such as toggling a node type, inserting content, or triggering a dialog.

Sources: [apps/web/components/tailwind/slash-command.tsx:1-188](), [apps/web/components/tailwind/ui/command.tsx:1-134]()

## Image Handling

Novel provides comprehensive image handling capabilities, including uploading, resizing, and managing images within the editor.

### Image Features

| Feature | Description |
| ------- | ----------- |
| Image Upload | Upload images from device |
| Drag & Drop | Drag images into the editor |
| Paste Support | Paste images from clipboard |
| Image Resizing | Resize images with interactive handles |
| Storage Integration | Integration with Vercel Blob for image storage |

### Image Flow

```mermaid
flowchart TD
    subgraph "Image Handling System"
        Input["Image Input Methods"]
        Input --> Upload["Upload Dialog"]
        Input --> DragDrop["Drag & Drop"]
        Input --> Paste["Clipboard Paste"]
        
        Upload --> UploadFn["uploadFn Function"]
        DragDrop --> HandleDrop["handleImageDrop"]
        Paste --> HandlePaste["handleImagePaste"]
        
        HandleDrop --> UploadFn
        HandlePaste --> UploadFn
        
        UploadFn --> BlobStorage["Vercel Blob Storage"]
        BlobStorage --> ImageNode["Image Node in Editor"]
        
        ImageNode --> ImageResizer["ImageResizer Extension"]
        ImageResizer --> ResizeHandles["Interactive Resize Handles"]
    end
```

### Implementation Details

The image handling system is implemented through several components:

1. `UploadImagesPlugin` - Handles image uploads from various sources
2. Image event handlers - `handleImagePaste` and `handleImageDrop` functions 
3. `ImageResizer` extension - Provides UI for resizing images
4. `UpdatedImage` extension - Enhanced image handling with custom attributes

These components work together to provide a seamless image handling experience in the editor.

Sources: [apps/web/components/tailwind/advanced-editor.tsx:1-144](), [apps/web/components/tailwind/slash-command.tsx:101-127]()

## Special Content Types

Novel supports several special content types beyond basic text formatting, enhancing the editor's versatility.

### Mathematics Support

The editor includes LaTeX mathematics support through the `Mathematics` extension, which renders mathematical equations using KaTeX. Users can insert and edit equations inline or as blocks.

### Code Blocks with Syntax Highlighting

Code blocks are supported with syntax highlighting through the `CodeBlockLowlight` extension, which uses lowlight/highlight.js to provide syntax highlighting for various programming languages.

### Embedded Content

Novel supports embedding external content:

1. **Twitter Embeds** - Insert tweets using the Twitter extension
2. **YouTube Embeds** - Embed YouTube videos using the YouTube extension

```mermaid
flowchart TD
    subgraph "Special Content Types"
        Special["Novel Special Content"]
        Special --> Math["Mathematics/LaTeX"]
        Special --> Code["Code Blocks"]
        Special --> Embeds["Embedded Content"]
        
        Math --> KaTeX["KaTeX Rendering"]
        Math --> MathSelector["Math Selector UI"]
        
        Code --> Lowlight["Lowlight/Highlight.js"]
        Code --> SyntaxHighlighting["Syntax Highlighting"]
        
        Embeds --> Twitter["Twitter Embeds"]
        Embeds --> YouTube["YouTube Embeds"]
        
        Twitter --> TweetRendering["Tweet Rendering"]
        YouTube --> VideoRendering["Video Rendering"]
    end
```

### Character Count

The editor includes a character count feature that tracks the number of words in the document, providing users with statistics about their content.

Sources: [packages/headless/src/extensions/index.ts:16-22](), [apps/web/components/tailwind/extensions.ts:120-160]()

## Extension System

The Novel editor's features are built on a comprehensive extension system that leverages and extends Tiptap's capabilities.

### Core Extensions

The default extensions include:

- StarterKit (provides base functionality)
- Custom formatting extensions (underline, color, highlight)
- Link handling
- Image and media extensions
- Custom keyboard shortcuts

### Custom Extensions

Novel adds several custom extensions:

- `SlashCommand` - Provides the slash command palette
- `AIHighlight` - Supports AI text highlighting
- `Twitter` and `Youtube` - Embed support
- `Mathematics` - LaTeX support
- `ImageResizer` - Interactive image resizing

```mermaid
flowchart LR
    subgraph "Novel Extension System"
        Core["Core Tiptap Extensions"]
        Custom["Novel Custom Extensions"]
        
        Core --> StarterKit["StarterKit"]
        Core --> TextStyle["TextStyle/Color"]
        Core --> Underline["Underline"]
        Core --> Link["Link"]
        Core --> Image["Image"]
        Core --> CodeBlock["CodeBlock"]
        
        Custom --> SlashCommand["SlashCommand"]
        Custom --> AIHighlight["AIHighlight"]
        Custom --> Twitter["Twitter"]
        Custom --> YouTube["YouTube"]
        Custom --> Mathematics["Mathematics"]
        Custom --> ImageResizer["ImageResizer"]
        Custom --> CustomKeymap["CustomKeymap"]
        Custom --> CharacterCount["CharacterCount"]
    end
```

The extension system allows for modular feature composition, with each extension providing specific functionality to the editor.

Sources: [packages/headless/src/extensions/index.ts:1-88](), [apps/web/components/tailwind/extensions.ts:1-184]()

## Integration with Next.js

The Novel editor integrates seamlessly with Next.js applications, as demonstrated in the web app implementation.

### Key Integration Points

1. **Editor Component** - `TailwindAdvancedEditor` serves as the main component for using Novel in Next.js
2. **API Routes** - `/api/generate` endpoint for AI features
3. **Tailwind CSS** - Styling for editor components
4. **Local Storage** - Content persistence
5. **Environment Variables** - Configuration for OpenAI, Vercel Blob, and other services

```mermaid
flowchart TD
    subgraph "Next.js Integration"
        NextApp["Next.js App"]
        NextApp --> EditorComponent["TailwindAdvancedEditor"]
        NextApp --> APIRoutes["API Routes"]
        NextApp --> Styling["Tailwind Styling"]
        NextApp --> Storage["Local Storage"]
        NextApp --> Config["Environment Config"]
        
        EditorComponent --> Novel["Novel Editor Components"]
        APIRoutes --> Generate["/api/generate"]
        Generate --> OpenAI["OpenAI Integration"]
        
        Styling --> EditorUI["Editor UI"]
        Storage --> ContentPersistence["Content Persistence"]
        Config --> Credentials["API Credentials"]
    end
```

The integration with Next.js provides a complete solution for using Novel in web applications, with server-side features like AI text generation and image storage.

Sources: [apps/web/app/page.tsx:1-40](), [apps/web/package.json:1-58](), [apps/web/.env.example:1-18]()

---

# Page: WYSIWYG Editing

# WYSIWYG Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/styles/prosemirror.css
- packages/headless/src/components/editor-command-item.tsx
- packages/headless/src/components/editor-command.tsx
- packages/headless/src/components/editor.tsx
- packages/headless/src/components/index.ts
- packages/headless/src/utils/atoms.ts

</details>



This document explains the core WYSIWYG (What You See Is What You Get) editing capabilities of the Novel editor. It covers the fundamental components that enable rich text editing, the underlying architecture, and how user interactions are processed. For information about AI-assisted editing features, see [AI Integration](#3.2), and for details on slash commands, see [Slash Commands](#3.3).

## 1. Overview

Novel provides a modern WYSIWYG editing experience that allows users to create richly formatted content with intuitive controls. The editor is built on top of the [Tiptap](https://tiptap.dev/) editor framework, which itself is based on [ProseMirror](https://prosemirror.net/), a toolkit for building rich text editors.

```mermaid
flowchart TD
    subgraph "Novel Editor Stack"
        direction BT
        User["User"]
        NovelUI["Novel UI Components"]
        TiptapEditor["Tiptap Editor"]
        ProseMirror["ProseMirror"]
        EditorState["Editor State"]
        
        User --> NovelUI
        NovelUI --> TiptapEditor
        TiptapEditor --> ProseMirror
        ProseMirror --> EditorState
    end
```

Sources: [packages/headless/src/components/editor.tsx:1-46](), [packages/headless/src/components/index.ts:1-10]()

## 2. Core Components

The WYSIWYG editing capabilities are built around several key components that work together to provide a seamless editing experience.

### 2.1 Component Architecture

```mermaid
graph TD
    subgraph "Novel Editor Component Hierarchy"
        EditorRoot["EditorRoot"] --> EditorContent["EditorContent"]
        EditorContent --> TiptapProvider["EditorProvider (Tiptap)"]
        TiptapProvider --> ProseMirrorView["ProseMirror View"]
        
        EditorRoot --> JotaiProvider["Jotai Provider"]
        EditorRoot --> CommandTunnel["Command Tunnel Context"]
        
        subgraph "Command System"
            EditorCommand["EditorCommand"]
            EditorCommandList["EditorCommandList"]
            EditorCommandItem["EditorCommandItem"]
            
            EditorCommand --> EditorCommandList
            EditorCommandList --> EditorCommandItem
        end
        
        subgraph "Bubble Menu"
            EditorBubble["EditorBubble"]
            EditorBubbleItem["EditorBubbleItem"]
            
            EditorBubble --> EditorBubbleItem
        end
    end
```

Sources: [packages/headless/src/components/editor.tsx:19-46](), [packages/headless/src/components/index.ts:1-10]()

### 2.2 EditorRoot Component

The `EditorRoot` component serves as the container for the entire editor. It sets up two important contexts:

1. A Jotai store provider for state management
2. A command tunnel context for handling editor commands

```
<EditorRoot>
  <Provider store={novelStore}>
    <EditorCommandTunnelContext.Provider value={tunnelInstance}>
      {children}
    </EditorCommandTunnelContext.Provider>
  </Provider>
</EditorRoot>
```

Sources: [packages/headless/src/components/editor.tsx:19-27]()

### 2.3 EditorContent Component

The `EditorContent` component is where the actual editor is rendered. It wraps Tiptap's `EditorProvider` component and passes through configuration options:

```
<EditorContent ref={ref} className={className}>
  <EditorProvider {...rest} content={initialContent}>
    {children}
  </EditorProvider>
</EditorContent>
```

Sources: [packages/headless/src/components/editor.tsx:35-43]()

## 3. State Management

Novel uses Jotai for state management, which provides an atom-based approach to manage the editor's state.

```mermaid
graph TD
    subgraph "Editor State Management"
        EditorInstance["Tiptap Editor Instance"]
        JotaiStore["Novel Jotai Store"]
        
        subgraph "Atoms"
            QueryAtom["queryAtom"]
            RangeAtom["rangeAtom"]
        end
        
        EditorInstance -- "Updates" --> RangeAtom
        EditorInstance -- "Provides context" --> Components["Editor Components"]
        
        Components -- "Read/Write" --> QueryAtom
        Components -- "Read" --> RangeAtom
        
        JotaiStore -- "Contains" --> QueryAtom
        JotaiStore -- "Contains" --> RangeAtom
    end
```

Sources: [packages/headless/src/utils/atoms.ts:1-6](), [packages/headless/src/components/editor.tsx:22-26]()

### 3.1 Atoms and State

Novel defines several atoms for state management:

- `queryAtom`: Stores the current query string for commands
- `rangeAtom`: Stores the current text selection range

These atoms are used by various components to maintain a consistent state across the editor.

Sources: [packages/headless/src/utils/atoms.ts:1-6]()

## 4. Command System

The command system enables users to perform actions within the editor through a command interface. This is implemented using the following components:

### 4.1 EditorCommand

The `EditorCommand` component serves as a container for command-related UI elements. It uses a tunnel to communicate between different parts of the editor.

```mermaid
sequenceDiagram
    participant User
    participant EditorCommand as "EditorCommand"
    participant CommandTunnel as "Command Tunnel"
    participant EditorCommandOut as "EditorCommandOut"
    participant Editor as "Tiptap Editor"
    
    User->>Editor: Types "/" in editor
    Editor->>EditorCommandOut: Triggers with query and range
    EditorCommandOut->>CommandTunnel: Sends command through tunnel
    CommandTunnel->>EditorCommand: Receives command information
    EditorCommand->>User: Displays command interface
    User->>EditorCommand: Selects command
    EditorCommand->>Editor: Executes selected command
```

Sources: [packages/headless/src/components/editor-command.tsx:1-90](), [packages/headless/src/components/editor-command-item.tsx:1-40]()

### 4.2 EditorCommandItem

The `EditorCommandItem` component represents a single command in the command list. When selected, it executes the provided command function with the current editor and range:

```
<CommandItem ref={ref} {...rest} onSelect={() => onCommand({ editor, range })}>
  {children}
</CommandItem>
```

Sources: [packages/headless/src/components/editor-command-item.tsx:19-33]()

## 5. Styling and Appearance

The WYSIWYG editor's appearance is controlled by CSS, with specific styles for different editor elements.

### 5.1 ProseMirror Styling

ProseMirror, the underlying editor engine, has custom styling to provide a clean and responsive editing experience:

| CSS Selector | Purpose |
|--------------|---------|
| `.ProseMirror` | Main editor container styling |
| `.ProseMirror .is-editor-empty:first-child::before` | Placeholder text for empty editor |
| `.ProseMirror img` | Image styling within the editor |
| `ul[data-type="taskList"] li > label` | Styling for task list items |

Sources: [apps/web/styles/prosemirror.css:1-212]()

### 5.2 Selected Node Styling

When elements like images or code blocks are selected, they receive special styling to indicate their selected state:

```css
.ProseMirror-selectednode {
  outline: 3px solid #5abbf7;
  filter: brightness(90%);
}
```

Sources: [apps/web/styles/prosemirror.css:30-33]()

## 6. User Interaction Flow

The following diagram illustrates how user interactions with the WYSIWYG editor flow through the system:

```mermaid
flowchart TD
    subgraph "WYSIWYG Editing Flow"
        UserInput["User Input (typing, formatting)"]
        TiptapHandlers["Tiptap Event Handlers"]
        ProseMirrorTransaction["ProseMirror Transaction"]
        EditorState["Editor State Update"]
        DOMUpdate["DOM Update"]
        
        UserInput --> TiptapHandlers
        TiptapHandlers --> ProseMirrorTransaction
        ProseMirrorTransaction --> EditorState
        EditorState --> DOMUpdate
        DOMUpdate --> |"WYSIWYG Rendering"| User["User sees changes"]
    end
```

Sources: [packages/headless/src/components/editor.tsx:35-43](), [apps/web/styles/prosemirror.css:1-212]()

## 7. Integration with Other Features

The WYSIWYG editing capability serves as the foundation for other Novel features:

| Feature | Integration Point |
|---------|-------------------|
| Slash Commands | Triggered by typing "/" in the editor |
| AI Integration | Applied to selected text or content in the editor |
| Image Handling | Embedded within the WYSIWYG content flow |
| Special Content Types | Rendered as part of the WYSIWYG document |

Sources: [packages/headless/src/components/editor-command.tsx:1-90](), [packages/headless/src/components/index.ts:1-10]()

## 8. Summary

The WYSIWYG editing capabilities of Novel are built on a well-structured architecture that leverages Tiptap and ProseMirror while adding custom components and styling. This provides a seamless editing experience with rich formatting options and integration with advanced features like AI assistance and slash commands.

The core components (`EditorRoot` and `EditorContent`) establish the foundation, while the command system enables interactive editing features. State management through Jotai ensures consistent behavior across the editor, and custom styling creates a clean and intuitive interface.

---

# Page: AI Integration

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/.env.example
- apps/web/app/api/generate/route.ts
- apps/web/app/page.tsx
- apps/web/components/tailwind/generative/ai-selector-commands.tsx
- apps/web/components/tailwind/generative/ai-selector.tsx
- apps/web/components/tailwind/generative/generative-menu-switch.tsx
- apps/web/components/tailwind/ui/command.tsx
- apps/web/components/tailwind/ui/icons/crazy-spinner.tsx
- apps/web/components/tailwind/ui/icons/index.tsx
- apps/web/package.json
- packages/headless/src/utils/index.ts
- packages/headless/tsup.config.ts

</details>



## Purpose and Scope

This document details the AI Integration system in the Novel editor, which enables AI-powered text generation and enhancement capabilities directly within the editing experience. It covers the architecture, components, API endpoints, user interface elements, and workflows for utilizing AI features in the editor.

For information about the slash command system, see [Slash Commands](#3.3), and for information about the core editing capabilities, see [WYSIWYG Editing](#3.1).

## Architecture Overview

The AI Integration system connects the editor interface with OpenAI's language models through several interconnected components:

```mermaid
graph TD
    Editor["Novel Editor"] --> AISelector["AI Selector Component"]
    Editor --> AIHighlight["AI Highlight Extension"]
    AISelector --> AISelectorCommands["AI Selector Commands"]
    AISelector --> GenerateAPI["/api/generate Endpoint"]
    GenerateAPI --> OpenAI["OpenAI API (gpt-4o-mini)"]
    GenerateAPI --> RateLimit["Upstash Ratelimit"]
    
    AISelector -->|"Uses"| useCompletion["useCompletion Hook"]
    useCompletion -->|"Calls"| GenerateAPI
    
    Editor -->|"Text selection"| AISelector
```

Sources: [apps/web/components/tailwind/generative/ai-selector.tsx](), [apps/web/app/api/generate/route.ts](), [apps/web/components/tailwind/generative/ai-selector-commands.tsx]()

## AI Features and Commands

The AI Integration provides several text manipulation commands that enhance the writing experience:

| Command | Description | API Option | Implementation |
|---------|-------------|------------|----------------|
| Improve writing | Enhances the selected text | `improve` | Sends text to OpenAI with improvement instructions |
| Fix grammar | Corrects grammar and spelling | `fix` | Sends text to OpenAI with grammar correction instructions |
| Make shorter | Creates a more concise version | `shorter` | Sends text to OpenAI with shortening instructions |
| Make longer | Expands with more details | `longer` | Sends text to OpenAI with expansion instructions |
| Continue writing | Generates text continuation | `continue` | Uses preceding text to generate a continuation |
| Custom command | Custom instruction via input | `zap` | Sends text with user-specified instructions |

Sources: [apps/web/components/tailwind/generative/ai-selector-commands.tsx:5-26](), [apps/web/app/api/generate/route.ts:39-116]()

## Text Generation API

The `/api/generate` endpoint powers all AI text generation features:

```mermaid
sequenceDiagram
    participant Client as "Browser"
    participant API as "/api/generate"
    participant Ratelimit as "Upstash Ratelimit"
    participant OpenAI as "OpenAI API"
    
    Client->>API: POST {prompt, option, command}
    
    alt Rate limiting configured
        API->>Ratelimit: Check rate limit
        
        alt Rate limit exceeded
            Ratelimit->>API: Limit exceeded
            API->>Client: 429 Too Many Requests
        else Rate limit ok
            Ratelimit->>API: Limit ok
            API->>API: Continue processing
        end
    else Rate limiting not configured
        API->>API: Continue processing
    end
    
    API->>API: Prepare prompt based on option
    API->>OpenAI: Request completion (gpt-4o-mini)
    OpenAI->>API: Stream response
    API->>Client: Stream response
```

The API endpoint:
1. Receives text and command options from the client
2. Enforces rate limits using Upstash Ratelimit (if configured)
3. Constructs appropriate prompts based on the selected option
4. Sends the request to OpenAI's API
5. Streams the response back to the client in real-time

Sources: [apps/web/app/api/generate/route.ts:10-129]()

## UI Components

### AI Selector Component

The AI Selector provides the main interface for interacting with AI features:

```mermaid
graph TD
    AISelector["AISelector"] --> CommandInput["CommandInput"]
    AISelector --> CompletionDisplay["CompletionDisplay"]
    AISelector --> CommandList["CommandList"]
    
    CommandInput -->|"Custom command"| SubmitButton["SubmitButton"]
    SubmitButton -->|"useCompletion.complete()"| GenerateAPI["/api/generate"]
    
    CommandList -->|"Select command"| AISelectorCommands["AISelectorCommands"]
    AISelectorCommands -->|"useCompletion.complete()"| GenerateAPI
    
    AISelector -->|"isLoading"| LoadingIndicator["CrazySpinner"]
    GenerateAPI -->|"completion"| CompletionDisplay
    CompletionDisplay -->|"ReactMarkdown"| FormattedText["Formatted Text"]
```

Key functions:
- Uses `useCompletion` hook from `ai/react` to manage generation state
- Displays AI-generated content with `ReactMarkdown`
- Provides a loading indicator during generation
- Offers both predefined commands and custom input

Sources: [apps/web/components/tailwind/generative/ai-selector.tsx:1-111](), [apps/web/components/tailwind/ui/icons/crazy-spinner.tsx:1-12]()

### Generative Menu Switch

The Generative Menu Switch manages the visibility of AI features within the editor:

```mermaid
graph TD
    EditorBubble["EditorBubble"] --> GenerativeMenuSwitch["GenerativeMenuSwitch"]
    GenerativeMenuSwitch -->|"open=false"| AskAIButton["Ask AI Button"]
    GenerativeMenuSwitch -->|"open=true"| AISelector["AISelector"]
    
    AskAIButton -->|"onClick"| SetOpenTrue["Set open=true"]
    AISelector -->|"onOpenChange(false)"| SetOpenFalse["Set open=false"]
    
    GenerativeMenuSwitch -->|"addAIHighlight()"| Editor["Editor"]
    GenerativeMenuSwitch -->|"removeAIHighlight()"| Editor
```

This component:
- Toggles between showing the "Ask AI" button and the AI Selector
- Manages AI highlighting in the editor to visually indicate text being processed
- Coordinates with the `EditorBubble` component for proper positioning

Sources: [apps/web/components/tailwind/generative/generative-menu-switch.tsx:1-49]()

## User Workflow

The typical user workflow for AI features follows this sequence:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Editor as "Editor"
    participant AISelector as "AISelector"
    participant API as "/api/generate"
    participant OpenAI as "OpenAI API"
    
    User->>Editor: Select text
    User->>Editor: Click "Ask AI" button
    Editor->>AISelector: Open AI selector
    Editor->>Editor: Add AI highlight to selection
    
    alt Predefined command
        User->>AISelector: Select command (improve, fix, etc.)
        AISelector->>AISelector: Get selected text from editor
        AISelector->>API: Send request with text and option
    else Custom command
        User->>AISelector: Enter custom command
        User->>AISelector: Click submit button
        AISelector->>AISelector: Get selected text from editor
        AISelector->>API: Send request with text, option="zap", and command
    end
    
    API->>OpenAI: Send generation request
    OpenAI->>API: Stream response
    API->>AISelector: Stream response
    AISelector->>AISelector: Display completion with ReactMarkdown
    
    User->>AISelector: View AI-generated text
    
    alt Accept
        User->>Editor: Accept the completion
        Editor->>Editor: Insert or replace text
        Editor->>Editor: Remove AI highlight
    else Discard
        User->>Editor: Discard the completion
        Editor->>Editor: Remove AI highlight
    end
```

Sources: [apps/web/components/tailwind/generative/ai-selector.tsx:25-111](), [apps/web/components/tailwind/generative/ai-selector-commands.tsx:32-71]()

## Integration with Text Selection

The AI features integrate with the editor's text selection system through utility functions:

```mermaid
graph TD
    Editor["Editor"] --> EditorState["Editor State"]
    EditorState --> Selection["Selection"]
    Selection -->|"content()"| SliceContent["Slice Content"]
    
    SliceContent -->|"serializer.serialize()"| MarkdownText["Markdown Text"]
    MarkdownText -->|"complete()"| AISelector["AI Selector"]
    
    Editor -->|"getPrevText()"| PrecedingText["Preceding Text"]
    PrecedingText -->|"complete()"| AISelector
```

Key integration points:
- Uses editor's selection to get text for AI processing
- Serializes editor content to markdown for API requests
- Utilizes `getPrevText` utility for continuation commands

Sources: [apps/web/components/tailwind/generative/ai-selector-commands.tsx:40-44](), [apps/web/components/tailwind/generative/ai-selector-commands.tsx:57-60](), [packages/headless/src/utils/index.ts:24-36]()

## Configuration and Environment Setup

To enable AI features, the following environment variables must be configured:

```
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=https://api.openai.com/v1 (optional)
KV_REST_API_URL=your_kv_api_url (optional, for rate limiting)
KV_REST_API_TOKEN=your_kv_api_token (optional, for rate limiting)
```

The API endpoint checks for these variables and implements appropriate fallbacks:
- If `OPENAI_API_KEY` is missing, returns a 400 error with an informative message
- If KV credentials are not provided, rate limiting is skipped

Sources: [apps/web/.env.example:1-18](), [apps/web/app/api/generate/route.ts:11-36]()

## Dependencies and API Usage

The AI integration relies on several external packages:

| Package | Purpose | Usage |
|---------|---------|-------|
| `@ai-sdk/openai` | OpenAI API client | Used to create and configure the OpenAI API connection |
| `ai` | Streaming AI utilities | Provides the `streamText` function for streaming responses |
| `@upstash/ratelimit` | Rate limiting | Implements rate limiting for the generate endpoint |
| `@vercel/kv` | Key-value storage | Powers rate limiting functionality |
| `ts-pattern` | Pattern matching | Used to construct prompts based on command options |

Sources: [apps/web/package.json:13-48](), [apps/web/app/api/generate/route.ts:1-6]()

## Error Handling

The AI system implements error handling at multiple levels:

1. API endpoint level:
   - Checks for missing API key and returns appropriate error
   - Implements rate limiting with informative response headers
   - Returns appropriate HTTP status codes for various errors

2. UI level:
   - Displays toast notifications for API errors
   - Shows loading state during generation
   - Provides options to discard AI suggestions

Sources: [apps/web/app/api/generate/route.ts:11-36](), [apps/web/components/tailwind/generative/ai-selector.tsx:29-41]()

---

# Page: Slash Commands

# Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/components/tailwind/advanced-editor.tsx
- apps/web/components/tailwind/extensions.ts
- apps/web/components/tailwind/generative/ai-completion-command.tsx
- apps/web/components/tailwind/image-upload.ts
- apps/web/components/tailwind/slash-command.tsx
- apps/web/components/tailwind/ui/popover.tsx
- apps/web/components/tailwind/ui/scroll-area.tsx
- packages/headless/src/extensions/image-resizer.tsx
- packages/headless/src/extensions/index.ts
- packages/headless/src/extensions/slash-command.tsx
- packages/headless/src/plugins/index.ts
- packages/headless/src/plugins/upload-images.tsx

</details>



This document describes the Slash Commands system in the Novel editor, which provides a keyboard-driven interface for inserting content and formatting text by typing a slash (`/`) and selecting from a command menu.

## Overview

The Slash Commands system allows users to trigger a command menu by typing a slash character in the editor. This provides quick access to formatting options, content insertion, and other editor functionality without requiring toolbar interactions or keyboard shortcuts. When a user types `/`, a menu appears with available commands for inserting various node types, formatting content, or performing special actions.

For information about AI integration with the editor, see the [AI Integration](#3.2) page. For details on handling images, see the [Image Handling](#3.4) page.

## Architecture

The Slash Commands system consists of several key components working together:

```mermaid
graph TD
    A["Command Extension"] -->|extends| B["Tiptap Extension"]
    A -->|uses| C["Suggestion Plugin"]
    C -->|renders| D["EditorCommand Component"]
    E["suggestionItems Array"] -->|configures| A
    F["renderItems Function"] -->|creates UI with| D
    G["slashCommand Configuration"] -->|configures| A
    G -->|uses| E
    G -->|uses| F
```

Sources: [packages/headless/src/extensions/slash-command.tsx](), [apps/web/components/tailwind/slash-command.tsx]()

### Command Extension

The core component is the `Command` extension defined in the headless package. This extension is created using Tiptap's Extension API and integrates with the Suggestion plugin:

```mermaid
graph TD
    Command["Command Extension"] -->|defines| Options["suggestion options"]
    Options -->|sets| TriggerChar["char: '/'"]
    Options -->|defines| CommandCallback["command callback"]
    Command -->|adds| Plugins["ProseMirror plugins"]
    Plugins -->|includes| SuggestionPlugin["Suggestion plugin"]
    SuggestionPlugin -->|displays| CommandMenu["Command Menu UI"]
```

Sources: [packages/headless/src/extensions/slash-command.tsx:10-30]()

## Command Execution Flow

When a user triggers and selects a slash command, the following sequence occurs:

```mermaid
sequenceDiagram
    actor User
    participant Editor as "TiptapEditor"
    participant CommandExt as "Command Extension"
    participant SuggestionPlugin as "Suggestion Plugin"
    participant Renderer as "ReactRenderer"
    participant UI as "EditorCommand UI"
    
    User->>Editor: Types "/"
    Editor->>CommandExt: Activates slash command
    CommandExt->>SuggestionPlugin: Triggers suggestion plugin
    SuggestionPlugin->>Renderer: Creates ReactRenderer
    Renderer->>UI: Renders command menu
    
    User->>UI: Selects command
    UI->>SuggestionPlugin: Triggers command callback
    SuggestionPlugin->>CommandExt: Calls command function
    CommandExt->>Editor: Executes editor commands
    Editor->>User: Updates editor content
```

Sources: [packages/headless/src/extensions/slash-command.tsx:32-86](), [apps/web/components/tailwind/advanced-editor.tsx:103-122]()

## Implementation Details

### The Command Extension

The Command extension is created using Tiptap's Extension API:

```typescript
const Command = Extension.create({
  name: "slash-command",
  addOptions() {
    return {
      suggestion: {
        char: "/",
        command: ({ editor, range, props }) => {
          props.command({ editor, range });
        },
      },
    };
  },
  addProseMirrorPlugins() {
    return [
      Suggestion({
        editor: this.editor,
        ...this.options.suggestion,
      }),
    ];
  },
});
```

This extension registers a ProseMirror plugin that listens for the `/` character and activates the suggestion menu.

Sources: [packages/headless/src/extensions/slash-command.tsx:10-30]()

### Rendering the Command Menu

The `renderItems` function creates and displays the command menu using Tippy.js:

```typescript
const renderItems = (elementRef?: RefObject<Element> | null) => {
  let component: ReactRenderer | null = null;
  let popup: Instance<Props>[] | null = null;

  return {
    onStart: (props: { editor: Editor; clientRect: DOMRect }) => {
      component = new ReactRenderer(EditorCommandOut, {
        props,
        editor: props.editor,
      });

      // Check if we're in a code block (where slash commands shouldn't work)
      const { selection } = props.editor.state;
      const parentNode = selection.$from.node(selection.$from.depth);
      const blockType = parentNode.type.name;
      if (blockType === "codeBlock") {
        return false;
      }

      // Create tippy.js popup
      popup = tippy("body", {
        getReferenceClientRect: props.clientRect,
        appendTo: () => (elementRef ? elementRef.current : document.body),
        content: component.element,
        showOnCreate: true,
        interactive: true,
        trigger: "manual",
        placement: "bottom-start",
      });
    },
    // Methods for updating, handling key events, and cleanup
  };
};
```

This function creates a ReactRenderer that renders the EditorCommand component and displays it as a popup using Tippy.js.

Sources: [packages/headless/src/extensions/slash-command.tsx:32-86]()

### Suggestion Items

The commands in the slash menu are defined as suggestion items in the web application:

```typescript
export const suggestionItems = createSuggestionItems([
  {
    title: "Text",
    description: "Just start typing with plain text.",
    searchTerms: ["p", "paragraph"],
    icon: <Text size={18} />,
    command: ({ editor, range }) => {
      editor.chain().focus().deleteRange(range).toggleNode("paragraph", "paragraph").run();
    },
  },
  // Other suggestion items...
]);
```

Each item has:
- `title`: The name displayed in the menu
- `description`: A brief explanation of the command
- `searchTerms`: Keywords for filtering the menu
- `icon`: Visual representation in the menu
- `command`: Function executed when selected

Sources: [apps/web/components/tailwind/slash-command.tsx:19-181]()

### Configuration and Integration

The Command extension is configured with the suggestion items and render function:

```typescript
export const slashCommand = Command.configure({
  suggestion: {
    items: () => suggestionItems,
    render: renderItems,
  },
});
```

And it's included in the editor's extensions:

```typescript
const extensions = [...defaultExtensions, slashCommand];
```

Sources: [apps/web/components/tailwind/slash-command.tsx:183-188](), [apps/web/components/tailwind/advanced-editor.tsx:33]()

## Available Commands

The Novel editor provides the following built-in slash commands:

| Command | Description | Implementation Action |
|---------|-------------|------------------------|
| Send Feedback | Opens feedback form | Opens URL in new tab |
| Text | Plain text paragraph | Toggles to paragraph node |
| To-do List | Checkable task list | Toggles task list |
| Heading 1 | Large heading | Creates heading level 1 |
| Heading 2 | Medium heading | Creates heading level 2 |
| Heading 3 | Small heading | Creates heading level 3 |
| Bullet List | Unordered list | Toggles bullet list |
| Numbered List | Ordered list | Toggles ordered list |
| Quote | Blockquote | Toggles blockquote |
| Code | Code snippet | Toggles code block |
| Image | Image upload | Opens file selector, uploads image |
| Youtube | YouTube embed | Prompts for URL, creates embed |
| Twitter | Twitter embed | Prompts for URL, creates embed |

Sources: [apps/web/components/tailwind/slash-command.tsx:19-180]()

## Command Implementation Examples

### Basic Text Formatting Command

The Text command changes the current node to a paragraph:

```typescript
{
  title: "Text",
  description: "Just start typing with plain text.",
  searchTerms: ["p", "paragraph"],
  icon: <Text size={18} />,
  command: ({ editor, range }) => {
    editor.chain().focus().deleteRange(range).toggleNode("paragraph", "paragraph").run();
  },
}
```

This command:
1. Focuses the editor
2. Deletes the range containing the slash command
3. Toggles the current node to a paragraph
4. Runs the command chain

Sources: [apps/web/components/tailwind/slash-command.tsx:30-37]()

### Image Upload Command

The Image command is more complex, involving file selection and upload:

```typescript
{
  title: "Image",
  description: "Upload an image from your computer.",
  searchTerms: ["photo", "picture", "media"],
  icon: <ImageIcon size={18} />,
  command: ({ editor, range }) => {
    editor.chain().focus().deleteRange(range).run();
    // upload image
    const input = document.createElement("input");
    input.type = "file";
    input.accept = "image/*";
    input.onchange = async () => {
      if (input.files?.length) {
        const file = input.files[0];
        const pos = editor.view.state.selection.from;
        uploadFn(file, editor.view, pos);
      }
    };
    input.click();
  },
}
```

The `uploadFn` is created using the `createImageUpload` function, which handles validating, uploading, and inserting images.

Sources: [apps/web/components/tailwind/slash-command.tsx:108-127](), [apps/web/components/tailwind/image-upload.ts:47-60]()

## Keyboard Navigation

The slash command system supports keyboard navigation with arrow keys and the Enter key:

```typescript
export const handleCommandNavigation = (event: KeyboardEvent) => {
  if (["ArrowUp", "ArrowDown", "Enter"].includes(event.key)) {
    const slashCommand = document.querySelector("#slash-command");
    if (slashCommand) {
      return true;
    }
  }
};
```

This function is integrated into the editor through the `handleDOMEvents` prop:

```typescript
editorProps={{
  handleDOMEvents: {
    keydown: (_view, event) => handleCommandNavigation(event),
  },
  // Other props
}}
```

Sources: [packages/headless/src/extensions/slash-command.tsx:98-105](), [apps/web/components/tailwind/advanced-editor.tsx:86-89]()

## Creating Custom Slash Commands

To add custom slash commands, you can create your own suggestion items and configure the Command extension:

```typescript
// Create custom suggestion items
const customSuggestionItems = createSuggestionItems([
  {
    title: "Custom Command",
    description: "Description of your custom command",
    icon: <CustomIcon size={18} />,
    command: ({ editor, range }) => {
      // Implement your command logic here
      editor.chain().focus().deleteRange(range).run();
      // Additional actions...
    },
  },
  // Include existing suggestion items if desired
  ...suggestionItems,
]);

// Configure the Command extension
const customSlashCommand = Command.configure({
  suggestion: {
    items: () => customSuggestionItems,
    render: renderItems,
  },
});
```

Sources: [packages/headless/src/extensions/slash-command.tsx:96](), [apps/web/components/tailwind/slash-command.tsx:183-188]()

## Conclusion

The Slash Commands system provides a powerful and intuitive way for users to access editor functionality through a keyboard-driven interface. It leverages Tiptap's extension and suggestion APIs to create a flexible and customizable command system that can be easily extended with custom commands.

The implementation is modular and well-structured, allowing developers to understand, modify, and extend the system to suit their specific requirements.

---

# Page: Image Handling

# Image Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/components/tailwind/image-upload.ts
- packages/headless/src/extensions/image-resizer.tsx
- packages/headless/src/extensions/slash-command.tsx
- packages/headless/src/plugins/index.ts
- packages/headless/src/plugins/upload-images.tsx

</details>



## Purpose and Scope

This document explains the image handling system in the Novel editor, focusing on how images are uploaded, displayed, resized, and managed. The system enables users to insert images via paste or drag-and-drop, shows upload progress with placeholders, and allows for image resizing directly in the editor.

For information about other content types like mathematics and code blocks, see [Special Content Types](#3.5).

## Overview of Image Handling

The Novel editor provides a comprehensive image handling system that consists of two main components:

1. **Image Upload System** - Handles image insertion via paste and drop events, displays placeholders during upload, and manages the actual upload process
2. **Image Resizing System** - Provides UI for resizing images directly within the editor

### Image Handling Architecture

```mermaid
graph TD
    subgraph "User Actions"
        Paste["Paste Image"]
        Drop["Drop Image"]
        Resize["Resize Image"]
    end

    subgraph "Plugin System"
        UploadPlugin["UploadImagesPlugin"]
        UploadFn["uploadFn"]
        EventHandlers["Paste/Drop Handlers"]
    end

    subgraph "Components"
        ImageResizer["ImageResizer Component"]
    end

    subgraph "Editor State"
        Placeholder["Image Placeholder"]
        ImageNode["Image Node"]
    end

    Paste --> EventHandlers
    Drop --> EventHandlers
    EventHandlers --> UploadPlugin
    UploadPlugin --> UploadFn
    UploadFn --> Placeholder
    UploadFn --> ImageNode
    Resize --> ImageResizer
    ImageResizer --> ImageNode
```

Sources:
- [packages/headless/src/plugins/upload-images.tsx]()
- [packages/headless/src/extensions/image-resizer.tsx]()
- [apps/web/components/tailwind/image-upload.ts]()

## Image Upload System

The image upload system consists of the following key components:

1. `UploadImagesPlugin` - A ProseMirror plugin that manages image placeholders and insertion
2. `createImageUpload` - A factory function for creating an image upload handler
3. Event handlers for paste and drop events

### Upload Flow

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant UploadPlugin as "UploadImagesPlugin"
    participant API as "Upload API"
    
    User->>Editor: Paste/drop image
    Editor->>UploadPlugin: Call upload function
    UploadPlugin->>UploadPlugin: Create placeholder
    UploadPlugin->>UploadPlugin: Read file with FileReader
    UploadPlugin->>API: Send file to API endpoint
    API->>UploadPlugin: Return image URL
    UploadPlugin->>UploadPlugin: Find placeholder position
    UploadPlugin->>Editor: Replace placeholder with image node
    Editor->>User: Display final image
```

Sources:
- [packages/headless/src/plugins/upload-images.tsx:6-43]()
- [packages/headless/src/plugins/upload-images.tsx:58-60]()

### The UploadImagesPlugin

The `UploadImagesPlugin` is a ProseMirror plugin that handles the image upload process within the editor. It manages the display of image placeholders while the upload is in progress and replaces them with the actual image once the upload is complete.

Key aspects of the plugin:

- Creates a placeholder widget at the cursor position
- Tracks placeholder position during editor changes
- Replaces the placeholder with the final image when upload completes

Sources:
- [packages/headless/src/plugins/upload-images.tsx:6-43]()

### Image Upload Factory Function

The `createImageUpload` function is a factory that creates an image upload handler. It takes two main options:

1. `validateFn` - A function to validate the image file (optional)
2. `onUpload` - A function that performs the actual upload and returns a promise

The created upload handler manages:
- File validation
- Placeholder insertion
- File reading for preview
- API communication
- Replacing placeholder with final image

```javascript
// Example usage of createImageUpload
const uploadFn = createImageUpload({
  validateFn: (file) => { /* validate file */ },
  onUpload: (file) => { /* upload file and return URL */ }
});
```

Sources:
- [packages/headless/src/plugins/upload-images.tsx:53-112]()
- [packages/headless/src/plugins/upload-images.tsx:58-60]()

### Paste and Drop Event Handlers

Novel provides two utility functions to handle image paste and drop events:

1. `handleImagePaste` - Handles clipboard paste events with images
2. `handleImageDrop` - Handles drag and drop of images

These handlers:
- Extract image files from the events
- Determine cursor position
- Call the upload function with the appropriate parameters

Sources:
- [packages/headless/src/plugins/upload-images.tsx:116-141]()

## Web Application Implementation

The web application provides a concrete implementation of the image upload functionality using the `createImageUpload` factory.

The web implementation:
- Sends files to `/api/upload` endpoint
- Validates file type (must be an image)
- Validates file size (max 20MB)
- Displays toast notifications for upload status
- Handles successful uploads, errors, and unauthorized cases

Sources:
- [apps/web/components/tailwind/image-upload.ts:1-60]()

### Upload API Integration

```mermaid
flowchart LR
    subgraph "Client"
        uploadFn["uploadFn"]
        validateFn["validateFn"]
        onUpload["onUpload"]
    end
    
    subgraph "Server"
        APIEndpoint["/api/upload"]
        BlobStorage["Blob Storage"]
    end
    
    uploadFn --> validateFn
    uploadFn --> onUpload
    onUpload --> APIEndpoint
    APIEndpoint --> BlobStorage
    BlobStorage --> onUpload
    onUpload --> uploadFn
```

Sources:
- [apps/web/components/tailwind/image-upload.ts:4-45]()
- [apps/web/components/tailwind/image-upload.ts:47-60]()

## Image Resizing

The Novel editor includes an `ImageResizer` component that provides a UI for resizing images within the editor. This component appears when an image is selected.

Key features:
- Uses the `react-moveable` library for the resize UI
- Maintains aspect ratio during resize
- Updates the image node in the editor with new dimensions after resizing
- Only appears when an image is selected

### Resize Flow

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant ImageResizer
    participant Moveable as "react-moveable"
    
    User->>Editor: Select image
    Editor->>ImageResizer: Render ImageResizer component
    ImageResizer->>Moveable: Initialize with selected image
    User->>Moveable: Drag resize handles
    Moveable->>ImageResizer: Report resize events
    ImageResizer->>Editor: Update image dimension styles
    User->>Moveable: Release resize handles
    ImageResizer->>Editor: Set final image dimensions
    Editor->>User: Display resized image
```

Sources:
- [packages/headless/src/extensions/image-resizer.tsx:1-74]()

### Implementation Details

The `ImageResizer` component:
1. Uses the `useCurrentEditor` hook to access the editor instance
2. Checks if an image is currently selected
3. Renders a `Moveable` component targeting the selected image
4. Configures resize options (keeping aspect ratio, resize directions)
5. Updates image dimensions in real-time during resize
6. Commits the changes to the editor when resize is complete

Sources:
- [packages/headless/src/extensions/image-resizer.tsx:5-74]()

## Integration with Other Features

### Code to UI Relationship

```mermaid
graph TD
    subgraph "Code Entities"
        UploadImagesPlugin["UploadImagesPlugin"]
        createImageUpload["createImageUpload"]
        handleImagePaste["handleImagePaste"]
        handleImageDrop["handleImageDrop"]
        ImageResizer["ImageResizer"]
    end
    
    subgraph "UI Elements"
        Placeholder["Image Placeholder"]
        PastedImage["Pasted Image in Editor"]
        DroppedImage["Dropped Image in Editor"]
        ResizeHandles["Image Resize Handles"]
    end
    
    UploadImagesPlugin --> Placeholder
    createImageUpload --> |Creates Function| uploadFn["uploadFn"]
    handleImagePaste --> PastedImage
    handleImageDrop --> DroppedImage
    ImageResizer --> ResizeHandles
    uploadFn --> PastedImage
    uploadFn --> DroppedImage
```

Sources:
- [packages/headless/src/plugins/upload-images.tsx]()
- [packages/headless/src/extensions/image-resizer.tsx]()
- [apps/web/components/tailwind/image-upload.ts]()

### Exported Functionality

The headless package exports the following image-related functionalities:

- `UploadImagesPlugin` - The core plugin for image uploads
- `createImageUpload` - Factory for creating image upload handlers
- `handleImagePaste` - Handler for image paste events
- `handleImageDrop` - Handler for image drop events
- `ImageResizer` - Component for image resizing

These exports allow applications using Novel to implement and customize image handling according to their needs.

Sources:
- [packages/headless/src/plugins/index.ts:1-8]()

## Summary

The Novel editor provides a comprehensive image handling system that enables:

1. **Image Insertion** through paste and drag-and-drop
2. **Upload Progress Visualization** with placeholders
3. **Image Resizing** directly in the editor
4. **Flexible API Integration** for image storage

This system is designed to be customizable, allowing applications to implement their own image upload logic while leveraging the core UI components and event handling provided by Novel.

---

# Page: Special Content Types

# Special Content Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/app/layout.tsx
- apps/web/components/tailwind/selectors/math-selector.tsx
- packages/headless/src/components/editor-bubble.tsx
- packages/headless/src/extensions/mathematics.ts
- packages/headless/src/extensions/twitter.tsx
- packages/headless/src/index.ts
- packages/headless/src/utils/store.ts
- turbo.json

</details>



## Purpose and Scope

This document details the specialized content types supported by the Novel editor beyond standard text formatting. Novel extends the core editing experience with support for mathematics expressions, embedded tweets, code blocks, and other rich content types. These extensions allow users to create more expressive and interactive documents.

For information about image handling, see [Image Handling](#3.4). For details on how the extension system works, see [Extension System](#2.3).

## Overview of Special Content Types

Novel supports several specialized content types through its extension system, each implemented as a Tiptap extension:

```mermaid
flowchart TD
    subgraph "Special Content Types"
        Mathematics["Mathematics\n(LaTeX formulas)"]
        CodeBlock["Code Blocks\n(Syntax highlighting)"]
        Twitter["Twitter/X\nEmbeds"]
        Youtube["YouTube\nEmbeds"]
        TaskList["Task Lists\n(Checkboxes)"]
    end

    Editor["Novel Editor"] --> Extensions["Extension System"]
    Extensions --> "Special Content Types"
    
    Mathematics --> KaTeX["KaTeX Renderer"]
    CodeBlock --> Lowlight["Lowlight Syntax Highlighting"]
    Twitter --> ReactTweet["react-tweet Component"]
```

Sources: [packages/headless/src/index.ts:17-49](), [packages/headless/src/extensions/mathematics.ts:1-4]()

## Mathematics Support

Novel provides support for mathematical expressions through LaTeX syntax. When a user selects text and applies the math formatting, the content is transformed into a LaTeX expression and rendered using KaTeX.

### Implementation Architecture

```mermaid
flowchart TD
    MathSelector["MathSelector\n(UI Component)"] --> |"Uses commands"| MathCommands["Mathematics Commands\n- setLatex\n- unsetLatex"]
    MathCommands --> MathNode["Math Node\n(Tiptap Node)"]
    MathNode --> |"Renders with"| KaTeX["KaTeX Library"]
    
    subgraph "Rendering Process"
        LatexExpression["LaTeX Expression\n(e.g. E=mc^2)"] --> |"Parsed by"| KaTeX
        KaTeX --> |"Outputs"| RenderedMath["Rendered Mathematics"]
    end
```

Sources: [packages/headless/src/extensions/mathematics.ts:47-179](), [apps/web/components/tailwind/selectors/math-selector.tsx:1-36]()

### Mathematics Extension

The Mathematics extension is implemented as a Tiptap Node extension in [packages/headless/src/extensions/mathematics.ts](). Key features include:

- Inline math expressions that are rendered with KaTeX
- Support for complex mathematical formulas with proper typesetting
- Non-editable math nodes that maintain their integrity in the document
- Commands for creating (`setLatex`) and removing (`unsetLatex`) mathematical content

The extension requires the KaTeX CSS styles to be imported in the application, as seen in [apps/web/app/layout.tsx:3]().

### Math Selector UI

The MathSelector component in [apps/web/components/tailwind/selectors/math-selector.tsx]() provides a user interface for applying mathematical formatting:

1. When a user selects text and clicks the sigma (Σ) button, the text is converted to a LaTeX expression
2. When a user clicks on a math node and then clicks the sigma button, it reverts back to plain text

The selector uses the editor commands defined in the Mathematics extension to apply or remove the formatting.

```typescript
// Example of how the MathSelector applies LaTeX formatting
if (editor.isActive("math")) {
  editor.chain().focus().unsetLatex().run();
} else {
  const { from, to } = editor.state.selection;
  const latex = editor.state.doc.textBetween(from, to);
  editor.chain().focus().setLatex({ latex }).run();
}
```

Sources: [apps/web/components/tailwind/selectors/math-selector.tsx:16-27](), [packages/headless/src/extensions/mathematics.ts:81-127]()

## Twitter Embeds

Novel supports embedding tweets directly in the editor, allowing users to reference and display Twitter content within their documents.

### Implementation Architecture

```mermaid
flowchart TD
    TwitterExtension["Twitter Extension"] --> |"Creates"| TwitterNode["Twitter Node"]
    TwitterNode --> |"Uses"| ReactTweet["React-Tweet Component"]
    
    subgraph "Tweet Embedding Flow"
        TweetURL["Tweet URL\n(x.com/user/status/id)"] --> |"Paste or Command"| TwitterExtension
        TwitterExtension --> |"Validates URL"| ValidateURL["isValidTwitterUrl()"]
        ValidateURL --> |"If valid"| Extract["Extract Tweet ID"]
        Extract --> |"Render"| TweetComponent["TweetComponent\n(NodeView)"]
    end
```

Sources: [packages/headless/src/extensions/twitter.tsx:1-153]()

### Twitter Extension

The Twitter extension ([packages/headless/src/extensions/twitter.tsx]()) handles the embedding of tweets:

- Provides regular expressions to validate Twitter/X URLs: `TWITTER_REGEX_GLOBAL` and `TWITTER_REGEX`
- Implements a paste handler that automatically converts pasted tweet URLs into embedded tweets
- Uses the `react-tweet` component to render the actual tweet content
- Provides a `setTweet` command for programmatically inserting tweets

The extension implements a node paste rule that detects and converts tweet URLs:

```typescript
nodePasteRule({
  find: TWITTER_REGEX_GLOBAL,
  type: this.type,
  getAttributes: (match) => {
    return { src: match.input };
  },
})
```

Sources: [packages/headless/src/extensions/twitter.tsx:139-147]()

## Code Blocks

The Novel editor includes support for code blocks with syntax highlighting through the CodeBlockLowlight extension. This extension allows users to insert and format code with language-specific syntax highlighting.

### Implementation Architecture

```mermaid
flowchart TD
    CodeBlockExtension["CodeBlockLowlight\nExtension"] --> |"Creates"| CodeNode["Code Block Node"]
    CodeNode --> |"Uses"| Lowlight["Lowlight Library"]
    
    subgraph "Syntax Highlighting Process"
        Code["Source Code"] --> |"Identify language"| Language["Language Detection"]
        Language --> |"Apply highlighting"| Lowlight
        Lowlight --> |"Render"| HighlightedCode["Highlighted Code Block"]
    end
```

Sources: [packages/headless/src/index.ts:22-23]()

## Interaction with Editor Bubble

The `EditorBubble` component plays a crucial role in interacting with special content types. When text is selected, the bubble menu appears with formatting options, including buttons for inserting or modifying special content.

```mermaid
sequenceDiagram
    participant User
    participant EditorBubble
    participant MathSelector
    participant TwitterExtension
    participant Editor

    User->>EditorBubble: Select text
    EditorBubble->>User: Show formatting options
    
    alt Insert Math Expression
        User->>MathSelector: Click Sigma button
        MathSelector->>Editor: setLatex command
        Editor->>User: Display rendered math
    else Insert Tweet
        User->>EditorBubble: Paste tweet URL
        EditorBubble->>TwitterExtension: Process URL
        TwitterExtension->>Editor: setTweet command
        Editor->>User: Display embedded tweet
    end
```

Sources: [packages/headless/src/components/editor-bubble.tsx:1-72]()

## Additional Special Content Types

Beyond mathematics and Twitter embeds, Novel supports other specialized content types:

| Content Type | Implementation | Functionality |
|--------------|----------------|---------------|
| YouTube      | YouTube Extension | Embedding YouTube videos |
| TaskList/TaskItem | TaskList/TaskItem Extensions | Creating interactive task lists with checkboxes |
| HorizontalRule | HorizontalRule Extension | Inserting horizontal dividers |
| HighlightExtension | HighlightExtension | Highlighting text with background colors |

These extensions are exported from the headless package and can be included in the editor configuration to enable the respective functionality.

Sources: [packages/headless/src/index.ts:17-49]()

## Implementation Patterns

The special content types in Novel follow a consistent implementation pattern:

1. **Node Extension**: Each content type is implemented as a Tiptap Node extension
2. **Commands**: Extensions provide commands for inserting, modifying, and removing content
3. **NodeView**: Complex content types use React NodeView renderers for custom rendering
4. **Paste Handlers**: Many extensions include paste handlers for automatic content recognition
5. **UI Components**: Dedicated UI components (like MathSelector) provide user interfaces for interacting with the content

This consistent approach makes it easier to understand and extend the special content system with new types.

Sources: [packages/headless/src/extensions/mathematics.ts:47-179](), [packages/headless/src/extensions/twitter.tsx:75-153]()

---

# Page: Web Application

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- apps/web/.env.example
- apps/web/.gitignore
- apps/web/app/api/generate/route.ts
- apps/web/app/page.tsx
- apps/web/components/tailwind/ui/command.tsx
- apps/web/next.config.js
- apps/web/package.json

</details>



This document provides a technical overview of the Next.js web application that showcases the Novel editor. The web application serves as a demonstration of how the Novel editor can be integrated into a modern web framework with features like AI-powered text generation. For more detailed information about the core editor components, please refer to [Core Components](#2.2).

## Purpose and Scope

The Novel web application:
- Demonstrates the Novel editor integration with Next.js
- Showcases AI-powered text generation capabilities
- Provides a complete, production-ready implementation example
- Serves as a reference implementation for developers

Sources: [README.md:32-36](), [apps/web/package.json:1-58]()

## Architecture Overview

The web application is built using Next.js 15 with the App Router structure and integrates the Novel editor through the `TailwindAdvancedEditor` component. The application also includes API endpoints for AI-powered text generation.

```mermaid
graph TD
    subgraph "Novel Web Application"
        App["Next.js App"]
        Components["UI Components"]
        API["API Routes"]
        Editor["TailwindAdvancedEditor"]
        
        App --> |"renders"| Components
        App --> |"includes"| API
        Components --> |"uses"| Editor
        Editor --> |"calls"| API
    end
    
    subgraph "External Services"
        OpenAI["OpenAI API"]
        VercelKV["Vercel KV - Rate Limiting"]
        VercelBlob["Vercel Blob - Image Storage"]
    end
    
    API --> |"text generation"| OpenAI
    API --> |"rate limiting"| VercelKV
    Editor --> |"image uploads"| VercelBlob
```

Sources: [apps/web/package.json:13-48](), [apps/web/app/page.tsx:1-40]()

## Next.js Integration

The web application is built using Next.js and follows the App Router architecture. This enables server components, streaming, and other modern React features.

### Main Page Structure

The application's main page is defined in `page.tsx` and renders the `TailwindAdvancedEditor` component, which serves as the primary showcase for the Novel editor.

```mermaid
graph TD
    subgraph "Page Component Structure"
        Page["Page Component"]
        TailwindAdvancedEditor["TailwindAdvancedEditor"]
        Dialog["Dialog Component"]
        Menu["Menu Component"]
        
        Page --> |"renders"| TailwindAdvancedEditor
        Page --> |"includes"| Dialog
        Dialog --> |"can contain"| TailwindAdvancedEditor
        Page --> |"includes"| Menu
    end
```

Sources: [apps/web/app/page.tsx:9-40]()

The page component includes not only a standard editor view but also demonstrates how the editor can be used within a dialog component, showing the flexibility of the integration.

```
Page Component
├── GitHub Button
├── Dialog (with TailwindAdvancedEditor)
├── Documentation Link
├── Menu
└── TailwindAdvancedEditor (main instance)
```

Sources: [apps/web/app/page.tsx:10-39]()

## UI Components

The web application uses a collection of UI components built with Radix UI primitives and styled with Tailwind CSS. These components provide the visual interface for the editor and supporting functionality.

### Component Library Overview

The application includes a comprehensive set of UI components:

| Component | Purpose | Source |
|-----------|---------|--------|
| Button | Interactive button elements | apps/web/components/tailwind/ui/button |
| Dialog | Modal dialog windows | apps/web/components/tailwind/ui/dialog |
| Command | Command palette interface | apps/web/components/tailwind/ui/command |
| ScrollArea | Scrollable containers | apps/web/components/tailwind/ui/scroll-area |
| Menu | Menu navigation | apps/web/components/tailwind/ui/menu |

Sources: [apps/web/app/page.tsx:1-5](), [apps/web/components/tailwind/ui/command.tsx:1-134]()

### Command Component Architecture

The Command component is particularly important as it provides the interface for slash commands in the editor:

```mermaid
graph TD
    subgraph "Command Component System"
        Command["Command"]
        CommandDialog["CommandDialog"]
        CommandInput["CommandInput"]
        CommandList["CommandList"]
        CommandGroup["CommandGroup"]
        CommandItem["CommandItem"]
        
        Command --> CommandDialog
        CommandDialog --> Command
        Command --> CommandInput
        Command --> CommandList
        CommandList --> CommandGroup
        CommandGroup --> CommandItem
    end
```

Sources: [apps/web/components/tailwind/ui/command.tsx:11-134]()

## API Endpoints

The web application includes API endpoints that provide backend functionality for the editor. The most significant endpoint is the `/api/generate` route that powers AI text generation.

### Text Generation API

The `/api/generate` endpoint integrates with OpenAI's API to provide text generation capabilities:

```mermaid
sequenceDiagram
    participant Editor as "TailwindAdvancedEditor"
    participant API as "/api/generate"
    participant Ratelimit as "Upstash Ratelimit"
    participant KV as "Vercel KV"
    participant OpenAI as "OpenAI API"
    
    Editor->>API: POST with prompt, option
    API->>Ratelimit: Check rate limit
    Ratelimit->>KV: Query limit status
    KV-->>Ratelimit: Return limit status
    Ratelimit-->>API: Return limit result
    
    alt Rate limit exceeded
        API-->>Editor: 429 Too Many Requests
    else Rate limit not exceeded
        API->>API: Format prompt based on option
        API->>OpenAI: Request text generation
        OpenAI-->>API: Stream response
        API-->>Editor: Stream generated text
    end
```

Sources: [apps/web/app/api/generate/route.ts:1-129]()

### Text Generation Options

The API supports several text generation options:

| Option | Description |
|--------|-------------|
| continue | Continues existing text based on context |
| improve | Improves existing text while maintaining meaning |
| shorter | Creates a shorter version of the text |
| longer | Expands the text with more detail |
| fix | Corrects grammar and spelling errors |
| zap | Custom text manipulation based on a command |

Sources: [apps/web/app/api/generate/route.ts:38-116]()

## Environment Configuration

The application requires several environment variables for full functionality:

| Variable | Purpose | Required |
|----------|---------|----------|
| OPENAI_API_KEY | Authentication for OpenAI API | Yes |
| OPENAI_BASE_URL | Custom base URL for OpenAI API | No |
| BLOB_READ_WRITE_TOKEN | Authentication for Vercel Blob storage | No |
| KV_REST_API_URL | URL for Vercel KV database | No |
| KV_REST_API_TOKEN | Authentication for Vercel KV | No |

Sources: [apps/web/.env.example:1-18]()

## Routing and Redirects

The application includes several custom redirects configured in the Next.js configuration file:

```mermaid
graph TD
    subgraph "Redirect Configuration"
        Config["next.config.js"]
        Routes["Custom Routes"]
        
        Config --> Routes
        Routes --> GitHub["/github → GitHub repo"]
        Routes --> SDK["/sdk → NPM package"]
        Routes --> Deploy["/deploy → Vercel template"]
        Routes --> Integrations["Framework integrations"]
        
        Integrations --> Svelte["/svelte → Svelte port"]
        Integrations --> Vue["/vue → Vue port"]
        Integrations --> VSCode["/vscode → VSCode extension"]
    end
```

Sources: [apps/web/next.config.js:1-52]()

## Deployment

The web application is designed to be deployed on Vercel and can leverage Vercel-specific services:

1. **Vercel Deployments**: Optimized for Vercel's serverless platform
2. **Vercel Blob**: Used for image storage when uploading images in the editor
3. **Vercel KV**: Used for rate limiting the AI generation endpoint

A one-click deploy button is available for easy deployment to Vercel.

Sources: [README.md:40-44](), [apps/web/.env.example:10-17]()

## Development Environment

The web application includes several npm scripts for local development:

| Script | Purpose |
|--------|---------|
| dev | Start the development server |
| build | Build the production application |
| start | Start the production server |
| lint | Run linting checks with Biome |
| format | Format code with Biome |
| typecheck | Run TypeScript type checking |

Sources: [apps/web/package.json:5-12]()

To run the application locally, developers need to set up environment variables and install dependencies:

```
pnpm i
pnpm dev
```

Sources: [README.md:57-60]()

---

# Page: Next.js Integration

# Next.js Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- apps/web/.env.example
- apps/web/.gitignore
- apps/web/app/api/generate/route.ts
- apps/web/app/page.tsx
- apps/web/components/tailwind/ui/command.tsx
- apps/web/next.config.js
- apps/web/package.json
- prettier.config.js

</details>



This page documents how to integrate the Novel editor into a Next.js application. It covers setup, component usage, API routes for AI functionality, and deployment considerations. For information about the overall architecture of Novel, see [Architecture](#2), and for details about UI components, see [UI Components](#4.2).

## Overview

Novel's reference implementation is built as a Next.js application, demonstrating how the editor can be seamlessly integrated with the Next.js framework. This integration leverages Next.js features such as:

- App Router for page and API route organization
- Edge Runtime for optimized AI response streaming
- Server Components for improved performance
- API Routes for handling AI text generation

### Repository Structure for Next.js Integration

```mermaid
graph TD
    NextApp["Next.js App (novel-next-app)"] --> AppDir["app/ directory"]
    NextApp --> ComponentsDir["components/ directory"]
    NextApp --> PublicDir["public/ directory"]
    NextApp --> ConfigFiles["Configuration Files"]
    
    AppDir --> PageTsx["page.tsx (Root Page)"]
    AppDir --> ApiDir["api/ directory"]
    
    ApiDir --> GenerateRoute["generate/route.ts (AI Generation)"]
    
    ComponentsDir --> TailwindDir["tailwind/ directory"]
    
    TailwindDir --> AdvancedEditor["advanced-editor.tsx"]
    TailwindDir --> UiDir["ui/ components"]
    
    ConfigFiles --> NextConfig["next.config.js"]
    ConfigFiles --> EnvFile[".env"]
    ConfigFiles --> PackageJson["package.json"]
    
    PageTsx --> |"renders"| AdvancedEditor
    GenerateRoute --> |"calls"| OpenAIAPI["OpenAI API"]
```

Sources: [apps/web/app/page.tsx](), [apps/web/app/api/generate/route.ts](), [apps/web/next.config.js](), [apps/web/package.json]()

## Setup and Installation

To integrate Novel into your Next.js application:

1. Install the Novel package:

```bash
npm install novel
# or
yarn add novel
# or
pnpm add novel
```

2. Configure environment variables in your `.env` file:

```
# Required for AI functionality
OPENAI_API_KEY=your_openai_api_key

# Optional: for image uploads
BLOB_READ_WRITE_TOKEN=your_vercel_blob_token

# Optional: for rate limiting
KV_REST_API_URL=your_vercel_kv_url
KV_REST_API_TOKEN=your_vercel_kv_token
```

Sources: [apps/web/.env.example](), [README.md:49-53]()

## Component Integration

Novel's editor can be easily integrated into Next.js page components. The main integration point is the `TailwindAdvancedEditor` component, which provides a full-featured editor experience with AI capabilities.

### Component Hierarchy

```mermaid
graph TD
    PageComponent["Page Component (page.tsx)"] --> |"renders"| TailwindAdvancedEditor["TailwindAdvancedEditor"]
    
    TailwindAdvancedEditor --> |"renders"| EditorRoot["EditorRoot"]
    EditorRoot --> |"renders"| EditorContent["EditorContent"]
    EditorRoot --> |"renders"| EditorBubble["EditorBubble"]
    EditorRoot --> |"renders"| EditorCommand["EditorCommand"]
    
    EditorContent --> |"initializes"| TiptapEditor["Tiptap Editor Instance"]
    
    EditorBubble --> |"contains"| NodeSelector["NodeSelector"]
    EditorBubble --> |"contains"| LinkSelector["LinkSelector"]
    EditorBubble --> |"contains"| AISelector["AISelector"]
    EditorBubble --> |"contains"| ColorSelector["ColorSelector"]
    
    EditorCommand --> |"uses"| CommandList["CommandList"]
    EditorCommand --> |"contains"| CommandItems["CommandItems"]
    
    AISelector --> |"calls"| GenerateRoute["api/generate route.ts"]
```

Sources: [apps/web/app/page.tsx](), [apps/web/components/tailwind/ui/command.tsx]()

### Basic Integration Example

Here's how to use the Novel editor in a Next.js page:

```jsx
import TailwindAdvancedEditor from "@/components/tailwind/advanced-editor";

export default function Page() {
  return (
    <div className="flex min-h-screen flex-col items-center gap-4 py-4 sm:px-5">
      <TailwindAdvancedEditor />
    </div>
  );
}
```

Sources: [apps/web/app/page.tsx:9-40]()

### Integration with Dialog Component

Novel can also be integrated within UI components like dialogs:

```jsx
<Dialog>
  <DialogTrigger asChild>
    <Button className="ml gap-2">
      <BookOpen className="h-4 w-4" />
      Usage in dialog
    </Button>
  </DialogTrigger>
  <DialogContent className="flex max-w-3xl h-[calc(100vh-24px)]">
    <ScrollArea className="max-h-screen">
      <TailwindAdvancedEditor />
    </ScrollArea>
  </DialogContent>
</Dialog>
```

Sources: [apps/web/app/page.tsx:18-30]()

## API Routes for AI Functionality

Novel uses Next.js API routes to handle AI-powered text generation. The main route is `/api/generate`, which communicates with the OpenAI API to generate text based on user prompts.

### AI Text Generation Flow

```mermaid
sequenceDiagram
    participant Editor as "TailwindAdvancedEditor"
    participant AISelector as "AISelector Component"
    participant GenerateRoute as "/api/generate (route.ts)"
    participant RateLimit as "Upstash Ratelimit (@vercel/kv)"
    participant OpenAISDK as "@ai-sdk/openai"
    participant OpenAIAPI as "OpenAI API"
    
    Editor->>AISelector: User triggers AI action
    AISelector->>GenerateRoute: POST {prompt, option}
    
    alt KV enabled
        GenerateRoute->>RateLimit: Check rate limit
        RateLimit-->>GenerateRoute: Return limit status
        
        alt Rate limit exceeded
            GenerateRoute-->>AISelector: 429 Too Many Requests
            AISelector-->>Editor: Show error
        end
    end
    
    GenerateRoute->>GenerateRoute: Process prompt with match()
    GenerateRoute->>OpenAISDK: Call streamText()
    OpenAISDK->>OpenAIAPI: Request to OpenAI API
    OpenAIAPI-->>OpenAISDK: Stream response tokens
    OpenAISDK-->>GenerateRoute: Forward token stream
    GenerateRoute-->>AISelector: Stream via toDataStreamResponse()
    AISelector-->>Editor: Update editor content
```

Sources: [apps/web/app/api/generate/route.ts]()

### Implementing the API Route

To implement the `/api/generate` route in your Next.js application:

1. Create a file at `app/api/generate/route.ts` (for App Router) or `pages/api/generate.ts` (for Pages Router)
2. Use the Edge Runtime for better performance
3. Implement the handler to process requests and call the OpenAI API

```typescript
// Key implementation details from the route handler
export const runtime = "edge"; // Enable Edge Runtime

export async function POST(req: Request): Promise<Response> {
  // Check for API key and validate request
  // Implement rate limiting using Vercel KV (optional)
  // Process the prompt and options
  // Call OpenAI API and stream the response
  // Return the streamed response
}
```

Sources: [apps/web/app/api/generate/route.ts:7-129]()

The API route supports various text generation options:

| Option | Purpose |
|--------|---------|
| continue | Continue existing text based on context |
| improve | Improve the quality of existing text |
| shorter | Make text more concise |
| longer | Expand text with more details |
| fix | Fix grammar and spelling errors |
| zap | Custom command for specific text manipulations |

Sources: [apps/web/app/api/generate/route.ts:39-115]()

## Edge Runtime Optimization

Novel's API routes use Next.js Edge Runtime for improved performance:

```typescript
export const runtime = "edge";
```

Sources: [apps/web/app/api/generate/route.ts:8]()

The Edge Runtime provides several benefits:
- Lower latency by executing code closer to users
- Better support for streaming responses (critical for AI text generation)
- Faster cold starts compared to traditional serverless functions

## Next.js Configuration

To configure Next.js for use with Novel, create or modify your `next.config.js`:

```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  // Enable source maps for better debugging
  productionBrowserSourceMaps: true,
  
  // Optional: Configure redirects
  redirects: async () => {
    return [
      // Your redirects here
    ];
  },
};

module.exports = nextConfig;
```

Sources: [apps/web/next.config.js]()

### Required Dependencies

The following key dependencies are needed for a Next.js application with Novel:

| Dependency | Purpose |
|------------|---------|
| `next` | Next.js framework |
| `novel` | Novel editor package |
| `react`, `react-dom` | React library |
| `@ai-sdk/openai` | AI SDK for OpenAI integration |
| `ai` | Vercel AI utilities for streaming |
| `@vercel/blob` | For image uploads (optional) |
| `@vercel/kv` | For rate limiting (optional) |

Sources: [apps/web/package.json:13-48]()

## Deployment

Novel Next.js applications can be deployed to Vercel or any platform that supports Next.js.

### Deploying to Vercel

1. Push your code to a Git repository (GitHub, GitLab, or Bitbucket)
2. Import the repository in the Vercel dashboard
3. Configure the required environment variables
4. Deploy the application

You can also use the one-click deploy button provided in the README:

```
[![Deploy with Vercel](https://vercel.com/button)](https://stey.me/novel-deploy)
```

Sources: [README.md:42-44]()

### Environment Variables for Deployment

Configure these environment variables in your deployment platform:

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | Your OpenAI API key | Yes |
| `BLOB_READ_WRITE_TOKEN` | Vercel Blob token for image uploads | No |
| `KV_REST_API_URL` | Vercel KV URL for rate limiting | No |
| `KV_REST_API_TOKEN` | Vercel KV token for rate limiting | No |

Sources: [apps/web/.env.example](), [README.md:49-53]()

## Conclusion

Integrating Novel with Next.js provides a powerful foundation for building rich text editing experiences with AI capabilities. The combination leverages Next.js's modern features like Edge Runtime and App Router to create a responsive, feature-rich editing experience.

By following the setup instructions in this guide, you can integrate the Novel editor into your Next.js application and take advantage of its AI-powered features while benefiting from Next.js's performance optimizations and deployment options.

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/components/tailwind/selectors/color-selector.tsx
- apps/web/components/tailwind/selectors/link-selector.tsx
- apps/web/components/tailwind/selectors/node-selector.tsx
- apps/web/components/tailwind/selectors/text-buttons.tsx
- apps/web/styles/globals.css
- packages/headless/src/components/editor-bubble-item.tsx

</details>



This page documents the UI components used in the Novel editor web application. These components provide the user interface elements that enable interaction with the Novel editor, including text formatting, node selection, link management, and color options. For information about core editor components, see [Core Components](#2.2). For styling and CSS details, see [Tailwind Integration](#6.2).

## UI Component Architecture

The Novel editor's UI in the web application is built using a collection of specialized selector components that allow users to manipulate the editor's content. These components leverage Radix UI primitives and are styled with Tailwind CSS.

### Component Hierarchy

```mermaid
flowchart TD
    subgraph "EditorBubble"
        EB["EditorBubble"]
        EB --> NS["NodeSelector"]
        EB --> TB["TextButtons"]
        EB --> LS["LinkSelector"]
        EB --> CS["ColorSelector"]
        EB --> MS["MathSelector"]
        EB --> AIS["AISelector"]
    end

    subgraph "Core Components"
        EBI["EditorBubbleItem"]
    end
    
    NS --> EBI
    TB --> EBI
    LS --> EBI
    CS --> EBI
    MS --> EBI
    AIS --> EBI
    
    EBI --> TE["Tiptap Editor"]
```

Sources: [packages/headless/src/components/editor-bubble-item.tsx](), [apps/web/components/tailwind/selectors/node-selector.tsx](), [apps/web/components/tailwind/selectors/text-buttons.tsx](), [apps/web/components/tailwind/selectors/link-selector.tsx](), [apps/web/components/tailwind/selectors/color-selector.tsx]()

## Core Component: EditorBubbleItem

The `EditorBubbleItem` is a foundational component that all selector UI elements use. It serves as a bridge between UI components and the Tiptap editor, allowing UI elements to interact with the editor's state and dispatch commands.

### Structure and Props

```mermaid
classDiagram
    class EditorBubbleItem {
        +children: ReactNode
        +asChild?: boolean
        +onSelect?: (editor: Editor) => void
    }
    
    EditorBubbleItem --> SlotComponent
    EditorBubbleItem --> DivComponent
    EditorBubbleItem --> useCurrentEditor
    
    class SlotComponent {
        "Used when asChild=true"
    }
    
    class DivComponent {
        "Used when asChild=false"
    }
    
    class useCurrentEditor {
        "Provides access to editor instance"
    }
```

The `EditorBubbleItem` component accepts the following props:
- `children`: React nodes to render inside the component
- `asChild`: Boolean to determine if the component should render as a slot (using Radix UI's Slot)
- `onSelect`: Callback function that receives the editor instance when the component is clicked

Sources: [packages/headless/src/components/editor-bubble-item.tsx]()

## Selector Components

The Novel editor web application includes several selector components that enable users to manipulate the content and formatting.

### NodeSelector

The NodeSelector allows users to change the type of the current node (paragraph, heading, list, quote, code block, etc.).

```mermaid
flowchart TD
    NS["NodeSelector"] --> PT["PopoverTrigger"]
    NS --> PC["PopoverContent"]
    PC --> NS_Items["Node Type Items"]
    NS_Items --> P["Paragraph"]
    NS_Items --> H1["Heading 1"]
    NS_Items --> H2["Heading 2"]
    NS_Items --> H3["Heading 3"]
    NS_Items --> TD["To-do List"]
    NS_Items --> BL["Bullet List"]
    NS_Items --> NL["Numbered List"]
    NS_Items --> Q["Quote"]
    NS_Items --> C["Code Block"]
    
    NS_Items --> EBI["EditorBubbleItem"]
```

The NodeSelector displays the currently active node type and allows switching to different node types through a popover menu. Each node type item consists of an icon, name, and command to transform the node.

Sources: [apps/web/components/tailwind/selectors/node-selector.tsx]()

### TextButtons

TextButtons provide text formatting options like bold, italic, underline, strikethrough, and code.

```mermaid
flowchart LR
    TB["TextButtons"] --> TBI["Text Button Items"]
    TBI --> B["Bold"]
    TBI --> I["Italic"]
    TBI --> U["Underline"]
    TBI --> S["Strikethrough"]
    TBI --> C["Code"]
    
    TBI --> EBI["EditorBubbleItem"]
```

Each text button is implemented as an `EditorBubbleItem` that executes a specific formatting command when clicked.

Sources: [apps/web/components/tailwind/selectors/text-buttons.tsx]()

### LinkSelector

The LinkSelector provides a UI for adding, editing, and removing links.

```mermaid
flowchart TD
    LS["LinkSelector"] --> PT["PopoverTrigger"]
    LS --> PC["PopoverContent"]
    PC --> LF["Link Form"]
    LF --> InputField["URL Input Field"]
    LF --> AB["Action Button"]
    AB --> C["Check Icon (Add)"]
    AB --> T["Trash Icon (Remove)"]
    
    LS --> URLValidation["URL Validation Functions"]
    URLValidation --> isValidUrl["isValidUrl()"]
    URLValidation --> getUrlFromString["getUrlFromString()"]
```

The LinkSelector provides:
- A button in the editor bubble to toggle the link popover
- An input field for entering URLs
- A submit button to apply the link
- A trash button to remove existing links
- URL validation functions to ensure proper link formatting

Sources: [apps/web/components/tailwind/selectors/link-selector.tsx]()

### ColorSelector

The ColorSelector allows users to change text color and background highlight color.

```mermaid
flowchart TD
    CS["ColorSelector"] --> PT["PopoverTrigger"]
    CS --> PC["PopoverContent"]
    PC --> TC["Text Colors Section"]
    PC --> BC["Background Colors Section"]
    
    TC --> TC_Items["Text Color Items"]
    TC_Items --> TC_Default["Default"]
    TC_Items --> TC_Purple["Purple"]
    TC_Items --> TC_Red["Red"]
    TC_Items --> TC_Other["Other Colors..."]
    
    BC --> BC_Items["Background Color Items"]
    BC_Items --> BC_Default["Default"]
    BC_Items --> BC_Purple["Purple"]
    BC_Items --> BC_Red["Red"]
    BC_Items --> BC_Other["Other Colors..."]
    
    TC_Items --> EBI["EditorBubbleItem"]
    BC_Items --> EBI
```

The ColorSelector includes:
- A button in the editor bubble showing the current text and background color
- A popover with two sections:
  1. Text colors - applies the `setColor` command
  2. Background colors - applies the `setHighlight` command
- Visual previews for each color option

The colors are defined using CSS variables in the global styles, supporting both light and dark modes.

Sources: [apps/web/components/tailwind/selectors/color-selector.tsx](), [apps/web/styles/globals.css]()

## Interaction Patterns

The UI components in Novel follow consistent interaction patterns:

| Component | Trigger | Popover | Actions |
|-----------|---------|---------|---------|
| NodeSelector | Click on node type | Shows node options | Changes node type |
| TextButtons | Direct click | None | Toggles text formatting |
| LinkSelector | Click on link button | Shows URL input | Adds/edits/removes links |
| ColorSelector | Click on color button | Shows color options | Changes text/background color |

All selector components follow these common patterns:
1. They use the `useEditor` hook to access the current editor instance
2. They utilize Radix UI's Popover components for dropdown menus
3. They implement `EditorBubbleItem` for editor command execution
4. They maintain state awareness to highlight the currently active options

Sources: [apps/web/components/tailwind/selectors/node-selector.tsx](), [apps/web/components/tailwind/selectors/text-buttons.tsx](), [apps/web/components/tailwind/selectors/link-selector.tsx](), [apps/web/components/tailwind/selectors/color-selector.tsx]()

## Component Implementation Details

### SelectorItem Interface

Many selector components use a common interface for defining selectable items:

```typescript
type SelectorItem = {
  name: string;
  icon: LucideIcon;
  command: (editor: ReturnType<typeof useEditor>["editor"]) => void;
  isActive: (editor: ReturnType<typeof useEditor>["editor"]) => boolean;
};
```

This interface provides a consistent way to:
- Display an item name and icon
- Execute a command when selected
- Determine if the item is currently active

Sources: [apps/web/components/tailwind/selectors/node-selector.tsx](), [apps/web/components/tailwind/selectors/text-buttons.tsx]()

### Color Definitions

The ColorSelector uses predefined color arrays for text and highlight colors:

```typescript
const TEXT_COLORS: BubbleColorMenuItem[] = [
  { name: "Default", color: "var(--novel-black)" },
  { name: "Purple", color: "#9333EA" },
  // Additional colors...
];

const HIGHLIGHT_COLORS: BubbleColorMenuItem[] = [
  { name: "Default", color: "var(--novel-highlight-default)" },
  { name: "Purple", color: "var(--novel-highlight-purple)" },
  // Additional colors...
];
```

These colors are styled with CSS variables in the global stylesheet, which allows for different color schemes in light and dark modes.

Sources: [apps/web/components/tailwind/selectors/color-selector.tsx](), [apps/web/styles/globals.css]()

## UI State Management

The UI components maintain state in several ways:

1. **Open/Close State**: Components like NodeSelector, LinkSelector, and ColorSelector use an `open` state and `onOpenChange` handler to manage their popover visibility.

2. **Active State**: Components determine their active state by querying the editor using methods like `editor.isActive()`.

3. **Editor Communication**: Components use the editor instance obtained from `useEditor()` to execute commands that modify the editor content.

This state management approach ensures that UI components accurately reflect the current state of the editor and provide appropriate options to the user.

Sources: [apps/web/components/tailwind/selectors/node-selector.tsx](), [apps/web/components/tailwind/selectors/link-selector.tsx](), [apps/web/components/tailwind/selectors/color-selector.tsx]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/.env.example
- apps/web/app/api/generate/route.ts
- apps/web/app/page.tsx
- apps/web/components/tailwind/generative/ai-selector-commands.tsx
- apps/web/components/tailwind/generative/ai-selector.tsx
- apps/web/components/tailwind/generative/generative-menu-switch.tsx
- apps/web/components/tailwind/ui/command.tsx
- apps/web/components/tailwind/ui/icons/crazy-spinner.tsx
- apps/web/components/tailwind/ui/icons/index.tsx
- apps/web/package.json
- packages/headless/src/utils/index.ts
- packages/headless/tsup.config.ts

</details>



This page documents the API endpoints used by the Novel editor web application. The primary focus is on the text generation endpoint that powers the AI-assisted editing features. For information about the web application UI components, see [UI Components](#4.2).

## Overview

The Novel editor includes a single API endpoint for text generation that supports various operations like improving text, fixing grammar, making text shorter or longer, and continuing text based on existing content. This endpoint integrates with OpenAI's language models to provide these capabilities.

```mermaid
flowchart TD
    subgraph "Client-Side Components"
        EC["Editor Content"]
        AS["AISelector"]
        ASC["AISelectorCommands"]
        GM["GenerativeMenuSwitch"]
        uC["useCompletion Hook"]
    end
    
    subgraph "Server-Side API"
        GEN["/api/generate Endpoint"]
        RL["Rate Limiting"]
        OAI["OpenAI Integration"]
    end
    
    EC -->|"Selected text"| AS
    AS -->|"Uses"| uC
    ASC -->|"Provides commands"| AS
    GM -->|"Controls visibility"| AS
    
    uC -->|"POST request"| GEN
    GEN -->|"Check limits"| RL
    GEN -->|"Format prompt"| OAI
    OAI -->|"Stream response"| GEN
    GEN -->|"Stream text"| uC
```

Sources:
- [apps/web/app/api/generate/route.ts:1-129]()
- [apps/web/components/tailwind/generative/ai-selector.tsx:1-111]()
- [apps/web/components/tailwind/generative/ai-selector-commands.tsx:1-73]()

## Text Generation API

### Endpoint: `/api/generate`

This is a POST endpoint implemented using Next.js App Router and the Edge Runtime for optimal performance with streaming responses.

```mermaid
sequenceDiagram
    participant Client
    participant API as "/api/generate"
    participant KV as "Vercel KV"
    participant OpenAI as "OpenAI API"
    
    Client->>API: POST { prompt, option, command }
    
    alt Has KV credentials
        API->>KV: Check rate limit
        KV-->>API: Rate limit status
        
        alt Limit exceeded
            API-->>Client: 429 Too Many Requests
        end
    end
    
    API->>API: Format prompt based on option
    API->>OpenAI: Request to GPT-4o-mini
    OpenAI-->>API: Stream response
    API-->>Client: Stream text response
```

Sources:
- [apps/web/app/api/generate/route.ts:10-129]()
- [apps/web/package.json:22-26]()

### Key Implementation Details

- **Edge Runtime**: The API uses the Edge Runtime for better performance with streaming responses
- **Streaming Response**: Text is streamed back to the client as it's generated
- **OpenAI Integration**: Uses the AI SDK to communicate with OpenAI's API
- **Rate Limiting**: Implements rate limiting using Upstash and Vercel KV (when configured)

Sources:
- [apps/web/app/api/generate/route.ts:8]()
- [apps/web/app/api/generate/route.ts:118-128]()
- [apps/web/app/api/generate/route.ts:17-36]()

## Request and Response Format

### Request Format

The endpoint accepts POST requests with a JSON payload containing:

```typescript
{
  prompt: string;    // The text to process
  option: string;    // The operation to perform
  command?: string;  // Optional custom instruction (for "zap" option)
}
```

### Available Options

| Option | Description | System Prompt Focus |
|--------|-------------|--------------------|
| `continue` | Continues the text | Continues existing text with priority to later context |
| `improve` | Improves the writing | Improves existing text in a general way |
| `shorter` | Makes text shorter | Shortens the text while preserving meaning |
| `longer` | Makes text longer | Expands the text with more details |
| `fix` | Fixes grammar and spelling | Corrects grammar and spelling errors |
| `zap` | Custom command | Processes text according to a custom instruction |

Sources:
- [apps/web/app/api/generate/route.ts:38-116]()
- [apps/web/components/tailwind/generative/ai-selector-commands.tsx:5-26]()

### Response Format

The response is streamed as text that can be rendered as Markdown. This allows for real-time updates in the UI as the AI generates content.

Sources:
- [apps/web/app/api/generate/route.ts:118-128]()
- [apps/web/components/tailwind/generative/ai-selector.tsx:47-55]()

## Authentication and Rate Limiting

### API Key Requirement

The endpoint requires an OpenAI API key configured as an environment variable. If missing, it returns a 400 error.

### Rate Limiting

When Vercel KV credentials are configured, the endpoint implements rate limiting:
- 50 requests per day per IP address
- Uses the client's IP from the `x-forwarded-for` header
- Returns a 429 status code when the limit is exceeded

Sources:
- [apps/web/app/api/generate/route.ts:12-16]()
- [apps/web/app/api/generate/route.ts:17-36]()
- [apps/web/.env.example:5-17]()

## Client Integration

### The `useCompletion` Hook

The AI functionality is integrated into the client using the `useCompletion` hook from the AI SDK.

```typescript
const { completion, complete, isLoading } = useCompletion({
  api: "/api/generate",
  onResponse: (response) => {
    if (response.status === 429) {
      toast.error("You have reached your request limit for the day.");
    }
  },
  onError: (e) => {
    toast.error(e.message);
  },
});
```

Sources:
- [apps/web/components/tailwind/generative/ai-selector.tsx:29-41]()

### Text Extraction Methods

The application uses several methods to extract text from the editor:

- **For selected text**: Uses the editor's selection API and markdown serializer
- **For text continuation**: Uses the `getPrevText` utility to get text before the cursor

```mermaid
flowchart LR
    subgraph "Text Extraction"
        S["Editor Selection"]
        P["Cursor Position"]
        MS["Markdown Serializer"]
        GPT["getPrevText Utility"]
    end
    
    subgraph "API Integration"
        uC["useCompletion"]
        Req["API Request"]
        Res["Streamed Response"]
    end
    
    S -->|"Extract selected content"| MS
    P -->|"Extract preceding text"| GPT
    MS -->|"Serialize to markdown"| uC
    GPT -->|"Serialize to markdown"| uC
    
    uC -->|"Send formatted text"| Req
    Req -->|"Stream AI response"| Res
    Res -->|"Update UI"| uC
```

Sources:
- [apps/web/components/tailwind/generative/ai-selector.tsx:85-90]()
- [apps/web/components/tailwind/generative/ai-selector-commands.tsx:40-44]()
- [apps/web/components/tailwind/generative/ai-selector-commands.tsx:56-61]()
- [packages/headless/src/utils/index.ts:25-36]()

## Environment Configuration

The following environment variables are required or recommended for the API endpoints:

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Yes | Your OpenAI API key |
| `OPENAI_BASE_URL` | No | Custom OpenAI API URL (defaults to official endpoint) |
| `KV_REST_API_URL` | No | Vercel KV URL for rate limiting |
| `KV_REST_API_TOKEN` | No | Vercel KV token for rate limiting |

Sources:
- [apps/web/.env.example:6-17]()
- [apps/web/app/api/generate/route.ts:12-36]()

## AI Operation Flow

The following diagram illustrates how a user interaction flows through the system to generate AI text:

```mermaid
sequenceDiagram
    participant User
    participant EC as "Editor Component"
    participant AS as "AISelector"
    participant ASC as "AISelectorCommands"
    participant uC as "useCompletion"
    participant API as "/api/generate"
    participant OAI as "OpenAI API"
    
    User->>EC: Select text
    User->>AS: Click "Ask AI"
    AS->>ASC: Show command options
    User->>ASC: Select option (e.g., "improve")
    ASC->>AS: Extract selected text
    AS->>uC: Call complete(text, {option})
    uC->>API: POST request
    API->>API: Format prompt based on option
    API->>OAI: Send formatted prompt
    OAI-->>API: Stream response
    API-->>uC: Stream response
    uC-->>AS: Update completion state
    AS-->>User: Display formatted result
    User->>AS: Accept/reject changes
```

Sources:
- [apps/web/components/tailwind/generative/ai-selector.tsx:1-111]()
- [apps/web/components/tailwind/generative/ai-selector-commands.tsx:1-73]()
- [apps/web/components/tailwind/generative/generative-menu-switch.tsx:1-49]()
- [apps/web/app/api/generate/route.ts:10-129]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- apps/web/.gitignore
- apps/web/next.config.js
- package.json
- packages/headless/CHANGELOG.md
- packages/headless/package.json
- pnpm-lock.yaml

</details>



This guide provides comprehensive instructions for developers who want to contribute to or modify the Novel editor. We cover setting up a development environment, understanding the build system, creating custom extensions, and following best practices for contributing to the project. 

## Setup and Installation

Setting up your local development environment for Novel involves a few steps:

```bash
# Clone the repository
git clone https://github.com/steven-tey/novel.git
cd novel

# Install dependencies using pnpm
pnpm install

# Set up environment variables (.env.local in apps/web/)
# Required for AI features and image uploads:
# OPENAI_API_KEY=your-openai-api-key
# BLOB_READ_WRITE_TOKEN=your-vercel-blob-token

# Start the development server
pnpm dev
```

Sources: [README.md:47-60](), [package.json:4-17]()

## Repository Structure

Novel is organized as a monorepo using pnpm workspaces with Turborepo for task orchestration. Understanding the repository structure is essential for effective development.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["Novel Repository"]
        
        Root --> Apps["apps/"]
        Root --> Packages["packages/"]
        Root --> ConfigFiles["Root Config Files"]
        
        Apps --> Web["web/ (Next.js demo)"]
        Apps --> Docs["docs/ (Documentation)"]
        
        Packages --> Headless["headless/ (Core package)"]
        Packages --> TSConfig["tsconfig/ (Shared TS config)"]
        
        ConfigFiles --> PackageJSON["package.json"]
        ConfigFiles --> TurboJSON["turbo.json"]
        ConfigFiles --> BiomeConfig["biome.json"]
        
        Headless --> Components["components/"]
        Headless --> Extensions["extensions/"]
        Headless --> Plugins["plugins/"]
        
        Web --> Pages["pages/"]
        Web --> WebComponents["components/"]
        Web --> API["api/ (AI generation)"]
    end
```

### Core Package

The `packages/headless` directory contains the main editor functionality that can be used in any React application. This is the primary package published to npm.

### Demo Application

The `apps/web` directory contains a Next.js application that demonstrates the editor's capabilities, including AI features and customizations.

Sources: [package.json:1-72](), [pnpm-lock.yaml:6-285](), [packages/headless/package.json:1-82]()

## Build and Release Process

Novel uses a structured build and release workflow powered by Turborepo and Changesets.

### Development Workflow

```mermaid
flowchart TD
    Dev["Development (pnpm dev)"] -->|"Make changes"| Lint["Lint (pnpm lint)"]
    Lint --> TypeCheck["Type Check (pnpm typecheck)"]
    TypeCheck --> Build["Build (pnpm build)"]
    Build --> Test["Manual Testing"]
    Test -->|"Ready for release"| Changeset["Create Changeset (pnpm changeset)"]
    Changeset --> Version["Version Packages (pnpm version:packages)"]
    Version --> Publish["Publish (pnpm publish:packages)"]
```

### Building the Project

The build process uses `tsup` for the headless package and Next.js for applications:

```bash
# Build all packages and apps
pnpm build

# Build only the headless package
pnpm --filter novel build

# Watch mode for development
pnpm --filter novel dev
```

### Creating a Release

Novel uses Changesets for versioning and changelog generation:

1. Create a changeset for your changes:
   ```bash
   pnpm changeset
   ```

2. Follow the prompts to describe your changes and select version bumps

3. Commit the generated changeset file

4. When ready to release:
   ```bash
   pnpm version:packages
   pnpm publish:packages
   ```

Sources: [package.json:4-17](), [packages/headless/package.json:13-19](), [packages/headless/CHANGELOG.md:1-320]()

## Custom Extensions

Novel is built on Tiptap, which enables creating custom extensions to add new functionality to the editor.

### Extension System Architecture

```mermaid
graph TD
    subgraph "Novel Extension System"
        Editor["EditorRoot"]
        TiptapCore["Tiptap Core"]
        Extensions["Novel Extensions"]
        
        Editor -->|"Initializes"| TiptapCore
        TiptapCore -->|"Uses"| Extensions
        
        Extensions --> Nodes["Node Extensions"]
        Extensions --> Marks["Mark Extensions"]
        Extensions --> GenExt["General Extensions"]
        
        Nodes --> Paragraph["Paragraph"]
        Nodes --> Heading["Heading"]
        Nodes --> CodeBlock["CodeBlock"]
        
        Marks --> Bold["Bold"]
        Marks --> Italic["Italic"]
        Marks --> AIHighlight["AIHighlight"]
        
        GenExt --> SlashCommand["SlashCommand"]
        GenExt --> ImageResizer["ImageResizer"]
        GenExt --> Twitter["Twitter"]
    end
```

### Creating a Custom Extension

Here's how to create a custom extension for Novel:

1. Create a new extension file in your project
2. Import the necessary types from Tiptap
3. Define your extension
4. Add it to your editor configuration

Example of creating a custom mark extension:

```typescript
import { Mark, mergeAttributes } from '@tiptap/core'

export const CustomMark = Mark.create({
  name: 'customMark',
  
  addOptions() {
    return {
      HTMLAttributes: {
        class: 'custom-mark',
      },
    }
  },

  parseHTML() {
    return [
      {
        tag: 'span.custom-mark',
      },
    ]
  },

  renderHTML({ HTMLAttributes }) {
    return ['span', mergeAttributes(this.options.HTMLAttributes, HTMLAttributes), 0]
  },
})
```

### Using Your Extension

To use your custom extension with Novel:

```typescript
import { EditorRoot, EditorContent } from 'novel'
import StarterKit from '@tiptap/starter-kit'
import { CustomMark } from './CustomMark'

const MyEditor = () => {
  return (
    <EditorRoot
      extensions={[
        StarterKit,
        CustomMark,
      ]}
      content="<p>Hello World!</p>"
    >
      <EditorContent />
    </EditorRoot>
  )
}
```

Sources: [packages/headless/package.json:24-54]()

## Image Upload Handling

Novel includes a powerful image upload system that handles drag-and-drop, paste, and file selection.

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Novel Editor"
    participant Plugin as "UploadImagesPlugin"
    participant Server as "Upload Endpoint"
    
    User->>Editor: Drops/pastes image
    Editor->>Plugin: Trigger handler
    Plugin->>Plugin: Process image file
    Plugin->>Server: Upload image
    Server->>Plugin: Return image URL
    Plugin->>Editor: Insert image node
    Editor->>User: Display image
```

You can customize the image upload functionality by providing your own upload function:

```typescript
import { EditorRoot, EditorContent, UploadImagesPlugin } from 'novel'

const MyEditor = () => {
  return (
    <EditorRoot
      extensions={[
        UploadImagesPlugin.configure({
          uploadFn: async (file) => {
            // Custom upload logic
            const response = await myUploadService.upload(file)
            return response.url
          }
        }),
      ]}
    >
      <EditorContent />
    </EditorRoot>
  )
}
```

Sources: [packages/headless/package.json:24-54]()

## AI Integration

Novel's AI features are powered by the OpenAI API and Vercel AI SDK. The integration includes text generation, autocompletions, and text transformations.

```mermaid
graph TD
    subgraph "AI Integration Flow"
        Client["Client-side Editor"]
        ServerAPI["API Routes"]
        OpenAI["OpenAI API"]
        
        Client -->|"POST /api/generate"| ServerAPI
        ServerAPI -->|"Rate limiting"| RateLimit["Upstash RateLimit"]
        ServerAPI -->|"Request completion"| OpenAI
        OpenAI -->|"Stream response"| ServerAPI
        ServerAPI -->|"Stream to client"| Client
        
        Client --> AIExtension["AIHighlight Extension"]
        Client --> AISelector["AISelector Component"]
        Client --> CompletionHook["useCompletion Hook"]
    end
```

To use AI features in your own implementation, you'll need:

1. An OpenAI API key
2. API endpoints for text generation
3. The AI extension components from Novel

Sources: [README.md:50-51](), [apps/web/next.config.js:1-52]()

## Contributing Guidelines

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Ensure code quality:
   ```bash
   pnpm lint      # Run linter
   pnpm format    # Format code
   pnpm typecheck # Type check
   pnpm build     # Build packages
   ```
5. Create a changeset: `pnpm changeset`
6. Push your branch and open a pull request

### Commit Convention

Novel uses conventional commits with specific types defined in the root `package.json`. Your commit messages should follow this format:

```
type(scope): description
```

Types include: `build`, `chore`, `ci`, `clean`, `doc`, `feat`, `fix`, `perf`, `ref`, `revert`, `style`, `test`

### Code Style

Novel uses Biome for linting and formatting:

```bash
# Lint code
pnpm lint

# Format code
pnpm format
```

Sources: [package.json:25-71](), [README.md:87-96]()

## Troubleshooting

### Dependency Issues

If you encounter dependency issues:

```bash
# Clean cache and reinstall
pnpm clean
pnpm install
```

### Build Errors

Ensure you have Node.js v18 or later and that all dependencies are correctly installed. Check the error messages in the console for specific issues.

### Environment Variable Problems

If AI features or image uploads aren't working, verify your environment variables are correctly set in `.env.local`.

Sources: [README.md:50-53](), [package.json:13-17]()

## Further Resources

- Tiptap Documentation: https://tiptap.dev/docs
- Changesets Documentation: https://github.com/changesets/changesets
- Turborepo Documentation: https://turborepo.org/docs
- Novel Documentation: https://novel.sh/docs/introduction

Sources: [README.md:28-30]()

---

# Page: Setup and Installation

# Setup and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- apps/web/.gitignore
- apps/web/next.config.js
- package.json
- packages/headless/CHANGELOG.md
- packages/headless/package.json
- pnpm-lock.yaml

</details>



This document provides comprehensive instructions for setting up and installing the Novel editor in your project. It covers the basic requirements, installation methods, and initial configuration steps to get started with the Notion-style WYSIWYG editor with AI-powered autocompletions. For customizing the editor further, refer to [Styling and Customization](#6) and for developing custom extensions, see [Custom Extensions](#5.3).

## Prerequisites

Before installing Novel, ensure your development environment meets these requirements:

- Node.js (version 14.21.3 or higher)
- React 18 or higher
- Package manager (npm, yarn, or pnpm)

Novel is designed primarily as a React component, though community-maintained versions for other frameworks are available (Svelte, Vue).

Sources: [README.md:34-36](), [packages/headless/package.json:22-23]()

## Installation Methods

### Option 1: Install from NPM

The easiest way to add Novel to your React project is by installing it from NPM:

```bash
# Using npm
npm install novel

# Using yarn
yarn add novel

# Using pnpm
pnpm add novel
```

### Option 2: Clone the Repository

For developing Novel itself or creating a highly customized implementation:

```bash
# Clone the repository
git clone https://github.com/steven-tey/novel.git

# Navigate to the project directory
cd novel

# Install dependencies
pnpm i

# Start development server
pnpm dev
```

Sources: [README.md:55-60](), [package.json:9-10]()

## Project Structure

### Novel Package Structure

```mermaid
graph TD
    subgraph "Novel Package"
        A["novel"]
        A --> B["Main Package (packages/headless)"]
        B --> D["Components"]
        B --> E["Extensions"]
        B --> F["Plugins"]
        B --> G["Utils"]
    end
    
    subgraph "Dependencies"
        H["TipTap (Editor Core)"]
        I["React (>=18)"]
        J["Other Dependencies"]
    end
    
    B --> H
    B --> I
    B --> J
```

Sources: [packages/headless/package.json:24-54]()

## Environment Variables for AI Features

To use the AI-powered features of Novel (like autocompletions), you need to set up the following environment variables:

| Variable | Purpose | How to Obtain |
|---------|---------|--------------|
| `OPENAI_API_KEY` | Authenticates with OpenAI API | [OpenAI Platform](https://platform.openai.com/account/api-keys) |
| `BLOB_READ_WRITE_TOKEN` | Enables image uploads via Vercel Blob | [Vercel Blob Beta](https://vercel.com/docs/storage/vercel-blob/quickstart) |

For local development, you can create a `.env.local` file in your project root with these variables. If you've deployed to Vercel, you can use the Vercel CLI to pull environment variables:

```bash
npx vercel env pull
```

Sources: [README.md:48-53]()

## Basic Usage

### Adding Novel to a React Project

Here's a basic example of how to integrate Novel into a React application:

```jsx
import { EditorRoot, EditorContent } from 'novel';

const MyEditor = () => {
  return (
    <EditorRoot>
      <EditorContent 
        defaultValue="Start typing your content here..."
        // Additional configuration options
      />
    </EditorRoot>
  );
};

export default MyEditor;
```

### Integration Flow

```mermaid
flowchart TD
    A["React Application"]
    B["EditorRoot Component"]
    C["EditorContent Component"]
    D["TipTap Editor Instance"]
    E["Extensions"]
    F["AI Integration (Optional)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    
    class B,C,D,E,F important
```

Sources: [packages/headless/package.json:26-44]()

## Advanced Setup

### AI Integration Setup

If you want to use the AI-powered autocompletions, you need to set up the OpenAI integration:

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Novel Editor"
    participant API as "API Endpoint"
    participant OpenAI as "OpenAI API"
    
    User->>Editor: Types content
    User->>Editor: Triggers AI completion
    Editor->>API: Sends prompt with context
    API->>OpenAI: Forwards request
    OpenAI->>API: Returns completion
    API->>Editor: Streams response
    Editor->>User: Updates content
```

Sources: [README.md:48-51]()

### Installation Architecture

The following diagram illustrates how Novel fits into your application architecture:

```mermaid
graph TD
    subgraph "Your Application"
        A["React Application"]
        B["Novel Editor Components"]
        C["Custom UI/Extensions"]
    end
    
    subgraph "Novel Package Structure"
        D["EditorRoot"]
        E["EditorContent"]
        F["Core Extensions"]
        G["Custom Extensions"]
        H["Plugins"]
    end
    
    subgraph "External Services"
        I["OpenAI API"]
        J["Vercel Blob Storage"]
    end
    
    A --> B
    B --> C
    B --> D
    D --> E
    E --> F
    E --> G
    E --> H
    G --> I
    H --> J
```

Sources: [packages/headless/package.json:24-54]()

## Package Manager Configuration

Novel uses pnpm as its package manager. The repository is set up as a monorepo with multiple packages:

```mermaid
graph TD
    A["Novel Repository"]
    B["packages/headless (main package)"]
    C["packages/tsconfig"]
    D["apps/web (demo app)"]
    E["apps/docs"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F["dependencies"]
    F --> G["@tiptap/core"]
    F --> H["@tiptap/react"]
    F --> I["Other dependencies"]
```

To ensure compatibility with the development setup, consider using the same package manager version:

```bash
# Install pnpm if not already installed
npm install -g pnpm@9.5.0

# Install dependencies
pnpm i
```

Sources: [package.json:24](), [pnpm-lock.yaml:1-6]()

## Troubleshooting

### Common Installation Issues

1. **React Version Compatibility**: Novel requires React 18 or higher. If you're using an older version, you'll need to upgrade.

2. **Node.js Version**: Ensure you're using a compatible Node.js version (14.21.3+).

3. **Dependency Conflicts**: If you encounter dependency conflicts, try using pnpm which has better handling of dependency resolution:

```bash
pnpm install novel
```

### Package Structure Problems

If you encounter issues with the package structure or imports, ensure you're importing from the correct paths:

```jsx
// Correct imports
import { EditorRoot, EditorContent } from 'novel';

// If you need specific extensions
import { SlashCommand, AIHighlight } from 'novel';
```

Sources: [packages/headless/package.json:7-9]()

## Building From Source

If you need to build Novel from source (for contributing or customization), follow these steps:

```bash
# Clone the repository
git clone https://github.com/steven-tey/novel.git

# Navigate to the project directory
cd novel

# Install dependencies
pnpm i

# Build the packages
pnpm build

# Run type checking
pnpm typecheck

# Run linting
pnpm lint
```

The build process uses tsup to compile TypeScript files. The build script is defined in the package.json file:

Sources: [packages/headless/package.json:13-19](), [package.json:4-17]()

## Development Workflow

If you want to contribute to Novel or develop with it locally:

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Run Development Server"]
    C --> D["Make Changes"]
    D --> E["Build & Test"]
    E --> F["Submit PR (if contributing)"]
    
    C --> G["Development Loop"]
    G --> D
```

Sources: [package.json:4-17](), [packages/headless/package.json:13-19]()

## Cross-Framework Support

While Novel is primarily built for React, there are community-maintained packages for other frameworks:

- Svelte: [Novel for Svelte](https://novel.sh/svelte)
- Vue: [Novel for Vue](https://novel.sh/vue)

If you're using these frameworks, check the respective repositories for specific setup instructions.

Sources: [README.md:62-67](), [apps/web/next.config.js:20-29]()

By following this guide, you should be able to successfully install and set up Novel in your project. For more advanced configurations and customizations, refer to the other sections of this documentation.

---

# Page: Build and Release Process

# Build and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .changeset/config.json
- .husky/commit-msg
- package.json
- packages/headless/CHANGELOG.md
- packages/headless/package.json
- pnpm-lock.yaml

</details>



This document details the build and release process for the Novel editor system, including the tools, workflows, and configuration needed to build the packages and release new versions. For information about setting up the development environment, see [Setup and Installation](#5.1).

## Repository Structure and Build Architecture

Novel uses a monorepo structure managed by PNPM workspaces, which allows for efficient dependency management across multiple packages.

```mermaid
flowchart TD
    subgraph "Novel Repository"
        Root["Root Package"] 
        Apps["apps/"]
        Packages["packages/"]
        
        Root --> Apps
        Root --> Packages
        
        Apps --> WebApp["web (Next.js App)"]
        Packages --> Headless["headless (Novel Core)"]
        Packages --> TSConfig["tsconfig (Shared Config)"]
        
        Headless -.-> |"workspace dependency"| WebApp
        TSConfig -.-> |"shared config"| Headless
        TSConfig -.-> |"shared config"| WebApp
    end
    
    subgraph "Tools"
        Turbo["Turbo"]
        TSUP["TSUP"]
        Biome["Biome"]
        Changesets["Changesets"]
        
        Turbo --> |"orchestrates builds"| Root
        TSUP --> |"builds TypeScript"| Headless
        Biome --> |"lints/formats"| Root
        Changesets --> |"manages versions"| Root
    end
```

Sources: 
- [package.json:1-72]()
- [packages/headless/package.json:1-82]()

## Development Workflow Tools

Novel's development workflow is built around several key tools that handle building, linting, formatting, and release management.

| Tool | Purpose | Configuration |
|------|---------|--------------|
| **PNPM** | Package manager | Specified in package.json as packageManager (v9.5.0) |
| **Turbo** | Monorepo task runner | Used for coordinating builds and other tasks |
| **TSUP** | TypeScript bundler | Used to build the headless package |
| **Biome** | Linting and formatting | Replaces ESLint/Prettier |
| **Changesets** | Version management | Configured in .changeset/config.json |
| **Husky** | Git hooks | Used for commit message linting |
| **Commitlint** | Commit convention enforcement | Rules defined in package.json |

Sources:
- [package.json:4-31]()
- [packages/headless/package.json:13-19]()
- [.changeset/config.json:1-18]()

## Build Process

The build process translates the TypeScript source code into distributable JavaScript modules, both in ESM and CommonJS formats.

### Build Command Flow

```mermaid
flowchart TD
    BuildCmd["pnpm build"] --> TurboCmd["turbo build"]
    TurboCmd --> |"executes in parallel"| BuildPkgs["Build packages"]
    
    subgraph "packages/headless"
        BuildPkgs --> TSUPCmd["tsup"]
        TSUPCmd --> ESM["dist/index.js (ESM)"]
        TSUPCmd --> CJS["dist/index.cjs (CommonJS)"]
        TSUPCmd --> Types["dist/index.d.ts (Types)"]
    end
    
    subgraph "Build verification"
        BuildPkgs --> Typecheck["pnpm typecheck"]
        Typecheck --> TSC["tsc --noEmit"]
        BuildPkgs --> Lint["pnpm lint"]
        Lint --> BiomeLint["biome lint ./src"]
    end
```

Sources:
- [package.json:8-17]()
- [packages/headless/package.json:13-19]()
- [packages/headless/package.json:7-9]()

### Key Build Scripts

The root `package.json` defines the following build-related scripts:

```
"build": "turbo build",
"typecheck": "turbo typecheck",
"lint": "turbo lint --continue --",
"lint:fix": "turbo lint --continue -- --apply",
"format": "turbo format --continue --",
"format:fix": "turbo format --continue -- --write",
```

Within the headless package, these scripts are defined:

```
"build": "tsup",
"dev": "tsup --watch",
"typecheck": "tsc --noEmit",
"lint": "biome lint ./src",
"format": "biome format ./src "
```

Sources:
- [package.json:8-17]()
- [packages/headless/package.json:13-19]()

## Release Process

Novel uses Changesets to manage versioning and releases, following semantic versioning principles.

### Versioning Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant CS as Changesets
    participant NPM as NPM Registry
    
    Dev->>Git: Make changes
    Dev->>CS: Create changeset file
    Note right of CS: Describes changes<br/>and version impact
    Dev->>Git: Commit changes + changeset
    Dev->>Git: Create PR
    Git->>Git: Review process
    Git->>Git: Merge PR to main
    
    Dev->>CS: Run pnpm version:packages
    CS->>Git: Update package versions
    CS->>Git: Update CHANGELOG.md
    CS->>Git: Commit version changes
    
    Dev->>CS: Run pnpm publish:packages
    CS->>NPM: Publish packages
    CS->>Git: Create Git tags
```

Sources:
- [package.json:5-7]()
- [.changeset/config.json:1-18]()
- [packages/headless/CHANGELOG.md:1-320]()

### Changesets Configuration

The `.changeset/config.json` file configures the versioning and release process:

```json
{
    "changelog": [
        "@changesets/changelog-github",
        {
            "repo": "steven-tey/novel"
        }
    ],
    "commit": false,
    "fixed": [],
    "linked": [],
    "access": "public",
    "baseBranch": "main",
    "updateInternalDependencies": "patch",
    "ignore": [
        "novel-next-app"
    ]
}
```

This configuration:
- Uses GitHub-integrated changelogs
- Sets packages to be publicly accessible
- Updates internal dependencies with patch versions
- Ignores "novel-next-app" from the versioning process

Sources:
- [.changeset/config.json:1-18]()

### Release Scripts

The release process is managed through the following scripts:

```
"changeset": "changeset",
"publish:packages": "changeset publish",
"version:packages": "turbo build && changeset version",
```

Sources:
- [package.json:5-7]()

## Commit Conventions

Novel enforces conventional commit messages using commitlint and Husky.

### Commit Types

The project enforces specific commit types through commitlint:

| Type | Purpose |
|------|---------|
| `build` | Changes to the build system or dependencies |
| `chore` | Routine maintenance tasks |
| `ci` | Changes to CI configuration |
| `clean` | Code cleanup |
| `doc` | Documentation changes |
| `feat` | New features |
| `fix` | Bug fixes |
| `perf` | Performance improvements |
| `ref` | Code refactoring |
| `revert` | Reverting previous changes |
| `style` | Code style changes |
| `test` | Adding or correcting tests |

Sources:
- [package.json:32-71]()
- [.husky/commit-msg:1-2]()

### Commit Validation Flow

```mermaid
flowchart TD
    Dev["Developer"] --> |"git commit"| PreCommit["Pre-commit"]
    PreCommit --> |"husky hook"| CommitMsg["commit-msg hook"]
    CommitMsg --> |"pnpm commitlint --edit"| Validation["Commit Message Validation"]
    
    Validation --> |"Valid format"| Success["Commit Accepted"]
    Validation --> |"Invalid format"| Failure["Commit Rejected"]
    
    subgraph "Validation Rules"
        TypeCheck["type-enum"]
        SubjectCase["subject-case"]
        BodyLeading["body-leading-blank"]
        BodyLength["body-max-line-length"]
    end
```

Sources:
- [package.json:32-71]()
- [.husky/commit-msg:1-2]()

## Continuous Integration

While the specific CI configuration files weren't provided, the CHANGELOG and repository structure indicate there is a GitHub Actions workflow that:

1. Runs code quality checks (linting, type checking)
2. Builds all packages
3. Potentially runs tests
4. May automate or assist with the release process

A typical Novel CI/CD workflow likely follows this pattern:

```mermaid
flowchart TB
    PR["Pull Request"] --> CI["GitHub Actions"]
    
    subgraph "CI Checks"
        CI --> InstallDeps["Install Dependencies"]
        InstallDeps --> Lint["Lint Code"]
        Lint --> TypeCheck["Type Check"]
        TypeCheck --> Build["Build Packages"]
        Build --> Test["Run Tests"]
    end
    
    CI --> |"All checks pass"| Approved["Ready for Review"]
    CI --> |"Checks fail"| Failed["Fix Required"]
    
    Merge["Merge to main"] --> Release["Release Workflow"]
    
    subgraph "Release Process"
        Release --> VersionBump["Version Bump"]
        VersionBump --> Publish["Publish to NPM"]
        Publish --> Tag["Create Git Tag"]
    end
```

Sources:
- [packages/headless/CHANGELOG.md:1-320]()
- [package.json:5-7]()

## Changelog Management

The changelog is automatically generated based on changesets and enhanced with GitHub integration. A sample of the changelog format can be seen below:

```
# [0.2.0](https://github.com/steven-tey/novel/compare/v0.1.0...v0.2.0) (2025-01-17)

### Bug Fixes

- add correct config ([7c2a9a1](https://github.com/steven-tey/novel/commit/7c2a9a1eb79c774e5b11ca1f137f7f28ee4aaadf))
- add correct workflow ([db2781c](https://github.com/steven-tey/novel/commit/db2781c48e1e25517d8c473209b09a06ea2edda4))

### Features

- add mathematics extension ([15b4428](https://github.com/steven-tey/novel/commit/15b44284d60a7ee88da3e1f1ee3462acdc1f8af8))
- add twitter extension ([e019f34](https://github.com/steven-tey/novel/commit/e019f34575b0a9d8a1e1fbc04c72c100780ed035))
```

The changelog includes:
- Version numbers with links to compare views
- Categorized changes (features, bug fixes, etc.)
- Commit messages with links to the specific commits

Sources:
- [packages/headless/CHANGELOG.md:1-82]()
- [.changeset/config.json:2-8]()

## Package Publishing Configuration

The headless package is configured for npm publishing with the following settings:

```json
{
  "name": "novel",
  "version": "1.0.0",
  "description": "Notion-style WYSIWYG editor with AI-powered autocompletions",
  "license": "Apache-2.0",
  "type": "module",
  "main": "dist/index.cjs",
  "module": "dist/index.js",
  "types": "dist/index.d.ts",
  "files": [
    "dist"
  ]
}
```

This configuration ensures:
- Both CommonJS and ESM module formats are supported
- TypeScript definitions are included
- Only the `dist` directory is included in the published package

Sources:
- [packages/headless/package.json:1-12]()

## Summary

The Novel editor uses a modern build and release workflow built around:

1. **PNPM** for package management in a monorepo structure
2. **Turbo** for efficient build orchestration
3. **TSUP** for TypeScript bundling
4. **Biome** for code quality
5. **Changesets** for versioning and changelog management
6. **Commitlint/Husky** for enforcing commit conventions

This infrastructure enables a streamlined development process with quality controls and automated release management.

---

# Page: Custom Extensions

# Custom Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/components/tailwind/advanced-editor.tsx
- apps/web/components/tailwind/extensions.ts
- apps/web/components/tailwind/generative/ai-completion-command.tsx
- apps/web/components/tailwind/image-upload.ts
- apps/web/components/tailwind/slash-command.tsx
- apps/web/components/tailwind/ui/popover.tsx
- apps/web/components/tailwind/ui/scroll-area.tsx
- packages/headless/src/extensions/image-resizer.tsx
- packages/headless/src/extensions/index.ts
- packages/headless/src/extensions/slash-command.tsx
- packages/headless/src/plugins/index.ts
- packages/headless/src/plugins/upload-images.tsx

</details>



This document provides a technical guide for creating custom extensions in the Novel editor. Extensions are the primary mechanism for adding new features, modifying existing functionality, or integrating external systems with the editor. This page focuses specifically on how to develop your own custom extensions that build on Novel's architecture.

For information about the general extension system and its architecture, see [Extension System](#2.3).

## Extension System Overview

Novel's extension system is built on top of Tiptap, which itself is built on ProseMirror. Extensions can add new nodes, marks, or plugins to enhance the editor's capabilities. Novel provides several built-in extensions and simplifies the process of creating custom ones.

```mermaid
graph TD
    ProseMirror["ProseMirror"] --> Tiptap["Tiptap Extensions"]
    Tiptap --> Novel["Novel Extensions"]
    Novel --> CustomExt["Your Custom Extensions"]
    
    Tiptap --> TiptapCore["Core Tiptap Extensions"]
    TiptapCore --> StarterKit["StarterKit"]
    TiptapCore --> Underline["Underline"]
    TiptapCore --> Link["Link"]
    
    Novel --> SlashCommand["SlashCommand"]
    Novel --> AIHighlight["AIHighlight"]
    Novel --> ImageResizer["ImageResizer"]
    Novel --> Twitter["Twitter"]
    Novel --> Mathematics["Mathematics"]
    
    CustomExt --> YourNode["Your Custom Node"]
    CustomExt --> YourMark["Your Custom Mark"]
    CustomExt --> YourPlugin["Your Custom Plugin"]
```

Sources:
- [packages/headless/src/extensions/index.ts:1-88]()
- [apps/web/components/tailwind/extensions.ts:1-184]()

## Types of Extensions

Novel supports several types of extensions that serve different purposes:

1. **Node Extensions**: Add new block or inline elements (like headings, images, etc.)
2. **Mark Extensions**: Add formatting to text (like bold, italics, etc.)
3. **Extension Extensions**: Add functionality without creating nodes or marks
4. **Plugins**: Add complex behaviors like image uploads

The following table shows examples of each type:

| Type | Examples | Purpose |
|------|----------|---------|
| Node | `Heading`, `Image`, `CodeBlock` | Add new content types |
| Mark | `Bold`, `Italic`, `Link` | Add formatting to text |
| Extension | `SlashCommand`, `AIHighlight` | Add editor functionality |
| Plugin | `UploadImagesPlugin` | Add complex behaviors |

Sources:
- [packages/headless/src/extensions/index.ts:1-88]()
- [packages/headless/src/plugins/index.ts:1-8]()

## Creating a Custom Extension

There are two main approaches to creating custom extensions for Novel:

1. Extending existing Tiptap extensions
2. Creating entirely new extensions

### Extending Existing Extensions

The simplest approach is to extend an existing extension. For example, Novel extends the `HorizontalRule` extension to add custom input rules:

```mermaid
graph TD
    TiptapExtension["Tiptap HorizontalRule Extension"] --> NovelExtension["Novel's Extended HorizontalRule"]
    NovelExtension --> CustomInputRules["Custom Input Rules"]
    CustomInputRules --> MarkdownStyle["Markdown-style rules"]
    CustomInputRules --> InputRuleHandler["Custom input handler"]
```

Sources:
- [packages/headless/src/extensions/index.ts:44-61]()

### Creating New Extensions

For more complex functionality, you can create entirely new extensions using Tiptap's `Extension.create()` method. The `SlashCommand` extension is a good example:

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant SlashCommand as "SlashCommand Extension"
    participant SuggestionPlugin as "Suggestion Plugin"
    participant CommandMenu as "Command Menu UI"
    
    User->>Editor: Types "/"
    Editor->>SlashCommand: Triggers slash command
    SlashCommand->>SuggestionPlugin: Creates suggestion context
    SuggestionPlugin->>CommandMenu: Renders command menu
    User->>CommandMenu: Selects command
    CommandMenu->>Editor: Executes command
    Editor->>User: Updates content
```

Sources:
- [packages/headless/src/extensions/slash-command.tsx:1-107]()
- [apps/web/components/tailwind/slash-command.tsx:1-188]()

## Extension Implementation Example

Let's examine the structure of a typical extension by looking at the `SlashCommand` extension:

1. First, create the extension using `Extension.create()`:

```typescript
const Command = Extension.create({
  name: "slash-command",
  addOptions() {
    return {
      suggestion: {
        char: "/",
        command: ({ editor, range, props }) => {
          props.command({ editor, range });
        },
      } as SuggestionOptions,
    };
  },
  addProseMirrorPlugins() {
    return [
      Suggestion({
        editor: this.editor,
        ...this.options.suggestion,
      }),
    ];
  },
});
```

2. Create helper functions for rendering and handling commands:

```typescript
const renderItems = (elementRef?: RefObject<Element> | null) => {
  // Implementation for rendering the command menu
};

export interface SuggestionItem {
  title: string;
  description: string;
  icon: ReactNode;
  searchTerms?: string[];
  command?: (props: { editor: Editor; range: Range }) => void;
}

export const createSuggestionItems = (items: SuggestionItem[]) => items;
```

3. In the application, configure the extension with specific commands:

```typescript
export const suggestionItems = createSuggestionItems([
  {
    title: "Text",
    description: "Just start typing with plain text.",
    searchTerms: ["p", "paragraph"],
    icon: <Text size={18} />,
    command: ({ editor, range }) => {
      editor.chain().focus().deleteRange(range).toggleNode("paragraph", "paragraph").run();
    },
  },
  // Additional commands...
]);

export const slashCommand = Command.configure({
  suggestion: {
    items: () => suggestionItems,
    render: renderItems,
  },
});
```

Sources:
- [packages/headless/src/extensions/slash-command.tsx:10-31]()
- [packages/headless/src/extensions/slash-command.tsx:32-86]()
- [apps/web/components/tailwind/slash-command.tsx:19-181]()
- [apps/web/components/tailwind/slash-command.tsx:183-188]()

## Creating Custom Plugins

In addition to extensions, you can create custom plugins for more complex functionality. Plugins interact directly with ProseMirror and can modify the editor's behavior in powerful ways.

The `UploadImagesPlugin` is a good example:

```mermaid
graph TD
    UploadImagesPlugin["UploadImagesPlugin"] --> ImageUploadOptions["ImageUploadOptions"]
    UploadImagesPlugin --> Plugin["ProseMirror Plugin"]
    Plugin --> StateManagement["State Management"]
    Plugin --> DecorationHandling["Decoration Handling"]
    StateManagement --> Init["Initialize empty decorations"]
    StateManagement --> Apply["Apply changes to decorations"]
    DecorationHandling --> Placeholder["Create image placeholder"]
    DecorationHandling --> Replace["Replace with final image"]
    
    ImageUploadOptions --> ValidateFn["validateFn"]
    ImageUploadOptions --> OnUpload["onUpload"]
    
    UploadImagesPlugin --> HelperFunctions["Helper Functions"]
    HelperFunctions --> HandleImagePaste["handleImagePaste"]
    HelperFunctions --> HandleImageDrop["handleImageDrop"]
```

Sources:
- [packages/headless/src/plugins/upload-images.tsx:1-141]()
- [apps/web/components/tailwind/image-upload.ts:1-60]()

## Integrating Custom Extensions

To use your custom extensions, include them in the `extensions` array when initializing the editor:

1. Import your custom extensions:
```typescript
import { slashCommand } from './slash-command';
import { defaultExtensions } from './extensions';
```

2. Add them to the extensions array:
```typescript
const extensions = [...defaultExtensions, slashCommand];
```

3. Pass them to the editor:
```typescript
<EditorContent
  initialContent={initialContent}
  extensions={extensions}
  // other props...
/>
```

Sources:
- [apps/web/components/tailwind/advanced-editor.tsx:33-33]()
- [apps/web/components/tailwind/advanced-editor.tsx:82-101]()

## Example: Creating an Image Resizer Extension

Let's look at the `ImageResizer` extension as a complete example:

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant ImageResizer as "ImageResizer Component"
    participant Moveable as "Moveable Library"
    
    User->>Editor: Selects an image
    Editor->>ImageResizer: Triggers image resizer
    ImageResizer->>Moveable: Creates resizable handles
    User->>Moveable: Drags resize handles
    Moveable->>ImageResizer: Reports size changes
    ImageResizer->>Editor: Updates image dimensions
    User->>ImageResizer: Finishes resizing
    ImageResizer->>Editor: Commits final dimensions
    Editor->>User: Shows resized image
```

The implementation consists of a React component that uses the `Moveable` library to provide resize handles. When resizing is complete, it updates the image in the editor with the new dimensions:

```typescript
export const ImageResizer: FC = () => {
  const { editor } = useCurrentEditor();

  if (!editor?.isActive("image")) return null;

  const updateMediaSize = () => {
    // Get the selected image
    const imageInfo = document.querySelector(".ProseMirror-selectednode") as HTMLImageElement;
    if (imageInfo) {
      // Update the image dimensions in the editor
      const selection = editor.state.selection;
      const setImage = editor.commands.setImage as (options: {
        src: string;
        width: number;
        height: number;
      }) => boolean;

      setImage({
        src: imageInfo.src,
        width: Number(imageInfo.style.width.replace("px", "")),
        height: Number(imageInfo.style.height.replace("px", "")),
      });
      editor.commands.setNodeSelection(selection.from);
    }
  };

  return (
    <Moveable
      target={document.querySelector(".ProseMirror-selectednode") as HTMLDivElement}
      container={null}
      origin={false}
      edge={false}
      throttleDrag={0}
      keepRatio={true}
      resizable={true}
      throttleResize={0}
      onResize={({
        target,
        width,
        height,
        delta,
      }) => {
        if (delta[0]) target.style.width = `${width}px`;
        if (delta[1]) target.style.height = `${height}px`;
      }}
      onResizeEnd={() => {
        updateMediaSize();
      }}
      scalable={true}
      throttleScale={0}
      renderDirections={["w", "e"]}
      onScale={({
        target,
        transform,
      }) => {
        target.style.transform = transform;
      }}
    />
  );
};
```

To use the ImageResizer, include it in the editor's `slotAfter` prop:

```typescript
<EditorContent
  // other props...
  slotAfter={<ImageResizer />}
>
  // content...
</EditorContent>
```

Sources:
- [packages/headless/src/extensions/image-resizer.tsx:1-74]()
- [apps/web/components/tailwind/advanced-editor.tsx:101-101]()

## Best Practices for Custom Extensions

1. **Separate concerns**: Each extension should have a single responsibility
2. **Reuse existing extensions**: Extend built-in extensions when possible
3. **Follow Tiptap patterns**: Use Tiptap's API for consistency
4. **Test thoroughly**: Extensions can interact in complex ways
5. **Consider performance**: Extensions can impact editor performance
6. **Document configuration options**: Make your extensions configurable

## Conclusion

Custom extensions provide a powerful way to extend Novel's functionality. By understanding the extension system and following the patterns demonstrated in the codebase, you can create extensions that seamlessly integrate with the editor.

For information about setting up and installing the Novel editor, see [Setup and Installation](#5.1).

---

# Page: Styling and Customization

# Styling and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/styles/globals.css
- apps/web/styles/prosemirror.css
- packages/headless/src/components/editor-bubble-item.tsx

</details>



This page describes the styling architecture of the Novel editor and explains how to customize its appearance. The styling system leverages Tailwind CSS for utility-based styling while providing a set of CSS variables for theming and component-specific styling.

For information about extending the editor with custom functionality, see [Custom Extensions](#5.3).

## Styling Architecture

Novel uses a layered approach to styling, combining Tailwind CSS utilities with custom CSS variables and ProseMirror-specific styles.

```mermaid
flowchart TD
    subgraph "Styling Layers"
        A["Tailwind CSS Base"]
        B["CSS Variables"]
        C["ProseMirror Styles"]
        D["Component-Specific Styles"]
        
        A --> B
        B --> C
        B --> D
    end
    
    subgraph "Applied To"
        E["Editor Root"]
        F["Editor Content"]
        G["Editor Bubble"]
        H["Command Menu"]
        
        C --> E
        C --> F
        D --> G
        D --> H
    end
```

Sources: [apps/web/styles/globals.css](), [apps/web/styles/prosemirror.css]()

### CSS Variables for Theming

Novel defines a comprehensive set of CSS variables that control the color scheme, spacing, and other visual aspects of the editor. These variables support both light and dark themes by default.

```mermaid
classDiagram
    class "CSS Variables" {
        --background
        --foreground
        --card
        --card-foreground
        --popover
        --popover-foreground
        --primary
        --primary-foreground
        --secondary
        --secondary-foreground
        --muted
        --muted-foreground
        --accent
        --accent-foreground
        --destructive
        --destructive-foreground
        --border
        --input
        --ring
        --radius
    }
    
    class "Highlight Variables" {
        --novel-highlight-default
        --novel-highlight-purple
        --novel-highlight-red
        --novel-highlight-yellow
        --novel-highlight-blue
        --novel-highlight-green
        --novel-highlight-orange
        --novel-highlight-pink
        --novel-highlight-gray
    }
    
    "CSS Variables" -- "Highlight Variables" : includes
```

These CSS variables are defined in the global stylesheet and can be customized to match your application's design system.

Sources: [apps/web/styles/globals.css:5-86]()

## Tailwind CSS Integration

Novel is built with Tailwind CSS, a utility-first CSS framework. The integration allows for consistent styling across the editor components and easy customization.

### Base Configuration

The base Tailwind configuration is imported at the top of the global stylesheet:

```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

This sets up the foundation for all styling in the application, including the editor.

Sources: [apps/web/styles/globals.css:1-3]()

### Theme Extension

The theme is extended through CSS variables defined in the `:root` selector for light mode and the `.dark` selector for dark mode. These variables are referenced throughout the application to ensure consistent styling.

Example of how light/dark mode variables are defined:

```css
:root {
  --background: 0 0% 100%;
  --foreground: 222.2 84% 4.9%;
  /* More variables... */
  --novel-highlight-blue: #c1ecf9;
}

.dark {
  --background: 222.2 84% 4.9%;
  --foreground: 210 40% 98%;
  /* More variables... */
  --novel-highlight-blue: #1a3d5c;
}
```

Sources: [apps/web/styles/globals.css:5-86]()

## ProseMirror-Specific Styling

Novel is built on top of ProseMirror and Tiptap, which require specific styles to function properly. These styles are defined in a dedicated CSS file and affect the appearance of the editor content.

### Basic Editor Styling

The core ProseMirror editor container has basic styling applied:

```css
.ProseMirror {
  @apply p-12 px-8 sm:px-12;
}
```

This uses Tailwind's `@apply` directive to apply padding to the editor container.

Sources: [apps/web/styles/prosemirror.css:1-3]()

### Placeholder Text

Novel provides custom styling for placeholder text in empty editor blocks:

```css
.ProseMirror .is-editor-empty:first-child::before {
  content: attr(data-placeholder);
  float: left;
  color: hsl(var(--muted-foreground));
  pointer-events: none;
  height: 0;
}
```

This style displays placeholder text when the editor is empty, using the color defined by the `--muted-foreground` CSS variable.

Sources: [apps/web/styles/prosemirror.css:5-18]()

## Customizing Editor Elements

Novel provides custom styling for various editor elements that can be customized to match your application's design.

### Images

Images in the editor have hover and selection states styled:

```css
.ProseMirror img {
  transition: filter 0.1s ease-in-out;
  
  &:hover {
    cursor: pointer;
    filter: brightness(90%);
  }
  
  &.ProseMirror-selectednode {
    outline: 3px solid #5abbf7;
    filter: brightness(90%);
  }
}
```

Sources: [apps/web/styles/prosemirror.css:22-34]()

### Task Lists

Task lists have custom checkbox styling:

```css
ul[data-type="taskList"] li > label input[type="checkbox"] {
  -webkit-appearance: none;
  appearance: none;
  background-color: hsl(var(--background));
  margin: 0;
  cursor: pointer;
  /* More styles... */
}
```

Sources: [apps/web/styles/prosemirror.css:62-116]()

### Drag Handle

The drag handle for moving blocks has custom styling:

```css
.drag-handle {
  position: fixed;
  opacity: 1;
  transition: opacity ease-in 0.2s;
  border-radius: 0.25rem;
  /* More styles... */
}
```

Sources: [apps/web/styles/prosemirror.css:131-166]()

## Component Customization

Novel provides a component-based architecture that allows for customization of editor UI elements through React props and composition.

```mermaid
flowchart TD
    subgraph "Editor Components"
        A["EditorRoot"]
        B["EditorContent"]
        C["EditorBubble"]
        D["EditorBubbleItem"]
        
        A --> B
        A --> C
        C --> D
    end
    
    subgraph "Styling Methods"
        E["Props (className)"]
        F["CSS Variables"]
        G["Direct CSS Overrides"]
        H["Component Composition"]
        
        E --> A
        E --> B
        E --> C
        E --> D
        F --> A
        G --> B
        H --> C
    end
```

The `EditorBubbleItem` component, for example, allows you to customize the appearance and behavior of menu items in the floating toolbar:

```tsx
<EditorBubbleItem 
  asChild 
  onSelect={(editor) => editor.chain().focus().toggleBold().run()}
  className="custom-style"
>
  <button>Bold</button>
</EditorBubbleItem>
```

Sources: [packages/headless/src/components/editor-bubble-item.tsx]()

## How to Customize the Editor

Here's a practical guide for customizing the Novel editor's appearance:

### 1. Customizing Colors and Theme

To customize the editor's color scheme, modify the CSS variables in your global stylesheet:

```css
:root {
  /* Customize light theme variables */
  --primary: 222.2 47.4% 11.2%;
  --novel-highlight-blue: #d1f1fa;
}

.dark {
  /* Customize dark theme variables */
  --primary: 210 40% 98%;
  --novel-highlight-blue: #1a3d5c;
}
```

### 2. Customizing Editor Elements

To customize specific editor elements, add CSS overrides for the ProseMirror classes:

```css
/* Custom image styles */
.ProseMirror img {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* Custom link styles */
.ProseMirror a {
  color: hsl(var(--primary));
  text-decoration: underline;
}
```

### 3. Responsive Styling

Novel includes responsive styling out of the box. For example, the drag handle is hidden on smaller screens:

```css
.drag-handle {
  /* ... */
  @media screen and (max-width: 600px) {
    display: none;
    pointer-events: none;
  }
}
```

Sources: [apps/web/styles/prosemirror.css:162-165]()

## Integration with Application Styles

When integrating Novel into your application, ensure your global styles don't conflict with the editor styles. One approach is to scope your application styles to avoid affecting the editor content:

```css
/* Scope styles to your app container */
.my-app:not(.ProseMirror) {
  /* Your application styles */
}
```

Alternatively, you can customize the editor styles to match your application:

```css
/* Customize editor to match app */
.ProseMirror {
  font-family: your-app-font;
  color: your-app-text-color;
}
```

Sources: [apps/web/styles/prosemirror.css](), [apps/web/styles/globals.css]()

By following these guidelines, you can create a fully customized editor experience that integrates seamlessly with your application's design system.

---

# Page: CSS Architecture

# CSS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/styles/prosemirror.css
- prettier.config.js

</details>



## Purpose and Scope

This document describes the CSS architecture of the Novel editor, focusing on how styles are organized, applied, and customized throughout the system. It covers the styling approach for the editor's ProseMirror instance, including component-specific styles and customization options. For information about Tailwind CSS integration specifically, see [Tailwind Integration](#6.2).

## Overview of Styling Approach

Novel employs a hybrid styling approach that combines:

1. Custom CSS for ProseMirror-specific elements
2. Tailwind CSS utilities for component styling
3. CSS variables for theming and dark mode support

```mermaid
flowchart TD
    subgraph "Novel CSS Architecture"
        CustomCSS["Custom CSS"] -->|"Styles"| ProseMirror["ProseMirror Editor"]
        TailwindCSS["Tailwind CSS"] -->|"Utility Classes"| Components["UI Components"]
        CSSVars["CSS Variables"] -->|"Theme Control"| CustomCSS
        CSSVars -->|"Theme Control"| TailwindCSS
        
        ProseMirror --> EditorInstance["Editor Instance"]
        Components --> EditorInstance
    end
```

Sources: [apps/web/styles/prosemirror.css]()

## ProseMirror-Specific Styling

The core editor experience is powered by ProseMirror, which requires specific CSS targeting to style its DOM structure properly. These styles are defined in a dedicated CSS file and target ProseMirror-specific selectors.

### Key ProseMirror Selectors

The main CSS selectors used for ProseMirror styling include:

| Selector | Purpose | File Location |
|----------|---------|---------------|
| `.ProseMirror` | Main editor container | [apps/web/styles/prosemirror.css:1-3]() |
| `.ProseMirror .is-editor-empty:first-child::before` | Placeholder for empty editor | [apps/web/styles/prosemirror.css:5-11]() |
| `.ProseMirror .is-empty::before` | Placeholder for empty nodes | [apps/web/styles/prosemirror.css:12-18]() |
| `.ProseMirror img` | Image styling | [apps/web/styles/prosemirror.css:22-34]() |
| `.ProseMirror-selectednode` | Selected node styling | [apps/web/styles/prosemirror.css:124-129]() |
| `ul[data-type="taskList"]` | Task list styling | [apps/web/styles/prosemirror.css:62-116]() |

Sources: [apps/web/styles/prosemirror.css]()

## Component-Specific Styling

Different components within the editor receive specific styling to ensure correct appearance and functionality.

### Image Component Styling

Images have custom styles for handling selection, hover states, and placeholders during loading:

```mermaid
flowchart TD
    subgraph "Image Styling States"
        Image["Image Element"] -->|"Hover"| HoverState["Brightness: 90%\nCursor: pointer"]
        Image -->|"Selected"| SelectedState["Blue outline\nBrightness: 90%"]
        Image -->|"Loading"| PlaceholderState["Loading spinner\nAnimation"]
    end
```

Sources: [apps/web/styles/prosemirror.css:22-58]()

### Task List Styling

Task lists receive custom checkbox styling with proper states for checked/unchecked items:

```mermaid
flowchart TD
    subgraph "Task List Styling"
        TaskList["ul[data-type='taskList']"] --> ListItem["li"]
        ListItem --> Checkbox["input[type='checkbox']"]
        ListItem --> Text["p"]
        
        Checkbox -->|"Default"| CheckboxDefault["Border\nBackground"]
        Checkbox -->|"Hover"| CheckboxHover["Accent background"]
        Checkbox -->|"Checked"| CheckboxChecked["Checkmark\nVisible"]
        
        ListItem -->|"data-checked='true'"| TextChecked["Strikethrough\nMuted color"]
    end
```

Sources: [apps/web/styles/prosemirror.css:62-116]()

## Theming and CSS Variables

Novel uses CSS variables for theming, allowing for consistent styling across components and support for dark mode.

### Key CSS Variables

The system uses several CSS variables for theming:

| Variable | Purpose | Example Usage |
|----------|---------|---------------|
| `--muted-foreground` | Text color for placeholders | [apps/web/styles/prosemirror.css:8]() |
| `--novel-stone-200` | Border colors | [apps/web/styles/prosemirror.css:49]() |
| `--novel-stone-800` | Darker accents | [apps/web/styles/prosemirror.css:49]() |
| `--novel-highlight-blue` | Selection highlighting | [apps/web/styles/prosemirror.css:126]() |
| `--background` | Background colors | [apps/web/styles/prosemirror.css:76]() |
| `--border` | Border colors | [apps/web/styles/prosemirror.css:83]() |
| `--accent` | Accent colors | [apps/web/styles/prosemirror.css:89]() |

Sources: [apps/web/styles/prosemirror.css]()

## Dark Mode Support

Dark mode is implemented through a `.dark` class modifier that changes the appearance of specific elements:

```mermaid
flowchart TD
    subgraph "Dark Mode Implementation"
        DarkClass[".dark class"] -->|"Modifies"| DragHandle[".drag-handle"]
        DarkClass -->|"Changes"| Variables["CSS Variables"]
        Variables -->|"Affect"| Components["UI Components"]
    end
```

Sources: [apps/web/styles/prosemirror.css:168-170]()

## Responsive Design

The CSS architecture includes media queries for responsive behavior across different screen sizes:

| Breakpoint | Target | Purpose |
|------------|--------|---------|
| `max-width: 768px` | Task list label margins | Increase margins on smaller screens |
| `max-width: 600px` | Drag handle | Hide on smaller screens |
| `max-width: 480px` | YouTube videos | Limit height on very small screens |
| `max-width: 720px` | YouTube videos | Adjust height on small to medium screens |

Sources: [apps/web/styles/prosemirror.css:67-71](), [apps/web/styles/prosemirror.css:162-165](), [apps/web/styles/prosemirror.css:193-203]()

## Special Element Styling

### Drag Handle

A custom drag handle is implemented for moving elements:

```mermaid
flowchart TD
    subgraph "Drag Handle States"
        DragHandle[".drag-handle"] -->|"Default"| DefaultState["Fixed position\nBackground image"]
        DragHandle -->|"Hover"| HoverState["Background color change"]
        DragHandle -->|"Active"| ActiveState["Darker background\nCursor: grabbing"]
        DragHandle -->|".hide class"| HiddenState["Opacity: 0\nNo pointer events"]
        DragHandle -->|"Mobile"| MobileState["Display: none"]
    end
```

Sources: [apps/web/styles/prosemirror.css:131-166]()

### Embedded Content

YouTube videos and iframes receive custom styling:

```mermaid
flowchart TD
    subgraph "Embedded Content Styling"
        Iframe["iframe"] -->|"Base styling"| IframeStyle["Border\nBorder-radius\nMin dimensions"]
        YouTubeVideo["div[data-youtube-video] > iframe"] -->|"Specific styling"| YouTubeStyle["Aspect ratio\nWidth: 100%\nCursor: move"]
        SelectedNode[".ProseMirror-selectednode iframe"] -->|"Selection styling"| SelectedStyle["Yellow outline"]
        
        ResponsiveRules["Media Queries"] -->|"Adjust"| YouTubeStyle
    end
```

Sources: [apps/web/styles/prosemirror.css:172-203]()

## Key Customization Points

The CSS architecture provides several key points for customization:

1. **Editor Container**: Modify `.ProseMirror` to change overall editor appearance
2. **Placeholder Text**: Customize placeholder appearance via `.is-editor-empty::before` and `.is-empty::before`
3. **Selected Elements**: Adjust `.ProseMirror-selectednode` for selection styling
4. **Task Lists**: Customize task list appearance through `ul[data-type="taskList"]` selectors
5. **Images**: Modify image styling via `.ProseMirror img` selectors
6. **Drag Handle**: Customize drag handle with `.drag-handle` selectors
7. **Embedded Content**: Style embedded content through `iframe` and related selectors

Sources: [apps/web/styles/prosemirror.css]()

## Best Practices for CSS Modifications

When modifying the CSS architecture:

1. Preserve ProseMirror-specific selectors to maintain editor functionality
2. Use the existing CSS variable system for theming changes
3. Add responsive rules within the appropriate media queries
4. Test changes across both light and dark modes
5. Consider specificity when adding new selectors to avoid conflicts

Sources: [apps/web/styles/prosemirror.css]()

---

# Page: Tailwind Integration

# Tailwind Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/styles/prosemirror.css

</details>



This document explains how Tailwind CSS is integrated with the Novel editor system. It covers the styling architecture, component design patterns, and customization options available when using Novel with Tailwind CSS. For information about the general CSS architecture, see [CSS Architecture](#6.1).

## Purpose and Scope

Novel editor leverages Tailwind CSS to provide a highly customizable, utility-first styling approach that enables developers to create visually appealing editor interfaces with minimal custom CSS. This page documents how Tailwind is implemented within Novel, the style patterns used, and how developers can extend or customize the editor's appearance using Tailwind.

## Overview of Tailwind Integration

Tailwind CSS serves as the primary styling framework for Novel, providing utility classes that are applied to editor components for consistent styling and theming.

```mermaid
graph TD
    subgraph "Novel Editor System"
        Editor["Editor Core"]
        TW["Tailwind Integration"]
        Components["UI Components"]
    end
    
    subgraph "Styling Implementation"
        Utilities["Utility Classes"]
        CustomCSS["Custom CSS"]
        TailwindDirectives["@apply Directives"]
    end
    
    Editor --> Components
    Components --> TW
    TW --> Utilities
    TW --> TailwindDirectives
    TW --> CustomCSS
```

Sources: `apps/web/styles/prosemirror.css`

## Core Styling Implementation

Novel integrates Tailwind in two primary ways:

1. **Direct utility classes** applied to React components
2. **@apply directives** in CSS files that compose Tailwind utilities

The ProseMirror editor, which serves as the foundation of Novel, is styled using Tailwind's `@apply` directive to maintain consistent spacing and typography:

```mermaid
graph LR
    subgraph "ProseMirror Styling"
        ProseMirror["ProseMirror Editor"]
        ProseMirrorCSS["prosemirror.css"]
        TailwindConfig["Tailwind Config"]
    end
    
    subgraph "Style Application"
        ApplyDirectives["@apply Directives"]
        UtilityClasses["Direct Utility Classes"]
        CustomVariables["CSS Variables"]
    end
    
    ProseMirror --> ProseMirrorCSS
    ProseMirrorCSS --> ApplyDirectives
    TailwindConfig --> ApplyDirectives
    ProseMirror --> UtilityClasses
    ProseMirrorCSS --> CustomVariables
```

Sources: `apps/web/styles/prosemirror.css`

### ProseMirror Base Styling

The core ProseMirror editor receives Tailwind classes for basic padding and spacing:

```css
.ProseMirror {
  @apply p-12 px-8 sm:px-12;
}
```

This applies standard padding with responsive adjustments for different screen sizes, demonstrating how Tailwind's responsive utilities are leveraged in the editor.

Sources: `apps/web/styles/prosemirror.css:1-3`

### Component-Specific Styling

Novel uses a combination of Tailwind and custom CSS for specific editor components. For example, custom image styles:

```css
.ProseMirror img {
  transition: filter 0.1s ease-in-out;
  
  &:hover {
    cursor: pointer;
    filter: brightness(90%);
  }
  
  &.ProseMirror-selectednode {
    outline: 3px solid #5abbf7;
    filter: brightness(90%);
  }
}
```

While the transitions and filters are handled through custom CSS, many of the components that contain these elements use Tailwind classes for layout, spacing, and other style properties.

Sources: `apps/web/styles/prosemirror.css:22-34`

## Tailwind Theme Integration

Novel extends Tailwind's theme to include custom variables used throughout the editor interface, creating a consistent design system.

```mermaid
flowchart TD
    subgraph "Tailwind Theme Structure"
        BaseTheme["Base Tailwind Theme"]
        NovelExtensions["Novel Theme Extensions"]
        CSSVariables["CSS Custom Properties"]
    end
    
    subgraph "Application Layer"
        Components["React Components"]
        DirectUtilities["Direct Utility Classes"]
        ProseMirrorStyles["ProseMirror Styles"]
    end
    
    BaseTheme --> NovelExtensions
    NovelExtensions --> CSSVariables
    CSSVariables --> ProseMirrorStyles
    NovelExtensions --> DirectUtilities
    DirectUtilities --> Components
```

Sources: `apps/web/styles/prosemirror.css`

### CSS Variables and Tailwind

Novel combines CSS variables with Tailwind's theming system to enable easy customization. For instance, checkbox styling uses CSS variables for colors while leveraging Tailwind's utility approach for layout:

```css
ul[data-type="taskList"] li > label input[type="checkbox"] {
  /* Tailwind classes would normally handle these properties */
  background-color: hsl(var(--background));
  border: 2px solid hsl(var(--border));
  
  &:hover {
    background-color: hsl(var(--accent));
  }
}
```

This approach allows for theme switching (like dark mode) while maintaining Tailwind's utility-first methodology.

Sources: `apps/web/styles/prosemirror.css:73-110`

## Responsive Design with Tailwind

Novel implements responsive design using both Tailwind's responsive prefixes and custom media queries where more specific control is needed.

```mermaid
graph TD
    subgraph "Responsive Strategy"
        TailwindBreakpoints["Tailwind Breakpoints"]
        CustomMediaQueries["Custom Media Queries"]
    end
    
    subgraph "Implementation"
        ComponentClasses["Component Utility Classes"]
        CSSRWD["CSS Media Queries"]
    end
    
    TailwindBreakpoints --> ComponentClasses
    CustomMediaQueries --> CSSRWD
```

Examples of responsive styling include:

1. **Tailwind responsive prefixes** in the base ProseMirror styles:
   ```css
   .ProseMirror {
     @apply p-12 px-8 sm:px-12;
   }
   ```

2. **Custom media queries** for specific components:
   ```css
   @media screen and (max-width: 768px) {
     ul[data-type="taskList"] li > label {
       margin-right: 0.5rem;
     }
   }
   ```

Sources: `apps/web/styles/prosemirror.css:1-3`, `apps/web/styles/prosemirror.css:67-71`

## Dark Mode Support

Novel supports dark mode through both Tailwind's dark mode functionality and custom CSS selectors for elements that require specific styling.

```mermaid
graph TD
    subgraph "Dark Mode Implementation"
        TailwindDark["Tailwind Dark Mode"]
        CustomDarkSelectors["Custom Dark Selectors"]
    end
    
    subgraph "Affected Elements"
        UIComponents["UI Components"]
        EditorElements["Editor Elements"]
        DragHandles["Drag Handles"]
    end
    
    TailwindDark --> UIComponents
    CustomDarkSelectors --> EditorElements
    CustomDarkSelectors --> DragHandles
```

For example, the drag handle icon uses a different SVG background in dark mode:

```css
.dark .drag-handle {
  background-image: url("data:image/svg+xml,...");
}
```

Sources: `apps/web/styles/prosemirror.css:168-170`

## Component Styling Patterns

Novel follows consistent patterns for styling components with Tailwind:

1. **Base component styles** are applied directly through Tailwind utility classes
2. **Interactive states** (hover, focus, active) use either Tailwind modifiers or custom CSS
3. **Complex components** might use a mix of Tailwind utilities and custom CSS for animations or advanced effects

```mermaid
flowchart LR
    subgraph "Component Styling Pattern"
        Base["Base Styles\n(Tailwind Utilities)"]
        Interactive["Interactive States\n(Tailwind/Custom)"]
        Complex["Complex Effects\n(Custom CSS)"]
    end
    
    Base --> Interactive --> Complex
```

Sources: `apps/web/styles/prosemirror.css`

## Best Practices for Extending Tailwind in Novel

When customizing or extending Novel with Tailwind, consider these practices:

1. **Use the existing theme variables** where possible to maintain consistency
2. **Extend the Tailwind theme** rather than writing custom CSS
3. **Leverage @apply for complex, reusable patterns** rather than repeating utility classes
4. **Use Tailwind's responsive utilities** for most responsive needs

For example, to customize the base editor padding, extend the Tailwind styles rather than writing custom CSS:

```css
/* Preferred: Use Tailwind apply */
.custom-editor .ProseMirror {
  @apply p-6 px-4 sm:px-6;
}

/* Avoid: Direct CSS overrides */
.custom-editor .ProseMirror {
  padding: 1.5rem;
  padding-left: 1rem;
  padding-right: 1rem;
}
```

## Common UI Components with Tailwind

Novel's editor UI consists of several key components that leverage Tailwind:

1. **EditorRoot** - Container component with basic Tailwind styling
2. **EditorContent** - The main editor area styled with Tailwind
3. **EditorBubble** - Floating toolbar with consistent Tailwind styles
4. **EditorCommand** - Command palette styled with Tailwind utilities

These components use Tailwind for consistent spacing, typography, colors, and responsive behavior across the editor interface.

## Conclusion

Novel's integration with Tailwind CSS provides a flexible, maintainable styling system that leverages utility-first CSS while maintaining the specific needs of a rich text editor. The combination of Tailwind utilities, custom CSS where needed, and CSS variables for theming creates a robust styling architecture that developers can easily extend and customize.

By following the patterns established in Novel's codebase, developers can create consistent, visually appealing editor experiences that match their application's design system.
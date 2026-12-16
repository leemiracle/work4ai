<!-- source: DeepWiki mcp.deepwiki.com · repo steven-tey/novel · page 1 Overview · fetched 2026-11-12 -->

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


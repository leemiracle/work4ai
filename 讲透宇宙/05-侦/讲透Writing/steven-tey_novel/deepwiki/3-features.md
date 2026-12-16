<!-- source: DeepWiki mcp.deepwiki.com · repo steven-tey/novel · page 3 Features · fetched 2026-11-12 -->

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


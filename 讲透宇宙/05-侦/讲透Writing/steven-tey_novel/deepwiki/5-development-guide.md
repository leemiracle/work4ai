<!-- source: DeepWiki mcp.deepwiki.com · repo steven-tey/novel · page 5 Development Guide · fetched 2026-11-12 -->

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


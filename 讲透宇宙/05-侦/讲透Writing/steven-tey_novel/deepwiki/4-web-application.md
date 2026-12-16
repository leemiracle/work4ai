<!-- source: DeepWiki mcp.deepwiki.com · repo steven-tey/novel · page 4 Web Application · fetched 2026-11-12 -->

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


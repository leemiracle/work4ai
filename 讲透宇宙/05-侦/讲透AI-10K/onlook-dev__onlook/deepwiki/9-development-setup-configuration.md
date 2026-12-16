<!-- source: DeepWiki mcp.deepwiki.com · repo onlook-dev/onlook · page 9 Development Setup & Configuration · fetched 2026-11-19 -->

# Development Setup & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [apps/web/client/.env.example](apps/web/client/.env.example)
- [apps/web/client/package.json](apps/web/client/package.json)
- [apps/web/client/src/env.ts](apps/web/client/src/env.ts)
- [bun.lock](bun.lock)
- [docs/content/docs/self-hosting/admin-dashboard.mdx](docs/content/docs/self-hosting/admin-dashboard.mdx)
- [docs/content/docs/self-hosting/index.mdx](docs/content/docs/self-hosting/index.mdx)
- [docs/content/docs/self-hosting/meta.json](docs/content/docs/self-hosting/meta.json)
- [package.json](package.json)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/models/package.json](packages/models/package.json)
- [packages/ui/src/components/command.tsx](packages/ui/src/components/command.tsx)
- [packages/ui/src/components/form.tsx](packages/ui/src/components/form.tsx)
- [packages/ui/src/components/sidebar.tsx](packages/ui/src/components/sidebar.tsx)

</details>



This page provides comprehensive instructions for setting up a local development environment for Onlook. It covers prerequisites, installation steps, environment variable configuration, and common development workflows. For information about the overall architecture, see [Overview](#1). For deployment and self-hosting, see [Deployment & Self-Hosting](#8).

---

## Prerequisites

Before setting up Onlook locally, ensure you have the following tools installed:

### Required Software

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| **Bun** | 1.3.1 | Runtime, package manager, and bundler |
| **Node.js** | 20.x | JavaScript runtime |
| **Docker** | Latest | For running Supabase locally (optional) |
| **Git** | Latest | Version control |

The project uses Bun as its primary package manager and runtime, as specified in [package.json:55]().

### External Service Accounts

You'll need API keys from these services:

- **Supabase** - Backend infrastructure (auth, database, storage)
- **OpenRouter** - AI model access
- **CodeSandbox** - Code execution environment

**Sources:** [README.md:110-113](), [package.json:1-56]()

---

## Initial Setup

### 1. Clone the Repository

```bash
git clone https://github.com/onlook-dev/onlook.git
cd onlook
```

The repository includes a Git submodule for the admin dashboard at [.gitmodules:1-4]().

### 2. Install Dependencies

```bash
bun install
```

This command installs all dependencies for the monorepo workspace, which includes multiple applications and packages defined in [package.json:13-19]().

```mermaid
graph TB
    subgraph "Workspace Structure"
        Root["Root<br/>(package.json)"]
        Apps["apps/*"]
        Packages["packages/*"]
        Tooling["tooling/*"]
        Docs["docs"]
    end
    
    subgraph "Applications"
        WebClient["apps/web/client<br/>(@onlook/web-client)"]
        Admin["apps/admin<br/>(@onlook/admin)"]
        Backend["apps/backend<br/>(@onlook/backend)"]
    end
    
    subgraph "Core Packages"
        AI["@onlook/ai"]
        DB["@onlook/db"]
        Models["@onlook/models"]
        UI["@onlook/ui"]
    end
    
    Root --> Apps
    Root --> Packages
    Root --> Tooling
    Root --> Docs
    
    Apps --> WebClient
    Apps --> Admin
    Apps --> Backend
    
    Packages --> AI
    Packages --> DB
    Packages --> Models
    Packages --> UI
    
    WebClient --> AI
    WebClient --> DB
    WebClient --> Models
    WebClient --> UI
```

**Workspace Setup**

The monorepo uses Bun workspaces to manage dependencies across packages. Key workspace locations:

- **apps/*** - Applications (web client, admin, backend)
- **packages/*** - Shared libraries (ai, db, models, ui, etc.)
- **tooling/*** - Development tooling (eslint, prettier, typescript)
- **docs** - Documentation site

**Sources:** [package.json:13-19](), [bun.lock:1-10]()

### 3. Configure Environment Variables

Create a `.env` file in the web client directory:

```bash
cd apps/web/client
cp .env.example .env
```

Then edit `.env` with your API keys. See the [Environment Variables](#environment-variables) section below for detailed configuration.

### 4. Set Up Supabase (Local Development)

For local development, you can run Supabase locally using Docker:

```bash
# In the apps/backend directory
cd apps/backend
supabase start
```

This will output connection details including `NEXT_PUBLIC_SUPABASE_ANON_KEY` and `SUPABASE_SERVICE_ROLE_KEY` that you'll need in your `.env` file.

Alternatively, use a cloud-hosted Supabase instance from [supabase.com](https://supabase.com).

**Sources:** [README.md:110-114](), [apps/web/client/.env.example:1-7]()

### 5. Start Development Server

From the root directory:

```bash
bun dev
```

This runs the `dev` script defined in [package.json:23](), which starts the web client in development mode using Next.js with Turbopack.

The application will be available at `http://localhost:3000`.

**Sources:** [package.json:20-23](), [apps/web/client/package.json:19]()

---

## Environment Variables

The environment variable system uses `@t3-oss/env-nextjs` for validation, ensuring all required variables are present at build time. The schema is defined in [apps/web/client/src/env.ts:1-168]().

### Required Variables

These variables must be configured for basic functionality:

```mermaid
graph LR
    subgraph "Required Environment Variables"
        Supabase["Supabase<br/>NEXT_PUBLIC_SUPABASE_URL<br/>NEXT_PUBLIC_SUPABASE_ANON_KEY<br/>SUPABASE_DATABASE_URL<br/>SUPABASE_SERVICE_ROLE_KEY"]
        OpenRouter["OpenRouter<br/>OPENROUTER_API_KEY"]
        CodeSandbox["CodeSandbox<br/>CSB_API_KEY"]
    end
    
    subgraph "Core Services"
        Auth["Authentication"]
        Database["Database"]
        Storage["Storage"]
        AI["AI Chat"]
        Sandbox["Code Execution"]
    end
    
    Supabase --> Auth
    Supabase --> Database
    Supabase --> Storage
    OpenRouter --> AI
    CodeSandbox --> Sandbox
```

#### Supabase Configuration

| Variable | Purpose | Example |
|----------|---------|---------|
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase project URL | `http://127.0.0.1:54321` |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Public anonymous key | From `supabase start` output |
| `SUPABASE_DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@127.0.0.1:54322/postgres` |
| `SUPABASE_SERVICE_ROLE_KEY` | Admin service role key | From Supabase dashboard |

**Sources:** [apps/web/client/.env.example:1-7](), [apps/web/client/src/env.ts:9-13](), [apps/web/client/src/env.ts:69-72]()

#### AI Model Provider

| Variable | Purpose |
|----------|---------|
| `OPENROUTER_API_KEY` | API key from [openrouter.ai](https://openrouter.ai/settings/keys) |

The system supports multiple AI providers. OpenRouter is required, but you can optionally add:
- `ANTHROPIC_API_KEY` - Direct Anthropic access
- `OPENAI_API_KEY` - Direct OpenAI access
- `GOOGLE_AI_STUDIO_API_KEY` - Google AI Studio

**Sources:** [apps/web/client/.env.example:9-10](), [apps/web/client/src/env.ts:35-39]()

#### Code Execution

| Variable | Purpose |
|----------|---------|
| `CSB_API_KEY` | CodeSandbox API key from [codesandbox.io/t/api](https://codesandbox.io/t/api) |

**Sources:** [apps/web/client/.env.example:12-13](), [apps/web/client/src/env.ts:11]()

### Optional Variables

#### Fast Apply Models

These providers offer optimized code application when search-replace fails:

| Variable | Purpose |
|----------|---------|
| `MORPH_API_KEY` | MorphLLM fast apply model |
| `RELACE_API_KEY` | Relace fast apply model |

The system will attempt to use one or the other when available.

**Sources:** [apps/web/client/.env.example:16-20](), [apps/web/client/src/env.ts:21-23]()

#### Analytics & Monitoring

| Variable | Purpose |
|----------|---------|
| `NEXT_PUBLIC_POSTHOG_KEY` | PostHog analytics key |
| `NEXT_PUBLIC_POSTHOG_HOST` | PostHog instance URL |
| `LANGFUSE_SECRET_KEY` | LLM telemetry tracking |
| `LANGFUSE_PUBLIC_KEY` | LLM telemetry tracking |
| `LANGFUSE_BASEURL` | Langfuse instance URL |

**Sources:** [apps/web/client/.env.example:22-25](), [apps/web/client/.env.example:56-59](), [apps/web/client/src/env.ts:54-57]()

#### Hosting & Deployment

| Variable | Purpose |
|----------|---------|
| `FREESTYLE_API_KEY` | Freestyle hosting API key |
| `NEXT_PUBLIC_HOSTING_DOMAIN` | Custom hosting domain |

**Sources:** [apps/web/client/.env.example:35-37](), [apps/web/client/src/env.ts:15]()

#### Additional Integrations

| Category | Variables |
|----------|-----------|
| **Stripe** | `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` |
| **Resend** | `RESEND_API_KEY` (email invitations) |
| **Firecrawl** | `FIRECRAWL_API_KEY` (web scraping) |
| **Exa** | `EXA_API_KEY` (web search tool) |
| **GitHub** | `GITHUB_APP_ID`, `GITHUB_APP_PRIVATE_KEY`, `GITHUB_APP_SLUG` |
| **Gleap** | `NEXT_PUBLIC_GLEAP_API_KEY` (in-app feedback) |
| **n8n** | `N8N_WEBHOOK_URL`, `N8N_API_KEY` (automation) |

**Sources:** [apps/web/client/.env.example:35-87](), [apps/web/client/src/env.ts:1-168]()

### Environment Variable Validation

The environment system uses Zod schemas for type-safe validation:

```mermaid
graph TD
    EnvFile[".env File"]
    EnvTS["env.ts<br/>createEnv()"]
    
    subgraph "Validation Schema"
        ServerSchema["server: z.object({...})"]
        ClientSchema["client: z.object({...})"]
        RuntimeEnv["runtimeEnv: {...}"]
    end
    
    subgraph "Build Process"
        BuildTime["Build-time Validation"]
        RuntimeCheck["Runtime Access"]
    end
    
    EnvFile --> EnvTS
    EnvTS --> ServerSchema
    EnvTS --> ClientSchema
    EnvTS --> RuntimeEnv
    
    ServerSchema --> BuildTime
    ClientSchema --> BuildTime
    RuntimeEnv --> BuildTime
    
    BuildTime --> RuntimeCheck
```

The validation happens in [apps/web/client/src/env.ts:4-167]() using `@t3-oss/env-nextjs`. If required variables are missing or invalid, the build will fail with a clear error message.

**Sources:** [apps/web/client/src/env.ts:1-168]()

---

## Development Commands

The monorepo provides various commands for development, testing, and building.

### Main Development Commands

| Command | Description | Script Location |
|---------|-------------|-----------------|
| `bun dev` | Start web client in dev mode | [package.json:23]() |
| `bun build` | Build web client for production | [package.json:21]() |
| `bun start` | Start production server | [package.json:22]() |
| `bun test` | Run tests across all packages | [package.json:24]() |

### Application-Specific Commands

```mermaid
graph TB
    Root["Root Commands<br/>(bun --filter)"]
    
    subgraph "Web Client"
        WebDev["bun dev<br/>Next.js dev server"]
        WebBuild["bun build<br/>Production build"]
        WebTest["bun test<br/>Run tests"]
    end
    
    subgraph "Documentation"
        DocsDev["bun docs<br/>Start docs site"]
    end
    
    subgraph "Admin Dashboard"
        AdminDev["bun dev:admin<br/>Start admin app"]
    end
    
    subgraph "Backend"
        BackendStart["bun backend:start<br/>Start backend server"]
    end
    
    Root --> WebDev
    Root --> WebBuild
    Root --> WebTest
    Root --> DocsDev
    Root --> AdminDev
    Root --> BackendStart
```

#### Documentation Site

```bash
bun docs
```

Starts the documentation site at `http://localhost:3001`. The docs use Fumadocs for MDX-based documentation.

**Sources:** [package.json:25](), [docs/package.json:1-33]()

#### Admin Dashboard

```bash
bun dev:admin
```

Starts the admin dashboard for managing users, subscriptions, and deployments. See [Admin Dashboard](#8) for more details.

**Sources:** [package.json:26](), [apps/admin/package.json:10-43]()

#### Backend Services

```bash
bun backend:start
```

Starts the backend API server using Fastify and WebSocket support.

**Sources:** [package.json:27](), [apps/backend/package.json:44-54]()

### Database Commands

| Command | Description |
|---------|-------------|
| `bun db:gen` | Generate Drizzle schema types |
| `bun db:push` | Push schema changes to database |
| `bun db:seed` | Seed database with sample data |
| `bun db:migrate` | Run database migrations |
| `bun db:reset` | Reset database (caution!) |

**Sources:** [package.json:28-32]()

### Code Quality Commands

| Command | Description |
|---------|-------------|
| `bun lint` | Lint all packages |
| `bun format` | Format code with ESLint |
| `bun typecheck` | Type-check TypeScript |

**Sources:** [package.json:34-35]()

### Docker Commands

For containerized development or deployment:

```bash
bun docker:build    # Build Docker images
bun docker:up       # Start containers
bun docker:down     # Stop containers
bun docker:logs     # View container logs
bun docker:restart  # Restart with rebuild
```

**Sources:** [package.json:39-43]()

### Environment Setup Script

```bash
bun setup:env
```

Interactive CLI tool to help set up environment variables. Located in the `packages/scripts` package.

**Sources:** [package.json:38](), [packages/scripts/package.json:1-20]()

---

## Workspace Structure & Build System

### Monorepo Architecture

The codebase uses Bun workspaces for dependency management across packages:

```mermaid
graph TB
    subgraph "Build & Development Tools"
        Bun["Bun 1.3.1<br/>Runtime & Package Manager"]
        Next["Next.js 16.0.7<br/>Framework"]
        Turbo["Turbopack<br/>Dev bundler"]
    end
    
    subgraph "Workspace Packages"
        Apps["apps/*<br/>Applications"]
        Packages["packages/*<br/>Shared libraries"]
        Tooling["tooling/*<br/>Dev config"]
    end
    
    subgraph "Key Applications"
        WebClient["@onlook/web-client<br/>Main editor"]
        Admin["@onlook/admin<br/>Admin dashboard"]
        Backend["@onlook/backend<br/>API server"]
    end
    
    subgraph "Core Libraries"
        AI["@onlook/ai<br/>LLM integration"]
        DB["@onlook/db<br/>Drizzle ORM"]
        Models["@onlook/models<br/>Type definitions"]
        UI["@onlook/ui<br/>Component library"]
    end
    
    Bun --> Apps
    Bun --> Packages
    Bun --> Tooling
    
    Apps --> WebClient
    Apps --> Admin
    Apps --> Backend
    
    Packages --> AI
    Packages --> DB
    Packages --> Models
    Packages --> UI
    
    Next --> WebClient
    Turbo --> WebClient
```

**Sources:** [package.json:1-56](), [bun.lock:1-10]()

### Package Structure

Each package follows a consistent structure:

| Directory/File | Purpose |
|----------------|---------|
| `package.json` | Package metadata and scripts |
| `src/` | Source code |
| `src/index.ts` | Main export file |
| `tsconfig.json` | TypeScript configuration |
| `dist/` | Build output (if applicable) |

### Shared Packages

#### @onlook/ai

AI and LLM integration layer. Provides tools, prompts, and model providers.

**Key exports:**
- `createRootAgentStream` - Main AI agent streaming function
- Tool classes: `WriteFile`, `EditFile`, `SearchReplace`, `Terminal`, `WebSearch`

**Sources:** [packages/ai/package.json:1-48]()

#### @onlook/db

Database layer using Drizzle ORM with Supabase PostgreSQL.

**Key exports:**
- Schema definitions for users, projects, conversations, messages
- Database client configuration
- Type-safe query builders

**Sources:** [packages/db/package.json:1-322]()

#### @onlook/models

Shared TypeScript type definitions and Zod schemas.

**Key exports:**
- `TemplateNode` - Source code representation
- `LayerNode` - Runtime DOM representation
- `ChatMessage`, `MessageContext` - Chat system types
- `EditorMode`, `InsertMode` - Editor state types

**Sources:** [packages/models/package.json:1-43]()

#### @onlook/ui

Shared UI component library built with Radix UI and Tailwind CSS.

**Key components:**
- `Command` - Command palette [packages/ui/src/components/command.tsx:1-158]()
- `Sidebar` - Sidebar layout [packages/ui/src/components/sidebar.tsx:1-691]()
- `Form` - Form handling [packages/ui/src/components/form.tsx:1-153]()
- Plus: Button, Dialog, Input, Select, Toast, and 40+ other components

**Sources:** [packages/ui/package.json:1-637](), [packages/ui/src/components/command.tsx:1-158](), [packages/ui/src/components/sidebar.tsx:1-691](), [packages/ui/src/components/form.tsx:1-153]()

---

## Testing

The project uses Vitest for testing with Playwright for browser tests.

### Running Tests

```bash
# Run all tests
bun test

# Run tests for specific package
bun --filter @onlook/web-client test

# Run tests in watch mode
cd apps/web/client
bun test --watch
```

### Test Configuration

Test setup is defined in [apps/web/client/package.json:147]() with:
- **Vitest** - Test runner
- **Playwright** - Browser automation
- **@vitest/coverage-v8** - Coverage reporting

**Sources:** [apps/web/client/package.json:119-148](), [package.json:24]()

---

## Contributing Workflow

### Code Style

The project uses ESLint and Prettier for code formatting:

```bash
# Check for linting errors
bun lint

# Auto-fix formatting issues
bun format

# Type-check all code
bun typecheck
```

Configuration is shared across packages via:
- `@onlook/eslint` - ESLint config in [tooling/eslint]()
- `@onlook/prettier` - Prettier config in [tooling/prettier]()
- `@onlook/typescript` - TypeScript config in [tooling/typescript]()

**Sources:** [package.json:33-35](), [bun.lock:638-677]()

### Development Best Practices

```mermaid
graph TB
    Start["Start Development"]
    
    subgraph "Development Cycle"
        CreateBranch["Create feature branch"]
        WriteCode["Write code"]
        RunTests["Run tests"]
        Lint["Lint & format"]
        TypeCheck["Type-check"]
        Commit["Commit changes"]
    end
    
    subgraph "Quality Checks"
        LintPass{"Lint passes?"}
        TestPass{"Tests pass?"}
        TypePass{"Types valid?"}
    end
    
    PR["Create Pull Request"]
    Review["Code Review"]
    Merge["Merge to main"]
    
    Start --> CreateBranch
    CreateBranch --> WriteCode
    WriteCode --> RunTests
    RunTests --> TestPass
    TestPass -->|No| WriteCode
    TestPass -->|Yes| Lint
    Lint --> LintPass
    LintPass -->|No| WriteCode
    LintPass -->|Yes| TypeCheck
    TypeCheck --> TypePass
    TypePass -->|No| WriteCode
    TypePass -->|Yes| Commit
    Commit --> PR
    PR --> Review
    Review --> Merge
```

1. **Create a branch** from `main` for your feature/fix
2. **Make changes** following existing code patterns
3. **Run tests** to ensure nothing breaks: `bun test`
4. **Format code**: `bun format`
5. **Type-check**: `bun typecheck`
6. **Commit** with clear, descriptive messages
7. **Create PR** with description of changes

For full contribution guidelines, see [CONTRIBUTING.md](https://github.com/onlook-dev/onlook/blob/main/CONTRIBUTING.md).

**Sources:** [README.md:202-210]()

---

## Troubleshooting

### Common Issues

#### Port Already in Use

If port 3000 is already in use:

```bash
# Find and kill the process using port 3000
lsof -ti:3000 | xargs kill -9

# Or run on a different port
PORT=3001 bun dev
```

#### Supabase Connection Errors

Ensure Supabase is running and environment variables are correct:

```bash
# Check Supabase status
cd apps/backend
supabase status

# Restart Supabase
supabase stop
supabase start
```

#### Missing Dependencies

If you encounter module not found errors:

```bash
# Clean and reinstall
bun clean:workspaces
bun install
```

**Sources:** [package.json:36-37]()

#### Build Errors

For Next.js build errors:

```bash
# Clear Next.js cache
rm -rf apps/web/client/.next

# Rebuild
bun build
```

### Getting Help

- **Documentation**: [docs.onlook.com](https://docs.onlook.com)
- **Discord**: [Join the community](https://discord.gg/hERDfFZCsH)
- **GitHub Issues**: [Report bugs](https://github.com/onlook-dev/onlook/issues)
- **Email**: [contact@onlook.com](mailto:contact@onlook.com)

**Sources:** [README.md:218-228]()

---

## Summary

This page covered:

- **Prerequisites** - Required tools and service accounts
- **Initial Setup** - Step-by-step installation process
- **Environment Variables** - Comprehensive configuration guide
- **Development Commands** - All available scripts and their purposes
- **Workspace Structure** - Monorepo organization and shared packages
- **Testing** - Running and writing tests
- **Contributing** - Workflow and best practices

For architecture details, see [Overview](#1) and [Monorepo Architecture](#2). For deployment, see [Deployment & Self-Hosting](#8).

**Sources:** [README.md:1-264](), [package.json:1-56](), [apps/web/client/package.json:1-157](), [apps/web/client/.env.example:1-88](), [apps/web/client/src/env.ts:1-168]()
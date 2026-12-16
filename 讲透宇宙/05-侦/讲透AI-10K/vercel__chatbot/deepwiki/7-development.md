<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/chatbot · page 7 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitignore](.gitignore)
- [.husky/pre-commit](.husky/pre-commit)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)

</details>



This page provides an overview of the development environment, tooling, and workflows for the chatbot application. It covers the setup process, available development scripts, key development tools, and common development patterns.

For detailed information about specific development topics:
- Testing framework and test suite, see [Testing](#7.1)
- TypeScript compiler configuration, see [TypeScript Configuration](#7.2)
- Utility functions and helper libraries, see [Utility Functions and Helpers](#7.3)

---

## Development Environment Requirements

The chatbot application requires the following tools for local development:

| Tool | Purpose | Installation |
|------|---------|--------------|
| **Node.js** | JavaScript runtime | Version 20 recommended [.github/workflows/lint.yml:10-10]() |
| **pnpm** | Package manager | Version 10.32.1 [.github/workflows/lint.yml:16-16]() |
| **Vercel CLI** | Environment variable management | `npm install -g vercel` |
| **PostgreSQL** | Database (local or remote) | Neon Serverless Postgres recommended |
| **Git** | Version control | Required for cloning repository |

The application uses Next.js 15 with the App Router and TypeScript. Development is supported by a robust linting and formatting pipeline using Biome.

---

## Local Development Setup

### Initial Setup Process

**Setup Flow**

```mermaid
flowchart TD
    ["Clone repository"] --> ["Install pnpm:<br/>npm i -g pnpm"]
    ["Install pnpm:<br/>npm i -g pnpm"] --> ["Install Vercel CLI:<br/>npm i -g vercel"]
    ["Install Vercel CLI:<br/>npm i -g vercel"] --> ["Link project:<br/>vercel link"]
    ["Link project:<br/>vercel link"] --> ["Pull environment variables:<br/>vercel env pull"]
    ["Pull environment variables:<br/>vercel env pull"] --> ["Install dependencies:<br/>pnpm install"]
    ["Install dependencies:<br/>pnpm install"] --> ["Run database migration:<br/>pnpm db:migrate"]
    ["Run database migration:<br/>pnpm db:migrate"] --> ["Start dev server:<br/>pnpm dev"]
    ["Start dev server:<br/>pnpm dev"] --> ["Access at localhost:3000"]
```

The setup process creates a `.vercel` directory for project configuration and downloads environment variables into `.env.local`. The application ignores sensitive local configuration files via `.gitignore` [/.gitignore:14-21]().

### IDE Configuration

The project includes recommended VS Code settings to ensure consistent code style using **Biome**.

| Feature | Configuration |
|---------|---------------|
| **Formatter** | Biome (for JS, TS, JSON, CSS) [.vscode/settings.json:4-22]() |
| **On Save** | Fix all Biome issues and organize imports [.vscode/settings.json:31-34]() |
| **Extension** | `biomejs.biome` [.vscode/extensions.json:2-2]() |

---

## Development Scripts

### Available Commands

The following npm scripts are common in the development workflow:

| Command | Purpose | Usage |
|---------|---------|-------|
| `pnpm dev` | Start Next.js development server | Local development with hot reload |
| `pnpm build` | Build production bundle | Pre-deployment verification |
| `pnpm check` | Run Biome linting and formatting | CI/CD verification [.github/workflows/lint.yml:25-25]() |
| `pnpm db:migrate` | Apply database migrations | Schema updates |
| `pnpm test:e2e` | Run Playwright E2E tests | Full test suite execution |

### CI/CD Pipeline

The project uses GitHub Actions to ensure code quality. The `lint.yml` workflow runs on every push to verify dependencies and execute the `pnpm check` command using Node.js 20 and pnpm 10. Husky is also configured to run `lint-staged` via `corepack pnpm` before commits [.husky/pre-commit:1-1]().

**Sources:** [.github/workflows/lint.yml:1-26](), [.husky/pre-commit:1-1]()

---

## Development Tools and Configuration

### Biome Tooling

The project uses **Biome** for linting and formatting, replacing Prettier and ESLint for faster performance. 

- **Formatting:** Configured as the default formatter for JavaScript, TypeScript, JSON, and CSS in VS Code [.vscode/settings.json:3-23]().
- **Integration:** VS Code is configured to use Biome as the default formatter for nearly all file types, including Markdown and YAML [.vscode/settings.json:44-52]().
- **Git Hooks:** A pre-commit hook ensures that only linted code is committed [.husky/pre-commit:1-1]().

### TypeScript Integration

The project uses TypeScript to ensure type safety across the stack.
- **Path Aliasing:** Use `@/*` to refer to the root directory.
- **Strict Mode:** Enabled to prevent common runtime errors.
- **Path Resolution:** Configured to use the local `node_modules/typescript/lib` for consistency [.vscode/settings.json:27-27]().

---

## Development Workflow

### Tooling and Logic Space Mapping

This diagram bridges the gap between development tools and the code entities they manage.

```mermaid
graph TD
    subgraph "Development Space"
        VSCode[".vscode/settings.json"]
        Husky[".husky/pre-commit"]
        GH["lint.yml workflow"]
    end

    subgraph "Code Entity Space"
        Utils["lib/utils.ts"]
        Components["components/"]
        Hooks["hooks/"]
        Styles["globals.css"]
    end

    VSCode -- "Triggers Formatter" --> Biome["Biome Formatter"]
    Husky -- "Executes" --> LS["lint-staged"]
    LS -- "Validates" --> Utils
    Biome -- "Lints & Formats" --> Utils
    Biome -- "Lints & Formats" --> Components
    Biome -- "Lints & Formats" --> Hooks
    GH -- "Validates pnpm check" --> Biome
    VSCode -- "Applies Styles to" --> Styles
```

**Sources:** [.vscode/settings.json:1-53](), [.github/workflows/lint.yml:1-26](), [.husky/pre-commit:1-1]()

### Project Infrastructure Mapping

```mermaid
graph LR
    subgraph "Configuration Files"
        ENV[".env.local"]
        GIT[".gitignore"]
        TS["tsconfig.json"]
    end

    subgraph "System Targets"
        DB["PostgreSQL / Drizzle"]
        Vercel["Vercel Deployment"]
        Runtime["Next.js Node.js 20"]
    end

    ENV -- "Ignored by" --> GIT
    TS -- "Configures" --> Runtime
    ENV -- "Provides Secrets for" --> DB
    ENV -- "Pulled from" --> Vercel
```

**Sources:** [.gitignore:1-27](), [.github/workflows/lint.yml:10-10]()

---


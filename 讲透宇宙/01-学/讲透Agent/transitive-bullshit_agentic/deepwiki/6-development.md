<!-- source: DeepWiki mcp.deepwiki.com · repo transitive-bullshit/agentic · page 6 Development · fetched 2026-11-13 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [apps/e2e/.env.example](apps/e2e/.env.example)
- [apps/e2e/bin/seed-db.ts](apps/e2e/bin/seed-db.ts)
- [apps/e2e/src/env.ts](apps/e2e/src/env.ts)
- [apps/e2e/tsconfig.json](apps/e2e/tsconfig.json)
- [apps/gateway/src/lib/update-origin-request.ts](apps/gateway/src/lib/update-origin-request.ts)
- [apps/web/package.json](apps/web/package.json)
- [eslint.config.js](eslint.config.js)
- [package.json](package.json)
- [packages/cli/src/lib/utils.ts](packages/cli/src/lib/utils.ts)
- [packages/json-schema/src/coercion.ts](packages/json-schema/src/coercion.ts)
- [packages/json-schema/src/validate.ts](packages/json-schema/src/validate.ts)
- [packages/json-schema/src/validator.ts](packages/json-schema/src/validator.ts)
- [packages/json-schema/test/coercion.test.ts](packages/json-schema/test/coercion.test.ts)
- [packages/json-schema/test/index.test.ts](packages/json-schema/test/index.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [stdlib/core/src/message.ts](stdlib/core/src/message.ts)

</details>



This page provides information for contributors and developers working on the Agentic platform itself. It covers the repository structure, development workflow, build system, and essential tools needed to contribute to the codebase.

For information about using the Agentic CLI to publish tools, see [Publishing Tools](#4). For deploying and consuming tools in the marketplace, see [Consuming Tools](#5).

## Repository Architecture

The Agentic repository is structured as a monorepo containing two major systems: the legacy standard library and the new marketplace platform.

### Monorepo Structure

```mermaid
graph TB
    subgraph "Root Directory"
        PackageJson["package.json<br/>Main workspace config"]
        PnpmWorkspace["pnpm-workspace.yaml<br/>Workspace definitions"]
        TurboJson["turbo.json<br/>Build orchestration"]
    end
    
    subgraph "Application Layer"
        WebApp["apps/web/<br/>Next.js Frontend"]
        APIApp["apps/api/<br/>Hono Backend API"]
        GatewayApp["apps/gateway/<br/>Cloudflare Workers Gateway"]
        E2EApp["apps/e2e/<br/>End-to-end tests"]
    end
    
    subgraph "Platform Packages"
        PlatformCore["packages/platform-core/<br/>Core utilities"]
        PlatformTypes["packages/types/<br/>TypeScript definitions"]  
        PlatformValidators["packages/validators/<br/>Zod schemas"]
        APIClient["packages/api-client/<br/>HTTP client"]
        CLI["packages/cli/<br/>agentic command"]
    end
    
    subgraph "Standard Library (Legacy)"
        StdlibCore["stdlib/core/<br/>Core abstractions"]
        StdlibPackages["stdlib/*/<br/>40+ tool packages"]
        StdlibMain["stdlib/stdlib/<br/>Main export package"]
    end
    
    subgraph "Supporting"
        Docs["docs/<br/>Mint.dev documentation"]
        Fixtures["fixtures/<br/>Test fixtures"]
        Examples["examples/<br/>Usage examples"]
    end
    
    PackageJson --> PnpmWorkspace
    PnpmWorkspace --> WebApp
    PnpmWorkspace --> APIApp
    PnpmWorkspace --> GatewayApp
    PnpmWorkspace --> PlatformCore
    PnpmWorkspace --> StdlibCore
```

Sources: [pnpm-workspace.yaml:1-10](), [package.json:1-67]()

### Development Toolchain

```mermaid
graph LR
    subgraph "Package Management"
        PNPM["pnpm@10.13.1<br/>Package manager"]
        Catalog["pnpm catalog<br/>Centralized dependencies"]
    end
    
    subgraph "Build System"
        Turbo["turbo@2.5.5<br/>Build orchestration"]
        TSUp["tsup@8.5.0<br/>TypeScript bundling"]
        TSC["tsc@5.8.3<br/>Type checking"]
    end
    
    subgraph "Code Quality"
        ESLint["eslint@9.31.0<br/>Linting"]
        Prettier["prettier@3.6.2<br/>Formatting"]
        LintStaged["lint-staged@16.1.2<br/>Pre-commit hooks"]
    end
    
    subgraph "Testing"
        Vitest["vitest@3.2.4<br/>Unit testing"]
        E2ETests["apps/e2e<br/>Integration tests"]
    end
    
    PNPM --> Catalog
    Turbo --> TSUp
    Turbo --> TSC
    ESLint --> Prettier
    LintStaged --> ESLint
```

Sources: [package.json:34-56](), [pnpm-lock.yaml:456-458]()

## Development Workflow

### Core Development Commands

The repository uses `pnpm` with Turborepo for efficient development workflows:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `pnpm dev` | Start development servers | `turbo dev --continue --filter=!./examples/**/*` |
| `pnpm build` | Build all packages | `turbo build --filter=!web --concurrency=32` |
| `pnpm test` | Run all tests | `turbo test --concurrency=32` |
| `pnpm test:typecheck` | Type checking | `turbo test:typecheck --concurrency=32` |
| `pnpm clean` | Clean build artifacts | `turbo clean` |

Sources: [package.json:15-32]()

### Code Quality Pipeline

```mermaid
graph TD
    subgraph "Pre-commit Hooks"
        GitHook["simple-git-hooks<br/>Git integration"]
        LintStaged["lint-staged<br/>Staged file processing"]
    end
    
    subgraph "Code Processing"
        PrettierCheck["prettier --write<br/>Format code"]
        ESLintFix["eslint --cache --fix<br/>Lint and fix"]
    end
    
    subgraph "CI Pipeline"
        TypeCheck["tsc --noEmit<br/>Type validation"]
        TestRun["vitest run<br/>Unit tests"]
        BuildCheck["turbo build<br/>Build validation"]
    end
    
    GitHook --> LintStaged
    LintStaged --> PrettierCheck
    LintStaged --> ESLintFix
    PrettierCheck --> TypeCheck
    ESLintFix --> TestRun
    TypeCheck --> BuildCheck
```

Sources: [package.json:58-66](), [eslint.config.js:1-55]()

### ESLint Configuration Structure

The ESLint configuration uses different rules for different parts of the codebase:

```mermaid
graph TB
    subgraph "Base Configuration"
        BaseConfig["@fisch0920/config/eslint<br/>Shared ESLint base"]
        DrizzlePlugin["eslint-plugin-drizzle<br/>Database linting"]
    end
    
    subgraph "File-specific Rules"
        GeneralFiles["**/*.ts, **/*.tsx<br/>no-console: error"]
        CLIFiles["packages/cli/src/**/*.ts<br/>no-console: off"]
        TestFiles["**/*.test.ts<br/>no-process-env: off"]
        WebFiles["apps/web/src/**/*<br/>no-console: off"]
        APIFiles["apps/api/src/**/*.ts<br/>drizzle rules enabled"]
    end
    
    subgraph "Ignored Patterns"
        IgnoreOut["**/out/**<br/>Build outputs"]
        IgnoreWrangler["**/.wrangler/**<br/>Cloudflare artifacts"]
        IgnoreGenerated["**/*.gen.ts<br/>Generated files"]
    end
    
    BaseConfig --> GeneralFiles
    BaseConfig --> CLIFiles
    DrizzlePlugin --> APIFiles
    GeneralFiles --> IgnoreOut
```

Sources: [eslint.config.js:4-54]()

## Package Management System

### Workspace Dependencies

The monorepo uses pnpm workspaces with a centralized catalog system for dependency management:

```mermaid
graph LR
    subgraph "Dependency Management"
        Catalog["pnpm catalog<br/>Central version definitions"]
        Workspaces["pnpm-workspace.yaml<br/>Package locations"]
    end
    
    subgraph "Workspace Types"
        Apps["apps/*<br/>Application workspaces"]
        Packages["packages/*<br/>Library packages"]
        Stdlib["stdlib/*<br/>Tool packages"]
        Examples["examples/**/*<br/>Example projects"]
    end
    
    subgraph "Version Control"
        LockFile["pnpm-lock.yaml<br/>Dependency lock"]
        CatalogVersions["@ai-sdk/openai: ^1.3.23<br/>hono: ^4.8.4<br/>zod: ^3.25.67"]
    end
    
    Catalog --> CatalogVersions
    Workspaces --> Apps
    Workspaces --> Packages
    LockFile --> Catalog
```

Sources: [pnpm-workspace.yaml:11-189](), [pnpm-lock.yaml:7-488]()

### Key Development Dependencies

Critical development tools and their versions:

| Tool | Version | Purpose |
|------|---------|---------|
| `typescript` | `^5.8.3` | Type system |
| `turbo` | `^2.5.5` | Build orchestration |
| `vitest` | `^3.2.4` | Testing framework |
| `eslint` | `^9.31.0` | Code linting |
| `prettier` | `^3.6.2` | Code formatting |
| `tsup` | `^8.5.0` | TypeScript bundling |

Sources: [pnpm-workspace.yaml:178-183]()

## Environment Configuration

### Development Environment Setup

Each application has its own environment configuration pattern:

```mermaid
graph TB
    subgraph "API Environment"
        APIEnv[".env<br/>Database, Auth, Stripe"]
        APIExample[".env.example<br/>Template file"]
    end
    
    subgraph "Gateway Environment"  
        GatewayWrangler["wrangler.toml<br/>Cloudflare configuration"]
        GatewaySecrets["wrangler secret<br/>Runtime secrets"]
    end
    
    subgraph "E2E Environment"
        E2EEnv["apps/e2e/.env<br/>Test credentials"]
        E2ESchema["envSchema<br/>Zod validation"]
    end
    
    subgraph "Web Environment"
        WebEnv[".env.local<br/>Next.js environment"]
        WebPublic["NEXT_PUBLIC_*<br/>Client-side vars"]
    end
    
    APIExample --> APIEnv
    E2ESchema --> E2EEnv
    GatewayWrangler --> GatewaySecrets
```

Sources: [apps/e2e/.env.example:1-19](), [apps/e2e/src/env.ts:10-36]()

### E2E Test Environment Schema

The E2E testing environment uses Zod schemas for validation:

```typescript
// Environment variables required for E2E testing
const envSchema = z.object({
  ENVIRONMENT: z.enum(['development', 'test', 'production']).default('development'),
  AGENTIC_API_BASE_URL: z.string().url().optional(),
  AGENTIC_DEV_EMAIL: z.string().email(),
  AGENTIC_DEV_PASSWORD: z.string().nonempty(),
  AGENTIC_DEV_ACCESS_TOKEN: z.string().nonempty(),
  AGENTIC_GATEWAY_BASE_URL: z.string().url().optional().default('http://localhost:8787')
})
```

Sources: [apps/e2e/src/env.ts:10-29]()

## Testing Infrastructure

### Test Database Seeding

The E2E test setup includes automated database seeding with fixtures:

```mermaid
graph TD
    subgraph "Test Data Setup"
        SeedScript["bin/seed-db.ts<br/>Database seeding script"]
        DevUser["Create 'dev' user<br/>Test fixtures deployment"]
        AgenticUser["Create 'agentic' user<br/>Example projects deployment"]
    end
    
    subgraph "Fixture Management"
        DevFixtures["src/dev-fixtures<br/>Test fixture definitions"]
        Examples["src/agentic-examples<br/>Example project definitions"]
        DeployProjects["deployProjects()<br/>Deployment automation"]
    end
    
    subgraph "API Integration"
        APIClient["AgenticApiClient<br/>HTTP client instance"]
        SignUp["signUpWithPassword()<br/>User registration"]
        Deploy["Deploy and publish<br/>Automated workflow"]
    end
    
    SeedScript --> DevUser
    SeedScript --> AgenticUser
    DevUser --> DevFixtures
    AgenticUser --> Examples
    DeployProjects --> Deploy
    APIClient --> SignUp
```

Sources: [apps/e2e/bin/seed-db.ts:1-69]()

## Build System Architecture

### Turborepo Configuration

The build system uses Turborepo for efficient task orchestration across the monorepo:

```mermaid
graph LR
    subgraph "Build Targets"
        BuildFilter["--filter=!web<br/>Exclude web app"]
        Concurrency["--concurrency=32<br/>Parallel execution"]
    end
    
    subgraph "Development Targets"
        DevFilter["--filter=!./examples/**/*<br/>Exclude examples"]
        ContinueFlag["--continue<br/>Keep running on errors"]
    end
    
    subgraph "Test Targets"
        TestTypecheck["test:typecheck<br/>TypeScript validation"]
        TestUnit["test:unit<br/>Unit test execution"]
        TestLint["test:lint<br/>ESLint validation"]
    end
    
    BuildFilter --> Concurrency
    DevFilter --> ContinueFlag
    TestTypecheck --> TestUnit
```

Sources: [package.json:16-26]()

This development setup provides a robust foundation for contributing to the Agentic platform, with automated quality checks, comprehensive testing, and efficient build processes across the entire monorepo.

---


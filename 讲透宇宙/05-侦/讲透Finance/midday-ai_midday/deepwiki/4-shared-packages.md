<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · page 4 Shared Packages · fetched 2026-11-12 -->

# Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/package.json](apps/api/package.json)
- [apps/dashboard/package.json](apps/dashboard/package.json)
- [apps/website/package.json](apps/website/package.json)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/email/package.json](packages/email/package.json)
- [packages/events/package.json](packages/events/package.json)
- [packages/jobs/package.json](packages/jobs/package.json)
- [packages/location/package.json](packages/location/package.json)
- [packages/supabase/package.json](packages/supabase/package.json)
- [packages/ui/package.json](packages/ui/package.json)

</details>



Shared packages are reusable TypeScript modules located in the `packages/` directory that provide core functionality to the five main applications (Dashboard, Website, API, Worker, Desktop). These packages encapsulate domain logic, UI components, data access, and infrastructure utilities, enabling code reuse across the monorepo while maintaining clear separation of concerns. The packages are organized using Bun workspaces and TurboRepo for efficient build orchestration.

For information about individual package implementations, see the sub-pages: [UI Component Library](#4.1), [Documents Package](#4.2), [Email Templates and Localization](#4.3), [Supabase Package](#4.4), [Jobs Package](#4.5), [Invoice Package](#4.6), and [Additional Packages](#4.7).

## Workspace Structure and Organization

The monorepo uses Bun workspaces to manage 25+ shared packages, with workspace definitions in [package.json:4-7]() specifying `packages/*` and `apps/*` as workspace roots. Each package has its own `package.json` with a scoped name following the pattern `@midday/<name>` and uses the `workspace:*` protocol for internal dependencies.

### System to Code Entity Mapping: Monorepo Orchestration

The following diagram bridges the high-level system concepts to the specific configuration files that define the monorepo structure.

```mermaid
graph TB
    subgraph "Monorepo Orchestration (Natural Language)"
        Workspace["Workspace Management"]
        Pipeline["Build Pipeline"]
        Deps["Dependency Catalog"]
    end

    subgraph "Code Entities (packages/ & apps/)"
        RootConfig["package.json"]
        TurboConfig["turbo.json"]
        BunLock["bun.lock"]
    end

    Workspace -- "defines" --> RootConfig
    Pipeline -- "configures" --> TurboConfig
    Deps -- "locks versions" --> BunLock

    RootConfig -- "references" --> P1["packages/ui"]
    RootConfig -- "references" --> P2["packages/supabase"]
    RootConfig -- "references" --> A1["apps/dashboard"]
```

**Sources:** [package.json:1-69](), [apps/dashboard/package.json:1-103](), [apps/website/package.json:1-41](), [apps/api/package.json:1-79]()

## Package Categories and Purposes

The shared packages are organized into three functional categories based on their primary responsibilities:

| Category | Packages | Purpose |
|----------|----------|---------|
| **UI & Components** | `@midday/ui`, `@midday/email`, `@midday/invoice`, `@midday/documents` | Reusable UI components, email templates, PDF generation, document parsing |
| **Data & Logic** | `@midday/db`, `@midday/supabase`, `@midday/trpc`, `@midday/banking`, `@midday/accounting`, `@midday/categories`, `@midday/customers`, `@midday/inbox`, `@midday/insights` | Database access, authentication, API clients, domain logic |
| **Infrastructure** | `@midday/cache`, `@midday/events`, `@midday/logger`, `@midday/encryption`, `@midday/utils`, `@midday/location`, `@midday/plans`, `@midday/health`, `@midday/import`, `@midday/job-client`, `@midday/notifications`, `@midday/app-store`, `@midday/desktop-client`, `@midday/mcp-apps`, `@midday/connectors` | Caching, analytics, logging, security, utilities, monitoring, AI connectors |

**Sources:** [apps/dashboard/package.json:16-91](), [apps/api/package.json:17-73](), [bun.lock:1-204]()

## Package Dependency Graph

The following diagram shows the dependency relationships between core packages. Foundation packages like `@midday/logger` and `@midday/utils` are consumed by many other packages, while domain packages like `@midday/banking` and `@midday/accounting` depend on data access layers.

```mermaid
graph TD
    subgraph "Foundation Layer"
        Logger["@midday/logger"]
        Utils["@midday/utils"]
        Encryption["@midday/encryption"]
        Plans["@midday/plans"]
        Location["@midday/location"]
    end
    
    subgraph "Data Access Layer"
        Supabase["@midday/supabase"]
        Cache["@midday/cache"]
        TRPC["@midday/trpc"]
    end
    
    subgraph "Domain Logic Layer"
        Banking["@midday/banking"]
        Categories["@midday/categories"]
        Accounting["@midday/accounting"]
        Documents["@midday/documents"]
        Inbox["@midday/inbox"]
    end
    
    subgraph "Presentation Layer"
        UI["@midday/ui"]
        Email["@midday/email"]
        Invoice["@midday/invoice"]
    end
    
    subgraph "Job Layer"
        Jobs["@midday/jobs"]
        Notifications["@midday/notifications"]
    end
    
    Banking --> Cache
    Banking --> Location
    Banking --> Logger
    
    Categories --> Logger
    Accounting --> Encryption
    Documents --> Utils
    
    Inbox --> Supabase
    Inbox --> Utils
    
    Cache --> Logger
    Supabase --> Banking
    
    UI --> Plans
    UI --> Utils
    
    Email --> UI
    Email --> Utils
    
    Invoice --> UI
    Invoice --> Utils
    
    Jobs --> Email
    Jobs --> Encryption
    Jobs --> Notifications
    Jobs --> Supabase
    
    Notifications --> Email
    Notifications --> Inbox
```

**Sources:** [packages/ui/package.json:104-105](), [packages/supabase/package.json:12-21](), [packages/jobs/package.json:16-34](), [packages/email/package.json:21-30]()

## Application Package Consumption

Applications consume packages differently based on their runtime environment and responsibilities. The Dashboard consumes the most packages as the primary user interface.

### System to Code Entity Mapping: Application Dependencies

This diagram maps application services to the internal workspace packages they depend on, as defined in their respective `package.json` files.

```mermaid
graph LR
    subgraph "Applications"
        Dash["@midday/dashboard"]
        API["@midday/api"]
        Web["@midday/website"]
    end

    subgraph "Workspace Packages"
        UI["@midday/ui"]
        Sup["@midday/supabase"]
        Inv["@midday/invoice"]
        Doc["@midday/documents"]
        Jobs["@midday/jobs"]
    end

    Dash -- "imports" --> UI
    Dash -- "imports" --> Sup
    Dash -- "imports" --> Inv
    Dash -- "imports" --> Doc

    API -- "imports" --> Jobs
    API -- "imports" --> Sup

    Web -- "imports" --> UI
```

**Sources:** [apps/dashboard/package.json:25-39](), [apps/website/package.json:16-18](), [apps/api/package.json:27-52]()

## Package Exports and Entry Points

Packages define explicit export maps in their `package.json` files to control which modules can be imported by consumers. This pattern enforces package boundaries.

### Example: @midday/supabase Exports

The `@midday/supabase` package provides separate entry points for different runtime environments, such as server, client, and job-specific clients [packages/supabase/package.json:25-37]().

```typescript
// From packages/supabase/package.json exports
{
  "./server": "./src/client/server.ts",      // Server-side client
  "./client": "./src/client/client.ts",      // Browser-side client
  "./middleware": "./src/client/middleware.ts", // Next.js middleware
  "./queries": "./src/queries/index.ts",     // Server-side queries
  "./types": "./src/types/index.ts"          // TypeScript types
}
```

**Sources:** [packages/supabase/package.json:25-37]()

### Example: @midday/ui Exports

The UI package exports individual components to enable tree-shaking and organized imports [packages/ui/package.json:18-102]().

```typescript
// Sample exports from packages/ui/package.json
{
  "./button": "./src/components/button.tsx",
  "./dialog": "./src/components/dialog.tsx",
  "./table": "./src/components/table.tsx",
  "./chart": "./src/components/chart.tsx",
  "./icons": "./src/components/icons.tsx"
}
```

**Sources:** [packages/ui/package.json:18-102]()

## Catalog Dependencies

The root `package.json` defines a `catalog` section that centralizes dependency versions across the monorepo [package.json:29-57](). This ensures consistent versions of shared dependencies like React, TypeScript, and AI SDKs.

```json
// From package.json catalog section
{
  "catalog": {
    "@ai-sdk/openai": "3.0.48",
    "ai": "6.0.141",
    "date-fns": "^4.1.0",
    "react": "19.2.4",
    "typescript": "^6.0.2",
    "zod": "^4.3.6"
  }
}
```

Packages reference catalog entries using `"dependency": "catalog:"` syntax in their `package.json` files [apps/dashboard/package.json:17-19]().

**Sources:** [package.json:29-57](), [apps/dashboard/package.json:17-19]()

## Package Development Scripts

Each package defines standard scripts for development and maintenance:

| Script | Purpose | Example Command |
|--------|---------|-----------------|
| `clean` | Remove build artifacts | `rm -rf .turbo node_modules` |
| `lint` | Check code quality | `biome check .` |
| `typecheck` | Validate types | `tsc --noEmit` |
| `db:generate` | Generate DB types | `supabase gen types ...` |

**Sources:** [packages/ui/package.json:11-16](), [packages/supabase/package.json:5-10](), [packages/jobs/package.json:5-12]()

## Key Package Overview

### @midday/ui
Contains 60+ reusable React components built on Radix UI primitives. Exports Tailwind CSS configuration and global styles. See [UI Component Library](#4.1) for details.

### @midday/documents
Handles document parsing and AI-powered data extraction. Includes utilities for PDF and Office files. See [Documents Package](#4.2) for details.

### @midday/email
Provides React Email templates for transactional emails with internationalization support. See [Email Templates and Localization](#4.3) for details.

### @midday/supabase
Wraps the Supabase client with type-safe query builders and authentication helpers. See [Supabase Package](#4.4) for details.

### @midday/jobs
Defines Trigger.dev job schemas and implementations for background tasks. See [Jobs Package](#4.5) for details.

### @midday/invoice
Generates invoice PDFs and HTML using React PDF renderer. See [Invoice Package](#4.6) for details.

### @midday/location
Exports static data files for countries, currencies, and timezones [packages/location/package.json:13-20]().

### @midday/events
Wraps OpenPanel analytics for tracking user events across the platform [packages/events/package.json:19-23]().

## Private Package Scope

All shared packages are marked as `"private": true` in their `package.json` files, indicating they are not published to public registries and are only used within the monorepo.

**Sources:** [packages/ui/package.json:4](), [packages/supabase/package.json:4](), [packages/email/package.json:4](), [packages/jobs/package.json:4]()

---


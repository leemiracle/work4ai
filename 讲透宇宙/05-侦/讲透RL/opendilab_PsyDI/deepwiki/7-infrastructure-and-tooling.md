<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PsyDI · page 7 Infrastructure and Tooling · fetched 2026-12-07 -->

# Infrastructure and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/viktor.png](assets/viktor.png)
- [lib/utils.ts](lib/utils.ts)
- [next.config.js](next.config.js)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The PsyDI project utilizes a modern web stack centered around **Next.js 13.5** and **TypeScript**, supported by a robust set of build tools and shared utilities. The infrastructure is designed to handle multimodal AI interactions, real-time streaming, and persistent session management while maintaining a clean, maintainable codebase.

### Build System and Environment

The project uses `pnpm` as its package manager [package.json:79]() and relies on a suite of scripts for development, quality assurance, and production deployment. The build pipeline integrates TypeScript for static type checking, ESLint for code quality, and Prettier for consistent formatting.

| Tool | Purpose | Key Config File |
| :--- | :--- | :--- |
| **Next.js** | React framework for SSR and API routes | `next.config.js` |
| **Tailwind CSS** | Utility-first CSS framework | `tailwind.config.js` |
| **TypeScript** | Static typing | `tsconfig.json` |
| **PostCSS** | CSS transformation (Autoprefixer) | `postcss.config.js` |

For details on the build pipeline and environment variables, see [Project Configuration and Build](#7.1).

### Infrastructure Architecture

The following diagram illustrates how the build tools and infrastructure components bridge the gap between source code and the runtime environment.

**Infrastructure to Runtime Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        PC["package.json"]
        NC["next.config.js"]
        LU["lib/utils.ts"]
        LT["lib/types.ts"]
    end

    subgraph "Natural Language Space"
        DEV["Development Server"]
        PROD["Production Build"]
        UTIL["Shared Utilities"]
        INT["External Integrations"]
    end

    PC -- "pnpm dev" --> DEV
    PC -- "pnpm build" --> PROD
    NC -- "Configures i18n/Images" --> PROD
    LU -- "Provides cn(), nanoid()" --> UTIL
    LT -- "Defines Chat/Message Types" --> UTIL
    PROD -- "Deploys to Vercel" --> INT
```
Sources: [package.json:5-15](), [next.config.js:1-23](), [lib/utils.ts:1-12]()

### Shared Utilities and Hooks

The `lib/` directory contains the core logic for shared operations used across both client and server components. These utilities standardize data fetching, string manipulation, and UI-related logic.

*   **`cn`**: A utility combining `clsx` and `tailwind-merge` to handle conditional CSS classes [lib/utils.ts:5-7]().
*   **`nanoid`**: Generates unique 7-character identifiers for sessions and messages [lib/utils.ts:9-12]().
*   **`fetcher`**: A standardized wrapper around the Fetch API for consistent error handling [lib/utils.ts:14-34]().
*   **Custom Hooks**: React hooks located in `hooks/` manage specific behaviors like scroll positioning (`use-at-bottom`), clipboard interactions (`use-copy-to-clipboard`), and local storage persistence.

For details on these utilities and the full list of custom hooks, see [Shared Utilities and Hooks](#7.2).

### Dependency Landscape

PsyDI integrates several high-level libraries to support its AI-driven personality assessment features.

**Core Dependency Relationships**
```mermaid
graph LR
    subgraph "UI & Styling"
        RADIX["@radix-ui"]
        MUI["@mui/material"]
        TW["tailwindcss"]
    end

    subgraph "AI & Data"
        AI["ai (Vercel SDK)"]
        ECH["echarts"]
        VKV["@vercel/kv"]
    end

    subgraph "Framework Core"
        NEXT["Next.js 13.5"]
        REACT["React 18.2"]
    end

    NEXT --> AI
    NEXT --> VKV
    REACT --> RADIX
    REACT --> MUI
    REACT --> ECH
    NEXT --> TW
```
Sources: [package.json:16-58](), [pnpm-lock.yaml:7-134]()

### Child Pages

*   **[Project Configuration and Build](#7.1)**: Detailed documentation of `package.json` scripts, Next.js configuration (including `i18n` and `serverActions`), and the CSS/Linting toolchain [next.config.js:1-23]().
*   **[Shared Utilities and Hooks](#7.2)**: Comprehensive guide to `lib/utils.ts`, `lib/types.ts`, and the library of custom React hooks used for UI state management.

Sources: [package.json:1-80](), [next.config.js:1-23](), [lib/utils.ts:1-44]()

---


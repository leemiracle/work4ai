<!-- source: DeepWiki mcp.deepwiki.com · repo zaidmukaddam/scira · page 2 Project Setup & Configuration · fetched 2026-11-19 -->

# Project Setup & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/globals.css](app/globals.css)
- [app/layout.tsx](app/layout.tsx)
- [next.config.ts](next.config.ts)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides an overview of the development environment setup, package management system, and configuration structure for the Scira AI search engine. It covers the tools and files required to initialize and configure a local development environment.

For detailed information about specific configuration aspects, see:
- [Dependencies & Package Management](#2.1) — Document the 200+ dependencies, their purposes, and how they integrate with Next.js, AI SDKs, UI libraries, and external services.
- [Environment Variables & Configuration](#2.2) — Explain the environment variable system using @t3-oss/env-nextjs, including server-side and client-side variables, validation schemas, and API key management.
- [Next.js Configuration & Build Setup](#2.3) — Detail the Next.js configuration including compiler options, Turbopack settings, Webpack customizations, image optimization, and HTTP headers.
- [Root Layout & Global Styling](#2.4) — Describe the root layout component, global CSS imports, font configuration, metadata setup, provider hierarchy, and the multi-theme design system.

## Project Overview

Scira is built on **Next.js 16.2.1-canary.2** using **React 19** and **TypeScript**. The project employs a modern stack optimized for AI streaming, high-performance rendering, and extensive tool integration.

**Sources:** [package.json:153-162]()

## Package Management

The project uses `npm` or `pnpm` as its package manager, as defined in the `package.json`. It manages a complex tree of over 200 dependencies across AI, UI, and infrastructure layers.

### Natural Language to Code Entity Mapping: Setup
```mermaid
graph TD
    subgraph "Natural Language Space"
        Dep["Project Dependencies"]
        Script["Build Scripts"]
        Config["Compiler Settings"]
    end

    subgraph "Code Entity Space"
        PJ["package.json"]
        TS["tsconfig.json"]
        NC["next.config.ts"]
    end

    Dep -- "defined in" --> PJ
    Script -- "defined in" --> PJ
    Config -- "defined in" --> TS
    Config -- "defined in" --> NC
```
**Sources:** [package.json:1-190](), [tsconfig.json:1-35](), [next.config.ts:1-10]()

## Core Dependency Architecture

Scira's architecture is heavily dependent on the Vercel AI SDK and a wide array of specialized UI and utility libraries.

```mermaid
graph TB
    subgraph "Core Framework"
        NextJS["next @16.2.1-canary.2"]
        React19["react @19.2.4"]
    end
    
    subgraph "AI SDK Ecosystem"
        AISDK["ai @6.0.132"]
        AIAnthropic["@ai-sdk/anthropic"]
        AIOpenAI["@ai-sdk/openai"]
        AIGoogle["@ai-sdk/google"]
        AIGroq["@ai-sdk/groq"]
    end
    
    subgraph "UI & Styling"
        Tailwind["tailwindcss @4.2.2"]
        Radix["@radix-ui/react-*"]
        Framer["framer-motion"]
    end

    NextJS --> React19
    AISDK --> NextJS
    AIAnthropic --> AISDK
    AIOpenAI --> AISDK
    Tailwind --> NextJS
```

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| **AI Providers** | `@ai-sdk/openai`, `@ai-sdk/anthropic`, `@ai-sdk/google`, `@ai-sdk/groq`, `@ai-sdk/xai` | Multi-model provider support [package.json:20-32]() |
| **Database/ORM** | `drizzle-orm`, `pg` | Type-safe database interactions [package.json:130, 158]() |
| **Authentication** | `better-auth` | Comprehensive auth system [package.json:118]() |
| **State/UI** | `jotai`, `radix-ui`, `framer-motion` | Primitive UI components and state [package.json:143, 159, 139]() |
| **Utilities** | `zod`, `date-fns`, `lucide-react` | Validation, formatting, and icons [package.json:189, 126, 147]() |

**Sources:** [package.json:19-190]()

## Development Scripts

The project defines standard Next.js scripts for the development lifecycle:

```json
"scripts": {
  "dev": "next dev",
  "build": "next build",
  "start": "next start",
  "lint": "eslint",
  "typecheck": "tsgo --noEmit",
  "fix": "prettier --write . --ignore-path .gitignore"
}
```
**Sources:** [package.json:6-13]()

## Build System Configuration

The build system is managed via `next.config.ts` and `tsconfig.json`. Key features include:

- **Turbopack Support**: Custom aliases for MathJax font resolution [next.config.ts:21-27]().
- **React Compiler**: Enabled for optimized rendering performance [next.config.ts:28]().
- **Environment Validation**: Server and client environment variables are imported and validated during the build process using `jiti` [next.config.ts:5-9]().
- **Memory Optimizations**: `webpackMemoryOptimizations` and filesystem caching are enabled for faster builds [next.config.ts:30-32]().
- **Strict Type Checking**: Configured with `strict: true` and `moduleResolution: "bundler"` [tsconfig.json:7, 11]().

For details, see [Next.js Configuration & Build Setup](#2.3).

**Sources:** [next.config.ts:5-32](), [tsconfig.json:1-15]()

## Global Styles & Layout

The application uses a `RootLayout` that wraps all pages with necessary providers and global styles.

- **CSS Architecture**: Uses Tailwind CSS v4 with custom variants for multiple themes like `dark`, `light`, `colourful`, `t3chat`, `claudedark`, and `claudelight` [app/globals.css:5-10]().
- **Font Strategy**: Utilizes `next/font/google` for optimized loading of fonts including `Geist`, `Be_Vietnam_Pro`, and `Instrument_Serif` [app/layout.tsx:6, 105-136]().
- **Provider Hierarchy**: Includes `NuqsAdapter`, `Providers`, `SidebarProvider`, and `HapticsProvider` to manage global state and UI behavior [app/layout.tsx:149-158]().

For details, see [Root Layout & Global Styling](#2.4).

**Sources:** [app/layout.tsx:138-163](), [app/globals.css:1-10]()

---


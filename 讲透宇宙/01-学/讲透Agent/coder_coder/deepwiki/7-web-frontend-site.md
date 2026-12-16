<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · page 7 Web Frontend (site/) · fetched 2026-11-13 -->

# Web Frontend (site/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinedocs/lib/coderGithubAlert.ts](offlinedocs/lib/coderGithubAlert.ts)
- [offlinedocs/package.json](offlinedocs/package.json)
- [offlinedocs/pnpm-lock.yaml](offlinedocs/pnpm-lock.yaml)
- [offlinedocs/pnpm-workspace.yaml](offlinedocs/pnpm-workspace.yaml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/apidocgen/package.json](scripts/apidocgen/package.json)
- [scripts/apidocgen/pnpm-lock.yaml](scripts/apidocgen/pnpm-lock.yaml)
- [scripts/apidocgen/pnpm-workspace.yaml](scripts/apidocgen/pnpm-workspace.yaml)
- [scripts/modeloptionsgen/main.go](scripts/modeloptionsgen/main.go)
- [site/.knip.jsonc](site/.knip.jsonc)
- [site/package.json](site/package.json)
- [site/pnpm-lock.yaml](site/pnpm-lock.yaml)
- [site/scripts/check-compiler.mjs](site/scripts/check-compiler.mjs)
- [site/scripts/check-compiler.test.mjs](site/scripts/check-compiler.test.mjs)
- [site/src/api/chatModelOptions.ts](site/src/api/chatModelOptions.ts)
- [site/src/pages/WorkspaceSettingsPage/WorkspaceSchedulePage/schedule.test.ts](site/src/pages/WorkspaceSettingsPage/WorkspaceSchedulePage/schedule.test.ts)
- [site/vite.config.mts](site/vite.config.mts)

</details>



## Purpose and Scope

The `site/` directory contains Coder’s React and TypeScript web dashboard. This page maps the frontend’s build and validation setup to the dashboard’s major feature areas; the child pages cover implementation details. [site/package.json:1-38]()

Sources: [site/package.json:1-38]()

---

## Build Tooling and Environment

The frontend uses Vite for development and production builds, with React and Tailwind CSS plugins. The Vite configuration also sets up TypeScript checking, optional profiling builds, and separate output entries for the application and service worker. [site/vite.config.mts:1-10](), [site/vite.config.mts:12-38](), [site/vite.config.mts:49-83]()

The `site/` package declares pnpm as its package manager and provides scripts for development, builds, tests, and checks. Its lint pipeline combines Biome, Oxlint, TypeScript checking, circular-dependency checking, React Compiler diagnostics, and Knip. For details, see [Frontend Build, Tooling and Theming](#7.1). [site/package.json:7-37]()

Sources: [site/vite.config.mts:1-10](), [site/vite.config.mts:12-38](), [site/vite.config.mts:49-83](), [site/package.json:7-37]()

---

## Routing and Layout

The frontend package depends on React Router and TanStack React Query, which are part of the broader routing and server-state layer. The supplied files do not show the route definitions or dashboard layout, so this page leaves those implementation details to [API Client, Queries and Routing](#7.2). [site/package.json:93-100]()

Sources: [site/package.json:93-100]()

---

## API Layer and Data Fetching

The package includes Axios and TanStack React Query, indicating the libraries available for HTTP communication and client-side server-state management. Generated API types, the API wrapper, query factories, and routing are covered in [API Client, Queries and Routing](#7.2). [site/package.json:61-68](), [site/package.json:94-100]()

Sources: [site/package.json:61-68](), [site/package.json:94-100]()

---

## Feature Areas Overview

The frontend’s package dependencies include libraries used for varied interactive experiences, including Lexical, Monaco, xterm, and noVNC. The detailed organization of these experiences belongs in the feature-area child pages. [site/package.json:55-67]()

| Area | What to explore |
|---|---|
| Agents UI | Chat experience, input, conversation timeline, and tool renderers. See [Agents UI (Chat Experience)](#7.3). |
| Workspaces and templates | Workspace management and template editing. See [Workspace and Template UI](#7.4). |
| Administration and shared UI | Settings, AI configuration, and reusable components. See [Admin, AI Settings and Shared Components](#7.5). |

Sources: [site/package.json:55-67]()

---

## Frontend Build and Feature Relationship

The diagram connects user-facing feature areas to named frontend tooling and package entities. It is an orientation map, not a depiction of route wiring. [site/package.json:7-37](), [site/vite.config.mts:31-38](), [site/vite.config.mts:49-83]()

```mermaid
flowchart LR
  package["site/package.json"] --> scripts["build / dev / test / lint"]
  scripts --> vite["site/vite.config.mts"]
  vite --> react["react()"]
  vite --> tailwind["tailwindcss()"]
  vite --> checker["checker({ typescript: true })"]
  vite --> output["site/out"]
  package --> areas["Dashboard feature areas"]
  areas --> agents["Agents UI — see #7.3"]
  areas --> workspaces["Workspace and Template UI — see #7.4"]
  areas --> admin["Admin and Shared Components — see #7.5"]
```

Sources: [site/package.json:7-37](), [site/vite.config.mts:31-38](), [site/vite.config.mts:49-83]()

---

## Natural Language to Code Entity Map

This map associates the concepts of frontend development and validation with the package scripts and configuration names used in the codebase. [site/package.json:8-37](), [site/vite.config.mts:31-47](), [site/vite.config.mts:187-210]()

```mermaid
flowchart TB
  development["Run the dashboard locally"] --> dev["site/package.json: dev"]
  production["Build dashboard assets"] --> build["site/package.json: build"]
  build --> vitebuild["vite build"]
  quality["Check frontend code"] --> lint["site/package.json: lint"]
  lint --> biome["lint:check"]
  lint --> oxlint["lint:oxlint"]
  lint --> types["lint:types"]
  lint --> compiler["lint:compiler"]
  testing["Run frontend tests"] --> test["site/package.json: test"]
  test --> vitest["Vitest unit project"]
  vitest --> config["site/vite.config.mts: test.projects"]
```

Sources: [site/package.json:8-37](), [site/vite.config.mts:187-210]()

---

## Child Pages

- [Frontend Build, Tooling and Theming](#7.1) — Vite configuration, pnpm, compiler checks, linting, theming, icons, and embedding.
- [API Client, Queries and Routing](#7.2) — API wrapper, generated types, React Query, router, dashboard layout, and navigation.
- [Agents UI (Chat Experience)](#7.3) — Chat page and views, editor and attachments, timeline, tool renderers, store, sidebar, and filters.
- [Workspace and Template UI](#7.4) — Workspace and template pages, lists, filters, build timings, creation, and version editing.
- [Admin, AI Settings and Shared Components](#7.5) — Deployment and organization settings, AI configuration, AI Bridge views, license banner, and shared components.

Sources: [site/package.json:8-37](), [site/vite.config.mts:31-38](), [site/vite.config.mts:187-210]()

---


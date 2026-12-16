<!-- source: DeepWiki mcp.deepwiki.com · repo holaboss-ai/holaOS · page 6 Documentation Site (website/) · fetched 2026-11-16 -->

# Documentation Site (website/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/docs/content/docs/contribute/start-developing/index.mdx](website/docs/content/docs/contribute/start-developing/index.mdx)
- [website/docs/package.json](website/docs/package.json)
- [website/docs/tsconfig.json](website/docs/tsconfig.json)

</details>



The `website/` directory contains the source for the official **holaOS** documentation site. It has transitioned to a modern stack using [React Router](https://reactrouter.com/) and [Fumadocs](https://fumadocs.vercel.app/) to provide a high-performance, type-safe documentation experience. The site serves as the technical and conceptual manual for the system, bridging the "Environment Engineering" thesis with deep-dive internals for contributors.

## System Architecture

The documentation site is a React-based application deployed as a Cloudflare Worker. It leverages MDX for content, Tailwind CSS for styling, and Fumadocs for documentation primitives like search, navigation, and UI components.

### Documentation Data Flow
The following diagram maps the documentation build and deployment process to the code entities and tools involved.

**Doc Site Build & Deploy**
```mermaid
graph TD
  subgraph "Source_Space"
    MDX["MDX Content (.mdx)"]
    APP_ROUTER["app/routes.ts"]
    CONFIG["tsconfig.json"]
  end

  subgraph "Build_Space"
    RR_BUILD["'react-router build'"]
    FUMA_MDX["fumadocs-mdx"]
    VITE["vite.config.ts"]
  end

  subgraph "Deployment_Space"
    WRANGLER["wrangler (Cloudflare)"]
    ENV_INTERFACE["Env interface"]
    PROD_BUILD["build/server/index.js"]
  end

  MDX --> FUMA_MDX
  FUMA_MDX --> RR_BUILD
  APP_ROUTER --> RR_BUILD
  CONFIG --> RR_BUILD
  VITE --> RR_BUILD
  RR_BUILD --> PROD_BUILD
  PROD_BUILD --> WRANGLER
  WRANGLER --> ENV_INTERFACE
```
Sources: [website/docs/package.json:6-17](), [website/docs/package.json:25-27](), [website/docs/tsconfig.json:1-21]()

## Build & Development Configuration

The site configuration utilizes Vite and React Router's framework capabilities. It is configured for strict TypeScript compliance and uses Biome for linting and formatting.

*   **Framework**: React Router v7 (formerly Remix) [website/docs/package.json:32-32]().
*   **Documentation Engine**: Fumadocs Core and UI for MDX processing and layout [website/docs/package.json:25-27]().
*   **Styling**: Tailwind CSS v4 [website/docs/package.json:45-45]().
*   **Deployment**: Wrangler for Cloudflare Pages/Workers integration [website/docs/package.json:48-48]().

### Local Development Loops
Developers can run the documentation site locally using standard scripts. Note that the site requires Bun or Node.js for the build pipeline.

| Command | Purpose |
| --- | --- |
| `npm run dev` | Starts the React Router development server [website/docs/package.json:7-7]() |
| `npm run build` | Compiles the application for production [website/docs/package.json:6-6]() |
| `npm run types:check` | Runs type generation for routes and MDX, then executes `tsc` [website/docs/package.json:9-9]() |
| `npm run cf:types` | Generates Cloudflare Worker environment types using Wrangler [website/docs/package.json:13-13]() |

Sources: [website/docs/package.json:5-17](), [website/docs/tsconfig.json:3-21]()

## Content Structure & Components

The documentation content is primarily located in `website/docs/content/docs/`. It uses MDX to allow embedding React components within technical guides.

*   **`content/docs/contribute/`**: Contains internal developer guides, including the "Start Developing" loop [website/docs/content/docs/contribute/start-developing/index.mdx:1-113]().
*   **Search Integration**: Powered by `fumadocs-core`, providing a performant search index for technical symbols and prose [website/docs/package.json:25-25]().

### Bridging Natural Language to Code
The documentation serves to link conceptual terminology to the actual file structure and development commands.

**Concept to Code Mapping**
```mermaid
graph LR
  subgraph "Natural_Language_Concepts"
    DEV_LOOP["Development Loop"]
    RUNTIME_BUNDLE["Runtime Bundle"]
    APP_SDK["App SDK"]
  end

  subgraph "Code_Entity_Space"
    DESKTOP_DEV["'npm run desktop:dev'"]
    PREPARE_SCRIPT["prepare-runtime-local.mjs"]
    SDK_SCRIPT["ensure-app-sdk.mjs"]
  end

  DEV_LOOP --> DESKTOP_DEV
  RUNTIME_BUNDLE --> PREPARE_SCRIPT
  APP_SDK --> SDK_SCRIPT
```
Sources: [website/docs/content/docs/contribute/start-developing/index.mdx:12-36](), [website/docs/content/docs/contribute/start-developing/index.mdx:99-107]()

## Contributing to Docs

Documentation is treated as code with a strict verification pipeline:
1.  **MDX Standards**: Content is written in `.mdx` files under the `content/` directory.
2.  **Type Safety**: The `types:check` script ensures that MDX content and React components are correctly typed [website/docs/package.json:9-9]().
3.  **Formatting**: Biome is used to maintain consistent code style across the documentation source [website/docs/package.json:11-12]().
4.  **Deployment**: Preview and production deployments are managed via Wrangler to Cloudflare [website/docs/package.json:14-16]().

---

## Child Pages

### [holaOS Concepts Documentation](#6.1)
Maps the conceptual documentation (Environment Engineering, Workspace Model, Memory) to the underlying architectural decisions in the `runtime/` and `harness/` packages. For details, see [holaOS Concepts Documentation](#6.1).

### [Build-on-holaOS Developer Docs](#6.2)
Detailed mapping of developer-facing guides to source code, covering Runtime APIs, Desktop Internals, and the App/Bridge SDKs. For details, see [Build-on-holaOS Developer Docs](#6.2).

---


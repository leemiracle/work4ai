<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 9 Frontend · fetched 2026-11-19 -->

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [ui/package.json](ui/package.json)
- [ui/pnpm-lock.yaml](ui/pnpm-lock.yaml)
- [ui/src/utils/querySSE.ts](ui/src/utils/querySSE.ts)

</details>



The `ui/` directory is a React 19 + TypeScript single-page application built with Vite. It is the primary user-facing service running on port 3000, connecting to `genie-backend` on port 8080 via a dev-server proxy (or direct URL in production builds). This parent page covers the overall structure, build process, SSE communication, and dependency stack. Child pages go deeper into each subsystem:

- **9.1 Frontend Architecture** — Vite config, TailwindCSS, module aliases, build options
- **9.2 UI Components** — `Home`, `GeneralInput`, `Slogn`, `ActionPanel`, `useContent` hook
- **9.3 Real-time Communication** — `querySSE` utility, SSE event handling, Axios interceptors
- **9.4 UI Configuration** — `SERVICE_BASE_URL` lifecycle, `.env`, proxy setup
- **9.5 Product Modes and Constants** — `productList`, `actionViewOptions`, `chatQustions`, `demoList`, `RESULT_TYPES`, `iconType`

For the backend service the frontend communicates with, see page 7. For the Python tool service, see page 8.

---

## Frontend Architecture

The frontend is a single-page application (SPA) built with React 19 and TypeScript. Vite serves as the build tool and development server.

### Technology Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| `react` | 19.1.0 | UI framework |
| `typescript` | 5.7.3 | Type safety |
| `vite` | 6.3.5 | Build tool and dev server |
| `antd` | 5.26.6 | Component library |
| `tailwindcss` | 4.1.11 | Utility-first CSS |
| `react-router-dom` | 7.7.1 | Client-side routing |
| `axios` | 1.11.0 | HTTP client |
| `mermaid` | 11.9.0 | Diagram rendering |
| `echarts` | 6.0.0 | Chart rendering |
| `@microsoft/fetch-event-source` | 2.0.1 | SSE streaming |

Sources: [ui/package.json:13-33](), [ui/pnpm-lock.yaml:10-70]()

### Source Directory Layout

**`ui/src/` module map — file paths to responsibilities**

```mermaid
graph TB
    ui["ui/"]
    src["src/"]
    components["components/"]
    pages["pages/"]
    utils["utils/"]
    assets["assets/"]

    ui --> src
    ui --> public["public/"]
    ui --> dist["dist/  (build output)"]

    src --> components
    src --> pages
    src --> utils
    src --> assets

    utils --> constants["utils/constants.ts\nproductList, actionViewOptions,\niconType, RESULT_TYPES, demoList"]
    utils --> enums["utils/enums.ts"]
    utils --> querySSE["utils/querySSE.ts\nDEFAULT_SSE_URL, SSE_HEADERS"]
    utils --> request["utils/request.ts\nAxios instance + interceptors"]

    components --> GeneralInput["components/GeneralInput\nQuery input, IME, deepThink"]
    components --> ActionPanel["components/ActionPanel\nuseContent hook"]
    components --> Slogn["components/Slogn"]

    pages --> Home["pages/Home\nLanding page"]
    pages --> ChatView["pages/ChatView\nConversation interface"]
```

Sources: [ui/package.json:1-11](), [ui/src/utils/querySSE.ts:1-54]()

### Build Configuration

`vite.config.ts` configures the dev server, proxy, and production build:

```mermaid
graph LR
    viteConfig["vite.config.ts"]

    subgraph "server (dev)"
        host["host: 0.0.0.0"]
        port["port: 3000"]
        proxy["/web  →  SERVICE_BASE_URL"]
        allowedHosts["allowedHosts: true"]
    end

    subgraph "build (production)"
        outDir["outDir: dist/"]
        minify["minify: terser"]
        sourcemap["sourcemap: false"]
        cssCodeSplit["cssCodeSplit: false"]
        inlineDynamic["inlineDynamicImports: true"]
    end

    subgraph "plugins"
        reactPlugin["@vitejs/plugin-react"]
        tailwindPlugin["@tailwindcss/vite"]
    end

    subgraph "define (global constants)"
        SERVICE_BASE_URL["SERVICE_BASE_URL\n(injected from .env)"]
    end

    viteConfig --> host
    viteConfig --> port
    viteConfig --> proxy
    viteConfig --> allowedHosts
    viteConfig --> outDir
    viteConfig --> minify
    viteConfig --> cssCodeSplit
    viteConfig --> inlineDynamic
    viteConfig --> reactPlugin
    viteConfig --> tailwindPlugin
    viteConfig --> SERVICE_BASE_URL
```

The dev server proxies all `/web/*` requests to `SERVICE_BASE_URL`. In production, `SERVICE_BASE_URL` is serialized directly into the bundle via `JSON.stringify()`.

Sources: [ui/package.json:6-11](), [ui/src/utils/querySSE.ts:3-4]()

---

## Build System and Multi-Stage Docker Build

The frontend build is stage 1 (`frontend-builder`) of the multi-stage `Dockerfile`.

**Dockerfile frontend build flow**

```mermaid
graph TD
    baseImage["node:20-alpine\n(frontend-builder stage)"]

    subgraph "Stage1[Stage 1: frontend-builder]"
        installPnpm["npm install -g pnpm"]
        copyPackage["COPY ui/package.json"]
        pnpmInstall["pnpm install\n(npmmirror registry)"]
        copySrc["COPY ui/ ."]
        pnpmBuild["pnpm build\n(tsc -b && vite build --mode production)"]
        distOutput["/app/dist"]
    end

    subgraph "RuntimeStage[Final runtime stage]"
        copyDist["COPY --from=frontend-builder\n/app/dist  →  /app/ui/dist"]
        copyNodeModules["COPY node_modules  →  /app/ui/node_modules"]
        copyPkg["COPY package.json  →  /app/ui/package.json"]
    end

    baseImage --> installPnpm --> copyPackage --> pnpmInstall --> copySrc --> pnpmBuild --> distOutput
    distOutput --> copyDist
    pnpmInstall --> copyNodeModules
    copyPackage --> copyPkg
```

The `build` npm script is [ui/package.json:8]():
```
tsc -b && vite build --mode production
```

TypeScript is compiled before Vite bundles the output. Production build flags applied by `vite.config.ts`:

| Option | Value | Effect |
|--------|-------|--------|
| `minify` | `terser` | JavaScript compression |
| `sourcemap` | `false` | No source maps in output |
| `cssCodeSplit` | `false` | Single CSS bundle |
| `inlineDynamicImports` | `true` | No chunk splitting |

Sources: [Dockerfile:1-9](), [Dockerfile:66-70](), [ui/package.json:6-11]()

---

## UI Components and Page Structure

The frontend implements a component-based architecture with clear separation between page-level and reusable components.

### Core Component Architecture

```mermaid
graph TB
    App["App Root<br/>React Router setup"]
    
    subgraph "Pages"
        Home["Home<br/>Product selection<br/>landing page"]
        Chat["Chat Page<br/>Conversation interface"]
    end
    
    subgraph "Key Components"
        GeneralInput["GeneralInput<br/>Query input field<br/>File upload<br/>Product mode selector"]
        ActionView["ActionView<br/>Tab management:<br/>- Follow (实时跟随)<br/>- Browser<br/>- File"]
        ResultDisplay["Result Display<br/>Markdown rendering<br/>Mermaid diagrams<br/>Code highlighting"]
        FilePreview["File Preview<br/>PDF, Excel, CSV<br/>HTML rendering"]
    end
    
    App --> Home
    App --> Chat
    
    Chat --> GeneralInput
    Chat --> ActionView
    Chat --> ResultDisplay
    Chat --> FilePreview
    
    GeneralInput --> productSelector["Product Mode<br/>Dropdown"]
    GeneralInput --> fileUpload["File Upload<br/>Button"]
    
    ActionView --> followTab["Follow Tab<br/>Real-time updates"]
    ActionView --> browserTab["Browser Tab<br/>HTML preview"]
    ActionView --> fileTab["File Tab<br/>Generated files"]
```

**Sources:** [ui/src/utils/constants.ts:15-43]()

### Product Mode Selection

The `productList` constant defines five product modes available in the UI:

```mermaid
graph LR
    subgraph "Product Modes"
        dataAgent["智能问数<br/>type: dataAgent<br/>Data analysis tasks"]
        html["网页模式<br/>type: html<br/>HTML report output"]
        docs["文档模式<br/>type: docs<br/>Markdown document"]
        ppt["PPT模式<br/>type: ppt<br/>Presentation output"]
        table["表格模式<br/>type: table<br/>Table format output"]
    end
    
    GeneralInputComponent["GeneralInput Component"] --> dataAgent
    GeneralInputComponent --> html
    GeneralInputComponent --> docs
    GeneralInputComponent --> ppt
    GeneralInputComponent --> table
    
    dataAgent --> placeholder1["'Genie会完成你的数据分析任务'"]
    html --> placeholder2["'以HTML网页方式输出报告'"]
    docs --> placeholder3["'以markdown格式输出文档'"]
    ppt --> placeholder4["'以PPT方式输出结论'"]
    table --> placeholder5["'以表格格式输出结论'"]
```

Each product mode specifies:
- **name**: Display name in Chinese
- **img**: Icon identifier (e.g., `icon-xinjianduihua`)
- **type**: Backend product type parameter
- **placeholder**: User-facing description
- **color**: Tailwind CSS color class

**Default Product:** The default selection is `dataAgent` (智能问数), positioned first in the `productList` array.

**Sources:** [ui/src/utils/constants.ts:52-91]()

### File Type Icons

The `iconType` mapping associates file extensions with icon assets:

| Extension | Icon Asset |
|-----------|------------|
| `doc`, `docx` | `docxIcon` |
| `xlsx` | `excleIcon` |
| `csv` | `csvIcon` |
| `pdf` | `pdfIcon` |
| `txt` | `txtIcon` |
| `html` | `htmlIcon` |

**Sources:** [ui/src/utils/constants.ts:4-25]()

### Action View Tabs

The `actionViewOptions` define three viewing modes for results:

1. **实时跟随 (Follow)** - `ActionViewItemEnum.follow`: Real-time streaming view
2. **浏览器 (Browser)** - `ActionViewItemEnum.browser`: HTML preview
3. **文件 (File)** - `ActionViewItemEnum.file`: File download and preview

The default active view is `ActionViewItemEnum.follow` for immediate feedback during agent execution.

**Sources:** [ui/src/utils/constants.ts:27-43]()

---

## Real-time Communication with Server-Sent Events

All streaming interaction between the UI and backend goes through `ui/src/utils/querySSE.ts`. It wraps `@microsoft/fetch-event-source` and exports a single default function.

**`querySSE.ts` — key constants and types**

```mermaid
graph LR
    querySSE["utils/querySSE.ts"]

    subgraph "Constants"
        customHost["customHost\n= SERVICE_BASE_URL || ''"]
        DEFAULT_SSE_URL["DEFAULT_SSE_URL\n= customHost + /web/api/v1/gpt/queryAgentStreamIncr"]
        SSE_HEADERS["SSE_HEADERS\nContent-Type: application/json\nCache-Control: no-cache\nAccept: text/event-stream"]
    end

    subgraph "SSEConfig interface"
        body["body: any"]
        handleMessage["handleMessage(data)"]
        handleError["handleError(error)"]
        handleClose["handleClose()"]
    end

    subgraph "fetchEventSource call"
        method["method: POST"]
        credentials["credentials: include"]
        openWhenHidden["openWhenHidden: true"]
        onmessage["onmessage → JSON.parse → handleMessage"]
        onerror["onerror → handleError"]
        onclose["onclose → handleClose"]
    end

    querySSE --> customHost --> DEFAULT_SSE_URL
    querySSE --> SSE_HEADERS
    querySSE --> body
    querySSE --> handleMessage
    querySSE --> handleError
    querySSE --> handleClose
    querySSE --> method
    querySSE --> credentials
    querySSE --> openWhenHidden
    querySSE --> onmessage
    querySSE --> onerror
    querySSE --> onclose
```

Sources: [ui/src/utils/querySSE.ts:1-54]()

### SSE Request Flow

```mermaid
sequenceDiagram
    participant User
    participant UI["React Component"]
    participant querySSE["querySSE (default export)"]
    participant fetchEventSource["fetchEventSource\n(@microsoft/fetch-event-source)"]
    participant Backend["POST /web/api/v1/gpt/queryAgentStreamIncr"]

    User->>UI: Submit query
    UI->>querySSE: querySSE({ body, handleMessage, handleError, handleClose })
    querySSE->>fetchEventSource: fetchEventSource(DEFAULT_SSE_URL, options)
    fetchEventSource->>Backend: POST JSON body

    loop "Streaming events"
        Backend-->>fetchEventSource: SSE data chunk
        fetchEventSource-->>querySSE: onmessage(event)
        querySSE->>querySSE: JSON.parse(event.data)
        querySSE-->>UI: handleMessage(parsedData)
        UI->>UI: Update rendered state
    end

    Backend-->>fetchEventSource: Connection closed
    fetchEventSource-->>querySSE: onclose()
    querySSE-->>UI: handleClose()
```

Sources: [ui/src/utils/querySSE.ts:25-54]()

### Event Types

| Event Type | When sent | UI action |
|------------|-----------|-----------|
| `task_start` | Task begins | Display task started indicator |
| `task_result` | Intermediate output | Render partial result |
| `task_summary` | Step complete | Display step summary |
| `conclusion` | All steps done | Render final answer |

`RESULT_TYPES` in `constants.ts` (`["task_summary", "result"]`) controls which event types trigger result panel rendering.

### Backend API Endpoint

```
POST /web/api/v1/gpt/queryAgentStreamIncr
```

Defined as `DEFAULT_SSE_URL` in [ui/src/utils/querySSE.ts:4](). The `/web` prefix is proxied by Vite's dev server to `SERVICE_BASE_URL` (port 8080 by default).

---

## Configuration and Environment Variables

**`SERVICE_BASE_URL` lifecycle — from `.env` to bundle**

```mermaid
graph LR
    envFile["ui/.env\nSERVICE_BASE_URL=http://127.0.0.1:8080"]
    viteLoadEnv["vite.config.ts\nloadEnv(mode, cwd)"]
    proxyTarget["server.proxy\n/web  →  SERVICE_BASE_URL\n(dev server only)"]
    defineBlock["define block\nSERVICE_BASE_URL = JSON.stringify(url)"]
    querySSE["utils/querySSE.ts\nconst customHost = SERVICE_BASE_URL"]
    DEFAULT_SSE_URL["DEFAULT_SSE_URL\n= customHost + /web/api/..."]

    envFile --> viteLoadEnv
    viteLoadEnv --> proxyTarget
    viteLoadEnv --> defineBlock
    defineBlock --> querySSE
    querySSE --> DEFAULT_SSE_URL
```

- **Development**: Vite proxy forwards `/web/*` to the `SERVICE_BASE_URL` target and `SERVICE_BASE_URL` is available as a global.
- **Production**: The URL is inlined into the JavaScript bundle at build time via `JSON.stringify()`.

`SERVICE_BASE_URL` is consumed as a bare global in [ui/src/utils/querySSE.ts:3]().

Sources: [ui/src/utils/querySSE.ts:3-4]()

---

## Dependencies and Libraries

### Runtime Dependencies

```mermaid
graph TB
    subgraph "UIFramework[UI Framework]"
        react["react 19.1.0"]
        reactDom["react-dom 19.1.0"]
        reactRouter["react-router-dom 7.7.1"]
    end

    subgraph "ComponentLibrary[Component Library]"
        antd["antd 5.26.6"]
        antdIcons["@ant-design/icons 6.0.0"]
    end

    subgraph "Styling"
        tailwind["tailwindcss 4.1.11"]
    end

    subgraph "DataFetching[Data Fetching]"
        axios["axios 1.11.0"]
        sse["@microsoft/fetch-event-source 2.0.1\n(querySSE.ts)"]
    end

    subgraph "Rendering"
        reactMarkdown["react-markdown 10.1.0"]
        syntaxHighlight["react-syntax-highlighter 15.6.1"]
        mermaidLib["mermaid 11.9.0"]
        echarts["echarts 6.0.0"]
        reactJsonPretty["react-json-pretty 2.2.0"]
        reactFrameComponent["react-frame-component 5.2.7"]
    end

    subgraph "Utilities"
        lodash["lodash 4.17.21"]
        ahooks["ahooks 3.9.0"]
        dayjs["dayjs 1.11.13"]
        xlsx["xlsx 0.18.5"]
        remarkGfm["remark-gfm 4.0.1"]
    end
```

Sources: [ui/package.json:13-33](), [ui/pnpm-lock.yaml:10-70]()

### Development Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `@vitejs/plugin-react` | 4.7.0 | React Fast Refresh |
| `@tailwindcss/vite` | 4.1.11 | Tailwind CSS Vite plugin |
| `typescript` | 5.7.3 | TypeScript compiler |
| `@typescript-eslint/eslint-plugin` | 8.38.0 | TypeScript linting |
| `eslint` | 9.32.0 | Linting |
| `prettier` | 3.6.2 | Formatting |
| `terser` | 5.43.1 | Production minification |
| `vite-plugin-mock` | 3.0.2 | Mock data in dev |
| `mockjs` | 1.1.0 | Mock data generation |
| `@rollup/rollup-linux-arm64-gnu` | 4.46.1 | Linux ARM64 native binary |
| `@rollup/rollup-linux-x64-gnu` | 4.46.1 | Linux x64 native binary |

Sources: [ui/package.json:35-69](), [ui/pnpm-lock.yaml:71-171]()

---

## Package Management

The project uses `pnpm` (invoked as `npm install -g pnpm` in the Dockerfile). The lockfile `pnpm-lock.yaml` is at lockfile version 9.0 with `autoInstallPeers: true` [ui/pnpm-lock.yaml:1-6]().

`@rollup/rollup-linux-arm64-gnu` and `@rollup/rollup-linux-x64-gnu` are pinned as dev dependencies to ensure Rollup's native binaries are available inside Docker Linux containers without downloading them at build time [ui/package.json:37-38]().

---

## Development Workflow

### Available Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `vite` | Dev server on port 3000 with HMR |
| `build` | `tsc -b && vite build --mode production` | Type-check then bundle |
| `lint` | `eslint .` | Check code quality |
| `fix` | `eslint . --fix` | Auto-fix lint issues |
| `preview` | `vite preview` | Serve production build locally |

Sources: [ui/package.json:6-11]()

The dev server uses `host: 0.0.0.0` so it is reachable inside Docker containers. `allowedHosts: true` removes hostname validation. `@vitejs/plugin-react` enables React Fast Refresh so component state is preserved on hot reload.

---

## Deployment and Serving

In the Docker container the build artifact at `/app/ui/dist` is served via `pnpm preview` on port 3000. The Dockerfile exposes ports 3000, 8080, and 1601, and the health check calls `curl -f http://localhost:3000`.

**Container service wiring**

```mermaid
graph LR
    Browser["Browser\nlocalhost:3000"]
    UIService["pnpm preview\n/app/ui/dist\nport 3000"]
    BackendService["genie-backend\nSpring Boot\nport 8080"]

    Browser -->|"HTTP GET /"| UIService
    Browser -->|"POST /web/api/v1/gpt/queryAgentStreamIncr"| UIService
    UIService -->|"proxy /web  →  :8080"| BackendService
    BackendService -.->|"SSE text/event-stream"| UIService
    UIService -.->|"SSE chunks rendered"| Browser
```

- Static assets: `COPY --from=frontend-builder /app/dist /app/ui/dist` [Dockerfile:67]()
- Port exposed: `EXPOSE 3000 8080 1601` [Dockerfile:113]()
- Health check: `curl -f http://localhost:3000` every 30 s [Dockerfile:116-117]()

Sources: [Dockerfile:66-117]()

---

## Demo Examples and Sample Queries

The frontend includes built-in demo examples showcasing system capabilities:

### Demo List

The `demoList` constant defines four sample use cases:

| Title | Description | Tag | Video URL | Static URL |
|-------|-------------|-----|-----------|------------|
| Browser代码架构分析 | GitHub browser-use code analysis | 专业研究 | GitHub video | Storage URL |
| 京东财报分析 | JD.com financial report analysis | 数据分析 | GitHub video | Storage URL |
| HR智能招聘产品竞品分析 | HR recruitment product comparison | 竞品调研 | GitHub video | Storage URL |
| 超市销售数据分析 | Supermarket sales data analysis | 数据分析 | GitHub video | Storage URL |

Each demo includes:
- **title**: Display name
- **description**: Task description
- **tag**: Category label
- **videoUrl**: Demo video hosted on GitHub
- **url**: Pre-generated static HTML result
- **image**: Preview thumbnail (`demo1`, `demo2`, `demo3`, `demo4`)

**Sources:** [ui/src/utils/constants.ts:100-137]()

### Chat Question Templates

The `chatQustions` array provides quick-start questions:

```javascript
[
  { label: "2024年各月销量变化趋势如何？", type: 1 },
  { label: "采购成本最高的前十名商品是什么？", type: 1 },
  { label: "对销售数据进行综合分析", type: 2 },
  { label: "分析产品的销售表现", type: 2 }
]
```

Type 1 questions are specific queries, while type 2 are broader analytical tasks.

**Sources:** [ui/src/utils/constants.ts:45-50]()

---

This frontend architecture provides a responsive, real-time interface for interacting with the JoyAgent multi-agent system, with clear separation of concerns, modern build tooling, and production-ready deployment configuration.

---


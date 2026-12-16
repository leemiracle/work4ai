<!-- source: DeepWiki mcp.deepwiki.com · repo gradio-app/gradio · page 6 Build and Deployment · fetched 2026-11-19 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/changes/action.yml](.github/actions/changes/action.yml)
- [.github/actions/install-all-deps/action.yml](.github/actions/install-all-deps/action.yml)
- [.github/actions/install-frontend-deps/action.yml](.github/actions/install-frontend-deps/action.yml)
- [.github/workflows/delete-stale-spaces.yml](.github/workflows/delete-stale-spaces.yml)
- [.github/workflows/generate-changeset.yml](.github/workflows/generate-changeset.yml)
- [.github/workflows/npm-previews.yml](.github/workflows/npm-previews.yml)
- [.github/workflows/previews-build.yml](.github/workflows/previews-build.yml)
- [.github/workflows/previews-deploy.yml](.github/workflows/previews-deploy.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/storybook-build.yml](.github/workflows/storybook-build.yml)
- [.github/workflows/storybook-deploy.yml](.github/workflows/storybook-deploy.yml)
- [.github/workflows/test-functional.yml](.github/workflows/test-functional.yml)
- [.github/workflows/test-hygiene.yml](.github/workflows/test-hygiene.yml)
- [.github/workflows/test-python.yml](.github/workflows/test-python.yml)
- [.github/workflows/tests-js.yml](.github/workflows/tests-js.yml)
- [.github/workflows/trigger-changeset.yml](.github/workflows/trigger-changeset.yml)
- [.github/workflows/update-checks.yml](.github/workflows/update-checks.yml)
- [.github/workflows/website-build.yml](.github/workflows/website-build.yml)
- [.github/workflows/website-deploy.yml](.github/workflows/website-deploy.yml)
- [.github/workflows/website-docs-build.yml](.github/workflows/website-docs-build.yml)
- [.github/workflows/website-docs-deploy.yml](.github/workflows/website-docs-deploy.yml)
- [client/js/CHANGELOG.md](client/js/CHANGELOG.md)
- [client/js/package.json](client/js/package.json)
- [gradio/CHANGELOG.md](gradio/CHANGELOG.md)
- [gradio/package.json](gradio/package.json)
- [js/_website/CHANGELOG.md](js/_website/CHANGELOG.md)
- [js/_website/package.json](js/_website/package.json)
- [js/app/CHANGELOG.md](js/app/CHANGELOG.md)
- [js/app/package.json](js/app/package.json)
- [js/audio/CHANGELOG.md](js/audio/CHANGELOG.md)
- [js/audio/package.json](js/audio/package.json)
- [js/chatbot/CHANGELOG.md](js/chatbot/CHANGELOG.md)
- [js/chatbot/package.json](js/chatbot/package.json)
- [js/dataframe/CHANGELOG.md](js/dataframe/CHANGELOG.md)
- [js/dataframe/package.json](js/dataframe/package.json)
- [js/gallery/CHANGELOG.md](js/gallery/CHANGELOG.md)
- [js/gallery/package.json](js/gallery/package.json)
- [js/image/CHANGELOG.md](js/image/CHANGELOG.md)
- [js/image/package.json](js/image/package.json)
- [js/markdown/package.json](js/markdown/package.json)
- [js/preview/CHANGELOG.md](js/preview/CHANGELOG.md)
- [js/preview/package.json](js/preview/package.json)
- [js/video/CHANGELOG.md](js/video/CHANGELOG.md)
- [js/video/package.json](js/video/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/upload_website_demos.py](scripts/upload_website_demos.py)

</details>



This document covers Gradio's build and deployment infrastructure, including the frontend JavaScript build system, Python packaging, CI/CD pipeline, and various deployment options. The system supports multiple build targets and deployment environments, from local development to cloud platforms.

For information about the development workflow and contribution process, see [Contributing to Gradio](#8.1). For details about the testing infrastructure that integrates with the build system, see [Testing Infrastructure](#7.1).

## Build System Overview

Gradio employs a hybrid build architecture combining Python packaging with a JavaScript monorepo managed by PNPM. The build system uses `pnpm` workspaces to manage 60+ JavaScript packages and coordinates frontend/backend builds through custom scripts.

### Build Architecture

```mermaid
graph TB
    subgraph "Source_Code"
        PythonSrc["gradio/<br/>Python Backend"]
        JSSrc["js/<br/>Component Packages"]
        ClientSrc["client/js/<br/>@gradio/client"]
        AppSrc["js/app/<br/>@self/app"]
    end
    
    subgraph "Build_Tools"
        PNPM["pnpm@10.17.0<br/>Workspace Manager"]
        Vite["Vite 7.x<br/>Build Tool"]
        SvelteKit["@sveltejs/kit<br/>App Framework"]
        UV["uv 0.9.2<br/>Python Installer"]
    end
    
    subgraph "Build_Scripts"
        BuildScript["pnpm build"]
        CSSScript["pnpm css"]
        PackageScript["pnpm package"]
        DevScript["pnpm dev"]
    end
    
    subgraph "Artifacts"
        AppBuild["js/app/build/<br/>Main UI"]
        Templates["gradio/templates/<br/>Served Assets"]
        ComponentDist["js/*/dist/<br/>Component Packages"]
        ClientDist["client/js/dist/<br/>API Client"]
    end
    
    JSSrc --> PNPM
    ClientSrc --> PNPM
    AppSrc --> PNPM
    
    PNPM --> BuildScript
    PNPM --> CSSScript
    PNPM --> PackageScript
    PNPM --> DevScript
    
    BuildScript --> Vite
    DevScript --> Vite
    PackageScript --> SvelteKit
    
    Vite --> AppBuild
    Vite --> ClientDist
    SvelteKit --> ComponentDist
    
    AppBuild --> Templates
    
    PythonSrc --> UV
```

Sources: [package.json:1-175](), [pnpm-lock.yaml:1-10](), [js/app/package.json:1-34](), [client/js/package.json:1-46]()

## Frontend Build System

The frontend uses a PNPM monorepo architecture with multiple build targets. The primary applications are `@self/app` (main Gradio interface), `@self/spa` (single-page application), and `@gradio/lite` (WebAssembly version).

### Frontend Package Architecture

```mermaid
graph TB
    subgraph "Core_Applications"
        App["@self/app<br/>Main App<br/>js/app/"]
        Spa["@self/spa<br/>SPA Mode<br/>js/spa/"]
        Website["website<br/>Docs Site<br/>js/_website/"]
    end
    
    subgraph "Component_Packages"
        Client["@gradio/client<br/>client/js/"]
        Core["@gradio/core<br/>js/core/"]
        Theme["@gradio/theme<br/>js/theme/"]
        Chatbot["@gradio/chatbot<br/>js/chatbot/"]
        Dataframe["@gradio/dataframe<br/>js/dataframe/"]
        Audio["@gradio/audio<br/>js/audio/"]
        MoreComponents["30+ more components<br/>js/*/"]
    end
    
    subgraph "Build_Utilities"
        BuildPkg["@self/build<br/>js/build/"]
        Preview["@gradio/preview<br/>js/preview/"]
        Tootils["@self/tootils<br/>js/tootils/"]
    end
    
    subgraph "Build_Outputs"
        AppBuild["js/app/build/<br/>Node.js Server"]
        SpaBuild["js/spa/dist/<br/>Static Files"]
        WebsiteBuild["js/_website/build/<br/>Static Site"]
        ComponentDist["Component dist/<br/>Packaged Components"]
    end
    
    App --> Core
    Spa --> Core
    Website --> Core
    
    Core --> Client
    Core --> Theme
    Core --> Chatbot
    Core --> Dataframe
    Core --> Audio
    Core --> MoreComponents
    
    App --> AppBuild
    Spa --> SpaBuild
    Website --> WebsiteBuild
    MoreComponents --> ComponentDist
```

The build process follows these key steps:

1. **CSS Generation**: `pnpm css` generates theme CSS from `@gradio/theme` via [package.json:7]()
2. **Client Building**: `@gradio/client` builds first as a dependency via [package.json:13]()
3. **Component Packaging**: `pnpm package` builds all `@gradio/*` component packages via [package.json:28]()
4. **Application Building**: Main apps use Vite with SvelteKit adapters via [package.json:8]()
5. **Template Copying**: Build artifacts are copied to `gradio/templates/`

Sources: [package.json:5-29](), [js/app/package.json:1-34](), [js/_website/package.json:1-43](), [js/core/package.json:1-92](), [client/js/package.json:1-46]()

### Build Commands and Targets

| Command | Purpose | Output |
|---------|---------|---------|
| `pnpm dev` | Development server with hot reload | `localhost:9876` |
| `pnpm css` | Generate theme CSS files | `@gradio/theme/src/` |
| `pnpm build` | Build main app, SPA, and preview | `gradio/templates/` |
| `pnpm package` | Package all component libraries | `js/*/dist/` |
| `pnpm website` | Build documentation website | `js/_website/build/` |
| `pnpm test` | Run JavaScript unit tests | Test results |
| `pnpm test:browser` | Run browser functional tests | Playwright reports |
| `pnpm format:check` | Check code formatting | Prettier validation |
| `pnpm lint` | Lint JavaScript code | ESLint results |

The build system uses `cross-env` for cross-platform compatibility and `NODE_OPTIONS='--max-old-space-size=8192'` for memory-intensive builds via [package.json:8]().

Sources: [package.json:5-29](), [js/app/package.json:5-12](), [js/_website/package.json:5-11]()

## Python Build System

The Python build system uses standard Python packaging tools with `uv` for dependency management. The version is maintained in `gradio/package.json` and the build produces wheel files for distribution.

### Build Configuration

```mermaid
graph LR
    subgraph "Build_Tools"
        UV["uv 0.9.2<br/>Dependency Manager"]
        PythonBuild["python -m build<br/>Build Tool"]
        SetupTools["setuptools<br/>Build Backend"]
    end
    
    subgraph "Source_Structure"
        GradioDir["gradio/<br/>Python Package"]
        Templates["gradio/templates/<br/>Frontend Assets"]
        ClientPy["client/python/<br/>Python Client"]
        Version["gradio/package.json<br/>Version Info"]
    end
    
    subgraph "Build_Process"
        InstallDeps["uv pip install -e ."]
        BuildWheel["python -m build -w"]
        CopyAssets["Copy Frontend Build"]
    end
    
    subgraph "Artifacts"
        Wheel["dist/gradio-X.X.X-py3-none-any.whl"]
        ClientWheel["dist/gradio_client-X.X.X-py3-none-any.whl"]
    end
    
    UV --> InstallDeps
    PythonBuild --> BuildWheel
    
    GradioDir --> BuildWheel
    Templates --> BuildWheel
    Version --> BuildWheel
    
    CopyAssets --> Templates
    
    BuildWheel --> Wheel
    ClientPy --> ClientWheel
```

Key build components include:

- **Version Management**: Version read from `gradio/package.json` via [gradio/package.json:3]()
- **Frontend Integration**: Pre-built frontend assets copied to `gradio/templates/`
- **Client Library**: Separate `gradio_client` package in `client/python/`
- **Build Command**: `python -m build -w` creates wheel files via [.github/workflows/previews-build.yml:49-53]()

Sources: [gradio/package.json:1-6](), [client/js/package.json:1-46](), [.github/workflows/previews-build.yml:49-58]()

## CI/CD Pipeline

The build and deployment pipeline is implemented through GitHub Actions with reusable action components and multiple workflow types for testing, building, and deploying.

### CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger_Events"
        PullRequest["Pull Request<br/>opened/sync/labeled"]
        PushMain["Push to main"]
        WorkflowDispatch["Manual Trigger<br/>workflow_dispatch"]
    end
    
    subgraph "Test_Workflows"
        TestPython["test-python.yml<br/>Python Tests"]
        TestJS["tests-js.yml<br/>JS Tests"]
        TestFunctional["test-functional.yml<br/>Playwright Tests"]
        TestHygiene["test-hygiene.yml<br/>Code Quality"]
    end
    
    subgraph "Build_Workflows"
        PreviewsBuild["previews-build.yml<br/>Build Demos"]
        WebsiteBuild["website-build.yml<br/>Build Docs"]
        StorybookBuild["storybook-build.yml<br/>Build Storybook"]
    end
    
    subgraph "Deploy_Workflows"
        PreviewsDeploy["previews-deploy.yml<br/>HF Spaces"]
        WebsiteDeploy["website-deploy.yml<br/>Cloudflare"]
        StorybookDeploy["storybook-deploy.yml<br/>Chromatic"]
        Publish["publish.yml<br/>PyPI/NPM"]
    end
    
    subgraph "Quality_Workflows"
        GenerateChangeset["generate-changeset.yml<br/>Version Management"]
        UpdateChecks["update-checks.yml<br/>Status Updates"]
    end
    
    PullRequest --> TestPython
    PullRequest --> TestJS
    PullRequest --> TestFunctional
    PullRequest --> GenerateChangeset
    
    PushMain --> Publish
    
    TestPython --> PreviewsBuild
    PreviewsBuild --> PreviewsDeploy
    
    WebsiteBuild --> WebsiteDeploy
    StorybookBuild --> StorybookDeploy
    
    Publish --> WebsiteBuild
```

### Reusable Actions

The CI/CD system uses two main reusable actions:

**install-all-deps Action** ([.github/actions/install-all-deps/action.yml]())
- Installs Python (via `actions/setup-python`) and Node.js dependencies
- Uses `uv` for fast Python package installation via [.github/actions/install-all-deps/action.yml:49-60]()
- Supports Ubuntu and Windows via [.github/actions/install-all-deps/action.yml:25-34]()
- Caches dependencies based on requirements files via [.github/actions/install-all-deps/action.yml:65-73]()
- Installs ffmpeg for media processing via [.github/actions/install-all-deps/action.yml:74-75]()

**install-frontend-deps Action** ([.github/actions/install-frontend-deps/action.yml]())
- Installs pnpm@10.17.0 via [.github/actions/install-frontend-deps/action.yml:19-22]()
- Sets up Node.js 24 with pnpm caching via [.github/actions/install-frontend-deps/action.yml:23-27]()
- Runs `pnpm i --frozen-lockfile --ignore-scripts` via [.github/actions/install-frontend-deps/action.yml:28-30]()
- Builds CSS and frontend if not cached via [.github/actions/install-frontend-deps/action.yml:31-37]()

### Test Workflows

**Python Tests** ([.github/workflows/test-python.yml]())
- Runs on Ubuntu and Windows (conditional) via [.github/workflows/test-python.yml:47-52]()
- Tests both "flaky" and "not flaky" test categories via [.github/workflows/test-python.yml:48]()
- Runs linting with `./scripts/lint_backend.sh` via [.github/workflows/test-python.yml:64-67]()
- Executes parallel tests with `pytest -n auto` via [.github/workflows/test-python.yml:77-80]()

**JavaScript Tests** ([.github/workflows/tests-js.yml]())
- Runs format checking with `pnpm format:check` via [.github/workflows/tests-js.yml:56]()
- Executes unit tests with `pnpm test:run` via [.github/workflows/tests-js.yml:62]()

**Functional Tests** ([.github/workflows/test-functional.yml]())
- Tests both SSR and non-SSR modes via [.github/workflows/test-functional.yml:47]()
- Installs Playwright browsers via [.github/workflows/test-functional.yml:62]()
- Runs browser tests with `pnpm test:browser` via [.github/workflows/test-functional.yml:66-70]()
- Includes reload mode tests via [.github/workflows/test-functional.yml:82-85]()

Sources: [.github/actions/install-all-deps/action.yml:1-99](), [.github/actions/install-frontend-deps/action.yml:1-38](), [.github/workflows/test-python.yml:1-86](), [.github/workflows/tests-js.yml:1-64](), [.github/workflows/test-functional.yml:1-93]()

## Deployment Options

Gradio supports multiple deployment strategies, from local development to cloud platforms, with specialized builds for different environments.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Local Deployment"
        LocalDev["Local Development<br/>gradio app.py"]
        HotReload["Hot Reload<br/>--reload flag"]
        DevServer["Development Server<br/>localhost:7860"]
    end
    
    subgraph "Cloud Deployment"
        HFSpaces["Hugging Face Spaces<br/>app.py + requirements.txt"]
        CustomServer["Custom Server<br/>Self-hosted"]
        StaticDeploy["Static Deployment<br/>Gradio Lite"]
    end
    
    subgraph "Specialized Builds"
        SSRBuild["SSR Build<br/>@sveltejs/adapter-node"]
        LiteWASM["Lite WASM Build<br/>Pyodide Integration"]
        MCPServer["MCP Server<br/>Model Context Protocol"]
    end
    
    subgraph "Build Artifacts"
        PythonWheel["Python Package<br/>pip install gradio"]
        JSAssets["JavaScript Assets<br/>gradio/templates/"]
        LiteBundle["Lite Bundle<br/>@gradio/lite"]
    end
    
    LocalDev --> DevServer
    HotReload --> DevServer
    
    HFSpaces --> PythonWheel
    CustomServer --> PythonWheel
    StaticDeploy --> LiteBundle
    
    SSRBuild --> JSAssets
    LiteWASM --> LiteBundle
    MCPServer --> PythonWheel
    
    PythonWheel --> JSAssets
```

### Deployment Targets

| Target | Build Command | Output | Use Case |
|--------|---------------|--------|----------|
| **Local Dev** | `python app.py` | Direct execution | Development & testing |
| **HF Spaces** | Auto-build from repo | Docker container | Cloud hosting |  
| **Custom Server** | `pip install gradio` | Installed package | Self-hosted production |
| **Static/Lite** | `pnpm build:lite` | WASM bundle | Client-side execution |
| **SSR** | `pnpm build` | Node.js app | Server-side rendering |

The system automatically handles asset copying and template generation through build hooks:

- **Frontend Integration**: Custom hook copies built assets via [pyproject.toml:89-90]()
- **Lite Compilation**: Specialized hook for WASM builds via [pyproject.toml:86-87]()
- **Template Management**: Built frontend assets stored in `gradio/templates/`

### Website and Documentation Deployment

The documentation website has its own build pipeline:

- **Build Command**: `pnpm --filter @gradio/website build` via [package.json:29]()
- **Static Generation**: Uses SvelteKit static adapter
- **Deployment**: Supports Vercel and Cloudflare Pages via [js/_website/package.json:32]()

Sources: [pyproject.toml:72-90](), [js/_website/package.json:1-39](), [js/lite/package.json:13-17](), [js/app/package.json:33]()

---


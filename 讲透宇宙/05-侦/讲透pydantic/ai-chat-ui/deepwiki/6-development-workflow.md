<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/ai-chat-ui · page 6 Development Workflow · fetched 2026-11-25 -->

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [eslint.config.ts](eslint.config.ts)
- [lefthook.yml](lefthook.yml)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides an overview of the development workflow for the Pydantic AI Chat UI repository. It covers the daily development cycle, available scripts, and the automated quality enforcement systems that ensure code consistency and reliability.

For detailed information on specific aspects:
- Code quality tools configuration and usage: see [Code Quality Tools](#6.1)
- Git hooks and commit message conventions: see [Git Hooks & Commit Standards](#6.2)
- Dependency management with pnpm and uv: see [Dependency Management](#6.3)

For information about the build and deployment process, see [Deployment & Release](#7).

## Development Environment

The repository uses a dual-environment setup with separate package managers and toolchains for frontend and backend:

| Component | Package Manager | Configuration File | Virtual Environment |
|-----------|----------------|-------------------|---------------------|
| Frontend (React/TypeScript) | pnpm 10.27.0 | [package.json:1-96]() | node_modules/ |
| Backend (Python) | uv | agent/pyproject.toml | agent/.venv/ |

Both environments must be set up for full-stack development. See [Installation](#2.1) for setup instructions.

**Sources:** [package.json:1-96](), [.gitignore:10-28]()

## Development Cycle

### Daily Workflow Diagram

```mermaid
graph TB
    Start["Developer starts work"]
    Checkout["git checkout -b feature-branch"]
    Install["Install dependencies<br/>(pnpm install / uv sync)"]
    
    subgraph DevLoop["Development Loop"]
        Code["Write code<br/>(TypeScript/Python)"]
        DevServer["Run dev servers<br/>(pnpm run dev + dev:server)"]
        Test["Manual testing<br/>in browser"]
        Debug["Debug & iterate"]
    end
    
    subgraph QualityChecks["Pre-Commit Quality Checks"]
        Stage["git add files"]
        PreCommit["Lefthook pre-commit hook"]
        Lint["ESLint check<br/>(*.ts, *.tsx)"]
        Format["Prettier format<br/>(*.ts, *.tsx, *.json, *.md)"]
        TypeCheck["TypeScript typecheck<br/>(*.ts, *.tsx)"]
        YAML["yaml-lint<br/>(*.yaml, *.yml)"]
        TOML["taplo check<br/>(*.toml)"]
        Spell["cspell<br/>(code files, markdown)"]
    end
    
    subgraph CommitProcess["Commit Process"]
        Commit["git commit -m 'message'"]
        CommitMsg["Lefthook commit-msg hook"]
        CommitLint["Commitlint validation<br/>(conventional format)"]
    end
    
    Success["Commit successful"]
    Push["git push origin feature-branch"]
    PR["Create Pull Request"]
    CI["GitHub Actions CI runs"]
    
    Start --> Checkout
    Checkout --> Install
    Install --> Code
    Code --> DevServer
    DevServer --> Test
    Test --> Debug
    Debug --> Code
    
    Test --> Stage
    Stage --> PreCommit
    PreCommit --> Lint
    PreCommit --> Format
    PreCommit --> TypeCheck
    PreCommit --> YAML
    PreCommit --> TOML
    PreCommit --> Spell
    
    Lint --> Commit
    Format --> Commit
    TypeCheck --> Commit
    YAML --> Commit
    TOML --> Commit
    Spell --> Commit
    
    Commit --> CommitMsg
    CommitMsg --> CommitLint
    CommitLint --> Success
    Success --> Push
    Push --> PR
    PR --> CI
```

**Sources:** [lefthook.yml:1-28](), [package.json:15-24]()

## Available Scripts

### Frontend Scripts

The following scripts are defined in [package.json:15-24]() and executed via `pnpm run <script>`:

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `BACKEND_PORT=38001 vite` | Start Vite dev server on port 5173, proxy `/api` to port 38001 |
| `dev:server` | `cd agent && uv run uvicorn chatbot.server:app --port 38001` | Start Python backend server on port 38001 |
| `typecheck` | `tsc --noEmit` | Run TypeScript type checking without emitting files |
| `lint` | `eslint` | Run ESLint on TypeScript files |
| `lint-fix` | `eslint --fix --quiet` | Auto-fix ESLint issues and suppress warnings |
| `format` | `prettier --write` | Format files with Prettier |
| `build` | `tsc -b && vite build` | Type-check and build production bundle to `dist/` |
| `preview` | `vite preview` | Preview production build locally |
| `prepare` | `lefthook install` | Install git hooks (runs automatically after `pnpm install`) |

**Sources:** [package.json:15-24]()

### Running Development Servers

For full-stack development, run both servers in separate terminals:

**Terminal 1 - Frontend:**
```bash
pnpm run dev
```

**Terminal 2 - Backend:**
```bash
pnpm run dev:server
```

The Vite dev server will be available at `http://localhost:5173` and will proxy API requests to the backend at `http://localhost:38001`.

**Sources:** [package.json:21-22]()

## Quality Enforcement System

### Automated Quality Gates

```mermaid
graph LR
    subgraph PreInstall["Installation Phase"]
        PNPMInstall["pnpm install"]
        PrepareScript["prepare script"]
        LefthookInstall["lefthook install"]
    end
    
    subgraph PreCommitGate["Pre-Commit Gate"]
        GitAdd["git add"]
        LefthookPre["lefthook pre-commit"]
        
        subgraph Checks["Parallel Checks"]
            ESLint["eslint<br/>(*.ts, *.tsx)"]
            Prettier["prettier<br/>(auto-stages fixes)"]
            TSC["tsc --noEmit<br/>(*.ts, *.tsx)"]
            YAMLLint["yaml-lint<br/>(*.yaml, *.yml)"]
            TaploCheck["taplo check<br/>(*.toml)"]
            CSpell["cspell<br/>(spell check)"]
        end
        
        AllPass{"All checks<br/>pass?"}
    end
    
    subgraph CommitMsgGate["Commit Message Gate"]
        GitCommit["git commit"]
        LefthookMsg["lefthook commit-msg"]
        Commitlint["commitlint<br/>(conventional commits)"]
        MsgValid{"Message<br/>valid?"}
    end
    
    CommitSuccess["Commit Success"]
    CommitFail["Commit Blocked"]
    
    PNPMInstall --> PrepareScript
    PrepareScript --> LefthookInstall
    
    GitAdd --> LefthookPre
    LefthookPre --> Checks
    Checks --> AllPass
    AllPass -->|Yes| GitCommit
    AllPass -->|No| CommitFail
    
    GitCommit --> LefthookMsg
    LefthookMsg --> Commitlint
    Commitlint --> MsgValid
    MsgValid -->|Yes| CommitSuccess
    MsgValid -->|No| CommitFail
```

**Sources:** [lefthook.yml:1-28](), [package.json:16]()

### Git Hook Configuration

The repository uses Lefthook for managing git hooks, configured in [lefthook.yml:1-28](). Hooks are automatically installed when running `pnpm install` via the `prepare` script at [package.json:16]().

**Pre-commit hooks** ([lefthook.yml:6-28]()):
- Run in parallel to reduce wait time
- Check specific file globs to avoid unnecessary work
- Auto-stage fixes from Prettier via `stage_fixed: true`
- Block commit if any check fails

**Commit-msg hook** ([lefthook.yml:1-4]()):
- Validates commit message format using Commitlint
- Enforces conventional commit format (e.g., `feat:`, `fix:`, `docs:`)

**Sources:** [lefthook.yml:1-28]()

## File Patterns and Ignored Files

### Version Control Exclusions

The [.gitignore:1-31]() file excludes:

| Pattern | Purpose |
|---------|---------|
| `node_modules` | Frontend dependencies (installed via pnpm) |
| `dist`, `dist-ssr` | Build output directories |
| `/agent/.venv/` | Python virtual environment |
| `*.local`, `.env` | Local configuration and secrets |
| `/scratch/` | Temporary development files |
| `logs`, `*.log` | Log files |
| `tsconfig.tsbuildinfo` | TypeScript incremental build cache |
| `*.tgz` | Package tarballs |

**Sources:** [.gitignore:1-31]()

## Quick Reference

### Common Development Tasks

| Task | Command |
|------|---------|
| Install all dependencies | `pnpm install` |
| Start frontend dev server | `pnpm run dev` |
| Start backend dev server | `pnpm run dev:server` |
| Type check TypeScript | `pnpm run typecheck` |
| Lint code | `pnpm run lint` |
| Auto-fix linting issues | `pnpm run lint-fix` |
| Format all code | `pnpm run format .` |
| Build for production | `pnpm run build` |
| Preview production build | `pnpm run preview` |

**Sources:** [package.json:15-24]()

### File Type Handling

The quality enforcement system processes different file types:

```mermaid
graph LR
    subgraph FileTypes["File Types"]
        TS["TypeScript/JavaScript<br/>(*.ts, *.tsx, *.js, *.jsx)"]
        Markup["Markup/Data<br/>(*.json, *.md, *.css)"]
        Config["Config Files<br/>(*.yaml, *.yml, *.toml)"]
    end
    
    subgraph Tools["Quality Tools"]
        ESLint["ESLint"]
        Prettier["Prettier"]
        TSC["TypeScript Compiler"]
        YAMLLint["yaml-lint"]
        Taplo["@taplo/cli"]
        CSpell["cspell"]
    end
    
    TS --> ESLint
    TS --> Prettier
    TS --> TSC
    TS --> CSpell
    
    Markup --> Prettier
    Markup --> CSpell
    
    Config --> YAMLLint
    Config --> Taplo
```

**Sources:** [lefthook.yml:9-27](), [eslint.config.ts:22]()

## Next Steps

For detailed information on specific workflow aspects:

- **Code Quality Configuration**: See [Code Quality Tools](#6.1) for ESLint, Prettier, and TypeScript configuration details
- **Git Conventions**: See [Git Hooks & Commit Standards](#6.2) for commit message format and hook implementation
- **Package Management**: See [Dependency Management](#6.3) for pnpm and uv usage, lockfile management, and dependency updates
- **Build Process**: See [Build Process](#7.1) for production build configuration
- **CI/CD**: See [CI/CD Pipeline](#7.2) for automated testing and deployment

**Sources:** [package.json:1-96](), [lefthook.yml:1-28](), [eslint.config.ts:1-59]()

---


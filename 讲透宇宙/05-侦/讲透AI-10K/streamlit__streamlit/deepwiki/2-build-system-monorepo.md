<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 2 Build System & Monorepo · fetched 2026-11-19 -->

# Build System & Monorepo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [NOTICES](NOTICES)
- [e2e_playwright/st_dataframe_styler_support.py](e2e_playwright/st_dataframe_styler_support.py)
- [frontend/app/package.json](frontend/app/package.json)
- [frontend/component-lib/package.json](frontend/component-lib/package.json)
- [frontend/component-v2-lib/package.json](frontend/component-v2-lib/package.json)
- [frontend/connection/package.json](frontend/connection/package.json)
- [frontend/eslint-plugin-streamlit-custom/package.json](frontend/eslint-plugin-streamlit-custom/package.json)
- [frontend/lib/package.json](frontend/lib/package.json)
- [frontend/package.json](frontend/package.json)
- [frontend/protobuf/package.json](frontend/protobuf/package.json)
- [frontend/typescript-config/package.json](frontend/typescript-config/package.json)
- [frontend/utils/package.json](frontend/utils/package.json)
- [frontend/yarn.lock](frontend/yarn.lock)
- [lib/pyproject.toml](lib/pyproject.toml)
- [lib/streamlit/git_util.py](lib/streamlit/git_util.py)
- [lib/streamlit/runtime/caching/hashing.py](lib/streamlit/runtime/caching/hashing.py)
- [lib/tests/streamlit/git_util_test.py](lib/tests/streamlit/git_util_test.py)
- [lib/tests/streamlit/runtime/caching/hashing_test.py](lib/tests/streamlit/runtime/caching/hashing_test.py)
- [proto/streamlit/proto/BackMsg.proto](proto/streamlit/proto/BackMsg.proto)
- [proto/streamlit/proto/ForwardMsg.proto](proto/streamlit/proto/ForwardMsg.proto)
- [proto/streamlit/proto/GitInfo.proto](proto/streamlit/proto/GitInfo.proto)
- [pyproject.toml](pyproject.toml)
- [scripts/audit_frontend_licenses.py](scripts/audit_frontend_licenses.py)
- [scripts/check_license_headers.py](scripts/check_license_headers.py)
- [uv.lock](uv.lock)

</details>



This page provides an overview of Streamlit's hybrid build system architecture, which combines a Python backend package with a TypeScript/React frontend monorepo [pyproject.toml:26-34](), [frontend/package.json:5-15](). The build system orchestrates dependency management, code generation, compilation, and packaging across both ecosystems.

For detailed technical dives into specific areas, see the child pages:
- For frontend workspaces, Vite configurations, and linting/bundling, see [Frontend Workspaces & Vite Build](#2.1).
- For `uv`-based dependency management, Makefile target orchestration, and release scripts, see [Python Packaging, Make Targets & Release Scripts](#2.2).

---

## 1. Overview & Monorepo Architecture

Streamlit uses a dual-language monorepo structure that requires coordinated building of both Python and JavaScript components. The build system manages:

- **Python Package**: Core Streamlit library (`lib/streamlit/`) with backend logic [pyproject.toml:59]().
- **Frontend Monorepo**: Multiple TypeScript packages managed by Yarn workspaces [frontend/package.json:5-15]().
- **Protocol Buffers**: Shared message definitions in `proto/` compiled for both languages [Makefile:100-127]().
- **Static Asset Integration**: Frontend build artifacts from `frontend/app/build/` embedded in `lib/streamlit/static/` [Makefile:88]().

### Monorepo Structure

```mermaid
graph TB
    subgraph Root["Repository Root"]
        Makefile["Makefile"]
        ProtoDir["proto/streamlit/proto/*.proto"]
        PyProject["pyproject.toml"]
    end
    
    subgraph Frontend["frontend/ (Yarn Workspace Root)"]
        FrontendPkg["package.json"]
        
        subgraph Packages["Workspace Packages"]
            App["app/@streamlit/app"]
            Lib["lib/@streamlit/lib"]
            Connection["connection/@streamlit/connection"]
            Protobuf["protobuf/@streamlit/protobuf"]
            Utils["utils/@streamlit/utils"]
            CompV2["component-v2-lib/@streamlit/component-v2-lib"]
        end
    end
    
    subgraph Python["lib/ (Core Package)"]
        LibPyProject["lib/pyproject.toml"]
        StreamlitPkg["streamlit/"]
        StaticDir["streamlit/static/"]
        ProtoPy["streamlit/proto/*_pb2.py"]
    end
    
    Makefile -->|"make frontend"| FrontendPkg
    Makefile -->|"make protobuf"| ProtoDir
    
    ProtoDir -->|"uv run protoc"| ProtoPy
    ProtoDir -->|"yarn generate-protobuf"| Protobuf
    
    App -->|"rsync"| StaticDir
    
    App -.->|"workspace:^"| Lib
    Lib -.->|"workspace:^"| Protobuf
```

Sources: [Makefile:1-135](), [frontend/package.json:1-15](), [pyproject.toml:26-60](), [lib/pyproject.toml:1-25]()

---

## 2. Makefile Build Orchestration & Python Packaging

The [Makefile:1-849]() serves as the central build coordinator using `/bin/bash` [Makefile:17](). It handles environment initialization, protobuf compilation, dependency synchronization, and frontend bundling.

### Core Build Targets

| Target | File:Line | Purpose | Key Commands |
|--------|-----------|---------|--------------|
| `init` | [Makefile:72-75]() | Full environment setup | `python-init`, `frontend-init`, `protobuf` |
| `protobuf` | [Makefile:106-128]() | Recompile all Protos | `uv run protoc` (Python) + `yarn` (JS/TS) |
| `python-init` | [Makefile:147-170]() | Setup Python dev env | `uv sync` |
| `clean` | [Makefile:77-105]() | Wipe all build artifacts | `rm -rf lib/streamlit/static`, `node_modules`, etc. |

For deep details on `uv` dependency groups, `lib/pyproject.toml`, and release scripts in `scripts/`, see [Python Packaging, Make Targets & Release Scripts](#2.2).

Sources: [Makefile:1-170]()

---

## 3. Frontend Workspaces & Vite Build

Streamlit manages its TypeScript packages using Yarn 4 workspaces [frontend/package.json:5-15]() and leverages Vite for rapid asset bundling and compilation [frontend/lib/package.json:26]().

### Workspace Summary
- **@streamlit/app**: Main React entry point [frontend/app/package.json:2]().
- **@streamlit/lib**: Core UI component library [frontend/lib/package.json:2]().
- **@streamlit/connection**: WebSocket and API communication logic [frontend/connection/package.json:2]().
- **@streamlit/protobuf**: Generated protocol buffer types [frontend/protobuf/package.json:2]().
- **@streamlit/utils**: Shared frontend utilities [frontend/utils/package.json:2]().
- **@streamlit/component-v2-lib**: Components v2 library.

For details on Vite bundling, memory limits, and oxlint/eslint tooling, see [Frontend Workspaces & Vite Build](#2.1).

Sources: [frontend/package.json:1-94](), [frontend/lib/package.json:1-37](), [frontend/app/package.json:1-23]()

---

## 4. Code Quality & Linting

Streamlit enforces strict code quality across both the Python and TypeScript codebases via pre-commit hooks and dedicated linters [.pre-commit-config.yaml:21-125]().

| Tool | Scope | Command |
|------|-------|---------|
| **Ruff** | Python Lint/Format | `uv run ruff check` [.pre-commit-config.yaml:22-32]() |
| **Oxlint** | Frontend Lint | `yarn oxlint` [frontend/package.json:24]() |
| **Oxfmt** | Frontend Format | `yarn workspaces foreach run format` [frontend/package.json:22]() |
| **Buf** | Protobuf Lint | `yarn buf lint ../proto` [Makefile:136-141]() |

Sources: [Makefile:136-146](), [frontend/package.json:22-28](), [.pre-commit-config.yaml:21-125]()

---


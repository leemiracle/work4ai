<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/mcp-run-python · page 10 Configuration · fetched 2026-11-25 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/deno/deno.jsonc](mcp_run_python/deno/deno.jsonc)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of all configuration files in the mcp-run-python project and how they affect system behavior. Configuration is split between Python-side settings ([pyproject.toml]()) and Deno-side settings ([deno.jsonc]()). For detailed information about specific configuration files, see [Python Configuration](#9.1) and [Deno Configuration](#9.2).

## Configuration File Overview

The mcp-run-python project uses two primary configuration files:

| Configuration File | Language | Purpose | Location |
|-------------------|----------|---------|----------|
| `pyproject.toml` | Python | Build system, dependencies, tooling, CLI entrypoint | Repository root |
| `deno.jsonc` | Deno/TypeScript | Deno runtime, imports, tasks, compiler options | `mcp_run_python/deno/` |

These configuration files control different aspects of the system lifecycle:

```mermaid
graph TB
    subgraph "Configuration Files"
        PyProject["pyproject.toml<br/>(Python)"]
        DenoConfig["deno.jsonc<br/>(Deno)"]
    end
    
    subgraph "Build Time"
        BuildSystem["uv_build<br/>Build Backend"]
        Dependencies["Python Dependencies<br/>mcp>=1.13.1"]
        DevDeps["Development Tools<br/>ruff, basedpyright, pytest"]
        CodeQuality["Code Quality Rules<br/>ruff.lint, basedpyright"]
    end
    
    subgraph "Runtime"
        CLI["CLI Entrypoint<br/>mcp-run-python"]
        DenoRuntime["Deno Runtime<br/>main.ts"]
        Imports["NPM/JSR Imports<br/>@modelcontextprotocol/sdk<br/>pyodide"]
        CompilerOpts["TypeScript Compilation<br/>noUncheckedIndexedAccess"]
        Tasks["Development Tasks<br/>dev, lint, typecheck"]
    end
    
    PyProject --> BuildSystem
    PyProject --> Dependencies
    PyProject --> DevDeps
    PyProject --> CodeQuality
    PyProject --> CLI
    
    DenoConfig --> DenoRuntime
    DenoConfig --> Imports
    DenoConfig --> CompilerOpts
    DenoConfig --> Tasks
```

**Sources:** [pyproject.toml:1-91](), [mcp_run_python/deno/deno.jsonc:1-31]()

## Configuration Hierarchy

Configuration settings flow through the system in two distinct phases:

### Build-Time Configuration

Build-time configuration from `pyproject.toml` controls how the Python package is built and what dependencies are included:

```mermaid
graph LR
    subgraph "pyproject.toml Sections"
        BuildBackend["[build-system]<br/>uv_build>=0.8.10"]
        Project["[project]<br/>name, version, dependencies"]
        ToolUvBuild["[tool.uv.build-backend]<br/>module-name, source-exclude"]
        Scripts["[project.scripts]<br/>mcp-run-python entrypoint"]
    end
    
    subgraph "Build Process"
        UvBuild["uv build"]
        Wheel["Python Wheel<br/>mcp-run-python-*.whl"]
    end
    
    subgraph "Installation"
        Install["pip/uv install"]
        SitePackages["site-packages/<br/>mcp_run_python/"]
        CLICommand["mcp-run-python<br/>command"]
    end
    
    BuildBackend --> UvBuild
    Project --> UvBuild
    ToolUvBuild --> UvBuild
    UvBuild --> Wheel
    
    Wheel --> Install
    Install --> SitePackages
    Scripts --> CLICommand
    CLICommand --> SitePackages
```

**Sources:** [pyproject.toml:1-4](), [pyproject.toml:5-33](), [pyproject.toml:40-44](), [pyproject.toml:60-61]()

### Runtime Configuration

Runtime configuration from `deno.jsonc` controls how the Deno-based MCP server executes:

```mermaid
graph TB
    subgraph "deno.jsonc Sections"
        Exports["exports<br/>./src/main.ts"]
        Imports["imports<br/>@modelcontextprotocol/sdk<br/>pyodide"]
        CompilerOpts["compilerOptions<br/>noUncheckedIndexedAccess"]
        Tasks["tasks<br/>dev, lint, typecheck"]
    end
    
    subgraph "Runtime Behavior"
        MainEntry["main.ts Entry Point"]
        MCPSDKImport["MCP SDK Import<br/>npm:@modelcontextprotocol/sdk"]
        PyodideImport["Pyodide Import<br/>npm:pyodide@0.28.2"]
        TypeCheck["TypeScript Checking<br/>Strict Index Access"]
    end
    
    subgraph "Development Workflow"
        DenoRun["deno run -N -R -W"]
        DenoLint["deno lint"]
        DenoCheck["deno check src"]
    end
    
    Exports --> MainEntry
    Imports --> MCPSDKImport
    Imports --> PyodideImport
    CompilerOpts --> TypeCheck
    
    Tasks --> DenoRun
    Tasks --> DenoLint
    Tasks --> DenoCheck
    
    MainEntry --> DenoRun
```

**Sources:** [mcp_run_python/deno/deno.jsonc:5-7](), [mcp_run_python/deno/deno.jsonc:17-23](), [mcp_run_python/deno/deno.jsonc:8-10](), [mcp_run_python/deno/deno.jsonc:11-16]()

## Configuration Impact on System Components

The following diagram shows how configuration settings affect different system components:

```mermaid
graph TB
    subgraph "Python Configuration Impact"
        PyProjDeps["[project.dependencies]<br/>mcp>=1.13.1"]
        PyProjScripts["[project.scripts]<br/>mcp-run-python CLI"]
        RuffConfig["[tool.ruff]<br/>line-length=120<br/>target-version=py310"]
        BasedpyrightConfig["[tool.basedpyright]<br/>typeCheckingMode=strict"]
        DevDepsGroup["[dependency-groups]<br/>dev dependencies"]
    end
    
    subgraph "Affected Components"
        MCPLib["mcp library<br/>Used by main.py, code_sandbox.py"]
        CLIModule["_cli.py<br/>CLI implementation"]
        LintingRules["ruff linting<br/>Applied to all Python code"]
        TypeChecking["basedpyright<br/>Applied to build/, mcp_run_python/, tests/"]
        TestEnv["pytest environment<br/>With coverage>=7.10.6"]
    end
    
    PyProjDeps --> MCPLib
    PyProjScripts --> CLIModule
    RuffConfig --> LintingRules
    BasedpyrightConfig --> TypeChecking
    DevDepsGroup --> TestEnv
    
    subgraph "Deno Configuration Impact"
        DenoImports["imports<br/>@modelcontextprotocol/sdk<br/>pyodide@0.28.2"]
        DenoNodeModules["nodeModulesDir: auto"]
        DenoCompiler["compilerOptions<br/>noUncheckedIndexedAccess"]
        DenoFmt["fmt<br/>lineWidth=120<br/>singleQuote=true"]
    end
    
    subgraph "Deno Affected Components"
        MainTS["src/main.ts<br/>MCP server"]
        RunCodeTS["src/runCode.ts<br/>Pyodide wrapper"]
        NodeModulesDir["node_modules/<br/>NPM packages"]
        TSCompilation["TypeScript compiler<br/>Strict index checks"]
        DenoFormatter["deno fmt<br/>Code formatting"]
    end
    
    DenoImports --> MainTS
    DenoImports --> RunCodeTS
    DenoNodeModules --> NodeModulesDir
    DenoCompiler --> TSCompilation
    DenoFmt --> DenoFormatter
```

**Sources:** [pyproject.toml:33](), [pyproject.toml:60-61](), [pyproject.toml:63-78](), [pyproject.toml:79-91](), [pyproject.toml:46-58](), [mcp_run_python/deno/deno.jsonc:17-23](), [mcp_run_python/deno/deno.jsonc:4](), [mcp_run_python/deno/deno.jsonc:8-10](), [mcp_run_python/deno/deno.jsonc:24-29]()

## Key Configuration Settings

### Python Package Metadata

The `[project]` section in `pyproject.toml` defines core package metadata:

| Setting | Value | Purpose |
|---------|-------|---------|
| `name` | `"mcp-run-python"` | Package name on PyPI |
| `version` | `"0.0.21"` | Current version number |
| `requires-python` | `">=3.10"` | Minimum Python version |
| `dependencies` | `["mcp>=1.13.1"]` | Runtime dependencies |

**Sources:** [pyproject.toml:6-33]()

### Build Backend Configuration

The `[tool.uv.build-backend]` section controls package building:

| Setting | Value | Purpose |
|---------|-------|---------|
| `module-name` | `"mcp_run_python"` | Python module name |
| `module-root` | `""` | Module location (root) |
| `source-exclude` | `["node_modules"]` | Excluded from source distribution |
| `wheel-exclude` | `["node_modules"]` | Excluded from wheel |

**Sources:** [pyproject.toml:40-44]()

### CLI Entry Point

The `[project.scripts]` section defines the command-line interface:

```toml
[project.scripts]
mcp-run-python = "mcp_run_python._cli:cli"
```

This creates the `mcp-run-python` command that invokes the `cli()` function in [mcp_run_python/_cli.py]().

**Sources:** [pyproject.toml:60-61]()

### Code Quality Configuration

Code quality tools are configured in the `[tool.ruff]` and `[tool.basedpyright]` sections:

#### Ruff Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| `line-length` | `120` | Maximum line length |
| `target-version` | `"py310"` | Target Python version |
| `extend-select` | `["Q", "RUF100", "C90", "UP", "I"]` | Enabled linting rules |
| `quote-style` | `"single"` | Use single quotes |

**Sources:** [pyproject.toml:63-78]()

#### Basedpyright Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| `pythonVersion` | `"3.10"` | Target Python version |
| `typeCheckingMode` | `"strict"` | Strict type checking |
| `include` | `["build", "mcp_run_python", "tests", "examples"]` | Type-checked directories |

**Sources:** [pyproject.toml:79-91]()

### Deno Runtime Configuration

The `deno.jsonc` file configures the Deno runtime environment:

#### Imports Configuration

The `imports` section maps module specifiers to actual package locations:

```json
"imports": {
  "@modelcontextprotocol/sdk": "npm:@modelcontextprotocol/sdk@^1.17.5",
  "@std/cli": "jsr:@std/cli@^1.0.15",
  "@std/path": "jsr:@std/path@^1.0.8",
  "pyodide": "npm:pyodide@0.28.2",
  "zod": "npm:zod@^3.24.4"
}
```

This allows TypeScript files to import using simple specifiers like `import { Server } from '@modelcontextprotocol/sdk/server/index.js'`.

**Sources:** [mcp_run_python/deno/deno.jsonc:17-23]()

#### Compiler Options

| Setting | Value | Purpose |
|---------|-------|---------|
| `noUncheckedIndexedAccess` | `true` | Require index access checks |

**Sources:** [mcp_run_python/deno/deno.jsonc:8-10]()

#### Development Tasks

The `tasks` section defines common development commands:

| Task | Command | Purpose |
|------|---------|---------|
| `dev` | `deno run -N -R=node_modules -W=node_modules src/main.ts` | Run server with permissions |
| `lint` | `deno lint` | Lint TypeScript code |
| `typecheck` | `deno check src` | Type-check TypeScript |
| `format` | `deno fmt` | Format TypeScript code |

**Sources:** [mcp_run_python/deno/deno.jsonc:11-16]()

## Configuration Validation and Constraints

The following constraints are enforced across configuration files:

```mermaid
graph TB
    subgraph "Version Constraints"
        PythonVersion["Python >=3.10<br/>pyproject.toml:32"]
        MCPVersion["mcp >=1.13.1<br/>pyproject.toml:33"]
        MCPSDKVersion["@modelcontextprotocol/sdk ^1.17.5<br/>deno.jsonc:18"]
        PyodideVersion["pyodide 0.28.2<br/>deno.jsonc:21"]
    end
    
    subgraph "Code Quality Constraints"
        LineLength["Line Length = 120<br/>Both configs"]
        QuoteStyle["Single Quotes<br/>Both configs"]
        TypeStrictness["Strict Type Checking<br/>basedpyright + Deno"]
    end
    
    subgraph "Compatibility"
        CrossLang["Python ↔ TypeScript<br/>Communication"]
        ProtocolVersion["MCP Protocol Version<br/>Alignment"]
    end
    
    MCPVersion --> CrossLang
    MCPSDKVersion --> CrossLang
    CrossLang --> ProtocolVersion
    
    PythonVersion --> TypeStrictness
    
    PyodideVersion --> PythonVersion
```

**Sources:** [pyproject.toml:32-33](), [pyproject.toml:64](), [pyproject.toml:77](), [pyproject.toml:79-82](), [mcp_run_python/deno/deno.jsonc:8-10](), [mcp_run_python/deno/deno.jsonc:18](), [mcp_run_python/deno/deno.jsonc:21](), [mcp_run_python/deno/deno.jsonc:25-26]()

## Configuration-Driven System Behavior

Configuration settings directly influence system behavior at multiple levels:

### Dependency Resolution

The `dependencies` in `pyproject.toml` and `imports` in `deno.jsonc` determine which external libraries are available:

- Python runtime: `mcp>=1.13.1` provides the `ClientSession` used in [mcp_run_python/main.py]() and [mcp_run_python/code_sandbox.py]()
- Deno runtime: `@modelcontextprotocol/sdk` provides the `Server` class used in [mcp_run_python/deno/src/main.ts]()
- Pyodide: Version `0.28.2` determines which Python features and packages are available in the sandbox

### Build Artifacts

The `[tool.uv.build-backend]` configuration controls what gets included in the distributed wheel:

- `source-exclude` and `wheel-exclude` prevent `node_modules/` from being packaged
- `module-name` sets the installed module to `mcp_run_python`
- `module-root` indicates the package is at the repository root

### Development Workflow

Configuration files enable a consistent development workflow:

- `pyproject.toml` defines development dependencies that are installed via `uv sync --dev`
- `deno.jsonc` tasks provide shortcuts for common operations: `deno task dev`, `deno task lint`
- Pre-commit hooks (configured elsewhere) enforce `ruff` and `basedpyright` rules from `pyproject.toml`

**Sources:** [pyproject.toml:33](), [pyproject.toml:40-44](), [pyproject.toml:46-58](), [mcp_run_python/deno/deno.jsonc:11-16](), [mcp_run_python/deno/deno.jsonc:17-23]()

## See Also

- [Python Configuration](#9.1) - Detailed breakdown of `pyproject.toml` settings
- [Deno Configuration](#9.2) - Detailed breakdown of `deno.jsonc` settings
- [Build System](#7.2) - How configuration affects the build process
- [Development Guide](#7) - Using configuration in development workflows

---


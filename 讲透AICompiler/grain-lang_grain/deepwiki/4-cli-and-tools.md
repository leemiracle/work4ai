<!-- source: DeepWiki mcp.deepwiki.com · repo grain-lang/grain · page 4 CLI and Tools · fetched 2026-11-17 -->

# CLI and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/bin/exec.js](cli/bin/exec.js)
- [cli/bin/grain.js](cli/bin/grain.js)
- [cli/bin/grainc.js](cli/bin/grainc.js)
- [cli/bin/graindoc.js](cli/bin/graindoc.js)
- [cli/bin/grainformat.js](cli/bin/grainformat.js)
- [cli/bin/pkg.js](cli/bin/pkg.js)
- [cli/package.json](cli/package.json)
- [compiler/CHANGELOG.md](compiler/CHANGELOG.md)
- [compiler/dune-project](compiler/dune-project)
- [compiler/esy.json](compiler/esy.json)
- [compiler/package.json](compiler/package.json)
- [package.json](package.json)
- [stdlib/CHANGELOG.md](stdlib/CHANGELOG.md)
- [stdlib/package.json](stdlib/package.json)

</details>



This page documents the command-line interface (CLI) and associated tools for the Grain programming language. It covers the CLI commands, options, and how they interact with various tools such as the compiler, formatter, documentation generator, and language server.

## Overview

The Grain CLI provides a unified interface to the various tools in the Grain ecosystem. It's implemented in JavaScript and runs on Node.js, providing a consistent interface to the underlying Grain tools, which are implemented in OCaml and compiled to both native executables and JavaScript.

### CLI Architecture Diagram

```mermaid
flowchart TD
    grainCLI["grain CLI"] --> grainCompile["grain compile"]
    grainCLI --> grainRun["grain run"]
    grainCLI --> grainDoc["grain doc"]
    grainCLI --> grainFormat["grain format"]
    grainCLI --> grainLSP["grain lsp"]
    
    grainCompile --> graincExe["grainc executable"]
    grainRun --> graincExe
    grainRun --> wasmRuntime["WebAssembly Runtime"]
    grainDoc --> graindocExe["graindoc executable"]
    grainFormat --> grainformatExe["grainformat executable"]
    grainLSP --> grainlspExe["grainlsp executable"]
    
    graincExe --> wasmFile["WebAssembly (.wasm)"]
    wasmRuntime --> wasmFile
```

Sources: [cli/bin/grain.js](), [cli/package.json](), [compiler/esy.json:4-22]()

## The `grain` Command Structure

The main `grain` command serves as the entry point for all Grain operations. When invoked without a subcommand, it defaults to compiling and running a Grain program.

### Subcommands

| Command | Description |
| ------- | ----------- |
| `compile` | Compile a Grain program into WebAssembly |
| `run` | Run a compiled WebAssembly file |
| `lsp` | Start the Grain Language Server Protocol server |
| `doc` | Generate documentation for a Grain file or directory |
| `format` | Format a Grain file |

Sources: [cli/bin/grain.js:188-229]()

### Common Options

The `grain` command and its subcommands support various global options:

| Option | Description |
| ------ | ----------- |
| `-I, --include-dirs <dirs>` | Add additional dependency include directories |
| `-S, --stdlib <path>` | Override the standard library with your own |
| `--initial-memory-pages <size>` | Initial number of WebAssembly memory pages |
| `--maximum-memory-pages <size>` | Maximum number of WebAssembly memory pages |
| `--release` | Compile using the release profile (production mode) |
| `--debug` | Compile with debugging information |
| `--wat` | Additionally produce a WebAssembly Text (.wat) file |
| `--verbose` | Print information at various stages of compilation |
| `--no-color` | Disable colored output |
| `--no-wasm-tail-call` | Disables tail-call optimization |
| `--no-gc` | Turn off reference counting garbage collection |

Sources: [cli/bin/grain.js:86-153]()

## Compiling Grain Programs

The `grain compile` command compiles a Grain program into a WebAssembly module.

```
grain compile [options] <file>
```

### Compilation-Specific Options

| Option | Description |
| ------ | ----------- |
| `-o <filename>` | Output filename |
| `--single-file` | Compile a single file without compiling dependencies |
| `--use-start-section` | Replaces the _start export with a start section during linking |
| `--no-link` | Disable static linking |

Sources: [cli/bin/grain.js:192-201]()

### Compilation Process Diagram

```mermaid
flowchart LR
    grainFile[".gr File"] --> grainCompile["grain compile"]
    grainCompile --> execGrainc["execGrainc()"]
    execGrainc --> graincExe["grainc.exe/js"]
    graincExe --> wasmOutput["WebAssembly (.wasm)"]
```

Sources: [cli/bin/exec.js:40-49]()

## Running Grain Programs

The `grain run` command executes a compiled WebAssembly module.

```
grain run [options] <file>
```

### Runtime Options

| Option | Description |
| ------ | ----------- |
| `--dir <dir...>` | Directory to preopen for WASI access |
| `--env <env...>` | WASI environment variables |

Sources: [cli/bin/grain.js:204-208](), [cli/bin/exec.js:139-150]()

### Execution Flow Diagram

```mermaid
flowchart TD
    userCode["User Code (.gr)"] --> grainCommand["grain program.gr"]
    grainCommand --> execGrainc["execGrainc()"]
    execGrainc --> graincExe["grainc.exe/js"]
    graincExe --> wasmFile["program.wasm"]
    wasmFile --> execGrainrun["execGrainrun()"]
    execGrainrun --> grainrunJs["grainrun.js"]
    grainrunJs --> programOutput["Program Output"]
```

Sources: [cli/bin/grain.js:173-186](), [cli/bin/exec.js:132-166]()

## Documentation Generation

The `grain doc` command generates documentation from doc comments in Grain files.

```
grain doc [options] <file|dir>
```

### Documentation Options

| Option | Description |
| ------ | ----------- |
| `--current-version <version>` | Version used for `@since` and `@history` attributes |
| `-o <file\|dir>` | Output file or directory |

Sources: [cli/bin/grain.js:216-223](), [cli/bin/exec.js:66-75]()

## Code Formatting

The `grain format` command formats Grain code according to the language style guide.

```
grain format [options] <file|dir>
```

### Formatting Options

| Option | Description |
| ------ | ----------- |
| `-o <file\|dir>` | Output file or directory |

Sources: [cli/bin/grain.js:226-229](), [cli/bin/exec.js:92-101]()

## Language Server Protocol (LSP)

The `grain lsp` command starts a Language Server Protocol server that editors can connect to.

```
grain lsp
```

This provides language features like code completion, hover information, and jump-to-definition in editors that support the Language Server Protocol.

Sources: [cli/bin/grain.js:210-213](), [cli/bin/exec.js:118-122]()

## Implementation Details

The Grain CLI is implemented as a JavaScript wrapper around several core tools. Each command is mapped to a corresponding executable that performs the actual work.

### Tool Implementation Flow

```mermaid
flowchart TD
    grainJs["grain.js (Command Parsing)"] --> execJs["exec.js (Tool Execution)"]
    
    execJs --> execGrainc["execGrainc()"]
    execJs --> execGraindoc["execGraindoc()"]
    execJs --> execGrainformat["execGrainformat()"]
    execJs --> execGrainlsp["execGrainlsp()"]
    execJs --> execGrainrun["execGrainrun()"]
    
    execGrainc --> getGrainc["getGrainc()"]
    execGraindoc --> getGraindoc["getGraindoc()"]
    execGrainformat --> getGrainformat["getGrainformat()"]
    execGrainlsp --> getGrainlsp["getGrainlsp()"]
    execGrainrun --> getGrainrun["getGrainrun()"]
    
    getGrainc --> grainc["grainc.exe (native or js)"]
    getGraindoc --> graindoc["graindoc.exe (native or js)"]
    getGrainformat --> grainformat["grainformat.exe (native or js)"]
    getGrainlsp --> grainlsp["grainlsp.exe (native or js)"]
    getGrainrun --> grainrun["grainrun.js"]
```

Sources: [cli/bin/grain.js](), [cli/bin/exec.js:25-39](), [cli/bin/exec.js:51-65](), [cli/bin/exec.js:77-91](), [cli/bin/exec.js:103-116](), [cli/bin/exec.js:124-130]()

### Executable Resolution

The CLI is designed to work with either native executables or JavaScript versions of the tools:

1. First, it attempts to use the native executable (e.g., `grainc.exe`)
2. If the native executable isn't available, it falls back to the JavaScript version (e.g., `grainc.js`)

This flexibility allows the Grain tools to run in various environments, including those without native compilation support.

```javascript
function getGrainc() {
  const grainc = path.join(__dirname, "grainc.exe");

  if (process.pkg || !fs.existsSync(grainc)) {
    const node = process.execPath;
    const grainc_js = path.join(__dirname, "grainc.js");
    return `"${node}" ${grainc_js}`;
  }

  return `${grainc}`;
}
```

Sources: [cli/bin/exec.js:25-39]()

## Package Structure

The Grain CLI and tools are distributed as npm packages:

```mermaid
flowchart TD
    npmPackage["@grain/cli (npm package)"] --> grainJs["grain.js"]
    npmPackage --> execJs["exec.js"]
    npmPackage --> grainc["grainc.exe/js"]
    npmPackage --> graindoc["graindoc.exe/js"]
    npmPackage --> grainformat["grainformat.exe/js"]
    npmPackage --> grainlsp["grainlsp.exe/js"]
    npmPackage --> grainrun["grainrun.js"]
    npmPackage --> stdlib["@grain/stdlib dependency"]
```

Sources: [cli/package.json:19-21](), [cli/package.json:36-38](), [compiler/package.json:4-7]()

## Typical Workflow

A typical Grain development workflow using the CLI tools looks like:

1. Write Grain code in `.gr` files
2. Format code: `grain format myfile.gr -o myfile.gr`
3. Compile and run in one step: `grain myfile.gr`
4. Generate documentation: `grain doc myfile.gr -o docs/`
5. Use LSP for editor integration: `grain lsp`

This toolchain provides a complete development experience for working with the Grain language.

Sources: [cli/package.json](), [stdlib/package.json:31-32]()

---


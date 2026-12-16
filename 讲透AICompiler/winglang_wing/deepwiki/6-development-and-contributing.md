<!-- source: DeepWiki mcp.deepwiki.com · repo winglang/wing · page 6 Development and Contributing · fetched 2026-11-17 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/example.yml](.github/ISSUE_TEMPLATE/example.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/ISSUE_TEMPLATE/incident.yml](.github/ISSUE_TEMPLATE/incident.yml)
- [docs/api/05-language-reference.md](docs/api/05-language-reference.md)
- [docs/contributing/01-start-here/05-development.md](docs/contributing/01-start-here/05-development.md)
- [packages/@winglang/sdk/src/std/json_schema.ts](packages/@winglang/sdk/src/std/json_schema.ts)
- [packages/@winglang/wingc/src/json_schema_generator.rs](packages/@winglang/wingc/src/json_schema_generator.rs)
- [tests/valid/optionals.test.w](tests/valid/optionals.test.w)
- [tests/valid/struct_from_json.test.w](tests/valid/struct_from_json.test.w)
- [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/parameters/simple/parameters.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/parameters/simple/parameters.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md)

</details>



This page provides comprehensive information for developers who want to contribute to the Wing programming language project. It covers setting up your development environment, understanding the repository structure, following development workflows, and contributing code to the project.

For information about using Wing to build applications, see the [Getting Started](#1.2) page.

## Setting Up the Development Environment

To develop and contribute to Wing, you need to set up a local development environment with the following tools.

### Required Tools

| Tool | Version | Purpose |
|------|---------|---------|
| [Node.js](https://nodejs.org/) | v20 | Runtime for JavaScript components |
| [PNPM](https://pnpm.io/) | v8 | Package management |
| [Rust](https://www.rust-lang.org/) | Recent | Compiler development |
| [AWS CLI](https://aws.amazon.com/cli/) | - | Integration tests |
| [Terraform CLI](https://learn.hashicorp.com/terraform/getting-started/install.html) | - | Integration tests |
| [Docker](https://docs.docker.com/get-docker/) | - | Building grammar as WASM and running tests |

For Windows users, it's recommended to set up these tools within WSL (Windows Subsystem for Linux) as some scripts don't support Windows and expect Unix tooling.

### Installation Steps

1. Clone the repository:
```sh
git clone https://github.com/winglang/wing
cd wing
pnpm install
```

The first time you run `pnpm install` it may take extra time to install the [wasi-sdk](https://github.com/WebAssembly/wasi-sdk) which is needed to compile Wing for WASM.

### Verification

Verify that the tools are installed with the correct versions:

```sh
node --version    # Should be v20.x.x
pnpm --version    # Should be 8.x.x
rustc --version   # Should be recent version
```

Sources: [docs/contributing/01-start-here/05-development.md:9-89]()

## Repository Structure

The Wing project is organized as a monorepo with most packages located in the `packages` directory. The project uses [Turbo](https://turbo.build/repo) for task orchestration and [pnpm](https://pnpm.io/) for package management.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["winglang/wing"]
        Packages["packages/"]
        Tests["tests/"]
        Docs["docs/"]
        Tools["tools/"]
        
        Root --> Packages
        Root --> Tests
        Root --> Docs
        Root --> Tools
        
        subgraph "Key Packages"
            TreeSitter["@winglang/tree-sitter-wing<br>(Grammar)"]
            WingC["@winglang/wingc<br>(Compiler)"]
            SDK["@winglang/sdk<br>(Cloud Library)"]
            CLI["winglang<br>(CLI)"]
            VSCode["vscode-wing<br>(Extension)"]
        end
        
        Packages --> TreeSitter
        Packages --> WingC
        Packages --> SDK
        Packages --> CLI
        Packages --> VSCode
        
        Hangar["tools/hangar<br>(Testing Framework)"]
        Tools --> Hangar
    end
```

### Key Components

- **@winglang/tree-sitter-wing**: The Wing language grammar implementation using tree-sitter
- **@winglang/wingc**: The Wing compiler written in Rust
- **@winglang/sdk**: The Wing standard library and cloud resource abstractions
- **winglang**: The Wing CLI
- **vscode-wing**: The VSCode extension for Wing
- **tools/hangar**: Testing framework for end-to-end tests

Sources: [docs/contributing/01-start-here/05-development.md:146-158]()

## Build System

Wing uses a sophisticated build system to manage the complexity of its multiple packages and dependencies.

### Building the Project

To perform a full build (similar to what CI runs):

```sh
pnpm build
```

This will compile, lint, test, and package all modules.

```mermaid
flowchart TD
    Start["pnpm build"]
    Compile["Compile TypeScript and Rust"]
    Lint["Lint Code"]
    Test["Run Tests"]
    Package["Package Modules"]
    
    Start --> Compile
    Compile --> Lint
    Lint --> Test
    Test --> Package
    
    subgraph "Compilation Steps"
        CompileTS["Compile TypeScript<br>(SDK, CLI, Extension)"]
        CompileRust["Compile Rust<br>(Compiler, Language Server)"]
        CompileGrammar["Compile Grammar<br>(tree-sitter)"]
        
        Compile --> CompileTS
        Compile --> CompileRust
        Compile --> CompileGrammar
    end
```

Sources: [docs/contributing/01-start-here/05-development.md:91-100]()

### Using Turbo Commands

The project uses [Turbo](https://turbo.build/repo) to run commands across all code packages in the monorepo. Turbo commands in this document are structured as:

```sh
turbo <task>
# or
turbo <task> -F <project> -- <args>
```

- `pnpm turbo` can be used instead if Turbo is not installed globally
- `-F <project>` may be used to filter to a specific project (and its dependencies)
- Running `turbo <task>` inside of a project directory will automatically filter to that project
- Turbo caching is used to speed up builds. To force a rebuild, use `--force`

Sources: [docs/contributing/01-start-here/05-development.md:65-78]()

## Development Workflow

### Running Wing CLI During Development

The recommended development workflow is to use the `pnpm wing` command from the root of the repository:

```sh
pnpm wing -- <command> [arguments]
```

For example:

```sh
pnpm wing -- test tests/valid/optionals.test.w
```

This command runs the Wing CLI with the given arguments, ensuring that the CLI and its dependencies are built as needed.

When testing your changes locally, you can also compile changes and run the Wing CLI binary directly:

```sh
npx turbo compile -F winglang
./packages/winglang/bin/wing
```

Pro tip: Create a shell alias `alias mywing=/<PATH_TO_WING_REPO>/packages/winglang/bin/wing` to easily invoke your local version.

Sources: [docs/contributing/01-start-here/05-development.md:101-144]()

### Compilation Process

The Wing compiler (`wingc`) takes Wing source files (`.w`) and processes them in several steps:

1. Parsing: Using tree-sitter-wing to create an abstract syntax tree (AST)
2. Type checking: Ensuring correct types and phase separation (preflight/inflight)
3. Code generation: Producing deployable artifacts for different platforms

```mermaid
flowchart LR
    subgraph "Compilation Process"
        WingSource[".w Source Files"]
        Parser["Parser<br>(tree-sitter-wing)"]
        TypeCheck["Type Checking"]
        PhaseCheck["Phase Checking<br>(preflight/inflight)"]
        CodeGen["Code Generation"]
        
        WingSource --> Parser
        Parser --> TypeCheck
        TypeCheck --> PhaseCheck
        PhaseCheck --> CodeGen
        
        subgraph "Output Files"
            Terraform["Terraform Files<br>(main.tf.json)"]
            JavaScript["JavaScript Files<br>(inflight functions)"]
            Simulator["Simulator Files<br>(.wsim)"]
        end
        
        CodeGen --> Terraform
        CodeGen --> JavaScript
        CodeGen --> Simulator
    end
```

The compiler includes components like the JSON Schema Generator, which creates JSON schemas for structs in Wing code. These schemas are used for validation when converting between JSON and Wing structs.

Sources: [packages/@winglang/wingc/src/json_schema_generator.rs:1-157](), [packages/@winglang/sdk/src/std/json_schema.ts:1-123]()

## Testing Framework

### Running Tests

End-to-end tests are hosted under `tools/hangar`. To run the tests:

```sh
turbo wing:e2e
```

To run a single test:

```sh
pnpm wing -- test tests/valid/optionals.test.w
```

Test files can include specially formatted comments for additional test configuration, such as skipping tests on specific platforms:

```ts
/*\
skipPlatforms:
  - win32
  - darwin
\*/
```

This will skip the test on Windows and macOS when running in CI.

Sources: [docs/contributing/01-start-here/05-development.md:168-207]()

### Test Structure

Tests are organized into several categories:

- **Valid tests**: Tests that should compile and run successfully
- **Invalid tests**: Tests that should fail to compile with specific errors
- **Benchmarks**: Performance tests that track compilation and execution time

Test snapshots are used to verify the output of the compiler and ensure that changes don't inadvertently modify the generated code.

Sources: [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md:1-547](), [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md:1-528](), [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md:1-15]()

### Performance Benchmarks

Benchmark files are located in `examples/tests/valid/benchmarks`. To run the benchmarks:

```sh
turbo wing:bench
```

In CI, if these benchmarks regress too far from the current `main` branch, the build will fail.

Sources: [docs/contributing/01-start-here/05-development.md:208-217]()

## Working with Specific Components

### Working with the Compiler

To run the Rust tests in `wingc`:

```sh
turbo test -F @winglang/wingc
```

To run the compiler on a file:

```sh
pnpm wing -- compile <path to a .w file>
```

To check that your code passes all lints:

```sh
turbo lint -F @winglang/wingc
```

Sources: [docs/contributing/01-start-here/05-development.md:220-243]()

### Debugging the Compiler

To debug the Wing compiler in VSCode, install the [CodeLLDB extension](https://marketplace.visualstudio.com/items?itemName=vadimcn.vscode-lldb) and use the `Debug Wing Compiler` launch configuration.

Open the `.w` file you wish to debug compilation for and hit F5 to start debugging.

Tip: If you want to print debug messages while developing, use Rust's `dbg!` macro, instead of `print!` or `println!`.

Sources: [docs/contributing/01-start-here/05-development.md:250-298]()

### Working with the Grammar

After making changes to `grammar.js`:

```sh
turbo compile -F @winglang/tree-sitter-wing
```

To run the grammar tests:

```sh
turbo test -F @winglang/tree-sitter-wing
```

To explore the AST and test highlight queries in a web-based playground:

```sh
turbo playground -F @winglang/tree-sitter-wing
```

Sources: [docs/contributing/01-start-here/05-development.md:258-276]()

### Working with the VSCode Extension

To compile the extension (also creates an installable `.vsix` file):

```sh
turbo compile -F vscode-wing
```

To run a new isolated VSCode instance with the extension installed:

```sh
turbo dev -F vscode-wing
```

To modify the `package.json`, make sure to edit `.projenrc.ts` and rebuild.

Sources: [docs/contributing/01-start-here/05-development.md:278-296]()

### Adding Project Templates

Project templates for the Wing CLI are located in the `packages/winglang/project-templates` directory. To add a new template:

1. Create a new folder with the template name
2. Add the necessary files for the template
3. Run tests to validate the template

The templates are automatically picked up by the CLI and become available through the `wing new` command.

Sources: [docs/contributing/01-start-here/05-development.md:318-324]()

## Contributing Process

### Issue Reporting

The Wing project uses GitHub Issues for bug reports, feature requests, and other types of contributions. Templates are provided for:

- **Bug reports**: Report issues with the Wing language or tools
- **Enhancements**: Suggest new features or other improvements
- **Examples**: Request missing examples

When reporting a bug, include:
- What you tried to do
- What happened instead
- What you expected to happen
- Environment information (Wing version, Node.js version, platform)

Sources: [.github/ISSUE_TEMPLATE/bug.yml:1-85](), [.github/ISSUE_TEMPLATE/feature.yml:1-73](), [.github/ISSUE_TEMPLATE/example.yml:1-37]()

### Pull Request Workflow

The typical contribution workflow is:

```mermaid
flowchart LR
    Fork["Fork Repository"]
    Branch["Create Branch"]
    Change["Make Changes"]
    Test["Run Tests"]
    PR["Submit Pull Request"]
    Review["Address Review Feedback"]
    Merge["Merge"]
    
    Fork --> Branch --> Change --> Test --> PR --> Review --> Merge
```

1. Fork the repository
2. Create a branch for your changes
3. Make your changes
4. Run tests to ensure your changes don't break existing functionality
5. Submit a pull request
6. Address feedback from reviewers
7. Your changes are merged

### Code Style and Linting

For Rust code, run:

```sh
turbo lint -F @winglang/wingc
```

You can also install the [rust-analyzer](https://marketplace.visualstudio.com/items?itemName=rust-lang.rust-analyzer) VSCode extension and set "Rust-analyzer › Check: Command" to "clippy" to show linting errors in your IDE.

The [insta](https://marketplace.visualstudio.com/items?itemName=mitsuhiko.insta) extension allows you to view snapshots in the test files.

For TypeScript code, the project uses [ESLint](https://eslint.org/) for linting, which is automatically run as part of the build process.

Sources: [docs/contributing/01-start-here/05-development.md:299-315]()

## Community Resources

- [Wing Discord](https://t.winglang.io/discord): Get help and discuss with the community
- [GitHub Repository](https://github.com/winglang/wing): View source code and report issues

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-6]()

---


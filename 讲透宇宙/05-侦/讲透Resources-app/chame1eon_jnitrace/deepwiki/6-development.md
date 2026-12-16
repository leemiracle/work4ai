<!-- source: DeepWiki mcp.deepwiki.com · repo chame1eon/jnitrace · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-and-deploy.yml](.github/workflows/lint-and-deploy.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page provides essential information for developers who want to build, modify, or contribute to the jnitrace project. It covers the development environment setup, build process, project structure, and continuous integration pipeline. For specific usage instructions, see the [Usage Guide](#5) page.

## Development Environment

To work on jnitrace, you'll need to set up both JavaScript/TypeScript and Python development environments, as the project consists of components written in both languages.

### Prerequisites

- Node.js (v14+) and npm
- Python 3.7+ with pip
- Frida tools
- Git

### Setting Up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/chame1eon/jnitrace.git
   cd jnitrace
   ```

2. Install JavaScript dependencies:
   ```bash
   npm install
   ```

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install the package in development mode:
   ```bash
   pip install -e .
   ```

Sources: [package.json:7-24](), [.github/workflows/lint-and-deploy.yml:7-19]()

## Project Architecture

JNITrace is a dual-language system with components in both TypeScript/JavaScript and Python. Understanding how these components interact is crucial for development.

```mermaid
graph TD
    subgraph "Development Components"
        TSSource["TypeScript Source<br>/jnitrace/src/*.ts"]
        JSOutput["Compiled JavaScript<br>/jnitrace/build/jnitrace.js"]
        PyComponents["Python Components<br>/jnitrace/jnitrace.py"]
        PyPackage["Python Package"]
    end
    
    subgraph "Build Process"
        FridaCompile["frida-compile"]
        NPMScripts["npm scripts"]
        PySetup["setup.py"]
    end
    
    TSSource -->|"compiled by"| FridaCompile
    FridaCompile -->|"produces"| JSOutput
    NPMScripts -->|"runs"| FridaCompile
    JSOutput -->|"bundled into"| PyPackage
    PyComponents -->|"included in"| PyPackage
    PySetup -->|"builds"| PyPackage
```

Sources: [package.json:7-11]()

## Build System

JNITrace uses npm scripts to manage its build process, with frida-compile handling the TypeScript to JavaScript compilation.

### Build Commands

- **Build**: Compiles TypeScript source files to JavaScript
  ```bash
  npm run build
  ```

- **Watch**: Continuously watches for changes and recompiles
  ```bash
  npm run watch
  ```

- **Lint**: Checks code quality with ESLint
  ```bash
  npm run lint
  ```

The build process typically follows this workflow:

```mermaid
sequenceDiagram
    participant Developer
    participant TSFiles as "TypeScript Files"
    participant FridaCompile as "frida-compile"
    participant JSOutput as "JavaScript Output"
    participant PyPackage as "Python Package"
    
    Developer->>TSFiles: Modify source code
    Developer->>FridaCompile: Run "npm run build"
    FridaCompile->>TSFiles: Process source files
    FridaCompile->>JSOutput: Compile to jnitrace.js
    Developer->>PyPackage: Run "pip install -e ."
    PyPackage->>JSOutput: Bundle JavaScript
    PyPackage->>Developer: Install for testing
```

Sources: [package.json:7-11]()

## Project Structure

Understanding the codebase organization is essential for contributing effectively.

```mermaid
graph TD
    subgraph "Repository Structure"
        RootDir["jnitrace/"]
        SrcDir["jnitrace/src/"]
        BuildDir["jnitrace/build/"]
        PyDir["jnitrace/"]
        GithubDir[".github/"]
    end
    
    RootDir -->|"TypeScript source"| SrcDir
    RootDir -->|"Compiled JavaScript"| BuildDir
    RootDir -->|"Python components"| PyDir
    RootDir -->|"CI/CD config"| GithubDir
    
    subgraph "Key Files"
        MainTS["main.ts"]
        JNITraceJS["jnitrace.js"]
        JNITracePY["jnitrace.py"]
        PackageJSON["package.json"]
        SetupPY["setup.py"]
        WorkflowYML["lint-and-deploy.yml"]
    end
    
    SrcDir --> MainTS
    BuildDir --> JNITraceJS
    PyDir --> JNITracePY
    RootDir --> PackageJSON
    RootDir --> SetupPY
    GithubDir --> WorkflowYML
```

### Key Components

- **TypeScript Source** (`jnitrace/src/main.ts`): Core JNI interception logic
- **Compiled JavaScript** (`jnitrace/build/jnitrace.js`): The bundled JavaScript injected by Frida
- **Python CLI** (`jnitrace/jnitrace.py`): Command-line interface and integration with Frida
- **Build Configuration** (`package.json`): NPM scripts and dependencies
- **Package Configuration** (`setup.py`): Python package configuration

Sources: [package.json:6]()

## Development Workflow

The typical development workflow involves:

1. **Setup**: Install dependencies and development environment
2. **Code**: Modify TypeScript or Python source files
3. **Build**: Compile TypeScript to JavaScript with `npm run build`
4. **Test**: Test changes with the development installation
5. **Lint**: Ensure code quality with `npm run lint`
6. **Commit**: Commit changes with descriptive messages
7. **Push**: Push changes to GitHub
8. **CI**: Wait for CI pipeline to run linting and tests
9. **Review**: Address any issues identified by CI or reviewers

```mermaid
graph TD
    Setup["Setup Environment"] --> Code["Write Code"]
    Code --> Build["Build (npm run build)"]
    Build --> Test["Test Changes"]
    Test -->|"Issues found"| Code
    Test -->|"No issues"| Lint["Lint (npm run lint)"]
    Lint -->|"Issues found"| Code
    Lint -->|"No issues"| Commit["Commit Changes"]
    Commit --> Push["Push to GitHub"]
    Push --> CI["CI Pipeline Runs"]
    CI -->|"Fails"| Code
    CI -->|"Passes"| PR["Pull Request/Merge"]
    PR -->|"If tag release"| PyPI["Deploy to PyPI"]
```

Sources: [package.json:7-11](), [.github/workflows/lint-and-deploy.yml:1-26]()

## Continuous Integration and Deployment

JNITrace uses GitHub Actions for its CI/CD pipeline, which automates linting, testing, and deployment to PyPI.

### CI/CD Pipeline

The CI/CD pipeline is defined in `.github/workflows/lint-and-deploy.yml` and performs the following steps:

1. **Setup**: Configures Node.js and Python environments
2. **Install**: Installs dependencies for both Python and JavaScript
3. **Lint**: Checks code quality with pylint and ESLint
4. **Build**: Builds the Python package
5. **Deploy**: If the commit is tagged, deploys to PyPI

```mermaid
graph TD
    subgraph "GitHub Actions CI/CD"
        Push["Git Push"]
        Setup["Setup Node.js & Python"]
        Install["Install Dependencies"]
        PythonLint["Python Linting"]
        JSLint["JavaScript Linting"]
        Build["Build Package"]
        CheckTag["Check for Tag"]
        Deploy["Deploy to PyPI"]
    end
    
    Push --> Setup
    Setup --> Install
    Install --> PythonLint
    Install --> JSLint
    PythonLint --> Build
    JSLint --> Build
    Build --> CheckTag
    CheckTag -->|"Is tagged release"| Deploy
    CheckTag -->|"Not tagged"| End["End Pipeline"]
```

### Deployment

Releases are automatically deployed to PyPI when a new tag is pushed to the repository. This process is handled by the GitHub Actions workflow.

For a detailed explanation of the CI/CD pipeline, see the [CI/CD Pipeline](#6.3) page.

Sources: [.github/workflows/lint-and-deploy.yml:1-26]()

## Dependencies

JNITrace has dependencies in both the JavaScript and Python ecosystems:

### JavaScript Dependencies

- **jnitrace-engine**: Core engine for JNI tracing (v1.1.1)

### JavaScript Development Dependencies

- **@types/frida-gum**: TypeScript type definitions for Frida
- **@types/node**: TypeScript type definitions for Node.js
- **@typescript-eslint**: ESLint plugins for TypeScript
- **eslint**: JavaScript linter
- **frida-compile**: Tool to compile TypeScript for Frida

### Python Dependencies

The Python dependencies are listed in the `requirements.txt` file and include Frida Python bindings.

Sources: [package.json:13-24]()

## Contributing Guidelines

When contributing to JNITrace, please follow these guidelines:

1. **Code Style**: Follow the existing code style enforced by ESLint and pylint
2. **Testing**: Test your changes thoroughly
3. **Documentation**: Update documentation to reflect your changes
4. **Commits**: Write clear, concise commit messages
5. **Pull Requests**: Create pull requests with a clear description of changes

For more detailed instructions on building JNITrace from source, see the [Building from Source](#6.1) page. For an explanation of the repository structure, see the [Project Structure](#6.2) page.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo leon-ai/leon · page 7 Development & Operations · fetched 2026-11-19 -->

# Development & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/release/pre-release-binaries.js](scripts/release/pre-release-binaries.js)
- [scripts/setup/setup-dotenv.js](scripts/setup/setup-dotenv.js)
- [server/src/helpers/log-helper.ts](server/src/helpers/log-helper.ts)
- [server/src/helpers/system-helper.ts](server/src/helpers/system-helper.ts)
- [server/src/telemetry.ts](server/src/telemetry.ts)

</details>



This document provides comprehensive information for developers and operators working with the Leon AI project. It covers the development workflow, testing methodologies, build processes, deployment strategies, and operational monitoring. For information about installing Leon for use, see [Setup & Configuration](#6).

## Development Environment Setup

Leon provides multiple options for setting up a development environment, allowing developers to choose the most convenient approach for their workflow.

### Prerequisites

Before starting development, ensure you have the following requirements:

- Node.js >= 22.13.1
- npm >= 10.9.2
- Supported operating systems: Linux, macOS, and Windows

### Development Environment Options

#### Method 1: Single-Click with Gitpod

Gitpod provides an automated environment setup with a single click:

[![Open in Gitpod](https://gitpod.io/button/open-in-gitpod.svg)](https://gitpod.io/#https://github.com/leon-ai/leon)

#### Method 2: Local Development Setup

```bash
# Clone the repository
git clone https://github.com/leon-ai/leon.git leon

# Go to the project root
cd leon

# Install dependencies
npm install

# Check the setup went well
npm run check

# Run the development server
npm run dev:server

# Run the development web app
npm run dev:app
```

### Environment Configuration

Leon uses environment variables for configuration management. The setup process creates a `.env` file from the sample template:

```bash
# Environment file creation handled by setup scripts
npm run setup:dotenv
```

The `SetupDotenv` process automatically handles environment file creation and provides options for overwriting existing configurations.

Sources: [README.md:142-155](), [.github/CONTRIBUTING.md:58-78](), [scripts/setup/setup-dotenv.js:10-40]()

### Python Environment Setup

Contributing to the Python Bridge or TCP Server components requires a specific Python environment:

```bash
# Install Python 3.11.9 with Pyenv (recommended)
pyenv install 3.11.9 --force
pyenv global 3.11.9

# Install specific Pipenv version
pip install pipenv==2024.0.1

# Set up the Python bridge environment
npm run setup:python-bridge

# Set up the TCP server environment
npm run setup:tcp-server
```

Sources: [.github/CONTRIBUTING.md:152-186]()

## Development Workflow

### Complete Development and Operations Pipeline

```mermaid
flowchart TD
    subgraph "Development Phase"
        Setup["setup-dotenv"] --> Install["npm install"]
        Install --> Check["SystemHelper.getInformation()"]
        Check --> DevServer["npm run dev:server"]
        DevServer --> DevApp["npm run dev:app"]
        DevApp --> Code["Write code"]
    end
    
    subgraph "Quality Assurance"
        Code --> Lint["npm run lint"]
        Lint --> TestJSON["JSON schema validation"]
        TestJSON --> TestUnit["Unit tests"]
        TestUnit --> TestE2E["E2E tests"]
    end
    
    subgraph "Build & Release"
        TestE2E --> BuildTargets["nodejs-bridge, python-bridge, tcp-server"]
        BuildTargets --> PreRelease["pre-release-binaries.js"]
        PreRelease --> GitHubWorkflow["GitHub Actions workflow"]
    end
    
    subgraph "Operations & Monitoring"
        GitHubWorkflow --> Deploy["Deployment"]
        Deploy --> TelemetryStart["Telemetry.start()"]
        TelemetryStart --> Heartbeat["Telemetry.heartbeat()"]
        Heartbeat --> ErrorTracking["LogHelper.error()"]
        ErrorTracking --> SystemMonitoring["SystemHelper monitoring"]
    end
```

### Git Workflow Standards

- Development should not target the `master` branch directly
- The `master` branch contains the latest stable release
- Pull requests should be discussed via issues or other communication channels
- Follow commit message conventions for automated changelog generation

Sources: [.github/CONTRIBUTING.md:30-32](), [.github/CONTRIBUTING.md:23-29](), [scripts/setup/setup-dotenv.js:14-40](), [server/src/helpers/system-helper.ts:49-77]()

## Coding Standards and Commit Conventions

### Coding Standards

Leon uses ESLint for enforcing coding standards. You can check your code against these standards by running:

```bash
npm run lint
```

The linting configuration is defined in `.eslintrc.json`.

Sources: [.github/CONTRIBUTING.md:33-38]()

### Commit Message Conventions

Leon follows a specific commit message format adapted from the AngularJS Git Commit Guidelines:

```
<type>(<scope>): <subject>
```

#### Types

| Type | Description |
|------|-------------|
| BREAKING | Changes including breaking changes |
| build | New build version |
| chore | Changes to build process or auxiliary tools |
| ci | Changes related to continuous integration |
| docs | Documentation-only changes |
| feat | A new feature |
| fix | A bug fix |
| perf | A code change that improves performance |
| refactor | A code change that neither fixes a bug nor adds a feature |
| style | Formatting changes |
| test | Adding or correcting tests |

#### Scopes

Scopes define high-level components of Leon:

- bridge/python
- bridge/nodejs
- hotword
- scripts
- server
- tcp server
- web app
- skill/skill_name

#### Examples

```
feat(server): awesome new server feature
docs(skill/leon): fix spelling
chore: split training script into awesome blocks
```

Sources: [.github/CONTRIBUTING.md:84-126](), [scripts/commit-msg.js:11-36]()

## Testing & Validation

Leon implements a comprehensive testing strategy to ensure code quality and system reliability. For detailed information about testing methodologies and validation processes, see [Testing & Validation](#7.2).

### Testing Overview

```bash
# Run all tests
npm test

# Run specific test suites
npm run test:json        # JSON schema validation
npm run test:unit        # Unit tests
npm run test:e2e         # End-to-end tests
npm run test:over-http   # HTTP API tests
```

Sources: [test/unit/unit.jest.json:1-26](), [test/e2e/nlp-modules.spec.js:1-90](), [test/json/json.jest.json:1-10]()

## Building & Releasing

Leon uses a sophisticated build system to create binaries for multiple platforms and components. For comprehensive information about the build process and release management, see [Building & Releasing](#7.3).

### Build Targets and Components

```mermaid
flowchart TD
    subgraph "Build System"
        BuildTargets["BUILD_TARGETS Map"] --> NodeJSBridge["nodejs-bridge"]
        BuildTargets --> PythonBridge["python-bridge"]
        BuildTargets --> TCPServer["tcp-server"]
    end
    
    subgraph "Version Management"
        NodeJSBridge --> NodeVersion["NODEJS_BRIDGE_SRC_PATH/version.ts"]
        PythonBridge --> PythonVersion["PYTHON_BRIDGE_SRC_PATH/version.py"]
        TCPServer --> TCPVersion["PYTHON_TCP_SERVER_SRC_PATH/version.py"]
    end
    
    subgraph "Release Process"
        NodeVersion --> GitHubWorkflow["GitHub Actions Workflows"]
        PythonVersion --> GitHubWorkflow
        TCPVersion --> GitHubWorkflow
        GitHubWorkflow --> PreRelease["pre-release-nodejs-bridge.yml"]
        GitHubWorkflow --> PreReleasePython["pre-release-python-bridge.yml"]
        GitHubWorkflow --> PreReleaseTCP["pre-release-tcp-server.yml"]
    end
```

### Build Process Overview

The build system manages three primary components:

| Component | Workflow File | Version File |
|-----------|---------------|--------------|
| Node.js Bridge | `pre-release-nodejs-bridge.yml` | `bridges/nodejs/src/version.ts` |
| Python Bridge | `pre-release-python-bridge.yml` | `bridges/python/src/version.py` |
| TCP Server | `pre-release-tcp-server.yml` | `tcp_server/src/version.py` |

```bash
# Build specific components
npm run build:python-bridge
npm run build:tcp-server
npm run build
```

### Pre-Release Process

The `pre-release-binaries.js` script orchestrates the release workflow:

1. Prompts for version bump confirmation
2. Triggers appropriate GitHub workflow
3. Manages multi-platform binary generation
4. Coordinates pre-release distribution

Sources: [scripts/release/pre-release-binaries.js:20-85]()

## Configuration Management

Leon uses comprehensive configuration schemas to ensure system reliability and validate all configuration files. For detailed information about schema definitions and validation processes, see [Configuration Schemas](#7.1).

### Configuration Validation

```bash
# Validate all JSON configuration files
npm run test:json
```

The configuration system validates:
- Environment configuration files
- Skill definitions and metadata
- Language expressions and entities
- Answer templates and responses
- System settings and parameters

Sources: [test/json/json.jest.json:1-10]()

## Deployment & Operations

### System Requirements and Platform Support

Leon's `SystemHelper` class provides comprehensive platform detection and hardware monitoring capabilities:

```typescript
// Platform detection and system information
SystemHelper.getInformation()
SystemHelper.getBinariesFolderName()
SystemHelper.getNumberOfCPUCores()
SystemHelper.getTotalRAM()
SystemHelper.getFreeRAM()
```

### Supported Platforms

| Platform | Architecture | Binary Folder Name |
|----------|-------------|-------------------|
| Linux | x86_64 | `linux-x86_64` |
| Linux | ARM64 | `linux-aarch64` |
| macOS | Intel | `macosx-x86_64` |
| macOS | Apple Silicon | `macosx-arm64` |
| Windows | x64 | `win-amd64` |

### Hardware Monitoring

The system provides real-time hardware monitoring for operational oversight:

```typescript
// Memory monitoring
SystemHelper.getTotalRAM()     // Total system RAM in GB
SystemHelper.getFreeRAM()      // Available RAM in GB
SystemHelper.getUsedVRAM()     // Used GPU memory in GB
SystemHelper.getTotalVRAM()    // Total GPU memory in GB

// GPU detection and capabilities
SystemHelper.hasGPU()                    // GPU availability
SystemHelper.getGPUDeviceNames()         // GPU device enumeration
SystemHelper.getGraphicsComputeAPI()     // Graphics API (CUDA, Metal, Vulkan)
```

Sources: [server/src/helpers/system-helper.ts:49-288]()

## Issue Reporting

When reporting bugs or issues, please use the provided issue templates and include:

- Leon version
- OS or browser version
- Node.js version
- Output of `leon check` or `npm run check`
- Details about the expected and actual behavior
- Steps to reproduce the issue

Sources: [.github/ISSUE_TEMPLATE/BUG.md:1-27]()

---


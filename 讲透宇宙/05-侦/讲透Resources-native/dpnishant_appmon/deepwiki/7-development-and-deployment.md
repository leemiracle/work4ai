<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · page 7 Development and Deployment · fetched 2026-11-16 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [ipa_installer/build.sh](ipa_installer/build.sh)
- [ipa_installer/release/FridaGadget.dylib](ipa_installer/release/FridaGadget.dylib)

</details>



This section covers the build processes, development environment setup, continuous integration workflows, and contribution guidelines for the AppMon framework. It provides technical details for developers who want to contribute to the project or set up their own development environment.

For information about the core AppMon architecture and components, see [Core Architecture](#3). For details about application preparation tools that utilize these build processes, see [Application Preparation](#4).

## Build and Development Setup

The AppMon framework requires a comprehensive development environment with platform-specific tools for iOS and Android application modification. The build system automates the installation and configuration of external dependencies required for dynamic instrumentation and application repackaging.

### iOS Development Environment Setup

The iOS build process is primarily handled through the build script located at [ipa_installer/build.sh:1-17](). This script establishes the complete toolchain required for iOS application modification and deployment.

```mermaid
flowchart TD
    START["build.sh execution"]
    MKDIR["mkdir apps"]
    FRIDA_DL["Download Frida Gadget"]
    FRIDA_EXTRACT["Extract FridaGadget.dylib"]
    
    subgraph "Tool Installation"
        APPLESIGN["Clone node-applesign"]
        APPLESIGN_BUILD["npm install node-applesign"]
        IOS_DEPLOY["npm install -g ios-deploy"]
        OPTOOL_CLONE["Clone optool repository"]
        OPTOOL_DEPS["Update optool submodules"]
        COREPARSE["Clone CoreParse dependency"]
        OPTOOL_BUILD["xcodebuild optool project"]
        IDEVICE["brew install ideviceinstaller"]
    end
    
    START --> MKDIR
    MKDIR --> FRIDA_DL
    FRIDA_DL --> FRIDA_EXTRACT
    FRIDA_EXTRACT --> APPLESIGN
    APPLESIGN --> APPLESIGN_BUILD
    APPLESIGN_BUILD --> IOS_DEPLOY
    IOS_DEPLOY --> OPTOOL_CLONE
    OPTOOL_CLONE --> OPTOOL_DEPS
    OPTOOL_DEPS --> COREPARSE
    COREPARSE --> OPTOOL_BUILD
    OPTOOL_BUILD --> IDEVICE
```

**iOS Build Dependencies and Process**

The build script performs the following operations in sequence:

| Step | Operation | Purpose |
|------|-----------|---------|
| 1 | Create `apps` directory | Workspace for application processing |
| 2 | Download latest Frida gadget | Dynamic instrumentation library for iOS |
| 3 | Clone `node-applesign` at commit `095a38c7` | Code signing and IPA modification |
| 4 | Install `ios-deploy` globally | iOS application deployment to devices |
| 5 | Clone `optool` with submodules | Mach-O binary manipulation tool |
| 6 | Build `optool` with Xcode | Compile binary modification utilities |
| 7 | Install `ideviceinstaller` via Homebrew | iOS device communication |

The script specifically targets the Frida gadget for iOS universal architecture and ensures reproducible builds by pinning specific commit hashes for critical dependencies like `node-applesign` and `CoreParse`.

**Key Build Components:**

- **FridaGadget.dylib**: Downloaded from the latest Frida release and renamed for consistency [ipa_installer/build.sh:4-8]()
- **node-applesign**: Pinned to commit `095a38c7ab629b9103f68872b79ef53d68cb6291` [ipa_installer/build.sh:9]()
- **optool**: Built from source with modified SDK settings for compatibility [ipa_installer/build.sh:15-16]()

Sources: [ipa_installer/build.sh:1-17]()

## Continuous Integration

The AppMon project implements automated code quality analysis through GitHub Actions workflows. The continuous integration system focuses on security analysis and code quality assurance for both Python and JavaScript components.

### CodeQL Analysis Workflow

The primary CI pipeline is defined in [.github/workflows/codeql-analysis.yml:1-72]() and provides comprehensive static analysis capabilities.

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PUSH["Push to master branch"]
        PR["Pull request to master"]
        SCHEDULE["Weekly schedule (Tuesdays 21:00)"]
    end
    
    subgraph "GitHub Actions Workflow"
        CHECKOUT["actions/checkout@v2"]
        HEAD_CHECK["Conditional: git checkout HEAD^2"]
        CODEQL_INIT["github/codeql-action/init@v1"]
        AUTOBUILD["github/codeql-action/autobuild@v1"]
        ANALYSIS["github/codeql-action/analyze@v1"]
    end
    
    subgraph "Language Matrix"
        JS_ANALYSIS["JavaScript Analysis"]
        PY_ANALYSIS["Python Analysis"]
    end
    
    subgraph "Analysis Scope"
        SECURITY["Security vulnerability detection"]
        QUALITY["Code quality assessment"]
        PATTERNS["Pattern analysis"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    SCHEDULE --> CHECKOUT
    
    CHECKOUT --> HEAD_CHECK
    HEAD_CHECK --> CODEQL_INIT
    CODEQL_INIT --> JS_ANALYSIS
    CODEQL_INIT --> PY_ANALYSIS
    JS_ANALYSIS --> AUTOBUILD
    PY_ANALYSIS --> AUTOBUILD
    AUTOBUILD --> ANALYSIS
    
    ANALYSIS --> SECURITY
    ANALYSIS --> QUALITY
    ANALYSIS --> PATTERNS
```

**Workflow Configuration Details:**

The CodeQL workflow operates with the following specifications:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Trigger Events** | `push`, `pull_request`, `schedule` | Comprehensive coverage of code changes |
| **Target Branch** | `master` | Primary development branch protection |
| **Schedule** | `0 21 * * 2` (Tuesdays 9 PM UTC) | Regular security scanning |
| **Languages** | `['javascript', 'python']` | Core AppMon technologies |
| **Runner** | `ubuntu-latest` | Standardized build environment |

**Workflow Steps:**

1. **Repository Checkout**: Uses `actions/checkout@v2` with `fetch-depth: 2` for PR analysis [.github/workflows/codeql-analysis.yml:33-37]()
2. **PR Head Checkout**: Conditional step for pull request events [.github/workflows/codeql-analysis.yml:41-42]()
3. **CodeQL Initialization**: Configures analysis for JavaScript and Python [.github/workflows/codeql-analysis.yml:45-48]()
4. **Autobuild**: Automatic dependency resolution and build [.github/workflows/codeql-analysis.yml:56-57]()
5. **Security Analysis**: Comprehensive vulnerability and quality assessment [.github/workflows/codeql-analysis.yml:70-71]()

The workflow includes provisions for custom queries and manual build processes if the autobuild fails, ensuring flexibility for complex build requirements [.github/workflows/codeql-analysis.yml:49-68]().

Sources: [.github/workflows/codeql-analysis.yml:1-72]()

### Development Workflow Integration

The CI system integrates with the broader AppMon development workflow by providing automated quality gates for code contributions. The matrix strategy ensures both the Python backend components and JavaScript instrumentation scripts undergo thorough analysis.

```mermaid
graph LR
    subgraph "Development Process"
        DEV["Developer Contribution"]
        PR_CREATE["Create Pull Request"]
        CI_TRIGGER["CodeQL Analysis Triggered"]
        REVIEW["Code Review Process"]
        MERGE["Merge to Master"]
    end
    
    subgraph "Quality Gates"
        JS_GATE["JavaScript Security Analysis"]
        PY_GATE["Python Security Analysis"]
        BUILD_GATE["Autobuild Verification"]
    end
    
    subgraph "Scheduled Maintenance"
        WEEKLY["Weekly Security Scan"]
        VULNS["Vulnerability Detection"]
        ALERTS["Security Alerts"]
    end
    
    DEV --> PR_CREATE
    PR_CREATE --> CI_TRIGGER
    CI_TRIGGER --> JS_GATE
    CI_TRIGGER --> PY_GATE
    CI_TRIGGER --> BUILD_GATE
    JS_GATE --> REVIEW
    PY_GATE --> REVIEW
    BUILD_GATE --> REVIEW
    REVIEW --> MERGE
    
    MERGE --> WEEKLY
    WEEKLY --> VULNS
    VULNS --> ALERTS
```

The continuous integration system ensures that all code modifications to the AppMon framework undergo security analysis before integration, maintaining the integrity of the dynamic instrumentation capabilities and protecting against potential vulnerabilities in the codebase.

Sources: [.github/workflows/codeql-analysis.yml:8-15](), [.github/workflows/codeql-analysis.yml:22-29]()

---


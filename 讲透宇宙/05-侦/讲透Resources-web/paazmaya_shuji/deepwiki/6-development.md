<!-- source: DeepWiki mcp.deepwiki.com · repo paazmaya/shuji · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)

</details>



This document provides guidance for developers contributing to the shuji project, including project history, development setup, licensing information, and contribution guidelines. For detailed information about testing procedures, see [Testing](#6.1). For CI/CD pipeline configuration, see [Continuous Integration](#6.2).

## Project History and Evolution

The shuji project has evolved significantly since its initial release in 2016, with major architectural changes and Node.js version requirements updates over time.

### Development Timeline

```mermaid
timeline
    title "Shuji Project Evolution"
    
    section "Early Development (2016)"
        2016-02-12 : "v0.1.0 Initial Release"
                   : "Basic sourcemap extraction"
        2016-03-14 : "v0.2.0 File Protection"
                   : "Skip existing files"
        2016-07-07 : "v0.3.0 Code Quality"
                   : "ESLint configuration"
                   : "Node.js v6 support"
        2016-08-08 : "v0.3.1 Windows Support"
                   : "AppVeyor CI integration"
    
    section "Maturation (2017-2019)"
        2017-08-10 : "v0.4.0 Node.js v6.9.5+"
                   : "Code coverage improvements"
        2018-10-24 : "v0.5.0 Node.js v8.11.1+"
                   : "Filename query parameter handling"
        2019-05-21 : "v0.5.1 Security Updates"
                   : "Dependency vulnerabilities fixed"
        2019-05-27 : "v0.6.0 Inline Sourcemaps"
                   : "Always recursive operation"
                   : "JavaScript and CSS inline support"
                   : "npm-shrinkwrap.json added"
        2019-09-13 : "v0.6.1 Coverage Improvements"
                   : "Better unit test coverage"
    
    section "Modern Era (2021-2024)"
        2021-02-16 : "v0.7.0 Node.js v10.13.0+"
                   : "Multi-platform CI testing"
        2023-12-04 : "v0.8.0 ESM Migration"
                   : "Node.js v14.15.0+"
                   : "--preserve option added"
                   : "c8 coverage tool adoption"
        2024-XX-XX : "Unreleased Node.js v22.11.0+"
                   : "Modern Node.js requirement"
```

### Major Architectural Changes

| Version | Change | Impact |
|---------|--------|---------|
| v0.6.0 | Always recursive operation | Simplified usage, removed recursion option |
| v0.6.0 | Inline sourcemap support | Expanded input format compatibility |
| v0.6.0 | npm-shrinkwrap.json | Deterministic dependency resolution |
| v0.8.0 | ESM conversion | Modern JavaScript module system |
| v0.8.0 | `--preserve` option | Enhanced output organization |
| v0.8.0 | c8 coverage tool | Improved test coverage reporting |

Sources: [CHANGELOG.md:1-54]()

## Development Workflow

The development process follows a structured approach with multiple quality gates and platform testing.

### Developer Contribution Flow

```mermaid
flowchart TD
    A["Local Development"] --> B["Code Changes"]
    B --> C["ESLint Validation"]
    C --> D["Unit Tests"]
    D --> E["Coverage Check"]
    E --> F["Git Commit"]
    F --> G["GitHub Push"]
    
    G --> H["GitHub Actions CI"]
    G --> I["AppVeyor Windows CI"]
    
    H --> J["Multi-Node Testing"]
    I --> K["Windows Compatibility"]
    
    J --> L["Code Coverage Report"]
    K --> L
    L --> M["Codecov Integration"]
    
    M --> N["Quality Gates Passed"]
    N --> O["Ready for Review"]
    
    subgraph "Local Quality Checks"
        C
        D
        E
    end
    
    subgraph "CI Validation"
        H
        I
        J
        K
    end
    
    subgraph "Coverage Reporting"
        L
        M
    end
```

### Development Dependencies Structure

```mermaid
graph TB
    subgraph "Package Management"
        PKG["package.json<br/>Dependency Specification"]
        SHRINK["npm-shrinkwrap.json<br/>Dependency Lock"]
        RENO["Renovate Bot<br/>Automated Updates"]
    end
    
    subgraph "Code Quality Tools"
        ESLINT["eslint.config.js<br/>Linting Rules"]
        C8["c8<br/>Coverage Tool"]
        TAPE["tape<br/>Test Framework"]
    end
    
    subgraph "CI Configuration"
        GHA[".github/workflows/<br/>GitHub Actions"]
        AV["appveyor.yml<br/>Windows CI"]
    end
    
    subgraph "Development Files"
        GIT[".gitignore<br/>Version Control Exclusions"]
        LIC["LICENSE<br/>MIT License"]
    end
    
    PKG --> SHRINK
    PKG --> RENO
    PKG --> ESLINT
    PKG --> C8
    PKG --> TAPE
    
    ESLINT --> GHA
    C8 --> GHA
    TAPE --> GHA
    TAPE --> AV
    
    style PKG fill:#e8f5e8
    style SHRINK fill:#fff3e0
    style GHA fill:#e1f5fe
```

Sources: [CHANGELOG.md:8-16](), [.gitignore:1-40]()

## Development Setup

### Prerequisites

- Node.js version 22.11.0 or higher (as of unreleased version)
- npm package manager
- Git for version control

### Local Development Environment

The project uses several configuration files to maintain code quality and consistency:

| File | Purpose | Description |
|------|---------|-------------|
| `.gitignore` | Version Control | Excludes coverage reports, logs, node_modules |
| `eslint.config.js` | Code Quality | Linting rules and standards |
| `npm-shrinkwrap.json` | Dependencies | Locked dependency versions |
| `package.json` | Project Config | Scripts, dependencies, metadata |

### Git Ignore Configuration

The project excludes common development artifacts and build outputs from version control:

- Coverage directories (`coverage*`, `.nyc_output`)
- Log files (`*.log`, `logs/`)
- Runtime data (`pids/`, `*.pid`, `*.seed`)
- Build artifacts (`build/Release`, `lib-cov/`)
- Dependency directories (`node_modules/`)
- Profiling data (`*.cpuprofile`, `*.heapsnapshot`)

Sources: [.gitignore:1-40]()

## Licensing

The shuji project is released under the MIT License, providing broad permissions for use, modification, and distribution.

### License Terms

- **Copyright**: Juga Paazmaya <paazmaya@yahoo.com>
- **License Type**: MIT License
- **Permissions**: Use, copy, modify, merge, publish, distribute, sublicense, sell
- **Conditions**: Include copyright notice and license text
- **Limitations**: No warranty, no liability

### Contributor Requirements

All contributions to the project are subject to the MIT License terms. Contributors retain their own copyright but grant the same permissions as specified in the project license.

Sources: [LICENSE:1-10]()

## Node.js Version Policy

The project maintains compatibility with modern Node.js versions and periodically updates minimum requirements:

### Version History

| Release | Minimum Node.js | Rationale |
|---------|----------------|-----------|
| v0.1.0 - v0.3.x | 4.2.0 | Early LTS support |
| v0.4.0 | 6.9.5 | Modern JavaScript features |
| v0.5.0 | 8.11.1 | Async/await support |
| v0.7.0 | 10.13.0 | LTS maintenance |
| v0.8.0 | 14.15.0 | ESM module support |
| Unreleased | 22.11.0 | Current LTS alignment |

### Deprecation Policy

The project follows Node.js LTS (Long Term Support) lifecycle for version support decisions. When minimum Node.js versions are updated, it typically coincides with major feature releases and follows semantic versioning principles.

Sources: [CHANGELOG.md:8-34]()

## Contributing Guidelines

### Code Quality Standards

The project maintains high code quality through:

- **ESLint Configuration**: Shared configuration for consistent code style
- **Unit Testing**: Comprehensive test coverage using tape framework
- **Coverage Reporting**: c8 tool for coverage analysis with Codecov integration
- **Cross-Platform Testing**: GitHub Actions (Linux/macOS) and AppVeyor (Windows)

### Development Process

1. Fork the repository and create a feature branch
2. Make changes following existing code patterns
3. Ensure all tests pass locally
4. Verify ESLint compliance
5. Submit pull request with clear description
6. Await CI validation and code review

### Release Management

Version releases follow semantic versioning and include:

- Changelog updates documenting all changes
- Dependency updates and security patches
- Cross-platform compatibility verification
- Coverage and quality metric validation

Sources: [CHANGELOG.md:10-47]()

---


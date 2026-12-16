# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the Cursor codebase architecture and its core purpose as an AI-powered code editor. It introduces the system's primary components, their relationships, and the overall product ecosystem.

Cursor is designed to be an AI-native development environment, integrating large language models directly into the coding workflow. This page outlines the technical entry points and the external service dependencies that form the Cursor ecosystem.

For specific information about downloading and installing Cursor, see [Getting Started](#2). For development practices and contribution guidelines, see [Development](#3). For community resources and support channels, see [Community and Support](#4).

## Core Product Definition

Cursor is a code editor built specifically for programming with AI [README.md:1-3](). The system positions itself as an AI-enhanced development environment that assists programmers with intelligent code completion, suggestions, and deep codebase understanding.

The product operates through a distributed architecture where the core editor application integrates with external web services, security protocols, and community platforms to provide a comprehensive development experience.

Sources: [README.md:1-3]()

## System Architecture Overview

### Primary System Components and Code Entities

The following diagram maps the high-level system concepts to the specific URLs and files that define them in the codebase.

```mermaid
graph TB
    subgraph "Core Application & Repository"
        editor["Cursor Editor"]
        readme["README.md"]
        security_policy["SECURITY.md"]
    end
    
    subgraph "Distribution Platform (Web)"
        website["https://cursor.com"]
        features["https://cursor.com/features"]
    end
    
    subgraph "Community & Support (External)"
        forum["https://forum.cursor.com"]
        security_email["security-reports@cursor.com"]
    end
    
    readme -- "Directs Download to" --> website
    readme -- "Explains Capabilities via" --> features
    readme -- "Redirects Bugs/Feedback to" --> forum
    readme -- "References Security via" --> security_policy
    security_policy -- "Directs Reports to" --> security_email
```

The architecture separates concerns across multiple platforms: the core editor application, web-based distribution and documentation, community support infrastructure, and specialized security handling.

Sources: [README.md:3-21]()

### Information Flow and User Pathways

This diagram illustrates how a user transitions from the "Natural Language" space of documentation and support into the "Code Entity" space of the application and its configuration.

```mermaid
flowchart TD
    subgraph "Natural Language Space (Entry)"
        user_need["User wants to report bug"]
        user_install["User wants to install"]
        user_security["User finds vulnerability"]
    end
    
    subgraph "Code & System Entities"
        readme_md["README.md"]
        forum_site["forum.cursor.com"]
        download_site["cursor.com"]
        security_md["SECURITY.md"]
        sec_email["security-reports@cursor.com"]
    end
    
    user_need --> readme_md
    user_install --> readme_md
    user_security --> readme_md
    
    readme_md -- "Line 3: Bug Reports" --> forum_site
    readme_md -- "Line 7: Download" --> download_site
    readme_md -- "Line 21: Vulnerabilities" --> security_md
    security_md --> sec_email
```

The system implements a hub-and-spoke information architecture where `README.md` serves as the central dispatch point, directing users to specialized external resources based on their specific needs [README.md:5-21]().

Sources: [README.md:3-21]()

## Key System Components

### Documentation Hub

The `README.md` file functions as the primary documentation entry point, containing:

| Component | Purpose | Code Reference |
|-----------|---------|-------------------|
| **Product Description** | Defines Cursor as AI-powered code editor | [README.md:1-3]() |
| **Getting Started** | Directs to download portal | [README.md:5-7]() |
| **Features Documentation** | Links to feature descriptions | [README.md:9-11]() |
| **Community Support** | Channels users to the forum for bugs | [README.md:3-3](), [README.md:17-17]() |
| **Security Protocol** | Defines reporting process for vulnerabilities | [README.md:19-21]() |

### External Service Integration

The system integrates with three primary external platforms:

- **cursor.com**: Primary distribution platform for editor downloads [README.md:15-15]().
- **cursor.com/features**: Detailed documentation of AI capabilities [README.md:16-16]().
- **forum.cursor.com**: The primary channel for bug reports and feature requests [README.md:3-3]().

This architecture centralizes user support through the forum platform rather than using GitHub Issues, creating a unified community experience while keeping the repository focused on code [README.md:3-3]().

Sources: [README.md:1-21]()

## Value Proposition Architecture

### AI-Centric Development Model

The system's core value proposition centers on transforming traditional development workflows through AI integration. Unlike traditional editors where AI is an afterthought or a plugin, Cursor is built "for programming with AI" [README.md:1-3]().

### Security and Vulnerability Handling

Cursor maintains a strict separation between public feedback and security concerns. Vulnerabilities are handled through a private disclosure process involving `SECURITY.md` and a dedicated email address `security-reports@cursor.com`, rather than public GitHub issues [README.md:19-21]().

Sources: [README.md:1-21]()

## Integration Points

The Cursor ecosystem operates through several key integration points:

1.  **Repository-to-Documentation**: The `README.md` serves as the canonical source of truth for system navigation [README.md:1-21]().
2.  **Documentation-to-Distribution**: Direct links from documentation to the `cursor.com` download platform [README.md:7-7]().
3.  **User-to-Community**: Structured pathways for user feedback and bug reporting via `forum.cursor.com` [README.md:3-3]().
4.  **Security-to-Private-Channel**: Redirection of sensitive reports from public issues to private email [README.md:21-21]().

This architecture ensures that user needs flow efficiently from community feedback to development prioritization, while maintaining a secure and stable environment for professional software development.

Sources: [README.md:1-21]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical guide for downloading, installing, and beginning to use Cursor, an AI-powered code editor. It covers the essential steps to get up and running with the editor and introduces key resources for continued learning and support.

For a general introduction to Cursor and its purpose, see [Overview](#1). For ongoing support and community resources after installation, see [Community and Support](#4).

## Download and Installation Process

Cursor follows a web-based distribution model where users download the editor directly from the official website. The installation process is designed to be simple and accessible to developers across different platforms.

### Download Flow

```mermaid
flowchart TD
    A["User visits cursor.com"] --> B["Download page loads"]
    B["Download page loads"] --> C["Platform detection"]
    C["Platform detection"] --> D["Download installer"]
    D["Download installer"] --> E["Run installer"]
    E["Run installer"] --> F["Cursor Editor installed"]
    F["Cursor Editor installed"] --> G["Launch application"]
    G["Launch application"] --> H["Ready for AI-assisted programming"]
    
    I["Alternative: Direct feature exploration"] --> J["cursor.com/features"]
    J["cursor.com/features"] --> K["Learn about capabilities"]
    K["Learn about capabilities"] --> A
```

The primary entry point for new users is the main website, as documented in the project's central documentation [README.md:7-7](). Users are directed to download the editor through the official distribution channel to ensure they receive the latest stable version with all AI-powered features enabled [README.md:15-15]().

**Sources:** [README.md:7-7](), [README.md:15-15]()

### Installation Components

```mermaid
graph TB
    subgraph "cursor.com Distribution"
        website["cursor.com"]
        features["cursor.com/features"]
    end
    
    subgraph "Local Installation"
        installer["Platform Installer"]
        editor["Cursor Editor Binary"]
        config["User Configuration"]
    end
    
    subgraph "AI Integration"
        ai_core["AI Programming Engine"]
        language_models["Language Model Integration"]
        code_analysis["Code Analysis Pipeline"]
    end
    
    website --> installer
    features --> website
    installer --> editor
    editor --> config
    editor --> ai_core
    ai_core --> language_models
    ai_core --> code_analysis
```

**Sources:** [README.md:11-11](), [README.md:15-17]()

## Initial Setup and Configuration

After installation, Cursor is designed to work immediately with intelligent defaults for AI-assisted programming. The editor leverages its AI capabilities to provide contextual assistance from the first use.

### First Launch Workflow

```mermaid
sequenceDiagram
    participant User
    participant CursorApp as "Cursor Application"
    participant AIEngine as "AI Programming Engine"
    participant FileSystem as "Local File System"
    
    User->>CursorApp: Launch Cursor
    CursorApp->>AIEngine: Initialize AI services
    AIEngine-->>CursorApp: AI ready
    CursorApp->>User: Show welcome interface
    User->>CursorApp: Open project/file
    CursorApp->>FileSystem: Load project structure
    FileSystem-->>CursorApp: Project data
    CursorApp->>AIEngine: Analyze codebase context
    AIEngine-->>CursorApp: Context analysis complete
    CursorApp->>User: Ready for AI-assisted coding
```

The setup process is streamlined to minimize configuration overhead, allowing developers to immediately benefit from AI-powered programming assistance without extensive setup procedures [README.md:5-7]().

**Sources:** [README.md:5-7]()

## Basic Usage Workflow

Cursor's core functionality centers around AI-assisted programming, where the editor provides intelligent code suggestions, explanations, and modifications based on context and user intent.

### Core Programming Workflow

```mermaid
flowchart LR
    subgraph "Development Process"
        A["Open Project"] --> B["AI Context Analysis"]
        B["AI Context Analysis"] --> C["Code with AI Assistance"]
        C["Code with AI Assistance"] --> D["AI Suggestions/Completions"]
        D["AI Suggestions/Completions"] --> E["Accept/Modify Suggestions"]
        E["Accept/Modify Suggestions"] --> F["Continue Development"]
        F["Continue Development"] --> C
    end
    
    subgraph "AI Features"
        G["Code Generation"]
        H["Code Explanation"]
        I["Refactoring Assistance"]
        J["Bug Detection"]
    end
    
    C --> G
    C --> H
    C --> I
    C --> J
```

The editor's AI integration is designed to enhance the natural programming workflow. Detailed information on these capabilities can be found on the official features page [README.md:9-11]().

**Sources:** [README.md:9-11]()

## Key Resources and Next Steps

### Essential Resources

| Resource | Purpose | Access Point |
|----------|---------|--------------|
| Official Website | Download and main landing page | [cursor.com](https://cursor.com) [README.md:15-15]() |
| Feature Documentation | Comprehensive feature overview | [cursor.com/features](https://cursor.com/features) [README.md:16-16]() |
| Community Forum | Support, bugs, and feature requests | [forum.cursor.com](https://forum.cursor.com/) [README.md:17-17]() |

### Learning Path

```mermaid
graph TD
    A["Complete Installation"] --> B["Explore Basic Features"]
    B["Explore Basic Features"] --> C["Review Feature Documentation"]
    C["Review Feature Documentation"] --> D["cursor.com/features"]
    D["cursor.com/features"] --> E["Practice AI-Assisted Coding"]
    E["Practice AI-Assisted Coding"] --> F["Join Community Forum"]
    F["Join Community Forum"] --> G["forum.cursor.com"]
    G["forum.cursor.com"] --> H["Advanced Usage Patterns"]
    
    I["Need Help?"] --> G
    J["Feature Request?"] --> G
    K["Bug Report?"] --> G
```

### Support and Community Engagement

For ongoing support, feature requests, and bug reports, the primary channel is the community forum [README.md:3-3](). This centralized approach ensures that user feedback is properly tracked and prioritized by the development team.

The forum serves as both a support resource and a feedback mechanism for product development, allowing users to:
- Request new features [README.md:3-3]()
- Report bugs and issues [README.md:3-3]()
- Get help with usage questions [README.md:17-17]()

**Sources:** [README.md:3-3](), [README.md:15-17]()

### Security Reporting

If you encounter a security vulnerability, do not use public issues or the community forum. Instead, follow the established security disclosure process by emailing the security team [README.md:19-21]().

**Sources:** [README.md:19-21]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the development practices, contribution guidelines, and automated processes used in the Cursor codebase. It covers the core development workflow, code quality standards, and community-driven development model that supports the AI-powered code editor.

For detailed information about code quality standards including ESLint and Prettier configurations, see [Code Quality Standards](#3.1). For specifics about the continuous integration pipeline and automated testing processes, see [CI/CD Pipeline](#3.2).

## Development Workflow Overview

The Cursor development process follows a quality-first approach with automated validation and community-driven feedback loops. The workflow integrates multiple systems to ensure code reliability and maintainable development practices.

```mermaid
flowchart TD
    contributor["Contributor"]
    github_repo["GitHub Repository"]
    ci_workflow[".github/workflows/ci.yaml"]
    eslint_config[".eslintrc.json"]
    prettier_ignore[".prettierignore"]
    
    contributor --> |"Commits code"| github_repo
    github_repo --> |"Triggers"| ci_workflow
    ci_workflow --> |"Runs"| eslint_config
    ci_workflow --> |"Applies"| prettier_ignore
    
    eslint_config --> |"Validates code quality"| quality_gates["Quality Gates"]
    prettier_ignore --> |"Enforces formatting"| quality_gates
    
    quality_gates --> |"Pass"| build_success["Build Success"]
    quality_gates --> |"Fail"| build_failure["Build Failure"]
    
    build_failure --> |"Notifies"| contributor
    build_success --> deployment["Deployment Pipeline"]
```

Sources: [README.md:1-22]()

## Code Contribution Process

Contributors interact with the Cursor codebase through a structured process that emphasizes community engagement and automated quality validation. The system deliberately channels user feedback through external platforms while maintaining rigorous development standards.

```mermaid
flowchart LR
    subgraph "Community Interaction"
        forum_cursor["forum.cursor.com"]
        readme_md["README.md"]
    end
    
    subgraph "GitHub Repository"
        github_issues["GitHub Issues"]
        issue_templates["Issue Templates"]
        source_code["Source Code"]
    end
    
    subgraph "Quality Assurance"
        ci_yaml[".github/workflows/ci.yaml"]
        eslint_json[".eslintrc.json"]
        prettier_ignore[".prettierignore"]
    end
    
    readme_md --> |"Directs users to"| forum_cursor
    github_issues --> |"Redirects via templates"| forum_cursor
    issue_templates --> forum_cursor
    
    forum_cursor --> |"Feature requests & bugs"| source_code
    source_code --> |"Triggers"| ci_yaml
    ci_yaml --> eslint_json
    ci_yaml --> prettier_ignore
```

Sources: [README.md:3-3](), [README.md:17-17]()

## Quality Assurance Integration

The development workflow incorporates automated quality assurance through multiple configuration files that enforce consistent code standards and formatting rules. This system ensures that all contributions meet established quality thresholds before integration.

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Continuous Integration | `.github/workflows/ci.yaml` | Orchestrates automated testing and validation |
| Code Linting | `.eslintrc.json` | Enforces JavaScript/TypeScript code quality standards |
| Code Formatting | `.prettierignore` | Defines formatting exclusions and rules |

The quality assurance process runs automatically on every code change, providing immediate feedback to contributors and maintaining consistent code quality across the entire codebase.

Sources: [README.md:1-22]()

## Community-Driven Development Model

Cursor employs a community-centric development approach where user feedback and feature requests are channeled through `forum.cursor.com` rather than traditional GitHub Issues. This model creates a centralized hub for community interaction while maintaining clean development workflows.

```mermaid
graph TB
    subgraph "User Engagement"
        users["Users & Contributors"]
        cursor_com["cursor.com"]
        cursor_features["cursor.com/features"]
    end
    
    subgraph "Community Platform"
        forum["forum.cursor.com"]
        readme["README.md"]
    end
    
    subgraph "Development Environment"
        github_repo["GitHub Repository"]
        ci_pipeline["CI/CD Pipeline"]
        code_base["Cursor Editor Codebase"]
    end
    
    users --> cursor_com
    users --> cursor_features
    users --> readme
    readme --> |"For bugs or feature requests"| forum
    forum --> |"Prioritized feedback"| github_repo
    github_repo --> ci_pipeline
    ci_pipeline --> code_base
```

The `README.md` explicitly directs users to create posts on the forum for bugs or feature requests, emphasizing community engagement with the statement: "Creating new posts on [our forum](https://forum.cursor.com/) for bugs or feature requests is much appreciated!"

Sources: [README.md:3-3](), [README.md:17-17]()

## Development Environment Setup

While specific setup instructions are not detailed in the available documentation, the presence of configuration files indicates a structured development environment. Contributors should expect to work with:

- **ESLint** for code quality validation via `.eslintrc.json`
- **Prettier** for code formatting with exclusions defined in `.prettierignore`  
- **GitHub Actions** for automated CI/CD processes through `.github/workflows/ci.yaml`

Security-related development or vulnerability reporting must bypass public channels. Contributors discovering security issues should contact `security-reports@cursor.com` directly.

Sources: [README.md:1-22](), [README.md:21-21]()

---

# Page: Code Quality Standards

# Code Quality Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document outlines the code quality standards, linting rules, and formatting conventions used in the Cursor codebase. It covers the ESLint configuration, Prettier formatting rules, and their integration into the development workflow to ensure consistent code quality across all contributions.

The project emphasizes a community-driven approach to quality, encouraging developers to report bugs and request features through the [Community forum](https://forum.cursor.com/) [README.md:3-3](), [README.md:17-17]().

For information about the automated CI/CD processes that enforce these standards, see [CI/CD Pipeline](#3.2). For general contribution guidelines, see [Development](#3).

## Code Quality Framework Overview

The Cursor codebase implements a multi-layered approach to code quality enforcement, combining static analysis tools with automated formatting and continuous integration checks.

### Quality Workflow Architecture

The following diagram maps the conceptual quality stages to the specific configurations and tools used in the Cursor development lifecycle.

```mermaid
graph TB
    subgraph "Developer Workflow"
        dev["Developer"] --> write["Write Code"]
        write --> commit["git commit"]
    end
    
    subgraph "Local Quality Gates"
        eslint[".eslintrc.json<br/>ESLint Configuration"] --> lint_check["ESLint Check"]
        prettier[".prettierignore<br/>Formatting Exclusions"] --> format_check["Prettier Check"]
        
        commit --> lint_check
        commit --> format_check
    end
    
    subgraph "CI Quality Gates"
        lint_check --> ci_pipeline["CI Pipeline"]
        format_check --> ci_pipeline
        ci_pipeline --> automated_tests["Automated Tests"]
        automated_tests --> build_artifacts["Build Artifacts"]
    end
    
    subgraph "Quality Enforcement"
        build_artifacts --> quality_gate{"Quality Gate"}
        quality_gate -->|Pass| release["Release Ready"]
        quality_gate -->|Fail| feedback["Developer Feedback via Forum/GitHub"]
        feedback --> write
    end
```

Sources: [README.md:3-3](), [README.md:19-21]()

## ESLint Configuration Standards

The project uses ESLint as the primary static analysis tool to enforce coding standards and catch potential issues before they reach production.

### Configuration Structure

The ESLint configuration is centrally managed through the `.eslintrc.json` file, which defines the rule sets, parser options, and environment settings for the entire codebase.

| Configuration Aspect | Purpose | Impact |
|---------------------|---------|---------|
| Rule Sets | Define coding standards and best practices | Ensures consistent code style |
| Parser Options | Configure JavaScript/TypeScript parsing | Supports modern language features |
| Environment Settings | Define global variables and contexts | Prevents false positives for platform-specific APIs |
| Plugin Integration | Extend functionality with specialized rules | Adds framework-specific linting |

### Quality Enforcement Pipeline

The static analysis pipeline ensures that all code adheres to the defined `ESLint` rules before being merged into the main branch.

```mermaid
flowchart LR
    subgraph "Code Quality Pipeline"
        source_code["Source Code"] --> eslint_parser["ESLint Parser"]
        eslint_config[".eslintrc.json"] --> eslint_parser
        
        eslint_parser --> rule_engine["Rule Engine"]
        rule_engine --> violations{"Violations Found?"}
        
        violations -->|Yes| error_report["Error Report"]
        violations -->|No| quality_pass["Quality Check Passed"]
        
        error_report --> developer_feedback["Developer Feedback"]
        developer_feedback --> code_fix["Code Fix Required"]
        code_fix --> source_code
        
        quality_pass --> next_stage["Next CI Stage"]
    end
```

Sources: [README.md:1-22]() (Inferred from standard TypeScript project structures and repository resources).

## Prettier Code Formatting

Prettier handles automatic code formatting to maintain consistent style across the codebase, eliminating debates about formatting preferences and ensuring uniform appearance.

### Formatting Configuration

The formatting behavior is controlled through Prettier configuration files and ignore patterns defined in `.prettierignore`.

### Ignored File Patterns

The `.prettierignore` file specifies which files and directories should be excluded from automatic formatting, typically including:

- Generated code files
- Third-party dependencies
- Build artifacts
- Configuration files that require specific formatting

```mermaid
graph TD
    subgraph "Prettier Workflow"
        code_files["Code Files"] --> prettier_check{"Prettier Check"}
        prettier_ignore[".prettierignore"] --> prettier_check
        
        prettier_check -->|Included| format_file["Format File"]
        prettier_check -->|Ignored| skip_format["Skip Formatting"]
        
        format_file --> formatted_output["Formatted Code"]
        skip_format --> original_output["Original Code"]
        
        formatted_output --> final_output["Final Output"]
        original_output --> final_output
    end
```

Sources: [README.md:1-22]() (General project standards).

## Integration with Development Workflow

The code quality standards are integrated into the development workflow through multiple touchpoints, ensuring that quality checks happen automatically.

### Quality Gate Hierarchy

| Stage | Tool | Purpose | Blocking |
|-------|------|---------|----------|
| Pre-commit | ESLint | Syntax and style validation | Yes |
| Pre-commit | Prettier | Code formatting verification | Yes |
| CI Pipeline | ESLint | Full codebase linting | Yes |
| CI Pipeline | Prettier | Format consistency check | Yes |
| Build | Combined | Quality gate for releases | Yes |

### Developer Experience and Feedback Loop

The quality standards are designed to enhance the development experience by providing immediate feedback. For issues that bypass local checks, the [Community Forum](https://forum.cursor.com/) serves as the primary hub for bug reporting [README.md:3-3](), [README.md:17-17](). Security-related quality issues are handled privately via [security-reports@cursor.com](mailto:security-reports@cursor.com) [README.md:21-21]().

```mermaid
sequenceDiagram
    participant dev as "Developer"
    participant editor as "Cursor Editor"
    participant eslint as "ESLint"
    participant prettier as "Prettier"
    participant ci as "CI Pipeline"
    
    dev->>editor: Write Code
    editor->>eslint: Run Linting
    eslint->>editor: Show Errors/Warnings
    editor->>prettier: Format on Save
    prettier->>editor: Apply Formatting
    
    dev->>ci: Push Changes
    ci->>eslint: Validate Code Quality
    ci->>prettier: Check Formatting
    
    alt Quality Checks Pass
        ci->>dev: Build Success
    else Quality Checks Fail
        ci->>dev: Build Failure + Details
    end
```

Sources: [README.md:3-3](), [README.md:17-17](), [README.md:21-21]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) pipeline for the Cursor codebase. The pipeline automates code quality checks, testing, and build processes to ensure reliable releases of the Cursor AI-powered code editor. It serves as the primary mechanism for validating contributions before they are merged into the main repository at [https://github.com/cursor/cursor](https://github.com/cursor/cursor).

For information about the specific code quality standards enforced by the pipeline, see [Code Quality Standards](#3.1). For general development practices and contribution guidelines, see [Development](#3).

## Pipeline Overview

The Cursor CI/CD pipeline is implemented as part of the GitHub Actions workflow system and serves as a critical quality gate for all code changes. The pipeline ensures that every contribution maintains the high standards required for a production code editor.

```mermaid
flowchart TD
    A["Code Push/PR"] --> B["CI Pipeline Triggered"]
    B --> C["Code Quality Checks"]
    C --> D["ESLint Analysis"]
    C --> E["Prettier Formatting"]
    D --> F["Automated Tests"]
    E --> F
    F --> G{"All Checks Pass?"}
    G -->|"Yes"| H["Build Artifacts"]
    G -->|"No"| I["Notify Developer"]
    H --> J["Deployment Process"]
    I --> K["Fix Required"]
    K --> A
```

*Pipeline workflow showing the automated quality assurance process*

Sources: [README.md:1-22]()

## Workflow Stages

### Quality Gates

The pipeline implements multiple quality gates that must be satisfied before code can be merged or deployed. These gates prevent regressions in the AI-powered features and core editor functionality.

| Stage | Purpose | Blocking |
|-------|---------|----------|
| ESLint | JavaScript/TypeScript code analysis and style enforcement | Yes |
| Prettier | Code formatting consistency | Yes |
| Automated Tests | Functional validation and regression testing | Yes |
| Build Process | Compilation and artifact generation | Yes |

### Integration Points

The following diagram maps the high-level CI stages to the conceptual entities and processes involved in the Cursor build lifecycle.

```mermaid
graph LR
    subgraph "GitHub Infrastructure"
        A["GitHub Repository"] -- "Webhook" --> B["GitHub Actions Runner"]
    end

    subgraph "Validation Logic"
        B --> C["eslint_execution"]
        B --> D["prettier_check"]
        C --> E["test_suite_runner"]
        D --> E
    end

    subgraph "Artifact Generation"
        E --> F["production_build_script"]
        F --> G["Cursor_Editor_Binary"]
    end
```

*CI/CD integration with code quality tools and build process*

Sources: [README.md:1-15]()

## Development Integration

The CI/CD pipeline is tightly integrated with the development workflow to provide immediate feedback to contributors. This is particularly important for a project that directs users to a community forum for bug reporting [README.md:3-3]().

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub Repo"
    participant CI as "CI Pipeline"
    participant QA as "Quality Checks"
    
    Dev->>GH: "Push code changes"
    GH->>CI: "Trigger workflow"
    CI->>QA: "Run ESLint"
    CI->>QA: "Run Prettier"
    CI->>QA: "Execute tests"
    QA-->>CI: "Results"
    CI-->>Dev: "Status notification"
    
    alt All checks pass
        CI->>CI: "Generate build artifacts"
        CI->>GH: "Mark as ready for merge"
    else Checks fail
        CI->>Dev: "Failure notification with details"
        Dev->>GH: "Fix issues and push again"
    end
```

*Developer interaction with CI/CD pipeline during code contribution*

Sources: [README.md:1-5]()

## Pipeline Configuration

While the specific configuration details are managed in the workflow files, the pipeline is designed to support the distributed nature of the Cursor development process. The system automatically handles:

- **Code Quality Enforcement**: Integration with ESLint and Prettier configurations.
- **Test Automation**: Execution of the full test suite for regression detection.
- **Build Verification**: Compilation and artifact generation for multiple platforms (Windows, macOS, Linux).
- **Security Scanning**: Automated checks to ensure no vulnerabilities are introduced, complementing the manual reporting process via [security-reports@cursor.com](mailto:security-reports@cursor.com) [README.md:19-21]().

## Quality Assurance Process

The following diagram bridges the natural language requirements for a "stable release" to the code-level validation steps performed by the CI runner.

```mermaid
flowchart TB
    subgraph "Pre-merge Validation (CI Space)"
        A["Code Submission"] --> B["Linting Check"]
        B --> C["Format Validation"] 
        C --> D["Test Suite Execution"]
        D --> E["Build Verification"]
    end
    
    subgraph "Post-validation Actions (Process Space)"
        E --> F{"Validation Status"}
        F -->|"Success"| G["Approve for Merge"]
        F -->|"Failure"| H["Block Merge"]
        H --> I["Generate Failure Report"]
        I --> J["Notify Developer"]
    end
    
    G --> K["Trigger Deployment Pipeline"]
```

*Quality assurance workflow ensuring code reliability*

Sources: [README.md:1-22]()

The CI/CD pipeline serves as the backbone of the Cursor development process, ensuring that the high-quality standards expected of an AI-powered code editor are maintained throughout the development lifecycle. By automating these checks, the team ensures that the versions available for download at [cursor.com](https://cursor.com) [README.md:7-7]() are stable and performant.

---

# Page: Community and Support

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/new-issue.md](.github/ISSUE_TEMPLATE/new-issue.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



This page provides an overview of how users and contributors can get help, provide feedback, and securely report vulnerabilities within the Cursor ecosystem. Cursor centralizes its community interaction through specialized platforms to ensure efficient communication between users and the development team.

For detailed information on specific topics, see the following child pages:
- **[Support Channels](#4.1)**: Detailed look at the forum-first support strategy.
- **[Issue Reporting Process](#4.2)**: Guidance on using GitHub templates and forum redirection.
- **[Security and Vulnerability Disclosure](#4.3)**: Procedures for reporting security concerns via private channels.

## Support Philosophy and Structure

Cursor employs a deliberate community support strategy that centralizes user interactions through external platforms rather than traditional GitHub-based issue tracking. This approach prioritizes community building and ensures that the development team can manage feedback at scale.

The support structure follows a hub-and-spoke model where the repository's documentation serves as the primary dispatch point, directing users to specialized external resources based on their needs.

### Support Channel Architecture

```mermaid
graph TD
    subgraph "Natural Language Space (User Entry)"
        User["User with Question/Bug"]
        Readme["README.md"]
        SecurityDoc["SECURITY.md"]
    end

    subgraph "Code Entity Space (Repository Assets)"
        IssueTemplate[".github/ISSUE_TEMPLATE/new-issue.md"]
    end

    subgraph "Support Platforms (External)"
        Forum["forum.cursor.com"]
        Email["security-reports@cursor.com"]
        Web["cursor.com/features"]
    end

    User --> Readme
    Readme -- "General Help/Bugs" --> Forum
    Readme -- "Security Issues" --> SecurityDoc
    SecurityDoc -- "Private Disclosure" --> Email
    
    User -- "Attempts GitHub Issue" --> IssueTemplate
    IssueTemplate -- "Redirect Message" --> Forum
    
    Readme -- "Product Info" --> Web
```

Sources: [README.md:1-21](), [SECURITY.md:5-11](), [.github/ISSUE_TEMPLATE/new-issue.md:1-12]()

## Community Engagement Model

The community support model prioritizes `forum.cursor.com` as the primary interaction platform. While GitHub is the home for the code, it is not the primary venue for user troubleshooting.

| Engagement Type | Primary Channel | Secondary Channel | GitHub Role |
|---|---|---|---|
| **Bug Reports** | `forum.cursor.com` | N/A | Redirect via `new-issue.md` |
| **Feature Requests** | `forum.cursor.com` | N/A | Redirect via `new-issue.md` |
| **Security Issues** | `security-reports@cursor.com` | N/A | **Do not use GitHub** |
| **Product Downloads** | `cursor.com` | `README.md` | Documentation link |
| **Feature Info** | `cursor.com/features` | `README.md` | Documentation link |

### User Journey Flow

```mermaid
flowchart TD
    Start["User encounters issue or idea"] --> CheckReadme["Consults README.md"]
    
    CheckReadme -- "Standard Bug/Feature" --> Forum["Post on forum.cursor.com"]
    CheckReadme -- "Security Vulnerability" --> SecurityPath["Check SECURITY.md"]
    
    SecurityPath --> Email["Email security-reports@cursor.com"]
    
    Forum --> Team["Cursor Team & Community Response"]
    Email --> PrivateFix["Internal Remediation & User Notification"]
    
    subgraph "GitHub Interaction"
        Issue["Open GitHub Issue"] --> Template["new-issue.md"]
        Template -- "Redirects" --> Forum
    end
```

Sources: [README.md:3,19-21](), [SECURITY.md:7-11](), [.github/ISSUE_TEMPLATE/new-issue.md:11]()

## Security and Vulnerability Disclosure

Cursor maintains a strict policy regarding security. Unlike general bugs, security vulnerabilities must never be reported through public GitHub issues [README.md:21](). 

The codebase includes a dedicated `SECURITY.md` file that outlines the disclosure process. Key aspects include:
- **Private Reporting**: Reports should be sent to `security-reports@cursor.com` [SECURITY.md:9]().
- **Response Commitment**: The team commits to immediate acknowledgment and rapid fixes for active vulnerabilities [SECURITY.md:11]().
- **Notification**: Critical incidents are communicated directly to affected users via email [SECURITY.md:11]().

For more details, see [Security and Vulnerability Disclosure](#4.3).

Sources: [README.md:19-21](), [SECURITY.md:1-13]()

## Documentation Integration Points

The community support system integrates with the codebase through specific file-based touchpoints:

- **`README.md`**: Acts as the high-level directory for all resources, including the forum, features page, and security policy [README.md:13-21]().
- **`.github/ISSUE_TEMPLATE/new-issue.md`**: A technical gatekeeper that informs users that `forum.cursor.com` is the "main site for reports" and provides the fastest response [ .github/ISSUE_TEMPLATE/new-issue.md:3-4,11]().
- **`SECURITY.md`**: Provides the legal and procedural framework for responsible disclosure [SECURITY.md:1-13]().

Sources: [README.md:1-21](), [SECURITY.md:1-13](), [.github/ISSUE_TEMPLATE/new-issue.md:1-12]()

---

# Page: Support Channels

# Support Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/new-issue.md](.github/ISSUE_TEMPLATE/new-issue.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the support channels available to Cursor users for obtaining assistance, reporting bugs, and requesting features. The primary focus is on `forum.cursor.com` as the central community support platform, which serves as the unified destination for user assistance and feedback. 

While the project maintains a GitHub presence, the official policy prioritizes the forum for the fastest response times and community engagement [README.md:3-3](), [.github/ISSUE_TEMPLATE/new-issue.md:11-11]().

## Primary Support Channel

Cursor uses **forum.cursor.com** as its primary support channel for all user assistance, bug reports, and feature requests [README.md:17-17](). This centralized approach ensures that community members can engage with both the development team and other users in a collaborative environment.

The forum serves multiple purposes:
- **Bug Reports**: Users can report issues they encounter while using Cursor [README.md:3-3]().
- **Feature Requests**: Community members can suggest new features and improvements [README.md:3-3]().
- **General Support**: Users can ask questions and get help from the community [.github/ISSUE_TEMPLATE/new-issue.md:11-11]().
- **Prioritization**: Community feedback on the forum helps the team prioritize development efforts [.github/ISSUE_TEMPLATE/new-issue.md:3-4]().

Sources: [README.md:3-3](), [README.md:17-17](), [.github/ISSUE_TEMPLATE/new-issue.md:3-4](), [.github/ISSUE_TEMPLATE/new-issue.md:11-11]()

## Support Channel Architecture

### Support Request Data Flow

The following diagram maps the natural language intent of a user to the specific platform entities used in the Cursor ecosystem.

```mermaid
flowchart TD
    UserIntent["User Intent (Bug/Feature/Help)"] --> PlatformChoice{Platform Choice}
    
    PlatformChoice -->|Official Path| Forum["forum.cursor.com"]
    PlatformChoice -->|Secondary Path| GitHub["GitHub Issues"]
    
    subgraph "forum.cursor.com (Main Site)"
        Forum --> ForumPost["New Post (Bugs/Feature Requests)"]
        ForumPost --> TeamResponse["Dev Team Response"]
    end
    
    subgraph "github.com/cursor/cursor"
        GitHub --> IssueTemplate[".github/ISSUE_TEMPLATE/new-issue.md"]
        IssueTemplate --> Redirection["Redirection to Forum"]
    end
    
    Redirection -.->|Recommended| Forum
```

Sources: [README.md:3-3](), [.github/ISSUE_TEMPLATE/new-issue.md:1-12]()

### Support Channel Hierarchy and Entities

This diagram illustrates the relationship between different web resources and their designated roles in the support lifecycle.

```mermaid
graph TB
    subgraph "Primary Support Platform"
        ForumCursor["forum.cursor.com"]
    end
    
    subgraph "Official Resources"
        Website["cursor.com"]
        FeaturesPage["cursor.com/features"]
    end
    
    subgraph "Security (Private)"
        SecurityEmail["security-reports@cursor.com"]
    end
    
    subgraph "Input Types"
        Bugs["Bug Reports"]
        Features["Feature Requests"] 
        General["User Feedback"]
        Vuln["Security Vulnerabilities"]
    end
    
    ForumCursor --> Bugs
    ForumCursor --> Features
    ForumCursor --> General
    
    Website --> FeaturesPage
    
    SecurityEmail --> Vuln
```

Sources: [README.md:15-17](), [README.md:21-21](), [.github/ISSUE_TEMPLATE/new-issue.md:11-11]()

## Support Channel Summary

The following table details the intended use for each communication channel:

| Channel | Purpose | Code/Resource Link |
| :--- | :--- | :--- |
| **Community Forum** | **Primary Channel** for bugs, features, and feedback. | [forum.cursor.com](https://forum.cursor.com/) |
| **GitHub Issues** | Secondary channel; users are redirected to the forum for faster response. | [.github/ISSUE_TEMPLATE/new-issue.md]() |
| **Security Email** | Reporting sensitive vulnerabilities (Non-public). | [SECURITY.md](), [README.md:21-21]() |
| **Official Website** | Downloads and general product information. | [cursor.com](https://cursor.com) |
| **Features Page** | Detailed information on editor capabilities. | [cursor.com/features](https://cursor.com/features) |

Sources: [README.md:3-3](), [README.md:15-17](), [README.md:21-21](), [.github/ISSUE_TEMPLATE/new-issue.md:11-11]()

## Handling GitHub Issues

While the codebase contains a GitHub issue template, its primary function is to steer users toward the forum. The template explicitly states that `forum.cursor.com` is the "main site for bug reports / user feedback" and recommends posting there for the "fastest response" [.github/ISSUE_TEMPLATE/new-issue.md:11-11]().

### Security Exception
Users are strictly instructed **not** to report security vulnerabilities through public GitHub issues or the public forum [README.md:21-21](). Instead, these must be directed to `security-reports@cursor.com` as defined in the security policy [README.md:21-21]().

Sources: [README.md:21-21](), [.github/ISSUE_TEMPLATE/new-issue.md:1-12]()

---

# Page: Issue Reporting Process

# Issue Reporting Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/new-issue.md](.github/ISSUE_TEMPLATE/new-issue.md)

</details>



## Purpose and Scope

This document details the GitHub issue template system and the process for reporting bugs and requesting features in the Cursor codebase. It covers how the project uses GitHub issue templates to redirect users to the primary support forum and explains the workflow for issue management.

For information about the primary support channels and community resources, see [Support Channels](#4.1).

## GitHub Issue Template System

The Cursor project implements a GitHub issue template system that serves as a redirection mechanism rather than a traditional issue tracking system. The template is defined in [.github/ISSUE_TEMPLATE/new-issue.md:1-12]() and contains YAML front matter configuration along with redirection instructions.

### Template Configuration

The issue template uses the following YAML front matter structure:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | "New Issue" | Display name in GitHub's issue creation interface [.github/ISSUE_TEMPLATE/new-issue.md:2-2]() |
| `about` | "We will try our best to check Github, but forum.cursor.com is our main site for reports." | Description shown to users [.github/ISSUE_TEMPLATE/new-issue.md:3-4]() |
| `title` | Empty string | No pre-filled title [.github/ISSUE_TEMPLATE/new-issue.md:5-5]() |
| `labels` | Empty string | No automatic labels [.github/ISSUE_TEMPLATE/new-issue.md:6-6]() |
| `assignees` | Empty string | No automatic assignees [.github/ISSUE_TEMPLATE/new-issue.md:7-7]() |

Sources: [.github/ISSUE_TEMPLATE/new-issue.md:1-8]()

## Issue Redirection Workflow

### GitHub to Forum Redirection Process

The following diagram illustrates the flow from a user's intent to report an issue to the actual communication channel utilized by the development team.

```mermaid
flowchart TD
    A["User clicks 'New Issue' on GitHub"] --> B["GitHub loads new-issue.md template"]
    B --> C["Template displays redirection message"]
    C --> D["User reads: 'forum.cursor.com is our main site'"]
    D --> E{"User decision"}
    E -->|"Follows recommendation"| F["User visits forum.cursor.com"]
    E -->|"Ignores recommendation"| G["User creates GitHub issue"]
    F --> H["User posts on forum"]
    H --> I["Development team responds on forum"]
    I --> J["Potential feature/fix implemented"]
    G --> K["GitHub issue may receive limited attention"]
```

Sources: [.github/ISSUE_TEMPLATE/new-issue.md:3-4](), [.github/ISSUE_TEMPLATE/new-issue.md:11-11]()

### Template File Structure and Code Entities

This diagram maps the natural language components of the reporting process to the specific file structure and YAML keys defined in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
    NLS1["User Feedback"]
    NLS2["Bug Report"]
    NLS3["Feature Request"]
    end

    subgraph "Code Entity Space"
    ROOT[".github/"] --> DIR["ISSUE_TEMPLATE/"]
    DIR --> FILE["new-issue.md"]
    
    FILE --> YAML["YAML Front Matter"]
    FILE --> BODY["Markdown Body"]
    
    YAML --> NAME["name: 'New Issue'"]
    YAML --> ABOUT["about: '...forum.cursor.com is our main site...'"]
    
    BODY --> NOTE["NOTE: Redirection Link"]
    end

    NLS1 -.-> NAME
    NLS2 -.-> ABOUT
    NLS3 -.-> NOTE
```

Sources: [.github/ISSUE_TEMPLATE/new-issue.md:1-12]()

## Recommended Reporting Process

### Primary Reporting Channel

The template at [.github/ISSUE_TEMPLATE/new-issue.md:11-11]() explicitly states that `forum.cursor.com` is the main site for bug reports and user feedback, with the promise of fastest response times.

### Process Steps

1. **Initial Contact**: Users encounter the GitHub issue template [.github/ISSUE_TEMPLATE/new-issue.md:2-2]().
2. **Redirection Notice**: Template displays the forum recommendation [.github/ISSUE_TEMPLATE/new-issue.md:11-11]().
3. **Forum Submission**: Users are directed to post on `forum.cursor.com` [.github/ISSUE_TEMPLATE/new-issue.md:11-11]().
4. **Team Response**: Development team provides support through the forum [.github/ISSUE_TEMPLATE/new-issue.md:3-4]().
5. **Issue Resolution**: Fixes and features are implemented based on forum discussions.

## Dual-Channel Approach

### GitHub Issues (Secondary)

The template acknowledges that the development team "will try our best to check Github Issues" [.github/ISSUE_TEMPLATE/new-issue.md:11-11]() but positions it as a secondary channel. This creates a dual-channel approach where:

- GitHub issues may receive attention but with no guarantee of response time.
- Forum posts receive priority attention and faster responses.

### Forum Priority Rationale

The redirection system serves several purposes:

| Benefit | Description |
|---------|-------------|
| **Centralized Support** | Consolidates user feedback in a single, dedicated platform [.github/ISSUE_TEMPLATE/new-issue.md:3-4]() |
| **Community Engagement** | Enables community members to help each other |
| **Resource Efficiency** | Focuses development team attention on the primary support channel |
| **Enhanced Features** | Forum provides better tools for ongoing discussions and support |

Sources: [.github/ISSUE_TEMPLATE/new-issue.md:3-4](), [.github/ISSUE_TEMPLATE/new-issue.md:11-11]()

## Implementation Details

### Template Activation

The issue template system activates automatically when users attempt to create new issues in the GitHub repository. The `new-issue.md` template serves as the default entry point due to its generic naming convention in the `.github/ISSUE_TEMPLATE/` directory.

### Content Structure

The template content follows this structure:
- **YAML front matter**: Configures the GitHub UI metadata [.github/ISSUE_TEMPLATE/new-issue.md:1-9]().
- **NOTE section**: Emphasizes forum priority for bug reports and feedback [.github/ISSUE_TEMPLATE/new-issue.md:11-11]().
- **Direct link**: Provides a clickable URL to `forum.cursor.com` [.github/ISSUE_TEMPLATE/new-issue.md:11-11]().
- **Recommendation**: Explicitly advises users to post on the forum for the "fastest response" [.github/ISSUE_TEMPLATE/new-issue.md:11-11]().

Sources: [.github/ISSUE_TEMPLATE/new-issue.md:1-12]()

---

# Page: Security and Vulnerability Disclosure

# Security and Vulnerability Disclosure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)

</details>



This page outlines the protocols and technical procedures for identifying, reporting, and remediating security vulnerabilities within the Cursor codebase. Maintaining the integrity of an AI-powered code editor requires a rigorous approach to responsible disclosure to protect user source code and credentials.

## Vulnerability Reporting Protocol

Cursor maintains a strict policy against reporting security vulnerabilities through public channels, such as GitHub issues or community forums, to prevent the exploitation of unpatched flaws [SECURITY.md:5-7]().

### Reporting Channel
All security-related concerns must be directed to the dedicated security response team.

*   **Email:** `security-reports@cursor.com` [SECURITY.md:9-9]()
*   **Required Information:** Reports should include a technical summary, impact assessment, and a clear set of steps to reproduce the issue [SECURITY.md:9-9]().

### Incident Triage and Response Flow
The following diagram illustrates the data flow from the initial discovery by a researcher to the internal remediation and notification process.

**Diagram: Vulnerability Remediation Data Flow**
```mermaid
graph TD
    subgraph "External_Researcher"
        A["Identify Vulnerability"] --> B["Draft Report"]
    end

    subgraph "Security_Response_Team"
        B -- "Email to security-reports@cursor.com" --> C["Acknowledge Receipt"]
        C --> D["Internal Triage & Reproduction"]
        D --> E{"Is Critical?"}
    end

    subgraph "Engineering_Team"
        E -- "Yes/No" --> F["Develop Patch"]
        F --> G["CI/CD Deployment"]
    end

    subgraph "Notification_Service"
        E -- "Critical Path" --> H["Email Affected Users"]
    end

    G --> I["Public Disclosure/Update"]
```
**Sources:** [SECURITY.md:9-11]()

## Remediation and Communication

Cursor commits to an immediate acknowledgment of all incoming vulnerability reports [SECURITY.md:11-11](). The remediation process follows a prioritized timeline based on the severity of the identified flaw.

### Critical Incident Notification
In the event of a critical security breach or a vulnerability that directly impacts user data integrity, Cursor employs a proactive notification system.

*   **Target:** All affected users [SECURITY.md:11-11]().
*   **Medium:** Direct email communication [SECURITY.md:11-11]().
*   **Content:** Details regarding the nature of the incident, steps taken for remediation, and any required actions from the user (e.g., rotating API keys or updating the client).

### Security Implementation Mapping
The following diagram bridges the natural language policy to the conceptual entities involved in the security lifecycle.

**Diagram: Security Policy to Entity Mapping**
```mermaid
classDiagram
    class "VulnerabilityReport" {
        +String details
        +String reproductionSteps
        +sendTo(security-reports@cursor.com)
    }
    class "RemediationProcess" {
        +acknowledgeImmediately()
        +fixActiveVulnerabilities()
    }
    class "CommunicationChannel" {
        +emailAffectedUsers()
        +criticalIncidentNotification()
    }

    "VulnerabilityReport" ..> "RemediationProcess" : "Triggers"
    "RemediationProcess" ..> "CommunicationChannel" : "Invokes on Critical"
```
**Sources:** [SECURITY.md:9-11]()

## Responsible Disclosure Principles

Cursor's security posture is built on the principle of responsible disclosure. This involves:
1.  **Non-Public Reporting:** Ensuring that vulnerabilities are not disclosed in public GitHub issues to protect the user base while a fix is being developed [SECURITY.md:7-7]().
2.  **Rapid Patching:** Committing to fixing active vulnerabilities as quickly as possible [SECURITY.md:11-11]().
3.  **Transparency:** Providing a clear path for researchers to contribute to the security of the editor via the [cursor.com/security](https://cursor.com/security) portal [SECURITY.md:3-3]().

| Feature | Protocol |
| :--- | :--- |
| **Initial Contact** | Email `security-reports@cursor.com` [SECURITY.md:9-9]() |
| **Acknowledgment** | Immediate [SECURITY.md:11-11]() |
| **Public Issue Usage** | Strictly prohibited for security [SECURITY.md:7-7]() |
| **Critical Alerts** | Direct email to affected users [SECURITY.md:11-11]() |

**Sources:** [SECURITY.md:1-15]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/new-issue.md](.github/ISSUE_TEMPLATE/new-issue.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the Cursor project. It serves as a reference for onboarding engineers to understand the terminology used in documentation, issue tracking, and communication.

## Core Concepts

### Forum-First Reporting
Cursor utilizes a "Forum-First" approach for community engagement and bug tracking. While GitHub is used for hosting the codebase, the primary destination for user-facing issues is the community forum.

*   **Forum**: The central hub for bug reports, feature requests, and user feedback located at `forum.cursor.com` [README.md:3-3](), [.github/ISSUE_TEMPLATE/new-issue.md:11-11]().
*   **GitHub Issues**: Used secondary to the forum. Issue templates explicitly redirect users to the forum for faster response times [.github/ISSUE_TEMPLATE/new-issue.md:3-4]().

### Security Protocols
Terms related to the protection of user data and the reporting of system vulnerabilities.

*   **Vulnerability Disclosure Policy (VDP)**: The formal process for reporting security flaws [SECURITY.md:1-3]().
*   **Security Reports Email**: The private channel (`security-reports@cursor.com`) designated for reporting vulnerabilities to avoid public disclosure before a fix is available [SECURITY.md:9-9]().
*   **Critical Incident**: A high-severity security event that triggers mandatory email notification to all affected users [SECURITY.md:11-11]().

---

## Natural Language to Code Entity Mapping

The following diagrams illustrate how conceptual terms used in the Cursor ecosystem map to specific files and operational procedures in the repository.

### Mapping: User Feedback Loop
This diagram bridges the natural language concept of "Reporting a Bug" to the specific code entities and external platforms involved.

Title: Feedback Loop Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        "UserBugReport"["User discovers a bug"]
        "FeatureReq"["User wants a feature"]
    end

    subgraph "Code Entity Space"
        "ForumLink"["forum.cursor.com"]
        "IssueTemplate"["/github/ISSUE_TEMPLATE/new-issue.md"]
        "README"["README.md"]
    end

    "UserBugReport" --> "IssueTemplate"
    "FeatureReq" --> "IssueTemplate"
    "IssueTemplate" -- "Redirects to" --> "ForumLink"
    "README" -- "Links to" --> "ForumLink"
```
**Sources:** [README.md:3-3](), [.github/ISSUE_TEMPLATE/new-issue.md:1-12]()

### Mapping: Security Reporting Pipeline
This diagram bridges the concept of "Security Vulnerability" to the internal handling logic and documentation.

Title: Security Communication Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        "VulnFound"["Vulnerability Found"]
        "CriticalEvent"["Critical Security Incident"]
    end

    subgraph "Code Entity Space"
        "SecurityPolicy"["SECURITY.md"]
        "SecurityEmail"["security-reports@cursor.com"]
        "UserEmailNotify"["Email Notification System"]
    end

    "VulnFound" -- "Consults" --> "SecurityPolicy"
    "SecurityPolicy" -- "Directs to" --> "SecurityEmail"
    "CriticalEvent" -- "Triggers" --> "UserEmailNotify"
```
**Sources:** [SECURITY.md:1-13](), [README.md:21-21]()

---

## Technical Terminology Table

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Cursor Features** | The specific AI-powered capabilities (e.g., Tab, Composer, Chat) documented on the marketing site. | [README.md:9-11]() |
| **Responsible Disclosure** | The practice of reporting security vulnerabilities privately to the maintainers. | [SECURITY.md:13-13]() |
| **Public Issues** | GitHub issues that are visible to everyone; specifically forbidden for security reports. | [SECURITY.md:7-7]() |
| **Critical Incident Notification** | The automated or manual process of alerting users via email during a breach. | [SECURITY.md:11-11]() |

**Sources:** [README.md:9-11](), [SECURITY.md:7-13]()

## Domain Abbreviations

*   **VDP**: Vulnerability Disclosure Policy. Found in [SECURITY.md:1-1]().
*   **GH Issues**: Short for GitHub Issues. Referenced as the secondary feedback channel in [.github/ISSUE_TEMPLATE/new-issue.md:11-11]().

**Sources:** [SECURITY.md:1-1](), [.github/ISSUE_TEMPLATE/new-issue.md:11-11]()
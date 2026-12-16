<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/cursor · page 3 Development · fetched 2026-11-19 -->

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


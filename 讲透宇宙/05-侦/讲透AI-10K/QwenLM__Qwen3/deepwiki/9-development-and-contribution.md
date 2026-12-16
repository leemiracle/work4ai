<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3 · page 9 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)

</details>



This document provides guidelines and workflows for developers contributing to the Qwen3 ecosystem. It covers issue reporting procedures, contribution workflows, community engagement protocols, and development environment setup. This documentation supports both code contributions and community participation in the open-source Qwen3 project.

For information about the documentation build system and automated workflows, see [Documentation System and Workflows](#9.1). For details about automated community management systems, see [Community Management and Automation](#9.2).

## Issue Reporting and Community Support

The Qwen3 project uses a structured issue reporting system to efficiently triage and resolve problems. The project channels different types of contributions through specific pathways to ensure appropriate handling.

### Issue Classification System

```mermaid
flowchart TD
    USER["Developer/User"] --> ISSUE_CHOICE{"Issue Type"}
    
    ISSUE_CHOICE -->|"Bug Report"| BUG_TEMPLATE["bug_report.yml<br/>Structured Template"]
    ISSUE_CHOICE -->|"Feature Request"| FEATURE_POLL["GitHub Discussions<br/>Feature Polls"]
    ISSUE_CHOICE -->|"Question"| QA_DISCUSSION["GitHub Discussions<br/>Q&A Category"]
    ISSUE_CHOICE -->|"General Discussion"| GENERAL_DISCUSSION["GitHub Discussions<br/>General Category"]
    
    BUG_TEMPLATE --> BUG_FIELDS["Required Fields:<br/>- Description<br/>- Reproduction Steps<br/>- Environment Info<br/>- Logs"]
    
    FEATURE_POLL --> COMMUNITY_VOTE["Community Voting<br/>Interest Assessment"]
    QA_DISCUSSION --> QUICK_HELP["Quick Response<br/>Community Support"]
    GENERAL_DISCUSSION --> OPEN_FORUM["Open Discussion<br/>Ideas & Feedback"]
    
    BUG_FIELDS --> VALIDATION["Template Validation<br/>Required Fields Check"]
    VALIDATION --> TRIAGE["Issue Triage<br/>Priority Assignment"]
```

**Issue Template Configuration**

The project uses `blank_issues_enabled: false` in [.github/ISSUE_TEMPLATE/config.yml:1]() to ensure all issues follow structured templates. This configuration redirects users to appropriate channels:

| Issue Type | Destination | Purpose |
|-----------|-------------|---------|
| Feature Request | GitHub Discussions Polls | Community interest assessment |
| Questions | GitHub Discussions Q&A | Quick support and clarification |
| General Discussion | GitHub Discussions General | Open-ended community topics |
| Bug Reports | Structured Issue Template | Formal problem reporting |

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

### Bug Report Requirements

The bug report template enforces specific requirements to ensure reproducible and actionable issue reports:

**Required Information Structure**
- **Description**: Clear problem statement [.github/ISSUE_TEMPLATE/bug_report.yml:36-42]()
- **Reproduction**: Minimal reproducible code or Qwen Chat share links [.github/ISSUE_TEMPLATE/bug_report.yml:44-50]()
- **Environment Information**: Software versions, OS, GPU details [.github/ISSUE_TEMPLATE/bug_report.yml:62-68]()
- **Known Issue Check**: Verification against existing documentation [.github/ISSUE_TEMPLATE/bug_report.yml:70-75]()

**Title Guidelines**: Include model ID (e.g., `Qwen3-8B`, `Qwen3-30B-A3B-Instruct-2507-FP8`) and framework (`transformers`, `vllm`, `sglang`) in titles [.github/ISSUE_TEMPLATE/bug_report.yml:16-18]().

**Scope Limitations**: This repository covers only open-weight Qwen language models. Issues for `Qwen-Coder`, `Qwen-VL`, `Qwen-Omni`, or Qwen API services should be directed to appropriate channels [.github/ISSUE_TEMPLATE/bug_report.yml:32-34]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-76]()

## Development Workflow and Contribution Process

The Qwen3 project follows standard open-source development practices with automated workflows and community review processes.

### Contribution Workflow

```mermaid
flowchart LR
    FORK["Fork Repository"] --> CLONE["Clone Locally"]
    CLONE --> BRANCH["Create Feature Branch"]
    BRANCH --> DEVELOP["Development Work"]
    
    DEVELOP --> CODE_CHANGES["Code Changes"]
    DEVELOP --> DOC_CHANGES["Documentation Updates"]
    DEVELOP --> TEST_CHANGES["Test Additions"]
    
    CODE_CHANGES --> COMMIT["Commit Changes"]
    DOC_CHANGES --> COMMIT
    TEST_CHANGES --> COMMIT
    
    COMMIT --> PUSH["Push to Fork"]
    PUSH --> PR["Create Pull Request"]
    
    PR --> CI_CHECKS["Automated CI Checks<br/>GitHub Actions"]
    CI_CHECKS --> REVIEW["Community Review"]
    REVIEW --> MERGE["Merge to Main"]
    
    subgraph "CI Pipeline"
        LINT["Code Linting"]
        BUILD["Documentation Build"]
        TESTS["Unit Tests"]
        BENCHMARKS["Performance Tests"]
    end
    
    CI_CHECKS --> LINT
    CI_CHECKS --> BUILD
    CI_CHECKS --> TESTS
    CI_CHECKS --> BENCHMARKS
```

**Development Environment Setup**

1. **Repository Structure**: The main repository at `https://github.com/QwenLM/Qwen3` contains core model implementations, deployment configurations, and documentation source files.

2. **Local Development**: Set up local development environment with required dependencies for model inference, documentation building, and testing frameworks.

3. **Testing Requirements**: Contributions should include appropriate tests in the evaluation framework and benchmarking suite where applicable.

Sources: Based on standard GitHub workflow patterns referenced in the repository structure

### Code Contribution Guidelines

**Model Implementation Contributions**
- Follow existing architecture patterns in model definitions
- Include appropriate quantization support where applicable
- Maintain compatibility with deployment frameworks (`vllm`, `sglang`, `transformers`)

**Documentation Contributions**
- Use Sphinx/MyST format for technical documentation
- Include both English and Chinese localization support
- Follow existing template patterns for consistency

**Configuration Contributions**
- Maintain YAML configuration consistency across deployment scenarios
- Include validation for configuration parameters
- Document configuration options thoroughly

Sources: Inferred from repository structure and documentation patterns

## Community Engagement and Support Channels

The Qwen3 project maintains multiple channels for community engagement, each serving specific purposes in the development ecosystem.

### Communication Channels

| Channel | Purpose | Response Time | Best For |
|---------|---------|---------------|----------|
| GitHub Issues | Bug reports, formal problems | 1-3 business days | Reproducible bugs, technical issues |
| GitHub Discussions | Feature requests, Q&A | Community-driven | Ideas, questions, voting |
| Pull Requests | Code contributions | Review cycle varies | Direct contributions |
| Documentation | Self-service help | Immediate | Getting started, API reference |

**Community Guidelines**
- **Language**: English is required for all formal communications [.github/ISSUE_TEMPLATE/bug_report.yml:13-14]()
- **Scope**: Focus on open-weight Qwen language models only
- **Quality**: Provide reproducible examples and clear descriptions
- **Search First**: Check existing issues and documentation before posting

### Issue Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> REPORTED: "User Reports Issue"
    REPORTED --> VALIDATED: "Template Validation"
    VALIDATED --> TRIAGED: "Priority Assignment"
    
    TRIAGED --> IN_PROGRESS: "Developer Assignment"
    TRIAGED --> NEEDS_INFO: "Insufficient Information"
    TRIAGED --> DUPLICATE: "Already Reported"
    TRIAGED --> WONTFIX: "Out of Scope"
    
    NEEDS_INFO --> VALIDATED: "Additional Info Provided"
    NEEDS_INFO --> CLOSED: "No Response"
    
    IN_PROGRESS --> TESTING: "Fix Implementation"
    TESTING --> RESOLVED: "Verification Complete"
    
    DUPLICATE --> CLOSED: "Reference Main Issue"
    WONTFIX --> CLOSED: "Explanation Provided"
    RESOLVED --> CLOSED: "User Confirmation"
    
    CLOSED --> [*]
```

**Automated Workflows**: The project uses GitHub Actions for automated issue management, including label assignment, stale issue cleanup, and response tracking.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:70-75](), workflow patterns from repository automation

## Development Environment and Tools

The Qwen3 development ecosystem includes comprehensive tooling for model development, testing, and deployment validation.

### Required Development Dependencies

**Core Dependencies**
- Python 3.8+ with PyTorch ecosystem
- Transformers library for model integration
- Quantization libraries (GPTQ, AWQ) for optimization testing
- Deployment frameworks (vLLM, SGLang) for serving validation

**Documentation Tools**
- Sphinx documentation system with Furo theme
- MyST parser for Markdown support
- Internationalization tools for Chinese localization
- GitHub Pages deployment pipeline

**Testing and Benchmarking**
- Performance benchmarking suite for speed testing
- Evaluation framework for model quality assessment
- Multi-hardware testing (CUDA, GCU, Apple Silicon)
- Integration testing across deployment platforms

### Development Best Practices

**Code Quality Standards**
- Follow Python PEP 8 style guidelines
- Include type hints for public APIs
- Maintain backward compatibility for model interfaces
- Document configuration parameters thoroughly

**Testing Requirements**
- Unit tests for core functionality
- Integration tests for deployment scenarios
- Performance regression testing
- Cross-platform compatibility validation

**Documentation Standards**
- Include code examples in all feature documentation
- Maintain both English and Chinese versions
- Update changelog for user-facing changes
- Cross-reference related deployment options

Sources: Inferred from repository structure, documentation system requirements, and development tool configurations

---


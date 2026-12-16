<!-- source: DeepWiki mcp.deepwiki.com · repo alirezarezvani/claude-skills · page 4 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/README.md](.claude/commands/README.md)
- [.claude/commands/git/clean.md](.claude/commands/git/clean.md)
- [.claude/commands/git/cm.md](.claude/commands/git/cm.md)
- [.claude/commands/git/cp.md](.claude/commands/git/cp.md)
- [.claude/commands/git/pr.md](.claude/commands/git/pr.md)
- [.claude/commands/review.md](.claude/commands/review.md)
- [.claude/commands/security-scan.md](.claude/commands/security-scan.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/skill_improvement.md](.github/ISSUE_TEMPLATE/skill_improvement.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONVENTIONS.md](CONVENTIONS.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the contribution lifecycle, developer tooling, quality assurance commands, and authoring guidelines for the Claude Skills repository. It acts as the primary reference for developers and AI agents adding new capabilities or maintaining existing skill domains.

As a parent page, this guide outlines the core pillars of repository contribution and links to dedicated child pages for detailed deep dives:
- For contribution lifecycles, issue/PR templates, and branching rules, see [Development Workflow](#4.1).
- For repository slash commands (`/git:cm`, `/git:cp`, `/git:pr`, `/review`, `/security-scan`), see [Git Workflow and Commands](#4.2).
- For skill authoring tooling, validation scripts, and testing pipelines, see [Skill Authoring Toolchain](#4.3).
- For template structures and per-domain governance files, see [Templates and Domain CLAUDE.md Guides](#4.4).

---

## Contribution Lifecycle and Standards

All contributions to the repository—whether from human developers or automated agents—must strictly adhere to the contribution guidelines (`CONTRIBUTING.md`) and technical conventions (`CONVENTIONS.md`). All pull requests must target the `dev` branch rather than `main` [CONTRIBUTING.md:9-11]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Idea[""NewSkillIdea""]
        PRDesc[""PullRequestDescription""]
    end

    subgraph "CodeEntitySpace"
        ContribMD[""CONTRIBUTING.md""]
        ConvMD[""CONVENTIONS.md""]
        SkillDir[""domain/skill-name/SKILL.md""]
        CIWorkflow["".github/workflows/ci-quality-gate.yml""]
    end

    Idea --> ContribMD
    ContribMD --> ConvMD
    ConvMD --> SkillDir
    SkillDir --> CIWorkflow
    CIWorkflow --> PRDesc

    style Idea fill:none
    style PRDesc fill:none
    style ContribMD fill:none
    style ConvMD fill:none
    style SkillDir fill:none
    style CIWorkflow fill:none
```

Key engineering rules enforced across all contributions include:
- **Frontmatter restriction:** `SKILL.md` frontmatter must contain strictly `name` and `description` fields only [CONTRIBUTING.md:78-88]().
- **Line limits:** `SKILL.md` files must remain under 500 lines; detailed guides should be migrated to `references/` [CONTRIBUTING.md:89-94]().
- **Standard library Python:** All automation scripts inside `scripts/` must be pure Python using standard libraries only, supporting `--help` and `--json` outputs [CONTRIBUTING.md:95-124]().

For detailed rules on the review queue, PR checklists, and branch re-targeting, see [Development Workflow](#4.1).

Sources: [CONTRIBUTING.md:1-226](), [CONVENTIONS.md:1-202]()

---

## Repository Slash Commands and Automation

The repository supplies a suite of custom slash commands located in `.claude/commands/` that abstract git operations and local quality checks into streamlined actions [.claude/commands/README.md:1-5]().

```mermaid
graph LR
    subgraph "CommandInterface"
        ReviewCmd[""/review""]
        SecScanCmd[""/security-scan""]
        GitCpCmd[""/git:cp""]
    end

    subgraph "ValidationCodeEntities"
        YamlLint[""yamllint""]
        CheckJson[""check-jsonschema""]
        Gitleaks[""gitleaks detect""]
        Safety[""safety check""]
    end

    ReviewCmd --> YamlLint
    ReviewCmd --> CheckJson
    SecScanCmd --> Gitleaks
    SecScanCmd --> Safety
    GitCpCmd --> ReviewCmd

    style ReviewCmd fill:none
    style SecScanCmd fill:none
    style GitCpCmd fill:none
    style YamlLint fill:none
    style CheckJson fill:none
    style Gitleaks fill:none
    style Safety fill:none
```

Core automation commands include:
- `/review`: Executes local quality gates including YAML linting, JSON schema validation, Python compilation checks, and markdown link verification [.claude/commands/review.md:1-33]().
- `/security-scan`: Scans for hardcoded secrets via `gitleaks` and vulnerability audits via `safety` [.claude/commands/security-scan.md:1-22]().
- `/git:cm`, `/git:cp`, `/git:pr`: Manage staging, Conventional Commits, and pull request creation [.claude/commands/README.md:9-16]().

For a complete breakdown of command options, commit message formats, and emergency bypass workflows, see [Git Workflow and Commands](#4.2).

Sources: [.claude/commands/README.md:1-306](), [.claude/commands/review.md:1-33](), [.claude/commands/security-scan.md:1-22]()

---

## Skill Authoring Toolchain

Developing new skills is supported by validation tools and authoring standards. Every skill must fit cleanly into one of the designated domain directories [CONVENTIONS.md:9-38](). 

The authoring toolchain tests structure, validates script behavior, and enforces security policies locally before submission [CONTRIBUTING.md:141-152]().

For detailed instructions on description validation,progressive disclosure design, and the book-to-skill conversion pipeline, see [Skill Authoring Toolchain](#4.3).

Sources: [CONTRIBUTING.md:141-152](), [CONVENTIONS.md:9-38]()

---

## Templates and Domain CLAUDE.md Guides

To maintain architectural uniformity across thousands of files, the repository maintains standardized templates (`templates/`) and domain-specific instruction files (`CLAUDE.md`, `GEMINI.md`) that constrain agent behavior in each directory.

For information on using `templates/agent-template.md` and respecting per-domain constraints, see [Templates and Domain CLAUDE.md Guides](#4.4).

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-24](), [CONVENTIONS.md:1-202]()

---


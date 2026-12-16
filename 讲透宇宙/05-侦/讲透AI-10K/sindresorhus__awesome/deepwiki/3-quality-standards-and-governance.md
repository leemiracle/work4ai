<!-- source: DeepWiki mcp.deepwiki.com · repo sindresorhus/awesome · page 3 Quality Standards and Governance · fetched 2026-11-19 -->

# Quality Standards and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/repo_linter.sh](.github/workflows/repo_linter.sh)
- [awesome.md](awesome.md)
- [code-of-conduct.md](code-of-conduct.md)
- [pull_request_template.md](pull_request_template.md)

</details>



## Purpose and Scope

This document provides an overview of the multi-layered quality assurance system that maintains high standards across the 1000+ lists in the Awesome ecosystem. The governance framework combines three complementary mechanisms: content standards defined in the Awesome Manifesto, community behavioral guidelines through the Code of Conduct, and automated technical validation via CI/CD workflows.

The quality system operates at multiple levels to ensure that only truly "awesome" content—curated rather than collected—is accepted into the main index. This page describes the overall architecture and interaction of these quality mechanisms. For detailed information about specific components, see:
- [The Awesome Manifesto](#3.1) - Content curation principles and structural requirements
- [Community Code of Conduct](#3.2) - Behavioral standards and enforcement
- [Automated Quality Validation](#3.3) - CI/CD workflow and linting infrastructure

## Quality Assurance Architecture

The Awesome project employs a defense-in-depth approach with three distinct quality control layers that operate sequentially and interdependently. This architecture ensures that quality issues are caught at multiple stages, reducing maintainer burden while maintaining high standards.

```mermaid
graph TB
    subgraph "Layer 1: Pre-Submission Education"
        awesome_md["awesome.md<br/>Manifesto & Standards"]
        create_list["create-list.md<br/>Creation Guide"]
        contributing_md["contributing.md<br/>Contribution Guide"]
    end
    
    subgraph "Layer 2: Submission Requirements"
        pr_template["pull_request_template.md<br/>70+ Item Checklist"]
        maturation["30-Day Maturation Gate"]
        peer_review["Mandatory Peer Review<br/>(2 PRs minimum)"]
        unicorn_comment["Unicorn Comment<br/>Verification Token"]
    end
    
    subgraph "Layer 3: Automated Technical Validation"
        gh_actions["main.yml<br/>GitHub Actions Trigger"]
        repo_linter["repo_linter.sh<br/>Git Diff Parser"]
        awesome_lint["awesome-lint<br/>External Validator"]
    end
    
    subgraph "Layer 4: Manual Review"
        maintainer_review["Maintainer Review"]
        checklist_verification["Checklist Verification"]
        standards_compliance["Standards Compliance Check"]
    end
    
    subgraph "Behavioral Governance"
        code_of_conduct["code-of-conduct.md<br/>Contributor Covenant"]
        enforcement["Enforcement Mechanism<br/>sindresorhus@gmail.com"]
    end
    
    contributor["Contributor"] --> awesome_md
    contributor --> create_list
    contributor --> contributing_md
    
    awesome_md --> pr_template
    create_list --> pr_template
    
    pr_template --> maturation
    pr_template --> peer_review
    pr_template --> unicorn_comment
    
    unicorn_comment --> gh_actions
    gh_actions --> repo_linter
    repo_linter --> awesome_lint
    
    awesome_lint --> maintainer_review
    maintainer_review --> checklist_verification
    maintainer_review --> standards_compliance
    
    standards_compliance --> merge_decision["Merge Decision"]
    
    code_of_conduct -.-> contributor
    code_of_conduct -.-> maintainer_review
    
    merge_decision -->|"Approved"| readme_md["readme.md<br/>Main Index"]
    merge_decision -->|"Rejected"| iteration["Request Changes"]
    iteration -.-> contributor
```

**Quality Gate Distribution by Importance Score:**

| Layer | Key Component | Importance | Purpose |
|-------|--------------|-----------|---------|
| Pre-Submission | `awesome.md` | 22.61 | Define content standards |
| Submission | `pull_request_template.md` | 50.39 | Enforce 70+ requirements |
| Automated | `repo_linter.sh` | 4.78 | Technical validation |
| Manual | Maintainer review | N/A | Subjective quality assessment |
| Behavioral | `code-of-conduct.md` | 5.36 | Community governance |

Sources: [pull_request_template.md:1-104](), [awesome.md:1-86](), [code-of-conduct.md:1-75](), [.github/workflows/repo_linter.sh:1-23](), [.github/workflows/main.yml:1-15]()

## Quality Control Mechanisms

### The Pull Request Template: Central Quality Enforcement

The `pull_request_template.md` file serves as the primary quality enforcement mechanism with an importance score of 50.39—more than double any individual guideline document. It contains over 70 specific requirements organized into two major categories: pull request requirements and awesome list requirements.

```mermaid
graph LR
    subgraph "PR Template Structure"
        header["PR Header<br/>URL & Description Placeholders"]
        requirements_section["Requirements Section<br/>Lines 13-40"]
        list_requirements["List Requirements<br/>Lines 41-102"]
        verification["Verification Command<br/>Line 103"]
    end
    
    subgraph "Key Quality Gates"
        no_draft["No Draft PRs<br/>Line 15"]
        peer_review_req["Review 2 Other PRs<br/>Line 17-18"]
        title_format["Title Format Check<br/>Lines 20-28"]
        description_format["Description Format<br/>Lines 29-34"]
        maturity_gate["30-Day Maturity<br/>Line 43"]
        awesome_lint_req["awesome-lint Validation<br/>Line 44"]
        unicorn_token["Unicorn Comment<br/>Line 89"]
    end
    
    subgraph "Enforced Standards"
        awesome_md_ref["References awesome.md<br/>Line 19"]
        license_requirement["CC0 License Preferred<br/>Lines 83-89"]
        badge_requirement["Awesome Badge Required<br/>Lines 74-77"]
        toc_requirement["Table of Contents<br/>Lines 78-82"]
    end
    
    header --> requirements_section
    requirements_section --> list_requirements
    list_requirements --> verification
    
    requirements_section --> no_draft
    requirements_section --> peer_review_req
    requirements_section --> title_format
    requirements_section --> description_format
    
    list_requirements --> maturity_gate
    list_requirements --> awesome_lint_req
    list_requirements --> unicorn_token
    
    list_requirements --> awesome_md_ref
    list_requirements --> license_requirement
    list_requirements --> badge_requirement
    list_requirements --> toc_requirement
```

**Critical Quality Gates in pull_request_template.md:**

| Gate | Line Reference | Purpose | Enforcement |
|------|----------------|---------|-------------|
| No Draft PRs | [15]() | Prevent incomplete submissions | Manual check |
| Peer Review Requirement | [17-18]() | Foster community engagement | Contributor must comment |
| Title Format | [20-28]() | Standardize naming (`Add Name of List`) | Manual verification |
| 30-Day Maturation | [43]() | Ensure project stability | Timestamp check |
| `awesome-lint` Validation | [44]() | Technical compliance | Automated via CI/CD |
| Unicorn Comment | [89]() | Verify guideline reading | Manual check |
| CC0 License | [84]() | Preferred licensing | Manual verification |

Sources: [pull_request_template.md:1-104]()

### The Three-Layer Validation System

The quality assurance system operates through three distinct but interconnected layers, each catching different classes of issues:

```mermaid
sequenceDiagram
    participant Contributor
    participant awesome_md as "awesome.md<br/>(Standards)"
    participant pr_template as "pull_request_template.md<br/>(Checklist)"
    participant main_yml as "main.yml<br/>(CI Trigger)"
    participant repo_linter as "repo_linter.sh<br/>(Parser)"
    participant awesome_lint as "awesome-lint<br/>(Validator)"
    participant Maintainer
    
    Note over Contributor,awesome_md: Layer 1: Educational
    Contributor->>awesome_md: Read manifesto
    awesome_md-->>Contributor: Learn curation principles
    
    Note over Contributor,pr_template: Layer 2: Structural
    Contributor->>pr_template: Open PR with checklist
    pr_template-->>Contributor: 70+ requirements
    Contributor->>Contributor: Wait 30 days
    Contributor->>Contributor: Review 2 other PRs
    Contributor->>pr_template: Comment "unicorn"
    
    Note over main_yml,awesome_lint: Layer 3: Automated Technical
    pr_template->>main_yml: PR modifies readme.md
    main_yml->>repo_linter: Execute linter script
    repo_linter->>repo_linter: Parse git diff (lines 4-11)
    repo_linter->>repo_linter: Extract repo URL (lines 9-11)
    repo_linter->>repo_linter: Clone repository (lines 18-20)
    repo_linter->>awesome_lint: Run npx awesome-lint (line 21)
    awesome_lint-->>Maintainer: Validation results
    
    Note over Maintainer: Layer 4: Manual Subjective
    Maintainer->>pr_template: Verify checklist completion
    Maintainer->>awesome_md: Check standards compliance
    Maintainer->>Maintainer: Assess curation quality
    
    alt All checks pass
        Maintainer->>Contributor: Approve and merge
    else Issues found
        Maintainer->>Contributor: Request changes
    end
```

Sources: [.github/workflows/main.yml:1-15](), [.github/workflows/repo_linter.sh:1-23](), [pull_request_template.md:17-18,43,44,89](), [awesome.md:1-86]()

### Automated Validation Pipeline

The CI/CD workflow automatically validates new list submissions by cloning and linting the external repository. This automation significantly reduces maintainer burden by catching technical issues before human review.

**Workflow Trigger Configuration:**

The `main.yml` workflow triggers only on pull requests that modify `readme.md`:

```
Trigger Conditions (main.yml):
- Event: pull_request
- Branch: main (line 3)
- Path filter: readme.md (line 5)
- Runner: ubuntu-latest (line 8)
- Steps: Checkout with full history (line 12) + Execute linter (line 14)
```

**Repository Linter Logic:**

The `repo_linter.sh` script implements a sophisticated parsing strategy:

```mermaid
flowchart TD
    start["repo_linter.sh Execution"]
    
    git_diff["git diff origin/main -- readme.md<br/>(Line 5)"]
    grep_plus["grep ^+<br/>Find lines starting with +<br/>(Line 7)"]
    grep_readme["grep -Eo 'https.*#readme'<br/>Extract URL pattern<br/>(Line 9)"]
    sed_clean["sed 's/#readme//'<br/>Remove #readme suffix<br/>(Line 11)"]
    
    check_empty{"REPO_TO_LINT<br/>empty?<br/>(Line 14)"}
    
    exit_quiet["Echo 'No new link found'<br/>(Line 15)"]
    
    clone_setup["mkdir cloned && cd cloned<br/>(Lines 18-19)"]
    git_clone["git clone $REPO_TO_LINT .<br/>(Line 20)"]
    run_lint["npx awesome-lint<br/>(Line 21)"]
    
    start --> git_diff
    git_diff --> grep_plus
    grep_plus --> grep_readme
    grep_readme --> sed_clean
    sed_clean --> check_empty
    
    check_empty -->|"Yes"| exit_quiet
    check_empty -->|"No"| clone_setup
    clone_setup --> git_clone
    git_clone --> run_lint
```

**Key Implementation Details:**

| Step | Code Reference | Purpose |
|------|----------------|---------|
| Git Diff | [repo_linter.sh:5]() | Compare PR branch to `origin/main` |
| Filter Additions | [repo_linter.sh:7]() | Find only added lines (`grep ^+`) |
| URL Extraction | [repo_linter.sh:9]() | Regex pattern match for repository URLs |
| Suffix Removal | [repo_linter.sh:11]() | Clean `#readme` from URL |
| Empty Check | [repo_linter.sh:14]() | Exit gracefully if no new link |
| Repository Clone | [repo_linter.sh:18-20]() | Fetch external repository |
| Lint Execution | [repo_linter.sh:21]() | Run `awesome-lint` validation |

Sources: [.github/workflows/main.yml:1-15](), [.github/workflows/repo_linter.sh:1-23]()

## Standards and Philosophy

### The Awesome Manifesto

The `awesome.md` file defines the philosophical foundation of what makes content "awesome". It establishes the fundamental principle: **"curation, not collection"** ([awesome.md:3]()).

**Core Principles from awesome.md:**

| Principle | Line Reference | Description |
|-----------|----------------|-------------|
| Only Awesome is Awesome | [7-9]() | Personal recommendation required; leave stuff out rather than include too much |
| Descriptive Explanations | [55-57]() | Inform readers *why* items are on the list and how they benefit |
| Clear Scope | [59-61]() | Succinct description at top; list covers specific scope only |
| Grammar Standards | [63-65]() | Grammatically correct, typo-free, no Markdown errors |
| CC0 License Recommendation | [67-71]() | Creative Commons CC0 preferred over code licenses |
| Contribution Guidelines | [73-77]() | Clear understanding of how to contribute |
| Proper Stylization | [79-81]() | Table of contents, categories, images, consistent formatting |
| Respect Opinions | [83-85]() | Accept other people's perspectives |

**Badge System Standards:**

The manifesto defines two badge types with strict usage rules:

1. **Awesome Badge** ([awesome.md:12-28]()):
   - For awesome lists themselves
   - Placed at top next to title
   - Three variants: regular, flat, flat2
   - Cannot be modified
   - Allowed on private lists

2. **Mentioned Badge** ([awesome.md:31-53]()):
   - For projects featured in awesome lists
   - Requires placeholder customization (list name and URL)
   - Two variants: regular, flat
   - Cannot be modified

Sources: [awesome.md:1-86]()

### Community Behavioral Standards

The `code-of-conduct.md` implements the Contributor Covenant v1.4, establishing behavioral expectations for all participants. This governance layer operates independently from content quality standards, focusing on interpersonal conduct.

**Code of Conduct Structure:**

```mermaid
graph TB
    subgraph "Pledge Section"
        pledge["Our Pledge<br/>Lines 3-10<br/>Harassment-free environment"]
    end
    
    subgraph "Standards Definition"
        positive["Positive Behaviors<br/>Lines 14-21<br/>Welcoming, respectful, empathetic"]
        negative["Unacceptable Behaviors<br/>Lines 23-32<br/>Harassment, trolling, privacy violations"]
    end
    
    subgraph "Responsibilities"
        maintainer_duties["Maintainer Responsibilities<br/>Lines 36-44<br/>Clarify standards, corrective action"]
    end
    
    subgraph "Scope"
        applicability["Scope Definition<br/>Lines 48-53<br/>Project and public spaces"]
    end
    
    subgraph "Enforcement"
        reporting["Reporting Mechanism<br/>Lines 57-58<br/>sindresorhus@gmail.com"]
        investigation["Investigation Process<br/>Lines 59-60<br/>Review and respond"]
        consequences["Consequences<br/>Lines 64-66<br/>Maintainer repercussions possible"]
    end
    
    pledge --> positive
    pledge --> negative
    positive --> maintainer_duties
    negative --> maintainer_duties
    maintainer_duties --> applicability
    applicability --> reporting
    reporting --> investigation
    investigation --> consequences
```

**Key Elements:**

| Component | Line Reference | Purpose |
|-----------|----------------|---------|
| Pledge | [5-10]() | Commitment to inclusive environment |
| Positive Standards | [17-21]() | Expected behaviors (inclusive language, respect, empathy) |
| Negative Standards | [25-32]() | Prohibited behaviors (harassment, trolling, doxxing) |
| Maintainer Powers | [36-44]() | Authority to remove/edit contributions and ban contributors |
| Reporting Email | [58]() | `sindresorhus@gmail.com` for incident reports |
| Confidentiality | [61]() | Reporter privacy maintained |
| Attribution | [70-71]() | Contributor Covenant v1.4 |

Sources: [code-of-conduct.md:1-75]()

## Quality Metrics and Enforcement

### Requirement Density Analysis

The pull request template contains over 70 discrete quality requirements distributed across two main categories. This high requirement density creates significant friction, intentionally filtering for committed contributors:

**Requirement Distribution:**

| Category | Requirements | Complexity |
|----------|-------------|------------|
| Pull Request Meta | ~13 | Low to Medium |
| List Content | ~40 | High |
| List Structure | ~15 | Medium |
| Process | ~5 | High (time-based) |

**Process Barriers:**

1. **30-Day Maturation** ([pull_request_template.md:43]()): Prevents premature submissions
2. **Peer Review Mandate** ([pull_request_template.md:17-18]()): Requires reviewing 2 other PRs with substantial feedback
3. **Unicorn Comment** ([pull_request_template.md:89]()): Forcing function to verify guideline reading
4. **No Blockchain** ([pull_request_template.md:38]()): Explicit category exclusion

### Enforcement Mechanisms

The system employs multiple enforcement layers:

```mermaid
graph TD
    submission["Contributor Submission"]
    
    subgraph "Automated Enforcement"
        ci_trigger["GitHub Actions Triggered"]
        linter_parse["repo_linter.sh parses diff"]
        lint_execution["awesome-lint validates structure"]
        lint_result["Technical validation result"]
    end
    
    subgraph "Manual Enforcement"
        checklist_review["Maintainer reviews 70+ checklist"]
        unicorn_check["Verify unicorn comment present"]
        peer_review_check["Confirm 2 PRs reviewed"]
        maturity_check["Verify 30-day age"]
        subjective_quality["Assess curation quality"]
    end
    
    subgraph "Behavioral Enforcement"
        conduct_violation{"Code of Conduct<br/>Violation?"}
        warning["Warning"]
        temp_ban["Temporary Ban"]
        perm_ban["Permanent Ban"]
    end
    
    submission --> ci_trigger
    ci_trigger --> linter_parse
    linter_parse --> lint_execution
    lint_execution --> lint_result
    
    lint_result --> checklist_review
    checklist_review --> unicorn_check
    checklist_review --> peer_review_check
    checklist_review --> maturity_check
    checklist_review --> subjective_quality
    
    submission -.-> conduct_violation
    checklist_review -.-> conduct_violation
    
    conduct_violation -->|"Minor"| warning
    conduct_violation -->|"Moderate"| temp_ban
    conduct_violation -->|"Severe"| perm_ban
    
    lint_result -->|"Fail"| rejection["Reject PR"]
    unicorn_check -->|"Missing"| rejection
    peer_review_check -->|"Incomplete"| changes_requested["Request Changes"]
    maturity_check -->|"Too Young"| changes_requested
    subjective_quality -->|"Low Quality"| changes_requested
    
    subjective_quality -->|"Passes All Gates"| merge["Merge to readme.md"]
```

Sources: [pull_request_template.md:1-104](), [code-of-conduct.md:36-44,57-62](), [.github/workflows/repo_linter.sh:1-23]()

## Integration with Contribution Pipeline

The quality standards integrate tightly with the contribution workflow documented in [Contributing to Awesome](#2). The standards layer enforces the requirements defined by the contribution guides, creating a cohesive system.

**Standards Enforcement at Each Contribution Stage:**

| Stage | Quality Document | Enforcement Type |
|-------|------------------|------------------|
| Pre-submission learning | `awesome.md` | Educational |
| List creation | `create-list.md` + `awesome.md` | Structural guidance |
| PR submission | `pull_request_template.md` | Checklist enforcement |
| Automated validation | `repo_linter.sh` + `awesome-lint` | Technical verification |
| Maintainer review | All documents | Comprehensive assessment |
| Behavioral compliance | `code-of-conduct.md` | Continuous enforcement |

The comprehensive nature of these standards—combined importance score of ~80 for quality documents—reflects the project's commitment to maintaining high curation standards across a decentralized ecosystem of 1000+ lists.

Sources: [pull_request_template.md:1-104](), [awesome.md:1-86](), [code-of-conduct.md:1-75](), [.github/workflows/repo_linter.sh:1-23](), [.github/workflows/main.yml:1-15]()

---


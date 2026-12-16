<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei-templates · page 7 Contributing to Nuclei Templates · fetched 2026-11-19 -->

# Contributing to Nuclei Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/README.tmpl](.github/scripts/README.tmpl)
- [.github/scripts/README_CN.tmpl](.github/scripts/README_CN.tmpl)
- [.github/scripts/README_JA.tmpl](.github/scripts/README_JA.tmpl)
- [.github/scripts/README_KR.tmpl](.github/scripts/README_KR.tmpl)
- [.github/scripts/count-kev-stats.py](.github/scripts/count-kev-stats.py)
- [.github/scripts/update-readme.py](.github/scripts/update-readme.py)
- [.github/scripts/wordpress-plugins-update-requirements.txt](.github/scripts/wordpress-plugins-update-requirements.txt)
- [.github/scripts/wordpress-plugins-update.py](.github/scripts/wordpress-plugins-update.py)
- [.github/workflows/autoassign.yml](.github/workflows/autoassign.yml)
- [.github/workflows/cve2json.yml](.github/workflows/cve2json.yml)
- [.github/workflows/new-templates.yml](.github/workflows/new-templates.yml)
- [.github/workflows/readme-update.yml](.github/workflows/readme-update.yml)
- [.github/workflows/template-checksum.yml](.github/workflows/template-checksum.yml)
- [.github/workflows/template-sign.yml](.github/workflows/template-sign.yml)
- [.github/workflows/templateman.yml](.github/workflows/templateman.yml)
- [.github/workflows/templates-stats.yml](.github/workflows/templates-stats.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/wordpress-plugins-update.yml](.github/workflows/wordpress-plugins-update.yml)
- [PULL_REQUEST_TEMPLATE.md](PULL_REQUEST_TEMPLATE.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KR.md](README_KR.md)
- [http/credential-stuffing/README.md](http/credential-stuffing/README.md)

</details>



This guide covers the submission process, community platforms, and quality standards for contributing templates to the nuclei-templates repository. The repository is powered by community contributions from hundreds of security researchers worldwide.

Related pages: [Community and Contribution Process](#7.1), [Automation and CI/CD Workflows](#7.2).

## 1. Introduction to the Contribution Ecosystem

The nuclei-templates repository operates as a community-driven project with over 11,997 templates contributed by researchers globally [README.md:70](). Contributions flow through GitHub pull requests and issues, undergo automated validation, and integrate into the main repository for use by the Nuclei scanner.

**Contribution Lifecycle with Code Entities**

```mermaid
flowchart TD
    A["Contributor"] -->|"Submits"| B["Pull Request"]
    A -->|"Reports"| C["GitHub Issues"]
    
    B -->|"Triggers"| D["tests.yml workflow"]
    C -->|"Triggers"| E["autoassign.yml"]
    
    D -->|"Runs"| F["yamllint"]
    D -->|"Runs"| G["nuclei -validate"]
    D -->|"Runs"| H["weak-matcher-checks.sh"]
    
    B -->|"After merge"| I["template-sign.yml"]
    I -->|"Executes"| J["nuclei -sign"]
    
    B -->|"After merge"| K["template-checksum.yml"]
    K -->|"Generates"| L["templates-checksum.txt"]
    
    B -->|"After merge"| M["new-templates.yml"]
    M -->|"Updates"| N[".new-additions"]
    
    B -->|"On push to main"| O["cve2json.yml"]
    O -->|"Generates"| P["cves.json"]
    
    B -->|"On tag release"| Q["templates-stats.yml"]
    Q -->|"Generates"| R["TEMPLATES-STATS.md"]
    Q -->|"Generates"| S["TEMPLATES-STATS.json"]
```

Sources: [.github/workflows/tests.yml:1-84](), [.github/workflows/autoassign.yml:1-165](), [.github/workflows/template-sign.yml:1-71](), [.github/workflows/template-checksum.yml:1-34](), [.github/workflows/new-templates.yml:1-36](), [.github/workflows/cve2json.yml:1-32](), [.github/workflows/templates-stats.yml:1-40]()

## 2. Community Platforms and Contribution Channels

The nuclei-templates project provides multiple channels for contribution and discussion [README.md:16-23]().

**Community Platforms**

| Platform | Purpose | Link |
|----------|---------|------|
| GitHub Repository | Template submissions, issues, discussions | [projectdiscovery/nuclei-templates](https://github.com/projectdiscovery/nuclei-templates) |
| Discord Server | Real-time chat, maintainer discussions | [discord.gg/projectdiscovery](https://discord.gg/projectdiscovery) |
| Twitter | Announcements, updates | [@pdnuclei](https://twitter.com/pdnuclei) |
| Documentation | Template creation guides | [docs.projectdiscovery.io](https://docs.projectdiscovery.io/templates/introduction) |

Sources: [README.md:10-23](), [README.md:85-101]()

**Contribution Channels**

Contributors can engage through four primary channels [README.md:27-29]():

1. **Pull Requests** - Template submissions and code improvements.
2. **Template Suggestions** - GitHub Issues using the `submit-template.md` template [README.md:86]().
3. **Bug Reports** - GitHub Issues for false positives/negatives using `bug_report.md` [README.md:86]().
4. **Feature Requests** - GitHub Issues for engine or template enhancements using `feature_request.md` [README.md:86]().
5. **Discussions** - GitHub Discussions board for Q&A and ideas [README.md:94]().

## 3. Auto-Assignment System

When issues or pull requests are opened, an automated fairness-based assignment system distributes work across maintainers.

**Assignment Algorithm**

The [.github/workflows/autoassign.yml:1-165]() workflow implements a "least recent then fewest in lookback" algorithm:

```mermaid
flowchart TD
    A["Issue/PR Opened"] --> B["autoassign.yml triggers"]
    B --> C["Build Statistics"]
    
    C --> D["Count issues/PRs<br>from last 7 days"]
    C --> E["Track last assignment<br>timestamp per user"]
    
    D --> F["pick() function"]
    E --> F
    
    F --> G["Filter candidates<br>exclude: author, existing assignees"]
    F --> H["Sort by count ASC"]
    H --> I["Sort by timestamp ASC"]
    I --> J["Sort alphabetically"]
    
    J --> K["Select lowest ranked user"]
    
    K --> L["Assign to issue/PR"]
    
    subgraph "User Pools"
        M["ISSUE_ASSIGNEES<br>pussycat0x, ritikchaddha,<br>DhiyaneshGeek, akokonunes,<br>theamanrawat"]
        N["REVIEW_POOL<br>pussycat0x, ritikchaddha,<br>DhiyaneshGeek, akokonunes,<br>theamanrawat"]
    end
```

**Maintainer Pools**

The workflow defines two pools at [.github/workflows/autoassign.yml:31-36]():

- **Issue Assignees**: `pussycat0x`, `ritikchaddha`, `DhiyaneshGeek`, `akokonunes`, `theamanrawat`.
- **Review Pool**: Same as issue assignees, used for `pull_request_target` events.

The algorithm uses a 7-day lookback window ([.github/workflows/autoassign.yml:37]()) as a tie-breaker fairness metric, ensuring equitable distribution of review work. For details, see [Community and Contribution Process](#7.1).

Sources: [.github/workflows/autoassign.yml:1-165]()

## 4. Template Quality Standards

All submitted templates must meet quality standards enforced through automated validation and manual review.

### 4.1 Required Template Fields

Every template must include essential fields in the `info` section to support the repository's metadata system [README.md:57-68]():

| Field | Description | Example |
|-------|-------------|---------|
| `id` | Unique identifier (lowercase, hyphenated) | `wordpress-plugin-detect` |
| `name` | Descriptive name of the detection | `Plugin Name Detection` |
| `author` | GitHub username | `ricardomaia` |
| `severity` | Impact level | `info`, `low`, `medium`, `high`, `critical` |
| `tags` | Categorization tags | `tech, wordpress, wp-plugin` |

Sources: [.github/scripts/wordpress-plugins-update.py:112-123](), [README.md:57-68]()

### 4.2 Template Directory Structure

Templates are organized by protocol and purpose. Major directories include [README.md:57-68]():

- `http/`: Web-based vulnerability and technology detection (9,281 files).
- `cloud/`: Cloud infrastructure security checks (659 files).
- `network/`: Network protocol templates (259 files).
- `code/`: Static analysis and local audit templates (251 files).
- `dast/`: Dynamic Application Security Testing templates (240 files).

Sources: [README.md:57-68]()

## 5. Automated Validation Pipeline

Pull requests trigger a three-stage validation pipeline before merge.

**Three-Stage Validation Process**

```mermaid
flowchart TD
    A["Pull Request Opened"] --> B["tests.yml triggered"]
    
    subgraph "Stage 1: YAML Linting"
        B --> C["yamllint-github-action"]
        C --> D["Check YAML syntax"]
        D --> E[".yamllint config"]
    end
    
    subgraph "Stage 2: Nuclei Validation"
        E --> F["nuclei -validate"]
        F --> G["nuclei -duc -lfa"]
        G --> H["Check template logic"]
        H --> I["Exclude: .github, code, helpers"]
    end
    
    subgraph "Stage 3: Weak Matcher Check"
        I --> J["dorny/paths-filter"]
        J --> K["Detect changed templates"]
        K --> L["weak-matcher-checks.sh"]
        L --> M["Test against HONEYPOT_URL"]
    end
    
    M --> O["Pass/Fail Result"]
```

### 5.1 Stage 1: YAML Linting
The `lint` job ([.github/workflows/tests.yml:10-20]()) uses `yamllint` with the repository's [.yamllint]() configuration to ensure consistent formatting.

### 5.2 Stage 2: Nuclei Validation
The `validate` job ([.github/workflows/tests.yml:21-32]()) runs `nuclei -validate` to catch syntax errors, missing fields, or invalid protocol logic.

### 5.3 Stage 3: Weak Matcher Detection
The `weak-matcher-checks` job ([.github/workflows/tests.yml:33-84]()) runs the `weak-matcher-checks.sh` script against a honeypot URL (`http://honey.scanme.sh`). If a template matches the honeypot, it is flagged for potential false positives and labeled `false-positive` [.github/workflows/tests.yml:79]().

For details, see [Automation and CI/CD Workflows](#7.2).

Sources: [.github/workflows/tests.yml:1-84]()

## 6. Post-Merge Automation

After a PR is merged into `main`, several automated workflows maintain repository health:

- **Template Signing**: [.github/workflows/template-sign.yml:1-71]() signs templates using `nuclei -sign` to ensure authenticity.
- **Checksum Generation**: [.github/workflows/template-checksum.yml:1-34]() updates `templates-checksum.txt`.
- **Metadata Generation**: [.github/workflows/cve2json.yml:1-32]() aggregates CVE templates into `cves.json`.
- **WordPress Updates**: [.github/workflows/wordpress-plugins-update.yml:1-35]() runs daily to update plugin detection templates via [.github/scripts/wordpress-plugins-update.py]().

Sources: [.github/workflows/template-sign.yml:1-71](), [.github/workflows/template-checksum.yml:1-34](), [.github/workflows/cve2json.yml:1-32](), [.github/workflows/wordpress-plugins-update.yml:1-35]()

---


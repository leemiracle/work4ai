<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei-templates · page 8 Template Statistics and Metrics · fetched 2026-11-19 -->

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


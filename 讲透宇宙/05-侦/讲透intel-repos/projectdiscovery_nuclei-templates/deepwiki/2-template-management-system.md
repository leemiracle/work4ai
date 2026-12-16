<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei-templates · page 2 Template Management System · fetched 2026-11-19 -->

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


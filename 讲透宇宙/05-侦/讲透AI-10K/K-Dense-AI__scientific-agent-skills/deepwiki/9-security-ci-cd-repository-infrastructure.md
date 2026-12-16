<!-- source: DeepWiki mcp.deepwiki.com · repo K-Dense-AI/scientific-agent-skills · page 9 Security, CI/CD & Repository Infrastructure · fetched 2026-11-19 -->

# Security, CI/CD & Repository Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [SECURITY.md](SECURITY.md)
- [docs/k-dense-web.gif](docs/k-dense-web.gif)
- [scan_skills.py](scan_skills.py)
- [skills/genomic-intelligence/SKILL.md](skills/genomic-intelligence/SKILL.md)
- [skills/genomic-intelligence/references/api-and-auth.md](skills/genomic-intelligence/references/api-and-auth.md)
- [skills/genomic-intelligence/references/mcp.md](skills/genomic-intelligence/references/mcp.md)
- [skills/genomic-intelligence/references/sequence-acquisition.md](skills/genomic-intelligence/references/sequence-acquisition.md)
- [skills/genomic-intelligence/references/tasks.md](skills/genomic-intelligence/references/tasks.md)

</details>



This section provides a high-level overview of the automated systems and infrastructure components that ensure the Scientific Agent Skills repository remains secure, reliable, and consistently delivered. Central to this are the repository's automated security scanning pipelines and release workflows, managed primarily through GitHub Actions and the `cisco-ai-skill-scanner` tool. These systems interact closely with repository metadata and tooling such as `uv` for dependency management.

---

## Security Scanning Pipeline

The repository employs a comprehensive security scanning framework to evaluate all skills for potential security risks including unsafe code behavior, prompt injection, unauthorized data access, and other vulnerabilities.

### Architecture and Components

The core of the security scanning pipeline is the `scan_skills.py` orchestrator. It uses the `cisco-ai-skill-scanner` package to perform multiple analyses on skill packages stored under the `skills/` directory. The main analyzers are:

| Component             | Purpose                                                       | Code Entity / File Reference                          |
|-----------------------|---------------------------------------------------------------|------------------------------------------------------|
| Orchestrator          | Loads all skills, manages concurrency, performs caching, and generates a comprehensive security report in markdown and JSON formats. | `scan_skills.py` [scan_skills.py:1-192]()           |
| BehavioralAnalyzer     | Performs static analysis targeting code patterns indicating unsafe behavior or data exfiltration. | `BehavioralAnalyzer` imported in `scan_skills.py` [scan_skills.py:38-41]() |
| TriggerAnalyzer        | Analyzes tool triggers and parameters within skills for risky or unexpected inputs. | `TriggerAnalyzer` imported [scan_skills.py:38-41]()  |
| LLMAnalyzer            | Uses a configured large language model to conduct semantic and contextual security audits of the skill's code and instruction content. | `LLMAnalyzer` setup with model and API key [scan_skills.py:95-111]()        |
| CrossSkillScanner      | Detects conflicts or overlaps across multiple skills' descriptions and interfaces, although primarily in a supporting role here. | Mentioned in scanner design [scan_skills.py:187]() (details in child page)  |

The scan output consists of a human-readable report (`docs/security-report.md`) and a machine-readable JSON companion (`docs/security-report.json`). These files are committed automatically back to the repository to provide up-to-date security status on installed skills.

### Automated Workflow

Security scanning is run as a scheduled GitHub Actions workflow on a weekly basis and can be manually triggered if needed. Its main features:

- Runs every Monday at 09:00 UTC (.github/workflows/security-scan.yml)
- Uses Python 3.13 via `uv` setup for environment consistency
- Rescans only changed skills for efficiency, caching prior scan results
- Allows full rescan via manual trigger or if scan/model/tool versions change
- Automatically commits updated security reports for transparency

Detailed information about the scanning operations, scanners' design, and policies is contained in the child page: **[Security Scanning Pipeline (#9.1)]**.

---

## Release Management & CI/CD

The repository implements modern continuous integration and release automation practices to maintain consistent, reproducible, and semantically versioned software delivery.

### Dependency Management and Environment

- Uses `uv` as a high-performance Python package manager and environment tool
- Dependency locking through `uv.lock` ensures consistent package versions for CI and local development [uv.lock:1-52]()
- Python version requirement is ≥3.13, enforced in CI manifests and lockfile
- Sensitive environment data like API keys are excluded from VCS by `.gitignore` [`.gitignore:1-13`]()

### GitHub Actions Release Workflow

The release process is triggered automatically on pushes that update the `pyproject.toml` file on the `main` branch. It can also be run manually.

Key steps include:

- Extracting the version string from `pyproject.toml` using a regex via shell commands [.github/workflows/release.yml:24-29]()
- Checking if a Git tag for this version already exists to avoid duplicate releases [.github/workflows/release.yml:32-41]()
- Fetching the previous tag (if any) to generate changelogs from commit history [.github/workflows/release.yml:42-54]()
- Generating markdown release notes from the commit logs between the previous and current tag [.github/workflows/release.yml:56-83]()
- Creating a new GitHub Release using `softprops/action-gh-release@v2` with the generated notes [.github/workflows/release.yml:84-96]()

This pipeline ensures semantic versioning with clear changelogs that link to Git commit history, enabling maintainers and users to track changes precisely.

Further information on dependency management, versioning strategy, and testing contracts is available in the child page: **[Release Management & CI/CD (#9.2)]**.

---

## Infrastructure Overview and Relations

The following diagrams connect the repository's high-level concepts in security and CI/CD with specific code artifacts, files, and workflow definitions. These maps facilitate navigating from the conceptual infrastructure to their respective code entities.

### Security Scan Pipeline to Code Entities

```mermaid
graph LR
    subgraph "Security Scan Pipeline"
        ScanSkills["scan_skills.py"]
        Behavioral["BehavioralAnalyzer"]
        Trigger["TriggerAnalyzer"]
        LLM["LLMAnalyzer"]
        ReportMd["docs/security-report.md"]
        ReportJson["docs/security-report.json"]
        Workflow[".github/workflows/security-scan.yml"]
    end

    Workflow --> ScanSkills
    ScanSkills --> Behavioral
    ScanSkills --> Trigger
    ScanSkills --> LLM
    ScanSkills --> ReportMd
    ScanSkills --> ReportJson
```

### Release Process Workflow to Files

```mermaid
graph TD
    subgraph "Release Automation"
        ReleaseWF[".github/workflows/release.yml"]
        PyProj["pyproject.toml"]
        ExtractVersion["Extract version from pyproject.toml"]
        CheckTag["Check if tag exists"]
        GenChangelog["Generate release notes from git log"]
        CreateRelease["Create GitHub Release"]
    end

    ReleaseWF --> ExtractVersion
    ExtractVersion --> CheckTag
    CheckTag -- "tag doesn't exist" --> GenChangelog
    GenChangelog --> CreateRelease
```

### Repository Infrastructure Context

```mermaid
graph LR
    subgraph "Repo_Metafiles"
        LockFile["uv.lock"]
        GitIgnore[".gitignore"]
        SecurityMD["SECURITY.md (security policy)"]
    end
    subgraph "CI_CD_Worfklows"
        SecurityScanWF["security-scan.yml"]
        ReleaseWF["release.yml"]
    end
    subgraph "Security_System"
        ScanSkills["scan_skills.py"]
        Analyzers["Behavioral, Trigger, LLM Analyzers"]
        Reports["security-report.md/json"]
    end
    subgraph "Dependency_Management"
        UV["uv (dep manager)"]
    end

    LockFile --> SecurityScanWF
    GitIgnore --> SecurityScanWF
    SecurityScanWF --> ScanSkills
    ScanSkills --> Analyzers
    ScanSkills --> Reports
    ReleaseWF --> UV
```

---

## Links to Child Pages

- For a comprehensive technical deep dive into the security scanning framework, including scanner internals, scan policy presets, analyzer descriptions, and report formats, see:  
  **[Security Scanning Pipeline (#9.1)]**

- For in-depth details on the release pipelines, dependency lockfile management (`uv.lock`), project versioning conventions, and CI test validations, see:  
  **[Release Management & CI/CD (#9.2)]**

---

**Sources:**  
[SECURITY.md:1-87](), [.github/workflows/security-scan.yml:1-71](), [scan_skills.py:1-192](), [.github/workflows/release.yml:1-101](), [uv.lock:1-52](), [.gitignore:1-13]()

---


# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5886/5886.json](2026/5886/5886.json)
- [2026/5886/5886.json.sha256](2026/5886/5886.json.sha256)
- [2026/5886/5886.md](2026/5886/5886.md)
- [2026/5886/5886.md.sha256](2026/5886/5886.md.sha256)
- [2026/Acknowledgments.md](2026/Acknowledgments.md)
- [2026/CVE_index.csv](2026/CVE_index.csv)
- [2026/CVE_index.html](2026/CVE_index.html)
- [2026/CVE_index.md](2026/CVE_index.md)
- [2026/README.md](2026/README.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and scope

The NVIDIA Product Security Repository is a publication channel for NVIDIA security bulletins and related vulnerability data. It publishes human-readable Markdown bulletins, machine-readable CSAF 2.0 advisory JSON, supplementary CVE Record Format files, yearly indexes, acknowledgments, and SHA-256 checksum files. It is a data and documentation repository, not an application runtime or product implementation. [README.md:1-9]()[SECURITY.md:31-35]()

Sources: `README.md`, `SECURITY.md`

## How the repository is organized

Bulletins are grouped by their initial publication year, with older bulletins added gradually. A bulletin ID connects its artifacts: for example, bulletin `5886` appears in the 2026 catalog and as the tracking ID in its CSAF document. Yearly catalogs and indexes provide ways to discover bulletins and CVEs across those packages. [README.md:11-13]()[2026/README.md:1-9]()[2026/5886/5886.json:67-87]()

The publication set offers parallel representations for different readers and tools: Markdown for people, CSAF and CVE JSON for structured consumption, and checksum files alongside artifacts. For directory conventions and navigation, see [Repository Layout and Navigation](#1.1). For the reporting policy and the repository’s security scope, see [Security Policy and Vulnerability Reporting](#1.2). [README.md:5-13]()[SECURITY.md:31-35]()

Sources: `README.md`, `2026/README.md`, `2026/5886/5886.json`, `SECURITY.md`

## From advisory to repository artifacts

The following maps the publication concepts to representative paths and identifiers in the repository. [README.md:5-13]()[SECURITY.md:31-32]()[2026/5886/5886.json:67-87]()[2026/5886/5886.md:1-3]()

**Diagram: Bulletin publication artifacts**

```mermaid
flowchart LR
    Bulletin["Security bulletin 5886"]
    Year["2026/"]
    Package["2026/5886/"]
    Markdown["5886.md"]
    CSAF["5886.json"]
    CVE["CVE-2026-65102.json"]
    Digest["5886.json.sha256"]
    Bulletin --> Year --> Package
    Package --> Markdown
    Package --> CSAF
    Package --> CVE
    Package --> Digest
```

Sources: `README.md`, `SECURITY.md`, `2026/5886/5886.md`, `2026/5886/5886.json`, `2026/5886/5886.json.sha256`

## From vulnerability data to yearly discovery

Yearly artifacts summarize and link to bulletin-level records. For example, the 2026 catalog includes bulletin IDs, titles, publication dates, and CVE links; the CVE index groups information by CVE and affected product/version. [2026/README.md:1-9]()[2026/CVE_index.md:1-8]()

**Diagram: Yearly discovery artifacts**

```mermaid
flowchart LR
    Year["2026/"]
    Catalog["README.md"]
    Index["CVE_index.md"]
    Acknowledgments["Acknowledgments.md"]
    Bulletin["2026/5886/5886.md"]
    Record["2026/5886/CVE-2026-65102.json"]
    Year --> Catalog
    Year --> Index
    Year --> Acknowledgments
    Catalog --> Bulletin
    Index --> Record
```

Sources: `2026/README.md`, `2026/CVE_index.md`, `2026/Acknowledgments.md`, `2026/5886/5886.md`

## Related pages

- [Repository Layout and Navigation](#1.1) — Directory and artifact conventions, yearly catalogs, and navigation.
- [Security Policy and Vulnerability Reporting](#1.2) — How to report suspected issues to NVIDIA PSIRT and what the repository does and does not implement.

Sources: `README.md:11-20`, `SECURITY.md:5-15`, `SECURITY.md:31-49`

---

# Page: Repository Layout and Navigation

# Repository Layout and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2024/5600/5600.json](2024/5600/5600.json)
- [2024/5600/5600.json.sha256](2024/5600/5600.json.sha256)
- [2024/5600/5600.md](2024/5600/5600.md)
- [2024/5600/5600.md.sha256](2024/5600/5600.md.sha256)
- [2024/5600/CVE-2024-0139.json](2024/5600/CVE-2024-0139.json)
- [2024/5600/CVE-2024-0139.json.sha256](2024/5600/CVE-2024-0139.json.sha256)
- [2024/5600/README.md](2024/5600/README.md)
- [2024/Acknowledgments.md](2024/Acknowledgments.md)
- [2024/README.md](2024/README.md)
- [2025/5712/5712.json](2025/5712/5712.json)
- [2025/5712/5712.json.sha256](2025/5712/5712.json.sha256)
- [2025/5712/5712.md](2025/5712/5712.md)
- [2025/5712/5712.md.sha256](2025/5712/5712.md.sha256)
- [2025/5712/CVE-2026-24149.json](2025/5712/CVE-2026-24149.json)
- [2025/5712/CVE-2026-24149.json.sha256](2025/5712/CVE-2026-24149.json.sha256)
- [2025/5712/README.md](2025/5712/README.md)
- [2025/Acknowledgments.md](2025/Acknowledgments.md)
- [2025/README.md](2025/README.md)
- [README.md](README.md)

</details>



## Purpose and scope

This page explains how to navigate the NVIDIA Product Security Repository by publication year and bulletin ID. The repository publishes human-readable Markdown bulletins, machine-readable CSAF advisories, and supplementary CVE Record Format files; bulletins are grouped under the year of their initial publication, and older bulletins may be added retroactively. [README.md:5-13]()

This page focuses on directory conventions and navigation artifacts. It does not describe advisory schemas or the contents of individual formats in depth; those topics belong in the format-specific pages in the wiki. The repository describes Markdown, CSAF, and CVE Record Format as its publication formats. [README.md:5-9]()

Sources: [README.md:5-13]()

## Top-level and yearly organization

The archive is organized by initial publication year. At the repository root, year directories contain bulletins; a year-level `README.md` serves as a catalog with columns for bulletin ID, title, initial publication date, updated publication date, and CVEs. [README.md:11-13]()[2025/README.md:1-5]()

For example, the 2025 catalog links bulletin `5749` to `5749/5749.md` and its CVE records to files under `5749/`. The 2024 catalog likewise links bulletin `5600` to `5600/5600.md` and its CVE record to `5600/CVE-2024-0139.json`. [2025/README.md:3-5]()[2024/README.md:3-6]()

A year directory may also contain `Acknowledgments.md`. Its entries associate acknowledgments with a CVE and link to both the CSAF bulletin file and the Markdown bulletin file. [2025/Acknowledgments.md:1-10]()

| Level | Typical path | Navigation role |
|---|---|---|
| Repository root | `README.md` | Describes the repository purpose and year-based organization. [README.md:5-13]() |
| Year directory | `<year>/README.md` | Catalogs bulletins with IDs, titles, dates, and CVE links. [2025/README.md:1-5]() |
| Year directory | `<year>/Acknowledgments.md` | Groups researcher or organization credits by CVE and links to bulletin artifacts. [2025/Acknowledgments.md:1-10]() |
| Bulletin directory | `<year>/<bulletinID>/` | Holds the bulletin’s contents and a local file catalog. [2025/5712/README.md:1-14]() |

Sources: [README.md:5-13](), [2024/README.md:1-6](), [2025/README.md:1-5](), [2025/Acknowledgments.md:1-10](), [2025/5712/README.md:1-14]()

## Bulletin directory convention

A bulletin is stored under `<year>/<bulletinID>/`. The directory contains a local `README.md` listing the files in that bulletin package. In bulletin `5712`, the local README identifies `5712.md` as the Markdown bulletin and `5712.json` as its CSAF representation. It also lists a CVE JSON file for each included CVE. [2025/5712/README.md:1-14]()

The common naming pattern is:

| Artifact | Example | Role |
|---|---|---|
| Local package catalog | `<year>/<bulletinID>/README.md` | Lists the package files and their descriptions. [2025/5712/README.md:1-14]() |
| Markdown bulletin | `<year>/<bulletinID>/<bulletinID>.md` | Human-readable bulletin. [2025/5712/README.md:5-10]() |
| CSAF advisory | `<year>/<bulletinID>/<bulletinID>.json` | Machine-readable CSAF representation. [2025/5712/README.md:5-10]() |
| CVE record | `<year>/<bulletinID>/CVE-<year>-<number>.json` | Machine-readable record for an individual CVE. [2025/5712/README.md:11-14]() |
| Checksum sidecar | `<artifact-name>.sha256` | SHA-256 digest file listed alongside the corresponding artifact. [2025/5712/README.md:7-14]() |

The bulletin ID is also used as the basename of the Markdown and CSAF files. CVE records use the CVE identifier as their basename. The local README makes these filenames discoverable without requiring consumers to infer the full package contents from the year catalog. [2025/5712/README.md:5-14]()

Sources: [2025/5712/README.md:1-14]()

## Package navigation: from catalog entries to files

The year-level catalog provides the first navigation step: its bulletin ID links to the Markdown file, while its CVE column links to the CVE JSON records. From the bulletin directory, the local `README.md` enumerates the Markdown, CSAF, CVE, and checksum artifacts. [2025/README.md:3-5]()[2025/5712/README.md:5-14]()

**Diagram: Year catalog to bulletin package**

```mermaid
flowchart TD
    YearReadme["2025/README.md"]
    BulletinRow["Bulletin 5712 row"]
    Markdown["2025/5712/5712.md"]
    CVERecord["2025/5712/CVE-2025-23357.json"]
    PackageReadme["2025/5712/README.md"]
    CSAF["2025/5712/5712.json"]
    MarkdownDigest["2025/5712/5712.md.sha256"]
    CSAFDigest["2025/5712/5712.json.sha256"]
    CVEDigest["2025/5712/CVE-2025-23357.json.sha256"]

    YearReadme --> BulletinRow
    BulletinRow --> Markdown
    BulletinRow --> CVERecord
    Markdown --> PackageReadme
    PackageReadme --> CSAF
    PackageReadme --> MarkdownDigest
    PackageReadme --> CSAFDigest
    PackageReadme --> CVEDigest
```

Sources: [2025/README.md:15-16](), [2025/5712/README.md:1-14]()

## Relationship between bulletin IDs, dates, and CVEs

The year catalog is useful for finding a bulletin when only its publication year, title, or CVE is known. It records both initial and updated publication dates, so the catalog can reflect a bulletin whose current date differs from its initial publication date. For example, the 2025 entry for bulletin `5712` lists an initial publication date of `2025-11-11` and an updated publication date of `2026-02-03`. [2025/README.md:15-16]()

The bulletin’s own tracking metadata provides corresponding identifiers and release information. In the CSAF file for `5712`, `document.tracking.id` is `5712`; `initial_release_date`, `current_release_date`, `version`, and `revision_history` record the bulletin’s release state and revision history. [2025/5712/5712.json:67-92]()

**Diagram: Human navigation terms mapped to repository entities**

```mermaid
flowchart LR
    Year["Publication year"]
    YearDirectory["2025/"]
    Catalog["2025/README.md"]
    BulletinID["Bulletin ID 5712"]
    PackageDirectory["2025/5712/"]
    BulletinMarkdown["5712.md"]
    CSAFAdvisory["5712.json"]
    CVEIdentifier["CVE-2025-23357"]
    CVEFile["CVE-2025-23357.json"]

    Year --> YearDirectory
    YearDirectory --> Catalog
    Catalog --> BulletinID
    BulletinID --> PackageDirectory
    PackageDirectory --> BulletinMarkdown
    PackageDirectory --> CSAFAdvisory
    Catalog --> CVEIdentifier
    CVEIdentifier --> CVEFile
```

Sources: [2025/README.md:15-16](), [2025/5712/README.md:1-14](), [2025/5712/5712.json:67-92]()

## Year-level acknowledgment navigation

`Acknowledgments.md` is a year-level cross-reference, not a replacement for the bulletin package. Its table associates an acknowledgment with a CVE and provides links to the CVE record, CSAF file, and Markdown bulletin. Multiple CVEs can point to the same bulletin artifacts, as shown by the two `5739` entries in the 2025 acknowledgments table. [2025/Acknowledgments.md:5-19]()

For example, an acknowledgment entry for `CVE-2025-33214` links to `5739/CVE-2025-33214.json`, `5739/5739.json`, and `5739/5739.md`. [2025/Acknowledgments.md:17-19]()

Sources: [2025/Acknowledgments.md:5-19]()

## Navigation notes

- Start at the repository root `README.md` to understand the publication formats and year-based layout. [README.md:5-13]()
- Use the relevant year’s `README.md` to locate a bulletin by ID, title, date, or listed CVE. [2025/README.md:1-5]()
- Open the bulletin directory’s `README.md` to see the files included in that package. [2025/5712/README.md:1-14]()
- Use the year-level `Acknowledgments.md` when navigating from a researcher or organization credit to a CVE and its associated bulletin artifacts. [2025/Acknowledgments.md:5-10]()
- Treat the year directory as the archive location, not necessarily as the year encoded in every CVE identifier: the 2025 bulletin catalog includes CVEs whose identifiers have different years. [2025/README.md:15-16]()

Sources: [README.md:5-13](), [2025/README.md:1-5](), [2025/README.md:15-16](), [2025/5712/README.md:1-14](), [2025/Acknowledgments.md:5-10]()

---

# Page: Security Policy and Vulnerability Reporting

# Security Policy and Vulnerability Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and scope

This page summarizes the policy for reporting suspected security issues in the NVIDIA Product Security Repository, the response described by the policy, and the repository’s security boundaries. The repository publishes advisory content; it is not an application runtime or implementation of NVIDIA products. [SECURITY.md:3-5]()

**Sources:** [SECURITY.md:3-5]()

## Reporting suspected vulnerabilities

Do not report a potential vulnerability through a public issue, pull request, or discussion. The policy provides three private reporting channels: the NVIDIA Vulnerability Disclosure Program on the web (preferred), email to `psirt@nvidia.com`, and the repository’s GitHub **Security** tab using **Report a vulnerability**. For email, NVIDIA encourages use of its public PGP key. [SECURITY.md:5-15]()

| Report element | Information requested |
|---|---|
| Affected scope | Product or project name and the affected repository path, branch, commit, bulletin, CSAF file, CVE file, or checksum file. [SECURITY.md:17-20]() |
| Concern | Type of vulnerability or security concern. [SECURITY.md:20-20]() |
| Reproduction | Step-by-step reproduction instructions; proof-of-concept code or malformed input, if available. [SECURITY.md:21-22]() |
| Impact | Security impact, including possible effects on advisory integrity, public vulnerability data, update guidance, researcher acknowledgements, or downstream automation consuming CSAF/CVE content. [SECURITY.md:23-25]() |

The policy says that detailed reports help NVIDIA evaluate and address issues faster. [SECURITY.md:25-25]()

**Sources:** [SECURITY.md:5-25]()

### Report intake and response

The documented response sequence is: a report reaches NVIDIA PSIRT; PSIRT acknowledges receipt, validates severity, and develops and publishes fixes or content corrections as appropriate; security bulletins or repository updates are published when needed. The policy does not specify response-time targets or a more detailed triage workflow. [SECURITY.md:27-27]()

**Diagram: Private report routing and documented PSIRT response**

```mermaid
flowchart LR
    Reporter["Reporter"]
    Web["NVIDIA Vulnerability Disclosure Program"]
    Email["psirt@nvidia.com"]
    GitHub["GitHub Security tab: Report a vulnerability"]
    PSIRT["NVIDIA PSIRT"]
    Acknowledge["Acknowledge receipt"]
    Validate["Validate severity"]
    Fix["Develop and publish fixes or content corrections"]
    Update["Publish security bulletins or repository updates when needed"]

    Reporter --> Web
    Reporter --> Email
    Reporter --> GitHub
    Web --> PSIRT
    Email --> PSIRT
    GitHub --> PSIRT
    PSIRT --> Acknowledge
    Acknowledge --> Validate
    Validate --> Fix
    Fix --> Update
```

**Sources:** [SECURITY.md:7-15](), [SECURITY.md:27-27]()

## Publication review and content corrections

The policy identifies the repository’s publication responsibilities as maintaining confidentiality of vulnerability reports until disclosure and the integrity and accuracy of published advisory data. It also states that PSIRT validates severity and publishes fixes or content corrections as appropriate. [SECURITY.md:27-27](), [SECURITY.md:35-35]()

The repository’s artifacts include Markdown bulletins, CSAF 2.0 advisory JSON, supplementary CVE JSON records, yearly CVE indexes, acknowledgements, and SHA256 checksum files. These are public-facing outputs consumed by readers and downstream tools. [SECURITY.md:31-32](), [SECURITY.md:45-48]()

The policy does **not** describe a specific publication approval gate, reviewer roles, automated validation checks, or a release checklist. Those procedures should not be inferred from the stated PSIRT response. [SECURITY.md:27-27]()

**Diagram: Publication responsibilities mapped to repository artifacts**

```mermaid
flowchart LR
    PSIRT["NVIDIA PSIRT"]
    Review["Validate severity"]
    Correction["Fixes or content corrections"]
    Publication["Security bulletins or repository updates"]
    Markdown["Markdown bulletins"]
    CSAF["CSAF advisory JSON"]
    CVE["CVE JSON records"]
    Index["Yearly CVE indexes"]
    Acknowledgments["Researcher acknowledgements"]
    Checksums["SHA256 checksum files"]
    Consumers["Public readers and downstream tools"]

    PSIRT --> Review
    Review --> Correction
    Correction --> Publication
    Publication --> Markdown
    Publication --> CSAF
    Publication --> CVE
    Publication --> Index
    Publication --> Acknowledgments
    Publication --> Checksums
    Markdown --> Consumers
    CSAF --> Consumers
    CVE --> Consumers
    Index --> Consumers
    Acknowledgments --> Consumers
    Checksums --> Consumers
```

**Sources:** [SECURITY.md:27-35](), [SECURITY.md:43-48]()

## Repository security boundaries

The repository is primarily a data and documentation publication channel. Its published files include Markdown, JSON, CSV, HTML, and SHA256 checksum artifacts. The policy states that repository reconnaissance found no application source code, package manifests, network listeners, authentication handlers, database connectors, or dependency manifests. [SECURITY.md:31-33]()

Accordingly, the repository does not implement runtime access control, authentication, TLS termination, rate limiting, server-side input validation, or API authorization. The policy says these controls are assumed to be handled by the hosting platform and NVIDIA’s publication workflow before content reaches the repository. [SECURITY.md:49-49]()

| Boundary or concern | Policy description |
|---|---|
| Public consumption | Readers access repository README files, yearly catalogs, indexes, bulletins, CSAF and CVE files, checksums, CSV files, and HTML artifacts directly. [SECURITY.md:43-46]() |
| Downstream parsing | Tools may parse CSAF JSON, CVE JSON, and yearly indexes. [SECURITY.md:46-46]() |
| Embedded links and guidance | Users may follow update guidance and external links in bulletin Markdown and JSON. [SECURITY.md:47-47]() |
| Confidentiality | Vulnerability reports should remain confidential until disclosure. [SECURITY.md:35-35]() |
| Integrity and availability | The repository’s stated responsibilities include accurate published advisory data and usable artifacts for customers, researchers, and downstream tools. [SECURITY.md:35-35]() |
| Hosting and publication controls | Runtime controls are not implemented in the repository; they are assumed to be provided by the hosting platform and publication workflow. [SECURITY.md:49-49]() |

**Diagram: Natural-language security boundaries mapped to repository entities**

```mermaid
flowchart LR
    PublicReader["Public reader"]
    DownstreamTool["Downstream vulnerability-management tool"]
    Hosting["Hosting platform"]
    PublicationWorkflow["NVIDIA publication workflow"]
    Repository["NVIDIA Product Security Repository"]
    README["README.md"]
    YearREADME["2026/README.md"]
    BulletinMD["2026/5868/5868.md"]
    CSAF["2026/5868/5868.json"]
    CVE["2026/5868/CVE-2026-61750.json"]
    Index["2026/CVE_index.md"]
    Acknowledgments["2026/Acknowledgments.md"]
    Checksum["*.sha256"]
    RuntimeControls["Runtime access control, authentication, TLS, rate limiting, input validation, API authorization"]

    Hosting --> Repository
    PublicationWorkflow --> Repository
    Repository --> README
    Repository --> YearREADME
    Repository --> BulletinMD
    Repository --> CSAF
    Repository --> CVE
    Repository --> Index
    Repository --> Acknowledgments
    Repository --> Checksum
    PublicReader --> README
    PublicReader --> BulletinMD
    PublicReader --> Index
    DownstreamTool --> CSAF
    DownstreamTool --> CVE
    DownstreamTool --> Checksum
    RuntimeControls -. "not implemented in repository" .-> Repository
```

**Sources:** [SECURITY.md:31-35](), [SECURITY.md:43-49]()

## Threats identified by the policy

The policy’s threat model focuses on risks to published content and the disclosure workflow, rather than vulnerabilities in an application runtime. It identifies incorrect machine-readable advisory data, stale or mismatched checksums, unsafe embedded markup, premature disclosure, broken reporting or update links, and drift between indexes and bulletin artifacts. [SECURITY.md:51-66]()

| Threat | Potential consequence described in the policy |
|---|---|
| Incorrect CSAF/CVE data | Incorrect affected versions, fixed versions, scores, identifiers, or descriptions could lead consumers to misclassify exposure or miss updates. [SECURITY.md:53-55]() |
| Checksum or artifact drift | Updating content without corresponding checksum and index updates could cause integrity failures, stale data, or trust in superseded files. [SECURITY.md:57-57]() |
| Unsafe embedded markup | Unreviewed markup could expose browser, portal, or dashboard consumers to content injection or misleading rendering. [SECURITY.md:59-59]() |
| Premature disclosure | A publication-workflow failure could expose embargoed information, reporter details, drafts, or overly specific exploitation guidance. [SECURITY.md:61-61]() |
| Broken reporting or update guidance | Incorrect contact or remediation links could delay reporting, encourage public disclosure, or direct customers to the wrong remediation path. [SECURITY.md:63-63]() |
| Index and cross-reference drift | Inconsistent yearly indexes and source artifacts could reduce trust or cause automated consumers to use incomplete data. [SECURITY.md:65-65]() |

**Sources:** [SECURITY.md:51-66]()

---

# Page: Advisory Data Formats

# Advisory Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5910/5910.json](2026/5910/5910.json)
- [2026/5910/5910.json.sha256](2026/5910/5910.json.sha256)
- [2026/5910/5910.md](2026/5910/5910.md)
- [2026/5910/5910.md.sha256](2026/5910/5910.md.sha256)
- [2026/5910/CVE-2026-65160.json](2026/5910/CVE-2026-65160.json)
- [2026/5910/CVE-2026-65160.json.sha256](2026/5910/CVE-2026-65160.json.sha256)
- [2026/5910/README.md](2026/5910/README.md)
- [2026/5920/5920.json](2026/5920/5920.json)
- [2026/5920/5920.json.sha256](2026/5920/5920.json.sha256)
- [2026/5920/5920.md](2026/5920/5920.md)
- [2026/5920/5920.md.sha256](2026/5920/5920.md.sha256)
- [2026/5920/CVE-2026-100962.json](2026/5920/CVE-2026-100962.json)
- [2026/5920/CVE-2026-100962.json.sha256](2026/5920/CVE-2026-100962.json.sha256)
- [2026/5920/README.md](2026/5920/README.md)

</details>



## Purpose and scope

Each bulletin directory can publish an advisory in Markdown and CSAF JSON, alongside separate CVE Record Format JSON files for its CVEs. SHA-256 sidecars accompany these artifacts. This page summarizes how the representations fit together; for their structures and use, see the format-specific child pages below. [2026/5920/README.md:1-12]()

Sources: [2026/5920/README.md:1-12]()

## The representations

The files are related views of a bulletin, not interchangeable artifacts. In bulletin `5920`, `5920.md` is the human-readable bulletin, `5920.json` is identified as its CSAF representation, and `CVE-2026-100962.json` is the CVE record for its vulnerability. The directory README lists these files and their SHA-256 sidecars. [2026/5920/README.md:1-12]()

| Representation | Example file | Role |
|---|---|---|
| Markdown bulletin | `5920.md` | Human-readable summary, vulnerability details, security updates, notes, acknowledgments, and revision history. [2026/5920/5920.md:1-17]() [2026/5920/5920.md:21-56]() |
| CSAF advisory | `5920.json` | Structured bulletin data, including document tracking and product-tree information. [2026/5920/5920.json:1-14]() [2026/5920/5920.json:67-103]() |
| CVE record | `CVE-2026-100962.json` | Structured record for an individual CVE, including affected product information, description, metrics, problem type, and references. [2026/5920/CVE-2026-100962.json:1-30]() [2026/5920/CVE-2026-100962.json:43-93]() [2026/5920/CVE-2026-100962.json:103-113]() |
| Integrity sidecar | For example, `5920.md.sha256` | A checksum file listed alongside the corresponding artifact. [2026/5920/README.md:5-12]() |

Sources: [2026/5920/README.md:1-12]() [2026/5920/5920.md:1-17]() [2026/5920/5920.md:21-56]() [2026/5920/5920.json:1-14]() [2026/5920/5920.json:67-103]() [2026/5920/CVE-2026-100962.json:1-30]() [2026/5920/CVE-2026-100962.json:43-93]() [2026/5920/CVE-2026-100962.json:103-113]()

### How bulletin and CVE data relate

The Markdown bulletin and CSAF document describe bulletin-level information; the CVE Record Format file provides a separate record for a CVE. A bulletin can list more than one affected product or version: for example, bulletin `5910` has two security-update rows for `CVE-2026-65160`. [2026/5910/5910.md:21-30]()

**Diagram: Bulletin files and their represented entities**

```mermaid
flowchart LR
    Bulletin["Security Bulletin 5920"]
    Markdown["5920.md"]
    CSAF["5920.json"]
    CVE["CVE-2026-100962.json"]
    Affected["NVIDIA Nemo Deploy"]
    ProductID["all_nvidia_nemo_deploy"]
    CPE["cpe:2.3:a:nvidia:nvidia_nemo_deploy:*:*:*:*:*:*:*:*"]

    Bulletin --> Markdown
    Bulletin --> CSAF
    Bulletin --> CVE
    Markdown --> Affected
    CSAF --> ProductID
    ProductID --> CPE
    CVE --> Affected
```

Sources: [2026/5920/README.md:3-12]() [2026/5920/5920.md:27-29]() [2026/5920/5920.json:89-103]() [2026/5920/CVE-2026-100962.json:4-18]()

### Structured product and vulnerability data

The CSAF example links product names and versions to product IDs and CPEs in `product_tree`; the CVE record separately expresses affected product and version information. These are different structures that consumers may need to interpret together. [2026/5920/5920.json:89-129]() [2026/5920/CVE-2026-100962.json:4-18]()

**Diagram: Product identifiers across CSAF and CVE record**

```mermaid
flowchart TB
    ProductName["NVIDIA Nemo Deploy"]
    ProductID["all_nvidia_nemo_deploy"]
    ProductCPE["cpe:2.3:a:nvidia:nvidia_nemo_deploy:*:*:*:*:*:*:*:*"]
    VersionID["all_nvidia_nemo_deploy_00_7_0"]
    VersionCPE["cpe:2.3:a:nvidia:nvidia_nemo_deploy:00_7_0:*:*:*:*:*:*:*"]
    CVERecord["CVE-2026-100962.json"]
    AffectedVersions["versions: 0-0.7.0"]
    MarkdownRow["5920.md Security Updates row"]

    ProductName --> ProductID
    ProductID --> ProductCPE
    ProductID --> VersionID
    VersionID --> VersionCPE
    CVERecord --> AffectedVersions
    MarkdownRow --> AffectedVersions
```

Sources: [2026/5920/5920.json:89-129]() [2026/5920/CVE-2026-100962.json:4-18]() [2026/5920/5920.md:27-29]()

## Integrity sidecars

A bulletin directory README associates `.sha256` files with the Markdown bulletin, CSAF file, and CVE record. The sidecars are listed separately from the artifacts they accompany. For naming conventions and verification guidance, see [Checksums and Integrity Sidecars](#2.4). [2026/5920/README.md:5-12]()

Sources: [2026/5920/README.md:5-12]()

## Format-specific pages

- **Markdown Bulletins** — Anatomy of the human-readable bulletin. For details, see [Markdown Bulletins](#2.1).
- **CSAF 2.0 Advisory JSON** — Structure of `<id>.json`. For details, see [CSAF 2.0 Advisory JSON](#2.2).
- **CVE Record Format Files** — Structure of `CVE-YYYY-NNNNN.json`. For details, see [CVE Record Format Files](#2.3).
- **Checksums and Integrity Sidecars** — Sidecar naming and checksum verification. For details, see [Checksums and Integrity Sidecars](#2.4).

Sources: [2026/5920/README.md:5-12]()

---

# Page: Markdown Bulletins

# Markdown Bulletins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5861/5861.json](2026/5861/5861.json)
- [2026/5861/5861.json.sha256](2026/5861/5861.json.sha256)
- [2026/5861/5861.md](2026/5861/5861.md)
- [2026/5861/5861.md.sha256](2026/5861/5861.md.sha256)
- [2026/5868/5868.json](2026/5868/5868.json)
- [2026/5868/5868.json.sha256](2026/5868/5868.json.sha256)
- [2026/5868/5868.md](2026/5868/5868.md)
- [2026/5868/5868.md.sha256](2026/5868/5868.md.sha256)
- [2026/5868/CVE-2026-61753.json](2026/5868/CVE-2026-61753.json)
- [2026/5868/CVE-2026-61753.json.sha256](2026/5868/CVE-2026-61753.json.sha256)
- [2026/5891/5891.json](2026/5891/5891.json)
- [2026/5891/5891.json.sha256](2026/5891/5891.json.sha256)
- [2026/5891/5891.md](2026/5891/5891.md)
- [2026/5891/5891.md.sha256](2026/5891/5891.md.sha256)
- [2026/5891/CVE-2026-65122.json](2026/5891/CVE-2026-65122.json)
- [2026/5891/CVE-2026-65122.json.sha256](2026/5891/CVE-2026-65122.json.sha256)
- [2026/5891/README.md](2026/5891/README.md)
- [2026/5903/5903.json](2026/5903/5903.json)
- [2026/5903/5903.json.sha256](2026/5903/5903.json.sha256)
- [2026/5903/5903.md](2026/5903/5903.md)
- [2026/5903/5903.md.sha256](2026/5903/5903.md.sha256)

</details>



## Purpose and scope

This section describes the structure and reading order of a human-readable security bulletin, using bulletin `5891` (TensorRT) and bulletin `5903` (Model-Optimizer) as examples. The supplied artifacts show published Markdown files and corresponding CSAF and CVE JSON files; they do not show a code generator or other implementation that produces the Markdown. [2026/5891/5891.md:1-58]() [2026/5903/5903.md:1-63]() [2026/5891/README.md:1-12]()

Sources: `2026/5891/5891.md`, `2026/5903/5903.md`, `2026/5891/README.md`

## Bulletin artifact and data flow

A bulletin’s Markdown file is the human-readable representation in a package that can also include a CSAF advisory, per-CVE records, and SHA-256 sidecars. For bulletin `5891`, the package README enumerates these artifact names and describes their roles. The Markdown itself presents the advisory narrative and tables; the JSON examples contain corresponding structured fields, such as the bulletin ID, summary, affected version range, CVE description, score, and CWE. [2026/5891/README.md:1-12]() [2026/5891/5891.md:1-50]() [2026/5891/5891.json:66-86]() [2026/5891/CVE-2026-65122.json:20-30]()

**Diagram: Bulletin content concepts mapped to package entities**

Sources: `2026/5891/README.md`, `2026/5891/5891.md`, `2026/5891/5891.json`, `2026/5891/CVE-2026-65122.json`

```mermaid
flowchart LR
    HumanSummary["Human-readable summary"] --> MarkdownFile["5891.md"]
    HumanDetails["CVE details and severity"] --> MarkdownDetails["5891.md Details table"]
    HumanFix["Affected and fixed versions"] --> MarkdownUpdates["5891.md Security Updates table"]
    HumanHistory["Revision history"] --> MarkdownHistory["5891.md Revision History table"]
    BulletinMetadata["Bulletin tracking and summary"] --> CSAF["5891.json document"]
    VulnerabilityRecord["CVE-2026-65122 record"] --> CVEJSON["CVE-2026-65122.json"]
    MarkdownFile --> MarkdownDigest["5891.md.sha256"]
    CSAF --> CSAFDigest["5891.json.sha256"]
    CVEJSON --> CVEDigest["CVE-2026-65122.json.sha256"]
```

The Markdown data has a useful conceptual correspondence with fields in the structured artifacts: for example, the bulletin’s summary and release information align with CSAF `document` notes and `tracking`, while the CVE row’s description, score/vector, and CWE have corresponding CVE record fields. This is a field-level comparison of published artifacts, not evidence of a specific generation or synchronization process. [2026/5891/5891.md:1-17]() [2026/5891/5891.json:17-46]() [2026/5891/5891.json:66-86]() [2026/5891/CVE-2026-65122.json:20-30]() [2026/5891/CVE-2026-65122.json:43-78]()

**Diagram: Markdown sections associated with structured bulletin entities**

Sources: `2026/5891/5891.md`, `2026/5891/5891.json`, `2026/5891/CVE-2026-65122.json`

```mermaid
flowchart TB
    MarkdownTitle["5891.md bulletin title"] --> CSAFTitle["5891.json document.title"]
    MarkdownUpdated["5891.md Updated date"] --> CurrentRelease["5891.json tracking.current_release_date"]
    MarkdownCVE["5891.md CVE-2026-65122 row"] --> CVEId["CVE-2026-65122.json cveMetadata.cveId"]
    MarkdownDescription["5891.md description"] --> CVEDescription["CVE-2026-65122.json containers.cna.descriptions"]
    MarkdownVector["5891.md CVSS vector"] --> CVEMetric["CVE-2026-65122.json containers.cna.metrics.cvssV3_1"]
    MarkdownCWE["5891.md CWE-125"] --> CVEProblemType["CVE-2026-65122.json containers.cna.problemTypes"]
```

Sources: `2026/5891/5891.md`, `2026/5891/5891.json`, `2026/5891/CVE-2026-65122.json`

## Anatomy of a Markdown bulletin

A typical example begins with a bulletin title, an “Updated” date, and a short update statement. It then presents a `Details` section with a CVE table, followed by `Security Updates`, optional notes, acknowledgments, general product-security information, revision history, support information, and a disclaimer. The exact section set can vary: `5891.md` has no separate `Notes` section, while `5903.md` includes one. [2026/5891/5891.md:1-13]() [2026/5891/5891.md:21-58]() [2026/5903/5903.md:1-13]() [2026/5903/5903.md:21-63]()

Sources: `2026/5891/5891.md`, `2026/5903/5903.md`

### Header and summary

The heading identifies the advisory subject and publication month. The `Updated` line gives a date, and the introductory text summarizes the update and tells readers where to obtain it. In bulletin `5891`, the summary recommends TensorRT `11.2` or later and points to the TensorRT GitHub repository; bulletin `5903` directs readers to the Model-Optimizer repository for the latest version. Both then provide a link to NVIDIA Product Security. [2026/5891/5891.md:1-7]() [2026/5903/5903.md:1-7]()

Sources: `2026/5891/5891.md`, `2026/5903/5903.md`

### Details table

The `Details` section explains that the table summarizes potential vulnerabilities and their impact, and identifies CWE and CVSS v3.1 as the description and scoring standards. Its columns are `CVE ID`, `Description`, `Vector`, `Base Score`, `Severity`, `CWE`, and `Impacts`. The CVSS vector is rendered as a link with line breaks between its metric components; the CWE value links to the CWE definition. [2026/5891/5891.md:11-19]() [2026/5903/5903.md:11-19]()

| Field | Meaning in the example |
|---|---|
| CVE ID | Identifier for the vulnerability addressed by the row. |
| Description | Human-readable vulnerability and potential consequence. |
| Vector | CVSS v3.1 vector shown as linked, formatted components. |
| Base Score | Numeric CVSS base score. |
| Severity | Qualitative severity, such as `MEDIUM` or `HIGH`. |
| CWE | Weakness classification identifier, linked to its definition. |
| Impacts | Concise impact summary, such as denial of service. |

The TensorRT example lists CVE-2026-65122 with score `5.5`, severity `MEDIUM`, CWE-125, and denial of service as the impact. Its CVE record also carries the `5.5` score, `MEDIUM` severity, vector string, and CWE-125 description, providing a structured counterpart to the displayed row. [2026/5891/5891.md:15-19]() [2026/5891/CVE-2026-65122.json:43-78]()

Sources: `2026/5891/5891.md`, `2026/5891/CVE-2026-65122.json`, `2026/5903/5903.md`

### Security Updates table

The `Security Updates` section repeats the remediation context in prose, then introduces a table of affected products and versions and the updated version that includes the security update. The example columns are `CVE Addressed`, `Affected Products`, `Platform or OS`, `Affected Versions`, and `Updated Version`. In `5891`, the row maps CVE-2026-65122 to TensorRT on all platforms, versions `0 to 11.1`, and updated version `11.2`. [2026/5891/5891.md:21-29]()

The Model-Optimizer example uses the same table shape and records CVE-2026-65142, affected versions `0-0.43.0`, and updated version `0.44.0`. Its prose points readers to the product repository rather than specifying a single download artifact. [2026/5903/5903.md:21-29]()

Sources: `2026/5891/5891.md`, `2026/5903/5903.md`

### Notes and acknowledgments

Notes are optional in the examples. Bulletin `5903` includes a `Notes` section stating that the issue was found externally; bulletin `5891` proceeds from the updates table to acknowledgments without a separate notes section. [2026/5903/5903.md:31-38]() [2026/5891/5891.md:21-33]()

Acknowledgments attribute a reporter or contributor to a CVE. The examples use a CVE-prefixed line: bulletin `5891` credits `breakingbad` for CVE-2026-65122, while bulletin `5903` credits Moomi Chen for CVE-2026-65142. [2026/5891/5891.md:31-33]() [2026/5903/5903.md:36-38]()

Sources: `2026/5891/5891.md`, `2026/5903/5903.md`

### Revision history, support, and disclaimer

The revision-history table contains `Revision`, `Date`, and `Description` columns. Both examples show revision `1.0.0`, dated `2026-10-06`, with description `Initial Release`. The section provides a human-readable change history alongside the bulletin’s release information. [2026/5891/5891.md:46-50]() [2026/5903/5903.md:51-55]()

After the revision table, the examples include a support contact and a disclaimer. The disclaimer is lengthy legal text; it is part of the published bulletin rather than vulnerability-specific technical data. [2026/5891/5891.md:52-58]() [2026/5903/5903.md:57-63]()

Sources: `2026/5891/5891.md`, `2026/5903/5903.md`

### Reading order

The sequence below describes the order visible in the two example Markdown artifacts. It is a reader’s navigation model, not a claim about an internal rendering pipeline. [2026/5891/5891.md:1-58]() [2026/5903/5903.md:1-63]()

**Diagram: Reader path through a bulletin**

Sources: `2026/5891/5891.md`, `2026/5903/5903.md`

```mermaid
flowchart TD
    Title["Security Bulletin title"] --> Updated["Updated date"]
    Updated --> Summary["Summary and update guidance"]
    Summary --> Details["Details and CVE table"]
    Details --> SecurityUpdates["Security Updates table"]
    SecurityUpdates --> Notes["Notes when present"]
    Notes --> Acknowledgments["Acknowledgements"]
    Acknowledgments --> SecurityInfo["Product Security information"]
    SecurityInfo --> RevisionHistory["Revision History"]
    RevisionHistory --> Support["Support"]
    Support --> Disclaimer["Disclaimer"]
```

Sources: `2026/5891/5891.md`, `2026/5903/5903.md`

## Package files and integrity sidecars

The bulletin package README lists the Markdown bulletin, its `.sha256` sidecar, the CSAF JSON and its sidecar, and CVE record JSON files and their sidecars. The sidecar examples shown contain a hexadecimal digest value; the supplied files do not specify a verification command or describe a generation procedure. [2026/5891/README.md:5-12]() [2026/5891/5891.md.sha256:1-1]() [2026/5891/5891.json.sha256:1-1]() [2026/5891/CVE-2026-65122.json.sha256:1-1]()

Sources: `2026/5891/README.md`, `2026/5891/5891.md.sha256`, `2026/5891/5891.json.sha256`, `2026/5891/CVE-2026-65122.json.sha256`

## Example comparison

The two examples illustrate that the bulletin layout can retain the same core sections while varying in product-specific guidance and whether a separate notes section appears. TensorRT specifies an updated version in both its introductory guidance and the updates table; Model-Optimizer directs readers to its repository and includes an external-discovery note. [2026/5891/5891.md:1-5]() [2026/5891/5891.md:21-29]() [2026/5903/5903.md:1-5]() [2026/5903/5903.md:21-33]()

| Bulletin | Summary/update guidance | Details and update rows | Notes |
|---|---|---|---|
| `5891` | TensorRT `11.2` or later. | CVE-2026-65122; affected `0 to 11.1`, updated `11.2`. | No separate notes section in the example. |
| `5903` | Install the latest Model-Optimizer version from its repository. | CVE-2026-65142; affected `0-0.43.0`, updated `0.44.0`. | Issue found externally. |

Sources: `2026/5891/5891.md:1-5`, `2026/5891/5891.md:21-29`, `2026/5903/5903.md:1-5`, `2026/5903/5903.md:21-33`

---

# Page: CSAF 2.0 Advisory JSON

# CSAF 2.0 Advisory JSON

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5815/5815.json](2026/5815/5815.json)
- [2026/5815/5815.json.sha256](2026/5815/5815.json.sha256)
- [2026/5815/5815.md](2026/5815/5815.md)
- [2026/5815/5815.md.sha256](2026/5815/5815.md.sha256)
- [2026/5815/CVE-2026-65094.json](2026/5815/CVE-2026-65094.json)
- [2026/5815/CVE-2026-65094.json.sha256](2026/5815/CVE-2026-65094.json.sha256)
- [2026/5815/README.md](2026/5815/README.md)
- [2026/5857/5857.json](2026/5857/5857.json)
- [2026/5857/5857.json.sha256](2026/5857/5857.json.sha256)
- [2026/5857/5857.md](2026/5857/5857.md)
- [2026/5857/5857.md.sha256](2026/5857/5857.md.sha256)
- [2026/5861/5861.json](2026/5861/5861.json)
- [2026/5861/5861.json.sha256](2026/5861/5861.json.sha256)
- [2026/5861/5861.md](2026/5861/5861.md)
- [2026/5861/5861.md.sha256](2026/5861/5861.md.sha256)
- [2026/5912/5912.json](2026/5912/5912.json)
- [2026/5912/5912.json.sha256](2026/5912/5912.json.sha256)
- [2026/5912/5912.md](2026/5912/5912.md)
- [2026/5912/5912.md.sha256](2026/5912/5912.md.sha256)

</details>



## Purpose and scope

This page describes the structure and use of an advisory’s `<id>.json` CSAF 2.0 file. The examples are bulletins `5912`, `5815`, and `5861`; they show how document metadata, tracking, product identification, and advisory information are represented. The JSON and Markdown files are parallel representations of a bulletin, and bulletin `5815`’s directory index also lists CVE Record Format files and checksum sidecars. [2026/5912/5912.json:1-133]() [2026/5815/5815.json:1-133]() [2026/5861/5861.json:1-103]() [2026/5815/README.md:1-12]()

Sources: `2026/5912/5912.json`, `2026/5815/5815.json`, `2026/5861/5861.json`, `2026/5815/README.md`

## Advisory file at a glance

An advisory JSON document has top-level `document` and `product_tree` objects. The examples identify the format as CSAF 2.0, categorize the document as a security advisory, and include document metadata and a product tree. The displayed excerpts do not include the complete documents, so this page does not attempt to enumerate every field in their vulnerability sections. [2026/5912/5912.json:1-15]() [2026/5912/5912.json:89-109]() [2026/5815/5815.json:1-15]() [2026/5815/5815.json:89-105]()

| Top-level area | Role illustrated in the examples |
|---|---|
| `document` | Advisory identity, publication metadata, distribution information, notes, publisher, and tracking. [2026/5912/5912.json:2-87]() |
| `product_tree` | Product branches and product records with stable `product_id` values and CPE identification helpers. [2026/5912/5912.json:89-133]() |
| Vulnerability information | The advisory’s vulnerability data is part of the CSAF representation; the displayed excerpts do not show its fields. The parallel Markdown provides concrete CVE descriptions, CVSS vectors and scores, CWE identifiers, affected versions, and updated versions. [2026/5912/5912.md:11-31]() |

Sources: `2026/5912/5912.json`, `2026/5815/5815.json`, `2026/5912/5912.md`

### Document metadata, distribution, and tracking

The `document` object supplies the advisory’s title and language, CSAF version, category, publisher, distribution statement, and notes. For example, bulletin `5912` is categorized as `csaf_security_advisory`, uses `csaf_version` `2.0`, and publishes the TLP label `WHITE`. Its notes carry summary, security-update, and bulletin-note text, as well as product-information details and legal terms. [2026/5912/5912.json:2-57]() [2026/5912/5912.json:59-66]()

The `tracking` object identifies the bulletin with `id`, records initial and current release dates, and includes status, version, generator information, and revision history. In `5912`, the tracking ID is `5912`, status is `final`, and the version is `1.0.0`. In `5861`, the initial release date precedes the current release date; its revision history records an initial release and a later CVSS score correction for CVE-2026-47544. [2026/5912/5912.json:67-87]() [2026/5861/5861.json:72-97]()

| Tracking field | Example use |
|---|---|
| `id` | Bulletin identifier, such as `5912` or `5861`. [2026/5912/5912.json:76-77]() [2026/5861/5861.json:81-82]() |
| `initial_release_date`, `current_release_date` | Distinguish initial publication from the current published revision. [2026/5861/5861.json:72-82]() |
| `version`, `status` | Express the current document revision and publication status; examples show versions `1.0.0` and `2.0.0`, with status `final`. [2026/5912/5912.json:84-87]() [2026/5861/5861.json:94-97]() |
| `revision_history` | Record numbered changes and their dates and summaries. [2026/5861/5861.json:83-93]() |
| `generator.engine` | Identify the publishing engine; the examples name `NVIDIA PSIRT` and give its version. [2026/5912/5912.json:69-75]() |

Sources: `2026/5912/5912.json`, `2026/5861/5861.json`

### Product tree and product identifiers

The `product_tree.branches` hierarchy describes products and versions through nested branches. Product entries include a display name, a `product_id`, and a `product_identification_helper` containing a CPE. For example, `5912` identifies NeMo Agent Toolkit with product ID `all_nemo_agent_toolkit` and a wildcard-version CPE; it also shows version-range product entries with distinct IDs and CPEs. [2026/5912/5912.json:89-133]()

Bulletin `5815` demonstrates branch-specific product names for VIRTIO-Net, including `VIRTIO-Net GA`, `VIRTIO-Net LTS25`, and `VIRTIO-Net LTS24`. Each displayed product has a distinct ID and CPE, enabling consumers to distinguish the product variants. [2026/5815/5815.json:89-125]()

| Example product | Product ID | CPE |
|---|---|---|
| NeMo Agent Toolkit | `all_nemo_agent_toolkit` | `cpe:2.3:a:nvidia:nemo_agent_toolkit:*:*:*:*:*:*:*:*` [2026/5912/5912.json:94-103]() |
| NeMo Agent Toolkit versions `1.0 to 1.8.0` | `all_nemo_agent_toolkit_1_0_to_1_8_0` | `cpe:2.3:a:nvidia:nemo_agent_toolkit:1_0_to_1_8_0:*:*:*:*:*:*:*` [2026/5912/5912.json:113-121]() |
| VIRTIO-Net GA | `bluefield3_virtionet_ga` | `cpe:2.3:a:nvidia:virtionet_ga:*:*:*:*:*:*:*:*` [2026/5815/5815.json:94-105]() |
| VIRTIO-Net LTS25 | `bluefield3_virtionet_lts25` | `cpe:2.3:a:nvidia:virtionet_lts25:*:*:*:*:*:*:*:*` [2026/5815/5815.json:107-116]() |

Sources: `2026/5912/5912.json`, `2026/5815/5815.json`

### Vulnerabilities and remediation information

A consumer should treat the advisory’s vulnerability information as the source for the association between CVEs and affected products, severity or scores, references, and remediation details. The visible JSON excerpts here do not show the vulnerability objects, so their exact field names and values cannot be verified from those excerpts. The companion Markdown files do show representative advisory content: CVE identifiers, CVSS vectors and scores, CWE identifiers, affected product/version ranges, and fixed versions. [2026/5912/5912.md:15-18]() [2026/5912/5912.md:26-31]() [2026/5815/5815.md:15-18]() [2026/5815/5815.md:25-30]()

For example, the `5912` Markdown bulletin reports two CVEs with CVSS v3.1 vectors and scores, and maps them to affected NeMo Agent Toolkit versions and updated versions. The `5815` bulletin lists VIRTIO-Net branch-specific affected versions and fixed versions. These examples illustrate why a consumer needs both the vulnerability details and the product identifiers when interpreting an advisory. [2026/5912/5912.md:15-18]() [2026/5912/5912.md:28-31]() [2026/5815/5815.md:15-18]() [2026/5815/5815.md:25-30]()

Sources: `2026/5912/5912.md`, `2026/5815/5815.md`

## Data flow: bulletin identity to product matching

The following diagram connects the names a reader sees—bulletin, product, and version—to the corresponding JSON entities. It uses fields visible in the `5912` and `5815` examples. [2026/5912/5912.json:67-87]() [2026/5912/5912.json:89-133]() [2026/5815/5815.json:89-125]()

**Diagram: Advisory identity and product matching**

```mermaid
flowchart TD
    A["Bulletin 5912"] --> B["document.tracking.id"]
    A --> C["document.tracking.version"]
    A --> D["document.title"]
    E["NeMo Agent Toolkit"] --> F["product_tree.branches"]
    F --> G["product.product_id: all_nemo_agent_toolkit"]
    G --> H["product_identification_helper.cpe"]
    I["NeMo Agent Toolkit 1.0 to 1.8.0"] --> J["product.product_id: all_nemo_agent_toolkit_1_0_to_1_8_0"]
    J --> K["product_identification_helper.cpe"]
    L["VIRTIO-Net GA"] --> M["product.product_id: bluefield3_virtionet_ga"]
    M --> N["product_identification_helper.cpe"]
```

Sources: `2026/5912/5912.json`, `2026/5815/5815.json`

## Data flow: publication metadata and revision history

The `document.tracking` fields support identification of the current advisory revision and its publication history. In `5861`, the current version is `2.0.0`; its history records a CVSS correction, while the document also retains its initial release date. [2026/5861/5861.json:72-97]()

**Diagram: Tracking fields to publication interpretation**

```mermaid
flowchart LR
    A["document.tracking.id: 5861"] --> B["Identify bulletin"]
    C["document.tracking.initial_release_date"] --> D["Initial publication"]
    E["document.tracking.current_release_date"] --> F["Current publication"]
    G["document.tracking.version: 2.0.0"] --> H["Current revision"]
    I["document.tracking.revision_history"] --> J["Revision 1.0.0: Initial Release"]
    I --> K["Revision 2.0.0: Correct CVSS score"]
    L["document.tracking.status: final"] --> M["Publication status"]
```

Sources: `2026/5861/5861.json`

## Relationship to the bulletin package

A bulletin directory can include a CSAF JSON file, its checksum, a Markdown version, its checksum, and one or more CVE Record Format files with their own checksums. The `5815` directory README lists these artifacts and labels the CSAF file as the CSAF representation of the bulletin. [2026/5815/README.md:5-12]()

| Artifact in bulletin `5815` | Purpose stated by the directory index |
|---|---|
| `5815.json` | CSAF representation of the security bulletin. [2026/5815/README.md:5-8]() |
| `5815.json.sha256` | SHA256 checksum of the CSAF file. [2026/5815/README.md:7-8]() |
| `5815.md` | Markdown version of the security bulletin. [2026/5815/README.md:9-10]() |
| `CVE-2026-65094.json` | Mitre standard representation of the CVE. [2026/5815/README.md:11-12]() |

The package therefore provides separate representations for advisory-level and CVE-level consumption. A checksum sidecar is listed for the CSAF and CVE artifacts, allowing consumers to check downloaded files against the published digest. [2026/5815/README.md:7-12]()

Sources: `2026/5815/README.md`

## Practical interpretation

- Use `document.tracking.id` to identify the bulletin, and inspect `version`, release dates, and `revision_history` when determining whether an advisory has been updated. [2026/5912/5912.json:67-87]() [2026/5861/5861.json:72-97]()
- Use `product_tree` product IDs and CPEs to identify products and version groupings. Do not assume that a product’s display name alone distinguishes branches: `5815` has separate IDs for VIRTIO-Net GA and LTS variants. [2026/5912/5912.json:89-133]() [2026/5815/5815.json:89-125]()
- Compare vulnerability and remediation information with the companion bulletin when needed; the Markdown examples expose the CVE, score/vector, affected versions, and updated versions in human-readable tables. [2026/5912/5912.md:15-18]() [2026/5912/5912.md:28-31]()
- In a downloaded bulletin package, use the listed `.sha256` sidecar to check the corresponding JSON artifact. The `5815` package index explicitly identifies its CSAF digest sidecar. [2026/5815/README.md:5-12]()

Sources: `2026/5912/5912.json`, `2026/5861/5861.json`, `2026/5815/5815.json`, `2026/5912/5912.md`, `2026/5815/5815.md`, `2026/5815/README.md`

---

# Page: CVE Record Format Files

# CVE Record Format Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5886/CVE-2026-65102.json](2026/5886/CVE-2026-65102.json)
- [2026/5903/CVE-2026-65142.json](2026/5903/CVE-2026-65142.json)
- [2026/5920/5920.json](2026/5920/5920.json)
- [2026/5920/5920.json.sha256](2026/5920/5920.json.sha256)
- [2026/5920/5920.md](2026/5920/5920.md)
- [2026/5920/5920.md.sha256](2026/5920/5920.md.sha256)
- [2026/5920/CVE-2026-100962.json](2026/5920/CVE-2026-100962.json)
- [2026/5920/CVE-2026-100962.json.sha256](2026/5920/CVE-2026-100962.json.sha256)
- [2026/5920/README.md](2026/5920/README.md)

</details>



## Purpose and scope

This page describes the repository’s per-CVE JSON files, using CVE-2026-100962 as the primary example. It covers the observed `CVE_RECORD` 5.1 structure: affected products and versions, descriptions and impacts, CWE problem types, CVSS metrics, references, and the relationship between a CVE file and its bulletin package. The example records are published alongside Markdown and CSAF bulletin artifacts. [2026/5920/CVE-2026-100962.json:1-113]() [2026/5920/README.md:1-12]()

Sources: `2026/5920/CVE-2026-100962.json`, `2026/5920/README.md`

## File naming and package placement

A CVE record is named `CVE-<year>-<number>.json` and appears in the bulletin directory associated with the record. For example, `CVE-2026-100962.json` is stored under `2026/5920/`; the bulletin README identifies it as the standard representation of that CVE and lists a corresponding `.json.sha256` sidecar. [2026/5920/README.md:1-12]()

The bulletin package also contains `5920.md` and `5920.json`, so consumers can select the CVE-specific record or the bulletin’s Markdown and CSAF representations. The README’s file table identifies each artifact and its purpose. [2026/5920/README.md:5-12]()

| Artifact | Role shown by the bulletin package |
|---|---|
| `CVE-2026-100962.json` | CVE-specific record, described as the standard representation of CVE-2026-100962. [2026/5920/README.md:11-12]() |
| `CVE-2026-100962.json.sha256` | Checksum sidecar for that CVE file. [2026/5920/README.md:11-12]() |
| `5920.json` | CSAF representation of bulletin 5920. [2026/5920/README.md:7-8]() |
| `5920.md` | Markdown version of bulletin 5920. [2026/5920/README.md:9-10]() |

Sources: `2026/5920/README.md`

## Record envelope and metadata

The example record’s top level contains `containers`, `cveMetadata`, `dataType`, and `dataVersion`. Its `dataType` is `CVE_RECORD` and its `dataVersion` is `5.1`. [2026/5920/CVE-2026-100962.json:1-3]()[2026/5920/CVE-2026-100962.json:103-113]()

The `cveMetadata` object identifies the CVE as `CVE-2026-100962`, gives the assigner organization ID and short name, records a requester user ID and serial number, and marks the state as `PUBLISHED`. [2026/5920/CVE-2026-100962.json:103-110]()

The vulnerability details are under `containers.cna`. In the example, that container holds `affected`, `descriptions`, `impacts`, `metrics`, `problemTypes`, `providerMetadata`, `references`, `source`, and `x_generator`. [2026/5920/CVE-2026-100962.json:1-3]()[2026/5920/CVE-2026-100962.json:4-100]()

| Record path | Meaning in the example |
|---|---|
| `dataType`, `dataVersion` | Identify the record type and format version: `CVE_RECORD` and `5.1`. [2026/5920/CVE-2026-100962.json:111-113]() |
| `cveMetadata.cveId` | The CVE identifier for the record. [2026/5920/CVE-2026-100962.json:103-109]() |
| `cveMetadata.state` | Publication state; the example is `PUBLISHED`. [2026/5920/CVE-2026-100962.json:103-110]() |
| `containers.cna` | Container holding the example’s affected-product, description, impact, metric, problem-type, provider, reference, source, and generator data. [2026/5920/CVE-2026-100962.json:1-3]()[2026/5920/CVE-2026-100962.json:4-100]() |

Sources: `2026/5920/CVE-2026-100962.json`

## Affected products and versions

The example’s `containers.cna.affected` array contains an affected-product entry with `vendor`, `product`, `platforms`, `defaultStatus`, and `versions` fields. For CVE-2026-100962, the vendor is `NVIDIA`, the product is `Nemo Deploy`, and the platform list contains `All`. Its `defaultStatus` is `unaffected`, while the listed version range `0-0.7.0` has status `affected`. [2026/5920/CVE-2026-100962.json:4-18]()

Two additional records illustrate the same field pattern with different products and affected versions: Model-Optimizer version range `0-0.43.0` is marked affected, and DeepStream version range `0-9.0.1` is marked affected. Both records use `defaultStatus: unaffected` and list `All` as the platform. [2026/5903/CVE-2026-65142.json:4-18]()[2026/5886/CVE-2026-65102.json:4-18]()

| CVE record | Product | Platform | Default status | Affected version entry |
|---|---|---|---|---|
| `CVE-2026-100962` | `Nemo Deploy` [2026/5920/CVE-2026-100962.json:4-18]() | `All` [2026/5920/CVE-2026-100962.json:4-18]() | `unaffected` [2026/5920/CVE-2026-100962.json:4-18]() | `0-0.7.0` — `affected` [2026/5920/CVE-2026-100962.json:12-17]() |
| `CVE-2026-65142` | `Model-Optimizer` [2026/5903/CVE-2026-65142.json:4-18]() | `All` [2026/5903/CVE-2026-65142.json:4-18]() | `unaffected` [2026/5903/CVE-2026-65142.json:4-18]() | `0-0.43.0` — `affected` [2026/5903/CVE-2026-65142.json:12-17]() |
| `CVE-2026-65102` | `DeepStream` [2026/5886/CVE-2026-65102.json:4-18]() | `All` [2026/5886/CVE-2026-65102.json:4-18]() | `unaffected` [2026/5886/CVE-2026-65102.json:4-18]() | `0-9.0.1` — `affected` [2026/5886/CVE-2026-65102.json:12-17]() |

Sources: `2026/5920/CVE-2026-100962.json`, `2026/5903/CVE-2026-65142.json`, `2026/5886/CVE-2026-65102.json`

### Natural-language products mapped to record fields

The diagram maps the product and version names used in the CVE record to the specific JSON paths that carry them. These are record fields rather than repository implementation functions or classes. [2026/5920/CVE-2026-100962.json:4-18]()[2026/5903/CVE-2026-65142.json:4-18]()[2026/5886/CVE-2026-65102.json:4-18]()

**Diagram: Product and version names to CVE record fields**

```mermaid
flowchart LR
    NemoDeploy["Nemo Deploy"] --> Affected["containers.cna.affected"]
    Affected --> ProductField["affected[].product"]
    Affected --> VersionField["affected[].versions[]"]
    ProductField --> NemoValue["Nemo Deploy"]
    VersionField --> NemoVersion["0-0.7.0 status affected"]

    ModelOptimizer["Model-Optimizer"] --> AffectedModel["containers.cna.affected"]
    AffectedModel --> ModelProduct["affected[].product"]
    AffectedModel --> ModelVersion["affected[].versions[]"]
    ModelProduct --> ModelValue["Model-Optimizer"]
    ModelVersion --> ModelRange["0-0.43.0 status affected"]

    DeepStream["DeepStream"] --> AffectedDeep["containers.cna.affected"]
    AffectedDeep --> DeepProduct["affected[].product"]
    AffectedDeep --> DeepVersion["affected[].versions[]"]
    DeepProduct --> DeepValue["DeepStream"]
    DeepVersion --> DeepRange["0-9.0.1 status affected"]
```

Sources: `2026/5920/CVE-2026-100962.json`, `2026/5903/CVE-2026-65142.json`, `2026/5886/CVE-2026-65102.json`

## Descriptions and impacts

The `descriptions` array contains language-tagged entries. In the primary example, the entry is marked `en`; its `value` contains the vulnerability narrative, and `supportingMedia` contains a `text/html` entry with the same text and `base64: false`. [2026/5920/CVE-2026-100962.json:20-31]()

The example narrative describes a server-side request forgery in multimodal deployment and says a successful exploit might cause information disclosure. The separate `impacts` array summarizes that outcome as `information disclosure`. [2026/5920/CVE-2026-100962.json:20-41]()

The other supplied records show that impact summaries can contain multiple outcomes. Model-Optimizer lists code execution, data tampering, denial of service, and information disclosure; DeepStream lists data tampering, denial of service, and information disclosure. [2026/5903/CVE-2026-65142.json:33-41]()[2026/5886/CVE-2026-65102.json:33-41]()

Sources: `2026/5920/CVE-2026-100962.json`, `2026/5903/CVE-2026-65142.json`, `2026/5886/CVE-2026-65102.json`

## Problem types and CWE

The `problemTypes` array contains `descriptions` entries that identify a type, language, description, and CWE ID. In CVE-2026-100962, the entry has `type: CWE`, `lang: en`, `cweId: CWE-918`, and description `CWE-918 Server-Side Request Forgery (SSRF)`. [2026/5920/CVE-2026-100962.json:68-79]()

The supplied Model-Optimizer record uses CWE-502, described as deserialization of untrusted data; the DeepStream record uses CWE-190, described as integer overflow or wraparound. [2026/5903/CVE-2026-65142.json:68-79]()[2026/5886/CVE-2026-65102.json:68-79]()

| Record | CWE ID | Description |
|---|---|---|
| `CVE-2026-100962` | `CWE-918` | Server-Side Request Forgery (SSRF). [2026/5920/CVE-2026-100962.json:68-79]() |
| `CVE-2026-65142` | `CWE-502` | Deserialization of Untrusted Data. [2026/5903/CVE-2026-65142.json:68-79]() |
| `CVE-2026-65102` | `CWE-190` | Integer Overflow or Wraparound. [2026/5886/CVE-2026-65102.json:68-79]() |

Sources: `2026/5920/CVE-2026-100962.json`, `2026/5903/CVE-2026-65142.json`, `2026/5886/CVE-2026-65102.json`

## CVSS metrics

The example’s `metrics` array contains an entry with `format: CVSS`, a `cvssV3_1` object, and a `scenarios` array. The CVSS object provides the version, vector string, base score and severity, and component values such as attack vector, attack complexity, privileges required, user interaction, scope, and confidentiality, integrity, and availability impacts. [2026/5920/CVE-2026-100962.json:43-66]()

For CVE-2026-100962, the vector is `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N`; the base score is `5.3` and the base severity is `MEDIUM`. Its scenario is labeled `GENERAL`. [2026/5920/CVE-2026-100962.json:43-66]()

The other records demonstrate different values in the same metric structure: Model-Optimizer has score `7.8`, severity `HIGH`, and a local-attack vector requiring user interaction; DeepStream has score `7.8`, severity `HIGH`, and a local-attack vector with low privileges required. [2026/5903/CVE-2026-65142.json:43-66]()[2026/5886/CVE-2026-65102.json:43-66]()

| CVE | CVSS vector | Base score | Severity |
|---|---|---:|---|
| `CVE-2026-100962` | `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N` [2026/5920/CVE-2026-100962.json:45-57]() | 5.3 [2026/5920/CVE-2026-100962.json:45-57]() | MEDIUM [2026/5920/CVE-2026-100962.json:45-57]() |
| `CVE-2026-65142` | `CVSS:3.1/AV:L/AC:L/PR:N/UI:R/S:U/C:H/I:H/A:H` [2026/5903/CVE-2026-65142.json:45-57]() | 7.8 [2026/5903/CVE-2026-65142.json:45-57]() | HIGH [2026/5903/CVE-2026-65142.json:45-57]() |
| `CVE-2026-65102` | `CVSS:3.1/AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` [2026/5886/CVE-2026-65102.json:45-57]() | 7.8 [2026/5886/CVE-2026-65102.json:45-57]() | HIGH [2026/5886/CVE-2026-65102.json:45-57]() |

Sources: `2026/5920/CVE-2026-100962.json`, `2026/5903/CVE-2026-65142.json`, `2026/5886/CVE-2026-65102.json`

## References, provider metadata, and provenance

The primary record’s `references` array contains entries with a `url` field. Its references point to the NVD vulnerability detail, the CVE record page, and the repository bulletin directory for 5920. [2026/5920/CVE-2026-100962.json:84-94]()

The record also includes `providerMetadata` with an organization ID and short name `nvidia`, `source.discovery` set to `UNKNOWN`, and `x_generator.engine` set to `NVIDIA PSIRT`. [2026/5920/CVE-2026-100962.json:80-83]()[2026/5920/CVE-2026-100962.json:95-100]()

**Diagram: CVE record fields from vulnerability narrative to references**

```mermaid
flowchart LR
    VulnerabilityNarrative["SSRF vulnerability"] --> Descriptions["containers.cna.descriptions"]
    Descriptions --> DescriptionValue["descriptions[].value"]
    VulnerabilityNarrative --> ProblemType["containers.cna.problemTypes"]
    ProblemType --> CWE["CWE-918"]
    VulnerabilityNarrative --> Metrics["containers.cna.metrics"]
    Metrics --> CVSS["cvssV3_1.vectorString and baseScore"]
    VulnerabilityNarrative --> Affected["containers.cna.affected"]
    Affected --> Version["Nemo Deploy version 0-0.7.0"]
    Record["CVE-2026-100962.json"] --> References["containers.cna.references"]
    References --> NVD["NVD vulnerability detail reference"]
    References --> CVEOrg["CVE record reference"]
    References --> Bulletin["2026/5920 bulletin directory reference"]
    Record --> Metadata["cveMetadata"]
    Metadata --> Published["CVE-2026-100962 state PUBLISHED"]
```

Sources: `2026/5920/CVE-2026-100962.json:4-18`, `2026/5920/CVE-2026-100962.json:20-31`, `2026/5920/CVE-2026-100962.json:43-79`, `2026/5920/CVE-2026-100962.json:84-110`

## Relationship to the bulletin

The CVE record and the human-readable bulletin provide overlapping vulnerability information in different artifact files. The Markdown bulletin’s Details table reports the CVE ID, narrative, CVSS vector and score, severity, CWE, and impact; its Security Updates table reports the affected product, platform, affected version, and updated version. [2026/5920/5920.md:11-29]()

For CVE-2026-100962, the Markdown bulletin describes `NVIDIA Nemo Deploy`, platform `All`, affected version `0-0.7.0`, and updated version `0.7.1`. The CVE record represents the affected product, platform, and affected version in `containers.cna.affected`; the provided record excerpt does not show an updated-version field. [2026/5920/5920.md:15-29]()[2026/5920/CVE-2026-100962.json:4-18]()

The bulletin README connects the artifacts by listing the CVE JSON and checksum sidecar alongside the bulletin’s Markdown and CSAF JSON. [2026/5920/README.md:5-12]()

Sources: `2026/5920/5920.md`, `2026/5920/CVE-2026-100962.json`, `2026/5920/README.md`

## Integrity sidecar

The bulletin package lists `CVE-2026-100962.json.sha256` as the SHA256 checksum of the CVE file. The provided sidecar contains a 64-character hexadecimal digest. [2026/5920/README.md:11-12]()[2026/5920/CVE-2026-100962.json.sha256:1-1]()

The sidecar is a separate file from the CVE JSON; the README’s artifact table identifies the relationship by naming both files and describing the sidecar as the checksum for the CVE record. [2026/5920/README.md:11-12]()

Sources: `2026/5920/README.md`, `2026/5920/CVE-2026-100962.json.sha256`

---

# Page: Checksums and Integrity Sidecars

# Checksums and Integrity Sidecars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5926/5926.json.sha256](2026/5926/5926.json.sha256)
- [2026/5927/CVE-2026-65106.json.sha256](2026/5927/CVE-2026-65106.json.sha256)
- [2026/5929/5929.md.sha256](2026/5929/5929.md.sha256)

</details>



The purpose of this section is to document the role, naming conventions, and validation workflows of integrity sidecar files (`.sha256`) that accompany every Markdown and JSON artifact published within the repository. Downstream consumers, automated security scanners, and auditing pipelines rely on these sidecars to cryptographically verify that advisory artifacts (such as `<id>.md`, `<id>.json`, and `CVE-*.json`) have not been tampered with or corrupted during transit.

---

## Naming Convention and File Structure

Every published file inside a bulletin directory (e.g., `2026/5926/`, `2026/5927/`, `2026/5929/`) is paired with an identical-name sidecar file appended with the `.sha256` extension. 

For instance:
- A JSON bulletin like `2026/5926/5926.json` is accompanied by `2026/5926/5926.json.sha256` [2026/5926/5926.json.sha256:1-1]().
- Individual CVE record files like `2026/5927/CVE-2026-65106.json` are accompanied by `2026/5927/CVE-2026-65106.json.sha256` [2026/5927/CVE-2026-65106.json.sha256:1-1]().
- Human-readable Markdown files like `2026/5929/5929.md` are accompanied by `2026/5929/5929.md.sha256` [2026/5929/5929.md.sha256:1-1]().

The internal contents of each `.sha256` sidecar consist strictly of a standard 64-character hexadecimal SHA-256 hash string representing the cryptographic digest of the target file, formatted without trailing binary flags or extraneous metadata labels.

Sources:
- `2026/5926/5926.json.sha256` [2026/5926/5926.json.sha256:1-1]()
- `2026/5927/CVE-2026-65106.json.sha256` [2026/5927/CVE-2026-65106.json.sha256:1-1]()
- `2026/5929/5929.md.sha256` [2026/5929/5929.md.sha256:1-1]()

---

## Verification Pipeline and Data Flow

When a consumer downloads raw artifacts from the repository, integrity validation must take place prior to parsing or ingestion. This ensures that upstream caching layers, mirrors, or local network proxies have not introduced mutations into sensitive CSAF 2.0 metadata or CVE records.

Title: Verification Pipeline Data Flow

```mermaid
graph TD
    subgraph "Repository Storage"
        A["ArtifactFile.json"]
        B["ArtifactFile.json.sha256"]
    end

    subgraph "Consumer Environment"
        C["DownloadClient"]
        D["SHA256ChecksumCalculator"]
        E["SidecarReader"]
        F{"DigestMatch?"}
        G["IngestionPipeline"]
        H["SecurityErrorAlert"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    F -- "Yes" --> G
    F -- "No" --> H

    classDef default stroke:#333,fill:#fff;
```

Sources:
- `2026/5926/5926.json.sha256` [2026/5926/5926.json.sha256:1-1]()
- `2026/5927/CVE-2026-65106.json.sha256` [2026/5927/CVE-2026-65106.json.sha256:1-1]()
- `2026/5929/5929.md.sha256` [2026/5929/5929.md.sha256:1-1]()

---

## Automated Ingestion and Sidecar Processing Architecture

Vulnerability management tooling and automated synchronization scripts integrate sidecar verification into their extraction loops. Rather than trusting payloads implicitly, synchronization loops scan the directory trees for `.sha256` suffixes, isolate the target base file name, compute the local digest, and perform a strict string comparison against the value contained inside the sidecar.

Title: Automated Ingestion Sidecar Verification Architecture

```mermaid
graph LR
    subgraph "FileSystem Scanner"
        I["DirectoryWalker"] --> J["FilePairMatcher"]
    end

    subgraph "Cryptographic Engine"
        J --> K["ComputeLocalHash"]
        J --> L["ReadSidecarDigest"]
        K --> M["VerifyIntegrity"]
        L --> M
    end

    subgraph "Downstream Consumer"
        M -- "Valid" --> N["ParseCSAFOrMarkdown"]
        M -- "Invalid" --> O["AbortProcessing"]
    end

    classDef default stroke:#333,fill:#fff;
```

Sources:
- `2026/5926/5926.json.sha256` [2026/5926/5926.json.sha256:1-1]()
- `2026/5927/CVE-2026-65106.json.sha256` [2026/5927/CVE-2026-65106.json.sha256:1-1]()
- `2026/5929/5929.md.sha256` [2026/5929/5929.md.sha256:1-1]()

---

# Page: Yearly Indexes and Catalogs

# Yearly Indexes and Catalogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2022/CVE_index.csv](2022/CVE_index.csv)
- [2022/CVE_index.html](2022/CVE_index.html)
- [2022/CVE_index.md](2022/CVE_index.md)
- [2023/CVE_index.csv](2023/CVE_index.csv)
- [2023/CVE_index.html](2023/CVE_index.html)
- [2023/CVE_index.md](2023/CVE_index.md)
- [2024/CVE_index.csv](2024/CVE_index.csv)
- [2024/CVE_index.html](2024/CVE_index.html)
- [2024/CVE_index.md](2024/CVE_index.md)
- [2025/CVE_index.csv](2025/CVE_index.csv)
- [2025/CVE_index.html](2025/CVE_index.html)
- [2026/5886/5886.json](2026/5886/5886.json)
- [2026/5886/5886.json.sha256](2026/5886/5886.json.sha256)
- [2026/5886/5886.md](2026/5886/5886.md)
- [2026/5886/5886.md.sha256](2026/5886/5886.md.sha256)
- [2026/Acknowledgments.md](2026/Acknowledgments.md)
- [2026/CVE_index.csv](2026/CVE_index.csv)
- [2026/CVE_index.html](2026/CVE_index.html)
- [2026/CVE_index.md](2026/CVE_index.md)
- [2026/README.md](2026/README.md)

</details>



The purpose of this parent page is to provide a high-level overview of the per-year aggregation artifacts maintained in the NVIDIA Product Security repository (`https://github.com/NVIDIA/product-security`). Across chronological year directories (such as `2022/`, `2023/`, `2024/`, `2025/`, and `2026/`), the repository compiles consolidated catalog tables, multi-format CVE indexes (`md`, `csv`, `html`), and annual security acknowledgments. 

These yearly aggregation artifacts allow downstream consumers, automated tools, and researchers to query security disclosures across multiple dimensions without parsing individual bulletin directories. As a parent page, this section introduces the core aggregation artifacts and links to detailed child pages for specific formats and workflows.

```mermaid
graph TD
    sub5[""Year Directory root: 2026/""] --> readme[""Bulletin Catalog: README.md""]
    sub5 --> ack[""Researcher Credits: Acknowledgments.md""]
    sub5 --> idxMd[""Markdown Index: CVE_index.md""]
    sub5 --> idxCsv[""CSV Data Processing: CVE_index.csv""]
    sub5 --> idxHtml[""Interactive HTML: CVE_index.html""]
    
    readme -->|Links to| mdBulletin[""Bulletin Markdown: 5886/5886.md""]
    idxMd -->|References| cveJson[""CVE Record: 5886/CVE-2026-65102.json""]
    idxCsv -->|Parses| rowRecord[""Multi-row Product Mapping""]

    style sub5 fill:none,stroke:#333,stroke-width:2px
    style readme fill:none,stroke:#333,stroke-width:1px
    style ack fill:none,stroke:#333,stroke-width:1px
    style idxMd fill:none,stroke:#333,stroke-width:1px
    style idxCsv fill:none,stroke:#333,stroke-width:1px
    style idxHtml fill:none,stroke:#333,stroke-width:1px
```
*Diagram 1: Yearly Directory Artifact Architecture mapping human-readable catalogs and raw data indexes to specific repository files.*

Sources: `[2026/README.md:1-5]()`, `[2026/Acknowledgments.md:1-10]()`, `[2026/CVE_index.md:1-5]()`, `[2026/CVE_index.csv:1-5]()`, `[2026/CVE_index.html:1-30]()`

---

## 3.1 CVE Index Files (md / csv / html)

Each yearly directory contains three parallel index representations of all published CVEs: `CVE_index.md`, `CVE_index.csv`, and `CVE_index.html` `[2026/CVE_index.md:1-5]`, `[2026/CVE_index.csv:1-2]`, `[2026/CVE_index.html:1-28]`. These files flatten multi-product vulnerabilities into distinct rows per affected product and version, capturing CVSS scores, vector strings, CWE classifications, bulletin links, and remediation status (`Fixed In`).

- **Markdown (`CVE_index.md`)**: Human-readable documentation tables rendered directly on GitHub, linking each CVE to its respective CSAF JSON record and advisory `[2026/CVE_index.md:3-5]()`.
- **CSV (`CVE_index.csv`)**: Semicolon-delimited records (`[2026/CVE_index.csv:1-5]()`) engineered for automated ingestion by vulnerability management pipelines and spreadsheet tools.
- **HTML (`CVE_index.html`)**: Self-contained client-side searchable view featuring sticky header filters and column sorting for interactive investigation `[2026/CVE_index.html:1-42]()`.

For full details on column semantics, multi-row product expansion rules, and data parsing patterns, see [CVE Index Files (md / csv / html)](#3.1).

Sources: `[2026/CVE_index.md:1-5]()`, `[2026/CVE_index.csv:1-5]()`, `[2026/CVE_index.html:1-42]()`

---

## 3.2 Acknowledgments Pages

NVIDIA publicly recognizes external security researchers and organizations who report vulnerabilities responsibly. Each year directory includes an `Acknowledgments.md` file that aggregates these credits into a structured tabular mapping `[2026/Acknowledgments.md:1-10]()`.

The acknowledgments table cross-references contributors with specific CVE identifiers, CSAF advisory JSON files, and Markdown security bulletins `[2026/Acknowledgments.md:7-10]()`. This ensures transparent attribution across all coordinated vulnerability disclosures published within that year.

For detailed breakdown formats and historical contributor records, see [Acknowledgments Pages](#3.2).

Sources: `[2026/Acknowledgments.md:1-10]()`

---

## 3.3 Bulletin Catalogs by Year

The master `README.md` at the root of each year directory serves as the definitive chronological index of all security bulletins published during that calendar year `[2026/README.md:1-5]()`. 

The catalog is structured as a Markdown table detailing the Bulletin ID (with links to its advisory Markdown), bulletin title, initial publication date, updated publication date, and comma-separated links to all associated CVE records `[2026/README.md:3-9]()`. When advisories undergo post-publication revisions or receive added CVEs, the updated dates and bulletin catalogs reflect these modifications accordingly.

```mermaid
graph LR
    subReader[""Consumer / Automation Script""] -->|Reads| yearReadme[""Yearly Catalog: 2026/README.md""]
    yearReadme -->|Extracts Row| bulletinEntry[""Bulletin ID: 5914""]
    bulletinEntry -->|Navigates Directory| targetDir[""Bulletin Path: 2026/5914/""]
    targetDir -->|Loads Artifacts| mdTarget[""5914.md""]
    targetDir -->|Loads Artifacts| jsonTarget[""5914.json""]
    targetDir -->|Loads Artifacts| shaTarget[""5914.json.sha256""]

    style subReader fill:none,stroke:#333,stroke-width:1px
    style yearReadme fill:none,stroke:#333,stroke-width:1px
    style bulletinEntry fill:none,stroke:#333,stroke-width:1px
    style targetDir fill:none,stroke:#333,stroke-width:1px
    style mdTarget fill:none,stroke:#333,stroke-width:1px
    style jsonTarget fill:none,stroke:#333,stroke-width:1px
    style shaTarget fill:none,stroke:#333,stroke-width:1px
```
*Diagram 2: Cross-Year Query and Data Ingestion Flow demonstrating how automated consumers parse the yearly `README.md` catalog to locate and ingest individual bulletin assets.*

Sources: `[2026/README.md:1-10]()`

For comprehensive documentation on bulletin schemas, version tracking semantics, and archive layouts, see [Bulletin Catalogs by Year](#3.3).

Sources: `[2026/README.md:1-10]()`, `[2026/5886/5886.md:1-10]()`

---

# Page: CVE Index Files (md / csv / html)

# CVE Index Files (md / csv / html)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2022/CVE_index.csv](2022/CVE_index.csv)
- [2022/CVE_index.html](2022/CVE_index.html)
- [2022/CVE_index.md](2022/CVE_index.md)
- [2023/CVE_index.csv](2023/CVE_index.csv)
- [2023/CVE_index.html](2023/CVE_index.html)
- [2023/CVE_index.md](2023/CVE_index.md)
- [2024/CVE_index.csv](2024/CVE_index.csv)
- [2024/CVE_index.html](2024/CVE_index.html)
- [2024/CVE_index.md](2024/CVE_index.md)
- [2025/CVE_index.csv](2025/CVE_index.csv)
- [2025/CVE_index.html](2025/CVE_index.html)
- [2025/CVE_index.md](2025/CVE_index.md)
- [2026/5886/5886.json](2026/5886/5886.json)
- [2026/5886/5886.json.sha256](2026/5886/5886.json.sha256)
- [2026/5886/5886.md](2026/5886/5886.md)
- [2026/5886/5886.md.sha256](2026/5886/5886.md.sha256)
- [2026/Acknowledgments.md](2026/Acknowledgments.md)
- [2026/CVE_index.csv](2026/CVE_index.csv)
- [2026/CVE_index.html](2026/CVE_index.html)
- [2026/CVE_index.md](2026/CVE_index.md)
- [2026/README.md](2026/README.md)

</details>



## Purpose and scope

The yearly `CVE_index` files provide a tabular view of vulnerability and affected-product information. This page documents the columns and row semantics visible in the Markdown, CSV, and HTML indexes, including how one CVE can occupy multiple rows for different product/version entries. The 2026 examples show the same index data presented in all three formats. [2026/CVE_index.md:1-8](); [2026/CVE_index.csv:1-9](); [2026/CVE_index.html:28-52]()

Sources: [2026/CVE_index.md:1-8](); [2026/CVE_index.csv:1-9](); [2026/CVE_index.html:28-52]()

## Index artifacts and data flow

Each year’s index is a year-scoped artifact: for example, `2026/CVE_index.md`, `2026/CVE_index.csv`, and `2026/CVE_index.html`. The records refer readers to the CVE JSON file and bulletin Markdown file associated with a CVE. The examples show that an index can include CVEs whose identifier year differs from the directory year—for example, `CVE-2025-23350` appears in the 2026 index and links into `2026/5699/`. [2026/CVE_index.md:1-8](); [2026/CVE_index.csv:1-9](); [2026/CVE_index.html:28-52]()

The supplied files establish the published artifacts and their relationships, but do not show a generator, class, or function that produces them. Accordingly, the diagram below describes the observable links and representations; it does not imply an undocumented generation pipeline. [2026/CVE_index.md:1-8](); [2026/CVE_index.csv:1-9](); [2026/CVE_index.html:28-52]()

**Diagram: From yearly CVE catalog to linked bulletin artifacts**

```mermaid
flowchart LR
    YearIndex["2026/CVE_index"]
    Markdown["2026/CVE_index.md"]
    CSV["2026/CVE_index.csv"]
    HTML["2026/CVE_index.html"]
    Record["2026/5699/CVE-2025-23350.json"]
    Bulletin["2026/5699/5699.md"]
    YearIndex --> Markdown
    YearIndex --> CSV
    YearIndex --> HTML
    Markdown --> Record
    Markdown --> Bulletin
    HTML --> Record
    HTML --> Bulletin
```

Sources: [2026/CVE_index.md:1-8](); [2026/CVE_index.csv:1-9](); [2026/CVE_index.html:28-52]()

### Natural-language records and index fields

An index row combines vulnerability-level information—CVE, score, severity, vector, and CWE—with bulletin and affected-product information. Repeated CVE values paired with differing affected products or affected versions represent distinct index rows, not necessarily distinct vulnerabilities. The 2026 BlueField/ConnectX examples repeat `CVE-2025-23350` across product variants, while the 2022 examples repeat `CVE-2022-21813` across product families and driver-version conditions. [2026/CVE_index.csv:1-9](); [2022/CVE_index.csv:16-25]()

**Diagram: Index terms mapped to published artifact names**

```mermaid
flowchart LR
    CVE["CVE identifier"]
    CVECell["CVE column"]
    CVEFile["CVE-2025-23350.json"]
    Score["CVSS score"]
    Severity["Severity"]
    Vector["CVSS vector"]
    Weakness["CWE"]
    BulletinId["Bulletin identifier"]
    BulletinFile["5699.md"]
    Product["Affected product"]
    Version["Affected version"]
    Fixed["Fixed in"]
    CVE --> CVECell
    CVECell --> CVEFile
    Score --> CVECell
    Severity --> CVECell
    Vector --> CVECell
    Weakness --> CVECell
    BulletinId --> BulletinFile
    Product --> CVECell
    Version --> CVECell
    Fixed --> CVECell
```

Sources: [2026/CVE_index.md:3-8](); [2026/CVE_index.csv:1-9]()

## Columns and semantics

The three supplied 2026 formats expose the same nine columns, in the same order. The Markdown and HTML versions use linked CVE, vector, CWE, and bulletin values; the CSV version contains plain text fields. [2026/CVE_index.md:3-5](); [2026/CVE_index.csv:1-2](); [2026/CVE_index.html:30-44]()

| Column | Meaning and interpretation | Example |
|---|---|---|
| `CVE` | CVE identifier. In the Markdown and HTML views, the value links to the CVE JSON file. [2026/CVE_index.md:5](); [2026/CVE_index.html:44]() | `CVE-2025-23350` [2026/CVE_index.csv:2]() |
| `CVSS` | Numeric base score shown for the vulnerability. [2026/CVE_index.csv:2]() | `9.0` [2026/CVE_index.csv:2]() |
| `Severity` | Qualitative severity label. [2026/CVE_index.csv:2]() | `CRITICAL` [2026/CVE_index.csv:2]() |
| `Vector` | CVSS vector string; linked to the CVSS calculator in the Markdown and HTML views. [2026/CVE_index.md:5](); [2026/CVE_index.html:44]() | `CVSS:3.1/AV:A/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:H` [2026/CVE_index.csv:2]() |
| `CWE` | Weakness identifier; linked to a CWE definition in the Markdown and HTML views. [2026/CVE_index.md:5](); [2026/CVE_index.html:44]() | `CWE-787` [2026/CVE_index.csv:2]() |
| `Bulletin` | Bulletin ID associated with the row; the Markdown and HTML views link to the bulletin Markdown file. [2026/CVE_index.md:5](); [2026/CVE_index.html:44]() | `5699` [2026/CVE_index.csv:2]() |
| `Affected Product` | Product or product variant covered by the row. [2026/CVE_index.csv:2-9]() | `BlueField GA` [2026/CVE_index.csv:2]() |
| `Affected Version` | Affected-version condition for the product in that row. [2026/CVE_index.csv:2-9]() | `All versions prior to 46.3008` [2026/CVE_index.csv:2]() |
| `Fixed In` | Published fixed-version information. A cell can list multiple release versions or branches separated by commas. [2026/CVE_index.csv:2,10]() | `43.8002 or newer, 39.8002 or newer, 46.3008 or newer, 35.8002 or newer` [2026/CVE_index.csv:2]() |

Sources: [2026/CVE_index.md:3-5](); [2026/CVE_index.csv:1-10](); [2026/CVE_index.html:30-44]()

## Multi-row records

An index row represents a CVE’s applicability to a particular product and affected-version condition. Thus, one CVE can appear in many rows when it applies to multiple products, product variants, or version ranges. For example, the 2026 index lists `CVE-2025-23350` separately for BlueField GA, BlueField LTS22–24, ConnectX GA, and ConnectX LTS22–24. The CVE link is present in the first Markdown row and omitted in subsequent Markdown rows for the same CVE; the CSV repeats the CVE value on every row. [2026/CVE_index.md:5-12](); [2026/CVE_index.csv:2-9]()

A single product can also have multiple affected-version conditions. The 2022 index, for instance, lists `CVE-2022-21813` more than once for GeForce, with different driver-version conditions. Treat those rows as separate product/version applicability entries rather than collapsing them solely by CVE and product name. [2022/CVE_index.csv:16-18]()

| Row pattern | How to interpret it |
|---|---|
| Same CVE, different `Affected Product` | Separate product applicability entries. The 2026 `CVE-2025-23350` rows demonstrate this across BlueField and ConnectX variants. [2026/CVE_index.csv:2-9]() |
| Same CVE and product, different `Affected Version` | Separate version conditions for that product. The 2022 GeForce entries for `CVE-2022-21813` show this pattern. [2022/CVE_index.csv:17-18]() |
| Same CVE with common `CVSS`, `Severity`, `Vector`, and `CWE` | Shared vulnerability attributes are repeated alongside product/version-specific information. [2026/CVE_index.csv:2-9]() |
| Same CVE with a common `Fixed In` cell across product rows | The index repeats the listed fixes in each affected-product row; interpret the cell in conjunction with that row’s product and affected-version values. [2026/CVE_index.csv:2-9]() |

Sources: [2026/CVE_index.md:5-12](); [2026/CVE_index.csv:2-9](); [2022/CVE_index.csv:16-18]()

## Format-specific behavior

### Markdown (`CVE_index.md`)

The Markdown artifact has a year-specific heading followed by a pipe-delimited table. Its linked fields provide direct navigation to the CVE JSON, CVSS calculator, CWE definition, and bulletin Markdown file. For repeated CVEs, later rows can leave the `CVE` cell blank while retaining the other vulnerability fields and identifying the affected product and version. [2026/CVE_index.md:1-12]()

When processing the Markdown representation, consumers should account for Markdown syntax and links, as well as blank continuation cells. The CSV representation instead repeats the CVE value in each record, making it more suitable for direct row-oriented processing. [2026/CVE_index.md:5-12](); [2026/CVE_index.csv:1-9]()

Sources: [2026/CVE_index.md:1-12](); [2026/CVE_index.csv:1-9]()

### CSV (`CVE_index.csv`)

The published CSV uses semicolons (`;`) between columns, including in the header. Consumers should configure the delimiter as a semicolon rather than assuming the conventional comma delimiter. [2026/CVE_index.csv:1-2]()

Commas occur within field values, notably in `Fixed In` lists, so they are not the column separator. For example, the `Fixed In` value for `CVE-2025-23350` contains several comma-separated release descriptions while remaining one CSV field. Parse rows by semicolons, preserving each field’s contents. [2026/CVE_index.csv:2]()

The CSV repeats the CVE identifier on each product/version row. This differs from the Markdown table’s blank CVE cells on some continuation rows and avoids requiring the consumer to infer a repeated identifier from a preceding row. [2026/CVE_index.md:5-12](); [2026/CVE_index.csv:2-9]()

| Processing consideration | CSV implication |
|---|---|
| Delimiter | Use `;` to separate columns. [2026/CVE_index.csv:1-2]() |
| Commas inside values | Do not split on commas; they can be part of a field such as `Fixed In`. [2026/CVE_index.csv:2]() |
| Repeated CVEs | Each product/version row carries its own CVE value. [2026/CVE_index.csv:2-9]() |
| Links | CSV entries are plain text identifiers and values, rather than the Markdown/HTML links shown in those formats. [2026/CVE_index.csv:1-2](); [2026/CVE_index.html:44]() |

Sources: [2026/CVE_index.csv:1-9](); [2026/CVE_index.md:5-12](); [2026/CVE_index.html:44]()

### HTML (`CVE_index.html`)

The HTML artifact presents the index as a table with the same nine columns as the Markdown and CSV versions. Its table header includes a second row of input fields with placeholders for CVE, CVSS, Severity, Vector, CWE, Bulletin, Product, Version, and Fixed In. [2026/CVE_index.html:29-41]()

The HTML markup also gives column headers a pointer cursor and defines ascending/descending sort indicators through `data-sort` attributes. The provided excerpt shows these interface affordances, but does not include the JavaScript or other implementation needed to establish the exact filtering and sorting behavior. [2026/CVE_index.html:17-23](); [2026/CVE_index.html:30-41]()

The table links the CVE identifier to its CVE JSON file, the vector to the CVSS calculator, the CWE to its definition, and the bulletin ID to the bulletin Markdown file. [2026/CVE_index.html:44-52]()

| HTML element or affordance | Observable purpose |
|---|---|
| Column header row | Displays the nine index fields. [2026/CVE_index.html:30-34]() |
| Filter-input row | Provides one input placeholder per column, including `Product`, `Version`, and `Fixed In`. [2026/CVE_index.html:35-41]() |
| Sort styling | Headers have pointer styling; `data-sort` values select ascending or descending arrow indicators. [2026/CVE_index.html:17-19]() |
| Sticky headers | The header and filter row use sticky positioning styles. [2026/CVE_index.html:11,20]() |
| Linked cells | CVE, vector, CWE, and bulletin cells provide links in the example rows. [2026/CVE_index.html:44-52]() |

Sources: [2026/CVE_index.html:11-24](); [2026/CVE_index.html:29-52]()

## Cross-format comparison

| Property | Markdown | CSV | HTML |
|---|---|---|---|
| Column set | Nine fields, in the published order. [2026/CVE_index.md:3-4]() | Same nine-field header. [2026/CVE_index.csv:1]() | Same nine fields in the table header. [2026/CVE_index.html:30-34]() |
| CVE links | CVE values link to CVE JSON files. [2026/CVE_index.md:5]() | Plain CVE text. [2026/CVE_index.csv:2]() | CVE values link to CVE JSON files. [2026/CVE_index.html:44]() |
| Repeated CVE rows | Subsequent rows can have a blank CVE cell. [2026/CVE_index.md:5-12]() | CVE value is repeated on each row. [2026/CVE_index.csv:2-9]() | Example rows repeat the linked CVE value. [2026/CVE_index.html:44-51]() |
| Field separator | Markdown table pipes. [2026/CVE_index.md:3-5]() | Semicolon. [2026/CVE_index.csv:1-2]() | HTML table cells. [2026/CVE_index.html:29-44]() |
| Interactive affordances | Not shown in the table data. [2026/CVE_index.md:1-5]() | Not shown in the file. [2026/CVE_index.csv:1-2]() | Filter inputs and sort-related header styling are present. [2026/CVE_index.html:17-23](); [2026/CVE_index.html:30-41]() |

Sources: [2026/CVE_index.md:1-12](); [2026/CVE_index.csv:1-9](); [2026/CVE_index.html:17-52]()

---

# Page: Acknowledgments Pages

# Acknowledgments Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2022/Acknowledgments.md](2022/Acknowledgments.md)
- [2023/Acknowledgments.md](2023/Acknowledgments.md)
- [2024/5600/5600.json](2024/5600/5600.json)
- [2024/5600/5600.json.sha256](2024/5600/5600.json.sha256)
- [2024/5600/5600.md](2024/5600/5600.md)
- [2024/5600/5600.md.sha256](2024/5600/5600.md.sha256)
- [2024/5600/CVE-2024-0139.json](2024/5600/CVE-2024-0139.json)
- [2024/5600/CVE-2024-0139.json.sha256](2024/5600/CVE-2024-0139.json.sha256)
- [2024/5600/README.md](2024/5600/README.md)
- [2024/Acknowledgments.md](2024/Acknowledgments.md)
- [2024/README.md](2024/README.md)
- [2026/5809/5809.json](2026/5809/5809.json)
- [2026/5809/5809.json.sha256](2026/5809/5809.json.sha256)
- [2026/5809/5809.md](2026/5809/5809.md)
- [2026/5809/5809.md.sha256](2026/5809/5809.md.sha256)
- [2026/5809/CVE-2026-24166.json](2026/5809/CVE-2026-24166.json)
- [2026/5886/5886.json](2026/5886/5886.json)
- [2026/5886/5886.json.sha256](2026/5886/5886.json.sha256)
- [2026/5886/5886.md](2026/5886/5886.md)
- [2026/5886/5886.md.sha256](2026/5886/5886.md.sha256)
- [2026/Acknowledgments.md](2026/Acknowledgments.md)
- [2026/CVE_index.csv](2026/CVE_index.csv)
- [2026/CVE_index.html](2026/CVE_index.html)
- [2026/CVE_index.md](2026/CVE_index.md)
- [2026/README.md](2026/README.md)

</details>



## Purpose and scope

Acknowledgments pages credit researchers and organizations associated with reported CVEs, and provide links from each CVE to its CVE Record Format file, CSAF advisory, and Markdown bulletin. This page describes the yearly `Acknowledgments.md` artifacts and how to use those links to trace a credit back to an advisory. [2026/Acknowledgments.md:1-9]()

Sources: [2026/Acknowledgments.md:1-9]()

## Yearly page structure

A yearly acknowledgments page is a Markdown file named `Acknowledgments.md` in the year directory. Its opening identifies the year and states that the page recognizes researchers and organizations who helped identify vulnerabilities in NVIDIA products. The CVE-specific section is headed “NVIDIA would like to acknowledge the following by CVE” and presents four columns: **Acknowledgment**, **CVE**, **CSAF File**, and **Bulletin**. [2026/Acknowledgments.md:1-8]()

| Column | Role |
|---|---|
| Acknowledgment | Names the credited researcher or organization. [2026/Acknowledgments.md:7-9]() |
| CVE | Links to the CVE-specific JSON file in the bulletin directory. [2026/Acknowledgments.md:9-10]() |
| CSAF File | Links to the bulletin’s CSAF JSON file. [2026/Acknowledgments.md:9-10]() |
| Bulletin | Links to the bulletin’s Markdown file. [2026/Acknowledgments.md:9-10]() |

The entries use relative paths. For example, the 2026 row for Aaron Portnoy and Mindgard points to `5883/CVE-2026-24269.json`, `5883/5883.json`, and `5883/5883.md`. The corresponding 2024 row for Abian Blome and Jan Kästle – Siemens Energy points to the equivalent three artifact types under `5600/`. [2026/Acknowledgments.md:9-9]() [2024/Acknowledgments.md:7-10]()

Sources: [2026/Acknowledgments.md:1-10](), [2024/Acknowledgments.md:1-10]()

## CVE-level attribution and repeated credits

A CVE row associates a credit with one vulnerability and provides direct paths to that vulnerability’s CVE JSON and its bulletin’s CSAF and Markdown files. When one researcher or organization is credited for multiple CVEs in the same bulletin, the page repeats the CVE and artifact links; subsequent rows may leave the acknowledgment cell empty rather than repeat the name. In the 2026 page, Aleksandar Nikolic is named alongside CVE-2026-47589, and the following rows list CVE-2026-47590, CVE-2026-47592, and CVE-2026-47594 with blank acknowledgment cells and links to bulletin 5861. [2026/Acknowledgments.md:10-13]()

A blank acknowledgment cell should be read in the context of the adjacent rows, not as a separate named credit. The page’s tabular presentation groups related CVE entries while preserving a separate link for each CVE and bulletin artifact. [2026/Acknowledgments.md:10-14]()

Sources: [2026/Acknowledgments.md:10-14]()

## Natural-language credits to repository artifacts

**Diagram: From a credited party to the 5861 advisory artifacts**

```mermaid
flowchart LR
    A["Aleksandar Nikolic"] --> C1["CVE-2026-47589"]
    A --> C2["CVE-2026-47590"]
    A --> C3["CVE-2026-47592"]
    A --> C4["CVE-2026-47594"]
    C1 --> F1["5861/CVE-2026-47589.json"]
    C2 --> F2["5861/CVE-2026-47590.json"]
    C3 --> F3["5861/CVE-2026-47592.json"]
    C4 --> F4["5861/CVE-2026-47594.json"]
    C1 --> J["5861/5861.json"]
    C2 --> J
    C3 --> J
    C4 --> J
    C1 --> M["5861/5861.md"]
    C2 --> M
    C3 --> M
    C4 --> M
```

The diagram reflects the 2026 acknowledgments rows: the named credit appears with CVE-2026-47589, and the following three CVEs have blank acknowledgment cells while linking to the same bulletin 5861 files. [2026/Acknowledgments.md:10-13]()

Sources: [2026/Acknowledgments.md:10-13]()

**Diagram: One 2024 credit mapped to CVE, CSAF, and Markdown paths**

```mermaid
flowchart LR
    A["Abian Blome, Jan Kästle – Siemens Energy"] --> C["CVE-2024-0139"]
    C --> R["5600/CVE-2024-0139.json"]
    C --> J["5600/5600.json"]
    C --> M["5600/5600.md"]
```

The 2024 acknowledgments row names the credited parties and links CVE-2024-0139 to the CVE JSON, CSAF JSON, and Markdown bulletin under directory `5600/`. [2024/Acknowledgments.md:7-9]()

Sources: [2024/Acknowledgments.md:7-9]()

## General thanks

The 2024 page has a second section, “NVIDIA would also like to thank the following,” with a single-column acknowledgment list. Unlike the CVE-specific table, these entries are not accompanied by CVE, CSAF, or bulletin links in the shown section. Examples include Adnan Khan, Andreas Klopsch, and Aviv Keller. [2024/Acknowledgments.md:49-57]()

This separate section distinguishes general thanks from the per-CVE attribution table: use the first table to follow a specific vulnerability to its advisory files, and the general-thanks list for acknowledgments not presented there as CVE-linked rows. [2024/Acknowledgments.md:5-9]() [2024/Acknowledgments.md:49-57]()

Sources: [2024/Acknowledgments.md:5-9](), [2024/Acknowledgments.md:49-57]()

## Following the links into a bulletin

The linked Markdown bulletin can provide an additional acknowledgment statement in its own **Acknowledgements** section. For bulletin 5886, the Markdown file names Mohamed Lemine Ahmed Jidou (AegisSec) for CVE-2026-65102. Its CSAF file identifies bulletin `5886` in `document.tracking.id` and records the advisory as a CSAF 2.0 security advisory. [2026/5886/5886.md:36-38]() [2026/5886/5886.json:2-8]() [2026/5886/5886.json:67-86]()

The acknowledgments-page links therefore serve as navigation among a yearly credit catalog and the per-bulletin artifacts. For a CVE-specific investigation, follow the CVE link for the vulnerability record, the CSAF link for structured bulletin data, and the Markdown link for the human-readable bulletin and any bulletin-level acknowledgment text. [2026/Acknowledgments.md:7-10]() [2026/5886/5886.md:36-38]()

Sources: [2026/Acknowledgments.md:7-10](), [2026/5886/5886.md:36-38](), [2026/5886/5886.json:2-8](), [2026/5886/5886.json:67-86]()

---

# Page: Bulletin Catalogs by Year

# Bulletin Catalogs by Year

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2024/5600/5600.json](2024/5600/5600.json)
- [2024/5600/5600.json.sha256](2024/5600/5600.json.sha256)
- [2024/5600/5600.md](2024/5600/5600.md)
- [2024/5600/5600.md.sha256](2024/5600/5600.md.sha256)
- [2024/5600/CVE-2024-0139.json](2024/5600/CVE-2024-0139.json)
- [2024/5600/CVE-2024-0139.json.sha256](2024/5600/CVE-2024-0139.json.sha256)
- [2024/5600/README.md](2024/5600/README.md)
- [2024/Acknowledgments.md](2024/Acknowledgments.md)
- [2024/README.md](2024/README.md)
- [2025/5712/5712.json](2025/5712/5712.json)
- [2025/5712/5712.json.sha256](2025/5712/5712.json.sha256)
- [2025/5712/5712.md](2025/5712/5712.md)
- [2025/5712/5712.md.sha256](2025/5712/5712.md.sha256)
- [2025/5712/CVE-2026-24149.json](2025/5712/CVE-2026-24149.json)
- [2025/5712/CVE-2026-24149.json.sha256](2025/5712/CVE-2026-24149.json.sha256)
- [2025/5712/README.md](2025/5712/README.md)
- [2025/Acknowledgments.md](2025/Acknowledgments.md)
- [2025/README.md](2025/README.md)
- [2026/5886/5886.json](2026/5886/5886.json)
- [2026/5886/5886.json.sha256](2026/5886/5886.json.sha256)
- [2026/5886/5886.md](2026/5886/5886.md)
- [2026/5886/5886.md.sha256](2026/5886/5886.md.sha256)
- [2026/Acknowledgments.md](2026/Acknowledgments.md)
- [2026/CVE_index.csv](2026/CVE_index.csv)
- [2026/CVE_index.html](2026/CVE_index.html)
- [2026/CVE_index.md](2026/CVE_index.md)
- [2026/README.md](2026/README.md)

</details>



## Purpose and scope

This page describes the yearly `README.md` bulletin catalogs: their columns, links, and how a later publication update is represented. It focuses on the catalogs rather than the advisory formats or the separate yearly CVE indexes. The 2024, 2025, and 2026 catalog samples use the same five-column layout. [2024/README.md:1-5]()[2025/README.md:1-5]()[2026/README.md:1-5]()

Sources: `2024/README.md`, `2025/README.md`, `2026/README.md`

## Catalog layout

Each year’s `README.md` has a year-specific heading followed by a Markdown table with these columns: **Bulletin ID**, **Title**, **Initial Publication Date**, **Updated Publication Date**, and **CVEs**. A bulletin ID links to the bulletin’s Markdown file within that year’s directory; each CVE entry links to a CVE JSON file in the same bulletin directory. [2024/README.md:1-5]()[2025/README.md:1-5]()[2026/README.md:1-5]()

| Column | Meaning in the catalog |
|---|---|
| Bulletin ID | Linked numeric identifier for the bulletin’s Markdown document. |
| Title | Bulletin title as displayed in the catalog. |
| Initial Publication Date | Date shown for the bulletin’s initial publication. |
| Updated Publication Date | Date shown for the current or latest publication reflected by the catalog row. |
| CVEs | One or more links to CVE JSON files associated with the bulletin. |

The table is an aggregation and navigation view: it presents bulletin-level metadata and points readers to the detailed bulletin and CVE artifacts. The individual rows show that a bulletin can link to one CVE or several. For example, 2026 bulletin `5921` lists two CVE links, while `5929` lists many; 2025 bulletin `5720` also lists multiple CVEs. [2026/README.md:5-11]()[2025/README.md:12-16]()

Sources: `2024/README.md`, `2025/README.md`, `2026/README.md`

## Natural-language fields and repository paths

The catalog’s human-readable fields map directly to repository artifacts: the ID link points to `<bulletinID>/<bulletinID>.md`, and a CVE link points to `<bulletinID>/<CVE-ID>.json`. The 2026 catalog rows demonstrate these paths for bulletins `5914` and `5921`; the 2025 catalog demonstrates the same pattern for `5712`. [2026/README.md:5-6]()[2025/README.md:16-16]()

**Diagram: Catalog row fields mapped to repository artifacts**

```mermaid
flowchart LR
    README["2026/README.md"]
    Row["Bulletin ID: 5921"]
    Title["Title: TensorRT bulletin"]
    Dates["Initial and updated dates"]
    CVE["CVE-2026-100963"]
    Markdown["2026/5921/5921.md"]
    CVEJSON["2026/5921/CVE-2026-100963.json"]
    README --> Row
    README --> Title
    README --> Dates
    README --> CVE
    Row --> Markdown
    CVE --> CVEJSON
```

Sources: `2026/README.md`

**Diagram: Bulletin catalog links and destination artifacts**

```mermaid
flowchart TD
    Catalog["2025/README.md"]
    BulletinID["Bulletin ID: 5712"]
    BulletinMarkdown["2025/5712/5712.md"]
    CVEEntry["CVE-2025-23357"]
    CVEArtifact["2025/5712/CVE-2025-23357.json"]
    Initial["Initial: 2025-11-11"]
    Updated["Updated: 2026-02-03"]
    Catalog --> BulletinID
    Catalog --> CVEEntry
    Catalog --> Initial
    Catalog --> Updated
    BulletinID --> BulletinMarkdown
    CVEEntry --> CVEArtifact
```

Sources: `2025/README.md`

## How updates appear

The catalog keeps **Initial Publication Date** and **Updated Publication Date** in separate columns. When the two values differ, the row records both the original publication date and a later updated-publication date. For example, bulletin `5584` in the 2024 catalog shows an initial date of `2024-11-26` and an updated date of `2025-02-14`; bulletin `5712` in the 2025 catalog shows `2025-11-11` and `2026-02-03`. [2024/README.md:5-5]()[2025/README.md:16-16]()

The same catalog row can also show the CVE links associated with the bulletin. In the `5712` row, the catalog lists `CVE-2025-23357` and `CVE-2026-24149` alongside the changed updated date. This is a concrete example of a later update being reflected in both the date and the row’s CVE links. The catalog itself does not explain why an update occurred; consult the linked bulletin and CVE artifacts for details. [2025/README.md:16-16]()

| Bulletin | Initial publication date | Updated publication date | CVEs shown in catalog |
|---|---:|---:|---|
| `5584` | `2024-11-26` | `2025-02-14` | `CVE-2024-0130` |
| `5712` | `2025-11-11` | `2026-02-03` | `CVE-2025-23357`, `CVE-2026-24149` |
| `5723` | `2025-11-11` | `2025-11-17` | `CVE-2025-33202` |

[2024/README.md:5-5]()[2025/README.md:16-18]()

Sources: `2024/README.md`, `2025/README.md`

## Reading and using the catalog

Use the year directory’s `README.md` as the entry point when looking for a bulletin by ID, title, publication date, or listed CVE. Follow the ID link for the bulletin Markdown, or follow a CVE link for its JSON record. The catalog’s relative links identify artifacts under the same year and bulletin directory. [2024/README.md:3-5]()[2025/README.md:3-5]()[2026/README.md:3-6]()

The per-year catalog is distinct from the per-year `CVE_index` files: the catalog groups CVE links by bulletin, while the index presents CVE-oriented rows with fields such as CVSS, severity, vector, CWE, affected product, affected version, and fixed-in version. [2026/CVE_index.md:1-5]()[2026/CVE_index.csv:1-2]()

Sources: `2024/README.md`, `2025/README.md`, `2026/README.md`, `2026/CVE_index.md`, `2026/CVE_index.csv`

---

# Page: Bulletin Archive by Year

# Bulletin Archive by Year

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2022/CVE_index.csv](2022/CVE_index.csv)
- [2022/CVE_index.html](2022/CVE_index.html)
- [2022/CVE_index.md](2022/CVE_index.md)
- [2023/CVE_index.csv](2023/CVE_index.csv)
- [2023/CVE_index.html](2023/CVE_index.html)
- [2023/CVE_index.md](2023/CVE_index.md)
- [2024/CVE_index.csv](2024/CVE_index.csv)
- [2024/CVE_index.html](2024/CVE_index.html)
- [2024/CVE_index.md](2024/CVE_index.md)
- [2025/5712/5712.json](2025/5712/5712.json)
- [2025/5712/5712.json.sha256](2025/5712/5712.json.sha256)
- [2025/5712/5712.md](2025/5712/5712.md)
- [2025/5712/5712.md.sha256](2025/5712/5712.md.sha256)
- [2025/5712/CVE-2026-24149.json](2025/5712/CVE-2026-24149.json)
- [2025/5712/CVE-2026-24149.json.sha256](2025/5712/CVE-2026-24149.json.sha256)
- [2025/5712/README.md](2025/5712/README.md)
- [2025/Acknowledgments.md](2025/Acknowledgments.md)
- [2025/CVE_index.csv](2025/CVE_index.csv)
- [2025/CVE_index.html](2025/CVE_index.html)
- [2025/README.md](2025/README.md)

</details>



The NVIDIA Product Security repository organizes its comprehensive security bulletin archive chronologically by publication year, spanning from 2022 through 2026 [2025/README.md:1-35](), [2024/CVE_index.md:1-15](), [2022/CVE_index.md:1-20](). Each year directory acts as an independent catalog containing year-specific `README.md` index tables, bulk `CVE_index` files (in Markdown, CSV, and HTML formats), and individual bulletin artifact directories [2025/README.md:1-35](), [2025/CVE_index.html:1-30](). 

This parent page provides a high-level overview of the temporal structure, publication volumes, and artifact evolution across the multi-year archive.

Sources: `2025/README.md:1-35]`, `2024/CVE_index.md:1-15]`, `2022/CVE_index.md:1-20]`, `2025/CVE_index.html:1-30]()`

---

## Archive Structure and Temporal Navigation

The archive follows a strict directory convention where security advisories are grouped by the year of their initial or active cataloging [2025/README.md:1-35](). Cross-year tracking allows security consumers to analyze historical vulnerability trends, monitor recurring product impact (such as GPU display drivers and AI frameworks), and ingest structured CSAF data [2025/Acknowledgments.md:9-15]().

```mermaid
graph TD
    Root["NVIDIA/product-security"] --> Y2022["2022/ (Legacy Bulletins)"]
    Root --> Y2023["2023/ (Legacy Bulletins)"]
    Root --> Y2024["2024/ (Legacy Bulletins)"]
    Root --> Y2025["2025/ (Active Survey)"]
    Root --> Y2026["2026/ (Largest Volume)"]

    Y2022 --> Index22["CVE_index.csv / CVE_index.md"]
    Y2025 --> Index25["README.md / Acknowledgments.md"]
    Y2025 --> Bul5712["5712/ (Megatron-LM)"]
    Bul5712 --> Artifact5712["5712.md, 5712.json, CVE-2026-24149.json"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Directory hierarchy mapping root-level year containers to catalog files and specific bulletin artifact sets.*

Sources: `2025/README.md:1-16]`, `2025/Acknowledgments.md:7-15]`, `2022/CVE_index.csv:1-5]()`

---

## 4.1 2022-2024 Legacy Bulletins

The legacy period (2022–2024) establishes the foundation of the structured repository format, encompassing older bulletins added retroactively or maintained for historical continuity [2024/CVE_index.md:1-15](), [2022/CVE_index.md:1-20](). These directories document early advisories such as the 2022 GPU driver updates (`5312`), Jetson platform fixes (`5321`), and subsequent 2024 packages (`5584`, `5600`) [2022/CVE_index.csv:16-25](). 

Artifact completeness in these earlier years may vary compared to modern releases, reflecting the gradual adoption of standardized CSAF 2.0 JSON and CVE Record Format sidecars.

For detailed analysis, historical volume breakdowns, and specific advisory listings, see [2022-2024 Legacy Bulletins](#4.1).

Sources: `2024/CVE_index.md:1-15]`, `2022/CVE_index.md:1-20]`, `2022/CVE_index.csv:16-25]()`

---

## 4.2 2025 Bulletins

The 2025 publication year represents a diverse survey of enterprise AI infrastructure, simulation frameworks, and core system components [2025/README.md:5-35](). Representative advisory packages from this period include Megatron-LM (`5712`), Isaac Launchable (`5749`), Merlin (`5739`), Isaac-GR00T (`5725`), Bluefield/ConnectX networking (`5684`), and Isaac Sim Framework (`5708`) [2025/README.md:5-23](). 

Crucially, 2025 also highlights the repository's support for amended bulletins—such as bulletin `5712`, which received subsequent updates and cross-year CVE assignments (e.g., `CVE-2026-24149`) after its initial publication date [2025/README.md:16]().

For detailed breakdowns of 2025 packages, researcher acknowledgments, and amended advisories, see [2025 Bulletins](#4.2).

Sources: `2025/README.md:5-35]`, `2025/Acknowledgments.md:18-30]()`

---

## 4.3 2026 Bulletins

The 2026 directory encompasses the highest-volume set of security advisories in the repository. It features extensive multi-branch product trees, massive file packages (such as the GPU Display Driver Bulletin `5861`), and a wide array of specialized AI/ML stack components, networking infrastructure, and platform updates.

```mermaid
graph TD
    Archive["Bulletin Archive (2026)"] --> Driver5861["GPU Display Driver Bulletin 5861"]
    Archive --> AIML["AI/ML Software Bulletins (5868, 5912, 5920, 5891)"]
    Archive --> NetInf["Networking & DCGM Bulletins (5815, 5857)"]
    Archive --> Latest["Latest Bundles (5914-5929)"]

    Driver5861 --> BranchTree["Multi-branch product_tree (R580/R595/R610/vGPU)"]
    AIML --> MegatronBridge["5868 Megatron Bridge / NeMo Agent Toolkit"]
    NetInf --> Bluefield["Bluefield/VIRTIO-Net & DCGM Exporter"]
    Latest --> BundleBundle["Multi-CVE JSON Bundles & sha256 Sidecars"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Sub-topic structure and thematic groupings within the 2026 bulletin archive.*

For detailed reviews of individual 2026 sub-topics, including deep dives into major display driver releases, AI framework advisories, and infrastructure packages, see [2026 Bulletins](#4.3).

Sources: `2025/5712/README.md:1-5]`, `2025/5712/5712.md:1-10]()`

---

# Page: 2022-2024 Legacy Bulletins

# 2022-2024 Legacy Bulletins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2022/5353/5353.json](2022/5353/5353.json)
- [2022/5353/5353.json.sha256](2022/5353/5353.json.sha256)
- [2022/5353/5353.md](2022/5353/5353.md)
- [2022/5353/5353.md.sha256](2022/5353/5353.md.sha256)
- [2022/5353/CVE-2022-28181.json](2022/5353/CVE-2022-28181.json)
- [2022/5353/CVE-2022-28181.json.sha256](2022/5353/CVE-2022-28181.json.sha256)
- [2022/5353/CVE-2022-28182.json](2022/5353/CVE-2022-28182.json)
- [2022/5353/CVE-2022-28182.json.sha256](2022/5353/CVE-2022-28182.json.sha256)
- [2022/5353/CVE-2022-28183.json](2022/5353/CVE-2022-28183.json)
- [2022/5353/CVE-2022-28183.json.sha256](2022/5353/CVE-2022-28183.json.sha256)
- [2022/5353/CVE-2022-28184.json](2022/5353/CVE-2022-28184.json)
- [2024/5584/5584.json](2024/5584/5584.json)
- [2024/5584/5584.json.sha256](2024/5584/5584.json.sha256)
- [2024/5584/5584.md](2024/5584/5584.md)
- [2024/5584/5584.md.sha256](2024/5584/5584.md.sha256)
- [2024/5584/CVE-2024-0130.json](2024/5584/CVE-2024-0130.json)
- [2024/5584/CVE-2024-0130.json.sha256](2024/5584/CVE-2024-0130.json.sha256)
- [2024/5584/README.md](2024/5584/README.md)
- [2024/5600/5600.json](2024/5600/5600.json)
- [2024/5600/5600.json.sha256](2024/5600/5600.json.sha256)
- [2024/5600/5600.md](2024/5600/5600.md)
- [2024/5600/5600.md.sha256](2024/5600/5600.md.sha256)
- [2024/5600/CVE-2024-0139.json](2024/5600/CVE-2024-0139.json)
- [2024/5600/CVE-2024-0139.json.sha256](2024/5600/CVE-2024-0139.json.sha256)
- [2024/5600/README.md](2024/5600/README.md)
- [2024/Acknowledgments.md](2024/Acknowledgments.md)
- [2024/README.md](2024/README.md)
- [2026/5738/5738.json](2026/5738/5738.json)
- [2026/5738/5738.json.sha256](2026/5738/5738.json.sha256)
- [2026/5738/5738.md](2026/5738/5738.md)
- [2026/5738/5738.md.sha256](2026/5738/5738.md.sha256)
- [2026/5738/CVE-2025-33206.json](2026/5738/CVE-2025-33206.json)
- [2026/5738/CVE-2025-33206.json.sha256](2026/5738/CVE-2025-33206.json.sha256)
- [2026/5738/README.md](2026/5738/README.md)

</details>



## Purpose and scope

This leaf page describes selected 2022–2024 bulletin packages, with emphasis on the 2022 GPU Display Driver bulletin 5353 and the 2024 bulletins 5584 and 5600. It shows how bulletin metadata, product identifiers, CVE records, year catalogs, and integrity sidecars fit together. The examples establish what is present in these packages; they do not imply that every older bulletin has an identical artifact set. [2022/5353/5353.json:61-86](); [2024/5584/5584.json:61-86](); [2024/5600/5600.json:61-82]()

Sources: `2022/5353/5353.json`, `2024/5584/5584.json`, `2024/5600/5600.json`

## How to read the legacy packages

A bulletin ID is the shared identifier joining the yearly catalog, the human-readable Markdown bulletin, and the CSAF advisory. The 2024 catalog lists bulletin IDs with titles, initial and updated publication dates, and CVE links. For example, it lists 5584 with an initial date of 2024-11-26 and an updated date of 2025-02-14, while 5600 has the same initial and updated date, 2024-11-26. [2024/README.md:3-6]()

The package examples also include per-CVE JSON records and `.sha256` sidecars. For 5353, the supplied files include the bulletin Markdown and CSAF JSON, CVE records, and checksum sidecars; for 5584 and 5600, the supplied package listings likewise include README, Markdown, CSAF, CVE, and checksum artifacts. The exact set should be checked per bulletin rather than inferred from the bulletin ID alone. [2022/5353/5353.md:1-18](); [2022/5353/5353.json:1-20](); [2022/5353/5353.md.sha256:1](); [2022/5353/5353.json.sha256:1](); [2022/5353/CVE-2022-28181.json:1-17](); [2024/5584/5584.json:1-20](); [2024/5600/5600.json:1-20]()

| Artifact or index | Role in these examples |
|---|---|
| `2024/README.md` | Year-level catalog: bulletin ID, title, publication dates, and CVE links. [2024/README.md:3-6]() |
| `<id>.md` | Human-readable bulletin; 5353 includes a summary and vulnerability details table. [2022/5353/5353.md:1-20]() |
| `<id>.json` | CSAF advisory with document tracking and product-tree data. [2022/5353/5353.json:1-20](); [2024/5584/5584.json:1-20]() |
| `CVE-*.json` | Per-CVE record; the supplied 5353 record describes affected products and versions. [2022/5353/CVE-2022-28181.json:1-17]() |
| `.sha256` | A file containing a digest associated with an artifact; the supplied 5353 sidecars each contain a digest value. [2022/5353/5353.md.sha256:1](); [2022/5353/5353.json.sha256:1]() |

Sources: `2024/README.md`, `2022/5353/5353.md`, `2022/5353/5353.json`, `2022/5353/CVE-2022-28181.json`, `2022/5353/5353.md.sha256`, `2022/5353/5353.json.sha256`, `2024/5584/5584.json`, `2024/5600/5600.json`

## From published bulletin to code-searchable entities

The repository’s advisory data provides a path from the natural-language product and bulletin name to searchable fields in the CSAF document. In 5353, the title identifies the GPU Display Driver bulletin, `tracking.id` is `5353`, and the product tree contains product IDs and CPEs for product entries such as GeForce and Studio. [2022/5353/5353.json:61-86](); [2022/5353/5353.json:89-114]()

**Diagram: 5353 bulletin concepts mapped to CSAF fields**

Sources: `2022/5353/5353.json`

```mermaid
flowchart LR
    Bulletin["GPU Display Driver bulletin"] --> Title["document.title"]
    Bulletin --> Id["document.tracking.id: 5353"]
    Product["GeForce"] --> ProductName["product_tree product.name"]
    Product --> ProductId["product_id: windowsr510_geforce"]
    Product --> CPE["product_identification_helper.cpe"]
    Studio["Studio"] --> StudioId["product_id: windowsr510_studio"]
    Studio --> StudioCPE["product_identification_helper.cpe"]
```

A per-CVE record expresses affected product/version information separately from the advisory. For CVE-2022-28181, the visible record starts with affected product entries including GeForce and Studio on Windows R510, each with an affected-version statement. This makes the record a second route from an advisory’s CVE reference to product and version data. [2022/5353/CVE-2022-28181.json:1-31]()

**Diagram: CVE and product/version data mapped to record fields**

Sources: `2022/5353/CVE-2022-28181.json`

```mermaid
flowchart LR
    CVE["CVE-2022-28181"] --> Cna["containers.cna"]
    Cna --> Affected["affected[]"]
    Affected --> Product["product: GeForce"]
    Affected --> Platform["platforms: Windows(R510)"]
    Affected --> Version["versions[].version"]
    Version --> Status["versions[].status: affected"]
```

Sources: `2022/5353/5353.json`, `2022/5353/CVE-2022-28181.json`

## Bulletin 5353: 2022 GPU Display Driver

The Markdown bulletin identifies the product and publication date in its heading, then gives a summary and a Details table. The visible table has columns for CVE ID, description, vector, base score, severity, CWE, and impacts; the entries include CVE-2022-28181 through subsequent CVEs in the displayed excerpt. [2022/5353/5353.md:1-20]()

The CSAF document records bulletin ID `5353`, initial release date `2022-05-16`, current release date `2022-05-24`, status `final`, and version `2.0.0`. Its revision history records an initial release and a later update adding version information for R510 Studio and Tesla drivers and vGPU software 14.1. The advisory summary describes the security update as addressing issues that may lead to denial of service, information disclosure, or data tampering. [2022/5353/5353.json:17-21](); [2022/5353/5353.json:61-86]()

The per-CVE record for CVE-2022-28181 lists multiple product/platform combinations and version boundaries. In the visible Windows R510 entries, for example, GeForce is affected before 512.77 and Studio before 512.96. The CSAF product tree supplies product IDs and CPEs, while the CVE record supplies affected-version statements; consumers should treat these as linked but distinct representations. [2022/5353/CVE-2022-28181.json:1-45](); [2022/5353/5353.json:89-114]()

| Representation | Example fields or content |
|---|---|
| Markdown | CVE description, CVSS vector and score, severity, CWE, and impacts. [2022/5353/5353.md:11-20]() |
| CSAF | Advisory identity, release dates, revision history, status, and product tree. [2022/5353/5353.json:61-86](); [2022/5353/5353.json:89-114]() |
| CVE record | Affected product, platform, status, and version statement. [2022/5353/CVE-2022-28181.json:1-17]() |
| Digest sidecar | A digest value stored alongside the Markdown or CSAF artifact. [2022/5353/5353.md.sha256:1](); [2022/5353/5353.json.sha256:1]() |

Sources: `2022/5353/5353.md`, `2022/5353/5353.json`, `2022/5353/CVE-2022-28181.json`, `2022/5353/5353.md.sha256`, `2022/5353/5353.json.sha256`

## Bulletin 5584: UFM products and a later revision

Bulletin 5584 covers NVIDIA UFM Enterprise, UFM Appliance, and UFM CyberAI. Its CSAF summary describes a firmware update, while its notes state that exploitation is through the Ethernet management interface and that LTS22 versions of the UFM products are not affected. The notes also carry product metadata including product team and a `Contains Firmware` value. [2024/5584/5584.json:17-51]()

The advisory separates initial and current release dates: the initial release is 2024-11-26 and the current release is 2025-02-14. Its revision history records version `1.0.0` as the initial release and `1.1.0` as adding updated versions `6.16.0-5` for UFM Enterprise GA. The 2024 catalog reflects that later update date in its `Updated Publication Date` column. [2024/5584/5584.json:61-86](); [2024/README.md:3-6]()

The product tree includes product-name entries such as UFM Enterprise GA and UFM Enterprise LTS23, with product IDs and CPEs. These identifiers allow a consumer to distinguish product variants rather than treating “UFM” as a single undifferentiated product. [2024/5584/5584.json:89-115]()

| Field | 5584 example |
|---|---|
| Bulletin ID | `5584` [2024/5584/5584.json:61-72]() |
| Initial publication | `2024-11-26` [2024/5584/5584.json:71-77]() |
| Current update | `2025-02-14`; version `1.1.0` [2024/5584/5584.json:79-86]() |
| Revision summary | Added updated versions `6.16.0-5` for UFM Enterprise GA. [2024/5584/5584.json:79-83]() |
| Product identifiers | Product IDs and CPEs are present for UFM Enterprise GA and LTS23 entries. [2024/5584/5584.json:89-115]() |
| Catalog pointer | 2024 year catalog lists 5584, its dates, and CVE-2024-0130. [2024/README.md:3-6]() |

Sources: `2024/5584/5584.json`, `2024/README.md`

## Bulletin 5600: Base Command and Bright Cluster Managers

Bulletin 5600 covers NVIDIA Base Command and Bright Cluster Managers. Its CSAF summary says to update the CMdaemon package on the head node and in software images; the bulletin notes add that nodes should be updated by rebooting or resynchronizing them against the software image. [2024/5600/5600.json:17-31]()

The advisory has one initial release on 2024-11-26, with status `final` and version `1.0.0`; no later revision is shown in the supplied tracking history. Its product tree includes NVIDIA Base Command Manager and NVIDIA Bright Cluster Manager product entries, with corresponding product IDs and CPEs. [2024/5600/5600.json:61-82](); [2024/5600/5600.json:84-115]()

The 2024 catalog links bulletin 5600 to CVE-2024-0139 and shows the initial and updated publication dates as the same day. The acknowledgments page associates CVE-2024-0139 with Abian Blome and Jan Kästle of Siemens Energy and links the CVE record, CSAF file, and Markdown bulletin. [2024/README.md:3-6](); [2024/Acknowledgments.md:5-10]()

Sources: `2024/5600/5600.json`, `2024/README.md`, `2024/Acknowledgments.md`

## Comparing the examples: completeness and revision state

The examples demonstrate that legacy packages can still contain structured CSAF data, product identifiers, CVE links, and integrity sidecars. They also show variation in revision history: 5353 has a 2022 update, 5584 has a later 2025 update to a 2024 bulletin, and 5600 shows only its initial release in the visible tracking history. [2022/5353/5353.json:71-86](); [2024/5584/5584.json:71-86](); [2024/5600/5600.json:71-82]()

Completeness should be assessed per package, not assumed from its age or year. The supplied examples show checksum sidecars for 5353 and 5584/5600 CSAF artifacts, while the 2024 year catalog and acknowledgment table provide cross-links for 5584 and 5600. Available file listings also identify README, Markdown, CSAF, CVE, and sidecar files for the named 2024 packages; however, the provided excerpts do not expose every such file’s contents. [2022/5353/5353.md.sha256:1](); [2022/5353/5353.json.sha256:1](); [2024/5584/5584.json.sha256:1](); [2024/5600/5600.json.sha256:1](); [2024/README.md:3-6](); [2024/Acknowledgments.md:7-10]()

| Observation | Evidence in the examples |
|---|---|
| Updated-date changes are cataloged | 5584 has an updated date of 2025-02-14 in the 2024 catalog. [2024/README.md:3-6]() |
| CSAF tracking explains revisions | 5353 and 5584 record revision numbers and summaries. [2022/5353/5353.json:71-86](); [2024/5584/5584.json:71-86]() |
| Product data is represented structurally | 5353, 5584, and 5600 contain product-tree entries with product IDs and CPEs. [2022/5353/5353.json:89-114](); [2024/5584/5584.json:89-115](); [2024/5600/5600.json:84-115]() |
| Year-level navigation connects bulletins to CVEs | The 2024 catalog has CVE links for 5584 and 5600; acknowledgments link 5600’s CVE to its CSAF and Markdown files. [2024/README.md:3-6](); [2024/Acknowledgments.md:7-10]() |
| Sidecars are artifact-specific | The 5353 Markdown and CSAF JSON have separate `.sha256` files. [2022/5353/5353.md.sha256:1](); [2022/5353/5353.json.sha256:1]() |

Sources: `2022/5353/5353.json`, `2022/5353/5353.md.sha256`, `2022/5353/5353.json.sha256`, `2024/5584/5584.json`, `2024/5584/5584.json.sha256`, `2024/5600/5600.json`, `2024/5600/5600.json.sha256`, `2024/README.md`, `2024/Acknowledgments.md`

---

# Page: 2025 Bulletins

# 2025 Bulletins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2025/5661/5661.json](2025/5661/5661.json)
- [2025/5661/5661.json.sha256](2025/5661/5661.json.sha256)
- [2025/5661/5661.md](2025/5661/5661.md)
- [2025/5661/5661.md.sha256](2025/5661/5661.md.sha256)
- [2025/5682/5682.json](2025/5682/5682.json)
- [2025/5682/5682.json.sha256](2025/5682/5682.json.sha256)
- [2025/5682/5682.md](2025/5682/5682.md)
- [2025/5682/5682.md.sha256](2025/5682/5682.md.sha256)
- [2025/5682/CVE-2025-23297.json](2025/5682/CVE-2025-23297.json)
- [2025/5682/CVE-2025-23297.json.sha256](2025/5682/CVE-2025-23297.json.sha256)
- [2025/5682/README.md](2025/5682/README.md)
- [2025/5684/5684.json](2025/5684/5684.json)
- [2025/5684/5684.json.sha256](2025/5684/5684.json.sha256)
- [2025/5684/5684.md](2025/5684/5684.md)
- [2025/5684/5684.md.sha256](2025/5684/5684.md.sha256)
- [2025/5684/CVE-2025-23299.json](2025/5684/CVE-2025-23299.json)
- [2025/5684/CVE-2025-23299.json.sha256](2025/5684/CVE-2025-23299.json.sha256)
- [2025/5684/README.md](2025/5684/README.md)
- [2025/5689/5689.json](2025/5689/5689.json)
- [2025/5689/5689.json.sha256](2025/5689/5689.json.sha256)
- [2025/5689/5689.md](2025/5689/5689.md)
- [2025/5689/5689.md.sha256](2025/5689/5689.md.sha256)
- [2025/5689/CVE-2025-23312.json](2025/5689/CVE-2025-23312.json)
- [2025/5689/CVE-2025-23312.json.sha256](2025/5689/CVE-2025-23312.json.sha256)
- [2025/5689/CVE-2025-23313.json](2025/5689/CVE-2025-23313.json)
- [2025/5689/CVE-2025-23313.json.sha256](2025/5689/CVE-2025-23313.json.sha256)
- [2025/5689/CVE-2025-23314.json](2025/5689/CVE-2025-23314.json)
- [2025/5689/CVE-2025-23314.json.sha256](2025/5689/CVE-2025-23314.json.sha256)
- [2025/5689/CVE-2025-23315.json](2025/5689/CVE-2025-23315.json)
- [2025/5704/5704.json](2025/5704/5704.json)
- [2025/5704/5704.json.sha256](2025/5704/5704.json.sha256)
- [2025/5704/5704.md](2025/5704/5704.md)
- [2025/5704/5704.md.sha256](2025/5704/5704.md.sha256)
- [2025/5708/5708.json](2025/5708/5708.json)
- [2025/5708/5708.json.sha256](2025/5708/5708.json.sha256)
- [2025/5708/5708.md](2025/5708/5708.md)
- [2025/5708/5708.md.sha256](2025/5708/5708.md.sha256)
- [2025/5708/CVE-2025-23356.json](2025/5708/CVE-2025-23356.json)
- [2025/5708/CVE-2025-23356.json.sha256](2025/5708/CVE-2025-23356.json.sha256)
- [2025/5712/5712.json](2025/5712/5712.json)
- [2025/5712/5712.json.sha256](2025/5712/5712.json.sha256)
- [2025/5712/5712.md](2025/5712/5712.md)
- [2025/5712/5712.md.sha256](2025/5712/5712.md.sha256)
- [2025/5712/CVE-2026-24149.json](2025/5712/CVE-2026-24149.json)
- [2025/5712/CVE-2026-24149.json.sha256](2025/5712/CVE-2026-24149.json.sha256)
- [2025/5712/README.md](2025/5712/README.md)
- [2025/5716/5716.json](2025/5716/5716.json)
- [2025/5716/5716.json.sha256](2025/5716/5716.json.sha256)
- [2025/5716/5716.md](2025/5716/5716.md)
- [2025/5716/5716.md.sha256](2025/5716/5716.md.sha256)
- [2025/5716/README.md](2025/5716/README.md)
- [2025/5717/5717.json](2025/5717/5717.json)
- [2025/5717/5717.json.sha256](2025/5717/5717.json.sha256)
- [2025/5717/5717.md](2025/5717/5717.md)
- [2025/5717/5717.md.sha256](2025/5717/5717.md.sha256)
- [2025/5717/CVE-2025-23358.json](2025/5717/CVE-2025-23358.json)
- [2025/5717/CVE-2025-23358.json.sha256](2025/5717/CVE-2025-23358.json.sha256)
- [2025/5717/README.md](2025/5717/README.md)
- [2025/5719/5719.json](2025/5719/5719.json)
- [2025/5719/5719.json.sha256](2025/5719/5719.json.sha256)
- [2025/5719/5719.md](2025/5719/5719.md)
- [2025/5719/5719.md.sha256](2025/5719/5719.md.sha256)
- [2025/5725/5725.json](2025/5725/5725.json)
- [2025/5725/5725.json.sha256](2025/5725/5725.json.sha256)
- [2025/5725/5725.md](2025/5725/5725.md)
- [2025/5725/5725.md.sha256](2025/5725/5725.md.sha256)
- [2025/5725/CVE-2025-33183.json](2025/5725/CVE-2025-33183.json)
- [2025/5725/CVE-2025-33183.json.sha256](2025/5725/CVE-2025-33183.json.sha256)
- [2025/5725/CVE-2025-33184.json](2025/5725/CVE-2025-33184.json)
- [2025/5725/CVE-2025-33184.json.sha256](2025/5725/CVE-2025-33184.json.sha256)
- [2025/5725/README.md](2025/5725/README.md)
- [2025/5730/5730.json](2025/5730/5730.json)
- [2025/5730/5730.json.sha256](2025/5730/5730.json.sha256)
- [2025/5730/5730.md](2025/5730/5730.md)
- [2025/5730/5730.md.sha256](2025/5730/5730.md.sha256)
- [2025/5730/CVE-2025-33208.json](2025/5730/CVE-2025-33208.json)
- [2025/5730/CVE-2025-33208.json.sha256](2025/5730/CVE-2025-33208.json.sha256)
- [2025/5730/README.md](2025/5730/README.md)
- [2025/5734/5734.json](2025/5734/5734.json)
- [2025/5734/5734.json.sha256](2025/5734/5734.json.sha256)
- [2025/5734/5734.md](2025/5734/5734.md)
- [2025/5734/5734.md.sha256](2025/5734/5734.md.sha256)
- [2025/5739/5739.json](2025/5739/5739.json)
- [2025/5739/5739.json.sha256](2025/5739/5739.json.sha256)
- [2025/5739/5739.md](2025/5739/5739.md)
- [2025/5739/5739.md.sha256](2025/5739/5739.md.sha256)
- [2025/5739/CVE-2025-33213.json](2025/5739/CVE-2025-33213.json)
- [2025/5739/CVE-2025-33213.json.sha256](2025/5739/CVE-2025-33213.json.sha256)
- [2025/5739/CVE-2025-33214.json](2025/5739/CVE-2025-33214.json)
- [2025/5739/CVE-2025-33214.json.sha256](2025/5739/CVE-2025-33214.json.sha256)
- [2025/5739/README.md](2025/5739/README.md)
- [2025/5749/5749.json](2025/5749/5749.json)
- [2025/5749/5749.json.sha256](2025/5749/5749.json.sha256)
- [2025/5749/5749.md](2025/5749/5749.md)
- [2025/5749/5749.md.sha256](2025/5749/5749.md.sha256)
- [2025/5749/CVE-2025-33222.json](2025/5749/CVE-2025-33222.json)
- [2025/5749/CVE-2025-33222.json.sha256](2025/5749/CVE-2025-33222.json.sha256)
- [2025/5749/CVE-2025-33223.json](2025/5749/CVE-2025-33223.json)
- [2025/5749/CVE-2025-33223.json.sha256](2025/5749/CVE-2025-33223.json.sha256)
- [2025/5749/CVE-2025-33224.json](2025/5749/CVE-2025-33224.json)
- [2025/5749/CVE-2025-33224.json.sha256](2025/5749/CVE-2025-33224.json.sha256)
- [2025/5749/README.md](2025/5749/README.md)
- [2025/Acknowledgments.md](2025/Acknowledgments.md)
- [2025/README.md](2025/README.md)

</details>



## Purpose and scope

This page surveys selected 2025 bulletin packages: Megatron-LM bulletin 5712, NeMo Framework bulletin 5689, Isaac Launchable bulletin 5749, Merlin bulletin 5739, Isaac-GR00T bulletin 5725, Networking Bluefield and ConnectX bulletin 5684, and Isaac Sim Framework bulletin 5708. It focuses on what the provided repository artifacts establish: publication dates, CVE associations, advisory metadata, product/version descriptions, and the relationship between Markdown, CSAF, and CVE Record artifacts. The available material does not include application source code or processing functions, so this page describes the advisory data flow rather than implementation behavior in executable code. [2025/README.md:1-35]()

Sources: [2025/README.md:1-35]()

## 2025 catalog and representative packages

The 2025 catalog is a year-level Markdown table with bulletin ID, title, initial publication date, updated publication date, and links to associated CVE records. Among the selected packages, the catalog shows publication dates spanning August through December 2025. It also identifies bulletin 5712 as an amended advisory: first published on 2025-11-11 and updated on 2026-02-03, with both a 2025 CVE and a 2026 CVE linked from the 2025 catalog. [2025/README.md:3-5]()[2025/README.md:9-18]()[2025/README.md:22-23]()

| Bulletin | Product/title | Catalog dates | CVEs shown in the catalog |
|---|---|---|---|
| 5712 | NVIDIA Megatron LM | Initial: 2025-11-11; updated: 2026-02-03 | CVE-2025-23357, CVE-2026-24149 |
| 5689 | NVIDIA NeMo Framework | Listed as August 2025 in its CSAF title; the supplied catalog excerpt does not include its row | — |
| 5749 | NVIDIA Isaac Launchable | 2025-12-23 / 2025-12-23 | CVE-2025-33222, CVE-2025-33223, CVE-2025-33224 |
| 5739 | NVIDIA Merlin | 2025-12-09 / 2025-12-09 | CVE-2025-33214, CVE-2025-33213 |
| 5725 | NVIDIA Isaac-GR00T | 2025-11-18 / 2025-11-18 | CVE-2025-33183, CVE-2025-33184 |
| 5684 | NVIDIA Networking Bluefield and ConnectX | 2025-10-21 / 2025-10-21 | CVE-2025-23299 |
| 5708 | NVIDIA Isaac Sim Framework | 2025-10-14 / 2025-10-14 | CVE-2025-23356 |

The table’s 5712 dates and CVEs come from its catalog row; its amended date is later than the initial publication date, and its linked CVE list includes CVE-2026-24149. [2025/README.md:16-16]() The 5749, 5739, 5725, 5684, and 5708 rows provide their titles, dates, and CVE associations. [2025/README.md:9-9]()[2025/README.md:15-15]()[2025/README.md:22-23]() Bulletin 5689’s CSAF metadata identifies it as “Security Bulletin: NVIDIA NeMo Framework - August 2025,” with initial and current release dates of 2025-08-26. [2025/5689/5689.json:66-86]()

Sources: [2025/README.md:3-35]()[2025/5689/5689.json:66-86]()

### Bulletin-package relationships

A bulletin ID serves as the shared identifier across the year catalog and the individual bulletin package. In the supplied examples, bulletin 5708’s CSAF tracking ID is `5708`; its product tree names the Isaac Lab component of NVIDIA Isaac Sim, and the record’s vulnerability is CVE-2025-23356. [2025/5708/5708.json:71-92]()[2025/5708/5708.json:94-109]()[2025/5708/CVE-2025-23356.json:103-112]() The Markdown bulletin presents the same CVE, affected product, version boundary, and update version in human-readable tables. [2025/5708/5708.md:11-18]()[2025/5708/5708.md:21-29]()

**Diagram: From product bulletin to advisory artifacts**

```mermaid
flowchart LR
    Catalog["2025/README.md bulletin 5708"] -->|"ID 5708"| CSAF["2025/5708/5708.json document.tracking"]
    Catalog -->|"Markdown link"| MD["2025/5708/5708.md"]
    CSAF -->|"product_tree and vulnerability associations"| Product["Isaac Lab component of NVIDIA Isaac Sim"]
    CSAF -->|"CVE identifier"| CVE["2025/5708/CVE-2025-23356.json"]
    MD -->|"CVE and update table"| CVE
    MD -->|"integrity sidecar exists"| MDSHA["2025/5708/5708.md.sha256"]
    CSAF -->|"integrity sidecar exists"| JSONSHA["2025/5708/5708.json.sha256"]
```

Sources: [2025/README.md:22-23]()[2025/5708/5708.json:71-92]()[2025/5708/5708.json:94-109]()[2025/5708/5708.md:11-29]()[2025/5708/5708.md.sha256:1-1]()[2025/5708/5708.json.sha256:1-1]()

## Representative bulletin details

### 5712 — Megatron-LM, later amended with a new CVE

The catalog lists bulletin 5712 as “Security Bulletin: NVIDIA Megatron LM - November 2025,” initially published on 2025-11-11 and updated on 2026-02-03. Its catalog row associates CVE-2025-23357 and CVE-2026-24149 with the bulletin. This is an example of a bulletin listed in the 2025 archive whose current package includes a CVE assigned in 2026. [2025/README.md:16-16]()

The supplied file listing confirms that the 5712 package includes `5712.md`, `5712.json`, a package `README.md`, checksum sidecars for the Markdown and CSAF JSON, and `CVE-2026-24149.json` with its checksum sidecar. The contents of those files are not included here, so no further claims about the advisory’s vulnerability details or revision history are made. [2025/README.md:16-16]()

Sources: [2025/README.md:16-16]()

### 5689 — NeMo Framework

The 5689 CSAF advisory identifies NeMo Framework as the product and records bulletin ID `5689`, status `final`, version `1.0.0`, and a 2025-08-26 initial and current release date. The advisory’s summary directs readers to obtain the latest NeMo Framework from NVIDIA’s GitHub releases and PyPI. Its product tree includes a product ID for NVIDIA NeMo Framework and a version entry named `2.4.0`; it also represents the affected range as versions prior to 2.4.0. [2025/5689/5689.json:39-51]()[2025/5689/5689.json:66-87]()[2025/5689/5689.json:89-129]()

The supplied CVE Record for CVE-2025-23314 describes a vulnerability in the NLP component involving code injection from malicious data. It lists Windows, Linux, and macOS, identifies all versions prior to 2.4.0 as affected, and records CVSS v3.1 score 7.8, severity HIGH, vector `CVSS:3.1/AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H`, and CWE-94. [2025/5689/CVE-2025-23314.json:4-18]()[2025/5689/CVE-2025-23314.json:20-30]()[2025/5689/CVE-2025-23314.json:43-77]()

The 5689 directory listing also identifies CVE records for CVE-2025-23312, CVE-2025-23313, CVE-2025-23314, and CVE-2025-23315, along with SHA-256 sidecars for some package artifacts. Only the contents of the CVE-2025-23314 record are provided, so the other records’ details are not summarized here. [2025/5689/CVE-2025-23314.json:103-113]()

Sources: [2025/5689/5689.json:39-51]()[2025/5689/5689.json:66-87]()[2025/5689/5689.json:89-129]()[2025/5689/CVE-2025-23314.json:4-18]()[2025/5689/CVE-2025-23314.json:20-30]()[2025/5689/CVE-2025-23314.json:43-77]()

### 5749 — Isaac Launchable

The catalog identifies bulletin 5749 as the December 2025 NVIDIA Isaac Launchable advisory, published and updated on 2025-12-23. It associates three CVEs with the bulletin: CVE-2025-33222, CVE-2025-33223, and CVE-2025-33224. [2025/README.md:5-5]() The acknowledgments index also associates all three CVEs with bulletin 5749 and links each to the bulletin’s CSAF JSON and Markdown files. [2025/Acknowledgments.md:28-30]()

The supplied package listing shows `5749.md`, `5749.json`, a package `README.md`, and CVE JSON files and SHA-256 sidecars for the three CVEs. The file contents are not included, so this page does not infer affected versions, scores, or vulnerability descriptions from filenames alone. [2025/README.md:5-5]()

Sources: [2025/README.md:5-5]()[2025/Acknowledgments.md:28-30]()

### 5739 — Merlin

The catalog lists bulletin 5739 as the December 2025 NVIDIA Merlin advisory, published and updated on 2025-12-09, with CVE-2025-33214 and CVE-2025-33213. [2025/README.md:9-9]() The 2025 acknowledgments page credits `blazingwind` for CVE-2025-33214 and lists CVE-2025-33213 under the same bulletin, with links to the corresponding CSAF and Markdown files. [2025/Acknowledgments.md:18-19]()

The supplied package listing includes `5739.json` and a checksum sidecar for `5739.md`. Since the advisory contents and checksum value are not shown, no additional product, severity, or revision details are asserted. [2025/README.md:9-9]()

Sources: [2025/README.md:9-9]()[2025/Acknowledgments.md:18-19]()

### 5725 — Isaac-GR00T

The catalog lists bulletin 5725 as the November 2025 NVIDIA Isaac-GR00T advisory, published and updated on 2025-11-18, and associates CVE-2025-33183 and CVE-2025-33184 with it. [2025/README.md:15-15]() The supplied material does not include the bulletin’s detailed Markdown or JSON, so affected versions, severity, and remediation information cannot be established from the available lines.

Sources: [2025/README.md:15-15]()

### 5684 — Networking Bluefield and ConnectX

The catalog lists bulletin 5684 as the October 2025 NVIDIA Networking Bluefield and ConnectX advisory, published and updated on 2025-10-21, and associates CVE-2025-23299 with it. [2025/README.md:22-22]() Detailed advisory content is not supplied, so this summary is limited to the catalog’s product title, dates, and CVE association.

Sources: [2025/README.md:22-22]()

### 5708 — Isaac Sim Framework and Isaac Lab

The 5708 Markdown bulletin describes an update for the Isaac Lab component of the NVIDIA Isaac Sim framework. Its details table identifies CVE-2025-23356 as a vulnerability in SB3 configuration parsing and states potential impacts including code execution, denial of service, privilege escalation, information disclosure, and data tampering. The bulletin assigns CVSS v3.1 score 8.4, severity HIGH, and CWE-306. [2025/5708/5708.md:1-5]()[2025/5708/5708.md:11-19]()

The security-update table lists the affected product as the Isaac Lab component of NVIDIA Isaac Sim, the affected range as all versions prior to v2.2.1, and the updated version as Isaac Sim v2.2.1. The bulletin’s acknowledgments credit kikayli (Zhuque Lab, Tencent). [2025/5708/5708.md:21-29]()[2025/5708/5708.md:36-38]()

The CSAF advisory records `csaf_version` 2.0, aggregate severity HIGH, TLP label WHITE, advisory status `final`, and tracking version `1.0.0`. Its product tree identifies the Isaac Lab component and represents product identity using a product ID and CPE; the shown version entries include the pre-v2.2.1 affected range and the fixed-version entry. [2025/5708/5708.json:2-15]()[2025/5708/5708.json:71-92]()[2025/5708/5708.json:94-132]()

The CVE Record uses `dataType` `CVE_RECORD` and `dataVersion` `5.1`. It records an affected version range, the CVSS v3.1 vector and score, CWE-306, impact descriptions, and references. These fields provide a machine-readable counterpart to the bulletin’s prose and tables. [2025/5708/CVE-2025-23356.json:4-18]()[2025/5708/CVE-2025-23356.json:33-78]()[2025/5708/CVE-2025-23356.json:84-93]()[2025/5708/CVE-2025-23356.json:103-113]()

Sources: [2025/5708/5708.md:1-5]()[2025/5708/5708.md:11-19]()[2025/5708/5708.md:21-29]()[2025/5708/5708.md:36-38]()[2025/5708/5708.json:2-15]()[2025/5708/5708.json:71-92]()[2025/5708/5708.json:94-132]()[2025/5708/CVE-2025-23356.json:4-18]()[2025/5708/CVE-2025-23356.json:33-78]()[2025/5708/CVE-2025-23356.json:84-93]()[2025/5708/CVE-2025-23356.json:103-113]()

## Data flow across representations

The 5708 package illustrates how one advisory is represented in parallel. The Markdown file communicates vulnerability details and the update version; CSAF supplies document tracking, product-tree, and advisory metadata; the CVE Record supplies affected-product, impact, metric, and problem-type fields. The 2025 catalog connects the bulletin ID to the Markdown file and CVE record, while SHA-256 sidecars are present for the Markdown and CSAF JSON files. [2025/README.md:22-23]()[2025/5708/5708.md:11-29]()[2025/5708/5708.json:71-109]()[2025/5708/5708.json:94-132]()[2025/5708/CVE-2025-23356.json:4-18]()[2025/5708/CVE-2025-23356.json:43-78]()[2025/5708/5708.md.sha256:1-1]()[2025/5708/5708.json.sha256:1-1]()

**Diagram: Advisory terminology mapped to artifact fields**

```mermaid
flowchart TD
    ProductName["Product named in bulletin: Isaac Lab component of NVIDIA Isaac Sim"] -->|"CSAF product_tree.branches"| ProductID["product_id: all_isaac_lab_component_of_nvidia_isaac_sim"]
    ProductID --> CPE["product_identification_helper.cpe"]
    AffectedRange["Affected versions: all versions prior to v2.2.1"] -->|"CSAF product version"| CSAFAffected["product_tree product_id ending all_versions_prior_to_v2_2_1"]
    AffectedRange -->|"CVE Record affected.versions"| CVEAffected["CVE-2025-23356.json"]
    FixedVersion["Updated version: Isaac Sim v2.2.1"] -->|"Markdown Security Updates table"| BulletinMD["5708.md"]
    Vulnerability["SB3 configuration parsing; CWE-306"] -->|"Markdown Details table"| BulletinMD
    Vulnerability -->|"CVE Record problemTypes"| ProblemTypes["CVE-2025-23356.json"]
    Score["CVSS 8.4 HIGH"] -->|"CVSS v3.1 vector"| Metrics["CVE-2025-23356.json metrics"]
    Score -->|"aggregate severity"| Advisory["5708.json document"]
```

Sources: [2025/5708/5708.md:11-29]()[2025/5708/5708.json:2-8]()[2025/5708/5708.json:94-132]()[2025/5708/CVE-2025-23356.json:4-18]()[2025/5708/CVE-2025-23356.json:43-78]()

## Revisions, acknowledgments, and integrity

Bulletin 5712 demonstrates why consumers should not assume that a bulletin’s initial publication date is its current update date: its catalog row records a 2025-11-11 initial date and a 2026-02-03 updated date, and includes CVE-2026-24149 alongside CVE-2025-23357. [2025/README.md:16-16]() The supplied acknowledgments index independently associates CVE-2026-24149 with bulletin 5712 and names Michael DePlante (@izobashi) of Trend Zero Day Initiative. [2025/Acknowledgments.md:65-65]()

For bulletin 5708, the CSAF tracking metadata records an initial release date and current release date of 2025-10-14, status `final`, version `1.0.0`, and a revision-history entry describing the initial release. The Markdown bulletin also includes a revision-history table with the same revision number and date. [2025/5708/5708.json:72-92]()[2025/5708/5708.md:51-55]()

The 5708 package contains `.sha256` sidecars for its Markdown bulletin, CSAF JSON, and CVE Record. The provided sidecars contain digest strings, but no verification command or validation procedure is included in the supplied material. [2025/5708/5708.md.sha256:1-1]()[2025/5708/5708.json.sha256:1-1]()[2025/5708/CVE-2025-23356.json.sha256:1-1]()

Sources: [2025/README.md:16-16]()[2025/Acknowledgments.md:65-65]()[2025/5708/5708.json:72-92]()[2025/5708/5708.md:51-55]()[2025/5708/5708.md.sha256:1-1]()[2025/5708/5708.json.sha256:1-1]()[2025/5708/CVE-2025-23356.json.sha256:1-1]()

## Limits of this survey

The supplied catalog excerpt ends at line 35 and does not expose every 2025 bulletin row. For bulletins whose detailed files were not provided, this page reports only the catalog and acknowledgment information visible in the supplied material. In particular, it does not infer CVE descriptions, scores, affected versions, or fixes for 5712, 5725, 5684, 5739, or 5749 from filenames alone. [2025/README.md:1-35]()[2025/Acknowledgments.md:18-30]()

Sources: [2025/README.md:1-35]()[2025/Acknowledgments.md:18-30]()

---

# Page: 2026 Bulletins

# 2026 Bulletins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5747/5747.json](2026/5747/5747.json)
- [2026/5747/5747.json.sha256](2026/5747/5747.json.sha256)
- [2026/5747/5747.md](2026/5747/5747.md)
- [2026/5747/5747.md.sha256](2026/5747/5747.md.sha256)
- [2026/5747/CVE-2025-33217.json](2026/5747/CVE-2025-33217.json)
- [2026/5747/CVE-2025-33217.json.sha256](2026/5747/CVE-2025-33217.json.sha256)
- [2026/5747/CVE-2025-33218.json](2026/5747/CVE-2025-33218.json)
- [2026/5747/CVE-2025-33218.json.sha256](2026/5747/CVE-2025-33218.json.sha256)
- [2026/5747/CVE-2025-33219.json](2026/5747/CVE-2025-33219.json)
- [2026/5747/CVE-2025-33219.json.sha256](2026/5747/CVE-2025-33219.json.sha256)
- [2026/5747/CVE-2025-33220.json](2026/5747/CVE-2025-33220.json)
- [2026/5764/5764.json](2026/5764/5764.json)
- [2026/5764/5764.json.sha256](2026/5764/5764.json.sha256)
- [2026/5764/5764.md](2026/5764/5764.md)
- [2026/5764/5764.md.sha256](2026/5764/5764.md.sha256)
- [2026/5764/CVE-2025-33234.json](2026/5764/CVE-2025-33234.json)
- [2026/5764/CVE-2025-33234.json.sha256](2026/5764/CVE-2025-33234.json.sha256)
- [2026/5764/README.md](2026/5764/README.md)
- [2026/5800/5800.json](2026/5800/5800.json)
- [2026/5800/5800.json.sha256](2026/5800/5800.json.sha256)
- [2026/5800/5800.md](2026/5800/5800.md)
- [2026/5800/5800.md.sha256](2026/5800/5800.md.sha256)
- [2026/5800/CVE-2026-24157.json](2026/5800/CVE-2026-24157.json)
- [2026/5800/CVE-2026-24157.json.sha256](2026/5800/CVE-2026-24157.json.sha256)
- [2026/5800/CVE-2026-24159.json](2026/5800/CVE-2026-24159.json)
- [2026/5800/CVE-2026-24159.json.sha256](2026/5800/CVE-2026-24159.json.sha256)
- [2026/5808/5808.json](2026/5808/5808.json)
- [2026/5808/5808.json.sha256](2026/5808/5808.json.sha256)
- [2026/5808/5808.md](2026/5808/5808.md)
- [2026/5808/5808.md.sha256](2026/5808/5808.md.sha256)
- [2026/5808/CVE-2026-24164.json](2026/5808/CVE-2026-24164.json)
- [2026/5808/CVE-2026-24164.json.sha256](2026/5808/CVE-2026-24164.json.sha256)
- [2026/5808/CVE-2026-24165.json](2026/5808/CVE-2026-24165.json)
- [2026/5808/CVE-2026-24165.json.sha256](2026/5808/CVE-2026-24165.json.sha256)
- [2026/5811/5811.json](2026/5811/5811.json)
- [2026/5811/5811.json.sha256](2026/5811/5811.json.sha256)
- [2026/5811/5811.md](2026/5811/5811.md)
- [2026/5811/5811.md.sha256](2026/5811/5811.md.sha256)
- [2026/5811/CVE-2026-24156.json](2026/5811/CVE-2026-24156.json)
- [2026/5811/CVE-2026-24156.json.sha256](2026/5811/CVE-2026-24156.json.sha256)
- [2026/5811/README.md](2026/5811/README.md)
- [2026/5814/5814.json](2026/5814/5814.json)
- [2026/5814/5814.json.sha256](2026/5814/5814.json.sha256)
- [2026/5814/5814.md](2026/5814/5814.md)
- [2026/5814/5814.md.sha256](2026/5814/5814.md.sha256)
- [2026/5814/CVE-2026-24180.json](2026/5814/CVE-2026-24180.json)
- [2026/5814/CVE-2026-24180.json.sha256](2026/5814/CVE-2026-24180.json.sha256)
- [2026/5814/CVE-2026-24181.json](2026/5814/CVE-2026-24181.json)
- [2026/5814/CVE-2026-24181.json.sha256](2026/5814/CVE-2026-24181.json.sha256)
- [2026/5814/README.md](2026/5814/README.md)
- [2026/5816/5816.json](2026/5816/5816.json)
- [2026/5816/5816.json.sha256](2026/5816/5816.json.sha256)
- [2026/5816/5816.md](2026/5816/5816.md)
- [2026/5816/5816.md.sha256](2026/5816/5816.md.sha256)
- [2026/5818/5818.json](2026/5818/5818.json)
- [2026/5818/5818.json.sha256](2026/5818/5818.json.sha256)
- [2026/5818/5818.md](2026/5818/5818.md)
- [2026/5818/5818.md.sha256](2026/5818/5818.md.sha256)
- [2026/5818/CVE-2026-24176.json](2026/5818/CVE-2026-24176.json)
- [2026/5818/CVE-2026-24176.json.sha256](2026/5818/CVE-2026-24176.json.sha256)
- [2026/5818/CVE-2026-24177.json](2026/5818/CVE-2026-24177.json)
- [2026/5818/CVE-2026-24177.json.sha256](2026/5818/CVE-2026-24177.json.sha256)
- [2026/5818/README.md](2026/5818/README.md)
- [2026/5820/5820.json](2026/5820/5820.json)
- [2026/5820/5820.json.sha256](2026/5820/5820.json.sha256)
- [2026/5831/5831.json](2026/5831/5831.json)
- [2026/5831/5831.json.sha256](2026/5831/5831.json.sha256)
- [2026/5831/5831.md](2026/5831/5831.md)
- [2026/5839/5839.json](2026/5839/5839.json)
- [2026/5839/5839.json.sha256](2026/5839/5839.json.sha256)
- [2026/5839/5839.md](2026/5839/5839.md)
- [2026/5839/5839.md.sha256](2026/5839/5839.md.sha256)
- [2026/5839/CVE-2026-24155.json](2026/5839/CVE-2026-24155.json)
- [2026/5839/CVE-2026-24155.json.sha256](2026/5839/CVE-2026-24155.json.sha256)
- [2026/5839/CVE-2026-24228.json](2026/5839/CVE-2026-24228.json)
- [2026/5839/CVE-2026-24228.json.sha256](2026/5839/CVE-2026-24228.json.sha256)
- [2026/5839/CVE-2026-24252.json](2026/5839/CVE-2026-24252.json)
- [2026/5839/CVE-2026-24252.json.sha256](2026/5839/CVE-2026-24252.json.sha256)
- [2026/5839/README.md](2026/5839/README.md)
- [2026/5847/5847.json](2026/5847/5847.json)
- [2026/5847/5847.json.sha256](2026/5847/5847.json.sha256)
- [2026/5847/5847.md](2026/5847/5847.md)
- [2026/5847/5847.md.sha256](2026/5847/5847.md.sha256)
- [2026/5847/CVE-2025-33207.json](2026/5847/CVE-2025-33207.json)
- [2026/5847/CVE-2025-33207.json.sha256](2026/5847/CVE-2025-33207.json.sha256)
- [2026/5847/README.md](2026/5847/README.md)
- [2026/5848/5848.json](2026/5848/5848.json)
- [2026/5848/5848.json.sha256](2026/5848/5848.json.sha256)
- [2026/5848/5848.md](2026/5848/5848.md)
- [2026/5848/5848.md.sha256](2026/5848/5848.md.sha256)
- [2026/5848/README.md](2026/5848/README.md)
- [2026/5851/5851.json](2026/5851/5851.json)
- [2026/5851/5851.json.sha256](2026/5851/5851.json.sha256)
- [2026/5851/5851.md](2026/5851/5851.md)
- [2026/5851/5851.md.sha256](2026/5851/5851.md.sha256)
- [2026/5851/CVE-2026-24221.json](2026/5851/CVE-2026-24221.json)
- [2026/5851/CVE-2026-24221.json.sha256](2026/5851/CVE-2026-24221.json.sha256)
- [2026/5851/CVE-2026-24237.json](2026/5851/CVE-2026-24237.json)
- [2026/5851/CVE-2026-24237.json.sha256](2026/5851/CVE-2026-24237.json.sha256)
- [2026/5851/README.md](2026/5851/README.md)
- [2026/5867/5867.json](2026/5867/5867.json)
- [2026/5867/5867.json.sha256](2026/5867/5867.json.sha256)
- [2026/5867/5867.md](2026/5867/5867.md)
- [2026/5867/5867.md.sha256](2026/5867/5867.md.sha256)
- [2026/5875/5875.json](2026/5875/5875.json)
- [2026/5875/5875.json.sha256](2026/5875/5875.json.sha256)
- [2026/5875/5875.md](2026/5875/5875.md)
- [2026/5875/5875.md.sha256](2026/5875/5875.md.sha256)
- [2026/5875/CVE-2026-16497.json](2026/5875/CVE-2026-16497.json)
- [2026/5875/CVE-2026-16497.json.sha256](2026/5875/CVE-2026-16497.json.sha256)
- [2026/5875/CVE-2026-47625.json](2026/5875/CVE-2026-47625.json)
- [2026/5875/CVE-2026-47625.json.sha256](2026/5875/CVE-2026-47625.json.sha256)
- [2026/5875/README.md](2026/5875/README.md)
- [2026/5886/5886.json](2026/5886/5886.json)
- [2026/5886/5886.json.sha256](2026/5886/5886.json.sha256)
- [2026/5886/5886.md](2026/5886/5886.md)
- [2026/5886/5886.md.sha256](2026/5886/5886.md.sha256)
- [2026/Acknowledgments.md](2026/Acknowledgments.md)
- [2026/CVE_index.csv](2026/CVE_index.csv)
- [2026/CVE_index.html](2026/CVE_index.html)
- [2026/CVE_index.md](2026/CVE_index.md)
- [2026/README.md](2026/README.md)

</details>



## Purpose and scope

This page surveys the 2026 bulletin archive at a high level: how its numbered advisories span product areas, and where to go for deeper coverage. It is a parent page; consult the linked child pages for bulletin-level details. The year catalog lists bulletin IDs, titles, publication dates, and CVE references. [2026/README.md:1-13]()

Sources: [2026/README.md:1-13]()

## 2026 archive at a glance

The 2026 catalog includes advisories across AI/ML software, infrastructure, platform products, and GPU display drivers. IDs are bulletin identifiers: for example, the catalog links bulletin `5914` to its Markdown advisory and identifies it as the Model Optimizer bulletin. [2026/README.md:3-13]()

The year catalog also shows that a bulletin may cover one CVE or several. For example, `5921` lists two CVEs, while `5929` lists a multi-CVE bundle. The year’s CVE index provides a complementary, product/version-oriented view of published CVEs. [2026/README.md:5-13]()

Sources: [2026/README.md:3-13](), [2026/CVE_index.md:1-5]()

### Bulletin areas and code-entity pointers

The following overview connects product names used in the advisories to their bulletin IDs and archive paths. For details, see [AI/ML Software Bulletins](#4.3.2), [Networking, DCGM and Platform Bulletins](#4.3.3), and [Latest Bulletins (5914-5929)](#4.3.4). The catalog identifies the AI/ML bulletin titles and IDs shown below. [2026/README.md:5-13]()

**Diagram: Product areas to bulletin archive entities**

```mermaid
flowchart LR
    AI["AI/ML software"] --> M["Model Optimizer"]
    M --> B5914["5914"]
    AI --> T["TensorRT"]
    T --> B5921["5921"]
    AI --> N["NeMo Export-Deploy"]
    N --> B5920["5920"]
    AI --> C["CUDA Toolkit"]
    C --> B5910["5910"]
    AI --> A["NeMo Agent Toolkit"]
    A --> B5912["5912"]
    B5914 --> P5914["5914/5914.md"]
    B5921 --> P5921["5921/5921.md"]
    B5920 --> P5920["5920/5920.md"]
    B5910 --> P5910["5910/5910.md"]
    B5912 --> P5912["5912/5912.md"]
```

Sources: [2026/README.md:5-13]()

### Bulletin artifacts and product identifiers

Bulletin directories contain artifacts that support different ways of reading an advisory. For example, `5886` has a Markdown bulletin, a CSAF 2.0 JSON advisory, and SHA-256 sidecars for those files. Its CSAF `product_tree` identifies `NVIDIA DeepStream` and product IDs such as `all_nvidia_deepstream_9_1_0`. [2026/5886/5886.md:1-5](), [2026/5886/5886.json:7-13](), [2026/5886/5886.json:89-130](), [2026/5886/5886.md.sha256:1-1](), [2026/5886/5886.json.sha256:1-1]()

**Diagram: DeepStream advisory name to CSAF product entities**

```mermaid
flowchart LR
    N["NVIDIA DeepStream"] --> ID["all_nvidia_deepstream"]
    N --> A["All"]
    A --> V["9.1.0"]
    V --> PID["all_nvidia_deepstream_9_1_0"]
    PID --> CPE["cpe:2.3:a:nvidia:nvidia_deepstream:9_1_0"]
    N --> MD["5886/5886.md"]
    N --> CSAF["5886/5886.json"]
    MD --> SUM["Update to 9.1.0 or later"]
    CSAF --> TREE["product_tree"]
```

Sources: [2026/5886/5886.md:1-5](), [2026/5886/5886.json:89-130]()

## Child pages

| Child page | Coverage |
|---|---|
| [GPU Display Driver Bulletin 5861](#4.3.1) | Largest bulletin package; multi-branch product tree, CVEs, revision history, and score corrections. |
| [AI/ML Software Bulletins](#4.3.2) | Advisories for AI stack products, including Megatron Bridge, NeMo, TensorRT, Model-Optimizer, DeepStream, and CUDA/nvJPEG. |
| [Networking, DCGM and Platform Bulletins](#4.3.3) | Infrastructure advisories, including Bluefield/VIRTIO-Net, DCGM Exporter, and related packages. |
| [Latest Bulletins (5914-5929)](#4.3.4) | Recent bulletin packages, including the multi-CVE `5929` bundle. |

The year catalog provides direct links for several recent advisories, including `5914`, `5921`, `5920`, `5910`, and `5912`. The acknowledgments catalog also links CVEs and bulletin files for `5861`, providing an additional entry point to that advisory. [2026/README.md:5-13](), [2026/Acknowledgments.md:10-14]()

Sources: [2026/README.md:5-13](), [2026/Acknowledgments.md:10-14]()

## Catalog and index navigation

Use `2026/README.md` to browse by bulletin ID, title, initial and updated publication dates, and CVE links. Use `CVE_index.md`, `CVE_index.csv`, or `CVE_index.html` to browse by CVE and affected product/version. The index can repeat a CVE across product/version rows; for example, the CSV lists `CVE-2025-23350` separately for BlueField and ConnectX variants. [2026/README.md:3-13](), [2026/CVE_index.md:1-5](), [2026/CVE_index.csv:1-9]()

The HTML index includes per-column filter inputs and sortable headers, while the CSV uses semicolons as field delimiters. [2026/CVE_index.html:17-23](), [2026/CVE_index.html:29-41](), [2026/CVE_index.csv:1-4]()

Sources: [2026/README.md:3-13](), [2026/CVE_index.md:1-5](), [2026/CVE_index.csv:1-9](), [2026/CVE_index.html:17-41]()

---

# Page: GPU Display Driver Bulletin 5861

# GPU Display Driver Bulletin 5861

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5861/5861.json](2026/5861/5861.json)
- [2026/5861/5861.json.sha256](2026/5861/5861.json.sha256)
- [2026/5861/5861.md](2026/5861/5861.md)
- [2026/5861/5861.md.sha256](2026/5861/5861.md.sha256)

</details>



## Purpose and Scope
This page provides a deep technical dive into **Bulletin 5861**, the largest security bulletin package within the NVIDIA Product Security repository (consisting of 233 files). Bulletin 5861 covers critical security updates for the **NVIDIA GPU Display Driver**, **NVIDIA vGPU Software**, and **Cloud Gaming** products across multiple active release branches (`R580`, `R595`, `R610`, and `R615`). It details the complex multi-branch product tree representation, numerous CVE entries spanning kernel mode layers, DMA-BUF import paths, resource servers, and document tracking workflows including revision history and CVSS score corrections.

Sources: `2026/5861/5861.json:1-103` [2026/5861/5861.json](), `2026/5861/5861.md:1-25` [2026/5861/5861.md]()

---

## 1. Package Composition and Artifact Architecture
Bulletin 5861 represents a comprehensive distribution package containing human-readable Markdown documentation, machine-parseable CSAF 2.0 JSON metadata, and cryptographic integrity sidecar hashes. 

The package architecture enforces strict verification protocols where every primary artifact is bound to a SHA-256 checksum file.

```mermaid
graph TD
    A["Bulletin5861Package"] --> B["5861.md"]
    A --> C["5861.json"]
    A --> D["5861.md.sha256"]
    A --> E["5861.json.sha256"]
    B --> F["HumanReadableMarkdownAdvisory"]
    C --> G["CSAF2.0AdvisoryDocument"]
    D --> H["MarkdownChecksumVerification"]
    E --> I["JSONChecksumVerification"]
```
*Figure 1: Artifact composition and integrity binding for Bulletin 5861.*

Sources: `2026/5861/5861.md.sha256:1-1` [2026/5861/5861.md.sha256](), `2026/5861/5861.json.sha256:1-1` [2026/5861/5861.json.sha256]()

---

## 2. Multi-Branch Product Tree and Release Scope
The advisory addresses vulnerabilities affecting multiple software branches, product families, and delivery mechanisms. According to the CSAF metadata and bulletin notes, the product scope encompasses Windows and Linux GPU display drivers, enterprise vGPU hypervisor packages, and Cloud Gaming environments.

```mermaid
graph TD
    Root["NvidiaProductTree"] --> GPU["GPU:GPU"]
    GPU --> BranchR580["BranchR580"]
    GPU --> BranchR595["BranchR595"]
    GPU --> BranchR610["BranchR610"]
    GPU --> BranchR615["BranchR615"]
    GPU --> vGPU["NVIDIAvGPUSoftware"]
    GPU --> Cloud["CloudGamingUpdates"]
    BranchR610 --> WinDriver["WindowsDriver610.60"]
    BranchR595 --> WinDriverAlt["WindowsDriver596.71"]
    BranchR580 --> WinDriverLegacy["WindowsDriver582.67"]
```
*Figure 2: Multi-branch product hierarchy mapping to driver versions and delivery channels.*

Bulletin notes specify that hardware vendors may package Windows display driver versions such as `610.60`, `596.71`, and `582.67` to incorporate these fixes [2026/5861/5861.json:55-56] [2026/5861/5861.json]().

Sources: `2026/5861/5861.json:35-56` [2026/5861/5861.json]()

---

## 3. Vulnerability Landscape and Metrics
Bulletin 5861 discloses multiple high-severity vulnerabilities impacting kernel modules, memory access permissions, and resource management paths. The table below summarizes representative entries parsed from the advisory:

| CVE ID | Description Summary | CVSS v3.1 Vector | Base Score | Severity | CWE |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `CVE-2026-47601` | DMA-BUF import path improper memory permission preservation. | `AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` | `7.8` | `HIGH` | `CWE-787` |
| `CVE-2026-47600` | Kernel mode layer error-handling path uninitialized resource usage. | `AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` | `7.8` | `HIGH` | `CWE-908` |
| `CVE-2026-47599` | Linux open-source kernel module DMA mapping permission error. | `AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` | `7.8` | `HIGH` | `CWE-281` |
| `CVE-2026-47597` | Resource Server use-after-free via missing self-reference guard. | `AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` | `7.8` | `HIGH` | `CWE-416` |
| `CVE-2026-47593` | Windows kernel mode layer out-of-bounds write. | `AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` | `7.8` | `HIGH` | `CWE-121` |
| `CVE-2026-47592` | Kernel mode layer out-of-bounds read. | `AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` | `7.8` | `HIGH` | `CWE-125` |

Sources: `2026/5861/5861.md:17-25` [2026/5861/5861.md]()

---

## 4. Revision History and Score Correction Workflows
Bulletin 5861 implements formal document tracking under CSAF `tracking` metadata [2026/5861/5861.json:72-97] [2026/5861/5861.json](). It underwent a formal revision from version `1.0.0` to `2.0.0` to correct a CVSS score [2026/5861/5861.json:83-96] [2026/5861/5861.json]().

```mermaid
graph TD
    Tracking["DocumentTracking"] --> Initial["Release1.0.0<br>2026-09-30"]
    Tracking --> Revised["Release2.0.0<br>2026-10-13"]
    Initial --> InitDate["initial_release_date: 2026-09-30T00:00:00Z"]
    Revised --> RevSum["revision_history: Correct CVSS score for CVE-2026-47544"]
    Revised --> Status["status: final"]
```
*Figure 3: Revision history tracking structure reflecting metadata updates in `5861.json`.*

Sources: `2026/5861/5861.json:72-97` [2026/5861/5861.json]()

---

# Page: AI/ML Software Bulletins

# AI/ML Software Bulletins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5868/5868.json](2026/5868/5868.json)
- [2026/5868/5868.json.sha256](2026/5868/5868.json.sha256)
- [2026/5868/5868.md](2026/5868/5868.md)
- [2026/5868/5868.md.sha256](2026/5868/5868.md.sha256)
- [2026/5868/CVE-2026-61753.json](2026/5868/CVE-2026-61753.json)
- [2026/5868/CVE-2026-61753.json.sha256](2026/5868/CVE-2026-61753.json.sha256)
- [2026/5886/README.md](2026/5886/README.md)
- [2026/5891/5891.json](2026/5891/5891.json)
- [2026/5891/5891.json.sha256](2026/5891/5891.json.sha256)
- [2026/5891/5891.md](2026/5891/5891.md)
- [2026/5891/5891.md.sha256](2026/5891/5891.md.sha256)
- [2026/5891/CVE-2026-65122.json](2026/5891/CVE-2026-65122.json)
- [2026/5891/CVE-2026-65122.json.sha256](2026/5891/CVE-2026-65122.json.sha256)
- [2026/5891/README.md](2026/5891/README.md)
- [2026/5903/5903.json](2026/5903/5903.json)
- [2026/5903/5903.json.sha256](2026/5903/5903.json.sha256)
- [2026/5903/5903.md](2026/5903/5903.md)
- [2026/5903/5903.md.sha256](2026/5903/5903.md.sha256)
- [2026/5903/README.md](2026/5903/README.md)
- [2026/5910/5910.json](2026/5910/5910.json)
- [2026/5910/5910.json.sha256](2026/5910/5910.json.sha256)
- [2026/5910/5910.md](2026/5910/5910.md)
- [2026/5910/5910.md.sha256](2026/5910/5910.md.sha256)
- [2026/5910/CVE-2026-65160.json](2026/5910/CVE-2026-65160.json)
- [2026/5910/CVE-2026-65160.json.sha256](2026/5910/CVE-2026-65160.json.sha256)
- [2026/5910/README.md](2026/5910/README.md)
- [2026/5912/5912.json](2026/5912/5912.json)
- [2026/5912/5912.json.sha256](2026/5912/5912.json.sha256)
- [2026/5912/5912.md](2026/5912/5912.md)
- [2026/5912/5912.md.sha256](2026/5912/5912.md.sha256)
- [2026/5920/5920.json](2026/5920/5920.json)
- [2026/5920/5920.json.sha256](2026/5920/5920.json.sha256)
- [2026/5920/5920.md](2026/5920/5920.md)
- [2026/5920/5920.md.sha256](2026/5920/5920.md.sha256)
- [2026/5920/CVE-2026-100962.json](2026/5920/CVE-2026-100962.json)
- [2026/5920/CVE-2026-100962.json.sha256](2026/5920/CVE-2026-100962.json.sha256)
- [2026/5920/README.md](2026/5920/README.md)

</details>



## Purpose and scope

Section 4.3.2 surveys the 2026 AI/ML-related security bulletin packages identified for this page: Megatron Bridge (5868), NeMo Agent Toolkit (5912), NeMo Export-Deploy (5920), TensorRT (5891), Model-Optimizer (5903), DeepStream (5886), and CUDA/nvJPEG (5910). The available file excerpts support detailed field-level coverage for NeMo Agent Toolkit, TensorRT, and Model-Optimizer; the other listed packages are identified in the provided archive listing but their contents are not available here for further technical characterization. [2026/5912/5912.md:1-5]() [2026/5891/5891.md:1-5]() [2026/5903/5903.json:59-87]()

Sources: `2026/5912/5912.md`, `2026/5891/5891.md`, `2026/5903/5903.json`

## Advisory package map

| Bulletin | Product | Evidence available here |
|---|---|---|
| 5868 | Megatron Bridge | Package paths are listed; detailed advisory contents are not included in the supplied excerpts. |
| 5912 | NeMo Agent Toolkit | Markdown advisory, CSAF excerpt, checksums, CVEs, and version guidance are available. |
| 5920 | NeMo Export-Deploy | Package paths are listed; detailed advisory contents are not included in the supplied excerpts. |
| 5891 | TensorRT | Markdown advisory, package manifest, CVE Record, and checksums are available. |
| 5903 | Model-Optimizer | CSAF excerpt and checksum files are available; the Markdown advisory is listed. |
| 5886 | DeepStream | Package paths are listed; detailed advisory contents are not included in the supplied excerpts. |
| 5910 | CUDA/nvJPEG | Package paths are listed; detailed advisory contents are not included in the supplied excerpts. |

The TensorRT package manifest explicitly enumerates its CSAF file, Markdown bulletin, associated SHA-256 files, and CVE Record for CVE-2026-65122. [2026/5891/README.md:1-12]() The NeMo Agent Toolkit and Model-Optimizer excerpts identify their bulletin IDs, affected product names, and release metadata. [2026/5912/5912.md:1-5]() [2026/5903/5903.json:66-87]()

Sources: `2026/5891/README.md`, `2026/5912/5912.md`, `2026/5903/5903.json`

## Advisory navigation and data flow

The bulletin packages provide human-readable Markdown and structured CSAF data; the TensorRT package also includes a CVE Record. Its `README.md` acts as a package index, listing each artifact and its checksum sidecar. [2026/5891/README.md:1-12]() The NeMo Agent Toolkit CSAF document carries tracking metadata, product identifiers, and advisory content, while its Markdown bulletin presents vulnerability and remediation information in reader-oriented tables. [2026/5912/5912.json:17-21]() [2026/5912/5912.json:59-87]() [2026/5912/5912.md:11-32]()

**Diagram: Bulletin artifacts mapped from product names to archive entities**

```mermaid
flowchart LR
    Nemo["NeMo Agent Toolkit"] --> B5912["2026/5912"]
    B5912 --> Nmd["5912.md"]
    B5912 --> Njson["5912.json"]
    Njson --> Nproduct["all_nemo_agent_toolkit"]
    Nproduct --> Ncpe["cpe:2.3:a:nvidia:nemo_agent_toolkit:*"]

    Tensorrt["TensorRT"] --> B5891["2026/5891"]
    B5891 --> Treadme["README.md"]
    B5891 --> Tmd["5891.md"]
    B5891 --> Tjson["5891.json"]
    B5891 --> Cve["CVE-2026-65122.json"]
```

The NeMo Agent Toolkit product ID and CPE appear in the CSAF `product_tree`; the TensorRT artifact names appear in its package README. [2026/5912/5912.json:89-104]() [2026/5891/README.md:1-12]()

Sources: `2026/5912/5912.json`, `2026/5891/README.md`

**Diagram: Advisory content mapped to structured field names**

```mermaid
flowchart TD
    Natural["Security bulletin information"]
    Natural --> Summary["Markdown Details and Security Updates"]
    Natural --> Tracking["document.tracking"]
    Natural --> Products["product_tree.branches"]
    Natural --> Vulnerabilities["vulnerabilities"]
    Summary --> MdCVE["CVE ID and CVSS vector"]
    Summary --> MdFix["Affected Versions and Updated Version"]
    Tracking --> TrackID["tracking.id"]
    Tracking --> TrackVersion["tracking.version"]
    Products --> ProductID["product.product_id"]
    Products --> ProductCPE["product_identification_helper.cpe"]
    Vulnerabilities --> CVERef["CVE-2026-65122.json"]

    MdCVE --> Tbulletin["2026/5891/5891.md"]
    MdFix --> Tbulletin
    TrackID --> Tcsaf["2026/5912/5912.json"]
    TrackVersion --> Tcsaf
    ProductID --> Tcsaf
    ProductCPE --> Tcsaf
    CVERef --> Tcve["2026/5891/CVE-2026-65122.json"]
```

The Markdown bulletin contains a CVE details table and a security-updates table; the NeMo CSAF excerpt exposes tracking fields and product-tree identifiers; the TensorRT CVE Record contains affected-product, metric, and problem-type fields. [2026/5891/5891.md:11-29]() [2026/5912/5912.json:67-87]() [2026/5912/5912.json:89-130]() [2026/5891/CVE-2026-65122.json:4-18]() [2026/5891/CVE-2026-65122.json:43-78]()

Sources: `2026/5891/5891.md`, `2026/5912/5912.json`, `2026/5891/CVE-2026-65122.json`

## NeMo Agent Toolkit — bulletin 5912

The Markdown bulletin identifies two vulnerabilities: CVE-2026-65145, a missing-authentication issue scored 10.0 CRITICAL with CWE-306, and CVE-2026-65151, a SQL-injection issue scored 8.4 HIGH with CWE-89. The bulletin describes potential impacts including code execution, privilege escalation, data tampering, denial of service, and information disclosure. [2026/5912/5912.md:11-20]()

The remediation table distinguishes affected version ranges and fixed releases: versions 1.0 through 1.8.0 are addressed by version 1.9.0, while versions 1.4 through 1.6 are addressed by 1.7.0 for the other listed CVE. The bulletin directs users to clone or update the product to version 1.9.0 or later; operators should use the CVE-specific affected/fixed-version rows when assessing exposure. [2026/5912/5912.md:22-31]()

The CSAF excerpt identifies document ID `5912`, status `final`, version `1.0.0`, and initial/current release date `2026-10-27`. It records aggregate severity `CRITICAL` and TLP label `WHITE`. [2026/5912/5912.json:2-15]() [2026/5912/5912.json:67-87]()

The product tree includes the product ID `all_nemo_agent_toolkit` and a wildcard CPE for the product, plus version-specific product entries for `1.0 to 1.8.0` and `1.4 to 1.6`. These identifiers make the CSAF tree useful for matching product inventory against the advisory’s affected-version ranges. [2026/5912/5912.json:89-130]()

The Markdown names external discoverers in its acknowledgements and marks the issues as found externally. [2026/5912/5912.md:33-42]()

Sources: `2026/5912/5912.md`, `2026/5912/5912.json`

## TensorRT — bulletin 5891

The TensorRT bulletin describes CVE-2026-65122 as an out-of-bounds read that may cause denial of service. It assigns CVSS v3.1 score 5.5, severity MEDIUM, and CWE-125. The Markdown version says versions `0 to 11.1` are affected and recommends version `11.2` or later. [2026/5891/5891.md:11-29]()

The CVE Record independently represents the affected product as TensorRT on all platforms, with versions `0 to 11.1` marked affected and the default status set to unaffected. It records CVSS v3.1 vector `CVSS:3.1/AV:L/AC:L/PR:N/UI:R/S:U/C:N/I:N/A:H`, base score 5.5, and CWE-125. [2026/5891/CVE-2026-65122.json:4-18]() [2026/5891/CVE-2026-65122.json:43-78]()

The package README lists `5891.json`, `5891.md`, and `CVE-2026-65122.json`, with a corresponding `.sha256` sidecar for each. [2026/5891/README.md:5-12]() The bulletin’s Markdown names `breakingbad` in its acknowledgement section. [2026/5891/5891.md:31-34]()

Sources: `2026/5891/5891.md`, `2026/5891/CVE-2026-65122.json`, `2026/5891/README.md`

## Model-Optimizer — bulletin 5903

The available CSAF excerpt identifies the product as NVIDIA Model-Optimizer and recommends downloading and installing the latest version from the NVIDIA/Model-Optimizer repository. It records the bulletin title as “Security Bulletin: NVIDIA Model-Optimizer - October 2026,” with ID `5903`, status `final`, version `1.0.0`, and initial/current release date `2026-10-06`. [2026/5903/5903.json:39-46]() [2026/5903/5903.json:66-87]()

The product tree uses product ID `all_nvidia_modeloptimizer` and a wildcard CPE. It also includes version entries `0.44.0` and `0-0.43.0`; these names are product-tree entries, and should be interpreted together with the complete advisory’s vulnerability status data rather than as remediation guidance by themselves. [2026/5903/5903.json:89-133]()

The excerpt reports aggregate severity `HIGH`, and the bulletin notes that the issue was found externally. The supplied excerpt does not include the vulnerability and fixed-version rows, so this page does not infer a CVE or remediation version for bulletin 5903. [2026/5903/5903.json:2-6]() [2026/5903/5903.json:43-51]()

Sources: `2026/5903/5903.json`

## Checksums and artifact verification

The supplied NeMo Agent Toolkit package excerpt gives one SHA-256 digest each for `5912.json` and `5912.md`. The TensorRT manifest names sidecars for the CSAF, Markdown, and CVE artifacts, making the manifest the package-level inventory for those files. [2026/5912/5912.json.sha256:1-1]() [2026/5912/5912.md.sha256:1-1]() [2026/5891/README.md:5-12]()

Consumers should obtain the artifact and its matching `.sha256` file from the same bulletin directory, compute SHA-256 over the downloaded artifact, and compare the result with the sidecar value. The sidecar files contain the expected digest; the provided excerpts do not document a repository-provided verification utility or implementation. [2026/5912/5912.json.sha256:1-1]() [2026/5912/5912.md.sha256:1-1]() [2026/5891/README.md:5-12]()

Sources: `2026/5912/5912.json.sha256`, `2026/5912/5912.md.sha256`, `2026/5891/README.md`

## Reading the structured records

For downstream matching, the TensorRT CVE Record exposes `affected[].product`, `affected[].versions[]`, `metrics[].cvssV3_1`, and `problemTypes[].descriptions[].cweId`. Its references include the NVD entry, the CVE record page, and the bulletin directory. [2026/5891/CVE-2026-65122.json:4-18]() [2026/5891/CVE-2026-65122.json:43-78]() [2026/5891/CVE-2026-65122.json:84-93]()

For CSAF consumers, the NeMo Agent Toolkit excerpt provides document tracking data and product-tree IDs/CPEs. A complete implementation should also inspect the remaining CSAF content before relying on product vulnerability status or remediation fields; those portions are not included in the supplied excerpt. [2026/5912/5912.json:67-87]() [2026/5912/5912.json:89-130]()

Sources: `2026/5891/CVE-2026-65122.json`, `2026/5912/5912.json`

---

# Page: Networking, DCGM and Platform Bulletins

# Networking, DCGM and Platform Bulletins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5815/5815.json](2026/5815/5815.json)
- [2026/5815/5815.json.sha256](2026/5815/5815.json.sha256)
- [2026/5815/5815.md](2026/5815/5815.md)
- [2026/5815/5815.md.sha256](2026/5815/5815.md.sha256)
- [2026/5815/CVE-2026-65094.json](2026/5815/CVE-2026-65094.json)
- [2026/5815/CVE-2026-65094.json.sha256](2026/5815/CVE-2026-65094.json.sha256)
- [2026/5815/README.md](2026/5815/README.md)
- [2026/5841/5841.json](2026/5841/5841.json)
- [2026/5841/5841.json.sha256](2026/5841/5841.json.sha256)
- [2026/5841/5841.md](2026/5841/5841.md)
- [2026/5841/5841.md.sha256](2026/5841/5841.md.sha256)
- [2026/5841/CVE-2026-24240.json](2026/5841/CVE-2026-24240.json)
- [2026/5841/CVE-2026-24240.json.sha256](2026/5841/CVE-2026-24240.json.sha256)
- [2026/5841/CVE-2026-24242.json](2026/5841/CVE-2026-24242.json)
- [2026/5841/CVE-2026-24242.json.sha256](2026/5841/CVE-2026-24242.json.sha256)
- [2026/5841/CVE-2026-24243.json](2026/5841/CVE-2026-24243.json)
- [2026/5841/CVE-2026-24243.json.sha256](2026/5841/CVE-2026-24243.json.sha256)
- [2026/5841/CVE-2026-24244.json](2026/5841/CVE-2026-24244.json)
- [2026/5857/5857.json](2026/5857/5857.json)
- [2026/5857/5857.json.sha256](2026/5857/5857.json.sha256)
- [2026/5857/5857.md](2026/5857/5857.md)
- [2026/5857/5857.md.sha256](2026/5857/5857.md.sha256)
- [2026/5869/5869.json](2026/5869/5869.json)
- [2026/5869/5869.json.sha256](2026/5869/5869.json.sha256)
- [2026/5869/5869.md](2026/5869/5869.md)
- [2026/5869/5869.md.sha256](2026/5869/5869.md.sha256)
- [2026/5869/CVE-2026-24232.json](2026/5869/CVE-2026-24232.json)
- [2026/5869/CVE-2026-24232.json.sha256](2026/5869/CVE-2026-24232.json.sha256)
- [2026/5869/README.md](2026/5869/README.md)
- [2026/5879/5879.json](2026/5879/5879.json)
- [2026/5879/5879.json.sha256](2026/5879/5879.json.sha256)
- [2026/5879/5879.md](2026/5879/5879.md)
- [2026/5879/5879.md.sha256](2026/5879/5879.md.sha256)
- [2026/5879/CVE-2026-65112.json](2026/5879/CVE-2026-65112.json)
- [2026/5879/CVE-2026-65112.json.sha256](2026/5879/CVE-2026-65112.json.sha256)
- [2026/5879/CVE-2026-65113.json](2026/5879/CVE-2026-65113.json)
- [2026/5879/CVE-2026-65113.json.sha256](2026/5879/CVE-2026-65113.json.sha256)
- [2026/5879/CVE-2026-65114.json](2026/5879/CVE-2026-65114.json)
- [2026/5879/CVE-2026-65114.json.sha256](2026/5879/CVE-2026-65114.json.sha256)
- [2026/5879/CVE-2026-65115.json](2026/5879/CVE-2026-65115.json)
- [2026/5881/5881.json](2026/5881/5881.json)
- [2026/5881/5881.json.sha256](2026/5881/5881.json.sha256)
- [2026/5881/5881.md](2026/5881/5881.md)
- [2026/5881/5881.md.sha256](2026/5881/5881.md.sha256)
- [2026/5881/CVE-2026-65104.json](2026/5881/CVE-2026-65104.json)
- [2026/5881/CVE-2026-65104.json.sha256](2026/5881/CVE-2026-65104.json.sha256)
- [2026/5881/CVE-2026-65110.json](2026/5881/CVE-2026-65110.json)
- [2026/5881/CVE-2026-65110.json.sha256](2026/5881/CVE-2026-65110.json.sha256)
- [2026/5881/CVE-2026-65180.json](2026/5881/CVE-2026-65180.json)
- [2026/5881/CVE-2026-65180.json.sha256](2026/5881/CVE-2026-65180.json.sha256)
- [2026/5881/README.md](2026/5881/README.md)

</details>



## Purpose and Scope
This page covers infrastructure, networking, and platform security advisories within the NVIDIA Product Security repository. Specifically, it details advisory packages for NVIDIA Bluefield/VIRTIO-Net (Bulletin `5815`), NVIDIA DCGM Exporter (Bulletin `5857`), and related platform packages (`5841`, `5869`, `5879`, and `5881`). It provides structural breakdowns of their CSAF 2.0 JSON documents, CVE records, and remediation workflows.

---

## 1. Bluefield and VIRTIO-Net Infrastructure Advisory (Bulletin 5815)

Bulletin `5815` addresses a critical vulnerability in NVIDIA VIRTIO-Net for Bluefield-3 infrastructure components. The bulletin package includes the human-readable Markdown file `[2026/5815/5815.md:1-61]`, the CSAF 2.0 advisory `[2026/5815/5815.json:1-133]`, directory table-of-contents `[2026/5815/README.md:1-13]`, and the Mitre standard CVE record `[2026/5815/CVE-2026-65094.json:1-155]`.

### Vulnerability Mechanics and Metrics
The advisory tracks `CVE-2026-65094`, categorized under `CWE-123` (Write-what-where Condition). The vulnerability permits an adjacent network attacker with low privileges to trigger a write-what-where condition via a crafted message, potentially leading to code execution within the VIRTIO-Net scope.

| Field | Details |
| :--- | :--- |
| **CVE ID** | `CVE-2026-65094` |
| **CVSS v3.1 Vector** | `CVSS:3.1/AV:A/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:H` |
| **Base Score** | 9.0 (Critical) |
| **CWE Classification** | `CWE-123` (Write-what-where Condition) |
| **Affected Software** | VIRTIO-Net GA, LTS25, LTS24, LTS23 on Bluefield-3 |

Sources: `[2026/5815/5815.md:15-18]`, `[2026/5815/CVE-2026-65094.json:85-121]()`

### Product Tree and Remediation Mapping
The CSAF product tree (`[2026/5815/5815.json:89-133]`) defines specific product IDs for the VIRTIO-Net branches, linking them to their corresponding CPE identifiers and minimum patched versions:

* `bluefield3_virtionet_ga`: CPE `cpe:2.3:a:nvidia:virtionet_ga:*:*:*:*:*:*:*:*` -> Fixed in `25.10.6`
* `bluefield3_virtionet_lts25`: CPE `cpe:2.3:a:nvidia:virtionet_lts25:*:*:*:*:*:*:*:*` -> Fixed in `25.10.2`
* `bluefield3_virtionet_lts24`: CPE `cpe:2.3:a:nvidia:virtionet_lts24:*:*:*:*:*:*:*:*` -> Fixed in `24.10.50`
* `bluefield3_virtionet_lts23`: CPE `cpe:2.3:a:nvidia:virtionet_lts23:*:*:*:*:*:*:*:*` -> Fixed in `23.10.23`

```mermaid
graph TD
    Bulletin5815["5815.json"] --> CSAFData["document.tracking"]
    CSAFData --> RevHist["revision_history: v2.0.0"]
    Bulletin5815 --> ProductTree["product_tree.branches"]
    ProductTree --> GA["bluefield3_virtionet_ga"]
    ProductTree --> LTS25["bluefield3_virtionet_lts25"]
    ProductTree --> LTS24["bluefield3_virtionet_lts24"]
    ProductTree --> LTS23["bluefield3_virtionet_lts23"]
    GA --> CVE["CVE-2026-65094.json"]
    LTS25 --> CVE
    LTS24 --> CVE
    LTS23 --> CVE
```
*Figure 1: Bluefield VIRTIO-Net Advisory Data Architecture mapping CSAF nodes to CVE metadata.*

Sources: `[2026/5815/5815.json:62-133]`, `[2026/5815/CVE-2026-65094.json:1-60]()`

---

## 2. DCGM Exporter Monitoring Advisory (Bulletin 5857)

Bulletin `5857` addresses monitoring and telemetry infrastructure vulnerabilities in NVIDIA Data Center GPU Manager (DCGM) and DCGM Exporter. 

### Vulnerability Summary
* **Advisory ID:** `5857` (`[2026/5857/5857.md:1-64]()`, `[2026/5857/5857.json:1-137]()`)
* **CVE ID:** `CVE-2026-47483`
* **CWE:** `CWE-770` (Allocation of Resources Without Limits or Throttling)
* **CVSS v3.1:** `8.2 High` (`CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:H`) `[2026/5857/5857.md:17-17]()`
* **Description:** DCGM Exporter contains an uncontrolled resource consumption vulnerability in the `/debug/pprof` endpoints, allowing unauthenticated concurrent profiling requests to cause denial of service and information disclosure.

### Affected Versions and Patches
| Product | Affected Versions | Updated Version | CPE Identifier |
| :--- | :--- | :--- | :--- |
| **DCGM** | `0.0` to `4.5.2` | `4.5.3` | `cpe:2.3:a:nvidia:dcgm:0_0__to_4_5_2:*:*:*:*:*:*:*` |
| **DCGM Exporter** | `0.0` to `4.8.2` | `4.8.2` | `cpe:2.3:a:nvidia:dcgm_exporter:*:*:*:*:*:*:*:*` |

Sources: `[2026/5857/5857.md:27-31]`, `[2026/5857/5857.json:89-137]()`

---

## 3. Related Infrastructure and Platform Advisory Packages

Beyond hardware and monitoring agents, the infrastructure category spans machine learning frameworks and platform tools, including bulletins `5841`, `5869`, `5879`, and `5881`.

### Transformers4Rec Advisory (Bulletin 5869)
Bulletin `5869` covers NVIDIA Transformers4Rec deserialization flaws:
* **CVE ID:** `CVE-2026-24232` `[2026/5869/5869.md:17-17]()`
* **CWE:** `CWE-502` (Deserialization of Untrusted Data) `[2026/5869/5869.md:17-17]()`
* **Severity:** `4.3 Medium` (`CVSS:3.1/AV:L/AC:L/PR:N/UI:N/S:C/C:N/I:N/A:L`) `[2026/5869/5869.md:17-17]()`
* **Remediation:** Update Transformers4Rec to commit `8bf122f` or later `[2026/5869/5869.md:5-5]()`.

### Platform Validation and Verification Workflow
Every advisory artifact within these packages is accompanied by SHA-256 sidecar files (e.g., `[2026/5815/5815.md.sha256]()`, `[2026/5815/5815.json.sha256]()`, `[2026/5857/5857.json.sha256]()`) to guarantee integrity during automated ingestion.

```mermaid
graph TD
    Client["SecurityConsumer"] -->|Downloads| Artifact["5815.json / 5857.md"]
    Client -->|Downloads| Sidecar["5815.json.sha256"]
    Artifact -->|Computes Hash| Verifier["SHA256ChecksumVerifier"]
    Sidecar -->|Expected Digest| Verifier
    Verifier -->|Match Validated| Ingest["VulnerabilityManagementDB"]
```
*Figure 2: Infrastructure Bulletin Artifact and Verification Pipeline.*

Sources: `[2026/5815/5815.md.sha256:1-1]()`, `[2026/5815/5815.json.sha256:1-1]()`, `[2026/5857/5857.json.sha256:1-1]()`

---

# Page: Latest Bulletins (5914-5929)

# Latest Bulletins (5914-5929)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5914/5914.json](2026/5914/5914.json)
- [2026/5914/5914.json.sha256](2026/5914/5914.json.sha256)
- [2026/5914/5914.md](2026/5914/5914.md)
- [2026/5914/5914.md.sha256](2026/5914/5914.md.sha256)
- [2026/5914/CVE-2026-67455.json](2026/5914/CVE-2026-67455.json)
- [2026/5914/CVE-2026-67455.json.sha256](2026/5914/CVE-2026-67455.json.sha256)
- [2026/5914/README.md](2026/5914/README.md)
- [2026/5921/5921.json](2026/5921/5921.json)
- [2026/5921/5921.json.sha256](2026/5921/5921.json.sha256)
- [2026/5921/5921.md](2026/5921/5921.md)
- [2026/5921/5921.md.sha256](2026/5921/5921.md.sha256)
- [2026/5921/README.md](2026/5921/README.md)
- [2026/5926/README.md](2026/5926/README.md)
- [2026/5927/README.md](2026/5927/README.md)
- [2026/5929/5929.md](2026/5929/5929.md)
- [2026/5929/CVE-2026-100970.json](2026/5929/CVE-2026-100970.json)

</details>



## Purpose and scope

This page surveys the latest bulletin packages identified for the 2026 archive: 5914, 5921, 5926, 5927, and 5929. The available file contents show the package structure for 5914 and 5921 in detail, and identify selected files for 5926, 5927, and 5929. Accordingly, the detailed comparisons below focus on the first two; the other packages are included only to the extent supported by the provided file inventory.

Sources: `2026/5914/README.md`, `2026/5921/README.md`

## Package comparison

| Bulletin | Product and release date | Vulnerability scope shown | Artifacts evidenced |
|---|---|---|---|
| 5914 | Model Optimizer; updated 2026-11-17 | CVE-2026-67455; Linux and Windows; affected version 0.43.0, updated version 0.44.0 | CSAF JSON, Markdown, one CVE Record JSON, and SHA-256 sidecars for each listed artifact |
| 5921 | TensorRT; updated 2026-11-17 | CVE-2026-100963 and CVE-2026-65167; the bulletin lists separate affected ranges and fixed versions | CSAF JSON, Markdown, two CVE Record JSON files, and SHA-256 sidecars for each listed artifact |
| 5926 | Not established by the available file contents | Not established | A `README.md` is identified in the provided file inventory; its contents are not shown |
| 5927 | Not established by the available file contents | Not established | A `README.md` is identified in the provided file inventory; its contents are not shown |
| 5929 | A multi-CVE bundle is identified in the page scope | CVE-2026-100970 is identified in the provided file inventory; further scope is not established | `5929.md` and `CVE-2026-100970.json` are identified in the provided file inventory; further artifacts are not established |

The 5914 package README enumerates its bulletin JSON and Markdown, their checksums, and a CVE Record plus its checksum. The 5921 README enumerates the same bulletin-level files and sidecars, plus two CVE Records and their sidecars. The package contents shown for these bulletins therefore provide concrete examples of the artifact set; they do not establish that every other bulletin has an identical set. [2026/5914/README.md:1-12](), [2026/5921/README.md:1-14]()

Sources: `2026/5914/README.md`, `2026/5914/5914.md`, `2026/5921/README.md`, `2026/5921/5921.md`

## 5914 — Model Optimizer

Bulletin 5914 is titled “Security Bulletin: NVIDIA Model Optimizer - November 2026.” Its Markdown reports an update date of 2026-11-17 and describes one vulnerability, CVE-2026-67455, affecting Model Optimizer 0.43.0 on Linux and Windows, with 0.44.0 identified as the updated version. The bulletin rates it HIGH, with CVSS v3.1 base score 8.8 and CWE-502. [2026/5914/5914.md:1-3](), [2026/5914/5914.md:11-19](), [2026/5914/5914.md:21-29]()

The corresponding CVE Record identifies `Model-Optimizer` as the product, `NVIDIA` as the vendor, and Linux and Windows as platforms. Its affected-version entry marks 0.43.0 as affected, with `defaultStatus` set to `unaffected`. It records the CVSS vector and CWE-502 description, and marks the CVE record as published with data version 5.1. [2026/5914/CVE-2026-67455.json:4-18](), [2026/5914/CVE-2026-67455.json:43-78](), [2026/5914/CVE-2026-67455.json:103-113]()

### 5914 artifact set and data flow

The package README provides the artifact inventory. The CSAF document adds structured bulletin metadata and product identifiers: its tracking ID is `5914`, its status is `final`, and its product tree includes `linux_and_windows_modeloptimizer_0_43_0` and `linux_and_windows_modeloptimizer_0_44_0`. The CVE Record is a separate machine-readable representation of CVE-2026-67455. The README lists SHA-256 sidecars for the Markdown, CSAF JSON, and CVE JSON artifacts. [2026/5914/README.md:5-12](), [2026/5914/5914.json:67-87](), [2026/5914/5914.json:89-133]()

**Diagram: 5914 human-readable bulletin concepts mapped to package entities**

```mermaid
flowchart LR
    Product["Model Optimizer"] --> Bulletin["5914.md"]
    Bulletin --> Vulnerability["CVE-2026-67455"]
    Vulnerability --> Record["CVE-2026-67455.json"]
    Bulletin --> Advisory["5914.json"]
    Advisory --> Tracking["document.tracking.id = 5914"]
    Advisory --> Affected["linux_and_windows_modeloptimizer_0_43_0"]
    Advisory --> Fixed["linux_and_windows_modeloptimizer_0_44_0"]
    Package["2026/5914/README.md"] --> Hashes["5914.md.sha256 / 5914.json.sha256 / CVE-2026-67455.json.sha256"]
```

Sources: `2026/5914/README.md`, `2026/5914/5914.md`, `2026/5914/5914.json:67-87`, `2026/5914/5914.json:89-133`

### 5914 checksum sidecars

The README names a `.sha256` sidecar for each listed Markdown and JSON artifact. The supplied sidecar contents show the SHA-256 digest for `5914.md`, `5914.json`, and `CVE-2026-67455.json`. These values are the package’s recorded digests; consumers can compare a locally calculated digest with the corresponding sidecar when checking an artifact. [2026/5914/README.md:5-12](), [2026/5914/5914.md.sha256:1-1](), [2026/5914/5914.json.sha256:1-1](), [2026/5914/CVE-2026-67455.json.sha256:1-1]()

| Artifact | Sidecar | Recorded SHA-256 |
|---|---|---|
| `5914.md` | `5914.md.sha256` | `11590442579fc86687bad33557135d35ccd78225a28d51e1b7f2100058a2f248` |
| `5914.json` | `5914.json.sha256` | `3b3218b45027cc438444d12a80dfbf1b48ca6164a8b4d24bc3a99622f060b01b` |
| `CVE-2026-67455.json` | `CVE-2026-67455.json.sha256` | `72170d3bbbda9c179f5c1d60432d337d3bb0ebd6f93b27d94885e8385b2d33ce` |

Sources: `2026/5914/README.md:5-12`, `2026/5914/5914.md.sha256:1-1`, `2026/5914/5914.json.sha256:1-1`, `2026/5914/CVE-2026-67455.json.sha256:1-1`

## 5921 — TensorRT

Bulletin 5921 is titled “Security Bulletin: TensorRT - November 2026” and reports an update date of 2026-11-17. Its Markdown describes two CVEs: CVE-2026-100963, rated HIGH at 8.1 with CWE-190, and CVE-2026-65167, rated MEDIUM at 5.5 with CWE-789. The security-update table associates CVE-2026-65167 with affected versions 0 to 11.3 and updated version 11.4, and CVE-2026-100963 with affected versions 0 to 11.2 and updated version 11.3. [2026/5921/5921.md:1-3](), [2026/5921/5921.md:11-20](), [2026/5921/5921.md:22-31]()

The 5921 README lists the bulletin’s CSAF JSON, Markdown, and their sidecars, followed by separate CVE Record JSON and sidecar entries for each of the two CVEs. The available portion of `5921.json` identifies the document as a CSAF 2.0 security advisory, records bulletin ID `5921`, status `final`, version `1.0.0`, and release dates of 2026-11-17. Its product tree includes TensorRT identifiers such as `all_tensorrt_11_3` and `all_tensorrt_0_to_11_2`. [2026/5921/README.md:5-14](), [2026/5921/5921.json:2-14](), [2026/5921/5921.json:67-87](), [2026/5921/5921.json:89-133]()

### 5921 artifact set and data flow

The package contains two vulnerability-specific CVE Records in addition to the bulletin-level representations. The Markdown summarizes the vulnerabilities and affected/fixed version ranges; the CSAF JSON carries advisory tracking and product-tree data; the CVE Records provide separate CVE-specific records. The README lists SHA-256 sidecars for each of these files. [2026/5921/README.md:5-14](), [2026/5921/5921.md:15-18](), [2026/5921/5921.md:22-31](), [2026/5921/5921.json:67-87]()

**Diagram: 5921 TensorRT bulletin concepts mapped to package entities**

```mermaid
flowchart LR
    Product["TensorRT"] --> Bulletin["5921.md"]
    Bulletin --> CVE1["CVE-2026-100963"]
    Bulletin --> CVE2["CVE-2026-65167"]
    CVE1 --> Record1["CVE-2026-100963.json"]
    CVE2 --> Record2["CVE-2026-65167.json"]
    Bulletin --> Advisory["5921.json"]
    Advisory --> Tracking["document.tracking.id = 5921"]
    Advisory --> ProductTree["product_tree"]
    ProductTree --> V113["all_tensorrt_11_3"]
    ProductTree --> V0to112["all_tensorrt_0_to_11_2"]
    Package["2026/5921/README.md"] --> Hashes["5921.md.sha256 / 5921.json.sha256 / CVE JSON sidecars"]
```

Sources: `2026/5921/README.md:5-14`, `2026/5921/5921.md:15-31`, `2026/5921/5921.json:67-87`, `2026/5921/5921.json:89-133`

### 5921 checksum sidecars

The README lists sidecars for `5921.md`, `5921.json`, `CVE-2026-100963.json`, and `CVE-2026-65167.json`. The supplied sidecar contents provide the recorded digests for the bulletin Markdown and CSAF JSON. The CVE sidecar filenames are listed, but their digest contents are not included in the available file contents. [2026/5921/README.md:5-14](), [2026/5921/5921.md.sha256:1-1](), [2026/5921/5921.json.sha256:1-1]()

| Artifact | Sidecar | Digest shown |
|---|---|---|
| `5921.md` | `5921.md.sha256` | `464f10f870252ef515ca431c68787d5ae76f74c97e1e616840e872898363fc41` |
| `5921.json` | `5921.json.sha256` | `19c197fb27ba0cd22b3a7578ed8c1ebe69dcc4b584638272f767f1bd7090505e` |
| `CVE-2026-100963.json` | `CVE-2026-100963.json.sha256` | Not shown |
| `CVE-2026-65167.json` | `CVE-2026-65167.json.sha256` | Not shown |

Sources: `2026/5921/README.md:5-14`, `2026/5921/5921.md.sha256:1-1`, `2026/5921/5921.json.sha256:1-1`

## 5926, 5927, and 5929 — available evidence

The provided inventory identifies `2026/5926/README.md` and `2026/5927/README.md`, but does not include their contents. It also identifies `2026/5929/5929.md` and `2026/5929/CVE-2026-100970.json`, without showing their contents. No artifact counts, product names, version ranges, severity values, or complete file lists for these packages can be established from the file contents available for this page. [2026/5914/README.md:1-12](), [2026/5921/README.md:1-14]()

Sources: `2026/5914/README.md`, `2026/5921/README.md`

## Cross-bulletin interpretation

The fully shown packages illustrate two useful shapes for downstream readers: 5914 has one CVE Record alongside bulletin-level Markdown and CSAF JSON, while 5921 has two CVE Records alongside the same two bulletin-level representations. In both shown packages, the README is the artifact inventory, and the Markdown and CSAF JSON provide parallel bulletin representations. Do not infer the exact file set for 5926, 5927, or 5929 from these examples; their package contents are not shown here. [2026/5914/README.md:5-12](), [2026/5921/README.md:5-14]()

**Diagram: bulletin package artifacts and their roles**

```mermaid
flowchart TD
    Inventory["README.md"] --> Markdown["<id>.md"]
    Inventory --> CSAF["<id>.json"]
    Inventory --> MarkdownHash["<id>.md.sha256"]
    Inventory --> CSAFHash["<id>.json.sha256"]
    Inventory --> CVERecord["CVE-*.json"]
    Inventory --> CVEHash["CVE-*.json.sha256"]
    Markdown --> HumanSummary["Details and security updates"]
    CSAF --> AdvisoryData["Tracking and product tree"]
    CVERecord --> CVEData["CVE-specific record"]
    MarkdownHash --> Integrity["Recorded SHA-256 digest"]
    CSAFHash --> Integrity
    CVEHash --> Integrity
```

Sources: `2026/5914/README.md:5-12`, `2026/5914/5914.md:11-29`, `2026/5914/5914.json:67-87`, `2026/5921/README.md:5-14`

## Sources

- [2026/5914/README.md:1-12]()
- [2026/5914/5914.md:1-29]()
- [2026/5914/5914.json:67-133]()
- [2026/5914/CVE-2026-67455.json:4-18]()
- [2026/5914/CVE-2026-67455.json:43-78]()
- [2026/5914/CVE-2026-67455.json:103-113]()
- [2026/5914/5914.md.sha256:1-1]()
- [2026/5914/5914.json.sha256:1-1]()
- [2026/5914/CVE-2026-67455.json.sha256:1-1]()
- [2026/5921/README.md:5-14]()
- [2026/5921/5921.md:1-31]()
- [2026/5921/5921.json:2-14]()
- [2026/5921/5921.json:67-133]()
- [2026/5921/5921.md.sha256:1-1]()
- [2026/5921/5921.json.sha256:1-1]()

---

# Page: Consuming the Data

# Consuming the Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5910/5910.json](2026/5910/5910.json)
- [2026/5910/5910.json.sha256](2026/5910/5910.json.sha256)
- [2026/5910/5910.md](2026/5910/5910.md)
- [2026/5910/5910.md.sha256](2026/5910/5910.md.sha256)
- [2026/5910/CVE-2026-65160.json](2026/5910/CVE-2026-65160.json)
- [2026/5910/CVE-2026-65160.json.sha256](2026/5910/CVE-2026-65160.json.sha256)
- [2026/5910/README.md](2026/5910/README.md)
- [README.md](README.md)

</details>



## Purpose and Scope

Consuming data from the NVIDIA Product Security repository involves programmatic ingestion, cryptographic integrity verification, and lifecycle tracking of security advisories. Downstream consumers, vulnerability management systems, and automated security pipelines can parse machine-readable formats such as Common Security Advisory Framework (CSAF) JSON files (`[2026/5910/5910.json:1-88]()`) and CVE Record Format files (`[2026/5910/CVE-2026-65160.json:1-127]()`), verify file integrity against cryptographic `.sha256` sidecars (`[2026/5910/CVE-2026-65160.json.sha256:1-1]()`), and monitor document updates via revision tracking metadata (`[2026/5910/5910.json:67-87]()`). 

This parent page provides a high-level overview of ingestion workflows and bulletin tracking semantics. For detailed technical instructions and parsing patterns, refer to the child pages linked below:
- [Automation and Tooling Patterns](#5.1)
- [Versioning, Revisions and Updates](#5.2)

Sources: `[2026/5910/5910.json:1-88]`, `[2026/5910/CVE-2026-65160.json:1-127]`, `[2026/5910/CVE-2026-65160.json.sha256:1-1]`, `[2026/5910/5910.json:67-87]()`

---

## 5.1. Automation and Tooling Patterns

Automated consumers and vulnerability scanners interact with the repository by pulling structured CSAF JSON files [2026/5910/5910.json:1-88]() and standalone CVE records [2026/5910/CVE-2026-65160.json:1-127](). Tooling must extract product identifiers, traverse product trees, and match Common Platform Enumeration (`cpe`) strings (`[2026/5910/5910.json:102-102]()`) against locally installed software inventory. Furthermore, ingestion workflows should validate downloaded artifacts by comparing computed hashes against the corresponding `.sha256` sidecar files (`[2026/5910/README.md:5-12]()`).

For in-depth guidance on how scanners can ingest these artifacts, follow product IDs, evaluate CPE mappings, and automate digest verification, see [Automation and Tooling Patterns](#5.1).

```mermaid
graph TD
    Consumer["ConsumerAutomation"] -->|Downloads| Artifacts["5910.json & CVE Records"]
    Artifacts -->|Reads| ShaFile["5910.json.sha256"]
    Consumer -->|Parses| CSAFParser["CSAFParserEngine"]
    CSAFParser -->|Extracts| ProductTree["product_tree / product_identification_helper"]
    ProductTree -->|Matches| CPE["cpe:2.3:a:nvidia:cuda_toolkit"]
    
    sub: "Code Entity Space"
    classDef default fill:none,stroke:#000,stroke-width:1px;
    class Consumer,CSAFParser,ProductTree,CPE default;
```

Sources: `[2026/5910/5910.json:1-88]`, `[2026/5910/CVE-2026-65160.json:1-127]`, `[2026/5910/README.md:5-12]`, `[2026/5910/5910.json:102-102]()`

---

## 5.2. Versioning, Revisions and Updates

Security bulletins evolve over time as new products are impacted, scores are adjusted, or additional vulnerabilities are discovered and linked to an advisory. Downstream automation must correctly interpret the bulletin lifecycle by inspecting document version fields (`[2026/5910/5910.json:86-86]()`), publication statuses such as `final` (`[2026/5910/5910.json:85-85]()`), and structured revision history arrays (`[2026/5910/5910.json:78-87]()`). Monitoring these fields allows vulnerability management systems to detect when an existing bulletin has been amended with new CVEs or updated remediations.

For detailed semantics regarding initial versus current release dates (`[2026/5910/5910.json:67-77]()`), revision history entries (`[2026/5910/5910.md:54-57]()`), and handling added or withdrawn CVEs, see [Versioning, Revisions and Updates](#5.2).

```mermaid
graph TD
    VersioningSystem["VersioningMonitor"] -->|Inspects| TrackingBlock["tracking object"]
    TrackingBlock -->|Extracts| RevHistory["revision_history[]"]
    TrackingBlock -->|Checks| DocStatus["status: final"]
    TrackingBlock -->|Compares| Dates["initial_release_date vs current_release_date"]
    RevHistory -->|Logs| RevEntry["number: 1.0.0, summary: Initial Release"]

    sub: "Code Entity Space"
    classDef default fill:none,stroke:#000,stroke-width:1px;
    class VersioningSystem,TrackingBlock,RevHistory,DocStatus,Dates,RevEntry default;
```

Sources: `[2026/5910/5910.json:67-87]`, `[2026/5910/5910.md:54-57]()`

---

# Page: Automation and Tooling Patterns

# Automation and Tooling Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2022/CVE_index.csv](2022/CVE_index.csv)
- [2022/CVE_index.html](2022/CVE_index.html)
- [2022/CVE_index.md](2022/CVE_index.md)
- [2023/CVE_index.csv](2023/CVE_index.csv)
- [2023/CVE_index.html](2023/CVE_index.html)
- [2023/CVE_index.md](2023/CVE_index.md)
- [2024/CVE_index.csv](2024/CVE_index.csv)
- [2024/CVE_index.html](2024/CVE_index.html)
- [2024/CVE_index.md](2024/CVE_index.md)
- [2025/CVE_index.csv](2025/CVE_index.csv)
- [2025/CVE_index.html](2025/CVE_index.html)
- [2026/5912/5912.json](2026/5912/5912.json)
- [2026/5912/5912.json.sha256](2026/5912/5912.json.sha256)
- [2026/5912/5912.md](2026/5912/5912.md)
- [2026/5912/5912.md.sha256](2026/5912/5912.md.sha256)
- [2026/5920/5920.json](2026/5920/5920.json)
- [2026/5920/5920.json.sha256](2026/5920/5920.json.sha256)
- [2026/5920/5920.md](2026/5920/5920.md)
- [2026/5920/5920.md.sha256](2026/5920/5920.md.sha256)
- [2026/5920/CVE-2026-100962.json](2026/5920/CVE-2026-100962.json)
- [2026/5920/CVE-2026-100962.json.sha256](2026/5920/CVE-2026-100962.json.sha256)
- [2026/5920/README.md](2026/5920/README.md)

</details>



## 5.1 Purpose and scope

This page describes how downstream scanners and vulnerability-management systems can consume the repository’s machine-readable advisories, associate affected software with product identifiers and CPEs, and check downloaded artifacts against their SHA-256 sidecars. It focuses on the advisory package for bulletin `5912` and the corresponding package for bulletin `5920`; the repository examples establish the data and filenames, not a particular scanner implementation. [2026/5912/5912.json:1-15]()[2026/5920/5920.json:1-15]()[2026/5920/README.md:5-12]()

Sources: `2026/5912/5912.json`, `2026/5920/5920.json`, `2026/5920/README.md`

## Ingestion model: prefer structured records

A consumer can ingest a bulletin’s CSAF JSON as an advisory-level record and, where present, ingest the associated `CVE-*.json` files as CVE Record Format records. CSAF identifies itself with `csaf_version: "2.0"` and labels the artifact `csaf_security_advisory`; the CVE example identifies itself as `CVE_RECORD` with `dataVersion: "5.1"`. [2026/5912/5912.json:2-8]()[2026/5920/5920.json:2-8]()[2026/5920/CVE-2026-100962.json:103-113]()

Use the CSAF document’s `tracking.id` to associate the advisory with its bulletin package. Its tracking metadata also includes release dates, version, status, and revision history; in bulletin `5920`, the ID is `5920`, the status is `final`, and the version is `1.0.0`. [2026/5920/5920.json:67-87]()

Use CVE IDs as vulnerability-level keys when correlating the advisory with CVE records or other vulnerability data. For example, the CVE record identifies `CVE-2026-100962` in `cveMetadata.cveId`, and its affected-product entry identifies the vendor, product, platform, and affected version range. [2026/5920/CVE-2026-100962.json:2-18]()[2026/5920/CVE-2026-100962.json:103-109]()

Sources: `2026/5912/5912.json`, `2026/5920/5920.json`, `2026/5920/CVE-2026-100962.json`

## Natural-language-to-code-entity bridge: NeMo Agent Toolkit

The product name in the bulletin maps to concrete CSAF fields that a consumer can search or retain: `product_tree` contains product name `NeMo Agent Toolkit`, product ID `all_nemo_agent_toolkit`, and a CPE helper; a version branch supplies a version-specific product ID and CPE. The bulletin’s human-readable security update describes affected and fixed versions, while its advisory tracking ID gives the bulletin key. [2026/5912/5912.md:22-31]()[2026/5912/5912.json:67-87]()[2026/5912/5912.json:89-121]()

**Diagram: NeMo Agent Toolkit bulletin terms mapped to CSAF entities**

```mermaid
flowchart LR
    N["Natural language: NeMo Agent Toolkit"] --> B["2026/5912/5912.md"]
    B --> U["Affected versions: 1.0 to 1.8.0"]
    B --> F["Updated version: 1.9.0"]
    N --> J["2026/5912/5912.json"]
    J --> T["document.tracking.id: 5912"]
    J --> P["product_tree"]
    P --> PN["product.name: NeMo Agent Toolkit"]
    P --> PI["product_id: all_nemo_agent_toolkit"]
    P --> C["product_identification_helper.cpe"]
    P --> V["product_id: all_nemo_agent_toolkit_1_0_to_1_8_0"]
```

Sources: `2026/5912/5912.md`, `2026/5912/5912.json`

## Natural-language-to-code-entity bridge: NeMo Export-Deploy

For bulletin `5920`, the Markdown bulletin names NVIDIA NeMo Export-Deploy and gives affected and updated versions. In the CSAF product tree, a product node has product ID `all_nvidia_nemo_deploy` and a CPE helper; the version nodes identify affected version `0-0.7.0` and fixed version `0.7.1` with their own product IDs and CPEs. The separate CVE record names the product `Nemo Deploy`, marks version range `0-0.7.0` affected, and identifies `CVE-2026-100962`. [2026/5920/5920.md:21-29]()[2026/5920/5920.json:89-129]()[2026/5920/CVE-2026-100962.json:2-18]()[2026/5920/CVE-2026-100962.json:103-112]()

**Diagram: NeMo Export-Deploy terms mapped across bulletin, CSAF, and CVE record**

```mermaid
flowchart LR
    N["Natural language: NeMo Export-Deploy"] --> M["2026/5920/5920.md"]
    M --> A["Affected version: 0-0.7.0"]
    M --> F["Updated version: 0.7.1"]
    N --> J["2026/5920/5920.json"]
    J --> T["document.tracking.id: 5920"]
    J --> P["product_tree"]
    P --> PN["product_id: all_nvidia_nemo_deploy"]
    P --> C["CPE: nvidia_nemo_deploy"]
    P --> AV["product_id: all_nvidia_nemo_deploy_00_7_0"]
    P --> FV["product_id: all_nvidia_nemo_deploy_0_7_1"]
    N --> R["2026/5920/CVE-2026-100962.json"]
    R --> CVE["cveMetadata.cveId: CVE-2026-100962"]
    R --> CVEP["affected.product: Nemo Deploy"]
    R --> CVEV["affected version: 0-0.7.0"]
```

Sources: `2026/5920/5920.md`, `2026/5920/5920.json`, `2026/5920/CVE-2026-100962.json`

## Product matching: use IDs and CPEs together

A robust matching workflow should retain the CSAF product IDs as advisory-local identifiers and use the accompanying CPE strings as product-identification values. In the `5912` example, the product-family node and version nodes have distinct product IDs, and each shown node carries a CPE helper. In `5920`, the CSAF product tree likewise provides a product ID and CPE for the product and version nodes. [2026/5912/5912.json:89-121]()[2026/5920/5920.json:89-129]()

Do not treat a product’s display name alone as a complete version match: the examples distinguish product-level nodes from version-level nodes, and the version nodes encode affected or fixed releases. A scanner should compare its inventory against the relevant version information and then correlate matches with the vulnerability’s product status. The provided extracts show the product and version nodes; they do not include the full vulnerability sections, so no particular `product_status` linkage is asserted here. [2026/5912/5912.json:89-121]()[2026/5920/5920.json:89-129]()

The CVE record provides a complementary affected-product representation. For `CVE-2026-100962`, its `affected` entry gives `vendor`, `product`, `platforms`, `defaultStatus`, and a version entry with `status: "affected"`. Consumers can use this alongside CSAF rather than assuming the two formats use identical product labels. [2026/5920/CVE-2026-100962.json:2-18]()

Sources: `2026/5912/5912.json`, `2026/5920/5920.json`, `2026/5920/CVE-2026-100962.json`

## Vulnerability and severity fields

The CVE Record Format example includes a CVSS v3.1 metric with numeric base score, severity, vector string, and component metric fields. It also includes a CWE identifier under `problemTypes` and impact text under `impacts`. These fields support ingestion into severity, weakness, and impact classifications without parsing prose from the Markdown bulletin. [2026/5920/CVE-2026-100962.json:33-78]()

The CSAF document includes an `aggregate_severity` value, and the Markdown bulletin reports CVE-level scores, vectors, severity, and CWE in its details table. Treat aggregate advisory severity and per-CVE severity as separate values: bulletin `5912`, for example, has aggregate severity `CRITICAL` while its Markdown table lists both a critical and a high-severity CVE. [2026/5912/5912.json:2-8]()[2026/5912/5912.md:11-18]()

Sources: `2026/5920/CVE-2026-100962.json`, `2026/5912/5912.json`, `2026/5912/5912.md`

## Artifact discovery and package association

A bulletin directory can expose its available artifacts through its `README.md`. The `5920` package index lists the CSAF JSON, Markdown bulletin, CVE record, and a SHA-256 sidecar for each listed artifact. Automation can use this manifest-style page to discover associated filenames, then parse the structured JSON artifacts for advisory and vulnerability data. [2026/5920/README.md:1-12]()

Keep the bulletin directory and its files associated during ingestion. The CSAF tracking ID, CVE ID, and paths listed in the bulletin README provide distinct keys: the tracking ID identifies the advisory, the CVE ID identifies a vulnerability record, and the file paths locate the published artifacts. [2026/5920/5920.json:67-87]()[2026/5920/CVE-2026-100962.json:103-112]()[2026/5920/README.md:5-12]()

Sources: `2026/5920/README.md`, `2026/5920/5920.json`, `2026/5920/CVE-2026-100962.json`

## SHA-256 integrity verification

Each shown sidecar contains a 64-character hexadecimal digest, and the package README describes the sidecars as SHA256 checksums for their corresponding artifacts. For example, `5920.json.sha256` accompanies `5920.json`, and `CVE-2026-100962.json.sha256` accompanies the CVE record. [2026/5920/README.md:5-12]()[2026/5920/5920.json.sha256:1-1]()[2026/5920/CVE-2026-100962.json.sha256:1-1]()

For download verification, compute SHA-256 over the exact downloaded artifact bytes and compare the result with the digest in the correspondingly named sidecar. A mismatch means the downloaded bytes do not match the published digest; do not ingest that artifact as verified. Verify each file against its own sidecar rather than applying one bulletin digest to all files. This describes consumer-side use of the published checksum files; the supplied files do not document a repository-side verification utility. [2026/5920/README.md:5-12]()[2026/5920/5920.json.sha256:1-1]()[2026/5920/5920.md.sha256:1-1]()[2026/5920/CVE-2026-100962.json.sha256:1-1]()

Sources: `2026/5920/README.md`, `2026/5920/5920.json.sha256`, `2026/5920/5920.md.sha256`, `2026/5920/CVE-2026-100962.json.sha256`

## End-to-end consumer flow

The following flow separates artifact discovery, integrity checking, structured parsing, product matching, and vulnerability correlation. It uses repository filenames and JSON field names as identifiers; it does not imply that the repository contains a scanner or an automated ingestion service. [2026/5920/README.md:5-12]()[2026/5920/5920.json:67-87]()[2026/5920/5920.json:89-129]()[2026/5920/CVE-2026-100962.json:2-18]()

**Diagram: consumer pipeline from published package to inventory correlation**

```mermaid
flowchart TD
    D["2026/5920/README.md"] --> L["Artifact filenames"]
    L --> S["Corresponding .sha256 sidecars"]
    S --> V["Compute and compare SHA-256"]
    V -->| "match" | J["Parse 5920.json"]
    V -->| "match" | C["Parse CVE-2026-100962.json"]
    J --> T["document.tracking.id"]
    J --> P["product_tree product_id and CPE"]
    C --> I["cveMetadata.cveId"]
    C --> A["containers.cna.affected"]
    P --> M["Match product and version to inventory"]
    A --> M
    T --> O["Associate result with bulletin 5920"]
    I --> O
```

Sources: `2026/5920/README.md`, `2026/5920/5920.json`, `2026/5920/CVE-2026-100962.json`, `2026/5920/5920.json.sha256`, `2026/5920/CVE-2026-100962.json.sha256`

## Practical handling notes

- Parse CSAF and CVE JSON as structured records; use Markdown as a human-readable cross-check, not as the only source for machine matching. The repository publishes all three representations in the `5920` package. [2026/5920/README.md:5-12]()
- Preserve identifiers as published, including the CSAF `product_id`, CPE, `tracking.id`, and CVE ID. The examples expose these as separate fields serving different association roles. [2026/5912/5912.json:67-87]()[2026/5912/5912.json:89-121]()[2026/5920/CVE-2026-100962.json:103-109]()
- Use version-specific product nodes and CVE affected-version entries when evaluating installed versions; do not infer that a product-level identifier alone describes every release’s status. [2026/5920/5920.json:89-129]()[2026/5920/CVE-2026-100962.json:2-18]()
- Verify every artifact against its own `.sha256` sidecar before relying on its contents. The bulletin package index names the checksum files separately for CSAF, Markdown, and CVE JSON artifacts. [2026/5920/README.md:5-12]()

Sources: `2026/5920/README.md`, `2026/5912/5912.json`, `2026/5920/5920.json`, `2026/5920/CVE-2026-100962.json`

---

# Page: Versioning, Revisions and Updates

# Versioning, Revisions and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2025/5712/5712.json](2025/5712/5712.json)
- [2025/5712/5712.json.sha256](2025/5712/5712.json.sha256)
- [2025/5712/5712.md](2025/5712/5712.md)
- [2025/5712/5712.md.sha256](2025/5712/5712.md.sha256)
- [2025/5712/CVE-2026-24149.json](2025/5712/CVE-2026-24149.json)
- [2025/5712/CVE-2026-24149.json.sha256](2025/5712/CVE-2026-24149.json.sha256)
- [2025/5712/README.md](2025/5712/README.md)
- [2025/Acknowledgments.md](2025/Acknowledgments.md)
- [2025/README.md](2025/README.md)
- [2026/5815/5815.json](2026/5815/5815.json)
- [2026/5815/5815.json.sha256](2026/5815/5815.json.sha256)
- [2026/5815/5815.md](2026/5815/5815.md)
- [2026/5815/5815.md.sha256](2026/5815/5815.md.sha256)
- [2026/5815/CVE-2026-65094.json](2026/5815/CVE-2026-65094.json)
- [2026/5815/CVE-2026-65094.json.sha256](2026/5815/CVE-2026-65094.json.sha256)
- [2026/5815/README.md](2026/5815/README.md)
- [2026/5857/5857.json](2026/5857/5857.json)
- [2026/5857/5857.json.sha256](2026/5857/5857.json.sha256)
- [2026/5857/5857.md](2026/5857/5857.md)
- [2026/5857/5857.md.sha256](2026/5857/5857.md.sha256)
- [2026/5868/5868.json](2026/5868/5868.json)
- [2026/5868/5868.json.sha256](2026/5868/5868.json.sha256)
- [2026/5868/5868.md](2026/5868/5868.md)
- [2026/5868/5868.md.sha256](2026/5868/5868.md.sha256)
- [2026/5868/CVE-2026-61753.json](2026/5868/CVE-2026-61753.json)
- [2026/5868/CVE-2026-61753.json.sha256](2026/5868/CVE-2026-61753.json.sha256)

</details>



This section specifies bulletin tracking semantics within the NVIDIA Product Security repository. It details document versioning rules, status values (`final`), initial versus current release timestamp handling, revision history structures, and complex post-publication mutations such as CVE additions, withdrawals, and replacements.

Sources: `2026/5815/5815.json:62-87`, `2026/5815/5815.md:47-53`

---

## Bulletin Tracking Semantics and Schema Structures

Every advisory published by NVIDIA PSIRT relies on standardized tracking metadata defined in both the human-readable Markdown artifact (`<id>.md`) and the machine-readable CSAF 2.0 JSON artifact (`<id>.json`). The tracking block handles identifiers, lifecycle states, and chronological milestones.

In CSAF 2.0 documents, the `document.tracking` object acts as the primary schema structure controlling version progression. Key fields include:
- `id`: The unique bulletin identifier (e.g., `"5815"` or `"5868"`).
- `status`: The lifecycle state of the advisory document, typically set to `"final"` once published.
- `version`: A semantic version string tracking modifications (e.g., `"1.0.0"`, `"2.0.0"`).
- `initial_release_date`: The ISO-8601 timestamp representing the initial publication event.
- `current_release_date`: The ISO-8601 timestamp reflecting the latest modification or amendment.
- `revision_history`: An array of revision entry objects detailing every version bump.

For example, bulletin 5868 exhibits a version increment from `"1.0.0"` to `"2.0.0"` due to a CWE description correction:

```json
{
    "tracking": {
        "current_release_date": "2026-09-21T00:00:00.000Z",
        "id": "5868",
        "initial_release_date": "2026-09-01T00:00:00Z",
        "revision_history": [
            {
                "date": "2026-09-01",
                "number": "1.0.0",
                "summary": "Initial Release"
            },
            {
                "date": "2026-09-21T00:00:00.000Z",
                "number": "2.0.0",
                "summary": "Corrected CVE-2026-61753 CWE description"
            }
        ],
        "status": "final",
        "version": "2.0.0"
    }
}
```

Sources: `2026/5868/5868.json:67-92`, `2026/5815/5815.json:62-87`

---

## Revision History Entries and Dual-Format Representation

Revisions to security bulletins are maintained synchronously across two formats:
1. **CSAF 2.0 JSON (`<id>.json`)**: Programmatic entries under `document.tracking.revision_history` containing `number`, `date`, and `summary`.
2. **Markdown Bulletins (`<id>.md`)**: Human-readable tables rendered at the bottom of the document under the `### Revision History` heading.

The following diagram bridges the schema space of CSAF tracking properties to the Markdown rendering layers:

```mermaid
graph TD
    sub5815JSON["2026/5815/5815.json"] -->|document.tracking| CSAFTracking["CSAF Tracking Object"]
    sub5815MD["2026/5815/5815.md"] -->|Revision History Table| MDRow["Markdown Revision Row"]

    CSAFTracking -->|version: 2.0.0| RevVer["Revision Number"]
    CSAFTracking -->|current_release_date| RevDate["Release Timestamp"]
    CSAFTracking -->|revision_history array| RevSum["Revision Summary"]

    RevVer --> MDRow
    RevDate --> MDRow
    RevSum --> MDRow

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```

*Diagram 1: Tracking Data Flow from CSAF Schema to Markdown Entity Space.*

Sources: `2026/5815/5815.json:62-87`, `2026/5815/5815.md:47-53`

---

## CVE Lifecycle Mutations: Additions, Replacements, and Withdrawals

When vulnerability details change post-publication, NVIDIA PSIRT implements three classes of mutation:

### 1. Withdrawn and Replaced CVEs
If a CVE identifier assigned during triage is later found to be duplicate, misassigned, or superseded before or after publication, the revision history explicitly documents the transition. For instance, bulletin 5815 records a revision where `CVE-2025-33209` was withdrawn and replaced by `CVE-2026-65094`:

```markdown
| **Revision** | **Date** | **Description** |
| ------------ | -------- | --------------- |
| 1.0.0 | 2026-07-28 | Initial Release |
| 2.0.0 | 2026-07-28 | CVE-2025-33209 has been withdrawn and replaced by CVE-2026-65094 |
```

Sources: `2026/5815/5815.md:47-53`, `2026/5815/5815.json:73-84`

### 2. Added CVEs After Publication
Advisories can be amended months after initial release to incorporate newly discovered vulnerabilities affecting the same product tree. A notable example is bulletin 5712 (NVIDIA Megatron LM), which was initially published on `2025-11-11` with `CVE-2025-23357`, and later updated on `2026-02-03` to add `CVE-2026-24149`.

```mermaid
graph TD
    Start["Bulletin Initial Publication"] -->|Release Date: 2025-11-11| InitialState["Contains CVE-2025-23357"]
    InitialState -->|Amendment Event: 2026-02-03| MutationState["Post-Publication Amendment"]
    MutationState -->|Append Record| UpdatedState["Added CVE-2026-24149 & Update Current Release Date"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```

*Diagram 2: State Transition Flow for Post-Publication CVE Additions and Bulletin Amendments.*

Sources: `2025/README.md:16`, `2025/5712/5712.md:1-15`

---

## Summary of Tracking Semantics

| Tracking Field / Concept | CSAF JSON Path | Markdown Section / Element | Semantics & Purpose |
|--------------------------|----------------|----------------------------|---------------------|
| **Document Version** | `document.tracking.version` | Revision History table `Revision` column | Semantic version (e.g., `1.0.0`, `2.0.0`) tracking document edits. |
| **Document Status** | `document.tracking.status` | Header metadata | Indicates publication lifecycle (e.g., `final`). |
| **Initial Date** | `document.tracking.initial_release_date` | Date under bulletin title | Immutable timestamp of first public release. |
| **Current Date** | `document.tracking.current_release_date` | "Updated YYYY-MM-DD" string | Timestamp of the most recent revision. |
| **Revision Entries** | `document.tracking.revision_history` | `### Revision History` table | Audit trail of changes, corrections, and CVE substitutions. |

Sources: `2026/5815/5815.json:62-87`, `2026/5815/5815.md:3-53`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2026/5815/5815.json](2026/5815/5815.json)
- [2026/5815/5815.json.sha256](2026/5815/5815.json.sha256)
- [2026/5815/5815.md](2026/5815/5815.md)
- [2026/5815/5815.md.sha256](2026/5815/5815.md.sha256)
- [2026/5815/CVE-2026-65094.json](2026/5815/CVE-2026-65094.json)
- [2026/5815/CVE-2026-65094.json.sha256](2026/5815/CVE-2026-65094.json.sha256)
- [2026/5815/README.md](2026/5815/README.md)
- [2026/5857/5857.json](2026/5857/5857.json)
- [2026/5857/5857.json.sha256](2026/5857/5857.json.sha256)
- [2026/5857/5857.md](2026/5857/5857.md)
- [2026/5857/5857.md.sha256](2026/5857/5857.md.sha256)
- [2026/5861/5861.json](2026/5861/5861.json)
- [2026/5861/5861.json.sha256](2026/5861/5861.json.sha256)
- [2026/5861/5861.md](2026/5861/5861.md)
- [2026/5861/5861.md.sha256](2026/5861/5861.md.sha256)
- [2026/5886/5886.json](2026/5886/5886.json)
- [2026/5886/5886.json.sha256](2026/5886/5886.json.sha256)
- [2026/5886/5886.md](2026/5886/5886.md)
- [2026/5886/5886.md.sha256](2026/5886/5886.md.sha256)
- [2026/Acknowledgments.md](2026/Acknowledgments.md)
- [2026/CVE_index.csv](2026/CVE_index.csv)
- [2026/CVE_index.html](2026/CVE_index.html)
- [2026/CVE_index.md](2026/CVE_index.md)
- [2026/README.md](2026/README.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and scope

This page defines repository terms used to read NVIDIA security bulletins, CSAF advisories, CVE records, checksums, and yearly indexes. It describes the published artifacts and their relationships; the repository is a publication channel, not an application runtime or security-advisory processing service. [SECURITY.md:29-35]()

Sources: [SECURITY.md:29-35]()

## Advisory terms

| Term | Meaning in this repository |
|---|---|
| **PSIRT** | NVIDIA Product Security Incident Response Team. The team handles vulnerability reports, validates severity, and publishes fixes or advisory-content corrections as appropriate. In CSAF metadata, the publisher is named `NVIDIA Product Security`, and the tracking generator is identified as `NVIDIA PSIRT`. [SECURITY.md:27-27]() [2026/5815/5815.json:54-68]() |  
| **CSAF 2.0** | Common Security Advisory Framework version 2.0, the machine-readable advisory format used for bulletin JSON such as `5815.json`. Its document metadata includes tracking, distribution, publisher, and severity; advisory data also includes a `product_tree` and vulnerability information. [2026/5815/5815.json:2-14]() [2026/5815/5815.json:54-89]() |  
| **CVE Record Format 5.1** | The supplementary, machine-readable CVE record format used for per-CVE JSON files. The repository’s bulletin README describes its CVE JSON artifact as the “Mitre standard representation” for the CVE. The supplied files identify this artifact type but do not expose a CVE record’s schema or version fields. [2026/5815/README.md:5-12]() |  
| **CWE** | Common Weakness Enumeration. Bulletins use CWE identifiers to classify the weakness associated with a CVE; for example, bulletin 5815 associates `CWE-123` with its CVE. The Markdown bulletin describes its weakness descriptions as using CWE. [2026/5815/5815.md:11-17]() |  
| **CVSS v3.1 vector** | A compact representation of CVSS metrics, such as `CVSS:3.1/AV:A/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:H`. The vector is published with a base score and severity in bulletin details and is also represented in the yearly CVE index. [2026/5815/5815.md:13-17]() [2026/CVE_index.md:3-5]() |  
| **TLP:WHITE** | A Traffic Light Protocol distribution label recorded in the CSAF `document.distribution.tlp` object. Bulletin 5815 sets `label` to `WHITE` and provides a TLP reference URL. [2026/5815/5815.json:9-14]() |  
| **`product_tree`** | The CSAF structure that identifies products addressed by the advisory. In bulletin 5815, nested branches contain product names, `product_id` values, and CPE identifiers. Consumers can use these identifiers to relate vulnerability status to products. [2026/5815/5815.json:89-113]() |  
| **`product_status`** | CSAF vulnerability data that associates products with a status such as `known_affected` or `fixed`. These status names describe whether the product is affected or fixed for the vulnerability; they are distinct from the product’s identity in `product_tree`. The supplied excerpt does not include the `product_status` portion of bulletin 5815’s JSON. [2026/5815/5815.json:89-113]() |  
| **Remediation / `vendor_fix`** | A remediation communicates an action or update that addresses a vulnerability. `vendor_fix` is a CSAF remediation category for a vendor-provided fix. The Markdown bulletin presents update guidance as affected versions and an updated version—for example, VIRTIO-Net versions and their corresponding fixed versions. [2026/5815/5815.md:21-30]() |  
| **CPE** | Common Platform Enumeration identifier used to identify a product in machine-readable form. Bulletin 5815 places CPE strings under `product_identification_helper.cpe` for product-tree entries. [2026/5815/5815.json:96-103]() |  
| **Bulletin ID** | The numeric identifier used to name a bulletin’s directory and its principal Markdown and CSAF files. In bulletin 5815, the CSAF tracking `id` is `5815`, and the directory README lists `5815.md` and `5815.json`. Yearly catalogs use the same identifier to link to the bulletin. [2026/5815/5815.json:70-72]() [2026/5815/README.md:5-10]() [2026/README.md:3-6]() |  
| **SHA-256 sidecar** | A companion file containing the SHA-256 digest for a published artifact. The bulletin README names sidecars such as `5815.md.sha256` and `5815.json.sha256`; the Markdown sidecar contains a hexadecimal digest. Consumers can calculate a digest for a downloaded artifact and compare it with the sidecar value to check for a mismatch. [2026/5815/README.md:5-12]() [2026/5815/5815.md.sha256:1-1]() |  
| **Aggregate severity** | The bulletin-level qualitative severity recorded in CSAF under `document.aggregate_severity`. Bulletin 5815 records `CRITICAL`; individual CVEs also have their own scores and severities in the bulletin’s details. [2026/5815/5815.json:2-6]() [2026/5815/5815.md:15-17]() |  
| **Acknowledgments** | Credit for researchers or organizations that helped identify vulnerabilities. A yearly acknowledgment page maps a credited party and CVE to its CSAF file and Markdown bulletin. A bulletin may also include an `Acknowledgements` section with a CVE-specific credit. [2026/Acknowledgments.md:3-10]() [2026/5886/5886.md:36-38]() |  
| **`CVE_index`** | A yearly catalog of CVEs and related vulnerability metadata. The 2026 index formats expose CVE, CVSS, severity, vector, CWE, bulletin, affected product, affected version, and fixed-version columns. Multiple rows can represent the same CVE across product/version entries. [2026/CVE_index.md:1-8]() [2026/CVE_index.csv:1-9]() [2026/CVE_index.html:29-40]() |  
| **LTS branch** | A long-term-support product line identified separately from GA in product and version data. For example, the index lists BlueField and ConnectX products with `LTS22`, `LTS23`, and `LTS24` designations and their own affected-version boundaries. [2026/CVE_index.csv:2-9]() |  
| **vGPU** | Virtual GPU, a product or deployment term relevant to GPU security advisories. The supplied excerpts do not include a vGPU product entry or define its repository-specific product naming; consult the relevant bulletin’s product data when interpreting a specific vGPU advisory. |  
| **GSP** | GPU System Processor, a GPU-related term that may appear in product or advisory material. The supplied excerpts do not define a repository-specific GSP product identifier or describe its handling in an advisory. |  
| **DCGM** | Data Center GPU Manager, a product name included in the requested repository glossary scope. The supplied excerpts do not show a DCGM bulletin or its product/version data, so this page does not infer its advisory-specific identifiers. |  

Sources: [SECURITY.md:27-35]() [2026/5815/5815.json:2-14]() [2026/5815/5815.json:54-113]() [2026/5815/5815.md:11-30]() [2026/5815/README.md:5-12]() [2026/5815/5815.md.sha256:1-1]() [2026/Acknowledgments.md:3-10]() [2026/5886/5886.md:36-38]() [2026/CVE_index.md:1-8]() [2026/CVE_index.csv:1-9]() [2026/CVE_index.html:29-40]()

## How advisory concepts map to repository artifacts

The public-facing concepts are represented by named files and JSON fields. A bulletin ID ties together a Markdown bulletin, CSAF JSON, per-CVE records, and checksum sidecars; yearly files provide catalogs and indexes. The diagram uses `5815` as a concrete example. [2026/5815/README.md:1-12]() [2026/5815/5815.json:62-87]() [2026/README.md:3-6]() [2026/CVE_index.md:1-5]()

**Diagram: Bulletin concepts mapped to published file and field names**

```mermaid
flowchart LR
    N_Bulletin["Bulletin 5815"] --> F_Readme["2026/5815/README.md"]
    F_Readme --> F_Markdown["2026/5815/5815.md"]
    F_Readme --> F_Csaf["2026/5815/5815.json"]
    F_Readme --> F_Cve["2026/5815/CVE-2026-65094.json"]
    F_Readme --> F_Sha["*.sha256 sidecars"]
    F_Csaf --> J_Tracking["document.tracking.id"]
    F_Csaf --> J_Tlp["document.distribution.tlp"]
    F_Csaf --> J_Tree["product_tree"]
    F_Csaf --> J_Status["vulnerability.product_status"]
    F_Csaf --> J_Remedies["vulnerability.remediations"]
    F_Markdown --> N_Human["Details and Security Updates"]
    F_Cve --> N_Record["Per-CVE record"]
    Y_Readme["2026/README.md"] --> F_Markdown
    Y_Index["2026/CVE_index.md"] --> F_Cve
```

Sources: [2026/5815/README.md:1-12]() [2026/5815/5815.json:9-14]() [2026/5815/5815.json:62-113]() [2026/5815/5815.md:11-30]() [2026/README.md:3-6]() [2026/CVE_index.md:1-5]()

## Product and vulnerability data flow

A reader can begin with a human-readable bulletin or a yearly index, then follow the bulletin ID or CVE link to the advisory artifacts. In the CSAF representation, the product tree identifies products, while vulnerability status and remediation data describe affected and fixed products. The supplied CSAF excerpt shows the product-tree structure but not the later vulnerability-status and remediation objects; the latter are included here as schema terms, not as claims about the displayed excerpt. [2026/README.md:3-6]() [2026/CVE_index.md:3-5]() [2026/5815/5815.json:89-113]() [SECURITY.md:55-57]()

**Diagram: Natural-language product guidance mapped to CSAF and index entities**

```mermaid
flowchart LR
    N_Product["VIRTIO-Net LTS25"] --> J_ProductName["product.name"]
    J_ProductName --> J_ProductId["product.product_id"]
    J_ProductId --> J_Cpe["product_identification_helper.cpe"]
    J_ProductId --> J_Tree["product_tree"]
    J_Tree --> J_Status["product_status"]
    N_Affected["Affected versions before 25.10.2"] --> M_Updates["5815.md Security Updates"]
    M_Updates --> N_Fixed["25.10.2 or newer"]
    J_Status --> N_Affected
    J_Status --> N_Fixed
    N_Cve["CVE-2026-65094"] --> F_Cve["CVE-2026-65094.json"]
    N_Cve --> I_Cve["CVE_index CVE column"]
    I_Cve --> I_Product["Affected Product and Affected Version"]
    I_Product --> I_Fixed["Fixed In"]
```

Sources: [2026/5815/5815.json:89-113]() [2026/5815/5815.md:21-30]() [2026/5815/README.md:11-12]() [2026/CVE_index.md:3-5]() [SECURITY.md:55-57]()

## Integrity, indexes, and cross-references

A sidecar is named for the artifact it checks, with `.sha256` appended—for example, `5815.md.sha256`. The per-bulletin README enumerates the Markdown, CSAF, CVE, and checksum artifacts. Year-level catalogs and indexes provide additional paths from bulletin IDs or CVEs back to those artifacts. Consumers should treat the bulletin artifacts and their sidecars as a related set and check that downloaded content matches its published digest. [2026/5815/README.md:5-12]() [2026/5815/5815.md.sha256:1-1]() [2026/README.md:3-6]() [2026/CVE_index.md:3-5]()

Sources: [2026/5815/README.md:5-12]() [2026/5815/5815.md.sha256:1-1]() [2026/README.md:3-6]() [2026/CVE_index.md:3-5]()
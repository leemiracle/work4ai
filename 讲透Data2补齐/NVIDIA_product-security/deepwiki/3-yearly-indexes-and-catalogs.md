<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/product-security · page 3 Yearly Indexes and Catalogs · fetched 2026-11-22 -->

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


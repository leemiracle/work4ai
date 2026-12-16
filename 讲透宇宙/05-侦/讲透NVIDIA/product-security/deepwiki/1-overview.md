<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/product-security · page 1 Overview · fetched 2026-11-24 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/product-security · page 2 Advisory Data Formats · fetched 2026-11-22 -->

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


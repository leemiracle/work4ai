<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/product-security · extra page Latest Bulletins (5914-5929) · fetched 2026-11-24 -->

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


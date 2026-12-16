<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/product-security · extra page AI/ML Software Bulletins · fetched 2026-11-22 -->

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


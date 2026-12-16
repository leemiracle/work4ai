<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/product-security · page 6 Glossary · fetched 2026-11-24 -->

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
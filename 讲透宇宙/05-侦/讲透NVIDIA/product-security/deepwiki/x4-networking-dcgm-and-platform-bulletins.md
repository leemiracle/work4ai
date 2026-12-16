<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/product-security · extra page Networking, DCGM and Platform Bulletins · fetched 2026-11-24 -->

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


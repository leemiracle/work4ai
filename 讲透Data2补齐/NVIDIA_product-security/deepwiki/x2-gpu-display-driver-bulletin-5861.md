<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/product-security · extra page GPU Display Driver Bulletin 5861 · fetched 2026-11-22 -->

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


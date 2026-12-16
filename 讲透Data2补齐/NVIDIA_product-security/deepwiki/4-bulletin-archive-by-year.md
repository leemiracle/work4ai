<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/product-security · page 4 Bulletin Archive by Year · fetched 2026-11-22 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo HackUnderway/SearchPhone · page 6 Project & Community · fetched 2026-11-19 -->

# Project & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



SearchPhone is an open-source OSINT tool maintained by **Hack Underway** [README.md:1-5](). It is designed to provide security researchers and investigators with a unified interface for phone number intelligence gathering. The project emphasizes transparency, community support, and collaborative development.

### Project Status & Authorship
The project was created and is currently led by **Victor Bancayan**, CEO at Hack Underway [README.md:117-117](). It is actively maintained to ensure compatibility with various Linux distributions (Kali, Parrot, BackBox, Arch) and Windows 11 [README.md:85-93]().

### Community Structure
The following diagram maps the community and support entities to the relevant communication and funding channels defined in the repository.

**Community Engagement Model**
```mermaid
graph TD
    subgraph "Support & Communication"
        Email["info@hackunderway.com"]
        Platform["Enterprise Mode (hackunderway.io)"]
    end

    subgraph "Social & Author Presence"
        VB["Victor Bancayan (JeyZeta)"]
        YT["YouTube (@JeyZetaOficial)"]
        FB["Facebook (HackUnderway)"]
    end

    subgraph "Code & Licensing"
        Repo["GitHub (HackUnderway/SearchPhone)"]
        Lic["MIT License"]
    end

    VB --> Repo
    Repo --> Lic
    VB --> Email
    VB --> Platform
```
**Sources:** [README.md:109-117](), [README.md:121-140](), [LICENSE:1-3]()

---

## 6.1 License
SearchPhone is released under the **MIT License**, granting users extensive permissions to use, modify, and distribute the software, provided the original copyright notice is maintained. The copyright is held by **Hack Underway (2024)** [LICENSE:1-3]().

For a full breakdown of the legal permissions and the warranty disclaimer, see [License](#6.1).

**Sources:** [LICENSE:1-21](), [README.md:111-113]()

---

## 6.2 Contributing & Support
The project is open to partners and community contributions [README.md:83-83](). Support is handled primarily via email, while financial sustainability is managed through multiple verified funding channels.

### Funding & Sustainability
The project utilizes the `.github/FUNDING.yml` configuration to centralize support options.

**Funding Entity Mapping**
```mermaid
graph LR
    subgraph "Codebase Configuration"
        FundingFile[".github/FUNDING.yml"]
    end

    subgraph "External Providers"
        GH["GitHub Sponsors (HackUnderway)"]
        PAT["Patreon (HackUnderway)"]
        BMC["Buy Me a Coffee (hackunderway)"]
        KF["Ko-fi (hackunderway)"]
    end

    FundingFile --> GH
    FundingFile --> PAT
    FundingFile --> BMC
    FundingFile --> KF
```
**Sources:** [.github/FUNDING.yml:1-5](), [README.md:134-146]()

### Support Channels
*   **Technical Support:** Inquiries regarding bugs or suggestions should be directed to `info@hackunderway.com` [README.md:109-109]().
*   **Enterprise OSINT:** Professional workflows and Maltego-inspired visual graphs are available via the Hack Underway Enterprise Mode platform [README.md:121-130]().

For details on how to contribute or access social links, see [Contributing & Support](#6.2).

**Sources:** [README.md:108-109](), [README.md:121-140](), [.github/FUNDING.yml:1-5]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-Omniverse/PhysX · page 6 Additional Resources · fetched 2026-11-12 -->

# Additional Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/Bug_report.md
- CONTRIBUTING.md
- blast/README.md

</details>



This page provides links to external documentation, community support channels, and technical resources for the NVIDIA PhysX and Blast SDKs.

## External Documentation

The primary source for high-level guides and conceptual documentation is hosted on GitHub Pages.

*   **Blast SDK Documentation**: [https://nvidia-omniverse.github.io/PhysX/blast/index.html](https://nvidia-omniverse.github.io/PhysX/blast/index.html)
    *   Covers the three-tier architecture (Low-level, Tk, Ext).
    *   Includes authoring guides and serialization details.
    *   Sources: [blast/README.md:3-3]()

## Community and Support

For technical questions, bug reports, and feature requests, the following channels are available:

### GitHub Discussions
The repository uses GitHub Discussions for general questions and troubleshooting. Users are encouraged to search existing discussions before opening new ones.
*   **Link**: [https://github.com/NVIDIA-Omniverse/PhysX/discussions/](https://github.com/NVIDIA-Omniverse/PhysX/discussions/)
*   Sources: [CONTRIBUTING.md:74-76](), [.github/ISSUE_TEMPLATE/Bug_report.md:12-12]()

### Discord
Real-time technical support and community interaction happen on the NVIDIA Omniverse Discord.
*   **Channel**: #physics
*   **Invite**: [https://discord.com/invite/XWQNJDNuaC](https://discord.com/invite/XWQNJDNuaC)
*   Sources: [CONTRIBUTING.md:79-79](), [.github/ISSUE_TEMPLATE/Bug_report.md:12-12]()

### Bug Reporting
Official bug reports should be submitted via GitHub Issues using the provided template.
*   **Link**: [https://github.com/NVIDIA-Omniverse/PhysX/issues](https://github.com/NVIDIA-Omniverse/PhysX/issues)
*   **Requirements**: Reports must include Library/Version, OS, steps to trigger, and a code snippet.
*   Sources: [CONTRIBUTING.md:3-11](), [.github/ISSUE_TEMPLATE/Bug_report.md:15-38]()

## Contribution Resources

Developers looking to contribute code must adhere to the Developer Certificate of Origin (DCO) process.

### Developer Certificate of Origin (DCO)
Every commit must be "signed-off" to certify the original work or right to submit under the project's license.
*   **Command**: `git commit -s -m "Commit message"`
*   **Result**: Appends `Signed-off-by: Name <email>` to the message.
*   Sources: [CONTRIBUTING.md:29-42]()

### Contribution Workflow

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        BugFound["User finds a bug"]
        DocIssue["User finds doc error"]
        FixWritten["User writes a fix"]
    end

    subgraph "Code Entity Space (GitHub/Git)"
        Issue["GitHub Issue"]
        PR["Pull Request"]
        SignOff["git commit --signoff"]
        
        BugFound --> Issue
        DocIssue --> Issue
        FixWritten --> SignOff
        SignOff --> PR
    end

    style Issue stroke-dasharray: 5 5
    style PR stroke-dasharray: 5 5
```
Sources: [CONTRIBUTING.md:3-38]()

## Technical Reference Summary

### Build Output Locations
After running the build scripts, the SDK binaries and headers are organized into specific directories based on the target OS and configuration.

| Platform | Script | Output Path (Release) |
| :--- | :--- | :--- |
| **Windows** | `build.bat` | `_build\windows-x86_64\release\blast-sdk` |
| **Linux** | `./build.sh` | `_build/linux-x86_64/release/blast-sdk` |

Sources: [blast/README.md:7-14]()

### System Interaction Map

This diagram bridges the high-level community interaction with the underlying repository management.

```mermaid
graph LR
    subgraph "External Interaction"
        "Discord_Channel"["#physics Discord"]
        "GH_Discussions"["GitHub Discussions"]
        "GH_Issues"["GitHub Issues"]
    end

    subgraph "Repository Management"
        "CONTRIBUTING_MD"["CONTRIBUTING.md"]
        "BUG_TEMPLATE"["Bug_report.md"]
        "DCO_Check"["Developer Certificate of Origin"]
    end

    "GH_Issues" --> "BUG_TEMPLATE"
    "GH_Issues" --> "DCO_Check"
    "CONTRIBUTING_MD" --> "GH_Discussions"
    "CONTRIBUTING_MD" --> "Discord_Channel"
```
Sources: [CONTRIBUTING.md:1-80](), [.github/ISSUE_TEMPLATE/Bug_report.md:1-50]()

---


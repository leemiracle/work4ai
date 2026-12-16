<!-- source: DeepWiki mcp.deepwiki.com · repo LiLittleCat/awesome-free-chatgpt · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This wiki provides a comprehensive guide to the **Awesome Free ChatGPT** repository, a curated collection of free resources for accessing ChatGPT and other AI language models without cost barriers. If you're looking for information about specific mirror sites, see [ChatGPT Mirrors](#2), and for alternative AI models, see [ChatGPT Alternatives](#3).

## Repository Purpose and Scope

The Awesome Free ChatGPT repository serves as an extensive directory of resources focused on democratizing access to advanced AI language models. Its primary goals are to:

1. Catalog free or low-restriction ChatGPT mirror sites (currently 312+)
2. Categorize these mirrors using a consistent classification system
3. Provide alternative AI platform options beyond ChatGPT
4. Share resources for building custom ChatGPT interfaces
5. Offer relevant tools and guides for prompt engineering and AI utilization

## Repository Structure

The repository has a straightforward organization centered around maintaining an up-to-date catalog of free AI resources.

```mermaid
graph TD
    Root["Awesome Free ChatGPT Repository"]
    
    Content["Content Files"]
    Tools["Utility Tools"]
    Meta["Repository Metadata"]
    
    Root --> Content
    Root --> Tools
    Root --> Meta
    
    Content --> README["README.md (Chinese)"]
    Content --> README_EN["README_en.md (English)"]
    Content --> URLS["urls.json"]
    
    Tools --> Convert["convert.py"]
    
    Meta --> License["LICENSE (MIT)"]
    Meta --> Gitignore[".gitignore"]
    
    README -- "content source" --> Convert
    Convert -- "extracts & processes" --> URLS
    README_EN -- "alternative format" --> README
```

Sources: [README.md](), [README_en.md](), [urls.json]()

### Key Components

| Component | Description | Purpose |
|-----------|-------------|---------|
| README.md | Primary content file (Chinese) | Main repository of mirror sites and resources |
| README_en.md | Translated content file (English) | Provides English language access to the content |
| urls.json | Generated URL list | Clean, machine-readable format of all URLs |
| convert.py | URL extraction utility | Processes README.md to generate urls.json |

The core functionality centers around the README files which contain manually curated lists of mirror sites and additional resources, organized by their access requirements and capabilities.

## Mirror Classification System

To help users quickly identify suitable resources, the repository employs a comprehensive tagging system that categorizes mirror sites across multiple dimensions.

```mermaid
graph TD
    Mirror["ChatGPT Mirror Site"]
    
    Mirror --> Access["Access Type"]
    Mirror --> Features["Features"]
    Mirror --> Network["Network Requirements"]
    Mirror --> AddDate["Addition Date"]
    
    Access --> Free["🆓 Completely Free"]
    Access --> Quota["🔓 Free Quota"]
    Access --> Login["🔒 Requires Login"]
    Access --> ApiKey["🔑 Requires API Key"]
    Access --> Payment["💰 Requires Payment"]
    Access --> Follow["👀 Requires Following"]
    
    Features --> GPT4["💪 GPT-4 Support"]
    Features --> Tools["🧰 Multiple Models/Tools"]
    
    Network --> International["🌎 International Network"]
    Network --> Domestic["Domestic Access"]
```

Sources: [README.md:46-59]()

### Classification Details

The repository uses a consistent set of emoji icons to visually tag each mirror site:

| Icon | Classification | Description |
|------|----------------|-------------|
| 🆓 | Completely Free | No registration or payment required |
| 🔓 | Free Quota | Limited free usage, may require registration |
| 🔒 | Requires Login | Account creation mandatory |
| 🔑 | Requires API Key | OpenAI or other provider API key needed |
| 💰 | Requires Payment | Paid service |
| 👀 | Requires Following | Need to follow social media account |
| 💪 | Supports GPT-4 | Access to advanced GPT-4 capabilities |
| 🧰 | Multiple Models/Tools | Offers more than just ChatGPT |
| 🌎 | International Network | VPN or global internet access required |

This classification system enables users to quickly filter mirror sites based on their specific needs and constraints, such as finding completely free options or identifying sites that provide access to GPT-4 capabilities.

## Content Organization

The repository organizes its content into several key sections, making it easy for users to navigate to the specific resources they need.

```mermaid
graph TD
    README["README.md\n(Primary Content Repository)"]
    
    README --> Mirrors["ChatGPT Mirrors\n(312+ Sites)"]
    README --> Alternatives["ChatGPT Alternatives\n(19 platforms)"]
    README --> Resources["Supporting Resources"]
    
    Mirrors --> Free["🆓 Free Mirrors\n(118+ sites)"]
    Mirrors --> Quota["🔓 Free Quota\n(21+ sites)"]
    Mirrors --> Login["🔒 Requires Login\n(97+ sites)"]
    Mirrors --> ApiKey["🔑 Requires API Key\n(18+ sites)"]
    Mirrors --> Payment["💰 Requires Payment\n(5+ sites)"]
    Mirrors --> Follow["👀 Requires Following\n(8+ sites)"]
    
    Resources --> BuildOwn["Resources for Building\nCustom ChatGPT Mirrors"]
    Resources --> Prompt["Prompt Engineering\nResources"]
    Resources --> SelfBuilt["Self-Built\nContent Libraries"]
    Resources --> Dev["Developer Tools"]
    
    Alternatives --> Commercial["Commercial Services\n(Microsoft, Google, etc.)"]
    Alternatives --> OpenSource["Open-Source Alternatives"]
    Alternatives --> Regional["Regional LLMs\n(Chinese models, etc.)"]
```

Sources: [README.md:29-42](), [README.md:44-1318](), [README.md:1572-1593](), [README.md:1597-1627]()

## Data Processing System

The repository includes a simple but effective data processing mechanism to extract and format the URLs from the README files.

```mermaid
flowchart LR
    A["README.md\n(Primary Content)"] --> |"Manual Updates"| B["Curated URL List\n(312+ mirror sites)"]
    B --> |"Runs convert.py"| C["URL Extraction\n& Processing"]
    C --> |"Generates"| D["urls.json\n(Clean URL List)"]
    A --> |"Translated to"| E["README_en.md\n(English Version)"]
    
    subgraph "User Consumption"
        F["Web Browsers"] --> |"Access"| A
        F --> |"Access"| E
        G["Automated Tools"] --> |"Consume"| D
    end
```

Sources: [convert.py](), [urls.json]()

The process works as follows:
1. Mirror sites and resources are manually added to README.md
2. The convert.py script extracts all URLs from README.md
3. Extracted URLs are processed, deduplicated, and formatted
4. A clean, structured list of URLs is generated in urls.json
5. The README_en.md file is maintained as an English translation

This approach provides both human-readable documentation (README files) and machine-consumable data (urls.json) for automated tools or API consumers.

## User Interaction Pathways

Users can interact with the repository in multiple ways depending on their specific needs and technical abilities.

```mermaid
flowchart LR
    User([User]) --> |"Visits Repository"| Repo["GitHub Repository"]
    
    Repo --> |"Browses"| README["README.md/\nREADME_en.md"]
    README --> |"Selects"| Paths["Access Pathways"]
    
    Paths --> Path1["Direct Mirror Use\n(312+ options)"]
    Paths --> Path2["Alternative AI\nPlatforms"]
    Paths --> Path3["Self-Hosted\nSolution"]
    Paths --> Path4["Developer\nIntegration"]
    
    Path1 --> |"Free, immediate access"| Usage1["Casual AI Chat\nUsage"]
    Path2 --> |"Platform-specific features"| Usage1
    Path3 --> |"Uses build resources"| Usage2["Custom Deployment\nw/ Personal API keys"]
    Path4 --> |"Uses developer tools"| Usage3["AI-Enhanced\nDevelopment"]
```

Sources: [README.md:7-17](), [README.md:1597-1627]()

### Common User Pathways

| Pathway | Description | Typical User |
|---------|-------------|--------------|
| Direct Mirror Use | Immediate access to ChatGPT-like functionality through mirror sites | Casual users seeking quick AI access |
| Alternative AI Platforms | Using non-OpenAI alternatives like Claude or regional models | Users exploring different AI capabilities |
| Self-Hosted Solution | Building custom ChatGPT interfaces using provided resources | Developers with API access seeking customization |
| Developer Integration | Utilizing AI in development workflows using suggested tools | Software developers integrating AI into projects |

## Contribution Process

The repository maintains its value through community contributions, with a structured process for adding new resources or reporting issues.

```mermaid
flowchart TD
    Contributor([Contributor]) --> |"Identifies new mirror\nor broken link"| Issues["GitHub Issues"]
    
    Issues --> AddMirror["Add Mirror Site\nTemplate"]
    Issues --> ReportBroken["Report Invalid Site\nTemplate"]
    
    AddMirror --> Review["Repository Owner\nReview"]
    ReportBroken --> Review
    
    Review --> |"Approved"| Update["Update README.md"]
    Update --> Run["Run convert.py"]
    Run --> CommitPush["Commit and Push\nChanges"]
    
    CommitPush --> NewVersion["Updated Repository\nVersion"]
```

Sources: [README.md:11-15]()

The repository encourages user contributions through:
- Adding new mirror sites via issue templates
- Reporting invalid/broken links
- Suggesting improvements to the classification system
- Recommending additional resources for inclusion

## Summary

The Awesome Free ChatGPT repository serves as a comprehensive resource for accessing AI language models without cost barriers. It provides:

1. An extensive, categorized collection of 312+ ChatGPT mirror sites
2. A consistent classification system to help users find appropriate resources
3. Alternative AI platforms for those seeking non-OpenAI options
4. Resources for building custom solutions or integrating AI into workflows
5. A simple but effective data processing system for maintaining structured URL lists

For more specific information on ChatGPT mirrors, see [ChatGPT Mirrors](#2), and for alternative AI options, see [ChatGPT Alternatives](#3). Technical details on how the repository processes data can be found in [Technical Implementation](#5).

---


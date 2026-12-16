# Page: Overview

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

# Page: ChatGPT Mirrors

# ChatGPT Mirrors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [urls.json](urls.json)

</details>



## Purpose and Scope

This document provides a comprehensive overview of ChatGPT mirror sites cataloged in the Awesome Free ChatGPT repository. ChatGPT mirrors are alternative access points to ChatGPT or similar AI language model capabilities, often providing free or simplified access without requiring an OpenAI account or subscription. This page explains what these mirrors are, how they're classified, and how to use them.

For information about ChatGPT alternatives that are not mirrors (like other AI platforms), see [ChatGPT Alternatives](#3). For details on building your own mirror, see [Building Custom ChatGPT Mirrors](#4.1).

Sources: [README.md:7-9](), [README_en.md:7-9]()

## What Are ChatGPT Mirrors?

ChatGPT mirrors are third-party websites or services that provide access to ChatGPT or ChatGPT-like functionality, often by:

1. Wrapping around OpenAI's API
2. Using similar large language models
3. Creating custom interfaces to access ChatGPT capabilities

These mirrors serve several purposes:
- Providing free access to otherwise paid services
- Offering enhanced features not available in the original ChatGPT
- Bypassing regional restrictions
- Simplifying access without requiring account creation

The repository currently tracks over 312 mirror sites, each with different features, access requirements, and capabilities.

Sources: [README.md:7-9](), [README_en.md:7-9]()

## Mirror Classification System

### Classification Diagram

```mermaid
graph TD
    subgraph "Mirror Classification System"
        Mirror["ChatGPT Mirror Site"]
        
        Mirror --> AccessType["Access Requirements"]
        Mirror --> FeatureSet["Features"]
        Mirror --> NetworkReq["Network Requirements"]
        Mirror --> AddDate["Addition Date"]
        
        AccessType --> Free["🆓 Completely Free"]
        AccessType --> Quota["🔓 Free Quota"]
        AccessType --> Login["🔒 Requires Login"]
        AccessType --> ApiKey["🔑 Requires API Key"]
        AccessType --> Payment["💰 Requires Payment"]
        AccessType --> Follow["👀 Requires Following"]
        
        FeatureSet --> GPT4["💪 GPT-4 Support"]
        FeatureSet --> MultiModel["🧰 Multiple Models/Tools"]
        
        NetworkReq --> International["🌎 International Network"]
        NetworkReq --> Domestic["Domestic Access"]
    end
```

Sources: [README.md:46-59](), [README_en.md:36-42]()

### Tag Explanation

Each mirror site in the repository is tagged with specific emoji indicators that provide quick information about its characteristics:

| Tag | Meaning | Description |
|-----|---------|-------------|
| 🆓 | Completely Free | No registration or payment required, can be used immediately |
| 🔓 | Free Quota | Offers a limited amount of free usage |
| 🔒 | Requires Login | Registration/account required to use |
| 🔑 | Requires API Key | Requires an OpenAI API key or other service key |
| 💰 | Requires Payment | Requires payment to use |
| 👀 | Requires Following | Requires following a social media account |
| 💪 | GPT-4 Support | Offers access to GPT-4 models |
| 🧰 | Multiple Models/Tools | Supports multiple AI models or additional tools |
| 🌎 | International Network | Requires international network access (VPN may be needed) |

Sources: [README.md:46-59](), [README_en.md:36-42]()

## Mirror Distribution and Organization

The repository organizes mirrors based on their access requirements, with completely free mirrors prioritized at the top of the list.

```mermaid
sankey-beta
    config showValues false
    
    Mirror["All Mirrors"] -> Free["🆓 Completely Free"]
    Mirror -> Quota["🔓 Free Quota"]
    Mirror -> Login["🔒 Requires Login"]
    Mirror -> ApiKey["🔑 Requires API Key"]
    Mirror -> Payment["💰 Requires Payment"]
    Mirror -> Follow["👀 Requires Following"]
    
    Free["🆓 Completely Free"] -> GPT4Free["With GPT-4"]
    Free -> NoGPT4Free["Without GPT-4"]
    
    Quota["🔓 Free Quota"] -> GPT4Quota["With GPT-4"]
    Quota -> NoGPT4Quota["Without GPT-4"]
    
    Login["🔒 Requires Login"] -> GPT4Login["With GPT-4"]
    Login -> NoGPT4Login["Without GPT-4"]
    
    ApiKey["🔑 Requires API Key"] -> GPT4API["With GPT-4"]
    ApiKey -> NoGPT4API["Without GPT-4"]
```

Sources: [README.md:61-312](), [README_en.md:44-568]()

## How To Use ChatGPT Mirrors

### User Interaction Pathway

```mermaid
flowchart LR
    User(["User"]) --> |"Visits Repository"| Selection["Select Mirror Site"]
    
    Selection --> |"Based on needs"| MirrorType["Choose Mirror Type"]
    
    MirrorType --> FreeMirror["🆓 Free Mirror"]
    MirrorType --> QuotaMirror["🔓 Quota Mirror"] 
    MirrorType --> LoginMirror["🔒 Login Mirror"]
    MirrorType --> KeyMirror["🔑 API Key Mirror"]
    
    FreeMirror --> |"Direct access"| Usage["Use ChatGPT\nCapabilities"]
    QuotaMirror --> |"Limited free usage"| Usage
    LoginMirror --> |"Create account"| Usage
    KeyMirror --> |"Provide API key"| Usage
    
    Usage --> Features["Access Features"]
    
    Features --> Chat["Text Chat"]
    Features --> GPT4["GPT-4 Models"]
    Features --> Tools["Additional Tools"]
    Features --> Images["Image Generation"]
```

Sources: [README.md:61-312](), [README_en.md:44-568]()

### Selection Considerations

When choosing a mirror site, consider:

1. **Access Requirements**: Choose based on whether you want immediate access (free mirrors) or have specific requirements
2. **Model Support**: If you need GPT-4 capabilities, look for mirrors with the 💪 tag
3. **Feature Set**: Some mirrors offer additional tools beyond simple chat (🧰 tag)
4. **Network Requirements**: Some mirrors require international network access (🌎 tag)
5. **Stability**: Generally, mirrors higher on the list have been verified more recently

For best results:
- Test multiple mirrors as availability and features may change
- Be cautious about entering sensitive information on any third-party mirror
- Check the repository for updates as mirrors are added or removed frequently

Sources: [README.md:9](), [README_en.md:9]()

## Free ChatGPT Mirrors

Free mirrors (🆓) are the most accessible, requiring no registration, payment, or API keys. The repository currently lists over 118 completely free mirrors.

### Notable Free Mirrors

Here is a sample of notable free mirrors that also support GPT-4:

| Website | Features | Notes |
|---------|----------|-------|
| https://heck.ai | 💪 🧰 | Completely free, no login required, supports Claude 3.7 Sonnet & GPT 4.5, unlimited free GPT-4o, DeepSeek V3 |
| https://freegpt.tech | 💪 🧰 | Free ChatGPT, supports free image generation and file uploads |
| https://link.fuckicoding.com/ | 💪 🧰 | No login required |
| https://myai.asia/ | 💪 🧰 | No login required |
| https://chat5.aiyunos.top | 💪 🧰 | No login required |

These free mirrors typically offer:
- Text-based chat capabilities
- Some level of GPT-4 access
- No usage tracking or account requirements
- Immediate access without setup

Sources: [README.md:73-118](), [README_en.md:57-115]()

## Mirrors with Advanced Features

### GPT-4 Enabled Mirrors

The repository highlights mirrors that provide access to GPT-4 models, which generally offer more advanced reasoning, better long-form content creation, and improved coding capabilities compared to GPT-3.5.

Currently, there are numerous mirrors offering GPT-4 access across different access categories:
- Free GPT-4 mirrors (no login required)
- Quota-based GPT-4 mirrors (limited free usage)
- Login-required GPT-4 mirrors
- API key required GPT-4 mirrors

For specific details about GPT-4 enabled mirrors, see [GPT-4 Enabled Mirrors](#2.3).

Sources: [README.md:73-150](), [README_en.md:57-122]()

### Multi-Model Mirrors

Some mirrors (🧰) provide access to multiple AI models beyond just ChatGPT, including:

- Claude (by Anthropic)
- Gemini (by Google)
- Grok (by xAI)
- DeepSeek models
- Open-source models like Llama
- Midjourney (for image generation)

These multi-model mirrors often serve as comprehensive AI platforms rather than simple ChatGPT mirrors.

Example multi-model mirrors include:
- https://heck.ai (supports Claude 3.7, GPT-4.5, GPT-4o, DeepSeek V3)
- https://freegpt.tech (supports multiple GPT models, image generation)
- https://kelaode.ai/ (Claude mirror with pro account)
- https://free2.nbmj.xyz/ (Midjourney capabilities)

Sources: [README.md:119-131](), [README_en.md:116-126]()

## Mirror Data Flow and URL Processing

The repository maintains an up-to-date list of mirrors through a URL processing system that extracts links from the README files and processes them into a structured format.

```mermaid
flowchart LR
    README["README.md\n(Primary Content)"] --> |"Manual Updates"| MirrorList["Mirror List\n(312+ sites)"]
    MirrorList --> |"Run convert.py"| Processing["URL Extraction\n& Processing"]
    Processing --> |"Generate"| URLJson["urls.json\n(Clean URL List)"]
    README --> |"Translate to"| ReadmeEN["README_en.md\n(English Version)"]
    
    subgraph "User Access"
        User["Repository Users"] --> |"Browse"| README
        User --> |"Browse"| ReadmeEN
        Tools["Automated Tools"] --> |"Consume"| URLJson
    end
```

The extracted URLs are stored in [urls.json]() which contains a clean list of all mirrors in a machine-readable format. This facilitates programmatic access to the mirror list for tools and scripts.

Sources: [convert.py](), [urls.json:1]()

## Contribution and Maintenance

The repository actively encourages contributions to keep the mirror list current and comprehensive:

1. **Adding new mirrors**: Users can submit new mirrors through issues
2. **Reporting dead links**: Users can report non-functioning mirrors
3. **Updates**: Regular updates are performed to verify mirror functionality

Since mirror sites may appear and disappear frequently, the repository is continuously updated with the most recent additions appearing at the top of their respective categories.

Sources: [README.md:11-15](), [README_en.md:11-15]()

## Security Considerations

When using ChatGPT mirrors, keep these security considerations in mind:

1. **Data Privacy**: Third-party mirrors may not have the same privacy safeguards as official services
2. **Sensitive Information**: Avoid entering personal or sensitive information on mirror sites
3. **API Keys**: When using mirrors that require API keys, be cautious about where you enter your credentials
4. **Content Generated**: Content generated through mirrors may have different filtering or moderation than official services

The repository explicitly warns users: "The websites listed here are from the internet, please do not enter any personal sensitive information on these websites."

Sources: [README.md:9](), [README_en.md:9]()

## Related Resources

For additional information related to ChatGPT usage, consider these related resources:

1. For alternative AI platforms that aren't mirrors, see [ChatGPT Alternatives](#3)
2. To build your own mirror, see [Building Custom ChatGPT Mirrors](#4.1)
3. To learn effective prompting techniques, see [Prompt Engineering Resources](#4.2)
4. For developer tools powered by AI, see [Developer Tools](#4.4)

Sources: [README.md:32-41](), [README_en.md:22-31]()

---

# Page: Mirror Classification System

# Mirror Classification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This document explains the tagging system used in the Awesome Free ChatGPT repository to categorize ChatGPT mirror sites. The system uses standardized emoji tags to help users quickly identify mirror sites based on access requirements, features, and network needs. For specific information about completely free mirrors, see [Free ChatGPT Mirrors](#2.2), and for details about GPT-4 capable mirrors, see [GPT-4 Enabled Mirrors](#2.3).

## Purpose of the Classification System

The Mirror Classification System provides a standardized way to label and categorize the 312+ ChatGPT mirror sites listed in the repository. Using a set of emoji-based tags, the system allows users to:

1. Quickly identify the access requirements for each mirror
2. Find mirrors with specific features such as GPT-4 support
3. Determine whether special network conditions are required
4. Identify verified sponsors and recently added mirrors

Sources: [README.md:44-59]()</a>, [README_en.md:36-42]()

## Classification Categories

The classification system organizes mirrors using the following tag categories:

```mermaid
graph TD
    Mirror["Mirror Site Entry"]
    
    Mirror --> AccessType["Access Type Tags"]
    Mirror --> Features["Feature Tags"]
    Mirror --> Network["Network Requirement Tag"]
    Mirror --> Meta["Meta Tags"]
    
    AccessType --> Free["🆓 Completely Free\n(No login or registration)"]
    AccessType --> Quota["🔓 Free Quota\n(Limited free usage)"]
    AccessType --> Login["🔒 Requires Login\n(Account creation needed)"]
    AccessType --> ApiKey["🔑 Requires API Key\n(OpenAI API key needed)"]
    AccessType --> Payment["💰 Requires Payment\n(Paid service)"]
    AccessType --> Follow["👀 Requires Following\n(Follow social media)"]
    
    Features --> GPT4["💪 Supports GPT-4\n(Advanced model access)"]
    Features --> Tools["🧰 Multiple Models/Tools\n(Beyond basic chat)"]
    
    Network --> International["🌎 International Network\n(Requires global access)"]
    
    Meta --> Sponsor["🏆 Sponsor\n(Verified sponsor)"]
    Meta --> Date["Addition Date\n(When mirror was added)"]
    
    style Mirror font-weight:bold
```

**Diagram: Mirror Classification Categories**

Sources: [README.md:49-59](), [README_en.md:36-42]()

### Access Type Tags

The most important category of tags indicates the access requirements for using the mirror site:

| Tag | Meaning | Description |
|-----|---------|-------------|
| 🆓 | Completely Free | No login required, ready to use immediately upon opening |
| 🔓 | Free Quota | Offers limited free usage (may require registration) |
| 🔒 | Requires Login | Requires creating an account and logging in |
| 🔑 | Requires API Key | Requires user's own OpenAI API key |
| 💰 | Requires Payment | Requires payment to use |
| 👀 | Requires Following | Requires following a public account or social media |

Sources: [README.md:50-55](), [README_en.md:38-40]()

### Feature Tags

These tags indicate special capabilities of the mirror site:

| Tag | Meaning | Description |
|-----|---------|-------------|
| 💪 | Supports GPT-4 | Offers access to the more advanced GPT-4 model |
| 🧰 | Multiple Models/Tools | Supports multiple AI models or additional tools beyond basic chat |

Sources: [README.md:56-57](), [README_en.md:41-42]()

### Network and Other Tags

These tags provide additional information about the mirror site:

| Tag | Meaning | Description |
|-----|---------|-------------|
| 🌎 | International Network | Requires international network access (may not be accessible in all regions) |
| 🏆 | Sponsor | Indicates a verified sponsor of the repository |

Sources: [README.md:58-59]()

## Implementation in Repository Structure

The classification system is implemented in the repository's README files using HTML tables where each mirror site is listed with its associated tags.

```mermaid
graph TD
    subgraph "README.md/README_en.md"
        TagDef["Tag Definitions Section\n(Explains meaning of each emoji tag)"]
        MirrorTable["Mirror Site Table"]
        MirrorTable --> MirrorEntry["Mirror Entry"]
        
        MirrorEntry --> EntryNum["Entry Number\n(Sequential ID)"]
        MirrorEntry --> URL["Website URL\n(Mirror address)"]
        MirrorEntry --> Tags["Tags Column\n(Applied emoji tags)"]
        MirrorEntry --> AddDate["Addition Date\n(When mirror was added)"]
        MirrorEntry --> Notes["Notes/Description\n(Additional information)"]
    end
    
    style MirrorTable font-weight:bold
    style TagDef font-weight:bold
```

**Diagram: Mirror Entry Structure in Repository**

Sources: [README.md:61-1307](), [README_en.md:44-1569]()

### Example Mirror Entry Format

Each mirror is represented as a table row with the following structure:

```
<tr>
    <td>1</td>                              <!-- Sequential number -->
    <td> <a href="URL">URL</a> </td>        <!-- Mirror website URL -->
    <td>                                    <!-- Tags applied to this mirror -->
                🏆
                🆓
                💪
                🧰
    </td>
    <td>2024-12-21</td>                     <!-- Date mirror was added -->
    <td>Optional description text</td>       <!-- Additional notes/description -->
</tr>
```

Sources: [README.md:73-87]()

## Tag Combinations and Their Significance

Mirrors are typically assigned multiple tags that together describe their complete characteristics. Common combinations include:

### Common Tag Combinations

```mermaid
flowchart TD
    Start["User Requirement"] --> NeedsFree{"Needs Free\nAccess?"}
    
    NeedsFree -->|"Yes"| FreeOptions["🆓 Completely Free Options"]
    NeedsFree -->|"No"| OtherOptions["Other Access Options"]
    
    FreeOptions --> NeedsGPT4Free{"Needs GPT-4?"}
    OtherOptions --> AccessType{"Select Access Type"}
    
    NeedsGPT4Free -->|"Yes"| FreeGPT4["🆓 + 💪\nCompletely Free with GPT-4"]
    NeedsGPT4Free -->|"No"| BasicFree["🆓\nBasic Free Mirrors"]
    
    AccessType -->|"Limited Free"| QuotaOptions["🔓\nFree Quota Options"]
    AccessType -->|"Have API Key"| APIOptions["🔑\nAPI Key Options"]
    AccessType -->|"Will Register"| LoginOptions["🔒\nLogin Required Options"]
    
    QuotaOptions --> NeedsFeatures1{"Needs Advanced\nFeatures?"}
    APIOptions --> NeedsFeatures2{"Needs Advanced\nFeatures?"}
    LoginOptions --> NeedsFeatures3{"Needs Advanced\nFeatures?"}
    
    NeedsFeatures1 -->|"Yes"| QuotaFeatures["🔓 + 💪/🧰\nQuota with Features"]
    NeedsFeatures1 -->|"No"| BasicQuota["🔓\nBasic Quota Mirrors"]
    
    NeedsFeatures2 -->|"Yes"| APIFeatures["🔑 + 💪/🧰\nAPI with Features"]
    NeedsFeatures2 -->|"No"| BasicAPI["🔑\nBasic API Mirrors"]
    
    NeedsFeatures3 -->|"Yes"| LoginFeatures["🔒 + 💪/🧰\nLogin with Features"]
    NeedsFeatures3 -->|"No"| BasicLogin["🔒\nBasic Login Mirrors"]
```

**Diagram: User Decision Flow Based on Mirror Tags**

Sources: [README.md:73-87](), [README.md:118-125](), [README.md:129-139](), [README.md:162-172](), [README.md:246-255](), [README.md:277-287]()

### Interpreting Multiple Tags

| Tag Combination | Interpretation | User Benefit |
|-----------------|----------------|--------------|
| 🆓 + 💪 | Completely free with GPT-4 support | Advanced AI capabilities without any cost or login |
| 🆓 + 🧰 | Completely free with multiple models/tools | Variety of AI tools with no barriers to access |
| 🔓 + 💪 | Free quota with GPT-4 support | Limited free access to advanced models |
| 🔒 + 💪 + 🧰 | Login required with GPT-4 and multiple tools | Full-featured platform requiring registration |
| 🔑 + 💪 | API key required with GPT-4 support | Use your own API key for advanced model access |
| 🏆 + 🆓 + 💪 | Sponsor site that's completely free with GPT-4 | Verified, reliable free service with advanced capabilities |
| Any tag + 🌎 | Requires international network access | Important for users in regions with network restrictions |

Sources: [README.md:73-87](), [README.md:118-125](), [README.md:129-139](), [README.md:162-172](), [README.md:246-255](), [README.md:277-287]()

## Using the Classification System to Find Mirrors

The classification system helps users quickly identify mirrors that meet their specific needs:

1. **For casual users seeking immediate access:**
   - Look for mirrors with the 🆓 tag
   - These require no registration or API keys

2. **For users needing GPT-4 capabilities:**
   - Filter for mirrors with the 💪 tag
   - Combine with access preferences (🆓, 🔓, 🔒, etc.)

3. **For advanced users seeking specialized tools:**
   - Search for mirrors with the 🧰 tag
   - These offer functionality beyond basic chat

4. **For users with API keys:**
   - Focus on mirrors with the 🔑 tag
   - These leverage your existing OpenAI API credentials

5. **For users with network restrictions:**
   - Pay attention to mirrors with or without the 🌎 tag
   - Choose mirrors appropriate for your region

Sources: [README.md:44-59](), [README_en.md:36-42]()

## Practical Example of Tag Application

To illustrate how the classification system works in practice, here's a section of the mirror table showing different tag combinations:

| No. | Website | Tags | Added | Description |
|-----|---------|------|-------|-------------|
| 1 | [https://heck.ai](https://heck.ai) | 🏆 🆓 💪 🧰 | 2024-12-21 | Completely free without login, supports Claude 3.7 Sonnet & GPT 4.5, unlimited GPT-4o, DeepSeek V3, etc. |
| 3 | [https://gpthi.cn](https://gpthi.cn) | 🔓 💪 🧰 | 2024-11-12 | |
| 5 | [https://link.fuckicoding.com/](https://link.fuckicoding.com/) | 🆓 💪 🧰 | 2024-07-23 | |
| 7 | [https://chatgptgratis.eu/](https://chatgptgratis.eu/) | 🆓 💪 | 2024-09-27 | |
| 17 | [https://www.zxf7460.cn/](https://www.zxf7460.cn/) | 🆓 🔓 💪 🧰 | 2024-06-13 | |
| 18 | [https://ai.myym.fun](https://ai.myym.fun) | 🆓 💪 🧰 🌎 | 2024-06-06 | |

Sources: [README.md:73-87](), [README.md:118-125](), [README.md:129-139](), [README.md:162-172](), [README.md:246-255](), [README.md:277-287]()

## Conclusion

The Mirror Classification System provides a simple yet powerful way to categorize and filter the hundreds of ChatGPT mirror sites listed in the Awesome Free ChatGPT repository. By using standardized emoji tags, the system helps users quickly identify mirrors that match their specific needs regarding access requirements, features, and network compatibility.

For more detailed information about specific categories of mirrors:
- See [Free ChatGPT Mirrors](#2.2) for mirrors tagged with 🆓
- See [GPT-4 Enabled Mirrors](#2.3) for mirrors tagged with 💪

---

# Page: Free ChatGPT Mirrors

# Free ChatGPT Mirrors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This document provides technical details about completely free ChatGPT mirrors tracked in the awesome-free-chatgpt repository. Free mirrors (denoted by the 🆓 tag) provide immediate access to AI chat capabilities without requiring login, payment, or API keys - simply visit the URL and start using the service.

For information about mirrors specifically supporting GPT-4 capabilities, see [GPT-4 Enabled Mirrors](#2.3). For understanding the overall mirror classification system, see [Mirror Classification System](#2.1).

## Mirror Classification and Identification

In the awesome-free-chatgpt repository, completely free mirrors are identified by the 🆓 tag in the mirror listings. These mirrors represent the most accessible tier of ChatGPT alternative access.

```mermaid
graph TD
    Mirror["ChatGPT Mirror Site"]
    
    Mirror --> AccessType["Access Requirements"]
    Mirror --> Features["Feature Support"]
    Mirror --> Network["Network Requirements"]
    
    AccessType --> Free["🆓 Completely Free\nNo login or payment required"]
    AccessType --> Quota["🔓 Free Quota\nLimited free usage"]
    AccessType --> Login["🔒 Requires Login\nAccount creation needed"]
    AccessType --> ApiKey["🔑 Requires API Key\nOpenAI API key needed"]
    AccessType --> Payment["💰 Requires Payment\nPaid subscription"]
    AccessType --> Follow["👀 Requires Following\nFollow social media"]
    
    Features --> GPT4["💪 GPT-4 Support\nAccess to GPT-4 model"]
    Features --> Tools["🧰 Multiple Models/Tools\nBeyond basic chat"]
    
    Network --> International["🌎 International Access\nGlobal network needed"]
    Network --> Domestic["Domestic Access\nWorks within China"]
    
    class Free primaryFocus;
    classDef primaryFocus stroke-width:4px;
```

Sources: [README.md:46-59]()

## Technical Implementation Patterns

Free ChatGPT mirrors implement several distinct architectural patterns to provide service without authentication requirements:

```mermaid
flowchart TD
    FreeMirror["Free ChatGPT Mirror\n🆓"]
    
    FreeMirror --> APIProxy["API Proxy Pattern\nHidden API Keys"]
    FreeMirror --> ModelHost["Model Hosting Pattern\nSelf-hosted LLMs"]
    FreeMirror --> AccountSharing["Account Sharing Pattern\nShared Premium Access"]
    FreeMirror --> ReverseProxy["Reverse Proxy Pattern\nRouting to Official Service"]
    
    APIProxy --> RateLimit["Rate Limiting\nRequest Caps"]
    APIProxy --> CostControl["Cost Control\nToken Limits"]
    
    ModelHost --> OpenSourceLLM["Open Source LLMs\n(e.g., Llama, Falcon)"]
    ModelHost --> FineTunedModels["Fine-tuned Models"]
    
    AccountSharing --> TokenRefresh["Token Refresh Mechanism"]
    AccountSharing --> LoadBalancing["Load Balancing"]
    
    ReverseProxy --> HeaderModification["HTTP Header Modification"]
    ReverseProxy --> SessionSimulation["Session Simulation"]
```

Most free mirrors operate as API proxies, using the following technical approach:

1. Maintain server-side API keys (typically OpenAI)
2. Present a chat interface to users
3. Proxy user requests through backend servers
4. Apply rate limiting to prevent API quota exhaustion
5. Return model responses to users without requiring authentication

These implementations solve several technical challenges:
- Hiding API keys from end users
- Implementing fair usage policies
- Preventing prompt injection attacks
- Managing operational costs

Sources: [README.md:61-1318]()

## Data Flow Architecture

The typical request flow in a free ChatGPT mirror follows this pattern:

```mermaid
sequenceDiagram
    participant User as "End User"
    participant Frontend as "Mirror Frontend"
    participant Backend as "Mirror Backend"
    participant ExternalAPI as "LLM API (e.g., OpenAI)"
    
    User->>Frontend: Submit Prompt
    Frontend->>Backend: Forward Request
    
    alt API Proxy Implementation
        Backend->>Backend: Apply Rate Limiting
        Backend->>Backend: Filter Content
        Backend->>ExternalAPI: API Request with Hidden Key
        ExternalAPI->>Backend: API Response
    else Self-hosted Model
        Backend->>Backend: Process with Local LLM
    else Account Sharing Implementation
        Backend->>Backend: Select Shared Account
        Backend->>ExternalAPI: Authorized Request
        ExternalAPI->>Backend: Original Response
    end
    
    Backend->>Frontend: Processed Response
    Frontend->>User: Display AI Response
```

Sources: [README.md:61-118]()

## Repository Tracking System

The awesome-free-chatgpt repository tracks free mirrors using a structured format in its README files:

```mermaid
graph TD
    RepoRoot["Repository Root"]
    
    RepoRoot --> READMEFile["README.md\nPrimary Content"]
    RepoRoot --> READMEENFile["README_en.md\nEnglish Translation"]
    RepoRoot --> URLSFile["urls.json\nMachine-readable Format"]
    RepoRoot --> ConvertScript["convert.py\nURL Extraction Utility"]
    
    READMEFile --> FreeMirrorSection["Free Mirror Section\n(🆓 Tagged Entries)"]
    READMEFile --> QuotaSection["Free Quota Section\n(🔓 Tagged Entries)"]
    READMEFile --> LoginSection["Login Required Section\n(🔒 Tagged Entries)"]
    READMEFile --> APIKeySection["API Key Section\n(🔑 Tagged Entries)"]
    READMEFile --> PaymentSection["Payment Required Section\n(💰 Tagged Entries)"]
    READMEFile --> FollowSection["Follow Required Section\n(👀 Tagged Entries)"]
    
    ConvertScript --> URLSFile
    READMEFile --> ConvertScript
```

Each mirror entry in the repository contains standardized metadata fields displayed in table format:

| Field | Description | Example |
|-------|-------------|---------|
| ID | Sequential identifier | 1, 2, 3... |
| URL | Mirror endpoint address | https://heck.ai |
| Classification Tags | Feature indicators | 🆓 💪 🧰 |
| Addition Date | Repository inclusion date | 2023-11-15 |
| Notes | Additional information | "Supports file upload" |

Sources: [README.md:61-1318](), [README_en.md:44-1569]()

## Free Mirror Distribution

As of the latest update, the repository tracks over 100 completely free ChatGPT mirrors. The distribution of features among these mirrors shows several distinct categories:

1. **Basic free mirrors** (🆓 only): Provide simple chat interfaces without advanced features
2. **GPT-4 capable free mirrors** (🆓 + 💪): Offer access to more advanced language models
3. **Multi-model free mirrors** (🆓 + 🧰): Support multiple AI models or additional tools
4. **International network mirrors** (🆓 + 🌎): Require global network access

## Notable Free Mirror Implementations

The following table highlights significant free mirror implementations with enhanced capabilities:

| Mirror URL | Technical Implementation | Model Support | Notable Features |
|------------|--------------------------|---------------|------------------|
| heck.ai | API proxy with web capabilities | Claude 3.7, GPT-4.5, GPT-4o | Image upload, web browsing, unlimited usage |
| freegpt.tech | Multi-model API integration | GPT-4o, various models | Image generation, file uploads |
| chat5.aiyunos.top | Advanced API proxy | Multiple models | Enhanced capabilities, stable service |
| myai.asia | Custom web interface | Various LLMs | Multi-model interface |
| link.fuckicoding.com | Advanced API integration | GPT-4 | Multiple tools and models |

Sources: [README.md:73-122]()

## Security and Stability Considerations

Free mirror implementations present specific technical considerations:

1. **API Key Security**: Mirror operators must implement secure key management
2. **Rate Limiting**: All free mirrors implement some form of request throttling
3. **Content Filtering**: Mirrors may have different content policies than official services
4. **Availability**: Free mirrors may experience intermittent downtime or capacity issues
5. **Data Privacy**: Free mirrors may not offer the same privacy protections as official services

Users should be aware that free mirrors are typically maintained by individuals or small teams, which affects their stability and longevity.

## Repository Contribution System

The repository includes a structured process for maintaining the mirror list:

1. New mirrors can be added via GitHub issues using a standardized template
2. Non-functioning mirrors can be reported through a dedicated issue template
3. The repository maintainers verify submitted mirrors before inclusion
4. URLs are automatically extracted to `urls.json` for programmatic access

Sources: [README.md:11-15]()

## Technical Limitations

Free ChatGPT mirrors typically have technical constraints including:

1. **Rate Limits**: Most implement stricter usage caps than official services
2. **Response Time**: Often slower than direct API access
3. **Reliability**: May experience more downtime than commercial services
4. **Feature Support**: Advanced features like plugins may be unsupported
5. **Model Versions**: May use older or limited model versions

This page focuses specifically on completely free mirrors requiring no login or payment. For other mirror types, see the relevant sections in [ChatGPT Mirrors](#2).

Sources: [README.md:61-1318](), [README_en.md:44-1569]()

---

# Page: GPT-4 Enabled Mirrors

# GPT-4 Enabled Mirrors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page documents ChatGPT mirrors that specifically provide access to GPT-4 capabilities, which offers more advanced reasoning, accuracy, and functionality compared to GPT-3.5. We cover how to identify these mirrors, the different access types available, and best practices for using them effectively.

For information about general ChatGPT mirrors (including those with GPT-3.5), see [ChatGPT Mirrors](#2). For details on how mirrors are classified, see [Mirror Classification System](#2.1). For completely free mirrors without login requirements, see [Free ChatGPT Mirrors](#2.2).

## Identifying GPT-4 Enabled Mirrors

In the repository, GPT-4 enabled mirrors are clearly marked with the "💪" emoji tag in the listings. This visual indicator makes it easy to quickly identify mirrors offering advanced model access.

The tagging system includes multiple attributes that can appear alongside the GPT-4 indicator:

| Tag | Meaning |
|-----|---------|
| 🆓 | Completely free, ready to use upon opening |
| 🔓 | Has free quota |
| 🔒 | Login required |
| 🔑 | API key required |
| 💰 | Payment required |
| 👀 | Promotional access (e.g., follow a channel) |
| 💪 | **Supports GPT-4** |
| 🧰 | Supports other models or functions |
| 🌎 | Requires international network access |
| 🏆 | Sponsor |

When looking for GPT-4 capabilities, focus on entries with the 💪 tag, which may appear in combination with other tags indicating access requirements.

Sources: [README.md:43-59]()

## Types of GPT-4 Mirror Access

GPT-4 enabled mirrors are categorized by their access requirements:

### Access Type Categorization

```mermaid
graph TD
    GPT4["GPT-4 Enabled Mirrors"]
    Free["🆓💪 No-Barrier\nFreely Available"]
    Quota["🔓💪 Limited\nFree Quota"]
    Login["🔒💪 Account\nRequired"]
    APIKey["🔑💪 API Key\nRequired"]
    Payment["💰💪 Payment\nRequired"]
    Promo["👀💪 Promotional\nAccess"]
    
    GPT4 --> Free
    GPT4 --> Quota
    GPT4 --> Login
    GPT4 --> APIKey
    GPT4 --> Payment
    GPT4 --> Promo
    
    Free --> FreeSites["Examples:\n- heck.ai\n- freegpt.tech\n- myai.asia"]
    Quota --> QuotaSites["Examples:\n- gpthi.cn\n- chatgpt.dairoot.cn\n- site.eqing.tech"]
    Login --> LoginSites["Examples:\n- chattools.top\n- aicnn.cn\n- free-gpt.soruxgpt.com"]
    APIKey --> APIKeySites["Examples:\n- chatplus.buzz\n- typingmind.com\n- freegpt.cc"]
    Payment --> PaymentSites["Examples:\n- smallai.sellhigh.asia"]
    Promo --> PromoSites["Examples:\n- free.ai99.asia\n- ai1.yjie.fun"]
```

Sources: [README.md:73-118](), [README.md:119-150](), [README.md:151-240](), [README.md:241-270]()

### Free GPT-4 Access (🆓💪)

These mirrors provide GPT-4 capabilities without any registration, payment, or API key requirements. They offer the lowest barrier to entry and are ideal for quick access.

Notable examples include:
- heck.ai
- freegpt.tech
- chat5.aiyunos.top
- ai.wendabao.net
- link.fuckicoding.com
- myai.asia

Sources: [README.md:73-118]()

### Free Quota Limited (🔓💪)

These mirrors offer free GPT-4 access but with usage limits, such as a certain number of queries per day or per session.

Notable examples include:
- gpthi.cn
- chatgpt.dairoot.cn
- site.eqing.tech
- newchat.hklan.top

Sources: [README.md:119-135]()

### Login Required (🔒💪)

These mirrors require user registration but provide GPT-4 access without payment.

Notable examples include:
- chattools.top
- aicnn.cn
- free-gpt.soruxgpt.com
- robotai.liujiarong.top

Sources: [README.md:151-205]()

### API Key Required (🔑💪)

These mirrors require users to provide their own OpenAI API key, which means users need an OpenAI account with API access.

Notable examples include:
- chatplus.buzz
- www.typingmind.com
- caffcat.com
- freegpt.cc

Sources: [README.md:136-150]()

### Payment Required (💰💪)

Some mirrors require payment to access GPT-4 capabilities, though they may offer competitive pricing compared to official channels.

Example:
- smallai.sellhigh.asia

Sources: [README.md:244-246]()

### Promotional Access (👀💪)

These mirrors require users to follow a social media account, subscribe to a channel, or perform another promotional action.

Examples:
- free.ai99.asia
- ai1.yjie.fun

Sources: [README.md:205-208](), [README.md:136-140]()

## Accessing and Using GPT-4 Mirrors

The following diagram illustrates the typical user journey for accessing GPT-4 capabilities through the repository:

```mermaid
sequenceDiagram
    participant User
    participant Repository as "Awesome Free ChatGPT Repository"
    participant Mirror as "GPT-4 Enabled Mirror"
    participant GPT4 as "GPT-4 Model"
    
    User->>Repository: 1. Visit repository
    Repository->>User: 2. Present mirror list with tags
    User->>Repository: 3. Filter for 💪 (GPT-4) tag
    Repository->>User: 4. Show GPT-4 enabled mirrors
    User->>Mirror: 5. Select and access mirror
    
    alt Free Mirror (🆓💪)
        Mirror->>User: 6a. Direct access to interface
    else Login Required (🔒💪)
        Mirror->>User: 6b. Request login/registration
        User->>Mirror: 7b. Provide credentials
    else API Key Required (🔑💪)
        Mirror->>User: 6c. Request OpenAI API key
        User->>Mirror: 7c. Provide API key
    end
    
    User->>Mirror: 8. Input prompt/query
    Mirror->>GPT4: 9. Forward request
    GPT4->>Mirror: 10. Return response
    Mirror->>User: 11. Display GPT-4 response
```

Sources: [README.md:43-59](), [README.md:73-240]()

## GPT-4 vs. GPT-3.5 Mirrors

When choosing between GPT-4 and GPT-3.5 mirrors, consider these key differences:

| Feature | GPT-3.5 Mirrors | GPT-4 Mirrors |
|---------|-----------------|---------------|
| Complexity handling | Good for basic tasks | Excellent for complex reasoning |
| Accuracy | Generally accurate | Higher precision and detail |
| Context understanding | Limited context window | Better contextual comprehension |
| Instruction following | May miss nuanced instructions | More precise interpretation |
| Creative generation | Good creative output | More sophisticated, nuanced content |
| Technical knowledge | Adequate for most users | More accurate technical information |
| Resource requirements | Lower server resources | Higher computational demands |
| Mirror availability | More widely available | Fewer options, may have more restrictions |

## Repository Integration System

The following diagram illustrates how GPT-4 mirrors are integrated within the repository system:

```mermaid
graph TD
    User["User"]
    Repo["Awesome-Free-ChatGPT\nRepository"]
    ReadmeFile["README.md/README_en.md"]
    MirrorTable["Mirror Table\nwith Tag System"]
    
    subgraph "Classification System"
        AccessType["Access Type\nClassification"]
        FeatureTags["Feature Tags"]
        NetworkReq["Network\nRequirements"]
    end
    
    subgraph "GPT-4 Mirror Categories"
        FreeMirrors["Free GPT-4\nMirrors"]
        QuotaMirrors["Quota-based\nGPT-4 Mirrors"]
        LoginMirrors["Login-based\nGPT-4 Mirrors"]
        APIKeyMirrors["API Key\nGPT-4 Mirrors"]
        PaymentMirrors["Payment\nGPT-4 Mirrors"]
        PromoMirrors["Promotional\nGPT-4 Mirrors"]
    end
    
    User --> Repo
    Repo --> ReadmeFile
    ReadmeFile --> MirrorTable
    
    MirrorTable --> AccessType
    MirrorTable --> FeatureTags
    MirrorTable --> NetworkReq
    
    FeatureTags --> GPT4Tag["💪 GPT-4\nSupport Tag"]
    
    GPT4Tag --> FreeMirrors
    GPT4Tag --> QuotaMirrors
    GPT4Tag --> LoginMirrors
    GPT4Tag --> APIKeyMirrors
    GPT4Tag --> PaymentMirrors
    GPT4Tag --> PromoMirrors
    
    AccessType --> Free["🆓 Free"]
    AccessType --> Quota["🔓 Quota"]
    AccessType --> Login["🔒 Login"]
    AccessType --> APIKey["🔑 API Key"]
    AccessType --> Payment["💰 Payment"]
    AccessType --> Promo["👀 Promo"]
    
    Free --> FreeMirrors
    Quota --> QuotaMirrors
    Login --> LoginMirrors
    APIKey --> APIKeyMirrors
    Payment --> PaymentMirrors
    Promo --> PromoMirrors
```

Sources: [README.md:20-42](), [README.md:43-59]()

## Current GPT-4 Mirror Distribution

As of the latest repository update, the approximate distribution of GPT-4 mirrors by access type is:

| Access Type | Approximate Count | Percentage |
|-------------|-------------------|------------|
| Free (🆓💪) | 16+ | ~27% |
| Free Quota (🔓💪) | 7+ | ~11% |
| Login Required (🔒💪) | 28+ | ~46% |
| API Key Required (🔑💪) | 5+ | ~8% |
| Payment Required (💰💪) | 1+ | ~2% |
| Promotional (👀💪) | 3+ | ~5% |

Note: These numbers are approximate and subject to change as the repository is regularly updated.

Sources: [README.md:73-270]()

## Best Practices for Using GPT-4 Mirrors

### Verifying GPT-4 Access

To confirm that you're actually accessing GPT-4 rather than GPT-3.5:

1. Ask complex reasoning questions that typically challenge GPT-3.5
2. Request tasks requiring detailed instructions with multiple interdependent steps
3. Look for model identification in responses or system messages
4. Check for UI elements indicating GPT-4 selection (some mirrors explicitly show which model is being used)

### Usage Tips

1. **Keep Multiple Options**: Maintain a list of several GPT-4 mirrors as alternatives in case your preferred option becomes unavailable
2. **Respect Usage Limits**: For quota-based mirrors, manage your usage to stay within allocated limits
3. **Data Privacy**: Avoid sharing sensitive personal information, as privacy practices vary across mirrors
4. **Advanced Prompting**: GPT-4 responds well to detailed, well-structured prompts with clear instructions
5. **Check for Updates**: Mirror availability can change; regularly check the repository for updates
6. **Multi-modal Capabilities**: Some GPT-4 mirrors (particularly those with the 🧰 tag) may support image input or other advanced features

### Common Issues and Solutions

| Issue | Possible Solution |
|-------|-------------------|
| Mirror not responding | Try an alternative mirror from the repository |
| Quality degradation | The mirror might have switched to GPT-3.5; verify model or try another mirror |
| Usage limits reached | Wait for quota reset or try a different mirror type |
| Region-restricted | Use mirrors without the 🌎 tag or consider network solutions |
| Inconsistent responses | Improve prompt clarity or try mirrors known for stability |

## Contributing to GPT-4 Mirror Information

You can help improve the repository's GPT-4 mirror listings by:

1. Adding new GPT-4 mirror sites
2. Reporting non-functional GPT-4 mirrors
3. Verifying GPT-4 capabilities on listed mirrors
4. Providing additional information about mirror features or limitations

Sources: [README.md:11-15]()

## Conclusion

GPT-4 enabled mirrors provide valuable alternative access to advanced AI capabilities. By understanding the different types of mirrors and their access requirements, users can select the option that best fits their needs while being mindful of the limitations and considerations associated with unofficial access methods.

For regular updates and the most current information, refer to the main repository's README.md file, which is continuously maintained and updated by contributors.

Sources: [README.md:1-19]()

---

# Page: ChatGPT Alternatives

# ChatGPT Alternatives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page provides a comprehensive overview of alternative AI language models and platforms that serve as alternatives to ChatGPT. These alternatives offer various capabilities, features, and access methods that may be more suitable for specific use cases. For information about ChatGPT mirrors that provide access to OpenAI's models, see [ChatGPT Mirrors](#2).

## 1. Introduction to ChatGPT Alternatives

ChatGPT alternatives are AI language models and platforms that provide similar conversational AI capabilities to OpenAI's ChatGPT but are developed by different organizations or use different foundational models. These alternatives vary in terms of their features, capabilities, access requirements, and specializations.

The Awesome Free ChatGPT repository catalogs 19 primary ChatGPT alternatives that span across commercial services from major tech companies, open-source alternatives, and region-specific language models.

Sources: [README_en.md:1572-1593]()

## 2. Categories of ChatGPT Alternatives

ChatGPT alternatives can be classified into four main categories based on their development approach, accessibility, and regional focus.

```mermaid
flowchart TD
    A["ChatGPT Alternatives"]
    
    A --> B["Commercial Models\nfrom Major Tech Companies"]
    A --> C["Multi-Model\nAccess Platforms"]
    A --> D["Open Source\nModels and Platforms"]
    A --> E["Regional Models\n(Primarily Chinese)"]
    
    B --> B1["Microsoft Copilot"]
    B --> B2["Google Gemini"]
    B --> B3["Meta AI"]
    B --> B4["Anthropic Claude"]
    B --> B5["Pi personal AI"]
    
    C --> C1["Poe"]
    C --> C2["DuckDuckGo AI Chat"]
    C --> C3["LMSYS Chat"]
    
    D --> D1["HuggingChat"]
    D --> D2["Open Assistant"]
    D --> D3["OpenAgents"]
    
    E --> E1["ERNIE Bot (Baidu)"]
    E --> E2["Tongyi Qianwen (Alibaba)"]
    E --> E3["iFLYTEK Spark"]
    E --> E4["Tiangong"]
    E --> E5["Doubao"]
    E --> E6["ChatGLM"]
    E --> E7["DeepSeek"]
    
    class B,C,D,E categoryNode;
    classDef categoryNode fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README_en.md:1572-1593]()

## 3. Commercial Models from Major Tech Companies

Major technology companies have developed their own large language models (LLMs) to compete with ChatGPT. These models typically offer high-quality responses, robust features, and integration with the company's broader ecosystem.

### 3.1 Key Commercial Alternatives

| Alternative | Developer | Key Features | Access Method |
|-------------|-----------|--------------|---------------|
| Microsoft Copilot | Microsoft | Internet access, image generation, Office integration | Free tier with premium subscription |
| Google Gemini | Google | Multi-modal capabilities, Google Search integration | Free tier with premium subscription |
| Meta AI | Meta | Image generation, integration with Meta platforms | Free |
| Anthropic Claude | Anthropic | Long context window, reduced hallucinations | Free tier with usage limits |
| Pi | Inflection AI | Conversational focus, emotional intelligence | Free |

### 3.2 Feature Comparison

```mermaid
graph TD
    subgraph "Model Capabilities"
        Internet["Internet\nAccess"]
        ImageGen["Image\nGeneration"]
        CodeGen["Code\nGeneration"]
        LongContext["Long Context\nWindow"]
        Multimodal["Multi-modal\nInput"]
    end
    
    subgraph "Commercial Models"
        Copilot["Microsoft_Copilot"]
        Gemini["Google_Gemini"]
        MetaAI["Meta_AI"]
        Claude["Anthropic_Claude"]
        Pi["Pi_Personal_AI"]
    end
    
    Copilot --- Internet
    Copilot --- ImageGen
    Copilot --- CodeGen
    
    Gemini --- Internet
    Gemini --- ImageGen
    Gemini --- CodeGen
    Gemini --- Multimodal
    
    MetaAI --- ImageGen
    
    Claude --- LongContext
    Claude --- CodeGen
    
    Pi --- LongContext
```

Sources: [README_en.md:1575-1584]()

## 4. Multi-Model Access Platforms

Some platforms offer access to multiple LLMs through a unified interface, allowing users to compare responses from different models or select the most appropriate model for specific tasks.

### 4.1 Key Multi-Model Platforms

| Platform | Available Models | Key Features | Access Method |
|----------|------------------|--------------|---------------|
| Poe | ChatGPT, GPT-4o, Claude 3 Opus, DALLE 3, and others | Chat with multiple models, custom bots | Free tier with premium subscription |
| DuckDuckGo AI Chat | GPT-3.5, Claude 3, Llama 3, Mixtral | Anonymous access, privacy-focused | Free |
| LMSYS Chat | Various open models including Vicuna and FastChat-T5 | Open platform for evaluating LLMs | Free |

### 4.2 Multi-Model Platform Architecture

```mermaid
flowchart LR
    User(("User"))
    
    subgraph "Multi-Model Platform"
        Interface["Unified User\nInterface"]
        Router["Model Router"]
        
        Interface <--> Router
    end
    
    subgraph "Model Providers"
        OpenAI["OpenAI Models\n(GPT-3.5, GPT-4)"]
        Anthropic["Anthropic Models\n(Claude)"]
        Meta["Meta Models\n(Llama)"]
        OpenSource["Open Source Models\n(Mixtral, etc.)"]
    end
    
    User <--> Interface
    Router <--> OpenAI
    Router <--> Anthropic
    Router <--> Meta
    Router <--> OpenSource
```

Sources: [README_en.md:1574-1583]()

## 5. Open Source Models and Platforms

Open source alternatives to ChatGPT allow for greater transparency, customization, and control over the AI system. These models can often be self-hosted or accessed through community-maintained platforms.

### 5.1 Key Open Source Alternatives

| Alternative | Developer | Key Features | Access Method |
|-------------|-----------|--------------|---------------|
| HuggingChat | Hugging Face | Access to community's best AI chat models | Free |
| Open Assistant | LAION and community | Conversational AI created through open collaboration | Free |
| OpenAgents | XLang AI | Replicates ChatGPT Plus features like Code Interpreter, Plugins, Web Browsing | Self-hosted |

### 5.2 Open Source Model Development Flow

```mermaid
flowchart TD
    Research["Research\nInstitutions"] --> BaseModel["Base Model\nDevelopment"]
    Community["Open Source\nCommunity"] --> Training["Fine-tuning &\nSpecialization"]
    
    BaseModel --> Training
    Training --> Deployment["Model Deployment"]
    
    Deployment --> P1["Self-hosted\nDeployments"]
    Deployment --> P2["Community Platforms\n(HuggingChat, etc.)"]
    Deployment --> P3["API\nServices"]
    
    User(("User")) --> P1
    User --> P2
    User --> P3
```

Sources: [README_en.md:1578-1582](), [README_en.md:1590]()

## 6. Regional Models (Primarily Chinese)

Several language models have been developed with a focus on specific regions and languages, particularly Chinese. These models offer better support for these languages and understanding of regional context.

### 6.1 Key Regional Alternatives

| Alternative | Developer | Key Features | Primary Language Focus |
|-------------|-----------|--------------|------------------------|
| ERNIE Bot | Baidu | Knowledge-enhanced model | Chinese |
| Tongyi Qianwen | Alibaba | Multi-modal capabilities | Chinese |
| iFLYTEK Spark | iFLYTEK | Natural language understanding | Chinese |
| Tiangong | Kunlun | Conversational AI assistant | Chinese |
| Doubao | Baichuan | General-purpose assistant | Chinese |
| ChatGLM | Zhipu AI & Tsinghua KEG | Pre-trained dialogue model | Chinese |
| DeepSeek | DeepSeek | AGI research focus | Chinese/English |

### 6.2 Regional Model Ecosystem

```mermaid
graph TD
    subgraph "Chinese Tech Ecosystem"
        Baidu["Baidu"]
        Alibaba["Alibaba"]
        iFLYTEK["iFLYTEK"]
        Kunlun["Kunlun"]
        Baichuan["Baichuan"]
        ZhipuAI["Zhipu AI"]
        DeepSeekAI["DeepSeek"]
        
        Academia["Chinese Academia\n(e.g., Tsinghua)"]
    end
    
    subgraph "Regional LLM Models"
        ERNIE["ERNIE Bot"]
        Tongyi["Tongyi Qianwen"]
        Spark["iFLYTEK Spark"]
        Tiangong["Tiangong"]
        Doubao["Doubao"]
        ChatGLM["ChatGLM"]
        DeepSeek["DeepSeek"]
    end
    
    Baidu --> ERNIE
    Alibaba --> Tongyi
    iFLYTEK --> Spark
    Kunlun --> Tiangong
    Baichuan --> Doubao
    ZhipuAI --> ChatGLM
    Academia --> ChatGLM
    DeepSeekAI --> DeepSeek
```

Sources: [README_en.md:1585-1593]()

## 7. Comparison Across Categories

The following diagram illustrates how different categories of ChatGPT alternatives compare across key dimensions of capability and accessibility.

```mermaid
quadrantChart
    title "ChatGPT Alternatives Landscape"
    x-axis "Closed Source" --> "Open Source"
    y-axis "General Purpose" --> "Specialized"
    
    "Commercial Models": [0.2, 0.3]
    "Multi-Model Platforms": [0.5, 0.4]
    "Open Source Solutions": [0.9, 0.5]
    "Regional Models": [0.4, 0.8]
```

### 7.1 Feature Comparison Table

| Category | Internet Access | Free Tier | Self-Hosting Option | Customization | Multi-Model Support |
|----------|----------------|-----------|---------------------|---------------|-------------------|
| Commercial Models | ✅ | ✅ | ❌ | Limited | Limited |
| Multi-Model Platforms | ✅ | ✅ | Limited | Limited | ✅ |
| Open Source Models | Limited | ✅ | ✅ | ✅ | Limited |
| Regional Models | Varies | Varies | Limited | Limited | ❌ |

Sources: [README_en.md:1574-1593]()

## 8. Integration with Repository Structure

The following diagram illustrates how ChatGPT Alternatives fit into the broader structure of the Awesome Free ChatGPT repository.

```mermaid
flowchart TD
    Root["Awesome Free ChatGPT\nRepository"]
    
    Root --> Mirrors["ChatGPT Mirrors\n(312+ sites)"]
    Root --> Alternatives["ChatGPT Alternatives\n(19 platforms)"]
    Root --> Resources["Supporting Resources"]
    
    Alternatives --> Commercial["Commercial Services\n(Microsoft, Google, etc.)"]
    Alternatives --> OpenSource["Open Source Alternatives\n(HuggingChat, etc.)"]
    Alternatives --> Regional["Regional LLMs\n(Chinese models, etc.)"]
    Alternatives --> Platforms["Multi-Model Platforms\n(Poe, etc.)"]
    
    Resources --> BuildOwn["Resources for Building\nCustom ChatGPT Mirrors"]
    Resources --> Prompt["Prompt Engineering\nResources"]
    Resources --> SelfBuilt["Self-Built\nContent Libraries"]
    Resources --> Dev["Developer Tools"]
```

Sources: [README.md:29-42]()

## 9. Choosing the Right Alternative

When selecting a ChatGPT alternative, consider the following factors:

1. **Access requirements**: Is the service free, requires registration, or has a paid tier?
2. **Specialized capabilities**: Does the alternative excel at specific tasks like code generation or creative writing?
3. **Privacy and data usage**: How does the provider handle your data and conversations?
4. **Open vs. closed source**: Do you need transparency and control over the model?
5. **Regional and language support**: Is the alternative optimized for your language or region?

For users seeking alternatives to ChatGPT, the repository provides a curated list of options that cover a wide range of needs and preferences, from commercial offerings by major tech companies to open-source solutions and specialized regional models.

Sources: [README_en.md:1574-1593]()

---

# Page: Resources for Users

# Resources for Users

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page documents the additional resources available in the Awesome Free ChatGPT repository beyond just mirror sites. These resources help users extend their use of AI language models by providing tools for building custom solutions, learning prompt engineering techniques, processing personal content with AI, and enhancing developer workflows.

For information about ChatGPT mirrors and their classification system, see [ChatGPT Mirrors](#2) and [Mirror Classification System](#2.1). For alternative AI platforms, see [ChatGPT Alternatives](#3).

## Overview of Resource Categories

The repository provides four main categories of resources for users beyond mirror links:

```mermaid
flowchart TD
    Resources["Resources for Users"] --> BuildMirrors["Self-Hosting Solutions"]
    Resources --> PromptEng["Prompt Engineering Resources"]
    Resources --> ContentTools["Content Processing Tools"]
    Resources --> DevTools["Developer Tools"]
    
    BuildMirrors --> B1["Open-source ChatGPT interfaces"]
    BuildMirrors --> B2["Deployment frameworks"]
    
    PromptEng --> P1["Best practices guides"]
    PromptEng --> P2["Learning resources"]
    PromptEng --> P3["Prompt collections"]
    
    ContentTools --> C1["Document chat tools"]
    ContentTools --> C2["Knowledge base builders"]
    
    DevTools --> D1["AI code completion"]
    DevTools --> D2["AI-powered editors"]
    DevTools --> D3["Code testing tools"]
    
    classDef primary fill:#f9f,stroke:#333,stroke-width:1px;
    class Resources primary;
```

Sources: [README.md:35-42](). [README_en.md:25-31]()

## Building Custom ChatGPT Mirrors

This section provides resources for users who want to self-host their own ChatGPT-like interfaces. The repository lists several open-source projects that enable users to create and deploy custom AI chat interfaces.

```mermaid
flowchart LR
    User["User with API Key"] --> Projects["Self-Hosting Projects"]
    
    Projects --> LobeChat["lobechat.com
    Brain enhancement UI"]
    Projects --> NextWeb["ChatGPT-Next-Web
    One-click Vercel deployment"]
    Projects --> ChatbotUI["chatbot-ui
    Open source UI"]
    Projects --> ChatGPTWeb["chatgpt-web
    Express + Vue3 implementation"]
    Projects --> MoreOptions["...and more options"]
    
    LobeChat --> Deployment["Deployment Options"]
    NextWeb --> Deployment
    ChatbotUI --> Deployment
    ChatGPTWeb --> Deployment
    MoreOptions --> Deployment
    
    Deployment --> Vercel["Vercel
    Platform-as-a-Service"]
    Deployment --> SelfHosted["Self-Hosted
    Your own server"]
    
    Vercel --> Usage["End User Access"]
    SelfHosted --> Usage
    
    subgraph "Implementation Requirements"
    APIKey["OpenAI API Key"]
    TechnicalSkills["Technical Setup Skills"]
    end
    
    APIKey --> Projects
    TechnicalSkills --> Deployment
```

### Key Self-Hosting Projects

| Project Name | Description | Deployment Method |
|--------------|-------------|-------------------|
| LobeChat | Unlock the superpower of your brain | Various platforms |
| ChatGPT-Next-Web | One-click to deploy well-designed UI on Vercel | Vercel |
| Chatbot UI | An open source ChatGPT UI | Self-hosting |
| ChatGPT-web | Express and Vue3 based demo website | Self-hosting |
| BetterChatGPT | UI for OpenAI's ChatGPT (cross-platform) | Various platforms |
| ChatGPT-Vercel | Elegant implementation powered by Vercel | Vercel |

These projects allow users with technical skills to create their own ChatGPT interfaces, often requiring an OpenAI API key but providing greater customization and control over the user experience.

Sources: [README.md:1595-1607](). [README_en.md:1596-1608]()

## Prompt Engineering Resources

Effective use of AI language models depends heavily on how users formulate their prompts. The repository includes links to valuable prompt engineering resources that help users craft better prompts for more effective interactions.

```mermaid
flowchart TD
    User["User"] --> PromptResources["Prompt Engineering Resources"]
    
    PromptResources --> OpenAIGuide["OpenAI GPT Best Practices
    platform.openai.com/docs/guides"]
    
    PromptResources --> DeepLearningCourse["ChatGPT Prompt Engineering Course
    DeepLearning.AI"]
    
    PromptResources --> PromptCollection["Awesome ChatGPT Prompts
    github.com/f/awesome-chatgpt-prompts"]
    
    OpenAIGuide --> Techniques["Prompting Techniques"]
    DeepLearningCourse --> Techniques
    
    Techniques --> T1["System Message Configuration"]
    Techniques --> T2["Few-Shot Learning"]
    Techniques --> T3["Chain-of-Thought Prompting"]
    Techniques --> T4["Task Decomposition"]
    
    PromptCollection --> Examples["Curated Prompt Examples"]
    
    Examples --> E1["Role-based prompts"]
    Examples --> E2["Task-specific templates"]
    Examples --> E3["Specialized applications"]
    
    Techniques --> BetterResults["Improved AI Responses"]
    Examples --> BetterResults
```

### Key Prompt Engineering Resources

The repository highlights three main resources for learning prompt engineering:

1. **OpenAI GPT Best Practices** - Official guidelines from OpenAI on crafting effective prompts
2. **ChatGPT Prompt Engineering for Developers** - A structured course from DeepLearning.AI
3. **Awesome ChatGPT Prompts** - A curated collection of effective prompts for various use cases

Learning these techniques enables users to get significantly better results from any AI language model, whether using the mirror sites or other AI platforms.

Sources: [README.md:1608-1614](). [README_en.md:1609-1615]()

## Self-Built Content Libraries

The repository includes tools that allow users to interact with their own documents and content using AI language models. These solutions enable creating personalized knowledge bases and document processing systems.

```mermaid
flowchart TD
    User["User"] --> Documents["User Documents/Content"]
    User --> ContentTools["Content Processing Tools"]
    
    Documents --> DocumentTypes["Document Types"]
    DocumentTypes --> DT1["PDFs"]
    DocumentTypes --> DT2["Word Documents"]
    DocumentTypes --> DT3["Spreadsheets"]
    DocumentTypes --> DT4["Images with Text"]
    DocumentTypes --> DT5["Websites"]
    
    ContentTools --> ChatDOC["ChatDOC
    Document reading assistant"]
    
    ContentTools --> Humata["Humata
    GPT for your files"]
    
    ContentTools --> Chatbase["Chatbase
    ChatGPT for websites"]
    
    ChatDOC --> Processing["Processing Workflow"]
    Humata --> Processing
    Chatbase --> Processing
    
    Processing --> P1["1. Upload content"]
    P1 --> P2["2. AI indexes information"]
    P2 --> P3["3. Natural language queries"]
    P3 --> P4["4. AI generates responses"]
    
    P4 --> Applications["Applications"]
    Applications --> A1["Document summarization"]
    Applications --> A2["Information extraction"]
    Applications --> A3["Knowledge discovery"]
    Applications --> A4["Website assistance"]
```

### Content Processing Tools

| Tool | Description | Primary Use Case |
|------|-------------|------------------|
| ChatDOC | AI document reading assistant that can extract, locate and summarize information | Document analysis |
| Humata | GPT for your files - ask questions about your data | Data interrogation |
| Chatbase | Build an AI chatbot from your knowledge base | Website integration |

These tools extend the capabilities of large language models by allowing them to understand and process user-specific content, creating personalized AI assistants that know about your documents and data.

Sources: [README.md:1616-1621](). [README_en.md:1617-1622]()

## Developer Tools

The repository includes AI-powered tools specifically designed for developers, focusing on code completion, generation, and testing to enhance productivity in software development.

```mermaid
flowchart LR
    Developer["Developer"] --> DevTools["AI Developer Tools"]
    
    DevTools --> Codeium["Codeium
    Free AI code completion"]
    
    DevTools --> Cursor["Cursor
    AI-first code editor"]
    
    DevTools --> Bito["Bito AI
    10X Dev assistant"]
    
    DevTools --> CodiumAI["CodiumAI
    Meaningful code tests"]
    
    Codeium --> Features["Developer Assistance"]
    Cursor --> Features
    Bito --> Features
    CodiumAI --> Features
    
    Features --> F1["Code completion"]
    Features --> F2["Code generation"]
    Features --> F3["Code explanation"]
    Features --> F4["Test generation"]
    Features --> F5["Bug detection"]
    
    F1 --> Benefits["Development Benefits"]
    F2 --> Benefits
    F3 --> Benefits
    F4 --> Benefits
    F5 --> Benefits
    
    Benefits --> B1["Increased productivity"]
    Benefits --> B2["Reduced errors"]
    Benefits --> B3["Better code quality"]
    Benefits --> B4["Faster learning"]
```

### AI-Powered Developer Tools

| Tool | Description | Key Features |
|------|-------------|-------------|
| Codeium | Free AI code completion & chat | Supports 70+ languages, IDE integration |
| Cursor | AI-first code editor | Built for pair-programming with AI |
| Bito AI | AI assistant for developers | Helps developers write better code faster |
| CodiumAI | Code testing tool | Generates meaningful tests for code |

These tools represent a new generation of AI-augmented development environments that can significantly improve coding efficiency and quality by providing intelligent suggestions, automating routine tasks, and helping with code understanding.

Sources: [README.md:1622-1628](). [README_en.md:1623-1629]()

## Integration with User Workflows

The following diagram illustrates how the various resources in the repository can be integrated into different user workflows and scenarios, showing the progression from using basic mirror sites to more advanced AI integrations.

```mermaid
flowchart TD
    User["User"] --> Needs["User Needs"]
    
    Needs --> N1["Quick AI access"]
    Needs --> N2["Customized AI interface"]
    Needs --> N3["Document analysis"]
    Needs --> N4["Development assistance"]
    
    N1 --> Solution1["ChatGPT Mirrors
    (312+ sites)"]
    
    N2 --> Solution2["Self-Hosting Solutions
    (8+ frameworks)"]
    
    N3 --> Solution3["Content Processing Tools
    (3+ document tools)"]
    
    N4 --> Solution4["Developer Tools
    (4+ coding assistants)"]
    
    Solution1 --> Implementation["Implementation Path"]
    Solution2 --> Implementation
    Solution3 --> Implementation
    Solution4 --> Implementation
    
    Implementation --> I1["Browse mirror list"]
    Implementation --> I2["Setup custom instance"]
    Implementation --> I3["Process personal content"]
    Implementation --> I4["Integrate into dev workflow"]
    
    I1 --> Outcome["AI Integration Outcome"]
    I2 --> Outcome
    I3 --> Outcome
    I4 --> Outcome
    
    Outcome --> O1["Accessible AI capability"]
    Outcome --> O2["Customized user experience"]
    Outcome --> O3["Personalized knowledge access"]
    Outcome --> O4["Enhanced productivity"]
```

This integration pathway demonstrates how users can progress from simply accessing ChatGPT through mirror sites to building more sophisticated AI-powered workflows that incorporate personal content and development processes.

Sources: [README.md:32-42](). [README_en.md:22-32]()

## Repository Structure for Resources

The following diagram shows how these resources are organized within the repository's structure, illustrating their relationship to the overall project.

```mermaid
graph TD
    Root["Awesome Free ChatGPT Repository"] --> Content["Repository Content"]
    
    Content --> README["README.md (Primary Content)"]
    Content --> README_EN["README_en.md (English Version)"]
    
    README --> Sections["Content Sections"]
    
    Sections --> Mirrors["ChatGPT Mirrors
    (312+ mirror sites)"]
    
    Sections --> Alternatives["ChatGPT Alternatives
    (19 platforms)"]
    
    Sections --> Resources["Supporting Resources"]
    
    Resources --> BuildOwn["Resources for Building
    Custom ChatGPT Mirrors"]
    
    Resources --> Prompt["Prompt Engineering
    Resources"]
    
    Resources --> SelfBuilt["Self-Built
    Content Libraries"]
    
    Resources --> Dev["Developer Tools"]
    
    BuildOwn --> ProjectLinks["Links to 8 open-source projects"]
    Prompt --> PromptLinks["Links to 3 prompt engineering resources"]
    SelfBuilt --> ContentLinks["Links to 3 content processing tools"]
    Dev --> DevLinks["Links to 4 developer tools"]
```

This structure shows how the supporting resources complement the core mirror site listings, providing users with a comprehensive set of tools and resources for leveraging AI language models in various ways.

Sources: [README.md:28-42](). [README_en.md:19-32]()

## Conclusion

The resources section of the Awesome Free ChatGPT repository extends its value beyond just providing mirror sites, offering users pathways to:

1. **Build their own ChatGPT interfaces** with greater control and customization
2. **Improve their interactions** with AI through better prompt engineering
3. **Extend AI capabilities** to their personal documents and content
4. **Enhance their development workflows** with AI-powered coding tools

These resources support users at different stages of AI adoption, from those just starting with basic access to those looking to integrate AI deeply into their personal and professional workflows.

Sources: [README.md:35-42](). [README_en.md:25-32]()

---

# Page: Building Custom ChatGPT Mirrors

# Building Custom ChatGPT Mirrors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page provides a comprehensive guide to building your own ChatGPT mirrors using the open-source projects listed in the Awesome Free ChatGPT repository. It covers available frameworks, architecture patterns, deployment options, and key considerations for creating custom interfaces to OpenAI's ChatGPT API.

For information about existing public ChatGPT mirrors that you can use directly, see [ChatGPT Mirrors](#2).

## What are ChatGPT Mirrors?

ChatGPT mirrors are custom interfaces that connect to OpenAI's API services, allowing users to interact with ChatGPT models through alternative frontends. Building your own mirror provides several advantages:

- Complete control over the user interface and experience
- Custom features not available in the official interface
- Integration possibilities with other tools and services
- Control over deployment, hosting, and availability
- Management of API costs and usage

## Available Open-Source Frameworks

The repository lists several open-source projects specifically designed for building custom ChatGPT interfaces:

| Project | Primary Tech Stack | Deployment Options | Key Features |
|---------|-------------------|-------------------|--------------|
| [LobeChat](https://lobechat.com/) | Next.js | Self-hosted, Vercel | All-in-one knowledge management |
| [ChatGPT-Next-Web](https://github.com/Yidadaa/ChatGPT-Next-Web) | Next.js | Vercel (one-click) | Multi-language, responsive design |
| [Chatbot UI](https://github.com/mckaywrigley/chatbot-ui) | Next.js | Self-hosted, Vercel | System prompts, clean UI |
| [ChatGPT-Web](https://github.com/Chanzhaoyu/chatgpt-web) | Vue 3, Express | Docker, self-hosted | i18n, Docker support |
| [ChatGPT-Demo](https://github.com/anse-app/chatgpt-demo) | Astro | Self-hosted | Minimal design |
| [ChatGPT-Web (Private)](https://github.com/869413421/chatgpt-web) | Go | Self-hosted | Private deployment |
| [BetterChatGPT](https://github.com/ztjhz/BetterChatGPT) | React | Web, desktop apps | Cross-platform support |
| [ChatGPT-Vercel](https://github.com/ourongxing/chatgpt-vercel) | Astro, Solid.js | Vercel | Elegant UI, performance-focused |

Sources: [README.md:1596-1607](), [README_en.md:1597-1608]()

## Common Architecture Patterns

### General Component Structure

Most ChatGPT mirror projects share a similar architecture pattern regardless of the specific technology used:

```mermaid
graph TD
    subgraph "Client Side"
        User["User"]
        UserInterface["UserInterface"]
        LocalStorage["ConversationCache"]
    end
    
    subgraph "Server Side"
        APIProxy["APIProxyHandler"]
        ServerStorage["SessionStore"]
    end
    
    subgraph "External"
        OpenAIEndpoint["OpenAI_API_Endpoint"]
    end
    
    User --> UserInterface
    UserInterface --> LocalStorage
    UserInterface --> APIProxy
    APIProxy --> ServerStorage
    APIProxy --> OpenAIEndpoint
    OpenAIEndpoint --> APIProxy
    APIProxy --> UserInterface
```

Sources: [README.md:1596-1607](), [README_en.md:1597-1608]()

### Data Flow in a ChatGPT Mirror

The typical interaction flow through a ChatGPT mirror follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend UI Component"
    participant APIHandler as "API Handler/Proxy"
    participant OpenAI as "OpenAI API Endpoint"
    
    User->>Frontend: Input prompt message
    Frontend->>Frontend: Format conversation context
    Frontend->>APIHandler: Send API request
    APIHandler->>APIHandler: Add API key & configuration
    APIHandler->>OpenAI: Forward request to OpenAI
    OpenAI->>APIHandler: Return model response
    APIHandler->>Frontend: Process & return response
    Frontend->>Frontend: Update conversation state
    Frontend->>User: Display formatted response
```

Sources: [README.md:1596-1607](), [README_en.md:1597-1608]()

## Implementation Approaches by Framework

Each framework takes a somewhat different approach to implementing a ChatGPT mirror:

### Next.js-Based Implementations

Projects like ChatGPT-Next-Web and Chatbot UI use Next.js for both frontend and backend:

- **Frontend**: React components for UI
- **Backend**: API routes for securely proxying requests to OpenAI
- **Data Storage**: Local storage or server-side storage options
- **Deployment**: Optimized for Vercel's serverless platform

### Vue-Based Implementation

ChatGPT-Web uses Vue 3 with an Express backend:

- **Frontend**: Vue 3 components with reactive state management
- **Backend**: Express server for API proxying and authentication
- **Containerization**: Docker support for easy deployment
- **i18n**: Internationalization support built-in

### Desktop Applications

BetterChatGPT offers cross-platform desktop applications:

- **Platforms**: Windows, macOS, Linux
- **Technology**: Electron or similar frameworks
- **Features**: Local storage, system integration

## Deployment Options

ChatGPT mirrors can be deployed in various ways depending on the project:

```mermaid
flowchart TD
    Mirror["ChatGPT Mirror Project"]
    Mirror --> CloudDeploy["Cloud Deployment"]
    Mirror --> SelfHost["Self-Hosted Deployment"]
    Mirror --> DesktopApp["Desktop Application"]
    
    CloudDeploy --> Vercel["Vercel Platform"]
    CloudDeploy --> Netlify["Netlify"]
    CloudDeploy --> OtherCloud["Other Cloud Providers"]
    
    SelfHost --> Docker["Docker Container"]
    SelfHost --> TraditionalServer["Traditional Web Server"]
    SelfHost --> StaticHosting["Static Site Hosting"]
    
    DesktopApp --> Windows["Windows Application"]
    DesktopApp --> MacOS["macOS Application"] 
    DesktopApp --> Linux["Linux Application"]
```

Sources: [README.md:1596-1607](), [README_en.md:1597-1608]()

### One-Click Vercel Deployment

Many frameworks (especially those based on Next.js) support one-click deployment to Vercel:

1. Fork the GitHub repository
2. Sign up or log in to Vercel
3. Import the forked repository
4. Configure environment variables (especially your OpenAI API key)
5. Deploy

### Docker Deployment

For projects with Docker support like ChatGPT-Web:

1. Clone the repository
2. Configure environment variables in a `.env` file
3. Build and run the Docker container

### Desktop Application Installation

For BetterChatGPT and similar desktop applications:

1. Download the appropriate installer for your operating system
2. Install the application
3. Configure with your OpenAI API key

## Key Implementation Considerations

### API Key Management

All ChatGPT mirrors require an OpenAI API key. Consider:

- **Security**: Never expose your API key in client-side code
- **Proxy Approach**: Use server-side or edge functions to proxy requests
- **Environment Variables**: Store API keys as environment variables
- **Access Control**: Consider adding authentication to prevent unauthorized use

### Cost Management

Using the OpenAI API incurs costs based on token usage:

- **Rate Limiting**: Implement controls to prevent excessive usage
- **Model Selection**: Choose appropriate models (GPT-3.5 is cheaper than GPT-4)
- **Context Management**: Optimize conversation context to reduce token usage
- **Caching**: Consider caching responses for common queries

### User Experience Enhancements

Consider adding features that improve upon the official interface:

- **Conversation Management**: Save, organize, and export conversations
- **Prompt Templates**: Pre-defined prompts for common use cases
- **Custom Instructions**: System message customization
- **Model Parameters**: Allow users to adjust temperature, max tokens, etc.
- **Markdown Support**: Properly render markdown in responses

## Getting Started Guide

To build your own ChatGPT mirror:

1. **Choose a Framework**: Select a project that matches your technical skills and requirements
2. **Obtain API Key**: Sign up for an OpenAI API key at [https://platform.openai.com](https://platform.openai.com)
3. **Set Up Development Environment**: Install necessary tools (Node.js, etc.)
4. **Follow Project-Specific Instructions**: Each project's README contains detailed setup instructions
5. **Deploy**: Choose a deployment method that suits your needs

### Example: Setting Up ChatGPT-Next-Web

1. Fork the [ChatGPT-Next-Web repository](https://github.com/Yidadaa/ChatGPT-Next-Web)
2. Clone your fork: `git clone https://github.com/your-username/ChatGPT-Next-Web.git`
3. Install dependencies: `npm install`
4. Create a `.env.local` file with your API key: `OPENAI_API_KEY=your_api_key_here`
5. Run the development server: `npm run dev`
6. Deploy to Vercel using their GitHub integration

## Advanced Customization

### Frontend Modifications

To customize the user interface:

- Modify component files to change layout and styling
- Adjust CSS/SCSS files to change colors, spacing, etc.
- Add new components for custom functionality

### Backend Enhancements

Consider these server-side improvements:

- Add authentication for multi-user setups
- Implement caching to reduce API costs
- Add support for alternative AI models
- Create usage analytics and monitoring

## Troubleshooting Common Issues

- **CORS Errors**: Ensure proper CORS configuration in your API proxy
- **API Key Issues**: Verify the API key is correctly formatted and has sufficient credits
- **Rate Limiting**: Implement exponential backoff for retries
- **Environment Variables**: Check that environment variables are correctly set in your deployment

## Security Best Practices

- **API Key Protection**: Never expose your API key in client-side code
- **Input Validation**: Sanitize user inputs to prevent injection attacks
- **Authentication**: Consider adding user authentication
- **Rate Limiting**: Prevent abuse through appropriate rate limits
- **Data Privacy**: Be clear about what user data is stored and for how long

Sources: [README.md:1596-1607](), [README_en.md:1597-1608]()

## Conclusion

Building your own ChatGPT mirror offers flexibility, customization options, and control over your interaction with AI language models. The open-source projects listed in the Awesome Free ChatGPT repository provide a solid foundation for creating tailored experiences.

When selecting a project, consider your technical expertise, feature requirements, deployment preferences, and maintenance capacity. Each framework has its own strengths and focus areas, making it suitable for different use cases and skill levels.

Sources: [README.md:1596-1607](), [README_en.md:1597-1608]()

---

# Page: Prompt Engineering Resources

# Prompt Engineering Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



## Purpose and Scope

This document provides an overview of prompt engineering resources included in the Awesome Free ChatGPT repository to help users maximize the effectiveness of ChatGPT mirrors and similar AI models. Prompt engineering - the practice of crafting effective instructions for AI systems - is essential for obtaining high-quality, relevant responses from language models. This page specifically covers the prompt engineering resources listed in the repository, their technical applications, and integration with various mirror types.

For information about available ChatGPT mirrors, see [ChatGPT Mirrors](#2). For guidance on building your own ChatGPT mirror, see [Building Custom ChatGPT Mirrors](#4.1).

## Key Prompt Engineering Resources

The Awesome Free ChatGPT repository includes three primary resources for learning and applying prompt engineering techniques:

| Resource | Provider | Focus | Technical Application |
|----------|----------|-------|----------------------|
| [GPT best practices](https://platform.openai.com/docs/guides/gpt-best-practices) | OpenAI | Official guidelines and optimization techniques | Model-specific optimizations applicable to all OpenAI-based mirrors |
| [ChatGPT Prompt Engineering for Developers](https://www.deeplearning.ai/short-courses/chatgpt-prompt-engineering-for-developers/) | DeepLearning.AI | Developer-focused implementation techniques | API interaction patterns, function calling methods, system message optimization |
| [awesome-chatgpt-prompts](https://github.com/f/awesome-chatgpt-prompts) | Community | Curated collection of prompt templates | Ready-to-use role and instruction templates for different use cases |

Sources: [README.md:1609-1613](), [README_en.md:1610-1613]()

## Integration with Repository Structure

This diagram illustrates how the prompt engineering resources section fits within the overall repository structure and how it relates to other components:

```mermaid
graph TD
    Root["Awesome Free ChatGPT Repository"]
    
    ContentFiles["Content Files"]
    README["README.md (Chinese)"]
    README_EN["README_en.md (English)"]
    URLS["urls.json"]
    
    PromptResources["Prompt Engineering Resources Section"]
    OpenAIBestPractices["OpenAI Best Practices"]
    DLAICourse["DeepLearning.AI Course"]
    AwesomePrompts["awesome-chatgpt-prompts"]
    
    Root --> ContentFiles
    ContentFiles --> README
    ContentFiles --> README_EN
    ContentFiles --> URLS
    
    README --> PromptResources
    README_EN --> PromptResources
    
    PromptResources --> OpenAIBestPractices
    PromptResources --> DLAICourse
    PromptResources --> AwesomePrompts
```

Sources: [README.md:37-38](), [README_en.md:36-37]()

## Technical Prompt Application Flow

The following sequence diagram illustrates how prompt engineering resources are technically applied when using ChatGPT mirrors:

```mermaid
sequenceDiagram
    participant User
    participant PromptResource as "Prompt Engineering Resource"
    participant Mirror as "ChatGPT Mirror"
    participant LLM as "Language Model"
    
    User->>PromptResource: Study technique
    PromptResource-->>User: Return pattern/template
    User->>Mirror: Submit engineered prompt
    Mirror->>LLM: Forward prompt to API
    LLM-->>Mirror: Generate response
    Mirror-->>User: Display response
    
    Note over User,Mirror: Iterative refinement loop
    User->>Mirror: Refine prompt based on technique
```

Sources: [README.md:1608-1613](), [README_en.md:1609-1614]()

## Prompt Technique Compatibility Matrix

Different prompt engineering techniques are more effective with different types of ChatGPT mirrors in the repository. This table maps resource compatibility based on mirror types:

| Mirror Type | Identifier | Recommended Resource | Best Technical Approaches |
|-------------|------------|----------------------|---------------------------|
| Free Mirrors | 🆓 | awesome-chatgpt-prompts | Role-based templates, basic instructions |
| GPT-4 Enabled | 💪 | OpenAI Best Practices | Chain-of-thought reasoning, advanced structuring |
| Multi-tool Mirrors | 🧰 | DeepLearning.AI Course | Function calling, tool selection prompts |
| API Key Required | 🔑 | DeepLearning.AI Course | Parameter optimization, API-specific formatting |

Sources: [README.md:49-59](), [README_en.md:37-42]()

## Prompt Engineering Categories and Techniques

The following diagram outlines the major categories of prompt engineering techniques covered in the repository resources:

```mermaid
graph TD
    PromptEngineering["Prompt Engineering Techniques"]
    
    BasicTechniques["Basic Techniques"]
    Advanced["Advanced Techniques"]
    SpecializedApps["Specialized Applications"]
    
    RoleBased["Role-Based Prompting"]
    ContextSetting["Context Setting"]
    ClearInstructions["Clear Instructions"]
    
    ChainOfThought["Chain-of-Thought"]
    FewShot["Few-Shot Learning"]
    SelfConsistency["Self-Consistency"]
    
    CodeGeneration["Code Generation"]
    DataAnalysis["Data Analysis"]
    ContentCreation["Content Creation"]
    
    PromptEngineering --> BasicTechniques
    PromptEngineering --> Advanced
    PromptEngineering --> SpecializedApps
    
    BasicTechniques --> RoleBased
    BasicTechniques --> ContextSetting
    BasicTechniques --> ClearInstructions
    
    Advanced --> ChainOfThought
    Advanced --> FewShot
    Advanced --> SelfConsistency
    
    SpecializedApps --> CodeGeneration
    SpecializedApps --> DataAnalysis
    SpecializedApps --> ContentCreation
```

Sources: [README.md:1607-1613](), [README_en.md:1608-1614]()

## Practical Implementation

Implementing effective prompt engineering with ChatGPT mirrors involves understanding how prompts are processed and optimized within the repository's technical context:

1. **Basic implementation**: Direct application of templates from awesome-chatgpt-prompts to any ChatGPT mirror

2. **Advanced implementation**: Using OpenAI's best practices for optimizing prompts sent to GPT-4 enabled mirrors (💪)

3. **API-specific implementation**: Applying the techniques from DeepLearning.AI's course to modify API calls for mirrors requiring API keys (🔑)

4. **Multi-tool optimization**: Crafting specialized prompts for mirrors supporting additional tools and models (🧰)

### Example Prompt Structure for Technical Applications

```
System Message: {Role definition from prompt engineering resources}
User Message: {Clear instruction with context + specific parameters}
```

This structure can be applied to any mirror in the repository, with specific optimizations based on the mirror's type and capabilities.

Sources: [README.md:1609-1613](), [README_en.md:1610-1613]()

## Conclusion

The prompt engineering resources section of the Awesome Free ChatGPT repository provides essential technical guidance for maximizing the effectiveness of the listed ChatGPT mirrors. By understanding and applying these resources, users can craft more effective prompts that are technically optimized for different mirror types, resulting in higher quality AI-generated outputs. Whether using free mirrors, GPT-4 enabled services, or API-based solutions, these prompt engineering techniques serve as critical tools for enhancing AI interactions across the repository's comprehensive collection of ChatGPT alternatives.

---

# Page: Self-Built Content Libraries

# Self-Built Content Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page documents tools and platforms that enable users to create personalized AI knowledge bases by integrating their own documents, data, or web content. These solutions allow for querying and interaction with custom content using AI language models, extending the capabilities of standard ChatGPT-like systems.

For information about building your own ChatGPT mirrors, see [Building Custom ChatGPT Mirrors](#4.1). For AI-powered developer tools, see [Developer Tools](#4.4).

## Content Library System Architecture

Self-built content libraries follow a common architectural pattern that transforms user content into queryable knowledge bases:

```mermaid
flowchart LR
    UserContent["User Content"] -->|"uploads"| ContentProcessor["Content Processor"]
    ContentProcessor -->|"processes"| Chunker["Text Chunker"]
    Chunker -->|"segments"| Embedder["Vector Embedder"]
    Embedder -->|"stores"| VectorDB["Vector Database"]
    UserQuery["User Query"] -->|"processes"| QueryEngine["Query Engine"]
    QueryEngine -->|"searches"| VectorDB
    VectorDB -->|"retrieves"| ContextAssembler["Context Assembler"]
    ContextAssembler -->|"feeds"| LLM["Language Model"]
    LLM -->|"generates"| Response["Response"]
```

Sources: [README.md:1618-1620](), [README_en.md:1618-1620]()

## Supported Content Types and Processing Flow

Different content libraries specialize in handling particular types of content, applying appropriate processing techniques:

```mermaid
graph TD
    Content["Content Sources"] --> Documents["Documents"]
    Content --> WebContent["Web Content"]
    Content --> DataSources["Data Sources"]
    
    Documents -->|"processes"| PDFProcessor["PDF Processor"]
    Documents -->|"processes"| DOCXProcessor["DOCX Processor"]
    Documents -->|"processes"| ImageProcessor["Image OCR"]
    
    WebContent -->|"processes"| WebScraper["Web Scraper"]
    WebContent -->|"processes"| SiteMapper["Site Mapper"]
    
    DataSources -->|"processes"| DatabaseConnector["Database Connector"]
    DataSources -->|"processes"| APIConnector["API Connector"]
    
    PDFProcessor -->|"outputs"| TextContent["Text Content"]
    DOCXProcessor -->|"outputs"| TextContent
    ImageProcessor -->|"outputs"| TextContent
    WebScraper -->|"outputs"| TextContent
    SiteMapper -->|"outputs"| TextContent
    DatabaseConnector -->|"outputs"| TextContent
    APIConnector -->|"outputs"| TextContent
    
    TextContent -->|"feeds into"| VectorizedKB["Vectorized Knowledge Base"]
```

Sources: [README.md:1618-1620](), [README_en.md:1618-1620]()

## Key Tools in the Ecosystem

The repository highlights three primary tools for creating self-built content libraries:

### ChatDOC

**Purpose**: A document-centric tool for extracting, locating, and summarizing information from various document formats.

**Key Features**:
- Document understanding (text, tables, images)
- Information extraction and location
- Content summarization
- Document-based Q&A

### Humata

**Purpose**: A file-focused system for asking questions and extracting insights from your data files.

**Key Features**:
- Fast information extraction
- Natural language querying
- Content summarization and synthesis
- Support for various file formats

### Chatbase

**Purpose**: A platform for building AI chatbots from your custom knowledge base and integrating them into websites.

**Key Features**:
- Knowledge base conversion
- Website integration
- Custom chatbot creation
- Natural language interaction

```mermaid
graph TD
    Tools["Content Library Tools"] --> ChatDOC["ChatDOC"]
    Tools --> Humata["Humata"]
    Tools --> Chatbase["Chatbase"]
    
    ChatDOC -->|"specializes in"| DocProcessing["Document Processing"]
    Humata -->|"specializes in"| DataQuerying["Data Querying"]
    Chatbase -->|"specializes in"| ChatbotCreation["Website Chatbots"]
    
    DocProcessing -->|"features"| DocFeatures["PDF/DOCX Parsing\nTable Recognition\nImage Understanding"]
    DataQuerying -->|"features"| DataFeatures["File Analysis\nData Extraction\nContent Synthesis"]
    ChatbotCreation -->|"features"| ChatbotFeatures["KB Integration\nWebsite Embedding\nCustom Training"]
```

Sources: [README.md:1618-1620](), [README_en.md:1618-1620]()

## Technical Implementation Flow

Building a content library involves several technical steps:

| Stage | Process | Technical Components |
|-------|---------|----------------------|
| **Content Ingestion** | Uploading and initial processing of source materials | Document parsers, web scrapers, API clients |
| **Text Extraction** | Converting various formats to plain text | OCR engines, format converters, text extractors |
| **Content Chunking** | Breaking content into manageable segments | Text splitters, sentence tokenizers, chunk optimizers |
| **Embedding Generation** | Converting text to vector representations | Embedding models (e.g., OpenAI embeddings, BERT) |
| **Vector Indexing** | Creating searchable database of embeddings | Vector databases (e.g., FAISS, Pinecone, Milvus) |
| **Query Processing** | Transforming user questions to vector queries | Query rewriters, embedding generators |
| **Similarity Search** | Finding relevant content chunks | Vector similarity algorithms, metadata filters |
| **Response Generation** | Creating coherent answers from retrieved content | Prompt templates, LLM completion engines |

Sources: [README.md:1618-1620](), [README_en.md:1618-1620]()

## Use Cases

Self-built content libraries serve numerous practical applications:

### Enterprise Applications
- Company documentation and policy search
- Internal knowledge base assistance
- Customer support automation
- Training material interaction

### Educational Applications
- Research paper analysis and synthesis
- Interactive learning materials
- Study note organization and retrieval
- Curriculum content exploration

### Personal Applications
- Personal document organization
- Note-taking and knowledge retrieval
- Personal research assistance
- Content summarization and extraction

Sources: [README.md:1618-1620](), [README_en.md:1618-1620]()

## Technical Considerations

When implementing self-built content libraries, several technical factors should be considered:

```mermaid
graph TD
    Considerations["Technical Considerations"] --> ContentQuality["Content Quality"]
    Considerations --> ProcessingEfficiency["Processing Efficiency"]
    Considerations --> SecurityPrivacy["Security & Privacy"]
    Considerations --> UpdateMechanism["Update Mechanism"]
    Considerations --> IntegrationOptions["Integration Options"]
    Considerations --> ModelLimitations["Model Limitations"]
    
    ContentQuality -->|"affects"| ResponseAccuracy["Response Accuracy"]
    ProcessingEfficiency -->|"impacts"| ScalabilityPerformance["Scalability & Performance"]
    SecurityPrivacy -->|"requires"| DataProtection["Data Protection Measures"]
    UpdateMechanism -->|"enables"| ContentFreshness["Content Freshness"]
    IntegrationOptions -->|"determines"| Accessibility["System Accessibility"]
    ModelLimitations -->|"influences"| SystemCapabilities["System Capabilities"]
```

Sources: [README.md:1618-1620](), [README_en.md:1618-1620]()

## Limitations

Users should be aware of certain limitations when working with self-built content libraries:

1. **Accuracy Dependence**: The system can only be as accurate as the content provided
2. **Context Window Constraints**: There are limits to how much context can be processed at once
3. **Potential for Hallucination**: Even with grounding, AI models may generate inaccurate information
4. **Content Staleness**: Knowledge bases require regular updates to remain current
5. **Resource Requirements**: Processing large document collections may require significant resources
6. **Integration Complexity**: Technical expertise may be needed for effective implementation

Sources: [README.md:1618-1620](), [README_en.md:1618-1620]()

## Conclusion

Self-built content libraries represent a significant advancement in making AI systems more useful for specific domains and personalized contexts. By allowing users to create custom knowledge bases from their own documents, websites, or data sources, these tools extend the capabilities of general-purpose AI models to deliver more relevant, accurate, and specialized responses.

The tools highlighted in this repository—ChatDOC, Humata, and Chatbase—offer different approaches to building these personalized knowledge systems, catering to various content types and use cases.

Sources: [README.md:1618-1620](), [README_en.md:1618-1620]()

---

# Page: Developer Tools

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page documents the AI-powered developer tools that leverage large language models to enhance coding productivity, quality, and efficiency. These tools integrate directly with development environments to assist with code creation, testing, and documentation.

For information about creating your own ChatGPT interfaces, see [Building Custom ChatGPT Mirrors](#4.1). For prompt engineering resources, see [Prompt Engineering Resources](#4.2).

## AI Developer Tools Overview

AI developer tools use large language models similar to those powering ChatGPT to assist software developers throughout the development lifecycle. These tools function by interpreting natural language inputs and generating, modifying, or explaining code. They typically integrate directly with existing integrated development environments (IDEs) or provide specialized coding interfaces with built-in AI capabilities.

### Natural Language to Code Translation

The core functionality of these tools is translating natural language descriptions into functional code, creating a bridge between human intent and programming implementation.

#### Natural Language to Code Flow

```mermaid
flowchart LR
    subgraph "Developer Intent"
        Request1["Implement JWT auth middleware"]
        Request2["Create React pagination component"]
        Request3["Fix null reference in userService"]
        Request4["Write tests for API endpoints"]
    end
    
    subgraph "AI Developer Tools"
        Codeium["Codeium IDE Extension"]
        Cursor["Cursor Editor"]
        BitoAI["Bito AI Assistant"]
        CodiumAI["CodiumAI Test Generator"]
    end
    
    subgraph "Code Artifacts"
        Auth["middleware/auth.js: verifyToken() function"]
        Component["components/Pagination.jsx: React component"]
        Fix["services/userService.js: null check implementation"]
        Tests["tests/api.test.js: endpoint test suite"]
    end
    
    Request1 --> Cursor --> Auth
    Request2 --> Codeium --> Component
    Request3 --> BitoAI --> Fix
    Request4 --> CodiumAI --> Tests
```

Sources: [README_en.md:1622-1627]()

## Development Workflow Integration

AI developer tools integrate at various stages of the software development lifecycle, enhancing productivity throughout the process.

#### Integration Points

```mermaid
flowchart TD
    subgraph "Development Lifecycle"
        Planning["Architectural Planning"]
        Coding["Code Implementation"]
        Testing["Test Creation & Execution"]
        Review["Code Review & Documentation"]
        Deployment["CI/CD & Deployment"]
    end
    
    subgraph "AI Tool Integration"
        CursorIDE["Cursor: Initial code scaffolding in src/"]
        CodeiumAssist["Codeium: Real-time completion in IDE"]
        BitoExplain["Bito: Code explanation & documentation"]
        CodiumTest["CodiumAI: Test case generation in __tests__/"]
    end
    
    Planning --> Coding --> Testing --> Review --> Deployment
    
    CursorIDE -->|"Generate project structure"| Coding
    CodeiumAssist -->|"Suggest function implementations"| Coding
    BitoExplain -->|"Add JSDoc comments"| Coding
    CodiumTest -->|"Create test suites"| Testing
    BitoExplain -->|"Explain complex algorithms"| Review
```

Sources: [README_en.md:1622-1627]()

## Primary AI Developer Tools

The repository highlights several key AI-powered developer tools that provide significant benefits to the development process.

### Codeium

Codeium is an AI code completion and chat tool that integrates with more than 70 programming languages and numerous IDEs. It provides real-time code suggestions and can answer coding-related questions directly within the development environment.

**Key Features:**
- Context-aware code completions
- IDE integrations (VS Code, JetBrains, Vim, etc.)
- Free tier available for individual developers
- Support for 70+ programming languages

### Cursor

Cursor is an AI-first code editor built specifically for pair-programming with AI. It reimagines the traditional code editor by deeply integrating AI capabilities into the core editing experience.

**Key Features:**
- Built-in AI chat for code-related queries
- Code generation from natural language descriptions
- Automatic documentation generation
- Code explanation and refactoring suggestions

### Bito AI

Bito AI is a developer assistant that integrates with popular IDEs to provide code explanations, bug fixing suggestions, and documentation help.

**Key Features:**
- Code explanation in natural language
- Bug detection and fixing
- Automated documentation generation
- Performance optimization suggestions

### CodiumAI

CodiumAI focuses specifically on test generation, helping developers create meaningful tests for their code directly within their IDE.

**Key Features:**
- Automatic test case generation
- Edge case detection
- Integration with existing test frameworks
- Non-trivial test suggestions

Sources: [README_en.md:1624-1627]()

## Implementation Comparison

The following table compares the key features of the main AI developer tools:

| Tool | Primary Focus | IDE Integration | Key Strength |
|------|---------------|-----------------|--------------|
| Codeium | Code completion | Multi-IDE | Language breadth (70+) |
| Cursor | Full AI editor | Standalone | Built-in AI chat |
| Bito AI | Developer assistance | Multi-IDE | Explanation capabilities |
| CodiumAI | Test generation | Multi-IDE | Non-trivial test creation |

Sources: [README_en.md:1622-1627]()

## Integration Patterns

Most AI developer tools use one of these integration approaches:

1. **IDE Extension**: Tools like Codeium and CodiumAI integrate directly with existing IDEs through extensions or plugins
2. **Standalone Editor**: Cursor provides its own specialized editor with built-in AI capabilities
3. **Web Service**: Some tools offer web interfaces for code generation and then allow importing the results

## Benefits and Considerations

### Primary Benefits

- **Accelerated Development**: Automates routine coding tasks and boilerplate code creation
- **Knowledge Assistance**: Provides context and explanations for unfamiliar code patterns
- **Error Reduction**: Suggests improvements and identifies potential bugs
- **Learning Aid**: Helps developers learn new languages and frameworks through examples

### Implementation Considerations

- **Code Review**: AI-generated code should still undergo human review
- **Security**: Consider data privacy when sharing code with cloud-based AI services
- **Accuracy**: Verify AI-generated code for correctness, especially for critical systems
- **Dependency Balance**: Maintain core programming skills while leveraging AI assistance

## Conclusion

AI developer tools represent a significant advancement in development productivity, allowing programmers to focus more on problem-solving while automating routine aspects of coding. These tools continue to evolve rapidly as AI technology improves.

Sources: [README_en.md:1622-1627](), [README.md:2376-2381]()

---

# Page: Technical Implementation

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convert.py](convert.py)
- [urls.json](urls.json)

</details>



This document explains the technical architecture and implementation details of the Awesome Free ChatGPT repository. It covers how the repository is structured and the automated systems that maintain the URL collection. For specific details about the URL processing system, see [URL Processing System](#5.1), and for information about contributing to the repository, see [Contributing to the Repository](#5.2).

## Repository Architecture

The Awesome Free ChatGPT repository employs a straightforward but effective technical implementation centered around content curation and URL management. At its core, the repository organizes hundreds of free ChatGPT mirrors and alternatives through a centralized content management approach.

```mermaid
flowchart TD
    subgraph "Content Sources"
        README["README.md"]
        README_EN["README_en.md"]
    end

    subgraph "Processing"
        CONVERT["convert.py"]
    end

    subgraph "Generated Output"
        URLS_JSON["urls.json"]
    end

    README -- "Source of URLs" --> CONVERT
    CONVERT -- "Extract, clean, deduplicate" --> URLS_JSON
    README -- "Translated to" --> README_EN

    class README,CONVERT,URLS_JSON highlight;
```

The repository uses a simple content pipeline that processes manually curated entries in README.md into a machine-readable format. This design allows both human browsing and programmatic access to the mirror site URLs.

Sources: [convert.py:1-29](), [urls.json:1]()

## Core Components

The repository has three main technical components:

1. **Content Files**: Markdown files containing manually curated lists of ChatGPT mirrors and alternatives
2. **URL Processing Script**: Python script that extracts and processes URLs
3. **Generated URL Database**: JSON file containing clean, deduplicated URLs

```mermaid
classDiagram
    class README {
        +Markdown content
        +URL listings with categories
        +Mirror classifications
    }
    
    class ConvertScript {
        +extract_urls()
        +remove_trailing_slashes()
        +deduplicate_urls()
        +save_to_json()
    }
    
    class URLsJSON {
        +Array of unique URLs
    }
    
    README --> ConvertScript : provides raw URLs
    ConvertScript --> URLsJSON : generates
```

Sources: [convert.py:1-29](), [urls.json:1]()

## URL Processing Workflow

The repository maintains a collection of ChatGPT mirror URLs through a semi-automated process. URLs are first manually added to README.md with appropriate classification tags, then automatically extracted and processed by the conversion script.

```mermaid
flowchart LR
    A["Manual URL\nAddition to README.md"] --> B["convert.py\nExecution"]
    B --> C["URL Extraction\nvia Regex"]
    C --> D["URL Processing"]
    D --> E["Deduplication"]
    E --> F["urls.json\nGeneration"]
    
    subgraph "URL Processing"
        D1["Remove trailing /"]
        D2["Standardize format"]
        D --> D1
        D --> D2
    end
```

The script [convert.py]() performs several key operations:

1. Reads content from README.md until it reaches the section for defunct URLs (`### 🚫 已失效`)
2. Extracts URLs using regex pattern matching
3. Processes each URL by removing trailing slashes
4. Deduplicates the URL list
5. Writes the final list to urls.json in JSON array format

Sources: [convert.py:7-12](), [convert.py:14-15](), [convert.py:19-23](), [convert.py:27-28]()

## Technical Implementation Details

### URL Extraction Process

The URL extraction relies on regular expressions to identify valid URLs in the README.md file:

```mermaid
flowchart TD
    A["Read README.md content"] --> B["Split at '### 🚫 已失效'"]
    B --> C["Apply regex pattern to extract URLs"]
    C --> D["Process each URL"]
    D --> E["Generate urls.json"]
    
    subgraph "Regex URL Extraction"
        C1["Match http/https URLs"]
        C2["Stop at closing bracket"]
        C --> C1
        C --> C2
    end
```

The regex pattern used for URL extraction captures HTTP and HTTPS URLs up to the closing bracket:

```
http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+(?=\])
```

This ensures that only properly formatted URLs within Markdown links are captured.

Sources: [convert.py:14-15]()

### URL Deduplication Algorithm

The URL processing implements a simple but effective deduplication strategy:

```mermaid
flowchart LR
    A["Extract URL"] --> B["Remove trailing /"]
    B --> C{"URL in\nunique_urls?"}
    C -- "No" --> D["Add to unique_urls"]
    C -- "Yes" --> E["Skip URL"]
    D --> F["Next URL"]
    E --> F
```

This process ensures that each URL appears only once in the final JSON output, even if it appears multiple times in the README with different formatting or trailing slashes.

Sources: [convert.py:19-23]()

## File Structure

The repository has a minimal technical footprint with just a few key files:

| File | Purpose | Technical Role |
|------|---------|----------------|
| README.md | Primary content repository | Source of URL data in Chinese |
| README_en.md | English version of content | Alternative language interface |
| urls.json | Machine-readable URL collection | Programmatic access point |
| convert.py | URL extraction and processing | Automation script |

The repository intentionally maintains a simple structure to focus on content curation rather than complex technical implementation.

Sources: [convert.py:1-29](), [urls.json:1]()

## Data Structure

The `urls.json` file contains a straightforward JSON array of string URLs:

```
[
  "https://poe.com",
  "https://huggingface.co/chat",
  "https://chat.lmsys.org",
  ...
]
```

This simple data structure makes it easy for developers to consume the URL list programmatically for various applications, such as creating aggregators, testing tools, or alternative interfaces.

Sources: [urls.json:1]()

## Maintenance Workflow

The technical maintenance of the repository follows this workflow:

```mermaid
flowchart TB
    A["Contributor adds\nnew URL to README.md"] --> B["Pull Request Created"]
    B --> C["Maintainer Reviews"]
    C --> D["PR Merged"]
    D --> E["convert.py run\nmanually or via CI"]
    E --> F["urls.json updated"]
    
    G["URLs become inactive"] --> H["Moved to\n'已失效' section"]
    H --> I["These URLs\nno longer extracted"]
```

The repository relies on community contributions for discovery of new mirror sites, with technical processes to maintain the quality and accessibility of the URL collection.

Sources: [convert.py:10-11]()

## Integration with Other Systems

While the repository itself has minimal technical components, it serves as an integration point for various external systems:

```mermaid
flowchart LR
    A["Awesome Free ChatGPT\nRepository"] --> B["urls.json"]
    
    B --> C["External Consumers"]
    
    subgraph "External Consumers"
        C1["API Integrations"]
        C2["Browser Extensions"]
        C3["Mirror Aggregators"]
        C4["Availability Checkers"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
```

The repository provides a standardized data source that can be integrated into various tools and services requiring access to free ChatGPT mirrors.

Sources: [urls.json:1]()

## Technical Limitations

The current implementation has a few technical limitations:

1. URL extraction relies on specific Markdown formatting patterns
2. The conversion process is not automatically triggered on README updates
3. No automated validation of URL accessibility or functionality
4. Limited metadata about each URL beyond the URL itself

These limitations reflect the repository's focus on simple content curation rather than complex technical infrastructure.

Sources: [convert.py:14-15]()

## Summary

The Awesome Free ChatGPT repository employs a straightforward technical implementation focused on content curation and URL management. The system uses a manual content creation process combined with automated URL extraction to maintain a comprehensive collection of ChatGPT mirrors in both human-readable and machine-readable formats.

---

# Page: URL Processing System

# URL Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convert.py](convert.py)
- [urls.json](urls.json)

</details>



## Introduction

The URL Processing System is a specialized component within the Awesome Free ChatGPT repository that extracts, normalizes, and stores URLs from the repository's README.md file into a structured JSON format. This system serves as the bridge between the human-readable list of ChatGPT mirrors in the documentation and a machine-readable format that can be programmatically accessed by automated tools.

The URL Processing System is focused specifically on URL extraction and normalization, not on categorizing or verifying the mirrors. For information about mirror classification, see [Mirror Classification System](#2.1).

Sources: [convert.py:1-29]()

## System Overview

The URL Processing System follows a simple but effective pipeline that transforms markdown content into structured data. This process ensures that all ChatGPT mirror sites cataloged in the repository are available in a consistent, machine-readable format.

```mermaid
flowchart LR
    A["README.md"] -->|"Read content"| B["Raw Content"]
    B -->|"Filter invalid sections"| C["Filtered Content"]
    C -->|"Extract URLs via regex"| D["Raw URLs"]
    D -->|"Remove trailing slashes"| E["Normalized URLs"]
    E -->|"Remove duplicates"| F["Unique URLs"]
    F -->|"Write to JSON"| G["urls.json"]
```

**Diagram: URL Processing Pipeline**

Sources: [convert.py:8-28]()

## Key Components

### 1. Content Extraction

The system begins by reading the README.md file, which contains the curated list of ChatGPT mirrors. The process specifically excludes the "invalid URLs" section by stopping at the Chinese marker for invalid content.

```mermaid
flowchart TD
    A["README.md"] -->|"open() with utf-8 encoding"| B["read()"]
    B --> C["content string"]
    C -->|"split at '### 🚫 已失效'"| D["filtered content"]
```

**Diagram: Content Extraction Process**

Sources: [convert.py:8-11]()

### 2. URL Extraction Mechanism

The core of the extraction process relies on a regular expression pattern to identify URLs within the markdown content. The system targets URLs that appear in markdown link syntax, capturing HTTP and HTTPS URLs.

```mermaid
flowchart LR
    A["Filtered Content"] -->|"Regular Expression Pattern"| B["re.findall()"]
    B -->|"Matches http/https URLs"| C["Raw URL List"]
    
    subgraph "RegEx Pattern"
        D["http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+(?=\\])"]
    end
    
    D -->|"Used by"| B
```

**Diagram: URL Extraction with Regular Expression**

Sources: [convert.py:14-15]()

### 3. URL Normalization and Deduplication

After extraction, the system performs two important operations on the URLs:

1. **Normalization**: Removes trailing slashes from URLs to standardize format
2. **Deduplication**: Eliminates duplicate URLs to ensure each mirror appears once

```mermaid
flowchart TD
    A["Raw URL List"] --> B["Process each URL"]
    B -->|"If URL ends with '/'"| C["Remove trailing slash"]
    B -->|"Otherwise"| D["Keep URL as is"]
    C --> E["Check against unique_urls list"]
    D --> E
    E -->|"If not already in list"| F["Add to unique_urls list"]
    E -->|"If already exists"| G["Skip URL"]
    F --> H["Final unique_urls list"]
```

**Diagram: URL Normalization and Deduplication Process**

Sources: [convert.py:19-23]()

### 4. JSON Output Generation

The final step writes the processed URLs to a structured JSON file:

```mermaid
flowchart LR
    A["unique_urls list"] -->|"json.dump()"| B["urls.json file"]
```

**Diagram: JSON Output Generation**

Sources: [convert.py:27-28]()

## Implementation Details

### Code Structure

The URL Processing System is implemented in a single Python script (`convert.py`) with a straightforward execution flow:

| Section | Lines | Purpose |
|---------|-------|---------|
| Comments | 1 | Describes the script's purpose |
| Imports | 3-4 | Imports json and re modules |
| Content Extraction | 8-11 | Reads and filters README.md content |
| URL Extraction | 14-15 | Uses regex to find all URLs |
| URL Processing | 19-23 | Normalizes and deduplicates URLs |
| JSON Generation | 27-28 | Writes processed URLs to urls.json |

Sources: [convert.py:1-29]()

### Regular Expression Analysis

The URL extraction relies on this regular expression pattern:

```
http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+(?=\])
```

This pattern:
- Matches both HTTP and HTTPS protocols
- Captures standard URL characters including letters, numbers, and common symbols
- Handles URL-encoded characters (%XX format)
- Uses a positive lookahead `(?=\])` to ensure the URL is part of a markdown link (followed by a closing bracket)

Sources: [convert.py:14]()

## Output Format

The resulting `urls.json` file contains a JSON array of strings, with each string representing a unique, normalized URL. As of the current version, the file contains over 150 unique URLs to various ChatGPT mirrors and alternatives.

Here's a simplified representation of the output structure:

```
[
  "https://poe.com",
  "https://huggingface.co/chat",
  "https://chat.lmsys.org",
  ...
]
```

Sources: [urls.json:1]()

## System Context and Relationships

The URL Processing System fits into the larger repository architecture as follows:

```mermaid
flowchart TD
    A["README.md\n(Primary Content)"] -->|"Manual updates by\ncontributors"| B["Human-readable\nMirror List"]
    
    B -->|"convert.py\nURL Processor"| C["urls.json\n(Machine-readable Format)"]
    
    D["Automated Tools"] -->|"Consume"| C
    E["API Integrations"] -->|"Consume"| C
    F["Mirror Statistics"] -->|"Analyze"| C
    
    G["Repository\nMaintainers"] -->|"Run periodically"| B
```

**Diagram: URL Processing System in Repository Context**

Sources: [convert.py:1-29](), [urls.json:1]()

## Limitations and Considerations

The URL Processing System has several limitations to be aware of:

1. **Content Filtering**: The system only processes content before the "已失效" (invalid) section, potentially missing valid URLs if they're incorrectly placed.

2. **URL Format Sensitivity**: The regex pattern is specific to URLs in markdown link format; URLs in plain text or other formats may be missed.

3. **Manual Execution**: The script must be run manually after README.md updates; there's no automated trigger.

4. **Simple Normalization**: URL normalization only handles trailing slashes; other URL variations (like with/without www, different protocols) are treated as distinct URLs.

Sources: [convert.py:10-11](), [convert.py:14-15](), [convert.py:21]()

## Usage

To process URLs from the README.md file:

1. Ensure the README.md file is up to date with the latest mirrors
2. Run the convert.py script:
   ```
   python convert.py
   ```
3. The script will generate or update urls.json with the normalized, unique URLs

The output URLs.json file can then be used by tools that need programmatic access to the mirror list, such as availability checkers, redirectors, or analytics tools.

Sources: [convert.py:1-29]()

---

# Page: Contributing to the Repository

# Contributing to the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This document provides guidelines and instructions for contributing to the Awesome Free ChatGPT repository. It covers the process of submitting new mirror sites, reporting invalid sites, and understanding the repository's contribution workflow. For information about how URLs are extracted and processed from the README files, see [URL Processing System](#5.1).

## Repository Contribution Overview

The Awesome Free ChatGPT repository serves as a comprehensive directory of free ChatGPT mirror sites and alternatives. Contributions primarily involve adding new mirror sites or reporting existing sites that have become invalid.

```mermaid
flowchart TD
    A["Contributor"] --> |"Discovers new mirror site\nor finds invalid site"| B["GitHub Issue Templates"]
    B --> |"Fills template"| C["Issue Submission"]
    C --> D["Maintainer Review"]
    D --> |"Approved"| E["README.md Update"]
    E --> F["README_en.md Sync"]
    E --> G["urls.json Update\n(via convert.py)"]
    D --> |"Rejected/Needs Info"| H["Feedback to Contributor"]
    H --> A
```

**Diagram: Contribution Process Flow**

Sources: [README.md:11-15]()

## Contribution Channels

The repository provides structured templates to standardize contributions:

| Contribution Type | Template | Description |
|-------------------|----------|-------------|
| Add Mirror Site | [GitHub Issue Template](https://github.com/LiLittleCat/awesome-free-chatgpt/issues/new?assignees=LiLittleCat&labels=&projects=&template=%E6%B7%BB%E5%8A%A0%E9%95%9C%E5%83%8F%E7%AB%99%E7%82%B9.md&title=%E6%B7%BB%E5%8A%A0%E9%95%9C%E5%83%8F%E7%AB%99%E7%82%B9) | Template for submitting new ChatGPT mirror sites |
| Report Invalid Site | [GitHub Issue Template](https://github.com/LiLittleCat/awesome-free-chatgpt/issues/new?assignees=LiLittleCat&labels=&projects=&template=%E5%8F%8D%E9%A6%88%E7%AB%99%E7%82%B9%E5%A4%B1%E6%95%88.md&title=%E5%8F%8D%E9%A6%88%E7%AB%99%E7%82%B9%E5%A4%B1%E6%95%88) | Template for reporting sites that are no longer working |

Sources: [README.md:13-14]()

## Mirror Site Classification System

When submitting a new mirror site, it's critical to properly classify it using the repository's established tagging system:

```mermaid
graph TD
    MS["Mirror Site Entry"]
    
    MS --> URL["Site URL"]
    MS --> Tags["Classification Tags"]
    MS --> Date["Addition Date"]
    MS --> Notes["Optional Notes"]
    
    Tags --> Access["Access Requirements"]
    Tags --> Features["Feature Support"]
    Tags --> Network["Network Requirements"]
    
    Access --> Free["🆓 - Completely Free"]
    Access --> Quota["🔓 - Free Quota"]
    Access --> Login["🔒 - Requires Login"]
    Access --> ApiKey["🔑 - API Key Required"]
    Access --> Payment["💰 - Requires Payment"]
    Access --> Follow["👀 - Requires Following"]
    
    Features --> GPT4["💪 - GPT-4 Support"]
    Features --> Tools["🧰 - Multiple Models/Tools"]
    
    Network --> International["🌎 - International Network"]
```

**Diagram: Mirror Site Classification Taxonomy**

Sources: [README.md:47-59]()

### Tag Descriptions

The repository uses a consistent set of emoji icons to classify mirror sites:

| Tag | Description | Used In README |
|-----|-------------|----------------|
| 🆓 | Completely free, no login required | [README.md:50]() |
| 🔓 | Offers free usage quota | [README.md:51]() |
| 🔒 | Requires user login | [README.md:52]() |
| 🔑 | Requires API key | [README.md:53]() |
| 💰 | Requires payment | [README.md:54]() |
| 👀 | Requires following social media | [README.md:55]() |
| 💪 | Supports GPT-4 | [README.md:56]() |
| 🧰 | Supports multiple models or additional features | [README.md:57]() |
| 🌎 | Requires international network access | [README.md:58]() |
| 🏆 | Sponsor | [README.md:59]() |

Sources: [README.md:50-59]()

## Submission Format

When adding a new mirror site, follow the HTML table format used in the README files:

```html
<tr>
    <td>NUMBER</td>
    <td> <a href="SITE_URL" target="_blank">SITE_URL</a>
        <br> </td>
    <td>
                TAG1
                TAG2
                TAG3
    </td>
    <td>YYYY-MM-DD</td>
    <td>OPTIONAL_NOTES</td>
</tr>
```

This format is used in both the Chinese (README.md) and English (README_en.md) versions of the repository.

Sources: [README.md:62-1318](), [README_en.md:44-1369]()

## Repository Structure and Update Flow

The following diagram illustrates how contributions integrate into the repository structure:

```mermaid
flowchart LR
    subgraph "Contribution Sources"
        CS1["New Mirror Discovery"]
        CS2["Invalid Site Detection"]
    end

    subgraph "Issue Templates"
        IT1["AddMirrorSite.md"]
        IT2["ReportInvalidSite.md"]
    end

    subgraph "Repository Files"
        RF1["README.md"]
        RF2["README_en.md"]
        RF3["urls.json"]
        RF4["convert.py"]
    end

    CS1 --> IT1
    CS2 --> IT2
    IT1 --> |"Maintainer\nApproval"| RF1
    IT2 --> |"Maintainer\nVerification"| RF1
    RF1 --> |"Manual\nTranslation"| RF2
    RF1 --> |"URL\nExtraction"| RF4
    RF4 --> |"Generate"| RF3
```

**Diagram: Repository Update Workflow**

Sources: [README.md:1-17](), [README_en.md:1-17]()

## Testing and Verification

Before submitting a new mirror site, please:

1. Verify the site is functional and provides the claimed functionality
2. Test the site with both simple and complex prompts
3. Determine the correct classification tags based on actual usage
4. Note any special requirements or limitations of the site

This helps maintain the repository's quality and usefulness.

## Maintainer Workflow

Once a contribution is submitted, repository maintainers follow this process:

1. Review the submitted issue
2. Verify the site's functionality and classification
3. Add approved mirror sites to the README.md file
4. Update the README_en.md file with an English version
5. Run the convert.py script to update urls.json
6. Commit and push the changes to the repository

## Documentation Language Considerations

The repository maintains documentation in two languages:

- Chinese (primary): README.md
- English (secondary): README_en.md

When contributing, be aware that issue templates are primarily in Chinese, but English contributions are also accepted.

Sources: [README.md:3](), [README_en.md:3]()

## License and Legal Considerations

The repository operates under the MIT License, which permits free use, modification, and distribution. Contributors should ensure they have the right to share information about the mirror sites they submit.

Sources: [LICENSE:1-21]()

## Repository Importance

Your contributions help maintain an up-to-date directory of free ChatGPT resources, benefiting the global community of AI users. As noted in the README, if you find the project useful, consider starring it to support its continued development.

Sources: [README.md:17]()
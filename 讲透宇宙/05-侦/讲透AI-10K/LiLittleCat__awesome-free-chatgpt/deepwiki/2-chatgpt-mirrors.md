<!-- source: DeepWiki mcp.deepwiki.com · repo LiLittleCat/awesome-free-chatgpt · page 2 ChatGPT Mirrors · fetched 2026-11-19 -->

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


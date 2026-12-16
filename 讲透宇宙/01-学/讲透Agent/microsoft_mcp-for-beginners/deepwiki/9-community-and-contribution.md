<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · page 9 Community and Contribution · fetched 2026-11-13 -->

# Community and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE.md)
- [.github/ISSUE_TEMPLATE/PULL_REQUEST_TEMPLATE.md](.github/ISSUE_TEMPLATE/PULL_REQUEST_TEMPLATE.md)
- [translations/de/README.md](translations/de/README.md)
- [translations/es/README.md](translations/es/README.md)
- [translations/fa/README.md](translations/fa/README.md)
- [translations/fr/README.md](translations/fr/README.md)
- [translations/hi/README.md](translations/hi/README.md)
- [translations/hk/README.md](translations/hk/README.md)
- [translations/ja/README.md](translations/ja/README.md)
- [translations/ko/README.md](translations/ko/README.md)
- [translations/pl/README.md](translations/pl/README.md)
- [translations/pt/README.md](translations/pt/README.md)
- [translations/tw/README.md](translations/tw/README.md)
- [translations/zh/README.md](translations/zh/README.md)

</details>



## Purpose and Scope

This document describes the community infrastructure and contribution mechanisms for the MCP for Beginners repository. It covers the technical implementation of the contribution workflow, translation automation system, and community engagement channels. For detailed contribution guidelines and quality standards, see [Contributing Guidelines](#9.1). For translation processes, see [Internationalization Support](#9.2). For community event information and support channels, see [Community Resources](#9.3).

## Contribution Workflow Architecture

The repository implements a structured contribution workflow using GitHub's issue and pull request templating system, combined with automated Contributor License Agreement (CLA) verification.

**Contribution Workflow**

```mermaid
graph TB
    Contributor["Contributor"]
    Fork["Fork Repository<br/>microsoft/mcp-for-beginners"]
    Clone["Local Clone"]
    
    subgraph "Issue Creation"
        IssueTemplate[".github/ISSUE_TEMPLATE/<br/>ISSUE_TEMPLATE.md"]
        IssueTypes["Issue Types:<br/>- bug report<br/>- feature request<br/>- documentation<br/>- regression"]
    end
    
    subgraph "Development"
        LocalBranch["Feature Branch"]
        Changes["Code/Documentation<br/>Changes"]
        Testing["Local Testing"]
    end
    
    subgraph "Pull Request"
        PRTemplate[".github/ISSUE_TEMPLATE/<br/>PULL_REQUEST_TEMPLATE.md"]
        PRChecks["PR Checks:<br/>- Breaking changes?<br/>- Docs update needed?<br/>- Change type"]
    end
    
    subgraph "Automated Verification"
        CLABot["CLA Bot"]
        CLACheck["CLA Verification<br/>cla.opensource.microsoft.com"]
        CLASign["Sign CLA<br/>(one-time)"]
    end
    
    subgraph "Review Process"
        Maintainers["Repository Maintainers"]
        Review["Code Review"]
        Merge["Merge to Main"]
    end
    
    Contributor --> Fork
    Fork --> Clone
    
    Contributor --> IssueTemplate
    IssueTemplate --> IssueTypes
    
    Clone --> LocalBranch
    LocalBranch --> Changes
    Changes --> Testing
    Testing --> PRTemplate
    
    PRTemplate --> PRChecks
    PRChecks --> CLABot
    CLABot --> CLACheck
    CLACheck -->|"First contribution"| CLASign
    CLASign --> Maintainers
    CLACheck -->|"Already signed"| Maintainers
    
    Maintainers --> Review
    Review --> Merge
```

Sources: [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE.md:1-36](), [.github/ISSUE_TEMPLATE/PULL_REQUEST_TEMPLATE.md:1-34](), [translations/es/README.md:338-352]()

### Issue Template Structure

The repository provides a standardized issue template that categorizes contributions and ensures sufficient information for triage.

| Field | Purpose | Code Location |
|-------|---------|---------------|
| Issue Type | Classifies submission (bug, feature, docs, regression) | [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE.md:8-13]() |
| Reproduction Steps | Documents minimal reproduction path | [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE.md:15-16]() |
| Log Messages | Captures failure output | [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE.md:18-19]() |
| Expected Behavior | Defines desired outcome | [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE.md:21-22]() |
| Environment Info | OS, version, azd version | [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE.md:24-31]() |

Sources: [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE.md:1-36]()

### Pull Request Template Structure

The PR template enforces quality checks before merge consideration.

| Section | Validation | Code Location |
|---------|-----------|---------------|
| Purpose | Describes intent and problem solved | [.github/ISSUE_TEMPLATE/PULL_REQUEST_TEMPLATE.md:1-3]() |
| Breaking Changes | Tests against existing environments | [.github/ISSUE_TEMPLATE/PULL_REQUEST_TEMPLATE.md:5-13]() |
| Documentation Impact | Flags need for learn.microsoft.com updates | [.github/ISSUE_TEMPLATE/PULL_REQUEST_TEMPLATE.md:15-22]() |
| Change Classification | Categorizes as bugfix, feature, refactor, docs, etc. | [.github/ISSUE_TEMPLATE/PULL_REQUEST_TEMPLATE.md:24-33]() |

Sources: [.github/ISSUE_TEMPLATE/PULL_REQUEST_TEMPLATE.md:1-34]()

### CLA Verification Process

All contributions require acceptance of the Microsoft Contributor License Agreement (CLA).

```mermaid
graph LR
    PR["Pull Request<br/>Submitted"]
    CLABot["CLA Bot<br/>Automated Check"]
    
    subgraph "CLA Status"
        Signed["CLA Previously<br/>Signed"]
        NotSigned["CLA Not Signed"]
    end
    
    subgraph "CLA Service"
        CLAPortal["cla.opensource.microsoft.com"]
        CLASignature["Sign CLA<br/>(applies to all Microsoft repos)"]
    end
    
    subgraph "PR Decoration"
        StatusCheck["Status Check:<br/>Pass/Fail"]
        Comment["Bot Comment<br/>with Instructions"]
    end
    
    PR --> CLABot
    CLABot --> Signed
    CLABot --> NotSigned
    
    Signed --> StatusCheck
    NotSigned --> CLAPortal
    CLAPortal --> CLASignature
    CLASignature --> StatusCheck
    
    StatusCheck --> Comment
```

Sources: [translations/es/README.md:346-350](), [translations/zh/README.md:347-350]()

## Translation Infrastructure

The repository implements automated translation using GitHub Actions and the Co-op Translator service, supporting 50+ languages.

**Translation Automation System**

```mermaid
graph TB
    subgraph "Source Content"
        MainREADME["README.md<br/>(English source)"]
        ContentHash["original_hash:<br/>dcddd875433f8f6ea4d2603f17b9746e"]
    end
    
    subgraph "GitHub Actions"
        TranslationAction["co-op-translator<br/>GitHub Action"]
        TriggerEvent["Triggers:<br/>- Push to main<br/>- Manual workflow"]
    end
    
    subgraph "Co-op Translator Service"
        CoOpService["github.com/Azure/<br/>co-op-translator"]
        TranslationEngine["AI Translation<br/>Service"]
    end
    
    subgraph "Generated Translations"
        LangTable["CO-OP TRANSLATOR<br/>LANGUAGES TABLE"]
        TranslatedFiles["translations/<language_code>/<br/>README.md"]
        Metadata["CO_OP_TRANSLATOR_METADATA:<br/>- original_hash<br/>- translation_date<br/>- source_file<br/>- language_code"]
    end
    
    subgraph "Supported Languages"
        Category1["European:<br/>es, fr, de, pl, pt, it"]
        Category2["Asian:<br/>zh, ja, ko, hi, th, vi"]
        Category3["Other:<br/>ar, ru, tr, he, fa, sw"]
        Total["Total: 50+ languages"]
    end
    
    MainREADME --> ContentHash
    ContentHash --> TranslationAction
    TriggerEvent --> TranslationAction
    
    TranslationAction --> CoOpService
    CoOpService --> TranslationEngine
    
    TranslationEngine --> TranslatedFiles
    TranslatedFiles --> Metadata
    TranslatedFiles --> LangTable
    
    LangTable --> Category1
    LangTable --> Category2
    LangTable --> Category3
    Category1 --> Total
    Category2 --> Total
    Category3 --> Total
```

Sources: [translations/es/README.md:1-9](), [translations/zh/README.md:1-9](), [translations/fr/README.md:1-9](), [translations/es/README.md:35]()

### Translation File Structure

Each translated file contains embedded metadata for version tracking and synchronization.

**Example Translation Metadata** (from Spanish translation):

```markdown
CO_OP_TRANSLATOR_METADATA:
{
  "original_hash": "dcddd875433f8f6ea4d2603f17b9746e",
  "translation_date": "2025-12-18T18:51:18+00:00",
  "source_file": "README.md",
  "language_code": "es"
}
```

Sources: [translations/es/README.md:1-9](), [translations/zh/README.md:1-9](), [translations/fr/README.md:1-9]()

### Language Coverage Matrix

| Region | Languages | File Pattern |
|--------|-----------|--------------|
| Romance Languages | `es`, `fr`, `pt`, `it` | `translations/{code}/README.md` |
| Germanic Languages | `de`, `nl`, `sv`, `no` | `translations/{code}/README.md` |
| East Asian | `zh`, `ja`, `ko`, `tw`, `hk` | `translations/{code}/README.md` |
| South Asian | `hi`, `bn`, `kn`, `ml`, `mr`, `ne`, `pa`, `ta`, `te`, `ur` | `translations/{code}/README.md` |
| Slavic Languages | `pl`, `ru`, `uk`, `sr`, `hr`, `cs`, `sk`, `sl`, `bg` | `translations/{code}/README.md` |
| Middle Eastern | `ar`, `fa`, `he`, `tr` | `translations/{code}/README.md` |
| Other | `sw`, `id`, `ms`, `th`, `vi`, `tl`, `pcm` | `translations/{code}/README.md` |

Sources: [translations/es/README.md:35](), [translations/zh/README.md:35](), [translations/ja/README.md:35]()

### Translation Table Generation

Each translated README dynamically generates a language navigation table:

```markdown
<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabic](../ar/README.md) | [Bengali](../bn/README.md) | ...
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->
```

The markers `CO-OP TRANSLATOR LANGUAGES TABLE START/END` indicate automatically managed content that updates with each translation run.

Sources: [translations/es/README.md:34-36](), [translations/zh/README.md:34-36]()

## Community Engagement Channels

The MCP ecosystem provides multiple channels for community interaction, organized by purpose and audience.

**Community Channels Architecture**

```mermaid
graph TB
    subgraph "Real-Time Communication"
        Discord["Microsoft Foundry Discord<br/>discord.gg/nTYy5BXMWG"]
        DiscordBadge["dcbadge.limes.pink/api/<br/>server/nTYy5BXMWG"]
        DiscordPurpose["Purpose:<br/>- Quick questions<br/>- Peer support<br/>- Community events"]
    end
    
    subgraph "Asynchronous Discussion"
        GitHubDiscussions["github.com/orgs/<br/>modelcontextprotocol/<br/>discussions"]
        ForumBadge["aka.ms/foundry/forum"]
        ForumPurpose["Purpose:<br/>- Product feedback<br/>- Bug reports<br/>- Technical Q&A"]
    end
    
    subgraph "Issue Tracking"
        RepoIssues["github.com/microsoft/<br/>mcp-for-beginners/issues"]
        IssueStats["GitHub Issues Badge:<br/>img.shields.io/github/<br/>issues/microsoft/<br/>mcp-for-beginners"]
        IssuePurpose["Purpose:<br/>- Curriculum bugs<br/>- Content requests<br/>- Documentation fixes"]
    end
    
    subgraph "Learning Events"
        DevDays["MCP Dev Days<br/>developer.microsoft.com/<br/>reactor/series/S-1563"]
        BootCamp["MCP Boot Camp<br/>series/s-1568 (EN)<br/>series/S-1566 (BR)<br/>series/S-1567 (ES)"]
        TutorialSeries["Let's Learn MCP<br/>aka.ms/letslearnmcp-{language}"]
    end
    
    Discord --> DiscordBadge
    DiscordBadge --> DiscordPurpose
    
    GitHubDiscussions --> ForumBadge
    ForumBadge --> ForumPurpose
    
    RepoIssues --> IssueStats
    IssueStats --> IssuePurpose
    
    DevDays --> BootCamp
    BootCamp --> TutorialSeries
```

Sources: [translations/es/README.md:22-27](), [translations/es/README.md:263-301](), [translations/es/README.md:319-326]()

### Discord Community Structure

The Microsoft Foundry Discord server serves as the primary real-time community hub.

**Discord Integration Points**:
- Badge URL: `dcbadge.limes.pink/api/server/nTYy5BXMWG`
- Invite Link: `discord.gg/nTYy5BXMWG`
- Badge Display: Embedded in all translated READMEs at header and support sections

Sources: [translations/es/README.md:22](), [translations/es/README.md:321](), [translations/zh/README.md:22]()

### Developer Forum

The Microsoft Foundry Developer Forum provides structured feedback channels:

**Forum Badge Implementation**:
```markdown
[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)
```

Sources: [translations/es/README.md:325](), [translations/zh/README.md:325]()

### GitHub Repository Statistics

The repository displays live contribution metrics using shields.io badges:

| Badge | URL Pattern | Purpose |
|-------|-------------|---------|
| Contributors | `img.shields.io/github/contributors/microsoft/mcp-for-beginners.svg` | Shows contributor count |
| Issues | `img.shields.io/github/issues/microsoft/mcp-for-beginners.svg` | Displays open issues |
| Pull Requests | `img.shields.io/github/issues-pr/microsoft/mcp-for-beginners.svg` | Shows open PRs |
| Watchers | `img.shields.io/github/watchers/microsoft/mcp-for-beginners.svg?style=social` | Tracks repository watchers |
| Forks | `img.shields.io/github/forks/microsoft/mcp-for-beginners.svg?style=social` | Displays fork count |
| Stars | `img.shields.io/github/stars/microsoft/mcp-for-beginners?style=social` | Shows star count |

Sources: [translations/es/README.md:12-19](), [translations/zh/README.md:12-19]()

## Learning Events Infrastructure

The community hosts structured learning events with on-demand content.

**Event Series Architecture**

```mermaid
graph TB
    subgraph "MCP Dev Days July 2025"
        DevDaysMain["developer.microsoft.com/<br/>reactor/series/S-1563"]
        Day1["Day 1:<br/>Productivity, DevTools,<br/>Community"]
        Day2["Day 2:<br/>Building MCP Servers,<br/>Best Practices"]
        Day1Topics["Topics:<br/>- VS Code/Visual Studio<br/>- GitHub Copilot<br/>- Community tools"]
        Day2Topics["Topics:<br/>- Server construction<br/>- Security practices<br/>- Azure deployment"]
    end
    
    subgraph "MCP Boot Camp August 2025"
        BootCampEN["English:<br/>series/s-1568"]
        BootCampBR["Brazil Portuguese:<br/>series/S-1566"]
        BootCampES["Spanish:<br/>series/S-1567"]
        BootCampContent["Content:<br/>- Create MCP servers<br/>- VS Code integration<br/>- Azure deployment"]
    end
    
    subgraph "Tutorial Series"
        CSharpTutorial["C#:<br/>aka.ms/letslearnmcp-csharp"]
        JavaTutorial["Java:<br/>aka.ms/letslearnmcp-java"]
        JSTutorial["JavaScript:<br/>aka.ms/letslearnmcp-javascript"]
        PythonTutorial["Python:<br/>aka.ms/letslearnmcp-python"]
        TutorialContent["Content:<br/>- MCP introduction<br/>- First server creation<br/>- Language-specific patterns"]
    end
    
    DevDaysMain --> Day1
    DevDaysMain --> Day2
    Day1 --> Day1Topics
    Day2 --> Day2Topics
    
    BootCampEN --> BootCampContent
    BootCampBR --> BootCampContent
    BootCampES --> BootCampContent
    
    CSharpTutorial --> TutorialContent
    JavaTutorial --> TutorialContent
    JSTutorial --> TutorialContent
    PythonTutorial --> TutorialContent
```

Sources: [translations/es/README.md:263-287](), [translations/es/README.md:289-295](), [translations/es/README.md:297-301]()

### MCP Dev Days Structure

**Day 1 Focus**: Developer productivity and community ecosystem
- URL: `developer.microsoft.com/en-us/reactor/series/S-1563/`
- Partners: Arcade, Block, Okta, Neon
- Demos: VS Code, Visual Studio, GitHub Copilot, community tools

**Day 2 Focus**: Server implementation and production deployment
- URL: Same series, different session
- Topics: Server construction, prompt-driven development, security, Azure services
- Target Audience: Developers, tool builders, AI product strategists

Sources: [translations/es/README.md:268-287](), [translations/zh/README.md:264-287]()

### Boot Camp Series

The Boot Camp provides intensive video-based training in multiple languages:

| Language | Series URL | Content Source |
|----------|-----------|----------------|
| English | `developer.microsoft.com/reactor/series/s-1568` | MCP for Beginners curriculum |
| Brazilian Portuguese | `developer.microsoft.com/reactor/series/S-1566` | Translated curriculum |
| Spanish | `developer.microsoft.com/reactor/series/S-1567` | Translated curriculum |

Sources: [translations/es/README.md:289-294](), [translations/zh/README.md:291-294]()

### Language-Specific Tutorial Series

Each major language has dedicated tutorial content:

```markdown
Let's Learn MCP Tutorial URLs:
- C#: https://aka.ms/letslearnmcp-csharp
- Java: https://aka.ms/letslearnmcp-java
- JavaScript: https://aka.ms/letslearnmcp-javascript
- Python: https://aka.ms/letslearnmcp-python
```

Sources: [translations/es/README.md:298-301](), [translations/zh/README.md:298-301]()

## Acknowledgments and Attribution

The repository explicitly credits community contributors:

**Microsoft Valued Professional Contributions**:
- Contributor: Shivam Goyal
- LinkedIn: `linkedin.com/in/shivam2003/`
- Contribution Type: Code samples

Sources: [translations/es/README.md:337](), [translations/zh/README.md:337]()

## Licensing and Open Source

All curriculum content is available under the MIT License:

**License Location**: [LICENSE:1-end]()

**Code of Conduct**: The project adopts the Microsoft Open Source Code of Conduct
- URL: `opensource.microsoft.com/codeofconduct/`
- FAQ: `opensource.microsoft.com/codeofconduct/faq/`
- Contact: `opencode@microsoft.com`

Sources: [translations/es/README.md:343-352](), [translations/zh/README.md:343-353]()

## Related Pages

- **[Contributing Guidelines](#9.1)**: Detailed contribution workflow, quality standards, and issue/PR templates
- **[Internationalization Support](#9.2)**: Translation infrastructure, language support matrix, and Co-op Translator configuration
- **[Community Resources](#9.3)**: Discord channels, forum guidelines, event calendars, and support resources

---


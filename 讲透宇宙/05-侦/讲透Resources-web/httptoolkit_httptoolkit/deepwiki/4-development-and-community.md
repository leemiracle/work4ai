<!-- source: DeepWiki mcp.deepwiki.com · repo httptoolkit/httptoolkit · page 4 Development and Community · fetched 2026-11-16 -->

# Development and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feedback.md](.github/ISSUE_TEMPLATE/feedback.md)
- [README.md](README.md)

</details>



This document provides essential information for developers interested in contributing to HTTP Toolkit. It covers the project structure, contribution process, issue reporting guidelines, and licensing model. For information about specific features of HTTP Toolkit, see [Features](#3).

## Project Structure

HTTP Toolkit is organized as a set of interconnected repositories within the [httptoolkit GitHub organization](https://github.com/httptoolkit). Each repository has a specific purpose and functionality within the overall system.

```mermaid
flowchart TD
    subgraph "HTTP Toolkit Organization"
        Website["httptoolkit-website<br>Marketing, docs & blog"]
        UI["httptoolkit-ui<br>TypeScript + React app<br>Core UI functionality"]
        Server["httptoolkit-server<br>TypeScript + Node.js<br>Backend services"]
        Mockttp["mockttp<br>HTTP(S) proxy library"]
        Android["httptoolkit-android<br>Native Kotlin/Java app"]
        Desktop["httptoolkit-desktop<br>Electron wrapper"]
        
        Desktop --> UI
        Desktop --> Server
        Server --> Mockttp
        
        classDef repo fill:#f9f9f9,stroke:#333,stroke-width:1px;
        class Website,UI,Server,Mockttp,Android,Desktop repo;
    end
```

Sources: [README.md:69-77]()

The main repositories and their functions:

| Repository | Description | Technology Stack |
|------------|-------------|-----------------|
| [httptoolkit-website](https://github.com/httptoolkit/httptoolkit-website) | Marketing site, blog, and documentation | - |
| [httptoolkit-ui](https://github.com/httptoolkit/httptoolkit-ui) | The core user interface that handles most functionality | TypeScript + React |
| [httptoolkit-server](https://github.com/httptoolkit/httptoolkit-server) | Backend functionality for proxy management and client interception | TypeScript + Node.js |
| [mockttp](https://github.com/httptoolkit/mockttp) | The HTTP(S) proxy library that powers traffic interception | TypeScript |
| [httptoolkit-android](https://github.com/httptoolkit/httptoolkit-android) | Native Android app for certificate trust & interception | Kotlin + Java |
| [httptoolkit-desktop](https://github.com/httptoolkit/httptoolkit-desktop) | Combines UI & server into installable desktop app | TypeScript + Electron |

Sources: [README.md:69-77]()

## Contribution Process

HTTP Toolkit welcomes various types of contributions from the community. All contributors receive free HTTP Toolkit Pro accounts as recognition for their efforts.

```mermaid
flowchart LR
    subgraph "Types of Contributions"
        Code["Code Contributions"]
        Docs["Documentation"]
        Content["Articles & Blog Posts"]
        Bugs["Bug Reports"]
        Security["Security Reports"]
        Other["Other Helpful Work"]
    end
    
    subgraph "Contribution Flow"
        Find["Find Issue/Feature<br>to Work On"]
        Fork["Fork Repository"]
        Develop["Develop Changes"]
        PR["Submit PR/Contribution"]
        Review["Review Process"]
        Merge["Merge & Release"]
        Reward["Free Pro Account"]
    end
    
    Find --> Fork --> Develop --> PR --> Review --> Merge --> Reward
    
    Code & Docs & Content & Bugs & Security & Other --> Find
```

Sources: [README.md:57-62]()

### How to Contribute

1. **Find an area to contribute**: Check the [open issues](https://github.com/httptoolkit/httptoolkit/issues) for ideas or to see what features users are requesting.

2. **Choose a repository**: Based on what you want to contribute to, select the appropriate repository from the GitHub organization.

3. **Follow repository-specific guidelines**: Each repository has its own README with setup instructions.

4. **Make your contribution**: This can be code, documentation, bug reports, or anything else that helps the project.

5. **Claim your Pro account**: After making a contribution, [contact HTTP Toolkit](https://httptoolkit.com/contact) with the email you'd like associated with your Pro account.

Sources: [README.md:59-62](), [README.md:77-78]()

## Issue Reporting and Feedback

HTTP Toolkit uses a structured process for collecting user feedback and bug reports to ensure effective issue management.

```mermaid
flowchart TD
    User["User"] --> HasFeedback["Has Feedback"]
    
    HasFeedback --> Question["Question/Help"]
    HasFeedback --> Bug["Bug Report"]
    HasFeedback --> Feature["Feature Suggestion"]
    
    Question --> StackOverflow["Stack Overflow<br>with http-toolkit tag"]
    
    Bug --> CheckExisting{"Check Existing<br>Issues"}
    Feature --> CheckExisting
    
    CheckExisting -->|"New Issue"| FillTemplate["Fill Issue Template"]
    CheckExisting -->|"Already Reported"| VoteExisting["Vote on Existing Issue<br>:+1: Reaction"]
    
    FillTemplate --> Submit["Submit GitHub Issue"]
    
    Submit --> Triage["Triage by Maintainers"]
    VoteExisting --> Prioritization["Prioritization<br>Based on Votes"]
    
    Triage --> Implementation["Implementation"]
    Prioritization --> Implementation
```

Sources: [.github/ISSUE_TEMPLATE/bug.yml](), [.github/ISSUE_TEMPLATE/feedback.md](), [.github/ISSUE_TEMPLATE/config.yml]()

### Bug Reports

For bug reports, HTTP Toolkit uses a structured issue template that collects:

1. Reproduction steps
2. Frequency of the issue
3. Operating system information
4. Details of involved applications/devices
5. Error screenshots (if applicable)
6. Additional context

Before submitting a bug report, users are encouraged to search for existing reports of the same issue.

Sources: [.github/ISSUE_TEMPLATE/bug.yml:1-80]()

### Feature Suggestions

Feature suggestions follow a similar process:

1. Check if the feature has already been suggested
2. Use the feature suggestion template to describe the idea
3. Let others vote on the suggestion using GitHub reactions

The most popular feature suggestions (sorted by reaction count) help guide the project's roadmap.

Sources: [.github/ISSUE_TEMPLATE/feedback.md:1-24](), [.github/ISSUE_TEMPLATE/config.yml:9-12]()

### Support Questions

For help using HTTP Toolkit, users are directed to ask questions on Stack Overflow with the `http-toolkit` tag, keeping the GitHub issue tracker focused on development feedback.

Sources: [.github/ISSUE_TEMPLATE/config.yml:3-8]()

## Licensing Model

HTTP Toolkit uses a dual licensing approach:

```mermaid
flowchart LR
    subgraph "HTTP Toolkit Codebase"
        direction TB
        
        subgraph "HTTP Toolkit-Specific Components"
            UI["httptoolkit-ui"]
            Server["httptoolkit-server"]
            Desktop["httptoolkit-desktop"]
            Android["httptoolkit-android"]
            Website["httptoolkit-website"]
        end
        
        subgraph "General-Purpose Libraries"
            Mockttp["mockttp"]
            OtherLibs["Other reusable libraries"]
        end
    end
    
    HTTP_Specific["AGPL License<br>Ensures derivatives<br>remain open source"] --> UI & Server & Desktop & Android & Website
    Permissive["Apache-2/MIT Licenses<br>More permissive for<br>general-purpose use"] --> Mockttp & OtherLibs
```

Sources: [README.md:65-68]()

- **Copyleft AGPL**: Used for HTTP Toolkit-specific components, ensuring that all direct derivative projects are also open-source.

- **Permissive Apache-2/MIT**: Used for general-purpose, reusable libraries to allow broader adoption and usage.

This licensing model supports HTTP Toolkit's commitment to open-source development while ensuring sustainable ongoing development.

Sources: [README.md:65-68]()

## Funding Model

HTTP Toolkit is sustainably funded through multiple channels:

1. **Pro users**: Individual users who purchase Pro subscriptions
2. **EU's Horizon 2020**: Funding received as part of NGI Pointer
3. **NLnet**: Funding received as part of NGI Zero Entrust

This mixed funding model helps maintain the project's independence and sustainability while keeping the entire codebase open source.

Sources: [README.md:4]()

---


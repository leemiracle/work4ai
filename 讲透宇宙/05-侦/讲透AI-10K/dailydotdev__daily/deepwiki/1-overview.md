<!-- source: DeepWiki mcp.deepwiki.com · repo dailydotdev/daily · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)
- [assets/github repo banner with browser.png](assets/github repo banner with browser.png)
- [assets/github repo star graphic.png](assets/github repo star graphic.png)

</details>



This document provides a technical overview of the daily.dev system, its core architecture, components, and their interactions. daily.dev is a professional network for developers designed to facilitate knowledge discovery, community interactions, and collaborative growth within the developer ecosystem.

For detailed information about specific features, see [Features](#1.1). For a deeper dive into architecture, see [System Architecture](#1.2).

## What is daily.dev?

daily.dev is a platform that offers developers personalized content, community spaces, and search capabilities. It's available as browser extensions for Chrome and Edge, and as a Progressive Web App (PWA) for mobile access. The platform works offline and is designed to help developers:

- Discover professional knowledge
- Participate in developer communities
- Search for developer-specific content
- Collaborate with other developers

Sources: [README.md:48-53]()

## Ecosystem Architecture

The daily.dev ecosystem consists of multiple interconnected components organized across several repositories.

```mermaid
graph TD
    subgraph "User Interfaces"
        ChromeExt["Chrome Extension"]
        EdgeExt["Edge Extension"]
        PWA["Progressive Web App"]
    end
    
    subgraph "Repository Structure"
        daily["daily - Main Repository"]
        apps["apps - Frontend Monorepo"]
        docs["docs - Product Documentation"]
        action["action-devcard - GitHub Action"]
    end
    
    subgraph "Backend Services"
        Redirector["Daily Redirector"]
        Monetization["Daily Monetization"]
        Auth["Authentication Services"]
    end
    
    User["Developer User"] --> ChromeExt
    User --> EdgeExt
    User --> PWA
    
    apps --> ChromeExt
    apps --> EdgeExt
    apps --> PWA
    
    ChromeExt --> Redirector
    EdgeExt --> Redirector
    PWA --> Redirector
    
    ChromeExt --> Monetization
    EdgeExt --> Monetization
    PWA --> Monetization
    
    ChromeExt --> Auth
    EdgeExt --> Auth
    PWA --> Auth
    
    daily -.-> apps
    daily -.-> docs
    daily -.-> action
```

Sources: [README.md:100-116]()

## Repository Structure

The daily.dev codebase is distributed across several repositories, each with a specific purpose:

| Repository | Description |
|------------|-------------|
| **daily** | This main repository serves as a central hub providing documentation, community support, and general information. |
| **apps** | A monorepo containing all frontend-related projects, including the browser extensions and web application. |
| **docs** | Contains the official product documentation. |
| **action-devcard** | GitHub Actions for adding daily DevCard to GitHub profiles. |

Sources: [README.md:100-116]()

## Platform Availability

daily.dev is accessible via:

```mermaid
flowchart LR
    User["Developer"] --> Platforms

    subgraph Platforms
        ChromeExt["Chrome Extension"]
        EdgeExt["Edge Extension"]
        MobilePWA["Mobile PWA"]
    end

    Platforms --> Features

    subgraph "Core Features"
        Features["daily.dev Features"] --> Feed["Personalized News Feed"]
        Features --> Communities["Dev Communities"]
        Features --> Search["Developer Search"]
        Features --> Collab["Collaboration Tools"]
    end
```

Sources: [README.md:70-85]()

## Frontend Architecture

The daily.dev frontend is structured within a monorepo (`apps`) that contains both the browser extensions and web application. This architecture ensures code consistency across different platforms.

```mermaid
graph TD
    subgraph "apps Monorepo"
        extension["Browser Extensions"]
        webapp["Web Application"]
        shared["Shared Components"]
    end

    extension --> shared
    webapp --> shared
    
    subgraph "User Experience"
        news["News Feed"]
        communities["Communities"]
        search["Search"]
        profile["User Profiles"]
    end
    
    extension --> news
    extension --> communities
    extension --> search
    extension --> profile
    
    webapp --> news
    webapp --> communities
    webapp --> search
    webapp --> profile
```

Sources: [README.md:112]()

## Backend Services

The daily.dev backend consists of several services that support the frontend applications:

1. **Daily Redirector**: Handles content routing and serving
2. **Daily Monetization**: Manages platform monetization features
3. **Authentication Services**: Handles user authentication and authorization

Note: These services are not available in local development environments.

Sources: [README.md:122]()

## Development and Contribution

The daily.dev ecosystem encourages community contributions. Developers can set up a local environment using Gitpod, which provides a pre-configured development environment.

```mermaid
flowchart TD
    Developer["Developer"] --> Fork["Fork Repository"]
    Fork --> Setup["Set Up with Gitpod"]
    Setup --> Develop["Develop Changes"]
    Develop --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main"]
    
    Developer -->|"Report Issues"| Issues["Bug Reports"]
    Developer -->|"Suggest Features"| Features["Feature Requests"]
    Developer -->|"Improve"| Documentation["Documentation"]
```

Sources: [README.md:118-131]()

## Local Development

For local development, Gitpod is the recommended approach as it comes with a pre-configured development environment. Note that some backend services (Daily Redirector, Daily Monetization, and Authentication services) are not available in the local development environment.

To start a local environment with Gitpod:

1. Click the Gitpod button in the main repository
2. Follow the automatic setup process

Sources: [README.md:118-122]()

## Integration with External Platforms

daily.dev integrates with various external platforms to extend its functionality and reach:

```mermaid
graph TD
    daily["daily.dev Platform"] --> Social["Social Media Integration"]
    daily --> Store["Swag Store"]
    daily --> Brand["Brand Assets"]
    
    Social --> Twitter["Twitter/X"]
    Social --> LinkedIn["LinkedIn"]
    Social --> Reddit["Reddit"]
    Social --> Telegram["Telegram"]
    Social --> WhatsApp["WhatsApp"]
    Social --> Mastodon["Mastodon"]
    
    daily --> PH["Product Hunt"]
    daily --> GH["GitHub"]
    GH --> Action["DevCard GitHub Action"]
```

Sources: [README.md:115-116](), [README.md:137-141]()

## License and Legal Information

daily.dev is licensed under the AGPL-3.0 license. This means that the source code is freely available and can be modified, but any modifications must also be made available under the same license if they are distributed.

Sources: [README.md:143-144]()

## Summary

daily.dev is a comprehensive platform designed for developers to discover content, engage with communities, and collaborate. It's available across multiple platforms and is structured as a collection of repositories that serve different purposes. The system encourages community contributions and provides tools to facilitate development.

The architecture separates frontend and backend concerns, with the frontend components organized in a monorepo for consistency. The backend services handle authentication, content routing, and monetization, although these are not available in local development environments.

---


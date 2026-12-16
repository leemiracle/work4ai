# Page: Overview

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

# Page: Features

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document details the core features of daily.dev, a professional network designed for developers to learn, collaborate, and grow together. For information about how these features are implemented at the system level, see [System Architecture](#1.2).

## Core Features Overview

daily.dev provides a comprehensive platform built around three primary feature sets that work together to create a unified developer experience.

```mermaid
graph TD
    dailydev["daily.dev Platform"]
    
    dailydev --> Feed["Personalized News Feed"]
    dailydev --> Communities["Developer Communities"]
    dailydev --> Search["Developer Search"]
    
    Feed --> ContentDiscovery["Content Discovery"]
    Feed --> Updates["Stay Up-to-date"]
    
    Communities --> Interaction["Ecosystem Interaction"]
    Communities --> Collaboration["Developer Collaboration"]
    
    Search --> FindResources["Find Resources"]
    Search --> DevContent["Developer-focused Content"]
```

Sources: [README.md:11-13](), [README.md:95-97]()

## Personalized News Feed

The personalized news feed is the primary content delivery mechanism of daily.dev, providing developers with curated technical content tailored to their interests and professional needs.

### Content Discovery and Personalization

The feed aggregates content from various technical sources, making it easier for developers to discover relevant information without having to visit multiple sites or sources.

```mermaid
flowchart LR
    ContentSources["Technical Content Sources"] --> daily.devPlatform["Content Aggregation System"]
    daily.devPlatform --> PersonalizationEngine["Personalization Engine"]
    UserPreferences["User Preferences & Behavior"] --> PersonalizationEngine
    PersonalizationEngine --> FeedDisplay["Personalized Feed Display"]
    FeedDisplay --> User["Developer User"]
```

Sources: [README.md:11-13](), [README.md:95-96]()

### Key Capabilities

- **Learning Hub**: Centralized location for professional development content
- **Update Stream**: Continuous flow of industry trends and technological developments
- **Personalized Experience**: Content delivery based on individual developer interests

## Developer Communities

The community features facilitate professional networking and collaboration among developers, creating spaces for knowledge exchange and team interaction.

### Community Structure and Interactions

daily.dev communities are designed to foster meaningful interactions based on shared professional interests and current industry trends.

```mermaid
graph TD
    Communities["Community System"]
    
    Communities --> InteractionSystem["Ecosystem Interaction"]
    Communities --> CollaborationTools["Developer Collaboration"]
    Communities --> Groups["Community Groups"]
    
    InteractionSystem --> Trends["Latest Trends"]
    InteractionSystem --> Discussions["Technical Discussions"]
    
    CollaborationTools --> Teams["Team Collaboration"]
    CollaborationTools --> NetworkBuilding["Network Building"]
    
    Groups --> Creation["Group Creation"]
    Groups --> Membership["Group Membership"]
```

Sources: [README.md:97]()

### Community Features

- **Ecosystem Interaction**: Discussion spaces centered around current development trends
- **Developer Collaboration**: Tools for working with other respected developers
- **Group Management**: Creation and participation in topic-focused developer groups

## Developer Search

The search functionality provides a specialized tool for finding technical resources and content, optimized specifically for developer needs.

### Search Architecture

The search system is built to understand developer-specific queries and contexts, delivering more relevant results than general-purpose search engines for technical topics.

```mermaid
flowchart TD
    Search["Search System"]
    Search --> ContentIndex["Content Indexing"]
    Search --> QueryProcessor["Query Processing"]
    Search --> ResultRanker["Result Ranking"]
    
    ContentIndex --> TechnicalArticles["Technical Articles"]
    ContentIndex --> DeveloperResources["Developer Resources"]
    
    QueryProcessor --> DeveloperTerms["Developer Terminology"]
    QueryProcessor --> TechnicalQueries["Technical Query Analysis"]
    
    ResultRanker --> RelevanceScoring["Relevance Scoring"]
    ResultRanker --> DeveloperContext["Developer Context"]
```

Sources: [README.md:13]()

### Search Capabilities

- **Developer-Focused Results**: Prioritizes content relevant to software development
- **Resource Discovery**: Efficient finding of technical documentation, tutorials, and tools
- **Integrated Experience**: Seamless connection with the content and community systems

## Platform Availability

daily.dev is available across multiple platforms to integrate seamlessly into different developer workflows.

### Distribution Channels

| Platform | Description | Offline Support |
|----------|-------------|----------------|
| Chrome Extension | Browser extension for Google Chrome | Yes |
| Edge Extension | Browser extension for Microsoft Edge | Yes |
| Progressive Web App | Mobile-optimized web application | Yes |

```mermaid
graph LR
    PlatformDistribution["Platform Distribution"]
    
    PlatformDistribution --> BrowserExtensions["Browser Extensions"]
    PlatformDistribution --> WebApp["Progressive Web App"]
    
    BrowserExtensions --> ChromeExtension["Chrome Extension"]
    BrowserExtensions --> EdgeExtension["Edge Extension"]
    
    WebApp --> MobileAccess["Mobile Access"]
    WebApp --> OfflineCapability["Offline Capability"]
```

Sources: [README.md:71-84]()

## Offline Capabilities

The platform includes offline functionality, ensuring users can continue to access content even without an internet connection.

### Offline Features

- **Content Caching**: Previously loaded content remains accessible offline
- **Reading Continuity**: Ability to continue reading saved articles
- **Cross-Device Synchronization**: Updates sync when connectivity is restored

Sources: [README.md:53]()

## Feature Integration

All daily.dev features are designed to work together as a cohesive ecosystem, providing a seamless experience across content discovery, community interaction, and technical search.

```mermaid
flowchart TD
    User["Developer User"] --> Platform["daily.dev Platform"]
    
    Platform --> Feed["Personalized Feed"]
    Platform --> Communities["Communities"]
    Platform --> Search["Search"]
    
    Feed --> ContentViewing["Content Viewing"]
    ContentViewing --> Communities
    
    Communities --> Discussions["Discussions"]
    Discussions --> Feed
    
    Search --> ContentDiscovery["Content Discovery"]
    ContentDiscovery --> Feed
    Search --> CommunityDiscovery["Community Discovery"]
    CommunityDiscovery --> Communities
```

Sources: [README.md:11-13](), [README.md:95-97]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document outlines the high-level architecture of daily.dev, describing how the system's components interact with each other to provide a cohesive developer platform. It covers the relationship between frontend applications, backend services, and associated repositories. For information about specific features, see [Features](#1.1), and for repository structure details, see [Repository Structure](#2).

## High-Level Architecture Overview

daily.dev is structured as a multi-platform application ecosystem that delivers personalized content, communities, and search functionality to developers across different interfaces.

```mermaid
flowchart TD
    subgraph "User Interfaces"
        ChromeExt["Chrome Extension"]
        EdgeExt["Edge Extension"]
        WebApp["Web Application"]
        PWA["Progressive Web App"]
    end

    subgraph "Frontend Monorepo (apps)"
        ExtensionApp["Extension App"]
        WebpageApp["Webpage App"]
        SharedComponents["Shared Components"]
        SharedHooks["Shared Hooks"]
        SharedConfig["Shared Config"]
    end

    subgraph "Backend Services"
        Redirector["Daily Redirector"]
        Monetization["Daily Monetization"]
        Auth["Authentication Services"]
        API["API Services"]
    end

    ChromeExt --> ExtensionApp
    EdgeExt --> ExtensionApp
    WebApp --> WebpageApp
    PWA --> WebpageApp
    
    ExtensionApp --> SharedComponents
    ExtensionApp --> SharedHooks
    ExtensionApp --> SharedConfig
    WebpageApp --> SharedComponents
    WebpageApp --> SharedHooks
    WebpageApp --> SharedConfig

    ExtensionApp --> Redirector
    ExtensionApp --> Monetization
    ExtensionApp --> Auth
    ExtensionApp --> API
    
    WebpageApp --> Redirector
    WebpageApp --> Monetization
    WebpageApp --> Auth
    WebpageApp --> API
```

Sources: [README.md:99-113]()

## Component Breakdown

### Frontend Applications

The frontend of daily.dev is organized as a monorepo containing multiple applications that share code components while serving different platforms.

```mermaid
flowchart TD
    subgraph "apps Repository"
        direction TB
        
        subgraph "Extension"
            ExtBackground["Background Scripts"]
            ExtContent["Content Scripts"]
            ExtPopup["Popup UI"]
            ExtNewtab["Newtab Page"]
        end
        
        subgraph "Webapp"
            WebHome["Home Page"]
            WebProfile["Profile Page"]
            WebCommunities["Communities"]
            WebSearch["Search"]
        end
        
        subgraph "Shared"
            Components["UI Components"]
            Hooks["React Hooks"]
            Utils["Utility Functions"]
            Types["TypeScript Types"]
            State["State Management"]
        end
        
        Extension --> Shared
        Webapp --> Shared
    end
```

Sources: [README.md:112]()

### Backend Services Architecture

Although not fully available in local development environments, daily.dev relies on several backend services to function.

```mermaid
flowchart LR
    subgraph "Frontend Applications"
        ExtApp["Extension Applications"]
        WebApp["Web Applications"]
    end
    
    subgraph "Backend Services"
        Redirector["Daily Redirector
        (Content Routing)"]
        
        Monetization["Daily Monetization
        (Revenue Generation)"]
        
        Auth["Authentication
        (User Identity)"]
        
        Feed["Feed Service
        (Content Personalization)"]
        
        Communities["Communities Service
        (Group Interactions)"]
        
        Search["Search Service
        (Dev Knowledge Index)"]
    end
    
    ExtApp --> |"API Requests"| Redirector
    ExtApp --> |"API Requests"| Monetization
    ExtApp --> |"API Requests"| Auth
    ExtApp --> |"API Requests"| Feed
    ExtApp --> |"API Requests"| Communities
    ExtApp --> |"API Requests"| Search
    
    WebApp --> |"API Requests"| Redirector
    WebApp --> |"API Requests"| Monetization
    WebApp --> |"API Requests"| Auth
    WebApp --> |"API Requests"| Feed
    WebApp --> |"API Requests"| Communities
    WebApp --> |"API Requests"| Search
```

Sources: [README.md:122]()

## Data Flow Architecture

The following diagram illustrates how data flows through the daily.dev system, from content sources to end users:

```mermaid
flowchart TD
    ContentSources["External Content Sources"] --> |"Content Aggregation"| FeedAPI["Feed API"]
    UserInteractions["User Interactions"] --> |"Engagement Data"| AnalyticsAPI["Analytics API"]
    
    FeedAPI --> |"Personalized Content"| FrontendApps["Frontend Applications"]
    AnalyticsAPI --> |"Personalization Parameters"| FeedAPI
    
    UserProfiles["User Profiles"] --> |"Preferences"| FeedAPI
    Communities["Community Data"] --> |"Group Content"| FrontendApps
    
    FrontendApps --> |"User Engagement"| AnalyticsAPI
    FrontendApps --> |"Profile Updates"| UserProfiles
    FrontendApps --> |"Community Participation"| Communities
    
    subgraph "User Interfaces"
        FrontendApps
    end
```

Sources: [README.md:93-96]()

## Cross-Platform Compatibility

daily.dev is designed to work across multiple platforms while maintaining a consistent user experience.

| Platform | Implementation | Key Features | Notes |
|----------|----------------|-------------|-------|
| Chrome | Extension | Full feature set | Primary platform |
| Edge | Extension | Full feature set | Feature parity with Chrome |
| Mobile | PWA | Optimized for smaller screens | Subset of desktop features |
| Web | Website | Full feature set | Accessible from any browser |

Sources: [README.md:69-85]()

## Repository Organization

The daily.dev ecosystem is distributed across several repositories, each with specific responsibilities:

```mermaid
graph TD
    subgraph "Repository Ecosystem"
        daily["daily
        (Main Repository/Docs)"]
        
        apps["apps
        (Frontend Monorepo)"]
        
        docs["docs
        (Product Documentation)"]
        
        action["action-devcard
        (GitHub Action)"]
    end
    
    daily --- apps
    daily --- docs
    daily --- action
```

Sources: [README.md:100-115]()

## Authentication Flow

The authentication system in daily.dev handles user identity across platforms:

```mermaid
sequenceDiagram
    participant User
    participant Extension
    participant WebApp
    participant AuthService
    
    User->>Extension: Opens extension
    Extension->>AuthService: Check auth status
    AuthService-->>Extension: Return auth state
    
    alt Not authenticated
        Extension->>User: Show login UI
        User->>Extension: Provide credentials
        Extension->>AuthService: Authentication request
        AuthService-->>Extension: Authentication token
        Extension->>Extension: Store token
    end
    
    User->>WebApp: Visit webapp
    WebApp->>AuthService: Check auth status
    AuthService-->>WebApp: Return auth state
    
    Note over Extension,WebApp: Synchronized authentication state
```

Sources: [README.md:122]()

## Development Environment

For local development, daily.dev provides a simplified environment through Gitpod. However, certain limitations exist in the local setup:

```mermaid
flowchart TD
    LocalDev["Local Development Environment"] --> FrontendApps["Frontend Applications"]
    
    subgraph "Available Locally"
        FrontendApps
    end
    
    subgraph "Not Available Locally"
        Redirector["Daily Redirector"]
        Monetization["Daily Monetization"]
        Auth["Authentication Services"]
    end
    
    style "Available Locally" stroke-dasharray: 5 5
    style "Not Available Locally" stroke-dasharray: 5 5
```

Sources: [README.md:119-122]()

## Integration with External Systems

daily.dev integrates with several external systems and platforms:

```mermaid
flowchart LR
    daily["daily.dev Platform"] --> GitHub["GitHub Integration"]
    daily --> SocialMedia["Social Media Sharing"]
    daily --> SwagStore["Merchandise Store"]
    
    GitHub --> DevCard["DevCard GitHub Action"]
    
    SocialMedia --> Twitter["Twitter/X"]
    SocialMedia --> LinkedIn["LinkedIn"]
    SocialMedia --> Reddit["Reddit"]
    SocialMedia --> Telegram["Telegram"]
    SocialMedia --> WhatsApp["WhatsApp"]
    SocialMedia --> Mastodon["Mastodon"]
```

Sources: [README.md:115-116]()

## Technology Stack Summary

The daily.dev platform utilizes the following key technologies:

| Component Area | Technologies |
|----------------|-------------|
| Frontend       | React, TypeScript, JavaScript |
| Backend        | Node.js (inferred) |
| Deployment     | Browser Extension, Progressive Web App |
| DevOps         | Gitpod for development environment |
| Integrations   | GitHub Actions |

Sources: [README.md:34-40]()

## Limitations and Constraints

- Backend services (Daily Redirector, Daily Monetization, Authentication) are not available in the local development environment
- For full functionality testing, developers must use the live environment
- Local development focuses primarily on frontend components

Sources: [README.md:122]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document provides a detailed overview of how the daily.dev codebase is organized across different repositories and components. It explains the purpose and relationship of each repository within the daily.dev ecosystem. For more information about specific frontend applications, see [Frontend Applications](#2.1).

## Repository Organization Overview

The daily.dev platform is distributed across several specialized repositories, each with a distinct purpose in the ecosystem.

```mermaid
graph TD
    subgraph "daily.dev Repository Ecosystem"
        daily["daily - Documentation & Community Hub"]
        docs["docs - Product Documentation"]
        apps["apps - Frontend Monorepo"]
        action["action-devcard - GitHub Integration"]
    end
```

Sources: [README.md:100-116]()

### Core Repositories

daily.dev's codebase is divided into the following repositories:

| Repository | Purpose | URL |
|------------|---------|-----|
| daily | Central hub for documentation and community | https://github.com/dailydotdev/daily |
| docs | Official product documentation | https://github.com/dailydotdev/docs |
| apps | Frontend monorepo for all client applications | https://github.com/dailydotdev/apps |
| action-devcard | GitHub Actions for DevCard profile integration | https://github.com/dailydotdev/action-devcard |

Sources: [README.md:100-116]()

## Repository Details

### daily (Main Repository)

The `daily` repository serves as the central hub for the entire daily.dev ecosystem. It doesn't contain application code but functions as:

- Documentation center
- Community engagement hub
- Entry point for contributors
- Central reference point for all other repositories

Key files in this repository include:

- `README.md` - Project overview, installation instructions, and links to other repositories
- `.github/` - Issue templates for bug reports and feature requests
- `assets/` - Graphics and media used in documentation

Sources: [README.md:105]()

### docs (Documentation Repository)

The `docs` repository contains the comprehensive product documentation for daily.dev, including:

- User guides
- API documentation
- Feature explanations
- Troubleshooting information

This repository serves as the knowledge base for both users and developers.

Sources: [README.md:107]()

### apps (Frontend Monorepo)

The `apps` repository is a monorepo that contains all frontend-related projects since daily.dev 3.0, including:

- Browser extensions for Chrome and Edge
- Web application
- Progressive Web App (PWA) for mobile devices
- Shared components and utilities

Using a monorepo structure allows for efficient code sharing between different frontend applications while maintaining separation of concerns.

Sources: [README.md:112]()

### action-devcard (GitHub Action)

The `action-devcard` repository contains a GitHub Action that enables users to add their daily DevCard to their GitHub profile. This integration showcases a user's daily.dev activity directly on their GitHub profile.

Sources: [README.md:116]()

## Repository and Platform Relationships

The following diagram illustrates how the repositories relate to end-user platforms:

```mermaid
graph TD
    subgraph "Repositories"
        apps["apps - Frontend Monorepo"]
        action["action-devcard - GitHub Action"]
    end
    
    subgraph "User-Facing Platforms"
        chrome["Chrome Extension"]
        edge["Edge Extension"]
        webapp["Web Application"]
        pwa["Progressive Web App"]
        github["GitHub Profile Integration"]
    end
    
    subgraph "Backend Services"
        redirector["Daily Redirector"]
        monetization["Daily Monetization"]
        auth["Authentication Services"]
    end
    
    apps --> chrome
    apps --> edge
    apps --> webapp
    apps --> pwa
    action --> github
    
    chrome --> redirector
    edge --> redirector
    webapp --> redirector
    pwa --> redirector
    
    chrome --> monetization
    edge --> monetization
    webapp --> monetization
    pwa --> monetization
    
    chrome --> auth
    edge --> auth
    webapp --> auth
    pwa --> auth
```

Sources: [README.md:71-85](), [README.md:112-116](), [README.md:122]()

## Local Development Environment

For local development, the repository structure is designed to work with GitPod, which provides a pre-configured environment:

```
https://gitpod.io/#https://github.com/dailydotdev/apps/
```

Important note: Not all services are available in the local development environment. The following backend services are not accessible locally:

- Daily Redirector
- Daily Monetization 
- Authentication services

These services are managed separately and are not part of the public repository structure.

Sources: [README.md:119-122]()

## Repository Interdependencies

The daily.dev ecosystem depends on the clear separation of concerns across repositories:

1. The `daily` repository references and links to all other repositories
2. The `apps` monorepo contains all client-facing code
3. The `docs` repository provides user and developer documentation
4. The `action-devcard` repository enables GitHub profile integration

This organization facilitates focused development, streamlined maintenance, and clear contribution pathways for the community.

Sources: [README.md:100-116]()

## Conclusion

The daily.dev codebase is organized into specialized repositories, each focusing on specific aspects of the platform. This structure makes the project more maintainable, easier to understand, and more accessible to contributors. The main application code resides in the `apps` monorepo, with supporting documentation in the `daily` and `docs` repositories, and GitHub integration in the `action-devcard` repository.

Understanding this repository structure is essential for contributors who want to navigate the codebase efficiently and make meaningful contributions to the daily.dev ecosystem.

---

# Page: Frontend Applications

# Frontend Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a detailed overview of daily.dev's frontend applications architecture, organization, and components. It covers the frontend monorepo structure, the various applications it contains, and how they relate to each other. For information about the overall repository structure, see [Repository Structure](#2).

## Overview

daily.dev delivers its user experience through multiple frontend applications, all organized within a single monorepo. These applications share code while targeting different platforms and form factors, including browser extensions for Chrome and Edge, as well as a Progressive Web App (PWA) for mobile devices.

```mermaid
graph TD
    subgraph "Frontend Monorepo - apps"
        extension["Browser Extensions"]
        webapp["Web Application"]
        pwa["Progressive Web App"]
        shared["Shared Components & Logic"]
    end
    
    extension --> shared
    webapp --> shared
    pwa --> shared
    
    subgraph "Target Platforms"
        chrome["Chrome Browser"]
        edge["Edge Browser"]
        mobile["Mobile Devices"]
        web["Web Browsers"]
    end
    
    extension --> chrome
    extension --> edge
    pwa --> mobile
    webapp --> web
```

Sources: [README.md:111-112]()

## Monorepo Structure

The frontend applications are maintained in a dedicated monorepo called "apps" that contains all frontend-related projects since daily.dev 3.0. This architecture facilitates code sharing, ensures consistency across platforms, and streamlines development workflows.

```mermaid
graph TD
    subgraph "apps Monorepo"
        packages["packages/"]
        extension["extension/"]
        webapp["webapp/"]
        config["config/"]
        types["types/"]
    end
    
    extension -->|"imports from"| packages
    webapp -->|"imports from"| packages
    extension -->|"uses"| types
    webapp -->|"uses"| types
    extension -->|"configured by"| config
    webapp -->|"configured by"| config
    
    subgraph "Shared Infrastructure"
        ci["CI/CD Pipelines"]
        deps["Dependency Management"]
        build["Build Configuration"]
    end
    
    apps["apps Monorepo"] -->|"utilizes"| ci
    apps -->|"centralized"| deps
    apps -->|"standardized"| build
```

Sources: [README.md:112]()

## Application Types

### Browser Extensions

The browser extensions represent the primary interface for daily.dev, offering users quick access to personalized developer content directly from their browser. Extensions are available for:

- **Chrome Extension**: The primary browser extension for Google Chrome
- **Edge Extension**: Microsoft Edge extension with feature parity to Chrome

The extensions provide a convenient way for users to access developer news, communities, and search functionality without leaving their current browsing context.

### Progressive Web App (PWA)

The Progressive Web App (PWA) implementation enables daily.dev to function as a mobile application, providing offline capabilities and a responsive interface optimized for smaller screens. This allows users to access daily.dev's features from their mobile devices with an app-like experience without requiring a traditional native application installation.

### Web Application

The web application serves as the browser-accessible version of daily.dev, providing the full experience for users who prefer to access the platform directly through a web browser rather than an extension.

```mermaid
flowchart TD
    subgraph "User Interface Components"
        news["News Feed Module"]
        communities["Communities Module"]
        search["Search Module"]
        profile["User Profile Module"]
        settings["Settings Module"]
    end
    
    subgraph "Platform-Specific Implementations"
        chromeExt["Chrome Extension Implementation"]
        edgeExt["Edge Extension Implementation"]
        webApp["Web Application Implementation"]
        progWeb["Progressive Web App Implementation"]
    end
    
    news --> chromeExt
    news --> edgeExt
    news --> webApp
    news --> progWeb
    
    communities --> chromeExt
    communities --> edgeExt
    communities --> webApp
    communities --> progWeb
    
    search --> chromeExt
    search --> edgeExt
    search --> webApp
    search --> progWeb
    
    profile --> chromeExt
    profile --> edgeExt
    profile --> webApp
    profile --> progWeb
    
    settings --> chromeExt
    settings --> edgeExt
    settings --> webApp
    settings --> progWeb
```

Sources: [README.md:53-54](), [README.md:71-84]()

## Shared Components and Logic

The monorepo architecture enables significant code sharing across applications. Common components, UI elements, state management, and business logic are maintained in shared packages, which are then imported by the various applications.

This approach offers several advantages:
- Reduces code duplication
- Ensures consistent user experience across platforms
- Simplifies maintenance and updates
- Accelerates development of new features

## Frontend Technologies

The daily.dev frontend applications are built using modern web technologies. While specific technical details are not explicitly mentioned in the provided documentation, the architecture likely employs:

| Component Type | Technologies |
|----------------|-------------|
| UI Framework | React or similar component-based framework |
| State Management | Likely Redux, Context API, or equivalent |
| Styling | CSS-in-JS or component libraries |
| Build System | Webpack, Rollup, or similar bundlers |
| Package Management | NPM or Yarn with workspace support |

## Integration with Backend Services

The frontend applications interact with several backend services that provide the core functionality of daily.dev:

```mermaid
graph TD
    subgraph "Frontend Applications"
        chromeExt["Chrome Extension"]
        edgeExt["Edge Extension"]
        pwa["Progressive Web App"]
        webapp["Web Application"]
    end
    
    subgraph "Backend Services"
        redirector["Daily Redirector Service"]
        monetization["Daily Monetization Service"]
        auth["Authentication Service"]
        api["API Gateway"]
    end
    
    chromeExt -->|"makes requests to"| redirector
    chromeExt -->|"integrates with"| monetization
    chromeExt -->|"authenticates via"| auth
    chromeExt -->|"fetches data from"| api
    
    edgeExt -->|"makes requests to"| redirector
    edgeExt -->|"integrates with"| monetization
    edgeExt -->|"authenticates via"| auth
    edgeExt -->|"fetches data from"| api
    
    pwa -->|"makes requests to"| redirector
    pwa -->|"integrates with"| monetization
    pwa -->|"authenticates via"| auth
    pwa -->|"fetches data from"| api
    
    webapp -->|"makes requests to"| redirector
    webapp -->|"integrates with"| monetization
    webapp -->|"authenticates via"| auth
    webapp -->|"fetches data from"| api
```

Sources: [README.md:122-123]()

Note that as mentioned in the README, not all backend services are available for local development environments. The Daily Redirector, Daily Monetization, and Authentication services are not accessible during local development.

## Local Development

For local development of the frontend applications, the recommended approach is to use Gitpod, which provides a pre-configured development environment with all necessary dependencies and configurations.

```
https://gitpod.io/#https://github.com/dailydotdev/apps/
```

This setup helps ensure consistent development environments across the team and simplifies the onboarding process for new contributors.

Sources: [README.md:34-40](), [README.md:119-123]()

## Summary

The frontend applications of daily.dev are organized in a monorepo structure that facilitates code sharing and consistency across multiple platforms. The applications include browser extensions for Chrome and Edge, a Progressive Web App for mobile devices, and a web application. The monorepo architecture enables efficient development workflows and ensures a consistent user experience across all platforms.

---

# Page: Documentation & Resources

# Documentation & Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive overview of available documentation and resources for both users and developers of daily.dev. It covers the organization of documentation across repositories, official product guides, community resources, and visual assets. For information about the repository structure and code organization, see [Repository Structure](#2).

## 1. Documentation Ecosystem

daily.dev maintains several documentation sources that serve different purposes for users, contributors, and developers. These resources are distributed across repositories and platforms to address different needs.

```mermaid
graph TD
    subgraph "Documentation Types"
        PD["Product Documentation"]
        RD["Repository Documentation"]
        CD["Community Resources"]
        VA["Visual & Brand Assets"]
    end
    
    subgraph "Document Locations"
        GH["GitHub Repositories"]
        DW["Official docs.daily.dev"]
        APP["In-app Documentation"]
        STORE["Chrome/Edge Store Pages"]
    end
    
    User(["Users"]) --> PD
    User --> APP
    User --> STORE
    
    Developer(["Developers"]) --> RD
    Developer --> PD
    Developer --> CD
    
    PD --> DW
    RD --> GH
    CD --> GH
    VA --> GH
    VA --> DW
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:1-146]()

## 2. Official Documentation Sources

The daily.dev ecosystem maintains several official documentation repositories and resources to help users and developers.

### 2.1 Primary Documentation Repositories

daily.dev maintains two main repositories for documentation:

| Repository | Purpose | Target Audience |
|------------|---------|----------------|
| [daily](https://github.com/dailydotdev/daily) | Central repository with general documentation, community ideas and suggestions | Users and contributors |
| [docs](https://github.com/dailydotdev/docs) | Official product documentation | Users and developers |

```mermaid
mindmap
  root(("daily.dev Documentation"))
    "Product Docs"
      "User Guides"
      "API Documentation"
      "Getting Started"
      "Features"
    "Repository Docs"
      "daily Repository"
        "README"
        "Contributing Guidelines"
        "Issue Templates"
      "apps Repository"
        "Development Setup"
        "Architecture"
      "docs Repository"
        "Official Documentation"
```

Sources: [README.md:103-108]()

### 2.2 Documentation Links

The daily.dev ecosystem provides several key documentation links for users and developers:

| Resource | Description | URL Reference |
|----------|-------------|---------------|
| Product Documentation | Official documentation of daily.dev features and usage | [README.md:155]() |
| Changelog | Updates and release notes | [README.md:156]() |
| Bug Report Template | Structured format for reporting issues | [README.md:157]() |
| Feature Requests | Process for suggesting new features | [README.md:158]() |
| Contributing Guidelines | Guidelines for contributing to the project | [README.md:132]() |

Sources: [README.md:155-158]()

## 3. Developer Documentation & Resources

This section details the resources available specifically for developers who want to contribute to or build upon daily.dev.

```mermaid
graph TD
    subgraph "Developer Resources"
        CD["Contributing Documentation"]
        DG["Development Guides"]
        API["API Documentation"]
        IS["Issue Templates"]
    end
    
    CD --> CG["Contributing Guidelines"]
    CD --> PP["Pull Request Process"]
    CD --> CS["Code Standards"]
    
    DG --> LS["Local Setup"]
    DG --> A["Architecture"]
    DG --> GP["Gitpod Integration"]
    
    IS --> BT["Bug Report Template"]
    IS --> FT["Feature Request Template"]
    
    Developer(["Developers"]) --> CD
    Developer --> DG
    Developer --> API
    Developer --> IS
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:124-132]()

### 3.1 Development Setup Resources

daily.dev provides several resources to help developers set up their environment:

1. **Gitpod Integration** - One-click development environment setup
   - Available via the Gitpod button in the README
   - Preconfigured environment for immediate development

2. **Local Environment** - Instructions for running daily.dev locally
   - Note: Some services (Daily Redirector, Daily Monetization, Authentication) are not available in local environments

3. **Repository Structure** - Understanding the codebase organization:
   - Frontend monorepo (`apps`) contains all frontend-related projects including extensions and web applications
   - Documentation repositories (`daily` and `docs`) provide reference materials

Sources: [README.md:118-122](), [README.md:34-40]()

## 4. User Resources

This section highlights resources available for users of daily.dev extensions and applications.

```mermaid
graph LR
    subgraph "User Resources"
        PD["Product Documentation"]
        UG["User Guides"]
        DL["Download Links"]
        FAQ["FAQ & Support"]
    end
    
    User(["Users"]) --> PD
    User --> UG
    User --> DL
    User --> FAQ
    
    DL --> Chrome["Chrome Extension"]
    DL --> Edge["Edge Extension"]
    DL --> PWA["Mobile PWA"]
    
    PD --> Features["Feature Documentation"]
    PD --> Setup["Setup Guides"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:69-85]()

### 4.1 Installation Resources

daily.dev provides clear documentation for installing on different platforms:

| Platform | Resource | Link Reference |
|----------|----------|----------------|
| Google Chrome | Extension installation | [README.md:76-78]() |
| Microsoft Edge | Extension installation | [README.md:79-81]() |
| Mobile (PWA) | Progressive Web App | [README.md:82-84]() |

Sources: [README.md:69-85]()

## 5. Visual & Brand Resources

daily.dev maintains comprehensive visual and brand resources for use in community projects and discussions.

### 5.1 Brand Assets

The brand book and visual assets are available for users and developers who want to reference or showcase daily.dev:

| Resource | Description | Link Reference |
|----------|-------------|----------------|
| Brand Book | Official brand guidelines and assets | [README.md:160]() |
| Swag Store | Merchandise with daily.dev branding | [README.md:159]() |
| Repository Assets | Logos, banners and visual elements used in the repository | [README.md:5](), [README.md:42]() |

```mermaid
flowchart TD
    subgraph "Visual Assets"
        BA["Brand Assets"]
        RA["Repository Assets"]
        SS["Swag Store"]
    end
    
    BA --> BG["Brand Guidelines"]
    BA --> LA["Logo Assets"]
    BA --> CA["Color Assets"]
    
    RA --> RL["Repository Logo"]
    RA --> RB["Repository Banner"]
    RA --> SG["Star Graphic"]
    
    User(["Users"]) --> BA
    User --> RA
    User --> SS
    
    Developer(["Developers"]) --> BA
    Developer --> RA
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:159-160](), [README.md:5-6](), [README.md:42](), [README.md:59]()

## 6. Community & Support Resources

daily.dev maintains several channels for community interaction and support.

### 6.1 Community Channels

The daily.dev community can be reached through various platforms:

| Platform | Purpose | Link Reference |
|----------|---------|----------------|
| GitHub Discussions | Feature requests and community discussions | [README.md:158]() |
| Twitter/X | Updates and community engagement | [README.md:137]() |
| Product Hunt | Product showcase and feedback | [README.md:138]() |
| Chrome Web Store | Extension feedback and reviews | [README.md:140]() |
| Edge Add-ons | Extension feedback and reviews | [README.md:141]() |

### 6.2 Contribution Resources

For community members looking to contribute, daily.dev provides structured resources:

1. **Bug Reporting** - Template for submitting bug reports
2. **Feature Requests** - Discussion forum for suggesting features
3. **Contributing Guidelines** - Standards and processes for contributions
4. **Pull Request Process** - How to submit code changes

```mermaid
graph TD
    subgraph "Contribution Process"
        BR["Bug Reports"]
        FR["Feature Requests"]
        PR["Pull Requests"]
        CG["Contributing Guidelines"]
    end
    
    BR --> BT["Bug Template"]
    FR --> FD["Feature Discussion"]
    PR --> PG["PR Guidelines"]
    
    Developer(["Contributors"]) --> BR
    Developer --> FR
    Developer --> PR
    Developer --> CG
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:124-132](), [README.md:155-158]()

## 7. Documentation Structure

The daily.dev documentation follows a structured organization across repositories:

1. **Central Repository (daily)**
   - README with overview information
   - Contributing guidelines
   - Community discussions
   - Issue templates

2. **Product Documentation (docs)**
   - Feature documentation
   - User guides
   - API references
   - Development guides

3. **Frontend Documentation (apps)**
   - Implementation details
   - Component documentation
   - Architecture overviews

This distributed approach allows both users and developers to find the relevant information based on their needs.

Sources: [README.md:99-116]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/App Icon - White.png](assets/App Icon - White.png)

</details>



This page provides a comprehensive guide to getting started with daily.dev, both as a user and as a developer. This document covers installation options, setting up a local development environment, and navigating the repository structure. For information about contributing to the project, see [Contributing](#4).

## Installation Options

daily.dev is available in multiple formats to suit different user preferences. You can use daily.dev as a browser extension or as a Progressive Web App (PWA) for mobile devices.

### Browser Extensions

The most popular way to use daily.dev is through browser extensions, which integrate the platform directly into your browser experience.

| Platform | Installation Link | Description |
|----------|-------------------|-------------|
| Chrome | [Chrome Web Store](https://r.daily.dev/chrome) | Adds daily.dev to your Chrome browser |
| Edge | [Microsoft Edge Add-ons](https://microsoftedge.microsoft.com/addons/detail/dailydev-news-for-busy/cbdhgldgiancdheindpekpcbkccpjaeb) | Adds daily.dev to your Edge browser |

### Mobile Experience

For mobile users, daily.dev is available as a Progressive Web App:

| Platform | Installation Link | Description |
|----------|-------------------|-------------|
| Mobile | [Mobile PWA](http://go.daily.dev/) | Use daily.dev on your mobile device |

### Installation Flow

```mermaid
flowchart TD
    User["User"]
    subgraph "Browser Extensions"
        Chrome["Chrome Extension"]
        Edge["Edge Extension"]
    end
    subgraph "Mobile"
        PWA["Progressive Web App"]
    end
    User -->|"Install from Chrome Store"| Chrome
    User -->|"Install from Edge Add-ons"| Edge
    User -->|"Access via Mobile Browser"| PWA
    Chrome --> Features["daily.dev Features"]
    Edge --> Features
    PWA --> Features
    subgraph "Features"
        Feed["Personalized News Feed"]
        Communities["Developer Communities"]
        Search["Search Functionality"]
        Collaboration["Collaboration Tools"]
    end
```

Sources: [README.md:69-85]()

## Setting Up for Development

If you want to contribute to daily.dev or run it locally for development purposes, the following section outlines the necessary steps.

### Using Gitpod (Recommended Method)

Gitpod provides a pre-configured development environment for daily.dev, making it the easiest way to get started with development.

1. Click the "Open in Gitpod" button in the repository
2. Wait for the environment to load
3. Start working with the codebase immediately

```mermaid
flowchart LR
    Start["Start Development"] --> Gitpod["Open in Gitpod"]
    Gitpod --> Environment["Pre-configured Environment"]
    Environment --> Coding["Start Coding"]
    Coding --> Testing["Test Changes"]
    Testing --> PR["Create Pull Request"]
```

To open the project in Gitpod, use the button available in the repository or click this link:
```
https://gitpod.io/#https://github.com/dailydotdev/apps/
```

Note that not all services are available in the local development environment:
- Daily Redirector
- Daily Monetization
- Authentication services

Sources: [README.md:119-122]()

## Repository Structure

daily.dev consists of several repositories that work together to provide the complete experience. Understanding this structure is essential for effective development.

```mermaid
flowchart TD
    subgraph "daily.dev Repositories"
        daily["daily (Main Repository)"]
        apps["apps (Frontend Monorepo)"]
        docs["docs (Product Documentation)"]
        action["action-devcard (GitHub Action)"]
    end
    
    daily -->|"Central Documentation"| Community["Community Engagement"]
    apps -->|"Frontend Code"| Extensions["Browser Extensions"]
    apps -->|"Frontend Code"| WebApp["Web Application"]
    docs -->|"Product Documentation"| UserGuides["User Guides"]
    action -->|"GitHub Integration"| DevCard["GitHub Profile DevCard"]
    
    Community -->|"Feedback"| daily
    Extensions -->|"Updates"| apps
    WebApp -->|"Updates"| apps
```

### Main Repositories

| Repository | Purpose | Description |
|------------|---------|-------------|
| [daily](https://github.com/dailydotdev/daily) | Central Hub | Documentation, community ideas and suggestions |
| [apps](https://github.com/dailydotdev/apps) | Frontend Code | Monorepo with all frontend projects since daily.dev 3.0 |
| [docs](https://github.com/dailydotdev/docs) | Documentation | Official product documentation |
| [action-devcard](https://github.com/dailydotdev/action-devcard) | GitHub Integration | GitHub Actions for adding daily DevCard to GitHub profile |

Sources: [README.md:99-116]()

## Key Features

daily.dev offers several features designed to enhance the developer experience:

```mermaid
mindmap
    root("daily.dev Features")
        Learning
            "Personalized News Feed"
            "Stay Up-to-date"
        Interaction
            "Developer Communities"
            "Latest Trends Discussion"
        Collaboration
            "Work with Other Developers"
            "Create Groups"
        Search
            "Advanced Developer Search"
        Offline
            "Works Without Internet"
```

You can use daily.dev to:
- Learn and stay up-to-date with developer news
- Interact based on the latest trends in the ecosystem
- Collaborate with other developers
- Discover professional knowledge efficiently

Sources: [README.md:52-53](), [README.md:93-98]()

## GitHub DevCard Integration

daily.dev offers a unique GitHub profile integration called DevCard:

1. Go to the [action-devcard](https://github.com/dailydotdev/action-devcard) repository
2. Follow the instructions to add the daily DevCard to your GitHub profile
3. The DevCard will display your reading statistics and achievements

For a detailed guide on setting up your DevCard, visit the [official blog post](https://daily.dev/blog/adding-the-daily-devcard-to-your-github-profile).

Sources: [README.md:116]()

## Next Steps

After getting started with daily.dev, here are some recommended next steps:

1. **Explore Features**: Familiarize yourself with the personalized news feed, communities, and search functionality.
2. **Customize Your Experience**: Set up your interests and preferences to get more relevant content.
3. **Join the Community**: Engage with other developers by commenting, sharing, and discussing articles.
4. **Contribute**: If you're interested in contributing to daily.dev, check out the [Contributing](#4) guide.

## Support and Feedback

If you encounter any issues or have suggestions for improvement:

1. **Report Bugs**: Submit bug reports through the [issue tracker](https://github.com/dailydotdev/daily/issues/new?assignees=&labels=Type%3A+Bug&projects=&template=---bug-report.yml&title=%F0%9F%90%9B+BUG%3A+).
2. **Request Features**: Share your ideas in the [GitHub Discussions](https://github.com/dailydotdev/daily/discussions/new?category=feature-requests).
3. **Community**: Connect with the team and other users through social media channels mentioned in the repository.

Sources: [README.md:15](), [README.md:124-131]()

---

This guide provides the essential information to get started with daily.dev, whether you're using it as a user or planning to contribute to its development. For more detailed information, refer to the official [Product Documentation](https://docs.daily.dev/docs/intro).

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive instructions for installing daily.dev across various platforms. daily.dev is available as both browser extensions and a Progressive Web App (PWA), giving users flexibility in how they access the platform. For information about setting up a development environment, see [Development Setup](#3.2).

## Supported Platforms

daily.dev can be installed on the following platforms:

- Google Chrome (browser extension)
- Microsoft Edge (browser extension)
- Mobile devices (via Progressive Web App)

```mermaid
graph TD
    User["User"] --> |"Install options"| Platforms
    
    subgraph "Platforms"
        Chrome["Chrome Extension"]
        Edge["Edge Extension"]
        Mobile["Mobile PWA"]
    end
    
    Chrome --> Features["daily.dev Features"]
    Edge --> Features
    Mobile --> Features
    
    subgraph "Core Features"
        Features --> Feed["Personalized News Feed"]
        Features --> Communities["Developer Communities"]
        Features --> Search["Developer Search"]
        Features --> Collab["Collaboration Tools"]
    end
```

Sources: [README.md:68-85]()

## Browser Extension Installation

### Google Chrome Installation

1. Visit the Chrome Web Store using the following link: [https://r.daily.dev/chrome](https://r.daily.dev/chrome)
2. Click the "Add to Chrome" button
3. Confirm the installation when prompted
4. Once installed, the daily.dev icon will appear in your browser's extension toolbar
5. Click the icon to start using daily.dev

### Microsoft Edge Installation

1. Visit the Microsoft Edge Add-ons store using the following link: [https://microsoftedge.microsoft.com/addons/detail/dailydev-news-for-busy/cbdhgldgiancdheindpekpcbkccpjaeb](https://microsoftedge.microsoft.com/addons/detail/dailydev-news-for-busy/cbdhgldgiancdheindpekpcbkccpjaeb)
2. Click the "Get" button
3. Confirm the installation when prompted
4. Once installed, the daily.dev icon will appear in your browser's extension toolbar
5. Click the icon to start using daily.dev

```mermaid
flowchart LR
    subgraph "Chrome Installation"
        C1["Visit Chrome Web Store"] --> C2["Click Add to Chrome"]
        C2 --> C3["Confirm Installation"]
        C3 --> C4["Find Icon in Toolbar"]
        C4 --> C5["Click to Open daily.dev"]
    end
    
    subgraph "Edge Installation"
        E1["Visit Edge Add-ons"] --> E2["Click Get"]
        E2 --> E3["Confirm Installation"]
        E3 --> E4["Find Icon in Toolbar"]
        E4 --> E5["Click to Open daily.dev"]
    end
```

Sources: [README.md:75-81]()

## Mobile Installation (PWA)

daily.dev is available as a Progressive Web App, which allows you to install it on your mobile device for easier access:

1. Visit [http://go.daily.dev/](http://go.daily.dev/) from your mobile browser
2. For iOS devices:
   - Tap the Share button
   - Scroll down and select "Add to Home Screen"
   - Confirm by tapping "Add"
3. For Android devices:
   - Tap the menu button (three dots)
   - Select "Add to Home Screen" or "Install App"
   - Confirm by tapping "Add"
4. The daily.dev icon will appear on your home screen
5. Tap the icon to launch the app

```mermaid
flowchart TD
    subgraph "Mobile PWA Installation"
        Visit["Visit go.daily.dev"] --> |"iOS"| iOS["Tap Share Button"]
        Visit --> |"Android"| Android["Tap Menu Button"]
        
        iOS --> iOSAdd["Select Add to Home Screen"]
        Android --> AndroidAdd["Select Add to Home Screen"]
        
        iOSAdd --> iOSConfirm["Tap Add"]
        AndroidAdd --> AndroidConfirm["Tap Add"]
        
        iOSConfirm --> HomeScreen["Icon on Home Screen"]
        AndroidConfirm --> HomeScreen
        
        HomeScreen --> Launch["Tap to Launch daily.dev"]
    end
```

Sources: [README.md:82-84]()

## Verification & First Use

After installation, you can verify that daily.dev is working correctly by:

1. Opening the extension or PWA
2. You should see your personalized feed with developer news and articles
3. The interface should allow you to navigate between different sections:
   - Feed (personalized news)
   - Communities (developer discussions)
   - Search (developer-focused search)

```mermaid
graph TD
    subgraph "daily.dev Interface Structure"
        Extension["Browser Extension/PWA"] --> Homepage["daily.dev Homepage"]
        Homepage --> Feed["Personalized Feed"]
        Homepage --> Communities["Developer Communities"]
        Homepage --> Search["Developer Search"]
        Homepage --> Profile["User Profile"]
        
        Feed --> Articles["Tech Articles"]
        Feed --> News["Dev News"]
        
        Communities --> Discussions["Community Discussions"]
        Communities --> Groups["Developer Groups"]
        
        Search --> Results["Search Results"]
        
        Profile --> Settings["User Settings"]
        Profile --> Bookmarks["Saved Articles"]
    end
```

Sources: [README.md:53](), [README.md:93-97]()

## Integration with Frontend Applications

When you install daily.dev, you're accessing the frontend applications that are part of the "apps" monorepo. These applications are designed to provide a seamless experience across different platforms while maintaining consistent functionality.

```mermaid
graph LR
    subgraph "User Interfaces"
        ChromeExt["Chrome Extension"]
        EdgeExt["Edge Extension"]
        PWA["Progressive Web App"]
    end
    
    subgraph "Frontend Monorepo"
        Apps["apps Repository"]
        Apps --> ChromeExt
        Apps --> EdgeExt
        Apps --> PWA
    end
    
    ChromeExt --> Features["daily.dev Features"]
    EdgeExt --> Features
    PWA --> Features
    
    Features --> Feed["Personalized News Feed"]
    Features --> Communities["Dev Communities"]
    Features --> Search["Developer Search"]
```

Sources: [README.md:110-112]()

## Post-Installation Considerations

After installing daily.dev, consider the following to enhance your experience:

1. **Personalization**: Take some time to select topics and sources you're interested in to improve your feed relevance
2. **Communities**: Join developer communities that align with your interests
3. **Offline Access**: The PWA version works offline, allowing you to read saved articles without an internet connection
4. **GitHub Integration**: Consider adding your daily DevCard to your GitHub profile using the [action-devcard](https://github.com/dailydotdev/action-devcard) GitHub Action

## Troubleshooting Common Installation Issues

| Issue | Possible Solution |
|-------|------------------|
| Extension not appearing in toolbar | Click the puzzle piece icon in your browser to access hidden extensions |
| PWA not installing on mobile | Ensure your browser supports PWA installation and you're using the latest version |
| Content not loading | Check your internet connection or try restarting the extension |
| Extension asking for permissions | daily.dev requires certain permissions to function properly; review and accept them |

Sources: [README.md:68-85]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/setting up/daily in development mode.png](assets/setting up/daily in development mode.png)

</details>



This document provides comprehensive instructions for setting up a local development environment for the daily.dev project. It covers the recommended approach using Gitpod, as well as manual setup instructions. For installation instructions of the daily.dev browser extensions and applications, see [Installation](#3.1).

## Overview of Development Environment

The daily.dev development environment consists of frontend applications that can be run locally. The platform uses a complex architecture of different services, but for local development, certain backend services including Daily Redirector, Daily Monetization, and Authentication services are not available and are either mocked or disabled.

```mermaid
flowchart TD
    subgraph "Development Environment"
        direction TB
        subgraph "Frontend Applications"
            Extension["Browser Extension"]
            WebApp["Web Application"]
            PWA["Progressive Web App"]
        end
        
        subgraph "Backend Services"
            direction TB
            MockServices["Mocked Services"]
            UnavailableServices["Unavailable Services\n(Redirector, Monetization, Auth)"]
            style UnavailableServices fill:none,stroke-dasharray: 5 5
        end
        
        Extension --> MockServices
        WebApp --> MockServices
        PWA --> MockServices
    end
    
    DevEnvironment["Development Setup"] --> Gitpod["Gitpod Environment"]
    DevEnvironment --> Manual["Manual Setup"]
```

Sources: [README.md:119-122]()

## Setting Up with Gitpod (Recommended)

Gitpod is the recommended method for setting up a daily.dev development environment as it provides a pre-configured environment with all necessary dependencies.

### Using Gitpod

1. Click the Gitpod button in the README or use the following URL:
   ```
   https://gitpod.io/#https://github.com/dailydotdev/apps/
   ```

2. Gitpod will automatically set up the development environment with all required dependencies and configurations.

3. Once the environment is ready, you can access the frontend applications through Gitpod's preview functionality.

```mermaid
flowchart LR
    Developer["Developer"] --> ClickGitpod["Click Gitpod Button"]
    ClickGitpod --> GitpodEnvironment["Gitpod Environment\nCreation"]
    GitpodEnvironment --> PreConfigured["Pre-configured\nDevelopment Environment"]
    PreConfigured --> StartDev["Start Development"]
    
    subgraph "Daily.dev Applications"
        Extension["Browser Extension"]
        WebApp["Web Application"]
        PWA["Progressive Web Application"]
    end
    
    StartDev --> Extension
    StartDev --> WebApp
    StartDev --> PWA
```

Sources: [README.md:34-40](), [README.md:119-122]()

### Benefits of Using Gitpod

- No local installation required
- Pre-configured development environment
- Cloud-based workspace accessible from anywhere
- Consistent environment for all contributors

## Repository Structure for Development

When working with the daily.dev codebase, it's important to understand the repository structure and how the different components relate to each other.

```mermaid
mindmap
  root(("daily.dev Repository Structure"))
    Community & Docs
      "daily" repo
        "Central documentation"
        "Community interaction"
      "docs" repo
        "Product documentation"
    Frontend
      "apps" repo
        "Extension application"
        "Web application"
        "Frontend monorepo"
    Others
      "action-devcard" repo
        "GitHub profile integration"
```

Sources: [README.md:100-116]()

## Manual Setup Alternative

If you prefer to set up a local development environment manually instead of using Gitpod, follow these steps:

### Prerequisites

- Node.js (latest LTS version recommended)
- Git
- A code editor (VS Code recommended)

### Clone and Set Up the Repository

1. Clone the frontend monorepo:
   ```
   git clone https://github.com/dailydotdev/apps.git
   ```

2. Navigate to the repository:
   ```
   cd apps
   ```

3. Install dependencies:
   ```
   npm install
   ```

4. Start the development server:
   ```
   npm run dev
   ```

### Local Development Architecture

The diagram below illustrates the architecture of the local development environment and how components interact:

```mermaid
graph TD
    subgraph "Local Development Environment"
        Dev["Developer"] --> FrontendMono["Frontend Monorepo\n(apps repository)"]
        
        FrontendMono --> ExtensionCode["Extension Application"]
        FrontendMono --> WebAppCode["Web Application"]
        FrontendMono --> Packages["Shared Packages"]
        
        ExtensionCode --> ExtensionBuild["Built Extension"]
        WebAppCode --> WebAppBuild["Built Web App"]
        
        ExtensionBuild --> Browser["Browser\n(Load unpacked extension)"]
        WebAppBuild --> LocalServer["Local Web Server"]
    end
    
    subgraph "Unavailable in Local Development"
        style Redirector fill:none,stroke-dasharray: 5 5
        style Monetization fill:none,stroke-dasharray: 5 5
        style Auth fill:none,stroke-dasharray: 5 5
        
        Redirector["Redirector Service"]
        Monetization["Monetization Service"]
        Auth["Authentication Service"]
    end
```

Sources: [README.md:110-112](), [README.md:122]()

## Development Limitations

When developing locally, be aware of the following limitations:

1. Backend services including Daily Redirector, Daily Monetization, and Authentication services are not available in the local environment.

2. These services are either mocked or disabled during local development.

3. Focus on frontend development tasks that don't require direct interaction with these backend services.

```mermaid
flowchart LR
    subgraph "Development Focus"
        UI["UI Components"]
        ClientLogic["Client-side Logic"]
        Rendering["Rendering Optimization"]
        UX["User Experience"]
    end
    
    subgraph "Limited Functionality"
        style AuthFeatures fill:none,stroke-dasharray: 5 5
        style Redirects fill:none,stroke-dasharray: 5 5
        style MonetizationFeatures fill:none,stroke-dasharray: 5 5
        
        AuthFeatures["Authentication Features"]
        Redirects["Redirector Features"]
        MonetizationFeatures["Monetization Features"]
    end
```

Sources: [README.md:122]()

## Workflow for Contributing

After setting up your development environment, follow these steps to contribute to the daily.dev project:

1. Create a new branch for your feature or bug fix
2. Make changes to the code
3. Test your changes locally
4. Submit a pull request to the main repository

For more detailed information about the pull request process, see [Pull Request Process](#4.3).

## Conclusion

Setting up a development environment for daily.dev is straightforward, especially when using the recommended Gitpod approach. Once configured, you can contribute to the frontend applications, keeping in mind the limitations of the local development environment regarding backend services.

For guidance on specific contribution types, refer to the [Contributing](#4) section.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/---bug-report.yml](.github/ISSUE_TEMPLATE/---bug-report.yml)
- [.github/ISSUE_TEMPLATE/---feature-request.yaml](.github/ISSUE_TEMPLATE/---feature-request.yaml)
- [README.md](README.md)

</details>



This document outlines how to contribute to the daily.dev project, providing comprehensive guidelines for developers who want to help improve the platform. It covers all aspects of the contribution process, from reporting bugs and suggesting features to submitting code changes.

For information about setting up your development environment, see [Development Setup](#3.2).

## Overview of Contributing to daily.dev

daily.dev welcomes contributions of various types from the community. Whether you're fixing bugs, adding features, improving documentation, or suggesting enhancements, your contributions help make daily.dev better for all developers.

```mermaid
flowchart TD
    subgraph "Contribution Types"
        Bug["Bug Reports"]
        Feature["Feature Requests"]
        Code["Code Contributions"]
        Docs["Documentation"]
    end
    
    subgraph "Contribution Process"
        Setup["Set Up Environment"]
        Develop["Make Changes"]
        Test["Test Changes"]
        Submit["Submit Contribution"]
        Review["Review Process"]
        Merge["Changes Merged"]
    end
    
    Contributor["Developer"] --> Contribution["Choose Contribution Type"]
    Contribution --> Bug
    Contribution --> Feature
    Contribution --> Code
    Contribution --> Docs
    
    Bug --> IssueTemplate["Bug Report Template"]
    Feature --> FeatureTemplate["Feature Request Template"]
    Code --> Setup
    
    Setup --> Develop
    Develop --> Test
    Test --> Submit
    Submit --> Review
    Review --> Merge
```

Sources: [README.md:124-132]()

## Getting Started with Contributions

To begin contributing to daily.dev, you'll need to set up your development environment. The preferred method is using Gitpod, which provides a pre-configured development environment.

### Setting Up Your Development Environment

daily.dev recommends using Gitpod for local development, as it comes pre-configured with all necessary dependencies and settings.

```mermaid
flowchart LR
    Start["Start Contributing"] --> Gitpod["Open in Gitpod"]
    Gitpod --> Environment["Pre-configured Environment"]
    Environment --> Develop["Start Development"]
    
    classDef default stroke:#333,stroke-width:1px;
```

To set up your development environment:

1. Navigate to the daily.dev repository
2. Click the "Open in Gitpod" button
3. Wait for the environment to be initialized
4. Begin working on your changes

**Note:** Some services like Daily Redirector, Daily Monetization, and Authentication services are not available in the local development environment.

Sources: [README.md:119-122]()

## Types of Contributions

### Bug Reports

Bug reports help identify issues in the platform that need to be fixed. When reporting a bug, use the provided template to ensure all necessary information is included.

```mermaid
flowchart TD
    Identify["Identify Bug"] --> CreateIssue["Create GitHub Issue"]
    CreateIssue --> Template["Use Bug Report Template"]
    Template --> Fill["Fill Required Information"]
    Fill --> Submit["Submit Bug Report"]
    Submit --> Review["Team Review"]
    
    classDef default stroke:#333,stroke-width:1px;
```

The bug report template requires the following information:

| Section | Description | Required |
|---------|-------------|----------|
| What went wrong | Detailed description of the issue | Yes |
| Expected behavior | How the system should have behaved | No |
| Steps to reproduce | Step-by-step instructions to reproduce the bug | No |
| Solution proposed | Potential solutions for fixing the issue | No |
| Screenshots | Visual evidence of the bug | No |
| Environment | OS, browser version, etc. | No |
| daily.dev version | Version number of daily.dev | No |
| Additional context | Any other relevant information | No |

Sources: [.github/ISSUE_TEMPLATE/---bug-report.yml:1-125]()

### Feature Requests

Feature requests allow community members to suggest new functionality for daily.dev. When requesting a feature, use the provided template to clearly articulate your idea.

```mermaid
flowchart TD
    Idea["Feature Idea"] --> CreateIssue["Create GitHub Issue"]
    CreateIssue --> Template["Use Feature Request Template"]
    Template --> Fill["Fill Required Information"]
    Fill --> Submit["Submit Feature Request"]
    Submit --> Review["Team Review"]
    
    classDef default stroke:#333,stroke-width:1px;
```

The feature request template requires the following information:

| Section | Description | Required |
|---------|-------------|----------|
| Concise description | One-line summary of the feature | No |
| Description | Detailed explanation of the requested feature | Yes |
| Solution proposed | How you envision the feature being implemented | No |
| Additional context | Any other relevant information | No |

Sources: [.github/ISSUE_TEMPLATE/---feature-request.yaml:1-58]()

## Code Contribution Process

Contributing code to daily.dev involves a series of steps from setting up your environment to submitting your changes.

```mermaid
flowchart LR
    Fork["Fork Repository"] --> Clone["Clone Repository"]
    Clone --> Setup["Setup Environment"]
    Setup --> Branch["Create Branch"]
    Branch --> Develop["Make Changes"]
    Develop --> Test["Test Changes"]
    Test --> Commit["Commit Changes"]
    Commit --> Push["Push Changes"]
    Push --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main"]
    
    classDef default stroke:#333,stroke-width:1px;
```

### Repository Structure

Understanding the daily.dev repository structure helps contributors navigate the codebase efficiently:

```mermaid
graph TD
    subgraph "daily.dev Repositories"
        daily["daily - Main repository"] --> Documentation["Central documentation<br/>Community interaction"]
        docs["docs - Documentation"] --> ProductDocs["Product documentation"]
        apps["apps - Frontend monorepo"] --> FrontendProjects["Extension<br/>Web application<br/>UI components"]
        action-devcard["action-devcard"] --> GitHubAction["DevCard GitHub Action"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:100-116]()

### Pull Request Guidelines

When submitting a pull request:

1. Create a descriptive title that summarizes your changes
2. Reference any related issues
3. Provide a detailed description of your changes
4. Ensure your code passes all tests
5. Follow the code style guidelines
6. Be responsive to feedback and make requested changes

## Documentation Contributions

Improving documentation is a valuable contribution to daily.dev. This includes:

1. Fixing typos or grammar issues
2. Clarifying existing documentation
3. Adding missing documentation
4. Translating documentation to other languages

## Community Guidelines

All contributions to daily.dev must adhere to the project's Code of Conduct and Contributing Guidelines. These guidelines ensure that the community remains respectful, inclusive, and productive.

```mermaid
graph TD
    subgraph "Community Guidelines"
        CoC["Code of Conduct"] --> Respect["Respectful Interaction"]
        CoC --> Inclusive["Inclusive Environment"]
        CoC --> Constructive["Constructive Feedback"]
        
        ContribGuide["Contribution Guidelines"] --> Process["Contribution Process"]
        ContribGuide --> Standards["Quality Standards"]
        ContribGuide --> Practices["Best Practices"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

By submitting an issue or pull request, you agree to follow the project's [Code of Conduct](https://github.com/dailydotdev/.github/blob/master/CODE_OF_CONDUCT.md) and [Contributing Guidelines](https://github.com/dailydotdev/.github/blob/master/CONTRIBUTING.md).

Sources: [.github/ISSUE_TEMPLATE/---bug-report.yml:114-121](), [.github/ISSUE_TEMPLATE/---feature-request.yaml:47-54]()

## Contribution Workflow

The following diagram illustrates the complete workflow for contributing to daily.dev, from identifying an issue to having your changes merged:

```mermaid
stateDiagram-v2
    [*] --> Identify: Identify issue or feature
    Identify --> Setup: Set up development environment
    Setup --> Develop: Make changes
    Develop --> Test: Test your changes
    Test --> Submit: Submit contribution
    Submit --> Review: Team reviews contribution
    Review --> Revise: Make requested changes
    Revise --> Review
    Review --> Merge: Changes accepted
    Merge --> [*]
    
    state Identify {
        Bug --> BugTemplate: Use bug template
        Feature --> FeatureTemplate: Use feature template
        Code --> Fork: Fork repository
    }
    
    state Submit {
        BugReport --> GithubIssue
        FeatureRequest --> GithubIssue
        CodeChange --> PullRequest
    }
```

Sources: [README.md:124-132](), [.github/ISSUE_TEMPLATE/---bug-report.yml:1-125](), [.github/ISSUE_TEMPLATE/---feature-request.yaml:1-58]()

## Conclusion

Contributing to daily.dev is a rewarding way to help improve a platform used by developers around the world. By following the guidelines in this document, you can ensure that your contributions are effective, appreciated, and more likely to be accepted.

Remember that all contributions, no matter how small, are valuable to the project. Whether you're fixing a typo, reporting a bug, or implementing a new feature, your help is appreciated by the daily.dev team and community.

---

# Page: Bug Reporting

# Bug Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/---bug-report.yml](.github/ISSUE_TEMPLATE/---bug-report.yml)
- [README.md](README.md)

</details>



## Purpose and Scope

This document outlines the process for reporting bugs in the daily.dev ecosystem. It provides guidelines on how to submit effective bug reports that help developers identify, reproduce, and fix issues. For information about submitting feature requests, see [Feature Requests](#4.2), and for contributing code changes, see [Pull Request Process](#4.3).

## Bug Reporting Overview

Bug reporting is a critical component of the daily.dev contribution process. Well-documented bug reports help maintainers understand, reproduce, and fix issues efficiently. The daily.dev team uses GitHub Issues with a structured template to track and manage bug reports.

```mermaid
flowchart TD
    A["User encounters bug"] --> B["Collect information\nabout the bug"]
    B --> C["Search for similar\nexisting issues"]
    C --> D{"Issue already\nexists?"}
    D -->|"Yes"| E["Add relevant information\nto existing issue"]
    D -->|"No"| F["Create new issue using\nbug report template"]
    F --> G["Fill in required\ndetails"]
    G --> H["Submit bug report"]
    H --> I["Team reviews and\ntriages the bug"]
    I --> J["Bug fixed and\nclosed"]
    
    style A stroke-width:2px
    style J stroke-width:2px
```

Sources: [README.md:126-132](), [.github/ISSUE_TEMPLATE/---bug-report.yml:1-124]()

## Bug Report Template Structure

The daily.dev repository uses a structured template for bug reporting to ensure all necessary information is collected.

```mermaid
mindmap
  root(("Bug Report Template"))
    "What went wrong?"
      "Detailed description of the issue"
    "Expected Behavior"
      "How the system should work"
    "Steps to Reproduce"
      "1. Go to..."
      "2. Click on..."
      "3. See error"
    "Solution Proposed"
      "Optional suggestions for fixing"
    "Environment Information"
      "Screenshots"
      "OS"
      "Browser"
      "daily.dev version"
    "Additional Context"
      "Logs"
      "Error messages"
```

Sources: [.github/ISSUE_TEMPLATE/---bug-report.yml:17-113]()

## How to Report a Bug

To report a bug in daily.dev, follow these steps:

1. **Verify the issue**: Ensure that you're experiencing a genuine bug rather than a misunderstanding of how a feature works.

2. **Check for existing reports**: Search the [GitHub Issues](https://github.com/dailydotdev/daily/issues) to see if someone has already reported the same bug.

3. **Create a new issue**: If your bug hasn't been reported, navigate to the [bug report form](https://github.com/dailydotdev/daily/issues/new?assignees=&labels=Type%3A+Bug&projects=&template=---bug-report.yml&title=%F0%9F%90%9B+BUG%3A+) from the "Report a Bug" link on the README or repository Issues page.

4. **Complete the template**: Fill in all required fields in the bug report template with accurate and detailed information.

Sources: [README.md:157](), [.github/ISSUE_TEMPLATE/---bug-report.yml:1-124]()

## Required Information for Bug Reports

The following table outlines the key information required when submitting a bug report:

| Field | Description | Required |
|-------|-------------|----------|
| What went wrong | Detailed description of the issue encountered | Yes |
| Expected behavior | Description of how the system should have behaved | No |
| Steps to reproduce | Specific, numbered steps to recreate the issue | No |
| Solution proposed | Suggestions for how to fix the issue | No |
| Screenshots | Visual evidence of the bug | No |
| Environment | OS, browser, and version information | No |
| Version of daily.dev | The version number you're using | No |
| Additional context | Any extra information that might help | No |

Sources: [.github/ISSUE_TEMPLATE/---bug-report.yml:17-113]()

## Bug Report Lifecycle

Once a bug is reported, it progresses through several stages before resolution.

```mermaid
stateDiagram-v2
    [*] --> Reported: User submits bug report
    Reported --> Triage: Team reviews issue
    Triage --> NeedsInfo: More information needed
    Triage --> Confirmed: Bug verified
    Triage --> Duplicate: Similar issue exists
    Triage --> NotABug: Working as intended
    NeedsInfo --> Confirmed: Info provided and verified
    NeedsInfo --> Closed: No response from reporter
    Confirmed --> InProgress: Developer assigned
    InProgress --> FixPrepared: PR created with fix
    FixPrepared --> Testing: Fix being verified
    Testing --> Fixed: Fix verified
    Fixed --> Closed: Issue resolved
    Duplicate --> Closed: Linked to original issue
    NotABug --> Closed: Not an actual bug
```

Sources: [.github/ISSUE_TEMPLATE/---bug-report.yml:1-124]()

## Integration with Repository System

Bug reporting is tightly integrated with the overall daily.dev contribution system.

```mermaid
graph TD
    subgraph "Community Contribution System"
        BugReports["Bug Reports"]
        FeatureRequests["Feature Requests"]
        PullRequests["Pull Requests"]
    end
    
    subgraph "Issue Processing System"
        GithubIssues["GitHub Issues"]
        IssueTemplate["Bug Report Template"]
        Labels["Issue Labels"]
        Assignees["Team Assignees"]
    end
    
    subgraph "Resolution Process"
        Triage["Triage Process"]
        Development["Development Work"]
        Testing["Testing & Validation"]
        Merge["Code Merge"]
    end
    
    BugReports -->|"Creates"| GithubIssues
    IssueTemplate -->|"Structures"| BugReports
    GithubIssues -->|"Gets"| Labels
    Labels -->|"Categorizes as bug"| GithubIssues
    GithubIssues -->|"Assigned to"| Assignees
    
    GithubIssues -->|"Enters"| Triage
    Triage -->|"Validated bugs"| Development
    Development -->|"Creates fix"| PullRequests
    PullRequests -->|"Undergoes"| Testing
    Testing -->|"Approved changes"| Merge
    Merge -->|"Resolves"| GithubIssues
```

Sources: [README.md:124-132](), [.github/ISSUE_TEMPLATE/---bug-report.yml:1-124]()

## Tips for Effective Bug Reporting

To ensure your bug report is processed efficiently, follow these guidelines:

1. **Be specific**: Clearly describe what happened and how it differs from what you expected.

2. **Include reproduction steps**: Provide detailed steps that allow others to reproduce the issue.

3. **Add context**: Include relevant environment information (browser, OS, device) and the version of daily.dev you're using.

4. **Include visual evidence**: Screenshots or recordings can help demonstrate the issue.

5. **Search first**: Check if the bug has already been reported to avoid duplicates.

6. **Be respectful**: Follow the [Code of Conduct](https://github.com/dailydotdev/.github/blob/master/CODE_OF_CONDUCT.md) when submitting and discussing issues.

Sources: [.github/ISSUE_TEMPLATE/---bug-report.yml:8-16](), [.github/ISSUE_TEMPLATE/---bug-report.yml:114-124]()

## Conclusion

Effective bug reporting is essential for maintaining and improving the quality of daily.dev. By following the structured template and providing clear, detailed information, you can help the development team identify and resolve issues more efficiently.

The bug reporting system is designed to collect all necessary details in a consistent format, making it easier for maintainers to understand, reproduce, and fix bugs. Your contributions through bug reports directly help improve daily.dev for all users.

Sources: [README.md:126-132](), [.github/ISSUE_TEMPLATE/---bug-report.yml:1-124]()

---

# Page: Feature Requests

# Feature Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/---feature-request.yaml](.github/ISSUE_TEMPLATE/---feature-request.yaml)
- [README.md](README.md)

</details>



This document outlines the process for submitting, tracking, and evaluating feature requests for the daily.dev platform. Feature requests allow users and developers to suggest new functionality or improvements to existing features. For information about reporting bugs, see [Bug Reporting](#4.1), and for details on implementing features via code contributions, see [Pull Request Process](#4.3).

## Purpose of Feature Requests

Feature requests serve as a structured channel for the community to propose enhancements to daily.dev. They help the development team understand user needs, identify valuable additions to the platform, and prioritize development efforts based on community feedback.

Sources: [README.md:127-129](), [.github/ISSUE_TEMPLATE/---feature-request.yaml:1-3]()

## Feature Request Lifecycle

The following diagram illustrates the complete lifecycle of a feature request within the daily.dev ecosystem:

```mermaid
flowchart TD
    User["Community Member"]
    Submit["Submit Feature Request"]
    Review["Team Review"]
    Discussion["Community Discussion"]
    Evaluation["Evaluation & Prioritization"]
    Decision["Decision"]
    Implementation["Implementation"]
    Release["Release"]
    Feedback["User Feedback"]

    User --> Submit
    Submit --> Review
    Review --> Discussion
    Discussion --> Evaluation
    Evaluation --> Decision
    Decision -->|"Approved"| Implementation
    Decision -->|"Declined"| Feedback
    Decision -->|"Need More Info"| User
    Implementation --> Release
    Release --> Feedback
    Feedback --> User

    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Submit,Review,Discussion,Evaluation,Decision,Implementation,Release,Feedback process;
```

Sources: [README.md:127-130](), [.github/ISSUE_TEMPLATE/---feature-request.yaml:1-57]()

## Submitting a Feature Request

### Where to Submit

Feature requests for daily.dev should be submitted through GitHub Discussions in the main daily.dev repository. This centralizes all feature ideas in one accessible location.

1. Navigate to the [daily.dev GitHub repository](https://github.com/dailydotdev/daily)
2. Go to the Discussions tab
3. Select the "Feature Requests" category
4. Create a new discussion with your feature request

Sources: [README.md:127-128](), [README.md:156-158]()

### Feature Request Template Structure

When submitting a feature request, you'll be presented with a structured template to complete. The template is designed to gather comprehensive information about your proposed feature.

```mermaid
mindmap
  root(("Feature Request Template"))
    "Concise Description"
      "One-line summary of the feature"
    "Detailed Description"
      "Problem addressed"
      "User benefit"
      "Use cases"
    "Proposed Solution"
      "Implementation ideas"
      "Wireframes/sketches"
      "Technical considerations"
    "Additional Context"
      "Related issues"
      "Environment details"
      "Supporting materials"
    "Code of Conduct Agreement"
      "Confirmation of adherence to guidelines"
```

Sources: [.github/ISSUE_TEMPLATE/---feature-request.yaml:7-57]()

### Required Information

The feature request template includes several key sections that must be completed:

| Section | Description | Required? |
|---------|-------------|-----------|
| Concise Description | A brief one-line summary of the feature | Optional |
| Detailed Description | A comprehensive explanation of the desired functionality | Required |
| Proposed Solution | Your ideas on how to implement the feature | Optional |
| Additional Context | Any extra information that might be helpful | Optional |
| Code of Conduct Agreement | Confirmation that you follow project guidelines | Required |

The most critical section is the detailed description, which should clearly articulate:
- What the feature should accomplish
- Why it's valuable to daily.dev users
- How it enhances the overall platform experience

Sources: [.github/ISSUE_TEMPLATE/---feature-request.yaml:17-54]()

## Writing Effective Feature Requests

### Components of a Good Feature Request

```mermaid
graph TD
    subgraph "featureRequestComponents"
        Problem["Problem Statement"] --> Value["User Value"]
        Value --> Scope["Scope Definition"]
        Scope --> Solution["Solution Ideas"]
        Solution --> Context["Context & Examples"]
    end

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Problem,Value,Scope,Solution,Context component;
```

Sources: [.github/ISSUE_TEMPLATE/---feature-request.yaml:24-36]()

### Best Practices

To increase the likelihood of your feature request being considered and implemented:

1. **Be specific and detailed**: Clearly articulate what you want and why it matters
2. **Focus on problems, not just solutions**: Explain the problem you're trying to solve
3. **Provide context**: Include use cases that demonstrate real-world applications
4. **Include visuals when helpful**: Sketches, wireframes, or flowcharts can clarify your idea
5. **Consider implementation complexity**: Be realistic about what can be achieved
6. **Relate to existing features**: Explain how your idea fits into the existing platform
7. **Check for duplicates**: Search existing requests to avoid duplication

Sources: [.github/ISSUE_TEMPLATE/---feature-request.yaml:10-16](), [.github/ISSUE_TEMPLATE/---feature-request.yaml:32-38]()

## Feature Request Evaluation Process

After submission, feature requests go through an evaluation process to determine their viability and priority.

```mermaid
flowchart LR
    subgraph "featureEvaluationCriteria"
        UserValue["User Value Assessment"]
        Complexity["Technical Complexity"]
        Alignment["Strategic Alignment"]
        Resources["Resource Requirements"]
        Priority["Priority Assignment"]
    end

    UserValue --> Complexity
    Complexity --> Alignment
    Alignment --> Resources
    Resources --> Priority

    classDef criteria fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class UserValue,Complexity,Alignment,Resources,Priority criteria;
```

### Evaluation Criteria

Feature requests are evaluated based on several key factors:

1. **User Impact**: How many users would benefit from the feature
2. **Strategic Alignment**: How well the feature aligns with daily.dev's goals and vision
3. **Technical Feasibility**: The technical complexity of implementing the feature
4. **Resource Requirements**: Time, effort, and resources needed for implementation
5. **Maintenance Overhead**: Long-term maintenance considerations

### Prioritization Factors

The daily.dev team prioritizes feature requests based on:

- Community engagement (upvotes, comments)
- Strategic importance to platform goals
- Technical dependencies and prerequisites
- Available development resources
- Alignment with planned development roadmap

Sources: [README.md:125-132]()

## After Submission

### Community Discussion

After submitting a feature request, the community and daily.dev team members may engage in discussion about the proposed feature. This typically includes:

- Clarifying questions
- Refinement suggestions
- Alternative approaches
- Use case expansion
- Implementation considerations

Active participation in these discussions increases the chances of your feature being prioritized.

### Status Updates

Feature requests may receive status updates as they move through the evaluation process:

- **Under Review**: Being evaluated by the team
- **Planned**: Approved for implementation in a future release
- **In Progress**: Currently being implemented
- **Completed**: Implemented and released
- **Declined**: Not planned for implementation (with explanation)
- **Need More Information**: Additional details requested

### Implementation Path

When a feature request is approved for implementation, it typically follows this path:

1. Feature specification development
2. Technical design and planning
3. Implementation (by daily.dev team or community contributors)
4. Testing and quality assurance
5. Release and deployment
6. Post-release monitoring and feedback

For community members interested in implementing their own feature requests, see [Pull Request Process](#4.3) for contribution guidelines.

Sources: [README.md:124-132]()

## Feature Request Examples

A well-crafted feature request typically includes:

1. A clear problem statement
2. Detailed description of the proposed solution
3. User benefits and use cases
4. Visual aids when appropriate
5. Consideration of implementation challenges

When submitting your feature request, reference the template structure and evaluation criteria to maximize its chances of being adopted.

Sources: [.github/ISSUE_TEMPLATE/---feature-request.yaml:24-42]()

## Conclusion

Feature requests are a vital channel for community input that helps shape the evolution of daily.dev. By following the structured process outlined in this document, you can effectively communicate your ideas and contribute to improving the platform for all users.

Remember that all contributions to daily.dev, including feature requests, are subject to the project's [Code of Conduct](https://github.com/dailydotdev/.github/blob/master/CODE_OF_CONDUCT.md) and [Contributing Guidelines](https://github.com/dailydotdev/.github/blob/master/CONTRIBUTING.md).

Sources: [.github/ISSUE_TEMPLATE/---feature-request.yaml:48-54](), [README.md:130-132]()

---

# Page: Pull Request Process

# Pull Request Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document outlines the standard process for submitting and reviewing pull requests (PRs) to the daily.dev repository. It provides a step-by-step guide on how to create, submit, and get your changes merged into the codebase. For information about reporting bugs, see [Bug Reporting](#4.1), and for submitting feature requests, see [Feature Requests](#4.2).

## Table of Contents

- [Prerequisites](#prerequisites)
- [Pull Request Workflow](#pull-request-workflow)
- [Pull Request Requirements](#pull-request-requirements)
- [Code Review Process](#code-review-process)
- [Merge Process](#merge-process)
- [Troubleshooting](#troubleshooting)

## Prerequisites

Before creating a pull request, ensure you have:

1. Set up your development environment (See [Development Setup](#3.2))
2. Forked the repository you want to contribute to
3. Created a new branch for your changes
4. Made the necessary changes following the coding standards and guidelines

Sources: [README.md:124-132]()

## Pull Request Workflow

The following diagram illustrates the pull request workflow for daily.dev:

**Pull Request Lifecycle Diagram**

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Set Up Environment"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Test Changes"]
    E --> F["Create Pull Request"]
    F --> G["Code Review"]
    G --> H["Address Feedback"]
    H --> I{"Changes Approved?"}
    I -->|"Yes"| J["Merge to Main"]
    I -->|"No"| H
    J --> K["PR Closed"]
```

Sources: [README.md:124-132]()

### 1. Fork the Repository

Start by forking the appropriate repository from the daily.dev organization. This creates your own copy of the repository where you can make changes.

```mermaid
flowchart LR
    A["Developer"] --> B["Fork daily.dev Repository"]
    B --> C["Developer's Fork"]
    C --> D["Clone Locally"]
```

Sources: [README.md:37-40]()

### 2. Set Up Development Environment

The recommended way to set up the development environment is through Gitpod:

1. Click the "Open in Gitpod" button in the README
2. Gitpod will automatically set up the development environment

Alternatively, you can clone the repository locally and follow the setup instructions in the [Development Setup](#3.2) wiki page.

Sources: [README.md:119-122]()

### 3. Create a Feature Branch

Create a new branch for your changes. Use a descriptive name that reflects the changes you're making:

```
git checkout -b feature/your-feature-name
```

### 4. Make Changes

Implement your changes, following the coding standards and guidelines of the project. The daily.dev repository consists of several projects, make sure you're working on the correct one.

The main repositories include:
- [daily](https://github.com/dailydotdev/daily) - Central documentation repository
- [apps](https://github.com/dailydotdev/apps) - Frontend monorepo with both extension and webapp
- [docs](https://github.com/dailydotdev/docs) - Product documentation repository

Sources: [README.md:99-116]()

### 5. Test Your Changes

Before submitting a pull request, ensure that your changes work as expected and don't break existing functionality.

## Pull Request Requirements

When creating a pull request, ensure it meets the following requirements:

**PR Structure Diagram**

```mermaid
graph TD
    PR["Pull Request"] --> Title["Descriptive Title"]
    PR --> Description["Detailed Description"]
    Description --> Problem["Problem Addressed"]
    Description --> Solution["Solution Approach"]
    Description --> Testing["Testing Details"]
    PR --> Changes["Code Changes"]
    Changes --> Style["Coding Style"]
    Changes --> Tests["Test Coverage"]
    Changes --> Docs["Documentation"]
```

### 1. Title and Description

- Use a clear and descriptive title
- Provide a detailed description of your changes
- Reference any related issues using GitHub issue references (e.g., "Fixes #123")
- Explain the problem you're solving and how your changes address it

### 2. Code Quality

- Follow the project's coding style and guidelines
- Ensure your code is clean, maintainable, and well-documented
- Include appropriate comments where necessary

### 3. Test Coverage

- Add tests for new functionality
- Verify that all existing tests pass
- Ensure your changes don't break existing functionality

Sources: [README.md:124-132]()

## Code Review Process

After submitting your pull request, it will go through a code review process:

**Code Review Flow Diagram**

```mermaid
sequenceDiagram
    participant Contributor
    participant Reviewers
    participant CI as "CI/CD Pipeline"
    
    Contributor->>Reviewers: Submit Pull Request
    CI->>CI: Run Automated Tests
    CI->>Reviewers: Report Test Results
    Reviewers->>Contributor: Provide Feedback
    loop Until Approved
        Contributor->>Contributor: Address Feedback
        Contributor->>Reviewers: Update Pull Request
        CI->>CI: Run Automated Tests
        CI->>Reviewers: Report Test Results
        Reviewers->>Contributor: Provide Additional Feedback
    end
    Reviewers->>Contributor: Approve Changes
```

### 1. Initial Review

Once you submit your pull request, maintainers and contributors will review your code. They may:

- Comment on specific lines of code
- Ask for clarification on design decisions
- Suggest improvements or alternative approaches
- Request changes to adhere to project standards

### 2. Address Feedback

After receiving feedback:

1. Make the requested changes
2. Respond to comments with explanations or questions
3. Push additional commits to your branch

### 3. Automated Checks

Your pull request will go through automated checks, which may include:

- Linting to ensure code style compliance
- Unit tests to verify functionality
- Integration tests to check compatibility with existing code

## Merge Process

Once your pull request has been approved and all checks pass, it will be merged into the main codebase:

### 1. Final Approval

A maintainer will give final approval when all the following conditions are met:
- All requested changes have been addressed
- All automated checks have passed
- The code meets the project's quality standards

### 2. Merge

The maintainer will merge your pull request into the main branch. They may use one of the following merge strategies:
- Merge commit (preserves commit history)
- Squash and merge (combines all commits into one)
- Rebase and merge (applies commits individually on top of the base branch)

### 3. Post-Merge Cleanup

After your pull request is merged:
- The branch may be deleted automatically
- You can delete your local branch
- Your contribution will be part of the next release

## Troubleshooting

If you encounter issues during the pull request process:

1. **Merge Conflicts**: If your branch conflicts with the main branch, you'll need to resolve these conflicts before your PR can be merged. Fetch the latest changes from the main repository and merge them into your branch.

2. **Failed Tests**: If automated tests fail, review the logs to understand what's failing and fix the issues.

3. **Review Feedback**: If you're unsure about feedback provided during the review, don't hesitate to ask for clarification.

4. **Stalled Reviews**: If your PR hasn't received attention for a while, you can politely comment to request a review.

Sources: [README.md:124-132]()

---

The daily.dev team values all contributions and aims to make the pull request process as smooth as possible. By following this process, you'll help maintain code quality and contribute effectively to the project.

---

# Page: Visual Assets & Branding

# Visual Assets & Branding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/App Icon - White.png](assets/App Icon - White.png)
- [assets/cover.png](assets/cover.png)
- [assets/github repo banner with browser.png](assets/github repo banner with browser.png)
- [assets/github repo star graphic.png](assets/github repo star graphic.png)
- [assets/github-repo-logo.gif](assets/github-repo-logo.gif)

</details>



This document provides a comprehensive guide to the visual assets and branding elements used throughout the daily.dev platform. It covers the organization, usage, and implementation of logos, icons, colors, and other visual elements that constitute the daily.dev brand identity.

## Purpose and Scope

The purpose of this document is to:
- Describe the organization of visual assets within the repository
- Outline the available brand assets and their proper usage
- Provide guidance on implementing the visual identity in new features
- Ensure consistency across all daily.dev platforms and interfaces

## Brand Asset Organization

### Asset Storage Structure

```mermaid
flowchart TD
    subgraph "Repository Structure"
        assets["assets/"]
        public["public/"]
        components["UI Components"]
    end

    assets --> logos["Logos & Brand Graphics"]
    assets --> promotional["Promotional Images"]
    assets --> social["Social Media Assets"]
    
    public --> icons["Icons"]
    public --> favicon["Favicons"]
    
    components --> brandComponents["Branded Components"]
    
    logos --> cover["cover.png"]
    logos --> repoAssets["GitHub Repository Assets"]
    
    repoAssets --> starGraphic["github repo star graphic.png"]
    repoAssets --> bannerBrowser["github repo banner with browser.png"]
```

Sources: assets/github repo star graphic.png, assets/github repo banner with browser.png, assets/cover.png

## Core Brand Assets

Daily.dev's visual identity consists of several key elements that should be used consistently across all platforms and materials.

### Primary Brand Assets

```mermaid
flowchart TD
    brandIdentity["Brand Identity"]
    
    brandIdentity --> logo["Logo"]
    brandIdentity --> colors["Color Palette"]
    brandIdentity --> typography["Typography"]
    brandIdentity --> iconography["Iconography"]
    
    logo --> primaryLogo["Primary Logo"]
    logo --> appIcon["App Icon"]
    logo --> monochrome["Monochrome Variants"]
    
    colors --> primary["Primary Colors"]
    colors --> secondary["Secondary Colors"]
    colors --> functional["Functional Colors"]
    
    typography --> headings["Heading Typography"]
    typography --> body["Body Typography"]
    typography --> code["Code Typography"]
    
    iconography --> uiIcons["UI Icons"]
    iconography --> actionIcons["Action Icons"]
    iconography --> categoryIcons["Category Icons"]
```

Sources: assets/github repo star graphic.png, assets/github repo banner with browser.png, assets/cover.png

## Promotional Materials

The repository contains several assets used for promotion across different platforms, including GitHub, social media, and marketing materials.

### GitHub Repository Graphics

The main repository includes visual assets specifically designed for GitHub:

1. **Repository Banner** - A wide banner displayed at the top of the repository page, showing the daily.dev interface inside a browser window.
2. **Star Graphic** - An image encouraging users to star the repository.
3. **Cover Image** - A general brand cover image used across various platforms.

| Asset | Purpose | Dimensions | Usage |
|-------|---------|------------|-------|
| github repo banner with browser.png | Repository header | 1600 × 600px | GitHub repository page |
| github repo star graphic.png | Encourage repository stars | 960 × 500px | GitHub README |
| cover.png | General branding | 1200 × 630px | Various marketing materials |

Sources: assets/github repo star graphic.png, assets/github repo banner with browser.png, assets/cover.png

## Asset Usage in Platform Interfaces

The daily.dev platform encompasses multiple interfaces, each implementing the brand assets in a consistent but platform-appropriate manner.

```mermaid
flowchart TD
    brandAssets["Brand Assets"]
    
    brandAssets --> multiplatform["Multi-Platform Interfaces"]
    
    multiplatform --> chromeExt["Chrome Extension"]
    multiplatform --> edgeExt["Edge Extension"]
    multiplatform --> pwa["Progressive Web App"]
    multiplatform --> webApp["Web Application"]
    
    chromeExt --> extIcons["Extension Icons"]
    chromeExt --> extUI["Extension UI"]
    
    edgeExt --> edgeIcons["Edge Icons"]
    edgeExt --> edgeUI["Edge UI"]
    
    pwa --> pwaIcons["PWA Icons"]
    pwa --> pwaUI["PWA UI"]
    pwa --> splash["Splash Screens"]
    
    webApp --> webUI["Web UI"]
    webApp --> socialPreview["Social Preview Images"]
    webApp --> metaImages["Meta Images"]
```

Sources: assets/github repo star graphic.png, assets/github repo banner with browser.png, assets/cover.png

## Asset Implementation in Codebase

Visual assets are integrated into the codebase through various components and styling systems. Understanding these pathways helps maintain brand consistency when developing new features.

```mermaid
flowchart LR
    assetFiles["Asset Files"]
    
    assetFiles --> components["UI Components"]
    assetFiles --> styling["Styling System"]
    
    components --> logoComponent["Logo Component"]
    components --> iconComponents["Icon Components"]
    components --> cardComponents["Card Components"]
    
    styling --> themeSystem["Theme System"]
    styling --> colorVariables["Color Variables"]
    styling --> typographyRules["Typography Rules"]
    
    themeSystem --> lightTheme["Light Theme"]
    themeSystem --> darkTheme["Dark Theme"]
    themeSystem --> systemTheme["System Theme"]
```

## Brand Guidelines

When working with daily.dev visual assets, follow these key guidelines:

1. **Do not modify** the logo or app icon in any way (stretching, changing colors, etc.)
2. **Maintain spacing** - Leave adequate clear space around logos and icons
3. **Use the correct variant** for different backgrounds (light vs. dark)
4. **Follow the color palette** when creating new UI elements
5. **Respect typography rules** defined in the styling system
6. **Keep aspect ratios** when scaling images

## Social Media Integration

Daily.dev's branding extends to various social media platforms. The repository contains assets optimized for sharing content across these channels.

```mermaid
flowchart TD
    socialAssets["Social Media Assets"]
    
    socialAssets --> platforms["Platforms"]
    socialAssets --> shareCards["Share Cards"]
    
    platforms --> twitter["Twitter/X"]
    platforms --> linkedin["LinkedIn"]
    platforms --> facebook["Facebook"]
    platforms --> reddit["Reddit"]
    platforms --> telegram["Telegram"]
    
    shareCards --> articleCards["Article Cards"]
    shareCards --> profileCards["Profile Cards"]
    shareCards --> devCard["DevCard"]
    
    devCard --> githubAction["DevCard GitHub Action"]
```

Sources: assets/github repo star graphic.png, assets/github repo banner with browser.png, assets/cover.png

## Contributing New Assets

When contributing new visual assets to the daily.dev repository, follow these steps:

1. **Optimize images** to minimize file size while maintaining quality
2. **Place assets** in the appropriate directory structure
3. **Follow naming conventions** established in the repository
4. **Update documentation** if adding new asset categories
5. **Ensure compatibility** with both light and dark themes when applicable

## How to Request New Assets

If you need new visual assets for your feature or component:

1. Create an issue with the "Design Request" label
2. Describe the purpose and requirements of the asset
3. Specify dimensions, formats, and any other relevant details
4. Add context about where and how the asset will be used

## Future Branding Evolution

The visual identity of daily.dev will evolve over time. Major branding updates will be communicated through:

1. Repository-wide announcements
2. Documentation updates
3. Deprecation notices for old assets

## Related Resources

For more information about implementing the UI components that utilize these visual assets, see the Frontend Applications wiki page [Repository Structure](#2.1).

Sources: assets/github repo star graphic.png, assets/github repo banner with browser.png, assets/cover.png

---

# Page: Legal Information

# Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides essential information about the licensing and legal considerations for the daily.dev project. Understanding these legal aspects is crucial for users, contributors, and developers who wish to interact with or build upon the daily.dev codebase.

## License Overview

The daily.dev repository is licensed under the GNU Affero General Public License version 3.0 (AGPL-3.0). This license was specifically chosen to maintain the open-source nature of the project while ensuring that modifications to the code remain available to the community.

```mermaid
flowchart TD
    subgraph "daily.dev Project"
        MainRepo["Main Repository\n(daily)"]
        AppsRepo["Frontend Monorepo\n(apps)"]
        DocsRepo["Documentation\n(docs)"]
        ActionRepo["GitHub Action\n(action-devcard)"]
    end
    
    License["GNU Affero General\nPublic License v3.0"]
    
    MainRepo --> License
    AppsRepo --> License
    DocsRepo --> License
    ActionRepo --> License
    
    License --> Permissions["Permissions:\n- Use\n- Modify\n- Distribute\n- Patent Rights"]
    License --> Conditions["Conditions:\n- License & Copyright Notice\n- State Changes\n- Disclose Source\n- Network Use is Distribution\n- Same License"]
    License --> Limitations["Limitations:\n- Liability\n- Warranty"]
```

Sources: [README.md:143-143](), [LICENSE:1-662]()

## AGPL-3.0 License Explained

The GNU Affero General Public License version 3.0 is a copyleft license that requires anyone who distributes the code or a derivative work to make the source available under the same license. The key distinguishing feature of the AGPL compared to other GPL licenses is the "network use" provision.

### Key Features of AGPL-3.0

| Feature | Description | Relevant License Section |
|---------|-------------|--------------------------|
| Freedom to Use | Users can run the software for any purpose | Section 2 |
| Freedom to Study | Users can study how the program works | Sections 1-2 |
| Freedom to Modify | Users can modify the software | Sections 2, 5 |
| Freedom to Share | Users can distribute copies | Sections 4, 6 |
| Network Use Provision | Modified code must be available to users interacting over a network | Section 13 |
| Source Code Provision | Source code must be made available when distributing the program | Sections 5, 6 |
| Same License | Derivative works must be distributed under the same license | Section 5(c) |

Sources: [LICENSE:60-619]()

## License Implications

The AGPL-3.0 license has different implications depending on how you interact with the daily.dev project:

```mermaid
flowchart TD
    Interact["How do you interact\nwith daily.dev?"]
    
    Interact --> User["User: Just using\nthe extension/webapp"]
    Interact --> Contributor["Contributor: Making\nchanges to the code"]
    Interact --> Incorporator["Incorporator: Using code\nin another project"]
    
    User --> UserObligations["No special obligations\nunder AGPL-3.0"]
    
    Contributor --> ContributorObligations["Must:\n- Keep license notices\n- Provide source code\n- Document changes"]
    
    Incorporator --> IncorporatorObligations["Must:\n- License entire project under AGPL-3.0\n- Provide complete source code\n- Include original copyright notices\n- Disclose modifications"]
```

Sources: [LICENSE:142-231](), [LICENSE:395-421]()

### For Users

If you are simply using daily.dev as an end user (through browser extensions or the web application), the AGPL-3.0 license does not impose any special obligations on you. You are free to use the software as intended.

### For Contributors

If you modify daily.dev code and distribute those modifications (including by making a pull request):

- You must keep all copyright notices and license texts intact
- You must clearly mark what you changed and when
- Your modifications must also be licensed under AGPL-3.0
- You must make the complete source code available

### For Developers Incorporating Code

If you want to incorporate parts of daily.dev code into your own project:

- Your entire project must be released under AGPL-3.0 or a compatible license
- You must disclose the source code of your entire application when you distribute it
- If your application is accessed over a network (like a web application), users must be able to download its source code

This last point is particularly important: if you run a modified version of daily.dev code on a server and users interact with it through a network, you must provide those users with a way to download the source code of your modified version.

Sources: [LICENSE:540-559]()

## License Compliance

Ensuring compliance with the AGPL-3.0 license involves several key responsibilities:

1. **Attribution**: Always retain copyright notices, license texts, and disclaimers in all copies of the code.

2. **Disclosure**: Clearly indicate which parts of the code have been modified, when, and by whom.

3. **Source Code Availability**: Make the complete source code available when distributing the software or when users interact with it over a network.

4. **License Consistency**: Ensure that the entire work, including any modifications, is licensed under AGPL-3.0.

### Practical Steps for Compliance

| Action | Requirement |
|--------|-------------|
| Forking or cloning the repository | No special requirements |
| Making private modifications | No special requirements as long as you don't distribute or allow network access |
| Contributing to daily.dev | Code must be AGPL-3.0 compatible |
| Distributing modified code | Must make complete source code available under AGPL-3.0 |
| Running modified code on a server | Must offer users a way to download the complete modified source code |

Sources: [LICENSE:184-231](), [LICENSE:540-559]()

## Legal Files in the Repository

The main legal documentation in the repository consists of:

- **LICENSE file**: The complete text of the GNU Affero General Public License version 3.0.
- **README.md**: Contains a brief mention of the license in the footer section.

```mermaid
classDiagram
    class "Repository Structure" {
        +README.md
        +LICENSE
    }
    
    class "README.md" {
        +Project description
        +Installation instructions
        +License declaration
    }
    
    class "LICENSE" {
        +Full AGPL-3.0 text
        +Terms and conditions
        +Permissions
        +Limitations
    }
    
    "Repository Structure" --> "README.md"
    "Repository Structure" --> "LICENSE"
```

Sources: [README.md:143-143](), [LICENSE:1-662]()

## Additional Legal Considerations

### Contributions

By contributing to the daily.dev project, you agree that your contributions will be licensed under the same AGPL-3.0 license. This ensures that all parts of the codebase maintain a consistent licensing approach.

### Trademark and Branding

While the code is open source under AGPL-3.0, the daily.dev name, logo, and brand assets may be subject to separate trademark protections. The license does not automatically grant rights to use these assets in ways that might cause confusion about the origin of the software.

For information about visual assets and branding guidelines, see the Visual Assets & Branding page [Visual Assets & Branding](#5).

Sources: [README.md:15-15]()

## Summary

The AGPL-3.0 license ensures that daily.dev remains open source and that all modifications and derivatives also remain open source. This approach aligns with daily.dev's mission to create a platform that benefits the developer community as a whole. When using, modifying, or distributing the daily.dev codebase, always be mindful of the license requirements to ensure legal compliance.

Sources: [README.md:143-143](), [LICENSE:1-662]()
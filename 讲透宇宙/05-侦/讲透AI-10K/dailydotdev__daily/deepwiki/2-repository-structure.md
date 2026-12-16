<!-- source: DeepWiki mcp.deepwiki.com · repo dailydotdev/daily · page 2 Repository Structure · fetched 2026-11-19 -->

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


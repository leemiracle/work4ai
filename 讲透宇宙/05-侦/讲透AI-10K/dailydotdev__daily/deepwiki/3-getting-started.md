<!-- source: DeepWiki mcp.deepwiki.com · repo dailydotdev/daily · page 3 Getting Started · fetched 2026-11-19 -->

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


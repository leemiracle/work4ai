<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 12 Platform, Build & Project Infrastructure · fetched 2026-11-12 -->

# Platform, Build & Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/firebase-hosting-pull-request.yml](.github/workflows/firebase-hosting-pull-request.yml)
- [README.md](README.md)
- [budget/lib/database/tables.dart](budget/lib/database/tables.dart)
- [budget/lib/functions.dart](budget/lib/functions.dart)
- [budget/lib/main.dart](budget/lib/main.dart)
- [budget/lib/pages/addTransactionPage.dart](budget/lib/pages/addTransactionPage.dart)
- [budget/lib/widgets/showChangelog.dart](budget/lib/widgets/showChangelog.dart)
- [budget/pubspec.lock](budget/pubspec.lock)
- [budget/pubspec.yaml](budget/pubspec.yaml)
- [promotional/GitHub/SocialPreviewGitHub.png](promotional/GitHub/SocialPreviewGitHub.png)
- [promotional/material-apps-feature/material-apps-feature.png](promotional/material-apps-feature/material-apps-feature.png)
- [promotional/store-banners/app-store-badge.png](promotional/store-banners/app-store-badge.png)
- [promotional/store-banners/github-badge.png](promotional/store-banners/github-badge.png)
- [promotional/store-banners/google-play-badge.png](promotional/store-banners/google-play-badge.png)
- [promotional/store-banners/pwa-badge.png](promotional/store-banners/pwa-badge.png)
- [promotional/youtube-promo/playbutton-overlay.png](promotional/youtube-promo/playbutton-overlay.png)
- [promotional/youtube-promo/thumbnail-oss.png](promotional/youtube-promo/thumbnail-oss.png)
- [promotional/youtube-promo/thumbnail-year-best.png](promotional/youtube-promo/thumbnail-year-best.png)
- [promotional/youtube-promo/thumbnail.png](promotional/youtube-promo/thumbnail.png)

</details>



## Purpose & Scope

This page provides a high-level overview of the multi-platform targets, build configurations, scripts, and repository assets that support the Cashew budgeting application. Cashew is built using Flutter, leveraging Drift for SQLite database operations and Firebase for backend synchronization across multiple operating systems and the web [README.md:44](). 

As a parent page, this section summarizes core infrastructure components and links to dedicated child pages for deep technical dives. For platform-specific configurations, see [Android, iOS & Web Targets](#12.1). For build scripts, promotional assets, and contribution guidelines, see [Repository Assets, Scripts & Contribution](#12.2).

---

## Multi-Platform Build & Configuration Overview

Cashew targets Android, iOS, and Web platforms from a single codebase defined in `budget/pubspec.yaml` [budget/pubspec.yaml:1-117](). Platform-specific assets, launcher icons, minimum SDK versions, and dependency integrations are managed centrally and distributed through respective build pipelines and app stores [README.md:14]().

```mermaid
graph TD
    subgraph "Platform Targets"
        Android["Android Build Target"] -->|Configured in| PubspecAndroid["budget/pubspec.yaml:107"]
        iOS["iOS Build Target"] -->|Configured in| PubspecIOS["budget/pubspec.yaml:109"]
        Web["Web PWA Target"] -->|Configured in| PubspecWeb["budget/pubspec.yaml:112"]
    end
    subgraph "Application Initialization"
        Main["main.dart Entry Point"] -->|Bootstraps| InitApp["budget/lib/main.dart:44"]
    end
    Android --> Main
    iOS --> Main
    Web --> Main
```
*Diagram 1: Multi-Platform Build Target Mapping to Code Entities*

For comprehensive details on native configuration files, Gradle settings, iOS `Info.plist`/`Podfile` integration, and web entry points, see [Android, iOS & Web Targets](#12.1).

Sources: `budget/pubspec.yaml:1-117`, `budget/lib/main.dart:44-75`

---

## Repository Assets, Scripts & Contribution Infrastructure

The repository includes automation scripts, promotional store banners, GitHub workflow definitions, and documentation resources [README.md:1](). Application metadata, change logs, and version histories are maintained directly within the codebase [budget/lib/widgets/showChangelog.dart:27]().

```mermaid
graph TD
    subgraph "Project Infrastructure & Documentation"
        Changelog["Changelog Utility"] -->|Returns History| ShowChangelog["budget/lib/widgets/showChangelog.dart:27"]
        Docs["Repository README"] -->|Outlines Features| Readme["README.md:1"]
        Badges["Store Banners"] -->|References Badges| PlayBadge["promotional/store-banners/google-play-badge.png:1"]
    end
```
*Diagram 2: Project Infrastructure and Documentation Asset Mapping*

For detailed instructions on build and translation batch scripts, promotional store assets, GitHub issue templates, continuous integration workflows, and the changelog framework, see [Repository Assets, Scripts & Contribution](#12.2).

Sources: `budget/lib/widgets/showChangelog.dart:27-44`, `README.md:1-45`

---


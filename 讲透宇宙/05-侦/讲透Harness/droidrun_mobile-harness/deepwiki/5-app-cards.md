<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobile-harness · page 5 App Cards · fetched 2026-11-13 -->

# App Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/index.md](apps/index.md)
- [local/README.md](local/README.md)

</details>



App cards are focused Markdown instruction files that provide AI agents with app-specific context, including stable selectors, common user flows, navigation structures, and known traps for targeted applications. Unlike global instructions, agents read only the specific app card corresponding to the active foreground application's package name or bundle ID [apps/index.md:1-13]. 

For details on specific platforms and authoring guidelines, see the child pages:
- [Android App Cards](#5.1) — Shipped Android cards: eBay, Gmail, Chrome, Settings.
- [iOS App Cards](#5.2) — Shipped iOS cards: Safari and Preferences.
- [Writing New App Cards](#5.3) — Conventions for authoring cards and override precedence.

---

### Path Resolution and Shipped vs. Local Overrides

App cards are resolved dynamically by their filesystem path rather than through a global registry. When an application comes to the foreground, the harness looks for a corresponding card under the shipped `apps/` directory. If a matching path exists under the user-owned `local/apps/` directory, it takes precedence and overrides the shipped card entirely [local/README.md:15-28, apps/index.md:3-11]. This mechanism also allows users to introduce private or internal-only app cards that do not exist in the base repository [local/README.md:17-19].

```mermaid
graph TD
    A["ForegroundAppId"] --> B{"Check local/apps/"}
    B -->|"Exists"| C["local/apps/android/<package>/CARD.md"]
    B -->|"Not Found"| D["apps/android/<package>/CARD.md"]
    C --> E["ActiveCardResolution"]
    D --> E

    style A fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [local/README.md:15-29](), [apps/index.md:1-12]()*

---

### Directory Hierarchy and Layout

The app card ecosystem is partitioned by operating system and unique application identifiers. Shipped cards reside in the repository root under `apps/`, while user customizations and internal applications reside in the git-ignored `local/apps/` tree [local/README.md:8-13, apps/index.md:5-10].

```mermaid
graph TD
    Root["mobile-harness Repository"] --> AppsDir["apps/"]
    Root --> LocalDir["local/apps/"]
    
    AppsDir --> AndroidShipped["android/<package>/CARD.md"]
    AppsDir --> IOSShipped["ios/<bundle-id>/CARD.md"]
    
    LocalDir --> AndroidLocal["android/<package>/CARD.md"]
    LocalDir --> InternalLocal["android/<acme.internal>/CARD.md"]

    style Root fill:#none,stroke:#333,stroke-width:2px
    style AppsDir fill:#none,stroke:#333,stroke-width:2px
    style LocalDir fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [local/README.md:1-25](), [apps/index.md:1-8]()*

---

### Platform-Specific Cards and Authoring

The repository includes pre-configured cards for key system and third-party applications across platforms. 

- **Android App Cards**: Covers packages like Gmail, Chrome, eBay, and Settings [apps/index.md:6]. For selectors, UI flows, and platform traps, see [Android App Cards](#5.1).
- **iOS App Cards**: Covers bundle IDs for Safari, Preferences, and system flows [apps/index.md:7]. For navigation notes and bundle identifiers, see [iOS App Cards](#5.2).
- **Authoring Guidelines**: For rules on keeping cards minimal, stable, and handling local override precedence, see [Writing New App Cards](#5.3).

*Sources: [local/README.md:15-29](), [apps/index.md:1-12]()*

---


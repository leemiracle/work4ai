<!-- source: DeepWiki mcp.deepwiki.com · repo V33RU/awesome-connected-things-sec · page 5 Site Configuration · fetched 2026-11-16 -->

# Site Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/_config.yml](.github/_config.yml)
- [_config.yml](_config.yml)

</details>



This page documents the Jekyll-based GitHub Pages configuration for the `awesome-connected-things-sec` repository. It covers the two `_config.yml` files, their metadata fields, theme choices, and how they relate to rendering the repository content as a website. For information about the content structure that is rendered by this site, see the Overview page ([1](#1)) and Security Resource Categories ([2](#2)).

---

## Jekyll and GitHub Pages

The repository uses [Jekyll](https://jekyllrb.com/) via GitHub Pages to render `README.md` and the other Markdown documents as a static website. No custom build pipeline exists — GitHub Pages picks up `_config.yml` automatically from the repository root and applies the specified theme and metadata.

---

## Configuration Files

There are two `_config.yml` files in the repository. They serve different rendering contexts and specify different themes.

**Configuration file comparison:**

| Field | `_config.yml` (root) | `.github/_config.yml` |
|---|---|---|
| `title` | `IoT Security Research Group` | `Midnight theme` |
| `description` | `Curated list` | `Midnight is a theme for GitHub Pages.` |
| `show_downloads` | `true` | `true` |
| `google_analytics` | *(empty)* | *(empty)* |
| `theme` | `jekyll-theme-hacker` | `jekyll-theme-midnight` |

Sources: [_config.yml:1-5](), [.github/_config.yml:1-5]()

---

### Root Config: `_config.yml`

[_config.yml:1-5]()

This is the primary configuration file. GitHub Pages reads this file from the repository root when serving the main GitHub Pages site.

| Field | Value | Effect |
|---|---|---|
| `title` | `IoT Security Research Group` | Sets the browser tab title and site header |
| `description` | `Curated list` | Subtitle shown in the site header |
| `show_downloads` | `true` | Displays `.zip` / `.tar.gz` download buttons for the repo |
| `google_analytics` | *(empty)* | Analytics tracking is present as a field but not active |
| `theme` | `jekyll-theme-hacker` | Applies the [Hacker theme](https://github.com/pages-themes/hacker): dark background, green monospace text |

Sources: [_config.yml:1-5]()

---

### Alternate Config: `.github/_config.yml`

[.github/_config.yml:1-5]()

This file is stored inside the `.github/` directory. It applies the `jekyll-theme-midnight` theme — a dark blue theme — and carries a placeholder `title` and `description` that appear to be leftover from theme scaffolding rather than intentional site identity.

| Field | Value | Notes |
|---|---|---|
| `title` | `Midnight theme` | Placeholder title, not the project identity |
| `description` | `Midnight is a theme for GitHub Pages.` | Default boilerplate from the theme |
| `show_downloads` | `true` | Consistent with the root config |
| `google_analytics` | *(empty)* | Not active |
| `theme` | `jekyll-theme-midnight` | Dark blue/slate Jekyll theme |

This file is referenced by `docs/test.md`, which functions as an alternate UI experiment mirroring the navigation structure of `README.md`. See Diagram 1 in the repository file structure overview.

Sources: [.github/_config.yml:1-5]()

---

## Configuration Structure Diagram

The following diagram maps both configuration files to the fields they define and the themes they apply.

**Diagram: Jekyll Config File Relationships**

```mermaid
graph TD
    ROOTCFG["_config.yml"]
    GHCFG[".github/_config.yml"]

    ROOTCFG --> R_TITLE["title: \"IoT Security Research Group\""]
    ROOTCFG --> R_DESC["description: \"Curated list\""]
    ROOTCFG --> R_DL["show_downloads: true"]
    ROOTCFG --> R_GA["google_analytics: (empty)"]
    ROOTCFG --> R_THEME["theme: jekyll-theme-hacker"]

    GHCFG --> G_TITLE["title: \"Midnight theme\""]
    GHCFG --> G_DESC["description: \"Midnight is a theme for GitHub Pages.\""]
    GHCFG --> G_DL["show_downloads: true"]
    GHCFG --> G_GA["google_analytics: (empty)"]
    GHCFG --> G_THEME["theme: jekyll-theme-midnight"]

    R_THEME --> HACKER["jekyll-theme-hacker\n(dark, green monospace)"]
    G_THEME --> MIDNIGHT["jekyll-theme-midnight\n(dark blue/slate)"]
```

Sources: [_config.yml:1-5](), [.github/_config.yml:1-5]()

---

## Rendering Flow Diagram

This diagram shows which files each config applies to and how content flows to the rendered site.

**Diagram: Config-to-Content Rendering Path**

```mermaid
flowchart TD
    README["README.md\n(primary content)"]
    DOCS["docs/\n(ICS, Automotive, Awesome, Contributing)"]
    TESTMD["docs/test.md\n(alternate UI experiment)"]

    ROOTCFG["_config.yml\ntheme: jekyll-theme-hacker\ntitle: IoT Security Research Group"]
    GHCFG[".github/_config.yml\ntheme: jekyll-theme-midnight\ntitle: Midnight theme"]

    ROOTCFG -->|"configures rendering of"| README
    ROOTCFG -->|"configures rendering of"| DOCS
    GHCFG -->|"alternate config for"| TESTMD

    README -->|"rendered via jekyll-theme-hacker"| MAINSITE["Main GitHub Pages site\n(dark green monospace)"]
    TESTMD -->|"rendered via jekyll-theme-midnight"| ALTSITE["Alternate theme preview\n(dark blue/slate)"]
```

Sources: [_config.yml:1-5](), [.github/_config.yml:1-5]()

---

## Site Identity

The `title` field in `_config.yml` is `IoT Security Research Group` [_config.yml:1](). This is the identity the project presents in the rendered site header. It aligns with the repository's stated goal of being a research-grade curated resource list for security professionals working on connected device security, maintained by the core team (see Contributing page [4](#4)).

The `description` field is set to `Curated list` [_config.yml:2](), which is intentionally brief. The actual detailed description of the project scope lives in `README.md`.

---

## Field Reference

| Jekyll Field | Purpose | Defined In |
|---|---|---|
| `title` | Site/page title rendered in the theme header | `_config.yml`, `.github/_config.yml` |
| `description` | Subtitle shown below the title in supported themes | `_config.yml`, `.github/_config.yml` |
| `show_downloads` | Adds download buttons (`.zip`, `.tar.gz`) to the site | `_config.yml`, `.github/_config.yml` |
| `google_analytics` | Tracking ID for Google Analytics (empty = disabled) | `_config.yml`, `.github/_config.yml` |
| `theme` | Jekyll theme gem to apply for site layout/styling | `_config.yml`, `.github/_config.yml` |

Sources: [_config.yml:1-5](), [.github/_config.yml:1-5]()
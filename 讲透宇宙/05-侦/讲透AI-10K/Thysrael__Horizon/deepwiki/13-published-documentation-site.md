<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 13 Published Documentation Site · fetched 2026-11-19 -->

# Published Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [docs/_config.yml](docs/_config.yml)
- [docs/_includes/head-custom.html](docs/_includes/head-custom.html)
- [docs/assets/css/horizon.css](docs/assets/css/horizon.css)
- [docs/assets/js/horizon.js](docs/assets/js/horizon.js)
- [docs/assets/one_news_en.png](docs/assets/one_news_en.png)
- [docs/assets/one_news_zh.png](docs/assets/one_news_zh.png)
- [docs/assets/overview_en.png](docs/assets/overview_en.png)
- [docs/assets/overview_zh.png](docs/assets/overview_zh.png)
- [docs/assets/terminal_log.png](docs/assets/terminal_log.png)
- [docs/feed-en.xml](docs/feed-en.xml)
- [docs/feed-zh.xml](docs/feed-zh.xml)
- [docs/index.md](docs/index.md)

</details>



This page describes the static site hosted under the `docs/` directory. It covers the Jekyll configuration, the `index.md` homepage layout, Liquid template loops for multilingual content, custom CSS/JS assets for enhanced UI, and RSS feed generation.

---

## Overview

Horizon publishes its generated summaries as a Jekyll static site served from the `gh-pages` branch. The site root is `docs/`. When the pipeline runs, it writes daily summary Markdown files (with Jekyll front matter) into `docs/_posts/`. GitHub Pages then builds and serves the site at:

```
https://thysrael.github.io/Horizon
```

---

## Jekyll Configuration

The site is configured in [docs/_config.yml:1-24]().

| Field | Value | Purpose |
|---|---|---|
| `theme` | `jekyll-theme-cayman` | Base visual theme [docs/_config.yml:1]() |
| `title` | `Horizon Daily` | Site-wide title [docs/_config.yml:2]() |
| `description` | `AI-curated daily digest...` | Site subtitle [docs/_config.yml:3]() |
| `baseurl` | `/Horizon` | Subpath for all relative URLs [docs/_config.yml:4]() |
| `url` | `https://thysrael.github.io` | Root hostname [docs/_config.yml:5]() |
| `markdown` | `kramdown` | Markdown renderer [docs/_config.yml:8]() |
| `future` | `true` | Allows posts dated in the future to be published [docs/_config.yml:9]() |
| `plugins` | `jekyll-feed` | Enables RSS feed generation [docs/_config.yml:11]() |

The `defaults` block in [docs/_config.yml:18-24]() applies `layout: default` to all posts, ensuring every file in `_posts/` inherits the Cayman theme layout automatically.

Sources: [docs/_config.yml:1-24]()

---

## Directory Structure

The following diagram maps out the key files and directories in `docs/` and how they relate to the site build.

**`docs/` Directory Layout**

```mermaid
flowchart TD
    docs["docs/"]
    config["_config.yml\n(site settings)"]
    index["index.md\n(homepage)"]
    posts["_posts/\nhorizon-YYYY-MM-DD-{lang}.md"]
    feeds["feed-zh.xml / feed-en.xml\n(RSS Feeds)"]
    includes["_includes/"]
    headcustom["head-custom.html\n(favicon & asset injection)"]
    assets["assets/"]
    css["css/horizon.css\n(Custom Styles)"]
    js["js/horizon.js\n(Dynamic UI)"]

    docs --> config
    docs --> index
    docs --> posts
    docs --> feeds
    docs --> includes
    docs --> assets
    includes --> headcustom
    assets --> css
    assets --> js
```

Sources: [docs/_config.yml:1-24](), [docs/index.md:1-57](), [docs/_includes/head-custom.html:1-15](), [docs/assets/css/horizon.css:1-192](), [docs/assets/js/horizon.js:1-132]()

---

## Homepage (`index.md`)

The homepage at [docs/index.md:1-57]() uses the `default` Jekyll layout and contains two post-listing sections: one for Chinese digests (`#lang-zh`) and one for English digests (`#lang-en`).

### Liquid Template Post Loops

Each section uses a Liquid `where` filter to select posts by the `lang` front matter field, then iterates up to 20 posts.

**Post Listing Logic**

```mermaid
flowchart LR
    siteposts["site.posts\n(all _posts/ files)"]
    zhfilter["where: lang, zh\n→ zh_posts"]
    enfilter["where: lang, en\n→ en_posts"]
    zhlimit["limit: 20\nrender as list items"]
    enlimit["limit: 20\nrender as list items"]
    zhelse["else: 暂无内容"]
    enelse["else: No posts yet"]

    siteposts --> zhfilter --> zhlimit
    siteposts --> enfilter --> enlimit
    zhlimit -.-> zhelse
    enlimit -.-> enelse
```

The loop outputs each post as a `<li>` with an anchor whose text is the post date formatted as `YYYY-MM-DD` [docs/index.md:21-29]()[docs/index.md:46-54]().

Sources: [docs/index.md:1-57]()

---

## Custom Assets (CSS/JS)

Horizon enhances the default Cayman theme with custom styles and scripts to handle scoring visualization and language toggling.

### Custom Styles (`horizon.css`)
Located at [docs/assets/css/horizon.css:1-192](), this file defines:
- **Dark Mode Support**: Uses `@media (prefers-color-scheme: dark)` to override background and text colors using variables like `--hz-bg` [docs/assets/css/horizon.css:18-29]().
- **Score Badges**: Classes like `.score-badge[data-tier="high"]` provide colored backgrounds (rose, orange, gold, lavender) for AI scores [docs/assets/css/horizon.css:75-91]().
- **Semantic Overrides**: Custom styling for `.source-line` (with a left border) and `.tag-line` (pill-style tags) [docs/assets/css/horizon.css:93-114]().
- **Language Toggle**: Styles for the fixed top-right language switcher `lang-toggle` [docs/assets/css/horizon.css:155-192]().

### Dynamic UI (`horizon.js`)
Located at [docs/assets/js/horizon.js:1-132](), this script executes on `DOMContentLoaded`:
- **`processScoreBadges()`**: Scans for the pattern `⭐️ N/10` in headers or list items and replaces them with HTML `<span class="score-badge">` elements [docs/assets/js/horizon.js:5-22]().
- **`markSemanticElements()`**: Identifies paragraphs starting with "Tags:" or source identifiers (e.g., `rss`, `reddit`, `github`) and applies appropriate CSS classes [docs/assets/js/horizon.js:25-42]().
- **`setupLanguageToggle()`**: Creates the EN/中文 toggle buttons, manages `localStorage` for preferences, and toggles visibility of `#lang-zh` and `#lang-en` sections on the index page [docs/assets/js/horizon.js:45-125]().

Sources: [docs/assets/css/horizon.css:1-192](), [docs/assets/js/horizon.js:1-132]()

---

## RSS Feeds

Horizon provides language-specific Atom feeds:
- **`feed-zh.xml`**: Filters for `lang: "zh"` and limits to the 7 most recent entries [docs/feed-zh.xml:12-21]().
- **`feed-en.xml`**: Filters for `lang: "en"` and limits to the 7 most recent entries [docs/feed-en.xml:12-21]().

Both feeds are linked in the `head-custom.html` as alternate links [docs/_includes/head-custom.html:5-6]() and displayed as icons on the homepage [docs/index.md:18]()[docs/index.md:43]().

Sources: [docs/feed-zh.xml:1-22](), [docs/feed-en.xml:1-22](), [docs/_includes/head-custom.html:5-6]()

---

## Custom Favicon

The favicon is injected via [docs/_includes/head-custom.html:1-3](). It uses an inline SVG data URI of a sunrise emoji (`🌅`):

```html
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🌅</text></svg>">
```

This ensures the icon works without hosting external `.ico` or `.png` files and adapts to the `/Horizon` subpath.

Sources: [docs/_includes/head-custom.html:1-3]()

---

## Deployment Flow

The site is updated by two distinct processes:
1. **Content Updates**: The `horizon` pipeline (running via `daily-summary.yml`) writes new posts to `docs/_posts/`.
2. **Site Structure Updates**: The `deploy-docs.yml` workflow triggers on pushes to the `main` branch that modify the `docs/` directory [.github/workflows/deploy-docs.yml:1-28](). It uses `peaceiris/actions-gh-pages` to publish the directory to the `gh-pages` branch with `enable_jekyll: true` [.github/workflows/deploy-docs.yml:21-27]().

**Site Update Architecture**

```mermaid
flowchart TD
    pipeline["Daily Pipeline\n(daily-summary.yml)"]
    manual["Manual Docs Edit\n(main branch)"]
    docsdir["docs/ folder"]
    action["peaceiris/actions-gh-pages\n(deploy-docs.yml)"]
    ghp["GitHub Pages\n(gh-pages branch)"]

    pipeline -- "Writes _posts/" --> docsdir
    manual -- "Updates assets/config" --> docsdir
    docsdir --> action --> ghp
```

Sources: [.github/workflows/deploy-docs.yml:1-28]()

---


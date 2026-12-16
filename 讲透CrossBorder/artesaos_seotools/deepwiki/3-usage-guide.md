<!-- source: DeepWiki mcp.deepwiki.com · repo artesaos/seotools · page 3 Usage Guide · fetched 2026-11-17 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/SEOTools/Contracts/SEOTools.php](src/SEOTools/Contracts/SEOTools.php)
- [src/SEOTools/SEOTools.php](src/SEOTools/SEOTools.php)

</details>



This page introduces the five SEO output subsystems provided by the package and explains the two interaction models available to application code: the unified `SEOTools` facade for common cross-component operations, and direct per-component access for properties specific to one format. It also describes the standard request lifecycle pattern (controller sets data, Blade view renders HTML).

For installation and configuration, see [Installation & Setup](#2) and [Configuration Reference](#2.3). For advanced topics such as the Inertia.js adapter, macros, and the `SEOFriendly` interface, see [Advanced Topics](#4). For internal architecture details, see [Architecture & Internals](#5).

---

## The Five SEO Subsystems

The package is divided into five independent components, each responsible for a distinct SEO output format.

| Component | Container binding | Facade | Output format |
|---|---|---|---|
| `SEOMeta` | `seotools.metatags` | `Facades\SEOMeta` | `<meta>`, `<title>`, `<link>` tags |
| `OpenGraph` | `seotools.opengraph` | `Facades\OpenGraph` | `<meta property="og:*">` tags |
| `TwitterCards` | `seotools.twitter` | `Facades\TwitterCard` | `<meta name="twitter:*">` tags |
| `JsonLd` | `seotools.json-ld` | `Facades\JsonLd` | Single `<script type="application/ld+json">` block |
| `JsonLdMulti` | `seotools.json-ld-multi` | `Facades\JsonLdMulti` | Multiple `<script type="application/ld+json">` blocks |

The `SEOTools` class (`seotools` binding, `Facades\SEOTools`, alias `SEO`) acts as an orchestrator over all five. It does not have its own state; it delegates to the individual components via the service container.

Sources: [src/SEOTools/SEOTools.php:1-145](), [README.md:89-117]()

---

## Two Interaction Models

**Interaction model diagram**

```mermaid
graph TD
    subgraph "Model A: Unified Facade"
        A1["SEOTools::setTitle()"]
        A2["SEOTools::setDescription()"]
        A3["SEOTools::setCanonical()"]
        A4["SEOTools::addImages()"]
        A1 --> B1["SEOMeta.setTitle()"]
        A1 --> B2["OpenGraph.setTitle()"]
        A1 --> B3["TwitterCards.setTitle()"]
        A1 --> B4["JsonLdMulti.setTitle()"]
        A2 --> C1["SEOMeta.setDescription()"]
        A2 --> C2["OpenGraph.setDescription()"]
        A2 --> C3["TwitterCards.setDescription()"]
        A2 --> C4["JsonLdMulti.setDescription()"]
        A3 --> D1["SEOMeta.setCanonical()"]
        A4 --> E1["OpenGraph.addImage() / addImages()"]
        A4 --> E2["TwitterCards.setImage()"]
        A4 --> E3["JsonLdMulti.addImage()"]
    end

    subgraph "Model B: Direct Component Access"
        F1["SEOTools::metatags()"]
        F2["SEOTools::opengraph()"]
        F3["SEOTools::twitter()"]
        F4["SEOTools::jsonLd()"]
        F5["SEOTools::jsonLdMulti()"]
        F1 --> G1["SEOMeta instance"]
        F2 --> G2["OpenGraph instance"]
        F3 --> G3["TwitterCards instance"]
        F4 --> G4["JsonLd instance"]
        F5 --> G5["JsonLdMulti instance"]
    end
```

Sources: [src/SEOTools/SEOTools.php:61-113](), [src/SEOTools/Contracts/SEOTools.php:73-154]()

### Model A — Unified `SEOTools` Facade

The `SEOTools` class exposes a small set of methods that write the same value to multiple components at once. Use this when a single value (title, description, image) should propagate everywhere.

| Method | Components updated |
|---|---|
| `setTitle($title, $appendDefault = true)` | `SEOMeta`, `OpenGraph`, `TwitterCards`, `JsonLdMulti` |
| `setDescription($description)` | `SEOMeta`, `OpenGraph`, `TwitterCards`, `JsonLdMulti` |
| `setCanonical($url)` | `SEOMeta` only |
| `addImages($urls)` | `OpenGraph`, `TwitterCards`, `JsonLdMulti` |
| `getTitle($session = false)` | Reads from `SEOMeta` |
| `generate($minify = false)` | Renders all five components, concatenates HTML |

The `generate()` method is the only method that produces output. It concatenates the HTML from all sub-components in order: meta tags → Open Graph → Twitter Cards → JSON-LD. Passing `true` strips newlines for a minified output. See [src/SEOTools/SEOTools.php:127-144]() for the exact concatenation order.

### Model B — Direct Component Access

For properties that exist only in one format (e.g., Open Graph article metadata, Twitter card type, JSON-LD `@type`), retrieve the specific component instance and call its methods directly.

The four accessor methods on `SEOTools` return the underlying singleton instances:

- `metatags()` → `SEOMeta` instance ([src/SEOTools/SEOTools.php:21-24]())
- `opengraph()` → `OpenGraph` instance ([src/SEOTools/SEOTools.php:29-32]())
- `twitter()` → `TwitterCards` instance ([src/SEOTools/SEOTools.php:37-40]())
- `jsonLd()` → `JsonLd` instance ([src/SEOTools/SEOTools.php:45-48]())
- `jsonLdMulti()` → `JsonLdMulti` instance ([src/SEOTools/SEOTools.php:53-56]())

In Lumen, where facades are not available, retrieve the same instances via `app()`:

```
app('seotools')          // SEOTools orchestrator
app('seotools.metatags') // SEOMeta
app('seotools.opengraph')// OpenGraph
app('seotools.twitter')  // TwitterCards
app('seotools.json-ld')  // JsonLd
app('seotools.json-ld-multi') // JsonLdMulti
```

Sources: [README.md:154-171](), [src/SEOTools/SEOTools.php:21-56]()

---

## Controller-Sets / View-Renders Pattern

The standard usage pattern for this package follows a two-phase approach: all SEO state is written in the controller action, and the Blade view calls `generate()` to produce the final HTML.

**Request lifecycle diagram**

```mermaid
sequenceDiagram
    participant "Controller action"
    participant "SEOTools (seotools)"
    participant "SEOMeta (seotools.metatags)"
    participant "OpenGraph (seotools.opengraph)"
    participant "TwitterCards (seotools.twitter)"
    participant "JsonLdMulti (seotools.json-ld-multi)"
    participant "Blade <head>"

    "Controller action"->>"SEOTools (seotools)": setTitle("Page Title")
    "SEOTools (seotools)">>"SEOMeta (seotools.metatags)": setTitle("Page Title")
    "SEOTools (seotools)">>"OpenGraph (seotools.opengraph)": setTitle("Page Title")
    "SEOTools (seotools)">>"TwitterCards (seotools.twitter)": setTitle("Page Title")
    "SEOTools (seotools)">>"JsonLdMulti (seotools.json-ld-multi)": setTitle("Page Title")

    "Controller action"->>"SEOTools (seotools)": setDescription("...")
    "Controller action"->>"SEOTools (seotools)": setCanonical("https://...")
    "Controller action"->>"SEOTools (seotools)": addImages([...])

    Note over "Controller action","JsonLdMulti (seotools.json-ld-multi)": Direct component access for format-specific data
    "Controller action"->>"OpenGraph (seotools.opengraph)": setArticle([...])
    "Controller action"->>"SEOMeta (seotools.metatags)": addMeta("author", "...", "name")

    Note over "Blade <head>","JsonLdMulti (seotools.json-ld-multi)": View renders
    "Blade <head>">>"SEOTools (seotools)": generate() or generate(true)
    "SEOTools (seotools)">>"Blade <head>": concatenated HTML string
```

**In the controller:** call setter methods to build up SEO state for the current page. The components hold this state as singletons for the lifetime of the request.

**In the Blade template:** call `generate()` (or individual component `generate()` calls) inside `<head>`. The unescaped output helper `{!! !!}` is required because the output is raw HTML.

```
<head>
    {!! SEO::generate() !!}

    <!-- minified output -->
    {!! SEO::generate(true) !!}

    <!-- or per-component, for fine-grained placement -->
    {!! SEOMeta::generate() !!}
    {!! OpenGraph::generate() !!}
    {!! Twitter::generate() !!}
    {!! JsonLd::generate() !!}

    <!-- Lumen -->
    {!! app('seotools')->generate() !!}
</head>
```

Sources: [README.md:457-484](), [src/SEOTools/SEOTools.php:127-144]()

---

## Subsystem Summary

Each component is documented in detail on its own page. The table below maps each to its child page.

| Subsystem | Class | Facade alias | Detail page |
|---|---|---|---|
| Unified orchestrator | `SEOTools` | `SEO` | [Unified SEOTools Facade](#3.1) |
| HTML meta tags | `SEOMeta` | `SEOMeta` | [HTML Meta Tags](#3.2) |
| Open Graph | `OpenGraph` | `OpenGraph` | [Open Graph Tags](#3.3) |
| Twitter Cards | `TwitterCards` | `Twitter` | [Twitter Cards](#3.4) |
| JSON-LD (single) | `JsonLd` | `JsonLd` | [JSON-LD Structured Data](#3.5) |
| JSON-LD (multi) | `JsonLdMulti` | `JsonLdMulti` | [JSON-LD Structured Data](#3.5) |

**Code entity map**

```mermaid
graph LR
    subgraph "Facades (Facades/)"
        FA["Facades\\SEOTools\nalias: SEO"]
        FB["Facades\\SEOMeta"]
        FC["Facades\\OpenGraph"]
        FD["Facades\\TwitterCard"]
        FE["Facades\\JsonLd"]
        FF["Facades\\JsonLdMulti"]
    end

    subgraph "Implementations (src/SEOTools/)"
        IA["SEOTools\nsetTitle, setDescription\nsetCanonical, addImages\ngenerate, getTitle\nmetatags, opengraph\ntwitter, jsonLd, jsonLdMulti"]
        IB["SEOMeta\ntitle, description\nkeywords, canonical\nrobots, hreflang"]
        IC["OpenGraph\nog:* properties\narticle, profile, book\nmusic, video, place"]
        ID["TwitterCards\ntwitter:* properties\ncard, site, image"]
        IE["JsonLd\nsingle ld+json block\n@type, @context"]
        IF["JsonLdMulti\nmultiple ld+json blocks\nnewJsonLd, select"]
    end

    subgraph "Container bindings"
        BA["seotools"]
        BB["seotools.metatags"]
        BC["seotools.opengraph"]
        BD["seotools.twitter"]
        BE["seotools.json-ld"]
        BF["seotools.json-ld-multi"]
    end

    FA --> BA --> IA
    FB --> BB --> IB
    FC --> BC --> IC
    FD --> BD --> ID
    FE --> BE --> IE
    FF --> BF --> IF

    IA -->|"metatags()"| IB
    IA -->|"opengraph()"| IC
    IA -->|"twitter()"| ID
    IA -->|"jsonLd()"| IE
    IA -->|"jsonLdMulti()"| IF
```

Sources: [src/SEOTools/SEOTools.php:1-145](), [src/SEOTools/Contracts/SEOTools.php:73-154](), [README.md:89-117]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo artesaos/seotools · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [composer.json](composer.json)

</details>



This page introduces the `artesaos/seotools` package: what it does, what SEO output formats it covers, which frameworks it targets, and what it explicitly does not do. For installation steps, see [Installation & Setup](#2). For usage of individual subsystems, see [Usage Guide](#3).

---

## What This Package Does

`artesaos/seotools` is a PHP library that generates SEO-related HTML tags for injection into a page's `<head>` element. It covers five distinct output formats, each managed by an independent subsystem, all accessible through a single unified facade.

The package is designed for **Laravel 5.8+** and **Lumen**. The `composer.json` declares a hard requirement on `illuminate/support ^10.0 || ^11.0 || ^12.0` and `php: ^8.1`.

Sources: [composer.json:1-64](), [README.md:1-9]()

---

## Supported SEO Output Formats

| Subsystem Class | Output Format | Example Output |
|---|---|---|
| `SEOMeta` | Standard HTML `<meta>` tags, `<title>`, canonical, hreflang, robots | `<meta name="description" content="...">` |
| `OpenGraph` | `og:*` meta tags with `property` attribute | `<meta property="og:title" content="...">` |
| `TwitterCards` | `twitter:*` meta tags with `name` attribute | `<meta name="twitter:card" content="summary">` |
| `JsonLd` | Single `<script type="application/ld+json">` block | JSON-LD structured data for Schema.org |
| `JsonLdMulti` | Multiple `<script type="application/ld+json">` blocks | Multiple structured data entities per page |

Sources: [README.md:173-184](), [README.md:486-523]()

---

## Package Structure at a Glance

**Package diagram: subsystems and their code entities**

```mermaid
graph TD
    subgraph "Core"
        ST["SEOTools\n(src/SEOTools/SEOTools.php)\nFacade alias: SEO"]
    end

    subgraph "Subsystems (src/SEOTools/)"
        SM["SEOMeta"]
        OG["OpenGraph"]
        TC["TwitterCards"]
        JL["JsonLd"]
        JLM["JsonLdMulti"]
    end

    subgraph "Contracts (src/SEOTools/Contracts/)"
        C1["Contracts\\MetaTags"]
        C2["Contracts\\OpenGraph"]
        C3["Contracts\\TwitterCards"]
        C4["Contracts\\JsonLd"]
        C5["Contracts\\JsonLdMulti"]
        C6["Contracts\\SEOTools"]
    end

    subgraph "Facades (src/SEOTools/Facades/)"
        F1["Facades\\SEOMeta"]
        F2["Facades\\OpenGraph"]
        F3["Facades\\TwitterCard"]
        F4["Facades\\JsonLd"]
        F5["Facades\\JsonLdMulti"]
        F6["Facades\\SEOTools"]
    end

    ST -->|"delegates to"| SM
    ST -->|"delegates to"| OG
    ST -->|"delegates to"| TC
    ST -->|"delegates to"| JLM

    C1 -.->|"implemented by"| SM
    C2 -.->|"implemented by"| OG
    C3 -.->|"implemented by"| TC
    C4 -.->|"implemented by"| JL
    C5 -.->|"implemented by"| JLM
    C6 -.->|"implemented by"| ST

    F1 -->|"proxies"| SM
    F2 -->|"proxies"| OG
    F3 -->|"proxies"| TC
    F4 -->|"proxies"| JL
    F5 -->|"proxies"| JLM
    F6 -->|"proxies"| ST
```

Sources: [composer.json:48-60](), [README.md:89-117]()

---

## Three-Layer Architecture

Every subsystem follows the same structural pattern: a **Contract** (interface), a **concrete implementation**, and a **Laravel Facade**. This is the central design pattern of the codebase.

**Diagram: Contract → Implementation → Facade per subsystem**

```mermaid
graph LR
    subgraph "Contracts"
        MC["Contracts\\MetaTags"]
        OGC["Contracts\\OpenGraph"]
        TWC["Contracts\\TwitterCards"]
        JLC["Contracts\\JsonLd"]
        JLMC["Contracts\\JsonLdMulti"]
        SC["Contracts\\SEOTools"]
        SFC["Contracts\\SEOFriendly"]
    end

    subgraph "Implementations"
        MI["SEOMeta"]
        OGI["OpenGraph"]
        TWI["TwitterCards"]
        JLI["JsonLd"]
        JLMI["JsonLdMulti"]
        SI["SEOTools"]
    end

    subgraph "Facades"
        MF["Facades\\SEOMeta\nalias: SEOMeta"]
        OGF["Facades\\OpenGraph\nalias: OpenGraph"]
        TWF["Facades\\TwitterCard\nalias: Twitter"]
        JLF["Facades\\JsonLd\nalias: JsonLd"]
        JLMF["Facades\\JsonLdMulti"]
        SF["Facades\\SEOTools\nalias: SEO"]
    end

    MC -.-> MI --> MF
    OGC -.-> OGI --> OGF
    TWC -.-> TWI --> TWF
    JLC -.-> JLI --> JLF
    JLMC -.-> JLMI --> JLMF
    SC -.-> SI --> SF
```

Sources: [composer.json:48-60](), [README.md:89-117]()

---

## Service Container Bindings

The `SEOToolsServiceProvider` registers all services as singletons under named keys. In Lumen (where facades are unavailable), these keys are used directly via `app()`.

| Container Key | Bound Class | Facade |
|---|---|---|
| `seotools` | `SEOTools` | `Facades\SEOTools` / alias `SEO` |
| `seotools.metatags` | `SEOMeta` | `Facades\SEOMeta` |
| `seotools.opengraph` | `OpenGraph` | `Facades\OpenGraph` |
| `seotools.twitter` | `TwitterCards` | `Facades\TwitterCard` |
| `seotools.json-ld` | `JsonLd` | `Facades\JsonLd` |
| `seotools.json-ld-multi` | `JsonLdMulti` | `Facades\JsonLdMulti` |

In Lumen, access services with `app('seotools')`, `app('seotools.metatags')`, etc. See [Lumen Setup](#2.2).

Sources: [README.md:154-171]()

---

## The Controller-to-View Pattern

The standard usage pattern is: a controller writes SEO data into the subsystems, then a Blade view calls `generate()` to render the tags into `<head>`.

**Diagram: request lifecycle from controller to HTML output**

```mermaid
sequenceDiagram
    participant "Controller" as C
    participant "SEOTools facade" as ST
    participant "SEOMeta" as SM
    participant "OpenGraph" as OG
    participant "TwitterCards" as TC
    participant "JsonLdMulti" as JLM
    participant "Blade <head>" as V

    C->>ST: "setTitle()"
    ST->>SM: "setTitle()"
    ST->>OG: "setTitle()"
    ST->>TC: "setTitle()"
    ST->>JLM: "setTitle()"

    C->>ST: "setDescription()"
    ST->>SM: "setDescription()"
    ST->>OG: "setDescription()"

    C->>ST: "setCanonical()"
    ST->>SM: "setCanonical()"

    Note over C,V: "View renders"
    V->>ST: "SEO::generate()"
    ST-->>V: "All tags as HTML string"
```

The unified `SEOTools::generate()` call produces output from all five subsystems in one string. Passing `true` to `generate()` returns minified HTML. See [Unified SEOTools Facade](#3.1).

Sources: [README.md:457-484]()

---

## Configuration

The `seotools.php` config file has four independently scoped sections, each feeding defaults into one or two services at construction time via `SEOToolsServiceProvider`.

| Config Section | Feeds Into |
|---|---|
| `meta` | `SEOMeta` |
| `opengraph` | `OpenGraph` |
| `twitter` | `TwitterCards` |
| `json-ld` | `JsonLd` and `JsonLdMulti` |

An additional `inertia` flag (env key `SEO_TOOLS_INERTIA`) enables the Inertia.js output adapter. See [Configuration Reference](#2.3) and [Inertia.js Integration](#4.1).

Sources: [README.md:139-150]()

---

## What Is Out of Scope

The following SEO-adjacent features are explicitly **not provided** by this package:

| Feature | Recommended Alternative |
|---|---|
| Sitemap generation | `laravelium/sitemap`, `spatie/laravel-sitemap` |
| URL trailing-slash normalization | `illuminatech/url-trailing-slash`, `fsasvari/laravel-trailing-slash` |
| Microdata HTML markup (`itemscope`, `itemprop`) | Manual implementation |
| RSS feed generation | `spatie/laravel-feed` |

Sources: [README.md:738-780]()

---

## Wiki Map

| Page | Title | What It Covers |
|---|---|---|
| [2](#2) | Installation & Setup | Composer install, provider registration, config publish |
| [2.1](#2.1) | Laravel Setup | Auto-discovery, manual registration, `vendor:publish` |
| [2.2](#2.2) | Lumen Setup | Manual provider, `app()` helper, no facades |
| [2.3](#2.3) | Configuration Reference | Every key in `seotools.php` |
| [3](#3) | Usage Guide | Overview of the five subsystems and interaction models |
| [3.1](#3.1) | Unified SEOTools Facade | `SEOTools`/`SEO` aggregator and fan-out behavior |
| [3.2](#3.2) | HTML Meta Tags (SEOMeta) | Full `SEOMeta` API |
| [3.3](#3.3) | Open Graph Tags | Full `OpenGraph` API including content type setters |
| [3.4](#3.4) | Twitter Cards | Full `TwitterCards` API |
| [3.5](#3.5) | JSON-LD Structured Data | `JsonLd` and `JsonLdMulti` including multi-block usage |
| [4](#4) | Advanced Topics | Inertia adapter, trait, macros |
| [4.1](#4.1) | Inertia.js Integration | `SEO_TOOLS_INERTIA`, `convertHeadToInertiaStyle()` |
| [4.2](#4.2) | SEOTools Trait & SEOFriendly Interface | `Traits\SEOTools`, `Contracts\SEOFriendly` |
| [4.3](#4.3) | Extending with Macros | `Macroable` trait, registering macros in service provider |
| [5](#5) | Architecture & Internals | Three-layer pattern, service provider, orchestration |
| [5.1](#5.1) | Service Provider & Container Bindings | `SEOToolsServiceProvider`, `DeferrableProvider` |
| [5.2](#5.2) | Contracts Reference | All interfaces in `Contracts\` namespace |
| [5.3](#5.3) | Facades Reference | All six facades and their `getFacadeAccessor` bindings |
| [6](#6) | Development & Testing | PHPUnit, Orchestra Testbench, CI matrix |

---


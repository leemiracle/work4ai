# Page: Overview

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

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [composer.json](composer.json)
- [src/SEOTools/Providers/SEOToolsServiceProvider.php](src/SEOTools/Providers/SEOToolsServiceProvider.php)

</details>



This page covers the steps required to add the `artesaos/seotools` package to a Laravel or Lumen application: installing via Composer, registering the service provider, and publishing the configuration file. It serves as an orientation to the two framework-specific paths.

- For Laravel-specific steps, see [Laravel Setup](#2.1).
- For Lumen-specific steps, see [Lumen Setup](#2.2).
- For a full description of every configuration key, see [Configuration Reference](#2.3).

---

## Requirements

| Requirement | Version |
|---|---|
| PHP | `^8.1` |
| `ext-json` | any |
| `illuminate/support` | `^10.0 \|\| ^11.0 \|\| ^12.0` |
| `illuminate/config` | `^10.0 \|\| ^11.0 \|\| ^12.0` |

Sources: [composer.json:25-29]()

---

## Step 1 — Install via Composer

```
composer require artesaos/seotools
```

This adds `artesaos/seotools` to `composer.json` and downloads the package under `vendor/`.

Sources: [README.md:33-39]()

---

## Step 2 — Register the Service Provider

The single entry point for all package functionality is `SEOToolsServiceProvider`. How it is registered depends on the framework.

**Installation paths diagram**

```mermaid
flowchart TD
    Install["composer require artesaos/seotools"]
    Install --> Laravel["Laravel 5.5+"]
    Install --> LaravelOld["Laravel < 5.5"]
    Install --> Lumen["Lumen"]

    Laravel -->|"Package Discovery\nauto-registers provider"| AutoDiscovery["No manual step needed"]
    LaravelOld -->|"Add to config/app.php\nproviders array"| ManualProvider["SEOToolsServiceProvider::class"]
    Lumen -->|"Add to bootstrap/app.php"| LumenRegister["app->register(SEOToolsServiceProvider::class)"]

    AutoDiscovery --> Publish["php artisan vendor:publish"]
    ManualProvider --> Publish
    LumenRegister --> CopyConfig["Manually copy\nsrc/resources/config/seotools.php\nto config/seotools.php"]
```

Sources: [README.md:41-83](), [composer.json:48-60]()

### Laravel (5.5+ with Package Discovery)

No manual registration is needed. The `extra.laravel` section of `composer.json` declares:

- **Provider**: `Artesaos\SEOTools\Providers\SEOToolsServiceProvider`
- **Aliases**: `SEOMeta`, `OpenGraph`, `Twitter`, `JsonLd`, `SEO`

[composer.json:48-60]()

### Laravel (older, or manual override)

Add to the `providers` array in `config/app.php`:

```
Artesaos\SEOTools\Providers\SEOToolsServiceProvider::class
```

For Laravel 11+, add it to `bootstrap/providers.php` instead.

### Lumen

Add to `bootstrap/app.php`:

```
$app->register(Artesaos\SEOTools\Providers\SEOToolsServiceProvider::class);
```

Facades are **not** available in Lumen. Use `app('seotools')`, `app('seotools.metatags')`, etc.

Sources: [README.md:64-83](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:40-127]()

---

## Step 3 — Publish the Configuration File

**Laravel only:**

```
php artisan vendor:publish --provider="Artesaos\SEOTools\Providers\SEOToolsServiceProvider"
```

This copies `src/resources/config/seotools.php` → `config/seotools.php`.

**Lumen:**

Lumen does not support `vendor:publish`. Copy the file manually:

```
src/resources/config/seotools.php  →  config/seotools.php
```

Sources: [README.md:119-136](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:45-57]()

---

## What the Service Provider Registers

`SEOToolsServiceProvider` implements `DeferrableProvider`, meaning all bindings are lazy — nothing is instantiated until a binding is first resolved. The `provides()` method lists all deferred keys.

**Container binding diagram**

```mermaid
flowchart LR
    subgraph Provider["SEOToolsServiceProvider"]
        register["register()"]
        boot["boot()"]
    end

    subgraph Singletons["Service Container Singletons"]
        seotools["'seotools'\n→ SEOTools"]
        metatags["'seotools.metatags'\n→ SEOMeta"]
        opengraph["'seotools.opengraph'\n→ OpenGraph"]
        twitter["'seotools.twitter'\n→ TwitterCards"]
        jsonld["'seotools.json-ld'\n→ JsonLd"]
        jsonldmulti["'seotools.json-ld-multi'\n→ JsonLdMulti"]
    end

    subgraph ContractBindings["Contract Aliases"]
        c1["Contracts\\SEOTools\n→ 'seotools'"]
        c2["Contracts\\MetaTags\n→ 'seotools.metatags'"]
        c3["Contracts\\OpenGraph\n→ 'seotools.opengraph'"]
        c4["Contracts\\TwitterCards\n→ 'seotools.twitter'"]
        c5["Contracts\\JsonLd\n→ 'seotools.json-ld'"]
        c6["Contracts\\JsonLdMulti\n→ 'seotools.json-ld-multi'"]
    end

    subgraph Config["seotools.php"]
        cfgmeta["seotools.meta"]
        cfgog["seotools.opengraph"]
        cfgtw["seotools.twitter.defaults"]
        cfgjl["seotools.json-ld.defaults"]
    end

    register --> seotools
    register --> metatags
    register --> opengraph
    register --> twitter
    register --> jsonld
    register --> jsonldmulti

    register --> c1
    register --> c2
    register --> c3
    register --> c4
    register --> c5
    register --> c6

    cfgmeta --> metatags
    cfgog --> opengraph
    cfgtw --> twitter
    cfgjl --> jsonld
    cfgjl --> jsonldmulti
```

Sources: [src/SEOTools/Providers/SEOToolsServiceProvider.php:65-117]()

### Registered Bindings Summary

| Container Key | Concrete Class | Config Key |
|---|---|---|
| `seotools` | `SEOTools` | — |
| `seotools.metatags` | `SEOMeta` | `seotools.meta` |
| `seotools.opengraph` | `OpenGraph` | `seotools.opengraph` |
| `seotools.twitter` | `TwitterCards` | `seotools.twitter.defaults` |
| `seotools.json-ld` | `JsonLd` | `seotools.json-ld.defaults` |
| `seotools.json-ld-multi` | `JsonLdMulti` | `seotools.json-ld.defaults` |

Sources: [src/SEOTools/Providers/SEOToolsServiceProvider.php:67-96]()

---

## Step 4 — Optional: Register Facade Aliases (Laravel)

Package Discovery automatically registers the aliases declared in `composer.json`. To use custom short names, add entries to the `aliases` array in `config/app.php`:

| Alias | Facade Class |
|---|---|
| `SEOMeta` | `Artesaos\SEOTools\Facades\SEOMeta` |
| `OpenGraph` | `Artesaos\SEOTools\Facades\OpenGraph` |
| `Twitter` | `Artesaos\SEOTools\Facades\TwitterCard` |
| `JsonLd` | `Artesaos\SEOTools\Facades\JsonLd` |
| `JsonLdMulti` | `Artesaos\SEOTools\Facades\JsonLdMulti` |
| `SEO` | `Artesaos\SEOTools\Facades\SEOTools` |

> Facades are not available in Lumen. Use `app('seotools')` and related container keys instead.

Sources: [README.md:86-117](), [composer.json:53-59]()

---

## Configuration Overview

After publishing, `config/seotools.php` has four independently scoped sections. Each section feeds defaults into one or more services at construction time (see the `register()` method in `SEOToolsServiceProvider`).

| Section | Services that consume it |
|---|---|
| `meta` | `SEOMeta` |
| `opengraph` | `OpenGraph` |
| `twitter` | `TwitterCards` |
| `json-ld` | `JsonLd`, `JsonLdMulti` |

There is also a top-level `inertia` key controlled by the `SEO_TOOLS_INERTIA` environment variable, used by the Inertia.js adapter. See [Configuration Reference](#2.3) for full details.

Sources: [README.md:139-149](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:67-85]()

---

# Page: Laravel Setup

# Laravel Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [composer.json](composer.json)
- [src/SEOTools/Providers/SEOToolsServiceProvider.php](src/SEOTools/Providers/SEOToolsServiceProvider.php)

</details>



This page covers the complete installation process for the `artesaos/seotools` package in a Laravel application: adding the Composer dependency, registering the service provider, setting up facade aliases, and publishing the configuration file. For Lumen-specific installation steps, see [Lumen Setup](#2.2). For a full reference of every key in `seotools.php`, see [Configuration Reference](#2.3).

---

## Requirements

| Requirement | Version |
|---|---|
| PHP | `^8.1` |
| Laravel | `^10.0`, `^11.0`, or `^12.0` |
| `ext-json` | any |

Sources: [composer.json:25-30]()

---

## Step 1 — Install via Composer

```shell
composer require artesaos/seotools
```

This adds `artesaos/seotools` to `composer.json` and installs it under `vendor/`. The package's PSR-4 autoload root maps `Artesaos\SEOTools\` to `src/SEOTools/`.

Sources: [composer.json:1-64]()

---

## Step 2 — Register the Service Provider

### Laravel 5.5+ and Laravel 10–12 (Auto-Discovery)

The package declares its provider and aliases in the `extra.laravel` key of `composer.json`, so Laravel's package auto-discovery registers them automatically. No manual action is needed.

**What auto-discovery registers automatically:**

| Type | Registered Entry |
|---|---|
| Provider | `Artesaos\SEOTools\Providers\SEOToolsServiceProvider` |
| Alias `SEOMeta` | `Artesaos\SEOTools\Facades\SEOMeta` |
| Alias `OpenGraph` | `Artesaos\SEOTools\Facades\OpenGraph` |
| Alias `Twitter` | `Artesaos\SEOTools\Facades\TwitterCard` |
| Alias `JsonLd` | `Artesaos\SEOTools\Facades\JsonLd` |
| Alias `SEO` | `Artesaos\SEOTools\Facades\SEOTools` |

Sources: [composer.json:48-60]()

### Laravel 11+ — `bootstrap/providers.php`

Laravel 11 removed `config/app.php` as the provider list. If you need to register the provider manually (e.g., after disabling auto-discovery), add it to `bootstrap/providers.php`:

```php
return [
    Artesaos\SEOTools\Providers\SEOToolsServiceProvider::class,
];
```

Sources: [README.md:47-61]()

### Laravel 5.4 and Earlier — Manual Registration

For applications that pre-date package auto-discovery, add the provider and aliases manually to `config/app.php`:

**Provider entry** (`config/app.php`, `providers` array):
```php
Artesaos\SEOTools\Providers\SEOToolsServiceProvider::class,
```

**Alias entries** (`config/app.php`, `aliases` array):
```php
'SEOMeta'     => Artesaos\SEOTools\Facades\SEOMeta::class,
'OpenGraph'   => Artesaos\SEOTools\Facades\OpenGraph::class,
'Twitter'     => Artesaos\SEOTools\Facades\TwitterCard::class,
'JsonLd'      => Artesaos\SEOTools\Facades\JsonLd::class,
'JsonLdMulti' => Artesaos\SEOTools\Facades\JsonLdMulti::class,
'SEO'         => Artesaos\SEOTools\Facades\SEOTools::class,
```

Sources: [README.md:43-117]()

---

## Step 3 — Publish the Configuration File

```shell
php artisan vendor:publish --provider="Artesaos\SEOTools\Providers\SEOToolsServiceProvider"
```

This copies `src/resources/config/seotools.php` to `config/seotools.php` in your application. Running `vendor:publish` without `--provider` also works and will prompt you to choose from all publishable providers.

The published file is what `SEOToolsServiceProvider::boot()` registers via `publishes()`. Even without publishing, the package merges its own defaults via `mergeConfigFrom()`, so the application will always have a functional base configuration.

Sources: [src/SEOTools/Providers/SEOToolsServiceProvider.php:45-58](), [README.md:122-137]()

---

## How Registration Works — Service Provider Internals

The following diagram shows what `SEOToolsServiceProvider` does during the Laravel boot cycle and which code entities are involved.

**Diagram: SEOToolsServiceProvider Registration Flow**

```mermaid
sequenceDiagram
    participant Laravel as "Laravel Application"
    participant SP as "SEOToolsServiceProvider"
    participant Container as "Service Container"
    participant Config as "config/seotools.php"

    Laravel->>SP: "register()"
    SP->>Container: "singleton('seotools.metatags') → SEOMeta"
    SP->>Container: "singleton('seotools.opengraph') → OpenGraph"
    SP->>Container: "singleton('seotools.twitter') → TwitterCards"
    SP->>Container: "singleton('seotools.json-ld') → JsonLd"
    SP->>Container: "singleton('seotools.json-ld-multi') → JsonLdMulti"
    SP->>Container: "singleton('seotools') → SEOTools"
    SP->>Container: "bind(Contracts\\MetaTags → seotools.metatags)"
    SP->>Container: "bind(Contracts\\OpenGraph → seotools.opengraph)"
    SP->>Container: "bind(Contracts\\TwitterCards → seotools.twitter)"
    SP->>Container: "bind(Contracts\\JsonLd → seotools.json-ld)"
    SP->>Container: "bind(Contracts\\JsonLdMulti → seotools.json-ld-multi)"
    SP->>Container: "bind(Contracts\\SEOTools → seotools)"

    Laravel->>SP: "boot()"
    SP->>Config: "publishes([seotools.php → config_path('seotools.php')])"
    SP->>Config: "mergeConfigFrom(seotools.php, 'seotools')"
```

Sources: [src/SEOTools/Providers/SEOToolsServiceProvider.php:40-127]()

> **Deferred loading**: `SEOToolsServiceProvider` implements `DeferrableProvider`. None of the service bindings are instantiated until one is actually requested from the container. The full list of deferred bindings is declared in the `provides()` method at [src/SEOTools/Providers/SEOToolsServiceProvider.php:102-118]().

---

## Facades and Their Container Bindings

After registration, each facade resolves to a named container binding. The following diagram maps facade class names to their accessor keys and concrete implementations.

**Diagram: Facade → Container Binding → Concrete Class**

```mermaid
graph LR
    F1["Facades\\SEOMeta\ngetFacadeAccessor: 'seotools.metatags'"]
    F2["Facades\\OpenGraph\ngetFacadeAccessor: 'seotools.opengraph'"]
    F3["Facades\\TwitterCard\ngetFacadeAccessor: 'seotools.twitter'"]
    F4["Facades\\JsonLd\ngetFacadeAccessor: 'seotools.json-ld'"]
    F5["Facades\\JsonLdMulti\ngetFacadeAccessor: 'seotools.json-ld-multi'"]
    F6["Facades\\SEOTools\ngetFacadeAccessor: 'seotools'"]

    C1["SEOMeta\n(src/SEOTools/SEOMeta.php)"]
    C2["OpenGraph\n(src/SEOTools/OpenGraph.php)"]
    C3["TwitterCards\n(src/SEOTools/TwitterCards.php)"]
    C4["JsonLd\n(src/SEOTools/JsonLd.php)"]
    C5["JsonLdMulti\n(src/SEOTools/JsonLdMulti.php)"]
    C6["SEOTools\n(src/SEOTools/SEOTools.php)"]

    F1 --> C1
    F2 --> C2
    F3 --> C3
    F4 --> C4
    F5 --> C5
    F6 --> C6
```

Sources: [composer.json:48-60](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:67-97]()

The short aliases registered by auto-discovery (`SEOMeta`, `OpenGraph`, `Twitter`, `JsonLd`, `SEO`) map directly to the facade classes above, so you can use them in controllers without a `use` import.

---

## Verification

After completing all steps, the following should resolve without errors in a controller or `tinker`:

```php
app('seotools');           // SEOTools instance
app('seotools.metatags');  // SEOMeta instance
app('seotools.opengraph'); // OpenGraph instance
app('seotools.twitter');   // TwitterCards instance
app('seotools.json-ld');   // JsonLd instance
app('seotools.json-ld-multi'); // JsonLdMulti instance

// Via facades (Laravel only)
\SEO::generate();
\SEOMeta::generate();
```

Sources: [README.md:154-171](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:67-97]()

---

## Summary Checklist

| Step | Action | Required? |
|---|---|---|
| 1 | `composer require artesaos/seotools` | Always |
| 2a | Auto-discovery via `extra.laravel` in `composer.json` | Laravel 5.5+ (automatic) |
| 2b | Add provider to `bootstrap/providers.php` | Laravel 11+ manual only |
| 2c | Add provider + aliases to `config/app.php` | Laravel ≤ 5.4 only |
| 3 | `php artisan vendor:publish` | Recommended (to customize config) |

Sources: [README.md:30-137](), [composer.json:48-60]()

---

# Page: Lumen Setup

# Lumen Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/SEOTools/Providers/SEOToolsServiceProvider.php](src/SEOTools/Providers/SEOToolsServiceProvider.php)

</details>



This page covers Lumen-specific installation of the SEOTools package: registering the service provider, making configuration available, and accessing services via the `app()` helper. Facades are not available in Lumen; that topic belongs to Laravel and is documented in [Laravel Setup](#2.1). For a full reference of all configuration keys, see [Configuration Reference](#2.3).

---

## Key Differences from Laravel

Lumen lacks several Laravel conventions that SEOTools relies on for its standard setup. The table below summarises what must be done manually.

| Concern | Laravel | Lumen |
|---|---|---|
| Provider registration | Auto-discovery via `composer.json` | Manual call in `bootstrap/app.php` |
| Config publishing | `php artisan vendor:publish` | Manual file copy |
| Config loading | `publishes()` + `mergeConfigFrom()` | `$app->configure('seotools')` + `mergeConfigFrom()` |
| Service access | Facades or `app()` | `app()` helper only |
| Facade aliases | Supported | **Not supported** |

Sources: [README.md:64-83](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:45-58]()

---

## Step 1 — Install via Composer

```shell
composer require artesaos/seotools
```

This installs the package and registers it in `vendor/`. No auto-discovery runs in Lumen, so the next step is mandatory.

Sources: [README.md:33-39]()

---

## Step 2 — Register the Service Provider

Open `bootstrap/app.php` and call `$app->register()` with `SEOToolsServiceProvider`:

```
File: bootstrap/app.php
```

Add the following line after the `$app` instance is created:

```
$app->register(Artesaos\SEOTools\Providers\SEOToolsServiceProvider::class);
```

The full expected structure of `bootstrap/app.php` around this addition is shown in [README.md:66-83]().

The class being registered is `Artesaos\SEOTools\Providers\SEOToolsServiceProvider`, located at [src/SEOTools/Providers/SEOToolsServiceProvider.php:40-127]().

### What the provider does in Lumen

When booted in a Lumen environment, `SEOToolsServiceProvider::boot()` takes a different branch from the Laravel path. The `isLumen()` check at [src/SEOTools/Providers/SEOToolsServiceProvider.php:49-55]() determines this:

- **Lumen**: calls `$this->app->configure('seotools')` to load the config file
- **Laravel**: calls `$this->publishes(...)` to make the file publishable

In both cases, `mergeConfigFrom()` is then called to merge package defaults into the app config.

**Provider registration flow (Lumen branch):**

```mermaid
sequenceDiagram
    participant "bootstrap/app.php" as Bootstrap
    participant "SEOToolsServiceProvider" as SP
    participant "Lumen Container" as Container
    participant "config/seotools.php" as Config

    Bootstrap->>"SEOToolsServiceProvider": "$app->register(...)"
    "SEOToolsServiceProvider"->>"Lumen Container": "singleton('seotools.metatags') → SEOMeta"
    "SEOToolsServiceProvider"->>"Lumen Container": "singleton('seotools.opengraph') → OpenGraph"
    "SEOToolsServiceProvider"->>"Lumen Container": "singleton('seotools.twitter') → TwitterCards"
    "SEOToolsServiceProvider"->>"Lumen Container": "singleton('seotools.json-ld') → JsonLd"
    "SEOToolsServiceProvider"->>"Lumen Container": "singleton('seotools.json-ld-multi') → JsonLdMulti"
    "SEOToolsServiceProvider"->>"Lumen Container": "singleton('seotools') → SEOTools"
    "SEOToolsServiceProvider"->>"Lumen Container": "boot(): $app->configure('seotools')"
    "SEOToolsServiceProvider"->>"config/seotools.php": "mergeConfigFrom(..., 'seotools')"
```

Sources: [src/SEOTools/Providers/SEOToolsServiceProvider.php:45-97]()

---

## Step 3 — Copy the Configuration File

Lumen does not support `php artisan vendor:publish`. Instead, manually copy the bundled default config:

**Source path (inside vendor):**
```
vendor/artesaos/seotools/src/resources/config/seotools.php
```

**Destination path (in your project):**
```
config/seotools.php
```

The source file path is referenced inside the provider at [src/SEOTools/Providers/SEOToolsServiceProvider.php:47]().

If `config/seotools.php` does not exist when `$app->configure('seotools')` runs, the provider falls back to the bundled defaults via `mergeConfigFrom()`. Copying the file is only required if you intend to customise the defaults.

For a full description of every configuration key, see [Configuration Reference](#2.3).

Sources: [README.md:135-136](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:47-57]()

---

## Step 4 — Access Services via `app()`

Facades are **not available** in Lumen. All six services must be resolved through the `app()` helper using their container binding keys.

**Container binding key → concrete class mapping:**

```mermaid
graph LR
    appKey1["app('seotools')"] --> SEOTools["SEOTools"]
    appKey2["app('seotools.metatags')"] --> SEOMeta["SEOMeta"]
    appKey3["app('seotools.opengraph')"] --> OpenGraph["OpenGraph"]
    appKey4["app('seotools.twitter')"] --> TwitterCards["TwitterCards"]
    appKey5["app('seotools.json-ld')"] --> JsonLd["JsonLd"]
    appKey6["app('seotools.json-ld-multi')"] --> JsonLdMulti["JsonLdMulti"]
```

| `app()` key | Concrete class | Contract |
|---|---|---|
| `seotools` | `SEOTools` | `Contracts\SEOTools` |
| `seotools.metatags` | `SEOMeta` | `Contracts\MetaTags` |
| `seotools.opengraph` | `OpenGraph` | `Contracts\OpenGraph` |
| `seotools.twitter` | `TwitterCards` | `Contracts\TwitterCards` |
| `seotools.json-ld` | `JsonLd` | `Contracts\JsonLd` |
| `seotools.json-ld-multi` | `JsonLdMulti` | `Contracts\JsonLdMulti` |

The singleton registrations that establish these keys are at [src/SEOTools/Providers/SEOToolsServiceProvider.php:67-89]().

### Usage pattern in a Lumen controller

Resolve each service at the point of use with `app()`. The API methods are identical to what the Laravel facades expose:

```
$seotools     = app('seotools');
$metatags     = app('seotools.metatags');
$twitter      = app('seotools.twitter');
$opengraph    = app('seotools.opengraph');
$jsonld       = app('seotools.json-ld');
$jsonldMulti  = app('seotools.json-ld-multi');
```

See [README.md:158-171]() for the reference example.

### Rendering output in a Lumen view

In your Blade template `<head>` section, call `generate()` on the unified `seotools` binding:

```
{!! app('seotools')->generate() !!}
```

Pass `true` to `generate()` for minified output:

```
{!! app('seotools')->generate(true) !!}
```

See [README.md:477-478]() for the view-level reference.

Sources: [README.md:154-171](), [README.md:477-478](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:67-96]()

---

## Summary Checklist

| Step | Action | File |
|---|---|---|
| 1 | `composer require artesaos/seotools` | — |
| 2 | `$app->register(SEOToolsServiceProvider::class)` | `bootstrap/app.php` |
| 3 | Copy `seotools.php` to `config/seotools.php` | Manual file copy |
| 4 | Access services via `app('seotools.*')` | Controllers / views |

Sources: [README.md:64-135](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:45-58]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/SEOTools/Integrations/Inertia.php](src/SEOTools/Integrations/Inertia.php)
- [src/SEOTools/Providers/SEOToolsServiceProvider.php](src/SEOTools/Providers/SEOToolsServiceProvider.php)
- [src/resources/config/seotools.php](src/resources/config/seotools.php)

</details>



This page documents every key in `seotools.php` — the single configuration file for the entire SEOTools package. It covers default values, behavioral flags, and how each key maps to a specific service at runtime.

For how to publish or install this file, see the setup pages ([2.1](#2.1) for Laravel, [2.2](#2.2) for Lumen). For how each service uses its config values at runtime, see the Usage Guide ([3](#3)).

---

## File Location

The canonical source is [src/resources/config/seotools.php:1-69]().

After publishing (Laravel), it lives at `config/seotools.php` in your application. For Lumen, it must be copied there manually.

The `SEOToolsServiceProvider` calls `mergeConfigFrom` at boot time, so unpublished keys fall back to the package defaults automatically ([src/SEOTools/Providers/SEOToolsServiceProvider.php:57]()).

---

## Top-Level Structure

The file returns a single PHP array with five top-level keys.

**Config key to service mapping:**

```mermaid
graph TD
    CFG["seotools.php"]

    CFG --> META["meta"]
    CFG --> OG["opengraph"]
    CFG --> TW["twitter"]
    CFG --> JL["json-ld"]
    CFG --> INERTIA["inertia"]

    META -->|"new SEOMeta(config('seotools.meta'))"| SM["SEOMeta"]
    OG -->|"config('seotools.opengraph')"| OGS["OpenGraph"]
    TW -->|"config('seotools.twitter.defaults')"| TC["TwitterCards"]
    JL -->|"config('seotools.json-ld.defaults')"| JLD["JsonLd"]
    JL -->|"config('seotools.json-ld.defaults')"| JLDM["JsonLdMulti"]
    INERTIA -->|"checked at generate() time"| ST["SEOTools"]
```

Sources: [src/resources/config/seotools.php:1-69](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:67-89]()

---

## `inertia`

| Key | Type | Default | Env variable |
|---|---|---|---|
| `inertia` | `bool` | `false` | `SEO_TOOLS_INERTIA` |

Controls whether the Inertia.js adapter is active. When `true`, the `SEOTools::generate()` output is post-processed by `Inertia::convertHeadToInertiaStyle()`, which prepends `inertia` to every `<meta>`, `<script>`, `<title>`, and `<link>` opening tag.

Set via environment variable:

```
SEO_TOOLS_INERTIA=true
```

Sources: [src/resources/config/seotools.php:7](), [src/SEOTools/Integrations/Inertia.php:1-16]()

For full details on the Inertia adapter, see [4.1](#4.1).

---

## `meta`

Consumed by `SEOMeta`. The entire `meta` sub-array is passed as a `Config` repository to the `SEOMeta` constructor.

### `meta.defaults`

These values are rendered when no page-specific value has been set programmatically.

| Key | Type | Default | Notes |
|---|---|---|---|
| `title` | `string\|false` | `"It's Over 9000!"` | Set `false` to suppress the title tag entirely |
| `titleBefore` | `bool` | `false` | When `true`, the default title appears *before* the page title, e.g. `"SiteName - Page Title"` instead of `"Page Title - SiteName"` |
| `description` | `string\|false` | `"For those who helped create the Genki Dama"` | Set `false` to suppress `<meta name="description">` |
| `separator` | `string` | `" - "` | Placed between the page title and the default title |
| `keywords` | `array` | `[]` | Default keyword list; merged with page-specific keywords |
| `canonical` | `false\|null\|"full"\|"current"` | `false` | Controls the `<link rel="canonical">` tag (see table below) |
| `robots` | `false\|string` | `false` | Controls `<meta name="robots">`; set `false` to omit |

#### `canonical` value semantics

| Value | Behavior |
|---|---|
| `false` | Tag is not rendered |
| `null` or `"full"` | Uses `Url::full()` (includes query string) |
| `"current"` | Uses `Url::current()` (excludes query string) |

#### `robots` value examples

| Value | Output |
|---|---|
| `false` | Tag omitted |
| `"all"` | `<meta name="robots" content="all">` |
| `"none"` | `<meta name="robots" content="none">` |
| `"noindex,nofollow"` | `<meta name="robots" content="noindex,nofollow">` |

Any valid robots directive string is accepted.

### `meta.webmaster_tags`

These tags are injected unconditionally when their value is non-`null`.

| Key | Rendered meta name |
|---|---|
| `google` | `google-site-verification` |
| `bing` | `msvalidate.01` |
| `alexa` | `alexaVerifyID` |
| `pinterest` | `p:domain_verify` |
| `yandex` | `yandex-verification` |
| `norton` | `norton-safeweb-site-verification` |

Set any entry to `null` to suppress it (the default for all).

### `meta.add_notranslate_class`

| Key | Type | Default |
|---|---|---|
| `add_notranslate_class` | `bool` | `false` |

When `true`, adds the `notranslate` CSS class to rendered meta tags. This prevents browser translation tools from altering the tag values.

Sources: [src/resources/config/seotools.php:8-34]()

---

## `opengraph`

Consumed by `OpenGraph`. The whole `opengraph` array (including the `defaults` sub-key) is passed to the `OpenGraph` constructor.

### `opengraph.defaults`

These are the fallback values for all `og:*` properties.

| Key | Type | Default | Notes |
|---|---|---|---|
| `title` | `string\|false` | `"Over 9000 Thousand!"` | Set `false` to suppress `og:title` |
| `description` | `string\|false` | `"For those who helped create the Genki Dama"` | Set `false` to suppress `og:description` |
| `url` | `false\|null` | `false` | `null` uses `Url::current()`; `false` suppresses the tag |
| `type` | `string\|false` | `false` | e.g. `"website"`, `"article"` |
| `site_name` | `string\|false` | `false` | Rendered as `og:site_name` |
| `images` | `array` | `[]` | Array of image URLs to render as `og:image` |

> **Note:** You can add any additional `og:*` property directly to this `defaults` array. Any key placed here that is not listed above will be passed through as an extra property.

Sources: [src/resources/config/seotools.php:35-47]()

---

## `twitter`

Consumed by `TwitterCards`. Only `twitter.defaults` is passed to the `TwitterCards` constructor.

### `twitter.defaults`

| Key | Type | Default | Notes |
|---|---|---|---|
| `card` | `string` | *(commented out)* | e.g. `"summary"`, `"summary_large_image"` |
| `site` | `string` | *(commented out)* | e.g. `"@handle"` |

The defaults array ships empty (all entries commented out). Add any `twitter:*` property name as a key and its value as the value. All keys are passed through verbatim with the `twitter:` prefix prepended during rendering.

Example — enabling a default card type:

```php
'twitter' => [
    'defaults' => [
        'card' => 'summary',
        'site' => '@mysite',
    ],
],
```

Sources: [src/resources/config/seotools.php:48-56]()

---

## `json-ld`

Consumed by both `JsonLd` and `JsonLdMulti`. Both services receive the same `json-ld.defaults` array.

### `json-ld.defaults`

| Key | Type | Default | Notes |
|---|---|---|---|
| `title` | `string\|false` | `"Over 9000 Thousand!"` | Set `false` to suppress `name` property |
| `description` | `string\|false` | `"For those who helped create the Genki Dama"` | Set `false` to suppress `description` property |
| `url` | `false\|null\|"full"\|"current"` | `false` | URL resolution follows the same rules as `meta.defaults.canonical` |
| `type` | `string` | `"WebPage"` | Schema.org type; used as `@type` |
| `images` | `array` | `[]` | Array of image URLs |

#### `url` value semantics (json-ld)

| Value | Behavior |
|---|---|
| `false` | `url` property omitted |
| `null` or `"full"` | Uses `Url::full()` |
| `"current"` | Uses `Url::current()` |

> **Note:** Like `opengraph.defaults`, additional Schema.org properties can be added directly to this array and they will be passed through.

Sources: [src/resources/config/seotools.php:57-68]()

---

## Full Key Reference

The following diagram shows all config keys and the service-provider bindings that consume them:

```mermaid
flowchart LR
    subgraph "seotools.php"
        K1["meta.defaults.title"]
        K2["meta.defaults.description"]
        K3["meta.defaults.separator"]
        K4["meta.defaults.canonical"]
        K5["meta.defaults.robots"]
        K6["meta.defaults.keywords"]
        K7["meta.defaults.titleBefore"]
        K8["meta.webmaster_tags.*"]
        K9["meta.add_notranslate_class"]
        K10["opengraph.defaults.title"]
        K11["opengraph.defaults.description"]
        K12["opengraph.defaults.url"]
        K13["opengraph.defaults.type"]
        K14["opengraph.defaults.site_name"]
        K15["opengraph.defaults.images"]
        K16["twitter.defaults.card"]
        K17["twitter.defaults.site"]
        K18["json-ld.defaults.title"]
        K19["json-ld.defaults.description"]
        K20["json-ld.defaults.url"]
        K21["json-ld.defaults.type"]
        K22["json-ld.defaults.images"]
        K23["inertia"]
    end

    subgraph "Services (singletons)"
        SM["SEOMeta\n(seotools.metatags)"]
        OG["OpenGraph\n(seotools.opengraph)"]
        TC["TwitterCards\n(seotools.twitter)"]
        JL["JsonLd\n(seotools.json-ld)"]
        JLM["JsonLdMulti\n(seotools.json-ld-multi)"]
        ST["SEOTools\n(seotools)"]
    end

    K1 & K2 & K3 & K4 & K5 & K6 & K7 & K8 & K9 --> SM
    K10 & K11 & K12 & K13 & K14 & K15 --> OG
    K16 & K17 --> TC
    K18 & K19 & K20 & K21 & K22 --> JL
    K18 & K19 & K20 & K21 & K22 --> JLM
    K23 --> ST
```

Sources: [src/resources/config/seotools.php:1-69](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:67-89]()

---

## Default Values Summary

| Section | Key | Default |
|---|---|---|
| `meta.defaults` | `title` | `"It's Over 9000!"` |
| `meta.defaults` | `titleBefore` | `false` |
| `meta.defaults` | `description` | `"For those who helped create the Genki Dama"` |
| `meta.defaults` | `separator` | `" - "` |
| `meta.defaults` | `keywords` | `[]` |
| `meta.defaults` | `canonical` | `false` |
| `meta.defaults` | `robots` | `false` |
| `meta` | `webmaster_tags.google` | `null` |
| `meta` | `webmaster_tags.bing` | `null` |
| `meta` | `webmaster_tags.alexa` | `null` |
| `meta` | `webmaster_tags.pinterest` | `null` |
| `meta` | `webmaster_tags.yandex` | `null` |
| `meta` | `webmaster_tags.norton` | `null` |
| `meta` | `add_notranslate_class` | `false` |
| `opengraph.defaults` | `title` | `"Over 9000 Thousand!"` |
| `opengraph.defaults` | `description` | `"For those who helped create the Genki Dama"` |
| `opengraph.defaults` | `url` | `false` |
| `opengraph.defaults` | `type` | `false` |
| `opengraph.defaults` | `site_name` | `false` |
| `opengraph.defaults` | `images` | `[]` |
| `twitter.defaults` | `card` | *(none)* |
| `twitter.defaults` | `site` | *(none)* |
| `json-ld.defaults` | `title` | `"Over 9000 Thousand!"` |
| `json-ld.defaults` | `description` | `"For those who helped create the Genki Dama"` |
| `json-ld.defaults` | `url` | `false` |
| `json-ld.defaults` | `type` | `"WebPage"` |
| `json-ld.defaults` | `images` | `[]` |
| *(top level)* | `inertia` | `false` |

Sources: [src/resources/config/seotools.php:1-69]()

---

# Page: Usage Guide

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

# Page: Unified SEOTools Facade

# Unified SEOTools Facade

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/SEOTools/Contracts/SEOTools.php](src/SEOTools/Contracts/SEOTools.php)
- [src/SEOTools/Facades/SEOTools.php](src/SEOTools/Facades/SEOTools.php)
- [src/SEOTools/SEOTools.php](src/SEOTools/SEOTools.php)
- [tests/SEOTools/SEOToolsTest.php](tests/SEOTools/SEOToolsTest.php)

</details>



This page documents the `SEOTools` aggregator class and its corresponding `SEO` facade alias. It covers the fan-out behavior of the common setter methods, how to access individual subsystems for advanced configuration, the `generate()` method and its minification option, and the view integration pattern.

For the per-subsystem APIs (keyword management, hreflang, og:article, twitter card type, JSON-LD custom values, etc.), see the dedicated pages: [HTML Meta Tags (SEOMeta)](#3.2), [Open Graph Tags](#3.3), [Twitter Cards](#3.4), and [JSON-LD Structured Data](#3.5). For facade registration and container bindings, see [Service Provider & Container Bindings](#5.1). For the `SEOTools` trait and `SEOFriendly` interface, see [SEOTools Trait & SEOFriendly Interface](#4.2).

---

## Role in the Architecture

`SEOTools` is the single orchestrator that sits above the five independent SEO output subsystems. Rather than calling each subsystem individually, callers use `SEOTools` to set common properties (title, description, canonical URL, images) in a single statement. `SEOTools` fans those calls out to every subsystem simultaneously.

**Diagram: SEOTools fan-out to subsystems**

```mermaid
graph TD
    ST["SEOTools\n(src/SEOTools/SEOTools.php)"]

    ST -->|"metatags().setTitle()"| SM["SEOMeta\n(seotools.metatags)"]
    ST -->|"opengraph().setTitle()"| OG["OpenGraph\n(seotools.opengraph)"]
    ST -->|"twitter().setTitle()"| TC["TwitterCards\n(seotools.twitter)"]
    ST -->|"jsonLdMulti().setTitle()"| JLM["JsonLdMulti\n(seotools.json-ld-multi)"]

    ST -->|"metatags().setDescription()"| SM
    ST -->|"opengraph().setDescription()"| OG
    ST -->|"twitter().setDescription()"| TC
    ST -->|"jsonLdMulti().setDescription()"| JLM

    ST -->|"metatags().setCanonical()"| SM

    ST -->|"opengraph().addImage()"| OG
    ST -->|"twitter().setImage()"| TC
    ST -->|"jsonLdMulti().addImage()"| JLM
```

Sources: [src/SEOTools/SEOTools.php:61-110]()

---

## Class and Contract

| Layer | Class / Interface | Container binding |
|---|---|---|
| Contract | `Artesaos\SEOTools\Contracts\SEOTools` | — |
| Implementation | `Artesaos\SEOTools\SEOTools` | `seotools` |
| Facade | `Artesaos\SEOTools\Facades\SEOTools` | resolves `seotools` |
| Facade alias | `SEO` (registered via `config/app.php`) | resolves `seotools` |

The implementation class uses `Illuminate\Support\Traits\Macroable`, which enables registering additional methods at runtime. See [Extending with Macros](#4.3).

Sources: [src/SEOTools/SEOTools.php:1-17](), [src/SEOTools/Facades/SEOTools.php:1-33](), [src/SEOTools/Contracts/SEOTools.php:73-154]()

---

## Accessing the Aggregator

**Laravel (facade):**

```php
use Artesaos\SEOTools\Facades\SEOTools;
// or the registered alias:
// use SEO;

SEOTools::setTitle('My Page');
```

**Lumen (service container):**

```php
$seotools = app('seotools');
$seotools->setTitle('My Page');
```

Both resolve the same `Artesaos\SEOTools\SEOTools` singleton registered in the service container.

Sources: [src/SEOTools/Facades/SEOTools.php:29-32](), [README.md:160-171]()

---

## Common Setter Methods

These methods write to multiple subsystems in a single call.

**Diagram: method-to-subsystem dispatch**

```mermaid
graph LR
    subgraph "SEOTools methods"
        A["setTitle(title, appendDefault)"]
        B["setDescription(description)"]
        C["setCanonical(url)"]
        D["addImages(urls)"]
    end

    subgraph "SEOMeta (seotools.metatags)"
        SM1["setTitle()"]
        SM2["setDescription()"]
        SM3["setCanonical()"]
    end

    subgraph "OpenGraph (seotools.opengraph)"
        OG1["setTitle()"]
        OG2["setDescription()"]
        OG3["addImage() / addImages()"]
    end

    subgraph "TwitterCards (seotools.twitter)"
        TC1["setTitle()"]
        TC2["setDescription()"]
        TC3["setImage()"]
    end

    subgraph "JsonLdMulti (seotools.json-ld-multi)"
        JL1["setTitle()"]
        JL2["setDescription()"]
        JL3["addImage()"]
    end

    A --> SM1
    A --> OG1
    A --> TC1
    A --> JL1

    B --> SM2
    B --> OG2
    B --> TC2
    B --> JL2

    C --> SM3

    D --> OG3
    D --> TC3
    D --> JL3
```

Sources: [src/SEOTools/SEOTools.php:61-110]()

### `setTitle($title, $appendDefault = true)`

Propagates the title to all four subsystems. The `$appendDefault` parameter is forwarded only to `SEOMeta`; it controls whether the configured default title suffix is appended. `OpenGraph`, `TwitterCards`, and `JsonLdMulti` always receive the raw title.

Note that `JsonLd` (the single-block variant) is **not** called; `setTitle` dispatches to `JsonLdMulti` only. If you use the single `JsonLd` service directly, you must set its title separately via `SEOTools::jsonLd()->setTitle(...)`.

### `setDescription($description)`

Propagates to `SEOMeta`, `OpenGraph`, `TwitterCards`, and `JsonLdMulti`.

### `setCanonical($url)`

Propagates only to `SEOMeta`. Canonical URLs are a meta-tag-level concept; `OpenGraph` and `TwitterCards` have their own URL fields which must be set directly via their respective subsystem accessors.

### `addImages($urls)`

Accepts either a single URL string or an array of URL strings.

- If `$urls` is an array: calls `opengraph()->addImages($urls)`
- If `$urls` is a string: calls `opengraph()->addImage($urls)`
- Always calls `twitter()->setImage($urls)` (replaces any existing Twitter image)
- Always calls `jsonLdMulti()->addImage($urls)`

Sources: [src/SEOTools/SEOTools.php:97-110]()

---

## Getter Method

### `getTitle($session = false)`

Reads the title back from `SEOMeta`. When `$session` is `false`, returns `metatags()->getTitle()` (the raw set title with default suffix appended). When `$session` is `true`, returns `metatags()->getTitleSession()` (the title as stored in the metatags session — i.e., without the default suffix).

Sources: [src/SEOTools/SEOTools.php:115-122]()

---

## Subsystem Accessor Methods

When a common setter is not sufficient, call the appropriate accessor to get a direct reference to the subsystem and call its full API.

| Method | Returns | Container key |
|---|---|---|
| `metatags()` | `Contracts\MetaTags` | `seotools.metatags` |
| `opengraph()` | `Contracts\OpenGraph` | `seotools.opengraph` |
| `twitter()` | `Contracts\TwitterCards` | `seotools.twitter` |
| `jsonLd()` | `Contracts\JsonLd` | `seotools.json-ld` |
| `jsonLdMulti()` | `Contracts\JsonLdMulti` | `seotools.json-ld-multi` |

Each method calls `app('seotools.<key>')` internally, returning the singleton instance. Example usage:

```php
SEOTools::setTitle('Article Title');
SEOTools::setDescription('Summary text.');
SEOTools::opengraph()->setUrl('https://example.com/article');
SEOTools::opengraph()->addProperty('type', 'article');
SEOTools::twitter()->setSite('@handle');
SEOTools::jsonLd()->addValue('author', ['@type' => 'Person', 'name' => 'Jane']);
```

Sources: [src/SEOTools/SEOTools.php:21-56](), [src/SEOTools/Contracts/SEOTools.php:76-98]()

---

## The `generate()` Method

`generate($minify = false)` collects HTML output from all five subsystems and concatenates them into a single string suitable for placement in the `<head>` element.

**Internal order of output:**

1. `metatags()->generate()` — `<title>`, `<meta>`, `<link>` tags
2. `opengraph()->generate()` — `<meta property="og:*">` tags
3. `twitter()->generate()` — `<meta name="twitter:*">` tags
4. `jsonLdMulti()->generate()` — one or more `<script type="application/ld+json">` blocks

Note that `jsonLd()` (the single-block service) is never called by `generate()`; `JsonLdMulti` is always used as the JSON-LD output source, since it wraps `JsonLd` internally.

Between each section, a `PHP_EOL` newline is inserted when minification is off.

**Minification:** passing `true` removes all `PHP_EOL` characters from the final string, collapsing it to a single line.

**Inertia.js:** if `config('seotools.inertia')` is `true`, the assembled HTML is post-processed by `Inertia::convertHeadToInertiaStyle()` before being returned. See [Inertia.js Integration](#4.1).

Sources: [src/SEOTools/SEOTools.php:127-144]()

**Diagram: generate() assembly pipeline**

```mermaid
flowchart LR
    subgraph "SEOTools::generate(minify)"
        M["metatags()->generate()"]
        O["opengraph()->generate()"]
        T["twitter()->generate()"]
        J["jsonLdMulti()->generate()"]
        IN{"config('seotools.inertia')\n== true?"}
        CONV["Inertia::convertHeadToInertiaStyle(html)"]
        MIN{"minify == true?"}
        OUT["return html string"]
    end

    M --> O --> T --> J --> IN
    IN -- "yes" --> CONV --> MIN
    IN -- "no" --> MIN
    MIN -- "yes: str_replace(PHP_EOL,'')" --> OUT
    MIN -- "no" --> OUT
```

Sources: [src/SEOTools/SEOTools.php:127-144]()

---

## View Integration Pattern

The controller sets all SEO data; the Blade view calls `generate()` once inside `<head>`.

**Controller:**

```php
use Artesaos\SEOTools\Facades\SEOTools;

public function show(Post $post)
{
    SEOTools::setTitle($post->title);
    SEOTools::setDescription($post->summary);
    SEOTools::setCanonical(url()->current());
    SEOTools::addImages([$post->cover_image_url]);
    SEOTools::opengraph()->addProperty('type', 'article');
    SEOTools::twitter()->setSite('@yourhandle');

    return view('posts.show', compact('post'));
}
```

**Blade template:**

```blade
<head>
    {!! SEO::generate() !!}
    {{-- or minified: --}}
    {!! SEO::generate(true) !!}
</head>
```

**Lumen equivalent:**

```blade
{!! app('seotools')->generate() !!}
```

Sources: [README.md:186-235](), [README.md:457-484]()

---

## Method Reference Summary

| Method | Signature | Subsystems updated |
|---|---|---|
| `setTitle` | `setTitle(string $title, bool $appendDefault = true): static` | SEOMeta, OpenGraph, TwitterCards, JsonLdMulti |
| `setDescription` | `setDescription(string $description): static` | SEOMeta, OpenGraph, TwitterCards, JsonLdMulti |
| `setCanonical` | `setCanonical(string $url): static` | SEOMeta only |
| `addImages` | `addImages(array\|string $urls): static` | OpenGraph, TwitterCards, JsonLdMulti |
| `getTitle` | `getTitle(bool $session = false): string` | reads from SEOMeta |
| `generate` | `generate(bool $minify = false): string` | all subsystems (read) |
| `metatags` | `metatags(): Contracts\MetaTags` | — |
| `opengraph` | `opengraph(): Contracts\OpenGraph` | — |
| `twitter` | `twitter(): Contracts\TwitterCards` | — |
| `jsonLd` | `jsonLd(): Contracts\JsonLd` | — |
| `jsonLdMulti` | `jsonLdMulti(): Contracts\JsonLdMulti` | — |

All setter methods return `static`, so they are chainable:

```php
SEOTools::setTitle('Title')->setDescription('Desc')->setCanonical('https://...');
```

Sources: [src/SEOTools/Contracts/SEOTools.php:100-154](), [src/SEOTools/SEOTools.php:61-144](), [src/SEOTools/Facades/SEOTools.php:12-22]()

---

# Page: HTML Meta Tags (SEOMeta)

# HTML Meta Tags (SEOMeta)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spec/Artesaos/SEOTools/OpenGraphSpec.php](spec/Artesaos/SEOTools/OpenGraphSpec.php)
- [spec/Artesaos/SEOTools/SEOMetaSpec.php](spec/Artesaos/SEOTools/SEOMetaSpec.php)
- [src/SEOTools/Contracts/MetaTags.php](src/SEOTools/Contracts/MetaTags.php)
- [src/SEOTools/Facades/SEOMeta.php](src/SEOTools/Facades/SEOMeta.php)
- [src/SEOTools/SEOMeta.php](src/SEOTools/SEOMeta.php)
- [tests/SEOTools/SEOMetaTest.php](tests/SEOTools/SEOMetaTest.php)

</details>



This page documents the `SEOMeta` subsystem, which is responsible for generating standard HTML `<meta>` tags, the `<title>` tag, and related `<link>` tags. It covers the full API surface: setters, getters, configuration-driven defaults, and the `generate()` output format.

For the unified facade that fans these calls out to all subsystems simultaneously, see [Unified SEOTools Facade](#3.1). For Open Graph `og:*` tags, see [Open Graph Tags](#3.3). For configuration keys that feed defaults into this component, see [Configuration Reference](#2.3).

---

## Component Structure

`SEOMeta` follows the same three-layer pattern as every other subsystem in the package.

**Component layers:**

| Layer | Class / Interface | Container binding |
|---|---|---|
| Contract | `Artesaos\SEOTools\Contracts\MetaTags` | — |
| Implementation | `Artesaos\SEOTools\SEOMeta` | `seotools.metatags` |
| Facade | `Artesaos\SEOTools\Facades\SEOMeta` | proxies `seotools.metatags` |

**Diagram: SEOMeta component layers mapped to code entities**

```mermaid
graph LR
    subgraph "Contracts"
        C["MetaTags\n(interface)"]
    end
    subgraph "Implementations"
        I["SEOMeta\n(src/SEOTools/SEOMeta.php)"]
    end
    subgraph "Facades"
        F["Facades\\SEOMeta\n(src/SEOTools/Facades/SEOMeta.php)"]
    end
    subgraph "Container"
        B["'seotools.metatags'\nsingleton binding"]
    end

    C -->|"implemented by"| I
    F -->|"getFacadeAccessor()\n→ 'seotools.metatags'"| B
    B -->|"resolves to"| I
```

Sources: [src/SEOTools/SEOMeta.php:1-14](), [src/SEOTools/Contracts/MetaTags.php:49-57](), [src/SEOTools/Facades/SEOMeta.php:41-50]()

---

## Configuration Defaults

`SEOMeta` is constructed with a `Config` repository scoped to the `meta` section of `seotools.php`. If a runtime value has not been set, getters fall back to these config keys:

| Config key | Used by getter | Purpose |
|---|---|---|
| `defaults.title` | `getDefaultTitle()` | Default/site title appended to page titles |
| `defaults.description` | `getDescription()` | Fallback description when none is set |
| `defaults.keywords` | `getKeywords()` | Fallback keywords array |
| `defaults.separator` | `getTitleSeparator()` | String between page title and default title (default: `' - '`) |
| `defaults.titleBefore` | `parseTitle()` | If `true`, default title appears before the page title |
| `defaults.canonical` | `getCanonical()` | Canonical URL fallback mode (see [Canonical URL](#canonical-url)) |
| `defaults.robots` | `getRobots()` | Fallback robots directive |
| `webmaster_tags` | `loadWebMasterTags()` | Map of webmaster verification codes |
| `add_notranslate_class` | `generate()` | Adds `class="notranslate"` to `<title>` |

Sources: [src/SEOTools/SEOMeta.php:435-558]()

---

## Title Management

The title system has three distinct stored values and one computed value.

**Diagram: Title state and computation flow**

```mermaid
flowchart TD
    A["setTitle(title, appendDefault=true)"]
    B["strip_tags(title)\nreplace http-equiv=, url="]
    C{"appendDefault?"}
    D["title_session = cleaned title"]
    E["parseTitle(title)"]
    F{"title_default\nempty?"}
    G["title = title"]
    H{"titleBefore\nconfig?"}
    I["title = title + separator + default"]
    J["title = default + separator + title"]

    A --> B --> D
    D --> C
    C -->|"true"| E
    C -->|"false"| G
    E --> F
    F -->|"yes"| G
    F -->|"no"| H
    H -->|"false"| I
    H -->|"true"| J
```

Sources: [src/SEOTools/SEOMeta.php:216-235](), [src/SEOTools/SEOMeta.php:584-594]()

### `setTitle($title, $appendDefault = true)`

- Strips HTML tags from `$title` and removes `http-equiv=` and `url=` substrings (open redirect protection).
- Stores the cleaned value as `$title_session` (the raw page-specific title).
- If `$appendDefault` is `true` (default), calls `parseTitle()` to combine with the default title using the separator. The combined string is stored as `$title`.
- If `$appendDefault` is `false`, `$title` is stored as-is with no default appended.

### `setTitleDefault($default)`

Overrides the default title at runtime. Equivalent to changing `defaults.title` in config, but only for the current request. Use this when you want to change the site name suffix from a controller.

### `setTitleSeparator($separator)`

Overrides the separator string at runtime. The config default is `' - '`.

### `getTitle()` vs `getTitleSession()`

| Method | Returns |
|---|---|
| `getTitle()` | The combined title (page title + separator + default), or the default title alone if no page title was set |
| `getTitleSession()` | The raw page-specific title set by `setTitle()`, without the default appended. Falls back to `getTitle()` if no title was set. |

`getTitleSession()` is useful when you need the page title without the site name, such as for breadcrumbs or OpenGraph tags that are managed separately.

Sources: [src/SEOTools/SEOMeta.php:435-458](), [tests/SEOTools/SEOMetaTest.php:35-57]()

---

## Description

### `setDescription($description)`

- Encodes the description using `htmlspecialchars($description, ENT_QUOTES, 'UTF-8', false)`. This converts `"`, `'`, `<`, `>`, and `&` to HTML entities but does not double-encode already-encoded strings.
- Passing `false` explicitly suppresses the description tag entirely (useful to disable even the config default).

### `getDescription()`

- Returns `null` if description was explicitly set to `false`.
- Otherwise returns `$this->description`, falling back to `defaults.description` from config.

Sources: [src/SEOTools/SEOMeta.php:260-268](), [src/SEOTools/SEOMeta.php:487-494](), [tests/SEOTools/SEOMetaTest.php:85-107]()

---

## Keywords

### `setKeywords($keywords)`

Replaces the keyword list entirely. Accepts a comma-separated string or an array. Each keyword is passed through `strip_tags()`.

### `addKeyword($keyword)`

Appends to the existing keyword list. Accepts a single string or an array. When an array is passed, the new keywords are prepended (merged before existing ones via `array_merge($keyword, $this->keywords)`).

### `getKeywords()`

Returns the keywords array. Falls back to `defaults.keywords` from config (an empty array by default). Keywords are rendered as a comma-space-joined string in the generated `<meta name="keywords">` tag.

Sources: [src/SEOTools/SEOMeta.php:270-300](), [tests/SEOTools/SEOMetaTest.php:109-137]()

---

## Custom Meta Tags

### `addMeta($meta, $value = null, $name = 'name')`

Adds a custom `<meta>` tag. The `$name` parameter controls which HTML attribute is used as the tag's identifier (typically `name` or `property`).

**Single tag:**
```php
// Produces: <meta name="author" content="John Doe">
SEOMeta::addMeta('author', 'John Doe');

// Produces: <meta property="article:published_time" content="2024-01-01">
SEOMeta::addMeta('article:published_time', '2024-01-01', 'property');
```

**Multiple tags at once (array form):**
```php
// Each key becomes the meta identifier; $name applies to all entries
SEOMeta::addMeta(['author' => 'John Doe', 'theme-color' => '#fff']);
```

Internally, each tag is stored in `$this->metatags` as `[$name, $value]`, keyed by the meta identifier.

### `removeMeta($key)`

Removes a previously registered meta tag by its identifier key using `Arr::forget()`.

Tags with an empty `$value` are silently skipped during `generate()`.

Sources: [src/SEOTools/SEOMeta.php:304-326](), [tests/SEOTools/SEOMetaTest.php:139-156]()

---

## Canonical URL

### `setCanonical($url)`

Sets an explicit canonical URL. This takes precedence over any config-driven behavior.

### `getCanonical()` — fallback logic

When no canonical has been set via `setCanonical()`, the behavior is controlled by the `defaults.canonical` config key:

| Config value | Behavior |
|---|---|
| `false` (default) | No canonical link is rendered |
| `null` or `'full'` | Uses `app('url')->full()` — includes query string |
| `'current'` | Uses `app('url')->current()` — strips query string |
| Any other string | Returns that string verbatim as the canonical URL |

Sources: [src/SEOTools/SEOMeta.php:499-514](), [tests/SEOTools/SEOMetaTest.php:171-213]()

---

## AMP HTML

### `setAmpHtml($url)`

Sets the URL to the AMP version of the current page. Rendered as:

```html
<link rel="amphtml" href="https://example.com/page/amp">
```

`setAmpHtml` is not part of the `MetaTags` contract interface; it is a concrete method on `SEOMeta` only.

Sources: [src/SEOTools/SEOMeta.php:344-350](), [src/SEOTools/SEOMeta.php:521-524](), [tests/SEOTools/SEOMetaTest.php:215-226]()

---

## Pagination Links

### `setPrev($url)` / `setNext($url)`

Set the `<link rel="prev">` and `<link rel="next">` tags used for paginated content. Both are optional and only rendered when set.

```html
<link rel="prev" href="https://example.com/posts?page=1">
<link rel="next" href="https://example.com/posts?page=3">
```

Sources: [src/SEOTools/SEOMeta.php:354-370](), [tests/SEOTools/SEOMetaTest.php:228-252]()

---

## Alternate Languages (hreflang)

Four methods manage the `<link rel="alternate" hreflang="...">` entries, with distinct semantics for add vs. set:

| Method | Behavior |
|---|---|
| `addAlternateLanguage($lang, $url)` | Appends a new entry; duplicates are allowed |
| `addAlternateLanguages(array $languages)` | Merges an array of `['lang' => ..., 'url' => ...]` entries |
| `setAlternateLanguage($lang, $url)` | Removes any existing entry with the same `$lang` code, then appends the new one |
| `setAlternateLanguages(array $languages)` | Replaces the entire list |

The `setAlternateLanguage` form is safe to call multiple times for the same language code — the previous URL is removed before the new one is added.

An entry is only rendered if both `lang` and `url` are non-empty:

```html
<link rel="alternate" hreflang="en" href="https://example.com/en/page">
<link rel="alternate" hreflang="pt-br" href="https://example.com/pt/page">
```

Sources: [src/SEOTools/SEOMeta.php:375-416](), [tests/SEOTools/SEOMetaTest.php:254-335]()

---

## Robots

### `setRobots($robots)`

Sets the `<meta name="robots">` directive. Common values: `'noindex'`, `'nofollow'`, `'noindex, nofollow'`, `'all'`, `'none'`.

### `getRobots()`

Returns the runtime value, falling back to `defaults.robots` from config. If neither is set, returns `null` and no robots tag is emitted.

Sources: [src/SEOTools/SEOMeta.php:425-430](), [src/SEOTools/SEOMeta.php:554-558](), [tests/SEOTools/SEOMetaTest.php:366-381]()

---

## Webmaster Verification Tags

`SEOMeta` has a built-in map of webmaster tool names to their standard meta tag names:

| Config key under `webmaster_tags` | Rendered meta name |
|---|---|
| `google` | `google-site-verification` |
| `bing` | `msvalidate.01` |
| `alexa` | `alexaVerifyID` |
| `pintrest` | `p:domain_verify` |
| `yandex` | `yandex-verification` |
| `norton` | `norton-safeweb-site-verification` |

These are loaded automatically by `loadWebMasterTags()` at the start of `generate()`. Any `webmaster_tags` key not in the built-in map is used verbatim as the meta name (allowing custom entries).

If a value in the config is `null` or empty, that tag is skipped.

Sources: [src/SEOTools/SEOMeta.php:117-124](), [src/SEOTools/SEOMeta.php:599-607]()

---

## `generate($minify = false)`

Renders all configured data as an HTML string intended for placement inside `<head>`. Tags are emitted in a fixed order:

**Diagram: `generate()` output order**

```mermaid
flowchart TD
    G["generate(minify)"]
    G --> T["&lt;title&gt; (if title exists)\noptional class='notranslate'"]
    T --> D["&lt;meta name='description'&gt;\n(if description non-null/non-false)"]
    D --> K["&lt;meta name='keywords'&gt;\n(if keywords non-empty)"]
    K --> M["&lt;meta ...&gt; per addMeta() entry\n(skipped if value empty)"]
    M --> C["&lt;link rel='canonical'&gt;\n(if getCanonical() non-empty)"]
    C --> AM["&lt;link rel='amphtml'&gt;\n(if amphtml set)"]
    AM --> P["&lt;link rel='prev'&gt;\n(if prev set)"]
    P --> N["&lt;link rel='next'&gt;\n(if next set)"]
    N --> L["&lt;link rel='alternate' hreflang=...&gt;\nper alternateLanguages entry"]
    L --> R["&lt;meta name='robots'&gt;\n(if robots non-null)"]
```

When `$minify` is `false` (default), tags are joined with `PHP_EOL`. When `$minify` is `true`, tags are joined with an empty string (no newlines).

**Example output** (from `README.md`):

```html
<title>Home - My Site</title>
<meta name="description" content="This is my page description">
<meta name="keywords" content="key1, key2, key3">
<meta property="article:published_time" content="2015-01-31T20:30:11-02:00">
<link rel="canonical" href="https://example.com/lesson">
<link rel="alternate" hreflang="en" href="https://example.com/en">
<meta name="robots" content="index, follow">
```

In a Blade view, call:

```blade
{!! SEOMeta::generate() !!}
```

Sources: [src/SEOTools/SEOMeta.php:137-211](), [tests/SEOTools/SEOMetaTest.php:27-33]()

---

## `reset()`

Resets all runtime state to `null`/empty, restoring the component to a clean baseline:

| Property reset | Value after reset |
|---|---|
| `$description` | `null` |
| `$title_session` | `null` |
| `$next` | `null` |
| `$prev` | `null` |
| `$canonical` | `null` |
| `$amphtml` | `null` |
| `$metatags` | `[]` |
| `$keywords` | `[]` |
| `$alternateLanguages` | `[]` |
| `$robots` | `null` |

Note that `$title`, `$title_default`, and `$title_separator` are **not** cleared by `reset()`. Config-driven defaults remain active after reset.

Sources: [src/SEOTools/SEOMeta.php:563-575](), [tests/SEOTools/SEOMetaTest.php:337-353]()

---

## Full Method Reference

**Diagram: SEOMeta public API mapped to stored state**

```mermaid
graph LR
    subgraph "Setters"
        ST["setTitle(title, appendDefault)"]
        STD["setTitleDefault(default)"]
        STS["setTitleSeparator(separator)"]
        SD["setDescription(description)"]
        SK["setKeywords(keywords)"]
        AK["addKeyword(keyword)"]
        AM["addMeta(meta, value, name)"]
        RM["removeMeta(key)"]
        SC["setCanonical(url)"]
        SA["setAmpHtml(url)"]
        SP["setPrev(url)"]
        SN["setNext(url)"]
        AAL["addAlternateLanguage(lang, url)"]
        AALS["addAlternateLanguages(langs)"]
        SAL["setAlternateLanguage(lang, url)"]
        SALS["setAlternateLanguages(langs)"]
        SR["setRobots(robots)"]
    end

    subgraph "State"
        TS["title\ntitle_session\ntitle_default\ntitle_separator"]
        DS["description"]
        KS["keywords[]"]
        MS["metatags[]"]
        CS["canonical"]
        AS["amphtml"]
        PS["prev"]
        NS["next"]
        LS["alternateLanguages[]"]
        RS["robots"]
    end

    ST --> TS
    STD --> TS
    STS --> TS
    SD --> DS
    SK --> KS
    AK --> KS
    AM --> MS
    RM --> MS
    SC --> CS
    SA --> AS
    SP --> PS
    SN --> NS
    AAL --> LS
    AALS --> LS
    SAL --> LS
    SALS --> LS
    SR --> RS
```

Sources: [src/SEOTools/SEOMeta.php:1-608](), [src/SEOTools/Contracts/MetaTags.php:49-292]()

**All public methods:**

| Method | Returns | Notes |
|---|---|---|
| `generate($minify = false)` | `string` | Produces full HTML output |
| `setTitle($title, $appendDefault = true)` | `static` | Chainable |
| `setTitleDefault($default)` | `static` | Chainable |
| `setTitleSeparator($separator)` | `static` | Chainable |
| `setDescription($description)` | `static` | Chainable; `false` suppresses tag |
| `setKeywords($keywords)` | `static` | Replaces list; string or array |
| `addKeyword($keyword)` | `static` | Appends; string or array |
| `addMeta($meta, $value, $name)` | `static` | Chainable; array form allowed |
| `removeMeta($key)` | `static` | Chainable |
| `setCanonical($url)` | `static` | Chainable |
| `setAmpHtml($url)` | `static` | Chainable; not in contract |
| `setPrev($url)` | `static` | Chainable |
| `setNext($url)` | `static` | Chainable |
| `addAlternateLanguage($lang, $url)` | `static` | Appends; allows duplicates |
| `addAlternateLanguages(array $languages)` | `static` | Merges |
| `setAlternateLanguage($lang, $url)` | `static` | Replaces for same lang code |
| `setAlternateLanguages(array $languages)` | `static` | Replaces all |
| `setRobots($robots)` | `static` | Chainable |
| `getTitle()` | `string` | Combined title (with default) |
| `getTitleSession()` | `string` | Raw page title only |
| `getTitleSeparator()` | `string` | Separator string |
| `getDefaultTitle()` | `string` | Default/site title |
| `getDescription()` | `string\|null` | `null` if set to `false` |
| `getKeywords()` | `array` | |
| `getMetatags()` | `array` | Raw internal structure |
| `getCanonical()` | `string` | Applies fallback logic |
| `getAmpHtml()` | `string` | |
| `getPrev()` | `string` | |
| `getNext()` | `string` | |
| `getAlternateLanguages()` | `array` | Array of `['lang', 'url']` maps |
| `getRobots()` | `string\|null` | |
| `reset()` | `void` | Clears runtime state only |

Sources: [src/SEOTools/Contracts/MetaTags.php:49-292](), [src/SEOTools/Facades/SEOMeta.php:12-40]()

---

# Page: Open Graph Tags

# Open Graph Tags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/SEOTools/Contracts/OpenGraph.php](src/SEOTools/Contracts/OpenGraph.php)
- [src/SEOTools/Facades/OpenGraph.php](src/SEOTools/Facades/OpenGraph.php)
- [src/SEOTools/OpenGraph.php](src/SEOTools/OpenGraph.php)
- [tests/SEOTools/OpenGraphTest.php](tests/SEOTools/OpenGraphTest.php)
- [tests/SEOTools/TwitterCardsTest.php](tests/SEOTools/TwitterCardsTest.php)

</details>



This page documents the `OpenGraph` component of SEOTools: its API, property model, content-type-specific setters, image handling, and HTML output format. For the unified facade that coordinates OpenGraph alongside other subsystems, see [Unified SEOTools Facade](#3.1). For HTML meta tags (`<meta name="...">`), see [HTML Meta Tags (SEOMeta)](#3.2). For Twitter Cards, see [Twitter Cards](#3.4).

---

## Overview

The `OpenGraph` class generates `<meta property="og:...">` tags for inclusion in the `<head>` of a page. These tags are consumed by social platforms (Facebook, LinkedIn, etc.) during link unfurling.

The component is implemented in [src/SEOTools/OpenGraph.php]() and bound to the container as `seotools.opengraph`. In Laravel it is accessed via the `Artesaos\SEOTools\Facades\OpenGraph` facade. In Lumen, use `app('seotools.opengraph')`.

---

## HTML Declaration Requirement

For Open Graph tags to be recognized correctly, the `og:` namespace must be declared in the `<html>` opening tag. This is **not** done automatically by the package — it must be added manually to your layout:

```html
<html prefix="og: http://ogp.me/ns#">
```

This requirement is documented in the contract at [src/SEOTools/Contracts/OpenGraph.php:44-54]().

---

## Architecture

**Diagram: OpenGraph three-layer architecture**

```mermaid
graph LR
    subgraph "Contract"
        C["Contracts\\OpenGraph\n(interface)"]
    end
    subgraph "Implementation"
        I["SEOTools\\OpenGraph\n(class)"]
    end
    subgraph "Facade"
        F["Facades\\OpenGraph\ngetFacadeAccessor: seotools.opengraph"]
    end
    C -.->|"implemented by"| I
    F -->|"proxies to"| I
```

Sources: [src/SEOTools/Contracts/OpenGraph.php](), [src/SEOTools/OpenGraph.php](), [src/SEOTools/Facades/OpenGraph.php]()

---

## Internal State Model

The `OpenGraph` class holds several distinct arrays. Properties written via `addProperty()` go into `$properties`. Images go into `$images`. Each content-type has its own array.

**Diagram: Internal property arrays and the methods that write to them**

```mermaid
graph TD
    subgraph "OpenGraph instance"
        P["$properties\n(title, description,\ntype, site_name, url, ...)"]
        IMG["$images"]
        ART["$articleProperties"]
        PRF["$profileProperties"]
        BK["$bookProperties"]
        MSO["$musicSongProperties"]
        MAL["$musicAlbumProperties"]
        MPL["$musicPlaylistProperties"]
        MRS["$musicRadioStationProperties"]
        VVM["$videoMovieProperties"]
        VVE["$videoEpisodeProperties"]
        VTV["$videoTVShowProperties"]
        VOT["$videoOtherProperties"]
        VID["$videoProperties"]
        AUD["$audioProperties"]
        PLC["$placeProperties"]
        PRD["$productProperties"]
    end

    addProperty -->|"writes"| P
    setTitle -->|"via addProperty"| P
    setDescription -->|"via addProperty"| P
    setType -->|"via addProperty"| P
    setSiteName -->|"via addProperty"| P
    setUrl -->|"stores in $url,\napplied at generate()"| P

    addImage -->|"appends"| IMG
    addImages -->|"appends"| IMG

    setArticle -->|"writes if type=article"| ART
    setProfile -->|"writes if type=profile"| PRF
    setBook -->|"writes if type=book"| BK
    setMusicSong -->|"writes if type=music.song"| MSO
    setMusicAlbum -->|"writes if type=music.album"| MAL
    setMusicPlaylist -->|"writes if type=music.playlist"| MPL
    setMusicRadioStation -->|"writes if type=music.radio_station"| MRS
    setVideoMovie -->|"writes if type=video.movie"| VVM
    setVideoEpisode -->|"writes if type=video.episode"| VVE
    setVideoTVShow -->|"writes if type=video.tv_show"| VTV
    setVideoOther -->|"writes if type=video.other"| VOT
    addVideo -->|"appends"| VID
    addAudio -->|"appends"| AUD
    setPlace -->|"writes if type=place"| PLC
    setProduct -->|"writes if type=product"| PRD
```

Sources: [src/SEOTools/OpenGraph.php:40-153]()

---

## Core Properties

These methods write into `$properties` and apply the `og:` prefix when rendered.

| Method | Property key rendered | Notes |
|---|---|---|
| `setTitle($title)` | `og:title` | Delegates to `addProperty('title', ...)` |
| `setDescription($description)` | `og:description` | Applies `htmlspecialchars(ENT_QUOTES)` before storing |
| `setType($type)` | `og:type` | **Must be called before type-specific setters** |
| `setSiteName($name)` | `og:site_name` | Delegates to `addProperty('site_name', ...)` |
| `setUrl($url)` | `og:url` | Stores in `$this->url`; merged into output at `generate()` time via `setupDefaults()` |
| `addProperty($key, $value)` | `og:{$key}` | General-purpose setter; value can be a string or array |
| `removeProperty($key)` | — | Removes from `$properties` using `Arr::forget` |

All setters return `$this`, enabling method chaining.

Sources: [src/SEOTools/OpenGraph.php:806-843](), [src/SEOTools/Contracts/OpenGraph.php:78-149]()

---

## Image Properties

The `addImage` method has two call signatures:

```php
// Signature 1: source URL + attributes array
OpenGraph::addImage('https://example.com/photo.jpg', [
    'width'  => 1200,
    'height' => 630,
    'alt'    => 'A descriptive caption',
]);

// Signature 2: single associative array
OpenGraph::addImage([
    'url'  => 'https://example.com/photo.jpg',
    'size' => 300,
]);

// addImages: push a flat list of URLs
OpenGraph::addImages(['https://example.com/a.jpg', 'https://example.com/b.jpg']);
```

Valid attribute keys for `addImage`: `url`, `secure_url`, `type`, `width`, `height`, `alt`.

Invalid keys are silently dropped by `cleanProperties()` [src/SEOTools/OpenGraph.php:719-730]().

**Output example:**

```html
<meta property="og:image" content="https://example.com/photo.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="A descriptive caption">
```

Sources: [src/SEOTools/OpenGraph.php:770-801]()

---

## Content-Type Specific Setters

These methods only write to their respective property arrays when `og:type` has already been set to the matching value. If `setType()` has not been called first with the correct type string, the method call is silently ignored.

This guard is enforced in `setProperties()` [src/SEOTools/OpenGraph.php:742-755]().

**Diagram: Type-to-setter mapping and prerequisite**

```mermaid
flowchart TD
    ST["setType('article')"]
    SA["setArticle(attributes)"]
    CHECK{{"$properties['type']\n== 'article'?"}}
    WRITE["writes to $articleProperties"]
    SKIP["no-op"]

    ST --> P["$properties['type'] = 'article'"]
    SA --> CHECK
    CHECK -->|"yes"| WRITE
    CHECK -->|"no"| SKIP
```

Sources: [src/SEOTools/OpenGraph.php:742-755]()

### Content Type Reference

| Method | Required `og:type` | Valid property keys |
|---|---|---|
| `setArticle($attrs)` | `article` | `published_time`, `modified_time`, `expiration_time`, `author`, `section`, `tag` |
| `setProfile($attrs)` | `profile` | `first_name`, `last_name`, `username`, `gender` |
| `setBook($attrs)` | `book` | `author`, `isbn`, `release_date`, `tag` |
| `setMusicSong($attrs)` | `music.song` | `duration`, `album`, `album:disc`, `album:track`, `musician` |
| `setMusicAlbum($attrs)` | `music.album` | `song`, `song:disc`, `song:track`, `musician`, `release_date` |
| `setMusicPlaylist($attrs)` | `music.playlist` | `song`, `song:disc`, `song:track`, `creator` |
| `setMusicRadioStation($attrs)` | `music.radio_station` | `creator` |
| `setVideoMovie($attrs)` | `video.movie` | `actor`, `actor:role`, `director`, `writer`, `duration`, `release_date`, `tag` |
| `setVideoEpisode($attrs)` | `video.episode` | `actor`, `actor:role`, `director`, `writer`, `duration`, `release_date`, `tag`, `series` |
| `setVideoTVShow($attrs)` | `video.tv_show` | `actor`, `actor:role`, `director`, `writer`, `duration`, `release_date`, `tag` |
| `setVideoOther($attrs)` | `video.other` | `actor`, `actor:role`, `director`, `writer`, `duration`, `release_date`, `tag` |
| `setPlace($attrs)` | `place` | `location:latitude`, `location:longitude` |
| `setProduct($attrs)` | `product` | `brand`, `availability`, `condition`, `price:amount`, `price:currency`, and many optional fields |

Sources: [src/SEOTools/OpenGraph.php:337-709](), [src/SEOTools/Contracts/OpenGraph.php:160-278]()

---

## Media Properties: `addVideo` and `addAudio`

Unlike content-type setters, `addVideo` and `addAudio` do **not** require a specific `og:type`. They append to `$videoProperties` and `$audioProperties` respectively.

**`addVideo($source, $attributes)`** — valid attribute keys: `url`, `secure_url`, `type`, `width`, `height`

**`addAudio($source, $attributes)`** — valid attribute keys: `url`, `secure_url`, `type`

```php
OpenGraph::addVideo('https://example.com/movie.mp4', [
    'secure_url' => 'https://example.com/movie.mp4',
    'type'       => 'video/mp4',
    'width'      => 1280,
    'height'     => 720,
]);

OpenGraph::addAudio('https://example.com/sound.mp3', [
    'secure_url' => 'https://example.com/sound.mp3',
    'type'       => 'audio/mpeg',
]);
```

Sources: [src/SEOTools/OpenGraph.php:588-623]()

---

## Generating Output

Calling `generate()` renders all stored properties to HTML meta tags. Pass `true` to minify (strip newlines).

```php
// In a Blade view:
{!! OpenGraph::generate() !!}
{!! OpenGraph::generate(true) !!}  // minified
```

**Diagram: generate() execution pipeline**

```mermaid
sequenceDiagram
    participant "caller" as "Blade view"
    participant "generate()" as "OpenGraph::generate()"
    participant "setupDefaults()" as "setupDefaults()"
    participant "eachProperties()" as "eachProperties()"
    participant "makeTag()" as "makeTag()"

    "caller"->>"generate()": "generate($minify)"
    "generate()">>"setupDefaults()": "merge config defaults into $properties / $images"
    "setupDefaults()">>"generate()": "return"
    "generate()">>"eachProperties()": "eachProperties($this->properties)"
    "eachProperties()">>"makeTag()": "per scalar value"
    "makeTag()">>"eachProperties()": "<meta property=\"og:KEY\" content=\"VALUE\">"
    "generate()">>"eachProperties()": "eachProperties($images, 'image', true)"
    "generate()">>"eachProperties()": "eachProperties($articleProperties, 'article', false)"
    "generate()">>"eachProperties()": "... remaining property arrays"
    "generate()">>"caller": "full HTML string"
```

Sources: [src/SEOTools/OpenGraph.php:170-203]()

### Tag format

Each scalar property is rendered by `makeTag()` [src/SEOTools/OpenGraph.php:264-273]():

```html
<meta property="og:title" content="My Page Title">
<meta property="og:description" content="A description">
<meta property="og:url" content="https://example.com/page">
<meta property="og:type" content="article">
<meta property="article:published_time" content="2024-01-01T00:00:00Z">
<meta property="og:image" content="https://example.com/img.jpg">
<meta property="og:image:width" content="1200">
```

Note: content-type properties (e.g. `article:*`) are rendered **without** the `og:` prefix. This is controlled by the `$ogPrefix` boolean in `eachProperties()` [src/SEOTools/OpenGraph.php:215-253]().

---

## Value Sanitization

All tag values pass through `cleanTagValue()` [src/SEOTools/OpenGraph.php:282-294]() before being written into `content="..."`:

1. Strips the literal substrings `http-equiv=` and `url=` (XSS mitigation).
2. Applies `htmlspecialchars($value, ENT_QUOTES)` to escape `"`, `'`, `<`, `>`, `&`.
3. Applies `strip_tags()` to remove any remaining HTML markup.

`setDescription()` additionally applies `htmlspecialchars` at write time [src/SEOTools/OpenGraph.php:824](), so descriptions are double-encoded-safe.

---

## Configuration Defaults

Default values come from the `opengraph.defaults` section of `seotools.php`. `setupDefaults()` applies them at `generate()` time only for properties not already explicitly set.

| Config key | Merged into | Behavior |
|---|---|---|
| `defaults.title` | `$properties['title']` | Only if `title` not already set |
| `defaults.description` | `$properties['description']` | Only if `description` not already set |
| `defaults.type` | `$properties['type']` | Only if `type` not already set |
| `defaults.site_name` | `$properties['site_name']` | Only if `site_name` not already set |
| `defaults.url = null` | `$properties['url']` | Resolves to current URL via `app('url')->current()` |
| `defaults.url = false` | — | URL tag is omitted entirely |
| `defaults.url = 'string'` | `$properties['url']` | Only if `url` not already set |
| `defaults.images` | `$images` | Only if `$images` is empty |

Sources: [src/SEOTools/OpenGraph.php:301-322]()

---

## Method Chaining

All mutator methods return `$this`, enabling fluent chains:

```php
OpenGraph::setType('article')
    ->setTitle('My Article')
    ->setDescription('Article description')
    ->setUrl('https://example.com/article/1')
    ->setSiteName('My Site')
    ->addImage('https://example.com/cover.jpg', ['width' => 1200, 'height' => 630])
    ->setArticle([
        'published_time' => '2024-01-01T00:00:00Z',
        'author'         => 'https://example.com/author/1',
        'section'        => 'Technology',
    ]);
```

Sources: [src/SEOTools/OpenGraph.php:327-332](), [src/SEOTools/Facades/OpenGraph.php]()

---

## Accessing via SEOTools Facade

When using the unified `SEOTools` facade, call `SEOTools::opengraph()` to obtain the `OpenGraph` instance and invoke any method on it:

```php
SEOTools::opengraph()->setUrl('https://example.com/page');
SEOTools::opengraph()->addProperty('type', 'website');
```

`SEOTools::setTitle()` and `SEOTools::setDescription()` propagate to `OpenGraph` automatically. For details, see [Unified SEOTools Facade](#3.1).

---

# Page: Twitter Cards

# Twitter Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/SEOTools/Contracts/TwitterCards.php](src/SEOTools/Contracts/TwitterCards.php)
- [src/SEOTools/Facades/TwitterCard.php](src/SEOTools/Facades/TwitterCard.php)
- [src/SEOTools/TwitterCards.php](src/SEOTools/TwitterCards.php)
- [tests/SEOTools/OpenGraphTest.php](tests/SEOTools/OpenGraphTest.php)
- [tests/SEOTools/TwitterCardsTest.php](tests/SEOTools/TwitterCardsTest.php)

</details>



This page documents the `TwitterCards` subsystem: its contract, concrete implementation, facade, configuration defaults, all public methods, the `twitter:` tag prefix, value sanitization behavior, and `generate()` output format.

For the unified facade that delegates to `TwitterCards` alongside other subsystems simultaneously, see [Unified SEOTools Facade](#3.1). For Open Graph tags (a separate but related social-sharing mechanism), see [Open Graph Tags](#3.3).

---

## Overview

The `TwitterCards` component generates `<meta name="twitter:*">` tags that Twitter reads when a URL is shared. It follows the same three-layer pattern used by every subsystem in this package.

**Three-layer structure diagram:**

```mermaid
graph LR
    C["Contracts\\TwitterCards\n(interface)"] -.->|"implemented by"| I["SEOTools\\TwitterCards\n(src/SEOTools/TwitterCards.php)"]
    I -->|"resolved via"| F["Facades\\TwitterCard\n(src/SEOTools/Facades/TwitterCard.php)"]
    SP["SEOToolsServiceProvider"] -->|"binds as singleton\n'seotools.twitter'"| I
    F -->|"getFacadeAccessor()\n→ 'seotools.twitter'"| SP
```

Sources: [src/SEOTools/TwitterCards.php:1-12](), [src/SEOTools/Contracts/TwitterCards.php:1-45](), [src/SEOTools/Facades/TwitterCard.php:1-32]()

---

## Configuration Defaults

The service container injects the `seotools.twitter.defaults` config array into `TwitterCards::__construct()`. Any key-value pairs in that array are pre-loaded into `$this->values` before any controller code runs.

| Config key | Default value | Resulting tag |
|---|---|---|
| `twitter.defaults.card` | *(empty)* | `twitter:card` |
| `twitter.defaults.site` | *(empty)* | `twitter:site` |

Additional entries can be added to `seotools.php` under `twitter.defaults` to emit arbitrary `twitter:*` tags automatically on every page.

Sources: [src/SEOTools/TwitterCards.php:37-40]()

---

## Internal State

The `TwitterCards` class maintains three internal arrays:

| Property | Type | Purpose |
|---|---|---|
| `$prefix` | `string` | Fixed value `'twitter:'`, prepended to every tag name |
| `$values` | `array` | Key-value pairs for all non-image properties |
| `$images` | `array` | Image URLs added via deprecated `addImage()`/`setImages()` |

Sources: [src/SEOTools/TwitterCards.php:17-28]()

---

## Public API

### Method Summary

```mermaid
graph TD
    subgraph "Concrete: TwitterCards (src/SEOTools/TwitterCards.php)"
        setType["setType(type)\n→ values['card'] = type"]
        setTitle["setTitle(title)\n→ values['title'] = title"]
        setSite["setSite(site)\n→ values['site'] = site"]
        setDescription["setDescription(description)\n→ values['description'] = htmlspecialchars(...)"]
        setUrl["setUrl(url)\n→ values['url'] = url"]
        setImage["setImage(image)\n→ values['image'] = image (preferred)"]
        addValue["addValue(key, value)\n→ values[key] = value (generic)"]
        addImage["addImage(image)\n→ images[] = image (deprecated)"]
        setImages["setImages(images)\n→ resets images[], calls addImage (deprecated)"]
        generate["generate(minify=false)\n→ renders all values to HTML string"]
    end
```

Sources: [src/SEOTools/TwitterCards.php:117-198](), [src/SEOTools/Contracts/TwitterCards.php:59-122]()

---

### Method Reference

| Method | Stores into | Tag produced | Notes |
|---|---|---|---|
| `setType($type)` | `values['card']` | `twitter:card` | Maps to the `card` property, not `type` |
| `setTitle($title)` | `values['title']` | `twitter:title` | |
| `setSite($site)` | `values['site']` | `twitter:site` | Use `@handle` format for Twitter handles |
| `setDescription($desc)` | `values['description']` | `twitter:description` | Pre-encodes with `htmlspecialchars` before storage |
| `setUrl($url)` | `values['url']` | `twitter:url` | |
| `setImage($image)` | `values['image']` | `twitter:image` | Preferred method; stores as a normal value |
| `addValue($key, $value)` | `values[$key]` | `twitter:{$key}` | Generic escape hatch for any `twitter:*` tag |
| `addImage($image)` | `images[]` | `twitter:images{n}` | **Deprecated.** Produces indexed tag names |
| `setImages($images)` | `images[]` (reset) | `twitter:images{n}` | **Deprecated.** Resets then calls `addImage()` |

Sources: [src/SEOTools/TwitterCards.php:117-198](), [src/SEOTools/Contracts/TwitterCards.php:59-122]()

---

### Method Chaining

All setter methods return `static`, so calls can be chained:

```php
TwitterCard::setType('summary_large_image')
    ->setTitle('Article Title')
    ->setDescription('Short description here')
    ->setSite('@twitterhandle')
    ->setUrl('https://example.com/article')
    ->setImage('https://example.com/image.jpg');
```

Sources: [README.md:636-646]()

---

## Value Sanitization — `cleanTagValue()`

Every value emitted into a `content="..."` attribute passes through `cleanTagValue()` in [src/SEOTools/TwitterCards.php:100-112](). The steps applied in order are:

1. **Strip injection strings** — removes literal `http-equiv=` and `url=` substrings to prevent header injection.
2. **HTML-encode** — runs `htmlspecialchars($value, ENT_QUOTES, null, false)`, escaping `"`, `'`, `<`, `>`, `&`. The fourth argument `false` prevents double-encoding.
3. **Strip tags** — removes any remaining HTML tags.

`setDescription()` additionally applies `htmlspecialchars` at storage time (before `cleanTagValue()` runs), so description values are encoded twice-safely.

**Sanitization behavior diagram:**

```mermaid
flowchart LR
    input["raw value"] --> step1["str_replace\nremoves 'http-equiv=' and 'url='"]
    step1 --> step2["htmlspecialchars\nENT_QUOTES, no double-encode"]
    step2 --> step3["strip_tags"]
    step3 --> attr["content=\"...\" attribute"]
```

Sources: [src/SEOTools/TwitterCards.php:100-112](), [src/SEOTools/TwitterCards.php:152-154](), [tests/SEOTools/TwitterCardsTest.php:63-71]()

---

## `generate()` — Output Format

Calling `generate($minify = false)` flushes both `$values` and `$images` into the internal `$html` array via `eachValue()`, then joins the result.

- `generate()` — tags joined with `PHP_EOL`
- `generate(true)` — tags joined with `''` (no whitespace)

**`eachValue()` traversal rules** [src/SEOTools/TwitterCards.php:61-74]():

| Value type | Behavior |
|---|---|
| Scalar, string key | Emits `<meta name="twitter:{key}" content="{value}">` |
| Scalar, numeric key | Emits `<meta name="twitter:{prefix}{index}" content="{value}">` |
| Array | Recurses, using the array key as a sub-prefix |

**Tag format for all values:**

```html
<meta name="twitter:{key}" content="{cleanTagValue(value)}">
```

The `prefix` property is prepended inside `makeTag()` at [src/SEOTools/TwitterCards.php:84-91]().

**Sample output** (matching the README example):

```html
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="Title">
<meta name="twitter:site" content="@LuizVinicius73">
```

Sources: [src/SEOTools/TwitterCards.php:45-51](), [src/SEOTools/TwitterCards.php:61-91](), [README.md:510-512]()

---

## Deprecated Image Methods

`addImage()` and `setImages()` push URLs into the separate `$images` array. During `generate()`, this array is rendered with numeric-suffix tag names such as `twitter:images0`, `twitter:images1`, etc. This format does not match the official Twitter Cards specification for `twitter:image`.

**Prefer `setImage($url)`**, which stores the URL as `values['image']` and produces the correct `twitter:image` tag.

| Method | Tag produced | Status |
|---|---|---|
| `setImage('url.jpg')` | `twitter:image` | Current |
| `addImage('url.jpg')` | `twitter:images0` | **Deprecated** |
| `setImages(['a.jpg','b.jpg'])` | `twitter:images0`, `twitter:images1` | **Deprecated** |

Sources: [src/SEOTools/TwitterCards.php:163-197](), [tests/SEOTools/TwitterCardsTest.php:83-100]()

---

## Accessing the Component

### Via Facade (Laravel)

```php
use Artesaos\SEOTools\Facades\TwitterCard;

TwitterCard::setTitle('Page Title');
TwitterCard::generate();
```

### Via `SEOTools` Aggregator

```php
use Artesaos\SEOTools\Facades\SEOTools;

SEOTools::twitter()->setSite('@handle');
```

### Via Service Container (Lumen or direct)

```php
$twitter = app('seotools.twitter');
$twitter->setTitle('Page Title');
```

Sources: [src/SEOTools/Facades/TwitterCard.php:28-31](), [README.md:162-165](), [README.md:229]()

---

## Rendering in a Blade View

```html
<head>
    {!! TwitterCard::generate() !!}
</head>
```

Or via the unified `SEO` facade, which includes all subsystems in one call:

```html
<head>
    {!! SEO::generate() !!}
</head>
```

Sources: [README.md:462-484]()

---

# Page: JSON-LD Structured Data

# JSON-LD Structured Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/SEOTools/Contracts/JsonLd.php](src/SEOTools/Contracts/JsonLd.php)
- [src/SEOTools/Facades/JsonLd.php](src/SEOTools/Facades/JsonLd.php)
- [src/SEOTools/Facades/JsonLdMulti.php](src/SEOTools/Facades/JsonLdMulti.php)
- [src/SEOTools/JsonLd.php](src/SEOTools/JsonLd.php)
- [tests/SEOTools/JsonLdMultiTest.php](tests/SEOTools/JsonLdMultiTest.php)
- [tests/SEOTools/JsonLdTest.php](tests/SEOTools/JsonLdTest.php)

</details>



This page covers the `JsonLd` and `JsonLdMulti` implementations: their method APIs, how properties map to JSON-LD output, URL resolution behavior, image handling, and the multi-block management pattern in `JsonLdMulti`. For the contracts and facade bindings these classes participate in, see [Architecture & Internals](#5). For how the unified `SEOTools` facade delegates to these components, see [Unified SEOTools Facade](#3.1).

---

## Overview

The package provides two classes for JSON-LD output:

| Class | Binding key | Facade | Purpose |
|---|---|---|---|
| `Artesaos\SEOTools\JsonLd` | `seotools.json-ld` | `Facades\JsonLd` | Single `<script type="application/ld+json">` block |
| `Artesaos\SEOTools\JsonLdMulti` | `seotools.json-ld-multi` | `Facades\JsonLdMulti` | Multiple `<script>` blocks on the same page |

Both classes share the same property-setting API. `JsonLdMulti` adds three methods — `newJsonLd()`, `isEmpty()`, and `select()` — to manage a list of `JsonLd` instances internally.

Both are initialized from the `json-ld.defaults` section of `seotools.php`. See [Configuration Reference](#2.3) for the full list of config keys.

Sources: [src/SEOTools/JsonLd.php:1-30](), [src/SEOTools/Facades/JsonLd.php:1-32](), [src/SEOTools/Facades/JsonLdMulti.php:1-34]()

---

## Class and Contract Diagram

**Diagram: JsonLd subsystem — classes, contracts, and facades**

```mermaid
graph LR
    subgraph "Contracts"
        CJL["Contracts\\JsonLd"]
        CJLM["Contracts\\JsonLdMulti"]
    end

    subgraph "Implementations (src/SEOTools/)"
        IJL["JsonLd\n─────────────\nsetType()\nsetTitle()\nsetDescription()\nsetUrl() / setSite()\nsetImage() / setImages()\naddImage()\naddValue() / addValues()\nisEmpty()\ngenerate()\nconvertToArray()"]
        IJLM["JsonLdMulti\n─────────────\nnewJsonLd()\nselect()\nisEmpty()\n...delegates all other\nmethods to current JsonLd"]
    end

    subgraph "Facades (Facades/)"
        FJL["Facades\\JsonLd\ngetFacadeAccessor()\n→ seotools.json-ld"]
        FJLM["Facades\\JsonLdMulti\ngetFacadeAccessor()\n→ seotools.json-ld-multi"]
    end

    CJL -.->|"implemented by"| IJL
    CJLM -.->|"implemented by"| IJLM
    IJLM -->|"holds array of"| IJL
    FJL -->|"proxies to"| IJL
    FJLM -->|"proxies to"| IJLM
```

Sources: [src/SEOTools/JsonLd.php:1-263](), [src/SEOTools/Contracts/JsonLd.php:49-135](), [src/SEOTools/Facades/JsonLd.php:23-32](), [src/SEOTools/Facades/JsonLdMulti.php:25-34]()

---

## JsonLd — Single Block

### Constructor and Defaults

`JsonLd::__construct(array $defaults = [])` processes five recognized keys from the defaults array before storing the remainder in `$this->values`:

| Key in `$defaults` | Handled by |
|---|---|
| `title` | `setTitle()` |
| `description` | `setDescription()` |
| `type` | `setType()` |
| `url` | `setUrl()` |
| `images` | `setImages()` |

Any keys not in that list are passed through directly to `$this->values`, allowing arbitrary Schema.org properties to be set from configuration.

Sources: [src/SEOTools/JsonLd.php:42-70]()

---

### Property Setters

**Diagram: Method names → internal properties → JSON-LD output keys**

```mermaid
flowchart LR
    subgraph "PHP Methods"
        ST["setType(type)"]
        STI["setTitle(title)"]
        SD["setDescription(description)"]
        SU["setUrl(url)"]
        SS["setSite(site)"]
        SI["setImage(image)"]
        SIS["setImages(images)"]
        AI["addImage(image)"]
        AV["addValue(key, value)"]
        AVS["addValues(values)"]
    end

    subgraph "Internal Fields (JsonLd)"
        FT["$type"]
        FTI["$title"]
        FD["$description"]
        FU["$url"]
        FI["$images"]
        FV["$values (array)"]
    end

    subgraph "JSON-LD Output Keys"
        OC["@context = https://schema.org"]
        OT["@type"]
        ON["name"]
        OD["description"]
        OU["url"]
        OI["image"]
        OX["...arbitrary keys"]
    end

    ST --> FT --> OT
    STI --> FTI --> ON
    SD --> FD --> OD
    SU --> FU --> OU
    SS --> FU
    SI --> FI --> OI
    SIS --> FI
    AI --> FI
    AV --> FV --> OX
    AVS --> FV
```

Sources: [src/SEOTools/JsonLd.php:103-156](), [src/SEOTools/JsonLd.php:160-262]()

---

### setTitle()

Maps to the JSON-LD `name` property, not `title`. This follows the Schema.org convention where the human-readable name of a thing is `name`.

```
setTitle('My Article')  →  "name": "My Article"
```

Sources: [src/SEOTools/JsonLd.php:193-199](), [src/SEOTools/JsonLd.php:111-113]()

---

### setUrl() and setSite()

Both methods write to the same internal `$url` field. `setSite()` is an alias for `setUrl()`.

The `$url` field accepts three categories of value, and the behavior at render time differs:

| Value passed | Rendered `url` in JSON-LD |
|---|---|
| `false` (default) | Field **omitted** from output entirely |
| `null` or `'full'` | `app('url')->full()` — full URL with query string |
| `'current'` | `app('url')->current()` — URL without query string |
| Any other string | Used literally as the URL value |

Sources: [src/SEOTools/JsonLd.php:119-126](), [src/SEOTools/JsonLd.php:204-228]()

---

### Image Handling

Three methods manage the `$images` array:

| Method | Behavior |
|---|---|
| `setImage($image)` | Replaces `$images` with `[$image]` — always a single-element array |
| `setImages($images)` | Clears `$images`, then calls `addImage($images)` |
| `addImage($image)` | If string: appends one URL. If array: merges all URLs into `$images` |

At render time, the output depends on the count of the `$images` array:

- **One image**: emits a scalar string — `"image": "https://example.com/img.jpg"`
- **Multiple images**: emits an array — `"image": ["https://...", "https://..."]`

Sources: [src/SEOTools/JsonLd.php:129-131](), [src/SEOTools/JsonLd.php:232-262]()

---

### addValue() and addValues()

`addValue($key, $value)` stores an arbitrary Schema.org property in `$this->values`. The value can be a string or an array. These values are merged into the final JSON output after the standard fields (`@type`, `name`, `description`, `url`, `image`).

`addValues(array $values)` is a convenience wrapper that calls `addValue()` in a loop.

Example — adding an `author` property with a nested object:

```
addValue('author', ['@type' => 'Organization', 'name' => 'Acme'])
```

Output:
```json
{"@context":"https://schema.org","@type":"Article","name":"...","author":{"@type":"Organization","name":"Acme"}}
```

Sources: [src/SEOTools/JsonLd.php:161-178](), [tests/SEOTools/JsonLdTest.php:114-135]()

---

### Nesting JsonLd Objects Inside addValue()

A `JsonLd` instance can itself be passed as the value to `addValue()`. The private `convertSelfObjectInArray()` method recursively detects any `JsonLd` instances in the `$values` array (including inside nested arrays) and calls `convertToArray()` on them.

This lets you describe nested Schema.org entities without manually constructing the `@type`/property structure:

```
addValue('author', new JsonLd(['type' => 'Organization', 'name' => 'Acme']))
```

The nested `JsonLd` object's `@context` is **not** included in its `convertToArray()` output; `@context` only appears at the top-level block generated by `generate()`.

Sources: [src/SEOTools/JsonLd.php:140-156](), [tests/SEOTools/JsonLdTest.php:137-161]()

---

### isEmpty()

Returns `true` only when all of `$values`, `$type`, `$title`, `$description`, `$url`, and `$images` are empty. The default value of `$url` is `false`, which PHP considers falsy, so an unset URL does not prevent `isEmpty()` from returning `true`.

Sources: [src/SEOTools/JsonLd.php:75-83]()

---

### generate()

`generate($minify = false)` returns a complete `<script>` tag. The `$minify` parameter is accepted by the signature for interface compatibility but does not alter the output — `json_encode` always produces compact JSON.

**Output format:**

```html
<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebPage","name":"...","description":"..."}</script>
```

The JSON is encoded with `JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES`, so Unicode characters and forward slashes in URLs are not escaped.

The `@context` key is always `'https://schema.org'` and is always the first key in the output object.

Sources: [src/SEOTools/JsonLd.php:88-98]()

---

## JsonLdMulti — Multiple Blocks

`JsonLdMulti` manages an ordered list of `JsonLd` instances and tracks a "current" index (cursor). All property-setting methods (`setTitle`, `setType`, `addValue`, etc.) delegate to the `JsonLd` instance at the current cursor position.

### State Model

**Diagram: JsonLdMulti internal state and cursor management**

```mermaid
stateDiagram-v2
    [*] --> "Single block (index 0)\ncursor = 0": "constructor initializes\none JsonLd from defaults"
    "Single block (index 0)\ncursor = 0" --> "Two blocks\ncursor = 1": "newJsonLd()"
    "Two blocks\ncursor = 1" --> "Two blocks\ncursor = 0": "select(0)"
    "Two blocks\ncursor = 0" --> "Two blocks\ncursor = 1": "select(1)"
    "Two blocks\ncursor = 1" --> "Three blocks\ncursor = 2": "newJsonLd()"
```

Sources: [tests/SEOTools/JsonLdMultiTest.php:159-166](), [tests/SEOTools/JsonLdMultiTest.php:182-190]()

---

### JsonLdMulti-Specific Methods

| Method | Behavior |
|---|---|
| `newJsonLd()` | Creates a new `JsonLd` (initialized with the same defaults), appends it to the internal list, moves cursor to its index. Returns `$this` for chaining. |
| `select(int $index)` | Moves cursor to the specified zero-based index. Subsequent setter calls target that block. Returns `$this`. |
| `isEmpty()` | Delegates to `isEmpty()` on the `JsonLd` at the current cursor index. |

### generate()

`JsonLdMulti::generate()` iterates all stored `JsonLd` instances and concatenates their individual `generate()` outputs. The result is one `<script>` tag per block.

**Example with two blocks:**

```html
<script type="application/ld+json">{"@context":"https://schema.org","@type":"Article","name":"Post Title"}</script>
<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebPage","name":"Post Title"}</script>
```

Sources: [tests/SEOTools/JsonLdMultiTest.php:158-166]()

---

### Typical Multi-Block Pattern

The standard usage pattern — check `isEmpty()` before creating an additional block — prevents adding redundant empty blocks:

```
// In controller:
JsonLdMulti::setTitle($post->title);
JsonLdMulti::setType('Article');

if (!JsonLdMulti::isEmpty()) {
    JsonLdMulti::newJsonLd();
    JsonLdMulti::setType('WebPage');
    JsonLdMulti::setTitle('Page - ' . $post->title);
}
```

Sources: [README.md:270-274](), [tests/SEOTools/JsonLdMultiTest.php:169-176]()

---

## Output and JSON Encoding Details

**Diagram: generate() data flow through JsonLd**

```mermaid
flowchart TD
    subgraph "generate() method"
        G1["prepend @context = https://schema.org"]
        G2["call convertToArray()"]
        G3["array_merge(@context array + convertToArray result)"]
        G4["json_encode with JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES"]
        G5["wrap in script tag"]
    end

    subgraph "convertToArray() method"
        CA1["if type not empty → @type"]
        CA2["if title not empty → name"]
        CA3["if description not empty → description"]
        CA4["url resolution logic → url (or omit)"]
        CA5["if images not empty → image (scalar or array)"]
        CA6["array_merge with $values"]
        CA7["convertSelfObjectInArray() - recurse into nested JsonLd objects"]
    end

    G2 --> CA1 --> CA2 --> CA3 --> CA4 --> CA5 --> CA6 --> CA7
    CA7 --> G3 --> G4 --> G5
```

Sources: [src/SEOTools/JsonLd.php:88-156]()

---

## Accessing the Services

In **Laravel**, use facades or dependency injection:

```
// Facade
JsonLd::setTitle('Homepage');
JsonLdMulti::newJsonLd();

// Via SEOTools aggregator
SEOTools::jsonLd()->setType('Article');
```

In **Lumen** (facades are not supported):

```
$jsonLd     = app('seotools.json-ld');
$jsonLdMulti = app('seotools.json-ld-multi');
```

In a **Blade view**, call `generate()` inside `<head>`:

```html
{!! JsonLd::generate() !!}
{{-- OR --}}
{!! JsonLdMulti::generate() !!}
{{-- OR via unified facade --}}
{!! SEO::generate() !!}
```

Sources: [README.md:158-171](), [README.md:462-484]()

---

## Full API Reference

### JsonLd

| Method | Returns | Description |
|---|---|---|
| `setType(string $type)` | `$this` | Sets the Schema.org `@type` |
| `setTitle(string $title)` | `$this` | Sets `name` in output |
| `setDescription(string $description)` | `$this` | Sets `description` in output |
| `setUrl(string\|null\|bool $url)` | `$this` | Sets URL; `false` omits field; `null`/`'full'` uses full URL; `'current'` uses current URL |
| `setSite(string $site)` | `$this` | Alias for `setUrl()` |
| `setImage(string $image)` | `$this` | Replaces images with single entry |
| `setImages(string\|array $images)` | `$this` | Replaces all images |
| `addImage(string\|array $image)` | `$this` | Appends one or more image URLs |
| `addValue(string $key, string\|array $value)` | `$this` | Adds arbitrary Schema.org property; value may be a `JsonLd` instance |
| `addValues(array $values)` | `$this` | Adds multiple properties at once |
| `isEmpty()` | `bool` | Returns `true` if all properties are unset |
| `generate(bool $minify = false)` | `string` | Returns the complete `<script>` tag |

### JsonLdMulti (additional methods)

| Method | Returns | Description |
|---|---|---|
| `newJsonLd()` | `$this` | Creates a new block, moves cursor to it |
| `select(int $index)` | `$this` | Moves cursor to the given zero-based index |
| `isEmpty()` | `bool` | Checks `isEmpty()` on the block at the current cursor |
| `generate()` | `string` | Concatenates `generate()` output of all blocks |

Sources: [src/SEOTools/Contracts/JsonLd.php:49-135](), [src/SEOTools/Facades/JsonLdMulti.php:11-24](), [src/SEOTools/JsonLd.php:160-262]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/SEOTools/Integrations/Inertia.php](src/SEOTools/Integrations/Inertia.php)
- [src/SEOTools/SEOTools.php](src/SEOTools/SEOTools.php)
- [src/resources/config/seotools.php](src/resources/config/seotools.php)

</details>



This page covers three features that go beyond basic SEO tag generation: the Inertia.js adapter for SPA compatibility, the `SEOTools` trait and `SEOFriendly` interface for cleaner controller and model integration, and the `Macroable` trait for extending the `SEOTools` class with custom methods.

For documentation on the five core subsystems (meta tags, Open Graph, Twitter Cards, JSON-LD), see the Usage Guide [3](). For the underlying contracts, facades, and service provider wiring, see Architecture & Internals [5]().

---

## Inertia.js Integration

By default, `SEOTools::generate()` produces standard HTML tags. When using Inertia.js for SPA-style navigation, the browser does not perform full page reloads, so standard `<head>` tags are not re-evaluated. Inertia requires head elements to carry an `inertia` attribute so it can manage them during client-side transitions.

### How It Works

The `Inertia` class at [src/SEOTools/Integrations/Inertia.php]() provides a single method, `convertHeadToInertiaStyle`, which post-processes the generated HTML string. It applies a regex replacement that prepends the string `inertia` to the opening tag of every `<meta>`, `<script>`, `<title>`, and `<link>` element.

[src/SEOTools/Integrations/Inertia.php:9-15]()

The pattern used is `/<(meta|script|title|link)/`, replaced with `<$1 inertia`. This means every relevant tag in the output gains an `inertia` attribute, which Inertia.js uses to track and swap head elements during navigation.

This post-processing runs inside `SEOTools::generate()` [src/SEOTools/SEOTools.php:127-144](). After all subsystem HTML is concatenated, the method checks `config('seotools.inertia')`. If it is `true`, it instantiates `Inertia` via the service container and calls `convertHeadToInertiaStyle` on the combined output.

### Enabling the Adapter

Set the `SEO_TOOLS_INERTIA` environment variable to `true` in your `.env` file:

```
SEO_TOOLS_INERTIA=true
```

The config key is defined in [src/resources/config/seotools.php:7]():

```
'inertia' => env('SEO_TOOLS_INERTIA', false),
```

When enabled, all output from `SEO::generate()` (or `app('seotools')->generate()`) will have Inertia-style attributes added. Individual subsystem `generate()` calls (e.g., `SEOMeta::generate()`) are **not** affected — the transformation only applies through the unified `SEOTools::generate()` method.

### Transformation Example

| Before | After |
|---|---|
| `<meta name="description" ...>` | `<meta inertia name="description" ...>` |
| `<title>Page Title</title>` | `<title inertia>Page Title</title>` |
| `<script type="application/ld+json">` | `<script inertia type="application/ld+json">` |
| `<link rel="canonical" ...>` | `<link inertia rel="canonical" ...>` |

**Diagram: Inertia adapter data flow**

```mermaid
sequenceDiagram
    participant C as "Controller"
    participant ST as "SEOTools::generate()"
    participant SUB as "Subsystem generate() calls"
    participant INR as "Inertia::convertHeadToInertiaStyle()"
    participant V as "Blade View"

    C->>ST: "generate()"
    ST->>SUB: "metatags()->generate()"
    ST->>SUB: "opengraph()->generate()"
    ST->>SUB: "twitter()->generate()"
    ST->>SUB: "jsonLdMulti()->generate()"
    SUB-->>ST: "raw HTML string"
    ST->>ST: "config('seotools.inertia') === true?"
    alt "inertia enabled"
        ST->>INR: "convertHeadToInertiaStyle(html)"
        INR-->>ST: "html with inertia attributes"
    end
    ST-->>V: "final HTML"
```

Sources: [src/SEOTools/SEOTools.php:127-144](), [src/SEOTools/Integrations/Inertia.php:1-16](), [src/resources/config/seotools.php:7]()

---

## SEOTools Trait & SEOFriendly Interface

### The `SEOTools` Trait

The `SEOTools` trait (located at `src/SEOTools/Traits/SEOTools.php`) provides a `seo()` helper method for use inside controller classes. Instead of importing and calling a facade or the `app()` helper directly, a controller using this trait can call `$this->seo()` to get the `SEOTools` service instance.

**Usage in a controller:**

```php
use Artesaos\SEOTools\Traits\SEOTools as SEOToolsTrait;

class ArticleController extends Controller
{
    use SEOToolsTrait;

    public function show($id)
    {
        $this->seo()->setTitle('Article Title');
        $this->seo()->setDescription('Article description');
        $this->seo()->opengraph()->setUrl('http://example.com/article');
        $this->seo()->twitter()->setSite('@handle');
        $this->seo()->jsonLd()->setType('Article');
    }
}
```

The `seo()` method resolves the `seotools` binding from the Laravel service container. It is identical to calling `app('seotools')` but is more ergonomic in class contexts where `$this` is available.

### The `SEOFriendly` Interface

The `SEOFriendly` contract (located at `src/SEOTools/Contracts/SEOFriendly.php`) defines a single method:

```php
public function loadSEO(): void;
```

Implementing this interface on a model or entity class allows it to self-describe its SEO data. The controller then delegates SEO population to the model, keeping controllers thin.

**Example pattern:**

```php
// In a model or DTO
class Article implements SEOFriendly
{
    public function loadSEO(): void
    {
        app('seotools')->setTitle($this->title);
        app('seotools')->setDescription($this->excerpt);
    }
}

// In a controller using the trait
class ArticleController extends Controller
{
    use SEOToolsTrait;

    public function show(Article $article)
    {
        $article->loadSEO();
        return view('articles.show', compact('article'));
    }
}
```

### How They Work Together

**Diagram: Trait and Interface class relationships**

```mermaid
classDiagram
    class SEOToolsTrait {
        +seo() SEOToolsContract
    }
    class SEOFriendlyContract {
        <<interface>>
        +loadSEO() void
    }
    class SEOToolsContract {
        <<interface>>
        +setTitle(title)
        +setDescription(description)
        +setCanonical(url)
        +addImages(urls)
        +metatags() MetaTags
        +opengraph() OpenGraph
        +twitter() TwitterCards
        +jsonLd() JsonLd
    }
    class SEOTools {
        +setTitle(title)
        +setDescription(description)
        +generate(minify)
    }
    class ArticleController {
        +show(id)
    }
    class Article {
        +loadSEO() void
    }

    ArticleController --> SEOToolsTrait : "uses"
    Article --> SEOFriendlyContract : "implements"
    SEOToolsTrait --> SEOToolsContract : "resolves via app()"
    SEOToolsContract <|.. SEOTools : "implements"
    Article ..> SEOToolsContract : "calls app('seotools')"
```

| Component | File | Role |
|---|---|---|
| `SEOTools` trait | `src/SEOTools/Traits/SEOTools.php` | Provides `$this->seo()` in controllers |
| `SEOFriendly` contract | `src/SEOTools/Contracts/SEOFriendly.php` | Enforces `loadSEO()` on model/entity classes |
| `SEOTools` class | `src/SEOTools/SEOTools.php` | The concrete service resolved by `seo()` |

Sources: [README.md:428-455](), [src/SEOTools/SEOTools.php:1-145]()

---

## Extending with Macros

The `SEOTools` class uses Laravel's `Macroable` trait [src/SEOTools/SEOTools.php:16](), which means you can attach new methods to it at runtime without modifying the class itself.

### Registering a Macro

Macros should be registered in a service provider's `boot()` method — typically `AppServiceProvider` or a dedicated provider.

```php
use Artesaos\SEOTools\Facades\SEOTools;
use Artesaos\SEOTools\Facades\SEOMeta;
use Artesaos\SEOTools\Facades\OpenGraph;

// In AppServiceProvider::boot()
SEOTools::macro('webPage', function (string $title, string $description) {
    SEOMeta::setTitle($title);
    SEOMeta::setDescription($description);
    SEOMeta::setCanonical('http://current.url.com');
    OpenGraph::setDescription($description);
    OpenGraph::setTitle($title);
    OpenGraph::setUrl('http://current.url.com');
    OpenGraph::addProperty('type', 'webpage');
});
```

Once registered, the macro is callable on the `SEOTools` facade (or any resolved instance) like a regular method:

```php
// In a controller
SEOTools::webPage('Page Title', 'Page description.');
```

### Where Macros Are Available

`Macroable` is applied only to the `SEOTools` orchestrator class. The individual subsystems (`SEOMeta`, `OpenGraph`, `TwitterCards`, `JsonLd`, `JsonLdMulti`) do not include the `Macroable` trait, so macros cannot be registered directly on those classes.

### Macro Dispatch Flow

**Diagram: Macro call resolution through `Macroable`**

```mermaid
flowchart TD
    A["SEOTools::webPage(title, description)"]
    B["Facade __callStatic()"]
    C["SEOTools instance __call()"]
    D["Macroable: macro exists?"]
    E["Execute macro closure"]
    F["BadMethodCallException"]

    A --> B
    B --> C
    C --> D
    D -->|"yes"| E
    D -->|"no"| F
    E --> G["SEOMeta::setTitle()"]
    E --> H["SEOMeta::setDescription()"]
    E --> I["OpenGraph::setTitle()"]
    E --> J["OpenGraph::setDescription()"]
```

### Practical Notes

| Consideration | Detail |
|---|---|
| Registration location | `AppServiceProvider::boot()` or a dedicated `SeoMacroServiceProvider` |
| Facade vs. instance | Macros registered via the facade work on all resolved instances |
| Lumen compatibility | Facades are not available in Lumen; register and call macros via `app('seotools')` |
| Macro scope | `$this` inside the macro closure refers to the `SEOTools` instance, giving access to `$this->metatags()`, `$this->opengraph()`, etc. |

Sources: [src/SEOTools/SEOTools.php:16](), [README.md:526-544]()

---

# Page: Inertia.js Integration

# Inertia.js Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SEOTools/Integrations/Inertia.php](src/SEOTools/Integrations/Inertia.php)
- [src/SEOTools/SEOTools.php](src/SEOTools/SEOTools.php)
- [src/resources/config/seotools.php](src/resources/config/seotools.php)

</details>



This page covers the Inertia.js adapter built into SEOTools: how to enable it, what it transforms, and why the transformation is needed. It applies only to the `generate()` output stage of the unified `SEOTools` orchestrator.

For documentation on `generate()` itself and the other things it does, see [Unified SEOTools Facade](#3.1). For configuration keys in general, see [Configuration Reference](#2.3).

---

## Background

[Inertia.js](https://inertiajs.com) is a SPA adapter for server-side frameworks. When navigating between pages, Inertia performs an XHR request and swaps the page content without a full browser reload. To manage `<head>` elements across navigations, Inertia requires that every tag it is responsible for carries an `inertia` attribute. Without it, Inertia cannot track, update, or remove stale head tags on the next navigation, leading to duplicate or outdated meta tags accumulating in the document head.

---

## Enabling the Integration

The integration is **disabled by default**. It is activated by a single boolean flag in `seotools.php`:

[src/resources/config/seotools.php:7]()

```
'inertia' => env('SEO_TOOLS_INERTIA', false),
```

Set the environment variable in your `.env` file:

```
SEO_TOOLS_INERTIA=true
```

When `config('seotools.inertia')` equals `true`, the `SEOTools::generate()` method passes the assembled HTML through the adapter before returning it.

Sources: [src/resources/config/seotools.php:7](), [src/SEOTools/SEOTools.php:139-141]()

---

## How It Works

**Execution path in `generate()`**

The `Inertia` adapter is invoked at the very end of `SEOTools::generate()`, after all sub-components have produced their HTML output.

[src/SEOTools/SEOTools.php:127-144]()

The decision point is:

```
if (config('seotools.inertia') === true) {
    $html = app(Inertia::class)->convertHeadToInertiaStyle($html);
}
```

**The transformation**

`Inertia::convertHeadToInertiaStyle()` applies a single regex substitution to the complete HTML string:

[src/SEOTools/Integrations/Inertia.php:9-15]()

| Pattern | Replacement |
|---|---|
| `/<(meta\|script\|title\|link)/` | `<$1 inertia` |

Every opening tag of type `<meta`, `<script`, `<title`, or `<link` has the word `inertia` inserted immediately after the tag name. No attributes are modified; no content is changed.

**Before transformation:**
```html
<title>My Page - My Site</title>
<meta name="description" content="...">
<link rel="canonical" href="https://example.com/page">
<script type="application/ld+json">...</script>
```

**After transformation:**
```html
<title inertia>My Page - My Site</title>
<meta inertia name="description" content="...">
<link inertia rel="canonical" href="https://example.com/page">
<script inertia type="application/ld+json">...</script>
```

Sources: [src/SEOTools/Integrations/Inertia.php:1-15](), [src/SEOTools/SEOTools.php:127-144]()

---

## Code Entity Map

**Diagram: Inertia Adapter — Call Flow**

```mermaid
sequenceDiagram
    participant "View / Blade" as V
    participant "SEOTools::generate()" as G
    participant "config('seotools.inertia')" as CFG
    participant "Inertia::convertHeadToInertiaStyle()" as CONV

    V->>G: "generate($minify)"
    G->>G: "assemble HTML from metatags, opengraph, twitter, jsonLdMulti"
    G->>CFG: "check config value"
    alt "SEO_TOOLS_INERTIA=true"
        G->>CONV: "pass assembled HTML string"
        CONV->>CONV: "preg_replace: prepend 'inertia' to <meta|script|title|link>"
        CONV->>G: "return transformed HTML"
    else "SEO_TOOLS_INERTIA=false (default)"
        G->>G: "skip transformation"
    end
    G->>V: "return final HTML (optionally minified)"
```

Sources: [src/SEOTools/SEOTools.php:127-144](), [src/SEOTools/Integrations/Inertia.php:9-15](), [src/resources/config/seotools.php:7]()

---

**Diagram: Class and File Structure of the Adapter**

```mermaid
graph TD
    CFG["seotools.php\nkey: 'inertia'\nenv: SEO_TOOLS_INERTIA"]

    subgraph SEOToolsClass["src/SEOTools/SEOTools.php"]
        GEN["SEOTools::generate()"]
    end

    subgraph InertiaAdapter["src/SEOTools/Integrations/Inertia.php"]
        IC["class Inertia (final)"]
        METHOD["convertHeadToInertiaStyle(string $seo): string"]
        REGEX["preg_replace\npattern: /<(meta|script|title|link)/\nreplacement: <$1 inertia"]
    end

    CFG -->|"config('seotools.inertia') === true"| GEN
    GEN -->|"app(Inertia::class)"| IC
    IC --> METHOD
    METHOD --> REGEX
```

Sources: [src/SEOTools/Integrations/Inertia.php:1-15](), [src/SEOTools/SEOTools.php:6-7](), [src/SEOTools/SEOTools.php:139-141]()

---

## Affected Tag Types

The regex targets exactly four HTML tag names. The table below maps each tag type to the SEO subsystem that produces it:

| Tag | `inertia` attribute added? | Producing subsystem |
|---|---|---|
| `<meta` | Yes | `SEOMeta`, `OpenGraph`, `TwitterCards` |
| `<title` | Yes | `SEOMeta` |
| `<link` | Yes | `SEOMeta` (canonical, hreflang, prev/next, AMP) |
| `<script` | Yes | `JsonLd`, `JsonLdMulti` |

All other tag types and text content pass through unchanged. The transformation is a pure string operation with no HTML parsing; it does not validate structure or nesting.

Sources: [src/SEOTools/Integrations/Inertia.php:11-12]()

---

## Interaction with `$minify`

`SEOTools::generate()` accepts a `$minify` boolean. The Inertia transformation is applied **before** minification. The order is:

1. Assemble raw HTML from all subsystems.
2. If `seotools.inertia` is `true`, run `convertHeadToInertiaStyle()`.
3. If `$minify` is `true`, strip `PHP_EOL` characters with `str_replace`.

[src/SEOTools/SEOTools.php:127-144]()

Both options are independent and composable: `generate(true)` with Inertia enabled will produce minified, Inertia-attributed output.

---

## Summary

| Item | Detail |
|---|---|
| Integration class | `Artesaos\SEOTools\Integrations\Inertia` |
| File | `src/SEOTools/Integrations/Inertia.php` |
| Entry point | `SEOTools::generate()` in `src/SEOTools/SEOTools.php` |
| Config key | `seotools.inertia` |
| Environment variable | `SEO_TOOLS_INERTIA` |
| Default value | `false` (disabled) |
| Transformation method | `convertHeadToInertiaStyle(string $seo): string` |
| Tags affected | `<meta`, `<title`, `<link`, `<script` |
| Attribute inserted | `inertia` (bare attribute, no value) |

---

# Page: SEOTools Trait & SEOFriendly Interface

# SEOTools Trait & SEOFriendly Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/SEOTools/Contracts/SEOFriendly.php](src/SEOTools/Contracts/SEOFriendly.php)
- [src/SEOTools/Traits/SEOTools.php](src/SEOTools/Traits/SEOTools.php)

</details>



This page documents two small but complementary integration helpers: the `SEOTools` trait (in the `Traits` namespace) and the `SEOFriendly` contract. Together they provide a structured pattern for injecting SEO data into controllers and for delegating SEO configuration to model or entity classes.

This page covers only these two constructs. For documentation on the `SEOTools` **contract and concrete class** (the unified orchestrator that these helpers access), see [3.1](#3.1) and [5.2](#5.2). For all available SEO-setting methods on the orchestrator itself, see [3.1](#3.1).

---

## The SEOTools Trait

**File:** [src/SEOTools/Traits/SEOTools.php:1-30]()

The `Artesaos\SEOTools\Traits\SEOTools` trait is intended to be used in controller classes. It exposes two `protected` methods:

| Method | Return type | Description |
|---|---|---|
| `seo()` | `Contracts\SEOTools` | Returns the `seotools` singleton from the service container |
| `loadSEO(SEOFriendly $friendly)` | `Contracts\SEOTools` | Delegates SEO configuration to a `SEOFriendly` object, then returns the orchestrator |

### `seo()`

[src/SEOTools/Traits/SEOTools.php:12-15]()

Calls `app('seotools')`, which resolves the `seotools` singleton registered by `SEOToolsServiceProvider`. This returns an instance of `Contracts\SEOTools` (concretely `SEOTools\SEOTools`). It is a thin convenience wrapper — equivalent to calling `app('seotools')` or using the `SEO` facade directly.

### `loadSEO(SEOFriendly $friendly)`

[src/SEOTools/Traits/SEOTools.php:22-29]()

Accepts any object that implements `Contracts\SEOFriendly`. It:
1. Retrieves the SEO orchestrator via `$this->seo()`.
2. Calls `$friendly->loadSEO($SEO)`, passing the orchestrator to the entity.
3. Returns the orchestrator, allowing further chained calls if needed.

This method is the bridge between the controller and model-level SEO configuration.

---

## The SEOFriendly Contract

**File:** [src/SEOTools/Contracts/SEOFriendly.php:1-13]()

`Artesaos\SEOTools\Contracts\SEOFriendly` is a single-method interface:

```
loadSEO(SEOTools $SEOTools): void
```

Any class — typically an Eloquent model, DTO, or resource — can implement this interface to encapsulate its own SEO configuration. When `loadSEO` is called, the implementation receives the full `Contracts\SEOTools` orchestrator and may call any method on it (e.g. `setTitle`, `setDescription`, `opengraph()->addImage(...)`, etc.).

---

## How the Two Parts Interact

**Diagram: Trait and Interface collaboration flow**

```mermaid
sequenceDiagram
    participant C as "Controller (uses SEOTools trait)"
    participant T as "Traits\\SEOTools"
    participant ST as "app('seotools') → SEOTools"
    participant M as "Model (implements SEOFriendly)"

    C->>T: "$this->seo()"
    T->>ST: "app('seotools')"
    ST-->>T: "Contracts\\SEOTools instance"
    T-->>C: "Contracts\\SEOTools instance"
    C->>C: "$this->seo()->setTitle(...)"

    note over C,M: "— OR, delegating to a model —"

    C->>T: "$this->loadSEO($post)"
    T->>ST: "app('seotools')"
    ST-->>T: "Contracts\\SEOTools instance"
    T->>M: "$post->loadSEO($SEO)"
    M->>ST: "$SEOTools->setTitle($this->title)"
    M->>ST: "$SEOTools->setDescription($this->summary)"
    T-->>C: "Contracts\\SEOTools instance"
```

Sources: [src/SEOTools/Traits/SEOTools.php:1-30](), [src/SEOTools/Contracts/SEOFriendly.php:1-13]()

---

## Code Entity Map

**Diagram: Namespace and class relationships**

```mermaid
graph TD
    subgraph "Traits namespace"
        TR["Traits\\SEOTools\n(trait)\n─────────────\n#seo() → app('seotools')\n#loadSEO(SEOFriendly)"]
    end

    subgraph "Contracts namespace"
        CF["Contracts\\SEOFriendly\n(interface)\n─────────────\n+loadSEO(SEOTools)"]
        CST["Contracts\\SEOTools\n(interface)"]
    end

    subgraph "Application code"
        CTRL["App\\Http\\Controllers\\*\n(uses Traits\\SEOTools)"]
        MODEL["App\\Models\\*\n(implements Contracts\\SEOFriendly)"]
    end

    subgraph "Service Container"
        SING["'seotools' singleton\n(SEOTools\\SEOTools)"]
    end

    CTRL -- "use" --> TR
    TR -- "resolves via app()" --> SING
    TR -- "accepts" --> CF
    MODEL -- "implements" --> CF
    CF -- "receives" --> CST
    SING -- "implements" --> CST
```

Sources: [src/SEOTools/Traits/SEOTools.php:1-30](), [src/SEOTools/Contracts/SEOFriendly.php:1-13]()

---

## Usage Patterns

### Pattern 1: Trait in a Controller (direct access)

Apply the trait to a controller and use `$this->seo()` as a container-aware shorthand instead of importing a facade.

Relevant source: [README.md:430-454](), [src/SEOTools/Traits/SEOTools.php:12-15]()

```
// Controller uses Artesaos\SEOTools\Traits\SEOTools
use SEOToolsTrait;

public function index()
{
    $this->seo()->setTitle('Home');
    $this->seo()->setDescription('This is my page description');
    $this->seo()->opengraph()->setUrl('http://current.url.com');
    $this->seo()->twitter()->setSite('@LuizVinicius73');
    $this->seo()->jsonLd()->setType('Article');
}
```

Every call to `$this->seo()` re-invokes `app('seotools')`, which returns the same singleton each time.

### Pattern 2: Delegating to a SEOFriendly Model

When an entity (e.g. a `Post` model) is responsible for its own SEO data, it can implement `SEOFriendly`. The controller then delegates via `$this->loadSEO($entity)`.

Relevant source: [src/SEOTools/Traits/SEOTools.php:22-29](), [src/SEOTools/Contracts/SEOFriendly.php:1-13]()

**Model:**
```
// class Post implements Artesaos\SEOTools\Contracts\SEOFriendly

public function loadSEO(\Artesaos\SEOTools\Contracts\SEOTools $SEOTools): void
{
    $SEOTools->setTitle($this->title);
    $SEOTools->setDescription($this->summary);
    $SEOTools->opengraph()->addImage($this->cover_image_url);
}
```

**Controller:**
```
// Controller uses Artesaos\SEOTools\Traits\SEOTools

public function show(Post $post)
{
    $this->loadSEO($post);
    return view('posts.show', compact('post'));
}
```

`loadSEO` in the trait calls `$post->loadSEO($SEO)` and passes the singleton, then returns it. The controller can optionally chain further calls on the returned value.

---

## Method Reference

### `Traits\SEOTools`

| Method | Visibility | Parameters | Returns |
|---|---|---|---|
| `seo()` | `protected` | — | `Contracts\SEOTools` |
| `loadSEO()` | `protected` | `SEOFriendly $friendly` | `Contracts\SEOTools` |

Sources: [src/SEOTools/Traits/SEOTools.php:12-29]()

### `Contracts\SEOFriendly`

| Method | Visibility | Parameters | Returns |
|---|---|---|---|
| `loadSEO()` | `public` | `Contracts\SEOTools $SEOTools` | `void` |

Sources: [src/SEOTools/Contracts/SEOFriendly.php:5-13]()

---

## Notes

- The trait calls `app('seotools')` directly, making it **Lumen-compatible** — it does not depend on the facade layer. This is the same binding registered by `SEOToolsServiceProvider`. See [5.1](#5.1) for the full list of container bindings.
- `SEOFriendly` imposes no constraints on *which* SEO properties the implementing class sets. The full API of `Contracts\SEOTools` is available inside `loadSEO`. See [5.2](#5.2) for the complete contract interface listings.
- The `SEOFriendly` interface is not limited to Eloquent models. It can be implemented by any PHP class — DTOs, value objects, presenters, etc.
- `loadSEO` in the trait returns the `Contracts\SEOTools` instance after delegation, so additional overrides can be applied in the controller after the model has set its defaults.

---

# Page: Extending with Macros

# Extending with Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/SEOTools/SEOTools.php](src/SEOTools/SEOTools.php)

</details>



This page covers the macro extension system available on the `SEOTools` orchestrator class. It explains what macros are in this context, how to define and register them, and how they are invoked. This page is specifically about `SEOTools` macros — for documentation of the underlying subsystem APIs that macros typically call into, see the usage guide pages for [SEOMeta](#3.2), [OpenGraph](#3.3), [Twitter Cards](#3.4), and [JSON-LD](#3.5).

---

## What Macros Provide

Calling multiple subsystem setters for every page type (e.g. setting title, description, canonical, and OG URL every time) produces repetitive controller code. The macro system lets you bundle any sequence of SEOTools calls into a single named method that is callable on the `SEOTools` facade or instance, without modifying the class itself.

This is made possible by the `Illuminate\Support\Traits\Macroable` trait, which is imported and applied directly in [src/SEOTools/SEOTools.php:7-16]().

Sources: [src/SEOTools/SEOTools.php:1-16]()

---

## How `Macroable` Works in This Codebase

**Diagram: Macro registration and dispatch path**

```mermaid
flowchart TD
    SP["AppServiceProvider::boot()"]
    MACRO["SEOTools::macro(name, closure)"]
    STORE["Macroable static \$macros array"]
    CALL["SEOTools::webPage(title, desc)"]
    RESOLVE["Macroable::__call() / __callStatic()"]
    CLOSURE["closure executes with \$this = SEOTools instance"]
    SUB1["SEOMeta::setTitle()"]
    SUB2["SEOMeta::setDescription()"]
    SUB3["OpenGraph::setTitle()"]
    SUB4["OpenGraph::setUrl()"]

    SP --> MACRO
    MACRO --> STORE
    CALL --> RESOLVE
    RESOLVE --> STORE
    STORE --> CLOSURE
    CLOSURE --> SUB1
    CLOSURE --> SUB2
    CLOSURE --> SUB3
    CLOSURE --> SUB4
```

Sources: [src/SEOTools/SEOTools.php:7-16](), [README.md:525-544]()

---

## The `Macroable` Trait on `SEOTools`

Only the `SEOTools` class carries the `Macroable` trait. The individual subsystem classes (`SEOMeta`, `OpenGraph`, `TwitterCards`, `JsonLd`, `JsonLdMulti`) do not expose it.

| Class | Has `Macroable`? | Facade alias |
|---|---|---|
| `SEOTools` | **Yes** | `SEO`, `SEOTools` |
| `SEOMeta` | No | `SEOMeta` |
| `OpenGraph` | No | `OpenGraph` |
| `TwitterCards` | No | `TwitterCard` |
| `JsonLd` | No | `JsonLd` |
| `JsonLdMulti` | No | `JsonLdMulti` |

This means macros are registered and invoked exclusively through the unified `SEOTools` / `SEO` facade. Individual subsystems are reached from within the macro body via facade calls or via `app()` helpers.

Sources: [src/SEOTools/SEOTools.php:14-16]()

---

## Registering a Macro

**Diagram: Code entities involved in macro registration**

```mermaid
flowchart LR
    subgraph "Illuminate\\Support\\Traits"
        M["Macroable\n::macro(name, closure)\n::hasMacro(name)\n::mixin(object)"]
    end
    subgraph "Artesaos\\SEOTools"
        ST["SEOTools\nuse Macroable"]
    end
    subgraph "Artesaos\\SEOTools\\Facades"
        FST["Facades\\SEOTools\ngetFacadeAccessor: 'seotools'"]
        FSEO["Facades\\SEO\nalias of SEOTools facade"]
    end
    subgraph "App\\Providers"
        ASP["AppServiceProvider::boot()"]
    end

    M --> ST
    ST --> FST
    FST --> FSEO
    ASP -- "SEOTools::macro(...)" --> FST
```

Sources: [src/SEOTools/SEOTools.php:7-16](), [README.md:525-544]()

### Placement: `AppServiceProvider::boot()`

Macros must be registered before any request attempts to call them. The standard location is the `boot()` method of `AppServiceProvider` (or any service provider that runs during bootstrap). Registering in `boot()` rather than `register()` ensures all container bindings are already in place when the macro body references other facades.

You can also create a dedicated provider (e.g. `SeoMacrosServiceProvider`) and add it to `config/app.php` if the number of macros grows large enough to warrant separation.

---

## Defining a Macro

The signature of `Macroable::macro` is:

```
SEOTools::macro(string $name, callable $macro): void
```

The `callable $macro` receives the `SEOTools` instance as `$this` when invoked as an instance method. Facade static calls route through `__callStatic`, which resolves the underlying instance and dispatches to `__call`.

**Example from the README** — a `webPage` macro that sets all common page properties in one call ([README.md:529-538]()):

```
SEOTools::macro('webPage', function (string $title, string $description) {
    SEOMeta::setTitle($title);
    SEOMeta::setDescription($description);
    SEOMeta::setCanonical('http://current.url.com');
    OpenGraph::setDescription($description);
    OpenGraph::setTitle($title);
    OpenGraph::setUrl('http://current.url.com');
    OpenGraph::addProperty('type', 'webpage');
});
```

Once registered, the macro is called as if it were a native method on the facade ([README.md:541-543]()):

```
SEOTools::webPage('Page title', 'Page description');
```

---

## Macro Invocation Flow

**Diagram: Full runtime flow from controller call to HTML output**

```mermaid
sequenceDiagram
    participant C as "Controller"
    participant F as "Facades\\SEOTools"
    participant ST as "SEOTools (instance)"
    participant MA as "Macroable::__call()"
    participant CL as "macro closure"
    participant SM as "SEOMeta"
    participant OG as "OpenGraph"

    C->>F: SEOTools::webPage(title, desc)
    F->>ST: __callStatic → resolves instance
    ST->>MA: __call('webPage', [title, desc])
    MA->>CL: invoke closure bound to $this=ST
    CL->>SM: SEOMeta::setTitle(title)
    CL->>SM: SEOMeta::setDescription(desc)
    CL->>SM: SEOMeta::setCanonical(url)
    CL->>OG: OpenGraph::setTitle(title)
    CL->>OG: OpenGraph::setDescription(desc)
    CL->>OG: OpenGraph::setUrl(url)
    CL->>OG: OpenGraph::addProperty('type','webpage')
```

Sources: [src/SEOTools/SEOTools.php:14-16](), [README.md:525-544]()

---

## Checking Whether a Macro Exists

The `Macroable` trait also provides `hasMacro(string $name): bool`, which can be used to guard conditional dispatch:

```
if (SEOTools::hasMacro('webPage')) {
    SEOTools::webPage($title, $description);
}
```

This is useful when macros are conditionally registered (e.g., only in certain environments or package configurations).

---

## Mixing In an Object

`Macroable` supports `mixin($mixin, $replace = true)`, which iterates the public and protected methods of an object and registers each as a macro. This is useful when organizing a set of related macros into a dedicated class:

```
// In a service provider boot():
SEOTools::mixin(new \App\Seo\PageTypeMacros());
```

Every public method on `PageTypeMacros` becomes callable on `SEOTools`.

---

## Summary

| Aspect | Detail |
|---|---|
| Trait | `Illuminate\Support\Traits\Macroable` |
| Applied to | `Artesaos\SEOTools\SEOTools` only |
| Registration method | `SEOTools::macro(string $name, callable)` |
| Recommended registration site | `AppServiceProvider::boot()` |
| Invocation | `SEOTools::macroName(args...)` or `SEO::macroName(args...)` |
| Subsystems callable inside macro | All: `SEOMeta`, `OpenGraph`, `TwitterCards`, `JsonLd`, `JsonLdMulti` via their own facades or `app()` |
| Check existence | `SEOTools::hasMacro(string $name)` |
| Bulk registration | `SEOTools::mixin(object $mixin)` |

Sources: [src/SEOTools/SEOTools.php:1-16](), [README.md:525-544]()

---

# Page: Architecture & Internals

# Architecture & Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SEOTools/Contracts/MetaTags.php](src/SEOTools/Contracts/MetaTags.php)
- [src/SEOTools/Contracts/SEOTools.php](src/SEOTools/Contracts/SEOTools.php)
- [src/SEOTools/Providers/SEOToolsServiceProvider.php](src/SEOTools/Providers/SEOToolsServiceProvider.php)
- [src/SEOTools/SEOTools.php](src/SEOTools/SEOTools.php)

</details>



This page describes the internal design of the `artesaos/seotools` package: how the code is structured, how the layers relate to each other, and how the container wires everything together at runtime. It covers the three-layer pattern (contracts → implementations → facades), the `SEOToolsServiceProvider` deferred loading mechanism, and the delegation model inside the `SEOTools` orchestrator.

For the full method-by-method contract reference, see [Contracts Reference](#5.2). For facade accessor bindings, see [Facades Reference](#5.3). For the service provider singleton list and boot-time branching, see [Service Provider & Container Bindings](#5.1).

---

## The Three-Layer Pattern

Every SEO subsystem in the package is expressed as three distinct code artifacts that sit in three separate namespaces.

| Layer | Namespace | Role |
|---|---|---|
| Contract | `Artesaos\SEOTools\Contracts` | PHP interface defining the public API |
| Implementation | `Artesaos\SEOTools` | Concrete class fulfilling the contract |
| Facade | `Artesaos\SEOTools\Facades` | Laravel static proxy, resolved from the container |

This separation means any implementation can be swapped by re-binding the contract in the container, and callers that type-hint the contract remain unaffected.

**Diagram: Contract → Implementation → Facade Mapping**

```mermaid
graph LR
  subgraph "Contracts (interfaces)"
    C1["Contracts\\MetaTags"]
    C2["Contracts\\OpenGraph"]
    C3["Contracts\\TwitterCards"]
    C4["Contracts\\JsonLd"]
    C5["Contracts\\JsonLdMulti"]
    C6["Contracts\\SEOTools"]
  end

  subgraph "Implementations (src/SEOTools/)"
    I1["SEOMeta"]
    I2["OpenGraph"]
    I3["TwitterCards"]
    I4["JsonLd"]
    I5["JsonLdMulti"]
    I6["SEOTools"]
  end

  subgraph "Facades (Facades/)"
    F1["Facades\\SEOMeta"]
    F2["Facades\\OpenGraph"]
    F3["Facades\\TwitterCard"]
    F4["Facades\\JsonLd"]
    F5["Facades\\JsonLdMulti"]
    F6["Facades\\SEOTools\n(alias: SEO)"]
  end

  C1 -. "implemented by" .-> I1
  C2 -. "implemented by" .-> I2
  C3 -. "implemented by" .-> I3
  C4 -. "implemented by" .-> I4
  C5 -. "implemented by" .-> I5
  C6 -. "implemented by" .-> I6

  F1 --> I1
  F2 --> I2
  F3 --> I3
  F4 --> I4
  F5 --> I5
  F6 --> I6
```

Sources: [src/SEOTools/Providers/SEOToolsServiceProvider.php:91-96](), [src/SEOTools/Contracts/SEOTools.php:1-10](), [src/SEOTools/Contracts/MetaTags.php:1-10]()

---

## Container Bindings and Named Keys

`SEOToolsServiceProvider` registers each implementation as a named singleton, and then creates a second binding from the contract interface to the same singleton. This gives callers two equivalent ways to resolve the same object.

**Diagram: Named Singletons and Contract Aliases**

```mermaid
graph TD
  subgraph "Container Singletons (string keys)"
    K1["'seotools.metatags'"]
    K2["'seotools.opengraph'"]
    K3["'seotools.twitter'"]
    K4["'seotools.json-ld'"]
    K5["'seotools.json-ld-multi'"]
    K6["'seotools'"]
  end

  subgraph "Contract Aliases (class-string keys)"
    A1["Contracts\\MetaTags::class"]
    A2["Contracts\\OpenGraph::class"]
    A3["Contracts\\TwitterCards::class"]
    A4["Contracts\\JsonLd::class"]
    A5["Contracts\\JsonLdMulti::class"]
    A6["Contracts\\SEOTools::class"]
  end

  subgraph "Concrete Instances"
    I1["new SEOMeta(config('seotools.meta'))"]
    I2["new OpenGraph(config('seotools.opengraph'))"]
    I3["new TwitterCards(config('seotools.twitter.defaults'))"]
    I4["new JsonLd(config('seotools.json-ld.defaults'))"]
    I5["new JsonLdMulti(config('seotools.json-ld.defaults'))"]
    I6["new SEOTools()"]
  end

  K1 --> I1
  K2 --> I2
  K3 --> I3
  K4 --> I4
  K5 --> I5
  K6 --> I6

  A1 -- "bind → resolves" --> K1
  A2 -- "bind → resolves" --> K2
  A3 -- "bind → resolves" --> K3
  A4 -- "bind → resolves" --> K4
  A5 -- "bind → resolves" --> K5
  A6 -- "bind → resolves" --> K6
```

Sources: [src/SEOTools/Providers/SEOToolsServiceProvider.php:67-96]()

---

## Deferred Loading

`SEOToolsServiceProvider` implements `Illuminate\Contracts\Support\DeferrableProvider`. This means none of the singletons are instantiated until the application actually requests one of the listed bindings.

The `provides()` method [src/SEOTools/Providers/SEOToolsServiceProvider.php:102-118]() returns all twelve keys (six string keys + six contract class-strings). Laravel reads this list during bootstrap to determine when to load the provider without actually loading it.

```
provides() returns:
  Contracts\SEOTools::class          'seotools'
  Contracts\MetaTags::class          'seotools.metatags'
  Contracts\TwitterCards::class      'seotools.twitter'
  Contracts\OpenGraph::class         'seotools.opengraph'
  Contracts\JsonLd::class            'seotools.json-ld'
  Contracts\JsonLdMulti::class       'seotools.json-ld-multi'
```

---

## Boot-Time Branching (Laravel vs. Lumen)

The `boot()` method [src/SEOTools/Providers/SEOToolsServiceProvider.php:45-58]() has a single conditional:

- **Lumen**: calls `$this->app->configure('seotools')` to load the config file from the application's config directory.
- **Laravel**: calls `$this->publishes([...])` to register the config file for `vendor:publish`, then `mergeConfigFrom()` in both cases to apply package defaults for any keys not overridden by the application.

Detection is done by `isLumen()` [src/SEOTools/Providers/SEOToolsServiceProvider.php:123-126](), which checks whether the application version string contains the word `"Lumen"`.

---

## The SEOTools Orchestrator

`SEOTools` (the concrete class, not the facade) is the only implementation that does not produce HTML output directly. Its sole responsibilities are:

1. **Delegating accessor methods** — `metatags()`, `opengraph()`, `twitter()`, `jsonLd()`, `jsonLdMulti()` each call `app('seotools.<key>')` to return the corresponding singleton from the container [src/SEOTools/SEOTools.php:21-56]().

2. **Fan-out write methods** — `setTitle()`, `setDescription()`, `setCanonical()`, `addImages()` push the same value to whichever sub-services accept it [src/SEOTools/SEOTools.php:61-110]().

3. **Aggregated generate()** — calls `generate()` on each sub-service in sequence, joins the results with `PHP_EOL`, and optionally passes the combined HTML through the Inertia adapter or minification [src/SEOTools/SEOTools.php:127-144]().

4. **Macro extension** — uses `Illuminate\Support\Traits\Macroable` [src/SEOTools/SEOTools.php:16](), allowing arbitrary methods to be added at runtime (see [Extending with Macros](#4.3)).

**Diagram: SEOTools Fan-out for setTitle() and generate()**

```mermaid
sequenceDiagram
  participant Caller as "Controller / Facade"
  participant ST as "SEOTools::setTitle()"
  participant SM as "SEOMeta (seotools.metatags)"
  participant OG as "OpenGraph (seotools.opengraph)"
  participant TC as "TwitterCards (seotools.twitter)"
  participant JLM as "JsonLdMulti (seotools.json-ld-multi)"

  Caller->>ST: "setTitle($title, $appendDefault)"
  ST->>SM: "setTitle($title, $appendDefault)"
  ST->>OG: "setTitle($title)"
  ST->>TC: "setTitle($title)"
  ST->>JLM: "setTitle($title)"

  Note over Caller,JLM: "Later, in Blade <head>:"

  Caller->>ST: "generate($minify)"
  ST->>SM: "generate()"
  SM-->>ST: "HTML meta tags"
  ST->>OG: "generate()"
  OG-->>ST: "og: meta tags"
  ST->>TC: "generate()"
  TC-->>ST: "twitter: meta tags"
  ST->>JLM: "generate()"
  JLM-->>ST: "<script type=application/ld+json>"
  ST-->>Caller: "combined HTML string"
```

Sources: [src/SEOTools/SEOTools.php:61-144]()

---

## `setDescription` and `addImages` Fan-out Coverage

Not every write method propagates to all five sub-services. The table below summarises which sub-services each orchestrator method touches.

| `SEOTools` method | `SEOMeta` | `OpenGraph` | `TwitterCards` | `JsonLdMulti` |
|---|:---:|:---:|:---:|:---:|
| `setTitle()` | ✓ | ✓ | ✓ | ✓ |
| `setDescription()` | ✓ | ✓ | ✓ | ✓ |
| `setCanonical()` | ✓ | — | — | — |
| `addImages()` | — | ✓ | ✓ | ✓ |
| `getTitle()` | ✓ (read) | — | — | — |

`JsonLd` (the single-block variant) is never called by `SEOTools` directly — `JsonLdMulti` wraps and manages it. Direct access to `JsonLd` is available via `SEOTools::jsonLd()` [src/SEOTools/SEOTools.php:45-48]() but is not used in any fan-out.

Sources: [src/SEOTools/SEOTools.php:61-122](), [src/SEOTools/Contracts/SEOTools.php:73-154]()

---

## Child Pages

The following pages cover individual layers in detail:

- [Service Provider & Container Bindings](#5.1) — full singleton and binding list, `provides()`, boot branching.
- [Contracts Reference](#5.2) — all interface method signatures.
- [Facades Reference](#5.3) — `getFacadeAccessor()` values, registered aliases, Lumen caveat.

---

# Page: Service Provider & Container Bindings

# Service Provider & Container Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [phpunit.xml.dist](phpunit.xml.dist)
- [src/SEOTools/Providers/SEOToolsServiceProvider.php](src/SEOTools/Providers/SEOToolsServiceProvider.php)
- [tests/SEOTools/BaseTest.php](tests/SEOTools/BaseTest.php)
- [tests/SEOTools/SEOToolsServiceProviderTest.php](tests/SEOTools/SEOToolsServiceProviderTest.php)

</details>



## Purpose & Scope

This page documents `SEOToolsServiceProvider` — the single registration point for all SEOTools services in the Laravel/Lumen container. It covers the singleton bindings, contract-to-concrete alias bindings, deferred loading behavior, and the framework-specific boot logic.

For documentation on the contracts themselves (interface signatures), see [Contracts Reference](#5.2). For facade accessor bindings, see [Facades Reference](#5.3).

---

## The Service Provider Class

**File:** [src/SEOTools/Providers/SEOToolsServiceProvider.php]()

`SEOToolsServiceProvider` extends Laravel's `ServiceProvider` and also implements `DeferrableProvider` [src/SEOTools/Providers/SEOToolsServiceProvider.php:40](). Implementing `DeferrableProvider` means the entire provider is deferred — nothing registers until one of its declared bindings is first resolved from the container.

---

## Deferred Loading

Because `SEOToolsServiceProvider` implements `DeferrableProvider`, the `provides()` method must declare every string key and contract class it registers. Laravel uses this list to decide whether to load the provider at all for a given request.

**Declared bindings in `provides()`** [src/SEOTools/Providers/SEOToolsServiceProvider.php:102-118]():

| Entry | Type |
|---|---|
| `Contracts\SEOTools::class` | Contract alias |
| `Contracts\MetaTags::class` | Contract alias |
| `Contracts\TwitterCards::class` | Contract alias |
| `Contracts\OpenGraph::class` | Contract alias |
| `Contracts\JsonLd::class` | Contract alias |
| `Contracts\JsonLdMulti::class` | Contract alias |
| `'seotools'` | Named singleton |
| `'seotools.metatags'` | Named singleton |
| `'seotools.opengraph'` | Named singleton |
| `'seotools.twitter'` | Named singleton |
| `'seotools.json-ld'` | Named singleton |
| `'seotools.json-ld-multi'` | Named singleton |

If none of these keys are requested during a request lifecycle, the provider never executes.

Sources: [src/SEOTools/Providers/SEOToolsServiceProvider.php:40](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:102-118]()

---

## `register()` — Singleton Bindings

The `register()` method [src/SEOTools/Providers/SEOToolsServiceProvider.php:65-97]() creates six singletons and six contract aliases.

### Named Singletons

Each service is bound as a singleton under a string key. The instantiation closure pulls configuration from the app's config repository at the relevant key path.

**Diagram: Named Singleton Registration**

```mermaid
graph TD
    subgraph "register() in SEOToolsServiceProvider"
        R1["app->singleton('seotools.metatags')"]
        R2["app->singleton('seotools.opengraph')"]
        R3["app->singleton('seotools.twitter')"]
        R4["app->singleton('seotools.json-ld')"]
        R5["app->singleton('seotools.json-ld-multi')"]
        R6["app->singleton('seotools')"]
    end

    subgraph "Concrete Classes"
        C1["SEOMeta"]
        C2["OpenGraph"]
        C3["TwitterCards"]
        C4["JsonLd"]
        C5["JsonLdMulti"]
        C6["SEOTools"]
    end

    subgraph "Config Keys"
        K1["config('seotools.meta')"]
        K2["config('seotools.opengraph')"]
        K3["config('seotools.twitter.defaults')"]
        K4["config('seotools.json-ld.defaults')"]
        K5["config('seotools.json-ld.defaults')"]
        K6["[no config injected]"]
    end

    R1 -->|"new"| C1
    R2 -->|"new"| C2
    R3 -->|"new"| C3
    R4 -->|"new"| C4
    R5 -->|"new"| C5
    R6 -->|"new"| C6

    K1 -->|"injected into constructor"| C1
    K2 -->|"injected into constructor"| C2
    K3 -->|"injected into constructor"| C3
    K4 -->|"injected into constructor"| C4
    K5 -->|"injected into constructor"| C5
    K6 --- C6
```

Sources: [src/SEOTools/Providers/SEOToolsServiceProvider.php:67-89]()

#### Notable constructor differences

- `SEOMeta` receives its config wrapped in a `Config` (`Illuminate\Config\Repository`) instance [src/SEOTools/Providers/SEOToolsServiceProvider.php:68]().
- All other services receive the config array directly.
- `SEOTools` (the orchestrator) receives no config; it resolves its sub-services from the container at runtime [src/SEOTools/Providers/SEOToolsServiceProvider.php:87-89]().
- Both `seotools.json-ld` and `seotools.json-ld-multi` read from the same config key: `seotools.json-ld.defaults` [src/SEOTools/Providers/SEOToolsServiceProvider.php:80-85]().

### Contract-to-Concrete Alias Bindings

After the singletons are declared, six `bind()` calls map each contract interface to its corresponding named singleton [src/SEOTools/Providers/SEOToolsServiceProvider.php:91-96]():

```
Contracts\MetaTags::class      → 'seotools.metatags'
Contracts\OpenGraph::class     → 'seotools.opengraph'
Contracts\TwitterCards::class  → 'seotools.twitter'
Contracts\JsonLd::class        → 'seotools.json-ld'
Contracts\JsonLdMulti::class   → 'seotools.json-ld-multi'
Contracts\SEOTools::class      → 'seotools'
```

Because the named bindings are singletons, resolving via the contract interface returns the same instance as resolving via the string key. This enables type-hinted constructor injection using the interface types.

**Diagram: Contract → String Key → Concrete Instance**

```mermaid
graph LR
    subgraph "Contracts Namespace"
        CI1["Contracts\\MetaTags"]
        CI2["Contracts\\OpenGraph"]
        CI3["Contracts\\TwitterCards"]
        CI4["Contracts\\JsonLd"]
        CI5["Contracts\\JsonLdMulti"]
        CI6["Contracts\\SEOTools"]
    end

    subgraph "String Keys (singletons)"
        SK1["'seotools.metatags'"]
        SK2["'seotools.opengraph'"]
        SK3["'seotools.twitter'"]
        SK4["'seotools.json-ld'"]
        SK5["'seotools.json-ld-multi'"]
        SK6["'seotools'"]
    end

    subgraph "Concrete Classes"
        CC1["SEOMeta"]
        CC2["OpenGraph"]
        CC3["TwitterCards"]
        CC4["JsonLd"]
        CC5["JsonLdMulti"]
        CC6["SEOTools"]
    end

    CI1 -->|"bind alias"| SK1 -->|"singleton"| CC1
    CI2 -->|"bind alias"| SK2 -->|"singleton"| CC2
    CI3 -->|"bind alias"| SK3 -->|"singleton"| CC3
    CI4 -->|"bind alias"| SK4 -->|"singleton"| CC4
    CI5 -->|"bind alias"| SK5 -->|"singleton"| CC5
    CI6 -->|"bind alias"| SK6 -->|"singleton"| CC6
```

Sources: [src/SEOTools/Providers/SEOToolsServiceProvider.php:91-96]()

---

## `boot()` — Configuration & Framework Branch

The `boot()` method [src/SEOTools/Providers/SEOToolsServiceProvider.php:45-58]() handles config publication and loading. It branches on whether the running framework is Lumen.

**Lumen detection** uses `isLumen()` [src/SEOTools/Providers/SEOToolsServiceProvider.php:123-126](), which checks if the string `'Lumen'` appears in `$this->app->version()`.

| Framework | Action |
|---|---|
| **Lumen** | Calls `$this->app->configure('seotools')` to load the config file |
| **Laravel** | Calls `$this->publishes([...])` to register the config file for `vendor:publish` |
| **Both** | Calls `$this->mergeConfigFrom(...)` to merge package defaults into `config('seotools')` |

The source config file path is `src/resources/config/seotools.php`, resolved relative to the provider file [src/SEOTools/Providers/SEOToolsServiceProvider.php:47]().

`mergeConfigFrom` ensures that if an application has only partially overridden `seotools.php`, the missing keys are filled in from the package's bundled defaults.

Sources: [src/SEOTools/Providers/SEOToolsServiceProvider.php:45-58](), [src/SEOTools/Providers/SEOToolsServiceProvider.php:123-126]()

---

## Full Provider Lifecycle Diagram

**Diagram: SEOToolsServiceProvider Lifecycle**

```mermaid
sequenceDiagram
    participant "Laravel/Lumen" as App
    participant "SEOToolsServiceProvider" as SP
    participant "Service Container" as C
    participant "seotools.php" as Cfg

    Note over App,SP: Provider is deferred until a listed binding is resolved
    App->>SP: "register()"
    SP->>C: "singleton('seotools.metatags') → new SEOMeta(Config(seotools.meta))"
    SP->>C: "singleton('seotools.opengraph') → new OpenGraph(seotools.opengraph)"
    SP->>C: "singleton('seotools.twitter') → new TwitterCards(seotools.twitter.defaults)"
    SP->>C: "singleton('seotools.json-ld') → new JsonLd(seotools.json-ld.defaults)"
    SP->>C: "singleton('seotools.json-ld-multi') → new JsonLdMulti(seotools.json-ld.defaults)"
    SP->>C: "singleton('seotools') → new SEOTools()"
    SP->>C: "bind(Contracts\\MetaTags → 'seotools.metatags')"
    SP->>C: "bind(Contracts\\OpenGraph → 'seotools.opengraph')"
    SP->>C: "bind(Contracts\\TwitterCards → 'seotools.twitter')"
    SP->>C: "bind(Contracts\\JsonLd → 'seotools.json-ld')"
    SP->>C: "bind(Contracts\\JsonLdMulti → 'seotools.json-ld-multi')"
    SP->>C: "bind(Contracts\\SEOTools → 'seotools')"
    App->>SP: "boot()"
    SP->>SP: "isLumen()?"
    alt "Lumen"
        SP->>Cfg: "app->configure('seotools')"
    else "Laravel"
        SP->>Cfg: "publishes([seotools.php → config_path])"
    end
    SP->>Cfg: "mergeConfigFrom(seotools.php, 'seotools')"
```

Sources: [src/SEOTools/Providers/SEOToolsServiceProvider.php:40-127]()

---

## Resolving Services

The bindings support three resolution methods:

| Method | Example |
|---|---|
| String key via `app()` | `app('seotools.metatags')` |
| Contract interface via `app()` | `app(Contracts\MetaTags::class)` |
| Constructor injection | `__construct(Contracts\MetaTags $meta)` |
| Facade (Laravel only) | `SEOMeta::setTitle(...)` |

Facades are not registered by the service provider itself — they are declared in `composer.json` under `extra.laravel.aliases` and auto-discovered by Laravel. See [Facades Reference](#5.3) for details.

---

## Test Coverage

`SEOToolsServiceProviderTest` [tests/SEOTools/SEOToolsServiceProviderTest.php]() verifies that each concrete class is resolvable from the container and implements its corresponding contract. The test uses a `@dataProvider` with six pairs (contract → concrete class) and asserts `instanceof` for each.

`BaseTest` [tests/SEOTools/BaseTest.php:27-30]() registers `SEOToolsServiceProvider` via Orchestra Testbench's `getPackageProviders()`, which bootstraps the provider for every test case in the suite.

Sources: [tests/SEOTools/SEOToolsServiceProviderTest.php](), [tests/SEOTools/BaseTest.php:27-30]()

---

# Page: Contracts Reference

# Contracts Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SEOTools/Contracts/JsonLd.php](src/SEOTools/Contracts/JsonLd.php)
- [src/SEOTools/Contracts/MetaTags.php](src/SEOTools/Contracts/MetaTags.php)
- [src/SEOTools/Contracts/OpenGraph.php](src/SEOTools/Contracts/OpenGraph.php)
- [src/SEOTools/Contracts/SEOFriendly.php](src/SEOTools/Contracts/SEOFriendly.php)
- [src/SEOTools/Contracts/SEOTools.php](src/SEOTools/Contracts/SEOTools.php)
- [src/SEOTools/Contracts/TwitterCards.php](src/SEOTools/Contracts/TwitterCards.php)
- [src/SEOTools/Traits/SEOTools.php](src/SEOTools/Traits/SEOTools.php)

</details>



This page catalogs every interface in the `Artesaos\SEOTools\Contracts` namespace. It documents the method signatures each contract defines and explains why the contract layer exists. This page covers **interfaces only** — for the concrete classes that implement them, see the Usage Guide (pages [3.2](#3.2)–[3.5](#3.5)); for how the service container binds contracts to implementations, see [Service Provider & Container Bindings](#5.1); for the Laravel facades that proxy to these implementations, see [Facades Reference](#5.3).

---

## Why a Contracts Layer?

Every SEO subsystem is accessed through an interface rather than directly through its concrete class. This means:

- The service container can bind any conforming class to the contract — the rest of the application never needs to change.
- Tests can substitute mock objects at the contract boundary.
- The `SEOTools` aggregator and the `SEOFriendly` entity interface both depend only on the contract types, not on any concrete class.

All contracts live under `src/SEOTools/Contracts/`.

---

## Contract-to-Implementation Map

**Contract-to-Implementation and Facade Mapping**

```mermaid
graph LR
    subgraph "Contracts (src/SEOTools/Contracts/)"
        C1["Contracts\\MetaTags"]
        C2["Contracts\\OpenGraph"]
        C3["Contracts\\TwitterCards"]
        C4["Contracts\\JsonLd"]
        C5["Contracts\\JsonLdMulti"]
        C6["Contracts\\SEOTools"]
        C7["Contracts\\SEOFriendly"]
    end

    subgraph "Implementations (src/SEOTools/)"
        I1["SEOMeta"]
        I2["OpenGraph"]
        I3["TwitterCards"]
        I4["JsonLd"]
        I5["JsonLdMulti"]
        I6["SEOTools"]
    end

    subgraph "Facades (src/SEOTools/Facades/)"
        F1["Facades\\SEOMeta"]
        F2["Facades\\OpenGraph"]
        F3["Facades\\TwitterCard"]
        F4["Facades\\JsonLd"]
        F5["Facades\\JsonLdMulti"]
        F6["Facades\\SEOTools"]
    end

    C1 -.->|"implemented by"| I1
    C2 -.->|"implemented by"| I2
    C3 -.->|"implemented by"| I3
    C4 -.->|"implemented by"| I4
    C5 -.->|"implemented by"| I5
    C6 -.->|"implemented by"| I6

    F1 -->|"proxies to seotools.metatags"| I1
    F2 -->|"proxies to seotools.opengraph"| I2
    F3 -->|"proxies to seotools.twitter"| I3
    F4 -->|"proxies to seotools.json-ld"| I4
    F5 -->|"proxies to seotools.json-ld-multi"| I5
    F6 -->|"proxies to seotools"| I6
```

Sources: [src/SEOTools/Contracts/MetaTags.php:1-10](), [src/SEOTools/Contracts/OpenGraph.php:1-10](), [src/SEOTools/Contracts/TwitterCards.php:1-10](), [src/SEOTools/Contracts/JsonLd.php:1-10](), [src/SEOTools/Contracts/SEOTools.php:1-10](), [src/SEOTools/Contracts/SEOFriendly.php:1-13]()

---

## `Contracts\MetaTags`

**File:** [src/SEOTools/Contracts/MetaTags.php:49-292]()

Defines the full API for the HTML meta tags container. The constructor takes a `\Illuminate\Config\Repository` instance so that configuration defaults are injected at construction time.

### Method Reference

| Method | Signature | Returns | Description |
|---|---|---|---|
| `__construct` | `__construct(Config $config)` | `void` | Accepts an Illuminate config repository |
| `generate` | `generate($minify = false)` | `string` | Renders all meta tags as HTML |
| `setTitle` | `setTitle($title, $appendDefault = true)` | `static` | Sets page title; optionally appends the default title |
| `setTitleDefault` | `setTitleDefault($default)` | `static` | Sets the fallback/default title string |
| `setTitleSeparator` | `setTitleSeparator($separator)` | `static` | Sets the separator string between title and default |
| `setDescription` | `setDescription($description)` | `static` | Sets the meta description |
| `setKeywords` | `setKeywords($keywords)` | `static` | Replaces keyword list; accepts string or array |
| `addKeyword` | `addKeyword($keyword)` | `static` | Appends one or more keywords |
| `addMeta` | `addMeta($meta, $value = null, $name = 'name')` | `static` | Adds a custom meta tag by name/value pair |
| `removeMeta` | `removeMeta($key)` | `static` | Removes a meta tag by key |
| `setCanonical` | `setCanonical($url)` | `static` | Sets the canonical URL |
| `setPrev` | `setPrev($url)` | `static` | Sets the `rel=prev` pagination link |
| `setNext` | `setNext($url)` | `static` | Sets the `rel=next` pagination link |
| `addAlternateLanguage` | `addAlternateLanguage($lang, $url)` | `static` | Adds one hreflang alternate |
| `addAlternateLanguages` | `addAlternateLanguages(array $languages)` | `static` | Adds multiple hreflang alternates |
| `setAlternateLanguage` | `setAlternateLanguage($lang, $url)` | `static` | Replaces hreflang alternate for a language |
| `setAlternateLanguages` | `setAlternateLanguages(array $languages)` | `static` | Replaces all hreflang alternates |
| `getTitle` | `getTitle()` | `string` | Returns the fully formatted title string |
| `getTitleSession` | `getTitleSession()` | `string` | Returns the raw title that was set |
| `getTitleSeparator` | `getTitleSeparator()` | `string` | Returns the current separator |
| `getMetatags` | `getMetatags()` | `array` | Returns all registered meta tag entries |
| `getKeywords` | `getKeywords()` | `array` | Returns the keyword list |
| `getDescription` | `getDescription()` | `string\|null` | Returns the meta description |
| `getCanonical` | `getCanonical()` | `string` | Returns the canonical URL |
| `getPrev` | `getPrev()` | `string` | Returns the prev URL |
| `getNext` | `getNext()` | `string` | Returns the next URL |
| `getAlternateLanguages` | `getAlternateLanguages()` | `array` | Returns all hreflang entries |
| `getDefaultTitle` | `getDefaultTitle()` | `string` | Returns the default title string |
| `reset` | `reset()` | `void` | Clears all data |

Sources: [src/SEOTools/Contracts/MetaTags.php:49-292]()

---

## `Contracts\OpenGraph`

**File:** [src/SEOTools/Contracts/OpenGraph.php:60-278]()

Defines the API for the `og:*` meta tag container. The constructor takes a plain array of default configuration values.

> **Note:** The `og:` namespace prefix must be declared on the HTML element manually. See [Open Graph Tags](#3.3) for the required `<html prefix="og: http://ogp.me/ns#">` declaration.

### Method Reference

| Method | Signature | Returns | Description |
|---|---|---|---|
| `__construct` | `__construct(array $config = [])` | `void` | Accepts array of default OG values |
| `generate` | `generate($minify = false)` | `string` | Renders all `og:*` tags as HTML |
| `addProperty` | `addProperty($key, $value)` | `static` | Adds or updates a single OG property |
| `removeProperty` | `removeProperty($key)` | `static` | Removes an OG property by key |
| `addImage` | `addImage($url, $attributes = [])` | `static` | Adds an image with optional width/height/alt attributes |
| `addImages` | `addImages(array $urls)` | `static` | Adds multiple images |
| `setTitle` | `setTitle($title)` | `static` | Sets `og:title` |
| `setDescription` | `setDescription($description)` | `static` | Sets `og:description` |
| `setUrl` | `setUrl($url)` | `static` | Sets `og:url` |
| `setSiteName` | `setSiteName($name)` | `static` | Sets `og:site_name` |
| `setType` | `setType($type = null)` | `static` | Sets `og:type` |
| `setArticle` | `setArticle($attributes = [])` | `static` | Sets `article:*` namespace properties |
| `setProfile` | `setProfile($attributes = [])` | `static` | Sets `profile:*` namespace properties |
| `setBook` | `setBook($attributes = [])` | `static` | Sets `book:*` namespace properties |
| `setMusicSong` | `setMusicSong($attributes = [])` | `static` | Sets `music:*` properties for a song |
| `setMusicAlbum` | `setMusicAlbum($attributes = [])` | `static` | Sets `music:*` properties for an album |
| `setMusicPlaylist` | `setMusicPlaylist($attributes = [])` | `static` | Sets `music:*` properties for a playlist |
| `setMusicRadioStation` | `setMusicRadioStation($attributes = [])` | `static` | Sets `music:*` properties for a radio station |
| `setVideoMovie` | `setVideoMovie($attributes = [])` | `static` | Sets `video:*` properties for a movie |
| `setVideoEpisode` | `setVideoEpisode($attributes = [])` | `static` | Sets `video:*` properties for an episode |
| `setVideoTVShow` | `setVideoTVShow($attributes = [])` | `static` | Sets `video:*` properties for a TV show |
| `setVideoOther` | `setVideoOther($attributes = [])` | `static` | Sets `video:*` properties for other video content |
| `addVideo` | `addVideo($source = null, $attributes = [])` | `static` | Adds a video file reference with attributes |
| `addAudio` | `addAudio($source = null, $attributes = [])` | `static` | Adds an audio file reference with attributes |

Sources: [src/SEOTools/Contracts/OpenGraph.php:60-278]()

---

## `Contracts\TwitterCards`

**File:** [src/SEOTools/Contracts/TwitterCards.php:45-122]()

Defines the API for the `twitter:*` meta tag container. The constructor takes an array of default values (matching the `twitter.defaults` config key).

### Method Reference

| Method | Signature | Returns | Description |
|---|---|---|---|
| `__construct` | `__construct(array $defaults = [])` | `void` | Accepts array of default Twitter Card values |
| `generate` | `generate($minify = false)` | `string` | Renders all `twitter:*` tags as HTML |
| `addValue` | `addValue($key, $value)` | `static` | Adds an arbitrary `twitter:*` property |
| `setType` | `setType($type)` | `static` | Sets `twitter:card` type (e.g. `summary`, `summary_large_image`) |
| `setTitle` | `setTitle($title)` | `static` | Sets `twitter:title` |
| `setSite` | `setSite($site)` | `static` | Sets `twitter:site` (the `@username`) |
| `setDescription` | `setDescription($description)` | `static` | Sets `twitter:description` |
| `setUrl` | `setUrl($url)` | `static` | Sets `twitter:url` |
| `setImage` | `setImage($image)` | `static` | Sets a single image (preferred method) |
| `addImage` | `addImage($image)` | `static` | Appends an image |
| `setImages` | `setImages($images)` | `static` | Replaces image list (deprecated in favor of `setImage`) |

Sources: [src/SEOTools/Contracts/TwitterCards.php:45-122]()

---

## `Contracts\JsonLd`

**File:** [src/SEOTools/Contracts/JsonLd.php:49-135]()

Defines the API for a single JSON-LD `<script type="application/ld+json">` block. The constructor takes an array of defaults (matching the `json-ld.defaults` config key). The `@context` value is always fixed to `https://schema.org` by the implementation.

### Method Reference

| Method | Signature | Returns | Description |
|---|---|---|---|
| `__construct` | `__construct(array $defaults = [])` | `void` | Accepts array of default JSON-LD values |
| `generate` | `generate($minify = false)` | `string` | Renders the `<script>` block as HTML |
| `isEmpty` | `isEmpty()` | `static` | Returns truthy if all properties are unset |
| `setType` | `setType($type)` | `static` | Sets `@type` (e.g. `WebPage`, `Article`) |
| `setTitle` | `setTitle($title)` | `static` | Sets `name` property |
| `setSite` | `setSite($site)` | `static` | Sets the site/publisher value |
| `setDescription` | `setDescription($description)` | `static` | Sets `description` property |
| `setUrl` | `setUrl($url)` | `static` | Sets `url`; accepts `false` (omit), `null` (current URL), or a string |
| `addImage` | `addImage($image)` | `static` | Appends an image (string URL or array with image properties) |
| `setImages` | `setImages($images)` | `static` | Replaces image list |
| `addValue` | `addValue($key, $value)` | `static` | Adds an arbitrary Schema.org property |
| `addValues` | `addValues(array $values)` | `static` | Adds multiple Schema.org properties at once |

Sources: [src/SEOTools/Contracts/JsonLd.php:49-135]()

---

## `Contracts\JsonLdMulti`

The `JsonLdMulti` contract is not listed separately in the source files provided, but it is referenced in `Contracts\SEOTools` and bound in the service container under `seotools.json-ld-multi`. It extends or mirrors the `JsonLd` interface with additional methods for managing multiple JSON-LD blocks on a single page: `newJsonLd()` to start a new block, and `select(int $index)` to switch the active block. See [JSON-LD Structured Data](#3.5) for usage details.

---

## `Contracts\SEOTools`

**File:** [src/SEOTools/Contracts/SEOTools.php:73-154]()

Defines the API for the unified SEO aggregator. Its methods fan operations out to all subsystem contracts simultaneously. It also exposes accessor methods (`metatags()`, `opengraph()`, etc.) that return the underlying contract instances for direct, per-subsystem access.

### Method Reference

| Method | Signature | Returns | Description |
|---|---|---|---|
| `metatags` | `metatags()` | `Contracts\MetaTags` | Returns the MetaTags subsystem |
| `opengraph` | `opengraph()` | `Contracts\OpenGraph` | Returns the OpenGraph subsystem |
| `twitter` | `twitter()` | `Contracts\TwitterCards` | Returns the TwitterCards subsystem |
| `jsonLd` | `jsonLd()` | `Contracts\JsonLd` | Returns the JsonLd subsystem |
| `jsonLdMulti` | `jsonLdMulti()` | `Contracts\JsonLdMulti` | Returns the JsonLdMulti subsystem |
| `setTitle` | `setTitle($title, $appendDefault = true)` | `static` | Propagates title to all subsystems |
| `setDescription` | `setDescription($description)` | `static` | Propagates description to SEOMeta and OpenGraph |
| `setCanonical` | `setCanonical($url)` | `static` | Propagates canonical URL to SEOMeta |
| `addImages` | `addImages($urls)` | `static` | Propagates images to OpenGraph, TwitterCards, JsonLdMulti |
| `getTitle` | `getTitle($session = false)` | `string` | Reads current title from the MetaTags subsystem |
| `generate` | `generate($minify = false)` | `string` | Calls `generate()` on all subsystems and concatenates output |

Sources: [src/SEOTools/Contracts/SEOTools.php:73-154]()

---

## `Contracts\SEOFriendly`

**File:** [src/SEOTools/Contracts/SEOFriendly.php:5-13]()

A single-method interface intended for model or entity classes that can self-describe their own SEO data. When implemented on a model, the model receives a `SEOTools` contract instance and calls setters on it directly.

### Method Reference

| Method | Signature | Returns | Description |
|---|---|---|---|
| `loadSEO` | `loadSEO(SEOTools $SEOTools)` | `void` | Called by the controller trait to populate SEO data from the entity |

The `Traits\SEOTools` trait [src/SEOTools/Traits/SEOTools.php:22-29]() provides a `loadSEO(SEOFriendly $friendly)` helper method that passes the resolved `seotools` binding into `$friendly->loadSEO()`. For full usage details, see [SEOTools Trait & SEOFriendly Interface](#4.2).

Sources: [src/SEOTools/Contracts/SEOFriendly.php:1-13](), [src/SEOTools/Traits/SEOTools.php:1-30]()

---

## Dependency Flow Between Contracts

**How contracts depend on each other at runtime**

```mermaid
graph TD
    SEOT["Contracts\\SEOTools"]
    MT["Contracts\\MetaTags"]
    OG["Contracts\\OpenGraph"]
    TC["Contracts\\TwitterCards"]
    JL["Contracts\\JsonLd"]
    JLM["Contracts\\JsonLdMulti"]
    SF["Contracts\\SEOFriendly"]
    TRAIT["Traits\\SEOTools\n(loadSEO helper)"]

    SEOT -->|"metatags() returns"| MT
    SEOT -->|"opengraph() returns"| OG
    SEOT -->|"twitter() returns"| TC
    SEOT -->|"jsonLd() returns"| JL
    SEOT -->|"jsonLdMulti() returns"| JLM

    SF -->|"loadSEO(SEOTools \$SEOTools)"| SEOT
    TRAIT -->|"calls \$friendly->loadSEO(\$SEO)"| SF
    TRAIT -->|"resolves app(seotools)"| SEOT
```

Sources: [src/SEOTools/Contracts/SEOTools.php:73-99](), [src/SEOTools/Contracts/SEOFriendly.php:1-13](), [src/SEOTools/Traits/SEOTools.php:1-30]()

---

## Constructor Signatures Summary

Each contract dictates how its implementation must be constructed. This determines how the service provider instantiates them.

| Contract | Constructor Parameter | Config Key Passed |
|---|---|---|
| `MetaTags` | `Config $config` (Illuminate repository) | `seotools.meta` |
| `OpenGraph` | `array $config = []` | `seotools.opengraph` |
| `TwitterCards` | `array $defaults = []` | `seotools.twitter.defaults` |
| `JsonLd` | `array $defaults = []` | `seotools.json-ld.defaults` |
| `JsonLdMulti` | `array $defaults = []` | `seotools.json-ld.defaults` |
| `SEOTools` | *(no constructor in contract)* | resolves subsystems from container |
| `SEOFriendly` | *(no constructor defined)* | N/A |

Sources: [src/SEOTools/Contracts/MetaTags.php:56-57](), [src/SEOTools/Contracts/OpenGraph.php:65-66](), [src/SEOTools/Contracts/TwitterCards.php:49-50](), [src/SEOTools/Contracts/JsonLd.php:53-54]()

---

# Page: Facades Reference

# Facades Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.travis.yml](.travis.yml)
- [composer.json](composer.json)
- [src/SEOTools/Facades/JsonLd.php](src/SEOTools/Facades/JsonLd.php)
- [src/SEOTools/Facades/JsonLdMulti.php](src/SEOTools/Facades/JsonLdMulti.php)
- [src/SEOTools/Facades/OpenGraph.php](src/SEOTools/Facades/OpenGraph.php)
- [src/SEOTools/Facades/SEOMeta.php](src/SEOTools/Facades/SEOMeta.php)
- [src/SEOTools/Facades/SEOTools.php](src/SEOTools/Facades/SEOTools.php)
- [src/SEOTools/Facades/TwitterCard.php](src/SEOTools/Facades/TwitterCard.php)

</details>



This page documents the six Laravel facades provided by the `artesaos/seotools` package. It covers the facade class names, their container accessor strings, the short aliases registered automatically via Laravel's package auto-discovery, and the method signatures declared on each facade.

**Scope note:** Facades are a Laravel-only feature and are not available in Lumen. For Lumen usage, resolve services directly from the container via `app('seotools.metatags')` etc. See the Lumen setup details on page [2.2](#2.2). For the underlying contract interfaces that each facade proxies, see [5.2](#5.2). For the container bindings these accessors resolve against, see [5.1](#5.1).

---

## How Facades Work in This Package

Each facade extends `Illuminate\Support\Facades\Facade` and implements a single method, `getFacadeAccessor()`, which returns a named string binding from the Laravel service container. The container resolves that string to a singleton implementation class.

**Diagram: Facade → Container Accessor → Implementation class**

```mermaid
graph LR
    subgraph "Facades (src/SEOTools/Facades/)"
        F1["Facades\\SEOMeta"]
        F2["Facades\\OpenGraph"]
        F3["Facades\\TwitterCard"]
        F4["Facades\\JsonLd"]
        F5["Facades\\JsonLdMulti"]
        F6["Facades\\SEOTools"]
    end

    subgraph "Container Accessor Strings"
        A1["'seotools.metatags'"]
        A2["'seotools.opengraph'"]
        A3["'seotools.twitter'"]
        A4["'seotools.json-ld'"]
        A5["'seotools.json-ld-multi'"]
        A6["'seotools'"]
    end

    subgraph "Concrete Implementations (src/SEOTools/)"
        I1["SEOMeta"]
        I2["OpenGraph"]
        I3["TwitterCards"]
        I4["JsonLd"]
        I5["JsonLdMulti"]
        I6["SEOTools"]
    end

    F1 -->|"getFacadeAccessor()"| A1
    F2 -->|"getFacadeAccessor()"| A2
    F3 -->|"getFacadeAccessor()"| A3
    F4 -->|"getFacadeAccessor()"| A4
    F5 -->|"getFacadeAccessor()"| A5
    F6 -->|"getFacadeAccessor()"| A6

    A1 -->|"singleton"| I1
    A2 -->|"singleton"| I2
    A3 -->|"singleton"| I3
    A4 -->|"singleton"| I4
    A5 -->|"singleton"| I5
    A6 -->|"singleton"| I6
```

Sources: [src/SEOTools/Facades/SEOMeta.php:41-50](), [src/SEOTools/Facades/OpenGraph.php:36-45](), [src/SEOTools/Facades/TwitterCard.php:23-32](), [src/SEOTools/Facades/JsonLd.php:23-32](), [src/SEOTools/Facades/JsonLdMulti.php:25-34](), [src/SEOTools/Facades/SEOTools.php:24-33]()

---

## Registered Aliases

Laravel auto-discovery reads the `extra.laravel.aliases` section of `composer.json` and registers short class aliases in the global namespace. These aliases are active in any Laravel 5.5+ application without manual registration.

| Short Alias | Full Facade Class |
|---|---|
| `SEOMeta` | `Artesaos\SEOTools\Facades\SEOMeta` |
| `OpenGraph` | `Artesaos\SEOTools\Facades\OpenGraph` |
| `Twitter` | `Artesaos\SEOTools\Facades\TwitterCard` |
| `JsonLd` | `Artesaos\SEOTools\Facades\JsonLd` |
| `SEO` | `Artesaos\SEOTools\Facades\SEOTools` |

**Note:** `JsonLdMulti` has no alias entry in `composer.json`. It must be referenced by its full class name `Artesaos\SEOTools\Facades\JsonLdMulti` or resolved directly from the container.

**Note:** The `TwitterCard` facade is aliased as `Twitter`, not `TwitterCard`.

Sources: [composer.json:48-60]()

---

## Facade Quick-Reference

**Diagram: Short alias → Facade class → accessor → contract**

```mermaid
graph LR
    subgraph "Short Aliases (global namespace)"
        AL1["SEOMeta"]
        AL2["OpenGraph"]
        AL3["Twitter"]
        AL4["JsonLd"]
        AL5["(none)"]
        AL6["SEO"]
    end

    subgraph "Facade Classes"
        F1["Facades\\SEOMeta"]
        F2["Facades\\OpenGraph"]
        F3["Facades\\TwitterCard"]
        F4["Facades\\JsonLd"]
        F5["Facades\\JsonLdMulti"]
        F6["Facades\\SEOTools"]
    end

    subgraph "Contracts"
        C1["Contracts\\MetaTags"]
        C2["Contracts\\OpenGraph"]
        C3["Contracts\\TwitterCards"]
        C4["Contracts\\JsonLd"]
        C5["Contracts\\JsonLdMulti"]
        C6["Contracts\\SEOTools"]
    end

    AL1 --> F1
    AL2 --> F2
    AL3 --> F3
    AL4 --> F4
    AL5 --> F5
    AL6 --> F6

    F1 -.->|"@see"| C1
    F2 -.->|"@see"| C2
    F3 -.->|"@see"| C3
    F4 -.->|"@see"| C4
    F5 -.->|"@see"| C5
    F6 -.->|"@see"| C6
```

Sources: [composer.json:53-59](), [src/SEOTools/Facades/SEOMeta.php:8-10](), [src/SEOTools/Facades/OpenGraph.php:8-10](), [src/SEOTools/Facades/TwitterCard.php:8-10](), [src/SEOTools/Facades/JsonLd.php:8-10](), [src/SEOTools/Facades/JsonLdMulti.php:8-10](), [src/SEOTools/Facades/SEOTools.php:8-10]()

---

## Individual Facade Details

### `Facades\SEOMeta`

**File:** [src/SEOTools/Facades/SEOMeta.php]()  
**Accessor:** `'seotools.metatags'`  
**Short alias:** `SEOMeta`  
**See contract:** `Artesaos\SEOTools\Contracts\MetaTags`

| Method Signature | Return Type |
|---|---|
| `generate(bool $minify = false)` | `string` |
| `setTitle(string $title, bool $appendDefault = true)` | `Contracts\MetaTags` |
| `setTitleDefault(string $default)` | `Contracts\MetaTags` |
| `setTitleSeparator(string $separator)` | `Contracts\MetaTags` |
| `setDescription(string $description)` | `Contracts\MetaTags` |
| `setKeywords(string\|array $keywords)` | `Contracts\MetaTags` |
| `addKeyword(string\|array $keyword)` | `Contracts\MetaTags` |
| `addMeta(string\|array $meta, string\|null $value = null, string $name = 'name')` | `Contracts\MetaTags` |
| `removeMeta(string $key)` | `Contracts\MetaTags` |
| `setCanonical(string $url)` | `Contracts\MetaTags` |
| `setPrev(string $url)` | `Contracts\MetaTags` |
| `setNext(string $url)` | `Contracts\MetaTags` |
| `addAlternateLanguage(string $lang, string $url)` | `Contracts\MetaTags` |
| `addAlternateLanguages(array $languages)` | `Contracts\MetaTags` |
| `setAlternateLanguage(string $lang, string $url)` | `Contracts\MetaTags` |
| `setAlternateLanguages(array $languages)` | `Contracts\MetaTags` |
| `getTitle()` | `string` |
| `getTitleSession()` | `string` |
| `getTitleSeparator()` | `string` |
| `getMetatags()` | `array` |
| `getKeywords()` | `array` |
| `getDescription()` | `string\|null` |
| `getCanonical()` | `string` |
| `getPrev()` | `string` |
| `getNext()` | `string` |
| `getAlternateLanguages()` | `string` |
| `getDefaultTitle()` | `string` |
| `reset()` | `void` |

Sources: [src/SEOTools/Facades/SEOMeta.php:1-50]()

---

### `Facades\OpenGraph`

**File:** [src/SEOTools/Facades/OpenGraph.php]()  
**Accessor:** `'seotools.opengraph'`  
**Short alias:** `OpenGraph`  
**See contract:** `Artesaos\SEOTools\Contracts\OpenGraph`

| Method Signature | Return Type |
|---|---|
| `generate(bool $minify = false)` | `string` |
| `addProperty(string $key, string\|array $value)` | `Contracts\OpenGraph` |
| `removeProperty(string $key)` | `Contracts\OpenGraph` |
| `addImage(string $url, array $attributes = [])` | `Contracts\OpenGraph` |
| `addImages(array $urls)` | `Contracts\OpenGraph` |
| `setTitle(string $title)` | `Contracts\OpenGraph` |
| `setDescription(string $description)` | `Contracts\OpenGraph` |
| `setUrl(string $url)` | `Contracts\OpenGraph` |
| `setSiteName(string $name)` | `Contracts\OpenGraph` |
| `setType(string\|null $type = null)` | `Contracts\OpenGraph` |
| `setArticle(array $attributes = [])` | `Contracts\OpenGraph` |
| `setProfile(array $attributes = [])` | `Contracts\OpenGraph` |
| `setBook(array $attributes = [])` | `Contracts\OpenGraph` |
| `setMusicSong(array $attributes = [])` | `Contracts\OpenGraph` |
| `setMusicAlbum(array $attributes = [])` | `Contracts\OpenGraph` |
| `setMusicPlaylist(array $attributes = [])` | `Contracts\OpenGraph` |
| `setMusicRadioStation(array $attributes = [])` | `Contracts\OpenGraph` |
| `setVideoMovie(array $attributes = [])` | `Contracts\OpenGraph` |
| `setVideoEpisode(array $attributes = [])` | `Contracts\OpenGraph` |
| `setVideoOther(array $attributes = [])` | `Contracts\OpenGraph` |
| `setVideoTVShow(array $attributes = [])` | `Contracts\OpenGraph` |
| `addVideo(string\|null $source = null, array $attributes = [])` | `Contracts\OpenGraph` |
| `addAudio(string\|null $source = null, array $attributes = [])` | `Contracts\OpenGraph` |

Sources: [src/SEOTools/Facades/OpenGraph.php:1-45]()

---

### `Facades\TwitterCard`

**File:** [src/SEOTools/Facades/TwitterCard.php]()  
**Accessor:** `'seotools.twitter'`  
**Short alias:** `Twitter`  
**See contract:** `Artesaos\SEOTools\Contracts\TwitterCards`

| Method Signature | Return Type |
|---|---|
| `generate(bool $minify = false)` | `string` |
| `addValue(string $key, string\|array $value)` | `Contracts\TwitterCards` |
| `setType(string $type)` | `Contracts\TwitterCards` |
| `setTitle(string $title)` | `Contracts\TwitterCards` |
| `setSite(string $site)` | `Contracts\TwitterCards` |
| `setDescription(string $description)` | `Contracts\TwitterCards` |
| `setUrl(string $url)` | `Contracts\TwitterCards` |
| `setImage(string\|array $images)` | `Contracts\TwitterCards` |
| `addImage(string\|array $image)` | `Contracts\TwitterCards` *(deprecated)* |
| `setImages(string\|array $images)` | `Contracts\TwitterCards` *(deprecated)* |

Sources: [src/SEOTools/Facades/TwitterCard.php:1-32]()

---

### `Facades\JsonLd`

**File:** [src/SEOTools/Facades/JsonLd.php]()  
**Accessor:** `'seotools.json-ld'`  
**Short alias:** `JsonLd`  
**See contract:** `Artesaos\SEOTools\Contracts\JsonLd`

| Method Signature | Return Type |
|---|---|
| `generate(bool $minify = false)` | `string` |
| `isEmpty()` | `bool` |
| `addValue(string $key, string\|array $value)` | `Contracts\JsonLd` |
| `addValues(array $values)` | `Contracts\JsonLd` |
| `setType(string $type)` | `Contracts\JsonLd` |
| `setTitle(string $title)` | `Contracts\JsonLd` |
| `setSite(string $site)` | `Contracts\JsonLd` |
| `setDescription(string $description)` | `Contracts\JsonLd` |
| `setUrl(string\|null\|bool $url)` | `Contracts\JsonLd` |
| `addImage(string\|array $image)` | `Contracts\JsonLd` |
| `setImages(string\|array $images)` | `Contracts\JsonLd` |

Sources: [src/SEOTools/Facades/JsonLd.php:1-32]()

---

### `Facades\JsonLdMulti`

**File:** [src/SEOTools/Facades/JsonLdMulti.php]()  
**Accessor:** `'seotools.json-ld-multi'`  
**Short alias:** *(none — must use full class name)*  
**See contract:** `Artesaos\SEOTools\Contracts\JsonLdMulti`

| Method Signature | Return Type |
|---|---|
| `generate(bool $minify = false)` | `string` |
| `newJsonLd()` | `Contracts\JsonLdMulti` |
| `isEmpty()` | `Contracts\JsonLdMulti` |
| `select(int $index)` | `Contracts\JsonLdMulti` |
| `addValue(string $key, string\|array $value)` | `Contracts\JsonLdMulti` |
| `addValues(array $values)` | `Contracts\JsonLdMulti` |
| `setType(string $type)` | `Contracts\JsonLdMulti` |
| `setTitle(string $title)` | `Contracts\JsonLdMulti` |
| `setSite(string $site)` | `Contracts\JsonLdMulti` |
| `setDescription(string $description)` | `Contracts\JsonLdMulti` |
| `setUrl(string\|null\|bool $url)` | `Contracts\JsonLdMulti` |
| `addImage(array\|string $image)` | `Contracts\JsonLdMulti` |
| `setImages(string\|array $images)` | `Contracts\JsonLdMulti` |

Sources: [src/SEOTools/Facades/JsonLdMulti.php:1-34]()

---

### `Facades\SEOTools`

**File:** [src/SEOTools/Facades/SEOTools.php]()  
**Accessor:** `'seotools'`  
**Short alias:** `SEO`  
**See contract:** `Artesaos\SEOTools\Contracts\SEOTools`

This facade is the unified orchestrator. Its setter methods fan out to all sub-components simultaneously (see page [3.1](#3.1)). It also exposes accessor methods to retrieve individual component instances for direct manipulation.

| Method Signature | Return Type |
|---|---|
| `generate(bool $minify = false)` | `string` |
| `metatags()` | `Contracts\MetaTags` |
| `opengraph()` | `Contracts\OpenGraph` |
| `twitter()` | `Contracts\TwitterCards` |
| `jsonLd()` | `Contracts\JsonLd` |
| `jsonLdMulti()` | `Contracts\JsonLdMulti` |
| `setTitle(string $title, bool $appendDefault = true)` | `Contracts\SEOTools` |
| `setDescription(string $description)` | `Contracts\SEOTools` |
| `setCanonical(string $url)` | `Contracts\SEOTools` |
| `addImages(array\|string $urls)` | `Contracts\SEOTools` |
| `getTitle(bool $session = false)` | `string` |

Sources: [src/SEOTools/Facades/SEOTools.php:1-33]()

---

## Lumen Compatibility Note

Facades depend on `Illuminate\Support\Facades\Facade`, which requires the Laravel application foundation. In Lumen, this is not available by default. Use the service container directly instead:

```
app('seotools.metatags')   // SEOMeta
app('seotools.opengraph')  // OpenGraph
app('seotools.twitter')    // TwitterCards
app('seotools.json-ld')    // JsonLd
app('seotools.json-ld-multi') // JsonLdMulti
app('seotools')            // SEOTools
```

For details on Lumen setup, see page [2.2](#2.2).

---

## Summary Table

| Facade Class | Short Alias | Accessor String | Proxies To |
|---|---|---|---|
| `Facades\SEOMeta` | `SEOMeta` | `seotools.metatags` | `SEOMeta` (impl) |
| `Facades\OpenGraph` | `OpenGraph` | `seotools.opengraph` | `OpenGraph` (impl) |
| `Facades\TwitterCard` | `Twitter` | `seotools.twitter` | `TwitterCards` (impl) |
| `Facades\JsonLd` | `JsonLd` | `seotools.json-ld` | `JsonLd` (impl) |
| `Facades\JsonLdMulti` | *(none)* | `seotools.json-ld-multi` | `JsonLdMulti` (impl) |
| `Facades\SEOTools` | `SEO` | `seotools` | `SEOTools` (impl) |

Sources: [composer.json:48-60](), [src/SEOTools/Facades/SEOMeta.php:46-49](), [src/SEOTools/Facades/OpenGraph.php:41-44](), [src/SEOTools/Facades/TwitterCard.php:28-31](), [src/SEOTools/Facades/JsonLd.php:28-31](), [src/SEOTools/Facades/JsonLdMulti.php:30-33](), [src/SEOTools/Facades/SEOTools.php:29-32]()

---

# Page: Development & Testing

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.travis.yml](.travis.yml)
- [composer.json](composer.json)
- [phpunit.xml.dist](phpunit.xml.dist)
- [tests/SEOTools/BaseTest.php](tests/SEOTools/BaseTest.php)
- [tests/SEOTools/JsonLdMultiTest.php](tests/SEOTools/JsonLdMultiTest.php)
- [tests/SEOTools/JsonLdTest.php](tests/SEOTools/JsonLdTest.php)
- [tests/SEOTools/OpenGraphTest.php](tests/SEOTools/OpenGraphTest.php)
- [tests/SEOTools/SEOMetaTest.php](tests/SEOTools/SEOMetaTest.php)
- [tests/SEOTools/SEOToolsServiceProviderTest.php](tests/SEOTools/SEOToolsServiceProviderTest.php)
- [tests/SEOTools/TwitterCardsTest.php](tests/SEOTools/TwitterCardsTest.php)

</details>



This page covers the development environment requirements, test suite structure, and CI pipeline for the `artesaos/seotools` package. It is focused on contributors and maintainers who need to run or extend the test suite. For documentation on the package's API or architecture, see the [Usage Guide](#3) and [Architecture & Internals](#5).

---

## Requirements

The package separates runtime dependencies from development dependencies in [composer.json]().

| Dependency | Runtime | Dev |
|---|---|---|
| PHP | `^8.1` | — |
| `ext-json` | ✓ | — |
| `illuminate/config` | `^10.0 \|\| ^11.0 \|\| ^12.0` | — |
| `illuminate/support` | `^10.0 \|\| ^11.0 \|\| ^12.0` | — |
| `orchestra/testbench` | — | `^8.0 \|\| ^9.0 \|\| ^10.0` |
| `phpunit/phpunit` | — | `^9.0 \|\| ^10.0 \|\| ^11.5.3` |

Sources: [composer.json:25-34]()

---

## Local Setup

```bash
# Install all dependencies including dev
composer install

# Run the full test suite
vendor/bin/phpunit
```

PHPUnit reads its configuration from [phpunit.xml.dist]() automatically when no other config file is present. The bootstrap entry point is `vendor/autoload.php`.

Sources: [phpunit.xml.dist:1-14]()

---

## PHPUnit Configuration

[phpunit.xml.dist]() defines a single test suite named `SEOTools Test Suite`.

| Option | Value |
|---|---|
| Bootstrap | `vendor/autoload.php` |
| Colors | `true` |
| `processIsolation` | `false` |
| `stopOnFailure` | `false` |
| Suite directory | `tests/` |
| File suffix | `Test.php` |
| Excluded file | `tests/SEOTools/BaseTest.php` |

`BaseTest` is explicitly excluded from the suite because it is a shared base class, not a runnable test case on its own.

Sources: [phpunit.xml.dist:1-14]()

---

## Test Suite Structure

**Test suite layout:**

```
tests/
└── SEOTools/
    ├── BaseTest.php                      ← shared base, excluded from suite
    ├── SEOToolsServiceProviderTest.php   ← container binding verification
    ├── SEOMetaTest.php                   ← SEOMeta component tests
    ├── OpenGraphTest.php                 ← OpenGraph component tests
    ├── TwitterCardsTest.php              ← TwitterCards component tests
    ├── JsonLdTest.php                    ← JsonLd component tests
    └── JsonLdMultiTest.php               ← JsonLdMulti component tests
```

### `BaseTest` — Shared Test Infrastructure

All test classes extend `BaseTest`, which itself extends `Orchestra\Testbench\TestCase`. This provides a full Laravel application instance during each test.

**Test infrastructure diagram:**

```mermaid
graph TD
    OT["Orchestra\\Testbench\\TestCase"]
    BT["BaseTest\ntests/SEOTools/BaseTest.php"]
    SP["SEOToolsServiceProvider\n(registered via getPackageProviders)"]
    MD["makeDomDocument(string)\nreturns DOMDocument"]
    MK["Mockery::close()\ncalled in tearDown"]

    OT --> BT
    BT -->|"getPackageProviders()"| SP
    BT -->|"helper method"| MD
    BT -->|"tearDown()"| MK

    BT --> SMT["SEOMetaTest"]
    BT --> OGT["OpenGraphTest"]
    BT --> TCT["TwitterCardsTest"]
    BT --> JLT["JsonLdTest"]
    BT --> JLMT["JsonLdMultiTest"]
    BT --> SSPT["SEOToolsServiceProviderTest"]
```

Sources: [tests/SEOTools/BaseTest.php:1-43]()

Key members of `BaseTest`:

| Member | Purpose |
|---|---|
| `getPackageProviders($app)` | Registers `SEOToolsServiceProvider` into the test app |
| `makeDomDocument($string)` | Parses an HTML string into a `DOMDocument` for normalized comparison |
| `tearDown()` | Calls `Mockery::close()` to clean up any mock expectations |

Sources: [tests/SEOTools/BaseTest.php:27-42]()

---

### Component Test Classes

Each component test class resolves its subject from the Laravel service container in `setUp()`, then tests its methods directly. The container bindings used in tests are the same named bindings registered by `SEOToolsServiceProvider`.

**Test class to container binding mapping:**

```mermaid
graph LR
    subgraph "Test Classes (tests/SEOTools/)"
        SMT["SEOMetaTest"]
        OGT["OpenGraphTest"]
        TCT["TwitterCardsTest"]
        JLT["JsonLdTest"]
        JLMT["JsonLdMultiTest"]
    end

    subgraph "Service Container Bindings"
        B1["seotools.metatags → SEOMeta"]
        B2["seotools.opengraph → OpenGraph"]
        B3["seotools.twitter → TwitterCards"]
        B4["seotools.json-ld → JsonLd"]
        B5["seotools.json-ld-multi → JsonLdMulti"]
    end

    SMT -->|"app->make('seotools.metatags')"| B1
    OGT -->|"app->make('seotools.opengraph')"| B2
    TCT -->|"app->make('seotools.twitter')"| B3
    JLT -->|"app->make('seotools.json-ld')"| B4
    JLMT -->|"app->make('seotools.json-ld-multi')"| B5
```

Sources: [tests/SEOTools/SEOMetaTest.php:20-25](), [tests/SEOTools/OpenGraphTest.php:20-25](), [tests/SEOTools/TwitterCardsTest.php:20-25](), [tests/SEOTools/JsonLdTest.php:20-26](), [tests/SEOTools/JsonLdMultiTest.php:20-26]()

---

### Assertion Pattern: DOM Normalization

All component tests use a consistent DOM-based assertion approach rather than raw string comparison. This avoids failures caused by attribute ordering or whitespace differences in HTML output.

The pattern used in every test file:

1. Pass an expected HTML string and the actual `generate()` output both through `makeDomDocument()`.
2. Call `C14N()` (Canonical XML serialization) on both `DOMDocument` instances.
3. Strip newlines/carriage returns from the actual output.
4. Compare the two canonical strings with `assertEquals`.

```mermaid
sequenceDiagram
    participant T as "Test method"
    participant G as "component->generate(true)"
    participant D as "makeDomDocument()"
    participant C as "DOMDocument::C14N()"

    T->>G: "call generate()"
    G-->>T: "HTML string"
    T->>D: "parse expected HTML"
    D-->>T: "DOMDocument (expected)"
    T->>D: "parse actual HTML"
    D-->>T: "DOMDocument (actual)"
    T->>C: "expectedDom->C14N()"
    C-->>T: "canonical string"
    T->>C: "actualDom->C14N()"
    C-->>T: "canonical string"
    T->>T: "assertEquals(expected, actual)"
```

This pattern is encapsulated in the `setRightAssertion($expectedString)` helper present in each test class.

Sources: [tests/SEOTools/SEOMetaTest.php:358-364](), [tests/SEOTools/OpenGraphTest.php:65-71](), [tests/SEOTools/TwitterCardsTest.php:105-111](), [tests/SEOTools/JsonLdTest.php:190-196](), [tests/SEOTools/JsonLdMultiTest.php:195-201]()

---

### `SEOToolsServiceProviderTest`

This test verifies that all six contract-to-concrete bindings are correctly wired by `SEOToolsServiceProvider`. It uses a `@dataProvider` to assert that each concrete class is an instance of its corresponding contract interface.

| Contract | Concrete Class |
|---|---|
| `Contracts\MetaTags` | `SEOMeta` |
| `Contracts\OpenGraph` | `OpenGraph` |
| `Contracts\SEOTools` | `SEOTools` |
| `Contracts\TwitterCards` | `TwitterCards` |
| `Contracts\JsonLd` | `JsonLd` |
| `Contracts\JsonLdMulti` | `JsonLdMulti` |

The test method `test_container_are_provided` resolves each concrete class by its fully-qualified class name from `$this->app` and asserts `instanceof` against the corresponding contract.

Sources: [tests/SEOTools/SEOToolsServiceProviderTest.php:1-58]()

---

### Test Coverage by File

The following table summarizes what each test file covers:

| File | Class Under Test | Key Behaviors Tested |
|---|---|---|
| `SEOMetaTest.php` | `SEOMeta` | `setTitle`, `setDescription`, `setKeywords`, `addKeyword`, `addMeta`, `removeMeta`, `setCanonical`, `setAmpHtml`, `setNext`, `setPrev`, `addAlternateLanguage`, `setRobots`, `reset`, canonical modes (`null`/`full`/`current`), UTF-8 handling, `notranslate` class |
| `OpenGraphTest.php` | `OpenGraph` | `setTitle`, `setDescription`, `setUrl`, `setType`, `setArticle` with array tags |
| `TwitterCardsTest.php` | `TwitterCards` | `setTitle`, `setSite`, `setUrl`, `setDescription`, `setType`, `setImage`, `setImages`, HTML entity cleaning |
| `JsonLdTest.php` | `JsonLd` | `setTitle`, `setSite`, `setUrl`, `setDescription`, `setType`, `setImages`, `setImage`, `addValue`, `addValues`, nested `JsonLd` objects in `addValue`, `isEmpty` |
| `JsonLdMultiTest.php` | `JsonLdMulti` | All `JsonLd` operations + `newJsonLd`, `select`, multiple `<script>` block output, `isEmpty` |
| `SEOToolsServiceProviderTest.php` | `SEOToolsServiceProvider` | Container bindings for all six singletons |

Sources: [tests/SEOTools/SEOMetaTest.php:1-414](), [tests/SEOTools/OpenGraphTest.php:1-73](), [tests/SEOTools/TwitterCardsTest.php:1-112](), [tests/SEOTools/JsonLdTest.php:1-197](), [tests/SEOTools/JsonLdMultiTest.php:1-202](), [tests/SEOTools/SEOToolsServiceProviderTest.php:1-58]()

---

## CI Pipeline

The GitHub Actions workflow at [.github/workflows/tests.yml]() runs on every `push` and `pull_request` event.

### Version Matrix

The matrix tests all combinations of supported PHP and Laravel versions, with specific exclusions where compatibility does not hold.

```mermaid
graph TD
    subgraph "PHP Versions"
        P81["PHP 8.1"]
        P82["PHP 8.2"]
        P83["PHP 8.3"]
    end

    subgraph "Laravel + Testbench"
        L10["Laravel 10.*\ntestbench 8.*"]
        L11["Laravel 11.*\ntestbench 9.*"]
        L12["Laravel 12.*\ntestbench 10.*"]
    end

    P81 --> L10
    P82 --> L10
    P82 --> L11
    P82 --> L12
    P83 --> L10
    P83 --> L11
    P83 --> L12

    P81 -. "excluded" .-> L11
    P81 -. "excluded" .-> L12
```

| PHP | Laravel 10 | Laravel 11 | Laravel 12 |
|---|---|---|---|
| 8.1 | ✓ | ✗ | ✗ |
| 8.2 | ✓ | ✓ | ✓ |
| 8.3 | ✓ | ✓ | ✓ |

The `dependency-version` is fixed to `prefer-stable` for all matrix entries.

Sources: [.github/workflows/tests.yml:1-51]()

### Workflow Steps

Each matrix job runs the following steps:

1. **Checkout** — `actions/checkout@v4`
2. **Setup PHP** — `shivammathur/setup-php@v2`, with `error_reporting=E_ALL`, `composer:v2`, no coverage driver
3. **Install dependencies** — Runs `composer require` to pin the correct `laravel/framework` and `orchestra/testbench` versions, then `composer update`
4. **Execute tests** — `vendor/bin/phpunit`

Sources: [.github/workflows/tests.yml:35-50]()

---

## Notes on the `.travis.yml` File

A legacy [.travis.yml]() file exists in the repository targeting PHP 7.4, 8.0, and HHVM. This file is outdated and no longer reflects the active CI configuration. The authoritative CI pipeline is the GitHub Actions workflow described above.

Sources: [.travis.yml:1-20]()
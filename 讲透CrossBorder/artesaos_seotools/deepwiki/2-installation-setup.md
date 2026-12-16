<!-- source: DeepWiki mcp.deepwiki.com · repo artesaos/seotools · page 2 Installation & Setup · fetched 2026-11-17 -->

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


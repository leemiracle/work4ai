<!-- source: DeepWiki mcp.deepwiki.com · repo artesaos/seotools · page 5 Architecture & Internals · fetched 2026-11-17 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo dweinstein/awesome-frida · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the **awesome-frida** repository ([README.md:1-3]()): its purpose, what Frida is, and how the resource catalog is organized. It is a starting point for navigating this wiki.

- For a detailed explanation of Frida's architecture and runtime model, see [What Is Frida](#1.1).
- For the full resource catalog with per-entry documentation, see [Resource Catalog](#2).
- For contribution rules, see [Contributing](#3).

---

## What Is This Repository?

`dweinstein/awesome-frida` is a community-curated "awesome list" — a structured index of projects, libraries, tools, talks, blog posts, and community resources centered on [Frida](http://www.frida.re/), the open-source dynamic code instrumentation toolkit.

The repository contains three files:

| File | Role |
|---|---|
| `README.md` | Primary content — the curated resource list |
| `CONTRIBUTING.md` | Rules for submitting additions or deprecations |
| `LICENSE` | CC0 1.0 Universal (public domain dedication) |

Sources: [README.md:1-11](), [CONTRIBUTING.md](), [LICENSE]()

---

## What Is Frida?

As stated in [README.md:7]():

> Frida is Greasemonkey for native apps, or, put in more technical terms, it's a dynamic code instrumentation toolkit. It lets you inject snippets of JavaScript into native apps that run on Windows, Mac, Linux, iOS and Android.

In practice, Frida works by deploying a `frida-server` binary on the target device, which accepts connections from a Frida client on the developer's machine. The client injects a JavaScript agent into a running native process. Scripts may be written directly or bundled from Node.js modules using tools like `frida-compile`.

For the full technical breakdown of this architecture, see [What Is Frida](#1.1).

Sources: [README.md:5-11]()

---

## Resource Category Taxonomy

The README organizes resources into seven top-level categories. The table below maps each category to its wiki page.

| Category | Description | Wiki Page |
|---|---|---|
| **Libraries** | Reusable modules that extend or simplify Frida scripting | [Libraries](#2.1) |
| **Projects** | Script collections and integrations with other RE tools | [Projects and Scripts](#2.2) |
| **Powered by Frida** | Full tools and frameworks that use Frida as their engine | [Powered by Frida](#2.3) |
| **Talks & Papers** | Conference presentations and academic work | [Talks and Papers](#2.4) |
| **Videos & Blog Posts** | Demos, tutorials, and written guides | [Videos and Blog Posts](#2.5) |
| **Community** | Support channels, snippet sharing, social platforms | [Community](#2.6) |

Sources: [README.md:13-24]()

---

## Repository Structure Diagram

**Diagram: Repository File Layout and Relationships**

```mermaid
graph TD
    REPO["dweinstein/awesome-frida"]
    README["README.md\nPrimary content: curated resource list"]
    CONTRIB["CONTRIBUTING.md\nSubmission and deprecation rules"]
    LICENSE["LICENSE\nCC0 1.0 — public domain"]

    REPO --> README
    REPO --> CONTRIB
    REPO --> LICENSE

    README --> CAT1["Libraries\n(frida-compile, frida-trace, frida-push, ...)"]
    README --> CAT2["Projects\n(r2frida, XposedFridaBridge, IDA Pro plugin, ...)"]
    README --> CAT3["Powered by Frida\n(objection, brida, Fridump, Appmon, ...)"]
    README --> CAT4["Talks and Papers"]
    README --> CAT5["Videos and Blog Posts"]
    README --> CAT6["Community\n(Stack Overflow, CodeShare, Twitter)"]

    CONTRIB -->|"governs additions to"| README
```

Sources: [README.md:1-168](), [CONTRIBUTING.md](), [LICENSE]()

---

## Frida Ecosystem Diagram

This diagram maps the three tiers of the Frida ecosystem as represented in `README.md`: libraries that extend Frida, projects that integrate it with other tools, and full applications built on top of it.

**Diagram: README.md Ecosystem Tiers**

```mermaid
graph TD
    FRIDA["frida\nCore dynamic instrumentation engine\n(frida-server + JavaScript agent)"]

    subgraph LIBS["Libraries (README.md lines 29-43)"]
        L1["frida-compile\nBundle Node.js modules"]
        L2["frida-trace\nDeclarative API tracing"]
        L3["frida-push\nadb push frida-server automatically"]
        L4["frida-android-hooks\nAndroid method hooking"]
        L5["frida-screenshot / frida-uikit\niOS UI instrumentation"]
    end

    subgraph PROJECTS["Projects (README.md lines 48-61)"]
        P1["r2frida\nRadare2 integration"]
        P2["as0ler/frida-scripts\niOS reversing scripts"]
        P3["IDA Pro plugin\nDisassembler integration"]
        P4["XposedFridaBridge\nXposed module loader via Frida"]
    end

    subgraph POWERED["Powered by Frida (README.md lines 87-109)"]
        T1["objection\nRuntime mobile exploration"]
        T2["brida\nBurp Suite bridge"]
        T3["Fridump\nMemory dumper"]
        T4["Appmon\nRuntime security testing"]
        T5["Dexcalibur\nAndroid DBI tool"]
        T6["google/ssl_logger\nSSL traffic decryptor"]
        T7["House / Aurora\nWeb GUI analysis toolkits"]
    end

    FRIDA -->|"extended by"| LIBS
    FRIDA -->|"integrated via"| PROJECTS
    FRIDA -->|"engine for"| POWERED
```

Sources: [README.md:26-109]()

---

## Platform Coverage Summary

Many resources in the catalog target specific platforms. The table below summarizes platform coverage across the major tool categories.

| Platform | Example Libraries | Example Powered-By Tools |
|---|---|---|
| Android | `frida-android-hooks`, `frida-push`, `FridaAndroidTracer` | `Dexcalibur`, `PAPIMonitor`, `diff-gui` |
| iOS | `frida-screenshot`, `frida-uikit`, `frida-uiwebview` | `objection`, `passionfruit`, `bagbak` |
| Windows | — | `CryptoShark`, `google/tcp_killer` |
| macOS | — | `Appmon`, `CatFrida` |
| Cross-platform | `frida-compile`, `frida-trace` | `objection`, `Fridump`, `brida`, `friTap` |

Sources: [README.md:29-109]()

---

## How to Use This Wiki

| Goal | Start here |
|---|---|
| Understand Frida's architecture | [What Is Frida](#1.1) |
| Find a library for a specific task | [Libraries](#2.1) |
| Find a full tool built on Frida | [Powered by Frida](#2.3) |
| Find reverse engineering scripts | [Projects and Scripts](#2.2) |
| Learn from talks or blog posts | [Talks and Papers](#2.4) · [Videos and Blog Posts](#2.5) |
| Get community help | [Community](#2.6) |
| Add an entry to the list | [Contributing](#3) |
| Check licensing terms | [License](#4) |

---


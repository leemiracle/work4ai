<!-- source: DeepWiki mcp.deepwiki.com · repo dweinstein/awesome-frida · page 2 Resource Catalog · fetched 2026-11-16 -->

# Resource Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the full taxonomy of resources catalogued in [README.md:13-24]() and explains how each category is organized. It is the entry point for navigating the seven resource sections in the list. For background on Frida itself (the instrumentation engine that all these resources are built around), see [What Is Frida](#1.1). For instructions on submitting new entries, see [Contributing](#3).

---

## Taxonomy Overview

The `README.md` organizes resources into seven top-level categories, each anchored by an HTML `<a name="...">` tag. The table below maps each category to its anchor, its child wiki page, and the type of content it contains.

| Category | README Anchor | Child Page | Content Type |
|---|---|---|---|
| Libraries | `#libraries` | [Libraries](#2.1) | Reusable modules that extend or simplify Frida scripting |
| Projects | `#projects` | [Projects and Scripts](#2.2) | Script collections and integrations with other RE tools |
| Talks & Papers | `#talks-and-papers` | [Talks and Papers](#2.4) | Conference presentations and academic/industry research |
| Powered by Frida | `#frida-powered-by` | [Powered by Frida](#2.3) | Full applications and frameworks using Frida as their engine |
| Videos | `#videos` | [Videos and Blog Posts](#2.5) | Video demonstrations and tutorials |
| Blog Posts | `#blogs` | [Videos and Blog Posts](#2.5) | Written walkthroughs and research articles |
| Community | `#community` | [Community](#2.6) | Platforms for questions, sharing scripts, and news |

Sources: [README.md:13-24]()

---

## Category Relationships

The diagram below maps the README sections to their anchor identifiers and the child wiki pages that document them in detail.

**Diagram: README Category Structure**

```mermaid
graph TD
    README["README.md"]

    README --> LIB["\"Libraries\"\n#libraries\n→ Wiki page 2.1"]
    README --> PROJ["\"Projects\"\n#projects\n→ Wiki page 2.2"]
    README --> TALKS["\"Talks & Papers\"\n#talks-and-papers\n→ Wiki page 2.4"]
    README --> POWERED["\"Powered by Frida\"\n#frida-powered-by\n→ Wiki page 2.3"]
    README --> VIDEOS["\"Videos\"\n#videos\n→ Wiki page 2.5"]
    README --> BLOGS["\"Blog Posts\"\n#blogs\n→ Wiki page 2.5"]
    README --> COMM["\"Community\"\n#community\n→ Wiki page 2.6"]
```

Sources: [README.md:13-24](), [README.md:26-168]()

---

## Distinction Between Categories

The three code-focused categories are worth distinguishing precisely, as their boundaries can overlap:

- **Libraries** ([README.md:28-43]()): Packages you import or invoke from your own Frida scripts. Examples: `frida-compile`, `frida-trace`, `frida-push`. They extend what scripts can do but are not standalone tools.
- **Projects** ([README.md:47-62]()): Standalone scripts, script repositories, or integrations that pair Frida with another RE tool (IDA Pro, Radare2). They are ready-to-use but not full application frameworks.
- **Powered by Frida** ([README.md:86-110]()): Complete applications or frameworks that treat Frida as a backend engine. The end user typically does not write Frida scripts themselves. Examples: `objection`, `brida`, `Fridump`, `Dexcalibur`.

**Diagram: Resource Layer Model**

```mermaid
graph BT
    FRIDA["frida-core\n(Frida Runtime)"]

    subgraph LAYER1["Layer 1 — Libraries (Wiki 2.1)"]
        frida_compile["frida-compile"]
        frida_trace["frida-trace"]
        frida_push["frida-push"]
        frida_contrib["frida-contrib\n(node-frida-contrib)"]
    end

    subgraph LAYER2["Layer 2 — Projects / Scripts (Wiki 2.2)"]
        r2frida["r2frida"]
        frida_scripts_as0ler["as0ler/frida-scripts"]
        frida_scripts_0xdea["0xdea/frida-scripts"]
        XposedFridaBridge["XposedFridaBridge"]
    end

    subgraph LAYER3["Layer 3 — Powered By Frida (Wiki 2.3)"]
        objection["objection"]
        brida["brida"]
        Fridump["Fridump"]
        Dexcalibur["Dexcalibur"]
        Appmon["Appmon"]
        House["House"]
    end

    LAYER1 --> FRIDA
    LAYER2 --> FRIDA
    LAYER3 --> FRIDA
    LAYER3 --> LAYER1
```

Sources: [README.md:28-43](), [README.md:47-62](), [README.md:86-110]()

---

## Platform Coverage Summary

Resources in the catalog target a range of platforms. The table below summarizes coverage per category.

| Category | Android | iOS | Windows | macOS | Linux | Cross-Platform |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| Libraries | ✓ | ✓ | | | | ✓ |
| Projects | ✓ | ✓ | ✓ | | | ✓ |
| Powered by Frida | ✓ | ✓ | | ✓ | | ✓ |
| Videos | ✓ | ✓ | ✓ | | | |
| Blog Posts | ✓ | ✓ | | | | |

Sources: [README.md:28-145]()

---

## Deprecated Entries

The list uses strikethrough formatting (`~~entry~~`) to mark deprecated items rather than removing them. As of the current state of `README.md`, the following entries are deprecated:

| Entry | Category | Reason implied |
|---|---|---|
| `frida-load` | Libraries | Superseded by `frida-compile` |
| `Lobotomy` (original repo) | Powered by Frida | Replaced by a fork |
| `Lobotomy - Frida Demo` (video) | Videos | Associated with deprecated project |

Sources: [README.md:38](), [README.md:91](), [README.md:119]()

---

## Navigation

Each child page of this catalog covers one or two categories in depth:

- **[Libraries](#2.1)** — `frida-android-hooks`, `frida-compile`, `frida-trace`, `frida-push`, `frida-screenshot`, `frida-uikit`, and others.
- **[Projects and Scripts](#2.2)** — `r2frida`, `as0ler/frida-scripts`, `0xdea/frida-scripts`, IDA Pro plugin, `XposedFridaBridge`, `Dexcalibur`, and others.
- **[Powered by Frida](#2.3)** — `objection`, `brida`, `Fridump`, `CryptoShark`, `Appmon`, `google/ssl_logger`, `House`, `Aurora`, `PAPIMonitor`, and others.
- **[Talks and Papers](#2.4)** — OSDC 2015, NLUUG 2015, ZeroNights 2015, r2con 2016, RMLL 2017.
- **[Videos and Blog Posts](#2.5)** — Video demos and written guides covering instrumentation, memory hacking, reverse engineering, and anti-instrumentation detection.
- **[Community](#2.6)** — Stack Overflow, Twitter (`@fridadotre`, `@oleavr`), Reddit (`r/frida`), Frida CodeShare.

---


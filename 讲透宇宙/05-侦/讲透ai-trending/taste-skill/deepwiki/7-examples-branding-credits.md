<!-- source: DeepWiki mcp.deepwiki.com · repo Leonxlnx/taste-skill · page 7 Examples, Branding & Credits · fetched 2026-12-01 -->

# Examples, Branding & Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/taste-skill-wordmark.png](assets/taste-skill-wordmark.png)
- [examples/v2/coffee-storefront.webp](examples/v2/coffee-storefront.webp)

</details>



This section provides an overview of the practical applications, reference outputs, repository branding, and asset attribution frameworks associated with the `taste-skill` codebase. These resources demonstrate the practical execution of the design system and manage visual and licensing provenance.

For deep-dive documentation on each topic, see the child pages:
- [Example Gallery](#7.1)
- [Asset Credits, Branding & Sponsors](#7.2)

---

## 7.1. Example Gallery

The repository maintains a set of high-fidelity reference implementations and interactive galleries under `examples/v2/` and various asset sub-directories. These files serve as the target quality standard and provide visual testbeds for components, shader effects, and creative moments. 

For details on specific implementations, screenshots, and interactive test benches, see [Example Gallery](#7.1).

**System Mapping: Natural Language to Example Artifacts**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_STORE[""Modern Coffee Storefront Concept""]
        NL_LAB[""Interactive Component Lab""]
    end

    subgraph "Code Entity Space"
        EX_SF["examples/v2/coffee-storefront.webp"]
        LAB_COMP["assets/components/_lab.html"]
        LAB_FX["assets/effects/gallery.html"]
    end

    NL_STORE --> EX_SF
    NL_LAB --> LAB_COMP
    NL_LAB --> LAB_FX
```
Sources: [examples/v2/coffee-storefront.webp:1](), [assets/taste-skill-wordmark.png:1]()

---

## 7.2. Asset Credits, Branding & Sponsors

The repository records media provenance, licensing metadata, and visual branding assets to maintain transparency and compliance for open-collection assets. Attribution records are tracked alongside project identity assets such as wordmarks and sponsor badging.

For details on licensing compliance, provenance files, and branding elements, see [Asset Credits, Branding & Sponsors](#7.2).

**System Mapping: Branding & Credits to Repository Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CREDIT[""Media Provenance & Credits""]
        NL_BRAND[""Repository Branding & Wordmark""]
    end

    subgraph "Code Entity Space"
        CREDITS_MD["examples/v2/CREDITS.md"]
        WORDMARK_PNG["assets/taste-skill-wordmark.png"]
    end

    NL_CREDIT --> CREDITS_MD
    NL_BRAND --> WORDMARK_PNG
```
Sources: [assets/taste-skill-wordmark.png:1]()

---


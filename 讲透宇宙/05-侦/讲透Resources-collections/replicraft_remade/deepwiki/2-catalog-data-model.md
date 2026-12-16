<!-- source: DeepWiki mcp.deepwiki.com · repo replicraft/remade · page 2 Catalog Data Model · fetched 2026-11-16 -->

# Catalog Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [POLICY.md](POLICY.md)
- [apps/frontend/remade-wiki/src/content/catalog/originals.yaml](apps/frontend/remade-wiki/src/content/catalog/originals.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/etchedpixels/fuzix.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/etchedpixels/fuzix.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/exonerv-pec/exomyth.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/exonerv-pec/exomyth.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/fdos/freedos.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/fdos/freedos.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/gavindi/lookout.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/gavindi/lookout.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/nibrasaz7/sadacraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/nibrasaz7/sadacraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/rafaelmendes1407/crabcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/rafaelmendes1407/crabcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/ucs-care-group/metriccraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/ucs-care-group/metriccraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/zombeatz/zomello.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/zombeatz/zomello.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/intuit/turbotax.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/intuit/turbotax.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/synology/synology-dsm.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/synology/synology-dsm.yaml)
- [apps/frontend/remade-wiki/src/lib/catalog-export.ts](apps/frontend/remade-wiki/src/lib/catalog-export.ts)
- [apps/frontend/remade-wiki/src/lib/schemas.ts](apps/frontend/remade-wiki/src/lib/schemas.ts)
- [apps/frontend/remade-wiki/tests/unit/catalog-export.test.ts](apps/frontend/remade-wiki/tests/unit/catalog-export.test.ts)
- [apps/frontend/remade-wiki/tests/unit/discord.test.ts](apps/frontend/remade-wiki/tests/unit/discord.test.ts)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CATALOG.md](docs/CATALOG.md)
- [docs/PLAN.md](docs/PLAN.md)
- [docs/audits/2026-11-02-zomello.json](docs/audits/2026-11-02-zomello.json)
- [docs/examples/catalog/projects/project.yaml](docs/examples/catalog/projects/project.yaml)
- [docs/examples/catalog/requests/request.yaml](docs/examples/catalog/requests/request.yaml)
- [scripts/tests/test_discord.py](scripts/tests/test_discord.py)

</details>



## Purpose and Scope

The Remade catalog data model defines the canonical structure, relationships, and validation rules for all indexed software records, target originals, supporting tools, suites, community requests, and editorial features. The entire catalog is stored as plain YAML text files within the repository (`apps/frontend/remade-wiki/src/content/catalog/`) [docs/CATALOG.md:6-12], functioning as the single source of truth for the statically generated Astro frontend [docs/ARCHITECTURE.md:2]. 

This page provides a high-level overview of how record types reference one another and coordinate during static compilation. For granular schemas, real-world examples, validation rules, and export contracts, refer to the child pages:
- [Originals and Project Records](#2.1)
- [Tools and Suites](#2.2)
- [Project Requests](#2.3)
- [Schema Validation and Catalog Export](#2.4)

---

## High-Level Catalog Architecture

The content catalog connects multiple distinct entities: **Originals** (proprietary targets), **Projects** (independent reimplementations), **Tools** (add-ons and extensions), **Suites** (grouped project collections), **Requests** (unfulfilled targets), and **Featured** manifests [docs/CATALOG.md:6-12]. 

```mermaid
graph TD
    subgraph "Catalog Source Space"
        O["originals.yaml"] -->|Target Slug| P["projects/<user>/<slug>.yaml"]
        V["vendors.yaml"] -->|Vendor Slug| O
        F["featured.yaml"] -->|Order Index| P
        S["suites.yaml / Inline"] -->|Groups| T["tools/<user>/<slug>.yaml"]
        R["requests/<vendor>/<slug>.yaml"] -->|Unfulfilled Target| O
    end

    subgraph "Code Entity Space"
        O -->|Validated by| OS["originalSchema apps/frontend/remade-wiki/src/lib/schemas.ts:145-152"]
        P -->|Validated by| PS["projectSchema apps/frontend/remade-wiki/src/lib/schemas.ts:153-192"]
        T -->|Validated by| TS["toolSchema apps/frontend/remade-wiki/src/lib/schemas.ts:209-227"]
        R -->|Validated by| RS["requestSchema apps/frontend/remade-wiki/src/lib/schemas.ts:228-244"]
    end
```
*Figure 1: Catalog entity relationships mapping content files to Valibot code schemas.*

**Sources:** `docs/CATALOG.md:6-12`, `apps/frontend/remade-wiki/src/lib/schemas.ts:145-244`

---

## 2.1 Originals and Project Records

Original software definitions reside in a shared canonical file (`originals.yaml`) [docs/CATALOG.md:7], establishing stable slugs, vendors [docs/CATALOG.md:42], categories, and brand aliases. Independent reimplementations are organized under author-namespaced folders (`projects/<github-user>/<slug>.yaml`) [docs/CATALOG.md:10] and reference one or more target originals via their `originals` array [docs/CATALOG.md:18]. 

For comprehensive schema definitions, vendor attribution rules, and real examples from standalone projects and the craft suite, see [Originals and Project Records](#2.1).

**Sources:** `docs/CATALOG.md:7-18`, `docs/CATALOG.md:42`

---

## 2.2 Tools and Suites

Supporting tools (`tools/<github-user>/<slug>.yaml`) [docs/CATALOG.md:11] extend or integrate with indexed projects rather than acting as full reimplementations [POLICY.md:39]. Suites group multiple projects together to simplify cross-referencing and tool targeting [docs/ARCHITECTURE.md:51]. 

For details on tool-to-project resolution rules, suite hierarchies, and Android builder/launcher specifications, see [Tools and Suites](#2.2).

**Sources:** `docs/CATALOG.md:11`, `docs/ARCHITECTURE.md:51`, `POLICY.md:39`

---

## 2.3 Project Requests

Community requests for unfulfilled software are tracked under `requests/<vendor>/<original-slug>.yaml` [docs/CATALOG.md:12]. These records document desired behavior, rationale, and naming suggestions without implying existing implementations [POLICY.md:53]. When an eligible project is indexed for a requested target, the corresponding request is fulfilled and removed [CONTRIBUTING.md:31].

For request categories, fulfillment lifecycle rules, and folder structure guidelines, see [Project Requests](#2.3).

**Sources:** `docs/CATALOG.md:12`, `POLICY.md:53`, `CONTRIBUTING.md:31`

---

## 2.4 Schema Validation and Catalog Export

Catalog integrity is enforced at build-time using strict Valibot schemas defined in `apps/frontend/remade-wiki/src/lib/schemas.ts` [apps/frontend/remade-wiki/src/lib/schemas.ts:1-260] and custom Python validation scripts [docs/CATALOG.md:22]. Validated records are loaded, checked for cross-reference consistency, enriched with Git history (such as added dates), and exported into public JSON endpoints (`/data/catalog.json` and `/data/requests.json`) [docs/ARCHITECTURE.md:39-40].

```mermaid
graph TD
    subgraph "Validation & Export Pipeline"
        YAML["YAML Content Files apps/frontend/remade-wiki/src/content/catalog/"] -->|Loaded by| Loader["Catalog Loader apps/frontend/remade-wiki/src/lib/catalog.ts"]
        Loader -->|Checked by| Validator["Valibot schemas apps/frontend/remade-wiki/src/lib/schemas.ts:1-260"]
        Validator -->|Integrity OK| Builder["Static Astro Build apps/frontend/remade-wiki/"]
        Builder -->|Exports| JSON["Public Exports /data/catalog.json & /data/requests.json"]
    end
```
*Figure 2: Validation flow from raw catalog files through Valibot schemas to public JSON artifacts.*

For details on Valibot schema constraints, catalog loaders, and JSON export schemas (v2), see [Schema Validation and Catalog Export](#2.4).

**Sources:** `apps/frontend/remade-wiki/src/lib/schemas.ts:1-260`, `docs/CATALOG.md:22`, `docs/ARCHITECTURE.md:39-40`

---


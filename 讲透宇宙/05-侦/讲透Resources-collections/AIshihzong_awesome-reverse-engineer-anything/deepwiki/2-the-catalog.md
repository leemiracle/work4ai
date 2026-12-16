<!-- source: DeepWiki mcp.deepwiki.com · repo AIshihzong/awesome-reverse-engineer-anything · page 2 The Catalog · fetched 2026-11-16 -->

# The Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/traffic-snapshot.yml](.github/workflows/traffic-snapshot.yml)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page provides an overview of the curation structure, tagging taxonomy, and navigation indexes that organize the reverse-engineering projects tracked in [README.md](README.md) and [README.zh-CN.md](README.zh-CN.md). The catalog classifies AI-driven reverse engineering and rebuilding efforts into standardized lists and views to help users navigate tools, showcases, and alternative software mappings.

Sources: [README.md:1-63](), [README.zh-CN.md:1-99]()

### Catalog View Architecture

```mermaid
graph TD
    "NaturalLanguageQuery" -->|"Finds Alternatives"| "ByAppIndex[docs/by-app.md]"
    "NaturalLanguageQuery" -->|"Browse Main Categories"| "MainCatalog[README.md]"
    "NaturalLanguageQuery" -->|"Check Weekly Updates"| "WeeklyDigest[docs/new-this-week.md]"
    
    subgraph "Code Entity Space"
        "MainCatalog[README.md]" --> "README.md:46-56"
        "ByAppIndex[docs/by-app.md]" --> "docs/by-app.md"
        "WeeklyDigest[docs/new-this-week.md]" --> "docs/new-this-week.md"
    end
```
Sources: [README.md:44-56](), [.github/workflows/traffic-snapshot.yml:1-40]()

## 2.1. Main List (README) Structure

The main catalogs maintained in [README.md](README.md) and its bilingual counterpart [README.zh-CN.md](README.zh-CN.md) partition entries into distinct thematic categories. These sections cover official resources, showcases, games, desktop applications, hardware tools, security utilities, plugins, and tutorials.

For full details on section organization, anchor links, and structural rules, see [Main List (README) Structure](#2.1).

Sources: [README.md:1-63](), [README.zh-CN.md:1-99]()

## 2.2. Tagging Taxonomy

Entries in the catalog are explicitly classified using verification tags such as `REA`, `AI-RE`, `Rebuild`, `Claim?`, and `Manual RE`. These tags distinguish projects that explicitly leverage `morluto/rea` from those using general coding agents with decompilers, clean-room rewrites, or unverified claims.

For details on tag definitions, qualifiers, license fields, and automated enforcement, see [Tagging Taxonomy](#2.2).

Sources: [README.md:29-36](), [README.zh-CN.md:29-36]()

### Tagging Verification Pipeline

```mermaid
graph TD
    "NewSubmission" -->|"ParsedByCI"| "validate_list.py"
    "validate_list.py" -->|"CheckTag"| "TagDefinitions"
    
    subgraph "Code Entity Space"
        "TagDefinitions" --> "README.md:29-36"
        "validate_list.py" --> "README.zh-CN.md:29-36"
    end
```
Sources: [README.md:29-36](), [README.zh-CN.md:29-36]()

## 2.3. By-App Index

To help users find open-source alternatives to commercial software, the catalog provides a structured mapping in `docs/by-app.md` and its localized variant. This index pairs proprietary software targets with corresponding community-rebuilt projects, listing their associated tags, status, and licenses.

For details on schema design, table columns, and mapping rules, see [By-App Index](#2.3).

Sources: [README.md:44-56](), [README.zh-CN.md:40-54]()

## 2.4. New This Week Digest

The repository captures weekly changes and newly discovered projects via changelog documents and GitHub releases. This ensures followers tracking the weekly digest stay up to date with the rapid pace of AI agent reverse engineering advancements, backed by automated workflow snapshots.

For details on entry schemas, chronological ordering, and release-based subscriptions, see [New This Week Digest](#2.4).

Sources: [README.md:21-23](), [.github/workflows/traffic-snapshot.yml:1-40]()

---


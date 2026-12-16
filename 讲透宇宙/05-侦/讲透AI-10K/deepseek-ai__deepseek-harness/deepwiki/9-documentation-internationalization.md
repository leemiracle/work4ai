<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/deepseek-harness · page 9 Documentation & Internationalization · fetched 2026-11-19 -->

# Documentation & Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/cookbook/adding-a-package.i18n.yaml](docs/cookbook/adding-a-package.i18n.yaml)
- [docs/cookbook/adding-a-package.md](docs/cookbook/adding-a-package.md)
- [docs/cookbook/adding-a-package.zh.md](docs/cookbook/adding-a-package.zh.md)
- [docs/cookbook/adding-a-vendored-package.i18n.yaml](docs/cookbook/adding-a-vendored-package.i18n.yaml)
- [docs/cookbook/adding-a-vendored-package.zh.md](docs/cookbook/adding-a-vendored-package.zh.md)
- [docs/glossary.i18n.yaml](docs/glossary.i18n.yaml)
- [docs/glossary.md](docs/glossary.md)
- [docs/glossary.zh.md](docs/glossary.zh.md)
- [docs/testing.i18n.yaml](docs/testing.i18n.yaml)
- [docs/testing.md](docs/testing.md)
- [docs/testing.zh.md](docs/testing.zh.md)
- [packages/AGENTS.md](packages/AGENTS.md)
- [scripts/doc-budgets.manifest.json](scripts/doc-budgets.manifest.json)

</details>



The DeepSeek Harness (`dsh`) documentation system is designed for a bilingual environment supporting collaboration between human engineers and AI agents. It enforces a rigorous **Bilingual Pairing contract** and incorporates automated quality gates, ensuring that all technical documentation, type declarations, and translations remain consistent and accurate throughout development [docs/i18n/README.md:1-5]().

This parent page provides a high-level overview of the main components of the documentation system: bilingual pairing, type equivalence verification, the VitePress doc site, and the use of agent notes as canonical records. Detailed explanations and technical specifics reside in linked child pages [docs/AGENTS.md:1-4]().

Sources: [docs/i18n/README.md:1-5](), [docs/AGENTS.md:1-4]()

---

## Bilingual Documentation & Translation Pairing

DeepSeek Harness maintains all in-scope documentation (including READMEs, architecture files, and Agent Notes) strictly in two languages: English and Simplified Chinese. Both languages have equal authority; a document may originate in either language and the counterpart is translated accordingly [docs/i18n/README.md:9-10](). The bilingual pairing consists of a *triplet* of files in the same directory [docs/i18n/README.md:10-10]():

- The English source: `foo.md` [docs/i18n/README.md:10-10]()
- Its Chinese counterpart: `foo.zh.md` [docs/i18n/README.md:10-10]()
- A consistency record: `foo.i18n.yaml` [docs/i18n/README.md:10-10]()

This triplet ensures that both language versions say exactly the same thing, preserving the document’s structure and semantic integrity [docs/i18n/README.md:11-12](). The `.i18n.yaml` consistency record stores Git blob hashes of each side’s content from the last confirmed state to detect out-of-sync translations [docs/i18n/README.md:13-18](). A custom Git merge driver (`scripts/translation-pairing-git.ts`) automates conflict resolution for these records with three-way merges over the recorded blobs [scripts/translation-pairing-git.ts:1-10]().

Structural checks in `scripts/verify-translation-pairing.ts` ensure strict equivalence of headings, list items, table dimensions, link targets, and byte-identical fenced code blocks between language pairs [docs/i18n/README.md:26-27](). Additionally, the agent skill `dsh-translate-docs` supports minimal, patch-based bilingual updates [.agents/skills/dsh-translate-docs/SKILL.md:20-30]().

### Diagram: Bilingual Pairing Workflow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        EN["EnglishSource_foo_md"]
        CN["ChineseCounterpart_foo_zh_md"]
        TERM["Terminology_docs_i18n_terminology_md"]
    end

    subgraph "Code_Entity_Space"
        VERIFY["scripts_verify_translation_pairing_ts"]
        RECORD["foo_i18n_yaml"]
        GITBLOB["refs_dsh_translation_pairing_snapshots"]
        MERGEDRIVER["scripts_translation_pairing_git_ts"]
        SKILL["dsh_translate_docs_skill"]
    end

    EN <--> VERIFY
    CN <--> VERIFY
    TERM -.-> VERIFY
    VERIFY --> RECORD
    RECORD --> GITBLOB
    MERGEDRIVER -- "resolves conflicts" --> RECORD
    SKILL -- "generates briefs" --> EN
    SKILL -- "generates briefs" --> CN
```
Sources: [docs/i18n/README.md:9-27](), [docs/i18n/terminology.md:1-10](), [.agents/skills/dsh-translate-docs/SKILL.md:20-30](), [scripts/verify-translation-pairing.ts:1-11](), [scripts/translation-pairing-git.ts:1-10]()

For details, see [Bilingual Documentation & Translation Pairing](#9.1).

---

## Type Equivalence & Documentation Verification Gates

To maintain accurate, up-to-date documentation tightly coupled to the code, `dsh` employs *Type Equivalence* gates. Developers embed TypeScript declarations directly in Markdown files as fenced code blocks tagged with attributes like `ts type-equiv` or `ts public-api` [docs/AGENTS.md:42-42](). The script `scripts/doc-typecheck.ts` continuously checks that these snippets exactly match authoritative workspace declarations from the coordinated build, preventing documentation drift [scripts/doc-typecheck.ts:1-127]().

Additional verification tools enforce quality and structural correctness:
- **Wordcount budgets** in `scripts/doc-budgets.manifest.json` limit file lengths to avoid excessive verbosity [scripts/doc-budgets.manifest.json:1-9]().
- **Markdown verification scripts** (`verify-md-links`, `verify-md-wrap`, and `verify-md-mermaid`) check links, line wraps, and diagram correctness [docs/i18n/README.md:27-27]().
- **Publint-all** aggregates all these checks alongside linting.

The entire documentation corpus is projected into a bilingual VitePress website using `website/docs.ts` and `scripts/project-doc-site.ts` [website/docs.ts:1-44](), [scripts/project-doc-site.ts:1-17]().

### Diagram: Documentation Verification & Site Build Pipeline
```mermaid
graph TD
    subgraph "Markdown_Sources"
        MD["MarkdownFiles_md_zh_md"]
        TSB["ts_type_equiv_Fence_Blocks"]
    end

    subgraph "Verification_And_Projection"
        VTE["scripts_doc_typecheck_ts"]
        VMD["verify_md_links_ts"]
        PDS["scripts_project_doc_site_ts"]
        MANIFEST["website_docs_ts"]
    end

    subgraph "Build_Output"
        VITE["VitePressSite_dist"]
        PUBLINT["publint_all_gate"]
    end

    MD --> VMD
    MD --> MANIFEST
    TSB --> VTE
    MANIFEST --> PDS
    PDS --> VITE
    VMD --> VITE
    PUBLINT --> VMD
    PUBLINT --> VTE
```
Sources: [website/docs.ts:1-44](), [scripts/project-doc-site.ts:1-17](), [scripts/verify-translation-pairing.ts:22-33](), [scripts/doc-typecheck.ts:1-127](), [docs/i18n/README.md:27-27](), [scripts/doc-budgets.manifest.json:1-9]()

For details, see [Type Equivalence & Doc Verification Gates](#9.2).

---

## Documentation Tiers and Agent Notes

The `dsh` documentation system uses a clear and precise stratification of content types to avoid duplication and confusion—maintaining exactly one authoritative home per fact or contract [docs/AGENTS.md:16-16]().

| Tier | Purpose | File/Path |
|---|---|---|
| **Standing Orders** | Essential rules for agent behavior across all sessions | `docs/AGENTS.md` [docs/AGENTS.md:1-21]() |
| **Architecture Docs** | Conceptual overviews of seams, loops, and core packages | `docs/architecture.md` [docs/AGENTS.md:23-23]() |
| **Terminology Source**| Centralized bilingual terminology definitions and style conventions | `docs/i18n/terminology.md` |
| **Agent Notes** | Authoritative records of implemented and proposed decisions, rationale | `.agents/notes/` directory [docs/AGENTS.md:25-25]() |
| **Package Contracts** | Configuration semantics and README for individual packages | `packages/**/README.md` [docs/AGENTS.md:31-31]() |
| **Website Manifest** | Structured manifest controlling docs published to the bilingual site | `website/docs.ts` [website/docs.ts:1-44]() |

Agent Notes are themselves bilingual paired documents that serve as formal, trackable decisions and history logs for the project’s design and implementation rationale [docs/AGENTS.md:25-25]().

Sources: [docs/AGENTS.md:16-32](), [docs/i18n/README.md:5-5]()

---

## Summary Diagram: Bridging Natural Language & Code Spaces across the Doc System
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        EN_SRC["EnglishSource_md"]
        CN_SRC["ChineseSource_zh_md"]
        AGNT_NOTE["AgentNote_md"]
        TERM_DICT["TerminologyDictionary_terminology_md"]
    end

    subgraph "Code_Verification_Tools"
        VERIFY_PAIR["scripts_verify_translation_pairing_ts"]
        VERIFY_TYPE["scripts_doc_typecheck_ts"]
        VERIFY_MD["verify_md_links_ts"]
        PUBLINT["publint_all_gate"]
    end

    subgraph "Consistency_Records_And_Git"
        I18N_YAML["foo_i18n_yaml"]
        TYPE_FENCE["ts_type_equiv_Blocks"]
        GIT_BLOBS["refs_dsh_translation_pairing_snapshots"]
    end

    subgraph "Doc_Site_Projection"
        DOC_MANIFEST["website_docs_ts"]
        DOC_PROJECT["scripts_project_doc_site_ts"]
        VITEPRESS_SITE["VitePressSite_dist"]
    end

    EN_SRC ---|paired_with| CN_SRC
    EN_SRC -.-> TERM_DICT
    CN_SRC -.-> TERM_DICT
    AGNT_NOTE ---|bilingual_pairing| I18N_YAML

    EN_SRC --> VERIFY_PAIR
    CN_SRC --> VERIFY_PAIR
    VERIFY_PAIR --> I18N_YAML
    I18N_YAML --> GIT_BLOBS

    TYPE_FENCE --> VERIFY_TYPE
    EN_SRC --> TYPE_FENCE

    EN_SRC --> VERIFY_MD
    CN_SRC --> VERIFY_MD

    VERIFY_PAIR --> DOC_MANIFEST
    VERIFY_TYPE --> DOC_MANIFEST
    VERIFY_MD --> DOC_MANIFEST

    DOC_MANIFEST --> DOC_PROJECT
    DOC_PROJECT --> VITEPRESS_SITE

    PUBLINT --> VERIFY_TYPE
    PUBLINT --> VERIFY_MD
    PUBLINT --> VERIFY_PAIR
```
Sources: [docs/i18n/README.md:9-39](), [docs/i18n/terminology.md:1-154](), [docs/AGENTS.md:16-45](), [scripts/verify-translation-pairing.ts:1-45](), [scripts/translation-pairing-git.ts:1-10](), [scripts/doc-budgets.manifest.json:1-9](), [scripts/project-doc-site.ts:1-17](), [website/docs.ts:1-44](), [.agents/skills/dsh-translate-docs/SKILL.md:20-30]()

---

## Child Pages for Deep Dive

- [Bilingual Documentation & Translation Pairing](#9.1) — Explore the `.i18n.yaml` sidecar format, the detailed `verify-translation-pairing` gate mechanics, the custom Git merge driver for paired docs, translation rules and style guides, and the `dsh-translate-docs` agent skill workflow [docs/i18n/README.md:1-45]().
- [Type Equivalence & Doc Verification Gates](#9.2) — Learn about type equivalence checks via `scripts/doc-typecheck.ts` which ensures embedded TypeScript declarations remain equivalent to source; doc budgets and linting; Markdown verification tools; and the VitePress documentation site build process [script/doc-typecheck.ts:1-127]().
- [User Guides & Cookbooks](#9.3) — Discover the end-user documentation sets including user guides for providers and development, plus practical cookbook-style recipes for adding packages, tools, and vendored dependencies [docs/AGENTS.md:28-30]().

Sources: [docs/AGENTS.md:28-44](), [docs/i18n/README.md:1-45]()

---


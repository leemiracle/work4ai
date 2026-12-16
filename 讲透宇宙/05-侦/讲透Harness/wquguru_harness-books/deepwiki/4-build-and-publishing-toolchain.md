<!-- source: DeepWiki mcp.deepwiki.com · repo wquguru/harness-books · page 4 Build and Publishing Toolchain · fetched 2026-11-13 -->

# Build and Publishing Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/harness-book-best-practice/SKILL.md](.codex/skills/harness-book-best-practice/SKILL.md)
- [book1-claude-code/assets/cover-wxb-en.svg](book1-claude-code/assets/cover-wxb-en.svg)
- [book1-claude-code/assets/cover-wxb.svg](book1-claude-code/assets/cover-wxb.svg)
- [book1-claude-code/locales/en/book.json](book1-claude-code/locales/en/book.json)
- [book2-comparing/assets/cover-wxb-en.svg](book2-comparing/assets/cover-wxb-en.svg)
- [book2-comparing/locales/en/book.json](book2-comparing/locales/en/book.json)
- [tools/book-kit/book_meta.py](tools/book-kit/book_meta.py)
- [tools/book-kit/build_pages_site.py](tools/book-kit/build_pages_site.py)
- [tools/book-kit/export_book_pdf.py](tools/book-kit/export_book_pdf.py)

</details>



The build and publishing toolchain (`tools/book-kit/`) governs the entire lifecycle of `harness-books` [tools/book-kit/build_pages_site.py:1-2]. It handles configuration ingestion via `book.json` [tools/book-kit/book_meta.py:47-52], HTML staging and compilation via Honkit, LaTeX/Pandoc PDF exports [tools/book-kit/export_book_pdf.py:10-18], asset/diagram generation [.codex/skills/harness-book-best-practice/SKILL.md:42-55], and static site assembly for GitHub Pages [tools/book-kit/build_pages_site.py:1-2]. 

As a parent overview, this page summarizes the core subsystems. For detailed technical implementations, refer to the child pages linked below.

---

## 4.1. Book Metadata and Honkit Builds

The toolchain ingests book configuration using `book.json` schema files located at the root of each book directory and within localization subdirectories [tools/book-kit/book_meta.py:47-52]. The module `tools/book-kit/book_meta.py` provides foundational loading functions such as `load_meta()` and source path resolution via `resolve_source_dir()` [tools/book-kit/book_meta.py:31-52]. 

Honkit builds stage source files into isolated build directories (e.g., `_build/honkit/{default,en}/src`), resolve dynamic links, and process `SUMMARY.md` chapter flows.

For details, see [Book Metadata and Honkit Builds](#4.1).

Sources: `tools/book-kit/book_meta.py:31-52`, `book1-claude-code/locales/en/book.json:1-32` [.codex/skills/harness-book-best-practice/SKILL.md:21-30]()

---

## 4.2. PDF and Print Export Pipeline

Print and PDF deliverables (`*.pdf`, `*-print.html`) are compiled via `tools/book-kit/export_pdf.py` and `tools/book-kit/export_book_pdf.py` [tools/book-kit/export_book_pdf.py:10-18]. These scripts coordinate Pandoc and XeLaTeXing with dedicated font fallback logic, cover SVG-to-PDF conversion, PlantUML diagram regeneration, and Table of Contents pagination guards like `\tocchapterneedspace` to prevent orphan headings [tools/book-kit/export_book_pdf.py:165-182].

For details, see [PDF and Print Export Pipeline](#4.2).

Sources: `tools/book-kit/export_book_pdf.py:10-53`, `tools/book-kit/export_book_pdf.py:146-182`

---

## 4.3. Static Site Assembly for GitHub Pages

The script `tools/book-kit/build_pages_site.py` compiles a unified static site under `dist/` for GitHub Pages deployment [tools/book-kit/build_pages_site.py:1-20]. It manages bilingual locales (`zh-Hans` and `en`) [tools/book-kit/build_pages_site.py:25-28], injects book-switcher scripts, call-to-action (CTA) banners, chapter pagers, Open Graph metadata, JSON-LD structured data, auto-generated OG SVGs, `CNAME`, `robots.txt`, and XML sitemaps.

For details, see [Static Site Assembly for GitHub Pages](#4.3).

Sources: `tools/book-kit/build_pages_site.py:1-66`

---

## 4.4. Diagrams, Assets and Styles

All system and architectural diagrams maintain `.puml` source files under `diagrams/` as the single source of truth [.codex/skills/harness-book-best-practice/SKILL.md:42-55]. These compile to embedded `.png` artifacts via PlantUML. Book covers are authored as standalone vector graphics (`assets/cover-wxb.svg`, `cover-wxb-en.svg`) [book1-claude-code/assets/cover-wxb-en.svg:1-10], while Honkit stylesheets and CSS overrides ensure web and print consistency.

For details, see [Diagrams, Assets and Styles](#4.4).

Sources: `.codex/skills/harness-book-best-practice/SKILL.md:42-55`, `book1-claude-code/assets/cover-wxb-en.svg:1-10`

---

## 4.5. CI/CD and Localization Workflow

Continuous integration is driven via GitHub Actions workflows (`ci.yml`, `github-pages.yml`). The repository treats `zh-Hans` as the primary source of truth, synchronizing content against `locales/en` translations through strict directory alignment rules and validation checks.

For details, see [CI/CD and Localization Workflow](#4.5).

Sources: `.codex/skills/harness-book-best-practice/SKILL.md:1-8`

---

### Diagram: Toolchain Pipeline Execution Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Content & Configuration"]
        JSON[("book.json")]
        MD["Markdown Chapters"]
        PUML[".puml Sources"]
    end

    subgraph CodeEntitySpace["Python Build Toolkit: tools/book-kit/"]
        LoadMeta["book_meta.py: load_meta()"]
        BuildHonkit["build_honkit.py: stage & build"]
        ExportPDF["export_book_pdf.py: Pandoc+XeLaTeX"]
        BuildPages["build_pages_site.py: assembly"]
    end

    subgraph OutputArtifacts["Build Deliverables"]
        HTML["_build/honkit/"]
        PDF["exported/*.pdf"]
        DIST["dist/ (GitHub Pages)"]
    end

    JSON --> LoadMeta
    MD --> BuildHonkit
    PUML --> ExportPDF
    
    LoadMeta --> BuildHonkit
    BuildHonkit --> BuildPages
    ExportPDF --> PDF
    BuildHonkit --> HTML
    HTML --> BuildPages
    BuildPages --> DIST

    classDef default fill:#F2E9D9,stroke:#1D1D1D,stroke-width:1px,color:#161616;
```
Sources: `tools/book-kit/book_meta.py:47-52`, `tools/book-kit/export_book_pdf.py:10-18`, `tools/book-kit/build_pages_site.py:1-20`

---

### Diagram: Multi-Locale and Book Artifact Assembly

```mermaid
graph TD
    subgraph SourceBooks["Source Books"]
        B1["book1-claude-code/"]
        B2["book2-comparing/"]
    end

    subgraph Locales["Locale Targets"]
        ZH["zh-Hans (Default)"]
        EN["en (locales/en/)"]
    end

    subgraph Pipeline["Build Handlers"]
        Meta[("book_meta.py")]
        HTML_BUILD["Honkit HTML Engine"]
        PDF_BUILD["export_book_pdf.py"]
    end

    subgraph TargetArtifacts["Final Outputs"]
        SITE["dist/ (GitHub Pages)"]
        BOOK_PDF["exported/*.pdf"]
    end

    B1 --> Meta
    B2 --> Meta
    Meta --> ZH
    Meta --> EN
    
    ZH --> HTML_BUILD
    EN --> HTML_BUILD
    ZH --> PDF_BUILD
    EN --> PDF_BUILD

    HTML_BUILD --> SITE
    PDF_BUILD --> BOOK_PDF

    classDef default fill:#F2E9D9,stroke:#1D1D1D,stroke-width:1px,color:#161616;
```
Sources: `tools/book-kit/book_meta.py:31-52`, `tools/book-kit/export_book_pdf.py:10-35`, `tools/book-kit/build_pages_site.py:25-28`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/pdfcraft · page 4 Document Feature Crates · fetched 2026-11-16 -->

# Document Feature Crates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [crates/fonts/README.md](crates/fonts/README.md)

</details>



This section provides a high-level architectural overview of the feature-level crates in the `PdfCraft` workspace. Built on top of the low-level PDF core stack (`pdfcraft-cos`, `pdfcraft-filters`, `pdfcraft-crypt`, `pdfcraft-fonts`) and orchestrated through the `pdfcraft-engine` façade, these domain-specific crates implement the specialized functionality required for a professional-grade PDF workbench [README.md:11-15] [CLAUDE.md:23-24]. 

As parent pages, the subsections below introduce each feature crate's core responsibilities and link to detailed child pages for deeper technical specifications.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Core Document Engine"] --> B["Page Operations & Creation"]
        A --> C["Annotations & Forms"]
        A --> D["Editing, Security & Signatures"]
        A --> E["Export, Preflight & JS"]
    end

    subgraph "Code Entity Space"
        F["pdfcraft-engine"] --> G["pdfcraft-organize / pdfcraft-create"]
        F --> H["pdfcraft-annot / pdfcraft-forms"]
        F --> I["pdfcraft-edit / pdfcraft-redact / pdfcraft-sign"]
        F --> J["pdfcraft-export / pdfcraft-compare / pdfcraft-js"]
    end

    Sources: [CLAUDE.md:1-45](), [README.md:11-15]()
```

---

## 4.1 Page Organization & Creation

The `pdfcraft-organize` crate handles document structure manipulation, including page reordering, splitting, merging, outline management, page labeling, deduplication, and multi-view configurations. Working in tandem with `pdfcraft-create`, it provides the underlying routines to generate new documents, extract specific pages, and reconstruct the page tree hierarchy without violating underlying COS object integrity [CLAUDE.md:23-24].

For details, see [Page Organization & Creation](#4.1).

Sources: [CLAUDE.md:23-24](), [README.md:11-15]()

---

## 4.2 Annotations & Comments

The `pdfcraft-annot` crate manages comment builders, dynamic appearance stream generation, interactive link annotations, and automation comment bridges. It ensures standards-compliant interchange via XFDF and FDF formats, allowing markup layers to remain distinct from underlying page content streams [crates/fonts/README.md:1-4].

For details, see [Annotations & Comments](#4.2).

Sources: [crates/fonts/README.md:1-4](), [README.md:38-42]()

---

## 4.3 Forms & Field Authoring

The `pdfcraft-forms` crate implements interactive field models, authoring tools, appearance generation, field detection heuristics, and interactive action handlers. It manages AcroForm field hierarchies and AF (Associated Files) format requirements, enabling dynamic form creation and flattening [README.md:55-55].

For details, see [Forms & Field Authoring](#4.3).

Sources: [README.md:55-55]()

---

## 4.4 Content Editing & Page Marks

The `pdfcraft-edit` crate provides text line and block rewriting capabilities, Type3 font fallbacks for missing glyph metrics, image manipulation, and arbitrary content injection. It also controls structural page marks, including headers, footers, watermarks, and background layers [crates/fonts/README.md:1-24].

For details, see [Content Editing & Page Marks](#4.4).

Sources: [crates/fonts/README.md:1-24]()

---

## 4.5 Redaction, Security & Signatures

The `pdfcraft-redact` crate handles content interpretation, tag sanitization, and permanent redaction burns. Complementing it, `pdfcraft-sign` handles cryptographic wrappers including DER, X.509, PKCS#12, OS keychain integration, and PAdES-compliant digital signing and validation workflows [CLAUDE.md:23-31].

For details, see [Redaction, Security & Signatures](#4.5).

Sources: [CLAUDE.md:23-31]()

---

## 4.6 Export, Printing, Preflight, OCR & Accessibility

The `pdfcraft-export` crate coordinates file format conversions, archive packaging (ZIP), print spooling integrations, preflight compliance checks, Optical Character Recognition (OCR) pipelines, and accessibility (a11y) structure generation, including Tagged PDF tree construction and alternative text reporting [README.md:16-16].

For details, see [Export, Printing, Preflight, OCR & Accessibility](#4.6).

Sources: [README.md:16-16]()

---

## 4.7 Document Comparison & JavaScript

The `pdfcraft-compare` crate implements visual and text diff engines along with their interactive UI integrations. The `pdfcraft-js` crate embeds an Acrobat-compatible JavaScript interpreter capable of executing document-level scripts, field calculation scripts, and interactive event handlers [CLAUDE.md:18-20].

For details, see [Document Comparison & JavaScript](#4.7).

Sources: [CLAUDE.md:18-20]()

---

```mermaid
graph TB
    subgraph "Feature Crate Interoperability"
        O["pdfcraft-organize"] --> E["pdfcraft-engine"]
        A["pdfcraft-annot"] --> E
        F["pdfcraft-forms"] --> E
        Ed["pdfcraft-edit"] --> E
        R["pdfcraft-redact & pdfcraft-sign"] --> E
        Ex["pdfcraft-export"] --> E
        C["pdfcraft-compare & pdfcraft-js"] --> E
    end

    Sources: [CLAUDE.md:23-24]()
```

---


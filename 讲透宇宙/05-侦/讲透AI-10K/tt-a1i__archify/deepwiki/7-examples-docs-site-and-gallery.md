<!-- source: DeepWiki mcp.deepwiki.com · repo tt-a1i/archify · page 7 Examples, Docs Site and Gallery · fetched 2026-11-19 -->

# Examples, Docs Site and Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/examples/lifecycle-agent-run.html](archify/examples/lifecycle-agent-run.html)
- [docs/gallery.html](docs/gallery.html)
- [docs/gallery/artifacts/agent-run.lifecycle.html](docs/gallery/artifacts/agent-run.lifecycle.html)
- [docs/gallery/artifacts/deployment-release.lifecycle.html](docs/gallery/artifacts/deployment-release.lifecycle.html)
- [docs/gallery/manifest.json](docs/gallery/manifest.json)
- [examples/archify-repo-grid.html](examples/archify-repo-grid.html)
- [examples/archify-repo.html](examples/archify-repo.html)
- [examples/lifecycle-agent-run.html](examples/lifecycle-agent-run.html)
- [examples/maka-architecture.html](examples/maka-architecture.html)
- [examples/rag-pipeline.html](examples/rag-pipeline.html)

</details>



This section provides a high-level overview of Archify's bundled example diagrams, their rendered artifacts, the Proof Lab gallery hosted in the documentation site, and the public Astro website. These components showcase Archify's core capabilities, provide canonical references for schema and layout validation, and serve as the project's external face for users and contributors.

## Bundled JSON IR Examples and Rendered Artifacts

Archify bundles a carefully selected set of canonical JSON Intermediate Representation (IR) example files covering all supported diagram types. These examples serve dual roles: 

- As golden fixture inputs to the automated test suite ensuring consistent and correct rendering.
- As reference scenarios illustrating typical use cases and showcasing distinct visual styles and layout features.

Each example JSON file corresponds to a rendered HTML artifact demonstrating the final visual output for that scenario. Common diagram types included are:

| Diagram Type  | Example File                         | Description Highlight                                 |
|---------------|------------------------------------|------------------------------------------------------|
| Architecture  | `web-app.architecture.json`         | Uses grid layouts, nested regions, and semantic coloring. |
| Workflow      | `agent-tool-call.workflow.json`     | Highlights lane-based layout, orthogonal routing, and phases. |
| Sequence      | `cache-miss-request.sequence.json`  | Demonstrates lifelines, activation bars, and message ordering. |
| Data Flow     | `product-analytics.dataflow.json`   | Shows multi-stage processing and secure boundary visualization. |
| Lifecycle     | `agent-run.lifecycle.json`           | Presents state bands (Phase, Event, Outcome) and transitions. |
| ERD           | `erd-orders.erd.json`                | Entity-relationship modeling with cardinality and attributes. |
| Class         | `class-payments.class.json`          | Class diagrams with bus routing and member visibility. |
| Tree          | `tree.json`                         | Illustrates hierarchical parent-child relations.        |
| Timeline      | `timeline.json`                     | Events aligned over time axis.                          |
| Waterfall     | `waterfall.json`                    | Latency spans and dependencies in request pipelines.   |
| RAG Pipeline  | `rag-pipeline.json`                 | Example of pipeline flow using the signal-flow visual style. |
| Maka          | `maka-architecture.json`            | Modern microservices stack sample with semantic classes.|

For a comprehensive technical breakdown of these JSON IR files and their roles as test golden fixtures, see the child page [Bundled JSON IR Examples](#7.1).

### Bridging Natural Language and Code Entities through Examples

Archify’s examples serve as bridges linking system concepts in natural language to the concrete code artifacts that realize them.

```mermaid
flowchart LR
  NL["Natural Language Specification"]
  IR["JSON Intermediate Representation (IR)"]
  Validator["validate() - AJV Schema Validators"]
  Renderer["render-<diagramType>.mjs"]
  Template["assets/template.html - HTML + CSS + JS Template"]
  Output["Rendered Interactive HTML Artifact"]

  NL -->|LLM / manual authoring| IR
  IR -->|Schema validation| Validator
  Validator -->|Passed IR| Renderer
  Renderer -->|Injects SVG + Viewer scripts| Template
  Template --> Output
```

This flow encapsulates how an example scenario moves from a domain or system description, through JSON IR validation and rendering, to a polished HTML deliverable ready for viewing or embedding.

```mermaid
flowchart TD
  subgraph "Sample 'Agent Tool Call' Workflow Diagram"
    A[Input: 'agent-tool-call.workflow.json']
    B[Code: render-workflow.mjs]
    C[Layout: Lane centers, orthogonal edges, phases]
    D[Output: docs/gallery/artifacts/agent-tool-call.workflow.html]
  end

  A --> B
  B --> C
  C --> D
```

Sources:
- [examples/lifecycle-agent-run.html:1-144]()
- [examples/web-app-rendered.html:1-81]()
- [docs/gallery/manifest.json:1-228]()

## Documentation Site and Proof Lab Gallery

The `docs/` directory hosts a standalone GitHub Pages website presenting Archify’s documentation and a **Proof Lab gallery** of validated, curated example artifacts.

- The site root `docs/index.html` acts as a project landing page showcasing key diagrams and linking to start guides, references, and the gallery.
- The gallery page (`docs/gallery.html`) displays 11 rigorously validated scenario artifacts with interactive previews. Each diagram preview links directly to both the exact JSON source and the rendered HTML artifact.
- The gallery manifest (`docs/gallery/manifest.json`) contains metadata records including diagram IDs, types, node and edge counts, file paths, SHA-256 hashes, and detailed layout composition metrics such as route crossings, spacing, and label clearance. This acts as an authoritative record of artifact integrity and quality.
- Theme presets like `classic` and `signal-flow` are demonstrated interactively, showing Archify's flexible rendering style system.

The docs site uses a FOUC guard script to resolve theme preferences before first paint, ensuring a flicker-free user experience. It is built and updated through dedicated build scripts (`build-gallery.mjs`, `build-guide.mjs`, etc.) that assemble screenshots, manifest entries, and social previews.

For in-depth details on the docs site architecture, gallery manifest format, and update workflows, see [Documentation Site and Proof Lab Gallery](#7.2).

Sources:
- [docs/gallery.html:1-105]()
- [docs/gallery/manifest.json:1-228]()
- [docs/gallery/artifacts/agent-tool-call.workflow.html:1-33]()
- [examples/lifecycle-agent-run.html:135-181]()

## Astro Website Rebuild

Separately from the docs site, there is a full-featured modern public website built with [Astro](https://astro.build/), React, and TypeScript located in the `website/` directory.

- The website pulls from the shared gallery/community data and localization resources to present up-to-date project information and case studies.
- It implements robust layout components, theming support, local fonts, and Cloudflare integration for fast global delivery.
- The website has its own comprehensive test and evidence suite ensuring CI/CD stability, correctness of output, and continuity of visual brand assets.

This Astro-based site provides a scalable foundation for marketing, community engagement, and documentation beyond the basic GitHub Pages site.

For the full technical exploration of this website project's structure, build tools, and testing setup, see [Astro Website Rebuild](#7.3).

Sources:
- [website/** (not shown) for reference]()

## README Showcase and Marketing Proofs

Archify automatically generates a variety of marketing and community outreach proofs, which are crucial for project visibility, trust, and contributor recognition:

- README showcase artifacts: curated example diagrams embedded in the GitHub repository README files.
- Live-proof GIF and JSON scenes (`archify-live-proof.gif` and `.json`) demonstrating diagram animation and interactivity.
- Brand lockups, sponsor assets, community QR codes, and contributor cards showcasing people and supporters dynamically.
- These assets are kept fresh and consistent via a dedicated test set (`readme-showcase` tests) ensuring that marketing materials always reflect the current codebase and visual identity.

For implementation details and maintenance workflows of these marketing artifacts, see [README Showcase and Marketing Proofs](#7.4).

Sources:
- [docs/assets/archify-live-proof.json:1-41]()
- [docs/assets/archify-live-proof.gif:1-41]()

---

## Child Pages for Deep Dives

- [Bundled JSON IR Examples](#7.1) — Detailed examination of the canonical example JSON files, their schema particulars, and their associated rendered HTML artifacts across all diagram types.
- [Documentation Site and Proof Lab Gallery](#7.2) — Full explanation of the docs site structure, build scripts, gallery manifest, composition metrics, and case studies.
- [Astro Website Rebuild](#7.3) — Comprehensive coverage of the Astro + React + TypeScript website project, including pages, components, localization, and testing.
- [README Showcase and Marketing Proofs](#7.4) — How README showcase, live proofs, brand assets, and contributor recognition materials are generated and validated.

---

This section ties together Archify's example-driven validation, public-facing documentation, and marketing proofs, providing users and maintainers with canonical references and project narrative artifacts.

Sources:
- [examples/web-app-rendered.html:1-81]()
- [examples/lifecycle-agent-run.html:1-144]()
- [docs/gallery.html:1-105]()
- [docs/gallery/manifest.json:1-228]()
- [docs/assets/archify-live-proof.json:1-41]()

---


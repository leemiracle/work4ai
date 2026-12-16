<!-- source: DeepWiki mcp.deepwiki.com · repo ningbainb/deepseek-harness-desktop · page 6 Website & Documentation · fetched 2026-11-13 -->

# Website & Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/dsh-desktop/src/electron-app.mjs](apps/dsh-desktop/src/electron-app.mjs)
- [docs/archive/desktop-2.5-dsh-coupling-audit.json](docs/archive/desktop-2.5-dsh-coupling-audit.json)
- [docs/archive/desktop-2.5-dsh-coupling-audit.md](docs/archive/desktop-2.5-dsh-coupling-audit.md)
- [docs/desktop.md](docs/desktop.md)
- [docs/launch/release-notes.md](docs/launch/release-notes.md)
- [docs/plugins.md](docs/plugins.md)
- [packages/dsh-web-ui-settings/README.i18n.yaml](packages/dsh-web-ui-settings/README.i18n.yaml)
- [packages/dsh-web-ui-settings/README.md](packages/dsh-web-ui-settings/README.md)
- [packages/dsh-web-ui-settings/README.zh.md](packages/dsh-web-ui-settings/README.zh.md)
- [packages/dsh-web-ui-settings/src/allowlist.ts](packages/dsh-web-ui-settings/src/allowlist.ts)
- [packages/dsh-web-ui-settings/src/bridge.ts](packages/dsh-web-ui-settings/src/bridge.ts)
- [packages/dsh-web-ui-settings/tests/bridge.spec.ts](packages/dsh-web-ui-settings/tests/bridge.spec.ts)
- [scripts/feature-baseline.json](scripts/feature-baseline.json)
- [scripts/validate-website.mjs](scripts/validate-website.mjs)
- [scripts/validate-website.test.mjs](scripts/validate-website.test.mjs)
- [scripts/verify-docs.mjs](scripts/verify-docs.mjs)
- [scripts/verify-docs.test.mjs](scripts/verify-docs.test.mjs)
- [website/index.html](website/index.html)
- [website/llms.txt](website/llms.txt)
- [website/robots.txt](website/robots.txt)
- [website/sitemap.xml](website/sitemap.xml)

</details>



This section provides an overview of the public-facing website and the extensive documentation corpus associated with the DeepSeek Harness Desktop project. It serves to orient technical users to the structure and purpose of these resources while linking to detailed child pages that delve into specific aspects of the website and documentation.

---

## Overview

The DeepSeek Harness Desktop project maintains a dedicated public website and a comprehensive documentation set under the `docs/` directory in the repository. These resources are essential for communicating product information, usage instructions, release notes, architectural decisions, and community guidance.

The website serves as the primary marketing and informational portal for users, offering download links, feature highlights, changelogs, and privacy policy details. The documentation corpus includes user guides, architectural rationales (ADRs), design plans, archive audits, and tooling to verify and maintain documentation consistency.

These resources are closely integrated into the project’s CI/CD workflows and release management to ensure that the public website always reflects the latest verified desktop release version and that documentation remains accurate and complete.

---

## Public Marketing Website

The public site is located under the `website/` directory and consists primarily of static assets enhanced by scripting and validation tooling. Its main entry is a localized HTML page (`website/index.html`) that carries metadata essential for SEO, social media sharing, canonical URLs, and structured data catering to search engines and site verification services.

The website features dynamically hydrated GitHub release statistics such as star counts and download links for each platform-specific installer (Windows, macOS, Linux). These URLs are carefully vetted to ensure they point to direct GitHub asset downloads without intermediary telemetry or redirection, preserving user trust and tracking integrity.

Validation scripts (`scripts/validate-website.test.mjs`) enforce consistency between the desktop application version and the website version displayed, check semantic correctness of metadata including FAQ structured data, and verify the absence of stale or obsolete references in social screenshots or canonical URLs.

SEO optimization is thoroughly addressed with meta tags for description, keywords, author attribution, robots directive, and social sharing previews (OG and Twitter cards). The website is deployed via GitHub Pages and uses a custom domain `1521003.xyz` with matching configuration files (`website/CNAME`).

For detailed website architecture, theming, assets, and deployment workflows, see the child page [Marketing Website](#6.1).

---

## Documentation Corpus: Docs, Plans & Archive

The documentation resides in the `docs/` directory and covers multiple facets:

- **Architectural Decision Records (ADRs):** Capturing design choices and rationale for project evolution.
- **User Guides:** Comprehensive manuals and how-tos for installation, configuration, and usage.
- **Release Notes & Launch Documentation:** Detailed changelogs, upgrade instructions, and release manifests tied to specific versions.
- **Archive Audits:** Historical audits for past releases, plugin compatibility, coupling audits, and platform-specific notes.
- **i18n README Pairs:** Language-specific readme files (Chinese and English) to accommodate a broader user base.
- **Verification Tooling:** Scripts and tests (e.g., `scripts/verify-docs.mjs`) to ensure documentation completeness, adherence to formatting standards, and update synchronization.

This corpus is vital for maintainers, contributors, and advanced users who require in-depth technical backgrounds and procedural contexts. Documentation updates are integrated into PR reviews and CI checks to maintain quality and reduce regressions.

For comprehensive details on the documentation layout, plans, tooling, and archival information, see the child page [Docs, Plans & Archive](#6.2).

---

## Relationship Between Website and Documentation

The website and the documentation form a critical user-facing interface for the project’s lifecycle:

- The **website** presents the polished, high-level narrative, direct download links, and up-to-date release highlights targeted to end users and potential adopters.
- The **documentation** gives deeper, technical insight, operational procedures, and historical context aimed primarily at users needing detailed guidance and contributors involved in development or maintenance.

Both parts leverage continuous integration tests to maintain accuracy, version alignment, and quality assurance. The website reflects the current stable release version validated by native platform tests, and the documentation includes detailed upgrade and rollback strategies that users can rely on during transitions.

---

## Code & Resource Pointers

- Website main HTML and SEO meta tags:
  - `website/index.html:1-114`  
- Website validation and testing tooling illustrating integration of version checks and asset validation:
  - `scripts/validate-website.test.mjs:1-122`
- Documentation plans, ADRs, audits and tooling for document correctness and coverage:
  - `docs/archive/desktop-2.5-dsh-coupling-audit.md:1-71`
  - `scripts/verify-docs.mjs` (not shown fully in this excerpt)
- Desktop app version and release integration visible in site metadata:
  - `README.md:1-215`
  - `README.en.md:1-86`

---

## Diagrams: Bridging Natural Language to Code Entities

### Diagram 1: Website to Code Entity Relationship

```mermaid
graph TD
  A["Public Marketing Website (website/index.html)"] --> B["Static HTML + SEO Metadata"]
  A --> C["Hydrated Release Stats (GitHub API)"]
  C --> D["scripts/validate-website.test.mjs"]
  D --> E["Validation: version alignment, asset URLs"]
  A -.-> F["Deployed on GitHub Pages with custom domain (1521003.xyz)"]

  click B href "website/index.html:1-114"
  click D href "scripts/validate-website.test.mjs:1-122"
```

### Diagram 2: Documentation Corpus Structure

```mermaid
graph TD
  A["Documentation Corpus (docs/)"] --> B["Architectural Decision Records (ADRs)"]
  A --> C["User Guides & Launch Notes"]
  A --> D["Archive Audits (plugin audits, coupling)"]
  A --> E["Verification Tooling (scripts/verify-docs.mjs)"]
  E --> F["Ensures correctness, coverage, and i18n consistency"]

  click B href "docs/archive/desktop-2.5-dsh-coupling-audit.md:1-71"
  click E href "scripts/verify-docs.mjs"
```

---

# Summary

The DeepSeek Harness Desktop project’s public website and documentation form a tightly coupled, comprehensive ecosystem for users and contributors. The website provides an accessible, SEO-optimized experience with live release asset data, while the documentation offers deep technical and procedural knowledge documented through ADRs, upgrade plans, and verification tests.

This section serves as the high-level parent for two in-depth descendant pages, which should be consulted for detailed architecture, deployment details, and documentation maintenance practices:

- For details on the public marketing site, structure, theming, and deployment: see [Marketing Website](#6.1).
- For documentation organization, ADRs, plans, archives, and verification tooling: see [Docs, Plans & Archive](#6.2).

---

### Sources

- `README.md:1-215`  
- `README.en.md:1-86`  
- `website/index.html:1-114`  
- `scripts/validate-website.test.mjs:1-122`  
- `docs/archive/desktop-2.5-dsh-coupling-audit.md:1-71`  
- `docs/desktop.md:1-36` (overview context)

---


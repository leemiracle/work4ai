<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.github/plugin/plugin.json](.github/plugin/plugin.json)
- [.release-please-manifest.json](.release-please-manifest.json)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.ar.md](README.ar.md)
- [README.cn.md](README.cn.md)
- [README.es.md](README.es.md)
- [README.fr.md](README.fr.md)
- [README.ja.md](README.ja.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pl.md](README.pl.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.ru.md](README.ru.md)
- [README.ua.md](README.ua.md)
- [README.zh-TW.md](README.zh-TW.md)
- [VERSION](VERSION)
- [package.json](package.json)
- [providers/README.md](providers/README.md)
- [providers/recruitee.mjs](providers/recruitee.mjs)
- [providers/smartrecruiters.mjs](providers/smartrecruiters.mjs)
- [scaffolder/package.json](scaffolder/package.json)
- [tests/README.md](tests/README.md)
- [tests/providers/recruitee.test.mjs](tests/providers/recruitee.test.mjs)
- [tests/providers/smartrecruiters.test.mjs](tests/providers/smartrecruiters.test.mjs)
- [tests/root-tests-registration.test.mjs](tests/root-tests-registration.test.mjs)
- [web/CHANGELOG.md](web/CHANGELOG.md)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)

</details>



**career-ops** (also known as **careerops**) is a technical, local-first framework designed to turn any AI coding CLI into a high-fidelity job search command center [README.md:59-61](). Version `1.33.0` [VERSION:1]() delivers a precise filtering engine that prioritizes intentionality and human-in-the-loop decision-making over automated mass applications [README.md:61-70]().

It bridges the gap between raw job listings and professional applications by providing an automated evaluation pipeline, a zero-token discovery engine, and a robust document generation system—all managed through flat files in your local environment.

---

### Core Philosophy

The system is built on three foundational pillars:
1.  **Local-First:** All sensitive data (CVs, application history, notes) remains on your machine. The system uses a flat-file database architecture (primarily `applications.md` and `portals.yml`) to ensure portability and privacy [package.json:46-48]().
2.  **AI-Agnostic:** While optimized for **Claude Code**, the system supports any agent-skill standard CLI, including **Gemini CLI**, **Codex**, **OpenCode**, and **Grok** [package.json:4-8](), [README.md:61-76](). For cost management and routing strategies, see [Supported AI CLIs & Cost Management](#1.2).
3.  **Human-in-the-Loop:** The system never submits applications automatically. It provides intelligence (Block A-H evaluations, tailored CVs, and negotiation scripts), but the final decision and action always reside with the user [README.cn.md:61-80]().

For installation prerequisites and first-run setup, see [Getting Started & Setup](#1.1).

Sources: [README.md:59-76](), [package.json:4-8](), [VERSION:1]()

---

### System Architecture Map

The following diagram maps the high-level subsystems to their primary code entities, bridging natural language concepts to the actual codebase structure.

**System Architecture Map**
```mermaid
graph TD
    subgraph Discovery ["Discovery Engine (scan.mjs)"]
        Scanner["scan.mjs"]
        PortalsConfig["portals.yml"]
        ProviderModules["providers/*.mjs"]
    end

    subgraph Evaluation ["Evaluation Pipeline"]
        Runner["batch-runner.sh"]
        OfertaMode["modes/oferta.md"]
        Evaluators["gemini-eval.mjs / ollama-eval.mjs"]
    end

    subgraph Artifacts ["Document Generation"]
        PDFGen["generate-pdf.mjs"]
        CVVerify["verify-cv-facts.mjs"]
        Tailor["openai-tailor.mjs"]
    end

    subgraph Tracking ["Lifecycle & Tracking"]
        TrackerScript["tracker.mjs"]
        AppLedger["applications.md"]
        VerifyPipeline["verify-pipeline.mjs"]
    end

    PortalsConfig --> Scanner
    ProviderModules --> Scanner
    Scanner --> AppLedger
    AppLedger --> Runner
    Runner --> OfertaMode
    OfertaMode --> PDFGen
    PDFGen --> CVVerify
    AppLedger --> TrackerScript
    TrackerScript --> VerifyPipeline
```
Sources: [package.json:22-65](), [README.md:59-70]()

---

### Data Contract: Two-Layer Architecture

`career-ops` maintains a strict boundary between core engine files and user data through a two-layer data contract. This allows seamless system updates without overwriting personal career information or custom profiles.

| Layer | Primary Files / Paths | Responsibility |
| :--- | :--- | :--- |
| **System Layer** | `update-system.mjs`, `modes/`, `scripts/`, `providers/` | Logic, prompts, templates, and scanners. Updated via `npm run update` [package.json:31-34](). |
| **User Layer** | `cv.md`, `profile.yml`, `data/`, `applications.md`, `portals.yml` | Personal facts, job history, and configuration. Never overwritten by the updater. |

For a deep dive into `SYSTEM_PATHS`, `USER_PATHS`, fork-local paths, path resolution, and the update lifecycle, see [Data Contract: System vs. User Layer](#1.3).

Sources: [package.json:31-34](), [README.cn.md:61-68]()

---

### Major Subsystems

- **Evaluation Pipeline:** Ingests JDs and evaluates candidate fit using the A-H framework (`modes/oferta.md`, `batch-runner.sh`) [CHANGELOG.md:8]().
- **Job Discovery & Scanning:** Zero-token parsing of portals (`scan.mjs`, `portals.yml`, `providers/`) [package.json:38-45]().
- **CV & Document Generation:** Generates ATS-optimized PDFs and LaTeX exports (`generate-pdf.mjs`, `verify-cv-facts.mjs`) [package.json:22-27]().
- **Application Tracking & Lifecycle:** Manages flat-file records (`applications.md`, `tracker.mjs`) [package.json:46]().
- **Dashboard & Web UI:** Provides local visualization via Go TUI (`dashboard/main.go`) and Next.js web application (`web/`) [package.json:68-69](), [web/package.json:5-12]().

Sources: [package.json:22-69](), [CHANGELOG.md:8](), [web/package.json:5-12]()

---

### Manifesto, Community & Governance

The project is governed by the **CareerOps Manifesto**, outlining candidate rights in an AI-driven hiring landscape. It includes an auditable cryptographic signature ledger in `SIGNATURES.md` managed by `manifesto.mjs` [package.json:71]().

**Manifesto & Signature Logic**
```mermaid
graph LR
    subgraph Public ["Public Engagement"]
        ManifestoDoc["MANIFESTO.md"]
        Guestbook["GitHub Discussions"]
    end

    subgraph Logic ["Ingestion Pipeline"]
        ManifestoScript["manifesto.mjs"]
        LedgerBot["ledger-bot (CI)"]
    end

    subgraph Ledger ["Audit Trail"]
        SignaturesFile["SIGNATURES.md"]
    end

    Guestbook --> LedgerBot
    LedgerBot --> ManifestoScript
    ManifestoScript --> SignaturesFile
    ManifestoDoc -.-> SignaturesFile
```
For details on contributor recognition, the audit ledger, and governance rules, see [Manifesto, Community & Governance](#1.4).

Sources: [package.json:71](), [README.cn.md:87-90]()

---

### Child Pages

*   [Getting Started & Setup](#1.1) — Prerequisites, npx installer, onboarding, and `doctor.mjs` verification.
*   [Supported AI CLIs & Cost Management](#1.2) — AI-agnostic CLI routing, spend tiers, and local Ollama models.
*   [Data Contract: System vs. User Layer](#1.3) — Boundary between system files and user files, path resolvers, and update lifecycles.
*   [Manifesto, Community & Governance](#1.4) — CareerOps Manifesto, `SIGNATURES.md` ledger, and governance documentation.

---


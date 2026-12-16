<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · page 4 CV & Document Generation · fetched 2026-11-19 -->

# CV & Document Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-cv-html.mjs](build-cv-html.mjs)
- [build-cv-latex.mjs](build-cv-latex.mjs)
- [modes/pdf.md](modes/pdf.md)
- [templates/cv-template.html](templates/cv-template.html)
- [templates/cv-template.zh-minimal.html](templates/cv-template.zh-minimal.html)
- [templates/resume-template.html](templates/resume-template.html)
- [tests/cv-dollar-pattern.test.mjs](tests/cv-dollar-pattern.test.mjs)
- [tests/cv-latex-bullet-bold.test.mjs](tests/cv-latex-bullet-bold.test.mjs)
- [tests/theme-style.test.mjs](tests/theme-style.test.mjs)
- [tests/zh-minimal-template.test.mjs](tests/zh-minimal-template.test.mjs)
- [tests/zh-minimal-theme.test.mjs](tests/zh-minimal-theme.test.mjs)

</details>



The Document Generation subsystem transforms a candidate's raw data and Job Descriptions (JD) into high-fidelity, ATS-optimized artifacts. It is designed to be **AI-assisted but human-verified**, ensuring that tailored CVs remain factually accurate while maximizing relevance to specific roles.

## Pipeline Overview

The generation process follows a structured 22-step pipeline defined in `modes/pdf.md` [modes/pdf.md:6-45](). It bridges the gap between the **User Layer** (Markdown/YAML source files) and the **System Layer** (HTML/LaTeX templates).

### The Generation Workflow

1. **Source Analysis**: The system reads `cv.md` and `config/profile.yml` as the primary sources of truth.
2. **Skill-Gap Check**: A zero-LLM pass identifies requirements in the JD and classifies them against the candidate's history into `existing`, `supportedByResume`, or `gap` buckets [modes/pdf.md:17-27]().
3. **Tailoring**: The AI agent rewrites the summary and reorders experience bullets based on a recruiter-side risk map [modes/pdf.md:34-40]().
4. **Payload Emission**: Instead of generating raw HTML, the AI emits a compact JSON payload validated by schema helpers [build-cv-html.mjs:35]().
5. **Rendering**: A deterministic builder merges the JSON into a localized template [build-cv-html.mjs:5-12]().
6. **Fact Verification**: The `verify-cv-facts.mjs` utility scans the output for unverified metrics or forbidden phrases [modes/pdf.md:44-45]().
7. **Final Export**: Playwright renders the final PDF or the LaTeX engine produces the `.tex` source [generate-pdf.mjs:33-34]().

### Natural Language to Code Entity Mapping

Document Generation Logic Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Tailor my CV for this JD""]
        B[""Check for missing skills""]
        C[""Apply a modern theme""]
        D[""Export to PDF""]
    end

    subgraph "Code Entity Space"
        A --> E[""modes/pdf.md""]
        B --> F[""jd-skill-gap.mjs""]
        C --> G[""theme-style.mjs""]
        D --> H[""generate-pdf.mjs""]
        
        E --> I[""build-cv-html.mjs""]
        I --> J[""templates/cv-template.html""]
        G --> K[""config/profile.yml""]
    end
```
Sources: [modes/pdf.md:1-45](), [build-cv-html.mjs:1-12](), [theme-style.mjs:1-10](), [generate-pdf.mjs:1-34]()

---

## Output Formats & Child Pages

Career-ops supports multiple output formats to suit different market needs and candidate preferences. The following sections provide high-level summaries linking to detailed child pages:

### PDF Generation Pipeline
The PDF pipeline uses Headless Chromium via Playwright to ensure that the generated document is byte-identical to the source HTML and perfectly parseable by Applicant Tracking Systems (ATS) [generate-pdf.mjs:33-34](). It includes layout verification and dynamic style injection (`theme-style.mjs`) [tests/theme-style.test.mjs:1-20]().
For details, see [PDF Generation Pipeline](#4.1).

### LaTeX CV Export
For candidates in academia or highly technical fields, the system provides a LaTeX pipeline (`build-cv-latex.mjs`, `generate-latex.mjs`). It handles LaTeX-specific escaping and Markdown-to-LaTeX conversion (e.g., transforming `**bold**` to `\textbf{...}`) [build-cv-latex.mjs:16-33]().
For details, see [LaTeX CV Export](#4.2).

### Cover Letters & Outreach
The system generates tailored cover letters and outreach messages using the same source-of-truth logic via scripts like `generate-cover-letter.mjs` and mode definitions (`modes/cover.md`), including placeholder verification checks.
For details, see [Cover Letters & Outreach](#4.3).

### CV Fact Gate & Verification
Before a PDF or document is finalized, it passes through the `verify-cv-facts.mjs` fact gate to check for unverified metrics, forbidden phrases, and section ordering anomalies.
For details, see [CV Fact Gate & Verification](#4.4).

---

## Safety, Integrity & Component Architecture

A core philosophy of the system is preventing "AI Hallucinations" in professional documents and ensuring layout integrity through optional section stripping (`cv-sections-core.mjs`) [cv-sections-core.mjs:4-17]().

System Component Interaction Map
```mermaid
graph LR
    subgraph "Input Layer"
        CV[""cv.md""]
        PROF[""profile.yml""]
        JD[""jd/current.md""]
    end

    subgraph "Processing Layer"
        BUILDER[""build-cv-html.mjs""]
        STRIPPER[""cv-sections-core.mjs""]
        THEMER[""theme-style.mjs""]
    end

    subgraph "Verification Layer"
        GATE[""verify-cv-facts.mjs""]
    end

    subgraph "Output Layer"
        PDF[""generate-pdf.mjs""]
        TEX[""build-cv-latex.mjs""]
    end

    CV & PROF & JD --> BUILDER
    BUILDER --> STRIPPER
    STRIPPER --> THEMER
    THEMER --> GATE
    GATE --> PDF
    CV & PROF & JD --> TEX
```
Sources: [cv-sections-core.mjs:1-32](), [build-cv-html.mjs:28-34](), [generate-pdf.mjs:42-45](), [modes/pdf.md:42-45]()

### Theming and Customization

Visual styles are controlled via `config/profile.yml` and injected into templates as CSS variables [templates/cv-template.html:8-19]().

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Accent Color** | Primary color for headings and links | `--accent-color` [templates/cv-template.html:12]() |
| **Typography** | ATS-safe fonts (Space Grotesk / DM Sans) | `--font-family` [templates/cv-template.html:14]() |
| **Page Format** | Automatic Letter/A4 detection based on location | `generate-pdf.mjs` [generate-pdf.mjs:7]() |
| **Profile Photo** | Opt-in support for regional market standards | `.cv-photo` [templates/cv-template.html:118-130]() |

Sources: [templates/cv-template.html:8-19](), [generate-pdf.mjs:7-8]()

---


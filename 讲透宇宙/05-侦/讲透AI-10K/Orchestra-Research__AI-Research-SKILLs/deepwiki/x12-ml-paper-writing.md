<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page ML Paper Writing · fetched 2026-11-19 -->

# ML Paper Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [20-ml-paper-writing/academic-plotting/SKILL.md](20-ml-paper-writing/academic-plotting/SKILL.md)
- [20-ml-paper-writing/academic-plotting/references/data-visualization.md](20-ml-paper-writing/academic-plotting/references/data-visualization.md)
- [20-ml-paper-writing/academic-plotting/references/diagram-generation.md](20-ml-paper-writing/academic-plotting/references/diagram-generation.md)
- [20-ml-paper-writing/academic-plotting/references/style-guide.md](20-ml-paper-writing/academic-plotting/references/style-guide.md)
- [20-ml-paper-writing/ml-paper-writing/SKILL.md](20-ml-paper-writing/ml-paper-writing/SKILL.md)
- [20-ml-paper-writing/ml-paper-writing/references/checklists.md](20-ml-paper-writing/ml-paper-writing/references/checklists.md)
- [20-ml-paper-writing/ml-paper-writing/references/citation-workflow.md](20-ml-paper-writing/ml-paper-writing/references/citation-workflow.md)
- [20-ml-paper-writing/ml-paper-writing/references/reviewer-guidelines.md](20-ml-paper-writing/ml-paper-writing/references/reviewer-guidelines.md)
- [20-ml-paper-writing/ml-paper-writing/references/sources.md](20-ml-paper-writing/ml-paper-writing/references/sources.md)
- [20-ml-paper-writing/ml-paper-writing/references/writing-guide.md](20-ml-paper-writing/ml-paper-writing/references/writing-guide.md)
- [20-ml-paper-writing/ml-paper-writing/templates/README.md](20-ml-paper-writing/ml-paper-writing/templates/README.md)
- [20-ml-paper-writing/ml-paper-writing/templates/aaai2026/README.md](20-ml-paper-writing/ml-paper-writing/templates/aaai2026/README.md)
- [20-ml-paper-writing/ml-paper-writing/templates/aaai2026/aaai2026-unified-supp.tex](20-ml-paper-writing/ml-paper-writing/templates/aaai2026/aaai2026-unified-supp.tex)
- [20-ml-paper-writing/ml-paper-writing/templates/aaai2026/aaai2026-unified-template.tex](20-ml-paper-writing/ml-paper-writing/templates/aaai2026/aaai2026-unified-template.tex)
- [20-ml-paper-writing/presenting-conference-talks/SKILL.md](20-ml-paper-writing/presenting-conference-talks/SKILL.md)
- [20-ml-paper-writing/presenting-conference-talks/references/slide-templates.md](20-ml-paper-writing/presenting-conference-talks/references/slide-templates.md)
- [20-ml-paper-writing/systems-paper-writing/SKILL.md](20-ml-paper-writing/systems-paper-writing/SKILL.md)
- [20-ml-paper-writing/systems-paper-writing/references/checklist.md](20-ml-paper-writing/systems-paper-writing/references/checklist.md)
- [20-ml-paper-writing/systems-paper-writing/references/reviewer-guidelines.md](20-ml-paper-writing/systems-paper-writing/references/reviewer-guidelines.md)
- [20-ml-paper-writing/systems-paper-writing/references/section-blueprints.md](20-ml-paper-writing/systems-paper-writing/references/section-blueprints.md)
- [20-ml-paper-writing/systems-paper-writing/references/systems-conferences.md](20-ml-paper-writing/systems-paper-writing/references/systems-conferences.md)
- [CITATION.cff](CITATION.cff)
- [demos/scientific-plotting-demo/README.md](demos/scientific-plotting-demo/README.md)
- [demos/scientific-plotting-demo/figures/fig_andes_architecture.png](demos/scientific-plotting-demo/figures/fig_andes_architecture.png)
- [demos/scientific-plotting-demo/figures/fig_andes_architecture_attempt1.png](demos/scientific-plotting-demo/figures/fig_andes_architecture_attempt1.png)
- [demos/scientific-plotting-demo/figures/fig_andes_architecture_attempt2.png](demos/scientific-plotting-demo/figures/fig_andes_architecture_attempt2.png)

</details>



## Purpose and Scope

This document describes the ML Paper Writing skill located in [20-ml-paper-writing/ml-paper-writing/SKILL.md:1-173](), which provides expert guidance for writing publication-ready ML/AI papers targeting top conferences (NeurIPS, ICML, ICLR, ACL, AAAI, COLM). The skill combines writing philosophy from prominent researchers with practical tools including LaTeX templates, citation verification APIs, and conference-specific checklists.

**When to use this skill**: When drafting papers from research repositories, structuring technical arguments, verifying citations, formatting for conference submission, or converting between venue formats.

For information about other research skills, see [Skills Library](#5) for the complete catalog of 98 skills across 23 categories.

Sources: [20-ml-paper-writing/ml-paper-writing/SKILL.md:1-173]()

---

## Skill Architecture

The ML Paper Writing skill follows the standard skill structure with progressive disclosure: a concise `SKILL.md` navigation hub plus deep reference documentation in the `references/` subdirectory.

### File Structure

```mermaid
graph TB
    Root["20-ml-paper-writing/ml-paper-writing/"]
    Root --> Skill["SKILL.md<br/>(173 lines shown)"]
    Root --> Refs["references/"]
    Root --> Templates["templates/"]
    
    Skill --> YAMLFront["YAML Frontmatter<br/>Lines 1-8"]
    Skill --> CorePhilosophy["Core Philosophy<br/>Lines 17-29"]
    Skill --> CitationRule["Citation Rule<br/>Lines 31-86"]
    Skill --> Workflow0["Workflow 0: Starting from a Research Repository<br/>Lines 90-173"]
    
    Refs --> Checklists["checklists.md<br/>Conference requirements"]
    Refs --> ReviewerGuide["reviewer-guidelines.md<br/>Scoring criteria"]
    Refs --> Sources["sources.md<br/>Bibliography"]
    
    Templates --> NeurIPS["neurips2025/"]
    Templates --> ICML["icml2026/"]
    Templates --> ICLR["iclr2026/"]
    Templates --> ACL["acl/"]
    Templates --> AAAI["aaai2026/"]
    Templates --> COLM["colm2025/"]
```

Sources: [20-ml-paper-writing/ml-paper-writing/SKILL.md:1-173]()

---

## Critical Feature: Citation Verification

The most important feature of this skill is its **citation hallucination prevention system**. AI-generated citations have a documented ~40% error rate [20-ml-paper-writing/ml-paper-writing/SKILL.md:36](), making this the #1 rule in academic writing with AI assistance.

### The Golden Rule

```
NEVER generate BibTeX entries from memory. ALWAYS fetch programmatically.
```

[20-ml-paper-writing/ml-paper-writing/SKILL.md:41]() establishes this as a mandatory workflow requirement with explicit placeholders when verification fails.

### Citation Verification Pipeline

```mermaid
flowchart TD
    Start["User needs citation"]
    
    Search["Step 1: Search<br/>Semantic Scholar API<br/>or Exa MCP"]
    
    Verify["Step 2: Verify Existence<br/>Confirm in 2+ sources<br/>(S2 + CrossRef/arXiv)"]
    
    GetDOI["Step 3: Get DOI<br/>Extract from metadata"]
    
    FetchBib["Step 4: Fetch BibTeX<br/>doi_to_bibtex() function<br/>CrossRef content negotiation"]
    
    VerifyClaim["Step 5: Verify Claims<br/>Access paper text<br/>Confirm claim appears"]
    
    AddToBib["Step 6: Add to .bib<br/>Use verified entry"]
    
    CannotVerify{"Cannot<br/>verify?"}
    
    Placeholder["Mark as PLACEHOLDER<br/>Inform scientist<br/>NEVER invent"]
    
    Start --> Search
    Search --> Verify
    Verify --> CannotVerify
    CannotVerify -->|Yes| Placeholder
    CannotVerify -->|No| GetDOI
    GetDOI --> FetchBib
    FetchBib --> VerifyClaim
    VerifyClaim --> AddToBib
    
    Placeholder --> End["Continue with flagged citations"]
    AddToBib --> End
```

### Code Implementation

The skill provides the exact Python code pattern for `doi_to_bibtex` (not shown in provided content, but implied by `dependencies: [requests]` and the workflow).

### Exa MCP Integration

The skill recommends installing Exa MCP for real-time academic search [20-ml-paper-writing/ml-paper-writing/SKILL.md:59-84](). Installation commands are provided for both Claude Code and Cursor/VS Code.

Sources: [20-ml-paper-writing/ml-paper-writing/SKILL.md:31-86]()

---

## Core Workflows

The skill defines workflows that map to specific paper writing tasks.

### Workflow 0: Starting from a Research Repository

This is the primary entry point for AI agents. The workflow in [20-ml-paper-writing/ml-paper-writing/SKILL.md:90-173]() establishes a proactive approach where Claude should deliver complete drafts rather than blocking for feedback.

```mermaid
flowchart LR
    Repo["Research Repository<br/>(code, results, docs)"]
    
    Explore["Step 1: Explore Repository<br/>`ls -la`, `find`, `grep`<br/>for results/experiments/"]
    
    Identify["Step 2: Identify Existing Citations<br/>`grep` for arxiv/doi<br/>`find .bib` files"]
    
    Clarify["Step 3: Clarify the Contribution<br/>Confirm with scientist<br/>(explicit question)"]
    
    Search["Step 4: Search for Additional Literature<br/>Web search + APIs<br/>Verify citations"]
    
    Draft["Step 5: Deliver a First Draft<br/>Complete end-to-end<br/>Flag uncertainties"]
    
    Iterate["Feedback Cycle<br/>Refine based on response"]
    
    Repo --> Explore
    Explore --> Identify
    Identify --> Clarify
    Clarify --> Search
    Search --> Draft
    Draft --> Iterate
    Iterate -.-> Draft
```

**Key Principle** [20-ml-paper-writing/ml-paper-writing/SKILL.md:17-29](): Claude should be proactive and deliver drafts rather than asking permission for each section. The workflow emphasizes producing something concrete for the scientist to react to, then iterating based on their response.

Sources: [20-ml-paper-writing/ml-paper-writing/SKILL.md:90-173]()

---

## Writing Philosophy Encoded in the Skill

The skill synthesizes writing philosophy from prominent ML researchers. This philosophy is encoded in multiple sections.

### Core Philosophy: Collaborative Writing

The skill emphasizes a collaborative writing approach where the AI agent is proactive in delivering drafts. [20-ml-paper-writing/ml-paper-writing/SKILL.md:17-29]() outlines the AI's role:
1. Understand the project by exploring the repo, results, and existing documentation.
2. Deliver a complete first draft when confident about the contribution.
3. Search literature using web search and APIs to find relevant citations.
4. Refine through feedback cycles when the scientist provides input.
5. Ask for clarification only when genuinely uncertain about key decisions.

Sources: [20-ml-paper-writing/ml-paper-writing/SKILL.md:17-29]()

---

## Conference Requirements

The skill provides detailed checklists and reviewer guidelines for major ML/AI conferences.

### Mandatory Checklists

All major venues now require paper checklists, and missing them results in desk rejection. [20-ml-paper-writing/ml-paper-writing/references/checklists.md:1-13]() documents these requirements for NeurIPS, ICML, ICLR, and ACL.

#### NeurIPS Paper Checklist

NeurIPS submissions require a completed 16-item checklist, appearing after references and supplemental material, outside the page limit. [20-ml-paper-writing/ml-paper-writing/references/checklists.md:15-157]() details items such as:
- Claims Alignment
- Limitations Discussion
- Theory & Proofs
- Reproducibility
- Data & Code Access
- Experimental Details
- Statistical Significance
- Compute Resources
- Ethics Code Compliance
- Broader Impacts
- Safeguards
- License Respect
- Asset Documentation
- Human Subjects
- IRB Approvals
- LLM Declaration

Reviewers are explicitly instructed not to penalize honest limitation acknowledgment [20-ml-paper-writing/ml-paper-writing/references/checklists.md:156-157]().

#### ICML Paper Checklist

ICML requires a Broader Impact Statement at the end of the paper, before references, which does not count toward the page limit [20-ml-paper-writing/ml-paper-writing/references/checklists.md:159-169](). It also has specific reproducibility and statistical reporting requirements [20-ml-paper-writing/ml-paper-writing/references/checklists.md:171-186]().

Sources: [20-ml-paper-writing/ml-paper-writing/references/checklists.md:1-186]()

### Reviewer Evaluation Criteria

[20-ml-paper-writing/ml-paper-writing/references/reviewer-guidelines.md:1-195]() documents how reviewers evaluate papers at major ML/AI conferences.

#### Universal Evaluation Dimensions

All major ML conferences assess papers across four core dimensions [20-ml-paper-writing/ml-paper-writing/references/reviewer-guidelines.md:19-75]():

| Criterion | What Reviewers Look For | How to Ensure High Quality |
|---|---|---|
| **Quality** (Technical Soundness) | Well-supported claims, correct proofs, appropriate baselines, sound methodology. | Complete proofs, appropriate baselines, report variance/error bars, document hyperparameter selection. |
| **Clarity** (Writing & Organization) | Clear, well-organized, reproducible, consistent notation, self-contained. | Consistent terminology, define all notation, include reproducibility details, non-authors read before submission. |
| **Significance** (Impact & Importance) | Impactful results, builds upon work, addresses important problem, real-world impact. | Clearly articulate problem's importance, connect to broader themes, discuss applications, meaningful comparisons. |
| **Originality** (Novelty & Contribution) | New insights, differs from prior work, non-trivial contribution. | Provide novel insights, evaluate existing approaches, shed light on why methods succeed. |

#### NeurIPS Reviewer Guidelines

NeurIPS uses a 1-6 scoring system and instructs reviewers to evaluate the paper as written, provide constructive feedback, not penalize honest limitations, assess reproducibility, and consider ethical implications [20-ml-paper-writing/ml-paper-writing/references/reviewer-guidelines.md:76-111]().

#### ICML Reviewer Guidelines

ICML reviewers provide a summary, strengths, weaknesses, questions, limitations assessment, ethics concerns, and an overall score. They emphasize reproducibility, experimental rigor, writing quality, and novelty [20-ml-paper-writing/ml-paper-writing/references/reviewer-guidelines.md:112-141]().

#### ICLR Reviewer Guidelines

ICLR uses an OpenReview process with public reviews and author responses. Scoring includes Soundness, Presentation, Contribution, Overall, and Confidence. Unique considerations include LLM disclosure and reciprocal reviewing [20-ml-paper-writing/ml-paper-writing/references/reviewer-guidelines.md:142-165]().

#### ACL Reviewer Guidelines

ACL adds NLP-specific evaluation criteria such as linguistic soundness, resource documentation, and multilingual consideration. It specifically requires a Limitations section and has a dedicated ethics review process [20-ml-paper-writing/ml-paper-writing/references/reviewer-guidelines.md:166-190]().

Sources: [20-ml-paper-writing/ml-paper-writing/references/reviewer-guidelines.md:1-195]()

---

## LaTeX Template System

The skill includes complete LaTeX templates in the `templates/` directory.

### Template Structure

Each template directory contains:

```mermaid
graph TB
    TemplateDir["templates/<venue>/"]
    
    TemplateDir --> MainTex["main.tex<br/>or example_paper.tex"]
    TemplateDir --> StyleFile[".sty file<br/>(conference style)"]
    TemplateDir --> BibStyle[".bst file<br/>(bibliography style)"]
    TemplateDir --> ExampleContent["Example content<br/>(formatting reference)"]
    
    Warning["⚠️ NEVER modify .sty files"]
    StyleFile -.-> Warning
```

### Template Reference Table

[20-ml-paper-writing/ml-paper-writing/templates/README.md:105-116]():

| Conference | Directory | Year | Source |
|---|---|---|---|
| ICML | `icml2026/` | 2026 | [Official ICML](https://icml.cc/Conferences/2026/AuthorInstructions) |
| ICLR | `iclr2026/` | 2026 | [Official GitHub](https://github.com/ICLR/Master-Template) |
| NeurIPS | `neurips2025/` | 2025 | Community template |
| ACL | `acl/` | 2025+ | [Official ACL](https://github.com/acl-org/acl-style-files) |
| AAAI | `aaai2026/` | 2026 | [AAAI Author Kit](https://aaai.org/authorkit26/) |
| COLM | `colm2025/` | 2025 | [Official COLM](https://github.com/COLM-org/Template) |

### Compiling LaTeX to PDF

The skill provides detailed instructions for compiling LaTeX documents using various methods [20-ml-paper-writing/ml-paper-writing/templates/README.md:7-77]():

- **VS Code with LaTeX Workshop (Recommended)**: Setup with TeX Live, installation of the extension, and usage with auto-compilation on save.
- **Command Line**: Basic `pdflatex` commands, `bibtex` workflow, and `latexmk` for automated compilation.
- **Overleaf (Online)**: Uploading projects and online editing.
- **Other IDEs**: Mentions support for Cursor, Sublime Text, Vim/Neovim, Emacs, TeXstudio, and Texmaker.

### Troubleshooting Compilation

Common issues like "File not found" errors, bibliography not appearing, and missing packages are addressed with solutions [20-ml-paper-writing/ml-paper-writing/templates/README.md:79-102]().

### Page Limits Summary

A quick reference table for page limits across major conferences is provided [20-ml-paper-writing/ml-paper-writing/templates/README.md:206-216]():

| Conference | Submission | Camera-Ready | Notes |
|---|---|---|---|
| ICML 2026 | 8 pages | 9 pages | +unlimited refs/appendix |
| ICLR 2026 | 9 pages | 10 pages | +unlimited refs/appendix |
| NeurIPS 2025 | 9 pages | 9 pages | +checklist outside limit |
| ACL 2025 | 8 pages (long) | varies | +unlimited refs/appendix |
| AAAI 2026 | 7 pages | 8 pages | +unlimited refs/appendix |
| COLM 2025 | 9 pages | 10 pages | +unlimited refs/appendix |

Sources: [20-ml-paper-writing/ml-paper-writing/templates/README.md:1-229]()

---

## Integration with AI Agents

The ML Paper Writing skill is designed to work across all verified AI coding agents through the standardized SKILL.md format.

### Usage Patterns

AI agents consume this skill in 3 ways:

```mermaid
graph LR
    SkillFile["20-ml-paper-writing/ml-paper-writing/SKILL.md<br/>(173 lines shown)"]
    
    Pattern1["Pattern 1: Quick Lookup<br/>Read SKILL.md only<br/>Immediate answers"]
    
    Pattern2["Pattern 2: Deep Dive<br/>Follow links to references/<br/>Comprehensive knowledge"]
    
    Pattern3["Pattern 3: Code Generation<br/>Use citation verification code<br/>LaTeX templates"]
    
    SkillFile --> Pattern1
    SkillFile --> Pattern2
    SkillFile --> Pattern3
    
    Pattern1 --> Example1["Example: 'How to write abstract?'<br/>→ 5-sentence formula"]
    Pattern2 --> Example2["Example: 'Gopen & Swan principles?'<br/>→ references/writing-guide.md"]
    Pattern3 --> Example3["Example: 'Verify citation'<br/>→ doi_to_bibtex() code"]
```

### Progressive Disclosure Design

The `SKILL.md` serves as a navigation hub [20-ml-paper-writing/ml-paper-writing/SKILL.md:1-173]():

- **Lines 1-8**: YAML frontmatter (metadata for agent discovery)
- **Lines 11-16**: Skill overview and purpose
- **Lines 17-29**: Core philosophy
- **Lines 31-86**: Critical citation rules (highest priority)
- **Lines 90-173**: Workflow 0: Starting from a Research Repository

This prevents context window bloat while maintaining access to comprehensive documentation in `references/` subdirectory.

### Dependencies

[20-ml-paper-writing/ml-paper-writing/SKILL.md:8]() declares Python dependencies:

```yaml
dependencies: [semanticscholar, arxiv, habanero, requests]
```

These are required for citation verification workflows.

Sources: [20-ml-paper-writing/ml-paper-writing/SKILL.md:1-173]()

---

## Reference Documentation

The skill's deep reference documentation is organized in the `references/` subdirectory.

| Document | Contents |
|----------|----------|
| **checklists.md** | NeurIPS 16-item checklist, ICML, ICLR, ACL requirements |
| **reviewer-guidelines.md** | Evaluation criteria, scoring systems, reviewer instructions |
| **sources.md** | Complete bibliography of all sources with URLs |

### Key External Sources

[20-ml-paper-writing/ml-paper-writing/references/sources.md:9-19]() lists primary sources for writing philosophy:

| Source | Author | URL | Key Contribution |
|---|---|---|---|
| **Highly Opinionated Advice on How to Write ML Papers** | Neel Nanda | [Alignment Forum](https://www.alignmentforum.org/posts/eJGptPbbFPZGLpjsp/highly-opinionated-advice-on-how-to-write-ml-papers) | Narrative framework, "What/Why/So What", time allocation |
| **How to Write ML Papers** | Sebastian Farquhar (DeepMind) | [Blog](https://sebastianfarquhar.com/on-research/2024/11/04/how_to_write_ml_papers/) | 5-sentence abstract formula, structure templates |
| **A Survival Guide to a PhD** | Andrej Karpathy | [Blog](http://karpathy.github.io/2016/09/07/phd/) | Paper structure recipe, contribution framing |
| **Heuristics for Scientific Writing** | Zachary Lipton (CMU) | [Blog](https://www.approximatelycorrect.com/2018/01/29/heuristics-technical-scientific-writing-machine-learning-perspective/) | Word choice, section balance, intensifier warnings |
| **Advice for Authors** | Jacob Steinhardt (UC Berkeley) | [Blog](https://jsteinhardt.stat.berkeley.edu/blog/advice-for-authors) | Precision over brevity, consistent terminology |
| **Easy Paper Writing Tips** | Ethan Perez (Anthropic) | [Blog](https://ethanperez.net/easy-paper-writing-tips/) | Micro-level tips, apostrophe unfolding, clarity tricks |

### APIs for Citation Verification

[20-ml-paper-writing/ml-paper-writing/references/sources.md:90-97]() lists primary APIs for citation verification:

| API | Documentation | Best For |
|---|---|---|
| **Semantic Scholar** | [Docs](https://api.semanticscholar.org/api-docs/) | ML/AI papers, citation graphs |
| **CrossRef** | [Docs](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) | DOI lookup, BibTeX retrieval |
| **arXiv** | [Docs](https://info.arxiv.org/help/api/basics.html) | Preprints, PDF access |
| **OpenAlex** | [Docs](https://docs.openalex.org/) | Open alternative, bulk access |

Sources: [20-ml-paper-writing/ml-paper-writing/references/sources.md:1-144]()

---

## Skill Metadata

The YAML frontmatter in [20-ml-paper-writing/ml-paper-writing/SKILL.md:1-8]() defines the skill's metadata:

```yaml
name: ml-paper-writing
description: Write publication-ready ML/AI papers for NeurIPS, ICML, ICLR, ACL, AAAI, COLM. Use when drafting papers from research repos, structuring arguments, verifying citations, or preparing camera-ready submissions. For systems venues (OSDI, NSDI, ASPLOS, SOSP), use systems-paper-writing instead.
version: 1.2.0
author: Orchestra Research
license: MIT
tags: [Academic Writing, NeurIPS, ICML, ICLR, ACL, AAAI, COLM, LaTeX, Paper Writing, Citations, Research]
dependencies: [semanticscholar, arxiv, habanero, requests]
```

This metadata enables:
- Discovery in the Orchestra marketplace
- Agent-based skill loading
- Dependency installation
- Version tracking

Sources: [20-ml-paper-writing/ml-paper-writing/SKILL.md:1-8]()

---

## Distribution and Access

The ML Paper Writing skill is available through all three distribution channels described in the system architecture:

1. **Claude Code Plugin**: Install via `/plugin install ml-paper-writing@ai-research-skills`
2. **npm CLI**: Install via `npx @orchestra-research/ai-research-skills`
3. **Direct Download**: Clone repository and access [20-ml-paper-writing/ml-paper-writing/]()

The skill receives an **Official badge** in the Orchestra marketplace due to `author: Orchestra Research` in its frontmatter, as per the automated classification logic in the sync pipeline.

Sources: [CITATION.cff:1-16](), [20-ml-paper-writing/ml-paper-writing/SKILL.md:5]()

---


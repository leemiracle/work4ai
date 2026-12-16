<!-- source: DeepWiki mcp.deepwiki.com · repo BehiSecc/awesome-claude-skills · page 4 Cross-Cutting Workflows · fetched 2026-11-19 -->

# Cross-Cutting Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page illustrates how skills from different categories work together to support complete end-to-end workflows. While the registry organizes skills into 10 functional categories (see [Skill Categories](#2)), real-world usage involves combining multiple skills across category boundaries. This page identifies three parallel workflow streams—Development, Scientific Research, and Content Creation—and the shared cross-cutting concerns that apply to all three.

For detailed breakdowns of individual workflows, see:
- [Development Workflow](#4.1) - Complete software development lifecycle
- [Scientific Research Workflow](#4.2) - Research pipeline from data to publication
- [Content Creation Workflow](#4.3) - Content production from ideation to knowledge management

## Three Parallel Workflow Streams

The skills in this registry support three primary workflow streams that operate in parallel:

| Workflow Stream | Primary Categories Involved | Key Skill Count | Output Type |
|----------------|----------------------------|-----------------|-------------|
| **Development** | Development & Code Tools, Collaboration, Security & Web Testing | 15 skills | Software artifacts, tests, deployments |
| **Scientific Research** | Scientific & Research Tools, Data & Analysis | 6 skills | Research papers, data analyses, lab protocols |
| **Content Creation** | Writing & Research, Media & Content, Learning & Knowledge | 11 skills | Articles, videos, knowledge bases |

Each workflow progresses through distinct stages, but all three share common cross-cutting concerns for debugging, security, documentation, and knowledge management.

**Workflow Stream Overview**

```mermaid
graph TB
    subgraph development["Development Workflow Stream"]
        dev_ideation["Ideation & Design"]
        dev_implement["Implementation"]
        dev_test["Testing & QA"]
        dev_secure["Security Validation"]
        dev_deploy["Deployment & Review"]
    end
    
    subgraph scientific["Scientific Research Workflow Stream"]
        sci_data["Data Acquisition"]
        sci_compute["Computational Analysis"]
        sci_lab["Lab Integration"]
        sci_document["Publication & Documentation"]
    end
    
    subgraph content["Content Creation Workflow Stream"]
        content_research["Research & Source Gathering"]
        content_ideate["Ideation & Outlining"]
        content_produce["Content Production"]
        content_enhance["Enhancement & Refinement"]
        content_manage["Knowledge Management"]
    end
    
    subgraph crosscut["Cross-Cutting Concerns"]
        debug["Debugging & Error Analysis<br/>root-cause-tracing<br/>systematic-debugging"]
        security["Security & Testing<br/>defense-in-depth<br/>ffuf_claude_skill<br/>webapp-testing"]
        docs["Documentation<br/>docx, pdf, pptx, xlsx<br/>internal-comms"]
        knowledge["Knowledge Management<br/>tapestry<br/>ship-learn-next"]
    end
    
    dev_ideation --> dev_implement
    dev_implement --> dev_test
    dev_test --> dev_secure
    dev_secure --> dev_deploy
    
    sci_data --> sci_compute
    sci_compute --> sci_lab
    sci_lab --> sci_document
    
    content_research --> content_ideate
    content_ideate --> content_produce
    content_produce --> content_enhance
    content_enhance --> content_manage
    
    dev_implement -.-> debug
    dev_test -.-> security
    dev_deploy -.-> docs
    
    sci_compute -.-> debug
    sci_document -.-> docs
    
    content_produce -.-> docs
    content_manage -.-> knowledge
    
    knowledge -.-> content_research
    knowledge -.-> sci_document
```

Sources: [README.md:17-91]()

## Shared Cross-Cutting Concerns

While the three workflow streams serve different domains, they all depend on four categories of skills that cut across domain boundaries:

### Debugging and Error Analysis

Two skills provide systematic approaches to diagnosing failures across all workflows:

- **`root-cause-tracing`** [README.md:37]() - Traces errors deep in execution back to their original trigger
- **`systematic-debugging`** [README.md:83]() - Applies when encountering any bug, test failure, or unexpected behavior

These skills are applicable whether debugging scientific computation failures, development test failures, or content production pipeline issues.

### Security and Testing

Four skills provide multi-layered security validation and web testing capabilities:

- **`defense-in-depth`** [README.md:81]() - Multi-layered testing and security best practices
- **`ffuf_claude_skill`** [README.md:80]() - Fuzzing and vulnerability analysis
- **`webapp-testing`** [README.md:82]() - Playwright-based web application testing
- **`pypict-claude-skill`** [README.md:30]() - Pairwise combinatorial test case design

These apply to development workflows (securing code), scientific workflows (validating web-based research tools), and content workflows (testing content delivery platforms).

### Documentation and Output Generation

The four document processing skills support output generation across all workflows:

- **`docx`** [README.md:18]() - Word documents with tracked changes, comments, formatting
- **`pdf`** [README.md:19]() - Text extraction, table parsing, annotation
- **`pptx`** [README.md:20]() - Slide generation and template management
- **`xlsx`** [README.md:21]() - Spreadsheet manipulation, formulas, charts

Development teams use these for design documents and status reports via **`internal-comms`** [README.md:53](). Scientists use them for research papers and data visualizations. Content creators use them for formatted output and data presentation.

### Knowledge Management and Feedback Loops

Two skills create feedback loops that improve subsequent work:

- **`tapestry`** [README.md:59]() - Interlinks and summarizes related documents into knowledge networks
- **`ship-learn-next`** [README.md:60]() - Iterates on what to build or learn next based on feedback

These skills capture learnings from completed workflows and feed them back into future planning stages across all three streams.

Sources: [README.md:17-21](), [README.md:37](), [README.md:59-60](), [README.md:80-83]()

## Skill Interaction Patterns

**Cross-Category Skill Dependencies**

```mermaid
graph LR
    subgraph development_cat["Development & Code Tools"]
        tdd["test-driven-development"]
        git_worktrees["using-git-worktrees"]
        finish_branch["finishing-a-development-branch"]
        artifacts["artifacts-builder"]
    end
    
    subgraph collab_cat["Collaboration & PM"]
        git_push["git-pushing"]
        review_impl["review-implementing"]
        test_fix["test-fixing"]
    end
    
    subgraph security_cat["Security & Web Testing"]
        webapp_test["webapp-testing"]
        defense["defense-in-depth"]
        sys_debug["systematic-debugging"]
    end
    
    subgraph data_cat["Data & Analysis"]
        root_cause["root-cause-tracing"]
    end
    
    subgraph doc_cat["Document Skills"]
        docx["docx"]
        pptx["pptx"]
    end
    
    subgraph utility_cat["Utility & Automation"]
        internal_comms["internal-comms"]
    end
    
    tdd --> test_fix
    git_worktrees --> git_push
    finish_branch --> review_impl
    artifacts --> webapp_test
    
    test_fix --> sys_debug
    sys_debug --> root_cause
    
    review_impl --> docx
    finish_branch --> internal_comms
    
    webapp_test --> defense
    
    docx --> internal_comms
```

This diagram shows representative dependencies between skills from different categories. For example:
- **`test-driven-development`** generates tests that may fail, requiring **`test-fixing`**
- **`test-fixing`** may need **`systematic-debugging`** for complex failures
- **`systematic-debugging`** can escalate to **`root-cause-tracing`** for deep execution traces
- **`finishing-a-development-branch`** produces documentation using **`internal-comms`**, which uses **`docx`**

Sources: [README.md:27-32](), [README.md:37](), [README.md:53](), [README.md:73-76](), [README.md:82-83]()

## Category Utilization by Workflow

Different workflows emphasize different category combinations:

**Workflow-Category Matrix**

```mermaid
graph TB
    subgraph workflows["Workflow Streams"]
        dev_workflow["Development Workflow"]
        sci_workflow["Scientific Workflow"]
        content_workflow["Content Workflow"]
    end
    
    subgraph categories["Skill Categories"]
        direction TB
        dev_tools["Development & Code Tools<br/>7 skills"]
        collab["Collaboration & PM<br/>4 skills"]
        security["Security & Testing<br/>4 skills"]
        
        sci_research["Scientific & Research<br/>4 skills"]
        data_analysis["Data & Analysis<br/>2 skills"]
        
        writing["Writing & Research<br/>5 skills"]
        media["Media & Content<br/>4 skills"]
        learning["Learning & Knowledge<br/>2 skills"]
        
        docs["Document Skills<br/>4 skills"]
    end
    
    dev_workflow --> dev_tools
    dev_workflow --> collab
    dev_workflow --> security
    dev_workflow --> docs
    
    sci_workflow --> sci_research
    sci_workflow --> data_analysis
    sci_workflow --> docs
    
    content_workflow --> writing
    content_workflow --> media
    content_workflow --> learning
    content_workflow --> docs
    
    dev_tools -.->|uses| security
    security -.->|uses| data_analysis
    
    sci_research -.->|uses| data_analysis
    
    writing -.->|uses| media
    media -.->|uses| learning
```

**Category Utilization Summary:**

| Category | Development | Scientific | Content | Multi-Workflow |
|----------|-------------|------------|---------|----------------|
| Development & Code Tools | Primary | - | - | No |
| Collaboration & PM | Primary | - | - | No |
| Security & Web Testing | Primary | Secondary | - | Yes (via testing) |
| Scientific & Research Tools | - | Primary | - | No |
| Data & Analysis | Secondary | Primary | - | Yes (debugging) |
| Writing & Research | - | - | Primary | No |
| Media & Content | - | - | Primary | No |
| Learning & Knowledge | Secondary | Secondary | Primary | Yes (feedback loops) |
| Document Skills | Secondary | Secondary | Secondary | **Yes (all workflows)** |
| Utility & Automation | Secondary | - | Secondary | Yes (meta-tools) |

The **Document Skills** category is the only one used as a secondary concern across all three workflows, making it the most universally applicable cross-cutting category.

Sources: [README.md:3-13](), [README.md:17-91]()

## Workflow Entry and Exit Points

**Complete Workflow Integration Pattern**

```mermaid
graph TB
    subgraph entry["Entry Points"]
        brainstorm["brainstorming<br/>Initial ideation"]
        sci_db["scientific-databases<br/>Data sourcing"]
        article_extract["article-extractor<br/>Content sourcing"]
    end
    
    subgraph dev_path["Development Path"]
        tdd["test-driven-development"]
        git_work["using-git-worktrees"]
        artifacts_b["artifacts-builder"]
        webapp["webapp-testing"]
        defense_d["defense-in-depth"]
    end
    
    subgraph sci_path["Scientific Path"]
        sci_pkg["scientific-packages<br/>58 Python packages"]
        sci_integ["scientific-integrations<br/>Lab automation"]
        sci_think["scientific-thinking<br/>Analysis & writing"]
    end
    
    subgraph content_path["Content Path"]
        research_writer["content-research-writer"]
        youtube["youtube-transcript"]
        image_enh["image-enhancer"]
    end
    
    subgraph exit["Exit Points & Knowledge Capture"]
        internal_comm["internal-comms<br/>Status reports"]
        tapestry_exit["tapestry<br/>Knowledge networks"]
        ship_learn["ship-learn-next<br/>Feedback loops"]
        doc_output["docx/pdf/pptx<br/>Final documents"]
    end
    
    brainstorm --> tdd
    brainstorm --> research_writer
    
    sci_db --> sci_pkg
    
    article_extract --> research_writer
    article_extract --> youtube
    
    tdd --> git_work
    git_work --> artifacts_b
    artifacts_b --> webapp
    webapp --> defense_d
    
    sci_pkg --> sci_integ
    sci_integ --> sci_think
    
    research_writer --> image_enh
    youtube --> research_writer
    
    defense_d --> internal_comm
    sci_think --> doc_output
    image_enh --> doc_output
    
    internal_comm --> tapestry_exit
    doc_output --> tapestry_exit
    tapestry_exit --> ship_learn
    
    ship_learn -.->|informs next| brainstorm
    ship_learn -.->|informs next| sci_db
    ship_learn -.->|informs next| article_extract
```

This diagram shows representative skill sequences within each workflow:

**Development Path:**
1. **`brainstorming`** → **`test-driven-development`** → **`using-git-worktrees`**
2. **`artifacts-builder`** → **`webapp-testing`** → **`defense-in-depth`**
3. Exit via **`internal-comms`** using **`docx`**

**Scientific Path:**
1. **`scientific-databases`** → **`scientific-packages`** → **`scientific-integrations`**
2. **`scientific-thinking`** for analysis and documentation
3. Exit via **`docx`**/**`pdf`** for publication

**Content Path:**
1. **`article-extractor`**/**`youtube-transcript`** → **`content-research-writer`**
2. **`image-enhancer`** for visual content
3. Exit via **`docx`**/**`pptx`** for formatted output

All paths converge at **`tapestry`** for knowledge capture, which feeds **`ship-learn-next`** to inform future work cycles.

Sources: [README.md:26](), [README.md:27](), [README.md:28](), [README.md:42-46](), [README.md:51-54](), [README.md:59-60](), [README.md:65-67](), [README.md:82]()

## Multi-Skill Collaboration Scenarios

### Scenario 1: Development Bug Resolution

When a test fails during development, multiple skills collaborate:

```mermaid
graph LR
    fail["Test Failure<br/>Detected"]
    test_fixing["test-fixing<br/>Proposes patches"]
    sys_debug["systematic-debugging<br/>Structured approach"]
    root_trace["root-cause-tracing<br/>Deep execution trace"]
    worktree["using-git-worktrees<br/>Isolated fix environment"]
    review["review-implementing<br/>Validate fix"]
    
    fail --> test_fixing
    test_fixing --> sys_debug
    sys_debug --> root_trace
    root_trace --> worktree
    worktree --> review
```

**Skill Sequence:**
1. **`test-fixing`** [README.md:75]() detects failure and proposes initial patch
2. If patch is insufficient, **`systematic-debugging`** [README.md:83]() applies structured diagnosis
3. For deep issues, **`root-cause-tracing`** [README.md:37]() traces back to original trigger
4. **`using-git-worktrees`** [README.md:28]() creates isolated environment for fix
5. **`review-implementing`** [README.md:74]() validates fix against specifications

### Scenario 2: Scientific Research Publication

Producing a research paper involves skills from multiple categories:

```mermaid
graph LR
    data["scientific-databases<br/>Data acquisition"]
    compute["scientific-packages<br/>Analysis computation"]
    analyze["scientific-thinking<br/>Result interpretation"]
    write["content-research-writer<br/>Writing with citations"]
    format["docx<br/>Manuscript formatting"]
    visualize["pptx<br/>Figure preparation"]
    
    data --> compute
    compute --> analyze
    analyze --> write
    write --> format
    analyze --> visualize
    visualize --> format
```

**Skill Sequence:**
1. **`scientific-databases`** [README.md:43]() accesses 26 databases for source data
2. **`scientific-packages`** [README.md:45]() uses 58 Python packages for computation
3. **`scientific-thinking`** [README.md:46]() interprets results and checks methodology
4. **`content-research-writer`** [README.md:52]() drafts manuscript with citations
5. **`pptx`** [README.md:20]() creates figures and diagrams
6. **`docx`** [README.md:18]() formats final manuscript with tracked changes

### Scenario 3: Content Production with Multimedia

Creating comprehensive content with multiple media types:

```mermaid
graph TB
    sources["Source Materials"]
    article["article-extractor"]
    youtube["youtube-transcript"]
    epub["claude-epub-skill"]
    
    research["content-research-writer"]
    video["video-downloader"]
    images["image-enhancer"]
    
    draft["Draft Content"]
    tapestry_k["tapestry"]
    ship["ship-learn-next"]
    
    sources --> article
    sources --> youtube
    sources --> epub
    
    article --> research
    youtube --> research
    epub --> research
    
    sources --> video
    sources --> images
    
    research --> draft
    video --> draft
    images --> draft
    
    draft --> tapestry_k
    tapestry_k --> ship
```

**Skill Sequence:**
1. **`article-extractor`** [README.md:51](), **`youtube-transcript`** [README.md:65](), **`claude-epub-skill`** [README.md:68]() gather text sources
2. **`content-research-writer`** [README.md:52]() synthesizes into draft with citations
3. **`video-downloader`** [README.md:66]() and **`image-enhancer`** [README.md:67]() prepare multimedia assets
4. **`tapestry`** [README.md:59]() links draft to related content in knowledge network
5. **`ship-learn-next`** [README.md:60]() captures learnings for next iteration

Sources: [README.md:28](), [README.md:37](), [README.md:43-46](), [README.md:51-52](), [README.md:59-60](), [README.md:65-68](), [README.md:74-75](), [README.md:83]()

## Cross-Workflow Skill Reuse

Some skills are reusable across multiple workflows with minimal adaptation:

**Multi-Workflow Skills**

| Skill | Primary Workflow | Secondary Applications | Reusability Factor |
|-------|------------------|------------------------|-------------------|
| **`systematic-debugging`** | Development | Scientific computation debugging | High |
| **`root-cause-tracing`** | Development | Scientific pipeline failures, content build errors | High |
| **`docx`**/**`pdf`**/**`pptx`**/**`xlsx`** | All workflows | Universal documentation | **Very High** |
| **`tapestry`** | Content | Development documentation, scientific literature management | High |
| **`ship-learn-next`** | Content | Development iteration planning, research project planning | Medium |
| **`brainstorming`** | Development | Scientific hypothesis generation, content ideation | Medium |
| **`webapp-testing`** | Development | Scientific web tool validation, content platform testing | Medium |
| **`csv-data-summarizer-claude-skill`** | Data Analysis | Scientific data exploration, development metrics | Medium |

The document processing skills (**`docx`**, **`pdf`**, **`pptx`**, **`xlsx`**) have the highest reusability factor as they support output generation for all workflows.

Sources: [README.md:17-21](), [README.md:37](), [README.md:54](), [README.md:59-60](), [README.md:82-83]()

## Workflow Transition Points

Skills that facilitate transitions between workflow stages or between different workflows:

**Transition Facilitator Skills**

```mermaid
graph TB
    subgraph stage_transitions["Stage Transitions Within Workflow"]
        finish["finishing-a-development-branch<br/>Dev → Review transition"]
        meeting["meeting-insights-analyzer<br/>Planning → Action transition"]
    end
    
    subgraph workflow_transitions["Between-Workflow Transitions"]
        tapestry_trans["tapestry<br/>Links insights across workflows"]
        internal_c["internal-comms<br/>Dev updates to stakeholders"]
    end
    
    subgraph feedback_transitions["Feedback Loop Transitions"]
        ship_l["ship-learn-next<br/>Completed → Next iteration"]
    end
    
    finish -.->|produces| internal_c
    meeting -.->|informs| tapestry_trans
    internal_c -.->|feeds| tapestry_trans
    tapestry_trans -.->|enables| ship_l
```

- **`finishing-a-development-branch`** [README.md:29]() - Guides transition from development to review/merge
- **`meeting-insights-analyzer`** [README.md:76]() - Transforms discussions into actionable items
- **`tapestry`** [README.md:59]() - Creates connections between artifacts from different workflows
- **`internal-comms`** [README.md:53]() - Translates technical work into stakeholder communications
- **`ship-learn-next`** [README.md:60]() - Closes feedback loop to start next cycle

Sources: [README.md:29](), [README.md:53](), [README.md:59-60](), [README.md:76]()

## Summary

Cross-cutting workflows demonstrate that the registry's categorical organization is a convenience for discovery, not a constraint on usage. Real-world workflows combine skills from multiple categories:

- **Three parallel streams** (Development, Scientific, Content) serve different domains but share structural patterns
- **Four cross-cutting concerns** (debugging, security, documentation, knowledge management) apply universally
- **Document skills** have the highest cross-workflow applicability
- **Feedback loop skills** (**`tapestry`**, **`ship-learn-next`**) connect workflow outputs back to inputs
- **Multi-skill collaboration** is the norm rather than the exception

For detailed step-by-step breakdowns of each workflow, see the child pages: [Development Workflow](#4.1), [Scientific Research Workflow](#4.2), and [Content Creation Workflow](#4.3).

Sources: [README.md:1-106]()

---


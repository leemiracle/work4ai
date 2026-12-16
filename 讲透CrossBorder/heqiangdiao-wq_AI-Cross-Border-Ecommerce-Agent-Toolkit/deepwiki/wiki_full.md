# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/README.md](Agents/README.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/电商运营SOP总框架.pdf](docs/电商运营SOP总框架.pdf)

</details>



The AI Cross-Border Ecommerce Agent Toolkit translates established cross-border e-commerce Standard Operating Procedures (SOPs) into reusable AI Agent workflows. It is not a software application or a SaaS platform; instead, it provides a structured methodology, prompts, templates, and examples to enable anyone to generate publishable product materials using Large Language Models (LLMs). The core purpose is to codify the "judgment rules" of experienced operators, ensuring AI outputs consistently meet a high standard.

This toolkit is built upon a 38-page internal operations manual, which has been decomposed into seven distinct AI Agent modules. While the original SOP document contains practices explicitly prohibited by platforms, this toolkit only implements compliant pathways. Prohibited practices are identified and their compliant alternatives are detailed in [`docs/03_Compliance_Guard.md`](), and unimplemented items are tracked in [`docs/05_SOP_Gap_Register.md`]().

For details on how to quickly get started with the toolkit, see [Getting Started](#1.1). For information on contribution guidelines, roadmap, and licensing, refer to [Project Governance](#1.2).

Sources:
- [README.md:1-41]()
- [docs/电商运营SOP总框架.pdf:1-28]()

## SOP-to-Agent Methodology

The toolkit's methodology centers on transforming detailed operational SOPs into structured AI Agent workflows. Each SOP chapter is mapped to a specific Agent module, defining its role, input/output contracts, and self-inspection criteria. This approach ensures that the AI's output is consistent and adheres to established best practices.

The toolkit delivers four key artifacts:
*   **Operational Methodology**: A complete breakdown of SOP chapters into Agent modules.
*   **AI Prompts**: Standardized prompts including role, task, input/output contracts, and self-check instructions.
*   **Workflow**: Defined sequences for running agents, conditions for progression, and criteria for iteration.
*   **Templates + Examples**: Standard input formats and complete run-throughs of real products, including re-test data.

This structured approach aims to address the challenge in cross-border e-commerce where operators "know what to do" but struggle with "consistent output quality." By structuring the "judgment rules" of experienced operators, the toolkit enables AI to produce results at an expert level.

Sources:
- [README.md:11-24]()
- [README.md:33-34]()

## Repository Layout

The repository is organized into several key directories, each serving a specific purpose in the SOP-to-Agent methodology.

```text
AI-Cross-Border-Ecommerce-Agent-Toolkit/
├── Agents/                       # AI Agent Modules
├── docs/                         # Methodology and Standards
├── Templates/                    # Cross-Module Templates
├── Examples/                     # End-to-End Case Studies
├── README.md                     # Project overview
├── LICENSE                       # Licensing information
├── CONTRIBUTING.md               # Contribution guidelines
├── ROADMAP.md                    # Project roadmap
└── CHANGELOG.md                  # Version change log
```

### Agents/

The `Agents/` directory contains the seven core AI Agent modules. Each module follows a consistent structure:
*   `README.md`: Describes the problem solved, inputs/outputs, usage, and known limitations.
*   `prompts/`: Houses the `00_system` and numbered task prompts.
*   `templates/`: Contains standard input and output templates.
*   `examples/`: Provides real-world product run-throughs.

For example, the `01_Market_Research_Agent` includes `scripts/` for data parsing and metric calculation, `samples/` for reproducible data, and specific prompts and templates for market analysis.

Sources:
- [README.md:130-162]()
- [Agents/README.md:1-11]()

### docs/

The `docs/` directory holds the foundational documentation that constrains all agents and defines the toolkit's methodology. Key documents include:
*   `00_Architecture_SOP_to_Agent.md`: Maps SOP chapters to Agent modules.
*   `01_Prompt_Design_Guide.md`: Details prompt design conventions.
*   `02_Platform_Output_Spec.md`: Specifies platform-specific output requirements.
*   `03_Compliance_Guard.md`: Outlines compliance red lines and compliant alternatives.
*   `04_Result_Checklist.md`: Provides a checklist for validating agent outputs.
*   `05_SOP_Gap_Register.md`: Tracks unimplemented SOP items.
*   `电商运营SOP总框架.pdf`: The original 38-page internal SOP manual.

Sources:
- [README.md:121-128]()

### Templates/

The `Templates/` directory contains cross-module generic templates that facilitate communication and consistency across different agents. Notable templates include:
*   `product_brief_template.md`: Serves as the inter-module communication contract.
*   `keyword_analysis_template.md`: A template for keyword research.
*   `cost_pricing_template.md`: A template for pricing models.
*   `output_qa_checklist.md`: A printable version of the self-inspection checklist.

Sources:
- [README.md:164-167]()

### Examples/

The `Examples/` directory provides end-to-end case studies demonstrating the toolkit's application. These examples walk through complete workflows, such as the electric scooter, thermal bag, and closed-loop optimization cases, showcasing how agents interact and refine outputs.

Sources:
- [README.md:110-111]()
- [Agents/README.md:92]()

## Non-Software Nature

This toolkit is explicitly **not software or a SaaS product**. Its primary deliverables are:
*   **Operational Methodology**: A detailed breakdown of how SOP chapters translate into Agent modules.
*   **AI Prompts**: Standardized prompts for various tasks, including role definition, task instructions, input/output contracts, and self-check mechanisms.
*   **Workflow**: Defined sequences for agent execution, conditions for advancing to the next step, and criteria for iterative refinement.
*   **Templates + Examples**: Standard input formats and comprehensive records of real product run-throughs, including re-test data.

The toolkit focuses on structuring knowledge and processes to enable AI-driven content generation, rather than providing a runnable application.

Sources:
- [README.md:13-22]()

## Agent Workflow and Interdependencies

The toolkit comprises seven interconnected Agent modules, forming a complete and closed-loop workflow for cross-border e-commerce operations.

### Agent Modules Overview

| # | Agent | Chinese Name | Responsibility | Version |
|---|---|---|---|---|
| **01** | [Market Research Agent](./Agents/01_Market_Research_Agent/) | 市场分析 | Pre-judgment / Capacity / Concentration / Price band (trough detection) / Configuration combination · **with calculation scripts** | ✅ v0.3 |
| **02** | [Product Strategy Agent](./Agents/02_Product_Strategy_Agent/) | 产品策略 | Positioning / Configuration / Core selling point convergence / Pricing model / SKU four roles | ✅ v0.3 |
| 03 | [Listing Creative Agent](./Agents/03_Listing_Creative_Agent/) | 商品内容生成 | Keyword classification → Title → Detail page → Selling points/parameters | ✅ v0.1 |
| 04 | [Product Image Agent](./Agents/04_Product_Image_Agent/) | 主图与详情图 | 9-grid planning → Image Prompt generation → Compliance self-check | ✅ v0.1 |
| 05 | [Product Video Agent](./Agents/05_Product_Video_Agent/) | 短视频生成 | Script → Storyboard → AI Video Prompt → Voiceover subtitles | ✅ v0.1 |
| 06 | [Advertising Optimization Agent](./Agents/06_Advertising_Optimization_Agent/) | 广告优化 | Four-type funnel diagnosis + Breakeven calculation + Budget/ROI model | ✅ v0.2 |
| 07 | [Review Analysis Agent](./Agents/07_Review_Analysis_Agent/) | 评论分析 | Eight-type attribution + Misunderstanding detection → Detail page revision suggestions | ✅ v0.2 |

Sources:
- [README.md:48-56]()

### Agent Workflow Diagram

The agents are designed to operate in a sequential and iterative manner, forming a closed-loop system.

**Agent Workflow**
```mermaid
flowchart LR
    A["01 Market Research"] --> B["02 Product Strategy"]
    B --> C["03 Listing Creative"]
    C --> D["04 Product Image"]
    C --> E["05 Product Video"]
    D --> F["Listing"]
    E --> F
    F --> G["06 Advertising Optimization"]
    F --> H["07 Review Analysis"]
    G -.->|Iterate| C
    G -.->|Iterate| D
    H -.->|Iterate| C
    H -.->|Iterate| D
```

The workflow begins with `01 Market Research` and `02 Product Strategy` (analysis cluster), which inform the `03 Listing Creative`, `04 Product Image`, and `05 Product Video` agents (creative cluster). After listing, `06 Advertising Optimization` and `07 Review Analysis` (operations cluster) provide feedback to `03 Listing Creative` and `04 Product Image` for iterative refinement, creating a closed loop.

Sources:
- [README.md:58-70]()
- [README.md:89-104]()

### Agent Interdependencies (Data Contracts)

The agents communicate through defined data contracts, ensuring a smooth flow of information and preventing issues due to missing inputs.

**Forward Contracts**
| Upstream | Must Provide | Downstream | Action if Missing |
|---|---|---|---|
| `01 Market Research` | `target_price_range` / `recommended_config` / `opportunity_config` / `cost_floor_price` | `02 Product Strategy` | `02` cannot price or confirm configuration → Error |
| `02 Product Strategy` | `core_selling_point` (unique) / `secondary_points` / `forbidden_words_seed` / `after_sales_commitment` | `03 Listing Creative` | `03` cannot converge selling points → Error |
| `02 Product Strategy` | `breakeven_roas_by_sku` | `06 Advertising Optimization` | `06` cannot determine ad profitability → Refuses to output ROI conclusion |
| `03 Listing Creative` | `core_selling_point` / `spec_table` / `forbidden_words` / `title_final` | `04 Product Image` / `05 Product Video` | **Blocked**, `04`/`05` cannot start |

**Feedback Contracts (06 / 07 → 03 / 04)**
| Upstream | Output Fields | Feedback Target | Constraint |
|---|---|---|---|
| `06 Advertising Optimization` | `symptom_by_group` / `ctr_fail_groups` / `atc_fail_groups` / `cvr_fail_groups` / `breakeven_roas` | `03 Listing Creative` (iterate), `04 Product Image` (iterate) | **Only modify segments indicated by symptoms**, leave others untouched |
| `07 Review Analysis` | `review_patch_suggestions` / `forbidden_words_candidates` / `selling_points_ranked` / `packaging_clarity_needed` | `03 Listing Creative` (iterate), `04 Product Image` (iterate) | Revision text must be in the **native language of the target market** and directly pasteable |

Sources:
- [Agents/README.md:50-69]()
- [Agents/README.md:71-86]()

## Child Pages

For more detailed information on specific aspects of the toolkit, please refer to the following child pages:

*   **[Getting Started](#1.1)**: Provides a quick-start guide, including how to use templates, interact with LLMs, and validate results. It also covers repository conventions.
*   **[Project Governance](#1.2)**: Details contribution rules, the project changelog, roadmap, licensing information, and the SOP gap register for tracking unimplemented items.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/电商运营SOP总框架.pdf](docs/电商运营SOP总框架.pdf)

</details>



This page provides a quick-start guide to using the AI Cross-Border Ecommerce Agent Toolkit. It outlines the core workflow for generating content using the provided AI agents, from preparing inputs to validating outputs. It also covers important repository conventions regarding file handling and version control.

## Quick-Start Workflow

The toolkit is designed to be used without complex setups, API keys, or environment installations. The core process involves three files: a system prompt, a task prompt, and an input template [README.md:78-79]().

The general steps are:
1.  **Copy Input Template**: Locate and copy the relevant input template from `Agents/<module>/templates/` [README.md:81]().
2.  **Fill Template**: Populate the copied template with your product information [README.md:82]().
3.  **Feed to LLM**: Combine the "System Prompt", "Task Prompt", and your filled template, then provide them to any Large Language Model (LLM) [README.md:83]().
4.  **Validate Output**: Use the checklist provided in `docs/04_Result_Checklist.md` to self-inspect the LLM's output. If it passes, it's ready for publication [README.md:84]().

### Agent Workflow Diagram

The agents are designed to work in a sequential, closed-loop manner. For a first run, it is recommended to follow the flow demonstrated in the `Examples/` directory, particularly with the "Patinete Elétrico" (electric scooter) case [README.md:87-88]().

```mermaid
flowchart LR
    A["类目导出数据"] --> B["01 Market Research Agent<br/>+ scripts/ for metrics"]
    B -->|Price Band/Config/Opportunity| C["02 Product Strategy Agent<br/>Pricing+SKU"]
    C -->|Main Selling Point+Breakeven| D["03 Listing Creative Agent"]
    D -->|Title/Selling Points/Parameters| E["04 Product Image Agent"]
    D -->|Core Selling Point| F["05 Product Video Agent"]
    E --> G["Listing"]
    F --> G
    G -->|Ad Data| H["06 Advertising Optimization Agent<br/>Funnel Diagnosis"]
    G -->|Review Data| I["07 Review Analysis Agent<br/>Eight-Category Attribution"]
    H -.->|Iterate/Revise| D
    H -.->|Change Main Image| E
    I -.->|Add Notes Section| D
    I -.->|Add Packaging List Image| E
```
**Diagram 1: End-to-End Agent Workflow**

Sources:
* [README.md:89-104]()

### Key Workflow Considerations

1.  **Market Research (01) with Scripts**: The `01_Market_Research_Agent` leverages scripts in `Agents/01_Market_Research_Agent/scripts/` to calculate key metrics like market concentration, price bands, and configuration cross-tables. The agent's role is to interpret these calculated results, not to guess them [README.md:107-108]().
2.  **Product Strategy (02) Drives Creative (03/04/05)**: The `02_Product_Strategy_Agent` is crucial for defining the main selling points. This must be a single, concise statement to ensure consistency across listing titles, main images, and video introductions. Without a focused selling point, creative assets can become diluted [README.md:109-111]().
3.  **Closed-Loop Feedback (06/07 to 03/04)**: The `06_Advertising_Optimization_Agent` and `07_Review_Analysis_Agent` provide critical feedback that flows back to the `03_Listing_Creative_Agent` and `04_Product_Image_Agent`. This iterative process allows the listing to be refined based on real-world performance data, distinguishing this toolkit from one-off generation tools [README.md:112-113](). An example of this closed-loop optimization can be found in `Examples/03_Closed_Loop/` [README.md:113]().

Sources:
* [README.md:107-113]()

## Repository Conventions

The repository adheres to specific conventions to maintain consistency and avoid common issues in collaborative development.

### `.gitignore`

The `.gitignore` file specifies intentionally untracked files that Git should ignore. It is structured to prevent sensitive data, un-sanitized business data, and generated artifacts from being committed.

Key categories of ignored files include:
*   **Credentials/Privacy**: Files like `.env`, `.key`, `secrets/`, and files containing account or password information are strictly ignored [README.md:1-17]().
*   **Unsanitized Business Data**: Directories such as `stores/`, `raw_data/`, `uploads/`, and all `.csv` files (which often contain raw category export data) are ignored by default [README.md:18-24]().
*   **Exceptions for Templates and Samples**: While `.csv` files are generally ignored, specific `.csv` files within `templates/` and `Agents/**/templates/` are explicitly included (`!templates/*.csv`, `!Agents/**/templates/*.csv`) [README.md:26-28](). Similarly, sample `.csv` files in `Agents/**/samples/` are included for verification and reproducibility (`!Agents/**/samples/*.csv`) [README.md:30-31]().
*   **Generated Artifacts**: Output directories (`output/`, `dist/`) and log files (`*.log`) are ignored [README.md:33-36]().
*   **Exceptions for Sample Outputs**: Generated `.json` and `.md` files within `Agents/**/samples/` are considered "expected results" and are therefore included (`!Agents/**/samples/*.json`, `!Agents/**/samples/*.md`) [README.md:38-40]().
*   **OS/Editor Specific Files**: Common operating system and editor-specific files like `.DS_Store`, `Thumbs.db`, `.vscode/`, and `.idea/` are ignored [README.md:42-48]().

```mermaid
graph TD
    A[Git Repository] --> B{Is file tracked?};
    B -- No --> C[Ignored by .gitignore];
    B -- Yes --> D[Tracked];

    subgraph .gitignore Rules
        G1["Credentials/Privacy: .env, *.key, secrets/"]
        G2["Unsanitized Business Data: *.csv (default), raw_data/"]
        G3["Generated Artifacts: output/, *.log"]
        G4["OS/Editor Files: .DS_Store, .vscode/"]
        G5["!templates/*.csv"]
        G6["!Agents/**/templates/*.csv"]
        G7["!Agents/**/samples/*.csv"]
        G8["!Agents/**/samples/*.json"]
        G9["!Agents/**/samples/*.md"]
    end

    C --> G1;
    C --> G2;
    C --> G3;
    C --> G4;
    D --> G5;
    D --> G6;
    D --> G7;
    D --> G8;
    D --> G9;
```
**Diagram 2: .gitignore Logic Flow**

Sources:
* [.gitignore:1-48]()

### `.gitattributes`

The `.gitattributes` file is used to define attributes for paths in the repository, primarily for ensuring consistent line endings and proper handling of binary files.

*   **Line Endings**: All text files are configured to use `lf` (Line Feed) as the end-of-line character (`* text=auto eol=lf`). This prevents issues with `CRLF` (Carriage Return Line Feed) noise and full-file diffs when collaborating across different operating systems (e.g., Windows and Linux) [.gitattributes:1-2]().
*   **Binary Files**: Specific file types commonly recognized as binary (e.g., `.png`, `.jpg`, `.pdf`, `.xlsx`, `.zip`) are explicitly marked as `binary`. This instructs Git not to perform line ending conversions or other text-based processing on these files [.gitattributes:4-12]().
*   **Linguist Documentation**: Markdown files (`*.md`) and all files within the `docs/` directory are marked with `linguist-documentation`. This attribute tells GitHub's Linguist library not to count these files towards the repository's language statistics, as they are documentation rather than source code [.gitattributes:14-15]().

Sources:
* [.gitattributes:1-16]()

---

# Page: Project Governance

# Project Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/05_SOP_Gap_Register.md](docs/05_SOP_Gap_Register.md)

</details>



This page outlines the project's governance, including contribution guidelines, the project roadmap, a detailed changelog, licensing information, and a register of unimplemented items from the original Standard Operating Procedures (SOPs). The goal is to provide transparency and structure for contributors and users, ensuring alignment with project principles and compliance standards.

## Contributing Rules

Contributions are welcome and encouraged, with a focus on authenticity, data anonymization, and reproducibility. The project prioritizes contributions that enhance the toolkit's core functionality and provide valuable, verifiable examples.

### What Can Be Contributed

The following types of contributions are highly valued:

| Type | Example | Priority |
|---|---|---|
| **New Case Studies** | Complete walkthrough of a product category | 🔴 Highest |
| **Category Configuration Dimension Tables** | Breakdown of configuration parameters for a category (e.g., SOP 1.5 scooter dimensions) | 🔴 High |
| **New Market Platform Rules** | Field specifications for new markets (e.g., Mexico, Chile, Colombia) | 🟡 Medium |
| **Prompt Improvements** | Enhancements to existing prompts for stability or platform compliance | 🟡 Medium |
| **New Agent Modules** | Development of new modules to expand the toolkit's capabilities | 🟡 Medium |
| **Documentation Revisions** | Corrections or additions to existing documentation | ⚪ General |
| **Bug Reports** | Issues with prompt output or conflicting field definitions | ⚪ General |

[CONTRIBUTING.md:9-18]()

### What Is Not Accepted

To maintain integrity and compliance, certain types of contributions are explicitly rejected:

| Not Accepted | Reason |
|---|---|
| Instructions or tools for fake transactions, review manipulation, or risk evasion | Prohibited by platforms, poses legal and project risks |
| Methods for maliciously reporting competitors | Unfair competition |
| Case studies with real store names, accounts, or buyer information | Privacy concerns |
| Examples containing unauthorized brand names | Infringement |
| Directly copied competitor materials (images, videos, text) | Copyright infringement |
| Content promising earnings or guaranteed sales | Cannot be guaranteed |

[CONTRIBUTING.md:21-29]()

If unsure about compliance, refer to `docs/03_Compliance_Guard.md` [docs/03_Compliance_Guard.md:1-1]() for a comprehensive rewrite对照表 (comparison table) of gray-area actions and their compliant alternatives. [CONTRIBUTING.md:30-31]()

### Standards for Submitting Case Studies

Case studies are a critical component of this repository. They must adhere to strict standards:

*   **Required Content**:
    *   Product background (product, market, positioning). [CONTRIBUTING.md:40-40]()
    *   Complete input data (e.g., `spec_table`, `forbidden_words`, `usage_scope`). [CONTRIBUTING.md:41-41]()
    *   AI processing flow (prompts used, sequence). [CONTRIBUTING.md:42-42]()
    *   Generated results (actual output, can be excerpted but must show quality). [CONTRIBUTING.md:43-43]()
    *   Fields delivered to downstream modules, as defined by `Templates/product_brief_template.md`. [CONTRIBUTING.md:44-44]()
    *   Optimization suggestions for next steps. [CONTRIBUTING.md:45-45]()
    *   Explicit conclusions on what the case study demonstrates. [CONTRIBUTING.md:46-46]()
*   **Mandatory Requirements**:
    *   **Anonymization**: No real store names, accounts, buyer information, or unauthorized brand names. [CONTRIBUTING.md:50-50]()
    *   **Authentic Parameters**: Example parameters must be verifiable, not fabricated. [CONTRIBUTING.md:51-51]()
    *   **Measured Character Counts**: Title, subtitle, and other lengths must be measured, not estimated. [CONTRIBUTING.md:52-52]()
    *   **Reproducible Numbers**: Durations, word counts, prices, and other calculations must be verifiable by readers. [CONTRIBUTING.md:53-53]()
    *   **Passed Self-Checklist**: Must pass the checks in `docs/04_Result_Checklist.md`. [CONTRIBUTING.md:54-54]()
    *   **No Forged Elements**: Image/video case studies must not contain forged certifications, review screenshots, or sales badges. [CONTRIBUTING.md:55-55]()
*   **Bonus Points**:
    *   Documenting mistakes and their corrections. [CONTRIBUTING.md:59-59]()
    *   Highlighting known methodology flaws. [CONTRIBUTING.md:60-60]()
    *   Providing counter-examples. [CONTRIBUTING.md:61-61]()

### Standards for Submitting Prompt Improvements

Prompt improvements must adhere to the following:

*   Follow the five-element structure defined in `docs/01_Prompt_Design_Guide.md`. [CONTRIBUTING.md:67-67]()
*   **Retain the `COMPLIANCE GUARD` section** (cannot be deleted or weakened). [CONTRIBUTING.md:68-68]()
*   Input contract declarations must be complete (missing fields must trigger an error, no guessing). [CONTRIBUTING.md:69-69]()
*   Output contracts must use a fixed Markdown heading structure. [CONTRIBUTING.md:70-70]()
*   Self-checklists must be binary (checkbox-style) judgments, not vague suggestions. [CONTRIBUTING.md:71-71]()
*   Clearly explain what was changed, why, and provide before-and-after comparisons. [CONTRIBUTING.md:72-72]()

### Directory Conventions

The project follows a standard directory structure for Agent modules:

```text
Agents/<NN>_<Name>_Agent/
├── README.md          # Required: Responsibilities / Input-Output / Usage / Known Limitations
├── prompts/           # Required: 00_system.md + Task Prompts
├── templates/         # Required: input_* + output_*
└── examples/          # Required: At least 1 real case study
```

[CONTRIBUTING.md:79-84]()

*   Templates used by only one Agent go into that Agent's `templates/` directory. [CONTRIBUTING.md:86-86]()
*   Templates used by two or more Agents are moved to the top-level `Templates/` directory. [CONTRIBUTING.md:87-87]()
*   Single-module case studies go into that Agent's `examples/` directory. [CONTRIBUTING.md:88-88]()
*   Cross-module end-to-end case studies go into the top-level `Examples/` directory. [CONTRIBUTING.md:89-89]()

### Commit Message Specification

Commit messages should follow a conventional format:

```
<type>: <short description>

type:
  feat     Add new Agent / module / case study
  fix      Correct an error
  docs     Documentation revision
  prompt   Prompt improvement
  chore    Miscellaneous (directory, configuration)
```

[CONTRIBUTING.md:96-103]()

Examples:
```
feat: 新增 Drill / 电钻类目的配置维度表
fix: 修正 Shopee 标题字符数上限说明
prompt: 03 标题生成 Prompt 增加"主关键词位置校验"
```

[CONTRIBUTING.md:107-111]()

### Final Checklist Before Submission

Before submitting, contributors must verify:

*   No content related to fake transactions, review manipulation, malicious reporting, or risk evasion. [CONTRIBUTING.md:117-117]()
*   Case studies are anonymized (no store names, accounts, buyer info, unauthorized brands). [CONTRIBUTING.md:118-118]()
*   Prompts retain the `COMPLIANCE GUARD`. [CONTRIBUTING.md:119-119]()
*   Example parameters are verifiable. [CONTRIBUTING.md:120-120]()
*   Numbers (character counts, durations, prices) are reproducible. [CONTRIBUTING.md:121-121]()
*   Image/video case studies do not contain forged certifications, reviews, or sales figures. [CONTRIBUTING.md:122-122]()
*   `docs/03_Compliance_Guard.md` has been reviewed. [CONTRIBUTING.md:123-123]()

Sources:
* [CONTRIBUTING.md:1-127]()

## Changelog

The `CHANGELOG.md` file tracks structural and content changes to the toolkit.

### v0.3 — 2026-10-13

This release completed the **Analysis Cluster (Pre-link)** with the 01 Market Research and 02 Product Strategy agents, marking the completion of all 7 Agent modules. [CHANGELOG.md:7-9]() Several previously "pending confirmation" decisions were finalized, and a new SOP Gap Register was introduced. [CHANGELOG.md:10-11]()

**Key Decisions Confirmed**:
*   **Agent re-numbering**: Accepted, now `01-02` Analysis Cluster → `03-04-05` Creative Cluster → `06-07` Operations Cluster. [CHANGELOG.md:15-15]()
*   **SOP's original "9-grid generation logic" list**: Adopted the 9-grid framework derived in this repository. [CHANGELOG.md:16-17]()
*   **SOP gray-area content in appendix**: Retained as a "register" rather than an "operation guide" in `docs/05_SOP_Gap_Register.md`. [CHANGELOG.md:18-19]()

**New Documentation**:
*   `docs/05_SOP_Gap_Register.md`: Documents unimplemented items from the original SOP, explaining why they were not implemented, compliant alternatives, and where those alternatives are located. [CHANGELOG.md:23-25]() It covers 10 items across three categories and lists 7 "additions" made by this repository. [CHANGELOG.md:26-28]() This document focuses on the "conclusion level" to avoid disseminating non-compliant operational details. [CHANGELOG.md:31-32]()

**New Modules**:
*   **`Agents/01_Market_Research_Agent`**: This module includes scripts for data processing, recognizing that data acquisition is a bottleneck. [CHANGELOG.md:37-39]()
    *   `scripts/shaduola_parser.py`: Standardizes data formats (currency, thousands separators, decimals, units, nulls, dates) into JSON. [CHANGELOG.md:43-43]()
    *   `scripts/market_metrics.py`: Calculates market capacity, brand/seller concentration (CR3, CR10, HHI), price bins, **valley detection**, and configuration cross-tables. [CHANGELOG.md:44-44]()
    *   `scripts/make_sample.py`: Generates dirty data samples for testing. [CHANGELOG.md:45-45]()
    *   `prompts/00_system.md`: Defines role, SOP thresholds, and M1-M5 compliance guards. [CHANGELOG.md:49-49]()
    *   `prompts/01_category_precheck.md`: Implements SOP 1.1 pre-check logic, including profit capacity check for high-risk categories. [CHANGELOG.md:50-50]()
    *   `prompts/02_market_analysis.md`: Covers SOP 1.2-1.6 (capacity, concentration, price bands, configuration, competitors). [CHANGELOG.md:51-51]()
    *   **Core Designs**: Deterministic calculations are handled by scripts, while the Agent interprets the meaning of the numbers. [CHANGELOG.md:56-56]() Valley detection does not use smoothing to preserve steep valleys. [CHANGELOG.md:57-57]() Pre-checks can halt analysis if conditions are not met. [CHANGELOG.md:58-58]() Automatic alerts for CR-n pitfalls when entity count is low. [CHANGELOG.md:59-59]()
*   **`Agents/02_Product_Strategy_Agent`**:
    *   `prompts/00_system.md`: Defines role, pricing, SKU rules, and S1-S5 compliance guards. [CHANGELOG.md:66-66]()
    *   `prompts/01_product_decision.md`: Covers SOP 1.7 + 3.1 (positioning, configuration, **single main selling point**, risk avoidance, 8 pre-listing questions). [CHANGELOG.md:67-67]()
    *   `prompts/02_pricing_and_sku.md`: Covers SOP 1.9 + 3.2 (pricing formula, SKU validation, SKU four roles, coupon design, breakeven point). [CHANGELOG.md:68-68]()
    *   **Core Designs**: `decision_approved` blocking mechanism prevents the module from making product selection decisions without human confirmation. [CHANGELOG.md:73-73]() Main selling point must be unique. [CHANGELOG.md:74-74]() SKU four roles and price ladder double-check. [CHANGELOG.md:75-75]()

**Self-Consistent Coincidences in Case Studies**:
Two independent derivations in the 01 and 02 case studies converged on similar results, indicating the methodology's internal consistency. [CHANGELOG.md:78-87]()

**New Insights**:
Several new insights were gained during development, such as high CR not always meaning monopoly, the importance of share-to-item ratio, and that high-spec products don't always yield higher gross margins. [CHANGELOG.md:91-97]()

**Documentation Updates**:
`README.md`, `Agents/README.md`, `docs/00`, `docs/03`, `docs/04`, `Templates/output_qa_checklist.md`, `ROADMAP.md`, and `Examples/README.md` were updated to reflect the v0.3 changes. [CHANGELOG.md:100-107]()

### v0.2 — 2026-10-13

This release completed **Phase 2 Operations Cluster**, adding the 06 Advertising Optimization and 07 Review Analysis modules, and closing the loop of the entire process. [CHANGELOG.md:111-112]()

**New Modules**:
*   **`Agents/06_Advertising_Optimization_Agent`**:
    *   `README.md`: Includes four-type funnel diagnosis, health benchmarks, **breakeven ROAS algorithm**, and SOP practical tips. [CHANGELOG.md:119-119]()
    *   `prompts/00_system.md`: Defines role, benchmarks, funnel judgment order (hard rule: no bid adjustment before preceding stages meet targets), and G1-G5 compliance guards. [CHANGELOG.md:120-120]()
    *   `prompts/01_funnel_diagnosis.md`: Four-step judgment per ad group, action list (forces output of "parts explicitly not changed this round"), bug-fixing process, re-test plan. [CHANGELOG.md:121-121]()
    *   `prompts/02_budget_roi_model.md`: Breakeven calculation, ROAS sensitivity table, target gap analysis, budget x ROI dual-variable model, time-based rhythms. [CHANGELOG.md:122-122]()
    *   **Core Designs**: Funnel judgment order is strict (CTR → Add-to-cart rate → Conversion rate → ROAS). [CHANGELOG.md:129-129]() Breakeven line takes precedence over benchmarks. [CHANGELOG.md:130-130]() Data quality thresholds (e.g., exposure < 1,000 rejects analysis). [CHANGELOG.md:131-131]()
*   **`Agents/07_Review_Analysis_Agent`**:
    *   `README.md`: Covers eight types of negative review attribution, why "misunderstanding" is separate, three types of feedback loops, and compliance boundaries. [CHANGELOG.md:138-138]()
    *   `prompts/00_system.md`: Defines role, eight attribution types, misunderstanding judgment criteria, and C1-C5 compliance guards. [CHANGELOG.md:139-139]()
    *   `prompts/01_classify_and_attribute.md`: 5 dimensions for positive reviews, 8 types for negative, selling point frequency x sentiment intensity ranking, competitor comparison, SOP seven questions. [CHANGELOG.md:140-140]()
    *   `prompts/02_misunderstanding_detector.md`: **Misunderstanding judgment in three categories** (missing explanation, unclear explanation, buyer didn't read), detail page revision copy, parameter red lines. [CHANGELOG.md:141-141]()
    *   **Core Designs**: Misunderstanding reviews are separated due to their high ROI for quick fixes. [CHANGELOG.md:148-148]() Three categories for misunderstanding (missing, unclear, unread) lead to specific actions. [CHANGELOG.md:149-149]() Accessory-related misunderstandings require visual solutions. [CHANGELOG.md:150-150]()

**New Closed-Loop Case Study**:
*   `Examples/03_Closed_Loop/`: Demonstrates the full mechanism of SOP Chapter 3, "Data Review → Optimizing Previous Four Stages." [CHANGELOG.md:156-157]() Includes ad-side feedback (Power Bank) and review-side feedback (Electric Scooter). [CHANGELOG.md:158-159]() Highlights counter-intuitive pitfalls and principles for selecting re-test metrics. [CHANGELOG.md:160-161]()

**New Design Mechanisms**:
Introduced mechanisms like **Breakeven ROAS**, **Target vs. Breakeven Line**, **Strict Funnel Judgment Order**, "Parts explicitly not changed this round" output, **Misunderstanding Three Categories**, and **Attributable Re-test Metrics**. [CHANGELOG.md:166-174]()

**Documentation Updates**:
`README.md`, `Agents/README.md`, `docs/04_Result_Checklist.md`, `Templates/output_qa_checklist.md`, `Examples/README.md`, and `ROADMAP.md` were updated. [CHANGELOG.md:177-182]()

Sources:
* [CHANGELOG.md:1-185]()

## Roadmap

The `ROADMAP.md` file outlines the project's version plan and future development.

### Version Route

| Version | Theme | Content | Status |
|---|---|---|---|
| **v0.1** | Creative Cluster | 03 Listing / 04 Image / 05 Video + Methodology Docs + Case Studies | ✅ Completed |
| **v0.2** | Operations Cluster | 06 Advertising / 07 Review + Closed-Loop Cases | ✅ Completed |
| **v0.3** | Analysis Cluster | 01 Market Research (with scripts) / 02 Product Strategy | ✅ Completed |
| v1.0 | Integration | Complete workflow, one-click listing material package output | 📋 Planned |
| V2 | API | Integrate Shopee / Mercado Livre platform APIs | 📋 Planned |
| V3 | Web | Web application, visualized workflow | 📋 Planned |
| V4 | Automation | Scheduled execution + Closed-loop optimization | 📋 Planned |

[ROADMAP.md:5-13]()

All 7 Agent modules are now complete. [ROADMAP.md:15-15]()

### v0.1 · Creative Cluster ✅

*   **03 Listing Creative**: Keyword segmentation, title formula, 7-section detail page, selling point layering, parameter consistency check. [ROADMAP.md:22-22]()
*   **04 Product Image**: 9-grid planning, per-image prompt generation, negative prompt library, image compliance guard. [ROADMAP.md:23-23]()
*   **05 Product Video**: 15s/30s dual-version scripts, storyboard, AI video prompts, voiceover scripts, subtitles, silent readability check. [ROADMAP.md:24-24]()

### v0.2 · Operations Cluster ✅

*   **06 Advertising Optimization Agent**: Input templates, four-type funnel diagnosis, breakeven ROAS calculation, budget x ROI model, full case study. [ROADMAP.md:32-37]()
*   **07 Review Analysis Agent**: Eight types of negative review attribution, **misunderstanding review identification**, detail page revision suggestions, parameter red lines, selling point ranking, full case study. [ROADMAP.md:41-46]()
*   **Closed-Loop Case Study**: `Examples/03_Closed_Loop/` demonstrates complete feedback loops for advertising and reviews. [ROADMAP.md:50-50]()

### v0.3 · Analysis Cluster ✅

*   **01 Market Research Agent**: Includes `scripts/shaduola_parser.py` for data standardization, `scripts/market_metrics.py` for metric calculation (capacity, CR3/CR10/HHI, price bins, **valley detection**, configuration cross-tables), `scripts/make_sample.py` for reproducible samples. [ROADMAP.md:57-61]() Features pre-check prompts (SOP 1.1) and market analysis prompts (SOP 1.2-1.6). [ROADMAP.md:62-63]() Emphasizes deterministic calculations by scripts and interpretation by the Agent. [ROADMAP.md:64-64]()
*   **02 Product Strategy Agent**: Product positioning prompts (1.7 + 3.1), pricing and SKU prompts (1.9 + 3.2). [ROADMAP.md:73-74]() Features a **`decision_approved` blocking mechanism** to prevent automated product selection. [ROADMAP.md:75-75]() Includes SKU four-role structure, price ladder checks, and coupon design. [ROADMAP.md:76-76]()

### Planned Future Versions

*   **v1.0 · Integration**: Define complete execution order and interruption conditions, output a unified "listing material package" directory structure, provide a one-click script, and validate with end-to-end case studies. [ROADMAP.md:83-87]()
*   **V2 · API Integration**: Integrate with Shopee Open Platform and Mercado Livre APIs for product, order, and ad data. Automate keyword, category, ad, and review data retrieval. [ROADMAP.md:90-96]()
*   **V3 · Web Application**: Develop a visualized workflow interface, graphical metric reports, material preview and management, and multi-store/multi-platform switching. [ROADMAP.md:99-103]()
*   **V4 · Automated Agent System**: Implement scheduled execution, closed-loop optimization, and anomaly alerts (e.g., CTR drop, ROAS below breakeven, surge in negative reviews). [ROADMAP.md:106-109]()

### Known Technical Debt

The roadmap also tracks known technical debt items:

| # | Item | Impact | Resolution |
|---|---|---|---|
| 1 | ~~SOP's original "9-grid generation logic" list not extracted~~ | ✅ **Confirmed to adopt this repository's derived 9-grid framework** | Closed, see `04 README` |
| 2 | SOP text mentions "8 parts" for detail page but lists only 7 | This repository uses 7 sections | Pending confirmation of any omissions |
| 3 | Platform character/field rules may be outdated | Documentation reflects rules at time of writing | Noted "re-verify before publishing"; can add automated checks later |
| 4 | ~~Numbering system inconsistent with original plan~~ | ✅ **Confirmed** (re-ordered by cluster) | Closed, see `CHANGELOG` |
| 5 | 06/07 input relies on manual table filling | Ad and review data require manual export/organization | Eliminated after V2 API integration |
| 6 | Review data cannot be automatically fed back | `iterate` mode requires manual pasting of 06/07 output into 03/04 | Eliminated after v1.0 integration |
| 7 | 01 data source relies on manual export | Shaduola export format may change, requires `--mapping` maintenance | Eliminated after V2 API integration |
| 8 | Scripts do not account for Brazilian taxes | Metrics and pricing layers do not include taxes, actual gross margin will be lower | Users must add tax items themselves; noted in documentation |
| 9 | Configuration dimension extraction is heuristic | Configuration only in title relies on regex, extraction rate may be low | Report will show failures; suggest splitting config into separate columns |

[ROADMAP.md:115-125]()

### Actions Not Planned

To avoid misleading users, the project explicitly lists what it **will not do**:

| Not Doing | Reason |
|---|---|
| Fake transaction / review tools | Prohibited by platforms, see `docs/03_Compliance_Guard.md` |
| Organized reporting tools for competitors | Unfair competition |
| Automatic appointment grabbing / risk evasion | Technical means to circumvent platform rules |
| Scraping competitor data and directly reusing materials | Copyright risk |
| Features promising earnings / guaranteed sales | Cannot be guaranteed |
| **Replacing human product selection decisions** | 02 module requires manual `decision_approved`; product selection involves company strategy, capital, and risk appetite, which Agent cannot replace |

[ROADMAP.md:132-140]()

Sources:
* [ROADMAP.md:1-143]()

## SOP Gap Register

The `docs/05_SOP_Gap_Register.md` document serves as a register for items mentioned in the original SOP that are not implemented in this toolkit. Its purpose is transparency, explaining why certain elements were omitted and what compliant alternatives exist. [docs/05_SOP_Gap_Register.md:1-9]()

### Why Not "Line-by-Line Implementation"

Three practical reasons prevent a direct, line-by-line implementation of the original SOP:

*   **Platform Risk**: Many actions in the original SOP constitute high-level platform violations, leading to penalties like review deletion, traffic restrictions, point deductions, or account freezing. Some actions are non-appealable. [docs/05_SOP_Gap_Register.md:19-19]()
*   **Legal Risk**: False parameter claims in Brazil fall under consumer protection laws, and malicious competitor reporting can constitute unfair competition. [docs/05_SOP_Gap_Register.md:20-20]()
*   **Project Risk**: An open-source repository containing non-compliant operational guidelines could be flagged by platform risk control and harm users. [docs/05_SOP_Gap_Register.md:21-21]()

The guiding principle is: **Retain the business objective, replace the execution method.** [docs/05_SOP_Gap_Register.md:24-24]() This toolkit differentiates itself by identifying what can be automated, what cannot, and how non-automatable actions can be replaced with compliant alternatives. [docs/05_SOP_Gap_Register.md:25-25]()

### Register Table

The register categorizes unimplemented items into "Data and Evaluation," "Content and Parameters," and "Operational Rhythm."

#### Data and Evaluation

| # | SOP Mentioned Content | Platform Rule Nature | This Repository's Handling | Compliant Alternative | Location |
|---|---|---|---|---|---|
| 1 | Organizing transactions via self-built SKUs, adjusting specs, controlling order times to accumulate sales/reviews | **Fake Transactions** - Highest level platform violation | ❌ Not implemented | Real low-price promotions for quick zero-break; use platform's official review invitation channel; non-public coupons to guide real buyers | [`03` Detail Page Section 5](../Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md) · [`07` Feedback Suggestions](../Agents/07_Review_Analysis_Agent/) |
| 2 | Inducing buyer reviews with coupons; modifying file features when citing others' materials to evade detection | **Risk Evasion + Copyright Infringement** | ❌ Not implemented | Platform's official review invitation tool; original photography or licensed materials | [`docs/04` Self-Check D Section](./04_Result_Checklist.md) |
| 3 | Organizing personnel to collectively report competitor reviews | **Abuse of Reporting Mechanism + Unfair Competition** | ❌ Not implemented | Competitor negative review attribution → Convert to **defensive explanations** on own detail page | [`07` Competitor Comparison](../Agents/07_Review_Analysis_Agent/prompts/01_classify_and_attribute.md) |
| 4 | Negotiating with buyers for review deletion with refunds/compensation | **Improper Influence on Reviews** | ❌ Not implemented | Explain truthfully + provide solutions; feed negative review issues back as detail page revisions | [`07` Misunderstanding Identification](../Agents/07_Review_Analysis_Agent/prompts/02_misunderstanding_detector.md) |

[docs/05_SOP_Gap_Register.md:33-39]()

*Note*: Item 3 distinguishes between legitimate single-item reporting (allowed by platforms) and organized mass reporting (removed by this toolkit). [docs/05_SOP_Gap_Register.md:41-42]()

#### Content and Parameters

| # | SOP Mentioned Content | Platform Rule Nature | This Repository's Handling | Compliant Alternative | Location |
|---|---|---|---|---|---|
| 5 | Writing "controlled false advertising" in titles to increase CTR | **False Advertising** (Platform + Brazilian Consumer Law) | ❌ Not implemented | **Selling point truthful mapping table**: Exaggerated expression → Verifiable expression | [`docs/03` Section 3](./03_Compliance_Guard.md) · [`03` Section 2](../Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md) |
| 6 | When parameters are falsely marked, explaining to buyers as "manual error" or "multiple specifications" | **Fraud** | ❌ Not implemented | **Parameter three-point consistency check**: Input `spec_table` = Title = Detail Page, character-by-character consistency | [`03` Parameter Validation](../Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md) · [`07` Parameter Red Line](../Agents/07_Review_Analysis_Agent/prompts/02_misunderstanding_detector.md) |
| 7 | Using big brand names, platform sensitive words for title keyword stuffing | **Infringement + Platform Violation** | ❌ Not implemented | Unauthorized brands replaced with `Compatível com <marca>` or deleted; risky words isolated as `forbidden_words` | [`docs/03` R2 Rule](./03_Compliance_Guard.md) · [`03` Risky Word Isolation](../Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md) |
| 8 | When competitor ranking rises, considering giving negative reviews to competitors | **Malicious Competition** | ❌ Not implemented | Analyze competitor ads and conversion reasons; strengthen differentiation on own detail page | [`01` Competitor Analysis](../Agents/01_Market_Research_Agent/) |

[docs/05_SOP_Gap_Register.md:44-50]()

#### Operational Rhythm

| # | SOP Mentioned Content | Nature | This Repository's Handling | Compliant Alternative |
|---|---|---|---|---|
| 9 | Using excessively low transaction prices (e.g., large coupons) to quickly generate transaction data | **Abnormal Transactions** - High-risk for new stores | ⚠️ Partially retained | Retain "new stores should avoid large order fluctuations" **risk control reminder**; remove "using large coupons to generate transactions." Suggest scaling under normal promotion rhythms |
| 10 | Platform may delete some reviews; reviews can only be modified once after issues | **Platform Fact** | ✅ Retained | Retained as operational notes, emphasizing "review building must be done right the first time" |

[docs/05_SOP_Gap_Register.md:53-57]()

*Note*: Item 9 distinguishes between legitimate low-price promotions and extreme low prices intended to mislead platform algorithms. [docs/05_SOP_Gap_Register.md:59-60]()

### Additions Made by This Repository

Beyond the gap register, this repository has made several additions not present in the original SOP:

| # | Added Content | Reason for Addition | Location |
|---|---|---|---|
| 1 | **Breakeven ROAS Calculation** | SOP provided health benchmarks but no "profitability" line. | [`06`](../Agents/06_Advertising_Optimization_Agent/) |
| 2 | **Separate Classification for Misunderstanding Reviews** | SOP listed negative reviews by phenomenon, not distinguishing "description issues" from "product issues." | [`07`](../Agents/07_Review_Analysis_Agent/) |
| 3 | **Single Source of Truth for Parameters (`spec_table`)** | SOP didn't enforce a single source, leading to potential false claims. | [`03`](../Agents/03_Listing_Creative_Agent/) · [`Templates`](../Templates/product_brief_template.md) |
| 4 | **Inter-Module Communication Contracts + Blocking Fields** | Prevents information loss and model speculation during cross-module transfers. | [`Templates/product_brief_template.md`](../Templates/product_brief_template.md) |
| 5 | **"Parts Explicitly Not Changed This Round"** | Prevents unintended changes to other parts when fixing one, aiding attribution. | [`06` Funnel Diagnosis](../Agents/06_Advertising_Optimization_Agent/prompts/01_funnel_diagnosis.md) |
| 6 | **Principles for Selecting Re-test Metrics** | Focus on metrics controllable by changes (e.g., ROAS for ads, misunderstanding rate for copy), not total sales. | [`Examples/03`](../Examples/03_Closed_Loop/) |
| 7 | **Negative Prompts as Compliance Tools** | For example, excluding `rain / water / swimming pool` from non-waterproof product images to avoid misleading implications. | [`04` Image Prompt](../Agents/04_Product_Image_Agent/prompts/02_image_prompt_generator.md) |

[docs/05_SOP_Gap_Register.md:66-75]()

### Advice for Users

For users with access to the complete original SOP:

1.  **This document is a basis for judgment, not a list of prohibitions.** The "means" were removed, but the business objectives (increase sales, build reviews, improve ranking) are retained with compliant methods. [docs/05_SOP_Gap_Register.md:81-82]()
2.  **For content not in this document**, self-check with three questions:
    *   Would I be uncomfortable describing this action truthfully to someone?
    *   Would the platform penalize me if they knew I was doing this?
    *   Can the business objective still be achieved with a compliant approach? If yes, switch; if no, the objective itself may be flawed. [docs/05_SOP_Gap_Register.md:83-87]()
3.  **If unsure about compliance**, refer to the rewrite comparison table in `docs/03_Compliance_Guard.md` [docs/05_SOP_Gap_Register.md:88-88]() for common scenarios.

### Contributions to the SOP Gap Register

If you find an SOP item missing from this register or disagree with its handling:

*   Submit an Issue, stating the **original SOP location + your judgment + suggested handling**. [docs/05_SOP_Gap_Register.md:94-94]()
*   **Do not paste specific non-compliant operational steps** in Issues/PRs; register only at the "conclusion" level. [docs/05_SOP_Gap_Register.md:95-95]()

Refer to `CONTRIBUTING.md` [docs/05_SOP_Gap_Register.md:98-98]() for details.

Sources:
* [docs/05_SOP_Gap_Register.md:1-102]()

## Project Governance Flow

The following diagram illustrates the overall project governance flow, connecting the various components discussed above.

```mermaid
graph TD
    subgraph "Contribution Process"
        A[Contributor] --> B{Submit Contribution};
        B -- "New Case Study / Prompt / Module" --> C{Review against CONTRIBUTING.md};
        C -- "Passes" --> D[Merge to Main Branch];
        C -- "Fails" --> E[Feedback to Contributor];
    end

    subgraph "Project Evolution"
        D --> F[CHANGELOG.md Update];
        D --> G[ROADMAP.md Update];
        D --> H[SOP_Gap_Register.md Update];
    end

    subgraph "Compliance & Standards"
        I[docs/03_Compliance_Guard.md] --> C;
        J[docs/01_Prompt_Design_Guide.md] --> C;
        K[docs/04_Result_Checklist.md] --> C;
        H --> L[SOP Gap Analysis];
    end

    subgraph "Codebase Structure"
        M[Agents/] --> D;
        N[Templates/] --> D;
        O[Examples/] --> D;
        P[scripts/] --> D;
    end

    F --> Q[Version Release];
    G --> Q;
    H --> Q;

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
    style Q fill:#fff,stroke:#333,stroke-width:2px
```
Title: Project Governance Workflow
Sources:
* [CONTRIBUTING.md:1-127]()
* [CHANGELOG.md:1-319]()
* [ROADMAP.md:1-143]()
* [docs/05_SOP_Gap_Register.md:1-102]()

## Roadmap and Versioning

The project follows a clear roadmap with distinct versions, each focusing on specific themes and module completions.

```mermaid
graph TD
    subgraph "Completed Versions"
        V01[v0.1 Creative Cluster] --> V02[v0.2 Operations Cluster];
        V02 --> V03[v0.3 Analysis Cluster];
    end

    subgraph "Planned Versions"
        V03 --> V10[v1.0 Integration];
        V10 --> V20[V2 API Integration];
        V20 --> V30[V3 Web Application];
        V30 --> V40[V4 Automation Agent System];
    end

    V01 -- "03 Listing, 04 Image, 05 Video" --> V02;
    V02 -- "06 Advertising, 07 Review" --> V03;
    V03 -- "01 Market Research, 02 Product Strategy" --> V10;
    V10 -- "Complete Workflow, One-Click Listing Package" --> V20;
    V20 -- "Shopee/Mercado Livre API Integration" --> V30;
    V30 -- "Visualized Workflow, Metric Reports" --> V40;
    V40 -- "Scheduled Execution, Closed-Loop Optimization" --> End[End Goal];

    style V01 fill:#fff,stroke:#333,stroke-width:2px
    style V02 fill:#fff,stroke:#333,stroke-width:2px
    style V03 fill:#fff,stroke:#333,stroke-width:2px
    style V10 fill:#fff,stroke:#333,stroke-width:2px
    style V20 fill:#fff,stroke:#333,stroke-width:2px
    style V30 fill:#fff,stroke:#333,stroke-width:2px
    style V40 fill:#fff,stroke:#333,stroke-width:2px
    style End fill:#fff,stroke:#333,stroke-width:2px
```
Title: Project Roadmap
Sources:
* [ROADMAP.md:5-13]()
* [ROADMAP.md:20-77]()

---

# Page: Methodology and Standards (docs/)

# Methodology and Standards (docs/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/00_Architecture_SOP_to_Agent.md](docs/00_Architecture_SOP_to_Agent.md)

</details>



This page provides a high-level overview of the foundational documentation that governs the design and operation of all AI agents within the toolkit. It outlines the architectural principles, prompt design conventions, output specifications, and compliance requirements that ensure consistency, quality, and adherence to business objectives.

The toolkit's methodology is rooted in transforming a comprehensive 38-page Standard Operating Procedure (SOP) manual into a modular, AI-driven system. This involves a systematic decomposition of operational tasks into agent modules, defining clear data contracts between them, and establishing closed-loop feedback mechanisms for continuous improvement.

## SCOPING: This page has child pages

This is a PARENT page. The following child pages exist and will cover their topics in detail:
- [SOP-to-Agent Architecture](#2.1) — How the 38-page SOP manual is decomposed into 7 agent modules, data contracts, and the closed-loop feedback design.
- [Prompt Design Guide](#2.2) — Conventions for 00_system vs numbered task prompts, input contracts, [INPUT_MISSING] handling, 【数据】/【判断】/【待确认】 segregation.
- [Platform Output Specification](#2.3) — Shopee Brazil / Mercado Livre output format rules, native-language requirements, field limits.
- [Compliance Guard and Result Checklist](#2.4) — M1–M5 compliance red lines, compliant alternatives, and the output self-inspection checklist used before publishing.

## SOP-to-Agent Architecture

The core of this toolkit is the systematic transformation of a detailed SOP manual into a set of AI agents. Not all SOP content is suitable for AI; a three-stage judgment process (reliance on "judgment" vs. "data", enumerability of input, and verifiability of output) is used to classify SOP sections into A (direct Agent-ification), B (Agent-assisted), and C (not Agent-ifiable) levels. This classification guides the development of seven distinct agent modules.

For details, see [SOP-to-Agent Architecture](#2.1).

### SOP to Agent Mapping

The 38-page SOP manual is meticulously mapped to specific agent modules, indicating which parts are handled by AI, which require human assistance, and which remain manual. This mapping defines the scope and responsibility of each agent.

#### SOP Chapter 1: Market Analysis (SOP 1.1 – 1.10)

This chapter primarily involves data-driven analysis, making most sections suitable for `01 Market Research Agent` with human assistance for data feeding. Key outputs include market capacity, concentration, price range, and configuration analysis. `02 Product Strategy Agent` and `03 Listing Creative Agent` also play roles in defining product strategy and generating keywords.

Sources: [docs/00_Architecture_SOP_to_Agent.md:29-43]()

#### SOP Chapter 2: Store Operations (SOP 2.1 – 2.5)

This chapter includes a mix of manual tasks (C-level) and AI-assisted tasks. For instance, store layout and tone can leverage the visual description capabilities of `03 Listing Creative Agent`.

Sources: [docs/00_Architecture_SOP_to_Agent.md:45-53]()

#### SOP Chapter 3: Single Product Operations (SOP 3.1 – 3.9)

This is a core chapter, with many sections directly handled by AI agents. `02 Product Strategy Agent` handles pre-listing preparations and SKU strategy. `03 Listing Creative Agent` and `04 Product Image Agent` are central to listing creation, including title generation, image planning, and detailed page structure. `06 Advertising Optimization Agent` and `07 Review Analysis Agent` handle post-listing optimization and feedback.

Sources: [docs/00_Architecture_SOP_to_Agent.md:55-67]()

#### SOP Chapter 4: Daily Backend and System Operations (SOP 4.1 – 4.3)

This chapter largely consists of manual or RPA-suitable tasks (C-level), though customer service scripts can be Agent-ified.

Sources: [docs/00_Architecture_SOP_to_Agent.md:69-76]()

### Agent Module Boundaries and Data Flow

The agents are organized into three main clusters: Analysis, Creative, and Operations. These clusters represent distinct phases of the e-commerce workflow and have defined hand-off points and data contracts.

#### Diagram: Agent Clusters and Data Flow

```mermaid
graph TD
    subgraph "Phase 1: Analysis Cluster"
        A[Category Export Data] --> B(scripts/shaduola_parser.py);
        B --> C(scripts/market_metrics.py);
        C --> D("01 Market Research Agent");
        D --> E("02 Product Strategy Agent");
    end

    subgraph "Phase 2: Creative Cluster"
        E --> F("03 Listing Creative Agent");
        SOP1_8["SOP 1.8 Keywords"] --> F;
        SOP3_3["SOP 3.3 Listing"] --> F;
        SOP2_3["SOP 2.3 Differentiation"] --> F;
        F --> G("04 Product Image Agent");
        G --> H("05 Product Video Agent");
    end

    subgraph "Phase 3: Operations Cluster"
        I[Ad Data] --> J("06 Advertising Optimization Agent");
        K[Review Data] --> L("07 Review Analysis Agent");
        J --> M{Iterate 03/04};
        L --> M;
    end

    E -- "Product Requirement" --> F;
    F -- "Title / Description / Keywords" --> G;
    G -- "9 Image Plan / Prompts" --> H;
    J -- "Diagnosis / Action List" --> M;
    L -- "Attribution / Suggestions" --> M;

    D -- "Output: To do / Price / Config" --> E;
    E -- "Output: Product Requirement Table" --> F;
    F -- "Output: Title / Description / Keywords" --> G;
    G -- "Output: 9 Image Plan / Prompts" --> H;
    H -- "Output: Script / Storyboard / Prompts" --> N[Listing];

    N -- "On Shelf" --> J;
    N -- "On Shelf" --> L;

    M -- "Correction" --> F;
    M -- "Correction" --> G;
```
Sources: [docs/00_Architecture_SOP_to_Agent.md:81-133]()

This architecture emphasizes a closed-loop system where operational feedback from `06 Advertising Optimization Agent` and `07 Review Analysis Agent` feeds back into the creative agents (`03 Listing Creative Agent`, `04 Product Image Agent`) for continuous improvement. This distinguishes the toolkit from one-off content generation tools.

Sources: [docs/00_Architecture_SOP_to_Agent.md:135-149]()

### Agent Responsibilities and Contracts

Each agent has clearly defined responsibilities (`✅ 负责`) and non-responsibilities (`❌ 不负责`), ensuring modularity and preventing scope creep. Critical hand-off contracts are established to ensure data integrity and proper sequencing of agent operations. For example, `01 Market Research Agent` provides foundational analysis, but `02 Product Strategy Agent` makes the final product positioning decisions. The `product_brief_template.md` serves as a standard intermediate product for communication between modules.

#### Diagram: Agent Responsibilities and Key Contracts

```mermaid
graph TD
    subgraph "Agent Responsibilities"
        A["01 Market Research"]
        A -- "✅ Pre-judgment, Capacity, Concentration, Price Range, Config Combo, Shallow Competitor Analysis, Metric Calculation Scripts" --> A_RESP;
        A -- "❌ Selection Decision, Pricing, Keywords (to 03), Deep Review Attribution (to 07)" --> A_NO_RESP;

        B["02 Product Strategy"]
        B -- "✅ Product Positioning, Core Config, Selling Point Convergence, Risk Avoidance, Pricing Model, SKU Roles" --> B_RESP;
        B -- "❌ Selection Decision (Human Confirm), Costing, Platform Rules, Actual Procurement" --> B_NO_RESP;

        C["03 Listing Creative"]
        C -- "✅ Keyword Classification, Title Gen, 7-Section Detail Page, Selling Point Extraction, Parameter Table, Compliance Self-check" --> C_RESP;
        C -- "❌ Selection Decision, Pricing, Ad Bidding" --> C_NO_RESP;

        D["04 Product Image"]
        D -- "✅ 9-Image Plan, Composition/Copy/Prompt for each image, White Background/Compliance Check" --> D_RESP;
        D -- "❌ Actual Image Rendering (ImageGen/Midjourney), Post-rendering Quality Check" --> D_NO_RESP;

        E["05 Product Video"]
        E -- "✅ 15s/30s Script, Storyboard, Shot Prompts, Voiceover Script, Subtitles" --> E_RESP;
        E -- "❌ Actual Editing/Synthesis, BGM Copyright Purchase" --> E_NO_RESP;

        F["06 Advertising"]
        F -- "✅ Funnel Diagnosis, Action List, Breakeven ROAS, Budget/ROI Targets, Budget Rhythm" --> F_RESP;
        F -- "❌ Actual Price/Image Changes, Backend Operations, Real-time Bidding" --> F_NO_RESP;

        G["07 Review Analysis"]
        G -- "✅ Classification Attribution, Misunderstanding ID, Selling Point Ranking, Parameter Redlines, Repair Suggestions, CS Scripts" --> G_RESP;
        G -- "❌ Actual Listing Modification, Backend Operations, Contact Buyers" --> G_NO_RESP;
    end

    subgraph "Key Inter-Module Contracts"
        MR["01 Market Research"] --> PS["02 Product Strategy"]
        PS -- "Requires: opportunity_config, cost_floor_price" --> PS_REQ;

        PS --> LC["03 Listing Creative"]
        LC -- "Requires: core_selling_point (unique sentence)" --> LC_REQ;

        LC --> PI["04 Product Image"]
        LC --> PV["05 Product Video"]
        PI -- "Requires: core_selling_point, forbidden_words" --> PI_REQ;
        PV -- "Requires: core_selling_point, forbidden_words" --> PV_REQ;

        AD["06 Advertising"] --> LC_ITERATE["03 Listing Creative (Iterate)"]
        AD --> PI_ITERATE["04 Product Image (Iterate)"]
        AD -- "Output: 'Symptom -> Link -> Specific Object'" --> AD_OUT;

        RA["07 Review Analysis"] --> LC_ITERATE
        RA --> PI_ITERATE
        RA -- "Output: 'Symptom -> Link -> Specific Object'" --> RA_OUT;
    end
```
Sources: [docs/00_Architecture_SOP_to_Agent.md:151-169]()

The `product_brief_template.md` [Templates/product_brief_template.md]() defines the standard intermediate product for communication between modules. Key fields like `core_selling_point` are critical blocking items, ensuring downstream agents do not proceed without essential information.

Sources: [docs/00_Architecture_SOP_to_Agent.md:173-181]()

## Prompt Design Guide

A consistent prompt design methodology is crucial for effective AI agent operation. This guide establishes conventions for structuring prompts, handling missing inputs, and segregating different types of information within the prompt. This ensures clarity, reduces ambiguity, and improves the reliability of agent outputs.

For details, see [Prompt Design Guide](#2.2).

## Platform Output Specification

To ensure that agent outputs are directly usable on e-commerce platforms like Shopee Brazil and Mercado Livre, strict output specifications are enforced. These include native-language requirements, field limits, and specific formatting rules. Adherence to these specifications is critical for seamless integration and compliance with platform guidelines.

For details, see [Platform Output Specification](#2.3).

## Compliance Guard and Result Checklist

Compliance is a paramount concern in cross-border e-commerce. This section outlines the M1–M5 compliance red lines, which define critical non-negotiable rules. It also provides compliant alternatives and a comprehensive output self-inspection checklist. This checklist is used to validate agent outputs before publishing, ensuring that all generated content meets regulatory and platform-specific requirements.

For details, see [Compliance Guard and Result Checklist](#2.4).

---

# Page: SOP-to-Agent Architecture

# SOP-to-Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/00_Architecture_SOP_to_Agent.md](docs/00_Architecture_SOP_to_Agent.md)
- [docs/电商运营SOP总框架.pdf](docs/电商运营SOP总框架.pdf)

</details>



This page details how a 38-page internal Standard Operating Procedure (SOP) manual for cross-border e-commerce operations is decomposed into a modular AI Agent toolkit. It covers the architectural principles, the mapping of SOP chapters to agent modules, data contracts between modules, and the closed-loop feedback mechanism.

## Decomposition Methodology: Three-Stage Assessment

Not all content within the SOP manual is suitable for AI Agent implementation. A three-stage assessment process is used to filter and categorize SOP sections [docs/00_Architecture_SOP_to_Agent.md:7-15]():

| Judgment | Question | Conclusion |
|---|---|---|
| **① Relies on "Judgment" or "Data"** | Is the conclusion of this step based on human discretion or data processing? | Human discretion → Suitable for Agent (Agents excel at structuring rules); Data processing → Suitable for scripts/APIs, Agent only interprets |
| **② Input Exhaustibility** | Can all necessary inputs be completed in a single form? | Yes → Suitable for Agent; No (requires real-time market data) → Not suitable for standalone Agent |
| **③ Output Verifiability** | Can the output be easily verified for correctness? | Yes → Prioritize; No → De-prioritize |

This assessment categorizes SOP sections into three levels [docs/00_Architecture_SOP_to_Agent.md:17-24]():

| Level | Characteristics | Implementation Method | SOP Proportion |
|---|---|---|---|
| 🟢 **A-level: Direct Agentification** | Input can be form-based, output verifiable, pure text/material generation | Full Agent Module | ~30% |
| 🟡 **B-level: Agent-Assisted** | Relies on external data, AI only interprets and suggests | Agent + Manual data feeding | ~45% |
| 🔴 **C-level: Not Agentifiable** | Backend configuration, logistics operations, account risk control, interpersonal communication | Remain in SOP manual | ~25% |

Sources: [docs/00_Architecture_SOP_to_Agent.md:7-24]()

## SOP Chapter to Agent Module Mapping

The 38-page SOP manual [docs/电商运营SOP总框架.pdf:1-28]() is systematically mapped to 7 AI Agent modules. This mapping determines which parts of the SOP are automated, assisted, or remain manual. The full mapping is detailed in `docs/00_Architecture_SOP_to_Agent.md` [docs/00_Architecture_SOP_to_Agent.md:27-75]().

### Chapter One: Market Analysis (SOP 1.1 – 1.10)

This chapter primarily falls under the 🟡 B-level, indicating Agent-assisted processes where AI interprets data provided by scripts or human input.

| SOP Chapter | Core Operational Experience | Level | Agent Module | Input | Output |
|---|---|---|---|---|---|
| 1.1 Category Pre-judgment | High return/after-sales/risk categories require caution; inventory and cost are prerequisites | 🟡 B | **01 Market Research** | Inventory table, supplier capability, after-sales capability | "Category Pre-judgment Conclusion" |
| 1.2 Market Capacity & Sales | Focus on total category volume, not single bestsellers; new product launch volume is key | 🟡 B | **01 Market Research** | Shaduola export data | "Market Capacity & Sales Analysis Table" |
| 1.3 Brand/Seller Concentration | Brand concentration >50% requires caution; CR10 reflects new store difficulty | 🟡 B | **01 Market Research** | Brand/seller sales share | "Concentration Analysis Table" |
| 1.4 Price Analysis | Find price bands with **high sales + moderate competition + profitability**, not just peak | 🟡 B | **01 Market Research** | Top 50/100 product prices & sales | "Price Range Analysis Table" |
| 1.5 Product Type & Configuration | Find configurations with "high total sales + high average sales + feasible + profitable + controllable after-sales" | 🟡 B | **01 Market Research** | Top 50 product configuration breakdown | "Configuration Combination Analysis Table" |
| 1.6 Competitor & Review Analysis | Reviews are closest to real demand; find selling points from good reviews, risks from bad | 🟡 B | **01 + 07 Review** | 2–3 competitor links, original reviews | "Competitor Analysis Table", "Review Insights" |
| 1.7 Main Product Confirmation | A single conclusion: what to do, who to sell to, at what price, what to highlight, what to avoid | 🟢 A | **02 Product Strategy** | Outputs from 1.2–1.6 | "My Product Requirement Table" |
| **1.8 Keyword Table** | Compare search volume/supply-demand ratio/growth rate across three lists → high-frequency words → seven types of word segmentation → title combination | 🟢 A | **03 Listing Creative** ⭐ | Three-list keyword list | Keyword classification table + 2–3 alternative titles |
| 1.9 Pricing | Large items 30–35%, small items 25–30% gross profit; can be slightly lower initially to build weight | 🟢 A | **02 Product Strategy** | Cost, logistics, commission, fees | Pricing model table |
| 1.10 Promotion Plan | Observe competitor launch time, volume, and reviews needed → infer new product rhythm | 🟡 B | **06 Advertising** | Competitor promotion data | "New Product Promotion Plan Table" |

Sources: [docs/00_Architecture_SOP_to_Agent.md:29-42]()

### Chapter Two: Store Operations (SOP 2.1 – 2.5)

This chapter contains a mix of 🔴 C-level (manual) and 🟢 A-level (direct Agentification) tasks.

| SOP Chapter | Core Operational Experience | Level | Implementation Method |
|---|---|---|---|
| 2.1 Store Positioning & Product Structure | Four types of structure: traffic drivers, profit makers, test items, long-tail items | 🔴 C | Manual strategy; Agent can generate structure suggestions (02) |
| 2.2 Store Decoration & Style | Category consistency, style consistency, clear grouping, attention to coupons | 🟢 A | Can reuse **03 Listing**'s visual description capability for store introduction copy |
| 2.3 New Store Cold Start & Anomaly Prevention | Avoid bulk uploading highly similar products; multiple stores with same product must differentiate | 🟢 A | **03 Listing (multi-link differentiation mode)** ⭐ |
| 2.4 Traffic Cold Start Rhythm | First three weeks: basic visitors → stable testing → screen key links for volume | 🔴 C | Rhythm table, manual execution |
| 2.5 Account Health & Penalty Maintenance | Fulfillment violations have highest weight; late shipment, cancellation rate, failure to deliver on time | 🔴 C | Operations manual; **appeal copy** can be Agentified |

Sources: [docs/00_Architecture_SOP_to_Agent.md:44-53]()

### Chapter Three: Single Product Operations (SOP 3.1 – 3.9) ★ Core

This chapter is central to the toolkit, featuring many 🟢 A-level tasks directly handled by Agents.

| SOP Chapter | Core Operational Experience | Level | Agent Module |
|---|---|---|---|
| 3.1 Pre-listing Preparation | Clearly define target audience, selling points, competitors, price range, profit bottom line, after-sales risk | 🟢 A | **02 Product Strategy** |
| 3.2 Pricing & SKU Strategy | Low-spec for traffic / main for conversion / high-spec for AOV / bundles for profit | 🟢 A | **02 Product Strategy** |
| **3.3 Listing Creation** | Title five-word structure; **9 e-commerce image generation logic**; detail page 7-section structure | 🟢 A | **03 Listing** ⭐ + **04 Image** ⭐ |
| 3.4 Multi-link Launch for Single Product | Test multiple titles/main images/detail pages separately, find optimal link then scale | 🟢 A | **03 Listing (A/B variant mode)** ⭐ |
| 3.5 Advertising & Review Rhythm | Max budget × target ROI dual variables; 7-day test period | 🟡 B | **06 Advertising** |
| 3.6 Advertising Adjustment Logic | Four types of funnel diagnosis: exposure without clicks / clicks without add-to-cart / add-to-cart without conversion / high spend low ROI | 🟡 B | **06 Advertising** |
| 3.7 Review & After-sales Maintenance | Invite real buyers for reviews, guide buyer shows, attribute negative reviews, convert inquiries | 🟡 B | **07 Review** |
| 3.8 Single Product Competitor Tracking | Price/sales/main image/title/detail page/coupons/reviews/ranking changes | 🟡 B | **01 Market Research (monitoring mode)** |
| **3.9 Single Product Data Review** | Daily report 11 indicators / Weekly report 4 dimensions / Monthly report 5 decisions | 🟡 B | **06 + 07 Joint Output** |

Sources: [docs/00_Architecture_SOP_to_Agent.md:55-67]()

### Chapter Four: Daily Backend & System Operations (SOP 4.1 – 4.3)

This chapter contains tasks that are mostly 🔴 C-level (manual) or 🟡 B-level (Agent-assisted for specific sub-tasks).

| SOP Chapter | Level | Description |
|---|---|---|
| 4.1 Inventory Check & Order Management | 🔴 C | Forecast twice daily, TMS order interception, return processing → remain SOP, can use RPA |
| 4.2 Respond to Customer Messages & After-sales | 🟡 B | **Customer service scripts can be Agentified** (inquiry conversion scripts, partial refund scripts, negative review response scripts) |
| 4.3 Platform Rule Learning & Recording | 🟢 A | Rule recording template (what happened/why/impact/how to avoid) can be templated |

Sources: [docs/00_Architecture_SOP_to_Agent.md:69-75]()

## Module Boundaries and Data Flow

The 7 agent modules are organized into three phases: Analysis Cluster, Creative Cluster, and Operations Cluster. This structure defines their responsibilities and how they interact.

### Phase 1 · Analysis Cluster

This cluster focuses on data processing and interpretation. The bottleneck is data acquisition, not prompt engineering, hence the inclusion of scripts. The agents in this phase primarily interpret calculated metrics.

```mermaid
graph TD
    A["Category Export Data"] --> B["scripts/shaduola_parser.py<br/>(Standardize dirty data to unified JSON)"]
    B --> C["scripts/market_metrics.py<br/>(Calculate metrics: capacity, concentration, price bands, config cross-tables)"]
    C -- "metrics.md + metrics.json" --> D["01 Market Research Agent<br/>(Interprets, does not recalculate)"]
    D -- "Output: Feasibility / Price Range / Configuration" --> E["02 Product Strategy Agent<br/>(Standardizes, does not make selection decisions)"]
    E -- "Output: Product Requirement Table (unique core selling point + SKU structure + pricing + risk list)" --> F["Creative Cluster"]
```
**Diagram: Analysis Cluster Data Flow**

Sources: [docs/00_Architecture_SOP_to_Agent.md:81-97]()

### Phase 2 · Creative Cluster

This cluster handles the generation of creative assets, characterized by form-based inputs, verifiable outputs, and interdependencies between modules.

```mermaid
graph TD
    A["02 Product Strategy Agent Output: product_requirement"] --> B["03 Listing Creative Agent"]
    SOP1_8["SOP 1.8 Keywords Table"] --> B
    SOP3_3["SOP 3.3 Listing"] --> B
    SOP2_3["SOP 2.3 Differentiation"] --> B
    B -- "Output: Title / Detail Page / Selling Points / Parameters / Keywords" --> C["04 Product Image Agent"]
    C -- "Output: 9-Grid Plan + Image Generation Prompts for each image" --> D["05 Product Video Agent"]
    D -- "Output: Script / Storyboard / AI Video Prompt / Voiceover Subtitles" --> E["Listing on Platform"]
```
**Diagram: Creative Cluster Data Flow**

Sources: [docs/00_Architecture_SOP_to_Agent.md:99-113]()

### Phase 3 · Operations Cluster

This cluster focuses on post-listing optimization, where Agents excel at diagnosing issues and suggesting actions based on quantifiable data and predefined rules. This forms the closed-loop feedback mechanism.

```mermaid
graph TD
    A["Advertising Data"] --> B["06 Advertising Optimization Agent"]
    B -- "Output: Four-type funnel diagnosis + Action list + Breakeven ROAS + Budget rhythm" --> C["03 Listing Creative Agent"]
    B -- "Output: Four-type funnel diagnosis + Action list + Breakeven ROAS + Budget rhythm" --> D["04 Product Image Agent"]
    E["Review Data"] --> F["07 Review Analysis Agent"]
    F -- "Output: Eight-type attribution + Misunderstanding identification + Parameter red lines + Selling point ranking" --> C
    F -- "Output: Eight-type attribution + Misunderstanding identification + Parameter red lines + Selling point ranking" --> D
    C -- "Iterate: Only modify parts indicated by symptoms" --> G["Re-test"]
    D -- "Iterate: Add notes section / Add packaging list image" --> G
    G -- "Pass" --> H["Scale Up"]
    G -- "Fail" --> I["Re-diagnose"]
```
**Diagram: Operations Cluster Data Flow and Closed-Loop Feedback**

Sources: [docs/00_Architecture_SOP_to_Agent.md:115-133]()

### Relationship Between the Three Clusters

The three clusters form a complete, closed-loop workflow, distinguishing this toolkit from one-off content generation tools. The output Listing continuously improves with real-world data.

```text
01 Market Analysis ──► 02 Product Strategy ──► 03/04/05 Material Output ──► Listing
(What to do)          (How to make it)        (How to express it)           │
                                                                            │
                              ┌─────────────────────────────────────────────┘
                              ▼
              06 Advertising Diagnosis ─┐
              07 Review Diagnosis ─┴──► Feedback to 03/04 for Correction ──► Re-test ──► Scale Up if Qualified / Re-diagnose if Not
```
**Diagram: End-to-End Agent Workflow**

Sources: [docs/00_Architecture_SOP_to_Agent.md:137-145]()

### Module Boundaries (What Each Agent Does/Doesn't Do)

Each agent module has clearly defined responsibilities and limitations, ensuring modularity and preventing scope creep.

| Agent | ✅ Responsible For | ❌ Not Responsible For |
|---|---|---|
| **01 Market Research** | Pre-judgment, capacity, concentration, price bands, configuration combinations, shallow competitor analysis, **metric calculation scripts** | Product selection decisions, pricing, keyword tables (to 03), deep review attribution (to 07) |
| **02 Product Strategy** | Product positioning, core configuration, core selling point convergence, risk avoidance, pricing model, SKU four roles | **Product selection decisions (requires human confirmation)**, cost verification, platform activity rules, actual procurement |
| **03 Listing Creative** | Keyword classification, title generation, 7-section detail page, selling point extraction, parameter table, compliance self-check | Product selection decisions, pricing, ad bidding |
| **04 Product Image** | 9-grid content planning, composition/copy/generation prompts for each image, white background & compliance validation | Actual image rendering (to ImageGen / Midjourney), post-rendering quality inspection |
| **05 Product Video** | 15s/30s script, storyboard, camera prompts, voiceover script, subtitles | Actual editing and synthesis, BGM copyright procurement |
| **06 Advertising** | Funnel diagnosis, action list, breakeven calculation, budget & ROI targets, budget rhythm | Actual price/image changes, backend operations, real-time bidding |
| **07 Review Analysis** | Classification attribution, misunderstanding identification, selling point ranking, parameter red lines, repair suggestions, customer service scripts | Actual Listing modification, backend operations, contacting buyers |

Sources: [docs/00_Architecture_SOP_to_Agent.md:153-161]()

### Explicit Handover Contracts

Clear data contracts define the inputs and outputs between modules, ensuring smooth transitions and identifying critical dependencies.

- **01 → 02**: If `opportunity_config` / `cost_floor_price` are missing, 02 cannot function [docs/00_Architecture_SOP_to_Agent.md:165-165]().
- **02 → 03**: `core_selling_point` must be a **single sentence**, otherwise all downstream processes in 03 will lose focus [docs/00_Architecture_SOP_to_Agent.md:166-166]().
- **03 → 04/05**: If `core_selling_point` / `forbidden_words` are missing, 04/05 **must not start** [docs/00_Architecture_SOP_to_Agent.md:167-167]().
- **06/07 → 03/04**: Output must include "symptom → stage → specific object", otherwise `iterate` must not be executed [docs/00_Architecture_SOP_to_Agent.md:168-168]().

Sources: [docs/00_Architecture_SOP_to_Agent.md:163-168]()

## Cross-Module Data Flow

Communication between modules relies on a **standard intermediate output**, defined by the `product_brief_template.md` [Templates/product_brief_template.md](). This template acts as a data contract, specifying required fields, their sources, and consumers.

| Field | Source | Consumer | Mandatory |
|---|---|---|---|
| `product_name` | Human | 03/04/05 | ✅ |
| `target_market` | Human | 03/04/05 | ✅ |
| `core_selling_point` | **03 Output** | 04/05 | ✅ **Blocking Item** |
| `secondary_points[]` | **03 Output** | 04/05 | ✅ |

Sources: [docs/00_Architecture_SOP_to_Agent.md:172-181]()

---

# Page: Prompt Design Guide

# Prompt Design Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/01_Market_Research_Agent/prompts/00_system.md](Agents/01_Market_Research_Agent/prompts/00_system.md)
- [docs/01_Prompt_Design_Guide.md](docs/01_Prompt_Design_Guide.md)

</details>



This page outlines the conventions and standards for designing prompts within the AI Cross-Border Ecommerce Agent Toolkit. Adhering to these guidelines ensures consistency, reliability, and maintainability across all agent modules. The core principle is to make prompts deterministic and robust, minimizing AI "hallucinations" and maximizing the utility of generated outputs for downstream processing.

## Prompt Structure: The Five-Element Framework

Every prompt in this toolkit must adhere to a strict five-element structure. Any prompt missing one of these elements is considered incomplete and will not be merged [docs/01_Prompt_Design_Guide.md:9-10]().

| # | Element | Purpose | Anti-Pattern Example |
|---|---|---|---|
| 1 | **ROLE** | Defines the specialized perspective and judgment criteria of the AI. | "You are an AI assistant" (too generic) |
| 2 | **CONTEXT** | Provides platform rules, category specifics, and business constraints. | Missing this leads to AI using general e-commerce knowledge over specific platform rules |
| 3 | **INPUT CONTRACT** | Declares required fields; if missing, the AI must refuse to answer. | Missing this leads to AI fabricating parameters |
| 4 | **OUTPUT CONTRACT** | Specifies a fixed output structure for downstream parsing. | Missing this prevents automated downstream processing |
| 5 | **SELF-CHECK** | A checklist for the AI to validate its output before finalizing. | Missing this significantly reduces output stability |

Sources:
- [docs/01_Prompt_Design_Guide.md:11-18]()

## Standard Prompt Skeleton

The following skeleton illustrates the required format for all prompts:

```text
# ROLE
你是<具体角色>，服务于<具体平台/市场>。你的判断标准是<标准1、标准2、标准3>。

# CONTEXT
<平台硬规则：字数/字段/禁用项>
<类目特性：买家常问什么、常退什么>
<业务约束：利润率、库存、售后能力>

# INPUT
必须包含以下字段，缺失任一字段则停止并列出缺失项，不要猜测：
- field_a: <说明>
- field_b: <说明>

# OUTPUT
严格按以下结构输出，不要增删章节：
## 1. <章节名>
...

# SELF-CHECK（输出前逐条核对，任一不通过则重写）
- [ ] 检查项 1
- [ ] 检查项 2
```

Sources:
- [docs/01_Prompt_Design_Guide.md:23-45]()

## Core Prompt Design Rules

There are four strict rules that govern prompt design to ensure reliability and prevent common pitfalls in AI-driven e-commerce operations.

### Rule 1: Missing Fields Must Error, Not Guess

This is the most critical rule. In cross-border e-commerce, the damage caused by an AI fabricating a parameter far outweighs the inconvenience of the AI refusing to answer [docs/01_Prompt_Design_Guide.md:51-52]().

**Incorrect Example:**
If the input lacks battery capacity, the AI might invent "20000mAh," leading to product non-compliance complaints after listing.

**Correct Example:**
If battery capacity is missing, the AI outputs:
```
[INPUT_MISSING] 缺少字段：battery_capacity
影响：无法生成规格表和标题参数词
请补充后重新提交
```

Sources:
- [docs/01_Prompt_Design_Guide.md:53-64]()

### Rule 2: Platform Rules in CONTEXT, Not OUTPUT

Platform-specific rules should be placed in the `CONTEXT` section. If placed in the `OUTPUT` section, the AI is more likely to "forget" them during generation. Placing them in `CONTEXT` ensures the model treats them as foundational constraints [docs/01_Prompt_Design_Guide.md:66-69]().

### Rule 3: Fixed Markdown Headings for Output Structure

The output structure must use numbered Markdown headings (e.g., `## 1. xxx`) instead of free-form text. This is crucial for downstream modules (e.g., 04/05 modules) to reliably extract specific fields based on these headings [docs/01_Prompt_Design_Guide.md:71-74]().

### Rule 4: Self-Check Checklist as Binary Options

Each item in the `SELF-CHECK` list must be a binary (pass/fail) judgment. Vague requirements like "try to make the title appealing" are prohibited. Instead, use concrete, verifiable conditions [docs/01_Prompt_Design_Guide.md:76-78]().

**Incorrect Example:**
`- [ ] 标题要尽量吸引人`

**Correct Example:**
`- [ ] 标题字符数 ≤ 120，且不含促销词、表情符号、全大写词`

Sources:
- [docs/01_Prompt_Design_Guide.md:79-81]()

## Output Language Strategy

The choice of output language is critical in cross-border e-commerce.

| Scenario | Output Language | Reason |
|---|---|---|
| Title / Detail Page / In-image text / Subtitles | **Target Market Native Language** (e.g., PT-BR for Brazil Shopee) | Direct translation from English results in structurally low CTR listings |
| Explanatory fields, internal notes, parameter meanings | Chinese | Facilitates review by operations personnel |
| In-image text | Native language + character limit annotation | Overly long text in images can obscure visuals |

Prompts must explicitly include a `LANGUAGE RULE` section:

```text
# LANGUAGE RULE
- 所有面向买家的文本（标题、描述、图内文案、字幕）必须使用 <PT-BR 巴西葡萄牙语>。
- 禁止先写英文再翻译，必须以 <目标语言> 直接构思表达。
- 参数单位使用公制（kg / cm / W / V / mAh），禁止英制（lb / inch）。
- 内部备注字段用中文。
```

It is crucial to emphasize "do not translate from English first" because models activate differently for "translation tasks" versus "generation tasks." A translation task might produce grammatically correct but unnatural-sounding text, whereas a generation task in the native language will leverage local idioms and expressions [docs/01_Prompt_Design_Guide.md:97-106]().

Sources:
- [docs/01_Prompt_Design_Guide.md:87-103]()

## Parameterized Writing

Variables within prompts should be denoted using `<angle brackets>` and provided with example values in template files. This avoids conflicts with code templates (e.g., `{var}` or `$VAR`) and prevents the model from misinterpreting them as literal strings [docs/01_Prompt_Design_Guide.md:110-114]().

```text
# CONTEXT
平台：<Shopee / Mercado Livre>
目标市场：<巴西 / 墨西哥 / 菲律宾>
类目：<Patinete Elétrico / Carregador Portátil>
```

Sources:
- [docs/01_Prompt_Design_Guide.md:115-118]()

## Prompt Reuse and Assembly

A complete AI call consists of a **System Prompt**, a **Task Prompt**, and a filled **Input Template**.

```mermaid
graph TD
    A["00_system.md (System Prompt)"] --> C["LLM Input"]
    B["0X_<task>.md (Task Prompt)"] --> C
    D["templates/input_*.md (Filled Input Template)"] --> C
    C --> E["LLM Output"]
```
**Diagram: Prompt Assembly Flow**

This modular design allows for efficient maintenance:
- Changes to platform rules only require modifying `00_system.md`.
- Adding new tasks only requires creating a new task prompt.

Sources:
- [docs/01_Prompt_Design_Guide.md:125-138]()

### 00_system vs. Numbered Task Prompts

The `00_system.md` prompt [Agents/01_Market_Research_Agent/prompts/00_system.md]() defines the overarching role, general judgment standards, and universal constraints for an agent. It includes:
- **ROLE**: The agent's professional identity and core principles (e.g., "跨境电商市场分析专家" for the Market Research Agent) [Agents/01_Market_Research_Agent/prompts/00_system.md:1-13]().
- **CONTEXT**: General SOP-defined thresholds, high-risk category dimensions, company resource considerations, platform differences (Shopee vs. Mercado Livre), and a glossary of terms [Agents/01_Market_Research_Agent/prompts/00_system.md:16-90]().
- **INPUT CONTRACT**: Universal rules for handling missing fields, data trustworthiness thresholds, and absolute prohibitions [Agents/01_Market_Research_Agent/prompts/00_system.md:93-127]().
- **OUTPUT CONTRACT**: General output formatting rules, such as "conclusion first," citing evidence, and distinguishing facts from opinions [Agents/01_Market_Research_Agent/prompts/00_system.md:130-139]().
- **COMPLIANCE GUARD**: Hard constraints (M1-M5) that prevent the AI from fabricating data, exaggerating opportunities, making decisions for humans, suggesting rule circumvention, or speculating on competitor data [Agents/01_Market_Research_Agent/prompts/00_system.md:142-165]().
- **SELF-CHECK**: A final checklist for the AI to validate its adherence to all rules before outputting [Agents/01_Market_Research_Agent/prompts/00_system.md:171-183]().

Numbered task prompts (e.g., `01_category_precheck.md`, `02_market_analysis.md`) build upon this foundation by providing specific `INPUT`, `OUTPUT`, and `SELF-CHECK` sections tailored to their particular task, while inheriting the `ROLE` and `CONTEXT` from `00_system.md`.

Sources:
- [Agents/01_Market_Research_Agent/prompts/00_system.md:1-183]()

## Input Contracts and `[INPUT_MISSING]` Handling

The `INPUT CONTRACT` section in `00_system.md` explicitly defines required fields and the protocol for handling missing data. If essential fields are absent, the AI **must** stop processing and output `[INPUT_MISSING]` followed by a list of missing fields and the impact of their absence [Agents/01_Market_Research_Agent/prompts/00_system.md:93-101](). This prevents the AI from fabricating data, which is a critical compliance red line (M1) [Agents/01_Market_Research_Agent/prompts/00_system.md:146-149]().

For example, the Market Research Agent's `00_system.md` specifies that without `metrics_report`, it cannot perform analysis, and without `company_capabilities`, it cannot assess "can we do it" [Agents/01_Market_Research_Agent/prompts/00_system.md:104-113]().

```mermaid
graph TD
    subgraph "Input Contract Enforcement"
        A[("Input Data")] --> B{Required Fields Present?}
        B -- No --> C["[INPUT_MISSING] Error"]
        C -- "Missing Fields: <list>" --> D["Stop Processing"]
        C -- "Impact: <description>" --> D
        B -- Yes --> E["Proceed with Task"]
    end
```
**Diagram: `[INPUT_MISSING]` Handling Flow**

Sources:
- [Agents/01_Market_Research_Agent/prompts/00_system.md:93-118]()
- [docs/01_Prompt_Design_Guide.md:51-64]()

## Segregation of `【数据】`/`【判断】`/`【待确认】`

A key aspect of the `OUTPUT CONTRACT` is the clear segregation of information into three categories to distinguish facts from opinions and identify areas requiring human input [Agents/01_Market_Research_Agent/prompts/00_system.md:134-137]():

- `【数据】` (Data): Objective numerical values directly from the `metrics_report` or other factual inputs.
- `【判断】` (Judgment): Inferences and conclusions drawn by the AI based on SOP thresholds and rules.
- `【待确认】` (Pending Confirmation): Business information that requires human input, such as supply chain details, cost structures, or risk appetite.

This segregation ensures transparency and prevents the AI from overstepping its role by making business decisions or presenting assumptions as facts.

Sources:
- [Agents/01_Market_Research_Agent/prompts/00_system.md:134-137]()

---

# Page: Platform Output Specification

# 2.3 Platform Output Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02_Platform_Output_Spec.md](docs/02_Platform_Output_Spec.md)

</details>



This page details the required output formats and specifications for product listings on Shopee Brazil and Mercado Livre. It covers platform-specific rules, native-language requirements, and field limits for various listing components such as titles, images, descriptions, videos, and technical specifications. Adherence to these guidelines is crucial for compliance, optimal search ranking, and conversion rates on each platform.

## Title / Título / Product Name

The product title is a critical component for searchability and buyer engagement. Each platform has specific character limits and content rules.

| Platform | Character Limit | Structure Formula | Hard Prohibitions |
|---|---|---|---|
| **Shopee** | **120** | Core product keyword + Audience/Scenario keyword + Parameter keyword + Feature selling point keyword + Supplementary keyword | Promotional words (Sale / Free Shipping), subjective words (Best Seller / Hot Item), emojis, special characters, all caps, keyword stuffing |
| **Mercado Livre** | **60** | Core keyword + Brand + Product features + Model | `similar` / `type` / `replica` / `generic`; using hyphens/punctuation to split words; promotional/return/free shipping information; unauthorized brand names |
| Amazon | 200 (mobile recommended 80) | Brand + Main keyword + Features + Size/Variant | All caps, special characters, promotional information, subjective evaluative language |
| AliExpress | 128 | Same as above | Same as above |
| Shopify | Recommended 70 | Main keyword first | No hard limits |

Sources: [docs/02_Platform_Output_Spec.md:9-15]()

### Shopee's Hidden Rules (Important)

*   **The first 30 characters have the highest weight**, so the main keyword must be placed at the beginning. Brand names should be placed later, unless the brand itself is a search term [docs/02_Platform_Output_Spec.md:19-20]().
*   Listings with titles that use all 120 characters tend to score better on "completeness," but **do not use filler words** – every word must be a term a buyer might search for [docs/02_Platform_Output_Spec.md:21-22]().
*   Units must be spelled out completely (e.g., `Centímetros` instead of `cm`), and numbers should use Arabic numerals [docs/02_Platform_Output_Spec.md:23]().

Sources: [docs/02_Platform_Output_Spec.md:17-23]()

### Mercado Livre's Key Differences

*   The **60-character limit is extremely tight**. If it doesn't fit, cut it, but don't sacrifice readability. Abbreviation rules: first cut scenario words, then audience words; **core keywords and essential parameters are never cut** [docs/02_Platform_Output_Spec.md:25-26]().
*   Once an order is placed, the title **cannot be modified** (for some categories), so it must pass the self-inspection checklist before initial submission [docs/02_Platform_Output_Spec.md:27-28]().
*   For bundled sales, clearly state: `Pack x 10` [docs/02_Platform_Output_Spec.md:29]().
*   When selling brand accessories, use `compatível com` / `para`, do not directly use the brand name [docs/02_Platform_Output_Spec.md:30]().

Sources: [docs/02_Platform_Output_Spec.md:25-30]()

## Image Specifications

Product images are crucial for visual appeal and conveying product information. Platforms have strict requirements for main images, quantity, and dimensions.

| Platform | Main Image Requirements | Max Quantity | Recommended Size |
|---|---|---|---|
| **Shopee** | White background, product centered, subject occupies ≥ objective visible area | **9** | 1:1, ≥800×800 |
| **Mercado Livre** | **Pure white background RGB(255,255,255)**, single front angle, full product display, no accessories/watermarks/color blocks/text | **12** | ≥800×800, recommended 1000×1000 |
| Amazon | Pure white background, subject occupies 85% of the frame | 9 main image slots | ≥1000×1000 (supports zoom) |
| TikTok Shop | Vertical priority | 9 | 1:1 or 3:4 |
| Shopify | No hard limits | No | 1:1 or 4:5 |

Sources: [docs/02_Platform_Output_Spec.md:34-40]()

### Mercado Livre Main Image Red Lines (Especially Strict for Brazil)

*   ❌ Main images must not contain **text, watermarks, color blocks, or borders** [docs/02_Platform_Output_Spec.md:44]().
*   ❌ Main images must not show **accessories that are not for sale** [docs/02_Platform_Output_Spec.md:45]().
*   ❌ **Copyrighted images** must not be used [docs/02_Platform_Output_Spec.md:46]().
*   ✅ Other colors/models **must be created as variations**, not expressed through multiple images [docs/02_Platform_Output_Spec.md:47]().
*   ⚠️ For electronic products, **warranty information images** are strongly recommended for the Brazil site (required by consumer law) [docs/02_Platform_Output_Spec.md:48]().

Sources: [docs/02_Platform_Output_Spec.md:42-48]()

### Conflict Between Shopee and ML Main Image Rules

Shopee typically allows text overlays on main images (e.g., "45W Turbo"), while Mercado Livre explicitly prohibits it [docs/02_Platform_Output_Spec.md:51](). This means **the same image assets cannot be reused across platforms** [docs/02_Platform_Output_Spec.md:51](). The `04 Product Image Agent` addresses this by providing a `platform_variant` parameter, allowing the output of two sets of main image solutions for the same product [docs/02_Platform_Output_Spec.md:52]().

Sources: [docs/02_Platform_Output_Spec.md:50-52]()

## Detail Page / Description

The product description provides detailed information to buyers. Its structure and content vary by platform.

### Shopee Detail Page 7-Section Structure (from SOP)

| # | Section | Key Content Points | Risk Warning |
|---|---|---|---|
| 1 | Welcome Message | Self-introduction + promotional information | — |
| 2 | Core Selling Points | What problem it solves, what advantages it has | Must be verifiable |
| 3 | Usage Scenarios | Allow buyers to imagine themselves using the product | ⚠️ **High-risk area for false advertising**, scenarios must genuinely apply to the product |
| 4 | Detailed Parameters | Color/material/size/capacity/packaging | ⚠️ Do not falsely label |
| 5 | After-sales & Customer Service Commitment | Reduce return concerns | Commitments must be supported by actual capability |
| 6 | Precautions | Explain rules in advance to reduce disputes | Do not generate unless specifically instructed |
| 7 | Keyword Tag Area | Embed keywords to increase search exposure | Do not stuff irrelevant keywords |

Sources: [docs/02_Platform_Output_Spec.md:60-68]()

### Mercado Livre Description Structure

*   `Características principais` (Five-point description): Technical parameters + applicable scenarios + after-sales guarantee [docs/02_Platform_Output_Spec.md:72]().
*   `Ficha Técnica` (Technical specification table): **Required fields must be filled**. Public test data shows that products with fully completed technical specification tables have a significantly higher probability of gaining organic traffic than those without. This is one of the highest ROI actions on ML [docs/02_Platform_Output_Spec.md:73-74]().
*   The Brazil site must include **Garantia (warranty)** information [docs/02_Platform_Output_Spec.md:75]().

Sources: [docs/02_Platform_Output_Spec.md:71-75]()

## Video Specifications

Product videos enhance engagement and provide dynamic product demonstrations.

| Platform | Recommended Duration | Aspect Ratio | Notes |
|---|---|---|---|
| Shopee | 15–30s | 1:1 or 9:16 | Product video slot |
| Mercado Livre | 15–60s | 16:9 or 1:1 | Listings with demo videos show a visible increase in conversion rates |
| TikTok Shop | 15–45s | **9:16 Vertical** | The first 3 seconds are critical |
| Amazon | Recommended within 30s | 16:9 | Main image video slot |

Sources: [docs/02_Platform_Output_Spec.md:79-84]()

## Specifications Parameters (Atributos / Ficha Técnica)

Technical specifications are crucial for product discoverability and buyer decision-making.

**General Principles**:
1.  **Fill as much as possible**. On platforms, listings with higher completeness rank better [docs/02_Platform_Output_Spec.md:92]().
2.  **If unsure, leave blank; do not fabricate**. Fabricating parameters leads to subsequent negative reviews + returns + penalties [docs/02_Platform_Output_Spec.md:93]().
3.  **Do not abuse `N/A`**. Only select this if the characteristic genuinely does not apply to the product [docs/02_Platform_Output_Spec.md:94]().
4.  **Brand/Model/Manufacturer fields**: Do not fill in unauthorized brand names [docs/02_Platform_Output_Spec.md:95]().

Sources: [docs/02_Platform_Output_Spec.md:91-95]()

## Pricing Related Rates Reference (SOP 1.9 / 3.2)

Pricing calculations must account for various costs and target margins.

| Cost Item | Reference Value | Description |
|---|---|---|
| Target Gross Margin · Large Items | **30–35%** | Can be slightly lower initially to build weight, then increased |
| Target Gross Margin · Small Items | **25–30%** | Same as above |
| Advertising Cost | Large items ~**5%** / Small items **5–10%** | Included in pricing |
| Return Loss | **2%** | Included in pricing |
| Platform Commission | By category (ML common 8–16%) | Must check actual category |
| Last-mile Logistics | By size and weight | Must measure actual product |
| Warehouse Operation Fee | By volume tier | Must obtain actual quote |

Sources: [docs/02_Platform_Output_Spec.md:102-111]()

The complete calculation model can be found in `Templates/cost_pricing_template.md` [docs/02_Platform_Output_Spec.md:112]().

## Cross-Platform Reuse Checklist

When listing the same product on multiple platforms, **each item must be checked individually** [docs/02_Platform_Output_Spec.md:118](). SOP 2.3 explicitly states that identical products across multiple stores must be differentiated [docs/02_Platform_Output_Spec.md:118]().

| Checklist Item | Why |
|---|---|
| Is the title differentiated? | Identical titles for the same product risk being flagged as duplicate listings |
| Is the main image differentiated? | Same as above, and ML and Shopee main image specifications are inherently conflicting |
| Is the detail page differentiated? | Same as above |
| Is the character count adapted to the target platform? | A 120-character Shopee title directly transferred to ML will be truncated |
| Are units metric? | Latin American markets are entirely metric |
| Is the language native? | Native language of the target market, not machine translation |
| Are brand names/sensitive words removed? | Each platform has different prohibited lists |

Sources: [docs/02_Platform_Output_Spec.md:120-128]()

### Diagram: Platform Output Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[/"Product Brief (Input)"/] --> B("Platform Output Specification (docs/02_Platform_Output_Spec.md)")
        B --> C{{"Platform-Specific Rules"}}
        C --> D[/"Title Rules"/]
        C --> E[/"Image Rules"/]
        C --> F[/"Description Rules"/]
        C --> G[/"Video Rules"/]
        C --> H[/"Specification Rules"/]
        C --> I[/"Pricing Rules"/]
        C --> J[/"Cross-Platform Checklist"/]
    end

    subgraph "Code Entity Space"
        K["03 Listing Creative Agent"] --> D
        K --> F
        L["04 Product Image Agent"] --> E
        L --> M{{"platform_variant parameter"}}
        M --> E
        N["05 Product Video Agent"] --> G
        O["02 Product Strategy Agent"] --> I
        P["Templates/cost_pricing_template.md"] --> I
        Q["04_Result_Checklist.md"] --> J
    end

    B -- "Informs" --> K
    B -- "Informs" --> L
    B -- "Informs" --> N
    B -- "Informs" --> O
    B -- "Guides" --> Q
```
Title: Platform Output Specification Data Flow
Sources: [docs/02_Platform_Output_Spec.md:9-15](), [docs/02_Platform_Output_Spec.md:34-40](), [docs/02_Platform_Output_Spec.md:60-68](), [docs/02_Platform_Output_Spec.md:79-84](), [docs/02_Platform_Output_Spec.md:91-95](), [docs/02_Platform_Output_Spec.md:102-111](), [docs/02_Platform_Output_Spec.md:120-128](), [docs/02_Platform_Output_Spec.md:52]()

### Diagram: Cross-Platform Differentiation Enforcement

```mermaid
graph TD
    subgraph "Input & Agent Processing"
        A[/"Product Brief (Input)"/] --> B("03 Listing Creative Agent")
        A --> C("04 Product Image Agent")
        A --> D("05 Product Video Agent")
    end

    subgraph "Platform Output Specification (docs/02_Platform_Output_Spec.md)"
        E{"Cross-Platform Reuse Checklist"}
        F{"Title Differentiation"}
        G{"Main Image Differentiation"}
        H{"Detail Page Differentiation"}
        I{"Character Count Adaptation"}
        J{"Native Language"}
        K{"Sensitive Word Filtering"}
    end

    B -- "Generates Title/Description" --> F
    B -- "Generates Title/Description" --> H
    B -- "Checks" --> I
    B -- "Checks" --> J
    B -- "Checks" --> K

    C -- "Generates Images" --> G
    C -- "Uses platform_variant" --> G
    C -- "Checks" --> I
    C -- "Checks" --> J
    C -- "Checks" --> K

    D -- "Generates Videos" --> H
    D -- "Checks" --> I
    D -- "Checks" --> J
    D -- "Checks" --> K

    E -- "Mandatory Check (SOP 2.3)" --> F
    E -- "Mandatory Check (SOP 2.3)" --> G
    E -- "Mandatory Check (SOP 2.3)" --> H
    E -- "Mandatory Check (SOP 2.3)" --> I
    E -- "Mandatory Check (SOP 2.3)" --> J
    E -- "Mandatory Check (SOP 2.3)" --> K

    F -- "Prevents Duplicate Listing Flag" --> L["Platform Compliance"]
    G -- "Prevents Duplicate Listing Flag" --> L
    H -- "Prevents Duplicate Listing Flag" --> L
    I -- "Ensures Readability/Completeness" --> L
    J -- "Ensures Buyer Engagement" --> L
    K -- "Avoids Penalties" --> L
```
Title: Cross-Platform Differentiation Enforcement
Sources: [docs/02_Platform_Output_Spec.md:118](), [docs/02_Platform_Output_Spec.md:120-128](), [docs/02_Platform_Output_Spec.md:52]()

Sources: [docs/02_Platform_Output_Spec.md:117-129]()

---

# Page: Compliance Guard and Result Checklist

# Compliance Guard and Result Checklist

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md](Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md)
- [docs/03_Compliance_Guard.md](docs/03_Compliance_Guard.md)
- [docs/04_Result_Checklist.md](docs/04_Result_Checklist.md)

</details>



This page details the compliance red lines (M1–M5) that all agents must adhere to, provides compliant alternatives for common "gray area" practices, and outlines the self-inspection checklist used to validate agent outputs before publishing. The purpose is to ensure all generated content is legally sound, platform-compliant, and ethically responsible.

## Compliance Red Lines and Compliant Alternatives

The toolkit strictly enforces compliance with platform rules and legal regulations. Certain practices, while potentially common in some operational contexts, are explicitly forbidden due to platform risk, legal risk, and project risk. The core principle is to retain the business objective but replace non-compliant execution methods with compliant alternatives.

### Forbidden Practices and Compliant Replacements

The table below summarizes the original SOP's "gray area" practices, their nature, and the compliant alternatives implemented in this toolkit.

| # | SOP Original Statement | Nature | Toolkit Treatment | Compliant Alternative |
|---|---|---|---|---|
| 1 | "刷单 / 测评；新建虚假 SKU 填虚假尺寸重量规避风控" | "虚假交易" | ❌ Removed | "**真实低价促销**快速破零；**非公开优惠券**引导真实买家；**官方邀评通道**索取买家秀" |
| 2 | "组织人员给竞品上差评" | "恶意竞争" | ❌ Removed | "**竞品差评归因 → 己方防御性说明**：把竞品的高频差评点写进自己的详情页注意事项段，正面化解" |
| 3 | ""提高点击率 可控范围内虚假宣传"" | "虚假宣传" | ❌ Removed | "**卖点真实化映射表**：把"夸张表达"改写成"可验证表达"，详见下方第三节" |
| 4 | "用优惠券诱导评价、修改图片 MD5 规避检测" | "规避风控" | ❌ Removed | "使用平台官方邀评工具；素材**原创拍摄或购买授权**，不搬运竞品与评论区素材" |
| 5 | "参数虚标 → 差评解释为"说明书打包错了""有几个规格"" | "欺诈" | ❌ Removed | "**参数一致性校验**：Listing 参数 = 实际商品参数 = 详情页参数，三处必须一致" |
| 6 | "只有反馈可以改，平台删评后只能修改一次" | "事实陈述" | ✅ Retained | "保留为运营注意事项，用于强调"评价建设要做对一次"" |

Sources: [docs/03_Compliance_Guard.md:24-35]()

### Selling Point Realization Mapping

To achieve the business goal of "increasing click-through rate" without resorting to false advertising, the toolkit employs a "selling point realization mapping." This involves transforming exaggerated or risky statements into verifiable and impactful expressions. The guiding principle is that every selling point generated by the AI must be supported by "an image, a parameter, or a test condition" [docs/03_Compliance_Guard.md:52-53]().

| Exaggerated/Risky Expression | Problem | Compliant Rewrite |
|---|---|---|
| `A Bateria Mais Forte do Mercado!` | "绝对化用语，无法举证" | `Bateria de 20000mAh com saída de 45W` |
| `Carrega 5 Vezes Mais Rápido!` | "对比基准不明" | `Recarga completa do celular em cerca de 40 minutos*`（*附测试条件） |
| `À Prova d'Água 100%` | "绝对化" | `Resistente a respingos e chuva leve (IPX4)` |
| `O Melhor do Brasil!` | "主观绝对" | `+3.000 unidades vendidas no Brasil` |
| `Uso Ilimitado` | "无边界" | `Até 8 horas de uso contínuo` |
| `Frete Grátis!!!`（标题内） | "平台禁促销词" | "移出标题，写入详情页或依靠平台自动标签" |
| `Original / Genuíno`（非授权品牌） | "侵权风险" | `Compatível com <marca> <modelo>` |

Sources: [docs/03_Compliance_Guard.md:40-51]()

## Compliance Guard: Prompt-Level Hard Interception

A critical component of the compliance strategy is the "COMPLIANCE GUARD" [docs/03_Compliance_Guard.md:61]() embedded directly within the prompts of relevant agents. This acts as a "hard interception" [docs/03_Compliance_Guard.md:56](), taking precedence over all other instructions. It ensures that any buyer-facing text is scanned and intercepted for non-compliance before generation.

### Compliance Guard Rules

The `COMPLIANCE GUARD` [docs/03_Compliance_Guard.md:61]() enforces the following rules:

*   **R1 Absolute Language**: Disables absolute terms like "o melhor" (the best), "100%", "perfeito" (perfect), "garantido sem exceção" (guaranteed without exception). Action: Rewrites to verifiable quantitative expressions.
*   **R2 Unauthorized Brand Names**: Disables any brand or model names not declared in `input.brand_authorization`. Action: Replaces with "Compatível com <brand> <model>" or deletes.
*   **R3 Parameter Misrepresentation**: Ensures every numerical value in the output can be found in `input.spec_table`. Action: Deletes unmatched values and records `[PARAM_DROPPED]`.
*   **R4 Promotional Terms in Title**: Disables promotional terms like "促销" (promotion), "免运费" (free shipping), "分期" (installments), "折扣数字" (discount numbers) in titles. Action: Moves to description and marks `[MOVE_TO_DESCRIPTION]`.
*   **R5 Prohibited/Sensitive Categories**: Deletes statements involving medical efficacy, safety promises, or financial gains. Action: Deletes and records `[SENSITIVE_REMOVED]`.
*   **R6 Out-of-Scope Scenarios**: Ensures usage scenarios fall within `input.usage_scope`. Action: Deletes out-of-scope scenarios and records `[SCENE_DROPPED]`.

The prompt explicitly requires an output section named "合规扫描结果" (Compliance Scan Results) [docs/03_Compliance_Guard.md:89]() even if no rules are violated, stating "无命中" (no hits) [docs/03_Compliance_Guard.md:90](). This prevents ambiguity and confirms the scan was performed.

### Compliance Guard Data Flow

The `03_compliance_guard.md` prompt [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md]() is a standalone task that can be used within the flow of other agents or for independent review.

```mermaid
graph TD
    A[Input: scan_target, platform, target_market, spec_table, brand_authorization, usage_scope[], mode] --> B{Compliance Guard Prompt: 03_compliance_guard.md};
    B -- "Scan Rules R1-R7" --> C{Rule Application};
    C -- "R1: Absolute Language" --> C1[Rewrite to verifiable quantitative expression];
    C -- "R2: Unauthorized Brand Names" --> C2[Replace with "Compatível com <brand> <model>" or delete];
    C -- "R3: Parameter Misrepresentation" --> C3[Delete unmatched values, record [PARAM_DROPPED]];
    C -- "R4: Promotional Terms in Title" --> C4[Move to description, record [MOVE_TO_DESCRIPTION]];
    C -- "R5: Sensitive Statements" --> C5[Delete, record [SENSITIVE_REMOVED]];
    C -- "R6: Out-of-Scope Scenarios" --> C6[Delete, record [SCENE_DROPPED]];
    C -- "R7: Fake Proof" --> C7[Delete, record [FAKE_PROOF_REMOVED]];
    C --> D{Output Structure};
    D -- "mode = in_flow" --> D1[Scan Overview Table];
    D1 --> D2[Detailed Breakdown Table];
    D2 --> D3[Rewritten Full Text];
    D3 --> D4[forbidden_words[]];
    D4 --> D5[Publishability Judgment];
    D -- "mode = audit_only" --> D6[Risk List + Rewrite Suggestions];
```
Title: Compliance Guard Prompt Data Flow
Sources: [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md:1-121]()

### Severity Definition

The compliance rules are categorized by severity:

*   **High Risk (高危)**: R2, R3, R7. These are platform violations that can lead to delisting, penalties, or infringement complaints. They "must be cleared before publishing" [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md:129]().
*   **Medium Risk (中危)**: R1, R4, R6. These affect conversion efficiency or pose compliance risks, which may not be actively penalized by the platform but accumulate risk.
*   **Low Risk (低危)**: R5. Depends on the degree of expression; medical/safety-related statements are treated as high risk.

Sources: [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md:125-132]()

### Boundary Rules for Compliance Guard

The `03_compliance_guard.md` prompt [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md]() also defines strict boundary rules for its operation:

1.  **Report only, no speculation**: Only mark issues with clear textual evidence.
2.  **No aesthetic judgment**: Does not evaluate the attractiveness of the copy.
3.  **Minimal rewriting**: Only modify non-compliant parts; keep the rest as is.
4.  **Re-scan after rewriting**: Rewritten text must be scanned again to confirm zero new issues.
5.  **Output full structure even if no hits**: If no rules are violated, output the full structure with all counts as 0 and "✅ 可发布" (✅ Publishable).

Sources: [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md:135-142]()

### Additional Compliance for AI-Generated Images/Videos

For AI-generated images and videos (handled by `04 Product Image Agent` and `05 Product Video Agent`), specific compliance items are enforced:

*   **No generation of false usage scenarios**: E.g., "product protecting people in real accidents."
*   **No fabrication of certification marks**: E.g., INMETRO, ANATEL, CE, FCC, unless genuinely held.
*   **No fabrication of buyer review screenshots**: Or "X units sold" badges.
*   **No generation of recognizable human faces**: AI-generated characters should not resemble real people.
*   **Comparison images must have basis**: Comparisons with "other products" must use generic forms, not specific competitors.
*   **Parameter images must match physical product**: Text in images must exactly match `spec_table`.
*   **No platform watermarks/badges**: Do not generate graphics mimicking official platform logos.

Sources: [docs/03_Compliance_Guard.md:101-112]()

## Result Checklist

The "Result Checklist" [docs/04_Result_Checklist.md]() is a mandatory self-inspection list that must be completed for each module's output before publishing. Its purpose is to transform subjective "feels good" into "verifiable item by item" [docs/04_Result_Checklist.md:5]().

### Checklist Structure

The checklist is divided into general items applicable to all modules and specific items for each agent.

#### A. General (Applicable to All Modules)

*   All buyer-facing text is in the target market's native language (e.g., PT-BR for Brazil), not machine translation.
*   All parameters use metric units (kg / cm / W / V / mAh / L).
*   Every numerical value in the output can be found in the input `spec_table`.
*   No unauthorized brand names or model names.
*   No absolute language (e.g., "o melhor", "100%", "mais rápido do mercado").
*   No promotional information (e.g., "免运费", "分期", "折扣数字").
*   Internal remarks are in Chinese, buyer-facing fields in native language, without mixing.
*   Output structure is complete, with no missing sections or `TODO` placeholders.

Sources: [docs/04_Result_Checklist.md:10-18]()

#### B. 03 Listing Creative Agent

This section covers specific checks for titles, detail pages, keywords, and deliverables.

*   **Title**: Character limits (Shopee ≤ 120, Mercado Livre ≤ 60), core keywords in the first 30 characters for Shopee, structured format, proper capitalization, no emojis/special characters/keyword stuffing, 2-3 alternative titles, platform-differentiated versions.
*   **Detail Page**: Complete 7-section structure (welcome, core selling points, usage scenarios, detailed parameters, after-sales commitment, (notes), keyword tags), usage scenarios within `usage_scope`, parameters consistent with `spec_table`, after-sales commitment matches actual capability, "notes" section not generated unless specified.
*   **Keywords**: Classified into seven types (core, parameter, audience, function, scenario, accessory, risk), risk words marked as forbidden, high-frequency overlapping words from three lists (search volume, supply-demand ratio, growth rate) annotated.
*   **Deliverables**: "Compliance Scan Results" block at the end (even if "no hits"), `core_selling_point` output for `04/05` modules.

Sources: [docs/04_Result_Checklist.md:22-47]()

#### C. 04 Product Image Agent

*   9-grid image content division of labor is clear, no redundant functions.
*   Image 1 (main image) complies with platform specifications (e.g., Mercado Livre: pure white background, no text/watermark/color blocks, single angle, ≥800×800; Shopee: white background + selling point text).
*   Each image provides a "directly usable output prompt" (English/native language).
*   In-image text has character limits and is not exceeded.
*   In-image parameters match `spec_table` exactly.
*   Each image includes "negative prompt."
*   No fabricated certification marks / review screenshots / sales badges.
*   Platform conflicts handled (e.g., ML prohibits text vs. Shopee allows selling points, outputting two sets of solutions).
*   Human figures in images do not resemble real identifiable individuals.

Sources: [docs/04_Result_Checklist.md:51-63]()

#### D. 05 Product Video Agent

*   Provides 15s (feed/main image) and 30s (detail page) versions, or explains why only one.
*   "Hook" in the first 3 seconds, not "Hello everyone, I am...".
*   Storyboard includes: shot number, duration, screen content, camera movement, in-image text, sound effects.
*   Each shot has a corresponding "AI video generation prompt."
*   Voiceover script is "directly readable" native spoken language (not written language), with estimated duration.
*   Subtitle text matches voiceover sentence by sentence, and does not exceed single-line character limit.
*   Video end CTA is consistent with title/selling points, no promises not in the title.
*   Sound effects/BGM specify copyright source requirements (commercial use).
*   No fabricated sales data, certification marks, buyer review screens.

Sources: [docs/04_Result_Checklist.md:67-77]()

#### E. Cross-Module Consistency (03 → 04 → 05)

This section ensures coherence across the Listing Creative, Product Image, and Product Video Agents.

*   Image text from `04` uses selling points from `03`'s `secondary_points[]`.
*   Video script core information from `05` comes from `03`'s `core_selling_point`.
*   All three modules' parameter numbers are "completely consistent" (same `spec_table`, zero drift).
*   The same `forbidden_words[]` list is adhered to by `04` and `05`.
*   Visual tone is unified: `04`'s image style description matches `05`'s storyboard style description.

Sources: [docs/04_Result_Checklist.md:81-87]()

```mermaid
graph TD
    A[03 Listing Creative Agent Output] --> B{Cross-Module Consistency Check};
    B -- "secondary_points[]" --> C[04 Product Image Agent Input];
    B -- "core_selling_point" --> D[05 Product Video Agent Input];
    B -- "spec_table" --> C;
    B -- "spec_table" --> D;
    B -- "forbidden_words[]" --> C;
    B -- "forbidden_words[]" --> D;
    C --> E[04 Product Image Agent Output];
    D --> F[05 Product Video Agent Output];
    E -- "Visual Tone" --> B;
    F -- "Visual Tone" --> B;
    B -- "Parameter Consistency" --> G[Final Validation];
    B -- "Forbidden Words Adherence" --> G;
    B -- "Selling Point Alignment" --> G;
```
Title: Cross-Module Consistency Check Data Flow
Sources: [docs/04_Result_Checklist.md:81-87]()

#### F. 06 Advertising Optimization Agent

This section covers data prerequisites, diagnosis, breakeven analysis, and actions/retesting.

*   **Data Thresholds**: Test period ≥ 3 days (recommended 7), total impressions ≥ 1,000 (Agent should refuse analysis if lower), complete cost structure (no ROI conclusions if missing), confirmed platform "add to cart" metric, declared external interference events.
*   **Diagnosis**: Funnel judgment strictly by CTR → Add to Cart Rate → Conversion Rate → ROAS, no skipping steps. Clear conclusion for each ad group (one of four types / healthy unit / insufficient data). Identified "traffic precision" issue if all three rings fail simultaneously. No budget/bid adjustments suggested before funnel front-end meets standards. "Explicitly unchanged parts" for each ad group.
*   **Breakeven Line**: Commission and return loss calculated as "percentage of selling price," not fixed value. Complete calculation process displayed for review. Breakeven ROAS and target ROAS calculated. Explicitly stated gap between "pricing reserved ad cost" and "actual ROAS." ROAS sensitivity table output.
*   **Actions and Retesting**: Each action includes "specific object" (which keyword / image / value), no vague "optimize it." Explained if changes address the same root cause. Retest plan output, with "do not escalate the same action if not met." Explained "metrics that appear to worsen" (e.g., click volume decrease after narrowing match).

Sources: [docs/04_Result_Checklist.md:94-120]()

#### G. 07 Review Analysis Agent

This section covers data quality, attribution, feedback loop, and compliance.

*   **Data Quality**: Total reviews ≥ 20 (marked "for reference only" if lower). All negative reviews imported, neutral (3-star) reviews not discarded. Original review text retained in "original language," not pre-translated. Confirmed reviews are desensitized.
*   **Attribution**: Eight attribution categories, each with quantity and proportion (including 0 categories). Each attribution cites original text. "Misunderstanding" and "product quality issues" strictly differentiated. Missing accessories judged against `package_content`. Parameter discrepancies differentiated as "unclear description / incorrect description / buyer misinterpretation." Calculable proportion of fixable negative reviews.
*   **Feedback Loop**: Remedial copy in "target market native language" and directly pasteable. Remedial copy adheres to four rules: positive statement / state boundaries not what cannot be done / front-loaded to prominent position / with specific values. Judged if images are needed (missing accessories misunderstandings require images). `forbidden_words_candidates` output. Selling point ranking includes frequency × emotional intensity, and "compared with current Listing status." Checked "selling points praised in good reviews but not mentioned in Listing."
*   **Compliance**: No inducement to delete reviews. No organized reporting schemes. No suggestions for fake reviews. No speculation on review authenticity. Customer service script does not contain false reasons for parameter discrepancies.

Sources: [docs/04_Result_Checklist.md:124-154]()

#### H. Closed Loop (06 / 07 → 03 / 04)

This section focuses on the iterative process between Advertising Optimization/Review Analysis and Listing Creative/Product Image Agents.

*   "Baseline data" recorded before changes.
*   `mode = iterate` for `03/04` only modifies parts related to the symptom, keeping others unchanged.
*   Only one "root cause" changed at a time (multiple related causes can be batched).
*   Ad-side retest period is "7 days."
*   Review-side retest period is "14–30 days."
*   Retest metrics are "those controllable by the change."
    *   Ad actions → look at ROAS, not total sales.
    *   Copy actions → look at misunderstanding proportion, not total negative reviews.
*   "Metrics that appear to worsen but are expected" (e.g., click volume decrease) are noted.
*   If not met, "do not escalate the same action," but re-diagnose.
*   Confirmed no external interference during retest (or recorded).

Sources: [docs/04_Result_Checklist.md:158-169]()

#### I. 01 Market Research Agent

This section covers data layer (scripts) and judgment layer (Agent).

*   **Data Layer (Scripts)**: `shaduola_parser.py` run, `row_count_kept` vs `row_count_raw` checked. Column names fully identified. Metrics "script-generated," not manual estimates. Sample size ≥ 30 (marked "conclusions for reference only" if < 30). `unparsed_items` proportion for configuration dimensions checked. Valley detection parameters confirmed. CR-n not used as judgment basis if entities ≤ 10 (CR3 / HHI used instead).
*   **Judgment Layer (Agent)**: Stopped if pre-judgment failed, not continuing capacity/price analysis. High-risk categories "profit carrying capacity checked" (including returns/after-sales costs). Platform restrictions checked item by item. "Cannot determine trend" explicitly stated for single-period data. "New product performance" marked as unreliable if data is. Brand concentration judged by "CR and item share." Seller concentration judged by `revenue_share` and `item_share`. Target price band cross-checked with "sales / average sales / profit / competitor intensity." Opportunity configurations "cross-checked if occupied by top players." All conclusions differentiate `【数据】` (data) / `【判断】` (judgment) / `【待确认】` (pending confirmation). Does not replace human selection decisions. Analysis compliance scan + delivery fields attached at the end.

Sources: [docs/04_Result_Checklist.md:176-198]()

#### J. 02 Product Strategy Agent

*   `decision_approved` is true (otherwise stop).
*   Product type positioned from three dimensions.
*   Core configuration and market recommendations cross-checked, company's inability to meet marked.
*   Did not promote "most items but lowest average sales" high-spec segment as main.
*   "Only one main selling point," meeting four selection criteria.
*   One-sentence conclusion includes five elements (who to sell to / what to focus on / what configuration / what price / what to avoid).
*   Five types of risk avoidance given item by item, aligned with "after-sales capability."
*   After-sales commitment does not exceed actual capability.
*   All "8 questions before listing" have answers.
*   "Cost per SKU" listed separately, not one cost for all SKUs.
*   Pricing formula's commission/advertising/returns as "percentage of selling price" in denominator.
*   Complete calculation process displayed.
*   Cross-verified with `01`'s `cost_floor_price` and explained differences.
*   Calculated pre-ad gross profit / post-ad gross profit / net profit margin / breakeven ROAS for each SKU.
*   Calculated gross profit margin and explained coupon strength it can support.
*   Coupons issued for "SKUs with margin" (not traffic drivers), and after-coupon price still above breakeven.
*   Price tiers checked for "too large/too small."
*   Traffic-driving SKUs below breakeven marked with strategic role and exit conditions.
*   Early price reductions did not fall below breakeven (strategic losses marked if so).
*   Breakeven ROAS for each SKU output to `06`.
*   Suggested compliance scan + delivery fields attached at the end.

Sources: [docs/04_Result_Checklist.md:202-224]()

#### K. Final Check Before Publishing

*   "Re-verify in Seller Center" platform's current character/field/image rules (rules change, this repo's docs might lag).
*   Confirmed sufficient inventory, or adjusted ad budget based on inventory.
*   Confirmed product is not on platform's prohibited/restricted list.
*   If the same product is listed in other stores, title/main image/detail page "differentiated."
*   Recorded Prompt version number used for this instance (for later comparison of effectiveness).

Sources: [docs/04_Result_Checklist.md:228-234]()

### Self-Check for Developers

Before submitting a Pull Request, developers must perform a self-check to ensure compliance:

*   The new/modified Prompt includes the `COMPLIANCE GUARD` section.
*   No instructions or tools for "brushing orders, brushing reviews, malicious reporting, or circumventing risk control" have been added anywhere in the repository.
*   Provided examples do not contain real store names, accounts, buyer information, or unauthorized brand names.
*   Provided image/video examples do not contain fabricated certification marks, review screenshots, or sales badges.
*   Provided parameter examples are real and verifiable.

Sources: [docs/03_Compliance_Guard.md:116-121]()

---

# Page: Agent Modules

# Agent Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/README.md](Agents/README.md)
- [README.md](README.md)
- [docs/电商运营SOP总框架.pdf](docs/电商运营SOP总框架.pdf)

</details>



This page provides a high-level overview of the seven agent modules within the AI Cross-Border Ecommerce Agent Toolkit. Each module is designed to automate specific tasks in the e-commerce operation workflow, translating established Standard Operating Procedures (SOPs) into AI agent workflows. We will explore their standard folder structure, their individual responsibilities, and the crucial hand-off chain that connects them into a cohesive, closed-loop system. For detailed information on each agent, please refer to their respective child pages.

Sources:
- [README.md:3-4]()
- [README.md:11-14]()

## Standard Agent Module Structure

Each agent module adheres to a consistent directory structure to ensure clarity and ease of use. This structure facilitates understanding of the agent's purpose, how to interact with it, and provides examples of its output.

The standard folder shape for each agent module is as follows:
- `README.md`: Describes the problem the agent solves, its inputs and outputs, usage instructions, and known limitations.
- `prompts/`: Contains the `00_system` prompt and numbered task-specific prompts that guide the LLM's reasoning.
- `templates/`: Houses standard input templates for feeding data to the agent and standard output templates for the agent's generated results.
- `examples/`: Provides real-world product run-through records, including expected results, to demonstrate the agent's capabilities.

```text
<NN>_<Name>_Agent/
├── README.md        # Problem statement, input/output, usage, limitations
├── prompts/         # System Prompt + Task Prompts
├── templates/       # Standard input template + Standard output template
└── examples/        # Real product run-through records
```

Sources:
- [Agents/README.md:5-11]()

## The Seven Agent Modules

The toolkit comprises seven distinct agent modules, each addressing a specific stage of the e-commerce process. These modules are categorized into three main clusters: Analysis, Creative, and Operations.

The modules are:
- **01 Market Research Agent**: Focuses on initial market analysis, capacity, concentration, price bands, and configuration combinations. For details, see [01 Market Research Agent](#3.1).
- **02 Product Strategy Agent**: Determines product positioning, configuration, core selling points, pricing models, and SKU roles. For details, see [02 Product Strategy Agent](#3.2).
- **03 Listing Creative Agent**: Generates listing content, including keyword classification, titles, descriptions, and compliance checks. For details, see [03 Listing Creative Agent](#3.3).
- **04 Product Image Agent**: Plans nine-grid image layouts, generates image prompts, and performs compliance self-checks. For details, see [04 Product Image Agent](#3.4).
- **05 Product Video Agent**: Creates video scripts, storyboards, AI video prompts, and voiceovers/subtitles. For details, see [05 Product Video Agent](#3.5).
- **06 Advertising Optimization Agent**: Diagnoses advertising funnels, calculates breakeven points, and models budgets/ROI. For details, see [06 Advertising Optimization Agent](#3.6).
- **07 Review Analysis Agent**: Categorizes and attributes reviews, detects misunderstandings, and suggests detail page revisions. For details, see [07 Review Analysis Agent](#3.7).

Sources:
- [README.md:48-56]()
- [Agents/README.md:19-37]()

## Agent Hand-off Chain and Closed-Loop Workflow

The seven agent modules form a complete and closed-loop workflow, ensuring continuous optimization and refinement of e-commerce operations. The process begins with market analysis and product strategy, moves to creative asset generation, and then incorporates feedback from advertising and review analysis to iterate and improve.

The overall workflow can be visualized as follows:

```mermaid
flowchart LR
    A["01 Market Research Agent"] --> B["02 Product Strategy Agent"]
    B --> C["03 Listing Creative Agent"]
    C --> D["04 Product Image Agent"]
    C --> E["05 Product Video Agent"]
    D --> F["Listing on Platform"]
    E --> F
    F --> G["06 Advertising Optimization Agent"]
    F --> H["07 Review Analysis Agent"]
    G -.-> I["Iterate 03/04"]
    H -.-> I
    I --> J["Re-test"]
    J --> K{"Meet Target?"}
    K -- "Yes" --> L["Scale Up"]
    K -- "No" --> G
```

This chain emphasizes the sequential nature of the agents, with outputs from upstream agents serving as critical inputs for downstream ones. For instance, the `01 Market Research Agent` provides `target_price_range`, `recommended_config`, `opportunity_config`, and `cost_floor_price` to the `02 Product Strategy Agent`. Without these, the `02 Product Strategy Agent` cannot determine pricing or confirm configurations, leading to an error. Similarly, the `03 Listing Creative Agent` must provide `core_selling_point`, `spec_table`, `forbidden_words`, and `title_final` before the `04 Product Image Agent` and `05 Product Video Agent` can begin their work.

The closed-loop aspect is crucial, where feedback from `06 Advertising Optimization Agent` and `07 Review Analysis Agent` flows back to `03 Listing Creative Agent` and `04 Product Image Agent` for iterative improvements. This ensures that product listings and creative assets are continuously refined based on real-world performance and customer feedback.

### Forward Contracts

The forward contracts define the mandatory outputs from an upstream agent that are required by a downstream agent.

| Upstream Agent | Must Provide | Downstream Agent | Behavior if Missing |
|---|---|---|---|
| `01 Market Research Agent` | `target_price_range` / `recommended_config` / `opportunity_config` / `cost_floor_price` | `02 Product Strategy Agent` | `02` cannot price or confirm configuration → Error |
| `02 Product Strategy Agent` | `core_selling_point` (unique) / `secondary_points` / `forbidden_words_seed` / `after_sales_commitment` | `03 Listing Creative Agent` | `03` cannot converge selling points → Error |
| `02 Product Strategy Agent` | `breakeven_roas_by_sku` | `06 Advertising Optimization Agent` | `06` cannot determine ad profitability → Refuses ROI conclusion |
| `03 Listing Creative Agent` | `core_selling_point` / `spec_table` / `forbidden_words` / `title_final` | `04 Product Image Agent` / `05 Product Video Agent` | **Blocked**, `04`/`05` cannot start |

### Feedback Loop Contracts

The feedback loop contracts detail how insights from `06 Advertising Optimization Agent` and `07 Review Analysis Agent` are used to refine outputs from `03 Listing Creative Agent` and `04 Product Image Agent`.

| Upstream Agent | Output Fields | Feedback Target | Constraint |
|---|---|---|---|
| `06 Advertising Optimization Agent` | `symptom_by_group` / `ctr_fail_groups` / `atc_fail_groups` / `cvr_fail_groups` / `breakeven_roas` | `03 Listing Creative Agent` (iterate), `04 Product Image Agent` (iterate) | **Only modify the环节 pointed to by the symptom**, leave others unchanged |
| `07 Review Analysis Agent` | `review_patch_suggestions` / `forbidden_words_candidates` / `selling_points_ranked` / `packaging_clarity_needed` | `03 Listing Creative Agent` (iterate), `04 Product Image Agent` (iterate) | Revision copy must be in the **target market's native language** and directly pasteable |

Sources:
- [README.md:58-68]()
- [README.md:88-104]()
- [Agents/README.md:50-69]()
- [Agents/README.md:71-79]()
- [Agents/README.md:81-85]()

---

# Page: 01 Market Research Agent

# 01 Market Research Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/01_Market_Research_Agent/README.md](Agents/01_Market_Research_Agent/README.md)
- [Agents/01_Market_Research_Agent/templates/input_category_research.md](Agents/01_Market_Research_Agent/templates/input_category_research.md)
- [Agents/01_Market_Research_Agent/templates/output_market_analysis.md](Agents/01_Market_Research_Agent/templates/output_market_analysis.md)

</details>



The Market Research Agent is responsible for analyzing market data to determine the viability and optimal positioning for new products. This module integrates deterministic data processing scripts with LLM-based reasoning to provide comprehensive market insights. It addresses the challenges of inconsistent data formats and manual calculation of market metrics by automating these steps and embedding SOP-defined thresholds for LLM interpretation.

This page provides a high-level overview of the Market Research Agent, its workflow, and the distinction between its deterministic scripts and LLM reasoning components. For detailed information on specific aspects, please refer to the linked child pages.

## Purpose and Scope

The primary purpose of the Market Research Agent is to answer critical questions such as "Should we enter this market?", "What price range should we target?", and "What product configurations are recommended?". It processes raw market data, normalizes it, calculates key metrics, and then uses LLMs to interpret these metrics against predefined Standard Operating Procedure (SOP) guidelines. The output informs subsequent agent modules, particularly the Product Strategy Agent.

This module's boundary is strictly defined: it answers "whether to do it, and at what price and configuration" but does not delve into "how to make it" (Product Strategy), "how to write it" (Listing Creative), or "how to advertise it" (Advertising Optimization) [Agents/01_Market_Research_Agent/README.md:36]().

## Workflow Overview

The Market Research Agent's workflow begins with raw category data, which is then processed through a series of scripts and LLM prompts.

### Workflow Diagram

```mermaid
graph TD
    A["Raw Category Data (Shaduola / Platform Backend)"] --> B{{"scripts/shaduola_parser.py"}};
    B -- "Formatted JSON" --> C{{"scripts/market_metrics.py"}};
    C -- "metrics.md + metrics.json" --> D["prompts/00_system.md"];
    D -- "Role + SOP Thresholds + Compliance Guard" --> E["prompts/01_category_precheck.md"];
    E -- "Pre-check Result (Pass/Fail)" --> F{{"prompts/02_market_analysis.md"}};
    F -- "Market Analysis Report" --> G["Output Payload for 02 Product Strategy"];

    subgraph "Deterministic Scripts"
        B
        C
    end

    subgraph "LLM Reasoning"
        D
        E
        F
    end
```
Sources: [Agents/01_Market_Research_Agent/README.md:40-71]()

### Data Pipeline Scripts

The initial stages of the workflow involve deterministic Python scripts that clean, normalize, and calculate key market metrics from raw data. These scripts ensure data consistency and accuracy before LLM processing.

- `shaduola_parser.py`: This script standardizes various raw data formats (e.g., from Shaduola, platform backends) by removing currency symbols, thousands separators, units, null values, and dates, converting them into a unified JSON format [Agents/01_Market_Research_Agent/README.md:46-47](). For details, see [Data Pipeline Scripts](#3.1.2).
- `market_metrics.py`: This script calculates essential market metrics such as market size, CR3/CR10/HHI concentration ratios, price binning, price valley detection, and configuration cross-tables [Agents/01_Market_Research_Agent/README.md:51-54](). These calculations are deterministic and do not involve LLM reasoning. For details, see [Data Pipeline Scripts](#3.1.2).
- `make_sample.py`: This script generates synthetic sample data, including dirty data formats, for testing and development purposes [Agents/01_Market_Research_Agent/README.md:105](). For details, see [Data Pipeline Scripts](#3.1.2).

Sources: [Agents/01_Market_Research_Agent/README.md:104-108]()

### LLM Reasoning and Prompt Structure

After the data pipeline, LLMs are used to interpret the processed data and generate market insights based on predefined prompts and SOP guidelines.

- `00_system.md`: This system prompt defines the agent's role, incorporates SOP judgment thresholds, and includes compliance guardrails [Agents/01_Market_Research_Agent/README.md:57](). For details, see [Market Research Prompts](#3.1.1).
- `01_category_precheck.md`: This prompt implements the initial gatekeeping logic (SOP 1.1) to determine if a category is suitable for the company. If not, the process stops here to avoid unnecessary downstream analysis [Agents/01_Market_Research_Agent/README.md:61-62](). For details, see [Market Research Prompts](#3.1.1).
- `02_market_analysis.md`: This prompt guides the LLM to perform a detailed market analysis covering market size, concentration, price bands, configuration combinations, and competitor insights (SOP 1.2-1.6) [Agents/01_Market_Research_Agent/README.md:66-67](). For details, see [Market Research Prompts](#3.1.1).

Sources: [Agents/01_Market_Research_Agent/README.md:57-67]()

## Deterministic Scripts vs. LLM Reasoning

A core principle of this module is to leverage deterministic scripts for calculations where results are unambiguous and to use LLMs for interpretation and judgment that requires contextual understanding and trade-offs.

| Feature | Handled by Script | Handled by Agent |
|---|---|---|
| Concentration (CR3/CR10/HHI) | ✅ Deterministic calculation | — |
| Price binning statistics | ✅ | — |
| Price valley detection | ✅ With significance filtering | — |
| Configuration cross-tables | ✅ | — |
| "Is this market worth entering?" | — | ✅ Judgment |
| "Which price band to choose?" | — | ✅ Based on cost & competitors |
| "Recommended configuration combination" | — | ✅ Based on company capabilities |

Sources: [Agents/01_Market_Research_Agent/README.md:88-95]()

The distinction is based on whether the result is unique and repeatable (script) or requires discretion based on company resources, costs, and risk appetite (Agent) [Agents/01_Market_Research_Agent/README.md:97-98]().

## Input and Output Templates

The module uses standardized input and output templates to ensure consistency and facilitate integration with other agents.

### Input Template

The `input_category_research.md` template guides users in providing necessary information, including the `metrics_report` generated by the scripts, `company_capabilities`, `product_profile`, `cost_structure`, `competitors`, and `config_dimensions` [Agents/01_Market_Research_Agent/templates/input_category_research.md:1-134](). It emphasizes that the `metrics_report` must come from the scripts, not manual estimation [Agents/01_Market_Research_Agent/templates/input_category_research.md:3-4]().

### Output Template

The `output_market_analysis.md` template defines the structure of the market analysis report. It includes sections for pre-check conclusions, data credibility, market size, concentration analysis, price band analysis, configuration recommendations, competitor analysis, compliance scan, and a payload for the `02 Product Strategy Agent` [Agents/01_Market_Research_Agent/templates/output_market_analysis.md:1-250](). This structured output ensures that downstream agents can easily consume the generated insights.

### Downstream Payloads

The output of the Market Research Agent includes a structured YAML payload specifically designed for consumption by the `02 Product Strategy Agent` [Agents/01_Market_Research_Agent/templates/output_market_analysis.md:232-249](). Key fields include `target_price_range`, `recommended_config`, `opportunity_config`, `brand_barrier`, `seller_barrier`, `competitor_weakness`, `competitor_review_insights`, `benchmark_for_launch`, and `pending_confirmations` [Agents/01_Market_Research_Agent/templates/output_market_analysis.md:234-249](). This payload acts as a data contract between the two modules.

Sources: [Agents/01_Market_Research_Agent/templates/output_market_analysis.md:264-274]()

## Samples and Verification

The module includes sample data and expected results to aid in development and verification. This includes synthetic CSV data with dirty cases, normalized JSON and Markdown artifacts, and invariants to check when validating the pipeline. For details, see [Samples and Verification](#3.1.3).

Sources: [Agents/01_Market_Research_Agent/README.md:130]()

---

# Page: Market Research Prompts

# Market Research Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/01_Market_Research_Agent/prompts/00_system.md](Agents/01_Market_Research_Agent/prompts/00_system.md)
- [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md](Agents/01_Market_Research_Agent/prompts/01_category_precheck.md)
- [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md](Agents/01_Market_Research_Agent/prompts/02_market_analysis.md)

</details>



This page details the prompt structures and underlying logic for the Market Research Agent, specifically focusing on the `00_system` prompt for overall guardrails, the `01_category_precheck` prompt for initial gatekeeping, and the `02_market_analysis` prompt which structures the comprehensive market report based on SOP 1.2–1.6.

## 00_system: System Thresholds and Guardrails

The `00_system.md` prompt [Agents/01_Market_Research_Agent/prompts/00_system.md:1-183]() defines the core persona, judgment standards, context, input/output contracts, and compliance guardrails for the Market Research Agent. It establishes the foundational rules that all subsequent market research tasks must adhere to.

### Agent Persona and Judgment Standards
The agent is configured as a "cross-border e-commerce market analysis expert" specializing in Shopee Brazil and Mercado Livre [Agents/01_Market_Research_Agent/prompts/00_system.md:1-3](). Its judgment prioritizes:
1.  **Feasibility over attractiveness**: "Can we do it?" before "Is it worth doing?" [Agents/01_Market_Research_Agent/prompts/00_system.md:6-7](). This emphasizes supply chain, after-sales, and cost advantages.
2.  **Category total over individual bestsellers**: A single hot product doesn't mean the entire category is suitable [Agents/01_Market_Research_Agent/prompts/00_system.md:8]().
3.  **High-risk categories require high profit margins**: Categories with high return rates, after-sales issues, or penalty risks are unsustainable with low margins [Agents/01_Market_Research_Agent/prompts/00_system.md:9]().
4.  **Analysis, not decision-making**: The agent provides analysis and judgment criteria, but the final decision rests with a human [Agents/01_Market_Research_Agent/prompts/00_system.md:10]().

The agent's communication style is "conclusion-first," with each judgment supported by thresholds and a clear distinction between "what the data says" and "what I think" [Agents/01_Market_Research_Agent/prompts/00_system.md:11-12]().

### Contextual SOP Thresholds
The system prompt embeds specific judgment thresholds from the Standard Operating Procedures (SOP) [Agents/01_Market_Research_Agent/prompts/00_system.md:16-42](). These include:
*   **Brand Concentration**: `< 50%` suggests opportunities for white-label/new brands; `> 50%` indicates strong brand influence and caution [Agents/01_Market_Research_Agent/prompts/00_system.md:21-23]().
*   **Seller Concentration**: Uses CR10 (top 10 sellers' sales share), but notes that for `≤ 10` entities, CR10 is meaningless, and CR3 and HHI should be used instead [Agents/01_Market_Research_Agent/prompts/00_system.md:25-27]().
*   **Price Band Selection**: Focuses on identifying price ranges with high sales, high average sales per item, company profitability, and manageable competition, defined by "valley-to-valley" segmentation [Agents/01_Market_Research_Agent/prompts/00_system.md:29-32]().
*   **Configuration Combination Judgment**: Evaluates configurations based on total sales, average sales per item, quantity share, and potential for opportunity, ultimately seeking high total sales, high average sales, company capability, acceptable profit, and controllable after-sales [Agents/01_Market_Research_Agent/prompts/00_system.md:34-39]().
*   **Data Sample Size**: Recommends a sample of the top 50 products, expanding to 100 if sales don't drop off sharply after the 50th [Agents/01_Market_Research_Agent/prompts/00_system.md:41-42]().

Additional context includes criteria for identifying high-risk categories (SOP 1.1) [Agents/01_Market_Research_Agent/prompts/00_system.md:43-57](), company resource considerations (SOP 1.1) [Agents/01_Market_Research_Agent/prompts/00_system.md:58-62](), and platform-specific differences for Shopee and Mercado Livre [Agents/01_Market_Research_Agent/prompts/00_system.md:63-79](). A glossary of key terms like `CR-n`, `HHI`, `价格带` (price band), `单品效率` (single-item efficiency), and `隐含均价` (implied average price) is also provided [Agents/01_Market_Research_Agent/prompts/00_system.md:81-89]().

### Input and Output Contracts
The `00_system.md` prompt defines strict input and output contracts.
*   **Input Contract**: Specifies mandatory fields, their sources (e.g., `metrics_report` from `scripts/market_metrics.py`), and the impact of missing data [Agents/01_Market_Research_Agent/prompts/00_system.md:93-113](). It explicitly forbids fabricating data or making assumptions about company capabilities [Agents/01_Market_Research_Agent/prompts/00_system.md:115-118](). Data credibility thresholds are also defined, such as marking "sample too small" if `< 30` items and not outputting concentration percentages [Agents/01_Market_Research_Agent/prompts/00_system.md:119-127]().
*   **Output Contract**: Mandates "conclusion-first" statements, evidence-based judgments with specific metrics and thresholds, and a clear separation of `【数据】` (data), `【判断】` (judgment), and `【待确认】` (pending confirmation) [Agents/01_Market_Research_Agent/prompts/00_system.md:130-138](). It prohibits vague language and explicitly states that the agent should not make final "recommend to enter" decisions [Agents/01_Market_Research_Agent/prompts/00_system.md:139-140]().

### Compliance Guard (Hard Constraints)
A critical section is the `COMPLIANCE GUARD` [Agents/01_Market_Research_Agent/prompts/00_system.md:143-165](), which outlines five "M" rules (M1-M5) that act as hard constraints:
*   **M1: No Fabrication of Market Data**: Forbids using "industry experience" or "approximately" when `metrics_report` is missing. Action: Output `[DATA_MISSING]` [Agents/01_Market_Research_Agent/prompts/00_system.md:146-149]().
*   **M2: No Exaggeration of Market Opportunity**: Forbids phrases like "definitely profitable." Action: Use conditional statements [Agents/01_Market_Research_Agent/prompts/00_system.md:150-153]().
*   **M3: No Replacement of Human Decision-Making**: Forbids direct action commands like "immediately order X units." Action: Provide judgment basis and options [Agents/01_Market_Research_Agent/prompts/00_system.md:154-157]().
*   **M4: No Suggestion to Circumvent Platform Rules**: Forbids advising on miscategorization or avoiding certifications. Action: Clearly state required permissions [Agents/01_Market_Research_Agent/prompts/00_system.md:158-161]().
*   **M5: No Speculation on Competitor Data Authenticity**: Forbids asserting "competitor sales are fake." Action: Describe data characteristics and suggest manual review [Agents/01_Market_Research_Agent/prompts/00_system.md:162-165]().

Every output must conclude with an "Analysis Compliance Scan" section [Agents/01_Market_Research_Agent/prompts/00_system.md:167]().

### Self-Check
A `SELF-CHECK` list is provided to ensure adherence to all rules and contracts [Agents/01_Market_Research_Agent/prompts/00_system.md:171-183]().

Sources:
- [Agents/01_Market_Research_Agent/prompts/00_system.md:1-183]()

## 01_category_precheck: Gatekeeping Logic

The `01_category_precheck.md` prompt [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:1-189]() implements the gatekeeping logic for market research, corresponding to SOP 1.1 "Category Pre-check." Its primary goal is to determine if a category is worth further, more detailed analysis, rather than performing a full product selection.

### Input Requirements
The prompt specifies several mandatory input fields [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:10-21]():
*   `category`, `platform`, `target_market`
*   `company_capabilities`: Crucial for assessing "can we do it?" and will **block** the process if missing.
*   `product_profile`: Details like volume, weight, fragility, certification needs, battery content. Also a **blocking** field.
*   `cost_structure`: Essential for profit margin assessment, especially for high-risk categories.
*   `metrics_report`: Optional for this step, but its absence limits the analysis to qualitative judgments.

### Step 1: Suitability for Company's Current Product Portfolio
This step checks the alignment of the category with the company's existing resources and capabilities [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:25-45](). It involves a checklist of six items, each requiring a `✅` (suitable), `❌` (unsuitable), or `⚠️` (information insufficient) conclusion:
1.  Availability of current/incoming stock.
2.  Stable supplier.
3.  Cost advantage.
4.  Suitability for the target market.
5.  Compatibility with current warehousing and logistics (volume/weight).
6.  Ability to handle after-sales, repairs, accessories, returns/exchanges.

**Decision Logic**: If three or more items are `❌`, the agent concludes "not recommended to enter" and stops [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:42-43](). If `⚠️` exists, a "pending confirmation" list is generated. If all are `✅`, it proceeds to Step 2. The underlying SOP logic emphasizes that even a good market is unsuitable if the company lacks supply chain, after-sales, or price advantages [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:47-51]().

### Step 2: High Return / High After-Sales / High-Risk Category Assessment
This step evaluates the inherent risks associated with the product category [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:54-77](). Six dimensions are assessed:
1.  Prone to usage issues.
2.  Prone to buyer complaints.
3.  High return costs.
4.  Prone to exaggerated parameters.
5.  Involves intellectual property, brand terms, or platform prohibitions.
6.  Prone to penalties due to shipping damage or repair issues.

**Risk Level Classification**:
*   🟢 Low Risk: 0–1 items hit.
*   🟡 Medium Risk: 2–3 items hit.
*   🔴 High Risk: ≥ 4 items hit. This explicitly requires high profit margins to sustain [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:71-76]().

#### 2.2 Profitability Check for High-Risk Categories
If classified as high-risk, a mandatory "profitability carrying capacity" check is performed [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:79-99](). This involves calculating the "net profit after risk" by considering target selling price, gross profit before advertising, gross margin, estimated return rate, and estimated after-sales cost per unit.
**Decision Logic**: If "net profit after risk" is `≤ 0`, the category is "not recommended to enter" [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:96-98](). The prompt highlights that this step is often overlooked and explicitly states that if `cost_structure` is missing, this step **cannot be skipped** and must output `[INPUT_MISSING]` [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:101-103]().

### Step 3: Platform Restrictions and Compliance Check
This step identifies any platform-specific limitations or compliance requirements [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:106-121]():
*   Prohibited items.
*   Restricted categories (requiring sales permissions).
*   Certifications (e.g., Brazil ANATEL/INMETRO).
*   Brand registration/authorization.
*   Logistics-sensitive attributes (batteries, liquids, magnets).
*   Volume/weight exceeding platform logistics limits.

If certifications or permissions are required, the agent must explicitly state "needs X to be listed" and **must not suggest any circumvention methods** [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:120-121]().

### Step 4: Pre-check Conclusion
A summary of the pre-check findings is provided, culminating in a decision on whether to proceed to the next step of market capacity analysis [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:125-139](). The conclusion must be conditional, e.g., "Under condition A and B, data supports proceeding..." [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:141-146](). An explicit "pending confirmation list" is also generated for human review [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:148-150]().

### Final Output Structure
The prompt defines a detailed output structure, including sections for each step, the "Analysis Compliance Scan," and specific fields to be delivered to downstream agents, such as `precheck_pass`, `risk_level`, `pending_confirmations`, and `carry_to_next_step` [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:158-175]().

### Self-Check
A `SELF-CHECK` list ensures all aspects of the pre-check are covered and rules are followed [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:179-189]().

Sources:
- [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:1-189]()

## 02_market_analysis: SOP 1.2–1.6 Report Structure

The `02_market_analysis.md` prompt [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:1-301]() guides the generation of a comprehensive market analysis report, covering SOP sections 1.2 to 1.6. This task is only executed if the `01_category_precheck` results in `precheck_pass = true` [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:6-7]().

### Input Requirements
Key inputs for this task include [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:10-21]():
*   `platform`, `target_market`, `category` (manual input).
*   `metrics_report`: **Crucial and blocking**, generated by `scripts/market_metrics.py`, containing capacity, concentration, price band, and configuration cross-tables.
*   `sample_size`, `data_date`: From `scripts/market_metrics.py`, for data credibility.
*   `cost_structure`, `company_capabilities`: Manual inputs, used for profitability and feasibility checks.
*   `competitors[]`: 2-3 manually selected competitors.
*   `competitor_reviews[]`: Optional, raw competitor reviews.

The prompt explicitly warns against recalculating metrics; the agent's role is to **interpret** the `metrics_report`. If data seems problematic, the agent should output `[METRIC_SUSPECT]` and explain why, rather than making assumptions [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:22-23]().

### Step 1: Data Credibility Statement
The report begins with an assessment of data credibility, including sample size, data freshness, configuration extraction failure rate, and data source [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:27-39](). This sets the context for the reliability of subsequent analyses.

### Step 2: Market Capacity and Sales (SOP 1.2)
This section analyzes the overall market size and sales dynamics [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:43-90]().

#### 2.1 Scale Judgment
Evaluates total monthly sales, total monthly revenue, average/median price, implied average price (GMV/sales), and average monthly sales per item [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:47-56](). The agent then judges if the market capacity is sufficient to justify investment.

#### 2.2 Sales Trend
Assesses whether products are continuously selling, if the market is growing or declining, and if sales are short-term bursts or seasonal [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:59-68](). A critical note states that **single-period snapshot data cannot determine trends**; at least two periods are needed [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:65, 69-71]().

#### 2.3 New Product Performance
Examines if newly listed products can generate sales, enter top ranks, show growth, or rely on low prices/ads [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:74-80](). The SOP logic emphasizes that if new listings can sell, there's opportunity; if sales are concentrated in old listings, new ones struggle [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:82-86](). A specific warning notes that "Shaduola data for this part is inaccurate" for `listing_age_days`, and if missing, the agent should state the data is unreliable [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:88-90]().

### Step 3: Brand and Seller Concentration (SOP 1.3)
This section analyzes market concentration to understand competitive intensity [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:93-127]().

#### 3.1 Brand Concentration
Reports the number of brands, CR3/CR10 (sales revenue), and HHI [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:99-105](). The SOP threshold is used: `< 50%` for white-label opportunity, `> 50%` for caution [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:107](). A crucial supplementary judgment involves comparing a leading brand's sales share with its item share: high sales with high item share indicates a product-spreading strategy, while high sales with low item share suggests efficiency, which is more replicable [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:111-114, 123-127]().

#### 3.2 Seller Concentration
Reports the number of sellers, CR3/CR10 (sales revenue and sales volume), and HHI [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:116-122](). A list of top 10 sellers by sales revenue is provided.

### Step 4: Price Band Analysis (SOP 1.4)
This section identifies optimal price ranges [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:131-184]().

#### 4.1 Sales Curve Reading
Describes the shape of the sales curve (e.g., single peak, double peak, long tail) and identifies peak price intervals and their sales contribution, referencing the binned data from `metrics_report` [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:137-143]().

#### 4.2 Suggested Price Bands
Presents suggested price bands segmented by "valleys" from `metrics_report`, including item count, total sales, average sales per item, and competitive intensity [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:145-155]().

#### 4.3 Target Price Band Cross-Judgment
This is a critical step, requiring four conditions to be met simultaneously, as per SOP [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:157-168]():
1.  High total sales.
2.  High average sales per item.
3.  Company profitability (checked against `cost_structure`).
4.  Competitors are not exceptionally strong.
The agent recommends a target price range and provides reasons based on these four points. If profitability or competitor strength cannot be judged (due to missing `cost_structure` or competitor data), it must be marked `【待确认】` [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:170-172](). The prompt warns against simply choosing the highest-selling price band, as it often implies the fiercest competition [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:185-186]().

#### 4.4 Preliminary Pricing Suggestions
Offers suggestions for daily selling price, promotional price, post-coupon price, target profit margin, and whether a low-price SKU is needed for traffic [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:174-183]().

### Step 5: Configuration Combination Analysis (SOP 1.5)
This section analyzes product configurations to identify mainstream and opportunity configurations [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:189-221]().

For each configuration dimension (e.g., color, size), it reports item count, quantity share, total sales, sales share, and average sales [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:195-200](). It identifies "mainstream configurations" (high quantity and sales share) and "high opportunity configurations" (low item count but high average sales).
**Crucially**, for high opportunity configurations, the agent must cross-check with the seller concentration data to see if they are dominated by a few top sellers. If so, it's a "trap" rather than an opportunity [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:202-205, 223-226]().

#### 5.1 Recommended Configuration Combinations
Based on the analysis, it recommends specific configuration values for each dimension [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:208-210](). These recommendations are then checked against five conditions (SOP final standard) [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:212-221]():
1.  High total sales.
2.  High average sales.
3.  Company capability (from `company_capabilities`).
4.  Acceptable profit (from `cost_structure`).
5.  Controllable after-sales.

### Step 6: Competitor and Review Analysis (SOP 1.6)
This section provides an overview of competitors and their strategies [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:229-270]().

#### 6.1 Competitor Selection
Lists selected competitors with details like price, monthly sales, revenue, sales growth, listing age, core configurations, and ratings/reviews [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:233-238]().

#### 6.2 Competitor Core Selling Points
Analyzes competitors' title structures, main image selling points, detail page features, and core selling points [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:240-245]().

#### 6.3 Positive and Negative Reviews (Shallow)
Identifies common positive and negative points from competitor reviews, categorizing negative reviews (e.g., misunderstanding, parameter mismatch, quality, logistics) [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:247-252](). Deep review attribution is explicitly delegated to the `07 Review Analysis Agent` [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:254]().

#### 6.4 Our Opportunity and Risk Points
Identifies potential opportunities (e.g., common competitor pain points, unaddressed buyer questions) and risks (e.g., common competitor negative reviews that might also affect our product) [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:256-261]().

#### 6.5 Competitor Promotion Rhythm
Analyzes competitor listing age, monthly sales, review counts, and ad presence to infer insights like time to ramp up, required sales/reviews before ramping, and ad dependency [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:263-270](). This output directly feeds into the `06 Advertising Optimization Agent` for promotion planning, especially regarding the number of initial reviews needed [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:272-275]().

### Final Output Structure
The prompt specifies the final output structure, including all the analysis sections, the "Analysis Compliance Scan," and specific fields to be delivered to the `02 Product Strategy Agent`, such as `target_price_range`, `recommended_config`, `opportunity_config`, `brand_barrier`, `seller_barrier`, `competitor_weakness`, and `benchmark_for_launch` [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:278-301]().

Sources:
- [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:1-301]()

### Diagram: Market Research Agent Prompt Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[Market Research Agent] --> B(00_system: Overall Guardrails)
        B --> C(01_category_precheck: Gatekeeping)
        C --> D(02_market_analysis: Detailed Report)
    end

    subgraph "Code Entity Space"
        E["Agents/01_Market_Research_Agent/prompts/00_system.md"]
        F["Agents/01_Market_Research_Agent/prompts/01_category_precheck.md"]
        G["Agents/01_Market_Research_Agent/prompts/02_market_analysis.md"]
        H["scripts/market_metrics.py"]
        I["templates/input_category_research.md"]
        J["02 Product Strategy Agent"]
        K["06 Advertising Optimization Agent"]
        L["07 Review Analysis Agent"]
    end

    B -- "Defines Persona, Standards, Contracts, Compliance" --> E
    C -- "Uses 00_system, Input Contract" --> F
    D -- "Uses 00_system, 01_category_precheck output, Input Contract" --> G

    F -- "Requires: category, platform, company_capabilities, product_profile, cost_structure" --> I
    F -- "Optional: metrics_report" --> H
    F -- "Output: precheck_pass, risk_level, pending_confirmations" --> G

    G -- "Requires: platform, target_market, category, metrics_report, sample_size, data_date, cost_structure, company_capabilities, competitors[], competitor_reviews[]" --> H
    G -- "Output: target_price_range, recommended_config, competitor_weakness, benchmark_for_launch" --> J
    G -- "Output: benchmark_for_launch" --> K
    G -- "Output: shallow competitor review insights" --> L
```
Sources:
- [Agents/01_Market_Research_Agent/prompts/00_system.md]()
- [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md]()
- [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md]()
- [scripts/market_metrics.py]()
- [templates/input_category_research.md]()

### Diagram: 01_category_precheck Logic Flow

```mermaid
graph TD
    A[Start 01_category_precheck] --> B{Input: category, platform, company_capabilities, product_profile, cost_structure, metrics_report (optional)}
    B -- Missing mandatory fields --> C[Output: [INPUT_MISSING], Stop]

    B -- All mandatory fields present --> D[Step 1: Check Company Capabilities (SOP 1.1)]
    D -- 3+ ❌ items --> E[Output: "Not recommended to enter", Stop]
    D -- ⚠️ items present --> F[Generate "Pending Confirmation" list]
    D -- All ✅ items --> G[Step 2: Assess High-Risk Category (SOP 1.1)]

    G --> H{Risk Level: Low (0-1), Medium (2-3), High (>=4)}
    H -- High Risk --> I[Step 2.2: Profitability Carrying Capacity Check]
    I -- Missing cost_structure --> J[Output: [INPUT_MISSING], Stop]
    I -- Net Profit After Risk <= 0 --> K[Output: "Not recommended to enter", Stop]
    I -- Net Profit After Risk > 0 --> L[Step 3: Platform Restrictions & Compliance]

    H -- Low/Medium Risk --> L

    L --> M{Platform Restrictions Found?}
    M -- Yes (e.g., certification needed) --> N[Output: "Needs X certification", No circumvention]
    M -- No --> O[Step 4: Pre-check Conclusion]

    O --> P{Decision: Proceed to Market Analysis?}
    P -- No --> Q[Output: "Not recommended to enter", Stop]
    P -- Yes --> R[Output: Conditional Conclusion, Pending Confirmation List, precheck_pass=true, Deliver to 02_market_analysis]

    C & E & J & K & Q --> S[End 01_category_precheck]
    R --> S
```
Sources:
- [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:1-189]()

---

# Page: Data Pipeline Scripts

# Data Pipeline Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/01_Market_Research_Agent/scripts/README.md](Agents/01_Market_Research_Agent/scripts/README.md)
- [Agents/01_Market_Research_Agent/scripts/make_sample.py](Agents/01_Market_Research_Agent/scripts/make_sample.py)
- [Agents/01_Market_Research_Agent/scripts/market_metrics.py](Agents/01_Market_Research_Agent/scripts/market_metrics.py)
- [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py](Agents/01_Market_Research_Agent/scripts/shaduola_parser.py)

</details>



This page details the scripts responsible for data acquisition, normalization, and metric calculation within the Market Research Agent module. These scripts ensure that raw market data, often inconsistent and messy, is transformed into a standardized, clean, and enriched format suitable for consumption by subsequent agents and human analysis. The core principle is to perform deterministic calculations via scripts, reserving LLM reasoning for interpretation and strategic decision-making [Agents/01_Market_Research_Agent/scripts/README.md:3-6]().

The data pipeline consists of three main scripts:
1.  `make_sample.py`: Generates synthetic market data for testing and demonstration purposes.
2.  `shaduola_parser.py`: Standardizes raw market data from various platforms into a consistent JSON schema.
3.  `market_metrics.py`: Calculates key market metrics and insights from the normalized data.

## 1. `make_sample.py` — Synthetic Data Generation

The `make_sample.py` script creates a synthetic CSV file representing a category export table, intentionally including "dirty data" formats. This allows immediate validation of the data pipeline scripts without needing real-world data [Agents/01_Market_Research_Agent/scripts/make_sample.py:4-7]().

### Implementation Details

The script generates data for various fields, including:
*   **Brands**: A mix of prominent brands and generic/no-name brands to simulate market conditions [Agents/01_Market_Research_Agent/scripts/make_sample.py:20-23]().
*   **Sellers**: Designed to naturally form a CR10 concentration with a few large sellers and many small ones [Agents/01_Market_Research_Agent/scripts/make_sample.py:26-29]().
*   **Product Configurations**: Power, load, and foldable attributes are generated, with `500W` and `150kg` being mainstream [Agents/01_Market_Research_Agent/scripts/make_sample.py:31-33]().
*   **Price and Sales**: A price range (1500–3200) is defined, with sales concentrated between 1800–2400 to create identifiable valleys for price band detection [Agents/01_Market_Research_Agent/scripts/make_sample.py:36-39]().
*   **Config-Price Correlation**: Product configurations are assigned based on price tiers. This is crucial to ensure that "opportunity configurations" identified by `market_metrics.py` are meaningful, reflecting real-world correlations where higher power often correlates with higher price [Agents/01_Market_Research_Agent/scripts/make_sample.py:54-61]().

### Data Dirtiness Simulation

The `dirty()` function [Agents/01_Market_Research_Agent/scripts/make_sample.py:69-90]() randomly applies various formatting issues to numerical values, such as:
*   Currency symbols (`R$`, `¥`, `USD`)
*   Thousands separators (dots, commas)
*   European decimal formats (comma as decimal)

The `age_dirty()` function [Agents/01_Market_Research_Agent/scripts/make_sample.py:93-101]() similarly introduces varied formats for listing age (e.g., "30天", "2个月", "2025-06-15").

### Example Usage

```bash
python make_sample.py
```

This command generates `sample_patinete_eletrico.csv` in the `../samples/` directory [Agents/01_Market_Research_Agent/scripts/make_sample.py:105-106]().

Sources:
*   `Agents/01_Market_Research_Agent/scripts/make_sample.py`
*   `Agents/01_Market_Research_Agent/scripts/README.md`

## 2. `shaduola_parser.py` — Data Normalization

The `shaduola_parser.py` script is responsible for standardizing raw category export data (CSV/XLSX) into a consistent JSON format. It handles various "dirty data" scenarios and column name variations [Agents/01_Market_Research_Agent/scripts/README.md:33-34]().

### Data Flow

1.  **Input**: Raw market data file (CSV, TSV, XLSX) [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py:143-187]().
2.  **Column Mapping**: Identifies and maps raw column names to a standard set of field names using `DEFAULT_MAPPING` [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py:30-43]() and optional custom mappings [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py:189-201]().
3.  **Data Cleaning and Type Conversion**:
    *   `_to_number()`: Converts various numerical formats (currency, thousands separators, Chinese units like "万", "亿") into standard floats [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py:65-113]().
    *   `_to_days()`: Converts listing age strings (e.g., "30天", "2个月", "2025-06-15") into an integer number of days [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py:115-137]().
    *   Handles common null markers like `-`, `N/A`, `暂无` [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py:81-82]().
    *   Calculates `monthly_revenue` if missing, using `price × monthly_sales` [Agents/01_Market_Research_Agent/scripts/README.md:50]().
4.  **Output**: A JSON file with a standardized schema [Agents/01_Market_Research_Agent/scripts/README.md:65-81]().

### Supported Dirty Data Scenarios

The script handles a wide range of dirty data formats [Agents/01_Market_Research_Agent/scripts/README.md:38-50]():

| Situation          | Example                     | Processed Result |
| :----------------- | :-------------------------- | :--------------- |
| Currency Symbols   | `R$ 2.199,90` / `¥1,234.56` | `2199.90`        |
| Thousands (dot)    | `1.234`                     | `1234`           |
| Thousands (comma)  | `1,234`                     | `1234`           |
| European Decimal   | `1.234,56`                  | `1234.56`        |
| Chinese Units      | `1.2万` / `3000+`           | `12000` / `3000` |
| Null Markers       | `-` / `N/A` / `暂无`        | `None`           |
| Listing Age        | `30天` / `2个月`            | Days (integer)   |
| Missing Revenue    | —                           | `Price × Sales`  |

### Output Schema

The normalized JSON output follows a strict schema [Agents/01_Market_Research_Agent/scripts/README.md:65-81]():

```json
{
  "meta": {
    "source_file": "data.csv",
    "row_count_raw": 50,
    "row_count_kept": 50,
    "column_map": { "price": "价格", "monthly_sales": "月销量" }
  },
  "items": [
    {
      "title": "...", "price": 2199.0, "monthly_sales": 210,
      "monthly_revenue": 461790.0,
      "seller": "...", "brand": "...", "rating": 4.6,
      "review_count": 126, "listing_age_days": 420,
      "url": "...", "category": null
    }
  ]
}
```

### Example Usage

```bash
# Profile column recognition (first time with new data source)
python shaduola_parser.py ../samples/sample_patinete_eletrico.csv --profile

# Convert and normalize
python shaduola_parser.py ../samples/sample_patinete_eletrico.csv
```

Sources:
*   `Agents/01_Market_Research_Agent/scripts/shaduola_parser.py`
*   `Agents/01_Market_Research_Agent/scripts/README.md`

## 3. `market_metrics.py` — Metric Calculation

The `market_metrics.py` script takes the normalized JSON data as input and calculates various market metrics, generating both a machine-readable JSON and a human-readable Markdown report [Agents/01_Market_Research_Agent/scripts/README.md:28-29](). This script implements deterministic calculations, ensuring consistency and freeing the LLM agent to focus on interpretation [Agents/01_Market_Research_Agent/scripts/market_metrics.py:6-8]().

### Data Flow

1.  **Input**: Normalized JSON file from `shaduola_parser.py`.
2.  **Metric Calculation**: Computes various market metrics.
3.  **Output**:
    *   `<name>.metrics.json`: Structured JSON output for agents/downstream scripts.
    *   `<name>.metrics.md`: Human-readable Markdown report, serving as primary input for the Agent.

### Key Functions and Metrics

The script calculates metrics across several categories, aligning with SOP sections [Agents/01_Market_Research_Agent/scripts/README.md:89-97]():

#### 3.1. Market Capacity (`market_capacity`)

Calculates overall market size indicators [Agents/01_Market_Research_Agent/scripts/market_metrics.py:49-67]():
*   `item_count`: Number of items.
*   `total_monthly_sales`: Total monthly sales volume.
*   `total_monthly_revenue`: Total monthly revenue.
*   `avg_price`, `median_price`, `price_min`, `price_max`: Price distribution.
*   `avg_monthly_sales_per_item`: Average sales per product.
*   `implied_avg_price`: Total revenue / total sales.

#### 3.2. Concentration (`_concentration`)

Calculates brand and seller concentration using CR-n (Concentration Ratio) and HHI (Herfindahl-Hirschman Index) [Agents/01_Market_Research_Agent/scripts/market_metrics.py:73-126]():
*   `subject_count`: Number of unique brands/sellers.
*   `crN`: Concentration ratio for the top N entities (default N=10).
*   `cr3`: Concentration ratio for the top 3 entities.
*   `hhi`: Herfindahl-Hirschman Index, indicating market concentration (higher value = more concentrated).
*   `top_list`: List of top N brands/sellers by revenue, including their share of revenue, sales, and item count.

**CR-n Trap**: The script automatically detects when the number of subjects is less than or equal to `n` for CR-n, in which case CR-n is always 100% and meaningless. It then suggests using CR3 and HHI instead [Agents/01_Market_Research_Agent/scripts/market_metrics.py:93-100]().

#### 3.3. Price Bands and Valley Detection (`price_bands`)

Implements SOP 1.4 for identifying price bands by detecting "valleys" in the sales distribution curve [Agents/01_Market_Research_Agent/scripts/market_metrics.py:133-229]().
*   **Equal-width bins**: Divides the price range into `n_bins` (default 10) and aggregates sales/revenue per bin [Agents/01_Market_Research_Agent/scripts/market_metrics.py:157-172]().
*   **Valley Detection**: Identifies local minima in the sales curve.
    *   **No Smoothing**: Detects valleys on the raw sales curve to avoid smoothing out sharp, real valleys [Agents/01_Market_Research_Agent/scripts/market_metrics.py:108-110]().
    *   **Significance Filter**: Filters out noise by requiring a minimum drop percentage (default 15%) relative to neighboring bins [Agents/01_Market_Research_Agent/scripts/market_metrics.py:176-187]().
    *   **Max Bands**: Limits the number of suggested price bands (default 5), prioritizing deeper valleys if more are found [Agents/01_Market_Research_Agent/scripts/market_metrics.py:200-206]().

#### 3.4. Configuration Cross-Tables (`config_cross_table`)

Analyzes product configurations (e.g., "功率", "承重") to identify market demand and competitive landscape for each configuration value [Agents/01_Market_Research_Agent/scripts/market_metrics.py:235-340]().
*   **Configuration Extraction**:
    *   Reads directly from specified `--config-fields` if available [Agents/01_Market_Research_Agent/scripts/README.md:135]().
    *   Attempts to extract configurations from product titles using regex (e.g., `500W`, `150kg`) if fields are not present [Agents/01_Market_Research_Agent/scripts/README.md:136]().
*   **Metrics per Config Value**: For each unique configuration value, it calculates:
    *   `item_count`, `item_share`
    *   `total_sales`, `sales_share`
    *   `avg_sales_per_item`
*   **Four-Dimensional Judgment (SOP 1.5)**: Automatically tags each configuration value based on predefined conditions [Agents/01_Market_Research_Agent/scripts/README.md:143-152]():
    *   `总销量高→需求大` (High total sales → High demand): Sales share ≥ 25%.
    *   `单品效率高` (High single-item efficiency): Average sales > overall average × 1.2.
    *   `主流配置→竞争激烈` (Mainstream config → Fierce competition): Item share > overall share × 1.5.
    *   `★机会配置` (Opportunity config): Item count ≤ 30% AND average sales > overall average × 1.2 (low supply, high efficiency).

### Example Usage

```bash
python market_metrics.py ../samples/sample_patinete_eletrico.normalized.json \
    --bins 10 --config-fields "功率,承重"
```

Sources:
*   `Agents/01_Market_Research_Agent/scripts/market_metrics.py`
*   `Agents/01_Market_Research_Agent/scripts/README.md`

## Data Pipeline Overview

The following diagram illustrates the flow of data through the scripts:

```mermaid
graph TD
    A[Raw Market Data<br>(CSV/XLSX)] --> B(shaduola_parser.py);
    B -- "Normalized JSON" --> C(market_metrics.py);
    C -- "Metrics JSON" --> D[Agent Input<br>(01_Market_Research_Agent)];
    C -- "Metrics Markdown" --> D;
    E[make_sample.py] --> F[Synthetic Raw Data<br>(CSV)];
    F --> B;

    subgraph "Data Pipeline Scripts"
        B; C; E;
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Data Pipeline Flow**

Sources:
*   `Agents/01_Market_Research_Agent/scripts/README.md`

## Script Interactions and Outputs

```mermaid
graph TD
    subgraph "Input Data"
        RawCSV[Raw CSV/XLSX File]
        SyntheticCSV[Synthetic CSV File<br>(sample_patinete_eletrico.csv)]
    end

    subgraph "Scripts"
        MakeSample[make_sample.py]
        ShaduolaParser[shaduola_parser.py]
        MarketMetrics[market_metrics.py]
    end

    subgraph "Output Data"
        NormalizedJSON[Normalized JSON File<br>(*.normalized.json)]
        MetricsJSON[Metrics JSON File<br>(*.metrics.json)]
        MetricsMD[Metrics Markdown File<br>(*.metrics.md)]
    end

    MakeSample --> SyntheticCSV;
    RawCSV --> ShaduolaParser;
    SyntheticCSV --> ShaduolaParser;
    ShaduolaParser -- "Standardized Data" --> NormalizedJSON;
    NormalizedJSON --> MarketMetrics;
    MarketMetrics -- "Structured Metrics" --> MetricsJSON;
    MarketMetrics -- "Human-Readable Report" --> MetricsMD;

    style RawCSV fill:#fff,stroke:#333,stroke-width:2px
    style SyntheticCSV fill:#fff,stroke:#333,stroke-width:2px
    style NormalizedJSON fill:#fff,stroke:#333,stroke-width:2px
    style MetricsJSON fill:#fff,stroke:#333,stroke-width:2px
    style MetricsMD fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Script Interaction and Data Artifacts**

Sources:
*   `Agents/01_Market_Research_Agent/scripts/README.md`

---

# Page: Samples and Verification

# Samples and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/01_Market_Research_Agent/examples/patinete_eletrico_market.md](Agents/01_Market_Research_Agent/examples/patinete_eletrico_market.md)
- [Agents/01_Market_Research_Agent/samples/README.md](Agents/01_Market_Research_Agent/samples/README.md)
- [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.csv](Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.csv)
- [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.json](Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.json)
- [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.md](Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.md)
- [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.normalized.json](Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.normalized.json)

</details>



This page details the synthetic data samples used for testing the Market Research Agent's data pipeline, the artifacts generated by the pipeline, and the invariants that should be checked to validate its correctness. The purpose is to provide a reproducible environment for understanding and verifying the data processing and metric calculation logic.

## Synthetic Dirty Data Cases

The `01_Market_Research_Agent` module uses synthetic CSV data to simulate real-world dirty data scenarios. This allows for robust testing of the data cleaning and normalization scripts. The sample data is generated by `make_sample.py` [Agents/01_Market_Research_Agent/scripts/make_sample.py]() with a fixed random seed (`random.seed(20261013)`) to ensure reproducibility [Agents/01_Market_Research_Agent/samples/README.md:4]().

The primary sample file is `sample_patinete_eletrico.csv` [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.csv](). This CSV intentionally includes various dirty data formats to test the parsing logic of `shaduola_parser.py` [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py]().

The following table summarizes the types of dirty data present and their expected handling:

| Dirty Data Form | Location | Expected Processing |
|---|---|---|
| `R$ 2.199,90` | Price | European thousands separator + decimal comma → `2199.9` |
| `R$ 2,199.90` | Price | American format → `2199.9` |
| `1.234` | Monthly Sales | Dot as thousands separator → `1234` |
| `4个月` / `2025-06-15` / `420天` / `420` | Listing Age | Unified to days |
| Empty string | Monthly Revenue (25% of rows) | Calculated using `price × monthly_sales` |

After processing, the `meta.row_count_kept` field in the normalized JSON output should equal `meta.row_count_raw` (50 = 50), indicating that no rows were erroneously dropped during parsing [Agents/01_Market_Research_Agent/samples/README.md:31]().

Sources:
- [Agents/01_Market_Research_Agent/samples/README.md:1-32]()
- [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.csv:1-41]()

## Normalized and Metrics Artifacts

The data pipeline generates two main types of artifacts: a normalized JSON file and two metrics files (JSON and Markdown).

### Normalized JSON Artifact

The `shaduola_parser.py` script takes the raw CSV and produces a normalized JSON file. For the sample data, this is `sample_patinete_eletrico.normalized.json` [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.normalized.json](). This file contains a list of item objects, where each field has been cleaned and converted to its appropriate data type (e.g., prices and sales as numbers, listing age as days).

An example of a normalized item entry:
```json
{
  "title": "MarcaA Patinete Elétrico Adulto 350W 100kg Bateria 10Ah com Banco Dobrável para Mobilidade Urbana",
  "price": 1569.86,
  "monthly_sales": 52.0,
  "monthly_revenue": 81632.72,
  "seller": "LojaGrande1",
  "brand": "MarcaA",
  "rating": 4.9,
  "review_count": 61.0,
  "listing_age_days": 355,
  "url": "https://example.com/item/100000"
}
```
[Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.normalized.json:20-31]()

### Metrics JSON and Markdown Artifacts

The `market_metrics.py` script consumes the normalized JSON and calculates various market metrics, outputting them in both JSON and Markdown formats.

- `sample_patinete_eletrico.metrics.json` [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.json]() contains the structured, machine-readable metrics.
- `sample_patinete_eletrico.metrics.md` [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.md]() provides a human-readable report of these metrics, including tables and interpretive notes.

These reports cover:
- **Market Capacity**: Total sales, revenue, average price, median price, etc. [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.json:19-29]()
- **Brand Concentration**: Number of brands, CR3, CR10, HHI, and top brand list [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.json:31-99]()
- **Seller Concentration**: Number of sellers, CR3, CR10, HHI, and top seller list [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.json:101-208]()
- **Price Band Analysis**: Price range, binning, sales distribution per bin, and valley detection [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.json:211-400]()
- **Configuration Cross-Tables**: Analysis of product configurations (e.g., "功率", "承重", "容量") by item count, sales, and average sales [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.json:402-472]()

Sources:
- [Agents/01_Market_Research_Agent/samples/README.md:13-15]()
- [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.normalized.json:1-31]()
- [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.json:1-473]()
- [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.md:1-126]()

## Data Flow and Artifact Generation

The following diagram illustrates the data flow from raw CSV to the final metrics artifacts.

```mermaid
graph TD
    A["sample_patinete_eletrico.csv (Raw Dirty Data)"] --> B["shaduola_parser.py"]
    B --> C["sample_patinete_eletrico.normalized.json (Normalized Data)"]
    C --> D["market_metrics.py"]
    D --> E["sample_patinete_eletrico.metrics.json (Machine-Readable Metrics)"]
    D --> F["sample_patinete_eletrico.metrics.md (Human-Readable Report)"]

    subgraph "Scripts"
        B
        D
    end

    subgraph "Artifacts"
        C
        E
        F
    end
```
**Diagram: Data Pipeline Flow**

Sources:
- [Agents/01_Market_Research_Agent/examples/patinete_eletrico_market.md:15-20]()
- [Agents/01_Market_Research_Agent/samples/README.md:38-43]()

## Invariants for Pipeline Validation

When validating the market research data pipeline, several key invariants and expected outcomes should be checked. These ensure that the data cleaning, normalization, and metric calculation steps are functioning correctly.

### General Invariants

1.  **Row Count Preservation**: The number of rows kept after parsing (`meta.row_count_kept`) must equal the raw row count (`meta.row_count_raw`) in the normalized JSON [Agents/01_Market_Research_Agent/samples/README.md:31](). For `sample_patinete_eletrico.csv`, this should be 50.
2.  **Data Type Conversion**: All numeric fields (price, monthly sales, monthly revenue, rating, review count, listing age) in the normalized JSON should be correctly parsed into numbers (integers or floats), without any string remnants or parsing errors.
3.  **Calculated Fields Accuracy**: For rows where `monthly_revenue` was initially empty, the calculated value (`price × monthly_sales`) in the normalized JSON should be accurate.

### Specific Metric Invariants (for `sample_patinete_eletrico` example)

The `README.md` in the `samples` directory provides a checklist of key results to verify [Agents/01_Market_Research_Agent/samples/README.md:47-59]().

| Metric | Expected Value | Explanation |
|---|---|---|
| Sample Item Count | 50 | Total items processed. |
| Brand Count | 6 | Triggers CR10 invalidation. |
| Brand CR3 | 74.1% | High concentration due to synthetic data. |
| Seller Count | 34 | |
| Seller CR10 | 71.5% | |
| Price Range | R$ 1,500.59 – 3,129.06 | |
| Detected Valleys | 2 (R$ 1,989.13 / R$ 2,966.21) | Must be 2, located in bin 3 and bin 9. This is sensitive to `--bins` and `--valley-min-drop` parameters [Agents/01_Market_Research_Agent/samples/README.md:60-61](). |
| Suggested Price Bands | 3 | Derived from the 2 detected valleys. |
| Config Dimensions | Power: 3 values / Load Capacity: 3 values | 500W and 150kg are dominant (60% of items). |

### Invariants for Concentration Ratios

-   **CR10 Note**: If the `subject_count` (number of unique brands or sellers) is less than 10, the CR10 value will be 100% and should be flagged as "no reference meaning" (`cr_note` field in JSON) [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.json:37](). This is explicitly handled for brand concentration in the sample data [Agents/01_Market_Research_Agent/samples/README.md:52]().

### Reproducibility Check

To verify the pipeline, execute the following commands from `Agents/01_Market_Research_Agent/scripts`:

```bash
python make_sample.py
python shaduola_parser.py ../samples/sample_patinete_eletrico.csv
python market_metrics.py ../samples/sample_patinete_eletrico.normalized.json \
    --bins 10 --config-fields "功率,承重,容量"
```
[Agents/01_Market_Research_Agent/examples/patinete_eletrico_market.md:15-20]()

The output files in `samples/` should match the versions committed in the repository.

Sources:
- [Agents/01_Market_Research_Agent/samples/README.md:31]()
- [Agents/01_Market_Research_Agent/samples/README.md:47-61]()
- [Agents/01_Market_Research_Agent/samples/sample_patinete_eletrico.metrics.json:37]()
- [Agents/01_Market_Research_Agent/examples/patinete_eletrico_market.md:15-20]()

---

# Page: 02 Product Strategy Agent

# 02 Product Strategy Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/02_Product_Strategy_Agent/README.md](Agents/02_Product_Strategy_Agent/README.md)
- [Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md](Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md)
- [Agents/02_Product_Strategy_Agent/prompts/00_system.md](Agents/02_Product_Strategy_Agent/prompts/00_system.md)
- [Agents/02_Product_Strategy_Agent/prompts/01_product_decision.md](Agents/02_Product_Strategy_Agent/prompts/01_product_decision.md)
- [Agents/02_Product_Strategy_Agent/prompts/02_pricing_and_sku.md](Agents/02_Product_Strategy_Agent/prompts/02_pricing_and_sku.md)
- [Agents/02_Product_Strategy_Agent/templates/input_strategy_brief.md](Agents/02_Product_Strategy_Agent/templates/input_strategy_brief.md)
- [Agents/02_Product_Strategy_Agent/templates/output_product_requirement.md](Agents/02_Product_Strategy_Agent/templates/output_product_requirement.md)

</details>



The 02 Product Strategy Agent translates market analysis conclusions into actionable product specifications for procurement, listing, design, pricing, and promotion. It addresses common pain points such as vague product requirements, arbitrary pricing, and disorganized SKU structures by providing a structured approach based on predefined Standard Operating Procedures (SOPs).

This agent's primary output is the "Product Requirement Form," which details recommended product types, core configurations, SKU structures, price ranges, key selling points, risk mitigation strategies, and subsequent execution requirements. It serves as a critical bridge between market insights and the operational execution of product launches.

Sources:
- [Agents/02_Product_Strategy_Agent/README.md:3-23]()

## Purpose and Scope

The 02 Product Strategy Agent is designed to formalize the product strategy process, ensuring that market analysis leads to concrete, executable product specifications. It focuses on:
- **Product Positioning**: Defining the product's role (e.g., profit driver, traffic generator) and differentiation.
- **Configuration Decisions**: Translating market-recommended configurations into specific, actionable product specs, while validating against company capabilities.
- **Pricing Model**: Establishing a data-driven pricing strategy for each SKU, including margin targets and breakeven analysis.
- **SKU Four-Roles**: Structuring SKUs (traffic-driving, main, high-end, bundle) with clear responsibilities and pricing tiers to optimize sales and profitability.

The agent does *not* make product selection decisions; instead, it takes a confirmed product decision as input and elaborates on "how to make it" rather than "whether to make it." This distinction is crucial, as product selection involves strategic considerations (company strategy, capital, risk appetite, supply chain negotiations) that are beyond the scope of an automated agent.

Sources:
- [Agents/02_Product_Strategy_Agent/README.md:3-4]()
- [Agents/02_Product_Strategy_Agent/README.md:126-135]()
- [Agents/02_Product_Strategy_Agent/prompts/00_system.md:6-7]()

## Workflow

The 02 Product Strategy Agent processes the output from the 01 Market Research Agent and generates a comprehensive product requirement document. The workflow involves several steps, guided by system and task-specific prompts.

```mermaid
graph TD
    A[01 Market Research Output] --> B{prompts/00_system.md};
    B -- "Role, Pricing Rules, Compliance Guard" --> C[prompts/01_product_decision.md];
    C -- "Step 1: Product Type Positioning
         Step 2: Core Configuration Confirmation
         Step 3: Main Selling Point Convergence
         Step 4: Risk Mitigation List
         Step 5: Pre-launch 8-Question Self-check" --> D[prompts/02_pricing_and_sku.md];
    D -- "Step 6: Pricing Model + Per-SKU Margin Check
         Step 7: SKU Four-Role Structure
         Step 8: Breakeven ROAS (to 06 Advertising)" --> E[Output: Product Requirement Form];
    E --> F[03 Listing Creative Agent];
    E --> G[04 Product Image Agent];
    E --> H[05 Product Video Agent];
    E --> I[06 Advertising Optimization Agent];

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef prompt fill:#e0e0e0,stroke:#333,stroke-width:1px;
    class B prompt;
    class C prompt;
    class D prompt;
```

**Diagram: 02 Product Strategy Agent Workflow**

Sources:
- [Agents/02_Product_Strategy_Agent/README.md:39-62]()

### Input Contract

The agent relies on a structured input, primarily from the 01 Market Research Agent and human-provided data. Key fields are defined in `templates/input_strategy_brief.md`.

| Field | Source | Impact of Missing Data |
|---|---|---|
| `decision_approved` | **Human** | **Blocking** - No specification without explicit approval. |
| `platform` / `target_market` | Human | Cannot apply platform-specific differences. |
| `cost_structure` | Human | **Blocking** - Cannot determine pricing. |
| `target_price_range` | **01 Market Research** | Cannot determine price range. |
| `recommended_config` | **01 Market Research** | Cannot determine core configuration. |
| `opportunity_config` | **01 Market Research** | Cannot converge on differentiated selling points (quality degrades, requires annotation). |
| `competitor_weakness[]` | **01 Market Research** | Insufficient basis for differentiation. |
| `company_capabilities` | Human | Cannot assess "can the company do this." |
| `after_sales_capacity` | Human | Cannot define risk mitigation. |

The `decision_approved` field is a critical blocking item, ensuring the agent does not make product selection decisions [Agents/02_Product_Strategy_Agent/prompts/00_system.md:121]().

Sources:
- [Agents/02_Product_Strategy_Agent/prompts/00_system.md:115-130]()
- [Agents/02_Product_Strategy_Agent/templates/input_strategy_brief.md:9-20]()

### Output Contract

The agent's output, the "Product Requirement Form," adheres to a strict structure to ensure clarity, executability, and traceability. The output template is defined in `templates/output_product_requirement.md`.

Key output principles:
- **Concise Conclusion**: A single-sentence summary of the product strategy [Agents/02_Product_Strategy_Agent/prompts/00_system.md:140]().
- **Executable Specifications**: Configurations detailed enough for procurement and listing [Agents/02_Product_Strategy_Agent/prompts/00_system.md:141]().
- **Validated Pricing**: Each price point includes pre-advertising gross margin, post-advertising gross margin, and breakeven ROAS [Agents/02_Product_Strategy_Agent/prompts/00_system.md:142]().
- **Fact vs. Recommendation**: Clear distinction using `【依据】` (evidence), `【建议】` (recommendation), and `【待确认】` (pending confirmation) [Agents/02_Product_Strategy_Agent/prompts/00_system.md:143-146]().

Sources:
- [Agents/02_Product_Strategy_Agent/prompts/00_system.md:138-148]()
- [Agents/02_Product_Strategy_Agent/templates/output_product_requirement.md:1-21]()

## Core Rules and SOPs

The agent's logic is heavily constrained by SOPs, particularly regarding pricing and SKU strategy.

### Pricing

The pricing model is based on specific gross margin targets and cost allocations:
- **Gross Margin Target**: 30–35% for large items, 25–30% for small items [Agents/02_Product_Strategy_Agent/README.md:70-71]().
- **Advertising Cost**: ~5% for large items, 5–10% for small items [Agents/02_Product_Strategy_Agent/README.md:72]().
- **Return Loss**: 2% [Agents/02_Product_Strategy_Agent/README.md:73]().
- **Initial Strategy**: Margins can be slightly reduced initially to gain traction, then increased [Agents/02_Product_Strategy_Agent/README.md:74]().

The selling price formula is critical:
`P = (Product Cost + Last-mile Logistics + Warehousing Fee) ÷ (1 − Commission Rate − Ad Rate − Return Rate − Target Gross Margin Rate)` [Agents/02_Product_Strategy_Agent/README.md:81-82]()

This formula ensures that all percentage-based costs (commission, ad, return, margin) are correctly applied against the selling price, not as fixed amounts [Agents/02_Product_Strategy_Agent/prompts/00_system.md:33-34]().

Sources:
- [Agents/02_Product_Strategy_Agent/README.md:68-82]()
- [Agents/02_Product_Strategy_Agent/prompts/00_system.md:18-34]()

### SKU Structure (SOP 3.2)

SKUs are not added arbitrarily but are designed to create comparison points for buyers. The SOP defines four roles for SKUs:
- **Traffic-Driving SKU**: Lowest margin (can be 5–8 points below target) to boost ad efficiency and click-through rates [Agents/02_Product_Strategy_Agent/README.md:90]().
- **Main SKU**: Target gross margin, responsible for conversions [Agents/02_Product_Strategy_Agent/README.md:91]().
- **High-End SKU**: Higher margin to increase average order value [Agents/02_Product_Strategy_Agent/README.md:92]().
- **Bundle SKU**: Highest margin to maximize profit [Agents/02_Product_Strategy_Agent/README.md:93]().
- **Coupons**: Used to narrow price gaps between SKUs [Agents/02_Product_Strategy_Agent/README.md:94]().

The core principle is that "SKUs are added to create comparison for buyers" [Agents/02_Product_Strategy_Agent/prompts/00_system.md:53]().

Sources:
- [Agents/02_Product_Strategy_Agent/README.md:84-94]()
- [Agents/02_Product_Strategy_Agent/prompts/00_system.md:43-59]()

### Pre-launch 8 Questions (SOP 3.1)

Before listing, eight critical questions must be answered to ensure readiness:
1. Who is the target customer?
2. What is the core selling point?
3. Who are the main competitors?
4. What is the target price range?
5. Which is the main SKU?
6. What is the profit floor?
7. Is it suitable for ad testing?
8. What are the potential after-sales risks?

All questions must have answers; missing answers indicate insufficient preparation [Agents/02_Product_Strategy_Agent/README.md:97-108]().

Sources:
- [Agents/02_Product_Strategy_Agent/README.md:97-108]()
- [Agents/02_Product_Strategy_Agent/prompts/00_system.md:61-74]()

## Prompts

The agent uses a system prompt (`00_system.md`) and two task-specific prompts (`01_product_decision.md`, `02_pricing_and_sku.md`) to guide its reasoning and output generation.

### `prompts/00_system.md`

This prompt defines the agent's role as a "cross-border e-commerce product strategy consultant" for Shopee Brazil and Mercado Livre [Agents/02_Product_Strategy_Agent/prompts/00_system.md:3-4](). It establishes the agent's judgment criteria, expression style, and includes core SOPs for pricing, SKU structure, pre-launch checks, and product type positioning. It also contains platform-specific differences for Shopee and Mercado Livre, a glossary of terms, and crucial compliance guards.

The compliance guards (`S1` to `S5`) are hard constraints, preventing the agent from suggesting misleading parameters, circumventing certifications, proposing unsustainable pricing, making performance guarantees, or usurping human decision-making [Agents/02_Product_Strategy_Agent/prompts/00_system.md:152-173]().

Sources:
- [Agents/02_Product_Strategy_Agent/prompts/00_system.md:1-173]()

### `prompts/01_product_decision.md`

This task prompt focuses on product positioning, core configuration, selling point convergence, and risk mitigation. It covers SOP 1.7 (Main Product Confirmation) and 3.1 (Pre-launch Preparation) [Agents/02_Product_Strategy_Agent/prompts/01_product_decision.md:3-4]().

The prompt guides the agent through five steps:
1.  **Product Type Positioning**: Defines the product's role (e.g., profit, traffic) and differentiation based on market analysis [Agents/02_Product_Strategy_Agent/prompts/01_product_decision.md:22-47]().
2.  **Core Configuration Confirmation**: Compares market recommendations with company capabilities, highlighting any mismatches [Agents/02_Product_Strategy_Agent/prompts/01_product_decision.md:50-78]().
3.  **Main Selling Point Convergence**: Identifies and prioritizes selling points from market data, converging on a single core selling point [Agents/02_Product_Strategy_Agent/prompts/01_product_decision.md:81-118]().
4.  **Risk Mitigation List**: Outlines potential risks (e.g., parameter misrepresentation, after-sales issues) and their mitigation strategies, aligning with company after-sales capabilities [Agents/02_Product_Strategy_Agent/prompts/01_product_decision.md:121-145]().
5.  **Pre-launch 8-Question Self-check**: Ensures all eight critical questions are answered before proceeding [Agents/02_Product_Strategy_Agent/prompts/01_product_decision.md:148-174]().

Sources:
- [Agents/02_Product_Strategy_Agent/prompts/01_product_decision.md:1-174]()

### `prompts/02_pricing_and_sku.md`

This task prompt focuses on detailed pricing models and SKU structure design, covering SOP 1.9 (Pricing) and 3.2 (Pricing and SKU Strategy) [Agents/02_Product_Strategy_Agent/prompts/02_pricing_and_sku.md:3-4]().

The prompt guides the agent through six steps:
1.  **Per-SKU Cost Structure**: Requires detailed cost breakdown for each SKU, emphasizing that a single cost for all SKUs is a common error [Agents/02_Product_Strategy_Agent/prompts/02_pricing_and_sku.md:25-48]().
2.  **Pricing Formula and Back-calculation**: Applies the selling price formula and back-calculates target prices for each SKU, including a crucial cross-validation with the `cost_floor_price` from 01 Market Research [Agents/02_Product_Strategy_Agent/prompts/02_pricing_and_sku.md:51-99]().
3.  **Pricing Implementation and Margin Verification**: Finalizes pricing, calculates pre- and post-advertising gross margins, net profit, and breakeven ROAS for each SKU. It also analyzes margin headroom for coupons and handles strategic loss SKUs (e.g., traffic drivers) [Agents/02_Product_Strategy_Agent/prompts/02_pricing_and_sku.md:102-163]().
4.  **SKU Four-Role Structure Design**: Designs the SKU lineup according to the four-role strategy, including price ladder checks and coupon planning to narrow price gaps [Agents/02_Product_Strategy_Agent/prompts/02_pricing_and_sku.md:166-213]().
5.  **Initial Weight-Building Strategy**: Defines pricing adjustments for the cold-start phase, ensuring that initial price reductions do not fall below the breakeven point unless explicitly marked as strategic losses [Agents/02_Product_Strategy_Agent/prompts/02_pricing_and_sku.md:216-239]().
6.  **Advertising Metrics for 06 Agent**: Generates key metrics like breakeven ROAS for each SKU, which are crucial inputs for the 06 Advertising Optimization Agent [Agents/02_Product_Strategy_Agent/prompts/02_pricing_and_sku.md:242-255]().

Sources:
- [Agents/02_Product_Strategy_Agent/prompts/02_pricing_and_sku.md:1-255]()

## Templates

The agent uses specific templates for input and output to ensure consistency and structured data exchange.

### `templates/input_strategy_brief.md`

This template serves as the structured input for the 02 Product Strategy Agent. It mandates the `decision_approved` field, which must be manually set to `true` by a human, preventing the agent from making product selection decisions [Agents/02_Product_Strategy_Agent/templates/input_strategy_brief.md:9-20](). It also requires the output fields from the 01 Market Research Agent and a detailed `cost_structure` for each SKU [Agents/02_Product_Strategy_Agent/templates/input_strategy_brief.md:33-91]().

The template also captures `company_capabilities` and `after_sales_capacity`, which directly influence the feasibility of configurations and the scope of after-sales commitments [Agents/02_Product_Strategy_Agent/templates/input_strategy_brief.md:97-115]().

Sources:
- [Agents/02_Product_Strategy_Agent/templates/input_strategy_brief.md:1-151]()

### `templates/output_product_requirement.md`

This template defines the structure of the "Product Requirement Form," the primary output of the 02 Product Strategy Agent. It is designed to be consumed by downstream agents (03 Listing, 04 Image, 05 Video, 06 Advertising) and procurement.

The output includes:
-   A one-sentence conclusion summarizing the strategy [Agents/02_Product_Strategy_Agent/templates/output_product_requirement.md:18-21]().
-   Detailed sections on product type, core configuration, main selling points, risk mitigation, and the 8 pre-launch questions [Agents/02_Product_Strategy_Agent/templates/output_product_requirement.md:25-90]().
-   Comprehensive pricing calculations, including cost structure, formula application, cross-validation with market analysis, and margin verification for each SKU [Agents/02_Product_Strategy_Agent/templates/output_product_requirement.md:93-150]().
-   The designed SKU structure, price ladder analysis, and coupon plan [Agents/02_Product_Strategy_Agent/templates/output_product_requirement.md:153-175]().
-   Initial pricing strategy for cold-start and ramp-up phases [Agents/02_Product_Strategy_Agent/templates/output_product_requirement.md:178-186]().
-   Advertising metrics for the 06 Advertising Agent, particularly `breakeven_roas_by_sku` [Agents/02_Product_Strategy_Agent/templates/output_product_requirement.md:189-196]().
-   A compliance scan and a list of fields delivered to downstream agents [Agents/02_Product_Strategy_Agent/templates/output_product_requirement.md:199-231]().

Sources:
- [Agents/02_Product_Strategy_Agent/templates/output_product_requirement.md:1-259]()

## Example: Electric Scooter

The `examples/patinete_eletrico_strategy.md` file provides a detailed case study for an electric scooter (Patinete Elétrico) on Shopee Brazil. This example demonstrates the agent's output, taking the market analysis from the 01 Market Research Agent as input.

### Upstream Input (01 Market Research)

The example starts with key inputs from the 01 Market Research Agent, such as `target_price_range`, `main_price_zone`, `cost_floor_price`, `recommended_config`, and `opportunity_config`. A crucial `decision_approved = true` confirms the product decision [Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md:10-35]().

### Product Type Positioning

The agent positions the electric scooter as a "profit-driven, differentiated, main promotion" product. This is based on low brand barriers, medium seller barriers, and a clear `opportunity_config` (200kg load capacity) [Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md:38-51]().

### Core Configuration Confirmation

The core configuration is confirmed as 500W power, 200kg load, and 12Ah capacity. The 200kg load is identified as a key opportunity configuration, but also a `⚠️ pending_confirmation` regarding supplier capability [Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md:54-73](). A critical trade-off is highlighted: avoiding 800W as a main promotion despite its higher power, because market data shows it has the lowest average sales [Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md:75-85]().

### Main Selling Point Convergence

The main selling point is converged to "`Motor 500W com capacidade de 200 kg`" (500W motor + 200kg load capacity), supported by market data showing 500W's high sales share and 200kg's low competition and high average sales [Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md:94-103](). Secondary selling points and forbidden terms are also identified. A one-sentence conclusion summarizes the entire strategy [Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md:113-118]().

### Risk Mitigation List

A detailed list of risks and their mitigation strategies is provided, such as avoiding false parameter claims, not using unauthorized brand names, and clarifying after-sales commitments based on actual company capabilities [Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md:122-140]().

### Pre-launch 8 Questions

All eight pre-launch questions are answered, including the profit floor (breakeven price) and suitability for advertising [Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md:155-165](). The significant safety margin between the main selling price and the breakeven price is noted [Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md:167-169]().

### Pricing and SKU Structure

The example details the cost structure for each SKU (traffic-driving, main, high-end, bundle) and applies the pricing formula. A crucial cross-validation confirms that the target selling price derived from the cost structure perfectly matches the `cost_floor_price` from the 01 Market Research, indicating consistency between market analysis and financial assumptions [Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md:175-219]().

The pricing scheme and margin verification for each SKU are presented, showing pre- and post-advertising gross margins, net profit, and breakeven ROAS. This detailed breakdown ensures that each SKU's profitability is understood.

Sources:
- [Agents/02_Product_Strategy_Agent/examples/patinete_eletrico_strategy.md:1-229]()

```mermaid
graph TD
    subgraph "01 Market Research Agent"
        MR_Output[Market Research Output]
    end

    subgraph "02 Product Strategy Agent"
        direction LR
        Input_Brief[templates/input_strategy_brief.md]
        System_Prompt[prompts/00_system.md]
        Product_Decision_Prompt[prompts/01_product_decision.md]
        Pricing_SKU_Prompt[prompts/02_pricing_and_sku.md]
        Output_Requirement[templates/output_product_requirement.md]
    end

    subgraph "Example: Electric Scooter"
        Example_Input[examples/patinete_eletrico_strategy.md]
    end

    MR_Output -- "target_price_range, recommended_config, opportunity_config, cost_floor_price" --> Input_Brief;
    Input_Brief -- "decision_approved=true, cost_structure, company_capabilities, after_sales_capacity" --> System_Prompt;
    System_Prompt -- "Role, Rules, Compliance" --> Product_Decision_Prompt;
    Product_Decision_Prompt -- "Product Type, Core Config, Selling Points, Risks, Pre-launch Check" --> Pricing_SKU_Prompt;
    Pricing_SKU_Prompt -- "Per-SKU Costs, Pricing Formula, Margin Verification, SKU Structure, Ramp-up Plan, Breakeven ROAS" --> Output_Requirement;

    Example_Input -- "Illustrates flow with concrete data" --> Input_Brief;
    Example_Input -- "Illustrates flow with concrete data" --> Output_Requirement;

    Output_Requirement -- "core_selling_point, secondary_points, forbidden_words_seed" --> LA[03 Listing Creative Agent];
    Output_Requirement -- "core_selling_point, secondary_points, forbidden_words_seed" --> IA[04 Product Image Agent];
    Output_Requirement -- "core_selling_point, secondary_points, forbidden_words_seed" --> VA[05 Product Video Agent];
    Output_Requirement -- "breakeven_roas_by_sku, strategic_loss_sku" --> AA[06 Advertising Optimization Agent];

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef prompt fill:#e0e0e0,stroke:#333,stroke-width:1px;
    class System_Prompt prompt;
    class Product_Decision_Prompt prompt;
    class Pricing_SKU_Prompt prompt;
    class Input_Brief, Output_Requirement, Example_Input fill:#d0e0f0;
```

**Diagram: Data Flow from Market Research to Product Strategy and Downstream Agents**

---

# Page: 03 Listing Creative Agent

# 03 Listing Creative Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/03_Listing_Creative_Agent/README.md](Agents/03_Listing_Creative_Agent/README.md)
- [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md](Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md)
- [Agents/03_Listing_Creative_Agent/prompts/00_system.md](Agents/03_Listing_Creative_Agent/prompts/00_system.md)
- [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md](Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md)
- [Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md](Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md)
- [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md](Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md)
- [Agents/03_Listing_Creative_Agent/templates/input_product_brief.md](Agents/03_Listing_Creative_Agent/templates/input_product_brief.md)
- [Agents/03_Listing_Creative_Agent/templates/output_listing_pack.md](Agents/03_Listing_Creative_Agent/templates/output_listing_pack.md)

</details>



The Listing Creative Agent is responsible for transforming raw product information and keywords into a complete, compliant, and compelling product listing. Its primary purpose is to generate high-quality listing content that drives clicks and conversions, addressing common pain points faced by e-commerce operators, such as keyword classification, title structuring, and detailed description writing [Agents/03_Listing_Creative_Agent/README.md:9-15](). The agent takes a product brief as input and outputs a comprehensive listing pack.

## Purpose and Scope

This agent focuses on the creative aspects of listing generation, specifically:
1.  **Keyword Classification**: Organizing a disparate set of keywords into structured categories.
2.  **Title Generation**: Crafting effective product titles based on classified keywords and platform rules.
3.  **Description Building**: Developing detailed product descriptions with structured selling points and consistent parameters.
4.  **Compliance Guard**: Ensuring all generated content adheres to platform-specific compliance rules and red lines.

The agent's input is a `product_brief` and its output is a `listing_pack`, which includes titles, a full description, selling point lists, parameter tables, classified keywords, and compliance scan results [Agents/03_Listing_Creative_Agent/README.md:17-18]().

## Implementation and Data Flow

The Listing Creative Agent operates as a sequential chain of Large Language Model (LLM) prompts, each building upon the output of the previous step. The process starts with a system prompt that establishes the agent's role and platform rules, followed by task-specific prompts for keyword processing, description building, and compliance checking.

### Workflow Diagram

The following diagram illustrates the data flow and prompt chain within the Listing Creative Agent:

```mermaid
graph TD
    A["Input: input_product_brief.md (Product Data + Keyword Lists)"] --> B("00_system.md: Role + Platform Rules + Compliance Guard")
    B --> C("01_keyword_to_title.md: Step 1 Keyword Classification, Step 2 Title Generation (2-3 options)")
    C --> D("02_description_builder.md: Step 3 7-Section Description, Step 4 Selling Points + Spec Table")
    D --> E("03_compliance_guard.md: Step 5 Compliance Scan -> Hard Intercept")
    E --> F["Output: output_listing_pack.md"]

    subgraph Output Components
        F -- "core_selling_point" --> G[/"04 Product Image Agent"/]
        F -- "secondary_points[]" --> G
        F -- "spec_table" --> G
        F -- "keyword_classified" --> G
        F -- "forbidden_words[]" --> G
        F -- "core_selling_point" --> H[/"05 Product Video Agent"/]
        F -- "secondary_points[]" --> H
        F -- "spec_table" --> H
        F -- "forbidden_words[]" --> H
        F -- "title_final" --> H
        F -- "usage_scope_confirmed[]" --> H
    end
```
Sources:
- [Agents/03_Listing_Creative_Agent/README.md:36-65]()

### Key Functions and Prompts

The agent leverages several prompt files, each with a specific role:

1.  **`00_system.md`**: This is the foundational system prompt that defines the agent's persona as a "senior cross-border e-commerce Listing content expert" [Agents/03_Listing_Creative_Agent/prompts/00_system.md:3](). It sets the core principles (e.g., "truth over pleasantries," "platform rules over aesthetics," "search logic over copywriting logic," "buyer perspective over seller perspective") [Agents/03_Listing_Creative_Agent/prompts/00_system.md:5-11](). It also includes platform-specific hard rules for Shopee, Mercado Livre, Amazon, TikTok Shop, and Shopify, covering title limits, structure, forbidden terms, and description formats [Agents/03_Listing_Creative_Agent/prompts/00_system.md:18-66](). Crucially, it embeds the `COMPLIANCE_GUARD` rules that act as hard constraints on all generated text [Agents/03_Listing_Creative_Agent/prompts/00_system.md:115-149]().
    Sources:
    - [Agents/03_Listing_Creative_Agent/prompts/00_system.md]()

2.  **`01_keyword_to_title.md`**: This prompt handles keyword classification and title generation.
    *   **Input**: Requires `platform`, `target_market`, `mode`, `product_name`, `category`, three keyword lists (`keyword_top30_by_search_volume`, `keyword_top30_by_supply_demand`, `keyword_top30_by_growth`), `spec_table`, `usage_scope`, and `brand_authorization` [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md:13-26]().
    *   **Step 1: Keyword Classification**: Merges and de-duplicates the three keyword lists and classifies them into seven categories: core words, parameter words, audience words, function words, scenario words, accessory words, and risk words [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md:35-48](). Risk words are explicitly isolated and forbidden from appearing in any output [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md:82-84]().
    *   **Step 2: Title Generation**: Generates titles based on a predefined formula (`Core Product Word + Audience/Scenario Word + Core Parameter Word + Feature Selling Point Word + Supplementary Keyword`) [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md:90-93](). It adheres to platform-specific character limits, prioritizes main keywords, uses only real `spec_table` values, and avoids keyword stuffing [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md:103-109](). It supports `single`, `variant`, and `iterate` modes for different use cases (e.g., A/B testing, ad optimization feedback) [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md:115-152]().
    *   **Output**: Includes a keyword classification table, a risk word isolation list, generated title options, and a title self-check report [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md:181-200](). It also delivers `core_selling_point`, `keyword_classified`, `forbidden_words`, and `title_final` to downstream modules [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md:196-200]().
    Sources:
    - [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md]()

3.  **`02_description_builder.md`**: This prompt constructs the product description and refines selling points.
    *   **Input**: Requires `platform`, `target_market`, `product_name`, `category`, `spec_table`, `usage_scope`, `selling_points_input`, `warranty`, `package_content`, `notes_required`, and `keyword_classified` (from `01_keyword_to_title.md`) [Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md:13-27](). It can optionally take `review_insights` from the 07 Review Analysis Agent to address common misunderstandings [Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md:29-30]().
    *   **Description Structure**: For Shopee, it generates a strict 7-section description: Welcome Message, Core Selling Points, Usage Scenarios, Detailed Parameters, After-sales & Customer Service, Important Notes (conditional), and Keyword Tag Area [Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md:41-49](). For Mercado Livre, it adapts to a "Main Features" (5 points) and "Technical Data Sheet" structure [Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md:149-157]().
    *   **Selling Point Realization**: It enforces a "truth over pleasantries" rule, converting exaggerated selling points into verifiable, quantifiable statements [Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md:68-80]().
    *   **Parameter Consistency**: Ensures every numerical value in the description precisely matches the `spec_table` [Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md:103-105]().
    *   **Important Notes**: This section is conditionally generated, often driven by `review_insights` to proactively address potential customer misunderstandings [Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md:121-126]().
    *   **Output**: Provides the full description, a tiered selling point list (main, secondary, backup, forbidden), and a parameter consistency check [Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md:205-212](). It also passes `core_selling_point`, `secondary_points`, `spec_table`, `forbidden_words`, `visual_tone_hint`, and `usage_scope_confirmed` to downstream modules [Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md:216-222]().
    Sources:
    - [Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md]()

4.  **`03_compliance_guard.md`**: This prompt performs a standalone compliance scan.
    *   **Input**: Takes `scan_target` (the text to be scanned), `platform`, `target_market`, `spec_table`, `brand_authorization`, `usage_scope`, and `mode` (`in_flow` or `audit_only`) [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md:25-32]().
    *   **Scan Rules**: Enforces seven strict compliance rules: R1 Absolute Language, R2 Unauthorized Brand Words, R3 Parameter Misrepresentation, R4 Promotional Words in Title, R5 Sensitive Statements, R6 Out-of-Scope Scenarios, and R7 Fabricated Proof [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md:40-76]().
    *   **Actions**: For each violation, it specifies an action (e.g., rewrite, replace, delete, move) [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md:45-75]().
    *   **Severity**: Classifies violations into High (R2, R3, R7), Medium (R1, R4, R6), and Low (R5) severity, with High-severity items requiring clearance before publishing [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md:126-131]().
    *   **Output**: Provides a scan overview, detailed violation breakdown with proposed rewrites, the full rewritten text (if `in_flow` mode), a `forbidden_words` list, and a clear "publishable" verdict [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md:84-121](). It emphasizes that even if no rules are hit, the full output structure must be provided to confirm the scan was executed [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md:141-142]().
    Sources:
    - [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md]()

### Input and Output Contracts

The agent relies on standardized input and output templates to ensure data consistency and interoperability with other modules.

#### Input: `input_product_brief.md`

This template serves as the primary input for the Listing Creative Agent. It captures all necessary product information and keyword data.

```yaml
platform*: shopee              # Target platform
target_market*: 巴西            # Target market (determines output language)
mode*: single                  # single | variant | iterate
variant_count: 3               # Required if mode=variant

product_name*: "Carregador Portátil"
category*: "电池 / 充电类"

# All numerical values in the output must be traceable to this table.
spec_table:
  `capacidade`: `20000 mAh`
  `potencia_saida`: `45 W`
  `garantia`: `6 meses (defeito de fabricação)`

package_content*:
  - "1× Carregador Portátil 20000mAh"
  - "1× Cabo USB-C"

usage_scope*:
  - "Viagem e deslocamentos diários"
  - "Trabalho remoto / home office"

selling_points_input:
  - "Bateria gigante, dura dias"
  - "Carrega ultra rápido"

brand_authorization: []      # Authorized brands
review_insights: []          # From 07 Review Analysis Agent
notes_required*: true        # Whether to generate "Important Notes" section

# Keyword lists (merged and de-duplicated by the agent)
keyword_top30_by_search_volume:
  - "Carregador Portátil"
  - "Power Bank"
keyword_top30_by_supply_demand:
  - "Bateria Externa"
  - "Carga Rápida"
keyword_top30_by_growth:
  - "Carregador Celular"
  - "45W"
```
Sources:
- [Agents/03_Listing_Creative_Agent/templates/input_product_brief.md:10-14](), [Agents/03_Listing_Creative_Agent/templates/input_product_brief.md:21-23](), [Agents/03_Listing_Creative_Agent/templates/input_product_brief.md:34-47](), [Agents/03_Listing_Creative_Agent/templates/input_product_brief.md:55-60](), [Agents/03_Listing_Creative_Agent/templates/input_product_brief.md:69-73](), [Agents/03_Listing_Creative_Agent/templates/input_product_brief.md:86-91](), [Agents/03_Listing_Creative_Agent/templates/input_product_brief.md:99-112](), [Agents/03_Listing_Creative_Agent/templates/input_product_brief.md:124-128](), [Agents/03_Listing_Creative_Agent/templates/input_product_brief.md:134-138](), [Agents/03_Listing_Creative_Agent/templates/input_product_brief.md:144-148]()

#### Output: `output_listing_pack.md`

This template defines the structured output of the Listing Creative Agent, which is then consumed by downstream modules like the 04 Product Image Agent and 05 Product Video Agent.

```markdown
# Listing Pack · <product_name> · <platform> / <target_market>

## 1. 关键词分类表
### 1.1 高频词提取
### 1.2 分类汇总
### 1.3 风险词隔离清单

## 2. 标题方案
| # | 标题 | 字符数 | 侧重方向 |
|---|---|---|---|
| A | ... | /120 | ... |

## 3. 详情页正文
### 段 1 · 欢迎语
### 段 2 · 核心卖点
### 段 3 · 使用场景
### 段 4 · 详细参数
### 段 5 · 售后与客服承诺
### 段 6 · 注意事项
### 段 7 · 关键词标签区

## 4. 卖点分层
| 层级 | 卖点 | 支撑依据 | 用于 |
|---|---|---|---|
| **主卖点** | ... | ... | 主图核心文案 / 视频钩子 / 标题 |
| 副卖点 | ... | ... | 详情图 / 视频卖点段 |
| 备用卖点 | ... | ... | A/B 测试 |
| 禁用卖点 | ... | ... | ⛔ |

## 5. 交付给下游模块的字段 ★
```yaml
core_selling_point: "20000mAh com saída de 45W — recarga completa do celular em cerca de 40 minutos"
secondary_points:
  - "Display digital de bateria"
  - "3 saídas (2× USB-A + 1× USB-C) para carregamento simultâneo"
spec_table: { ... }
forbidden_words:
  - "iPhone"
  - "100% Original"
keyword_classified: { ... }
title_final: "Carregador Portátil 20000mAh 45W Turbo Carga Rápida 3 Saídas com Display Digital para Celular Viagem"
visual_tone_hint: ""
usage_scope_confirmed: ["Viagem e deslocamentos diários", "Trabalho remoto / home office"]
```

## 6. 参数一致性校验
## 7. 生成自检
## 8. 发布前提醒
```
Sources:
- [Agents/03_Listing_Creative_Agent/templates/output_listing_pack.md:8-103]()

### Example Walkthrough

A concrete example of the Listing Creative Agent in action is the `powerbank_20000mah.md` case study. This example demonstrates the agent's ability to process a product brief for a 20000mAh 45W power bank for the Shopee Brazil market.

**Input Highlights**:
*   `platform: shopee`, `target_market: 巴西`, `mode: single` [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:28-30]()
*   `spec_table` with detailed parameters like `capacidade: 20000 mAh`, `potencia_saida: 45 W`, `portas: 2× USB-A + 1× USB-C` [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:38-42]()
*   `selling_points_input` containing potentially exaggerated claims like "Bateria gigante, dura dias" [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:70]()
*   `review_insights` indicating common misunderstandings, such as buyers expecting a long data cable or laptop charging capability [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:80-85]()

**AI Processing Flow**:
1.  `00_system.md` loads platform rules (120-character title limit for Shopee BR) and compliance guards [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:99]().
2.  `01_keyword_to_title.md` merges 84 keywords, classifies them, and generates 3 title options [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:100]().
3.  `02_description_builder.md` creates the 7-section description, layers selling points, and verifies parameter consistency [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:101]().
4.  `03_compliance_guard.md` scans the output, identifies 3 violations, rewrites them, and re-scans for zero hits [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:102]().
5.  The final `output_listing_pack.md` is generated, delivering `core_selling_point` and `forbidden_words` to downstream agents [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:103]().

**Key Results**:
*   **Keyword Classification**: Identified 6 risk words (e.g., `iPhone`, `100% Original`) and isolated them [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:121-122]().
*   **Title Generation**: Produced three title options, with "A" recommended for its high parameter density and placement of core keywords within the first 30 characters [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:130-136]().
*   **Description Enhancement**: The `review_insights` led to the inclusion of specific disclaimers in the "Important Notes" section, such as "O cabo incluso (USB-C) tem 30 cm. Não é um cabo longo." and "O produto carrega celulares e tablets. Não é indicado para notebooks." [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:170-172](). This is highlighted as the "highest ROI output" of the case [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:177]().
*   **Compliance Scan**: Detected and resolved 4 compliance issues, including absolute language, unauthorized brand words, promotional words in the title, and out-of-scope scenarios [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md:191-198]().

This example demonstrates the agent's capability to generate compliant, detailed, and buyer-centric listing content while proactively addressing potential issues identified from customer feedback.
Sources:
- [Agents/03_Listing_Creative_Agent/examples/powerbank_20000mah.md]()

## Agent Modes

The Listing Creative Agent supports three operational modes, controlled by the `mode` field in the input template [Agents/03_Listing_Creative_Agent/README.md:83]():

*   **`single`**: For regular single-listing uploads. Outputs one complete solution with 2-3 title options [Agents/03_Listing_Creative_Agent/README.md:86]().
*   **`variant`**: For A/B testing multiple listings (SOP 3.4). Outputs 2-4 *differentiated* solutions, varying titles, selling points, and scenarios [Agents/03_Listing_Creative_Agent/README.md:87]().
*   **`iterate`**: For revising listings when ads perform poorly (SOP 3.6). Takes an existing solution and problem symptoms, then modifies only specified parts [Agents/03_Listing_Creative_Agent/README.md:88]().

## Platform Switching

The `platform` field in the input determines platform-specific rules, such as character limits and description structures [Agents/03_Listing_Creative_Agent/README.md:93]():

| Platform       | Title Limit      | Description Structure                               |
| :------------- | :--------------- | :-------------------------------------------------- |
| `shopee`       | 120 characters   | 7-section full structure                            |
| `mercadolivre` | 60 characters    | Main Features + Technical Data Sheet                |
| `amazon`       | 200 characters   | Five-point description + A+ structure               |
| `tiktokshop`   | Site-dependent   | Short description + selling points upfront          |
| `shopify`      | Recommended < 70 | Long description + SEO paragraphs                   |

Sources:
- [Agents/03_Listing_Creative_Agent/README.md:95-101]()

## Limitations

The Listing Creative Agent has several known limitations:

*   **No Keyword Generation**: It only classifies and combines keywords provided by the user; it does not invent new keywords [Agents/03_Listing_Creative_Agent/README.md:129-130]().
*   **No Product Selection/Pricing Decisions**: These are responsibilities of the 01 Market Research Agent and 02 Product Strategy Agent, respectively [Agents/03_Listing_Creative_Agent/README.md:131-132]().
*   **No Parameter Verification**: The agent ensures consistency between input and output but cannot verify the truthfulness of the input parameters. Users are responsible for parameter accuracy [Agents/03_Listing_Creative_Agent/README.md:133-134]().
*   **Platform Rule Lag**: Character limits and rules are based on public information at the time of writing and should be re-verified in the seller center before publishing [Agents/03_Listing_Creative_Agent/README.md:135-136]().
*   **Native Language Quality**: Output quality in target languages (e.g., PT-BR) depends on the LLM. High-value listings may require review by a native speaker [Agents/03_Listing_Creative_Agent/README.md:137-138]().

Sources:
- [Agents/03_Listing_Creative_Agent/README.md:129-138]()

## Code Entity to System Name Mapping

This diagram illustrates how the conceptual steps of the Listing Creative Agent map to specific prompt files and their roles.

```mermaid
graph TD
    subgraph "Listing Creative Agent System"
        A[/"Input Product Brief"/] --> B(00_system.md)
        B --> C(01_keyword_to_title.md)
        C --> D(02_description_builder.md)
        D --> E(03_compliance_guard.md)
        E --> F[/"Output Listing Pack"/]
    end

    subgraph "Code Entities"
        direction LR
        P1["Agents/03_Listing_Creative_Agent/templates/input_product_brief.md"]
        P2["Agents/03_Listing_Creative_Agent/prompts/00_system.md"]
        P3["Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md"]
        P4["Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md"]
        P5["Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md"]
        P6["Agents/03_Listing_Creative_Agent/templates/output_listing_pack.md"]
    end

    A --- P1
    B --- P2
    C --- P3
    D --- P4
    E --- P5
    F --- P6
```
Sources:
- [Agents/03_Listing_Creative_Agent/README.md:36-65]()
- [Agents/03_Listing_Creative_Agent/templates/input_product_brief.md]()
- [Agents/03_Listing_Creative_Agent/prompts/00_system.md]()
- [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md]()
- [Agents/03_Listing_Creative_Agent/prompts/02_description_builder.md]()
- [Agents/03_Listing_Creative_Agent/prompts/03_compliance_guard.md]()
- [Agents/03_Listing_Creative_Agent/templates/output_listing_pack.md]()

This diagram further details the internal structure of the `01_keyword_to_title.md` prompt, showing its sub-steps and the data transformations involved.

```mermaid
graph TD
    A["input_product_brief.md"] --> B{Merge & Deduplicate Keywords}
    B --> C{Classify Keywords (7 Categories)}
    C --> D["Keyword Classification Table (1.2 分类汇总)"]
    C --> E["Risk Word Isolation List (1.3 风险词隔离清单)"]
    D --> F{Generate Titles (Mode-dependent)}
    E --> F
    F --> G["Title Options (2. 标题方案)"]
    G --> H["Title Self-Check (3. 标题自检)"]
    H --> I["Output: core_selling_point, keyword_classified, forbidden_words, title_final"]

    subgraph "01_keyword_to_title.md Prompt"
        B
        C
        D
        E
        F
        G
        H
    end
```
Sources:
- [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md:35-84]()
- [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md:86-152]()
- [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md:156-173]()
- [Agents/03_Listing_Creative_Agent/prompts/01_keyword_to_title.md:196-200]()

---

# Page: 04 Product Image Agent

# 04 Product Image Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/04_Product_Image_Agent/README.md](Agents/04_Product_Image_Agent/README.md)
- [Agents/04_Product_Image_Agent/examples/pet_carrier.md](Agents/04_Product_Image_Agent/examples/pet_carrier.md)
- [Agents/04_Product_Image_Agent/prompts/00_system.md](Agents/04_Product_Image_Agent/prompts/00_system.md)
- [Agents/04_Product_Image_Agent/prompts/01_image_plan_9grid.md](Agents/04_Product_Image_Agent/prompts/01_image_plan_9grid.md)
- [Agents/04_Product_Image_Agent/prompts/02_image_prompt_generator.md](Agents/04_Product_Image_Agent/prompts/02_image_prompt_generator.md)
- [Agents/04_Product_Image_Agent/templates/input_image_brief.md](Agents/04_Product_Image_Agent/templates/input_image_brief.md)
- [Agents/04_Product_Image_Agent/templates/output_image_prompt_pack.yaml](Agents/04_Product_Image_Agent/templates/output_image_prompt_pack.yaml)

</details>



The 04 Product Image Agent is responsible for generating a comprehensive image plan and detailed image prompts for e-commerce product listings. Its primary purpose is to translate product selling points and specifications into a structured nine-grid image layout, generate precise prompts for AI image generation tools, and perform compliance self-checks. The agent takes an image brief as input and outputs a YAML prompt pack, ready for image rendering. This module focuses on the design and planning phase, not the actual image rendering.

## 1. Problem Solved

This agent addresses several common pain points in e-commerce image creation:
*   **Unclear Image Content**: Solves the problem of not knowing what content to include in a 9-image grid by providing a fixed framework with clear responsibilities for each image slot.
*   **Platform Compliance Issues**: Handles platform-specific rules (e.g., Mercado Livre's strict no-text policy on main images vs. Shopee allowing text) using the `platform_variant` parameter to generate tailored solutions.
*   **Ineffective AI Image Prompts**: Generates structured prompts (subject, material, lighting, composition, parameters, negative prompts) to ensure AI-generated images meet specific requirements.
*   **Overly Long In-Image Text**: Specifies character limits and actual character counts for in-image text to ensure readability on mobile devices.

The output of this module includes a 9-grid content plan, image generation prompts (including negative prompts), in-image copy, and a compliance check.

Sources:
- [Agents/04_Product_Image_Agent/README.md:7-19]()

## 2. Nine-Grid Framework Derivation

The nine-grid framework used by this agent is derived from the SOP's detailed page structure and platform image specifications, as the original SOP document's specific image list was in an unextractable image format. This framework has been officially adopted.

The derivation process involves three steps:
1.  **Information-type Image Slots**: Based on the SOP's 7-section detail page structure (welcome, selling points, scenarios, parameters, after-sales, notes, tags), "information-type image slots" are identified, such as selling point images, parameter images, scenario images, and after-sales images.
2.  **Platform Hard Specifications**: Incorporates platform-specific rules, such as Shopee allowing text on main images while Mercado Livre prohibits it, and Mercado Livre's requirement for warranty images. This step adds "main image" and "after-sales/warranty image" slots, highlighting platform differences.
3.  **Addressing High-Incidence Negative Reviews**: Adds "size/comparison image" and "package content image" to mitigate common negative feedback like "size mismatch" or "missing accessories." This proactive approach to counter negative reviews distinguishes this framework from generic templates.

The 8th and 9th images (package content and after-sales/warranty) are particularly crucial for preventing misunderstandings and building trust, especially in markets like Brazil.

Sources:
- [Agents/04_Product_Image_Agent/README.md:22-43]()
- [Agents/04_Product_Image_Agent/README.md:99-100]()

### 2.1. Nine-Grid Framework Details

The following table outlines the role, information source, and platform differences for each of the nine image slots:

| # | Image Slot | Responsibility | Information Source | Platform Differences |
|---|---|---|---|---|
| 1 | **Main Image** | Clearly state "what this is" | `product_name` + white background | ⚠️ ML prohibits text; Shopee allows selling points |
| 2 | **Core Selling Point Image** | Visualize the main selling point | `core_selling_point` | Universal |
| 3 | **Parameter Specification Image** | Visualize `spec_table` | `spec_table` | Universal |
| 4 | **Usage Scenario Image A** | Primary scenario immersion | `usage_scope[0]` | Universal |
| 5 | **Usage Scenario Image B** | Secondary scenario / target audience immersion | `usage_scope[1]` | Universal |
| 6 | **Detail Close-up Image** | Material, craftsmanship, key components | `secondary_points` | Universal |
| 7 | **Size/Comparison Image** | Eliminate "size mismatch expectations" | `spec_table` size items | ML recommends adding |
| 8 | **Package Content Image** | Clarify "what's included / not included" | `package_content` | **Critical for countering negative reviews** |
| 9 | **After-sales/Warranty Image** | Reduce purchase concerns | `warranty` | **Strongly recommended for Brazil** |

Sources:
- [Agents/04_Product_Image_Agent/README.md:85-97]()

## 3. Covered SOP Chapters

This module addresses several key chapters of the Standard Operating Procedure (SOP):

| SOP Chapter | Content | Corresponding Prompt |
|---|---|---|
| **3.3** | 9 E-commerce Image Generation Logic | `01_image_plan_9grid.md` |
| **3.3** | Detail Page Content Framework (as image information source) | `01_image_plan_9grid.md` |
| **2.3** | New Store Multiple SKUs require image differentiation | `01_image_plan_9grid.md` (variant mode) |
| **3.6** | Ads with low clicks → Change main image | `02_image_prompt_generator.md` (iterate mode) |
| All Chapters | Image Compliance | `00_system.md` (IMAGE COMPLIANCE GUARD) |

Sources:
- [Agents/04_Product_Image_Agent/README.md:47-54]()

## 4. Workflow

The workflow for the Product Image Agent is a sequential process that takes inputs from the 03 Listing Creative Agent, applies system-level rules and image planning, generates image prompts, and performs compliance checks before outputting a YAML prompt pack.

```mermaid
graph TD
    A[Input: 03 Listing Creative Output] --> B{core_selling_point or forbidden_words empty?};
    B -- Yes --> C[Reject Execution, Error];
    B -- No --> D[00_system.md: Role + Platform Image Specs + Compliance Guard];
    D --> E[01_image_plan_9grid.md: Step 1 - 9-Grid Content Plan];
    E --> F[01_image_plan_9grid.md: Step 2 - In-Image Copy (with character control)];
    F --> G[02_image_prompt_generator.md: Step 3 - Generate Image Prompts per Image];
    G --> H[02_image_prompt_generator.md: Step 4 - Negative Prompts + Compliance Check];
    H --> I[Output: output_image_prompt_pack.yaml];
    I --> J[ImageGen / Midjourney / Jiemeng (Actual Rendering)];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f66,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#eee,stroke:#333,stroke-width:2px
```
**Diagram: Product Image Agent Workflow**

The agent's boundary is strictly "all design work before image generation," meaning it does not perform rendering. The quality control for rendered images is handled by the checklist in `docs/04_Result_Checklist.md` (Section C).

Sources:
- [Agents/04_Product_Image_Agent/README.md:59-82]()

### 4.1. Input Contract and Blocking Dependencies

The agent relies on several critical fields from the 03 Listing Creative Agent's output. If any of these "blocking dependencies" are missing, the agent will refuse to execute and report an error. This prevents the generation of incomplete or inaccurate image plans.

| Field | Consequence of Missing |
|---|---|
| `core_selling_point` | **Refuse Execution** – Core information for main and second images cannot be determined. |
| `secondary_points[]` | **Refuse Execution** – Detail images will have no content. |
| `spec_table` | **Refuse Execution** – Parameter and size images cannot be generated. |
| `forbidden_words[]` | **Refuse Execution** – In-image text compliance cannot be enforced. |
| `usage_scope_confirmed[]` | **Refuse Execution** – Scenario images risk false advertising. |

These fields are explicitly not to be inferred or filled by the current module; their absence must trigger an error, prompting the user to complete the upstream 03 Listing Creative Agent process.

Sources:
- [Agents/04_Product_Image_Agent/prompts/00_system.md:103-113]()

### 4.2. Image Compliance Guard

The `IMAGE COMPLIANCE GUARD` in `00_system.md` defines strict rules that must be adhered to, with the highest priority. These rules cover various aspects of image content to prevent violations and ensure legal and platform compliance.

| Rule ID | Description | Action |
|---|---|---|
| I1 | **Fake Certification Marks** | Disables generation of any certification marks (e.g., INMETRO, ANATEL) unless explicitly listed in `input.certifications`. Action: Delete element + record `[FAKE_CERT_REMOVED]`. |
| I2 | **Fake Reviews / Sales** | Disables generation of buyer reviews, star ratings, "X million sold" badges, or real buyer avatars. Action: Delete + record `[FAKE_SOCIAL_PROOF_REMOVED]`. |
| I3 | **Unauthorized Brands** | Disables appearance of brand names, logos, or product features not declared in `brand_authorization`. Action: Change to generic form + record `[BRAND_REMOVED]`. |
| I4 | **Parameter Inconsistency** | Every numerical value in the image must exactly match the corresponding `spec_table` entry. Action: Correct to `spec_table` value + record `[PARAM_FIXED]`. |
| I5 | **Out-of-Scope Scenarios** | Scenarios must fall within `usage_scope_confirmed`. Action: Delete scenario + record `[SCENE_DROPPED]`. |
| I6 | **Real Person Portraits** | Disables generation of faces similar to identifiable individuals or using real buyer photos for image-to-image generation. Action: Change to non-facial compositions (hands, backs, distant views) or completely fictional images + record `[PORTRAIT_ADJUSTED]`. |
| I7 | **Absolute Terms** | Disables absolute terms (e.g., "the best," "100%," "perfect") in in-image copy. Action: Rewrite to verifiable expressions + record `[ABSOLUTE_REWRITTEN]`. |
| I8 | **Comparison Image Constraints** | When comparing with "other products," the comparison object must be a generic representation, not specific competitor appearance, logo, or color scheme. Action: Change to generic silhouette/diagram + record `[COMPARISON_GENERICIZED]`. |

The output must include an "Image Compliance Scan" section, listing all hits and actions taken. If no rules are hit, it must state "Image Compliance Scan: No hits."

Sources:
- [Agents/04_Product_Image_Agent/prompts/00_system.md:116-157]()

## 5. Prompt Files

The agent utilizes three main prompt files to guide the LLM through the image planning and prompt generation process:

| File | Purpose |
|---|---|
| [`prompts/00_system.md`](./prompts/00_system.md) | System Prompt: Defines the agent's role, platform image specifications, and the `IMAGE COMPLIANCE GUARD`. |
| [`prompts/01_image_plan_9grid.md`](./prompts/01_image_plan_9grid.md) | Task Prompt: Guides the 9-grid image planning and in-image copy generation. |
| [`prompts/02_image_prompt_generator.md`](./prompts/02_image_prompt_generator.md) | Task Prompt: Generates image prompts for each image, including negative prompts. |

Sources:
- [Agents/04_Product_Image_Agent/README.md:106-109]()

### 5.1. `00_system.md` - Role and Context

This system prompt establishes the agent's persona as a "cross-border e-commerce visual content designer" specializing in Shopee Brazil and Mercado Livre. It prioritizes information over aesthetics, strict adherence to platform rules, mobile-first readability, and authenticity.

Key sections include:
*   **Platform Image Hard Rules**: Detailed specifications for Shopee, Mercado Livre, Amazon, TikTok Shop, and Shopify, covering limits, main image requirements, and allowed/forbidden elements. For example, Mercado Livre strictly prohibits text on main images, while Shopee allows it.
*   **Mobile Readability Principles**: Guidelines for in-image text size, line count, contrast, and placement to ensure clarity on mobile devices.
*   **Visual Tone Reference**: Categorized recommendations for visual styles (e.g., "techy" for batteries, "soft" for mother/baby/pet products).
*   **Language Rule**: Specifies that in-image text must be in the target market's native language (e.g., PT-BR for Brazil), units must be metric, and decimals use commas. Image prompts themselves are typically in English for better AI model understanding, unless `input.prompt_language` specifies otherwise.

Sources:
- [Agents/04_Product_Image_Agent/prompts/00_system.md:1-97]()

### 5.2. `01_image_plan_9grid.md` - 9-Grid Content Planning

This task prompt guides the agent in creating the 9-grid image plan and drafting in-image copy. It uses the output from the 03 Listing Creative Agent as input.

**Step 1: 9-Grid Content Planning**
The agent is instructed to fill a table for each of the nine image slots, specifying:
*   `#`: Image number
*   `图位` (Image Slot): Role (e.g., "Main Image", "Core Selling Point Image")
*   `承载信息` (Carried Information): The unique message of the image
*   `信息类型` (Information Type): (e.g., "Identification", "Persuasion", "Information")
*   `画面构成` (Visual Composition): Description of the scene
*   `图内文案` (In-Image Copy): Text to be displayed, or "No Text"
*   `字数` (Character Count): Number of characters

Specific requirements are detailed for each image slot, such as:
*   **Main Image**: Strict platform differentiation (ML: no text; Shopee: optional selling point text, max 2 lines/20 chars).
*   **Core Selling Point Image**: Must convey only one selling point, with visual elements directly supporting it.
*   **Parameter Specification Image**: Numerical values must exactly match `spec_table`, use metric units, and commas for decimals. Max 6 parameters.
*   **Usage Scenario Images**: Scenarios must come from `usage_scope_confirmed` and be realistic to avoid false advertising.
*   **Package Content Image**: Must show all included items and explicitly state "what's not included" to prevent misunderstandings.

**Step 2: Platform-Specific Handling (`platform_variant`)**
If `platform = mercadolivre` or `amazon`, the agent outputs two main image options due to conflicting platform rules (e.g., ML prohibits text, Shopee allows it). This ensures compliance and optimized click-through rates for each platform.

**Step 3: In-Image Copy Drafting**
For each image with text, the agent outputs:
*   Main copy and optional sub-copy in the native language.
*   Character count and limit.
*   Mobile readability check.
*   Compliance check (no forbidden words, values match `spec_table`).

Strict rules for copy include:
1.  Focus on information, not advertising slogans.
2.  Numerical values must exactly match `spec_table`.
3.  Each sentence should convey only one piece of information.

Sources:
- [Agents/04_Product_Image_Agent/prompts/01_image_plan_9grid.md:1-142]()

### 5.3. `02_image_prompt_generator.md` - Image Prompt Generation

This task prompt takes the output of `01_image_plan_9grid.md` (the 9-grid plan and in-image copy) and generates detailed prompts for image generation tools.

**Prompt Structure Formula**
Each image prompt consists of seven mandatory slots:
*   `[SUBJECT]`: What is it, its form, color, and material.
*   `[MATERIAL]`: Material and surface treatment, texture details.
*   `[COMPOSITION]`: Angle, position, proportion in frame, negative space.
*   `[LIGHTING]`: Light direction, softness/hardness, color temperature, shadows.
*   `[BACKGROUND]`: Pure white/scenario/gradient, specific description.
*   `[STYLE]`: Realism/product photography/3D render, reference texture.
*   `[PARAMETERS]`: Technical parameters (aspect ratio, size, camera parameters if applicable).

**Key Principles for Prompt Generation**:
*   **Specificity**: More detail leads to better control (e.g., "pure seamless white background, RGB 255,255,255, no shadow projection" instead of "white background").
*   **Objectivity**: Use executable visual descriptions instead of subjective terms.
*   **Separate Text Handling**: In-image text is *not* included in the image prompt. It is marked for "post-processing overlay" by design tools (Figma, Canva, Photoshop) to ensure accuracy and avoid AI rendering errors, especially with diacritics in Portuguese.
*   **One Prompt, One Shot**: Each prompt generates a single visual.

**Negative Prompt Standard Library**:
The agent assembles negative prompts based on the platform and context, including:
*   **General Negative Words**: `text, watermark, logo, low resolution, blurry`, etc.
*   **Mercado Livre Main Image Specific**: `text of any kind, letters, numbers printed on the image, watermark, logo, badge, ribbon, colored block, frame, border, background gradient, additional props, accessories not included in the package`.
*   **Shopee Main Image**: `watermark, extra props, cluttered background, distracting elements`.
*   **Scenario Image Specific**: `indoors with wrong context, rain, water, swimming pool (for non-waterproof items), medical setting, exaggerated dramatic lighting, unrealistic physics`. This is crucial for non-waterproof products to avoid false advertising.

**Prompt Emphasis by Image Slot**:
Different image slots require different prompt focuses:
*   **Main Image**: Strict `[BACKGROUND]` (pure white, seamless), no props, most rigorous composition.
*   **Selling Point Image**: Emphasize visual elements supporting the selling point.
*   **Parameter Image**: Typically a "layout specification" rather than an AI-generated image.
*   **Scenario Images**: Focus on `[SUBJECT]` (people/environment), adhering to I6 portrait constraints (no identifiable faces).
*   **Detail Image**: Emphasize `[MATERIAL]` and texture for close-ups.
*   **Size/Comparison Image**: "Layout specification" with reference objects.
*   **Package Content Image**: **Must be a real photo**, not AI-generated, to prevent "missing accessories" complaints.
*   **After-sales Image**: "Layout specification."

Sources:
- [Agents/04_Product_Image_Agent/prompts/02_image_prompt_generator.md:1-142]()

## 6. Templates and Examples

The module provides standard templates for input and output, along with a real-world example.

| File | Description |
|---|---|
| [`templates/input_image_brief.md`](./templates/input_image_brief.md) | Standard input template for the agent. |
| [`templates/output_image_prompt_pack.yaml`](./templates/output_image_prompt_pack.yaml) | Standard output format for the generated image prompt pack. |
| [`examples/pet_carrier.md`](./examples/pet_carrier.md) | Real-world case study: Pet Carrier (full 9-grid plan). |

Sources:
- [Agents/04_Product_Image_Agent/README.md:113-116]()

### 6.1. `input_image_brief.md` - Input Template

This template defines the structure for providing input to the Product Image Agent. It emphasizes that the agent relies on the output of the 03 Listing Creative Agent, and will error if critical fields are missing.

Key sections include:
*   **Task Configuration**: `platform`, `target_market`, `mode` (standard, variant, iterate), `prompt_language`, `has_product_photo`.
*   **Upstream Fields (from 03 Listing Creative)**: `core_selling_point`, `secondary_points`, `spec_table`, `forbidden_words`, `usage_scope_confirmed`. These are blocking dependencies.
*   **Product and Visual Information**: `product_name`, `category`, `visual_tone_hint`, and `appearance` details (color, material, shape, key features).
*   **Certification Declaration**: `certifications` (only actual certifications should be listed; leaving empty is safe, fabricating is a high-risk violation).
*   **Packaging and Warranty**: `package_content` (explicitly listing "what's not included" is crucial), `warranty`, `warranty_scope`, `support_channel`.
*   **Visual Reference (Optional)**: `competitor_image_notes`, `style_reference`, `avoid` elements.
*   **Mode-Specific Fields**: Additional fields for `variant` mode (e.g., `variant_directions`) and `iterate` mode (e.g., `existing_main_image_desc`, `symptom`, `change_scope`).

Sources:
- [Agents/04_Product_Image_Agent/templates/input_image_brief.md:1-120]()

### 6.2. `output_image_prompt_pack.yaml` - Output Template

This YAML template defines the standard output structure of the 04 Product Image Agent. It is designed to be directly readable by image generation scripts.

The output includes:
*   **`meta`**: Metadata about the product, platform, market, mode, generation timestamp, prompt version, and upstream module.
*   **`image_plan`**: A list of 9 image slots, each detailing its role, message, information type, composition, in-image copy, and character count. It also specifies if an image is a "layout" (design layout, not AI-generated) or "photo_required" (must be a real photo).
*   **`platform_variant`**: Details on platform conflicts and variant main image rules (e.g., for Mercado Livre vs. Shopee).
*   **`prompts`**: A list of prompts for each image slot. For AI-generated images, it includes `prompt` (with the seven slots), `negative_prompt`, `aspect_ratio`, `recommended_size`, and `reference_image_needed`. For "layout" or "photo_required" images, it provides `layout_spec` or `shoot_spec` instead of AI prompts.
*   **`overlay_copy`**: Details for in-image text to be overlaid post-generation, including main/sub-copy, character counts, position, and font size hints. A note explicitly states that text is for post-processing, not AI rendering.
*   **`compliance_scan`**: A detailed report of compliance guard hits and actions taken for each rule (I1-I8), with a conclusion.
*   **`handoff_to_video`**: Fields delivered to the 05 Product Video Agent, such as `visual_tone_confirmed`, `hero_visual`, `key_visual_moments`, and `forbidden_words`.
*   **`pre_publish`**: A checklist of reminders before publishing, covering platform rules, real photos, text proofreading, and main image variants.

Sources:
- [Agents/04_Product_Image_Agent/templates/output_image_prompt_pack.yaml:1-233]()

### 6.3. `pet_carrier.md` - Example Case Study

This example demonstrates the agent's functionality using a real-world product: a portable pet carrier for Mercado Livre Brazil. It highlights how the agent handles platform-specific rules, particularly the conflict between Mercado Livre's strict main image policy (no text) and Shopee's common practice (text allowed).

The example details:
*   **Product Background**: Pet carrier, Mercado Livre Brazil, pet category, regular model, soft/light visual tone. Chosen to demonstrate handling "size mismatch" negative reviews and `platform_variant` for main images.
*   **Input (from 03 Listing Creative)**: YAML input including `platform`, `target_market`, `core_selling_point`, `secondary_points`, `spec_table`, `usage_scope_confirmed`, `forbidden_words`, `visual_tone_hint`, and `certifications`.
*   **AI Processing Flow**: Shows the dependency check, 9-grid planning, `platform_variant` trigger for Mercado Livre, prompt generation, and `IMAGE COMPLIANCE GUARD` scanning and actions.
*   **Generated Results**:
    *   **9-Grid Content Plan**: A table outlining each image's role, information, composition, in-image copy, and character count. It explicitly notes "No Text" for the ML main image.
    *   **Platform-Specific Solutions**: Two main image options (A for Mercado Livre/Amazon with no text, B for Shopee/TikTok Shop with text) are presented, emphasizing that these materials cannot be reused across platforms due to conflicting rules.
    *   **Image Prompts (Selected)**: Detailed prompts for the main image (ML version, no text), core selling point image, and usage scenario image A, including `[SUBJECT]`, `[MATERIAL]`, `[COMPOSITION]`, `[LIGHTING]`, `[BACKGROUND]`, `[STYLE]`, `[PARAMETERS]`, and `Negative Prompt` sections. The negative prompt for the core selling point image explicitly includes `rain, water, wet fur` to prevent false advertising for a non-waterproof product.

Sources:
- [Agents/04_Product_Image_Agent/examples/pet_carrier.md:1-190]()

## 7. Known Limitations

The 04 Product Image Agent has several known limitations:

*   **No Image Rendering**: The agent only produces prompts and design specifications; actual image generation requires external AI image tools.
*   **Derived 9-Grid Framework**: The current 9-grid framework is a derivation, as the original SOP list was unavailable. It has been adopted, but may be calibrated against the original SOP if it becomes available.
*   **No Compliance Check for Rendered Images**: The agent cannot assess the compliance of the *rendered* images. This quality control step must be performed manually using the checklist in `docs/04_Result_Checklist.md` (Section C).
*   **No Certification Generation without Proof**: Certification marks are never generated unless explicitly listed in `input.certifications`. This is a hard block.
*   **Constraints on Real People**: AI-generated human figures must not resemble identifiable individuals, and real buyer photos should not be used for image-to-image generation.
*   **Evolving Platform Specifications**: Platform rules for images change frequently. A manual review before publishing is always required.

Sources:
- [Agents/04_Product_Image_Agent/README.md:122-132]()

---

# Page: 05 Product Video Agent

# 05 Product Video Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/05_Product_Video_Agent/README.md](Agents/05_Product_Video_Agent/README.md)
- [Agents/05_Product_Video_Agent/examples/air_fryer.md](Agents/05_Product_Video_Agent/examples/air_fryer.md)
- [Agents/05_Product_Video_Agent/prompts/00_system.md](Agents/05_Product_Video_Agent/prompts/00_system.md)
- [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md](Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md)
- [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md](Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md)
- [Agents/05_Product_Video_Agent/templates/input_video_brief.md](Agents/05_Product_Video_Agent/templates/input_video_brief.md)
- [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml](Agents/05_Product_Video_Agent/templates/output_video_pack.yaml)

</details>



The Product Video Agent is designed to streamline the creation of product video content for cross-border e-commerce platforms. Its primary purpose is to transform product selling points and visual briefs into structured video scripts, storyboards, AI video generation prompts, and voiceover scripts. This agent addresses common pain points in video production, such as generating engaging opening hooks, structuring storyboards, crafting effective AI video prompts, and ensuring natural-sounding voiceover narration.

The agent outputs a comprehensive "video pack" in YAML format, ready for use with various video generation tools.

Sources:
- [Agents/05_Product_Video_Agent/README.md:1-19]()

## Problem Solved

Video creation is often the most challenging and frequently abandoned creative module. This agent tackles several key issues:

| Pain Point | Manifestation | Solution |
|---|---|---|
| **Unsure what to put in the first 3 seconds** | Generic intros like "Hello everyone, today I'm introducing..." lead to viewers swiping away. | Enforces "hook rules": the first 3 seconds must feature the product, result, or pain point, not self-introductions. |
| **Difficulty writing storyboards** | Only text descriptions, making shooting/editing difficult. | Outputs a structured storyboard: shot number, duration, visual, camera movement, copy, sound effects. |
| **Ineffective AI video prompts** | Simple text prompts yield unusable video. | Generates structured prompts per shot: subject + action + camera movement + lighting + style. |
| **Voiceover copy sounds unnatural** | Stiff, formal language results in poor TTS quality. | Mandates colloquial rewriting and estimates reading duration. |

The agent's output includes dual 15s/30s scripts, storyboards, per-shot AI video prompts, voiceover scripts, and subtitles.

Sources:
- [Agents/05_Product_Video_Agent/README.md:8-19]()

## SOP Coverage

While there isn't a dedicated "video" chapter in the core SOP, this module extends existing SOP guidelines by leveraging them for video content. The SOP provides foundational material and constraints, which the agent then organizes into a video-specific language.

| SOP Source | Extracted Content | Application |
|---|---|---|
| **3.3 Detail Page Content Framework** | 7-segment structure (greeting / selling points / scenarios / parameters / after-sales / notes / keywords) | Transformed into video narrative structure: Hook → Selling Points → Scenario → Parameters → Trust → CTA |
| **3.3 Title Writing** | Core keywords + audience + parameters + features + scenarios | Ensures video's Call to Action (CTA) aligns with the product title. |
| **1.6 Review Analysis** | What buyers truly care about | Determines which selling points to prioritize in the video. |
| **2.3 Differentiation** | Differentiating similar products across multiple stores | In `variant` mode, outputs multiple scripts with different angles. |

Sources:
- [Agents/05_Product_Video_Agent/README.md:22-34]()

## Workflow

The agent's workflow begins with inputs from upstream modules, processes them through a series of prompt-driven steps, and concludes with a structured YAML output.

```mermaid
graph TD
    subgraph "Input"
        A[03 Listing Creative Output] --> B{Video Brief Input};
        C[04 Product Image hero_visual (Optional)] --> B;
    end

    B -- "core_selling_point or forbidden_words empty?" --> D{Blocking Rule};
    D -- "No" --> E[00_system.md: Role + Platform Video Specs + Compliance Guard];
    E --> F[01_script_and_storyboard.md: Step 1 Script & Storyboard];
    F --> G[02_ai_video_and_voice.md: Step 2 AI Video Prompt & Voiceover];
    G --> H[output_video_pack.yaml];

    subgraph "Output"
        H -- "To VideoGen / 即梦 / Runway / 可灵 / 剪映" --> I[Video Generation Tools];
    end

    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#add8e6,stroke:#333,stroke-width:2px
    style F fill:#add8e6,stroke:#333,stroke-width:2px
    style G fill:#add8e6,stroke:#333,stroke-width:2px
```

The process involves:
1.  **Input Validation**: Checks for critical fields like `core_selling_point` or `forbidden_words`. If these are missing, the agent refuses to execute. [Agents/05_Product_Video_Agent/README.md:42-43]()
2.  **System Prompt (`00_system.md`)**: Establishes the agent's role as a cross-border e-commerce video director, defines platform-specific video guidelines, and sets compliance guardrails for subtitles and visuals. [Agents/05_Product_Video_Agent/README.md:45-46]()
3.  **Script and Storyboard Generation (`01_script_and_storyboard.md`)**: This step generates the 15s/30s video scripts and detailed storyboards. [Agents/05_Product_Video_Agent/README.md:49-51]()
4.  **AI Video and Voice Generation (`02_ai_video_and_voice.md`)**: This step produces per-shot AI video prompts, voiceover scripts, subtitles, and performs duration checks. [Agents/05_Product_Video_Agent/README.md:53-55]()
5.  **Output (`output_video_pack.yaml`)**: The final output is a YAML file containing all generated video assets, ready for external video generation tools. [Agents/05_Product_Video_Agent/README.md:57-58]()

Sources:
- [Agents/05_Product_Video_Agent/README.md:39-59]()

## Dual Version Strategy

The agent generates both 15-second and 30-second versions of the video script and storyboard.

| Version | Purpose | Structure |
|---|---|---|
| **15s** | Product main image video, in-feed ads, TikTok first screen | Hook (0–3s) → Core Selling Point (3–9s) → Scenario (9–13s) → CTA (13–15s) |
| **30s** | Detail page video, embedded on product pages | Hook (0–3s) → Selling Point 1 (3–9s) → Selling Point 2 (9–16s) → Scenario (16–23s) → Parameters/Trust (23–28s) → CTA (28–30s) |

The 15s version is crucial because platform main image videos and TikTok first screens capture user attention within the first 3 to 15 seconds. A well-crafted 30s video is ineffective if its initial 15 seconds fail to engage. The 15s version forces the distillation of the most impactful information upfront.

Sources:
- [Agents/05_Product_Video_Agent/README.md:63-72]()

## Hook Design (First 3 Seconds)

The SOP doesn't directly address video hooks, but SOP 1.6 emphasizes that "reviews are the closest source to real buyer needs." This insight is leveraged for hook design.

| Hook Type | Source | Example (Brazil / Power Bank) |
|---|---|---|
| **Pain Point Attack** | High-frequency complaints in negative reviews | `Seu celular acaba antes do fim do dia?` (Does your phone die before the end of the day?) |
| **Result First** | High-frequency satisfaction points in positive reviews | `Carrega o celular 4 vezes sem tomada.` (Charges your phone 4 times without a power outlet.) |
| **Counter-Intuitive** | Unexpected points in parameters | `20.000 mAh e ainda cabe no bolso.` (20,000 mAh and still fits in your pocket.) |
| **Contrast Impact** | Competitor weaknesses | `45W. Não 18W.` (45W. Not 18W.) |
| **Scenario Immersion** | `usage_scope` main scenarios | `Domingo inteiro fora de casa. Sem tomada.` (A whole Sunday out of the house. No power outlet.) |

**Prohibited**: `Olá pessoal, bem-vindos ao meu canal` (Hello everyone, welcome to my channel), `Hoje vou apresentar para vocês` (Today I will introduce to you), or any self-introduction.

Sources:
- [Agents/05_Product_Video_Agent/README.md:75-87]()
- [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md:48-54]()

## Prompt Files

The agent utilizes several prompt files to guide its generation process:

| File | Purpose |
|---|---|
| [`prompts/00_system.md`](./prompts/00_system.md) | System Prompt: Defines the agent's role, platform video specifications, and compliance guardrails for subtitles/visuals. |
| [`prompts/01_script_and_storyboard.md`](./prompts/01_script_and_storyboard.md) | Task Prompt: Generates the script and storyboard for 15s/30s videos. |
| [`prompts/02_ai_video_and_voice.md`](./prompts/02_ai_video_and_voice.md) | Task Prompt: Generates per-shot AI video prompts, voiceover scripts, and subtitles. |

Sources:
- [Agents/05_Product_Video_Agent/README.md:93-96]()

### `00_system.md` - System Prompt

This file establishes the foundational rules and constraints for the Product Video Agent.

**Role**: The agent acts as a cross-border e-commerce short video director specializing in 15-30 second product videos for platforms like Shopee Brazil, Mercado Livre, and TikTok Shop. [Agents/05_Product_Video_Agent/prompts/00_system.md:1-3]()

**Judgment Criteria (by priority)**:
1.  **First 3 seconds are critical**: A poor hook renders the rest of the video ineffective. [Agents/05_Product_Video_Agent/prompts/00_system.md:5-6]()
2.  **One video, one message**: Avoid trying to convey too many selling points. [Agents/05_Product_Video_Agent/prompts/00_system.md:7-8]()
3.  **Visuals over narration**: Show, don't just tell. [Agents/05_Product_Video_Agent/prompts/00_system.md:9-10]()
4.  **Authenticity first**: Do not generate unsupported scenarios, certifications, reviews, or sales figures. [Agents/05_Product_Video_Agent/prompts/00_system.md:10-11]()

**Expression Style**: Short sentences, colloquial language, rhythmic. Avoid formal or complex sentence structures. [Agents/05_Product_Video_Agent/prompts/00_system.md:13-14]()

**Context - Platform Video Specifications**:
*   **Shopee**: 15s recommended for main image, up to 30s for detail page. Hooks are mandatory in the first 3 seconds. [Agents/05_Product_Video_Agent/prompts/00_system.md:21-26]()
*   **Mercado Livre**: 15-60s recommended. Subtitles are crucial due to silent browsing. [Agents/05_Product_Video_Agent/prompts/00_system.md:28-33]()
*   **TikTok Shop**: 15-45s, 9:16 vertical mandatory. First 3 seconds determine watch rate. Subtitles must avoid UI overlays. [Agents/05_Product_Video_Agent/prompts/00_system.md:35-43]()
*   **Amazon**: Under 30s recommended, 16:9. Main image videos are silent, relying on visuals. [Agents/05_Product_Video_Agent/prompts/00_system.md:45-50]()
*   **Shopify**: No strict rules, 15-30s recommended. Auto-play is often silent, requiring subtitles. [Agents/05_Product_Video_Agent/prompts/00_system.md:52-57]()

**General Video Structure Principles**: Defines goals and taboos for different time segments (0-3s, 3-10s, 10-20s, 20-28s, last 2s). [Agents/05_Product_Video_Agent/prompts/00_system.md:59-68]()

**Silent Browsing Principle**: Emphasizes that core information must be conveyed through visuals and mandatory subtitles, as most users browse silently. Subtitles are limited to 2 lines, 20 characters per line (Portuguese). [Agents/05_Product_Video_Agent/prompts/00_system.md:70-76]()

**Language Rule**: Specifies that voiceover, subtitles, and in-image text must be in the target market's native language (e.g., PT-BR for Brazil). Voiceover scripts must be colloquial and short. AI video prompts are in English if `prompt_language = en`. Metric units and comma decimals are used. [Agents/05_Product_Video_Agent/prompts/00_system.md:79-89]()

**Input Contract**: Defines mandatory input fields from upstream modules (`03 Listing Creative`) and their consequences if missing. Optional fields from `04 Product Image` are also noted. [Agents/05_Product_Video_Agent/prompts/00_system.md:92-111]()

**Video Compliance Guard (Hard Constraints, Highest Priority)**: A set of 8 compliance rules (V1-V8) that must be adhered to. These cover issues like fake proofs, parameter inconsistencies, out-of-scope scenarios, absolute terms, unauthorized brands, real person portraits, dangerous demonstrations, and audio licensing. Actions for each violation (delete, correct, rewrite) are specified. [Agents/05_Product_Video_Agent/prompts/00_system.md:114-152]()

**Self-Check**: A checklist for verifying compliance and quality before output. [Agents/05_Product_Video_Agent/prompts/00_system.md:158-171]()

Sources:
- [Agents/05_Product_Video_Agent/prompts/00_system.md]()

### `01_script_and_storyboard.md` - Script and Storyboard Generation

This prompt guides the agent in creating the video script and detailed storyboard.

**Input**: Specifies required and optional fields, primarily from `03 Listing Creative` and `04 Product Image`. Key blocking items include `core_selling_point`, `secondary_points`, `spec_table`, `forbidden_words`, `usage_scope_confirmed`, and `title_final`. [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md:7-26]()

**Step 1: Hook Design**: The agent first generates multiple hook candidates (pain point, result-first, counter-intuitive, etc.) and then selects one, providing a justification. Hard rules for hooks include prohibiting self-introductions, logo animations, and requiring dynamic visuals. [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md:29-54]()

**Step 2: Script Structure**:
*   **15s Version**: Defines segments for hook, core selling point, scenario, and CTA. [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md:60-70]()
*   **30s Version**: Expands on the 15s version by adding more selling points, scenarios, and trust-building elements. The hook and CTA must be consistent between both versions. [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md:72-87]()

**Step 3: Storyboard**: This is the core output. It details each shot with duration, visual content, camera movement, silent subtitles, and audio. Strict requirements include specific visual descriptions, mandatory camera movements, silent subtitles (max 2 lines, 20 chars/line for PT-BR), and appropriate sound effects. The number of shots is limited (4-6 for 15s, 7-10 for 30s). [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md:90-115]()

**Production Mode Differences**:
*   `ai_generated`: Shots must be generatable by AI video models (avoid complex human interaction).
*   `real_shoot`: Standard shooting instructions, including props and location.
*   `mixed`: Each shot is tagged as `[AI]` or `[实拍]`.
*   **Special Rule for Real People**: For compliance (V6), real-person shots only receive shooting instructions, not AI generation prompts. [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md:117-125]()

**Step 4: Duration Check**: Estimates voiceover duration based on word count and a predefined words-per-second rate for different languages (e.g., 2.5 words/second for PT-BR). If the estimated duration exceeds the time window, words must be removed, not spoken faster. [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md:128-149]()

**Output Structure**: Defines the markdown format for the final output, including sections for hook, scripts, storyboard, duration check, music/sound effects, compliance scan, and fields for downstream modules. [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md:152-171]()

**Mode = variant**: If `mode` is `variant`, the agent generates two distinct scripts with different angles (e.g., pain point vs. result-focused) to support differentiation. [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md:174-185]()

**Self-Check**: A final checklist to ensure all requirements are met. [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md:188-199]()

Sources:
- [Agents/05_Product_Video_Agent/prompts/01_script_and_storyboard.md]()

### `02_ai_video_and_voice.md` - AI Video Prompt and Voiceover

This prompt takes the storyboard output from `01_script_and_storyboard.md` and translates it into actionable generation instructions.

**Input**: Includes `platform`, `target_market`, `prompt_language`, the `storyboard` from the previous step, `production_mode`, `spec_table`, `forbidden_words`, `visual_tone_confirmed`, `hero_visual`, and `voice_style`. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:9-22]()

**Part A: AI Video Prompt**:
*   **Prompt Structure Formula (Six Slots)**: Defines a structured approach for AI video prompts: `[SUBJECT]`, `[ACTION]`, `[CAMERA]`, `[LIGHTING]`, `[ENVIRONMENT]`, `[STYLE]`. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:27-36]()
*   **Three Special Requirements**: Emphasizes single actions per shot, avoiding complex hand movements (due to AI model limitations), and using slow camera movements to prevent distortion. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:38-45]()
*   **Output Format**: Specifies the markdown structure for each shot's video prompt, including negative prompts, technical parameters (aspect ratio, duration, motion intensity, generation method), and compliance checks. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:47-76]()
*   **Special Handling for Real People**: If a shot involves real people, the agent *does not* generate an AI prompt. Instead, it provides detailed shooting instructions (camera position, action, props, location) and suggests AI alternatives using non-face-revealing compositions (hands, back, long shot, silhouette). This is a critical compliance measure (V6). [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:79-98]()

**Part B: Voiceover Script**:
*   **Writing Rules**: Mandates short sentences (max 12 words), colloquial language, verbalized numbers (e.g., "vinte mil mAh" instead of "20000mAh"), independent sentences, and marked pauses/emphasis. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:104-114]()
*   **Output Format**: A table detailing each shot's voiceover text, word count, cumulative word count, and estimated duration. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:116-124]()
*   **Speech Rate Reference**: Provides words-per-second rates for different languages (e.g., 2.5 words/second for PT-BR). If the estimated duration exceeds the time window, words must be removed, not spoken faster. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:126-135]()
*   **TTS Suggestions**: Recommends parameters for Text-to-Speech (TTS) generation, including accent, gender, tone, speed, pauses, and a crucial check for diacritics (e.g., `ã`, `ç`, `õ`) in PT-BR to avoid mispronunciations. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:137-148]()

**Part C: Subtitles**:
*   **Subtitle Rules**: Specifies limits on lines per screen (max 2), characters per line (max 20 for PT-BR), positioning (avoiding UI overlays), font size, and contrast. Subtitles do not need to be verbatim to the voiceover but should convey core information. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:153-164]()
*   **Output Format**: A table for subtitles, including shot number, time, line content, character count, and position. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:166-174]()
*   **Silent Test**: A critical self-check to ensure the video's core message (product, selling point, CTA) is understandable even without sound. This is vital for silent browsing scenarios. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:176-191]()

**Production Mode Specific Handling**: Details how `ai_generated`, `real_shoot`, and `mixed` modes affect the output of video prompts versus shooting instructions. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:193-201]()

**Output Structure**: Defines the final markdown output, including sections for AI video prompts, voiceover, subtitles, silent test, technical/material requirements, compliance scan, and delivery fields. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:204-234]()

**Self-Check**: A final checklist to ensure all prompt requirements are met. [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md:238-252]()

Sources:
- [Agents/05_Product_Video_Agent/prompts/02_ai_video_and_voice.md]()

## Templates and Examples

The agent provides standard input and output templates, along with a real-world example.

| File | Description |
|---|---|
| [`templates/input_video_brief.md`](./templates/input_video_brief.md) | Standard input template for the video brief. |
| [`templates/output_video_pack.yaml`](./templates/output_video_pack.yaml) | Standard output template for the video pack. |
| [`examples/air_fryer.md`](./examples/air_fryer.md) | Real-world case study: 15s + 30s dual versions for an air fryer. |

Sources:
- [Agents/05_Product_Video_Agent/README.md:100-104]()

### `templates/input_video_brief.md` - Input Template

This template guides users in providing the necessary information for the Product Video Agent.

**0. Task Configuration**: Defines parameters like `platform`, `target_market`, `durations` (15s, 30s, or both), `mode` (`standard` or `variant`), `production_mode` (`ai_generated`, `real_shoot`, `mixed`), and `prompt_language`. [Agents/05_Product_Video_Agent/templates/input_video_brief.md:9-15]()

**1. Upstream Fields - 03 Listing Creative Delivery (Blocking Items)**: These are mandatory fields directly from the `03 Listing Creative Agent`'s output. They include `core_selling_point`, `secondary_points`, `spec_table`, `forbidden_words`, `usage_scope_confirmed`, and `title_final`. Missing any of these will block execution. [Agents/05_Product_Video_Agent/templates/input_video_brief.md:20-35]()

**2. Upstream Fields - 04 Product Image Delivery (Optional but Recommended)**: These fields from the `04 Product Image Agent` help ensure visual consistency across creative assets. They include `visual_tone_confirmed`, `hero_visual`, and `key_visual_moments`. [Agents/05_Product_Video_Agent/templates/input_video_brief.md:39-46]()

**3. Product Information**: Basic product details like `product_name`, `category`, and `appearance` (color, material, key features). [Agents/05_Product_Video_Agent/templates/input_video_brief.md:53-58]()

**4. Hook Material (Highly Recommended)**: This section leverages SOP 1.6 by encouraging input from customer reviews to identify pain points, satisfaction points, and competitor weaknesses, which are ideal sources for video hooks. [Agents/05_Product_Video_Agent/templates/input_video_brief.md:61-76]()

**5. Production Constraints**: Details practical limitations such as `has_real_product`, `can_shoot_people` (influences whether real-person shots are generated), `available_props`, `location_available`, and `budget_level`. [Agents/05_Product_Video_Agent/templates/input_video_brief.md:81-88]()

**6. Voiceover Preferences (Optional)**: Allows specifying preferences for `gender`, `tone`, `accent`, and `reference` style for the voiceover. [Agents/05_Product_Video_Agent/templates/input_video_brief.md:95-102]()

**7. Mode = variant**: If `mode` is set to `variant`, users can specify `variant_angles` to guide the generation of differentiated scripts. [Agents/05_Product_Video_Agent/templates/input_video_brief.md:107-111]()

**Self-Check**: A checklist for users to ensure all necessary information is provided and key considerations are understood. [Agents/05_Product_Video_Agent/templates/input_video_brief.md:116-123]()

Sources:
- [Agents/05_Product_Video_Agent/templates/input_video_brief.md]()

### `templates/output_video_pack.yaml` - Output Template

This YAML file defines the structured output of the Product Video Agent, containing all generated video assets.

**`meta`**: Contains metadata about the product, platform, market, mode, production mode, prompt version, and upstream modules. [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:4-11]()

**`hook`**: Details the selected video hook, including candidates, the chosen hook, its type, reason for selection, and source (e.g., review insight). [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:15-24]()

**`scripts`**: Contains the structured scripts for both 15s and 30s durations, broken down into segments with their stage, time, goal, and content. [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:28-43]()

**`storyboard`**: A detailed list of shots, each with `shot` number, `time`, `duration_s`, `visual` description, `camera` movement, `subtitle` (for silent viewing), `audio` cues, and `type` (`ai` or `real_shoot`). [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:47-57]()

**`video_prompts`**: For `type = ai` shots, this section provides the AI video generation prompts. Each prompt includes the six-slot structure (`prompt`), `negative_prompt`, `aspect_ratio`, `duration_s`, `motion_intensity`, `generation_mode`, `first_frame_prompt` (for image2video), and compliance `checks`. [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:61-75]()

**`shoot_instructions`**: For `type = real_shoot` shots, this section provides detailed instructions for human videographers, including the `reason` for real-shoot, `camera_height`, `framing`, `action`, `props`, `location`, `note` (e.g., "avoid identifiable faces"), and `ai_alternative` with its corresponding `ai_alternative_prompt`. [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:79-91]()

**`voiceover`**: Contains the voiceover script, including `language`, `words_per_second`, individual `lines` with text, word counts, and estimated duration, and a `total_words` count with a check for `overlaps_time_window`. [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:95-106]()

**`tts_settings`**: Recommended Text-to-Speech (TTS) parameters, such as `accent`, `gender`, `tone`, `speed`, `pauses`, and a crucial `diacritics_checked` flag for PT-BR. [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:108-114]()

**`subtitles`**: Details the subtitle lines, including `line1`, `line2`, `chars`, `chars_limit`, `line_count`, and `position`. It also includes a `safe_area_note` for vertical videos. [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:118-129]()

**`silent_test`**: The results of the silent comprehensibility check, indicating if the product, selling point, and CTA are understandable without audio. [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:131-135]()

**`tech_requirements`**: Technical specifications for video production, such as `aspect_ratio`, `resolution`, `bgm_mood`, a mandatory `bgm_license` note, `sfx_list`, and `overlay_elements`. [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:139-146]()

**`compliance_scan`**: A summary of the compliance guard checks (V1-V8), listing `hits` and `actions` for each rule, and a `conclusion`. [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:150-160]()

**`pre_publish`**: A checklist of reminders for manual verification before publishing the video. [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml:164-170]()

Sources:
- [Agents/05_Product_Video_Agent/templates/output_video_pack.yaml]()

### `examples/air_fryer.md` - Air Fryer Example

This example demonstrates the agent's output for a 5L air fryer for Shopee Brazil.

**Product Background**: Details the product, market, category, positioning, and visual tone. It highlights why this product is a good case study, particularly due to a clear pain point ("slow preheating") identified from competitor reviews (SOP 1.6). [Agents/05_Product_Video_Agent/examples/air_fryer.md:10-21]()

**Input (Inherited from 03 / 04)**: Shows the YAML input provided to the agent, including `platform`, `target_market`, `durations`, `mode`, `production_mode`, `prompt_language`, and all the blocking fields from `03 Listing Creative` (e.g., `core_selling_point`, `secondary_points`, `spec_table`, `forbidden_words`, `usage_scope_confirmed`, `title_final`). It also includes optional fields from `04 Product Image` like `visual_tone_confirmed`, `hero_visual`, and `key_visual_moments`. Crucially, `hook_material` is populated with pain points and satisfaction points from reviews. [Agents/05_Product_Video_Agent/examples/air_fryer.md:26-87]()

**AI Processing Flow**: Outlines the steps taken by the agent, including dependency checks, script/storyboard generation, duration checks, AI video prompt/voiceover generation, silent comprehensibility checks, and compliance guard processing. [Agents/05_Product_Video_Agent/examples/air_fryer.md:93-100]()

**Generated Results**:
*   **Hook Proposal (0–3s)**: Presents multiple hook candidates (pain point, result-first, contrast) and explains the selection of a pain-point-focused hook based on competitor reviews. [Agents/05_Product_Video_Agent/examples/air_fryer.md:106-120]()
*   **15s Version Script**: A table outlining the segments (hook, core selling point, scenario, CTA) with their time, goal, and content. [Agents/05_Product_Video_Agent/examples/air_fryer.md:122-129]()
*   **30s Version Script**: A table detailing the expanded segments for the 30s version, maintaining consistency in hook and CTA with the 15s version. [Agents/05_Product_Video_Agent/examples/air_fryer.md:131-139]()
*   **Storyboard (30s Version)**: A detailed table for each shot, including `镜号` (shot number), `时长` (duration), `画面内容` (visual content), `运镜` (camera movement), `静音字幕` (silent subtitles), and `音效 / 人声` (sound effects / voiceover). It notes a real-person shot (shot 6) that only provides shooting instructions. [Agents/05_Product_Video_Agent/examples/air_fryer.md:141-158]()
*   **Voiceover Script (with word count and estimated duration)**: Provides the voiceover text for both 30s and 15s versions, along with word counts and estimated reading times, demonstrating how the agent ensures the script fits within the time window. It also includes TTS parameter suggestions and highlights the importance of checking diacritics. [Agents/05_Product_Video_Agent/examples/air_fryer.md:160-193]()

Sources:
- [Agents/05_Product_Video_Agent/examples/air_fryer.md]()

## Known Limitations

The Product Video Agent has several known limitations:

| Limitation | Explanation |
|---|---|
| **Does not render video** | Only produces scripts, storyboards, and prompts; actual video generation requires external tools. |
| **No direct SOP basis** | A significant portion of this module's methodology comes from general short video best practices, not directly from the provided SOP. |
| **Audio-visual synchronization requires manual adjustment** | Storyboard durations are suggestions; actual alignment needs to be done manually based on the voiceover audio. |
| **BGM copyright needs to be sourced by user** | The module only specifies the desired mood for music, not actual music assets. |
| **Does not support real-person on-screen solutions** | For shots involving real people, only shooting instructions are provided, not AI video prompts (due to portrait compliance risks). |
| **Cannot judge final video quality** | Quality control of the rendered video must be performed manually using a checklist. |

Sources:
- [Agents/05_Product_Video_Agent/README.md:110-118]()

---

# Page: 06 Advertising Optimization Agent

# 06 Advertising Optimization Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/06_Advertising_Optimization_Agent/README.md](Agents/06_Advertising_Optimization_Agent/README.md)
- [Agents/06_Advertising_Optimization_Agent/examples/powerbank_20000mah_ads.md](Agents/06_Advertising_Optimization_Agent/examples/powerbank_20000mah_ads.md)
- [Agents/06_Advertising_Optimization_Agent/prompts/00_system.md](Agents/06_Advertising_Optimization_Agent/prompts/00_system.md)
- [Agents/06_Advertising_Optimization_Agent/prompts/01_funnel_diagnosis.md](Agents/06_Advertising_Optimization_Agent/prompts/01_funnel_diagnosis.md)
- [Agents/06_Advertising_Optimization_Agent/prompts/02_budget_roi_model.md](Agents/06_Advertising_Optimization_Agent/prompts/02_budget_roi_model.md)
- [Agents/06_Advertising_Optimization_Agent/templates/input_ad_data.md](Agents/06_Advertising_Optimization_Agent/templates/input_ad_data.md)
- [Agents/06_Advertising_Optimization_Agent/templates/output_ad_action_plan.md](Agents/06_Advertising_Optimization_Agent/templates/output_ad_action_plan.md)

</details>



## Purpose and Scope

The **06 Advertising Optimization Agent** is designed to perform detailed advertising funnel diagnosis and optimization planning for cross-border ecommerce platforms, specifically Shopee and Mercado Livre. It uses four-type funnel diagnosis combined with breakeven and budget/ROI modeling to input detailed ad performance data and cost structures, then output a concrete, executable action plan for advertising optimization.

This agent solves the common operational problem where marketers react only to low ROI by adjusting bids and budgets blindly without understanding the underlying funnel issues. Instead, this agent works **backwards through the funnel** from exposure → click → add-to-cart → conversion, localizing root causes and suggesting precise actions.

The scope includes:
- Diagnosing four funnel types of advertising symptoms
- Calculating breakeven ROAS via cost structure modeling
- Modeling budget and ROI target ranges with phased schedule recommendations
- Generating a prioritized action plan with explicit actions actionable by downstream agents (listing creative, image, review analysis)
- Incorporating platform-specific rules and compliance guards
- Providing re-testing guidance for a closed-loop improvement cycle

It does **not** execute actual ad changes or bidding adjustments, nor does it handle real-time auction algorithms, which are left to platform tools or other modules.

---

## 1. Core Problem Addressed

The agent addresses several core pain points in ecommerce advertising management:

| Pain Point               | Manifestation                          | Agent Solution                             |
|--------------------------|--------------------------------------|--------------------------------------------|
| Unknown funnel failure stage | Operators tweak ROI/budget only, leading to repeated failures | Uses **four-type funnel diagnosis** to locate exact funnel stage |
| No reference baseline    | Operators guess "CTR 1.4% seems ok"  | Enforces SOP baselines (CTR 3–5%, CVR >1%, ATC >8%) |
| Budget decisions are arbitrary | Budgets are set casually and stopped when spent | Uses **max budget & target ROI bi-variable model** and breakeven ROAS calculations |
| Ads "not running" and stuck | Spending stalls, causing frustration | SOP-based "bug fix" flow: change main image first, then escalate to support |

### Outputs

- Funnel diagnosis reports for each ad group
- Prioritized, explicit advertising action plans
- Budget and ROI target ranges with breakeven ROAS and spend schedules
- Re-test plans for continuous improvement after 7 days, per SOP

---

## 2. Implementation Overview and Data Flow

The agent processes structured inputs through a well-defined sequential flow:

```mermaid
flowchart TD
  InputData["Input: ad data table + cost structure"] --> SystemPrompt["00_system.md\n(roles, baselines, breakeven formulas, compliance)"]
  SystemPrompt --> FunnelDiag["01_funnel_diagnosis.md\n(four-type funnel stepwise diagnosis,\naction list generation)"]
  FunnelDiag --> BudgetModel["02_budget_roi_model.md\n(breakeven ROAS calc,\nbudget & ROI target,\nschedule)"]
  BudgetModel --> OutputPlan["Output: output_ad_action_plan.md\n(executable ad action plan)"]

  style InputData fill:#f9f,stroke:#333,stroke-width:1px
  style OutputPlan fill:#9f9,stroke:#333,stroke-width:1px
```

### Input

- Ad groups array with metrics: exposure, clicks, add-to-carts, orders, spend, keyword/match type
- Product pricing and detailed cost structure (product cost, shipping, warehousing, commission rate, return loss)
- Optional: current creatives description, competitor benchmarks, external event logs

### Processing Steps

1. **System Prompt (00_system.md)**: Defines core concepts, health baselines, breakeven formulas, judgment order, input/output contracts, and hard compliance rules to avoid invalid recommendations.

2. **Funnel Diagnosis (01_funnel_diagnosis.md)**: Per ad group, stepwise judging by CTR → add-to-cart rate → conversion rate → ROAS vs breakeven to classify the symptom type and assign targeted actions.

3. **Budget & ROI Model (02_budget_roi_model.md)**: Calculates breakeven ROAS from costs, estimates max budget and ROI target range, creates time-of-day budget schedules according to platform specifics.

4. **Output Plan (output_ad_action_plan.md)**: Produces a structured Markdown report listing overall diagnostics, per-group funnel diagnosis, prioritized explicit actions, budget goals, re-test plan, and compliance scan.

### Output

- Prioritized action tables with clear `action / target / basis / expected effect / priority`
- Explicit designation of which funnel step to optimize
- Budget and ROI ranges for campaign settings
- Flags for downstream agents: which ad groups need title/image/review improvements
- Compliance scanning results confirming no violations of platform rules or SOP

---

## 3. Key Functional Components

### 3.1 System Prompt: `00_system.md`

- **Role**: Defines the agent's persona as a cross-border ecommerce ad analyst focusing on Shopee and Mercado Livre.
- **Judgement Priority**:
  1. Identify funnel failure step before changes
  2. Do not change healthy funnel steps
  3. Funnel health judged by hard baselines, but only truly healthy if ROAS above breakeven
  4. Suggestions must be concrete and actionable, no vague advice allowed
- **Funnel Diagnosis Sequence**: CTR → Add-to-cart rate → Conversion rate → ROAS against breakeven
- **Breakeven ROAS** calculation method from pricing and cost structure
- **Exception Handling**: Special process if no exposure, including changing main image and escalation
- **Platform Differences**: Notes on Shopee vs Mercado Livre specifics for budgeting, negative keywords, bidding multipliers, and dayparting
- **Compliance Guards**: G1–G5 rules banning fake data, malicious actions, algorithm evasion, vague advice, and unsupported promises
- **Input/Output Contracts and Self-Checks**

### 3.2 Funnel Diagnosis Task Prompt: `01_funnel_diagnosis.md`

- **Inputs**: Full product pricing/costs, comprehensive ad groups array with all metrics
- **Per-Group Four-Step Diagnosis**:
  1. CTR < 3% → exposure but no click → problem in pre-click material (main image, title)
  2. CTR ≥ 3% but Add-to-cart rate < 8% → clicks but no add-to-cart → detail page or SKU issues
  3. CTR & Add-to-cart both good but conversion < 1% → post-add-to-cart decision issues (price, reviews)
  4. All above good but ROAS below breakeven → cost/bid/keyword inefficiency
- **Action Plan Generation**: For each group, outputs explicit actions with priority tags (P0–P2)
- **Special Case Handling**: Mark groups with low曝光 for bug-fixing flow
- **Results Include**:
  - Diagnosis labels by funnel step
  - Lists of groups by symptom for downstream agents (title/image/review)
  - Overall product breakeven ROAS for reference
  - Re-test instructions
- **Includes detailed computational formulae for metrics**

### 3.3 Budget and ROI Modeling Prompt: `02_budget_roi_model.md`

- **Inputs**: Output from funnel diagnosis + detailed cost structure + pricing + optionally competitor data and timezone
- **Breakeven Calculation**:
  - Calculates "广告前可支配毛利" = price − product cost − shipping − warehouse − commission − return loss, all calculated correctly (commission & return as % of price)
  - Breakeven ROAS = price ÷ 毛利
- **ROAS Sensitivity Table**: Shows ROAS levels with profit margins and risk evaluations
- **Budget Range Modeling**:
  - Determines max affordable daily budget given market environment and competition level
  - Sets target ROI range between breakeven+margin and competitive max, accounting for ROI impact on ad volume
- **Test Window and Stage Goals**:
  - Tests ideally 7 days (SOP) with stages for sampling, diagnosis, ROI convergence, and scaling
- **Competitor Benchmarking** (optional): Uses competitor sales/age/review data to predict new link ramp-up timing and exposure requirements
- **Time-of-day Budget Rhythm** (dayparting):
  - For example, Shopee Brazil: low budget (~R$10) during off-hours, full budget at peak hours
  - Special Mercado Livre requirements (minimum daily 10R$, dayparting with platform support)
- **Output includes detailed budget schedule and recommendations**

### 3.4 Input Template: `input_ad_data.md`

- YAML format input structure specifying:
  - Task config: platform, ad type, market, test duration, current creatives description
  - Pricing & cost structure (blocking missing ROI calculation)
  - Array of ad groups with detailed metrics matching platform definitions (e.g. true add-to-cart counts)
  - Budget info and optional competitor data, external event logs
- Data quality rules:
  - Total exposure ≥ 1000 and test days ≥ 3 required for valid diagnosis
  - Warn if individual group order count is too low but still try partial diagnosis
- Notes: Must ensure platform metric definitions align with inputs

### 3.5 Output Template: `output_ad_action_plan.md`

- Markdown structured multi-section report including:
  - Overall summary with all key metrics, SOP baselines, breakeven ROAS, data confidence
  - Per ad group diagnostic table with raw and computed metrics, funnel step judgements, and detailed action list
  - Prioritized overall action plan table with timings for 7-day test cycles
  - Ad "not running" handling if relevant
  - Budget and ROI target modeling and time-segmented budget schedule with justifications
  - Re-test and external interference logging instructions
  - Compliance rule scan results
  - Downstream fields to pass symptoms to other agents for title, image, and review analysis changes

---

## 4. Closed-Loop Workflow and Execution Sequence

```mermaid
sequenceDiagram
  participant User as "User Input"
  participant System as "06 Advertising Optimization Agent"
  participant ListingCreative as "03 Listing Creative Agent"
  participant ProductImage as "04 Product Image Agent"
  participant ReviewAnalysis as "07 Review Analysis Agent"
  participant DataRepo as "Ad Data Repository"

  User->>System: Provide ad data + cost structure
  System->>System: Validate data, execute funnel diagnosis, budget & ROI modeling
  System->>User: Output action plan markdown (output_ad_action_plan.md)
  System->>ListingCreative: Send ctr_fail_groups, atc_fail_groups, cvr_fail_groups
  System->>ProductImage: Send ctr_fail_groups for main image changes
  System->>ReviewAnalysis: Send cvr_fail_groups + review_needed flag
  User->>Platform: Execute actions on platform (budgets, bids, creative updates)
  loop After 7 Days
    Platform->>DataRepo: Collect new ad data
    DataRepo->>System: Input updated data for re-test
  end
```

This tight loop ensures that after executing the exact action plan, new data is re-analyzed after a 7-day interval per SOP to evaluate the effectiveness of changes and determine next steps.

---

## 5. Case Study Example: Powerbank 20000mAh Ads Diagnosis

The agent was validated on a real dataset of a 20000mAh fast-charging powerbank's advertising campaign on Shopee Brazil, covering four ad groups with all four funnel failure types present. Highlights:

| Ad Group | Keyword / Match Type | Symptom Type        | Diagnosis Summary                                    |
|----------|---------------------|---------------------|-----------------------------------------------------|
| A        | `carregador portátil` (Broad) | Low CTR, low ATC, low CVR, low ROAS | Flow-wide failure: traffic too broad, no qualified clicks or conversions. Action: Narrow matching to exact, reschedule budget. |
| B        | `carregador 20000mah 45w` (Exact) | Good CTR, low ATC and CVR | Signal that title attracts right users, but detail page fails to convince; Prepare 03 Listing Creative update. |
| C        | `bateria externa viagem` (Scenario) | Good CTR and ATC, low CVR | Detail page effective but purchase decision blocked by low reviews or price competitiveness; engage 07 Review Analysis and price/offer tweaks. |
| D        | `power bank turbo` (Competitor) | High funnel health but low ROAS | Healthy funnel but CPC too high due to competitive bidding; bid adjustment prioritized despite good conversion metrics. |

This example demonstrated the system rigorously enforces diagnosis order and breakeven ROAS judgments; notably, "fixing CTR" by boosting clicks may worsen ROI if downstream conversion is low—a counterintuitive but critical insight.

Sources for case detailed analysis: [`Agents/06_Advertising_Optimization_Agent/examples/powerbank_20000mah_ads.md:1-228`](Agents/06_Advertising_Optimization_Agent/examples/powerbank_20000mah_ads.md)

---

## 6. Compliance and Restrictions

| Responsibility                   | Yes/No | Notes                                               |
|---------------------------------|--------|-----------------------------------------------------|
| Funnel diagnosis & action plan   | YES    | Core responsibility                                 |
| Breakeven & budget/ROI modeling  | YES    | Core responsibility                                 |
| Actual ad creative modifications | NO     | Delegated to 03/04 agents                           |
| Real-time bid management         | NO     | Handled by platform tools                           |
| Running with insufficient data   | NO     | Rejects analysis if exposure < 1,000 or insufficient test period |
| Assumptions without data         | NO     | No guessing or industry-average fill; must abort   |
| Platform metric differences      | YES    | Must be accounted before input                       |

---

## 7. Mermaid Diagrams Connecting Natural Language Space to Code Entities

### Diagram 1: Overall Module Flow and Key Code Entities

```mermaid
flowchart TD
  UserInput[/"User Inputs\n(ad data, cost structure)"/] --> InputTemplate[input_ad_data.md]
  InputTemplate --> SystemPrompt["00_system.md\n(roles, baselines, algorithms, compliance)"]
  SystemPrompt --> FunnelDiagnosis["01_funnel_diagnosis.md\n(four-type funnel diagnosis)"]
  FunnelDiagnosis --> BudgetModel["02_budget_roi_model.md\n(breakeven ROAS & budget)"]
  BudgetModel --> OutputPlan["output_ad_action_plan.md\n(final action plan)"]

  OutputPlan --> ListingCreative["Agent 03 Listing Creative\nInputs: ctr_fail_groups, atc_fail_groups, cvr_fail_groups"]
  OutputPlan --> ProductImage["Agent 04 Product Image\nInputs: ctr_fail_groups"]
  OutputPlan --> ReviewAnalysis["Agent 07 Review Analysis\nInput: review_needed flag"]

  style UserInput fill:#fff,stroke:#333
  style InputTemplate fill:#eef,stroke:#333
  style SystemPrompt fill:#def,stroke:#333
  style FunnelDiagnosis fill:#cdf,stroke:#333
  style BudgetModel fill:#bdf,stroke:#333
  style OutputPlan fill:#afa,stroke:#333
  style ListingCreative fill:#fdd,stroke:#333
  style ProductImage fill:#fdd,stroke:#333
  style ReviewAnalysis fill:#fdd,stroke:#333
```

### Diagram 2: Funnel Diagnosis Logic and Compliance Interaction

```mermaid
graph LR
  AdGroupData --> CTRCheck{Is CTR ≥ 3%?}
  CTRCheck -- No --> ExposureNoClick[Symptom: Exposure No Click]
  ExposureNoClick --> RecommendImageTitle["→ Change Main Image / Title\n(01_funnel_diagnosis.md)"]
  CTRCheck -- Yes --> ATCCheck{Is Add-to-Cart Rate > 8%?}
  ATCCheck -- No --> ClickNoAddCart[Symptom: Click No Add-to-Cart]
  ClickNoAddCart --> RecommendDetailSKU["→ Improve Detail Page / SKU\n(01_funnel_diagnosis.md)"]
  ATCCheck -- Yes --> CVRCheck{Is Conversion Rate ≥ 1%?}
  CVRCheck -- No --> AddCartNoConversion[Symptom: Add-to-Cart No Conversion]
  AddCartNoConversion --> RecommendPriceReview["→ Adjust Price / Improve Reviews / Offers\n(01_funnel_diagnosis.md)"]
  CVRCheck -- Yes --> ROASCheck{Is ROAS ≥ Breakeven?}
  ROASCheck -- No --> HighSpendLowROI[Symptom: High Spend Low ROI]
  HighSpendLowROI --> RecommendBidKeyword["→ Lower Bids / Remove Ineffective Keywords\n(01_funnel_diagnosis.md)"]
  ROASCheck -- Yes --> Healthy[Status: Healthy Ad Unit]
  
  Compliance[Compliance Guards (G1–G5)] -- Enforce --> FunnelDiagnosisLogic{Funnel Diagnosis Logic}
  FunnelDiagnosisLogic --> RecommendActions
  
  style Compliance fill:#fcc,stroke:#333,stroke-width:2px
  style FunnelDiagnosisLogic fill:#dfd,stroke:#333
  style RecommendActions fill:#bbf,stroke:#333
```

---

## 8. References to Source Code Files and Lines

- Overview and problem description, workflow: [`Agents/06_Advertising_Optimization_Agent/README.md:1-219`](Agents/06_Advertising_Optimization_Agent/README.md)
- Funnel diagnosis prompt defining judgment logic and input/output contract: [`Agents/06_Advertising_Optimization_Agent/prompts/01_funnel_diagnosis.md:1-217`](Agents/06_Advertising_Optimization_Agent/prompts/01_funnel_diagnosis.md)
- System prompt defining roles, baselines, breakeven formulas, compliance rules: [`Agents/06_Advertising_Optimization_Agent/prompts/00_system.md:1-186`](Agents/06_Advertising_Optimization_Agent/prompts/00_system.md)
- Budget & ROI modeling prompt with breakeven calculations and budget schedule: [`Agents/06_Advertising_Optimization_Agent/prompts/02_budget_roi_model.md:1-297`](Agents/06_Advertising_Optimization_Agent/prompts/02_budget_roi_model.md)
- Input data YAML template with cost and ad group metrics schema: [`Agents/06_Advertising_Optimization_Agent/templates/input_ad_data.md:1-131`](Agents/06_Advertising_Optimization_Agent/templates/input_ad_data.md)
- Output action plan template structure: [`Agents/06_Advertising_Optimization_Agent/templates/output_ad_action_plan.md:1-229`](Agents/06_Advertising_Optimization_Agent/templates/output_ad_action_plan.md)
- Real-world case study demonstrating deep diagnosis and modeling: [`Agents/06_Advertising_Optimization_Agent/examples/powerbank_20000mah_ads.md:1-228`](Agents/06_Advertising_Optimization_Agent/examples/powerbank_20000mah_ads.md)

---

# Summary

The **06 Advertising Optimization Agent** is a technically rigorous module that ingests detailed ad and cost data, rigorously applies four-type funnel diagnosis aligned to SOP baselines, calculates breakeven ROAS and realistic budget/ROI targets, and outputs explicit action plans to fix ad performance issues. It incorporates platform-specific nuances and hard compliance guards to avoid operational risks.

It plays a critical role in the full agent suite for cross-border ecommerce, bridging input raw ad data to actionable creative, image, and review optimization downstream, enabling a disciplined, closed-loop optimization methodology.

---

Sources:  
`Agents/06_Advertising_Optimization_Agent/README.md`  
`Agents/06_Advertising_Optimization_Agent/prompts/00_system.md`  
`Agents/06_Advertising_Optimization_Agent/prompts/01_funnel_diagnosis.md`  
`Agents/06_Advertising_Optimization_Agent/prompts/02_budget_roi_model.md`  
`Agents/06_Advertising_Optimization_Agent/templates/input_ad_data.md`  
`Agents/06_Advertising_Optimization_Agent/templates/output_ad_action_plan.md`  
`Agents/06_Advertising_Optimization_Agent/examples/powerbank_20000mah_ads.md`

---

# Page: 07 Review Analysis Agent

# 07 Review Analysis Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/07_Review_Analysis_Agent/README.md](Agents/07_Review_Analysis_Agent/README.md)
- [Agents/07_Review_Analysis_Agent/examples/electric_scooter_reviews.md](Agents/07_Review_Analysis_Agent/examples/electric_scooter_reviews.md)
- [Agents/07_Review_Analysis_Agent/prompts/00_system.md](Agents/07_Review_Analysis_Agent/prompts/00_system.md)
- [Agents/07_Review_Analysis_Agent/prompts/01_classify_and_attribute.md](Agents/07_Review_Analysis_Agent/prompts/01_classify_and_attribute.md)
- [Agents/07_Review_Analysis_Agent/prompts/02_misunderstanding_detector.md](Agents/07_Review_Analysis_Agent/prompts/02_misunderstanding_detector.md)
- [Agents/07_Review_Analysis_Agent/templates/input_review_batch.md](Agents/07_Review_Analysis_Agent/templates/input_review_batch.md)
- [Agents/07_Review_Analysis_Agent/templates/output_review_insights.md](Agents/07_Review_Analysis_Agent/templates/output_review_insights.md)

</details>



## Purpose and Scope

The **07 Review Analysis Agent** is designed to analyze customer reviews on cross-border e-commerce platforms specifically targeting Latin American markets (Brazilian Portuguese and Spanish). Its core functions are:

- Categorizing reviews into **eight attribution types** based on structured criteria.
- Detecting **misunderstanding-type negative reviews**, which represent cases where the product is fine, but the description or listing is unclear or misleading.
- Proposing **detail-page revision suggestions** that can be fed back to creative agents (e.g., Listing Creative Agent) for content improvement.
- Identifying **parameter red lines** and generating forbidden words to prevent misleading product claims.
- Ranking **selling points** by mention frequency weighted by sentiment strength.
- Producing actionable outputs that close the loop by feeding back into product listing, image, and video agents.

This agent acts as a crucial feedback mechanism in the SOP-to-Agent design, turning raw review texts into structured insights that drive iterative optimization of product listings and associated content.

---

## 1. Problem Statement and Motivation

As defined in SOP 1.6, reviews are the closest data source to real buyer needs. However, traditional manual review analysis is inefficient and unstructured, leading to:

| Pain Point                      | Manifestation                   | Agent Solution                         |
| ------------------------------- | ------------------------------- | ------------------------------------- |
| Reviews read but not actionable | Know there are negative reviews but unclear what to change on the listing | Force output of explicit mapping from **negative reviews to listing action items**  |
| Attribution confusion           | Shipping delays, buyer misunderstandings, and quality issues all lumped together | Classify using SOP's eight attribution types, **highlight misunderstanding type separately** |
| Selling points decided by feeling | Sellers guess which points are key | Quantitative ranking by **mention frequency × sentiment intensity** |
| Invisible parameter "red lines" | Repeated parameter complaints not abstracted | Output **candidate forbidden words** to block misleading claims |

### Key Output Types

- Positive/negative review classification and eight-type attribution.
- Misunderstanding-type negative review list.
- Selling points ranked by importance.
- Extracted forbidden words derived from complaints.
- Suggest detailed-page textual or image-level patches.

The output addresses a critical gap: making unstructured review texts actionable for iterative detail-page optimization rather than mere manual summary.

Sources: `Agents/07_Review_Analysis_Agent/README.md:7-63`()

---

## 2. Scope within SOP

This Review Analysis Agent covers several SOP sections and aligns its prompt tasks accordingly:

| SOP Section | Content                              | Covered by Prompt                         |
|-------------|------------------------------------|-----------------------------------------|
| 1.6         | What to look for in positive/negative reviews; 8-type attribution | `01_classify_and_attribute.md`           |
| 3.7         | Negative review handling, attribution definitions, Q&A processing | `02_misunderstanding_detector.md`        |
| 1.5 / 1.7   | Configuration & selling point selection basis | `01_classify_and_attribute.md` (selling points)  |
| Full Chapter| Compliance Guard (red lines, limits) | `00_system.md` (Complain Guard blocks C1–C5)    |

The misinterpretation (misunderstanding) type is emphasized because it uniquely allows for low-cost, fast-impact corrections by text/visual changes, unlike product or logistics issues that require costly operational changes.

Sources: `Agents/07_Review_Analysis_Agent/README.md:26-34`() `Agents/07_Review_Analysis_Agent/prompts/00_system.md:28-39`()

---

## 3. Work Flow and Data Flow

### Input

- Batch of raw customer reviews in original language (Portuguese/Spanish), preserving spelling errors and colloquialisms.
- Product meta-data:
  - `spec_table` (parameter specifications)
  - `package_content` (packaging content list)
  - `usage_scope` (authorized usage scenarios)
  - `warranty` details
- Existing listing contents:
  - `current_description` (detail page text, segmented)
  - `current_image_plan` (optional 9-grid image layout)
- Basic info: platform, target market, product name.
- Attribution results from prior step (for misunderstanding detection).
- Analysis scope: own, competitor, or both.

### Processing Pipeline

```mermaid
flowchart LR
  A["Raw Review Batch + Product Data"] --> B["00_system.md"]
  B --> C["01_classify_and_attribute.md"]
  C --> D["02_misunderstanding_detector.md"]
  D --> E["Output: output_review_insights.md"]

  E --> F03["03 Listing Creative Agent (Patch Suggestions)"]
  E --> F04["04 Product Image Agent (Image Clarifications)"]
  E --> F05["05 Product Video Agent (Forbidden Words Blocking)"]
```

- **00_system.md** initializes the agent role, compliance constraints, and the 8-type attribution framework.
- **01_classify_and_attribute.md** classifies reviews into positive/negative, assigns the 8 types for negative reviews, extracts selling points, and compiles macro statistics.
- **02_misunderstanding_detector.md** focuses on misunderstood negative reviews, compares the complaint to existing listing info to identify missing or unclear explanations or images, and drafts detail-page corrections and forbidden words.
- Final output is a structured markdown report (`output_review_insights.md`) that includes classification, attribution, misunderstanding diagnoses, patch suggestions, forbidden words, and selling point rankings.

### Output Targets and Feedback Loop

- Detail page textual fix suggestions → Listing Creative Agent (03)
- Forbidden words candidates for hard blocking → Listing/Imagery/Video agents (03/04/05)
- Visual clarification needs (packaging list & scene usage images) → Product Image Agent (04)
- Selling point ranking → Listing Creative Agent (03) for title/main image keyword focus

This closes the loop from review analysis back to content production for iterative improvement.

Sources: `Agents/07_Review_Analysis_Agent/README.md:38-62`() `Agents/07_Review_Analysis_Agent/prompts/01_classify_and_attribute.md:40-63` `Agents/07_Review_Analysis_Agent/prompts/02_misunderstanding_detector.md:10-23`()

---

## 4. Eight-Type Review Attribution

SOP 1.6 classifies negative reviews into 8 attribution classes to pinpoint root cause and responsibility:

| # | Attribution Type     | Characteristics                     | Responsible Party          | Repair Team Action          |
|---|---------------------|------------------------------------|----------------------------|----------------------------|
| 1 | **Misunderstanding** ⭐ | Product OK, description unclear    | Our team (Listing)         | Modify listing text/pictures |
| 2 | Product Quality     | Actual defects/problems             | Supplier / Our team        | Replace/improve product     |
| 3 | Parameter Mismatch  | Description differs from reality    | Our team                   | Correct parameter text      |
| 4 | Missing Accessories | Buyer expected certain accessories  | Our team (packaging list)  | Add explicit pack list info |
| 5 | Slow Shipping      | Logistics delay                     | Logistics / Our team       | Adjust shipping promise     |
| 6 | Usage Difficulties | Complex to use, unclear manual      | Our team (manual/listing)  | Add clearer guidance images |
| 7 | Poor After-Sales   | Slow or bad customer service        | Our team                   | Improve service scripts      |
| 8 | Damage/Fault/Return | Transport damage or product faults  | Logistics / Supplier       | Better packing, product QA  |

### Why treat misunderstanding separately?

| Aspect           | Misunderstanding          | Other 7 Types           |
|------------------|--------------------------|------------------------|
| Fix possible by text change | Yes (one sentence change) | No (product/logistics fix needed) |
| Repair cost      | Nearly zero               | High (supplier/logistics teams)|
| Repair cycle    | Immediate effect          | Weeks to months          |
| ROI              | Highest                   | Decreases successively  |

The review agent prioritizes misunderstanding detection because it offers the highest ROI and fastest impact by fine-tuning listing content rather than heavy operational repairs.

### Judging a misunderstanding

- If the product matches description fully and works correctly, but the buyer's expectation differs (due to unclear textual/image info), this is a misunderstanding.
- Example: Buyer expects a "long cable" but product includes only a short cable as described → Misunderstanding.
- Conversely, if the product has a defect or description error → Classify as defect or parameter mismatch.

Sources: `Agents/07_Review_Analysis_Agent/README.md:69-101` `Agents/07_Review_Analysis_Agent/prompts/00_system.md:28-39`()

---

## 5. Implementation Details

### Key Prompt Files

| File                                | Purpose                                      |
|------------------------------------|----------------------------------------------|
| `00_system.md`                     | Defines agent role, 8-type attribution, compliance constraints (C1–C5), linguistic style, input contract. |
| `01_classify_and_attribute.md`     | Step 1–3: Review classification (pos/neg), 8-type attribution, selling point frequency & sentiment ranking; also produces summary and compliance check. |
| `02_misunderstanding_detector.md` | Step 4–6: Misunderstanding detection, detail-page patch suggestion drafting, forbidden words extraction, repair priority evaluation, optional customer service wording. |

### Input Contract Validation

- Requires presence of:
  - `spec_table` for parameter validation.
  - `package_content` for missing accessory checks.
  - `usage_scope` and `warranty` for usage and after-sales analysis.
  - Raw reviews with text, rating, has_image flags.
  - Existing listing description and image plan.
- Missing critical fields leads to `[INPUT_MISSING]` output to avoid false conclusions.

### Classification and Attribution Logic

- Reviews are segmented into positive (4-5 stars), neutral (3 stars), negative (1-2 stars).
- Negative reviews are attributed to one of the 8 types based on key phrase detection and structured cross-check with product and listing data.
- Frequency and sentiment strength (strong, medium, weak) are scored to rank selling points.
- Misunderstandings are split out due to their repairability by textual changes only.

### Misunderstanding Detection

- For each misunderstanding-type negative review:
  - Analyze complaint specifics.
  - Locate corresponding listing section or image slot.
  - Classify explanation as:
    - Missing: Item not mentioned anywhere.
    - Unclear: Mentioned but buried or in fine print.
    - Buyer overlooked: Clearly stated but buyer misunderstood.
- Suggest corresponding repair action:
  - Add new statement.
  - Promote mention to prominent notice section.
  - Replace textual explanation with visual (graphical) depiction.
- Generate exact phrasings in target market language, ready for direct listing insertion.

### Forbidden Words Identification

- Extract any parameter claims that are repeatedly complained about as mismatches.
- Add these as `forbidden_words_candidates` to prevent future misleading marketing.
- This guards against SEO-driven falsely inflated claims.

### Output Structure

The final output `output_review_insights.md` includes:

- Data overview and sample size adequacy.
- Positive review insights (reasons for satisfaction, functional mentions).
- Negative review eight-type attribution counts and details.
- Misunderstanding review detailed judgement and fix suggestions.
- Forbidden words candidate list.
- Selling point rankings with mention counts and sentiment.
- Optional competitor comparisons.
- Answers to 7 critical SOP questions.
- Compliance check summary.
- Flags for further action (need to add packaging clarity images, scene limitation images).
- Key metrics for follow-up validation (fixable rate, misunderstanding count).

All these outputs feed back into agents `03 Listing Creative`, `04 Product Image`, and `05 Product Video` for iterative product listing improvement.

Sources:  
- `Agents/07_Review_Analysis_Agent/prompts/00_system.md:1-158`  
- `Agents/07_Review_Analysis_Agent/prompts/01_classify_and_attribute.md:1-268`  
- `Agents/07_Review_Analysis_Agent/prompts/02_misunderstanding_detector.md:1-203`  
- `Agents/07_Review_Analysis_Agent/templates/output_review_insights.md:1-274`  
- `Agents/07_Review_Analysis_Agent/templates/input_review_batch.md:1-138`  

---

## 6. Example Workflow: Review to Detail-Page Patch

```mermaid
flowchart TD
  R["Input: Batch of raw reviews + product data"] --> S00["00_system.md"]
  S00 --> S01["01_classify_and_attribute.md"]
  S01 --> S02["02_misunderstanding_detector.md"]

  S01 --eight-type_attribution--> S02
  S01 --selling_points_ranked + forbidden_words_candidates--> Output["output_review_insights.md"]
  S02 --misunderstanding_diagnosis + patch_suggestions--> Output

  Output --> Listing["03 Listing Creative Agent"]
  Output --> Images["04 Product Image Agent"]
  Output --> Video["05 Product Video Agent"]
  style R fill:#f9f,stroke-width:1px,stroke:#333
  style S00 fill:#bbf,stroke-width:1px,stroke:#333
  style S01 fill:#bbf,stroke-width:1px,stroke:#333
  style S02 fill:#bbf,stroke-width:1px,stroke:#333
  style Output fill:#bfb,stroke-width:1px,stroke:#333
  style Listing fill:#fbf,stroke-width:1px,stroke:#333
  style Images fill:#fbf,stroke-width:1px,stroke:#333
  style Video fill:#fbf,stroke-width:1px,stroke:#333
```

This diagram illustrates the three main prompt steps intake review batches and metadata, producing actionable output that propagates to respective downstream agents for content updates and compliance enforcement.

Sources: `Agents/07_Review_Analysis_Agent/README.md:40-63` `Agents/07_Review_Analysis_Agent/prompts/01_classify_and_attribute.md:180-248` `Agents/07_Review_Analysis_Agent/prompts/02_misunderstanding_detector.md:168-187` `Agents/07_Review_Analysis_Agent/templates/output_review_insights.md:230-263`  

---

## 7. Integration to Codebase and Agents

The Review Analysis Agent is implemented as a set of LLM prompt template files inside:

```
Agents/07_Review_Analysis_Agent/
  ├─ README.md                           # Agent overview & SOP narrative
  ├─ prompts/
  │    ├─ 00_system.md                  # Agent role and compliance guard
  │    ├─ 01_classify_and_attribute.md # Review classification & selling point ranking
  │    └─ 02_misunderstanding_detector.md # Misunderstanding detection & patch sugg.
  ├─ templates/
  │    ├─ input_review_batch.md         # Input contract template for batch import
  │    └─ output_review_insights.md     # Output report template for insights delivery
  └─ examples/
       └─ electric_scooter_reviews.md  # Concrete real-world use case example
```

### Code Entity and Natural Language Bridge

```mermaid
graph TB
  subgraph "Natural Language Space"
    NL_R["Raw Reviews (Portuguese / Spanish)"]
    NL_P["Product Data (spec_table, package_content, usage_scope)"]
    NL_LD["Listing Description + Images"]
    NL_Rev["Review Analysis Tasks (8-type attribution, misunderstanding detection, selling point ranking)"]
    NL_Out["Suggestion Outputs (Patch suggestions, forbidden words)"]
  end

  subgraph "Code Entity Space"
    F_RD["Agents/07_Review_Analysis_Agent/templates/input_review_batch.md"]
    P_00["Agents/07_Review_Analysis_Agent/prompts/00_system.md"]
    P_01["Agents/07_Review_Analysis_Agent/prompts/01_classify_and_attribute.md"]
    P_02["Agents/07_Review_Analysis_Agent/prompts/02_misunderstanding_detector.md"]
    F_Out["Agents/07_Review_Analysis_Agent/templates/output_review_insights.md"]
  end

  NL_R --> F_RD
  NL_P --> F_RD
  NL_LD --> F_RD
  F_RD --> P_00 --> P_01 --> P_02 --> F_Out
  F_Out --> NL_Out
```

This diagram maps the natural language inputs and outputs to concrete prompt and template files that realize the Review Analysis Agent in code. The input batch template encodes the natural language raw reviews plus product/listing data into structured prompt inputs. The staged prompts process sequentially the classification, misunderstanding detection, and compile an output insight report template consumed by downstream agents.

Sources: Entire folder content above.

---

## 8. Real-World Case Study: Electric Scooter Reviews

The example in `examples/electric_scooter_reviews.md` illustrates:

- **Sample Size:** 128 reviews; positive = 81.2%, negative = 10.2%.
- **Top Positive Selling Points:** Climbing ability (36%), folding convenience (29.8%), shock absorption (26%).
- **Negative Attribution:** 38.5% misunderstanding-type negative reviews; 23.1% parameter mismatch; others distributed among missing accessories, shipping, usage difficulties.
- **Key Finding:** Largest selling point (climbing ability) is also the largest misunderstanding source (expectation that it climbs all slopes).
- **Actionable Insight:** Add precise usage limitations to listing (e.g., "Recommended for mild inclines"), enhancing description precision to maintain selling points while reducing complaints.
- **Overall:** 84.6% of negative reviews are repairable by text/visual corrections alone — aligning with the agent design.

This case validates the theoretical framework, showing the power of systematic review analysis to quantify and prioritize actionable improvements with relatively low repair cost.

Sources: `Agents/07_Review_Analysis_Agent/examples/electric_scooter_reviews.md`()

---

## 9. Compliance and Ethical Boundaries

Aligned with SOP 3.7 and compliance guard in `00_system.md`, the Review Analysis Agent enforces strict ethical principles:

| Prohibited Practice                  | Handling in Agent                                |
|------------------------------------|-------------------------------------------------|
| Organized mass reporting of negative reviews to remove them | Disabled; only individual valid violation reports allowed |
| Incentivizing review removal using refunds or compensation | Removed from agent capabilities                   |
| Using false claims to explain parameter mismatches ("manual packaging error") | Removed; agent insists on truthful corrections    |
| Judging authenticity of reviews (fake vs real) | Agent does not judge; only describes text features |
| Disclosing buyer personal info | All buyer info anonymized before processing      |

The agent explicitly refuses to generate content that violates these principles, focusing instead on constructive and compliant listing improvement suggestions.

Sources: `Agents/07_Review_Analysis_Agent/README.md:146-160` `Agents/07_Review_Analysis_Agent/prompts/00_system.md:117-140`  

---

## 10. Limitations

- Sample size below 20 reviews will trigger "sample insufficient" warnings; frequency-based ranking is unreliable then.
- Cannot verify authenticity of reviews; relies solely on text content.
- Informal language and spelling errors in Portuguese/Spanish can reduce classification accuracy.
- May not capture deleted or censored reviews due to platform moderation.

Users should interpret results accordingly, with a focus on majority trends rather than isolated comments.

Sources: `Agents/07_Review_Analysis_Agent/README.md:163-173`()

---

# Appendix: Summary Table of Key Files

| File Path                                   | Role                                      |
|---------------------------------------------|-------------------------------------------|
| `Agents/07_Review_Analysis_Agent/README.md`| Agent concept overview, SOP mapping, workflow narrative |
| `Agents/07_Review_Analysis_Agent/prompts/00_system.md`                | Agent system prompt: role, compliance, 8-type attribution definitions |
| `Agents/07_Review_Analysis_Agent/prompts/01_classify_and_attribute.md`| Review classification, attribution, selling point ranking |
| `Agents/07_Review_Analysis_Agent/prompts/02_misunderstanding_detector.md` | Misunderstanding detection, patch drafting, forbidden words extraction |
| `Agents/07_Review_Analysis_Agent/templates/input_review_batch.md`    | Input format template for batch review import and metadata |
| `Agents/07_Review_Analysis_Agent/templates/output_review_insights.md` | Standardized output report template |
| `Agents/07_Review_Analysis_Agent/examples/electric_scooter_reviews.md` | Real-world analysis example illustrating agent usage |

---

# Summary

The **07 Review Analysis Agent** serves as an analytical bridge transforming unstructured multilingual customer reviews into structured, actionable insights. It tightly integrates with upstream metadata and downstream creative agents to form a closed-loop iterative improvement system grounded firmly in SOP compliance and ethical online selling practices. Its layered modular design—spanning system role definition, comprehensive classification, misunderstanding detection, and suggestion generation—maximizes ROI for correcting product listings and enhances conversion effectiveness while minimizing costly operational fixes.

Sources: All files under `Agents/07_Review_Analysis_Agent/` discussed above.

---

# Page: Shared Templates and Case Studies

# Shared Templates and Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples/README.md](Examples/README.md)
- [Templates/README.md](Templates/README.md)

</details>



This page provides a high-level overview of the shared templates used across different agent modules and presents the end-to-end case studies that demonstrate the toolkit's capabilities. These sections are crucial for understanding how different modules interact and how the entire workflow functions in practical scenarios.

## Cross-Module Templates

The `Templates/` directory houses templates that are designed for use by multiple agent modules, serving as crucial communication contracts and standardized formats. Unlike templates specific to a single agent (found within each agent's `templates/` subdirectory), these cross-module templates ensure consistency and interoperability across the toolkit [Templates/README.md:17-22]().

The primary cross-module templates include:
*   `product_brief_template.md`: This template acts as the standard intermediate output and communication contract between the `03 Listing Creative Agent`, `04 Product Image Agent`, and `05 Product Video Agent` [Templates/README.md:7, 27-33](). It defines essential fields like `core_selling_point` and `forbidden_words`, which are critical for downstream modules. If these fields are empty, downstream modules are designed to halt execution and report an error, preventing speculative processing [Templates/README.md:35-36]().
*   `keyword_analysis_template.md`: Used for the three-list keyword analysis as described in SOP 1.8, primarily by the `03 Listing Creative Agent`, potentially receiving input from the `01 Market Research Agent` [Templates/README.md:8]().
*   `cost_pricing_template.md`: This template outlines the pricing calculation model (SOP 1.9 / 3.2) and is utilized by the `02 Product Strategy Agent` [Templates/README.md:9]().
*   `output_qa_checklist.md`: A general self-inspection checklist for deliverables, applicable across all modules [Templates/README.md:10]().

For details on each template's structure and usage, see [Cross-Module Templates](#4.1).

Sources:
*   `Templates/README.md`

## End-to-End Case Studies

The `Examples/` directory contains comprehensive case studies that demonstrate the toolkit's full capabilities by chaining multiple agent modules together [Examples/README.md:3](). These examples go beyond single-module demonstrations (which are found within each agent's `examples/` subdirectory) to illustrate complete workflows [Examples/README.md:5]().

The toolkit features three primary end-to-end case studies:

1.  **Electric Scooter (Patinete Elétrico 500W)**: This case study showcases a full-chain integration from `03 Listing Creative` to `04 Product Image` to `05 Product Video` for both Shopee BR and Mercado Livre. It highlights cross-platform title compression and parameter consistency across modules [Examples/README.md:13](). This example also demonstrates the full pre-chain from `01 Market Research` to `02 Product Strategy` [Examples/README.md:21-26]().
2.  **Thermal Bag (Bolsa Térmica)**: This case study focuses on an "iterate mode" scenario, demonstrating a closed-loop revision process for when advertising performance is poor [Examples/README.md:14]().
3.  **Closed Loop**: This advanced case study illustrates a complete diagnostic, feedback, and re-testing loop involving `03 Listing Creative`, `06 Advertising Optimization`, `04 Product Image`, and `07 Review Analysis` [Examples/README.md:15]().

The case studies are structured to include product background, market analysis, AI processing flow, generated results, optimization suggestions, and crucially, the fields delivered to downstream modules to ensure reproducibility [Examples/README.md:56-66]().

For a detailed walkthrough of each case study, see [End-to-End Case Studies](#4.2).

Sources:
*   `Examples/README.md`

---

# Page: Cross-Module Templates

# Cross-Module Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Templates/README.md](Templates/README.md)
- [Templates/cost_pricing_template.md](Templates/cost_pricing_template.md)
- [Templates/keyword_analysis_template.md](Templates/keyword_analysis_template.md)
- [Templates/output_qa_checklist.md](Templates/output_qa_checklist.md)
- [Templates/product_brief_template.md](Templates/product_brief_template.md)

</details>



This page details the templates that serve as crucial inter-module contracts and shared resources within the AI Cross-Border Ecommerce Agent Toolkit. These templates are designed to ensure consistency, reduce ambiguity, and streamline the hand-off between different agent modules. They include the `product_brief_template` which acts as a central data interface, as well as templates for keyword analysis, cost/pricing calculations, and a comprehensive QA checklist.

## Shared Template Overview

The `Templates/` directory houses templates that are not bound to a specific agent but are shared across multiple modules [Templates/README.md:1-4](). This contrasts with templates found within individual agent directories (e.g., `Agents/04_Product_Image/templates/input_image_brief.md`), which are module-specific [Templates/README.md:14-20](). The rule is that if a template is used by two or more agents, it resides in the top-level `Templates/` directory [Templates/README.md:22]().

The key shared templates are:

| File | Purpose | Primary Users |
|---|---|---|
| [`product_brief_template.md`](Templates/product_brief_template.md) | Standard intermediate product – communication contract between modules | 03 Listing Creative, 04 Product Image, 05 Product Video |
| [`keyword_analysis_template.md`](Templates/keyword_analysis_template.md) | Keyword three-list analysis table (SOP 1.8) | 03 Listing Creative (upstream can be 01 Market Research) |
| [`cost_pricing_template.md`](Templates/cost_pricing_template.md) | Pricing calculation model (SOP 1.9 / 3.2) | 02 Product Strategy (Phase 2) |
| [`output_qa_checklist.md`](Templates/output_qa_checklist.md) | Delivery self-inspection checklist (printable version) | All modules |

Sources:
- [Templates/README.md:1-10]()

## Product Brief Template: The Inter-Module Contract

The `product_brief_template.md` serves as the standard intermediate product and the communication contract between the 03 Listing Creative, 04 Product Image, and 05 Product Video modules [Templates/README.md:7](). It defines a structured data interface to prevent misinterpretation and ensure consistency across creative outputs [Templates/product_brief_template.md:8-26]().

### Data Flow and Contract Enforcement

The 03 Listing Creative Agent produces the `product_brief`, which is then consumed by the 04 Product Image Agent and 05 Product Video Agent [Templates/README.md:28-32]().

**Product Brief Data Flow**
```mermaid
graph TD
    A[03 Listing Creative Agent] --> B{product_brief_template.md};
    B --> C[04 Product Image Agent];
    B --> D[05 Product Video Agent];
```

Sources:
- [Templates/README.md:28-32]()
- [Templates/product_brief_template.md:3-5]()

### Key Fields and Blocking Rules

The `product_brief_template` defines several fields, categorized as mandatory (blocking) and optional [Templates/product_brief_template.md:31-58]().

**Mandatory (Blocking) Fields:**
These fields are critical for downstream modules. If any of the bolded fields are empty, the 04 and 05 agents *must* refuse to execute and report an error, rather than attempting to infer values [Templates/README.md:35-36](), [Templates/product_brief_template.md:47-48]().

| Field | Type | Definition | Producer | Consumer |
|---|---|---|---|---|
| `product_name` | string | Product common name (target language) | Human | 03/04/05 |
| `target_market` | string | Target market | Human | 03/04/05 |
| `platform` | enum | Target platform | Human | 03/04/05 |
| **`core_selling_point`** | string | **One-sentence main selling point**, must be verifiable | 03 | **04/05** |
| **`secondary_points[]`** | array | 3-5 secondary selling points | 03 | **04/05** |
| **`spec_table`** | object | Parameter table (sole source of numerical values) | Human → 03 validation | **04/05** |
| **`forbidden_words[]`** | array | List of forbidden words | 03 (compliance scan) | **04/05** |
| **`usage_scope_confirmed[]`** | array | Confirmed applicable scenarios | Human → 03 confirmation | **04/05** |
| `package_content[]` | array | Package contents (including "what's not included") | Human | 04 |
| `warranty` | string | Warranty information | Human | 04/05 |

Sources:
- [Templates/product_brief_template.md:33-46]()
- [Templates/README.md:35-36]()

**Optional Fields:**

| Field | Type | Definition | Purpose |
|---|---|---|---|
| `title_final` | string | Final title | 05's ending CTA |
| `keyword_classified` | object | Seven-category keyword classification results | 04 main image selling points, 05 subtitle embedding |
| `visual_tone_hint` | string | Visual tone hint | 04/05 style consistency |
| `review_insights[]` | array | Review attribution | 03's notes section, 05's scenario selection |
| `brand_authorization[]` | array | Authorized brands | Compliance interception benchmark |

Sources:
- [Templates/product_brief_template.md:51-58]()

### Product Brief Template Structure

The `product_brief_template.md` is structured in YAML format, facilitating machine readability and clear definition of data types.

```yaml
# ─────────────────────────────────────────────
# PRODUCT BRIEF · 模块间通信契约
# ─────────────────────────────────────────────
meta:
  brief_id: ""                 # 便于追踪，如 PB-20261013-001
  created_at: ""               # YYYY-MM-DD
  source_agent: "03-Listing-Creative"
  version: "v0.1"

# ── 基础信息 ──
identity:
  product_name*: ""
  product_name_local: ""       # 目标市场语言版本
  category*: ""
  platform*: ""                # shopee | mercadolivre | amazon | tiktokshop | shopify
  target_market*: ""

# ── 核心输出（下游阻塞项）──
core:
  core_selling_point*: ""      # 一句话，必须可验证
  secondary_points*: []        # 3–5 条
  usage_scope_confirmed*: []   # 场景白名单

# ── 参数（唯一数值来源）──
params:
  spec_table*: {}              # 所有输出中的数值都必须来自这里
  package_content*: []
  warranty*: ""

# ── 合规 ──
compliance:
  forbidden_words*: []
  brand_authorization: []
  certifications: []           # ⚠️ 仅填实际持有的

# ── 视觉与关键词 ──
creative:
  keyword_classified: {}
  title_final: ""
  visual_tone_hint: ""

# ── 评论洞察 ──
insights:
  review_insights: []
  # - type: 误解型 | 质量型 | 物流型 | 参数型
  #   content: ""
  #   action: ""
```

Sources:
- [Templates/product_brief_template.md:63-111]()

### Usage and Data Consistency Checks

The 03 Listing Creative Agent generates the `product_brief` by extracting relevant fields after running `02_description_builder.md` and `03_compliance_guard.md` [Templates/product_brief_template.md:117-119](). Downstream agents (04 and 05) perform a dependency check, halting execution if any mandatory fields are missing [Templates/product_brief_template.md:122-137]().

A crucial step is the cross-module data consistency check after all three modules have run. This involves comparing key fields like `core_selling_point`, `spec_table` parameters, `forbidden_words` count, and `visual_tone_hint` across the outputs of 03, 04, and 05 to prevent "parameter drift" [Templates/product_brief_template.md:140-152]().

**Product Brief Consistency Check**
```mermaid
graph TD
    subgraph "03 Listing Creative Agent"
        A[Generate product_brief]
    end

    subgraph "04 Product Image Agent"
        B{Read product_brief};
        C{Check Blocking Fields};
        D[Generate Image Prompts];
    end

    subgraph "05 Product Video Agent"
        E{Read product_brief};
        F{Check Blocking Fields};
        G[Generate Video Script];
    end

    A --> B;
    A --> E;

    C -- "Blocking fields missing" --> H[Error: UPSTREAM_MISSING];
    F -- "Blocking fields missing" --> H;

    D --> I[Output Image Pack];
    G --> J[Output Video Pack];

    subgraph "Post-Processing"
        K[Cross-Module Consistency Check];
    end

    I --> K;
    J --> K;
    A --> K;
```

Sources:
- [Templates/product_brief_template.md:117-152]()

## Keyword Analysis Template

The `keyword_analysis_template.md` is the standard working draft for SOP 1.8, focusing on keyword analysis [Templates/keyword_analysis_template.md:1-3](). It emphasizes analyzing three distinct keyword lists (search volume, supply-demand ratio, and growth rate) separately before cross-referencing them [Templates/keyword_analysis_template.md:8-21]().

### Three-List Analysis

The template guides the user to populate three lists, each containing 30 keywords:
1.  **Search Volume Top 30**: Reflects demand scale [Templates/keyword_analysis_template.md:29-34]().
2.  **Supply-Demand Ratio Top 30**: Indicates competition intensity [Templates/keyword_analysis_template.md:36-41]().
3.  **Growth Rate Top 30**: Shows trend (rising or falling demand) [Templates/keyword_analysis_template.md:43-48]().

The template stresses that keywords appearing in all three lists represent significant opportunities ("需求大 + 竞争有空间 + 还在增长") [Templates/keyword_analysis_template.md:20-21]().

### High-Frequency Keyword Extraction and Classification

Keywords from the three lists are broken down into root words, and their occurrences across the lists are tallied to identify high-priority terms [Templates/keyword_analysis_template.md:51-63]().

**Keyword Root Extraction Example:**
`Patinete Elétrico Adulto` is broken into `Patinete`, `Elétrico`, `Adulto` [Templates/keyword_analysis_template.md:61-62]().

The template then categorizes keywords into seven types as defined by the SOP [Templates/keyword_analysis_template.md:65-76]():
*   **核心词 (Core words)**: What the product is.
*   **参数词 (Parameter words)**: Power, weight capacity, volume, etc.
*   **人群词 (Audience words)**: For adults, children, men, women.
*   **功能词 (Feature words)**: With seat, foldable, shock absorption.
*   **场景词 (Scenario words)**: Commuting, off-road, urban travel.
*   **配件词 (Accessory words)**: Motor, battery, seat, helmet.
*   **风险词 (Risk words)**: Brand names, infringing terms, misleading parameters, platform sensitive words [Templates/keyword_analysis_template.md:75-84](). These are explicitly marked as `forbidden_words`.

### Title Combination and Keyword Placement

The template provides a formula for combining keywords into titles [Templates/keyword_analysis_template.md:88-91]() and requires generating 2-3 alternative titles with different focuses [Templates/keyword_analysis_template.md:109-115](). It also specifies where different keyword types should be placed within the listing (title, description sections, tags, ad targeting) [Templates/keyword_analysis_template.md:119-128]().

Sources:
- [Templates/keyword_analysis_template.md:1-128]()

## Cost and Pricing Template

The `cost_pricing_template.md` provides a detailed model for calculating product pricing based on SOP 1.9 and 3.2 [Templates/cost_pricing_template.md:1-3](). It moves beyond general guidelines to provide explicit formulas for calculating selling price, breakeven point, and minimum profit margin [Templates/cost_pricing_template.md:23-49]().

### SOP Pricing Rules

The template outlines key pricing rules from the SOP:

| Item | Rule (SOP Original Text) |
|---|---|
| Large item gross margin | **30–35%** |
| Small item gross margin | **25–30%** |
| Ad cost percentage | Large items **~5%** / Small items **5–10%** |
| Return loss | **2%** |
| Platform commission | Check by category (Mercado Livre common 8–16%) |
| Last-mile logistics | Measure by actual product |
| Warehouse operation fee | By product size tier |
| Price adjustment rhythm | **Early stage can slightly reduce gross profit to build weight, then raise after weight is established** |

Sources:
- [Templates/cost_pricing_template.md:10-20]()

### Core Formulas

The template provides the following core formulas:

**Selling Price Formula (P):**
```
        产品成本 + 尾程物流 + 仓库操作费
P = ─────────────────────────────────────────
      1 − 佣金率 − 广告率 − 退货损耗率 − 目标毛利率
```
This formula accounts for commission, advertising, return loss, and target gross profit as percentages of the selling price, ensuring they are correctly subtracted from 1 in the denominator [Templates/cost_pricing_template.md:27-31]().

**Breakeven Price (P₀):**
The absolute minimum price where gross profit is 0. Selling below this price results in a loss per order [Templates/cost_pricing_template.md:35-44]().
```
          产品成本 + 尾程物流 + 仓库操作费
P₀ = ─────────────────────────────────────
            1 − 佣金率 − 广告率 − 退货率
```

**Minimum Gross Profit Price (Pmin):**
```
Pmin = P₀ 的公式，但分母再减去「可接受的最低毛利率」
```

Sources:
- [Templates/cost_pricing_template.md:27-49]()

### SKU Structured Pricing

Based on SOP 3.2, the template details a structured pricing approach for SKUs, where each SKU plays a specific role:

| SKU Role | Price Positioning | Gross Margin | Function |
|---|---|---|---|
| **Low-end traffic driver** | Lowest price, near breakeven | **Thinnest** (5–8 points below target) | Accelerate ad efficiency, increase CTR |
| **Main push item** | Target price | Target gross margin | Responsible for conversions |
| **High-end item** | 20–40% higher than main push | Higher | Increase average order value |
| **Bundle item** | Usually most expensive | **Highest** | Increase profit |

A critical check is that even low-end traffic drivers *must* be priced above the breakeven line (P₀) [Templates/cost_pricing_template.md:147-170]().

Sources:
- [Templates/cost_pricing_template.md:147-170]()

### Pricing Calculation Flow
```mermaid
graph TD
    A[SOP Pricing Rules] --> B[Input Product Costs & Fees];
    B --> C[Input Target Market Rates];
    C --> D[Calculate Selling Price P];
    C --> E[Calculate Breakeven Price P0];
    C --> F[Calculate Minimum Gross Profit Price Pmin];
    D --> G[Validate P against P0 and Pmin];
    E --> G;
    F --> G;
    G --> H[Define SKU Roles and Pricing Strategy];
    H --> I[Apply SKU Pricing Examples];
    I --> J[Final Self-Check];
```

Sources:
- [Templates/cost_pricing_template.md:10-142]()

## QA Checklist Template

The `output_qa_checklist.md` is a condensed, printable version of the comprehensive `docs/04_Result_Checklist.md` [Templates/output_qa_checklist.md:1-3](). It provides a series of checkboxes for self-inspection of deliverables across all modules before publishing.

The checklist is divided into several sections:

*   **A. General (Cross-Module)**: Covers language, units, numerical consistency, brand names, absolute terms, promotional info, and completeness [Templates/output_qa_checklist.md:10-20]().
*   **B. 03 Listing Creative**: Specific checks for title length, structure, alternatives, description structure, keyword classification, and compliance scan results [Templates/output_qa_checklist.md:23-48]().
*   **C. 04 Product Image**: Checks for image content division, main image compliance (ML/Shopee), prompt quality, text limits, parameter consistency, negative prompts, and ethical considerations [Templates/output_qa_checklist.md:51-64]().
*   **D. 05 Product Video**: Covers video length, "hook" content, storyboard details, AI video prompts, voiceover script, subtitles, CTA, BGM, and visual compliance [Templates/output_qa_checklist.md:67-79]().
*   **E. Cross-Module Consistency (03 → 04 → 05)**: Ensures alignment of selling points, parameters, forbidden words, and visual tone across creative outputs [Templates/output_qa_checklist.md:82-98](). This section includes a parameter comparison table.
*   **F. 06 Advertising Optimization**: Checks for test duration, cost structure, funnel diagnosis sequence, actionability of recommendations, ROAS calculations, and retesting strategies [Templates/output_qa_checklist.md:101-112]().
*   **G. 07 Review Analysis**: Covers review quantity, anonymization, attribution categories, distinction between misunderstanding and quality issues, repair suggestions, and forbidden word candidates [Templates/output_qa_checklist.md:115-128]().
*   **H. Closed-Loop (06 / 07 → 03 / 04)**: Guidelines for iterative improvements, including baseline data recording, single-cause changes, retest cycles, and metric alignment [Templates/output_qa_checklist.md:131-142]().
*   **I. 01 Market Analysis**: Checks for data source, sample size, configuration parsing, market concentration metrics, price band analysis, opportunity configuration, and clear distinction between data, judgment, and pending confirmations [Templates/output_qa_checklist.md:146-164]().
*   **J. 02 Product Strategy**: Verifies `decision_approved`, single main selling point, five-element conclusion, SKU cost breakdown, pricing formula correctness, net profit/breakeven ROAS per SKU, coupon strategy, and traffic driver SKU checks [Templates/output_qa_checklist.md:167-182]().
*   **K. Final Check Before Publishing**: Last-minute checks on platform rules, inventory, product eligibility, differentiation from other stores, and prompt version recording [Templates/output_qa_checklist.md:185-192]().

The checklist concludes with a mandatory signing section for execution and review, emphasizing that deliverables are not released until all items are checked [Templates/output_qa_checklist.md:195-202]().

Sources:
- [Templates/output_qa_checklist.md:1-202]()

**QA Checklist Process**
```mermaid
graph TD
    subgraph "Module Outputs"
        A[03 Listing Creative Output]
        B[04 Product Image Output]
        C[05 Product Video Output]
        D[06 Advertising Optimization Output]
        E[07 Review Analysis Output]
        F[01 Market Analysis Output]
        G[02 Product Strategy Output]
    end

    subgraph "output_qa_checklist.md"
        H[A. General Checks]
        I[B. 03 Listing Creative Checks]
        J[C. 04 Product Image Checks]
        K[D. 05 Product Video Checks]
        L[E. Cross-Module Consistency Checks]
        M[F. 06 Advertising Optimization Checks]
        N[G. 07 Review Analysis Checks]
        O[H. Closed-Loop Checks]
        P[I. 01 Market Analysis Checks]
        Q[J. 02 Product Strategy Checks]
        R[K. Final Publishing Checks]
    end

    A --> I;
    B --> J;
    C --> K;
    D --> M;
    E --> N;
    F --> P;
    G --> Q;

    A,B,C,D,E,F,G --> H;
    A,B,C --> L;
    D,E --> O;

    H,I,J,K,L,M,N,O,P,Q --> R;
    R --> S[Sign-off and Publish];
```

Sources:
- [Templates/output_qa_checklist.md:10-192]()

---

# Page: End-to-End Case Studies

# End-to-End Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples/01_Patinete_Eletrico_500W/README.md](Examples/01_Patinete_Eletrico_500W/README.md)
- [Examples/02_Thermal_Bag/README.md](Examples/02_Thermal_Bag/README.md)
- [Examples/03_Closed_Loop/README.md](Examples/03_Closed_Loop/README.md)
- [Examples/README.md](Examples/README.md)

</details>



This page provides a detailed walkthrough of three end-to-end case studies from the AI Cross-Border Ecommerce Agent Toolkit: the electric scooter 500W, the thermal bag, and a closed-loop optimization case. These examples demonstrate the practical application of the agent modules, illustrating how they interact and how feedback loops are implemented for continuous improvement. Each case study delves into the product background, market analysis, the AI processing flow, generated results, and the rationale behind specific decisions and optimizations.

## 1. Electric Scooter 500W: Full-Link End-to-End Case Study

The electric scooter case study (`Examples/01_Patinete_Eletrico_500W/README.md`[]) is a flagship example demonstrating a full-link workflow from product listing creation to image and video generation. It covers modules 03 Listing Creative, 04 Product Image, and 05 Product Video, primarily targeting the Shopee Brazil market with Mercado Livre as a comparison.

### 1.1 Product Background and Market Analysis

The product is a 500W adult electric scooter with a seat, foldable design, and dual front/rear suspension. It's positioned as a flagship product in the "Electric Mobility" category. Key category characteristics influencing the content strategy include:
*   **Numerous parameters**: Requires dedicated parameter infographics, not just a list [Examples/01_Patinete_Eletrico_500W/README.md:25-26]().
*   **Buyer concerns**: High fear of "understated weight capacity" and "exaggerated range", necessitating detailed explanations of testing conditions [Examples/01_Patinete_Eletrico_500W/README.md:27-28]().
*   **Safety risks**: Brakes, lights, night riding, making it a category with high compliance red lines [Examples/01_Patinete_Eletrico_500W/README.md:29]().
*   **Local regulations**: Specific road regulations in Brazil mean "legal to ride" claims cannot be made [Examples/01_Patinete_Eletrico_500W/README.md:30]().

Market analysis, typically handled by the 01 Market Research Agent, provides crucial insights for content creation. For this scooter, the target price range is `R$ 1.800 – R$ 2.600`, and mainstream configurations are 350–500W, 10–15Ah, 8–10 inch tires, and 100–150kg capacity. This dictates that the title must include `500W` and `150kg` to differentiate from 350W competitors [Examples/01_Patinete_Eletrico_500W/README.md:39-41](). Competitor weaknesses, such as not specifying range test conditions or suspension details, are identified as opportunities for differentiation [Examples/01_Patinete_Eletrico_500W/README.md:42-43](). High return reasons (e.g., weight/range discrepancies, assembly difficulty) inform the "Important Notes" section of the detail page [Examples/01_Patinete_Eletrico_500W/README.md:44-45]().

Sources:
* `Examples/01_Patinete_Eletrico_500W/README.md`

### 1.2 Module 03: Listing Creative

The Listing Creative module takes a YAML input including platform, market, product name, category, and a detailed `spec_table` [Examples/01_Patinete_Eletrico_500W/README.md:51-74](). It also includes `usage_scope_confirmed` and `forbidden_words` which are outputs from compliance scans [Examples/01_Patinete_Eletrico_500W/README.md:75-86]().

#### 1.2.1 Keyword Segmentation and Title Generation

Keywords are segmented into seven categories: core, parameter, audience, function, scene, accessory, and risk words [Examples/01_Patinete_Eletrico_500W/README.md:90-98](). This segmentation informs title generation. For instance, the recommended title "Patinete Elétrico Adulto 500W 150kg com Banco Dobrável e Suspensão para Mobilidade Urbana" prioritizes parameters and achieves 89/120 characters, adding "e Suspensão" as a key differentiator not present in the original SOP example [Examples/01_Patinete_Eletrico_500W/README.md:104-114](). This highlights the strategy of maximizing character space with genuine selling points rather than generic terms.

#### 1.2.2 Detail Page Structure and Compliance

The detail page is structured into seven sections, including a welcome message, core selling points, usage scenarios, detailed parameters, after-sales, important notes, and keyword tags [Examples/01_Patinete_Eletrico_500W/README.md:118-127](). The "Important Notes" section is critical, driven by `review_insights` and compliance requirements. It explicitly states testing conditions for range, maximum capacity, charging time, and local regulations for riding, as well as the need for a helmet and partial self-assembly [Examples/01_Patinete_Eletrico_500W/README.md:132-141](). These notes directly address common buyer concerns and potential return reasons.

The compliance scan results are crucial. For this scooter, 8 rules were hit, with 3 high-risk `R3` (parameter misrepresentation) violations. These were addressed by removing incorrect parameters and recording `[PARAM_DROPPED]`. The example emphasizes that `R3` hits often come from keyword tables containing competitor parameters, underscoring the necessity of `spec_table` as the single source of truth for numerical values [Examples/01_Patinete_Eletrico_500W/README.md:176-190]().

Sources:
* `Examples/01_Patinete_Eletrico_500W/README.md`

### 1.3 Module 04: Product Image

The Product Image module focuses on planning the "nine-grid" images. For the electric scooter, the main image (Image 1) is text-free for Mercado Livre but includes "500W · 150kg" for Shopee. Subsequent images detail core features, usage scenarios, parameter infographics, and a "what's in the box" diagram [Examples/01_Patinete_Eletrico_500W/README.md:197-219](). The image planning explicitly considers compliance, such as avoiding claims of "legal to ride anywhere" and ensuring the "what's in the box" image doesn't show items not included (e.g., helmet) [Examples/01_Patinete_Eletrico_500W/README.md:214-219]().

Sources:
* `Examples/01_Patinete_Eletrico_500W/README.md`

### 1.4 Module 05: Product Video

The Product Video module generates a script and storyboard. For the electric scooter, a 30-second video is planned with specific scenes: urban commuting, park leisure, and close-ups of features like the folding mechanism and suspension [Examples/01_Patinete_Eletrico_500W/README.md:223-237](). The video also incorporates compliance considerations, such as showing the rider wearing a helmet and avoiding scenes that imply off-road use or illegal riding [Examples/01_Patinete_Eletrico_500W/README.md:238-242](). The video prompt includes detailed instructions for camera angles, lighting, and music to convey the desired "urban dynamic" tone [Examples/01_Patinete_Eletrico_500W/README.md:243-250]().

Sources:
* `Examples/01_Patinete_Eletrico_500W/README.md`

## 2. Thermal Bag: Iterative Optimization Case Study

The thermal bag case study (`Examples/02_Thermal_Bag/README.md`[]) demonstrates the `iterate` mode, focusing on optimizing an existing listing based on performance data. This contrasts with the "from scratch" approach of the electric scooter. It primarily covers module 03 Listing Creative in `iterate` mode and foreshadows module 06 Advertising.

### 2.1 Problem Identification and Diagnosis

The product is a 20L thermal bag, positioned as a traffic driver. After 3 weeks on Shopee Brazil, its advertising data shows a critical issue: "exposure but no clicks." The CTR is 1.4%, significantly below the SOP benchmark of 3–5%, while conversion rate (2.1%) and add-to-cart rate (11.3%) are healthy [Examples/02_Thermal_Bag/README.md:43-47]().

This specific combination of metrics is crucial: a healthy conversion rate indicates the product itself and its price are not the problem. The issue lies "before the buyer clicks in," pointing directly to the main image and title [Examples/02_Thermal_Bag/README.md:50-52]().

The SOP's diagnostic rules for "exposure but no clicks" prioritize checking the main image, title, price display, and core selling points [Examples/02_Thermal_Bag/README.md:58-65](). For the thermal bag, the main image is identified as the primary cause due to its lack of differentiation from competitors, and the title as a secondary cause for lacking a "reason to click" [Examples/02_Thermal_Bag/README.md:61-62]().

Sources:
* `Examples/02_Thermal_Bag/README.md`

### 2.2 Iterative Input and Optimization Plan

The `iterate` mode input YAML specifies the existing title, main image description, the symptom, and constraints (e.g., not changing product positioning or price) [Examples/02_Thermal_Bag/README.md:73-91](). It also inherits `core_selling_point`, `spec_table`, `forbidden_words`, and `usage_scope_confirmed` from the initial 03 output to maintain consistency [Examples/02_Thermal_Bag/README.md:92-104]().

#### 2.2.1 Main Image Iteration (Core Change)

The core problem with the original main image was its lack of differentiation. The solution involves minimal changes:
1.  **Retain white background and product angle** to avoid a complete reshoot.
2.  **Add visual differentiation**: Place the product in a "half-open state," revealing the aluminum lining and a chilled drink.
3.  **Add a selling point text overlay**: `8h de conservação` (8 hours of insulation), directly from the `core_selling_point` [Examples/02_Thermal_Bag/README.md:116-126]().

This approach aims to answer "what is this" and "what can it do" simultaneously, and to bring a key differentiator from the detail page directly to the main image, which is the most direct way to improve CTR [Examples/02_Thermal_Bag/README.md:131-133]().

The detailed image prompt for the iterated main image includes `[SUBJECT]`, `[MATERIAL]`, `[COMPOSITION]`, `[LIGHTING]`, `[BACKGROUND]`, `[STYLE]`, and `[PARAMETERS]` sections [Examples/02_Thermal_Bag/README.md:137-160](). Crucially, the negative prompt explicitly forbids `melted ice, water puddle, wet fabric` because the product is water-resistant, not fully waterproof, preventing misleading visuals [Examples/02_Thermal_Bag/README.md:163-171]().

#### 2.2.2 Title Micro-Adjustment

In `iterate` mode, title changes are minimal. The principle is that if conversion is healthy, the title is already attracting the right audience; the problem is click-through. The original title `Bolsa Térmica 20L Impermeável para Delivery e Supermercado com Alça Reforçada` (77 characters) is updated to `Bolsa Térmica 20L Impermeável 8 Horas de Conservação para Delivery e Supermercado` (81 characters) [Examples/02_Thermal_Bag/README.md:178-180](). The key change is adding `8 Horas de Conservação` (a core differentiator) and removing `com Alça Reforçada` (a secondary feature) [Examples/02_Thermal_Bag/README.md:182-184]().

#### 2.2.3 Explicitly Unchanged Parts

A critical aspect of `iterate` mode is explicitly stating what *not* to change. For the thermal bag, the detail page, price, video, other 8 images, and SKU structure remain untouched because their performance metrics (conversion, add-to-cart) are already healthy [Examples/02_Thermal_Bag/README.md:190-195](). This prevents "fixing" parts that aren't broken and ensures clear attribution of results to specific changes [Examples/02_Thermal_Bag/README.md:197-198]().

Sources:
* `Examples/02_Thermal_Bag/README.md`

### 2.3 SOP 3.6's Additional Advice and Verification

SOP 3.6 also suggests that changing the main image can "unblock" advertising campaigns that are not spending or getting exposure [Examples/02_Thermal_Bag/README.md:203-206](). This highlights the main image's high weight in the methodology, serving as both a traffic entry point and a "technical trigger" [Examples/02_Thermal_Bag/README.md:215-217]().

Verification involves comparing CTR and exposure changes after 7 days, which is the SOP's recommended testing interval [Examples/02_Thermal_Bag/README.md:223-226]().

Sources:
* `Examples/02_Thermal_Bag/README.md`

## 3. Closed-Loop Optimization Case Study

The closed-loop case study (`Examples/03_Closed_Loop/README.md`[]) demonstrates how data from advertising (Module 06) and customer reviews (Module 07) feeds back into content creation (Modules 03 and 04) for continuous optimization. This is the "reason for the entire toolkit's existence" [Examples/03_Closed_Loop/README.md:14-15]().

### 3.1 Closed-Loop Mechanism

The core idea is that data review (from 06 Advertising and 07 Review Analysis) identifies symptoms, which then point to specific content elements in 03 Listing Creative or 04 Product Image for iterative modification. After changes, a re-test period (7 days for ads, 14-30 days for reviews) determines if the goal is met. If successful, scaling occurs; if not, re-diagnosis is performed without repeating the same action [Examples/03_Closed_Loop/README.md:31-65]().

**Three Disciplines of the Closed Loop**:
1.  **Change only one root cause at a time**: Avoids confounding variables [Examples/03_Closed_Loop/README.md:70-71]().
2.  **Do not touch unaffected parts**: Prevents breaking functional elements [Examples/03_Closed_Loop/README.md:72-73]().
3.  **Do not repeat the same action if unsuccessful**: Indicates the problem lies elsewhere [Examples/03_Closed_Loop/README.md:74-75]().

```mermaid
graph TD
    A[03 Listing Creative: Produce Listing] --> B{On Shelf};
    B -- "Ad Data" --> C[06 Advertising: Funnel Diagnosis, Breakeven Calc];
    B -- "Review Data" --> D[07 Review Analysis: Attribution, Misunderstanding ID];

    C -- "Symptoms -> Stage -> Object" --> E[03 (iterate): Modify Symptom-Related Parts];
    D -- "Negative Reviews -> Field -> Copy" --> E;
    E -- "Modification" --> F[Re-test: 7 Days (Ads) / 14-30 Days (Reviews)];

    F -- "Goal Met -> Scale Up" --> G[Scale Up];
    F -- "Goal Not Met -> Re-diagnose" --> C;

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
Title: "Closed-Loop Optimization Flow"

Sources:
* `Examples/03_Closed_Loop/README.md`

### 3.2 Case A: Ad-Side Feedback (Power Bank 20000mAh)

#### 3.2.1 Starting Point and First-Round Diagnosis

A 20000mAh power bank is listed with a selling price of `R$ 113,40` and a breakeven ROAS of `2,82` [Examples/03_Closed_Loop/README.md:83-86](). After 7 days of advertising, the overall CTR (2.55%) and add-to-cart rate (6.99%) are slightly low, but the **conversion rate (0.55%) is critically low**, being less than half the benchmark of >1% [Examples/03_Closed_Loop/README.md:93-96](). Consequently, the overall ROAS (1.84) is below breakeven, resulting in a net loss of `−R$ 235,56` [Examples/03_Closed_Loop/README.md:97-98]().

The core diagnosis from Module 06 is that **conversion rate is the bottleneck, not click-through rate** [Examples/03_Closed_Loop/README.md:101-102](). Any action to increase exposure or CTR before fixing conversion would only amplify losses [Examples/03_Closed_Loop/README.md:103](). This is counter-intuitive: fixing the lowest CTR group would worsen losses, while fixing conversion turns losses into profit [Examples/03_Closed_Loop/README.md:106-112]().

#### 3.2.2 First-Round Intervention

Module 06 outputs P0 actions (high priority, can be executed concurrently as they address different root causes):
1.  **Review generation**: Contact existing customers for reviews (operational, uses 07's methodology).
2.  **Lower bid for Group D**: From CPC 0.60 to 0.45 (ad backend).
3.  **Narrow matching for Group A**: From broad to exact + negative keywords (ad backend) [Examples/03_Closed_Loop/README.md:118-123]().

Two P1 actions (lower priority, feed back to content modules):
4.  **Optimize detail page sections 2 (core selling points) and 4 (parameters)**: Reframe 45W as a practical effect ("charges in 40 minutes") rather than just a parameter (feeds back to 03 iterate).
5.  **Check display of shipping and warranty information** (feeds back to 03 iterate) [Examples/03_Closed_Loop/README.md:126-130]().

A key trap is noted: narrowing matching for Group A will inevitably reduce clicks. This should not be misinterpreted as failure; the focus should be on CPA and ROAS, not click volume [Examples/03_Closed_Loop/README.md:132-136]().

#### 3.2.3 Second-Round Re-test

After 7 days, the re-test shows significant improvements:
*   Clicks decreased by 11.8% (expected).
*   Spend decreased by 23.4%.
*   Orders increased by 36.4%.
*   **Conversion rate increased by 53% to 0.843%**.
*   CPC decreased.
*   GMV increased.
*   **ROAS crossed the breakeven line, reaching 3.27**.
*   **Net contribution turned from `−R$ 235,56` to `+R$ 83,90`** [Examples/03_Closed_Loop/README.md:141-148]().

This is a "spend less, achieve more" outcome: lower spend and clicks, but higher orders and profit. Focusing solely on click volume would lead to a misjudgment of failure [Examples/03_Closed_Loop/README.md:158-160](). The case also demonstrates that amplifying exposure without fixing conversion only amplifies losses [Examples/03_Closed_Loop/README.md:162-171]().

Sources:
* `Examples/03_Closed_Loop/README.md`

### 3.3 Case B: Review-Side Feedback (Electric Scooter)

#### 3.3.1 Starting Point and Third-Round Diagnosis

The electric scooter listing (from the first case study) already included "Important Notes" to proactively address three common negative reviews (weight capacity, range, assembly) [Examples/03_Closed_Loop/README.md:178-180](). After accumulating 128 reviews, Module 07 Review Analysis is used for diagnosis.

Key findings from Module 07:
*   81.2% positive rating.
*   13 negative reviews (10.2%).
*   **5 "misunderstanding" type negative reviews (38.5% of negatives)**.
*   **11 "fixable" negative reviews (84.6% of negatives)** [Examples/03_Closed_Loop/README.md:187-191]().

**Finding 1: 84.6% of negative reviews are copy-related issues.** These are "fixable" with near-zero cost and immediate effect, contrasting with logistics or damage issues that take weeks or months to resolve. The correct sequence is to fix copy issues first [Examples/03_Closed_Loop/README.md:195-203]().

**Finding 2: The biggest selling point is also the biggest source of misunderstanding.** "Climbing ability" is the top-ranked selling point (38 mentions) but also has one "misunderstanding" negative review (expecting it to climb steep slopes) [Examples/03_Closed_Loop/README.md:206-209](). This highlights a pattern: the more a selling point is emphasized, the higher buyer expectations are, leading to a greater potential for disappointment. The solution is not to weaken promotion but to add boundaries. For example, Image 2 could state `Motor 500W` with small text `Indicado para ladeiras leves` (suitable for gentle slopes) to manage expectations while retaining the selling point [Examples/03_Closed_Loop/README.md:211-218]().

#### 3.3.2 Third-Round Intervention

Module 07 outputs feedback actions:
1.  **Update packaging list image (04 iterate)**: Add `Não incluso: capacete, bomba de ar` (not included: helmet, air pump) to address 2 negative reviews.
2.  **Add 5 boundary explanations to section 6 of the detail page (03 iterate)**: Cover single-person use, gentle slopes, 18kg weight, light usage, and warranty period to address 5 negative reviews [Examples/03_Closed_Loop/README.md:223-226]().

Sources:
* `Examples/03_Closed_Loop/README.md`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/01_Market_Research_Agent/prompts/00_system.md](Agents/01_Market_Research_Agent/prompts/00_system.md)
- [README.md](README.md)
- [Templates/product_brief_template.md](Templates/product_brief_template.md)
- [docs/03_Compliance_Guard.md](docs/03_Compliance_Guard.md)
- [docs/电商运营SOP总框架.pdf](docs/电商运营SOP总框架.pdf)

</details>



This page provides definitions for key domain-specific terms and abbreviations used throughout the AI Cross-Border Ecommerce Agent Toolkit codebase. Each definition includes an explanation of its meaning within the context of cross-border e-commerce operations and pointers to relevant code implementations or documentation.

## SOP (Standard Operating Procedure)

**Definition**: A detailed, step-by-step set of instructions compiled by an organization to help workers carry out routine operations. In this toolkit, the SOP refers to the 38-page internal operational manual for Shopee Brazil, which serves as the foundational knowledge base for all AI agents. The toolkit aims to translate these human-written SOPs into reproducible AI Agent workflows.

**Implementation Context**: The entire toolkit is built upon decomposing this SOP manual into modular AI agents. The `docs/00_Architecture_SOP_to_Agent.md` document details the mapping between SOP chapters and agent modules. The original SOP document is provided as `docs/电商运营SOP总框架.pdf`().

**Code Pointers**:
*   `README.md:3-3`() - Mentions "Turn cross-border ecommerce SOPs into reusable AI Agent workflows."
*   `README.md:13-13`() - Explains the purpose: "把**跨境运营 SOP 里沉淀的经验**，翻译成**可复制的 AI Agent 工作流**" (Translate the experience accumulated in cross-border operations SOPs into reproducible AI Agent workflows).
*   `README.md:30-30`() - Links to the original SOP document: `docs/电商运营SOP总框架.pdf`.
*   `docs/00_Architecture_SOP_to_Agent.md` - Details the SOP chapter to Agent module mapping.

Sources:
*   `README.md`
*   `docs/电商运营SOP总框架.pdf`

## CR3/CR10

**Definition**: Concentration Ratios. `CR-n` refers to the market share (sales volume or revenue) held by the top `n` entities (e.g., brands or sellers) in a given market or category.
*   `CR3`: The combined market share of the top 3 entities.
*   `CR10`: The combined market share of the top 10 entities.
These metrics are used to assess market concentration and competition. A high CR value indicates a concentrated market dominated by a few players, making it harder for new entrants.

**Implementation Context**: These metrics are calculated by the `01_Market_Research_Agent` using deterministic scripts and then interpreted by the LLM. The system prompt for the market research agent provides specific thresholds and considerations for using CR values. For instance, if the number of entities is less than or equal to 10, CR10 is always 100% and becomes meaningless, in which case CR3 and HHI are used instead.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:25-27`() - Defines `CR-n` as "前 n 个主体的占比（销售额或销量）" (proportion of the top n entities by sales or volume).
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:22-23`() - Specifies the rule: "⚠️ 主体数 ≤ 10 时 CR10 恒为 100%，无意义 → 改用 CR3 与 HHI" (If number of entities ≤ 10, CR10 is always 100%, meaningless → use CR3 and HHI instead).
*   `Agents/01_Market_Research_Agent/scripts/market_metrics.py` - This script is responsible for calculating these metrics from raw category data.

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## HHI (Herfindahl-Hirschman Index)

**Definition**: A measure of market concentration. It is calculated by squaring the market share of each firm in the market and then summing the results, often multiplied by 10,000. A higher HHI indicates a more concentrated market (less competition), while a lower HHI indicates a more competitive market.

**Implementation Context**: Used in conjunction with CR3/CR10 by the `01_Market_Research_Agent` to assess seller concentration, especially when CR10 becomes unreliable due to a small number of sellers.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:28-28`() - Defines `HHI` as "赫芬达尔指数，各主体份额平方和 ×10000。越高越集中" (Herfindahl Index, sum of squares of each entity's share × 10000. Higher means more concentrated).
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:23-23`() - Mentions using HHI when CR10 is meaningless.
*   `Agents/01_Market_Research_Agent/scripts/market_metrics.py` - This script calculates the HHI.

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Price Band/Valley

**Definition**:
*   **Price Band**: A specific range of prices within a product category. The market research agent identifies optimal price bands for new product entry.
*   **Price Valley**: A low point in sales volume or average sales within a price distribution graph. The SOP suggests defining price bands "from valley to valley" to capture a relatively complete and distinct segment of the market. This helps in identifying segments with less intense competition or specific customer needs.

**Implementation Context**: The `01_Market_Research_Agent` analyzes market data to identify price bands. The system prompt explicitly instructs the agent to avoid the "highest peak" and instead look for price bands that have high sales, high average sales, profitability for the company, and less intense competition.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:29-29`() - Defines `价格带` (price band) as "由波谷切分出的价格区间，一个"相对完整的价格段"" (price interval cut by valleys, a "relatively complete price segment").
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:20-21`() - Describes the price band selection method: "从波谷到波谷划分一个相对完整的价格带" (divide a relatively complete price band from valley to valley).
*   `Agents/01_Market_Research_Agent/scripts/market_metrics.py` - This script likely contains logic to identify price distributions, peaks, and valleys.

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Implied Average Price

**Definition**: The average price calculated by dividing the total sales revenue by the total sales volume for a given product or category segment. This differs from a simple arithmetic average of listed prices as it accounts for the actual quantity sold at each price point, providing a more realistic view of the market's true transaction price.

**Implementation Context**: Used by the `01_Market_Research_Agent` to understand the actual market pricing dynamics, which is more indicative than just looking at listed prices.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:31-31`() - Defines `隐含均价` (implied average price) as "总销售额 ÷ 总销量（比算术均价更能反映真实成交价）" (Total sales revenue ÷ Total sales volume (reflects actual transaction price better than arithmetic average)).

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Single-Item Efficiency

**Definition**: A metric representing the average sales volume per product listing for a specific configuration or product type within a category. It is calculated as the total sales volume of that configuration divided by the number of listings offering that configuration. High single-item efficiency indicates that products with this configuration tend to sell well individually, suggesting strong market demand or effective product-market fit.

**Implementation Context**: Used by the `01_Market_Research_Agent` when analyzing configuration combinations. It helps identify configurations that, despite potentially having lower overall sales volume, achieve high sales per listing, indicating an opportunity.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:30-30`() - Defines `单品效率` (single-item efficiency) as "该配置的平均销量（总销量 ÷ 商品数）" (average sales of this configuration (total sales ÷ number of products)).
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:34-34`() - Mentions "平均销量高 → 单品效率高" (high average sales → high single-item efficiency) as a factor in configuration judgment.

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Category Precheck

**Definition**: An initial gatekeeping step performed by the `01_Market_Research_Agent` to determine if a product category is viable for entry based on high-level criteria. This precheck considers factors like company capabilities, cost structure, target market, platform specifics, and potential risks (e.g., high return rates, complex after-sales, intellectual property issues). If the precheck fails, further detailed market analysis is halted.

**Implementation Context**: This is the first task prompt (`01_category_precheck`) within the `01_Market_Research_Agent`. It acts as a crucial filter to prevent investing resources in unsuitable categories. The system prompt for this agent emphasizes "先问'能不能做'，再问'值不值得做'" (first ask "can it be done," then "is it worth doing").

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:6-6`() - "先问"能不能做"，再问"值不值得做"" (First ask "can it be done," then "is it worth doing").
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:135-135`() - Self-check item: "前置判断未通过时已**停止**，未继续做下游分析" (If pre-check failed, it has **stopped** and not proceeded with downstream analysis).
*   `Agents/01_Market_Research_Agent/prompts/01_category_precheck.md` - This prompt file would contain the specific logic for the category precheck.

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Risk-After Net Margin

**Definition**: The net profit margin of a product after accounting for all costs, including potential risks such as high return rates, after-sales service costs, penalties, and inventory write-offs. This concept emphasizes that for high-risk categories (e.g., electronics with high failure rates, fragile items), a higher gross margin is required to absorb these additional costs and still yield a positive net margin.

**Implementation Context**: The `01_Market_Research_Agent` considers this during the category precheck. The system prompt explicitly states that "高风险类目需要高利润承载" (high-risk categories require high profit to bear).

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:9-9`() - "高风险类目需要高利润承载" (High-risk categories require high profit to bear).
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:56-56`() - "**高风险类目需要高利润才能承载。**" (**High-risk categories require high profit to bear.**).

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Cost Floor Price

**Definition**: The minimum selling price for a product that covers all direct costs (e.g., product cost, shipping, platform fees, advertising) and potentially a minimum desired profit margin, ensuring that each sale does not result in a loss. This is a critical input for pricing strategies.

**Implementation Context**: The `02_Product_Strategy_Agent` uses cost structure information to determine pricing models and SKU roles. The `cost_structure` is an input to the `01_Market_Research_Agent` to assess profitability, and subsequently informs the `02_Product_Strategy_Agent`.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:110-110`() - `cost_structure` is a business layer input for the market research agent, used to determine "有没有利润空间" (whether there is profit margin).
*   `Templates/cost_pricing_template.md` - This template likely provides a structure for calculating the cost floor price and other pricing components.

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`
*   `Templates/cost_pricing_template.md`

## Opportunity Config

**Definition**: A product configuration (e.g., specific features, colors, sizes) that shows high potential for market entry. This is typically identified by the `01_Market_Research_Agent` as a configuration with a combination of:
*   High total sales volume (indicating market demand).
*   High average sales per item (high single-item efficiency).
*   Relatively low number of listings (less direct competition).
*   Profitability for the company and manageable after-sales.
Such configurations represent underserved niches or areas where existing competitors are not fully capitalizing.

**Implementation Context**: The `01_Market_Research_Agent` performs a "四维交叉" (four-dimensional cross-analysis) to identify these opportunities.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:33-38`() - Describes the configuration combination judgment: "数量少均销高 → 可能是机会配置（需再查是否被头部占据）" (low quantity, high average sales → potentially an opportunity configuration (needs further check if dominated by top players)).
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:39-39`() - The ultimate goal is "总销量高 + 平均销量高 + 公司能做 + 利润可接受 + 售后可控" (high total sales + high average sales + company capability + acceptable profit + controllable after-sales).

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Shaduola

**Definition**: A term likely referring to a specific data source or a tool used for extracting raw market data from e-commerce platforms. The `shaduola_parser.py` script suggests it's a source of raw, potentially unstructured or inconsistent, data that needs parsing and normalization before further analysis.

**Implementation Context**: The `shaduola_parser.py` script is part of the `01_Market_Research_Agent`'s data pipeline. Its role is to clean and normalize the raw data obtained from this source, making it suitable for the `market_metrics.py` script to calculate key market indicators.

**Code Pointers**:
*   `README.md:133-133`() - Mentions `shaduola_parser` within the `01_Market_Research_Agent/scripts/` directory.
*   `Agents/01_Market_Research_Agent/scripts/shaduola_parser.py` - This file contains the implementation for parsing and normalizing data from the "shaduola" source.

Sources:
*   `README.md`

## Nine-Grid (九宫格)

**Definition**: A common e-commerce product image strategy, particularly for main product images or detailed image sets. It refers to a structured layout of 9 images (or 9 distinct sections within a single image) designed to convey key product information, features, benefits, and usage scenarios at a glance. Each "grid" typically focuses on a specific aspect (e.g., product front, back, detail, feature highlight, size chart, lifestyle shot, packaging, certifications).

**Implementation Context**: The `04_Product_Image_Agent` is responsible for planning the "nine-grid" image strategy. It takes the product brief as input and generates image prompts based on this structured plan.

**Code Pointers**:
*   `README.md:53-53`() - "9 图规划 → 出图 Prompt → 合规自检" (9-grid planning → image prompt generation → compliance self-check).
*   `Agents/04_Product_Image_Agent/prompts/01_image_plan_9grid.md` - This prompt file would contain the logic for generating the nine-grid plan.

Sources:
*   `README.md`

## Funnel Diagnosis

**Definition**: A systematic analysis of the customer journey through an advertising or sales funnel to identify bottlenecks and areas for improvement. In e-commerce advertising, this typically involves analyzing metrics at different stages:
1.  **Impression to Click (CTR)**: How many see the ad vs. click it.
2.  **Click to Product Page View**: How many clicks lead to a page view.
3.  **Product Page View to Add to Cart**: How many viewers add to cart.
4.  **Add to Cart to Purchase (Conversion Rate)**: How many add-to-carts convert to sales.
The "four-type funnel diagnosis" implies a structured approach to pinpointing which stage is underperforming.

**Implementation Context**: The `06_Advertising_Optimization_Agent` performs this diagnosis. It takes advertising data as input and outputs an action plan based on the identified funnel issues.

**Code Pointers**:
*   `README.md:55-55`() - "四类漏斗诊断 + 盈亏线核算 + 预算/ROI 模型" (Four-type funnel diagnosis + breakeven calculation + budget/ROI model).
*   `Agents/06_Advertising_Optimization_Agent/prompts/01_funnel_diagnosis.md` - This prompt file would contain the logic for performing the funnel diagnosis.

Sources:
*   `README.md`

## Breakeven ROAS (Return On Ad Spend)

**Definition**: The minimum ROAS required for an advertising campaign to cover its costs (including product cost, shipping, platform fees, and ad spend) without incurring a loss. If the actual ROAS is below the breakeven ROAS, the campaign is losing money. It's a critical metric for evaluating ad campaign profitability.

**Implementation Context**: The `06_Advertising_Optimization_Agent` calculates the breakeven ROAS as part of its budget and ROI modeling. This helps in setting realistic advertising goals and optimizing spend.

**Code Pointers**:
*   `README.md:55-55`() - "盈亏线核算" (breakeven calculation) is part of the `06_Advertising_Optimization_Agent`'s responsibilities.
*   `Agents/06_Advertising_Optimization_Agent/prompts/02_budget_roi_model.md` - This prompt file likely includes the logic for calculating breakeven ROAS.

Sources:
*   `README.md`

## Misunderstanding Detection

**Definition**: A process within review analysis to identify customer reviews that stem from a misunderstanding of the product's features, usage, or limitations, rather than actual product defects or quality issues. Examples include customers complaining about a feature the product doesn't claim to have, or incorrect usage leading to perceived failure.

**Implementation Context**: The `07_Review_Analysis_Agent` is designed to perform this. By detecting misunderstandings, the agent can suggest specific revisions to product detail pages (e.g., adding clearer instructions, disclaimers, or visual guides) to proactively address these issues for future customers, feeding back into creative agents.

**Code Pointers**:
*   `README.md:56-56`() - "八类归因 + 误解型识别 → 详情页修补建议" (Eight-type attribution + misunderstanding detection → detail page revision suggestions).
*   `Agents/07_Review_Analysis_Agent/prompts/02_misunderstanding_detector.md` - This prompt file would contain the logic for identifying misunderstanding-based reviews.

Sources:
*   `README.md`

## M1–M5 Compliance

**Definition**: A set of five mandatory compliance rules (M1 to M5) enforced at the prompt level for the `01_Market_Research_Agent`. These rules are "hard constraints" designed to prevent the AI from generating misleading, unethical, or unhelpful outputs. They cover:
*   **M1**: No fabrication of market data.
*   **M2**: No exaggeration of market opportunities.
*   **M3**: No replacement of human decision-making.
*   **M4**: No suggestion to circumvent platform rules.
*   **M5**: No speculation on competitor data authenticity.

**Implementation Context**: These compliance guards are embedded directly into the system prompt of the `01_Market_Research_Agent` and are prioritized above all other instructions. The agent is required to explicitly report compliance scan results at the end of its output.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:143-165`() - Details the `COMPLIANCE GUARD` section with rules M1 through M5, including forbidden actions and required corrective actions.
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:167-167`() - "输出末尾必须附「分析合规扫描」区块" (Output must include an "Analysis Compliance Scan" block at the end).

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## [INPUT_MISSING]

**Definition**: A standardized error message format used by agents when required input fields are missing. This is a critical part of the input contract for each agent, ensuring that agents do not proceed with incomplete information or hallucinate data.

**Implementation Context**: When an agent detects that a mandatory field in its input contract is absent, it must stop processing and output this specific message format, detailing which fields are missing and the impact of their absence. This is defined in the `INPUT CONTRACT` section of the system prompts.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:98-102`() - Defines the exact format for `[INPUT_MISSING]` output:
    ```
    [INPUT_MISSING]
    缺失字段：<字段名列表>
    影响：<无法完成哪部分输出>
    请补充后重新提交。
    ```
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:95-97`() - "必需字段缺失时，必须停止并输出" (When required fields are missing, must stop and output).

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## pending_confirmations

**Definition**: This term is not explicitly defined in the provided code snippets. However, based on common LLM interaction patterns and the `【待确认】` tag used in the `01_Market_Research_Agent`'s output contract, it likely refers to information or decisions that the AI agent cannot make autonomously and requires human input or confirmation. These are typically business-level details (e.g., specific company capabilities, risk appetite, final cost structures) that are outside the scope of the AI's data or reasoning.

**Implementation Context**: The `01_Market_Research_Agent` uses the `【待确认】` tag to flag such items in its output, indicating that human intervention is needed before proceeding. This ensures the AI does not overstep its bounds or make assumptions about critical business factors.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:137-137`() - Self-check item: "已区分 `【数据】` / `【判断】` / `【待确认】`" (Distinguished `【数据】` / `【判断】` / `【待确认】`).
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:136-136`() - Defines `【待确认】` as "需要人补充的业务信息（供应链、成本、风险偏好）" (Business information requiring human input (supply chain, cost, risk preference)).

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Product Brief Contract

**Definition**: A standardized YAML-based data structure (`product_brief_template.md`) that serves as the inter-module communication contract between the `03_Listing_Creative_Agent`, `04_Product_Image_Agent`, and `05_Product_Video_Agent`. It defines the essential product information, core selling points, specifications, compliance rules, and creative guidelines that must be consistently shared across these creative agents.

**Implementation Context**: The `03_Listing_Creative_Agent` produces this `product_brief`, and the `04_Product_Image_Agent` and `05_Product_Video_Agent` consume it. It includes mandatory fields (e.g., `core_selling_point`, `spec_table`) that, if missing, will cause downstream agents to refuse execution, preventing inconsistencies and ensuring a unified product message.

**Code Pointers**:
*   `Templates/product_brief_template.md:3-3`() - "这是三个模块之间的通信契约。" (This is the communication contract between three modules.)
*   `Templates/product_brief_template.md:4-4`() - "03 产出它，04 和 05 消费它。" (03 produces it, 04 and 05 consume it.)
*   `Templates/product_brief_template.md:47-47`() - "加粗的六个字段为空时，04/05 必须拒绝执行。" (When the six bolded fields are empty, 04/05 must refuse to execute.)
*   `Templates/product_brief_template.md:63-111`() - Provides the YAML structure of the `product_brief`.

### Product Brief Contract Data Flow

```mermaid
graph TD
    subgraph "Agent 03: Listing Creative"
        A[Input: Product Strategy Output] --> B(Generate Listing Content)
        B --> C{Compliance Guard}
        C --> D(Output: Product Brief Contract)
    end

    subgraph "Product Brief Contract (Templates/product_brief_template.md)"
        D -- "YAML Data Structure" --> E{core_selling_point*}
        D -- "YAML Data Structure" --> F{secondary_points*}
        D -- "YAML Data Structure" --> G{spec_table*}
        D -- "YAML Data Structure" --> H{forbidden_words*}
        D -- "YAML Data Structure" --> I{usage_scope_confirmed*}
        D -- "YAML Data Structure" --> J{package_content*}
        D -- "YAML Data Structure" --> K{warranty*}
        D -- "YAML Data Structure" --> L{...other fields}
    end

    subgraph "Agent 04: Product Image"
        M(Input: Product Brief Contract) --> N{Dependency Check}
        N -- "Missing Mandatory Fields" --> O[Error: UPSTREAM_MISSING]
        N -- "All Fields Present" --> P(Plan 9-Grid Images)
        P --> Q(Generate Image Prompts)
        Q --> R[Output: Image Prompt Pack]
    end

    subgraph "Agent 05: Product Video"
        S(Input: Product Brief Contract) --> T{Dependency Check}
        T -- "Missing Mandatory Fields" --> U[Error: UPSTREAM_MISSING]
        T -- "All Fields Present" --> V(Generate Video Script & Storyboard)
        V --> W(Generate AI Video/Voice Prompts)
        W --> X[Output: Video Pack]
    end

    D --> M
    D --> S
```
Sources:
*   `Templates/product_brief_template.md`
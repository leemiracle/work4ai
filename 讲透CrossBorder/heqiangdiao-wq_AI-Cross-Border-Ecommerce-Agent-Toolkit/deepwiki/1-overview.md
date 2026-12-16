<!-- source: DeepWiki mcp.deepwiki.com · repo heqiangdiao-wq/AI-Cross-Border-Ecommerce-Agent-Toolkit · page 1 Overview · fetched 2026-11-17 -->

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


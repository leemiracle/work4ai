<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · page 6 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-inventory.yml](.github/workflows/check-inventory.yml)
- [.github/workflows/sync-skills.yml](.github/workflows/sync-skills.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [WELCOME.md](WELCOME.md)
- [demos/README.md](demos/README.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/npm-package-plan.md](docs/npm-package-plan.md)
- [scripts/check-inventory.sh](scripts/check-inventory.sh)

</details>



This guide covers the complete process for contributing new skills to the AI Research Skills repository, from initial content generation through automated distribution. For information about using skills as an end user, see [Installation](#2.1).

The contribution system is designed for zero-friction skill submission through automated validation, quality enforcement, and distribution pipelines that sync merged skills to the Orchestra marketplace and npm registry within minutes.

---

## Contribution Overview

This section provides a high-level introduction to the contribution process and outlines what constitutes a good skill contribution. For detailed steps and technical specifications, refer to the child pages.

Contributing to the AI Research Skills repository involves adding new skills, improving existing ones, reporting issues, or providing feedback. The most impactful contribution is adding a new skill, which follows a structured workflow from content generation to automated distribution. The repository prioritizes quality over quantity, ensuring each skill meets high standards for utility and format.

A good skill contribution is characterized by:
- **Adherence to structure**: Each skill must follow a standardized directory and file format, including a `SKILL.md` file with specific YAML frontmatter.
- **Quality content**: `SKILL.md` should be concise (200-500 lines), provide clear workflows with checklists, offer "when to use vs. alternatives" guidance, and include a common issues section.
- **Progressive disclosure**: The `SKILL.md` acts as an overview, with detailed documentation residing in a `references/` subdirectory, one level deep.
- **Automated validation**: Contributions are checked against strict YAML frontmatter specifications and content quality standards to ensure consistency and functionality.

For a comprehensive understanding of what makes a high-quality skill, see [Quality Standards](#6.2.3).

Sources: [CONTRIBUTING.md:1-16](), [CLAUDE.md:58-110]()

---

## Skill Creation Guide

This section provides an overview of creating skills, from initial content generation to final submission. Detailed instructions for each step are available in dedicated child pages.

The skill creation process begins with generating content, often using specialized scraper tools that extract information from documentation, GitHub repositories, or PDFs. Once content is generated, it must be organized into a specific directory structure and formatted according to strict requirements, including the `SKILL.md` file and its YAML frontmatter. Quality checks are then performed to ensure the skill meets the repository's standards before it can be submitted for review.

The key steps in skill creation include:
- **Content Generation**: Utilizing scraper tools to gather and structure information from various sources. For more information, see [Using Skill Scraper Tools](#6.2.1).
- **Structure Requirements**: Organizing the generated content into the mandatory skill directory structure, including `SKILL.md` and `references/`. For details, see [Skill Structure Requirements](#6.2.2).
- **Quality Standards**: Ensuring the skill meets specific criteria for conciseness, clarity, and completeness, as well as adhering to size limits and progressive disclosure principles. For a full list of requirements, see [Quality Standards](#6.2.3).
- **YAML Frontmatter Specification**: Populating the `SKILL.md` with a correctly formatted YAML frontmatter that includes essential metadata like `name`, `description`, `version`, `author`, `license`, `tags`, and `dependencies`. For the complete specification, see [YAML Frontmatter Specification](#6.2.4).

Sources: [CONTRIBUTING.md:44-196](), [CLAUDE.md:41-82]()

---

## Contribution Workflow

This section outlines the phased process for contributing skills, from initial generation through PR review to automated distribution. It also covers inventory checks that maintain consistency across the repository.

The contribution workflow is a multi-stage pipeline designed to ensure high-quality, well-structured, and consistently documented skills are added to the repository. After a skill's content is generated and validated, it undergoes a pull request (PR) review. Upon approval and merge, an automated system takes over to distribute the skill to various platforms, including the Orchestra marketplace and the npm registry. Throughout this process, automated checks are in place to prevent "inventory drift," ensuring that documented skill counts match the actual repository contents.

The workflow consists of the following main phases:
- **Skill Generation**: Creating the initial skill content, often with the help of scraper tools, and organizing it into the required format.
- **Validation**: Ensuring the skill adheres to all structural, content, and YAML frontmatter requirements.
- **Pull Request (PR) Review**: Submitting the skill for manual review by maintainers, who check for quality, accuracy, and adherence to guidelines.
- **Automated Distribution**: Once merged, GitHub Actions workflows automatically package and sync the skill to the Orchestra marketplace and publish it to the npm registry.
- **Inventory Checks**: A `check-inventory.sh` script and corresponding GitHub Action (`check-inventory.yml`) verify that skill and category counts documented in various files (e.g., `CLAUDE.md`, `WELCOME.md`) match the actual number of skills and categories in the repository. This prevents inconsistencies and ensures all documentation reflects the current state of the codebase.

For details on the automated distribution, see [Automated Sync Pipeline](#6.4). For information on how inventory checks prevent drift, refer to [scripts/check-inventory.sh]() and [.github/workflows/check-inventory.yml]().

Sources: [CONTRIBUTING.md:1-471](), [.github/workflows/sync-skills.yml](), [scripts/check-inventory.sh](), [.github/workflows/check-inventory.yml]()

---

## Automated Sync Pipeline

This section describes how GitHub Actions automatically syncs merged skills to the Orchestra marketplace, including author-based classification and storage in Supabase.

Once a pull request containing a new or updated skill is merged into the `main` branch, the `.github/workflows/sync-skills.yml` GitHub Actions workflow is triggered. This workflow automates the process of packaging the skill and making it available in the Orchestra marketplace. It identifies changed skill folders, extracts metadata from the `SKILL.md`'s YAML frontmatter, and classifies the skill based on its author.

The pipeline performs the following steps:
1.  **Detect Changed Skills**: The workflow uses `git diff --name-only HEAD^..HEAD` to identify skill directories that have been modified in the latest commit [`.github/workflows/sync-skills.yml:23-48`]().
2.  **Extract Metadata**: For each changed skill, it parses the `SKILL.md` file to extract the `name` and `author` from the YAML frontmatter [`.github/workflows/sync-skills.yml:91-94`]().
3.  **Author-Based Classification**: The `author` field determines whether the skill is classified as "Official" (if "Orchestra" is in the author name) or "Community." This classification influences its storage path and badge in the marketplace [`.github/workflows/sync-skills.yml:104-105`]().
4.  **Create ZIP Archive**: The skill's contents (including `SKILL.md`, `references/`, `scripts/`, `assets/`) are zipped into a single archive. The process includes pruning common build artifacts like `node_modules` or `__pycache__` to keep the zip file size manageable and prevent exceeding the marketplace's 200-file limit [`.github/workflows/sync-skills.yml:113-150`]().
5.  **Upload to Orchestra Marketplace**: The zipped skill and its metadata are base64 encoded and sent via a `POST` request to the Orchestra API endpoint (`/api/admin/sync-github-skill`) [`.github/workflows/sync-skills.yml:163-190`]().
6.  **Supabase Storage**: The Orchestra API then stores the skill's zip file in a Supabase storage bucket, categorized by its "Official" or "Community" status. The skill's metadata is also updated in the Orchestra database.

This automated process ensures that new skills are rapidly deployed and correctly categorized within the Orchestra ecosystem.

Title: "Automated Skill Sync Pipeline"
```mermaid
graph TD
    A[Git Push to main] --> B{sync-skills.yml Triggered};
    B --> C[Detect Changed Skill Folders];
    C --> D{For Each Changed Skill};
    D --> E[Read SKILL.md YAML Frontmatter];
    E --> F{Extract "name" and "author"};
    F --> G{Classify Skill Source};
    G -- "author contains 'Orchestra'" --> G1[Source: "orchestra"];
    G -- "else" --> G2[Source: "community"];
    G1 --> H[Create ZIP Archive];
    G2 --> H;
    H --> I[Base64 Encode ZIP];
    I --> J[POST to Orchestra API /api/admin/sync-github-skill];
    J --> K[Store in Supabase Storage];
    K --> L[Update Orchestra Database];

    subgraph "GitHub Actions Workflow"
        B; C; D; E; F; G; H; I; J;
    end

    subgraph "Orchestra Backend"
        K; L;
    end
```
Sources: [.github/workflows/sync-skills.yml]()

---

## Marketplace JSON Integration

This section explains how to update `.claude-plugin/marketplace.json` to register new skills for discovery within Claude Code.

For skills to be discoverable and usable by Claude Code, they must be explicitly listed in the `.claude-plugin/marketplace.json` file. This file acts as a manifest, providing Claude Code with the necessary metadata to load and present skills to users. When a new skill is added to the repository, an entry must be manually added to this JSON file as part of the contribution workflow.

The `marketplace.json` file contains a `plugins` array, where each object represents a skill. A typical entry includes:
-   `name`: A unique identifier for the skill, often matching the `name` field in the skill's YAML frontmatter.
-   `source`: The relative path to the skill's directory within the repository.
-   `description`: A concise summary of the skill, ideally copied directly from the `description` field in the `SKILL.md`'s YAML frontmatter, including both what the skill does and when to use it.

**Example `marketplace.json` entry:**
```json
{
  "plugins": [
    {
      "name": "serving-llms-vllm",
      "source": "./10-inference-serving/vllm",
      "description": "Serves LLMs with high throughput using vLLM's PagedAttention and continuous batching. Use when deploying production LLM APIs or optimizing inference latency/throughput."
    }
  ]
}
```

It is crucial to ensure that the JSON syntax is valid after adding a new entry. This can be verified using a simple Python command: `python3 -c "import json; json.load(open('.claude-plugin/marketplace.json'))"`. Incorrect syntax will prevent Claude Code from loading the skills.

For detailed instructions on updating this file, refer to the [Marketplace JSON Integration](#6.5) child page.

Sources: [CONTRIBUTING.md:197-226]()

---


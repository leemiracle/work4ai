<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Using Skill Scraper Tools · fetched 2026-11-19 -->

# Using Skill Scraper Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_data/PROJECT_ANALYSIS.md](dev_data/PROJECT_ANALYSIS.md)
- [dev_data/RESEARCH_QUESTIONNAIRE.md](dev_data/RESEARCH_QUESTIONNAIRE.md)
- [dev_data/RESEARCH_QUESTIONNAIRE_PART1.md](dev_data/RESEARCH_QUESTIONNAIRE_PART1.md)
- [dev_data/RESEARCH_QUESTIONNAIRE_PART2.md](dev_data/RESEARCH_QUESTIONNAIRE_PART2.md)
- [dev_data/RESEARCH_QUESTIONNAIRE_PART3.md](dev_data/RESEARCH_QUESTIONNAIRE_PART3.md)
- [dev_data/SCRAPING_STATUS.md](dev_data/SCRAPING_STATUS.md)
- [dev_data/SKILL_BUILD_PLAN.md](dev_data/SKILL_BUILD_PLAN.md)
- [dev_data/SKILL_STRUCTURE_VERIFICATION.md](dev_data/SKILL_STRUCTURE_VERIFICATION.md)
- [dev_data/deep_research_report_1.md](dev_data/deep_research_report_1.md)
- [docs/SKILL_CREATION_GUIDE.md](docs/SKILL_CREATION_GUIDE.md)
- [docs/SKILL_TEMPLATE.md](docs/SKILL_TEMPLATE.md)

</details>



## Purpose and Scope

This document explains how to use the three skill scraper tools to automatically generate initial content for new skills. The scrapers extract and structure documentation from various sources (documentation websites, GitHub repositories, PDFs) to create the foundation for a skill contribution. The generated content requires review and refinement but provides a structured starting point that meets the 300KB+ reference documentation target for comprehensive skills.

For information about the overall contribution process, see [Contribution Overview](#6.1). For skill structure requirements and quality standards after scraping, see [Skill Structure Requirements](#6.2.2) and [Quality Standards](#6.2.3).

Sources: [docs/SKILL_CREATION_GUIDE.md:1-231](), [dev_data/PROJECT_ANALYSIS.md:1-410]()

---

## Overview of Scraper Tools

The repository provides three scraping tools located in the `cli/` directory:

| Tool | Purpose | Input Sources | Use Case |
|------|---------|---------------|----------|
| `doc_scraper.py` | Documentation scraping | Single documentation website | Quick skill creation from well-structured docs |
| `github_scraper.py` | Repository content extraction | GitHub repository (README, issues, releases, file structure) | Skills focused on open-source tools |
| `unified_scraper.py` | Comprehensive multi-source scraping | Documentation + GitHub + PDFs | Gold standard skills with 300KB+ reference content |

**Recommendation**: Use `unified_scraper.py` for comprehensive skills that require extensive reference documentation.

Sources: [dev_data/SKILL_BUILD_PLAN.md:153-184]()

---

## Scraper Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        Docs["Documentation<br/>Website<br/>(docs.example.com)"]
        GitHub["GitHub Repository<br/>(org/repo)"]
        PDFs["PDF Files<br/>(local or URLs)"]
    end
    
    subgraph "Scraper Tools"
        DocScraper["doc_scraper.py<br/>--config configs/tool.json"]
        GitHubScraper["github_scraper.py<br/>--repo org/repo<br/>requires GITHUB_TOKEN"]
        UnifiedScraper["unified_scraper.py<br/>--config configs/tool_unified.json"]
    end
    
    subgraph "Configuration Files"
        DocConfig["configs/tool.json<br/>{base_url, patterns, depth}"]
        UnifiedConfig["configs/tool_unified.json<br/>{docs, github, pdfs}"]
    end
    
    subgraph "Output Structure"
        OutputDir["output/skill-name/<br/>SKILL.md (generated)<br/>references/ (one level deep)"]
        MetadataDir[".metadata/skill-name_data/<br/>scraping logs<br/>source tracking"]
    end
    
    Docs --> DocScraper
    DocConfig --> DocScraper
    
    GitHub --> GitHubScraper
    
    Docs --> UnifiedScraper
    GitHub --> UnifiedScraper
    PDFs --> UnifiedScraper
    UnifiedConfig --> UnifiedScraper
    
    DocScraper --> OutputDir
    GitHubScraper --> OutputDir
    UnifiedScraper --> OutputDir
    
    DocScraper --> MetadataDir
    GitHubScraper --> MetadataDir
    UnifiedScraper --> MetadataDir
```

**Scraper Architecture**

The three scraper tools extract content from different sources and generate standardized output directories. All scrapers produce a `SKILL.md` file and organize detailed content in a `references/` subdirectory (one level deep, per progressive disclosure requirements). Metadata about the scraping process is stored in `.metadata/` for tracking and debugging.

Sources: [docs/SKILL_CREATION_GUIDE.md:49-64](), [dev_data/SKILL_STRUCTURE_VERIFICATION.md:10-22]()

---

## Tool Selection Guide

Choose the appropriate scraper based on your content sources and skill complexity:

| Scenario | Recommended Tool | Rationale |
|----------|------------------|-----------|
| Tool with comprehensive documentation website | `doc_scraper.py` | Fast, focused extraction from single source |
| Open-source tool with active GitHub repository | `github_scraper.py` | Captures community issues, release notes, codebase structure |
| Production-grade skill requiring 300KB+ references | `unified_scraper.py` | Combines all sources for gold standard documentation |
| Tool with both docs and important GitHub discussions | `unified_scraper.py` | Merges documentation with community knowledge |
| Tool with PDF guides or academic papers | `unified_scraper.py` | Includes PDF parsing capabilities |

**Target Documentation Size**: Aim for 300KB+ total in `references/` directory for comprehensive skills, minimum 100KB for acceptable submissions.

Sources: [dev_data/SKILL_BUILD_PLAN.md:205-206](), [dev_data/SKILL_STRUCTURE_VERIFICATION.md:45-59]()

---

## Using doc_scraper.py

The `doc_scraper.py` tool scrapes documentation websites and generates a structured skill directory.

### Interactive Configuration Mode

Launch interactive mode to create a configuration file:

```bash
cd AI-research-SKILLs
python3 cli/doc_scraper.py --interactive
```

The interactive wizard prompts for:
- **Skill name**: Lowercase with hyphens (e.g., `serving-llms`)
- **Description**: What it does and when to use it
- **Base URL**: Starting point for documentation (e.g., `https://docs.vllm.ai/`)
- **URL patterns**: Regex patterns to include/exclude pages
- **Crawl depth**: How many links deep to follow (default: 2)

Sources: [dev_data/SKILL_BUILD_PLAN.md:156-162]()

### Manual Configuration

Create or modify a configuration file in `configs/` directory:

```json
{
  "name": "vllm",
  "description": "High-performance LLM inference with PagedAttention",
  "base_url": "https://docs.vllm.ai/",
  "include_patterns": [
    ".*docs\\.vllm\\.ai/en/latest/.*"
  ],
  "exclude_patterns": [
    ".*/_static/.*",
    ".*\\.pdf$"
  ],
  "max_depth": 2,
  "output_dir": "output"
}
```

**Configuration Fields**:
- `name`: Skill identifier (kebab-case)
- `description`: Brief third-person description
- `base_url`: Starting URL for crawling
- `include_patterns`: Regex patterns for URLs to scrape
- `exclude_patterns`: Regex patterns to skip (static assets, PDFs)
- `max_depth`: Maximum link depth to follow (1-3 recommended)
- `output_dir`: Where to write generated files (default: `output`)

Run with configuration file:

```bash
python3 cli/doc_scraper.py --config configs/vllm.json
```

Sources: [dev_data/SKILL_BUILD_PLAN.md:172-174]()

### Output Structure

The scraper generates:

```
output/vllm/
├── SKILL.md                    # Generated overview (requires review)
└── references/
    ├── README.md              # Main documentation content
    ├── api.md                 # API reference (if found)
    ├── tutorials.md           # Step-by-step guides (if found)
    └── ...                    # Additional topic files

.metadata/vllm_data/
├── scrape_log.json           # URLs scraped, timestamps
└── source_mapping.json       # Maps content to original URLs
```

**Post-Scraping Tasks**:
1. Review generated `SKILL.md` - often needs restructuring
2. Verify YAML frontmatter completeness
3. Check that `references/` files are one level deep (no nesting)
4. Ensure total documentation size meets 100KB+ minimum
5. Add workflows with checklists for common tasks

Sources: [docs/SKILL_CREATION_GUIDE.md:49-64](), [docs/SKILL_TEMPLATE.md:1-106]()

---

## Using github_scraper.py

The `github_scraper.py` tool extracts content from GitHub repositories, including README, issues, releases, and file structure.

### Authentication Setup

GitHub API requires authentication for higher rate limits and access to private repositories:

```bash
# If using GitHub CLI (gh)
export GITHUB_TOKEN=$(gh auth token)

# Or set token directly
export GITHUB_TOKEN=ghp_your_personal_access_token
```

**Creating a Personal Access Token**:
1. Go to GitHub Settings → Developer settings → Personal access tokens
2. Generate new token (classic)
3. Select scopes: `public_repo` (minimum), `repo` (for private repos)
4. Copy token and export as `GITHUB_TOKEN` environment variable

Sources: [dev_data/SKILL_BUILD_PLAN.md:153-184]()

### Command-Line Usage

```bash
export GITHUB_TOKEN=$(gh auth token)
python3 cli/github_scraper.py \
  --repo vllm-project/vllm \
  --name vllm \
  --description "High-performance LLM inference with PagedAttention"
```

**Command-Line Arguments**:
- `--repo`: GitHub repository in format `owner/repo`
- `--name`: Skill name (kebab-case, used for output directory)
- `--description`: Brief description of the tool
- `--output-dir`: Output directory (default: `output`)
- `--include-issues`: Number of recent issues to include (default: 20)
- `--include-releases`: Number of recent releases to include (default: 10)

### What Gets Extracted

The GitHub scraper extracts:

1. **README.md**: Main repository documentation
2. **Issues**: Recent open/closed issues with solutions (configurable count)
3. **Releases**: Version history with breaking changes and new features
4. **File structure**: Repository organization and key directories
5. **License**: License information
6. **Repository metadata**: Stars, forks, last updated

```mermaid
graph LR
    subgraph "GitHub API"
        Repo["Repository<br/>owner/repo"]
        README["README.md"]
        Issues["Issues API<br/>(recent 20)"]
        Releases["Releases API<br/>(recent 10)"]
        Tree["Git Tree API<br/>(file structure)"]
        License["License API"]
    end
    
    GitHubScraper["github_scraper.py<br/>--repo owner/repo<br/>--name skill-name"]
    
    Repo --> GitHubScraper
    README --> GitHubScraper
    Issues --> GitHubScraper
    Releases --> GitHubScraper
    Tree --> GitHubScraper
    License --> GitHubScraper
    
    GitHubScraper --> OutputFiles["output/skill-name/<br/>SKILL.md<br/>references/README.md<br/>references/issues.md<br/>references/releases.md<br/>references/file_structure.md"]
```

**GitHub Scraper Data Flow**

Sources: [dev_data/PROJECT_ANALYSIS.md:109-115]()

### Output Structure

```
output/vllm/
├── SKILL.md                    # Generated overview
└── references/
    ├── README.md              # Repository README
    ├── issues.md              # 20 recent issues with solutions
    ├── releases.md            # 10 recent releases with changelogs
    ├── file_structure.md      # Repository directory structure
    └── license.md             # License information

.metadata/vllm_data/
├── github_api_calls.json     # API calls made, rate limit info
└── issue_cache.json          # Cached issue data
```

**Why GitHub Content Matters**:
- **Issues**: Real-world problems and community-validated solutions
- **Releases**: Breaking changes, migration guides, version-specific features
- **File structure**: Helps Claude navigate the codebase if user clones repo
- **Community knowledge**: Captures tacit knowledge not in official docs

Sources: [dev_data/PROJECT_ANALYSIS.md:109-115]()

---

## Using unified_scraper.py

The `unified_scraper.py` tool combines documentation websites, GitHub repositories, and PDF files to create comprehensive skills with 300KB+ reference content. This is the **recommended approach** for gold standard skills.

### Configuration File Structure

Create a configuration file in `configs/` (e.g., `configs/vllm_unified.json`):

```json
{
  "name": "vllm",
  "description": "High-performance LLM inference with PagedAttention and continuous batching",
  "version": "1.0.0",
  "author": "Orchestra Research",
  "license": "MIT",
  "tags": ["Inference", "Serving", "vLLM", "PagedAttention"],
  "dependencies": ["vllm>=0.2.0", "torch>=2.0.0"],
  
  "sources": {
    "documentation": {
      "base_url": "https://docs.vllm.ai/",
      "include_patterns": [".*docs\\.vllm\\.ai/en/latest/.*"],
      "exclude_patterns": [".*/_static/.*"],
      "max_depth": 2
    },
    "github": {
      "repo": "vllm-project/vllm",
      "include_issues": 30,
      "include_releases": 15,
      "include_file_structure": true
    },
    "pdfs": [
      {
        "url": "https://arxiv.org/pdf/2309.06180.pdf",
        "description": "PagedAttention paper"
      },
      {
        "path": "local/vllm-benchmarks.pdf",
        "description": "Performance benchmarks"
      }
    ]
  },
  
  "output_dir": "output",
  "merge_strategy": "by_topic"
}
```

**Configuration Sections**:

1. **Metadata** (top-level): Skill metadata matching YAML frontmatter requirements
2. **sources.documentation**: Documentation website scraping (same as `doc_scraper.py`)
3. **sources.github**: GitHub repository extraction (same as `github_scraper.py`)
4. **sources.pdfs**: List of PDF files to extract (URLs or local paths)
5. **merge_strategy**: How to organize content (`by_topic` or `by_source`)

**PDF Configuration**:
- `url`: Remote PDF URL (will be downloaded)
- `path`: Local PDF file path
- `description`: Brief description of PDF content (used in file naming)

Sources: [docs/SKILL_CREATION_GUIDE.md:123-205]()

### Running the Unified Scraper

```bash
# Set GitHub token if scraping GitHub
export GITHUB_TOKEN=$(gh auth token)

# Run unified scraper
python3 cli/unified_scraper.py --config configs/vllm_unified.json
```

**Scraping Process**:
1. **Documentation phase**: Crawls documentation website
2. **GitHub phase**: Extracts repository content via API
3. **PDF phase**: Downloads and parses PDF files
4. **Merge phase**: Organizes content by topic (default) or source
5. **Generation phase**: Creates `SKILL.md` with navigation structure

### Merge Strategies

**by_topic** (default - recommended):
```
references/
├── architecture.md        # Combines docs + GitHub + papers on architecture
├── deployment.md          # Deployment guides from all sources
├── performance.md         # Benchmarks from docs, GitHub issues, PDFs
├── troubleshooting.md     # Issues from GitHub + docs FAQ
└── api-reference.md       # API docs from documentation
```

**by_source**:
```
references/
├── docs/
│   ├── getting-started.md
│   └── api-reference.md
├── github/
│   ├── README.md
│   ├── issues.md
│   └── releases.md
└── papers/
    ├── pagedattention-paper.md
    └── benchmarks.md
```

**Recommendation**: Use `by_topic` for better progressive disclosure and easier navigation.

Sources: [docs/SKILL_CREATION_GUIDE.md:49-64]()

### Output Structure

```
output/vllm/
├── SKILL.md                    # Comprehensive overview with navigation
└── references/
    ├── architecture.md        # Combined architectural information
    ├── deployment.md          # Deployment guides (docs + GitHub)
    ├── performance.md         # Benchmarks and optimization
    ├── troubleshooting.md     # Common issues with solutions
    ├── api-reference.md       # Complete API documentation
    └── research-papers.md     # Academic papers and citations

.metadata/vllm_data/
├── unified_scrape_log.json   # All scraping operations
├── source_attribution.json   # Maps content to original sources
└── merge_decisions.json      # Unified scraper decisions
```

**Typical Size**: 300KB-500KB+ total documentation (target for gold standard skills)

Sources: [dev_data/SKILL_BUILD_PLAN.md:205-206]()

---

## Common Scraper Workflow

```mermaid
graph TB
    Start["Start: Need to create skill"]
    
    SelectTool{"Choose scraper"}
    
    DocPath["Option 1: doc_scraper.py"]
    GitHubPath["Option 2: github_scraper.py"]
    UnifiedPath["Option 3: unified_scraper.py<br/>(Recommended)"]
    
    CreateConfig["Create/modify<br/>config file<br/>configs/tool.json"]
    
    SetToken["Set GITHUB_TOKEN<br/>export GITHUB_TOKEN=$(gh auth token)"]
    
    RunScraper["Run scraper:<br/>python3 cli/[scraper].py<br/>--config configs/tool.json"]
    
    CheckOutput["Check output/<br/>Verify files generated"]
    
    ValidateSize{"Size >= 100KB?<br/>(300KB+ for gold)"}
    
    MoveToCategory["Move to category:<br/>mv output/tool/<br/>XX-category/tool/"]
    
    MoveMetadata["Move metadata:<br/>mv output/tool_data/<br/>.metadata/tool_data/"]
    
    ReviewContent["Review & refine:<br/>- SKILL.md structure<br/>- YAML frontmatter<br/>- Workflows with checklists<br/>- One-level references"]
    
    ValidateQuality["Validate quality<br/>(see Quality Standards)"]
    
    NextSteps["Continue to:<br/>- Update marketplace.json<br/>- Submit PR"]
    
    AddMore["Add more sources<br/>or use unified_scraper.py"]
    
    Start --> SelectTool
    
    SelectTool -->|Single docs site| DocPath
    SelectTool -->|GitHub focus| GitHubPath
    SelectTool -->|Comprehensive| UnifiedPath
    
    DocPath --> CreateConfig
    GitHubPath --> SetToken
    UnifiedPath --> CreateConfig
    
    SetToken --> CreateConfig
    CreateConfig --> RunScraper
    RunScraper --> CheckOutput
    CheckOutput --> ValidateSize
    
    ValidateSize -->|No| AddMore
    ValidateSize -->|Yes| MoveToCategory
    
    AddMore --> CreateConfig
    
    MoveToCategory --> MoveMetadata
    MoveMetadata --> ReviewContent
    ReviewContent --> ValidateQuality
    ValidateQuality --> NextSteps
```

**Common Scraper Workflow**

Sources: [dev_data/SKILL_BUILD_PLAN.md:187-198]()

---

## Output Directory Structure Explained

All scrapers produce a consistent output structure:

```
output/skill-name/              # Generated skill directory
├── SKILL.md                    # Overview (200-500 lines target)
│   ├── YAML frontmatter        # Metadata for marketplace
│   ├── Quick start             # Minimal example
│   ├── Common workflows        # With checklists
│   ├── When to use vs alternatives
│   ├── Common issues           # Troubleshooting
│   └── Advanced topics         # Links to references/
│
└── references/                 # Detailed documentation (one level deep)
    ├── README.md              # Main documentation
    ├── api.md                 # API reference
    ├── tutorials.md           # Step-by-step guides
    ├── issues.md              # GitHub issues (if scraped)
    ├── releases.md            # Release notes (if scraped)
    └── ...                    # Additional topic files

.metadata/skill-name_data/      # Scraping metadata (not moved to final location)
├── scrape_log.json            # All operations performed
├── source_mapping.json        # Content → original URL mapping
├── api_calls.json             # GitHub API usage (if applicable)
└── merge_decisions.json       # Unified scraper decisions
```

**Key Files**:

- **SKILL.md**: Generated overview that requires manual refinement. The scraper creates a basic structure, but you must add workflows with checklists, refine descriptions, and ensure progressive disclosure.

- **references/**: One level deep (no nested references). Each file is directly linked from `SKILL.md`. Organized by topic for easy navigation.

- **.metadata/**: Debugging and source tracking information. Moved to `.metadata/` directory in repository root during final skill submission.

Sources: [docs/SKILL_CREATION_GUIDE.md:49-64](), [docs/SKILL_TEMPLATE.md:1-106](), [dev_data/SKILL_STRUCTURE_VERIFICATION.md:10-22]()

---

## Post-Scraping Workflow

After running a scraper, follow this workflow to prepare the skill for submission:

### 1. Review Generated SKILL.md

```bash
cd output/skill-name
cat SKILL.md
```

**Check for**:
- [ ] YAML frontmatter is complete (all 7 required fields)
- [ ] Description is third-person and includes when to use
- [ ] Name uses gerund form (e.g., `serving-llms`, not `llm-server`)
- [ ] Body is under 500 lines (aim for 200-300)
- [ ] Contains clear navigation to reference files
- [ ] No Windows-style paths (`\` → `/`)

**Common Issues**:
- Generated descriptions often need refinement for specificity
- Workflows may lack checklists - add them manually
- Links to references may be incomplete - verify all work

Sources: [docs/SKILL_CREATION_GUIDE.md:123-205](), [docs/SKILL_TEMPLATE.md:1-106]()

### 2. Validate Documentation Size

```bash
# Check total size (target: 300KB+ for gold standard)
du -sh references/

# Check individual file sizes
ls -lh references/
```

**Size Guidelines**:
- Minimum: 100KB total
- Target: 300KB+ total
- Gold standard: 500KB+ total

**If undersized**: Run `unified_scraper.py` to combine additional sources, or manually add missing content.

Sources: [dev_data/SKILL_BUILD_PLAN.md:205-206]()

### 3. Validate Reference Structure

```bash
# Verify references are one level deep (no nesting)
find references/ -type f -name "*.md"

# Should output files like:
# references/api.md
# references/tutorials.md
# NOT:
# references/advanced/details.md  (nested - wrong!)
```

**Progressive Disclosure Requirements**:
- All reference files directly in `references/` directory
- No nested subdirectories with markdown files
- SKILL.md links directly to each reference file
- Each reference file is self-contained

Sources: [docs/SKILL_CREATION_GUIDE.md:49-64](), [dev_data/SKILL_STRUCTURE_VERIFICATION.md:10-22]()

### 4. Add Workflows with Checklists

The scrapers don't automatically generate workflows. Add them manually to `SKILL.md`:

```markdown
## Deployment workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Configure server settings
- [ ] Step 2: Validate configuration
- [ ] Step 3: Deploy to production
- [ ] Step 4: Verify deployment
```

**Step 1: Configure server settings**

Edit `config.yaml` with production values.

**Step 2: Validate configuration**

Run validator and fix errors:
```bash
python validate.py config.yaml
# If errors: fix → validate again → continue
```
```

Sources: [docs/SKILL_CREATION_GUIDE.md:66-103](), [docs/SKILL_TEMPLATE.md:27-69]()

### 5. Move to Category Directory

```bash
# Determine appropriate category (see directory structure)
# Example: vLLM is an inference serving tool → 10-inference-serving/

mv output/vllm/ 10-inference-serving/vllm/
mv output/vllm_data/ .metadata/vllm_data/
```

**Category Selection**: The `dev_data/SKILL_BUILD_PLAN.md` and `dev_data/SCRAPING_STATUS.md` files outline the target directory structure for skills. For example, `axolotl` goes into `3-fine-tuning/axolotl/` and `deepspeed` into `8-distributed-training/deepspeed/`.

Sources: [dev_data/SKILL_BUILD_PLAN.md:68-111](), [dev_data/SCRAPING_STATUS.md:77-103]()

---

## Scraper Configuration Examples

### Example 1: Simple Documentation Scraping

**Use case**: Tool with clean, well-structured documentation website.

```json
{
  "name": "axolotl",
  "description": "Fine-tuning framework with YAML configuration for LLMs",
  "base_url": "https://axolotl-ai-cloud.github.io/axolotl/",
  "include_patterns": [
    ".*axolotl-ai-cloud\\.github\\.io/axolotl/.*"
  ],
  "exclude_patterns": [
    ".*/_static/.*",
    ".*\\.zip$",
    ".*\\.tar\\.gz$"
  ],
  "max_depth": 2,
  "output_dir": "output"
}
```

**Run**:
```bash
python3 cli/doc_scraper.py --config configs/axolotl.json
```

Sources: [dev_data/SKILL_BUILD_PLAN.md:22-23]()

### Example 2: GitHub-Focused Scraping

**Use case**: Open-source tool with valuable issues and release notes.

```bash
export GITHUB_TOKEN=$(gh auth token)

python3 cli/github_scraper.py \
  --repo OpenRLHF/OpenRLHF \
  --name openrlhf \
  --description "Full RLHF pipeline for training large language models" \
  --include-issues 50 \
  --include-releases 20
```

**Why more issues/releases**: For tools under active development, recent issues contain critical troubleshooting information not in official docs.

Sources: [dev_data/SKILL_BUILD_PLAN.md:60-61]()

### Example 3: Comprehensive Multi-Source Scraping

**Use case**: Gold standard skill for production deployment tool.

```json
{
  "name": "vllm",
  "description": "Serves LLMs with high throughput using vLLM's PagedAttention and continuous batching. Use when deploying production LLM APIs or optimizing inference latency/throughput.",
  "version": "1.0.0",
  "author": "Orchestra Research",
  "license": "Apache-2.0",
  "tags": [
    "Inference", "Serving", "vLLM", "PagedAttention", 
    "Production Deployment", "High Throughput", "GPU Optimization"
  ],
  "dependencies": [
    "vllm>=0.2.0",
    "torch>=2.0.0",
    "transformers>=4.35.0"
  ],
  
  "sources": {
    "documentation": {
      "base_url": "https://docs.vllm.ai/",
      "include_patterns": [
        ".*docs\\.vllm\\.ai/en/latest/.*"
      ],
      "exclude_patterns": [
        ".*/_static/.*",
        ".*/_images/.*"
      ],
      "max_depth": 3
    },
    
    "github": {
      "repo": "vllm-project/vllm",
      "include_issues": 40,
      "include_releases": 15,
      "include_file_structure": true
    },
    
    "pdfs": [
      {
        "url": "https://arxiv.org/pdf/2309.06180.pdf",
        "description": "Efficient Memory Management for Large Language Model Serving with PagedAttention"
      }
    ]
  },
  
  "output_dir": "output",
  "merge_strategy": "by_topic"
}
```

**Run**:
```bash
export GITHUB_TOKEN=$(gh auth token)
python3 cli/unified_scraper.py --config configs/vllm_unified.json
```

**Expected output size**: 400KB+ total documentation.

Sources: [dev_data/SKILL_BUILD_PLAN.md:205-206](), [docs/SKILL_CREATION_GUIDE.md:123-205]()

---

## Best Practices

### Configuration Best Practices

1. **URL Patterns**: Be specific to avoid scraping unrelated content
   ```json
   "include_patterns": [
     ".*docs\\.example\\.com/en/stable/.*"  // Good: specific version
   ],
   "exclude_patterns": [
     ".*/_static/.*",      // Exclude static assets
     ".*/_images/.*",      // Exclude images
     ".*\\.pdf$"          // Exclude PDFs (unless intentionally parsing)
   ]
   ```

2. **Crawl Depth**: Balance completeness with noise
   - Depth 1-2: Focused documentation sites
   - Depth 2-3: Comprehensive documentation with multiple sections
   - Depth 3+: Risk of scraping unrelated pages

3. **GitHub Issues/Releases**: More is not always better
   - 20-30 issues: Typical troubleshooting coverage
   - 40-50 issues: Active projects with evolving best practices
   - 10-15 releases: Covers recent breaking changes
   - 20+ releases: Comprehensive version history

Sources: [dev_data/SCRAPING_STATUS.md:10-14]()

### Content Quality Best Practices

1. **Always Review Generated SKILL.md**: Scrapers create a starting point, not a finished product
   - Refine description for specificity and triggers
   - Add workflows with copy-paste checklists
   - Ensure progressive disclosure (overview → detailed references)
   - Verify all code examples have language tags

2. **Target 300KB+ for Gold Standard**: Combine sources to reach comprehensive coverage
   - Documentation: 100-150KB (structured official content)
   - GitHub issues: 100-150KB (community troubleshooting)
   - Papers/guides: 50-100KB (deep technical details)

3. **Organize by Topic, Not Source**: Users care about "how to deploy", not "page 5 of docs"
   - Merge related content from different sources
   - Create focused reference files per topic
   - Link from SKILL.md to specific topics as needed

Sources: [docs/SKILL_CREATION_GUIDE.md:1-227](), [dev_data/SKILL_BUILD_PLAN.md:205-206]()

### Troubleshooting Common Issues

**Issue: Scraper times out or fails**
- Reduce `max_depth` to 1-2
- Add more `exclude_patterns` to skip large assets
- Check for rate limiting (especially with GitHub)

**Issue: Generated content is too small (<100KB)**
- Use `unified_scraper.py` to combine multiple sources
- Increase `include_issues` and `include_releases` for GitHub scraper
- Check if documentation site requires authentication (not currently supported)

**Issue: References are nested (progressive disclosure violation)**
- Manually reorganize `references/` to be flat
- Update links in `SKILL.md` to point to correct files
- The scrapers sometimes create nested structures - always flatten

**Issue: YAML frontmatter missing fields**
- Manually add required fields: `name`, `description`, `version`, `author`, `license`, `tags`, `dependencies`
- Follow naming conventions: gerund form for `name`, third-person for `description`
- Validate with: `python -c "import yaml; yaml.safe_load(open('SKILL.md').read().split('---')[1])"`

Sources: [docs/SKILL_CREATION_GUIDE.md:123-205]()

---

## Next Steps

After using the scraper tools to generate initial content:

1. **Validate structure and quality**: See [Skill Structure Requirements](#6.2.2)
2. **Apply quality standards**: See [Quality Standards](#6.2.3)
3. **Complete YAML frontmatter**: See [YAML Frontmatter Specification](#6.2.4)
4. **Follow contribution workflow**: See [Contribution Workflow](#6.3)
5. **Update marketplace.json**: See [Marketplace JSON Integration](#6.5)

The scrapers provide a foundation - manual refinement is essential for creating high-quality skills that meet the repository's standards.

Sources: [dev_data/SKILL_BUILD_PLAN.md:187-198]()

---


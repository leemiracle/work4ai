<!-- source: DeepWiki mcp.deepwiki.com · repo Jeffallan/claude-skills · page 7 Quality Assurance · fetched 2026-11-19 -->

# Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/validate-skills.py](scripts/validate-skills.py)
- [version.json](version.json)

</details>



## Purpose and Scope

This document covers the quality assurance system that validates skills, workflows, documentation, and version consistency across the claude-skills repository. The QA system implements multi-layer validation with strict exit codes (0=pass, 1=fail) enabling CI/CD integration and preventing broken skills from reaching production.

For information about creating and modifying skills, see [Creating and Modifying Skills](#2.4). For CI/CD deployment details, see [CI/CD Pipeline](#7.4).

---

## Overview

The quality assurance system consists of three validation layers operating on different artifact types:

| Validation Layer | Script | Primary Purpose | Exit Behavior |
|-----------------|--------|-----------------|---------------|
| Skill Validation | `validate-skills.py` | YAML frontmatter, references, cross-refs, counts | Fails on errors |
| Markdown Validation | `validate-markdown.py` | Table structure, code blocks, HTML comments | Fails on errors |
| Version Sync | `update-docs.py` | Ensures version.json synced to 7+ files | Fails if out of sync (--check mode) |

All validation scripts support both interactive use (human-readable output) and CI integration (--check mode, JSON output).

**Validation Flow Diagram**

```mermaid
graph TB
    DEV["Developer Changes"]
    
    subgraph "Local Validation"
        LOCAL_SKILL["python validate-skills.py<br/>--skill &lt;name&gt;"]
        LOCAL_MD["python validate-markdown.py"]
        LOCAL_DOCS["python update-docs.py"]
    end
    
    subgraph "CI Validation (validate.yml)"
        CI_SKILL["validate-skills.py"]
        CI_MD["validate-markdown.py --check"]
        CI_DOCS["update-docs.py --check"]
    end
    
    subgraph "Validation Results"
        PASS["Exit 0<br/>All checks pass"]
        FAIL["Exit 1<br/>Errors found"]
    end
    
    subgraph "Release Gate"
        TAG["git tag v*"]
        RELEASE["release.yml"]
        VALIDATE_WF["uses: validate.yml"]
        DEPLOY["Deploy to GitHub Pages"]
    end
    
    DEV --> LOCAL_SKILL
    DEV --> LOCAL_MD
    DEV --> LOCAL_DOCS
    
    LOCAL_SKILL --> CI_SKILL
    LOCAL_MD --> CI_MD
    LOCAL_DOCS --> CI_DOCS
    
    CI_SKILL --> PASS
    CI_SKILL --> FAIL
    CI_MD --> PASS
    CI_MD --> FAIL
    CI_DOCS --> PASS
    CI_DOCS --> FAIL
    
    PASS --> TAG
    FAIL -.blocks.-> TAG
    
    TAG --> RELEASE
    RELEASE --> VALIDATE_WF
    VALIDATE_WF --> DEPLOY
```

Sources: [.github/workflows/validate.yml:1-31](), [.github/workflows/release.yml:1-91]()

---

## Version Management System

### version.json: Single Source of Truth

The `version.json` file serves as the canonical source for all version and count metadata:

```json
{
  "version": "0.4.7",
  "skillCount": 66,
  "workflowCount": 9,
  "referenceFileCount": 365
}
```

This file is manually updated when making releases, then automatically propagated to all documentation files.

Sources: [version.json:1-6]()

### Synchronization Architecture

The `update-docs.py` script operates in two modes:

**Mode 1: Synchronization (default)**
- Reads `version.json`
- Updates version/count placeholders in 7+ files
- Commits changes

**Mode 2: Verification (--check)**
- Validates files match `version.json`
- Exits 1 if any file is out of sync
- Used in CI pipeline

**Synchronization Targets**

```mermaid
graph LR
    VER["version.json"]
    
    subgraph "Distribution Files"
        PLUGIN[".claude-plugin/plugin.json"]
        MARKET[".claude-plugin/marketplace.json"]
    end
    
    subgraph "Documentation Files"
        README["README.md"]
        QUICK["QUICKSTART.md"]
        ROADMAP["ROADMAP.md"]
    end
    
    subgraph "Generated Assets"
        SOCIAL["assets/social-preview.html"]
    end
    
    VER -->|"update-docs.py"| PLUGIN
    VER --> MARKET
    VER --> README
    VER --> QUICK
    VER --> ROADMAP
    VER --> SOCIAL
```

Sources: [scripts/validate-skills.py:188-195]()

---

## Skill Validation System

### Architecture: Strategy Pattern

The `validate-skills.py` script implements a modular checker system using the Strategy pattern. Each checker inherits from `BaseChecker` and validates a specific aspect of skill structure.

**Checker Class Hierarchy**

```mermaid
classDiagram
    class BaseChecker {
        <<abstract>>
        +name: str
        +category: str
        +_extract_frontmatter(Path) FrontmatterResult
        +check(Path, str)* list[ValidationIssue]
    }
    
    class YamlChecker {
        +name = "yaml"
        +category = "yaml"
        +check() list[ValidationIssue]
    }
    
    class RequiredFieldsChecker {
        +name = "required-fields"
        +category = "yaml"
        +check() list[ValidationIssue]
    }
    
    class MetadataFieldsChecker {
        +name = "metadata-fields"
        +category = "yaml"
        +check() list[ValidationIssue]
    }
    
    class CrossRefChecker {
        +name = "crossrefs"
        +_build_graph(Path) dict
        +_check_bidirectional() list
        +_check_orphans() list
        +check() list[ValidationIssue]
    }
    
    class WorkflowDefinitionChecker {
        +name = "workflow-definition"
        +check() list[ValidationIssue]
    }
    
    class ManifestDagChecker {
        +name = "manifest-dag"
        +_detect_cycles() list
        +_check_definition_consistency() list
        +check() list[ValidationIssue]
    }
    
    BaseChecker <|-- YamlChecker
    BaseChecker <|-- RequiredFieldsChecker
    BaseChecker <|-- MetadataFieldsChecker
    BaseChecker <|-- CrossRefChecker
    BaseChecker <|-- WorkflowDefinitionChecker
    BaseChecker <|-- ManifestDagChecker
```

Sources: [scripts/validate-skills.py:336-367]()

### Validation Categories

The script supports four validation categories via `--check` flag:

| Category | Checkers Included | Purpose |
|----------|-------------------|---------|
| `yaml` | YamlChecker, RequiredFieldsChecker, MetadataFieldsChecker, DescriptionFormatChecker, ScopeEnumChecker, OutputFormatEnumChecker, CoreWorkflowStepCountChecker, WhenToUseFormatChecker, SectionOrderChecker, LineCountChecker | YAML frontmatter structure and content |
| `references` | ReferencesDirectoryChecker, ReferenceFileCountChecker, NonStandardHeadersChecker | Reference file structure and standards compliance |
| `workflows` | WorkflowDefinitionChecker, ManifestDagChecker, WorkflowOrphanChecker | Workflow YAML definitions and manifest DAG |
| `crossrefs` | CrossRefChecker | Bidirectional related-skills validation and orphan detection |

Sources: [scripts/validate-skills.py:1825-1843]()

### YAML Frontmatter Validation

**Required Fields**

```yaml
---
name: skill-name                    # Required
description: Use when...            # Required
license: MIT
metadata:                           # Required
  author: https://github.com/...
  version: "1.0.0"
  triggers: keyword1, keyword2      # Required
  role: specialist                  # Required
  scope: implementation             # Required
  output-format: code               # Required
  domain: frontend                  # Required
  related-skills: skill1, skill2    # Required
---
```

**Validation Checks**

| Check | Class | Severity | Purpose |
|-------|-------|----------|---------|
| YAML Parsing | `YamlChecker` | ERROR | Validates frontmatter is parseable YAML |
| Required Fields | `RequiredFieldsChecker` | ERROR | Ensures `name` and `description` exist |
| Name Format | `NameFormatChecker` | ERROR | Validates name uses only `[a-zA-Z0-9-]+` |
| Description Length | `DescriptionLengthChecker` | WARNING | Warns if >1024 chars |
| Description Format | `DescriptionFormatChecker` | WARNING | Checks starts with "Use when" |
| Metadata Fields | `MetadataFieldsChecker` | ERROR | Validates all required metadata sub-fields |

Sources: [scripts/validate-skills.py:136-142](), [scripts/validate-skills.py:369-426](), [scripts/validate-skills.py:428-451]()

### Metadata Enum Validation

The system validates enumerated metadata fields against known values:

**Valid Enum Values**

```python
VALID_SCOPES = {
    "implementation", "review", "design", "system-design",
    "analysis", "testing", "infrastructure", "optimization", "architecture",
}

VALID_OUTPUT_FORMATS = {
    "code", "document", "report", "architecture",
    "analysis", "manifests", "specification", "schema",
    "analysis-and-code",
}

KNOWN_DOMAINS = {
    "language", "backend", "frontend", "infrastructure", "api-architecture",
    "quality", "devops", "security", "data-ml", "platform", "specialized",
    "workflow",
}
```

**Enum Checker Implementation**

The `MetadataEnumChecker` base class provides generic enum validation:

```python
class MetadataEnumChecker(BaseChecker):
    field_name: str = ""
    valid_values: frozenset[str] = frozenset()
    
    def check(self, skill_path: Path, skill_name: str) -> list[ValidationIssue]:
        # Extract metadata
        value = metadata.get(self.field_name)
        if value not in self.valid_values:
            return [ValidationIssue(severity=Severity.WARNING, ...)]
```

Specialized subclasses:
- `ScopeEnumChecker` validates `metadata.scope`
- `OutputFormatEnumChecker` validates `metadata.output-format`

Sources: [scripts/validate-skills.py:152-161](), [scripts/validate-skills.py:740-783]()

### Reference File Validation

**Directory Structure Requirements**

```
skills/skill-name/
├── SKILL.md           # Main skill file (80-100 non-blank lines)
└── references/        # Required directory
    ├── topic-a.md     # At least 1 reference file required
    ├── topic-b.md
    └── topic-c.md
```

**Reference File Checks**

| Check | Class | Severity | Purpose |
|-------|-------|----------|---------|
| Directory Exists | `ReferencesDirectoryChecker` | ERROR | Validates `references/` exists |
| File Count | `ReferenceFileCountChecker` | WARNING | Warns if no .md files found |
| Standard Headers | `NonStandardHeadersChecker` | ERROR | Detects non-spec headers like "Reference for:" and "Load when:" |

The `NonStandardHeadersChecker` enforces Agent Skills specification compliance by flagging project-specific headers that should be removed:

```python
# Checks first 10 lines for non-standard headers
has_ref_for = "Reference for:" in header_text
has_load_when = "Load when:" in header_text

if has_ref_for or has_load_when:
    # ERROR: must be removed
```

Sources: [scripts/validate-skills.py:640-738]()

### Cross-Reference System

The `CrossRefChecker` validates the bidirectional `related-skills` graph and detects orphaned skills.

**Cross-Reference Graph Structure**

```mermaid
graph TB
    subgraph "Graph Building (_build_graph)"
        SCAN["Scan skills/ directory"]
        EXTRACT["Extract metadata.related-skills"]
        PARSE["Split comma-separated values"]
        GRAPH["Build adjacency list<br/>dict[str, set[str]]"]
        
        SCAN --> EXTRACT
        EXTRACT --> PARSE
        PARSE --> GRAPH
    end
    
    subgraph "Bidirectional Check (_check_bidirectional)"
        ITERATE["For each skill → refs pair"]
        CHECK_REV["Check if ref → skill exists"]
        WARN_UNIDIRECTIONAL["WARNING: Unidirectional reference"]
        
        ITERATE --> CHECK_REV
        CHECK_REV --> WARN_UNIDIRECTIONAL
    end
    
    subgraph "Orphan Detection (_check_orphans)"
        BUILD_REF["Build set of referenced skills"]
        FIND_ORPHANS["Find skills with:<br/>- no outgoing refs<br/>- no incoming refs"]
        WARN_ORPHAN["WARNING: Orphan skill"]
        
        BUILD_REF --> FIND_ORPHANS
        FIND_ORPHANS --> WARN_ORPHAN
    end
    
    GRAPH --> ITERATE
    GRAPH --> BUILD_REF
```

**Example: Bidirectional Validation**

```
Skill A: related-skills: skill-b, skill-c
Skill B: related-skills: skill-a
Skill C: related-skills: skill-d

Result:
✓ A ↔ B (bidirectional)
⚠ A → C but C ↛ A (unidirectional warning)
⚠ C is orphan (references non-existent skill-d)
```

Sources: [scripts/validate-skills.py:1546-1630]()

### Workflow Validation

The workflow validation system checks YAML definitions and the manifest DAG structure.

**Workflow Definition Schema**

```yaml
command: "phase:command-name"
path: "commands/path/to/command.md"
description: "docs/workflow/description.md"
phase: "execution"              # Required for phased commands
status: "existing"              # existing | planned | deprecated
inputs:
  - name: "ticket-key"
    type: "string"
    required: true
    description: "Jira ticket key"
outputs:
  - name: "implementation"
    type: "file"
requires:
  - "ticketing"
  - "documentation"
```

**Workflow Validation Checks**

| Check | Validator | Purpose |
|-------|-----------|---------|
| Definition Schema | `WorkflowDefinitionChecker` | Required fields, enum values, path resolution |
| Manifest Structure | `ManifestDagChecker` | Phase dependencies, command references, DAG cycles |
| Orphan Detection | `WorkflowOrphanChecker` | .md files without YAML definitions |

**DAG Cycle Detection Algorithm**

```mermaid
graph TB
    subgraph "DFS Cycle Detection"
        INIT["Initialize colors:<br/>WHITE=unvisited<br/>GRAY=in-progress<br/>BLACK=completed"]
        START["For each WHITE node"]
        DFS["DFS(node):<br/>1. Mark GRAY<br/>2. Add to path<br/>3. Visit neighbors"]
        CHECK["If neighbor is GRAY?"]
        CYCLE["Cycle detected!<br/>Extract cycle from path"]
        CONTINUE["If neighbor is WHITE:<br/>Recurse DFS(neighbor)"]
        COMPLETE["Mark BLACK<br/>Remove from path"]
        
        INIT --> START
        START --> DFS
        DFS --> CHECK
        CHECK -->|Yes| CYCLE
        CHECK -->|No| CONTINUE
        CONTINUE --> COMPLETE
    end
```

The checker uses three colors (WHITE=0, GRAY=1, BLACK=2) to track visit status during DFS traversal:

```python
class DFSColor(IntEnum):
    WHITE = 0  # Unvisited
    GRAY = 1   # In progress
    BLACK = 2  # Completed

def _detect_cycles(self, phases: dict, manifest_path: Path):
    color = {node: DFSColor.WHITE for node in graph}
    path: list[str] = []
    
    def dfs(node: str):
        color[node] = DFSColor.GRAY
        path.append(node)
        for neighbor in graph.get(node, []):
            if color[neighbor] == DFSColor.GRAY:
                # Cycle detected: extract from path
                cycle = path[path.index(neighbor):] + [neighbor]
                issues.append(f"Cycle: {' -> '.join(cycle)}")
```

Sources: [scripts/validate-skills.py:959-1167](), [scripts/validate-skills.py:1169-1423](), [scripts/validate-skills.py:228-233]()

### Count Consistency Validation

The `CountConsistencyChecker` validates that skill and reference counts in documentation match actual counts.

**Count Detection Algorithm**

```python
# Count actual skills
skill_count = sum(
    1 for d in skills_dir.iterdir()
    if d.is_dir() and (d / "SKILL.md").exists()
)

# Count actual reference files
ref_count = sum(1 for ref in skills_dir.rglob("references/*.md"))

# Check patterns in documentation files
skill_patterns = [
    r"(\d+)\s*(?:specialized\s+)?skills",
    r"(\d+)\s*Skills",
]

ref_patterns = [
    r"(\d+)\s*[Rr]eference\s*[Ff]iles",
]
```

**Files Checked**

```
.claude-plugin/plugin.json
.claude-plugin/marketplace.json
README.md
ROADMAP.md
QUICKSTART.md
assets/social-preview.html
```

Sources: [scripts/validate-skills.py:1474-1539]()

---

## Markdown Validation

The `validate-markdown.py` script checks for common markdown parsing issues that break documentation rendering.

### Validation Checks

| Check | Severity | Purpose |
|-------|----------|---------|
| HTML Comments in Tables | ERROR | Detects `<!--` inside table rows (breaks rendering) |
| Unclosed Code Blocks | ERROR | Validates ` ``` ` fences are properly closed |
| Table Column Consistency | WARNING | Ensures row column counts match header |
| Table Separator Format | ERROR | Validates separator rows use `---` format |

**Example: HTML Comment Detection**

```markdown
| Column 1 | Column 2 |
|----------|----------|
| Value    | <!-- comment --> | ❌ ERROR

| Column 1 | Column 2 |
|----------|----------|
| Value    | Data     | ✓ PASS
```

**Code Block Validation**

```python
# Tracks code fence state
in_code_block = False
code_fence_count = 0

for line in content.split("\n"):
    if line.strip().startswith("```"):
        in_code_block = not in_code_block
        code_fence_count += 1

if in_code_block:
    # ERROR: Unclosed code block
```

Sources: [.github/workflows/validate.yml:26-27]()

---

## CI/CD Integration

### Reusable Validation Workflow

The `validate.yml` workflow provides a reusable quality gate for all commits and releases.

**Workflow Definition**

```yaml
name: Validate Skills

on:
  workflow_call:

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-python@v6
        with:
          python-version: "3.x"
      - run: pip install pyyaml
      - run: python scripts/validate-skills.py
      - run: python scripts/validate-markdown.py --check
      - run: python scripts/update-docs.py --check
```

**Exit Code Behavior**

All validation steps must exit with code 0 for the workflow to pass:
- `validate-skills.py`: Exit 0 = no errors (warnings allowed), Exit 1 = errors found
- `validate-markdown.py --check`: Exit 0 = pass, Exit 1 = validation failures
- `update-docs.py --check`: Exit 0 = in sync, Exit 1 = out of sync

Sources: [.github/workflows/validate.yml:1-31]()

### Release Pipeline Integration

The `release.yml` workflow uses `validate.yml` as a quality gate before deployment.

**Release Flow**

```mermaid
graph TB
    PUSH["git push --tags v*"]
    
    subgraph "validate job (uses validate.yml)"
        V_SKILL["validate-skills.py"]
        V_MD["validate-markdown.py --check"]
        V_DOCS["update-docs.py --check"]
        V_RESULT["Exit 0 or 1"]
    end
    
    subgraph "release job (needs: validate)"
        EXTRACT["Extract version from tag"]
        CHANGELOG["Extract release notes<br/>from CHANGELOG.md"]
        BUILD["npm run build<br/>(documentation site)"]
        DEPLOY["Deploy to GitHub Pages"]
        RELEASE["Create GitHub Release"]
    end
    
    PUSH --> V_SKILL
    V_SKILL --> V_MD
    V_MD --> V_DOCS
    V_DOCS --> V_RESULT
    
    V_RESULT -->|Exit 0| EXTRACT
    V_RESULT -.->|Exit 1| BLOCK["❌ Release blocked"]
    
    EXTRACT --> CHANGELOG
    CHANGELOG --> BUILD
    BUILD --> DEPLOY
    DEPLOY --> RELEASE
```

**Key Integration Points**

1. **Quality Gate**: `needs: validate` blocks release on validation failures
2. **Version Extraction**: Tag name stripped to version number
3. **Changelog Parsing**: Awk script extracts version-specific notes
4. **Artifact Upload**: Site built and deployed atomically

```yaml
jobs:
  validate:
    uses: ./.github/workflows/validate.yml
  
  release:
    needs: validate  # Blocks if validation fails
    runs-on: ubuntu-latest
    steps:
      - name: Extract version from tag
        run: echo "VERSION=${GITHUB_REF#refs/tags/v}" >> $GITHUB_OUTPUT
```

Sources: [.github/workflows/release.yml:1-91]()

---

## Local Development Workflow

### Running Validations Locally

Before committing changes, run validation scripts locally to catch issues early.

**Validate Single Skill**

```bash
# YAML frontmatter and structure
python scripts/validate-skills.py --skill react-expert

# References only
python scripts/validate-skills.py --skill react-expert --check references
```

**Validate All Skills**

```bash
# Full validation suite
python scripts/validate-skills.py

# JSON output for parsing
python scripts/validate-skills.py --format json
```

**Validate Markdown**

```bash
# Check all markdown files
python scripts/validate-markdown.py --check
```

**Sync Version Info**

```bash
# Update documentation with version.json counts
python scripts/update-docs.py

# Verify synchronization (CI mode)
python scripts/update-docs.py --check
```

Sources: [CONTRIBUTING.md:62-68]()

### Validation Output Format

**Table Format (Human-Readable)**

```
================================================================================
SKILL VALIDATION REPORT
================================================================================

SKILL ISSUES:
--------------------------------------------------------------------------------

  react-expert:
    [ERROR] yaml: Missing required field: description
    [WARN ] description-format: Description should start with 'Use when'

CROSS-REFERENCE ISSUES:
--------------------------------------------------------------------------------
  [WARN ] 'react-expert' references 'nextjs-developer' but not vice versa

================================================================================
SUMMARY
================================================================================
  Skills validated: 66
  Total errors:     1
  Total warnings:   2

  STATUS: FAILED (errors found)
```

**JSON Format (CI Integration)**

```json
{
  "results": [
    {
      "skill": "react-expert",
      "issues": [
        {
          "severity": "error",
          "check": "yaml",
          "message": "Missing required field: description",
          "file": "skills/react-expert/SKILL.md"
        }
      ],
      "has_errors": true,
      "has_warnings": false
    }
  ],
  "summary": {
    "total_skills": 66,
    "total_errors": 1,
    "total_warnings": 2,
    "has_errors": true
  }
}
```

Sources: [scripts/validate-skills.py:1659-1739]()

---

## Validation Issue Severity

The validation system uses two severity levels with different behavioral implications:

| Severity | Exit Code Impact | Use Cases |
|----------|------------------|-----------|
| `ERROR` | Causes exit 1 | Missing required fields, YAML parse errors, broken references, DAG cycles |
| `WARNING` | Allows exit 0 | Style issues, enum suggestions, unidirectional cross-refs, orphan skills |

**Severity Decision Matrix**

```mermaid
graph TD
    ISSUE["Validation Issue"]
    
    BREAK["Breaks functionality?"]
    SPEC["Violates spec?"]
    CONSISTENCY["Breaks consistency?"]
    
    ERROR["Severity: ERROR"]
    WARNING["Severity: WARNING"]
    
    ISSUE --> BREAK
    BREAK -->|Yes| ERROR
    BREAK -->|No| SPEC
    
    SPEC -->|Yes| ERROR
    SPEC -->|No| CONSISTENCY
    
    CONSISTENCY -->|Yes| ERROR
    CONSISTENCY -->|No| WARNING
```

**Examples**

```python
# ERROR: Breaks functionality
ValidationIssue(
    severity=Severity.ERROR,
    message="Missing SKILL.md file"
)

# ERROR: Violates Agent Skills spec
ValidationIssue(
    severity=Severity.ERROR,
    message="Has non-standard headers ('Reference for:') - must be removed"
)

# WARNING: Style suggestion
ValidationIssue(
    severity=Severity.WARNING,
    message="Description should start with 'Use when' (trigger-only format)"
)

# WARNING: Graph inconsistency (non-breaking)
ValidationIssue(
    severity=Severity.WARNING,
    message="'react-expert' references 'nextjs-developer' but not vice versa"
)
```

Sources: [scripts/validate-skills.py:223-226](), [scripts/validate-skills.py:244-259]()

---

## Data Classes and Type System

The validation system uses dataclasses for type-safe issue tracking and reporting.

**Type Hierarchy**

```mermaid
classDiagram
    class Severity {
        <<enumeration>>
        ERROR
        WARNING
    }
    
    class ValidationIssue {
        +skill: str
        +check: str
        +severity: Severity
        +message: str
        +file: str | None
        +to_dict() dict
    }
    
    class ValidationResult {
        +skill: str
        +issues: list[ValidationIssue]
        +has_errors: bool
        +has_warnings: bool
        +to_dict() dict
    }
    
    class ValidationReport {
        +results: list[ValidationResult]
        +count_issues: list[ValidationIssue]
        +workflow_issues: list[ValidationIssue]
        +crossref_issues: list[ValidationIssue]
        +has_errors: bool
        +total_errors: int
        +total_warnings: int
        +to_dict() dict
    }
    
    class FrontmatterResult {
        +frontmatter: dict
        +body: str
        +skill_md: Path
    }
    
    ValidationIssue --> Severity
    ValidationResult --> ValidationIssue
    ValidationReport --> ValidationResult
    ValidationReport --> ValidationIssue
```

**FrontmatterResult Usage**

The `_extract_frontmatter()` helper safely extracts YAML frontmatter and body:

```python
@dataclass
class FrontmatterResult:
    frontmatter: dict      # Parsed YAML
    body: str              # Markdown content after frontmatter
    skill_md: Path         # Path to SKILL.md file

# Usage in checkers
result = self._extract_frontmatter(skill_path)
if result is None:
    return []  # YamlChecker will report parse errors

metadata = result.frontmatter.get("metadata", {})
```

Sources: [scripts/validate-skills.py:223-331]()

---

## Checker Registration System

The `SkillValidator` class registers and orchestrates all checkers.

**Checker Registration**

```python
class SkillValidator:
    def __init__(self, check_category: str | None = None, skill_filter: str | None = None):
        # Register all checkers
        all_checkers = [
            YamlChecker(),
            RequiredFieldsChecker(),
            MetadataFieldsChecker(),
            NameFormatChecker(),
            DescriptionLengthChecker(),
            DescriptionFormatChecker(),
            ScopeEnumChecker(),
            OutputFormatEnumChecker(),
            CoreWorkflowStepCountChecker(),
            WhenToUseFormatChecker(),
            SectionOrderChecker(),
            LineCountChecker(),
            ReferencesDirectoryChecker(),
            ReferenceFileCountChecker(),
            NonStandardHeadersChecker(),
        ]
        
        # Filter by category if specified
        if check_category:
            self.checkers = [c for c in all_checkers if c.category == check_category]
        else:
            self.checkers = all_checkers
```

**Validation Execution**

```python
def validate(self) -> ValidationReport:
    report = ValidationReport()
    
    # Find all skill directories
    skill_dirs = sorted([
        d for d in self.skills_dir.iterdir()
        if d.is_dir() and not d.name.startswith(".")
    ])
    
    # Run checks on each skill
    for skill_dir in skill_dirs:
        result = ValidationResult(skill=skill_dir.name)
        for checker in self.checkers:
            issues = checker.check(skill_dir, skill_dir.name)
            result.issues.extend(issues)
        report.results.append(result)
    
    return report
```

Sources: [scripts/validate-skills.py:1747-1818]()

---

## YAML Parsing Strategy

The validation system supports environments with and without PyYAML.

**Dual Parser Architecture**

```python
try:
    import yaml
    HAS_PYYAML = True
except ImportError:
    HAS_PYYAML = False

def parse_yaml(yaml_str: str) -> dict:
    """Parse YAML using PyYAML if available, otherwise use simple parser."""
    if HAS_PYYAML:
        return yaml.safe_load(yaml_str) or {}
    return simple_yaml_parse(yaml_str)
```

**Simple Parser Implementation**

The fallback parser handles skill frontmatter structure:

```python
def simple_yaml_parse(yaml_str: str) -> dict:
    """
    Simple YAML parser for skill frontmatter:
    - Simple key: value pairs
    - Lists with - prefix
    - One level of nested mappings (metadata:)
    """
    result = {}
    current_key = None
    current_collection = None
    collection_type = None  # "list" or "dict"
    
    for line in yaml_str.strip().split("\n"):
        # Handle list items (  - item)
        if line.startswith("  - "):
            if collection_type == "list":
                current_collection.append(line.strip().lstrip("- "))
        
        # Handle nested mappings (  key: value)
        elif line.startswith("  ") and ":" in line:
            if collection_type == "dict":
                key, value = line.strip().split(":", 1)
                current_collection[key.strip()] = value.strip().strip('"')
        
        # Handle top-level keys
        elif ":" in line and not line.startswith(" "):
            # Save previous collection
            if current_key:
                result[current_key] = current_collection
            
            # Parse new key
            key, value = line.split(":", 1)
            if value.strip():
                result[key.strip()] = value.strip().strip('"')
            else:
                current_key = key.strip()
                current_collection = None
                collection_type = None
    
    return result
```

This ensures CI environments without PyYAML can still run validation.

Sources: [scripts/validate-skills.py:32-129]()

---

## Validation Best Practices

### Pre-Commit Checklist

Run these commands before committing changes:

```bash
# 1. Validate the specific skill you modified
python scripts/validate-skills.py --skill your-skill-name

# 2. Check markdown syntax
python scripts/validate-markdown.py --check

# 3. Update documentation counts (if you added/removed skills)
python scripts/update-docs.py

# 4. Verify synchronization
python scripts/update-docs.py --check

# 5. Run full validation suite
python scripts/validate-skills.py
```

### Common Validation Errors

**Error: Missing YAML frontmatter**

```markdown
# React Expert

Your skill content here...
```

**Fix**: Add frontmatter at the top:

```markdown
---
name: react-expert
description: Use when building React applications...
metadata:
  triggers: react, hooks, components
  ...
---

# React Expert

Your skill content here...
```

**Error: Invalid name format**

```yaml
name: React Expert  # ❌ Contains space
```

**Fix**: Use hyphens only:

```yaml
name: react-expert  # ✓ Valid
```

**Error: Unidirectional cross-reference**

```yaml
# skills/react-expert/SKILL.md
metadata:
  related-skills: nextjs-developer, typescript-pro
```

```yaml
# skills/nextjs-developer/SKILL.md
metadata:
  related-skills: typescript-pro  # ❌ Doesn't reference react-expert
```

**Fix**: Add bidirectional reference:

```yaml
# skills/nextjs-developer/SKILL.md
metadata:
  related-skills: react-expert, typescript-pro  # ✓ Bidirectional
```

**Error: Non-standard reference headers**

```markdown
# Authentication Guide

> Reference for: NestJS Expert
> Load when: Implementing JWT authentication
```

**Fix**: Remove project-specific headers (not in Agent Skills spec):

```markdown
# Authentication Guide

This guide covers JWT authentication patterns in NestJS...
```

Sources: [CONTRIBUTING.md:62-68](), [scripts/validate-skills.py:696-737]()

---


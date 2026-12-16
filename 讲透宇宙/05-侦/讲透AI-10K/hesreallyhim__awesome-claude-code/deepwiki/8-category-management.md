<!-- source: DeepWiki mcp.deepwiki.com · repo hesreallyhim/awesome-claude-code · page 8 Category Management · fetched 2026-11-19 -->

# Category Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yaml](config.yaml)
- [resources/categories.py](resources/categories.py)
- [scripts/manage_categories.py](scripts/manage_categories.py)

</details>



## Purpose and Scope

This document describes the category management system in the `awesome-claude-code` repository. Categories provide the organizational structure for all resources in the collection, grouping them into types such as Agent Skills, Workflows, Tooling, and Slash-Commands. The category system is implemented through a centralized configuration file and utilized by the generation pipeline to produce the table of contents and section headers in the README.

For detailed information about category configuration schema and fields, see [Category Configuration](#8.1). For step-by-step instructions on adding new categories, see [Adding Categories](#8.2).

---

## Category System Architecture

The category management system follows a **configuration-as-data** pattern. The single source of truth for all category definitions and their rendering order is `config.yaml` [config.yaml:1-3](). This file is consumed by `resources/categories.py` for validation [resources/categories.py:1-7]() and by the README generation scripts to build the final documentation structure.

**Diagram: Category System Data Flow**

```mermaid
graph TB
    ["config.yaml"] -- "Defines Order & Metadata" --> ["generate_readme.py"]
    ["config.yaml"] -- "Parsed by" --> ["resources/categories.py"]
    
    subgraph "Management Tools"
        ["scripts/manage_categories.py"] -- "Edits" --> ["config.yaml"]
        ["scripts/sync_issue_form.py"] -- "Reads" --> ["config.yaml"]
    end
    
    subgraph "Data Sources"
        ["THE_RESOURCES_TABLE_NEW.csv"] -- "Resource Data" --> ["generate_readme.py"]
    end
    
    subgraph "Outputs"
        ["README.md"]
        ["recommend-resource.yml"]
    end
    
    ["generate_readme.py"] --> ["README.md"]
    ["scripts/sync_issue_form.py"] --> ["recommend-resource.yml"]
```

**Sources:** [config.yaml:1-7](), [resources/categories.py:1-7](), [scripts/manage_categories.py:2-17]()

---

## Category Data Model

Categories are defined in `config.yaml` with a structured set of fields that control their display, sub-category hierarchy, and submission availability. While the full schema is detailed in [Category Configuration](#8.1), the primary fields include:

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Display name; must match CSV "Category" column | `"Agent Orchestration"` |
| `prefix` | Vestigial ID prefix (grandfathered) | `"orchestration"` |
| `submittable` | If `false`, category is hidden from issue forms | `false` |
| `subcategories` | List of nested sub-sections | `[{name: "Ralph Wiggum"}]` |
| `description` | Optional blurb rendered under the heading | `"Custom agent skills..."` |

The order of items in the `categories` list determines the order of sections in the generated README [config.yaml:6-14]().

**Sources:** [config.yaml:6-22](), [resources/categories.py:19-25]()

---

## Category Integration Points

Categories integrate with multiple systems throughout the repository, ensuring that new additions are reflected in both documentation and contribution workflows.

**Diagram: Category Integration in Code Entity Space**

```mermaid
graph LR
    subgraph "Configuration Space"
        ["config.yaml"]
    end
    
    subgraph "Data Space"
        ["THE_RESOURCES_TABLE_NEW.csv"]
    end
    
    subgraph "Logic Space"
        ["resources/categories.py"]
        ["scripts/manage_categories.py"]
    end
    
    subgraph "Output Space"
        ["README.md"]
        ["recommend-resource.yml"]
    end
    
    ["config.yaml"] -- "category_names()" --> ["resources/categories.py"]
    ["resources/categories.py"] -- "Validates CSV" --> ["THE_RESOURCES_TABLE_NEW.csv"]
    ["config.yaml"] -- "sync_issue_form.py" --> ["recommend-resource.yml"]
    ["scripts/manage_categories.py"] -- "Text Splicing" --> ["config.yaml"]
    ["config.yaml"] -- "Layout Logic" --> ["README.md"]
```

**Key Integration Points:**

1. **README Generation**: The list order in `config.yaml` is the ONLY place category and sub-category order is defined [config.yaml:1-3]().
2. **Issue Form Sync**: The `recommend-resource.yml` GitHub issue form dropdown is automatically kept in sync with `config.yaml` via `scripts/sync_issue_form.py` [scripts/manage_categories.py:9-13]().
3. **CSV Validation**: `resources/categories.py` provides `category_names()` to validate that the "Category" column in the CSV matches the configuration [resources/categories.py:24-25]().
4. **Management Script**: `scripts/manage_categories.py` allows for programmatic additions and removals using targeted text splicing to preserve YAML comments [scripts/manage_categories.py:2-7]().

**Sources:** [config.yaml:1-3](), [resources/categories.py:24-25](), [scripts/manage_categories.py:2-17]()

---

## Category Lifecycle

1. **Definition**: A category is added to `config.yaml`. This can be done manually or via `scripts/manage_categories.py add` [scripts/manage_categories.py:20-21]().
2. **Syncing**: The `sync_issue_form.py` script (run in pre-commit) updates the GitHub Issue template so contributors can select the new category [scripts/manage_categories.py:20-22]().
3. **Classification**: Resources in `THE_RESOURCES_TABLE_NEW.csv` are assigned the new `Category` name.
4. **Generation**: The generation pipeline reads the updated config and CSV to produce new sections in `README.md` and the 44+ alternative view files.
5. **Removal Protection**: The `manage_categories.py` script includes a guard that prevents removing a category if it still contains active resources in the CSV [scripts/manage_categories.py:98-109]().

**Sources:** [config.yaml:20-22](), [scripts/manage_categories.py:9-17](), [scripts/manage_categories.py:98-109]()

---


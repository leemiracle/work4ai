<!-- source: DeepWiki mcp.deepwiki.com · repo aaif-goose/goose · page 4 Recipes & Scheduling · fetched 2026-11-13 -->

# Recipes & Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/goose-cli/src/commands/recipe.rs](crates/goose-cli/src/commands/recipe.rs)
- [crates/goose-cli/src/recipes/github_recipe.rs](crates/goose-cli/src/recipes/github_recipe.rs)
- [crates/goose-cli/src/recipes/mod.rs](crates/goose-cli/src/recipes/mod.rs)
- [crates/goose-cli/src/recipes/print_recipe.rs](crates/goose-cli/src/recipes/print_recipe.rs)
- [crates/goose-cli/src/recipes/recipe.rs](crates/goose-cli/src/recipes/recipe.rs)
- [crates/goose-cli/src/recipes/search_recipe.rs](crates/goose-cli/src/recipes/search_recipe.rs)
- [crates/goose-mcp/src/subprocess.rs](crates/goose-mcp/src/subprocess.rs)
- [crates/goose/src/recipe/mod.rs](crates/goose/src/recipe/mod.rs)
- [crates/goose/src/subprocess.rs](crates/goose/src/subprocess.rs)
- [crates/goose/tests/subprocess_cleanup.rs](crates/goose/tests/subprocess_cleanup.rs)

</details>



Overview of the Recipe system and task scheduling/orchestration. Links to child pages.

Recipes are reusable configurations that package instructions, tools (extensions), and goals into a single unit. They allow users to standardize agent behavior for specific tasks and share those workflows with others. Scheduling extends this by allowing recipes to run autonomously at defined intervals.

## Recipe System

The Recipe system is built around a structured YAML or JSON schema that defines how an agent should behave and what resources it can access. The `Recipe` struct [crates/goose/src/recipe/mod.rs:42-87]() acts as the core data model, containing fields for `instructions`, `prompt`, `extensions`, `parameters`, `sub_recipes`, and `retry` [crates/goose/src/recipe/mod.rs:55-86]().

Recipes support dynamic execution through **Template Variables**. Using `{{ variable_name }}` syntax, authors can define parameters that are filled at runtime. The `RecipeParameter` [crates/goose/src/recipe/mod.rs:197-207]() supports various input types including `String`, `Boolean`, `Number`, `Date`, and `File` [crates/goose/src/recipe/mod.rs:175-184](). The `File` type allows importing content directly from a file path into the prompt during the build process.

### Key Components
*   **Discovery**: Goose searches for recipes in local directories and configured GitHub repositories via `search_recipe::load_recipe_file` [crates/goose-cli/src/recipes/search_recipe.rs:11-19]() and `retrieve_recipe_from_github` [crates/goose-cli/src/recipes/github_recipe.rs:33-66](). The `GOOSE_RECIPE_GITHUB_REPO` configuration key [crates/goose-cli/src/recipes/github_recipe.rs:32]() specifies the remote repository. Recipes can be stored globally or locally.
*   **Validation**: The system validates recipe templates using validation commands [crates/goose-cli/src/commands/recipe.rs:10-22]() to ensure required parameters and schema integrity.
*   **Interactive Parameters**: The CLI can prompt users for missing parameters during execution via a callback mechanism [crates/goose-cli/src/recipes/recipe.rs:13-19]().
*   **Deep Linking**: Recipes can be encoded into `goose://recipe?config=...` URLs using recipe deeplink encoding [crates/goose-cli/src/commands/recipe.rs:168-191](), allowing sharing and launching in the Desktop app.

For details, see [Recipe System](#4.1).

### Recipe Lifecycle Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent: Review my Rust code"]
        YAML["recipe.yaml"]
    end

    subgraph "Code Entity Space"
        LocalRecipes["local_recipes.rs"]
        GitHubRecipes["github_recipe.rs"]
        SearchRecipe["search_recipe::load_recipe_file"]
        BuildRecipe["build_recipe_from_template"]
        RecipeStruct["Recipe Struct (crates/goose/src/recipe/mod.rs)"]
        Validation["validate_recipe_template_from_file"]
        CLILoadRecipe["goose-cli::recipes::recipe::load_recipe"]
    end

    UserIntent --> YAML
    YAML --> SearchRecipe
    SearchRecipe --> LocalRecipes
    SearchRecipe --> GitHubRecipes
    LocalRecipes --> CLILoadRecipe
    GitHubRecipes --> CLILoadRecipe
    CLILoadRecipe --> BuildRecipe
    BuildRecipe --> Validation
    Validation --> RecipeStruct
```
Sources: [crates/goose/src/recipe/mod.rs:42-87](), [crates/goose-cli/src/recipes/search_recipe.rs:11-19](), [crates/goose-cli/src/recipes/github_recipe.rs:33-66](), [crates/goose-cli/src/commands/recipe.rs:10-22](), [crates/goose-cli/src/recipes/recipe.rs:21-38]()

## Scheduling & Automation

Scheduling allows for the automated, cron-based execution of recipes. This is managed by the scheduler subsystem and exposed via scheduling utilities. The system stores job instances which contain the recipe source path, cron expression, and execution metadata.

The CLI provides commands for user management, including adding and listing jobs. The Desktop UI also offers a management view for monitoring, pausing, and editing active schedules.

For details, see [Scheduling & Automation](#4.2).

## Subagents & Multi-Agent Orchestration

Recipes can define `sub_recipes` [crates/goose/src/recipe/mod.rs:119-129](), enabling complex, multi-stage workflows where a lead agent spawns worker agents to handle specific sub-tasks.

When a recipe with sub-recipes is executed, the system resolves sub-recipe paths relative to the parent recipe's location. The `SubRecipe` struct allows passing specific parameters (`values`) to the child agent [crates/goose/src/recipe/mod.rs:119-129](). The CLI supports adding additional sub-recipes dynamically at runtime.

For details, see [Subagents & Multi-Agent Orchestration](#4.3).

### Orchestration Flow Diagram

```mermaid
graph LR
    subgraph "Agent Logic"
        LeadAgent["Agent (crates/goose/src/agents/agent.rs)"]
        SubagentTool["SubagentExecutionTool"]
    end

    subgraph "Recipe Entities"
        ParentRecipe["Recipe (crates/goose/src/recipe/mod.rs::Recipe)"]
        SubRecipeDef["SubRecipe (crates/goose/src/recipe/mod.rs::SubRecipe)"]
        BuildRecipe["build_recipe_from_template"]
    end

    ParentRecipe --> SubRecipeDef
    LeadAgent --> ParentRecipe
    ParentRecipe --> BuildRecipe
    LeadAgent --> SubagentTool
    SubagentTool --> WorkerAgent["Worker Agent"]
    WorkerAgent --> SubRecipeDef
```
Sources: [crates/goose/src/recipe/mod.rs:42-87](), [crates/goose/src/recipe/mod.rs:119-129]()

## Summary Table of Recipe Features

| Feature | Description | Code Pointer |
| :--- | :--- | :--- |
| **Parameters** | Dynamic variables (`RecipeParameter`) injected into prompts | [crates/goose/src/recipe/mod.rs:197-207]() |
| **Extensions** | `ExtensionConfig` list required for the recipe | [crates/goose/src/recipe/mod.rs:59-65]() |
| **Sub-recipes** | Hierarchical recipe execution via `SubRecipe` | [crates/goose/src/recipe/mod.rs:119-129]() |
| **Retry Logic** | `RetryConfig` for automated success validation | [crates/goose/src/recipe/mod.rs:86]() |
| **Deep Links** | Encoded URLs for sharing via `recipe_deeplink` | [crates/goose-cli/src/commands/recipe.rs:168-191]() |
| **Settings** | Model, provider, and temperature overrides | [crates/goose/src/recipe/mod.rs:99-111]() |

Sources: [crates/goose/src/recipe/mod.rs:42-207](), [crates/goose-cli/src/commands/recipe.rs:168-191]()

---


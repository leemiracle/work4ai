<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/llm-compressor · page 8 Creating Compression Recipes · fetched 2026-11-28 -->

# Creating Compression Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llmcompressor/core/events/event.py](src/llmcompressor/core/events/event.py)
- [src/llmcompressor/core/lifecycle.py](src/llmcompressor/core/lifecycle.py)
- [src/llmcompressor/core/session.py](src/llmcompressor/core/session.py)
- [src/llmcompressor/core/session_functions.py](src/llmcompressor/core/session_functions.py)
- [src/llmcompressor/recipe/__init__.py](src/llmcompressor/recipe/__init__.py)
- [src/llmcompressor/recipe/recipe.py](src/llmcompressor/recipe/recipe.py)
- [tests/llmcompressor/core/test_session_functions.py](tests/llmcompressor/core/test_session_functions.py)
- [tests/llmcompressor/recipe/test_recipe.py](tests/llmcompressor/recipe/test_recipe.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how compression recipes are defined, structured, and applied to model optimization workflows in `llm-compressor`. Compression recipes act as declarative blueprints that specify which optimization techniques, modifiers, targeting rules, and hyperparameters to apply to a model. They integrate directly with `CompressionSession` [src/llmcompressor/core/session.py:43-49]() and `CompressionLifecycle` [src/llmcompressor/core/lifecycle.py:20-31]() to orchestrate execution.

As a PARENT page, this document summarizes core recipe concepts and points to detailed child pages for technical deep-dives:
- **Recipe Format & Parsing**: See [Recipe Format & Parsing](#8.1) for details on `Recipe` [src/llmcompressor/recipe/recipe.py:28-42]`, YAML/JSON parsing, stages, metadata, and serialization.
- **Targeting Modules & Ignore Patterns**: See [Targeting Modules & Ignore Patterns](#8.2) for regex resolution, module helper utilities, sequential targets, and edge cases like MoE experts.

---

## Recipe Structure & Lifecycle Overview

Recipes are specified in YAML, JSON, or Python code (via `Recipe` and `Modifier` objects) and mapped to execution stages [src/llmcompressor/recipe/recipe.py:28-86](). The `CompressionLifecycle` class manages the initialization, event handling, and finalization of these recipe-defined modifiers [src/llmcompressor/core/lifecycle.py:20-31]().

### Recipe Architecture Mapping

The following diagram bridges natural language configuration concepts to the underlying code entities in `llmcompressor`.

```mermaid
graph TB
    subgraph "Natural Language Space"
    YAMLDoc[""YAML/JSON Recipe File""]
    StageConfig[""Stage Definition""]
    ModifierConfig[""Modifier Parameters""]
    end

    subgraph "Code Entity Space"
    RecipeCls[""Recipe (src/llmcompressor/recipe/recipe.py)""]
    ModFactory[""ModifierFactory""]
    ModBase[""Modifier Base Class""]
    Lifecycle[""CompressionLifecycle (src/llmcompressor/core/lifecycle.py)""]
    end

    YAMLDoc -->|"Recipe.create_instance()"| RecipeCls
    StageConfig -->|"Parses stages"| RecipeCls
    ModifierConfig -->|"Instantiates via"| ModFactory
    ModFactory -->|"Produces"| ModBase
    RecipeCls -->|"Holds modifiers"| Lifecycle
```

Sources:
- [src/llmcompressor/recipe/recipe.py:28-166]()
- [src/llmcompressor/core/lifecycle.py:20-115]()

---

## Recipe Formats & Parsing (Section 8.1 Linkage)

Recipes encode instructions for model modification as lists of stage-scoped modifiers [src/llmcompressor/recipe/recipe.py:28-42](). They support multiple input formats, including file paths, raw strings, Markdown code blocks, and direct lists of `Modifier` instances [src/llmcompressor/recipe/recipe.py:89-166](). 

For full details on Pydantic validation (`Recipe`), stage handling, argument overrides (`RecipeArgsInput`), and checkpoint metadata serialization, refer to [Recipe Format & Parsing](#8.1).

Sources:
- [src/llmcompressor/recipe/recipe.py:28-181]()
- [src/llmcompressor/recipe/__init__.py:10-22]()

---

## Targeting Modules & Ignore Patterns (Section 8.2 Linkage)

Modifiers use targeting rules (`targets` and `ignore`) to determine which submodules of a PyTorch model receive compression operations. Patterns support exact class names, fully-qualified module paths, and regular expressions prefixed with `re:` [tests/llmcompressor/recipe/test_recipe.py:48-71]().

### Target Resolution Architecture

The following diagram maps targeting concepts to code entity resolution paths.

```mermaid
graph TB
    subgraph "Targeting Rules"
    TargetParam[""targets (Regex / Class / Path)""]
    IgnoreParam[""ignore (Exclusions)""]
    end

    subgraph "Resolution & Matching Code Space"
    ModuleScanner[""Model Named Modules Iteration""]
    RegexMatcher[""re.match() Pattern Resolver""]
    ClassMatcher[""Module Class Name Inspection""]
    FilterCheck[""Exclusion Filter (ignore)""]
    end

    TargetParam -->|"Evaluated against"| ModuleScanner
    ModuleScanner --> RegexMatcher
    ModuleScanner --> ClassMatcher
    RegexMatcher --> FilterCheck
    ClassMatcher --> FilterCheck
    IgnoreParam -->|"Filters out"| FilterCheck
```

For detailed explanations of module helper functions, sequential target resolution, and common pitfalls such as shared embeddings or Mixture of Experts (MoE) expert targeting, see [Targeting Modules & Ignore Patterns](#8.2).

Sources:
- [src/llmcompressor/recipe/recipe.py:103-110]()
- [tests/llmcompressor/recipe/test_recipe.py:48-71]()

---

## Composition Patterns

Recipes can be combined, serialized, or dynamically generated using several built-in composition mechanisms:
- **Programmatic Modifiers**: Create recipes directly from instantiated modifiers using `Recipe.from_modifiers()` [src/llmcompressor/recipe/recipe.py:46-86]().
- **Stage Merging**: Merge multiple recipe dicts using `append_recipe_dict()` to handle sequential multi-stage execution [tests/llmcompressor/recipe/test_recipe.py:73-90]().
- **Validation**: Recipes validate modifier order dependencies (e.g., ensuring transform modifiers precede quantization modifiers) upon instantiation [tests/llmcompressor/recipe/test_recipe.py:128-211]().

Sources:
- [src/llmcompressor/recipe/recipe.py:46-86]()
- [tests/llmcompressor/recipe/test_recipe.py:73-211]()

---


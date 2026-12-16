<!-- source: DeepWiki mcp.deepwiki.com · repo weirdmachine64/GhidraGPT · page 6 Utility Layer · fetched 2026-11-16 -->

# Utility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/utils/GhidraFunctionModifier.java](src/main/java/ghidragpt/utils/GhidraFunctionModifier.java)
- [src/main/java/ghidragpt/utils/PromptBuilder.java](src/main/java/ghidragpt/utils/PromptBuilder.java)
- [src/main/java/ghidragpt/utils/ResponseParser.java](src/main/java/ghidragpt/utils/ResponseParser.java)
- [src/main/java/ghidragpt/utils/SuggestionApplier.java](src/main/java/ghidragpt/utils/SuggestionApplier.java)

</details>



The `ghidragpt.utils` package provides the fundamental building blocks for the GhidraGPT analysis pipeline. It serves as the bridge between the **Natural Language Space** (prompts and LLM responses) and the **Code Entity Space** (Ghidra's database and decompiler output). These utilities handle the transformation of raw decompiled code into structured prompts, the extraction of semantic meaning from LLM outputs, and the safe application of those changes back to the Ghidra program database.

### Utility Interaction Overview

The following diagram illustrates how the utility classes facilitate the flow of data from Ghidra entities to the LLM and back to the database.

**Data Flow via Utility Layer**
```mermaid
graph TD
    subgraph "Code Entity Space (Ghidra)"
        A["ghidra.program.model.listing.Function"] --> B["PromptBuilder"]
        D["GhidraFunctionModifier"] --> A
        E["SuggestionApplier"] --> A
    end

    subgraph "Natural Language Space (LLM)"
        B -- "build()" --> C["LLM Prompt String"]
        F["LLM Response String"] -- "extract/parse" --> G["ResponseParser"]
    end

    G -- "Function Code" --> D
    G -- "Variable Suggestions" --> E
```
Sources: [ghidragpt/utils/PromptBuilder.java:1-38](), [ghidragpt/utils/ResponseParser.java:1-139](), [ghidragpt/utils/GhidraFunctionModifier.java:1-129](), [ghidragpt/utils/SuggestionApplier.java:1-193]()

---

### Prompt Construction

The `PromptBuilder` class [ghidragpt/utils/PromptBuilder.java:6-38]() provides a fluent API for constructing structured instructions for the LLM. It ensures that the model receives clear context by separating the "Current function" name from the "Decompiled code" using distinct section headers. This structure is critical for minimizing hallucinations and ensuring the LLM understands the specific scope of the analysis.

For details, see [PromptBuilder: Prompt Engineering](#6.1).

### Response Parsing

The `ResponseParser` [ghidragpt/utils/ResponseParser.java:11-139]() acts as a robust extraction engine. Because LLMs can return data in various formats (JSON, Markdown, or plain text), the parser implements a tiered strategy:
1. **JSON Extraction**: Checks for keys like `code`, `function`, or `rewritten_code` [ghidragpt/utils/ResponseParser.java:34-45]().
2. **Markdown Fences**: Uses regex to find ` ```c ` or ` ```java ` blocks [ghidragpt/utils/ResponseParser.java:51-57]().
3. **Pattern Matching**: Falls back to identifying C/Java function signatures using `FUNCTION_PATTERN` [ghidragpt/utils/ResponseParser.java:19-24]().

For details, see [ResponseParser: LLM Output Extraction](#6.2).

### Database Modification

Once the LLM output is parsed, the utility layer provides two primary mechanisms for modifying the Ghidra Program Database:

| Utility | Responsibility | Key Methods |
| :--- | :--- | :--- |
| `GhidraFunctionModifier` | High-level function metadata updates. | `updateFunctionName`, `updateFunctionComment` |
| `SuggestionApplier` | Fine-grained internal variable renaming. | `applyVariableSuggestions`, `parseVariableSuggestions` |

**Entity Modification Mapping**
```mermaid
graph LR
    subgraph "ResponseParser Outputs"
        CODE["Function Code Block"]
        VARS["Variable Suggestions (old -> new)"]
    end

    subgraph "Ghidra Database Entities"
        CODE --> MOD["GhidraFunctionModifier"]
        VARS --> APP["SuggestionApplier"]
        
        MOD --> FN_NAME["Function.setName()"]
        MOD --> FN_COMM["Function.setComment()"]
        
        APP --> LVAR["Variable.setName()"]
        APP --> PARAM["Parameter.setName()"]
    end
```
Sources: [ghidragpt/utils/GhidraFunctionModifier.java:26-79](), [ghidragpt/utils/SuggestionApplier.java:67-90]()

#### GhidraFunctionModifier
This class [ghidragpt/utils/GhidraFunctionModifier.java:14-129]() handles structural changes to a `Function` object. It includes safety checks, such as verifying if a suggested function name already exists in the `SymbolTable` [ghidragpt/utils/GhidraFunctionModifier.java:37-39]() and ensuring names do not collide with reserved C keywords [ghidragpt/utils/GhidraFunctionModifier.java:95-97]().

#### SuggestionApplier
This class [ghidragpt/utils/SuggestionApplier.java:21-193]() specializes in bulk variable renaming. It uses a specific regex pattern `([a-zA-Z_][a-zA-Z0-9_]*) -> ([a-zA-Z_][a-zA-Z0-9_]*)` [ghidragpt/utils/SuggestionApplier.java:23-24]() to parse suggestions from the LLM's natural language explanation. It then iterates through `localVariables` and `parameters` to apply the new names [ghidragpt/utils/SuggestionApplier.java:70-90]().

For details, see [GhidraFunctionModifier & SuggestionApplier: Database Mutation](#6.3).

---


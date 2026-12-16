<!-- source: DeepWiki mcp.deepwiki.com · repo huderlem/poryscript · page 4 Configuration Files · fetched 2026-11-16 -->

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [command_config.json](command_config.json)
- [font_config.json](font_config.json)

</details>



Poryscript utilizes two JSON configuration files to customize its behavior for different Pokémon decompilation projects. These files allow the compiler to understand game-specific font metrics for text formatting and command-specific variable assignments for control flow.

The configuration files are typically passed to the CLI via the `-fc` (`--font-config`) and `-cc` (`--command-config`) flags [poryscript.go:42-43]().

## Configuration Architecture

The following diagram illustrates how the configuration files bridge the gap between high-level Poryscript source code and the generated assembly.

### System Configuration Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        [InputSource] -- "format()" --> [TextFormatting]
        [InputSource] -- "if(cmd())" --> [ConditionalLogic]
     graph TD
    subgraph "Code Entity Space (Internal)"
        [font_config.json] -- "Informs" --> [FormatText]
        [command_config.json] -- "Informs" --> [CommandConfig]
        
        [FormatText] -- "Uses" --> [widths]
        [FormatText] -- "Uses" --> [textReplacements]
        
        [CommandConfig] -- "Maps" --> [autovar_commands]
        [CommandConfig] -- "Identifies" --> [VAR_RESULT]
    end
```
Sources: [font_config.json:1-353](), [command_config.json:1-97]()

## font_config.json

The `font_config.json` file is the primary driver for the `format()` operator and the text formatting engine. It defines the pixel widths of every character, allowing Poryscript to perform accurate word-wrapping and line-length validation during compilation.

Key components include:
*   **`defaultFontId`**: Specifies which font to use if none is provided in the `format()` call [font_config.json:2]().
*   **`fonts`**: A map of font identifiers (e.g., `1_latin_rse`) containing `maxLineLength`, `numLines`, and a comprehensive `widths` table for runes and control codes [font_config.json:3-178]().
*   **`textReplacements`**: A pipeline of regex patterns and replacements (e.g., converting `\e` to `é`) applied before width calculation [font_config.json:348-353]().

For a complete reference on font metrics and replacement pipelines, see [font_config.json](#4.1).

## command_config.json

The `command_config.json` file enables "AutoVar" functionality. In Poryscript, you can use certain commands directly within `if` or `switch` statements. To do this, the compiler must know which script variable (like `VAR_RESULT`) the game engine uses to store that command's output.

### AutoVar Mapping Logic
```mermaid
graph LR
    subgraph "command_config.json Schema"
        [autovar_commands] --> [StaticAssignment]
        [autovar_commands] --> [DynamicAssignment]
    end

    [StaticAssignment] -- "var_name" --> [VAR_RESULT_or_0x8004]
    [DynamicAssignment] -- "var_name_arg_position" --> [ArgIndex]

    subgraph "Parser Logic"
        [CommandConfig] -- "lookUp" --> [Parser]
    end
```
Sources: [command_config.json:2-96]()

This file defines two types of assignments:
1.  **Static Assignments**: Commands like `additem` or `random` always store their result in `VAR_RESULT` [command_config.json:9-11, 66-68]().
2.  **Dynamic Assignments**: Commands like `specialvar` or `checkcoins` take a variable as an argument; the config specifies which argument index contains that variable [command_config.json:3-5, 78-80]().

For details on the `autovar_commands` schema and parser integration, see [command_config.json](#4.2).

Sources:
*   [font_config.json:1-353]()
*   [command_config.json:1-97]()

---


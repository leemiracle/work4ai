<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · extra page Format Command · fetched 2026-11-16 -->

# Format Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/check.rs](cli/src/commands/check.rs)
- [cli/src/commands/compile.rs](cli/src/commands/compile.rs)
- [cli/src/commands/fix.rs](cli/src/commands/fix.rs)
- [cli/src/commands/fmt.rs](cli/src/commands/fmt.rs)
- [cli/src/commands/mod.rs](cli/src/commands/mod.rs)
- [cli/src/commands/scan.rs](cli/src/commands/scan.rs)
- [cli/src/config.rs](cli/src/config.rs)
- [cli/src/help.rs](cli/src/help.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/tests/check.rs](cli/src/tests/check.rs)
- [cli/src/tests/debug.rs](cli/src/tests/debug.rs)
- [cli/src/tests/fmt.rs](cli/src/tests/fmt.rs)
- [cli/src/tests/mod.rs](cli/src/tests/mod.rs)
- [cli/src/tests/scan.rs](cli/src/tests/scan.rs)
- [cli/src/tests/testdata/duplicate_meta.yar](cli/src/tests/testdata/duplicate_meta.yar)
- [cli/src/walk.rs](cli/src/walk.rs)
- [fmt/Cargo.toml](fmt/Cargo.toml)
- [fmt/src/align.rs](fmt/src/align.rs)
- [fmt/src/bubble.rs](fmt/src/bubble.rs)
- [fmt/src/comments.rs](fmt/src/comments.rs)
- [fmt/src/indentation.rs](fmt/src/indentation.rs)
- [fmt/src/lib.rs](fmt/src/lib.rs)
- [fmt/src/processor/mod.rs](fmt/src/processor/mod.rs)
- [fmt/src/processor/tests.rs](fmt/src/processor/tests.rs)
- [fmt/src/testdata/default_tests/test36.formatted](fmt/src/testdata/default_tests/test36.formatted)
- [fmt/src/testdata/default_tests/test36.unformatted](fmt/src/testdata/default_tests/test36.unformatted)
- [fmt/src/testdata/default_tests/test7.formatted](fmt/src/testdata/default_tests/test7.formatted)
- [fmt/src/testdata/default_tests/test8.formatted](fmt/src/testdata/default_tests/test8.formatted)
- [fmt/src/testdata/default_tests/test8.unformatted](fmt/src/testdata/default_tests/test8.unformatted)
- [fmt/src/tests.rs](fmt/src/tests.rs)
- [fmt/src/tokens/mod.rs](fmt/src/tokens/mod.rs)
- [fmt/src/tokens/tests.rs](fmt/src/tokens/tests.rs)
- [fmt/src/trailing_spaces.rs](fmt/src/trailing_spaces.rs)
- [lib/src/compiler/linters.rs](lib/src/compiler/linters.rs)

</details>



The Format Command (`fmt`) in YARA-X is a code formatter for YARA rules, similar to tools like `rustfmt` for Rust or `gofmt` for Go. It automatically formats YARA source files according to a standardized style, enhancing code readability and consistency. Unlike tools that perform linting or syntax checking (see [Other Commands](#4.1.2)), the formatter focuses solely on code style without changing the functionality of the rules.

## Command Overview

**YARA Code Formatter Pipeline Overview**
```mermaid
flowchart TD
    User["User"] --> |"yr fmt PATH"| exec_fmt["exec_fmt()"]
    User --> |"yr fmt --check"| exec_fmt
    
    exec_fmt --> Walker["walk::Walker::path()"]
    Walker --> FormatterNew["Formatter::new()"]
    FormatterNew --> FormatMethod["Formatter::format()"]
    FormatMethod --> |"Parser::new().into_cst_stream()"| CSTStream["CST Event Stream"]
    CSTStream --> TokensNew["Tokens::new()"]
    TokensNew --> format_impl["format_impl()"]
    format_impl --> |"TokenStream::write_to()"| Output["Formatted YARA Code"]
    
    Config["Config (.yara-x.toml)"] --> exec_fmt
    exec_fmt --> |"align_metadata / align_patterns"| FormatterNew
```

Sources: [cli/src/commands/fmt.rs:44-67](), [fmt/src/lib.rs:332-373](), [fmt/src/lib.rs:377-379]()

## Usage

The Format Command is invoked using the `yr fmt` command. It accepts one or more paths (files or directories) and processes them recursively if specified.

```bash
# Format a single file
yr fmt file.yar

# Format all files in a directory recursively
yr fmt -r .

# Check if files are formatted without modifying them
yr fmt --check rules/
```

| Flag | Long Flag | Description |
|------|-----------|-------------|
| `-c` | `--check` | Runs in 'check' mode. Prints names of files requiring formatting and exits with 1. [cli/src/commands/fmt.rs:24-26]() |
| `-r` | `--recursive` | Walks directories recursively up to a given depth. [cli/src/commands/fmt.rs:28-34]() |
| `-t` | `--tab-size` | Tab size in spaces used to interpret existing tabs in source files. [cli/src/commands/fmt.rs:36-41]() |

Sources: [cli/src/commands/fmt.rs:13-42](), [cli/src/help.rs:95-106]()

## Formatting Pipeline

The formatter processes YARA rules through a multi-stage token processing pipeline. It converts the Concrete Syntax Tree (CST) into a stream of formatter-specific tokens that are transformed by various processors.

**Token Processing Pipeline Architecture**
```mermaid
flowchart TD
    subgraph "Input Processing"
        SourceBytes["Source Bytes"] --> ParserNew["Parser::new()"]
        ParserNew --> CSTStream["into_cst_stream()"]
        CSTStream --> TokensNew["Tokens::new()"]
    end
    
    subgraph "format_impl() Pipeline"
        TokensNew --> CommentProcessor["CommentProcessor::new()"]
        CommentProcessor --> ProcessorWhitespace["Processor::add_rule(WHITESPACE, drop)"]
        ProcessorWhitespace --> BubbleComments["Bubble::new(TailComment/Newline)"]
        BubbleComments --> BubbleEnd["Bubble::new(End tokens)"]
        BubbleEnd --> ProcessorNewlines["Processor(newline rules)"]
        ProcessorNewlines --> FormatHexPatterns["FormatHexPatterns::new()"]
        FormatHexPatterns --> IndentSections["indent_sections()"]
        IndentSections --> AddSpacing["add_spacing()"]
        AddSpacing --> AlignMeta["align_meta_section()"]
        AlignMeta --> AlignPatterns["align_patterns_section()"]
        AlignPatterns --> AddIndentationSpaces["AddIndentationSpaces::new()"]
        AddIndentationSpaces --> RemoveTrailingSpaces["RemoveTrailingSpaces::new()"]
    end
    
    RemoveTrailingSpaces --> WriteOutput["TokenStream::write_to()"]
```

Sources: [fmt/src/lib.rs:377-866](), [fmt/src/processor/mod.rs:39-101]()

### Token Categories and Processing

The formatter uses a hierarchical token categorization system. Base categories are bits in a bitmask, allowing super-categories like `TEXT` or `CONTROL` to encompass multiple types.

| Base Category | Description | File Reference |
|---------------|-------------|----------------|
| `WHITESPACE` | Space characters (removed and re-added by rules) | [fmt/src/tokens/mod.rs:42]() |
| `NEWLINE` | Line breaks (repositioned by Bubble processors) | [fmt/src/tokens/mod.rs:44]() |
| `COMMENT` | All comment types | [fmt/src/tokens/mod.rs:43]() |
| `INDENTATION` | Tokens that change the current indent level | [fmt/src/tokens/mod.rs:41]() |
| `ALIGNMENT_MARKER`| Used to calculate padding for metadata/patterns | [fmt/src/tokens/mod.rs:40]() |

Sources: [fmt/src/tokens/mod.rs:32-108]()

### Rule-Based Token Processing

The `Processor` struct implements a rule-based transformation system. Each rule consists of a condition function and an action (drop, copy, insert, or swap).

```rust
// Example rule: add space after 'rule' keyword
processor.add_rule(
    |ctx| ctx.token(0).is(*KEYWORD) && ctx.token(0).has_text(b"rule"),
    |ctx| {
        ctx.copy();
        ctx.insert(Token::Whitespace);
    }
);
```

The `Context` provides access to a sliding window of tokens (typically `token(-3)` to `token(3)`) and syntax state via `in_rule(SyntaxKind)`.

Sources: [fmt/src/processor/mod.rs:174-210](), [fmt/src/processor/mod.rs:428-505]()

### Bubble Token Reordering

The `Bubble` processor reorders tokens by making certain token types "ascend" over others. This is primarily used to move comments and newlines out of the middle of grammar rules to more natural positions (e.g., moving a tail comment from inside a rule header to after the header).

Sources: [fmt/src/bubble.rs:104-167](), [fmt/src/lib.rs:435-450]()

### Alignment Processing

The `Align` processor handles vertical alignment for metadata and patterns. It looks for `AlignmentBlockBegin` and `AlignmentBlockEnd` markers. Within these blocks, it calculates the maximum width required for identifiers and replaces `AlignmentMarker` tokens with the necessary padding.

Sources: [fmt/src/align.rs:35-123](), [fmt/src/lib.rs:849-860]()

## Configuration Options

The `Formatter` struct provides a builder API to customize formatting. These options are typically mapped from the `.yara-x.toml` configuration file.

| Method | Description | Default |
|--------|-------------|---------|
| `align_metadata(bool)` | Vertically align `=` in `meta` section | `true` |
| `align_patterns(bool)` | Vertically align `=` in `strings` section | `true` |
| `indentation(Indentation)` | Use `Indentation::Spaces(n)` or `Indentation::Tabs` | `Spaces(2)` |
| `newline_before_curly_brace(bool)` | Place `{` on a new line | `false` |
| `empty_line_before_section_header(bool)` | Add empty line before `strings:` or `condition:` | `true` |

Sources: [fmt/src/lib.rs:74-106](), [fmt/src/lib.rs:109-271](), [cli/src/commands/fmt.rs:50-67]()

## CLI Integration

The `exec_fmt` function in the CLI crate bridges the user interface with the `yara-x-fmt` library. It utilizes the `walk::Walker` to find files and handles the logic for updating files in-place or simply checking them.

**CLI Integration Flow**
```mermaid
flowchart TD
    CliMain["main()"] --> CommandDispatch["command dispatch"]
    CommandDispatch --> |"fmt"| exec_fmt["exec_fmt()"]
    
    exec_fmt --> ForEachPath["for path in paths"]
    ForEachPath --> Walker["walk::Walker::path(path)"]
    Walker --> FileAction["walker.walk(action, error)"]
    
    subgraph "action(file_path)"
        Read["fs::read(file_path)"] --> Format["formatter.format(input, output)"]
        Format --> CheckModified["if file_modified"]
        CheckModified --> |"check=true"| RecordModified["modified_files.push()"]
        CheckModified --> |"check=false"| Write["File::create() + io::copy()"]
    end
    
    RecordModified --> ExitStatus["exit(1) if not empty"]
```

Sources: [cli/src/commands/fmt.rs:44-117](), [cli/src/walk.rs:140-171]()

## Comparison with Other Commands

| Command | Purpose | Side Effects |
|---------|---------|--------------|
| `fmt` | Standardizes code style (indentation, spacing). | Modifies `.yar` files. |
| `fix` | Corrects invalid encoding or resolves linter warnings. | Modifies `.yar` files. |
| `check` | Validates syntax and metadata requirements. | None (Read-only). |

Sources: [cli/src/commands/fmt.rs:15](), [cli/src/commands/fix.rs:26](), [cli/src/commands/check.rs:20]()

## API Usage

The formatter can be used programmatically by including the `yara-x-fmt` crate:

```rust
use yara_x_fmt::{Formatter, Indentation};
use std::fs::File;

let mut formatter = Formatter::new()
    .indentation(Indentation::Spaces(4))
    .align_metadata(true);

let input = File::open("rules.yar")?;
let mut output = File::create("formatted_rules.yar")?;

formatter.format(input, &mut output)?;
```

Sources: [fmt/src/lib.rs:1-17](), [fmt/src/lib.rs:332-373]()

---


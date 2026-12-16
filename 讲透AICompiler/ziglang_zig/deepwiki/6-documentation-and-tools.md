<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · page 6 Documentation and Tools · fetched 2026-11-17 -->

# Documentation and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/langref.html.in](doc/langref.html.in)
- [lib/std/log.zig](lib/std/log.zig)
- [lib/std/zig/Ast.zig](lib/std/zig/Ast.zig)
- [lib/std/zig/Parse.zig](lib/std/zig/Parse.zig)
- [lib/std/zig/parser_test.zig](lib/std/zig/parser_test.zig)
- [lib/std/zig/tokenizer.zig](lib/std/zig/tokenizer.zig)
- [test/compile_errors.zig](test/compile_errors.zig)

</details>



This document describes the documentation generation system and developer tools included with the Zig compiler. The primary documentation tools are:

- **Language Reference** - Single-page HTML reference generated from a template with tested code examples
- **zig fmt** - Source code formatter that parses and re-renders AST with consistent style
- **Autodoc** - Automatic API documentation generator using WebAssembly and Markdown rendering

For testing infrastructure, see [Testing System](#7). For build system details, see [Build System](#5).

## Language Reference Documentation System

The Zig language reference is a comprehensive single-page HTML document generated from a template file with embedded Zig code examples.

### Template Structure and Directives

The language reference is defined in [doc/langref.html.in:1-350821]() as an HTML template file with special directives processed during the build. The template includes:

**Template Directives:**

| Directive | Purpose | Example |
|-----------|---------|---------|
| `{#header_open\|Title#}` | Start a section | `{#header_open\|Hello World#}` |
| `{#header_close#}` | End a section | `{#header_close#}` |
| `{#code\|filename#}` | Include tested code example | `{#code\|hello.zig#}` |
| `{#syntax#}..{#endsyntax#}` | Inline code | `{#syntax#}const{#endsyntax#}` |
| `{#see_also\|A\|B#}` | Cross-references | `{#see_also\|Values\|Arrays#}` |
| `{#link\|Text\|Section#}` | Internal link | `{#link\|function\|Functions#}` |
| `{#shell_samp#}..{#end_shell_samp#}` | Shell command | Command examples |
| `{#nav#}` | Table of contents placeholder | Auto-generated navigation |

The template structure [doc/langref.html.in:10-299]() includes:
- Embedded CSS for light/dark themes
- Responsive layout with fixed navigation sidebar
- Syntax highlighting for Zig code examples
- Support for multiple Zig versions in navigation

```mermaid
graph TB
    TEMPLATE["langref.html.in<br/>Template File"]
    DIRECTIVES["Template Directives<br/>{#header_open#}<br/>{#code|file#}<br/>{#see_also#}"]
    CODE_EXAMPLES["Code Examples<br/>hello.zig<br/>values.zig<br/>etc."]
    TEST_RUNNER["Test Runner<br/>Validates Examples"]
    PROCESSOR["Build System<br/>Template Processor"]
    OUTPUT["langref.html<br/>Final Documentation"]
    
    TEMPLATE --> DIRECTIVES
    TEMPLATE --> CODE_EXAMPLES
    CODE_EXAMPLES --> TEST_RUNNER
    DIRECTIVES --> PROCESSOR
    CODE_EXAMPLES --> PROCESSOR
    PROCESSOR --> OUTPUT
    
    style TEMPLATE fill:#f9f9f9
    style OUTPUT fill:#f9f9f9
```

**Sources:** [doc/langref.html.in:1-400](), [doc/langref.html.in:10-299]()

### Code Example Testing

All code examples in the language reference are compiled and tested as part of the main test suite [doc/langref.html.in:349]():

```
The code samples in this document are compiled and tested as part of the main test suite of Zig.
```

Each code example referenced via `{#code|filename#}` must:
1. Be a valid Zig source file
2. Compile without errors (unless it's an error example)
3. Pass all assertions when run

Example structure for a tested code snippet [doc/langref.html.in:373-381]():
```
{#code|hello.zig#}
```

This ensures documentation stays synchronized with the actual language implementation.

**Sources:** [doc/langref.html.in:349-350](), [doc/langref.html.in:371-388]()

### Navigation and Structure

The language reference uses a hierarchical structure with:

**Top-level sections** [doc/langref.html.in:323-327]():
- Table of contents auto-generated from headers
- Version selector for multiple Zig releases
- Fixed sidebar navigation on desktop
- Mobile-responsive layout

**Content organization** [doc/langref.html.in:441-672]():
- Primitive types table with C equivalents
- Primitive values reference
- Escape sequences table
- Cross-referenced sections via `{#see_also#}` directives

```mermaid
graph LR
    NAV["Navigation Sidebar<br/>#navigation"]
    TOC["Table of Contents<br/>Auto-generated"]
    SECTIONS["Content Sections<br/>{#header_open#}"]
    XREF["Cross References<br/>{#see_also#}"]
    
    NAV --> TOC
    TOC --> SECTIONS
    SECTIONS --> XREF
    XREF -.links to.-> SECTIONS
    
    style NAV fill:#f9f9f9
    style SECTIONS fill:#f9f9f9
```

**Sources:** [doc/langref.html.in:323-327](), [doc/langref.html.in:51-76]()

## Code Formatter (zig fmt)

The `zig fmt` tool automatically formats Zig source code according to the official style. It operates by parsing the code into an AST, then rendering it back with consistent formatting.

### Formatter Architecture

```mermaid
graph TB
    SOURCE["Source Code<br/>input.zig"]
    TOKENIZER["Tokenizer<br/>std.zig.Tokenizer"]
    PARSER["Parser<br/>std.zig.Parse"]
    AST["AST<br/>std.zig.Ast"]
    RENDER["Render<br/>Ast.Render"]
    OUTPUT["Formatted Code<br/>output.zig"]
    
    SOURCE --> TOKENIZER
    TOKENIZER --> PARSER
    PARSER --> AST
    AST --> RENDER
    RENDER --> OUTPUT
    
    FIXUPS["Fixups<br/>Transform Rules"]
    FIXUPS -.guides.-> RENDER
    
    style AST fill:#f9f9f9
    style RENDER fill:#f9f9f9
```

**Sources:** [lib/std/zig/Ast.zig:143-202](), [lib/std/zig/Ast.zig:215-219]()

### Rendering Process

The formatter uses the `Ast.render` function [lib/std/zig/Ast.zig:217-219]():

```zig
pub fn render(tree: Ast, gpa: Allocator, w: *Writer, fixups: Render.Fixups) Render.Error!void {
    return Render.renderTree(gpa, w, tree, fixups);
}
```

And provides a convenience allocating version [lib/std/zig/Ast.zig:206-213]():

```zig
pub fn renderAlloc(tree: Ast, gpa: Allocator) error{OutOfMemory}![]u8 {
    var aw: std.Io.Writer.Allocating = .init(gpa);
    defer aw.deinit();
    render(tree, gpa, &aw.writer, .{}) catch |err| switch (err) {
        error.WriteFailed, error.OutOfMemory => return error.OutOfMemory,
    };
    return aw.toOwnedSlice();
}
```

The actual rendering logic is implemented in [lib/std/zig/Ast/Render.zig]() (referenced via `@import("Ast/Render.zig")` at line 215).

**Sources:** [lib/std/zig/Ast.zig:204-219]()

### Formatting Rules and Tests

The formatter's behavior is validated by extensive tests in [lib/std/zig/parser_test.zig:1-17734](). These tests use two primary functions:

**Test Helpers:**
- `testCanonical`: Verifies code is already in canonical format
- `testTransform`: Verifies non-canonical code transforms to canonical format
- `testError`: Verifies parser error handling

**Key formatting rules tested:**

| Rule | Test Location | Behavior |
|------|---------------|----------|
| Whitespace normalization | [lib/std/zig/parser_test.zig:6-17]() | Remove leading/trailing whitespace |
| Container field trailing commas | [lib/std/zig/parser_test.zig:374-405]() | Add/remove based on line breaks |
| Empty line removal | [lib/std/zig/parser_test.zig:493-511]() | Remove at container/block start/end |
| Function parameter formatting | [lib/std/zig/parser_test.zig:544-584]() | Consistent trailing comma handling |
| Binary operator whitespace | [lib/std/zig/parser_test.zig:1127-1136]() | Fix mismatched spacing |
| Assembly clobber lists | [lib/std/zig/parser_test.zig:33-85]() | Convert string syntax to struct syntax |

```mermaid
graph TB
    INPUT["Input Code<br/>Potentially Non-canonical"]
    PARSE["Parse<br/>Build AST"]
    CHECK_ERRORS["Check for<br/>Parse Errors"]
    RENDER["Render<br/>Apply Rules"]
    OUTPUT["Output Code<br/>Canonical Format"]
    
    INPUT --> PARSE
    PARSE --> CHECK_ERRORS
    CHECK_ERRORS -->|No Errors| RENDER
    CHECK_ERRORS -->|Has Errors| ERROR["Report Errors"]
    
    RENDER --> OUTPUT
    
    RULES["Formatting Rules<br/>• Trailing commas<br/>• Whitespace<br/>• Line breaks<br/>• Indentation"]
    RULES -.applied by.-> RENDER
    
    style INPUT fill:#f9f9f9
    style OUTPUT fill:#f9f9f9
```

**Sources:** [lib/std/zig/parser_test.zig:1-150](), [lib/std/zig/parser_test.zig:374-511]()

### Formatter Control Directives

The formatter respects special comments to disable formatting for specific code sections:

```zig
// zig fmt: off
const a  = b;}
// zig fmt: on (optional to re-enable)
```

This is tested in [lib/std/zig/parser_test.zig:1127-1136]() where the whitespace after `// zig fmt: off` is preserved exactly.

**Sources:** [lib/std/zig/parser_test.zig:1127-1136]()

### Transformation Examples

**Container declaration transformation** [lib/std/zig/parser_test.zig:417-428]():
```zig
// Input:
const X = struct {
    foo: i32, bar: i8, };

// Output:
const X = struct {
    foo: i32,
    bar: i8,
};
```

**C-style calling convention rewrite** [lib/std/zig/parser_test.zig:129-141]():
```zig
// Input:
fn foo() callconv(.@"inline") void {}

// Output:
inline fn foo() void {}
```

**Sources:** [lib/std/zig/parser_test.zig:417-428](), [lib/std/zig/parser_test.zig:129-141]()

## Documentation Comment System

Zig supports three types of comments that serve different purposes in documentation generation.

### Comment Types

```mermaid
graph TB
    NORMAL["Normal Comment<br/>//"]
    DOC["Doc Comment<br/>///"]
    CONTAINER_DOC["Container Doc Comment<br/>//!"]
    
    IGNORED["Ignored by Compiler"]
    ATTACHED["Attached to Following<br/>Declaration"]
    MODULE["Documents Current<br/>Module/Container"]
    
    NORMAL --> IGNORED
    DOC --> ATTACHED
    CONTAINER_DOC --> MODULE
    
    AUTODOC["AutoDoc Generator<br/>zig test -femit-docs"]
    ATTACHED --> AUTODOC
    MODULE --> AUTODOC
    
    style DOC fill:#f9f9f9
    style CONTAINER_DOC fill:#f9f9f9
```

**Sources:** [doc/langref.html.in:389-440]()

### Doc Comment Rules

**Doc comments** (`///`) [doc/langref.html.in:405-427]():
- Must have exactly three slashes
- Attached to the immediately following declaration
- Multiple consecutive doc comments merge into multiline documentation
- Compile error if placed in invalid locations

**Container doc comments** (`//!`) [doc/langref.html.in:428-438]():
- Document the current module/container
- Must appear at the start of the container
- Compile error if placed elsewhere

**Validation** [doc/langref.html.in:412-422]():
```zig
// Error: doc comment in invalid location
{#code|invalid_doc-comment.zig#}

// Error: unattached doc comment
{#code|unattached_doc-comment.zig#}
```

**Sources:** [doc/langref.html.in:389-440]()

### Documentation Generation

The `zig test` command with `-femit-docs` flag generates HTML documentation [doc/langref.html.in:395-397]():

```shell
zig test -femit-docs main.zig
```

This produces documentation from:
1. Doc comments (`///`)
2. Container doc comments (`//!`)
3. Merged normal comments adjacent to doc comments [doc/langref.html.in:423-426]()

**Sources:** [doc/langref.html.in:395-397](), [doc/langref.html.in:423-426]()

## Compiler Error Message Testing

The compiler's diagnostic quality is validated through comprehensive error message tests.

### Error Test Framework

The error testing infrastructure is defined in [test/compile_errors.zig:1-254]():

```mermaid
graph TB
    CASES["Cases Framework<br/>test/src/Cases.zig"]
    ADD_CASES["addCases Function<br/>test/compile_errors.zig"]
    
    TEST_CASE["Test Case"]
    SOURCE["Source Code<br/>Expected to Fail"]
    EXPECTED["Expected Errors<br/>Array of Strings"]
    
    CASES --> ADD_CASES
    ADD_CASES --> TEST_CASE
    TEST_CASE --> SOURCE
    TEST_CASE --> EXPECTED
    
    COMPILE["Attempt Compilation"]
    VERIFY["Verify Error Messages"]
    
    SOURCE --> COMPILE
    COMPILE --> VERIFY
    EXPECTED --> VERIFY
    
    style CASES fill:#f9f9f9
    style TEST_CASE fill:#f9f9f9
```

**Sources:** [test/compile_errors.zig:1-6]()

### Test Case Structure

Each test case [test/compile_errors.zig:48-54]() consists of:

```zig
const case = ctx.obj("test name", b.graph.host);
case.addError(
    \\source code that should fail
, &[_][]const u8{
    ":line:col: error: expected message",
});
```

**Components:**
- **Test name**: Descriptive identifier
- **Source code**: Zig code expected to produce compilation errors
- **Expected errors**: Array of error message patterns to match
- **Additional source files**: Via `case.addSourceFile()` for multi-file tests

**Sources:** [test/compile_errors.zig:47-54]()

### Error Message Categories

The framework tests various error categories:

**Syntax Errors** [test/compile_errors.zig:48-54]():
```zig
const case = ctx.obj("missing semicolon at EOF", b.graph.host);
case.addError(
    \\const foo = 1
, &[_][]const u8{
    \\:1:14: error: expected ';' after declaration
});
```

**Type Errors** [test/compile_errors.zig:140-171]():
```zig
const case = ctx.obj("wrong same named struct", b.graph.host);
case.addError(
    \\const a = @import("a.zig");
    \\const b = @import("b.zig");
    \\export fn entry() void {
    \\    var a1: a.Foo = undefined;
    \\    bar(&a1);
    \\}
    \\fn bar(_: *b.Foo) void {}
, &[_][]const u8{
    ":6:9: error: expected type '*b.Foo', found '*a.Foo'",
    ":6:9: note: pointer type child 'a.Foo' cannot cast into pointer type child 'b.Foo'",
    // ... additional notes with file locations
});
```

**Multi-file Tests** [test/compile_errors.zig:120-137]():
```zig
const case = ctx.obj("file in multiple modules", b.graph.host);
case.addDepModule("foo", "foo.zig");
case.addError(
    \\comptime {
    \\    _ = @import("foo");
    \\    _ = @import("foo.zig");
    \\}
, &[_][]const u8{
    ":1:1: error: file exists in modules 'foo' and 'root'",
    ":1:1: note: files must belong to only one module",
});
case.addSourceFile("foo.zig",
    \\const dummy = 0;
);
```

**Sources:** [test/compile_errors.zig:47-137]()

### Error Message Validation

The test framework validates:

1. **Error count**: Correct number of errors reported
2. **Error locations**: Line and column numbers match
3. **Error messages**: Text matches expected patterns
4. **Note messages**: Additional context provided correctly
5. **Multi-note errors**: Complex errors with multiple related notes [test/compile_errors.zig:186-221]()

Example with multiple notes [test/compile_errors.zig:186-221]():
```zig
case.addError(
    \\export fn callComptimeBoolFunctionWithRuntimeBool(x: bool) void {
    \\    import.comptimeBoolFunction(x);
    \\}
, &[_][]const u8{
    ":4:33: error: unable to resolve comptime value",
    ":4:33: note: argument to comptime parameter must be comptime-known",
    ":1:29: note: parameter declared comptime here",
});
```

**Sources:** [test/compile_errors.zig:186-221]()

### Special Character Handling

The framework tests handling of invalid bytes and special characters [test/compile_errors.zig:224-253]():

```zig
// Invalid byte in string
case.addError("_ = \"\x01Q\";", &[_][]const u8{
    ":1:6: error: string literal contains invalid byte: '\\x01'",
});

// Invalid byte in comment
case.addError("//\x01Q", &[_][]const u8{
    ":1:3: error: comment contains invalid byte: '\\x01'",
});

// Control character in character literal
case.addError("const c = '\x01';", &[_][]const u8{
    ":1:12: error: character literal contains invalid byte: '\\x01'",
});
```

**Sources:** [test/compile_errors.zig:224-253]()

## AST Error Rendering

The compiler provides detailed error rendering capabilities for parse errors through the `Ast.renderError` function.

### Error Rendering System

```mermaid
graph TB
    PARSE_ERROR["Parse Error<br/>Ast.Error"]
    ERROR_TAG["Error Tag<br/>.expected_token<br/>.invalid_byte<br/>etc."]
    ERROR_TOKEN["Error Token<br/>Location"]
    EXTRA_DATA["Extra Data<br/>Context Info"]
    
    RENDER["renderError<br/>Ast.renderError"]
    WRITER["Writer<br/>Output Stream"]
    MESSAGE["Error Message<br/>Human Readable"]
    
    PARSE_ERROR --> ERROR_TAG
    PARSE_ERROR --> ERROR_TOKEN
    PARSE_ERROR --> EXTRA_DATA
    
    ERROR_TAG --> RENDER
    ERROR_TOKEN --> RENDER
    EXTRA_DATA --> RENDER
    RENDER --> WRITER
    WRITER --> MESSAGE
    
    style PARSE_ERROR fill:#f9f9f9
    style MESSAGE fill:#f9f9f9
```

**Sources:** [lib/std/zig/Ast.zig:323-594]()

### Error Message Templates

The `renderError` function [lib/std/zig/Ast.zig:323-594]() generates context-specific messages:

**Token expectation errors** [lib/std/zig/Ast.zig:581-593]():
```zig
.expected_token => {
    const found_tag = tree.tokenTag(parse_error.token + @intFromBool(parse_error.token_is_prev));
    const expected_symbol = parse_error.extra.expected_tag.symbol();
    switch (found_tag) {
        .invalid => return w.print("expected '{s}', found invalid bytes", .{
            expected_symbol,
        }),
        else => return w.print("expected '{s}', found '{s}'", .{
            expected_symbol, found_tag.symbol(),
        }),
    }
},
```

**Invalid byte errors** [lib/std/zig/Ast.zig:568-579]():
```zig
.invalid_byte => {
    const tok_slice = tree.source[tree.tokens.items(.start)[parse_error.token]..];
    return w.print("{s} contains invalid byte: '{f}'", .{
        switch (tok_slice[0]) {
            '\'' => "character literal",
            '"', '\\' => "string literal",
            '/' => "comment",
            else => unreachable,
        },
        std.zig.fmtChar(tok_slice[parse_error.extra.offset]),
    });
},
```

**Container-specific errors** [lib/std/zig/Ast.zig:536-545]():
```zig
.c_style_container => {
    return w.print("'{s} {s}' is invalid", .{
        parse_error.extra.expected_tag.symbol(), tree.tokenSlice(parse_error.token),
    });
},
.zig_style_container => {
    return w.print("to declare a container do 'const {s} = {s}'", .{
        tree.tokenSlice(parse_error.token), parse_error.extra.expected_tag.symbol(),
    });
},
```

**Sources:** [lib/std/zig/Ast.zig:323-594]()

### Token Location Information

The AST provides location tracking for error reporting [lib/std/zig/Ast.zig:227-263]():

```zig
pub fn tokenLocation(self: Ast, start_offset: ByteOffset, token_index: TokenIndex) Location {
    var loc = Location{
        .line = 0,
        .column = 0,
        .line_start = start_offset,
        .line_end = self.source.len,
    };
    const token_start = self.tokenStart(token_index);
    
    // Scan to by line until we go past the token start
    while (std.mem.indexOfScalarPos(u8, self.source, loc.line_start, '\n')) |i| {
        if (i >= token_start) break;
        loc.line += 1;
        loc.line_start = i + 1;
    }
    // ... calculate column and line_end
}
```

This provides:
- **line**: 0-indexed line number
- **column**: 0-indexed column number  
- **line_start**: Byte offset of line start
- **line_end**: Byte offset of line end

**Sources:** [lib/std/zig/Ast.zig:120-132](), [lib/std/zig/Ast.zig:227-263]()

---


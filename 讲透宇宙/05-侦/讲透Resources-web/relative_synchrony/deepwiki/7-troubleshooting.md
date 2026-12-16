<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · page 7 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hm.png](.github/hm.png)
- [README.md](README.md)
- [src/deobfuscator.ts](src/deobfuscator.ts)

</details>



This page provides guidance for diagnosing and resolving issues encountered when using synchrony. It covers common failure modes, diagnostic techniques, and best practices for reporting bugs. For detailed information about specific error types and how to interpret them, see [Error Messages](#7.1). For known compatibility limitations with different obfuscators, see [Compatibility Issues](#7.2).

## Understanding Where Failures Occur

The deobfuscation process flows through several distinct stages, each with different potential failure points. Understanding this flow helps identify where problems originate.

**Deobfuscation Stages and Failure Points**

```mermaid
flowchart TD
    Input["Input Source Code"]
    
    Parse["Parse Stage<br/>(acorn/acorn-loose)"]
    ParseError["Parse Failure"]
    
    Transform["Transform Stage<br/>(Transformer pipeline)"]
    TransformError["Transformer Error"]
    
    Generate["Generate Stage<br/>(escodegen)"]
    GenerateError["Generation Failure"]
    
    Output["Output Code"]
    
    Input --> Parse
    Parse -->|Success| Transform
    Parse -->|Failure| ParseError
    
    Transform -->|Success| Generate
    Transform -->|Failure| TransformError
    
    Generate -->|Success| Output
    Generate -->|Failure| GenerateError
    
    ParseError --> Diagnostic1["Check: Syntax validity<br/>Try: loose mode"]
    TransformError --> Diagnostic2["Check: Transformer logs<br/>Try: Custom transformers"]
    GenerateError --> Diagnostic3["Check: AST validity<br/>Report: Bug"]
```

Sources: [src/deobfuscator.ts:110-126](), [src/deobfuscator.ts:195-211]()

## Common Issues and Symptoms

The following table categorizes common problems by their observable symptoms:

| Symptom | Likely Stage | Common Causes | First Steps |
|---------|--------------|---------------|-------------|
| Syntax error on parse | Parse | Malformed input, wrong `ecmaVersion`, invalid JavaScript | Enable `loose: true`, adjust `ecmaVersion` |
| Process hangs indefinitely | Transform | Infinite loop in transformer, circular reference | Check logs for last transformer, interrupt and report |
| "Caught an error while attempting to run AST visitor" | Transform | Unexpected AST structure, transformer bug | Capture full output, identify transformer name |
| Output code is invalid JavaScript | Generate | Corrupted AST from transformer | Test with fewer transformers |
| Output still obfuscated | Transform | Unsupported obfuscation pattern | Check transformer logs, see [Compatibility Issues](#7.2) |
| Memory exhaustion (OOM) | Transform | Extremely large AST, unbounded recursion | Reduce input size, check for pathological patterns |

Sources: [src/deobfuscator.ts](), [README.md:36-52]()

## Diagnostic Workflow

When encountering issues, follow this systematic diagnostic approach:

**Step-by-Step Troubleshooting Process**

```mermaid
flowchart TD
    Start["Issue Encountered"]
    
    Stage1["Identify Failure Stage"]
    
    ParseCheck{"Parse stage?"}
    TransformCheck{"Transform stage?"}
    GenerateCheck{"Generate stage?"}
    
    ParseDiag["Parse Diagnostics:<br/>1. Try loose: true<br/>2. Try different ecmaVersion<br/>3. Try sourceType options<br/>4. Validate input syntax"]
    
    TransformDiag["Transform Diagnostics:<br/>1. Note last transformer from logs<br/>2. Capture error details<br/>3. Try with customTransformers<br/>4. Test with minimal transformers"]
    
    GenerateDiag["Generate Diagnostics:<br/>1. Check AST structure<br/>2. Report as bug"]
    
    TryFix["Apply Recommended Fix"]
    
    Works{"Issue resolved?"}
    
    Report["Report Issue:<br/>1. Full terminal output<br/>2. Obfuscated file<br/>3. Configuration used<br/>4. Minimal reproduction if possible"]
    
    Done["Done"]
    
    Start --> Stage1
    Stage1 --> ParseCheck
    
    ParseCheck -->|Yes| ParseDiag
    ParseCheck -->|No| TransformCheck
    
    TransformCheck -->|Yes| TransformDiag
    TransformCheck -->|No| GenerateCheck
    
    GenerateCheck -->|Yes| GenerateDiag
    
    ParseDiag --> TryFix
    TransformDiag --> TryFix
    GenerateDiag --> Report
    
    TryFix --> Works
    Works -->|Yes| Done
    Works -->|No| Report
```

Sources: [README.md:36-52]()

## Configuration-Based Troubleshooting

Many issues can be resolved by adjusting `DeobfuscateOptions`. The following options are available:

### Parse-Related Options

| Option | Type | Default | Purpose | When to Adjust |
|--------|------|---------|---------|----------------|
| `ecmaVersion` | `3\|5\|6-13\|2015-2022\|'latest'` | `'latest'` | ECMA version for acorn parser | Input uses older JavaScript features |
| `sourceType` | `'both'\|'module'\|'script'` | `'both'` | Parse as module or script | Known module/script type, or parsing fails with 'both' |
| `loose` | `boolean` | `false` | Use acorn-loose for fault-tolerant parsing | Input has syntax errors but should be processed anyway |

**Parse Option Selection Flow**

```mermaid
flowchart LR
    ParseError["Parse Error"]
    
    CheckLoose{"Input has<br/>syntax errors?"}
    CheckModule{"Input is<br/>ES module?"}
    CheckVersion{"Uses modern<br/>JS features?"}
    
    EnableLoose["Set loose: true<br/>Uses acorn-loose"]
    SetModule["Set sourceType: 'module'<br/>or 'script'"]
    SetVersion["Set ecmaVersion<br/>to specific version"]
    
    ParseError --> CheckLoose
    CheckLoose -->|Yes| EnableLoose
    CheckLoose -->|No| CheckModule
    
    CheckModule -->|Known| SetModule
    CheckModule -->|Unknown| CheckVersion
    
    CheckVersion -->|Yes/Unknown| SetVersion
```

Sources: [src/deobfuscator.ts:35-72](), [src/deobfuscator.ts:101-108](), [src/deobfuscator.ts:110-126]()

### Transform-Related Options

| Option | Type | Default | Purpose | When to Adjust |
|--------|------|---------|---------|----------------|
| `customTransformers` | `TransformerArray` | `[]` (uses defaults) | Override transformer pipeline | Need to skip problematic transformers or test specific combinations |
| `rename` | `boolean` | `false` | Enable identifier renaming | Want readable names but may expose issues in `Rename` transformer |

**Example: Using Custom Transformers to Isolate Issues**

To test if a specific transformer is causing problems, you can create a minimal pipeline:

```typescript
// Test only string decoding
const result = await deobfuscator.deobfuscateSource(input, {
  customTransformers: [
    ['StringDecoder', {}]
  ]
});

// Test without control flow
const result = await deobfuscator.deobfuscateSource(input, {
  customTransformers: [
    ['Simplify', {}],
    ['StringDecoder', {}],
    ['Simplify', {}],
    ['DeadCode', {}]
  ]
});
```

The default transformer pipeline is defined at [src/deobfuscator.ts:134-156]() and can be used as a reference for creating custom pipelines.

Sources: [src/deobfuscator.ts:53-54](), [src/deobfuscator.ts:57-59](), [src/deobfuscator.ts:134-156]()

## Logging and Diagnostic Output

The deobfuscator produces console output indicating transformer progress:

```
Running Simplify transformer
Running MemberExpressionCleaner transformer
Running LiteralMap transformer
Running DeadCode transformer
Running Demangle transformer
Running StringDecoder transformer
...
```

**Interpreting Transformer Logs**

```mermaid
flowchart TD
    Start["Start Deobfuscation"]
    
    T1["Log: 'Running Simplify transformer'"]
    T2["Log: 'Running StringDecoder transformer'"]
    T3["Log: 'Running ControlFlow transformer'"]
    Error["Error occurs"]
    
    LastLog["Last logged transformer<br/>is likely the source"]
    
    Start --> T1
    T1 --> T2
    T2 --> T3
    T3 --> Error
    
    Error --> LastLog
```

If an error occurs after "Running ControlFlow transformer" but before the next transformer logs, the issue is likely in the `ControlFlow` transformer. This information is critical for bug reports.

The logging occurs in the transformer execution loop at [src/deobfuscator.ts:166-169]() and [src/deobfuscator.ts:186-189]().

Sources: [src/deobfuscator.ts:166-169](), [src/deobfuscator.ts:186-189]()

## Error Message Patterns

### Transformer AST Visitor Errors

The most common error pattern is the AST visitor error described in the README:

```
Caught an error while attempting to run AST visitor!
node = Node {...}
err = ...
```

This error indicates that a transformer encountered an unexpected AST node structure or a programming error in the transformer itself. The error is typically caught during AST traversal operations using the `walk` utility.

**What to Capture:**
- Complete terminal output (not screenshots or partial output)
- The obfuscated input file
- Configuration options used (if any)
- If possible, a minimal reproduction case

Sources: [README.md:36-52]()

## Reporting Issues Effectively

When reporting issues on the GitHub repository, include the following information:

### Required Information

1. **Complete Terminal Output**
   - Full console output from start to error
   - Do not provide screenshots
   - Do not provide partial output
   - Redirect to file if necessary: `synchrony deobfuscate file.js > output.txt 2>&1`

2. **Input File**
   - The complete obfuscated JavaScript file
   - If file is large, attempt to create a minimal reproduction

3. **Configuration**
   - Command-line flags used
   - Programmatic options if using API
   - Any custom transformers specified

4. **Context**
   - Version of synchrony: `synchrony --version`
   - Node.js version: `node --version`
   - Operating system

### Optional But Helpful

1. **Minimal Reproduction**
   - Smallest possible input file that reproduces the issue
   - javascript-obfuscator configuration if known
   - Steps to reproduce if the issue is intermittent

2. **Expected Behavior**
   - What you expected to happen
   - What actually happened

Sources: [README.md:36-52]()

## Version Compatibility Notes

```mermaid
flowchart LR
    OldObfuscator["Old javascript-obfuscator<br/>versions"]
    
    CurrentSync["Current synchrony<br/>version"]
    
    OldSync["Older synchrony<br/>versions"]
    
    AltDeobf["Alternative<br/>deobfuscators"]
    
    NotSupported["Likely not supported<br/>DO NOT open issue"]
    
    OldObfuscator --> CurrentSync
    CurrentSync --> NotSupported
    
    NotSupported -.->|Try| OldSync
    NotSupported -.->|Or try| AltDeobf
```

Synchrony is designed to work with recent versions of javascript-obfuscator. Artifacts from old versions may not deobfuscate correctly. According to the README, users should **not** open issues for old obfuscator versions and should instead try:
- Previous versions of synchrony
- Alternative deobfuscators

Sources: [README.md:9-13]()

## Common Resolution Strategies

### Issue: Parse Errors

**Symptoms:** Error during initial parsing, before any transformer runs.

**Resolution Steps:**
1. Enable loose parsing: `loose: true`
2. Try explicit sourceType: `sourceType: 'script'` or `'module'`
3. Adjust ecmaVersion if input uses specific language features
4. Validate that input is actually JavaScript (not TypeScript, JSX, etc.)

### Issue: Transformer Hangs

**Symptoms:** Process runs indefinitely without completing, no error message.

**Resolution Steps:**
1. Note which transformer was last logged
2. Interrupt the process (Ctrl+C)
3. Create custom transformer list excluding the problematic transformer
4. Report the issue with the problematic transformer name

### Issue: Output Still Obfuscated

**Symptoms:** Process completes without errors but output remains obfuscated.

**Resolution Steps:**
1. Check if the obfuscation pattern is supported (see [Compatibility Issues](#7.2))
2. Review transformer logs to see which transformers ran
3. Try different transformer combinations
4. The obfuscation may be from an unsupported obfuscator or version

### Issue: Invalid Output

**Symptoms:** Output is syntactically invalid JavaScript.

**Resolution Steps:**
1. This indicates a bug in a transformer or the code generator
2. Test with reduced transformer set to isolate the problematic transformer
3. Report as a bug with full diagnostic information

## Quick Reference: CLI Troubleshooting Commands

```bash
# Test with loose parsing
synchrony deobfuscate input.js --loose

# Test with specific ECMA version
synchrony deobfuscate input.js --ecma-version 2020

# Capture full diagnostic output
synchrony deobfuscate input.js > output.txt 2>&1

# Check version
synchrony --version
```

Note: Exact CLI flag names may vary; consult [CLI Usage](#2.2) for complete documentation.

Sources: [README.md:19-34]()

---

For detailed information about specific error types and their meanings, see [Error Messages](#7.1). For known limitations and compatibility information with different obfuscator versions, see [Compatibility Issues](#7.2).

---


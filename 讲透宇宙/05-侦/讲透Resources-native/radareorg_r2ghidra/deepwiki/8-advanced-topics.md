<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ghidra · page 8 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SleighAsm.cpp](src/SleighAsm.cpp)
- [src/anal_ghidra.cpp](src/anal_ghidra.cpp)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)
- [test/db/extras/anal_ghidra](test/db/extras/anal_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)
- [test/db/extras/r2ghidra](test/db/extras/r2ghidra)

</details>



This page covers advanced usage scenarios for r2ghidra, including debugging decompilation issues, analyzing intermediate representations, and extending the plugin with custom architectures or output formats. For basic usage commands, see [User Guide](#3). For architectural details of the plugin system, see [Architecture and Design](#4).

## Debugging and Troubleshooting

### Verbose Mode and Warning Messages

The `r2ghidra.verbose` configuration variable enables detailed warning output during decompilation, helping diagnose issues with the decompilation process.

```bash
# Enable verbose warnings
e r2ghidra.verbose=true
pdg
```

When enabled, warnings are added to the decompiled function output using Ghidra's `warningHeader()` mechanism, prefixed with `[r2ghidra]`. Common warnings include:

- Unresolved type references
- Missing symbol information
- Architecture-specific translation issues
- Register mapping conflicts

The verbose mode is implemented in [src/core_ghidra.cpp:208-212]() where warnings accumulated during analysis are attached to the decompiled function.

**Example workflow:**

```mermaid
graph LR
    User["User Command<br/>pdg @ function"] --> Config["Check<br/>r2ghidra.verbose"]
    Config --> Decompile["Decompile<br/>core_ghidra.cpp"]
    Decompile --> Arch["R2Architecture<br/>Analysis"]
    Arch --> Warnings["Collect Warnings"]
    Warnings --> Output["Attach to Function<br/>func->warningHeader()"]
    Output --> Display["Display with Code"]
```

Sources: [src/core_ghidra.cpp:75](), [src/core_ghidra.cpp:208-212]()

### XML Output Inspection

r2ghidra provides two XML output modes for debugging the decompilation process:

| Command | Mode | Purpose |
|---------|------|---------|
| `pdgx` | XML output | Outputs both function metadata and decompiled code as XML |
| `pdgd` | Debug XML | Dumps complete architectural context including Sleigh state |

**XML Output Structure (`pdgx`):**

The `pdgx` command produces structured XML containing:
- Function encoding with full Funcdata representation
- High P-code operations
- Decompiled C code with markup annotations

```xml
<result>
  <function>
    <!-- Funcdata encoding -->
  </function>
  <code>
    <!-- Decompiled pseudocode with markup -->
  </code>
</result>
```

Implementation details in [src/core_ghidra.cpp:225-234]() show the encoding process using `XmlEncode` to serialize the function state.

**Debug XML Output (`pdgd`):**

The debug XML dumps the entire architecture state:

```bash
s main
af
pdgd > arch_debug.xml
```

This outputs complete Sleigh architecture information including:
- Loaded processor specifications
- Memory space definitions
- Register mappings
- Active context settings

The architecture encoding is performed by [src/core_ghidra.cpp:252-256]() using `arch.encode(enc)`.

Sources: [src/core_ghidra.cpp:132-140](), [src/core_ghidra.cpp:225-260]()

### P-code Analysis

P-code is Ghidra's intermediate representation. The `pdgsd` command disassembles instructions to P-code for low-level debugging.

```bash
# Disassemble 10 instructions with P-code
pdgsd 10
```

**P-code Output Format:**

```mermaid
graph TB
    Instruction["Assembly Instruction<br/>0x00400000: mov eax, [rbp-0x8]"]
    PCodes["P-code Operations"]
    
    Instruction --> PCodes
    
    PCodes --> Op1["(unique,0x3000,8) = LOAD<br/>ram,[rbp + 0xfffffffffffffff8]"]
    PCodes --> Op2["eax = COPY<br/>(unique,0x3000,4)"]
    
    Op1 --> Vars1["Input: rbp, 0xfffffffffffffff8<br/>Output: unique space"]
    Op2 --> Vars2["Input: unique space<br/>Output: eax register"]
```

**P-code Emitter Implementation:**

The `PcodeRawOut` class ([src/core_ghidra.cpp:418-494]()) implements custom P-code printing with special handling for:

- Register space: Prints register names via `getRegisterName()`
- RAM space: Shows memory dereferences as `byte_ptr()`, `word_ptr()`, etc.
- Constant space: Direct constant values
- Unique space: Temporary variables as `(unique,offset,size)`

```cpp
void dump(const Address &addr, OpCode opc, VarnodeData *outvar, 
          VarnodeData *vars, int4 isize) override
```

**Common P-code Operations:**

| OpCode | Meaning | Example |
|--------|---------|---------|
| `CPUI_COPY` | Register/memory copy | `eax = COPY ebx` |
| `CPUI_LOAD` | Load from memory | `tmp = LOAD ram, [rbp-8]` |
| `CPUI_STORE` | Store to memory | `STORE ram, [rbp-8], eax` |
| `CPUI_INT_ADD` | Integer addition | `result = INT_ADD op1, op2` |
| `CPUI_CALL` | Function call | `CALL 0x400500` |
| `CPUI_BRANCH` | Unconditional jump | `BRANCH 0x400600` |

The full disassembly process in [src/core_ghidra.cpp:496-525]() uses Ghidra's `Translate::oneInstruction()` to generate P-code and `Translate::printAssembly()` for assembly output.

Sources: [src/core_ghidra.cpp:118](), [src/core_ghidra.cpp:418-525]()

### Common Issues and Solutions

**Architecture Detection Failures:**

```mermaid
graph TD
    Issue["Error: No sleigh specification"]
    
    Issue --> Check1["Check asm.arch setting"]
    Issue --> Check2["Check asm.bits setting"]
    Issue --> Check3["Verify SLEIGHHOME"]
    
    Check1 --> ArchMap["ArchMap.cpp<br/>Architecture Mapping"]
    Check2 --> ArchMap
    Check3 --> SleighHome["r2ghidra.sleighhome<br/>Configuration"]
    
    ArchMap --> Verify["Verify with:<br/>pdgss (show detected)<br/>pdgs (list available)"]
    SleighHome --> VerifyPath["Check paths:<br/>$SLEIGHHOME<br/>~/.local/share/radare2/plugins"]
```

**Solutions:**

1. **Verify architecture detection:**
```bash
# Show auto-detected Sleigh language
pdgss

# List all available languages
pdgs

# Manually set Sleigh ID if auto-detection fails
e r2ghidra.lang=x86:LE:64:default:gcc
```

2. **Fix SLEIGHHOME:**
```bash
# Check current setting
e r2ghidra.sleighhome

# Set manually if not found
e r2ghidra.sleighhome=/usr/lib/radare2/5.9.0/r2ghidra_sleigh

# Or set environment variable
export SLEIGHHOME=/path/to/sleigh
```

The SLEIGHHOME resolution logic in [src/SleighAsm.cpp:409-467]() checks multiple locations in order:
1. User-set `r2ghidra.sleighhome` config
2. `SLEIGHHOME` environment variable  
3. XDG data directory (`~/.local/share/radare2/plugins/r2ghidra_sleigh`)
4. System installation path (`/usr/lib/radare2/*/r2ghidra_sleigh`)
5. Build-time default (`R2GHIDRA_SLEIGHHOME_DEFAULT`)

**Type System Issues:**

When decompilation shows incorrect types:

```bash
# Load type definitions
to /path/to/types.h

# Define custom types in radare2 type system
td "struct MyStruct { int field1; char* field2; };"

# Set function argument types
afvr rdi param struct MyStruct *
```

The R2TypeFactory ([src/R2TypeFactory.cpp]()) translates radare2 SDB types to Ghidra datatypes during decompilation.

Sources: [src/SleighAsm.cpp:409-467](), [src/ArchMap.cpp](), [src/core_ghidra.cpp:561-573]()

## Extending r2ghidra

### Adding Custom Architectures

r2ghidra uses Ghidra's Sleigh system for multi-architecture support. Adding a new architecture requires providing Sleigh specification files.

**Sleigh File Structure:**

```mermaid
graph TB
    subgraph "Sleigh Specification Files"
        LDEFS["*.ldefs<br/>Language Definitions<br/>Index of processors"]
        PSPEC["*.pspec<br/>Processor Spec<br/>Register layout, PC"]
        CSPEC["*.cspec<br/>Compiler Spec<br/>Calling conventions"]
        SLA["*.sla<br/>Compiled Sleigh<br/>Instruction semantics"]
    end
    
    subgraph "r2ghidra Components"
        ArchMap["ArchMap.cpp<br/>r2→Sleigh mapping"]
        SleighAsm["SleighAsm.cpp<br/>Sleigh loader"]
        R2Arch["R2Architecture.cpp<br/>Context adapter"]
    end
    
    LDEFS --> SleighAsm
    PSPEC --> SleighAsm
    CSPEC --> SleighAsm
    SLA --> SleighAsm
    
    SleighAsm --> R2Arch
    ArchMap --> R2Arch
    
    R2Arch --> Decompile["Decompilation Engine"]
```

**File Loading Process:**

The [src/SleighAsm.cpp:200-258]() `buildSpecfile()` function loads specifications in order:

1. **Processor Spec** (`.pspec`): Defines registers, program counter, context variables
2. **Compiler Spec** (`.cspec`): Defines calling conventions, stack pointer, parameter passing
3. **Sleigh File** (`.sla`): Contains compiled instruction semantics

**Example: Adding a Custom Architecture**

1. Create Sleigh specification files in `$SLEIGHHOME`:
```
languages/
├── myarch.ldefs          # Language index
├── myarch.pspec          # Processor definition
├── myarch.cspec          # Calling conventions
└── myarch.sla            # Compiled semantics
```

2. Define language in `.ldefs`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<language_definitions>
  <language processor="MyArch"
            endian="little"
            size="32"
            variant="default"
            version="1.0"
            slafile="myarch.sla"
            processorspec="myarch.pspec"
            id="myarch:LE:32:default">
    <description>My Custom Architecture</description>
    <compiler name="gcc" spec="myarch.cspec" id="gcc"/>
  </language>
</language_definitions>
```

3. Map radare2 architecture names in [src/ArchMap.cpp]():

Add to `SleighIdFromSleighAsmConfig()` function to map r2's `asm.arch` to your Sleigh ID:

```cpp
if (arch == "myarch") {
    return "myarch:LE:32:default:gcc";
}
```

4. Verify loading:
```bash
e asm.arch=myarch
e asm.bits=32
pdgs | grep myarch     # Should list your architecture
pdgss                  # Should show myarch:LE:32:default:gcc
```

**Processor Spec Elements:**

The `.pspec` file defines ([src/SleighAsm.cpp:166-194]()):
- Program counter register (`<programcounter register="pc"/>`)
- Context variables for instruction modes
- Register grouping and display names
- Default memory spaces

**Compiler Spec Elements:**

The `.cspec` file defines ([src/SleighAsm.cpp:110-126]()):
- Stack pointer register
- Calling convention prototypes (register vs stack parameters)
- Return value locations
- Callee-saved registers

Sources: [src/SleighAsm.cpp:200-258](), [src/SleighAsm.cpp:265-282](), [src/ArchMap.cpp]()

### Customizing Output Formatting

The decompiled output format is controlled through configuration variables and the `R2PrintC` class.

**Configuration Variables for Formatting:**

```mermaid
graph LR
    subgraph "Configuration Variables"
        CMT_CPP["r2ghidra.cmt.cpp<br/>C++ style comments"]
        CMT_INDENT["r2ghidra.cmt.indent<br/>Comment indent (default: 4)"]
        INDENT["r2ghidra.indent<br/>Code indent (default: 4)"]
        LINELEN["r2ghidra.linelen<br/>Max line length (default: 120)"]
        CASTS["r2ghidra.casts<br/>Show type casts"]
        RAWPTR["r2ghidra.rawptr<br/>Raw addresses vs variables"]
    end
    
    subgraph "PrintC Application"
        ApplyConfig["ApplyPrintCConfig()<br/>core_ghidra.cpp:142-160"]
        R2PrintC["R2PrintC<br/>Custom formatter"]
    end
    
    CMT_CPP --> ApplyConfig
    CMT_INDENT --> ApplyConfig
    INDENT --> ApplyConfig
    LINELEN --> ApplyConfig
    CASTS --> R2PrintC
    RAWPTR --> R2PrintC
    
    ApplyConfig --> R2PrintC
    R2PrintC --> Output["Formatted Output"]
```

**Example Customization:**

```bash
# Use C-style comments instead of C++
e r2ghidra.cmt.cpp=false

# Wider indentation
e r2ghidra.indent=8
e r2ghidra.cmt.indent=8

# Shorter lines for narrow terminals
e r2ghidra.linelen=80

# Show explicit casts
e r2ghidra.casts=true

# Show raw addresses instead of variable names
e r2ghidra.rawptr=true
```

**Effect Comparison:**

| Setting | Default Output | Modified Output |
|---------|---------------|-----------------|
| `cmt.cpp=true` | `// This is a comment` | `/* This is a comment */` |
| `rawptr=false` | `return uRam0804c034;` | `return *0x804c034;` |
| `casts=true` | `func(param);` | `func((type)param);` |

The configuration application in [src/core_ghidra.cpp:142-160]() sets PrintC options:

```cpp
void ApplyPrintCConfig(RConfig *cfg, PrintC *print_c) {
    if (cfg_var_cmt_cpp.GetBool(cfg)) {
        print_c->setCPlusPlusStyleComments();
    } else {
        print_c->setCStyleComments();
    }
    print_c->setIndentIncrement(cfg_var_indent.GetInt(cfg));
    print_c->setLineCommentIndent(cfg_var_cmt_indent.GetInt(cfg));
    print_c->setMaxLineSize(cfg_var_linelen.GetInt(cfg));
}
```

**Custom Print Languages:**

The architecture uses `arch.setPrintLanguage("r2-c-language")` ([src/core_ghidra.cpp:177]()) to select the R2PrintC formatter, which extends Ghidra's PrintC with r2-specific features like:
- RCodeMeta annotation generation
- Integration with r2's type system
- Symbol name resolution from r2's database

Sources: [src/core_ghidra.cpp:61-80](), [src/core_ghidra.cpp:142-160](), [src/R2PrintC.cpp]()

### Integration with radare2 Workflows

r2ghidra provides multiple integration points for custom workflows and automation.

**Plugin API Integration:**

```mermaid
graph TB
    subgraph "radare2 Plugin APIs"
        RCorePlugin["RCorePlugin<br/>Command handling"]
        RAnalPlugin["RAnalPlugin<br/>Analysis ops"]
        RArchPlugin["RArchPlugin<br/>Arch queries"]
    end
    
    subgraph "r2ghidra Implementation"
        CoreGhidra["core_ghidra.cpp<br/>r2ghidra_core_cmd()"]
        AnalGhidra["anal_ghidra.cpp<br/>sleigh_op()"]
        SleighAsm["SleighAsm.cpp<br/>archinfo()"]
    end
    
    subgraph "Extension Points"
        CustomCmds["Custom Commands<br/>Filter pdg* output"]
        AnalHooks["Analysis Hooks<br/>Type inference"]
        ConfigCallbacks["Config Callbacks<br/>Dynamic setup"]
    end
    
    RCorePlugin --> CoreGhidra
    RAnalPlugin --> AnalGhidra
    RArchPlugin --> SleighAsm
    
    CoreGhidra --> CustomCmds
    AnalGhidra --> AnalHooks
    CoreGhidra --> ConfigCallbacks
```

**Command Integration Example:**

The plugin command handler ([src/core_ghidra.cpp:686-703]()) can be extended by wrapping or filtering output:

```bash
# Create custom wrapper command
"(mypdg,pdg;?e ---custom footer---)"

# Use in scripts
mypdg @ main > decompile_main.c

# Or integrate with r2pipe
```

**Analysis Integration:**

The sleigh_op function ([src/anal_ghidra.cpp]()) provides instruction-level analysis used by r2's analysis engine. Custom analysis can:

1. Hook into RAnalOp generation
2. Extend ESIL generation from P-code
3. Add custom type inference rules

**P-code Fixup System:**

The `PcodeFixupPreprocessor` ([src/PcodeFixupPreprocessor.cpp]()) provides a hook for custom P-code transformations:

```mermaid
graph LR
    Input["Raw P-code<br/>from Sleigh"] --> Check["r2ghidra.fixups<br/>config check"]
    Check -->|enabled| Fixup["PcodeFixupPreprocessor<br/>fixupSharedReturnJumpToRelocs()"]
    Check -->|disabled| Direct["Direct to<br/>Decompiler"]
    Fixup --> Transform["Transform P-code<br/>Fix shared returns"]
    Transform --> Direct
```

Enable with:
```bash
e r2ghidra.fixups=true
pdg
```

The fixup in [src/core_ghidra.cpp:188-190]() handles architecture-specific P-code patterns like shared return trampolines.

**Configuration Callback System:**

Custom setup logic can be triggered via configuration callbacks. Example: SLEIGHHOME changes trigger re-initialization ([src/core_ghidra.cpp:706-715]()):

```cpp
bool SleighHomeConfig(void *user, void *data) {
    std::lock_guard<std::recursive_mutex> lock(decompiler_mutex);
    RConfigNode *node = reinterpret_cast<RConfigNode *>(data);
    SleighArchitecture::shutdown();
    SleighArchitecture::specpaths = FileManage();
    if (R_STR_ISNOTEMPTY(node->value)) {
        SleighArchitecture::scanForSleighDirectories(node->value);
    }
    return true;
}
```

Register callbacks in the ConfigVar constructor ([src/core_ghidra.cpp:42-43]()).

**Batch Processing Integration:**

```bash
# Decompile all functions to directory
r2 -qc 'aaa; afl~[0] | xargs -I {} r2 -qc "s {}; pdg > {}.c"' binary

# Generate JSON for all functions
r2 -qc 'aaa; afl~[0] | xargs -I {} r2 -qc "s {}; pdgj"' binary > all_functions.json

# Compare decompilation with radare2 disassembly
r2 -qc 'aaa; s main; pdga' binary
```

Sources: [src/core_ghidra.cpp:686-703](), [src/core_ghidra.cpp:706-715](), [src/PcodeFixupPreprocessor.cpp](), [src/anal_ghidra.cpp:788-872]()

---


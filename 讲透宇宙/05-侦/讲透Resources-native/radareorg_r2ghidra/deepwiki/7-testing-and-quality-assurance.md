<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ghidra · page 7 Testing and Quality Assurance · fetched 2026-11-16 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [test/db/extras/anal_ghidra](test/db/extras/anal_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)
- [test/db/extras/r2ghidra](test/db/extras/r2ghidra)

</details>



This document describes the test suite, testing infrastructure, and quality assurance processes for r2ghidra. It covers the organization of test cases, the CI/CD pipeline that validates changes across multiple platforms, and patterns for writing and running tests. For information about the build system that produces the artifacts being tested, see [Build System](#6).

## Test Suite Overview

r2ghidra uses radare2's test framework for automated testing. The test suite validates decompilation functionality, instruction analysis, architecture support, output formatting, and integration with radare2's features across multiple platforms and architectures.

### Test Framework and Structure

Tests are organized in the `test/db/extras/` directory following radare2's test specification format. Each test case consists of:

- **NAME**: Test identifier
- **FILE**: Binary file to test against (from `test/bins/`)
- **ARGS**: Optional command-line arguments
- **EXPECT**: Expected output
- **CMDS**: Radare2 commands to execute
- **RUN**: Marker indicating end of test case

**Test Organization Structure**

```mermaid
graph TB
    TestRoot["test/"]
    
    TestRoot --> DB["db/"]
    TestRoot --> Bins["bins/"]
    
    DB --> ExtrasDir["extras/"]
    
    ExtrasDir --> R2Ghidra["r2ghidra<br/>(Decompilation Tests)"]
    ExtrasDir --> AnalGhidra["anal_ghidra<br/>(Analysis Tests)"]
    ExtrasDir --> Ghidra["ghidra<br/>(General Tests)"]
    
    Bins --> ELF["elf/<br/>crackme0x05, hello_world"]
    Bins --> DecTest["dectest32, dectest64"]
    Bins --> MachO["mach0/arg"]
    Bins --> MZ["mz/unzip.exe"]
    Bins --> PRG["prg/t01.prg"]
    Bins --> Others["rec, strings, hello-arm"]
    
    R2Ghidra --> DecompTests["Basic Decompilation<br/>Output Formats<br/>Configuration Options"]
    AnalGhidra --> AnalTests["Instruction Analysis<br/>ESIL Generation<br/>Opcode Types"]
    Ghidra --> IntegTests["Integration Tests<br/>Type System<br/>Comments"]
    
    style TestRoot fill:#f9f9f9
    style DB fill:#f0f0f0
    style ExtrasDir fill:#e8e8e8
```

Sources: [test/db/extras/r2ghidra:1-2392](), [test/db/extras/anal_ghidra:1-257](), [test/db/extras/ghidra:1-2639]()

### Running Tests

Tests are executed using radare2's test runner through the Makefile:

```bash
# Run all tests
make -C test

# Tests are also run in CI pipeline
```

The test runner compares actual command output against expected output, reporting any mismatches as failures.

Sources: [.github/workflows/ci.yml:34-35]()

## Test Categories

### Decompilation Tests

Located in [test/db/extras/r2ghidra]() and [test/db/extras/ghidra](), these tests validate core decompilation functionality across various architectures and binary formats.

**Architecture Coverage**

| Architecture | Test Files | Features Tested |
|--------------|------------|-----------------|
| x86 (16/32/64-bit) | crackme0x05, hello_world, unzip.exe | Basic decompilation, Real Mode, 64-bit addressing |
| ARM/AARCH64 | hello-arm | ARM-specific constructs, v7/v8A variants |
| 6502 | t01.prg | 8-bit architecture, stack operations |
| MIPS, PowerPC, RISC-V | Various | Endianness variants, calling conventions |
| x86 Real Mode | unzip.exe | Segmented addressing, 16-bit operations |

Example test case structure from [test/db/extras/r2ghidra:1-26]():

```
NAME=x86_32
FILE=bins/elf/crackme0x05
EXPECT=<<EOF
x86:LE:32:default:gcc

uint main(void)

{
    uchar auStack_7c [120];
    
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    sym.imp.scanf(0x80486b2,auStack_7c);
    sym.check(auStack_7c);
    return 0;
}

EOF
CMDS=<<EOF
pdgss
s main
af
pdg
EOF
RUN
```

Sources: [test/db/extras/r2ghidra:1-100](), [test/db/extras/ghidra:1-100]()

### Output Format Tests

Tests validate multiple output formats provided by the `pdg*` command family:

**Output Format Test Matrix**

| Command | Format | Test Location | Purpose |
|---------|--------|---------------|---------|
| `pdg` | Plain C text | [test/db/extras/r2ghidra:1-26]() | Human-readable decompilation |
| `pdga` | Assembly-annotated | [test/db/extras/r2ghidra:27-67]() | Side-by-side assembly/C view |
| `pdgj` | JSON with annotations | [test/db/extras/r2ghidra:295-720]() | Machine-parseable with metadata |
| `pdgx` | XML AST | [test/db/extras/ghidra:1728-2230]() | Full Ghidra decompiler output |
| `pdgsd` | P-code disassembly | [test/db/extras/r2ghidra:2394-2500]() | Low-level IR representation |
| `pdg*` | radare2 commands | [test/db/extras/ghidra:1758-1765]() | Comment injection format |
| `pdgo` | Offset-annotated | [test/db/extras/r2ghidra:2232-2262]() | Per-line address mapping |

Sources: [test/db/extras/r2ghidra:27-67](), [test/db/extras/r2ghidra:295-720](), [test/db/extras/ghidra:1728-2639]()

### Analysis Plugin Tests

Located in [test/db/extras/anal_ghidra](), these tests validate the `anal_ghidra.cpp` plugin functionality including instruction analysis, ESIL generation, and opcode metadata.

**Analysis Test Pattern**

```mermaid
graph LR
    WriteOp["wx<br/>(Write Opcode)"]
    Disasm["pd 1<br/>(Disassemble)"]
    Analyze["ao<br/>(Analyze Op)"]
    Verify["grep type<br/>(Verify Type)"]
    
    WriteOp --> Disasm
    Disasm --> Analyze
    Analyze --> Verify
    
    Verify --> Types["Operation Types:<br/>mov, cmp, load,<br/>store, add, sub,<br/>mul, div, etc."]
```

Example from [test/db/extras/anal_ghidra:1-73]():

```
NAME=x86:LE:32:default:gcc
ARGS=-a x86
FILE=malloc://2048
EXPECT=<<EOF
            0x00000000      89e1           mov ecx, esp
type: mov
----
            0x00000000      a168a00408     mov eax, dword [0x804a068]
type: mov
----
EOF
CMDS=<<EOF
e asm.cpu=x86
e asm.bits=32
pdga
wx 89e1
pd 1
ao | grep type
?e ----
wx a168a00408
pd 1
ao | grep type
?e ----
EOF
RUN
```

Sources: [test/db/extras/anal_ghidra:1-257]()

### Configuration and Feature Tests

Tests validate r2ghidra configuration options and advanced features:

**Configuration Test Coverage**

| Feature | Configuration | Test File | Line Range |
|---------|---------------|-----------|------------|
| Raw pointer display | `r2ghidra.rawptr` | test/db/extras/r2ghidra | [233-261]() |
| Global variable naming | `r2ghidra.rawptr` | test/db/extras/r2ghidra | [263-293]() |
| Variable annotations | JSON output | test/db/extras/r2ghidra | [295-720]() |
| Type system | `to`, `afvb`, `afvt` | test/db/extras/r2ghidra | [1304-1380]() |
| Comment integration | `CCu` | test/db/extras/ghidra | [2502-2567]() |
| Architecture switching | `pdga`, `pdgss` | test/db/extras/r2ghidra | [27-67]() |

Sources: [test/db/extras/r2ghidra:233-293](), [test/db/extras/ghidra:2502-2567]()

## CI/CD Pipeline

The GitHub Actions CI/CD pipeline defined in [.github/workflows/ci.yml]() performs comprehensive multi-platform testing on every push and pull request.

**CI/CD Pipeline Architecture**

```mermaid
graph TB
    Trigger["Git Push/PR<br/>Tag Push"]
    
    Trigger --> Jobs["Parallel Jobs"]
    
    Jobs --> R2Git["r2git<br/>ubuntu-22.04"]
    Jobs --> LinuxDeb["linux-deb<br/>ubuntu-22.04"]
    Jobs --> LinuxMeson["linux-meson<br/>ubuntu-22.04"]
    Jobs --> MacOSPkg["macos-pkg<br/>macos-latest<br/>x86_64 + arm64"]
    Jobs --> W64["w64<br/>windows-latest"]
    
    R2Git --> R2GitSteps["1. Clone radare2 from git<br/>2. Build with ACR<br/>3. User install<br/>4. Test oneliner<br/>5. System install<br/>6. Test oneliner<br/>7. Run test suite"]
    
    LinuxDeb --> LinuxDebSteps["1. Install r2 from .deb<br/>2. Build with ACR<br/>3. Test installations<br/>4. Package for Debian<br/>5. Precompile Sleigh<br/>6. Upload artifacts"]
    
    LinuxMeson --> LinuxMesonSteps["1. Install r2 from .deb<br/>2. Build with Meson<br/>3. System install<br/>4. (Tests disabled)"]
    
    MacOSPkg --> MacOSSteps["1. Build r2 .pkg<br/>2. Install r2<br/>3. Build r2ghidra<br/>4. User install<br/>5. Test binary<br/>6. Package & upload"]
    
    W64 --> W64Steps["1. Download r2 zip<br/>2. Build with MSVC<br/>3. Upload artifact"]
    
    R2GitSteps --> TestSuccess["Test Suite Pass"]
    LinuxDebSteps --> ArtifactsReady["Artifacts Ready"]
    MacOSSteps --> ArtifactsReady
    W64Steps --> ArtifactsReady
    
    ArtifactsReady --> CheckRelease["check_release<br/>(on tag push)"]
    CheckRelease --> Release["release<br/>(numeric tags only)"]
    
    Release --> PublishArtifacts["Publish to GitHub:<br/>- .deb packages<br/>- Sleigh specs<br/>- macOS packages<br/>- Tarballs"]
```

Sources: [.github/workflows/ci.yml:1-274]()

### Build Matrix Strategy

The CI pipeline tests r2ghidra against multiple radare2 installation methods and build systems:

**Testing Matrix**

| Job | OS | r2 Source | Build System | Purpose |
|-----|----|-----------|--------------|---------| 
| `r2git` | Ubuntu 22.04 | Git HEAD | ACR/Make | Test against latest r2 development |
| `linux-deb` | Ubuntu 22.04 | Debian packages (6.0.2) | ACR/Make | Test with stable r2 release |
| `linux-meson` | Ubuntu 22.04 | Debian packages (6.0.4) | Meson | Test Meson build system |
| `macos-pkg` | macOS Latest | Git tag (6.0.4) | ACR/Make | Test on macOS (x86_64 + arm64) |
| `w64` | Windows Latest | Release zip (6.0.4) | MSVC/Meson | Test on Windows |

Sources: [.github/workflows/ci.yml:15-217]()

### Test Execution in CI

**r2git Job Test Flow**

```mermaid
sequenceDiagram
    participant CI as "GitHub Actions"
    participant R2 as "radare2 Build"
    participant R2G as "r2ghidra Build"
    participant Tests as "Test Suite"
    
    CI->>R2: git clone --depth=1 radare2
    CI->>R2: sys/install.sh /usr
    R2-->>CI: radare2 installed (system)
    
    CI->>R2G: ./preconfigure && ./configure
    CI->>R2G: make -j4
    CI->>R2G: make user-install
    R2G-->>CI: Installed to ~/.local/share/radare2/plugins
    
    CI->>Tests: R2_DEBUG=1 r2 -qc 'af;pdg' /bin/ls
    Tests-->>CI: Check for "entry0" in output
    
    CI->>R2G: make user-uninstall
    CI->>R2G: sudo make install
    R2G-->>CI: Installed to /usr/lib/radare2/plugins
    
    CI->>Tests: R2_DEBUG=1 r2 -qc 'af;pdg' /bin/ls
    Tests-->>CI: Check for "entry0" in output
    
    CI->>Tests: make -C test
    Tests-->>CI: Full test suite results
```

Sources: [.github/workflows/ci.yml:15-35]()

Key test commands executed:

- **Oneliner test**: `R2_DEBUG=1 r2 -qc 'af;pdg' /bin/ls | tee a.txt && grep entry0 a.txt` validates basic decompilation [.github/workflows/ci.yml:27-31]()
- **Full suite**: `make -C test` runs all test cases in [test/db/extras/]() [.github/workflows/ci.yml:34-35]()

### Artifact Generation

The `linux-deb` job produces distributable artifacts:

1. **Debian Package**: `r2ghidra_VERSION_amd64.deb` [.github/workflows/ci.yml:57-64]()
2. **Sleigh Specifications**: `r2ghidra_sleigh-VERSION.zip` - precompiled Sleigh processor specs [.github/workflows/ci.yml:65-71]()

These artifacts are uploaded and published on tagged releases [.github/workflows/ci.yml:237-273]().

Sources: [.github/workflows/ci.yml:37-91]()

## Test Examples and Patterns

### Basic Decompilation Test Pattern

A typical decompilation test follows this structure:

1. Select architecture and binary
2. Perform analysis (`af` or `aaa`)
3. Optionally configure type information
4. Execute decompilation command
5. Verify expected output

**Example: x86-64 Decompilation** from [test/db/extras/r2ghidra:69-100]():

```
NAME=x86_64
FILE=bins/elf/hello_world
CMDS=<<EOF
pdgss          # Set Sleigh language automatically
s main         # Seek to main function
af             # Analyze function
pdg            # Decompile to C
EOF
EXPECT=<<EOF
x86:LE:64:default:gcc

void main(void)
{
    int iVar1;
    int iVar2;
    int64_t iVar3;
    
    iVar1 = sym.imp.strlen(0x8d4);
    iVar2 = sym.imp.strlen(0x8da);
    iVar3 = sym.imp.malloc(iVar2 + iVar1 + 1);
    if (iVar3 != 0) {
        sym.imp.strcpy(iVar3,0x8d4);
        sym.imp.strcat(iVar3,0x8da);
        sym.imp.puts(iVar3);
        sym.imp.free(iVar3);
    }
    return;
}
EOF
```

Sources: [test/db/extras/r2ghidra:69-100]()

### Multi-Architecture Testing Pattern

Tests validate consistent behavior across architectures by testing the same functionality on different platforms:

**Example: Architecture Variants** from [test/db/extras/r2ghidra:1-230]():

- x86-32: [1-26]() - Tests 32-bit x86 with gcc calling convention
- x86-64: [69-100]() - Tests 64-bit x86 with extended addressing
- x86-16 Real Mode: [102-161]() - Tests segmented 16-bit mode
- 6502: [197-230]() - Tests 8-bit architecture with different conventions

Sources: [test/db/extras/r2ghidra:1-230]()

### Type System Integration Tests

Complex tests validate r2ghidra's integration with radare2's type system:

**Type System Test Flow** from [test/db/extras/r2ghidra:1304-1380]():

```mermaid
graph TD
    LoadTypes["to bins/types.h<br/>(Load Type Definitions)"]
    Analysis["aaa<br/>(Auto Analysis)"]
    SetVarTypes["afvb 8 bright Bright *<br/>afvb 12 argc int32_t<br/>afvb 16 argv const char **<br/>(Set Variable Types)"]
    Decompile["pdg<br/>(Decompile with Types)"]
    Verify["Verify:<br/>- Struct member access<br/>- Pointer arithmetic<br/>- Type-correct operations"]
    
    LoadTypes --> Analysis
    Analysis --> SetVarTypes
    SetVarTypes --> Decompile
    Decompile --> Verify
```

The test validates:
- Struct type resolution
- Typedef handling
- Function parameter types
- Local variable types

Sources: [test/db/extras/r2ghidra:1304-1380](), [test/db/extras/ghidra:1304-1470]()

### JSON Annotation Tests

Tests validate the JSON output format with rich annotation metadata:

**Annotation Types Tested** from [test/db/extras/r2ghidra:295-720]():

| Annotation Type | Purpose | Test Coverage |
|-----------------|---------|---------------|
| `syntax_highlight` | Datatype/keyword coloring | All tokens |
| `function_name` | Function references with offsets | Function calls |
| `function_parameter` | Parameter usage tracking | Signature and body |
| `local_variable` | Local variable references | All scopes |
| `global_variable` | Global data references | Memory accesses |
| `constant_variable` | Literal values and strings | Constants |
| `offset` | Address mapping | Per-statement |

Example structure from [test/db/extras/r2ghidra:295-326]():

```json
{
  "code": "\nulong main(uint param_1,ulong param_2)\n\n{...",
  "annotations": [
    {
      "start": 1,
      "end": 6,
      "type": "syntax_highlight",
      "syntax_highlight": "datatype"
    },
    {
      "start": 7,
      "end": 11,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    }
  ]
}
```

Sources: [test/db/extras/r2ghidra:295-720](), [test/db/extras/ghidra:295-1302]()

### P-code Disassembly Tests

Tests validate the low-level P-code (SLEIGH intermediate representation) output:

**P-code Test Pattern** from [test/db/extras/r2ghidra:2394-2500]():

```
NAME=pdgsd
FILE=bins/elf/crackme0x05
CMDS=<<EOF
s main
pi 8                    # Print 8 instructions
?e -----
pdgsd 8~!STORE         # P-code disassembly, filter out STORE ops
EOF
EXPECT=<<EOF
0x08048540: PUSH EBP
    (unique,0x20b00,4) = COPY EBP
    ESP = INT_SUB ESP, 0x4
0x08048541: MOV EBP,ESP
    EBP = COPY ESP
...
EOF
```

P-code operations tested:
- `COPY`, `INT_SUB`, `INT_ADD` - Arithmetic
- `INT_LESS`, `INT_EQUAL` - Comparisons
- `INT_AND`, `INT_OR` - Bitwise operations
- `INT_RIGHT`, `INT_SCARRY` - Shifts and flags

Sources: [test/db/extras/r2ghidra:2394-2500]()

### Edge Cases and Error Handling

**Special Cases Tested**:

1. **Raw Pointer Display** [test/db/extras/r2ghidra:233-261]() - Tests `r2ghidra.rawptr` configuration for showing literal addresses vs. symbol names

2. **Recursive Types** [test/db/extras/ghidra:2568-2596]() - Tests linked list and self-referential struct handling

3. **String Encodings** [test/db/extras/ghidra:2598-2638]() - Tests UTF-8, UTF-16, and wide string support

4. **Bad Instruction Data** [test/db/extras/r2ghidra:1705-1726]() - Tests handling of invalid/truncated instructions

5. **Comment Integration** [test/db/extras/ghidra:2502-2567]() - Tests preservation of radare2 comments in decompiled output

Sources: [test/db/extras/r2ghidra:233-261](), [test/db/extras/ghidra:1705-2638]()

## Quality Assurance Practices

### Test Coverage Areas

The test suite provides comprehensive coverage across multiple dimensions:

**Coverage Matrix**

```mermaid
graph TB
    Coverage["Test Coverage"]
    
    Coverage --> Functional["Functional Testing"]
    Coverage --> Integration["Integration Testing"]
    Coverage --> Platform["Platform Testing"]
    Coverage --> Regression["Regression Testing"]
    
    Functional --> FunctionalAreas["- Decompilation accuracy<br/>- Output formats<br/>- Configuration options<br/>- Command variants"]
    
    Integration --> IntegrationAreas["- Type system (to/afvt)<br/>- Comments (CCu)<br/>- Analysis (af/aaa)<br/>- Symbol resolution"]
    
    Platform --> PlatformAreas["- Ubuntu 22.04<br/>- macOS (x86_64/arm64)<br/>- Windows 64-bit<br/>- Multiple r2 versions"]
    
    Regression --> RegressionAreas["- Previous bugs<br/>- Architecture regressions<br/>- Format compatibility<br/>- API stability"]
```

Sources: [.github/workflows/ci.yml:1-274](), [test/db/extras/r2ghidra:1-2392]()

### Testing Workflow

**Developer Testing Process**:

1. **Local Testing**: Run `make -C test` before committing changes
2. **PR Validation**: CI automatically runs full test suite on pull requests
3. **Multi-Platform Check**: All platform jobs must pass before merge
4. **Release Validation**: Tagged commits trigger artifact generation and comprehensive testing

**Test Failure Investigation**:

When tests fail, the pipeline provides:
- Exact command that failed [.github/workflows/ci.yml:27-31]()
- Expected vs actual output comparison
- Debug output when `R2_DEBUG=1` is enabled
- Build logs for each platform

Sources: [.github/workflows/ci.yml:15-274]()

### Test Maintenance

**Adding New Tests**:

1. Create test binary in `test/bins/` (if needed)
2. Add test case to appropriate file in `test/db/extras/`
3. Follow naming convention: descriptive NAME with architecture/feature
4. Include expected output inline or in heredoc format
5. Test locally with `make -C test`
6. Verify CI passes on pull request

**Test Organization Principles**:

- `r2ghidra`: Primary decompilation functionality tests
- `anal_ghidra`: Analysis plugin specific tests (instruction analysis, ESIL)
- `ghidra`: Integration tests with radare2 features (types, comments, formats)

Sources: [test/db/extras/r2ghidra:1-10](), [test/db/extras/anal_ghidra:1-10](), [test/db/extras/ghidra:1-10]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · page 6 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/dotnet-tools.json](.config/dotnet-tools.json)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitignore](.gitignore)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [B2R2.sln](B2R2.sln)
- [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj](src/BinIR.Tests/B2R2.BinIR.Tests.fsproj)
- [src/BinIR.Tests/ParserTests.fs](src/BinIR.Tests/ParserTests.fs)
- [src/BinIR/B2R2.BinIR.fsproj](src/BinIR/B2R2.BinIR.fsproj)
- [src/BinIR/LowUIR/Parser.fs](src/BinIR/LowUIR/Parser.fs)
- [src/Core/ISA.fs](src/Core/ISA.fs)
- [src/Core/LEB128.fs](src/Core/LEB128.fs)
- [src/RearEnd/Assembler/Program.fs](src/RearEnd/Assembler/Program.fs)
- [src/RearEnd/Repl/Program.fs](src/RearEnd/Repl/Program.fs)
- [src/RearEnd/Transformer/EditAction.fs](src/RearEnd/Transformer/EditAction.fs)

</details>



This section provides information for developers who want to build, test, or contribute to the B2R2 project. It covers the development environment setup, solution structure, contribution workflow, and quality assurance processes.

For detailed information about specific aspects of development:
- Build system and project dependencies: see [Build System](#6.1)
- Testing frameworks and test execution: see [Testing Infrastructure](#6.2)
- Continuous integration and deployment: see [CI/CD Pipeline](#6.3)

---

## Prerequisites and Setup

B2R2 requires the following development environment:

| Component | Version | Purpose |
|-----------|---------|---------|
| .NET SDK | 9.0.x | Core development framework |
| F# | (included with SDK) | Primary implementation language |
| Git | Latest | Version control |

**Installation:**
```bash
# Clone the repository
git clone https://github.com/B2R2-org/B2R2.git
cd B2R2

# Restore dependencies
dotnet restore

# Restore .NET tools (FSLint, FSDocs)
dotnet tool restore
```

Sources: [.gitlab-ci.yml:6-11](), [.github/workflows/lint.yml:14-16](), [.config/dotnet-tools.json:1-20]()

---

## Solution Structure Overview

The B2R2 solution is organized into a three-tier architecture with supporting components:

```mermaid
graph TB
    subgraph "Core Foundation"
        Core["B2R2.Core<br/>ISA, BitVector, Endian, WordSize"]
        BinIR["B2R2.BinIR<br/>LowUIR & SSA AST"]
        Registers["B2R2.FrontEnd.Registers<br/>Register definitions"]
    end
    
    subgraph "FrontEnd Projects"
        API["B2R2.FrontEnd.API<br/>Unified interface"]
        BinFile["B2R2.FrontEnd.BinFile<br/>ELF, PE, Mach-O, WASM"]
        BinLifter["B2R2.FrontEnd.BinLifter<br/>Parsing & Lifting"]
        Intel["B2R2.FrontEnd.Intel"]
        ARM32["B2R2.FrontEnd.ARM32"]
        ARM64["B2R2.FrontEnd.ARM64"]
        MIPS["B2R2.FrontEnd.MIPS"]
        EVM["B2R2.FrontEnd.EVM"]
        Others["Other Architectures<br/>AVR, SPARC, RISCV, etc."]
    end
    
    subgraph "MiddleEnd Projects"
        MEAPI["B2R2.MiddleEnd.API"]
        BinGraph["B2R2.MiddleEnd.BinGraph"]
        CFA["B2R2.MiddleEnd.ControlFlowAnalysis"]
        CFG["B2R2.MiddleEnd.ControlFlowGraph"]
        DataFlow["B2R2.MiddleEnd.DataFlow"]
        SSA["B2R2.MiddleEnd.SSA"]
        ConcEval["B2R2.MiddleEnd.ConcEval"]
    end
    
    subgraph "RearEnd Projects"
        Assembler["B2R2.RearEnd.Assembler"]
        BinDump["B2R2.RearEnd.BinDump"]
        FileViewer["B2R2.RearEnd.FileViewer"]
        Repl["B2R2.RearEnd.Repl"]
        Transformer["B2R2.RearEnd.Transformer"]
        Utils["B2R2.RearEnd.Utils"]
    end
    
    subgraph "Assembly Projects"
        AsmAPI["B2R2.Assembly.API"]
        BinLowerer["B2R2.Assembly.BinLowerer"]
        AsmIntel["B2R2.Assembly.Intel"]
        AsmARM32["B2R2.Assembly.ARM32"]
        AsmMIPS["B2R2.Assembly.MIPS"]
    end
    
    subgraph "Test Projects"
        CoreTests["B2R2.Core.Tests"]
        BinIRTests["B2R2.BinIR.Tests"]
        FETests["FrontEnd *.Tests"]
        METests["MiddleEnd *.Tests"]
        AsmTests["Assembly *.Tests"]
    end
    
    Core --> BinIR
    Core --> Registers
    
    BinIR --> API
    Registers --> API
    API --> BinFile
    API --> BinLifter
    BinLifter --> Intel
    BinLifter --> ARM32
    BinLifter --> ARM64
    BinLifter --> MIPS
    BinLifter --> EVM
    BinLifter --> Others
    
    API --> MEAPI
    BinIR --> MEAPI
    MEAPI --> BinGraph
    MEAPI --> CFA
    MEAPI --> CFG
    MEAPI --> DataFlow
    MEAPI --> SSA
    BinIR --> ConcEval
    
    API --> Utils
    MEAPI --> Utils
    Utils --> Assembler
    Utils --> BinDump
    Utils --> FileViewer
    Utils --> Repl
    Utils --> Transformer
    
    Core --> BinLowerer
    BinLifter --> BinLowerer
    BinLowerer --> AsmAPI
    BinLowerer --> AsmIntel
    BinLowerer --> AsmARM32
    BinLowerer --> AsmMIPS
    AsmAPI --> Assembler
    
    Core -.-> CoreTests
    BinIR -.-> BinIRTests
    API -.-> FETests
    MEAPI -.-> METests
    AsmAPI -.-> AsmTests
```

**Project Count by Category:**

| Category | Project Count | Test Projects |
|----------|--------------|---------------|
| Core | 2 | 2 |
| FrontEnd | 22 | 10 |
| MiddleEnd | 7 | 2 |
| RearEnd | 10 | 1 |
| Assembly | 5 | 1 |

Sources: [B2R2.sln:1-1087]()

---

## Development Workflow

### Building the Project

```bash
# Debug build with tests
dotnet restore
dotnet build
dotnet test

# Release build with packaging
dotnet build -c Release
dotnet test -c Release
dotnet pack -p:PackageVersion=0.0.0-test -c Release -o ./build/
```

### Project File Structure

Each project follows the standard F# project structure:

```
B2R2.<Tier>.<Component>/
├── B2R2.<Tier>.<Component>.fsproj    # Project definition
├── *.fs                               # F# source files
└── README.md                          # Package documentation
```

Example from `B2R2.BinIR.fsproj`:

```xml
<PropertyGroup>
  <PackageLicenseFile>LICENSE.md</PackageLicenseFile>
  <PackageIcon>b2r2-240x240.png</PackageIcon>
  <Description>B2R2 intermediate representation library.</Description>
</PropertyGroup>

<ItemGroup>
  <Compile Include="Exceptions.fs" />
  <Compile Include="Label.fs" />
  <Compile Include="UnOpType.fs" />
  <!-- ... more source files ... -->
</ItemGroup>

<ItemGroup>
  <ProjectReference Include="..\Core\B2R2.Core.fsproj" />
</ItemGroup>
```

Sources: [src/BinIR/B2R2.BinIR.fsproj:1-48]()

---

## Code Quality and Linting

B2R2 uses **FSLint** for enforcing code quality standards across all F# source files.

```mermaid
graph LR
    subgraph "Local Development"
        Dev["Developer"]
        FSLintLocal["dotnet fslint src/"]
    end
    
    subgraph "CI: GitHub Actions"
        GHPush["git push"]
        GHCheckout["Checkout code"]
        GHSetup["Setup .NET 9.0"]
        GHClone["Clone FSLint"]
        GHBuild["Build FSLint"]
        GHLint["Run FSLint on src/"]
    end
    
    subgraph "CI: GitLab"
        GLPush["git push"]
        GLLint["Lint job<br/>FSLint validation"]
        GLDebug["Build-debug job<br/>dotnet test"]
        GLRelease["Build-release job<br/>dotnet pack"]
        GLExtra["Extra job<br/>CI-runner"]
    end
    
    Dev --> FSLintLocal
    Dev --> GHPush
    Dev --> GLPush
    
    GHPush --> GHCheckout
    GHCheckout --> GHSetup
    GHSetup --> GHClone
    GHClone --> GHBuild
    GHBuild --> GHLint
    
    GLPush --> GLLint
    GLPush --> GLDebug
    GLPush --> GLRelease
    GLLint --> GLExtra
    GLDebug --> GLExtra
    GLRelease --> GLExtra
```

**FSLint Configuration:**

The tool is registered in `.config/dotnet-tools.json`:

```json
{
  "version": 1,
  "isRoot": true,
  "tools": {
    "fsdocs-tool": {
      "version": "20.0.1",
      "commands": ["fsdocs"]
    },
    "b2r2.fslint": {
      "version": "0.1.0",
      "commands": ["fslint"]
    }
  }
}
```

**Running FSLint Locally:**

```bash
# Install tools
dotnet tool restore

# Run linting on entire src/ directory
dotnet fslint src/

# Or run the full CI lint process
git clone --depth 1 https://github.com/B2R2-org/FSLint.git
dotnet build FSLint
dotnet run --project FSLint/src/FSLint -- src/
```

Sources: [.config/dotnet-tools.json:1-20](), [.gitlab-ci.yml:5-13](), [.github/workflows/lint.yml:1-22]()

---

## Contributing Guidelines

### Code Organization Principles

1. **Separation of Concerns**: Frontend (parsing/lifting), MiddleEnd (analysis), RearEnd (tools)
2. **ISA Abstraction**: Architecture-specific code isolated in FrontEnd projects
3. **Testability**: Each component has corresponding test projects
4. **Modularity**: Clear project boundaries with explicit dependencies

### Adding New Features

**For New Architecture Support:**

1. Create `B2R2.FrontEnd.<Arch>` project in `src/FrontEnd/`
2. Implement instruction parser and lifter
3. Create `B2R2.FrontEnd.<Arch>.Tests` for validation
4. Add architecture to `ISA` type in `src/Core/ISA.fs`
5. Update architecture active patterns

Example ISA definition structure:

```fsharp
type ISA(arch, endian, wordSize, flags) =
  member _.Arch with get(): Architecture = arch
  member _.Endian with get(): Endian = endian
  member _.WordSize with get(): WordSize = wordSize
  member _.Flags with get(): int = flags
  
  new(arch) =
    match arch with
    | Architecture.Intel -> ISA(arch, Endian.Little, WordSize.Bit64)
    | Architecture.ARMv7 -> ISA(arch, Endian.Little, WordSize.Bit32)
    // ... architecture defaults
```

Sources: [src/Core/ISA.fs:27-77]()

**For New Analysis Passes:**

1. Create module in `B2R2.MiddleEnd.DataFlow` or create new MiddleEnd project
2. Implement analysis using existing dataflow framework
3. Add tests in `B2R2.MiddleEnd.DataFlow.Tests` or create test project
4. Integrate with CFG recovery or other analysis components

**For New Tools:**

1. Create `B2R2.RearEnd.<Tool>` project in `src/RearEnd/`
2. Implement `Program.fs` with entry point
3. Use `B2R2.RearEnd.Utils` for common CLI patterns
4. Add command-line option parsing using `CmdOpts`

Example tool structure from Assembler:

```fsharp
module B2R2.RearEnd.Assembler.Program

let asmMain files opts =
  let printer = getAssemblyPrinter opts
  if List.isEmpty files then
    // Interactive mode
    let console = FsReadLine.Console(NormalPrompt, ["quit"])
    showBasicInfo opts
    asmFromStdin console printer ""
  else 
    // Batch mode
    asmFromFiles files printer

[<EntryPoint>]
let main args =
  let opts = AssemblerOpts.Default
  CmdOpts.parseAndRun asmMain "assembler" "" AssemblerOpts.Spec opts args
```

Sources: [src/RearEnd/Assembler/Program.fs:102-114](), [src/RearEnd/Repl/Program.fs:81-97]()

---

## Testing Strategy

### Test Organization

Tests follow a parallel structure to the main projects:

```mermaid
graph TB
    subgraph "Source Projects"
        CoreSrc["src/Core/"]
        BinIRSrc["src/BinIR/"]
        FESrc["src/FrontEnd/"]
        MESrc["src/MiddleEnd/"]
        AsmSrc["src/Assembly/"]
    end
    
    subgraph "Test Projects"
        CoreTest["src/Core.Tests/"]
        BinIRTest["src/BinIR.Tests/"]
        FETest["src/FrontEnd/*.Tests/"]
        METest["src/MiddleEnd/*.Tests/"]
        AsmTest["src/Assembly.Tests/"]
    end
    
    CoreSrc -.->|"validates"| CoreTest
    BinIRSrc -.->|"validates"| BinIRTest
    FESrc -.->|"validates"| FETest
    MESrc -.->|"validates"| METest
    AsmSrc -.->|"validates"| AsmTest
```

**Test Framework:**

All test projects use **MSTest**:

```xml
<ItemGroup>
  <PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.14.1" />
  <PackageReference Include="MSTest" Version="3.10.2" />
</ItemGroup>
```

**Example Test Structure:**

From `BinIR.Tests/ParserTests.fs`:

```fsharp
[<TestClass>]
type ParserTests() =
  let regNameAccessor = { /* mock implementation */ }
  let regVarAccessor = { /* mock implementation */ }
  let p = Parser(ISA Architecture.Intel, regNameAccessor, regVarAccessor)

  [<TestMethod>]
  member _.``[LowUIRParser] Test Register Assignment``() =
    let result = p.Parse "R := 0x1:I64" |> get |> Array.head
    let answer = AST.put (AST.var 64<rt> regID "R") (AST.num size64Num)
    Assert.AreEqual<Stmt>(answer, result)
```

Sources: [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj:1-23](), [src/BinIR.Tests/ParserTests.fs:31-76]()

### Running Tests

```bash
# Run all tests in Debug mode
dotnet test

# Run all tests in Release mode  
dotnet test -c Release

# Run tests for specific project
dotnet test src/BinIR.Tests/B2R2.BinIR.Tests.fsproj

# Run with detailed output
dotnet test --logger "console;verbosity=detailed"
```

Sources: [.gitlab-ci.yml:15-34]()

---

## Continuous Integration Pipeline

The CI/CD pipeline runs on both GitLab and GitHub:

```mermaid
graph TB
    subgraph "GitLab CI Pipeline"
        GLTrigger["Push to GitLab"]
        
        subgraph "Build Stage"
            GLLint["lint job<br/>FSLint validation"]
            GLDebug["build-debug job<br/>restore, build, test"]
            GLRelease["build-release job<br/>test + pack"]
        end
        
        subgraph "Extra Stage"
            GLExtra["extra job<br/>CI-runner integration"]
        end
        
        GLTrigger --> GLLint
        GLTrigger --> GLDebug
        GLTrigger --> GLRelease
        
        GLLint --> GLExtra
        GLDebug --> GLExtra
        GLRelease --> GLExtra
    end
    
    subgraph "GitHub Actions"
        GHTrigger["Push to GitHub"]
        GHLint["Lint Workflow<br/>FSLint validation"]
        
        GHTrigger --> GHLint
    end
```

**GitLab CI Configuration:**

The pipeline has two stages defined in `.gitlab-ci.yml`:

| Job | Stage | Actions | Tags |
|-----|-------|---------|------|
| `lint` | build | Clone FSLint, build, run on `src/` | b2r2 |
| `build-debug` | build | Restore, restore tools, test | b2r2 |
| `build-release` | build | Restore, test in Release, pack | b2r2 |
| `extra` | extra | Run CI-runner integration | b2r2 |

**GitHub Actions Configuration:**

The linting workflow (`.github/workflows/lint.yml`) runs on every push:

```yaml
jobs:
  linting:
    runs-on: ubuntu-latest
    timeout-minutes: 60
    steps:
    - uses: actions/checkout@v4
    - name: Setup .NET
      uses: actions/setup-dotnet@v4
      with:
        dotnet-version: 9.0.x
    - name: Lint files
      run: |
        git clone --depth 1 https://github.com/B2R2-org/FSLint.git
        dotnet build FSLint
        dotnet run --project FSLint/src/FSLint -- src/
```

**Container Image:**

All CI jobs use the official Microsoft .NET SDK container:
```
mcr.microsoft.com/dotnet/sdk:9.0
```

Sources: [.gitlab-ci.yml:1-44](), [.github/workflows/lint.yml:1-22]()

---

## Development Tools

### LowUIR Parser and REPL

For interactive development and testing of IR transformations, B2R2 provides:

**LowUIR Parser** (`B2R2.BinIR.LowUIR.Parser`):
- Parses textual LowUIR statements
- Supports all expression and statement types
- Type-checking during parsing
- Used by Assembler and REPL tools

**REPL Tool** (`B2R2.RearEnd.Repl`):
- Interactive evaluation of LowUIR statements
- Switch between binary instruction parser and LowUIR parser
- Register state tracking and delta display
- Integration with concrete evaluator

Example REPL usage:
```fsharp
let runRepl _args (opts: ReplOpts) =
  let hdl = BinHandle(opts.ISA)
  let state = ReplState(opts.ISA, hdl.RegisterFactory, not opts.Verbose)
  let asm = Assembler(opts.ISA, 0UL)
  let builder = GroundWork.CreateBuilder(opts.ISA, hdl.RegisterFactory)
  let binParser = GroundWork.CreateParser(hdl.File.Reader, opts.ISA)
  let uirParser = LowUIR.Parser(opts.ISA, regFactory, regFactory)
  run opts.ShowTemp state asm builder binParser uirParser
```

Sources: [src/BinIR/LowUIR/Parser.fs:35-402](), [src/RearEnd/Repl/Program.fs:81-92]()

### Assembler Tool

The Assembler provides two modes for development:

**General Mode**: Assembles architecture-specific instructions to bytes
**LowUIR Mode**: Parses and validates LowUIR statements

```fsharp
let getAssemblyPrinter (opts: AssemblerOpts) =
  match opts.Mode with
  | GeneralMode(isa) ->
    let asm = Assembler(isa, baseAddr)
    fun str ->
      asm.Lower str
      |> printResult (fun res ->
        List.fold (printIns parser asm) baseAddr res |> ignore)
  | LowUIRMode(isa) ->
    let parser = LowUIR.Parser(isa, regFactory, regFactory)
    fun str ->
      parser.Parse str
      |> printResult (fun stmts ->
        stmts |> Array.iter (PrettyPrinter.ToString >> Terminal.Out.PrintLine))
```

Sources: [src/RearEnd/Assembler/Program.fs:47-66]()

---

## Version Control and Git Workflow

### Ignored Files

The `.gitignore` configuration excludes build artifacts and IDE files:

```
# Build outputs
[Dd]ebug/
[Rr]elease/
[Bb]in/
[Oo]bj/
build/
.fsdocs/

# IDE files
.vs/
.vscode/
.idea/
.ionide/

# Generated files
**/AssemblyInfo.fs
```

### Common Development Tasks

**Adding a New Project:**

1. Create project in appropriate directory (`src/FrontEnd/`, `src/MiddleEnd/`, etc.)
2. Add to `B2R2.sln`:
   ```
   Project("{F2A71F9B-5D33-465A-A702-920D77279786}") = "B2R2.New.Project", 
     "src/Path/B2R2.New.Project.fsproj", "{GUID}"
   EndProject
   ```
3. Add project references as needed
4. Create corresponding test project if applicable
5. Update CI configuration if special build steps needed

**Modifying Existing Code:**

1. Ensure FSLint passes locally
2. Run relevant test suite
3. Update tests if behavior changes
4. Submit pull request for review

Sources: [.gitignore:1-28](), [B2R2.sln:1-1087]()

---

## Additional Resources

For more detailed information about specific development topics, see the sub-pages:
- **Build System** ([#6.1](#6.1)): Solution structure, project dependencies, .NET SDK requirements
- **Testing Infrastructure** ([#6.2](#6.2)): Test frameworks, test execution, test organization
- **CI/CD Pipeline** ([#6.3](#6.3)): GitLab CI workflows, GitHub Actions, build stages, package publishing

---


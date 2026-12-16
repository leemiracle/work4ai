<!-- source: DeepWiki mcp.deepwiki.com · repo DoctorWkt/acwj · page 6 Build System and Testing · fetched 2026-11-17 -->

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [35_Preprocessor/Makefile](35_Preprocessor/Makefile)
- [35_Preprocessor/cgn.c](35_Preprocessor/cgn.c)
- [35_Preprocessor/defs.h](35_Preprocessor/defs.h)
- [35_Preprocessor/tests/runtestsn](35_Preprocessor/tests/runtestsn)
- [60_TripleTest/Makefile](60_TripleTest/Makefile)
- [60_TripleTest/cgn.c](60_TripleTest/cgn.c)
- [60_TripleTest/defs.h](60_TripleTest/defs.h)
- [60_TripleTest/main.c](60_TripleTest/main.c)
- [60_TripleTest/tests/runtests0n](60_TripleTest/tests/runtests0n)

</details>



This document describes the build system and testing infrastructure for the ACWJ compiler. It covers the Makefile structure, compilation targets, compiler driver, testing framework, and the self-compilation process. For information about the compiler's architecture and design, see [Compiler Architecture](#2).

## Build System Overview

The ACWJ compiler employs a straightforward build system based on a Makefile with multiple targets for different compiler variants and testing scenarios. The build system handles compilation of the compiler itself, installation of header files and binaries, and various testing processes including self-compilation.

```mermaid
flowchart TB
    subgraph "Build System Components"
        Makefile["Makefile"]
        SourceFiles["Source Files\n(*.c)"]
        HeaderFiles["Header Files\n(*.h)"]
        IncludeDir["Include Directory\n(INCDIR)"]
        BinDir["Binary Directory\n(BINDIR)"]
    end

    subgraph "Compiler Variants"
        cwj["Standard Compiler\n(cwj)"]
        compn["NASM Compiler\n(compn)"]
        cwjarm["ARM Compiler\n(cwjarm)"]
    end

    subgraph "Self-Compilation"
        cwj0["Self-Compiled\n(cwj0)"]
        cwj1["Second Generation\n(cwj1)"]
        cwj2["Third Generation\n(cwj2)"]
    end

    Makefile --> |"defines targets"| BuildTargets
    SourceFiles --> |"input to"| BuildTargets
    HeaderFiles --> |"input to"| BuildTargets
    
    BuildTargets --> cwj
    BuildTargets --> compn
    BuildTargets --> cwjarm
    BuildTargets --> install["install/installn"]
    BuildTargets --> test["test/testn/armtest"]
    BuildTargets --> triple["triple/triplen"]
    
    cwj --> install
    compn --> install
    
    install --> |"copies to"| IncludeDir
    install --> |"copies to"| BinDir
    
    cwj --> |"compiles"| cwj0
    cwj0 --> |"compiles"| cwj1
    cwj1 --> |"compiles"| cwj2
```

Sources: [60_TripleTest/Makefile:1-98]()

### Makefile Structure

The Makefile defines various targets for building different compiler variants, installation, and testing. The main components include:

| Component | Description |
|-----------|-------------|
| Variables | Define locations (`INCDIR`, `BINDIR`) and source files |
| Compiler Targets | `cwj` (standard), `compn` (NASM), `cwjarm` (ARM) |
| Installation Targets | `install`, `installn` for installing compiler and headers |
| Test Targets | `test`, `testn`, `armtest` for running test suites |
| Self-compilation | `triple`, `quad` for self-compilation testing |
| Cleanup | `clean` for removing generated files |

The build system supports different architectures and assembly code generators:
- Standard x86-64 assembly (`cwj`)
- NASM-compatible assembly (`compn`)
- ARM assembly (`cwjarm`)

Sources: [60_TripleTest/Makefile:1-42](), [60_TripleTest/Makefile:67-98]()

### Build Process

The compiler build process consists of several steps:

1. Compilation of source files into the compiler executable
2. Installation of standard include files
3. Installation of the compiler binary
4. Verification through testing

```mermaid
flowchart LR
    subgraph "Build Process"
        direction LR
        compiler["Compile Compiler\n(cc command)"]
        includes["Install Includes\n(mkdir/rsync)"]
        binary["Install Binary\n(cp/chmod)"]
    end

    compiler --> includes
    includes --> binary
    
    subgraph "Source Files"
        cg["Code Generator\n(cg.c/cgn.c)"]
        decl["Declarations\n(decl.c)"]
        expr["Expressions\n(expr.c)"]
        gen["Code Gen\n(gen.c)"]
        main["Main Driver\n(main.c)"]
        misc["Miscellaneous\n(misc.c)"]
        scan["Scanner\n(scan.c)"]
        stmt["Statements\n(stmt.c)"]
        sym["Symbol Table\n(sym.c)"]
        tree["AST\n(tree.c)"]
        types["Types\n(types.c)"]
    end
    
    cg --> compiler
    decl --> compiler
    expr --> compiler
    gen --> compiler
    main --> compiler
    misc --> compiler
    scan --> compiler
    stmt --> compiler
    sym --> compiler
    tree --> compiler
    types --> compiler
```

Sources: [60_TripleTest/Makefile:16-67]()

## Compiler Driver

The compiler driver (`main.c`) manages the compilation pipeline, translating source files to executables through multiple stages.

```mermaid
flowchart TB
    cmdline["Command Line\nParser"]
    subgraph "Compilation Pipeline"
        direction LR
        compile["do_compile()\nC to Assembly"]
        assemble["do_assemble()\nAssembly to Object"]
        link["do_link()\nObject to Executable"]
    end
    
    cmdline --> |"source files"| compile
    compile --> |"assembly (.s)"| assemble
    assemble --> |"object (.o)"| link
    link --> |"executable"| final["Final Binary"]
    
    subgraph "Command Line Options"
        verbose["-v: Verbose output"]
        obj["-c: Generate objects only"]
        asm["-S: Generate assembly only"]
        ast["-T: Dump AST"]
        sym["-M: Dump symbol table"]
        out["-o: Specify output file"]
    end
    
    verbose --> cmdline
    obj --> cmdline
    asm --> cmdline
    ast --> cmdline
    sym --> cmdline
    out --> cmdline
```

The compiler driver supports several command-line options:
- `-v`: Verbose output showing compilation stages
- `-c`: Generate object files without linking
- `-S`: Generate assembly files without assembling or linking
- `-T`: Dump AST trees for debugging
- `-M`: Dump symbol tables for debugging
- `-o outfile`: Specify the output executable filename

Sources: [60_TripleTest/main.c:40-258]()

### Compilation Process

The compilation pipeline managed by the driver consists of three main stages:

1. **Compilation** (`do_compile`): Translates C source to assembly
   - Runs the C preprocessor on the input file
   - Performs lexical analysis, parsing, and code generation
   - Outputs assembly code (.s file)

2. **Assembly** (`do_assemble`): Converts assembly to object code
   - Invokes the system assembler (as or nasm)
   - Produces object files (.o files)

3. **Linking** (`do_link`): Combines object files into an executable
   - Invokes the system linker (cc)
   - Creates the final executable

Sources: [60_TripleTest/main.c:40-152]()

## Testing Framework

The ACWJ compiler includes a comprehensive testing framework to verify correct operation across different compiler variants and stages of self-compilation.

```mermaid
flowchart TB
    subgraph "Testing Framework"
        direction TB
        runtests["runtests\n(Standard Tests)"]
        runtests0["runtests0\n(Self-Compiler Tests)"]
        runtestsn["runtestsn\n(NASM Tests)"]
    end
    
    subgraph "Test Process"
        direction LR
        compile["Compile Test\nProgram"]
        execute["Execute\nProgram"]
        capture["Capture\nOutput"]
        compare["Compare with\nExpected Output"]
        report["Report\nResult"]
    end
    
    runtests --> compile
    runtests0 --> compile
    runtestsn --> compile
    
    compile --> execute
    execute --> capture
    capture --> compare
    compare --> report
    
    subgraph "Test Types"
        direction TB
        success["Success Tests\n(out.input*.c)"]
        failure["Error Tests\n(err.input*.c)"]
    end
    
    success --> runtests
    failure --> runtests
```

The testing framework consists of shell scripts that automate the testing process:

1. `runtests`: Tests the standard compiler (cwj)
2. `runtests0`: Tests the self-compiled compiler (cwj0)
3. `runtestsn`: Tests the NASM-based compiler (compn)

Sources: [60_TripleTest/tests/runtests0n:1-63](), [35_Preprocessor/tests/runtestsn:1-61]()

### Test Execution Process

The test scripts follow a systematic approach:

1. Build the compiler variant if it doesn't exist
2. For each test input file:
   - If an expected output file exists (`out.input*.c`):
     - Compile the test program
     - Execute it and capture output
     - Compare with expected output
     - Report success or failure
   - If an expected error file exists (`err.input*.c`):
     - Compile the test program and capture error messages
     - Compare with expected error output
     - Report success or failure

The test results are reported in an easy-to-read format, with detailed error information when tests fail.

Sources: [60_TripleTest/tests/runtests0n:10-62]()

## Self-Compilation (Triple Test)

A critical aspect of compiler validation is self-compilation, often called the "Triple Test" or "Bootstrapping."

```mermaid
flowchart LR
    subgraph "Triple Test Process"
        direction LR
        src["Source Code\n(*.c, *.h)"]
        cwj["Host Compiler\n(cwj)"]
        cwj0["First Generation\n(cwj0)"]
        cwj1["Second Generation\n(cwj1)"]
        cwj2["Third Generation\n(cwj2)"]
        compare["Compare Sizes\n(size cwj[012])"]
    end
    
    src --> |"compiled by"| cwj
    cwj --> |"produces"| cwj0
    src --> |"compiled by"| cwj0
    cwj0 --> |"produces"| cwj1
    src --> |"compiled by"| cwj1
    cwj1 --> |"produces"| cwj2
    cwj0 --> compare
    cwj1 --> compare
    cwj2 --> compare
```

The Triple Test verifies that the compiler can correctly compile itself by following these steps:

1. **First Generation**: Compile the compiler with the host system's compiler (`cwj0`)
2. **Second Generation**: Use the first-generation compiler to compile itself (`cwj1`)
3. **Third Generation**: Use the second-generation compiler to compile itself (`cwj2`)
4. **Verification**: Compare the sizes of all three compilers; they should be identical (or very close)

If the second and third generation compilers are identical, it indicates that the compiler has reached a fixed point, demonstrating correct behavior in self-compilation.

The Makefile includes targets for both standard Triple Test and NASM-based Triple Test:
- `triple`, `quad` for standard compiler
- `triplen`, `quadn` for NASM-based compiler

Sources: [60_TripleTest/Makefile:67-98]()

### Implementation Details

The self-compilation process is implemented in the Makefile with dependencies that ensure the correct build order:

```
cwj2: cwj1 $(SRCS) $(HSRCS)
	./cwj1 -o cwj2 $(SRCS)

cwj1: cwj0 $(SRCS) $(HSRCS)
	./cwj0 -o cwj1 $(SRCS)

cwj0: install $(SRCS) $(HSRCS)
	./cwj -o cwj0 $(SRCS)
```

The NASM-based equivalent follows a similar pattern.

Sources: [60_TripleTest/Makefile:74-98]()

## Conclusion

The ACWJ compiler's build system and testing framework provide a robust infrastructure for development, verification, and bootstrapping. The design supports multiple compiler variants, comprehensive testing, and thorough validation through self-compilation. This infrastructure has been essential in developing a working, self-hosting C compiler.

---


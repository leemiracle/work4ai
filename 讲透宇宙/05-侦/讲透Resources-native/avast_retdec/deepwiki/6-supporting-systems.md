<!-- source: DeepWiki mcp.deepwiki.com · repo avast/retdec · page 6 Supporting Systems · fetched 2026-11-16 -->

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/cpdetect/cptypes.h](include/retdec/cpdetect/cptypes.h)
- [include/retdec/cpdetect/settings.h](include/retdec/cpdetect/settings.h)
- [include/retdec/stacofin/stacofin.h](include/retdec/stacofin/stacofin.h)
- [src/ar-extractortool/ar_extractor.cpp](src/ar-extractortool/ar_extractor.cpp)
- [src/bin2llvmir/optimizations/decoder/decoder_init.cpp](src/bin2llvmir/optimizations/decoder/decoder_init.cpp)
- [src/bin2pat/bin2pat.cpp](src/bin2pat/bin2pat.cpp)
- [src/cpdetect/cptypes.cpp](src/cpdetect/cptypes.cpp)
- [src/pat2yara/pat2yara.cpp](src/pat2yara/pat2yara.cpp)
- [src/stacofin/CMakeLists.txt](src/stacofin/CMakeLists.txt)
- [src/stacofin/stacofin.cpp](src/stacofin/stacofin.cpp)
- [src/stacofintool/stacofin.cpp](src/stacofintool/stacofin.cpp)
- [src/unpackertool/unpacker.cpp](src/unpackertool/unpacker.cpp)
- [support/yara_patterns/tools/pe/x64/installers.yara](support/yara_patterns/tools/pe/x64/installers.yara)
- [support/yara_patterns/tools/pe/x86/installers.yara](support/yara_patterns/tools/pe/x86/installers.yara)
- [support/yara_patterns/tools/pe/x86/packers.yara](support/yara_patterns/tools/pe/x86/packers.yara)
- [tests/demangler/borland_context_tests.cpp](tests/demangler/borland_context_tests.cpp)
- [tests/demangler/borland_tests.cpp](tests/demangler/borland_tests.cpp)

</details>



RetDec relies on several supporting systems that enhance its core decompilation functionality. These systems handle tasks such as compiler identification, symbol demangling, and static code analysis. This page documents these critical supporting components that work alongside the main decompilation pipeline.

## Tool Detection System

The Tool Detection System identifies compilers, packers, installers, and other tools used to create or modify the executable being analyzed. This information helps RetDec optimize its decompilation process by applying specific handling for known tool peculiarities.

```mermaid
flowchart TD
    subgraph "Tool Detection System"
        InputBinary["Input Binary File"]
        CPDETECT["Compiler/Packer Detector\n(cpdetect)"]
        
        subgraph "Detection Methods"
            YARA["YARA Rule Matching"]
            Signature["Binary Signature Matching"]
            Heuristic["Heuristic Detection"]
        end
        
        subgraph "Result Categories"
            Compiler["Compiler Detection"]
            Packer["Packer Detection"]
            Installer["Installer Detection"]
            Language["Language Detection"]
        end
        
        InputBinary --> CPDETECT
        CPDETECT --> YARA
        CPDETECT --> Signature
        CPDETECT --> Heuristic
        
        YARA --> Compiler
        YARA --> Packer
        YARA --> Installer
        
        Signature --> Compiler
        Signature --> Packer
        
        Heuristic --> Compiler
        Heuristic --> Language
    end
```

Sources: [src/cpdetect/cptypes.cpp:101-118](), [include/retdec/cpdetect/cptypes.h:96-104](), [src/unpackertool/unpacker.cpp:42-85]()

### YARA Pattern Database

The system uses YARA patterns organized in a hierarchical structure to identify different tools. These patterns match specific byte sequences or strings that are characteristic of particular compilers, packers, or installers.

```mermaid
flowchart LR
    subgraph "YARA Pattern Database"
        toolsDir["tools/"]
        
        subgraph "Architecture & Format"
            pe["pe/"]
            elf["elf/"]
            macho["macho/"]
        end
        
        subgraph "Architecture Variants"
            x86["x86/"]
            x64["x64/"]
            arm["arm/"]
            mips["mips/"]
        end
        
        subgraph "Tool Categories"
            compilers["compilers.yara"]
            packers["packers.yara"]
            installers["installers.yara"]
        end
        
        toolsDir --> pe & elf & macho
        pe --> x86 & x64
        x86 --> compilers & packers & installers
        x64 --> compilers & packers & installers
    end
```

Sources: [support/yara_patterns/tools/pe/x86/installers.yara](), [support/yara_patterns/tools/pe/x86/packers.yara](), [include/retdec/cpdetect/settings.h:24-32]()

### Detection Process

The detection process analyzes file characteristics to determine what tools were used in creating the binary. It employs different detection methods with varying levels of confidence.

```mermaid
flowchart TD
    subgraph "Detection Process"
        InputFile["Input File"]
        DetectParams["Detection Parameters\n(SearchType, internal/external)"]
        FileParser["File Format Parser"]
        CompilerDetector["CompilerDetector"]
        
        subgraph "Detection Methods"
            SignatureDB["Signature Database"]
            YaraRules["YARA Rules"]
            HeaderAnalysis["Header Analysis"]
            StringSearch["String Search"]
            ImportAnalysis["Import Analysis"]
        end
        
        subgraph "Result Processing"
            ToolInfo["Tool Information"]
            DetectedTools["Detected Tools"]
            DetectedLanguages["Detected Languages"]
            PackingInfo["Packing Information"]
        end
        
        InputFile --> DetectParams
        InputFile --> FileParser
        FileParser --> CompilerDetector
        DetectParams --> CompilerDetector
        
        CompilerDetector --> SignatureDB
        CompilerDetector --> YaraRules
        CompilerDetector --> HeaderAnalysis
        CompilerDetector --> StringSearch
        CompilerDetector --> ImportAnalysis
        
        SignatureDB & YaraRules & HeaderAnalysis & StringSearch & ImportAnalysis --> ToolInfo
        
        ToolInfo --> DetectedTools
        ToolInfo --> DetectedLanguages
        ToolInfo --> PackingInfo
    end
```

Sources: [src/unpackertool/unpacker.cpp:42-85](), [src/cpdetect/cptypes.cpp:32-266](), [include/retdec/cpdetect/cptypes.h:59-79]()

## Demangler System

The Demangler System reverts compiler-specific name mangling back to the original symbol names. This is especially important for C++ programs where function names include encoding for namespaces, parameters, and more.

```mermaid
flowchart LR
    subgraph "Demangler System"
        MangledName["Mangled Symbol Name"]
        
        subgraph "Demangler Types"
            BorlandDemangler["BorlandDemangler"]
            ItaniumDemangler["ItaniumDemangler (GCC/Clang)"]
            MicrosoftDemangler["MicrosoftDemangler"]
            LlvmDemangler["LlvmDemangler"]
        end
        
        subgraph "Parsing Components"
            NameParser["Name Parser"]
            TypeParser["Type Parser"]
            ParameterParser["Parameter Parser"]
            SpecializationParser["Template Specialization Parser"]
        end
        
        subgraph "Result"
            DemangledName["Demangled Symbol Name"]
        end
        
        MangledName --> BorlandDemangler & ItaniumDemangler & MicrosoftDemangler & LlvmDemangler
        
        BorlandDemangler --> NameParser
        BorlandDemangler --> TypeParser
        BorlandDemangler --> ParameterParser
        BorlandDemangler --> SpecializationParser
        
        NameParser & TypeParser & ParameterParser & SpecializationParser --> DemangledName
    end
```

Sources: [tests/demangler/borland_tests.cpp:30-321](), [tests/demangler/borland_context_tests.cpp:30-153]()

### Borland Demangler Implementation

RetDec includes a specialized demangler for Borland-style mangled names. The Borland compiler uses its own name mangling scheme that differs from those used by GCC/Clang (Itanium ABI) or Microsoft Visual C++.

```mermaid
flowchart TD
    subgraph "Borland Demangler"
        MangledInput["Mangled Input\n(e.g., @myFunc_int_$qi)"]
        
        subgraph "Context & Parsing Infrastructure"
            Context["Context"]
            BorlandASTParser["BorlandASTParser"]
        end
        
        subgraph "AST Nodes"
            BuiltInTypeNode["BuiltInTypeNode"]
            CharTypeNode["CharTypeNode"]
            FloatTypeNode["FloatTypeNode"]
            IntegralTypeNode["IntegralTypeNode"]
            PointerTypeNode["PointerTypeNode"]
            ReferenceTypeNode["ReferenceTypeNode"]
            NameNode["NameNode"]
            NestedNameNode["NestedNameNode"]
            FunctionTypeNode["FunctionTypeNode"]
        end
        
        subgraph "Qualifiers"
            ConstQualifier["Const Qualifier"]
            VolatileQualifier["Volatile Qualifier"]
        end
        
        MangledInput --> BorlandASTParser
        BorlandASTParser --> Context
        
        Context --> BuiltInTypeNode & CharTypeNode & FloatTypeNode & IntegralTypeNode & PointerTypeNode & ReferenceTypeNode & NameNode & NestedNameNode & FunctionTypeNode
        
        ConstQualifier --> PointerTypeNode
        VolatileQualifier --> PointerTypeNode
        
        BuiltInTypeNode & CharTypeNode & FloatTypeNode & IntegralTypeNode & PointerTypeNode & ReferenceTypeNode & NameNode & NestedNameNode & FunctionTypeNode --> DemangledOutput["Demangled Output\n(e.g., myFunc_int_(int))"]
    end
```

Sources: [tests/demangler/borland_tests.cpp:30-321](), [tests/demangler/borland_context_tests.cpp:30-153]()

## Static Code Finder (stacofin)

The Static Code Finder identifies statically linked code in binaries. It's particularly useful for recognizing standard library functions or third-party components embedded in the analyzed binary.

```mermaid
flowchart TD
    subgraph "Static Code Finder"
        InputImage["Input Binary Image"]
        Config["Configuration"]
        
        subgraph "Pattern Matching"
            YaraDetector["YARA Detector"]
            SignaturePaths["Signature Paths"]
            YaraRules["YARA Rules"]
        end
        
        subgraph "Detection Process"
            ScanImage["Scan Image"]
            ExtractDetections["Extract Detections"]
            SolveReferences["Solve References"]
            ConfirmFunctions["Confirm Functions"]
        end
        
        subgraph "Results"
            DetectedFunctions["Detected Functions"]
            CoveredCode["Covered Code"]
            ConfirmedDetections["Confirmed Detections"]
        end
        
        InputImage --> ScanImage
        Config --> SignaturePaths
        SignaturePaths --> YaraRules
        YaraRules --> YaraDetector
        YaraDetector --> ScanImage
        
        ScanImage --> ExtractDetections
        ExtractDetections --> SolveReferences
        SolveReferences --> ConfirmFunctions
        
        ConfirmFunctions --> DetectedFunctions
        ConfirmFunctions --> CoveredCode
        ConfirmFunctions --> ConfirmedDetections
    end
```

Sources: [include/retdec/stacofin/stacofin.h:112-145](), [src/stacofin/stacofin.cpp:669-677]()

### Signature Selection Process

The system intelligently selects relevant signatures based on the binary's characteristics, such as architecture, format, and detected toolchain.

```mermaid
flowchart LR
    subgraph "Signature Selection Process"
        InputConfig["Input Config"]
        InputImage["Input Image"]
        
        subgraph "Binary Characteristics"
            ArchType["Architecture Type\n(x86, ARM, MIPS, etc.)"]
            BitSize["Bit Size\n(32, 64)"]
            Format["Format\n(ELF, PE, MACHO)"]
            Compiler["Compiler\n(MSVC, GCC, etc.)"]
            CompilerVer["Compiler Version"]
        end
        
        subgraph "Signature Sets"
            UserSigs["User Signatures"]
            StandardSigs["Standard Signatures"]
            ArchSpecific["Architecture-Specific Signatures"]
            CompilerSpecific["Compiler-Specific Signatures"]
            FormatSpecific["Format-Specific Signatures"]
        end
        
        InputConfig --> ArchType & BitSize & Format & Compiler & CompilerVer
        InputImage --> ArchType & BitSize & Format
        
        ArchType & BitSize --> ArchSpecific
        Compiler & CompilerVer --> CompilerSpecific
        Format --> FormatSpecific
        
        UserSigs & StandardSigs & ArchSpecific & CompilerSpecific & FormatSpecific --> SelectedSignatures["Selected Signatures"]
    end
```

Sources: [src/stacofin/stacofin.cpp:102-436]()

### Detection and Reference Resolution

The Static Code Finder not only identifies functions but also resolves references between them, creating a map of function relationships.

```mermaid
flowchart TD
    subgraph "Detection and Reference Resolution"
        DetectedFunc["Detected Function"]
        
        subgraph "Function Properties"
            FuncAddress["Function Address"]
            FuncNames["Function Names"]
            FuncSize["Function Size"]
            References["References"]
        end
        
        subgraph "Reference Properties"
            RefOffset["Reference Offset"]
            RefName["Reference Name"]
            RefAddress["Reference Address"]
            RefTarget["Reference Target Address"]
            RefTargetFunc["Reference Target Function"]
        end
        
        subgraph "Reference Verification"
            CheckRef["Check Reference"]
            GetAddressFromRef["Get Address From Reference"]
            Disassembler["Disassembler"]
        end
        
        DetectedFunc --> FuncAddress & FuncNames & FuncSize & References
        References --> RefOffset & RefName & RefAddress & RefTarget & RefTargetFunc
        
        RefOffset & RefAddress --> CheckRef
        CheckRef --> GetAddressFromRef
        GetAddressFromRef --> Disassembler
        Disassembler --> RefVerified["Reference Verified"]
        
        RefVerified -- "True" --> RefOk["Reference OK"]
        RefVerified -- "False" --> RefNotOk["Reference Not OK"]
    end
```

Sources: [src/stacofin/stacofin.cpp:511-590](), [include/retdec/stacofin/stacofin.h:37-56]()

## Binary Pattern Generator (bin2pat)

The bin2pat tool is a utility for generating YARA patterns from binaries. These patterns can then be used by the static code finder to identify similar code in other binaries.

```mermaid
flowchart LR
    subgraph "Binary Pattern Generator"
        InputBinaries["Input Binary Files"]
        PatternExtractor["Pattern Extractor"]
        YaraFileBuilder["YARA File Builder"]
        OutputRules["Output YARA Rules"]
        
        subgraph "Generation Process"
            ExtractPatterns["Extract Patterns"]
            BuildRules["Build Rules"]
            ValidateRules["Validate Rules"]
        end
        
        InputBinaries --> PatternExtractor
        PatternExtractor --> ExtractPatterns
        ExtractPatterns --> BuildRules
        BuildRules --> YaraFileBuilder
        YaraFileBuilder --> ValidateRules
        ValidateRules --> OutputRules
    end
```

Sources: [src/bin2pat/bin2pat.cpp:64-166]()

## Archive Extractor

The Archive Extractor is a utility for handling archive files (.a, .lib) that may contain multiple object files. It can list, extract, and check archive contents.

```mermaid
flowchart TD
    subgraph "Archive Extractor"
        InputArchive["Input Archive File"]
        
        subgraph "Operations"
            ListObjects["List Objects"]
            ExtractAll["Extract All Objects"]
            ExtractByName["Extract Object by Name"]
            ExtractByIndex["Extract Object by Index"]
            CheckArchiveType["Check Archive Type"]
        end
        
        subgraph "Archive Types"
            NormalArchive["Normal Archive"]
            ThinArchive["Thin Archive"]
        end
        
        InputArchive --> ArchiveWrapper["Archive Wrapper"]
        ArchiveWrapper --> ListObjects & ExtractAll & ExtractByName & ExtractByIndex & CheckArchiveType
        
        CheckArchiveType --> NormalArchive & ThinArchive
        
        ListObjects & ExtractAll & ExtractByName & ExtractByIndex --> OutputResult["Output Result"]
    end
```

Sources: [src/ar-extractortool/ar_extractor.cpp:27-36]()

## Integration with Main Decompilation Pipeline

The supporting systems integrate with the main decompilation pipeline to enhance the quality and accuracy of the decompilation process.

```mermaid
flowchart TD
    subgraph "Integration with Decompilation Pipeline"
        InputBinary["Input Binary File"]
        
        subgraph "File Analysis"
            FileFormat["File Format Analysis"]
            ToolDetection["Tool Detection\n(cpdetect)"]
            Unpacking["Unpacking\n(if packed)"]
        end
        
        subgraph "Static Analysis"
            StaticCodeFinder["Static Code Finder\n(stacofin)"]
            SignatureMatching["Signature Matching"]
            FunctionDetection["Function Detection"]
        end
        
        subgraph "Decompilation"
            Disassembly["Disassembly"]
            LLVMIR["LLVM IR Generation"]
            IROptimization["IR Optimization"]
            Demangling["Demangling\n(symbol names)"]
            HLLGeneration["High-Level Code Generation"]
        end
        
        InputBinary --> FileFormat
        FileFormat --> ToolDetection
        ToolDetection --> Unpacking
        Unpacking --> StaticCodeFinder
        
        StaticCodeFinder --> SignatureMatching
        SignatureMatching --> FunctionDetection
        FunctionDetection --> Disassembly
        
        Disassembly --> LLVMIR
        LLVMIR --> IROptimization
        IROptimization --> Demangling
        Demangling --> HLLGeneration
        
        HLLGeneration --> OutputCode["Output Code"]
    end
```

Sources: [src/bin2llvmir/optimizations/decoder/decoder_init.cpp:25-87](), [src/stacofin/stacofin.cpp:441-458]()

## Conclusion

The supporting systems in RetDec provide crucial functionality for analyzing, understanding, and accurately decompiling binary files. They work together to:

1. Identify tools used to create the binary
2. Detect statically linked code
3. Demangle compiler-specific symbol names
4. Generate patterns for code recognition
5. Process archive files

These components enhance RetDec's ability to produce high-quality decompilation results by providing context about the binary's creation and structure.

---


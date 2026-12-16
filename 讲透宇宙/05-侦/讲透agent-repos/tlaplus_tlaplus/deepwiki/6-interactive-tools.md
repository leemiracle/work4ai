<!-- source: DeepWiki mcp.deepwiki.com · repo tlaplus/tlaplus · page 6 Interactive Tools · fetched 2026-11-19 -->

# Interactive Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java](tlatools/org.lamport.tlatools/src/pcal/PcalParams.java)
- [tlatools/org.lamport.tlatools/src/pcal/Translator.java](tlatools/org.lamport.tlatools/src/pcal/Translator.java)
- [tlatools/org.lamport.tlatools/src/pcal/ValidationCallBack.java](tlatools/org.lamport.tlatools/src/pcal/ValidationCallBack.java)
- [tlatools/org.lamport.tlatools/src/pcal/Validator.java](tlatools/org.lamport.tlatools/src/pcal/Validator.java)
- [tlatools/org.lamport.tlatools/src/pcal/trans.java](tlatools/org.lamport.tlatools/src/pcal/trans.java)
- [tlatools/org.lamport.tlatools/src/tlc2/REPL.java](tlatools/org.lamport.tlatools/src/tlc2/REPL.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/FPSetFactory.java](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/FPSetFactory.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/LongArray.java](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/LongArray.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/OpenAddressing.ConcurrentFlusher.tla](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/OpenAddressing.ConcurrentFlusher.tla)
- [tlatools/org.lamport.tlatools/src/util/TLCRuntime.java](tlatools/org.lamport.tlatools/src/util/TLCRuntime.java)
- [tlatools/org.lamport.tlatools/test/pcal/DivergenceTest.java](tlatools/org.lamport.tlatools/test/pcal/DivergenceTest.java)
- [tlatools/org.lamport.tlatools/test/pcal/PcalParamsTest.java](tlatools/org.lamport.tlatools/test/pcal/PcalParamsTest.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4803_Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4803_Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4804_Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4804_Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4805_Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4805_Test.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/FPSetFactoryTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/FPSetFactoryTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/LongArrayTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/LongArrayTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapDiskFPSetTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapDiskFPSetTest.java)
- [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/eclipse/jface/dialogs/ForkedProgressMonitorDialog.java](toolbox/org.lamport.tla.toolbox.editor.basic/src/org/eclipse/jface/dialogs/ForkedProgressMonitorDialog.java)
- [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/PCalTranslator.java](toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/PCalTranslator.java)
- [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/ValidationProgressMonitorDialog.java](toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/ValidationProgressMonitorDialog.java)

</details>



This document describes the interactive tools in the TLA+ Tools repository, focusing on the REPL (Read-Eval-Print Loop) for evaluating TLA+ expressions and the PlusCal translator. For information about running TLC model checking via the command line, see [TLC: The TLA+ Model Checker](#2). For information about the Toolbox IDE's interactive features, see [TLA+ Toolbox](#4).

## Overview

The TLA+ Tools provide a command-line REPL that allows users to evaluate constant-level TLA+ expressions interactively without creating full specifications. Additionally, the repository contains the PlusCal-to-TLA+ translator, which converts algorithmic PlusCal code into TLA+ specifications.

**Key capabilities:**
- **TLC REPL**: Interactive evaluation of TLA+ expressions with persistent history and standard module support via `tlc2.REPL` [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:47-47]().
- **PlusCal Translator**: Source-to-source translation of PlusCal algorithms embedded in TLA+ files, managed by the `pcal.trans` entry point [tlatools/org.lamport.tlatools/src/pcal/trans.java:30-30]().

Sources: [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:1-80](), [tlatools/org.lamport.tlatools/src/pcal/trans.java:1-115]()

## TLC REPL

The TLC REPL provides a command-line interface for evaluating TLA+ expressions. It dynamically generates a temporary specification to leverage the existing TLC evaluation engine.

### Architecture

The REPL system consists of several components that work together to provide an interactive TLA+ evaluation environment:

Title: TLA+ REPL Expression Evaluation Flow
```mermaid
graph TB
    subgraph "User Interface"
        CLI["Command Line<br/>java -jar tla2tools.jar REPL"]
        Terminal["JLine Terminal<br/>TerminalBuilder"]
        LineReader["LineReader<br/>History + Parsing"]
    end
    
    subgraph "REPL Core"
        REPLMain["REPL.main()<br/>Entry Point"]
        ProcessInput["REPL.processInput()<br/>Expression Handler"]
        TempMgr["Temp Directory<br/>replTempDir"]
    end
    
    subgraph "Spec Generation"
        TempSpec["tlarepl.tla<br/>Generated Spec"]
        TempCfg["tlarepl.cfg<br/>Dummy Config"]
        ModuleExt["Module Extensions<br/>Reals,Sequences,Bags,..."]
    end
    
    subgraph "Evaluation Engine"
        Resolver["SimpleFilenameToStream<br/>Path Resolver"]
        FastTool["tlc2.tool.impl.FastTool<br/>Spec Processor"]
        ModuleNode["tla2sany.semantic.ModuleNode<br/>Root Module"]
        Evaluator["Tool.eval()<br/>Expression Evaluation"]
    end
    
    subgraph "Output"
        TLCOutput["tlc2.module.TLC.OUTPUT<br/>Print Redirection"]
        Writer["PrintWriter<br/>System.out"]
        Result["tlc2.value.impl.Value<br/>Result String"]
    end
    
    CLI --> REPLMain
    REPLMain --> Terminal
    Terminal --> LineReader
    LineReader --> ProcessInput
    
    ProcessInput --> TempMgr
    TempMgr --> TempSpec
    TempMgr --> TempCfg
    ProcessInput --> ModuleExt
    
    TempSpec --> Resolver
    Resolver --> FastTool
    FastTool --> ModuleNode
    ModuleNode --> Evaluator
    
    Evaluator --> TLCOutput
    TLCOutput --> Writer
    Evaluator --> Result
    Result --> LineReader
```

Sources: [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:80-152](), [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:19-26]()

### REPL Class Structure

The `REPL` class provides the core implementation of the interactive shell:

| Field | Type | Purpose |
|-------|------|---------|
| `HISTORY_PATH` | String | `~/.tlaplus/history.repl` - persistent history file [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:49]() |
| `specFile` | File | Optional spec file to extend in REPL context [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:52]() |
| `TEMP_DIR_PREFIX` | String | `"tlarepl"` - prefix for temporary directories [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:55]() |
| `REPL_SPEC_NAME` | String | `"tlarepl"` - name of generated spec [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:58]() |
| `replWriter` | Writer | PrintWriter to System.out [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:62]() |
| `replTempDir` | Path | Temporary directory for auxiliary files [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:65]() |

For details, see [TLC REPL](#6.1).

Sources: [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:47-73]()

## PlusCal Translator

PlusCal is a language for writing algorithms that is translated into TLA+ for model checking. The translator is a source-to-source compiler that parses PlusCal code embedded in a TLA+ file's comments and generates the corresponding TLA+ definitions.

### Translation and Validation Pipeline

The translation process involves several stages, from parsing the PlusCal algorithm to generating the TLA+ mapping, while the `Validator` ensures that the translation is in sync with the source.

Title: PlusCal Translation Pipeline
```mermaid
graph TD
    subgraph "Natural Language & Input"
        InputFile["TLA+ File (.tla)<br/>Contains PlusCal Algorithm"]
        CLI_Args["String[] args<br/>Command Line Options"]
    end

    subgraph "Code Entity Space: pcal.trans"
        TransMain["pcal.trans.main()<br/>Entry Point"]
        Params["pcal.PcalParams<br/>Configuration Flags"]
        TransImpl["pcal.trans.performTranslation()<br/>Core Logic"]
    end

    subgraph "Code Entity Space: pcal.Validator"
        Validator["pcal.Validator.validate()<br/>Checksum Comparison"]
        CRC["java.util.zip.CRC32<br/>Divergence Detection"]
    end

    subgraph "Output Generation"
        TLAMapping["TLA+ Definitions<br/>VARIABLES, Init, Next"]
        TranslationBlock["\* BEGIN TRANSLATION<br/>(chksum markers)<br/>\* END TRANSLATION"]
    end

    InputFile --> TransMain
    CLI_Args --> TransMain
    TransMain --> Params
    TransMain --> Validator
    Validator --> CRC
    TransMain --> TransImpl
    TransImpl --> TLAMapping
    TLAMapping --> TranslationBlock
    TranslationBlock --> InputFile
```

The translator detects PlusCal code between specific delimiters, processes it according to the specified algorithm (C-syntax or P-syntax), and inserts the resulting TLA+ between `\* BEGIN TRANSLATION` and `\* END TRANSLATION` markers [tlatools/org.lamport.tlatools/src/pcal/Validator.java:59-63](). The `pcal.Validator` class checks for `PCAL_DIVERGENCE_EXISTS` or `TLA_DIVERGENCE_EXISTS` by comparing current hashes against those stored in the translation block [tlatools/org.lamport.tlatools/src/pcal/Validator.java:31-49]().

For details, see [PlusCal Translator](#6.2).

Sources: [tlatools/org.lamport.tlatools/src/pcal/trans.java:1-115](), [tlatools/org.lamport.tlatools/src/pcal/Validator.java:29-63](), [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java:16-64]()

## Execution Statistics

Both interactive and batch tools use the `ExecutionStatisticsCollector` to report usage metrics. This collection is designed to be minimally invasive and runs asynchronously to avoid blocking tool execution.

The collector respects user privacy settings defined in `~/.tlaplus/esc.txt` and can be configured to wait for completion via the system property `util.ExecutionStatisticsCollector.waitForCompletion`.

Sources: [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:37-37](), [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:40-40]()

---


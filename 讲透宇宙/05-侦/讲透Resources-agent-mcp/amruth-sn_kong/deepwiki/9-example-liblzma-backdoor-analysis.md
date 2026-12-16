<!-- source: DeepWiki mcp.deepwiki.com · repo amruth-sn/kong · page 9 Example: liblzma Backdoor Analysis · fetched 2026-11-16 -->

# Example: liblzma Backdoor Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARKS.md](BENCHMARKS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [kong_output_liblzma/liblzma_analysis.json](kong_output_liblzma/liblzma_analysis.json)
- [kong_output_liblzma/liblzma_decompiled.c](kong_output_liblzma/liblzma_decompiled.c)

</details>



This page demonstrates Kong's capabilities through a complete analysis of the infamous liblzma backdoor (CVE-2024-3094), a sophisticated supply chain attack discovered in the XZ Utils compression library in March 2024. This real-world example illustrates how Kong handles obfuscated, malicious binaries with complex control flow and anti-analysis techniques.

The analysis results referenced in this document are based on the backdoored `liblzma.so.5.4.1` from XZ Utils 5.6.1. For general information about Kong's analysis pipeline, see [Five-Phase Pipeline](#3.2).

## Overview of the liblzma Backdoor

In March 2024, the discovery of a malicious maintainer embedding a backdoor into XZ Utils revealed one of the most sophisticated supply chain attacks in history. The backdoored `liblzma.so.5.4.1` hijacked OpenSSH's RSA signature verification to execute arbitrary commands. The malicious functions were hand-written to blend in with legitimate compression code, featuring no symbols, no obvious strings, and no exports. [BENCHMARKS.md:3-7]()

**Binary Characteristics**

| Property | Value |
|----------|-------|
| Architecture | x86-64 |
| SHA-256 | 9acd9fe4c12438db133a512eda0aaf6534daa18a8db6b002b214f48b73fb16ee |
| Format | ELF 64-bit LSB shared object, stripped |
| Functions | 558 enumerated (396 queued) |
| Analysis Time | 15 minutes |
| Analysis Cost | $6.63 (using Claude Opus) |

Sources: [BENCHMARKS.md:9-56](), [kong_output_liblzma/liblzma_analysis.json:1-3]()

## Analysis Workflow

Kong's analysis of the liblzma backdoor followed the standard five-phase pipeline orchestrated by the Supervisor. [README.md:72-114]()

```mermaid
graph TB
    Binary["liblzma.so.5.4.1<br/>Stripped Binary<br/>558 functions"]
    
    subgraph "Phase 1: Triage"
        Enumerate["Function Enumeration<br/>558 functions discovered"]
        CallGraph["Call Graph Construction<br/>Build dependency order"]
        Signatures["Signature Matching<br/>Identify stdlib/crypto<br/>Skip known code"]
    end
    
    subgraph "Phase 2: Analysis"
        Queue["Work Queue (BFS)<br/>Bottom-up processing<br/>396 functions to analyze"]
        ContextBuild["Context Building<br/>Decompilation + callees<br/>+ strings + xrefs"]
        ObfDetect["Obfuscation Detection<br/>Flagged potential CFF"]
        LLMAnalysis["LLM Analysis<br/>Name + type recovery"]
        Writeback["Ghidra Writeback<br/>Update symbols immediately"]
    end
    
    subgraph "Phase 3-4: Cleanup & Synthesis"
        UnifyStructs["Struct Unification<br/>Synthesize definitions"]
        NameRefine["Name Refinement<br/>Cross-function consistency"]
    end
    
    subgraph "Phase 5: Export"
        GenJSON["analysis.json<br/>Function metadata"]
        GenSource["decompiled.c<br/>Annotated source"]
    end
    
    Binary --> Enumerate
    Enumerate --> CallGraph
    CallGraph --> Signatures
    
    Signatures --> Queue
    Queue --> ContextBuild
    ContextBuild --> ObfDetect
    ObfDetect --> LLMAnalysis
    LLMAnalysis --> Writeback
    Writeback --> UnifyStructs
    
    UnifyStructs --> NameRefine
    NameRefine --> GenJSON
    GenJSON --> GenSource
```

Sources: [README.md:72-114](), [BENCHMARKS.md:9-16]()

## Backdoor Kill Chain Reconstruction

Kong independently identified the core backdoor functions and reconstructed the attack chain with no prior knowledge of the CVE. [BENCHMARKS.md:18-21]()

### Key Malicious Functions Recovered

| Recovered Function Name | Confidence | Role in Attack |
|-------------------------|------------|----------------|
| `init_rsa_public_decrypt` | 95% | Parses ELF dynamic symbols to locate `RSA_public_decrypt` |
| `function_hook_replace` | 90% | Overwrites GOT entry, handles memory protection swaps |
| `rsa_public_decrypt_wrapper` | 95% | The Hook: Intercepts RSA verification, checks for magic value |
| `initialize_cipher_context` | 92% | Sets up ChaCha20 state (256-bit key, 96-bit nonce) |
| `chacha20_encrypt` | 95% | Decrypts shellcode embedded in RSA signature data |

Sources: [BENCHMARKS.md:22-29]()

### Analysis of `rsa_public_decrypt_wrapper`
Kong's reasoning for the hook function was remarkably precise:
> *"XZ backdoor: intercepts RSA_public_decrypt. When running as root and magic matches, decrypts and executes shellcode via ChaCha20."* [BENCHMARKS.md:30-32]()

## Legitimate Code Recovery

Beyond the implant, Kong correctly recovered the breadth of `liblzma` functionality, which served as the "camouflage" for the backdoor. [BENCHMARKS.md:36-38]()

*   **Compression Engines**: LZMA/LZMA2 encoders/decoders, match finders, and range coders.
*   **Integrity Checks**: CRC32/CRC64 (including CLMUL-accelerated versions) and SHA-256.
*   **Filters**: Branch-Call-Jump (BCJ) filters for x86, ARM64, and RISC-V.
*   **False Positive Handling**: Five functions were flagged for potential control-flow flattening but correctly identified as legitimate state resumption machines inherent to the streaming API. [BENCHMARKS.md:40-41]()

## Analysis Statistics

Kong analyzed the binary with high efficiency, demonstrating the power of the bottom-up, context-aware approach. [BENCHMARKS.md:9-16]()

| Metric | Value |
|--------|-------|
| Total Functions Queued | 396 |
| Functions Successfully Analyzed | 355 |
| High Confidence (>=80%) | 308 (87%) |
| Medium Confidence (60-79%) | 33 (9%) |
| Low Confidence (<60%) | 14 (4%) |
| Total Cost | $6.63 |
| Duration | 15 minutes |

Sources: [BENCHMARKS.md:9-16]()

## Reproducing the Analysis

To reproduce these results, use the backdoored `liblzma.so.5.4.1` (SHA-256: `9acd9fe4...`). [BENCHMARKS.md:48-56]()

```bash
# Verify the hash of the suspicious binary
shasum -a 256 liblzma.so.5.4.1

# Run the Kong analysis pipeline
kong analyze ./liblzma.so.5.4.1 --headless --output ./kong_output_liblzma
```

### Output Artifacts
The analysis produces two primary files:
1.  `analysis.json`: Structured results containing function metadata and roles. [kong_output_liblzma/liblzma_analysis.json:1-3]()
2.  `decompiled.c`: A 25,972-line annotated decompilation where malicious functions are named and documented. [kong_output_liblzma/liblzma_decompiled.c:1]()

Sources: [BENCHMARKS.md:60-69]()

---


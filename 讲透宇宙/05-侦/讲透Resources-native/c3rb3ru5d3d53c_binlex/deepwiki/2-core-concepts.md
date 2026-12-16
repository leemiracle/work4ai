<!-- source: DeepWiki mcp.deepwiki.com · repo c3rb3ru5d3d53c/binlex · page 2 Core Concepts · fetched 2026-11-16 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/logo.svg](assets/logo.svg)
- [crates/binlex_tools/binlex-web/src/assets/logo.svg](crates/binlex_tools/binlex-web/src/assets/logo.svg)
- [src/controlflow/block.rs](src/controlflow/block.rs)
- [src/controlflow/function.rs](src/controlflow/function.rs)
- [src/controlflow/graph.rs](src/controlflow/graph.rs)
- [src/controlflow/instruction.rs](src/controlflow/instruction.rs)
- [src/controlflow/mod.rs](src/controlflow/mod.rs)
- [src/genetics/allelepair.rs](src/genetics/allelepair.rs)
- [src/genetics/chromosome.rs](src/genetics/chromosome.rs)
- [src/genetics/gene.rs](src/genetics/gene.rs)

</details>



This page explains the fundamental concepts behind Binlex's genetic approach to binary code analysis. It covers how binary code structures are represented as genetic traits, how these traits are organized hierarchically, and how control flow is modeled for similarity workflows.

## Genetic Hierarchy

Binlex represents binary code using a biological genomics metaphor, organizing code structures into a hierarchical system. This representation enables systematic pattern-level comparison and signature generation across large sample sets [README.md:27-27]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        B3["Function [src/controlflow/function.rs]"]
        B2["Block [src/controlflow/block.rs]"]
        B1["Instruction [src/controlflow/instruction.rs]"]
    end
    
    subgraph "Genetic Space"
        G1["Genome (Trait)"]
        G2["Chromosome [src/genetics/chromosome.rs]"]
        G3["AllelePair [src/genetics/allelepair.rs]"]
        G4["Gene [src/genetics/gene.rs]"]
    end

    B3 --> G1
    B2 --> G1
    B1 --> G1
    G1 --> G2
    G2 --> G3
    G3 --> G4
```

Sources:
- [README.md:27-27]()
- [src/controlflow/mod.rs:30-36]()
- [src/genetics/chromosome.rs:69-74]()

### Genes and Allele Pairs

The smallest unit in Binlex's genetic system is the `Gene`, representing a single nibble (4 bits) of binary data. A `Gene` can either be a concrete value or a wildcard [src/genetics/gene.rs:28-38](). Two genes form an `AllelePair`, which represents a full byte of code or data [src/genetics/allelepair.rs:29-34]().

```mermaid
classDiagram
    class Gene {
        +GeneKind kind
        +Option~u8~ value
        +usize number_of_mutations
        +is_wildcard() bool
        +is_value() bool
        +from_char(c: char)
        +to_char() String
    }
    
    class AllelePair {
        +Gene high
        +Gene low
        +usize number_mutations
        +mutate(high: Gene, low: Gene)
        +to_string() String
    }

    AllelePair "1" *-- "2" Gene : high/low nibbles
```

Sources:
- [src/genetics/gene.rs:28-38]()
- [src/genetics/allelepair.rs:29-34]()

### Chromosomes

A `Chromosome` represents a sequence of code (instructions, blocks, or functions). It encapsulates the raw bytes, a wildcard mask, and various analytical traits like entropy and similarity hashes [src/genetics/chromosome.rs:38-65]().

For details, see [Genetic Representation](#2.1).

## Control Flow Model

Binlex constructs a graph-based representation of binary code to facilitate trait extraction. The `Graph` struct manages the relationship between `Instruction`, `Block`, and `Function` entities [src/controlflow/graph.rs:25-30]().

### Hierarchy and Scoring
1.  **Instruction**: The atomic unit, including mnemonic and operand details [src/controlflow/instruction.rs:101-110]().
2.  **Block**: A basic block of instructions, containing successor and predecessor references [src/controlflow/block.rs:54-86]().
3.  **Function**: A collection of blocks. Binlex identifies whether functions are contiguous or non-contiguous in the binary [src/controlflow/function.rs:53-106]().

Binlex utilizes a **Markov-derived importance scoring system** to weight the significance of specific blocks within a function's control flow [src/controlflow/function.rs:102-104]().

For details, see [Control Flow Analysis](#2.2).

## Instruction Semantics

To bridge the gap between raw disassembly and high-level analysis, Binlex includes a semantic IR layer. This layer models the effects of instructions on the CPU state, including registers and memory [src/controlflow/instruction.rs:131-159]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        D["Disassembly (e.g., 'mov eax, 1')"]
    end

    subgraph "Code Entity Space"
        S["Semantic [src/semantics/mod.rs]"]
        E["SemanticEffect [src/semantics/mod.rs]"]
        T["SemanticTerminator [src/semantics/mod.rs]"]
    end

    D --> S
    S --> E
    S --> T
```

The system tracks `SemanticStatus` (Complete or Partial) to indicate the fidelity of the lifted instruction [src/controlflow/instruction.rs:44-47]().

For details, see [Instruction Semantics](#2.3).

## Similarity and Trait Extraction Pipeline

The primary workflow of Binlex involves extracting traits into a JSON format that includes multiple hashing algorithms for similarity comparison:

| Trait Type | Implementation | Purpose |
| :--- | :--- | :--- |
| **Fuzzy Hash** | `SSDeep`, `TLSH` | Finding similar code with minor variations [src/controlflow/block.rs:98-106](). |
| **Locality Sensitive** | `MinHash32` | Clustering large sets of similar functions [src/controlflow/function.rs:96-98](). |
| **Exact Hash** | `SHA256` | Identifying identical code segments [src/controlflow/instruction.rs:53-55](). |
| **Genetic Pattern** | `Chromosome` | Generating YARA-compatible wildcard patterns [src/genetics/chromosome.rs:38-40](). |

Sources:
- [src/controlflow/function.rs:53-119]()
- [src/controlflow/block.rs:54-121]()
- [src/genetics/chromosome.rs:38-65]()

---


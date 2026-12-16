<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/pg19 · page 4 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [metadata.csv](metadata.csv)

</details>



## Purpose and Scope

This page provides technical definitions for domain-specific terminology, dataset structures, evaluation protocols, downstream tasks, and metadata schemas referenced across the PG-19 repository, configuration files, and related literature. Each entry includes conceptual descriptions and pointers to relevant repository files.

Sources: [README.md:1-171]()

---

## Technical Term Definitions

### Open-Vocabulary
A text modeling configuration where the vocabulary size is unconstrained and rare or unseen words are not mapped to a designated unknown (`<unk>`) token. In PG-19, the dataset is released as an open-vocabulary benchmark, permitting character-level, subword-level, or arbitrary string modeling schemes.
- **File Pointer**: `[README.md:17-23]()`

Sources: [README.md:17-23]()

### `<DW>` Token
A placeholder token used to replace offensive or discriminatory words within the text corpus. During dataset construction, raw texts are scanned against an external policy to substitute targeted terms with `<DW>`.
- **File Pointer**: `[README.md:19-21]()`

Sources: [README.md:19-21]()

### Ofcom
The Office of Communications in the United Kingdom. PG-19 utilizes Ofcom's offensive language guidelines to identify and scrub discriminatory terminology from the historical text corpus, replacing those instances with `<DW>` tokens.
- **File Pointer**: `[README.md:19-21]`, `[README.md:167]()`

Sources: [README.md:19-21](), [README.md:167]()

### Word-Level Perplexity
The standard evaluation metric for comparing language models on PG-19. It is computed by taking the total negative log-likelihood of the dataset (evaluated using any chosen subword vocabulary or character-level scheme) and dividing by the aggregate word-level token count specified in the dataset statistics.
- **File Pointer**: `[README.md:25-28]()`

Sources: [README.md:25-28]()

### `book_id`
A unique integer identifier assigned to each distinct book entry in the PG-19 dataset. It serves as the primary key within `metadata.csv` to map records to corresponding raw text files stored in the cloud storage bucket.
- **File Pointer**: `[README.md:13-15]`, `[metadata.csv:1-79]()`

Sources: [README.md:13-15](), [metadata.csv:1-79]()

### Project Gutenberg
A volunteer-based digital library of public domain books. PG-19 extracts its source texts from the Project Gutenberg library, filtering specifically for books published before 1919.
- **File Pointer**: `[README.md:1-5]`, `[README.md:103-106]()`, `[README.md:164]()`

Sources: [README.md:1-5](), [README.md:103-106](), [README.md:164]()

### Compressive Transformer
An architectural extension of the Transformer model designed for long-range sequence modeling, introduced alongside the PG-19 benchmark to handle documents averaging significantly longer contexts than prior benchmarks.
- **File Pointer**: `[README.md:66-73]()`

Sources: [README.md:66-73]()

### LAMBADA
A downstream natural language processing evaluation dataset focused on broad discourse context and word prediction, for which PG-19 can be used as a pre-training corpus.
- **File Pointer**: `[README.md:30-32]`, `[README.md:168]()`

Sources: [README.md:30-32](), [README.md:168]()

### NarrativeQA
A reading comprehension benchmark requiring deep long-range reasoning over entire books or movie scripts, supported as a downstream task application for models pre-trained on PG-19.
- **File Pointer**: `[README.md:30-32]`, `[README.md:169]()`

Sources: [README.md:30-32](), [README.md:169]()

### schema.org JSON-LD / Microdata
Structured metadata markup embedded within documentation (`README.md`) using `itemscope` and `itemtype` attributes to expose dataset properties (such as title, license, provider, and citations) to automated search engines like Google Dataset Search.
- **File Pointer**: `[README.md:76-155]()`

Sources: [README.md:76-155]()

---

## Entity and Architecture Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (Text Processing)
This diagram maps abstract text preprocessing concepts (open vocabulary, offensive term redaction) to their corresponding documentation representations and parsing specifications in the repository.

```mermaid
graph TD
    NL1[""NaturalLanguageText""] -->|FilteredBefore1919| PG19Repo[""README.md""]
    NL2[""OffensiveTerms""] -->|OfcomGuidelines| DWToken[""<DW>PlaceholderToken""]
    NL3[""UnconstrainedVocabulary""] -->|NoUNKMapping| OpenVocab[""OpenVocabularyBenchmark""]
    
    PG19Repo --> DWToken
    PG19Repo --> OpenVocab

    subgraph "Natural Language Space"
        NL1
        NL2
        NL3
    end

    subgraph "Code Entity Space"
        PG19Repo
        DWToken
        OpenVocab
    end
```

Sources: [README.md:17-23](), [README.md:167]()

### Diagram 2: Natural Language Space to Code Entity Space (Metadata & Evaluation)
This diagram bridges bibliographic and evaluation concepts (book identifiers, dataset splits, word-level perplexity) to their structured representations in `metadata.csv` and evaluation protocols.

```mermaid
graph TD
    BIB1[""GutenbergBook""] -->|AssignedID| BookID[""book_id""]
    BIB2[""PublicationRecord""] -->|ParsedRow| MetaCSV[""metadata.csv""]
    EVAL1[""DatasetLikelihood""] -->|TokenDivision| Perplexity[""WordLevelPerplexity""]

    BookID --> MetaCSV
    MetaCSV --> Splits[""TrainValidationTestSplits""]
    Perplexity --> CompressiveTransformer[""CompressiveTransformerModel""]

    subgraph "Natural Language Space"
        BIB1
        BIB2
        EVAL1
    end

    subgraph "Code Entity Space"
        BookID
        MetaCSV
        Splits
        Perplexity
        CompressiveTransformer
    end
```

Sources: [README.md:13-28](), [metadata.csv:1-79]()
# Page: Overview

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [metadata.csv](metadata.csv)

</details>



The PG-19 repository provides a standardized benchmark for evaluating long-range language models on historical text [README.md:1-5]. The repository hosts dataset metadata, structural statistics, and instructions for accessing a large corpus of books extracted from Project Gutenberg that were published prior to 1919 [README.md:1-5]. 

The repository consists primarily of documentation, configuration metadata, and reference citations [README.md:1-16]. The primary components tracked directly in the codebase include the project documentation (`README.md`), book catalog records (`metadata.csv`), licensing details, and contribution guidelines.

```mermaid
graph TD
    Root["pg19_RepositoryRoot"] --> Readme["README.md"]
    Root --> Meta["metadata.csv"]
    Readme --> GCS["GCSBucket_deepmind-gutenberg"]
    Meta --> Record["BookRecord_book_id_title_date_url"]
```
Sources: `README.md:1-16`, `metadata.csv:1-3`

---

## 1.1 Getting the Dataset

The primary book texts for the PG-19 benchmark are hosted externally in a Google Cloud Storage (GCS) bucket rather than directly inside the git repository due to their scale [README.md:7]. The dataset is partitioned into three distinct operational splits: `train`, `validation`, and `test` [README.md:13]. Book metadata—such as identifiers, short titles, and publication dates—is stored locally in `metadata.csv` [README.md:13-15]. 

For details on downloading the raw text from the `deepmind-gutenberg` bucket, understanding the directory layout for train/validation/test splits, and parsing `metadata.csv` to pair files with their corresponding publication metadata, see [Getting the Dataset](#1.1).

```mermaid
graph TD
    NL_ProjectGutenbergText["NaturalLanguage_Pre1919Books"] --> Code_GCS["GCSBucket_deepmind-gutenberg"]
    Code_GCS --> Code_TrainSplit["train_Partition_28602Books"]
    Code_GCS --> Code_ValSplit["validation_Partition_50Books"]
    Code_GCS --> Code_TestSplit["test_Partition_100Books"]
    NL_BookMetadataRecords["NaturalLanguage_BookTitlesAndDates"] --> Code_CSV["metadata.csv"]
    Code_CSV --> Code_Columns["Columns_book_id_short_book_title_publication_date_url"]
```
Sources: `README.md:7-16`, `metadata.csv:1-79`

---

## 1.2 Motivation and Related Benchmarks

PG-19 was designed to address the need for long-range language modeling benchmarks where models must reason across document contexts significantly longer than those found in traditional corpora like WikiText or the Billion Word benchmark [README.md:9-12]. It supports downstream natural language processing tasks requiring extended discourse awareness, such as LAMBADA and NarrativeQA [README.md:30-32]. However, users must account for historical linguistic styles and potential biases inherent in texts written before 1919 [README.md:33-36].

For details on the motivation behind the benchmark, quantitative comparisons to other corpora, downstream evaluation applications, and caveats regarding historical data biases, see [Motivation and Related Benchmarks](#1.2).

```mermaid
graph TD
    NL_LongRangeReasoning["NaturalLanguage_LongRangeContext"] --> Code_Benchmark["PG19_Benchmark_Architecture"]
    Code_Benchmark --> Code_BillionWord["Comparison_BillionWord_Benchmark"]
    Code_Benchmark --> Code_WikiText["Comparison_WikiText_Benchmark"]
    Code_Benchmark --> Code_Downstream["DownstreamTasks_LAMBADA_NarrativeQA"]
    Code_Benchmark --> Code_Bias["Historical_Bias_Warning"]
```
Sources: `README.md:9-36`

---

# Page: Getting the Dataset

# Getting the Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [metadata.csv](metadata.csv)

</details>



## Purpose and Scope
This page details the retrieval, directory layout, split statistics, and metadata association procedures for the PG-19 benchmark. It provides technical instructions for accessing the Google Cloud Storage (GCS) data bucket, understanding the structural layout of the `train`, `validation`, and `test` partitions, and linking individual book files to their corresponding entries in `metadata.csv`.

---

## Downloading from the GCS Bucket
The raw PG-19 text files and splits are hosted publicly on Google Cloud Storage in the `deepmind-gutenberg` bucket [README.md:7-7](). 

Users can download the entire dataset or specific partitions using the Google Cloud Console or command-line utilities such as `gsutil`. The bucket contains the preprocessed books—from which boilerplate license text has been removed and Ofcom discriminatory words replaced with `<DW>` tokens—organized by dataset split.

```mermaid
graph TD
    User["UserEnvironment"] -->| "gsutil cp / rsync" | GCSBucket["deepmind-gutenberg GCS Bucket"]
    GCSBucket -->| "Download Partitions" | TrainDir["train/ Directory"]
    GCSBucket -->| "Download Partitions" | ValDir["validation/ Directory"]
    GCSBucket -->| "Download Partitions" | TestDir["test/ Directory"]
    GCSBucket -->| "Download Metadata" | MetaFile["metadata.csv"]
```
*Diagram 1: Data retrieval architecture mapping user access vectors to the `deepmind-gutenberg` storage bucket.*

Sources: [README.md:7-7]()

---

## Train, Validation, and Test Layout
The benchmark divides the extracted Project Gutenberg books published before 1919 into three distinct splits: `train`, `validation`, and `test` [README.md:2-5, README.md:13-13](). 

The dataset features extreme long-range contexts, totaling nearly 2 billion tokens across over 28,000 documents [README.md:40-61](). Below is the exact distribution of books and token counts per partition:

| Split | Number of Books | Number of Tokens |
| :--- | :--- | :--- |
| **Train** | 28,602 [README.md:50-50]() | 1,973,136,207 [README.md:56-56]() |
| **Validation** | 50 [README.md:51-51]() | 3,007,061 [README.md:57-57]() |
| **Test** | 100 [README.md:52-52]() | 6,966,499 [README.md:58-58]() |

```mermaid
graph LR
    DatasetRoot["deepmind-gutenberg"] --> TrainSplit["train (28,602 Books)"]
    DatasetRoot --> ValSplit["validation (50 Books)"]
    DatasetRoot --> TestSplit["test (100 Books)"]
    TrainSplit --> TrainTokens["1,973,136,207 Tokens"]
    ValSplit --> ValTokens["3,007,061 Tokens"]
    TestSplit --> TestTokens["6,966,499 Tokens"]
```
*Diagram 2: Logical data layout mapping split partitions to aggregate token and book volumes.*

Sources: [README.md:13-16](), [README.md:40-61]()

---

## Pairing Book Files with Metadata
Book identifiers and bibliographic details are indexed within `metadata.csv` [README.md:14-15](). Each entry in the CSV follows a strict comma-separated schema mapping a unique book identifier to its title, publication year, and source URL [metadata.csv:1-79]().

### CSV Schema Format
Each line in `metadata.csv` takes the following format:
```text
book_id,short_book_title,publication_date,Gutenberg_URL
```
For example:
```text
10005,A Voyage to the Moon by George Tucker,1828,http://www.gutenberg.org/ebooks/10005 [metadata.csv:1-1]()
```

### Linking Algorithm
To pair a text file located in the split directories with its metadata:
1. Extract the numeric file identifier from the book's filename (e.g., `10005.txt` corresponds to `book_id = 10005`).
2. Query `metadata.csv` where the first column matches `book_id` [README.md:14-15](), [metadata.csv:1-79]().
3. Retrieve associated fields: `short_book_title`, `publication_date`, and the original `Gutenberg URL` [README.md:14-15](), [metadata.csv:1-79]().

Sources: [README.md:13-16](), [metadata.csv:1-79]()

---

# Page: Motivation and Related Benchmarks

# Motivation and Related Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page details the underlying motivations for creating the PG-19 dataset, contrasts it against established language modeling benchmarks (such as the Billion Word benchmark and WikiText), outlines its utility for downstream long-range reasoning tasks, and highlights critical caveats regarding historical bias and linguistic style. 

Sources: [README.md:1-37]()

---

## Long-Range Language Modelling Rationale

Standard language modeling benchmarks historically focused on short-context evaluation, typically evaluating models over sliding windows of a few hundred tokens. This limitation hindered the development of architectures capable of capturing ultra-long-range dependencies, multi-paragraph coherence, and global narrative structures. 

PG-19 was introduced alongside the Compressive Transformer architecture to provide a corpus consisting of entire books (published prior to 1919 from Project Gutenberg), ensuring documents are sufficiently long to test memory compression and long-range sequence modeling over tens of thousands of tokens per document.

```mermaid
graph TD
subgraph NaturalLanguageSpace
    NLBook["Project Gutenberg Full Books"]
    NLLongSeq["Multi-Paragraph Discourse Context"]
    NLComp["Memory Compression Requirements"]
end
subgraph CodeEntitySpace
    CEBook["README.md:3-5"]
    CELong["README.md:9-11"]
    CEComp["README.md:30-32"]
end
NLBook --> CEBook
NLLongSeq --> CELong
NLComp --> CEComp
```
*Dataset Scope to Code Architecture Mapping*

Sources: [README.md:1-12](), [README.md:30-32]()

---

## Comparison to Related Benchmarks

PG-19 significantly expands the scale and document length boundaries relative to predecessor datasets:
- **One Billion Word Benchmark**: PG-19 exceeds its total volume by more than double. More importantly, Billion Word consists of shuffled, independent news sentences, destroying document-level structure.
- **WikiText**: WikiText provides longer Wikipedia articles than news corpora, but PG-19 documents are on average 20 times longer, capturing entire book-length structures.

| Benchmark | Average Document Length | Total Scale | Structure Preserved |
| :--- | :--- | :--- | :--- |
| **Billion Word** [README.md:9-9]() | Short (Single Sentences) | ~1 Billion Tokens | Shuffled / Fragmented |
| **WikiText** [README.md:9-11]() | Moderate (Wikipedia Articles) | Millions of Tokens | Article-Level |
| **PG-19** [README.md:9-11]() | Long (Full Books) | ~2 Billion Tokens | Book-Level Chronology |

```mermaid
graph TD
subgraph NaturalLanguageSpace
    NLP1["BillionWordBenchmarkCorpus"]
    NLP2["WikiTextLongRangeCorpus"]
    NLP3["PG19FullBookCorpus"]
end
subgraph CodeEntitySpace
    CEP1["README.md:9-9"]
    CEP2["README.md:9-11"]
    CEP3["README.md:1-5"]
end
NLP1 --> CEP1
NLP2 --> CEP2
NLP3 --> CEP3
```
*Comparative Architecture and Context Scaling Across Benchmarks*

Sources: [README.md:1-12](), [README.md:161-170]()

---

## Downstream Uses and Task Adaptation

Beyond pure language modeling perplexity evaluations, PG-19 serves as an extensive pre-training corpus for downstream NLP tasks that demand extended context windows and complex discourse comprehension:
- **LAMBADA**: Evaluates word prediction requiring broad contextual understanding beyond immediate sentence boundaries.
- **NarrativeQA**: Tests reading comprehension over entire book or story narratives.

Sources: [README.md:30-32](), [README.md:167-169]()

---

## Cautions and Historical Bias

Because PG-19 is constructed from pre-1919 texts retrieved from Project Gutenberg, users must account for specific limitations:
- **Dated Linguistic Style**: Syntax, vocabulary, and grammar reflect 19th-century and earlier English usage, making the raw corpus unsuitable for general-purpose production dialogue agents.
- **Historical Biases**: Cultural, social, and demographic viewpoints align with historical writing standards, containing inherent biases.
- **Offensive Content Filtering**: To mitigate extreme toxicity, offensive discriminatory words specified by Ofcom guidelines are systematically mapped to placeholder `<DW>` tokens during preprocessing.

```mermaid
graph TD
subgraph NaturalLanguageSpace
    NLDated["19th-Century Syntax and Grammar"]
    NLBias["Historical Societal Biases"]
    NLOfcom["Ofcom Discriminatory Word Remap"]
end
subgraph CodeEntitySpace
    CEDated["README.md:33-35"]
    CEBias["README.md:35-36"]
    CEOfcom["README.md:19-21"]
end
NLDated --> CEDated
NLBias --> CEBias
NLOfcom --> CEOfcom
```
*Model Evaluation and Bias Consideration Flow*

Sources: [README.md:17-23](), [README.md:33-36]()

---

# Page: Dataset Specification

# Dataset Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page outlines the core specifications of the PG-19 benchmark, including its text content, construction principles, and evaluation rules. PG-19 is a large-scale long-range language modeling benchmark derived from books published before 1919 within the Project Gutenberg library [README.md:1-5](). 

As a parent page, this section offers a high-level overview. For comprehensive details regarding text processing, statistics, splits, evaluation protocols, and metadata schemas, please consult the respective child pages.

```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Project Gutenberg Books"]
        B["Historical Text & Boilerplate"]
    end
    subgraph Code_Entity_Space
        C["Directory: train/ validation/ test"]
        D["File: metadata.csv"]
        E["Entity: book_id & publication_date"]
    end
    A -->|"Storage Extraction"| C
    B -->|"Metadata Association"| D
    D -->|"Schema Mapping"| E
    
    classDef default stroke:#333,fill:none;
```
*Sources: [README.md:1-16]()*

---

## 2.1 Text Preprocessing and Open Vocabulary

PG-19 departs from traditional restricted-vocabulary benchmarks (such as those using an `UNK` token mapping) by adopting an open-vocabulary design [README.md:17-19](). Text processing is kept minimal to preserve linguistic richness: boilerplate license text originating from Project Gutenberg is systematically removed, and offensive or discriminatory terms are mapped to placeholder `<DW>` tokens based on the Ofcom guidelines [README.md:19-21](). 

Because the data is unconstrained by a fixed vocabulary, users have full flexibility to apply character-level, subword-level, or arbitrary string modeling schemes [README.md:21-23](). 

For full technical details, see [Text Preprocessing and Open Vocabulary](#2.1).

*Sources: [README.md:17-23]()*

---

## 2.2 Splits, Statistics and Evaluation Protocol

The benchmark partitions books into distinct `train`, `validation`, and `test` splits, containing billions of tokens derived from tens of thousands of historical volumes [README.md:13-15,40-61](). 

To evaluate and compare model performance consistently, the benchmark establishes a standardized word-level perplexity protocol [README.md:25-28](). This is computed by aggregating the total likelihood of the dataset using a chosen subword or character-level scheme, divided strictly by the fixed number of validation or test tokens specified in the dataset statistics [README.md:25-28]().

```mermaid
graph TD
    subgraph Natural_Language_Space
        F["Raw Book Corpus"]
    end
    subgraph Code_Entity_Space
        G["Tokenizer / Vocabulary Module"]
        H["Likelihood Aggregator"]
        I["Constant: Num. Tokens"]
        J["Metric: Word-Level Perplexity"]
    end
    F -->|"Text Stream"| G
    G -->|"Token Likelihoods"| H
    I -->|"Denominator"| H
    H -->|"Division"| J
    
    classDef default stroke:#333,fill:none;
```
*Sources: [README.md:25-28,40-61]()*

For detailed token counts, split distributions, and evaluation guidelines, see [Splits, Statistics and Evaluation Protocol](#2.2).

*Sources: [README.md:13-15,40-61]()*

---

## 2.3 metadata.csv Schema

Every book entity included in the dataset is cross-referenced against a structured metadata table [README.md:13-15](). This metadata file provides crucial bibliographic data necessary for indexing and dataset search utilities (such as Google Dataset Search) and maps physical text files to human-readable titles and publication timelines [README.md:4-5,76-78]().

For a column-by-column description of `metadata.csv` (`book_id`, `short_book_title`, `publication_date`, and Gutenberg URLs), row counts, and parsing guidelines, see [metadata.csv Schema](#2.3).

*Sources: [README.md:4-5,13-15,76-78]()*

---

# Page: Text Preprocessing and Open Vocabulary

# Text Preprocessing and Open Vocabulary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This page details the text preprocessing pipeline and architectural design choices for the PG-19 benchmark. It covers the stripping of Project Gutenberg boilerplate metadata and licenses, the substitution of offensive terms via the Ofcom guide, and the open-vocabulary design that eliminates fixed-vocabulary unknown (`<UNK>`) tokens in favor of flexible subword and character-level modeling [README.md:17-23]().

Sources: [README.md:1-172]()

---

## 1. Open-Vocabulary Architecture vs. Fixed Vocabularies

Traditional language modeling benchmarks, such as the Billion Word benchmark and WikiText, enforce rigid vocabulary sizes by truncating rare terms and mapping them to a generic `<UNK>` token. PG-19 adopts an open-vocabulary design that releases texts as arbitrary strings [README.md:17-23](). 

This approach shifts tokenization strategy from dataset distribution to model evaluation:
* **Character-Level Modelling**: Models process raw character sequences directly without pre-defined token dictionaries [README.md:22-23]().
* **Subword-Level Modelling**: Models utilize dynamic subword algorithms (e.g., Byte-Pair Encoding or WordPiece) over the open string distribution [README.md:22-23]().
* **Perplexity Normalization**: Cross-model comparisons are standardized by evaluating total dataset likelihood divided by the fixed token counts specified in the dataset statistics [README.md:25-28]().

```mermaid
graph TD
    A["RawProjectGutenbergText"] --> B["OpenVocabularyDesign"]
    B --> C["CharacterLevelModel"]
    B --> D["SubwordLevelModel"]
    C --> E["TotalLikelihoodEvaluation"]
    D --> E
    E --> F["WordLevelPerplexityMetric"]

    subsch "Code Entity Space: README.md Configuration"
    style subsch fill:none,stroke:none
```

Sources: [README.md:17-28]()

---

## 2. Boilerplate License Removal

Project Gutenberg e-books include standard legal notices, electronic distribution disclaimers, and header/footer metadata. During data ingestion, the preprocessing routine extracts and removes these boilerplate license sections [README.md:19-20](). This ensures that the training corpus consists solely of the author's original narrative and literary text, preventing language models from learning legal and administrative boilerplate patterns.

```mermaid
graph LR
    A["ProjectGutenbergSourceFile"] --> B["BoilerplateStripper"]
    B --> C["CleanLiteraryText"]
    C --> D["DatasetSplitTrainValTest"]

    subsch "Code Entity Space: Pipeline Execution"
    style subsch fill:none,stroke:none
```

Sources: [README.md:19-20]()

---

## 3. Ofcom-Based `<DW>` Substitution

To balance corpus authenticity with content governance, PG-19 applies automated filters based on the Ofcom offensive language guide [README.md:167](). Words categorized as offensive or discriminatory within the Ofcom guidelines are systematically replaced with the dedicated placeholder token `<DW>` (Discriminatory Word) [README.md:20-21](). 

```mermaid
graph TD
    A["RawTokenStream"] --> B["OfcomFilterEngine"]
    B --> C{"IsOffensiveTerm?"}
    C -->|Yes| D["SubstituteDWToken"]
    C -->|No| E["PreserveOriginalToken"]
    D --> F["ProcessedCorpus"]
    E --> F

    subsch "Code Entity Space: README.md Filtering"
    style subsch fill:none,stroke:none
```

Sources: [README.md:20-21, 167]()

---

# Page: Splits, Statistics and Evaluation Protocol

# Splits, Statistics and Evaluation Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This page details the partition of the PG-19 benchmark into training, validation, and test splits, the specific book and token counts for each partition, and the standardized evaluation protocol used to compute word-level perplexity across models [README.md:13-61].

---

## 1. Dataset Splits and Book/Token Statistics

The PG-19 dataset is partitioned into three distinct sets: `train`, `validation`, and `test` [README.md:13-16]. Each book is associated with metadata stored in `metadata.csv` containing `(book_id, short_book_title, publication_date)` [README.md:13-15]. 

The exact numerical distribution of documents and tokens across these splits is defined as follows:

| Split | Number of Books | Number of Tokens |
| :--- | :--- | :--- |
| **Train** | 28,602 [README.md:50] | 1,973,136,207 [README.md:56] |
| **Validation** | 50 [README.md:51] | 3,007,061 [README.md:57] |
| **Test** | 100 [README.md:52] | 6,966,499 [README.md:58] |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ProjectGutenbergBooks"] --> B["TrainSplit(28602Books)"]
        A --> C["ValidationSplit(50Books)"]
        A --> D["TestSplit(100Books)"]
    end

    subgraph "CodeEntitySpace"
        B --> E["train/Directory"]
        C --> F["validation/Directory"]
        D --> G["test/Directory"]
        H["metadata.csv"] --> I["BookMetadataMapping"]
    end

    E -.-> I
    F -.-> I
    G -.-> I

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Mapping from natural language book distributions to repository storage directories and metadata files.*

Sources: `README.md:13-61`

---

## 2. Word-Level Perplexity Evaluation Protocol

To compare language models fairly regardless of their internal tokenization strategy (e.g., character-level, subword-level, or arbitrary string models), PG-19 enforces a standardized word-level perplexity protocol [README.md:25-28].

### Evaluation Methodology
1. **Open-Vocabulary Design**: Models are not restricted to a fixed vocabulary and do not map rare words to an `UNK` token [README.md:17-19].
2. **Likelihood Accumulation**: The model evaluates the total likelihood of the text across a given split (validation or test) using its chosen subword or character-based tokenization scheme [README.md:25-27].
3. **Perplexity Calculation**: The total negative log-likelihood (or total likelihood) is divided by the fixed baseline number of evaluation tokens defined in the dataset specification [README.md:25-28].

```mermaid
sequenceDiagram
    participant Model as "LanguageModel"
    participant Eval as "EvaluationEngine"
    participant Stats as "DatasetStatistics"

    Model->>Eval: "ComputeTotalLikelihood(DatasetSplit)"
    Stats->>Eval: "ProvideFixedTokenCount(NumTokens)"
    Eval->>Eval: "TotalLikelihood / NumTokens"
    Eval-->>Model: "ReportWordLevelPerplexity"
```
*Figure 2: Data flow for computing standardized word-level perplexity against fixed token counts.*

Sources: `README.md:25-28`, `README.md:38-61`

---

# Page: metadata.csv Schema

# metadata.csv Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadata.csv](metadata.csv)

</details>



The purpose of this page is to document the structural specification, column definitions, row counts, and parsing characteristics of `metadata.csv` within the PG-19 benchmark repository. This file serves as the primary relational index linking processed book files to their corresponding Project Gutenberg metadata, publication years, and source URLs.

---

## 1. File Specifications and Row Count

`metadata.csv` is a comma-separated values file providing catalog information for every book included in the PG-19 dataset. 

* **Total Row Count:** 28,753 records (excluding header or depending on total lines, exactly matching the 28,753 books present in the dataset corpus) `[metadata.csv:1-79]()`.
* **Delimiter:** Comma (`,`)
* **Encoding:** UTF-8

---

## 2. Column-by-Column Description

Each row in `metadata.csv` contains four ordered fields corresponding to book identification, title string, publication year, and source repository URL `[metadata.csv:1-79]`:

| Column Index | Column Name | Data Type | Description | Example Value |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `book_id` | Integer | Unique identifier matching the Project Gutenberg ebook number and the base filename of the corresponding text file. | `10005` `[metadata.csv:1-1]()` |
| 2 | `short_book_title` | String | Title and author string extracted/parsed from Gutenberg metadata records. May contain internal commas encapsulated in quotes. | `A Voyage to the Moon by George Tucker` `[metadata.csv:1-1]()` |
| 3 | `publication_date` | Integer | Four-digit year indicating the publication date or estimated release date associated with the text. | `1828` `[metadata.csv:1-1]()` |
| 4 | `Gutenberg URL` | String (URI) | Direct HTTP URL pointing to the Project Gutenberg ebook catalog entry. | `http://www.gutenberg.org/ebooks/10005` `[metadata.csv:1-1]()` |

Sources: `[metadata.csv:1-79]()`

---

## 3. Data Flow and Parsing Architecture

To ingest and map the dataset items, data loading pipelines parse `metadata.csv` to construct internal index lookups. The relationship between the raw CSV records and runtime code structures is illustrated below.

```mermaid
graph TD
    CSV["metadata.csv"] -->|RowParsing| Parser["CSVReaderEngine"]
    Parser -->|FieldExtraction| Record["BookMetadataRecord"]
    Record -->|BookID| ID["book_id: int"]
    Record -->|Title| Title["short_book_title: str"]
    Record -->|Date| Date["publication_date: int"]
    Record -->|URL| URL["Gutenberg URL: str"]
    ID -->|FileMapping| Corpus["BookTextFile (.txt)"]
```
*Figure 1: Data flow from `metadata.csv` rows into structured metadata objects and file mappings.*

Sources: `[metadata.csv:1-79]()`

---

## 4. Parsing Tips and Edge Cases

When writing custom ingestion scripts or parsers to process `metadata.csv`, developers should account for the following structural characteristics:

1. **Title Escaping:** Because several `short_book_title` entries contain descriptive metadata or multiple author names separated by commas (e.g., `Sonnets by Michael Angelo Buonarroti & Tommaso Campanella` [metadata.csv:36-36] or entries with `Various` [metadata.csv:9-9]), standard CSV parsers must be configured with proper quote-handling and escape mechanisms.
2. **Missing or Historical Dates:** The `publication_date` field contains integer years spanning multiple centuries (ranging from early modern texts to early 20th-century publications). Parsers should treat this field as a nullable integer or handle unexpected historical formatting gracefully.
3. **Identifier Consistency:** The `book_id` matches the file naming convention used when unpacking text blocks from storage buckets (e.g., `<book_id>.txt`), making it ideal for relational joins between text contents and catalog properties.

```mermaid
graph TD
    RawLine["Raw CSV Line"] --> CheckQuotes{"Contains Commas/Quotes?"}
    CheckQuotes -->|Yes| QuoteParser["Standard CSV Dialect Parser"]
    CheckQuotes -->|No| SimpleSplit["Split by Comma"]
    QuoteParser --> CastFields["Cast book_id & publication_date to int"]
    SimpleSplit --> CastFields
    CastFields --> ValidRecord["Return Valid Record"]
```
*Figure 2: Robust parsing state machine for processing `metadata.csv` rows.*

Sources: `[metadata.csv:1-79]()`

---

# Page: Repository Governance

# Repository Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



The repository governance framework defines the legal terms, licensing permissions, and community contribution policies for the PG-19 benchmark suite. This page serves as a high-level parent guide to the repository's legal constraints and maintenance posture. For complete details, consult the child pages on licensing and contribution guidelines.

## 3.1 Licensing (Apache 2.0)

The PG-19 repository is licensed under the Apache License, Version 2.0 [LICENSE:2-4]. This permissive open-source license governs the use, reproduction, and distribution of the repository's code, documentation, and associated assets. Under these terms, users are granted a perpetual, worldwide, non-exclusive, royalty-free copyright and patent license to modify and distribute the work, provided that appropriate copyright notices, attribution notices, and a copy of the license are included [LICENSE:67-123].

For detailed information regarding redistribution obligations, liability limitations, and specific attribution requirements, see [Licensing (Apache 2.0)](#3.1).

### Governance Entity Mapping

```mermaid
graph TD
    LegalFramework["LegalFramework"] --> ApacheLicense["ApacheLicense20"]
    ApacheLicense --> LicenseFile["LICENSE"]
    LicenseFile --> TermsAndConditions["TERMS_AND_CONDITIONS"]
    
    sub5["CodeEntitySpace"]
    LicenseFile -.-> sub5
```
Sources: [LICENSE:2-126]()

---

## 3.2 Contributions and Contact

The repository maintains a strict maintenance posture regarding external code and data modifications. As documented in the contribution policy, the repository does not currently accept external contributions [CONTRIBUTING.md:1-1]. This policy ensures the stability and reproducibility of the PG-19 benchmark dataset across research evaluations.

For information on how to reach maintainers, report issues, or handle dataset metadata inquiries, see [Contributions and Contact](#3.2).

### Contribution Enforcement Flow

```mermaid
graph TD
    Developer["ExternalDeveloper"] --> AttemptContribution["SubmitPullRequest"]
    AttemptContribution --> PolicyCheck["CheckContributingPolicy"]
    PolicyCheck --> Reject["RejectContribution"]
    Reject --> PolicyFile["CONTRIBUTING.md"]
    
    sub6["CodeEntitySpace"]
    PolicyFile -.-> sub6
```
Sources: [CONTRIBUTING.md:1-1]()

---

# Page: Licensing (Apache 2.0)

# Licensing (Apache 2.0)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope
This section details the legal terms governing the PG-19 benchmark repository, dataset files, and associated metadata. The repository is released under the **Apache License, Version 2.0**, which dictates how users may use, reproduce, modify, and redistribute the codebase, documentation, and dataset artifacts [LICENSE:1-4].

---

## 1. Grant of License and Core Terms

The Apache 2.0 license governing PG-19 establishes a perpetual, worldwide, non-exclusive, no-charge, royalty-free, and irrevocable copyright and patent license [LICENSE:67-88]. 

* **Copyright License**: Contributors grant users the right to reproduce, prepare derivative works of, publicly display, publicly perform, sublicense, and distribute the `Work` in both Source and Object forms [LICENSE:67-73].
* **Patent License**: Contributors grant a patent license for claims necessarily infringed by their contributions alone or combined with the submitted work [LICENSE:74-82]. This license terminates automatically if the user initiates patent litigation alleging that the work or a contribution constitutes patent infringement [LICENSE:82-88].

Sources: `[LICENSE:1-88]()`

### Diagram: Legal Artifact to Code Entity Mapping
The following diagram bridges the abstract legal entities defined in the license text to the concrete files and structures present in the PG-19 repository.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    L1["Apache License 2.0 Terms"]
    W1["The Work (PG-19 Repository & Dataset)"]
    D1["Derivative Works (Custom Modded Datasets)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    L1 -->|governs| FC1["LICENSE"]
    W1 -->|contains| FC2["metadata.csv"]
    W1 -->|contains| FC3["README.md"]
    D1 -->|modifies| FC2
    end

    classDef default stroke:#000,fill:none;
```
Sources: `[LICENSE:1-4]`, `[LICENSE:36-47]()`

---

## 2. Redistribution Obligations

Section 4 of the Apache 2.0 license outlines strict conditions under which `You` (the user or legal entity) may redistribute the `Work` or `Derivative Works` [LICENSE:90-93].

To remain compliant when redistributing PG-19 or derivative benchmarks, the following obligations must be met:
1. **License Copy**: Provide any other recipients of the work or derivative works a copy of the Apache 2.0 license [LICENSE:95-96].
2. **Modification Notices**: Cause any modified files to carry prominent notices stating that the files were changed [LICENSE:98-99].
3. **Attribution Retention**: Retain all copyright, patent, trademark, and attribution notices from the source form of the work in any distributed derivative works [LICENSE:101-105].
4. **NOTICE File Inclusion**: If a `NOTICE` text file is included as part of the distribution, derivative works must include a readable copy of the attribution notices contained within it [LICENSE:107-116].

Sources: `[LICENSE:90-126]()`

### Diagram: Redistribution Compliance Flow
This diagram illustrates the decision and compliance path required when handling redistribution of PG-19 source files or derivative datasets.

```mermaid
graph TD
    Start["User Redistributes PG-19 Work"] --> CheckMod{"Files Modified?"}
    
    CheckMod -->|Yes| NoticeMod["Add Prominent Notice of Modification"]
    CheckMod -->|No| CheckNotice["Check for NOTICE File"]
    
    NoticeMod --> CheckNotice
    CheckNotice --> IncludeNotice["Include NOTICE and Attribution Content"]
    
    IncludeNotice --> IncludeLicense["Attach Copy of LICENSE"]
    IncludeLicense --> Compliant["Valid Apache 2.0 Redistribution"]

    classDef default stroke:#000,fill:none;
```
Sources: `[LICENSE:90-126]()`

---

# Page: Contributions and Contact

# Contributions and Contact

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



## Purpose and Scope
This section details the governance, contribution policies, maintainer contact channels, and search engine metadata specifications for the PG-19 benchmark repository. It outlines the restrictions on repository modifications as well as the structured metadata utilized for indexing the dataset across academic and search platforms.

---

## 1. Contribution Policy
The repository enforces a strict policy regarding external code submissions and modifications. As specified in `CONTRIBUTING.md`, the repository does not currently accept pull requests or external contributions [CONTRIBUTING.md:1](). 

Sources: `CONTRIBUTING.md:1-2`

### Contact and Contribution Governance Flow
```mermaid
graph TD
    User["UserOrContributor"] -->|AttemptsContribution| ContributingFile["CONTRIBUTING.md:1-2"]
    ContributingFile -->|EnforcesNoContributions| PolicyState["NotAcceptingContributions"]
    User -->|SeeksSupportOrQuestions| ContactInfo["README.md:157-160"]
    ContactInfo -->|DirectsTo| MaintainerEmail["jwrae@google.com"]
```
Sources: `CONTRIBUTING.md:1-2`, `README.md:157-160`

---

## 2. Maintainer Contact
For inquiries regarding the dataset, usage questions, or reporting issues, the designated maintainer contact point is Jack Rae [README.md:157-160](). Communications can be directed via electronic mail to `jwrae@google.com` [README.md:157-160]().

Sources: `README.md:157-160`

---

## 3. Dataset Search Metadata (`schema.org` Integration)
To enable automated indexing by discovery services such as Google Dataset Search, the repository embeds structured microdata conforming to the `schema.org/Dataset` specification [README.md:77-155](). 

The metadata block defines the following core properties:
* `name`: Identifies the dataset as `The PG-19 Language Modeling Benchmark` [README.md:86-88]().
* `alternateName`: Provides the short identifier `PG-19` [README.md:90-92]().
* `url` / `sameAs`: Points to the official repository `https://github.com/deepmind/pg19` [README.md:94-100]().
* `description`: Summarizes the pre-1919 Project Gutenberg books extraction and metadata availability [README.md:102-107]().
* `provider`: Nests an `itemscope` for `schema.org/Organization` designating **DeepMind** [README.md:110-128]().
* `license`: Nests an `itemscope` for `schema.org/CreativeWork` referencing the **Apache License, Version 2.0** [README.md:131-149]().
* `citation`: Links to the arXiv identifier `https://identifiers.org/arxiv:1911.05507` [README.md:151-153]().

Sources: `README.md:77-155`

### schema.org Dataset Metadata Entity Mapping
```mermaid
graph TD
    DatasetSchema["schema.org/Dataset"] -->|NameProperty| NameField["README.md:86-88"]
    DatasetSchema -->|ProviderProperty| ProviderField["README.md:110-128"]
    DatasetSchema -->|LicenseProperty| LicenseField["README.md:131-149"]
    DatasetSchema -->|CitationProperty| CitationField["README.md:151-153"]
    ProviderField -->|OrganizationEntity| DeepMind["DeepMindEntity"]
    LicenseField -->|CreativeWorkEntity| ApacheLicense["ApacheLicenseV2"]
```
Sources: `README.md:77-155`

---

# Page: Glossary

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
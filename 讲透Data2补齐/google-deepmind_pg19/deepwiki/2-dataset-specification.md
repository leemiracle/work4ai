<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/pg19 · page 2 Dataset Specification · fetched 2026-11-22 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo oramasearch/orama · page 4 Text Analysis · fetched 2026-11-19 -->

# Text Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/package.json](packages/orama/package.json)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-astro/package.json](packages/plugin-astro/package.json)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/package.json](packages/plugin-data-persistence/package.json)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-docusaurus/package.json](packages/plugin-docusaurus/package.json)
- [packages/plugin-match-highlight/package.json](packages/plugin-match-highlight/package.json)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-nextra/package.json](packages/plugin-nextra/package.json)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-parsedoc/package.json](packages/plugin-parsedoc/package.json)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stemmers/package.json](packages/stemmers/package.json)
- [packages/stopwords/README.md](packages/stopwords/README.md)
- [packages/stopwords/package.json](packages/stopwords/package.json)

</details>



This document describes Orama's text analysis pipeline, which transforms user queries and document text into searchable tokens. Text analysis encompasses tokenization, stemming, and stopword removal—the linguistic processing operations that enable effective full-text search across multiple languages. This document covers the architecture, language support tiers, and configuration of text analysis components.

For information about how these tokens are indexed and searched, see [Full-Text Search](#2.4). For vector-based semantic search that bypasses text analysis, see [Vector Search](#2.5).

## Architecture Overview

Orama implements a language-agnostic core with optional linguistic processing through a modular component system. The text analysis pipeline consists of three primary stages:

1. **Tokenization**: Splits text into individual tokens (words or morphemes)
2. **Normalization**: Converts tokens to lowercase, removes punctuation
3. **Linguistic Processing** (optional): Applies stemming and stopword removal

The `Tokenizer` component interface defines the contract for all text processing:

```mermaid
graph TB
    Input["Input Text<br/>'Best noise cancelling headphones'"]
    
    Tokenizer["Tokenizer Component<br/>tokenize(text): string[]"]
    
    Normalization["Normalization<br/>lowercase, trim"]
    
    Stemming["Stemming (optional)<br/>running → run<br/>cancelling → cancel"]
    
    Stopwords["Stopword Removal (optional)<br/>Remove: 'the', 'is', 'a'"]
    
    Output["Token Array<br/>['best', 'nois', 'cancel', 'headphon']"]
    
    Input --> Tokenizer
    Tokenizer --> Normalization
    Normalization --> Stemming
    Stemming --> Stopwords
    Stopwords --> Output
    
    style Input fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Output fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Tokenizer fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Sources**: [packages/orama/src/errors.ts:1-11](), Diagram 6 from high-level architecture

The pipeline executes at two critical moments:
- **Insert Time**: Document text is tokenized and indexed
- **Search Time**: Query text is tokenized to generate search terms

Both operations use the same tokenizer configuration to ensure consistency.

## Language Support Tiers

Orama provides three tiers of language support, each with increasing linguistic sophistication:

| Tier | Languages | Components | Use Case |
|------|-----------|------------|----------|
| **Tier 1: Default** | English (basic), space-separated languages | Default tokenizer with normalization only | Simple English search without stemming |
| **Tier 2: Western Languages** | 28 languages with stemmers, 30 with stopwords | `@orama/stemmers` + `@orama/stopwords` | European and other alphabetic languages |
| **Tier 3: CJK Languages** | Japanese, Mandarin, Korean (in progress) | `@orama/tokenizers` with specialized algorithms | Languages without word boundaries |

### Tier 2: Supported Languages

The `@orama/stemmers` package supports 28 languages with algorithmic stemming:

Arabic, Armenian, Bulgarian, Danish, Dutch, English, Finnish, French, German, Greek, Hindi, Hungarian, Indonesian, Irish, Italian, Lithuanian, Nepali, Norwegian, Portuguese, Romanian, Russian, Sanskrit, Serbian, Spanish, Swedish, Tamil, Turkish, Ukrainian

The `@orama/stopwords` package extends this to 30 languages by including Japanese, Mandarin, and Slovenian stopword lists (even though stemmers are not applicable for Japanese and Mandarin due to their non-alphabetic writing systems).

**Sources**: [packages/stemmers/README.md:1-59](), [packages/stopwords/README.md:1-54](), [packages/orama/src/errors.ts:1-11]()

## Tokenizer Component Interface

The tokenizer is a replaceable component that adheres to a simple function signature:

```mermaid
graph LR
    Interface["Tokenizer Interface<br/>function(text: string): string[]"]
    
    Default["Default Implementation<br/>Whitespace splitting<br/>+ normalization"]
    
    Stemmed["Western Language Tokenizer<br/>+ stemming<br/>+ stopword removal"]
    
    CJK["CJK Tokenizer<br/>Morphological analysis<br/>(Kuromoji, Jieba)"]
    
    Custom["Custom Tokenizer<br/>User-defined logic"]
    
    Interface --> Default
    Interface --> Stemmed
    Interface --> CJK
    Interface --> Custom
    
    style Interface fill:#e8e8e8,stroke:#333,stroke-width:2px
```

The interface enables complete customization while maintaining compatibility with all search modes (full-text, vector, hybrid).

**Default Tokenizer Behavior**:
- Splits on whitespace using regex patterns
- Converts to lowercase
- Trims leading/trailing whitespace
- Returns array of normalized tokens

No stemming or stopword removal is applied unless explicitly configured.

**Sources**: [packages/orama/src/errors.ts:7-11](), Diagram 2 from high-level architecture

## Configuration Patterns

Text analysis is configured through the `components.tokenizer` property in the `create()` function. Three primary configuration patterns exist:

### Pattern 1: Default Configuration

```javascript
import { create } from '@orama/orama'

const db = create({
  schema: {
    title: 'string',
    description: 'string'
  }
  // Uses default tokenizer (whitespace splitting + normalization)
})
```

This configuration provides basic tokenization suitable for simple English text or when linguistic processing is not required.

### Pattern 2: Language-Specific Configuration with Stemming

```javascript
import { create } from '@orama/orama'
import { stemmer } from '@orama/stemmers/italian'
import { stopwords } from '@orama/stopwords/italian'

const db = create({
  schema: {
    title: 'string',
    description: 'string'
  },
  components: {
    tokenizer: {
      stemming: true,
      stemmer: stemmer,
      stopWords: stopwords
    }
  }
})
```

This pattern imports language-specific stemmers and stopwords from separate packages, keeping the core lightweight. The error message at [packages/orama/src/errors.ts:10]() explicitly instructs users to import stemmers: "As of version 1.0.0 @orama/orama does not ship non English stemmers by default."

### Pattern 3: CJK Language Configuration

For languages without word boundaries, specialized tokenizers are required:

```javascript
import { create } from '@orama/orama'
import { createTokenizer } from '@orama/tokenizers/japanese'

const db = create({
  schema: {
    title: 'string',
    description: 'string'
  },
  components: {
    tokenizer: await createTokenizer()
  }
})
```

CJK tokenizers use morphological analysis to identify word boundaries:
- **Japanese**: Kuromoji-based tokenizer for morpheme segmentation
- **Mandarin**: Jieba-based tokenizer for word segmentation
- **Korean**: In development

**Sources**: [packages/stemmers/README.md:38-54](), [packages/stopwords/README.md:35-47](), [packages/orama/src/errors.ts:7-11]()

## Text Analysis in the Search Pipeline

The following diagram shows how text analysis integrates into Orama's search execution:

```mermaid
graph TB
    subgraph "Insert Time"
        Doc["Document<br/>{title: 'Running shoes'}"]
        InsertTokenize["Tokenizer.tokenize()<br/>'Running shoes'"]
        InsertTokens["Tokens: ['run', 'shoe']<br/>(with stemming)"]
        Index["RadixTree Index<br/>Stores token→docID mappings"]
    end
    
    subgraph "Search Time"
        Query["Search Query<br/>{term: 'running shoe'}"]
        SearchTokenize["Tokenizer.tokenize()<br/>'running shoe'"]
        SearchTokens["Tokens: ['run', 'shoe']<br/>(with stemming)"]
        Lookup["Index Lookup<br/>Find matching documents"]
    end
    
    Config["Tokenizer Configuration<br/>(shared between insert & search)"]
    
    Doc --> InsertTokenize
    InsertTokenize --> InsertTokens
    InsertTokens --> Index
    
    Query --> SearchTokenize
    SearchTokenize --> SearchTokens
    SearchTokens --> Lookup
    Index --> Lookup
    
    Config -.configures.-> InsertTokenize
    Config -.configures.-> SearchTokenize
    
    style Config fill:#e8e8e8,stroke:#333,stroke-width:2px
    style Index fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The same tokenizer configuration must be used for both insertion and search to ensure consistency. If a document is inserted with stemming enabled, searches must also use stemming to match the stemmed tokens in the index.

**Key Invariants**:
1. **Configuration Persistence**: Tokenizer settings are part of the database instance and apply to all operations
2. **Bidirectional Consistency**: Insert-time and search-time tokenization must produce identical tokens for exact matches
3. **Statelessness**: Tokenizers are pure functions with no internal state (except for dictionary-based CJK tokenizers which load reference data at initialization)

**Sources**: Diagram 3 from high-level architecture, [packages/orama/src/errors.ts:7-8]()

## Error Handling

Text analysis configuration errors are surfaced at database creation time with explicit error codes:

| Error Code | Condition | Resolution |
|------------|-----------|------------|
| `NO_LANGUAGE_WITH_CUSTOM_TOKENIZER` | Both `language` option and custom tokenizer provided | Remove `language` option when using custom tokenizer |
| `LANGUAGE_NOT_SUPPORTED` | Unsupported language code passed to `language` option | Use supported language code or provide custom tokenizer |
| `INVALID_STEMMER_FUNCTION_TYPE` | `stemmer` property is not a function | Import correct stemmer function from `@orama/stemmers` |
| `MISSING_STEMMER` | Non-English language requires stemmer import | Install and import from `@orama/stemmers/<language>` |
| `CUSTOM_STOP_WORDS_MUST_BE_FUNCTION_OR_ARRAY` | Invalid stopWords format | Provide array of strings or import from `@orama/stopwords` |

The `SUPPORTED_LANGUAGES` constant at [packages/orama/src/errors.ts:1]() contains the canonical list of supported language codes, which is used to generate helpful error messages when an unsupported language is requested.

**Sources**: [packages/orama/src/errors.ts:1-14]()

## Package Architecture

Text analysis capabilities are distributed across three npm packages:

```mermaid
graph TB
    Core["@orama/orama<br/>(Core Package)<br/>Default tokenizer only"]
    
    Stemmers["@orama/stemmers<br/>28 language stemmers<br/>Import: '@orama/stemmers/english'"]
    
    Stopwords["@orama/stopwords<br/>30 language stopword lists<br/>Import: '@orama/stopwords/english'"]
    
    Tokenizers["@orama/tokenizers<br/>CJK tokenizers<br/>Import: '@orama/tokenizers/japanese'"]
    
    User["User Application"]
    
    User --> Core
    User -.optional.-> Stemmers
    User -.optional.-> Stopwords
    User -.optional.-> Tokenizers
    
    Core -.uses if provided.-> Stemmers
    Core -.uses if provided.-> Stopwords
    Core -.uses if provided.-> Tokenizers
    
    style Core fill:#e8e8e8,stroke:#333,stroke-width:2px
```

This architecture keeps the core package small (under 2kb minified) while providing extensive language support through optional dependencies. Users only pay the bundle-size cost for languages they actually use.

**Package Exports**:
- `@orama/stemmers/<language>`: Named export `stemmer` function and `language` code
- `@orama/stopwords/<language>`: Named export `stopwords` string array  
- `@orama/tokenizers/<language>`: Default export `createTokenizer()` async function

Each package is tree-shakable, allowing bundlers to include only the specific language modules imported by the application.

**Sources**: [packages/stemmers/package.json:1-188](), [packages/stopwords/package.json:1-204](), Diagram 1 and Diagram 6 from high-level architecture

## Performance Characteristics

Text analysis performance varies by configuration:

| Configuration | Insert Performance | Search Performance | Memory Overhead |
|---------------|-------------------|-------------------|-----------------|
| Default (no stemming) | Fastest | Fast | Minimal |
| Stemming + Stopwords | Moderate | Fast | Low (stemmer algorithm only) |
| CJK Tokenizers | Slower | Moderate | High (dictionary data structures) |

**Performance Notes**:
- Stemming algorithms (Porter, Snowball) are algorithmic and do not require dictionary lookups
- Stopword removal is a simple set membership check
- CJK tokenizers (Kuromoji for Japanese, Jieba for Mandarin) load large dictionaries and perform morphological analysis, which is computationally intensive
- All tokenization happens synchronously on the main thread

For high-throughput scenarios, consider:
1. Using default tokenization without stemming when acceptable
2. Pre-tokenizing documents before insertion in worker threads
3. Caching tokenized queries for frequently-searched terms

**Sources**: Diagram 6 from high-level architecture, [packages/stemmers/README.md:1-59]()

## Integration with Search Modes

Text analysis applies only to full-text and hybrid search modes:

```mermaid
graph LR
    SearchMode["Search Mode"]
    
    FullText["mode: 'fulltext'<br/>Uses tokenization<br/>Applies stemming/stopwords"]
    
    Vector["mode: 'vector'<br/>No tokenization<br/>Uses embeddings directly"]
    
    Hybrid["mode: 'hybrid'<br/>Tokenization for text component<br/>Embeddings for vector component"]
    
    SearchMode --> FullText
    SearchMode --> Vector
    SearchMode --> Hybrid
    
    FullText --> TextAnalysis["Text Analysis Pipeline"]
    Hybrid --> TextAnalysis
    Vector --> NoTextAnalysis["Bypasses Text Analysis"]
    
    style TextAnalysis fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Mode-Specific Behavior**:
- **Full-Text Mode**: Query `term` field is tokenized and matched against the index
- **Vector Mode**: Query `vector.value` field bypasses tokenization entirely
- **Hybrid Mode**: Both `term` (tokenized) and `vector.value` (untokenized) are used, with results merged according to `hybridWeights`

For vector and hybrid search, text analysis may still occur if using the `@orama/plugin-embeddings` or `@orama/plugin-secure-proxy` plugins to automatically generate embeddings from text. However, the generated embeddings are not subject to stemming or stopword removal—these operations apply only to the full-text component of hybrid search.

**Sources**: [README.md:135-171](), Diagram 3 from high-level architecture

---

**Related Documentation**:
- For tokenization implementation details, see [Tokenization](#4.1)
- For stemming algorithms and language-specific configuration, see [Stemming](#4.2)
- For stopword lists and removal logic, see [Stop Words](#4.3)
- For CJK language tokenizers, see [CJK Language Support](#4.4)

---


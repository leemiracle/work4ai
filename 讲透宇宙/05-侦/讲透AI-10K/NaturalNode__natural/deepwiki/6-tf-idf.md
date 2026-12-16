<!-- source: DeepWiki mcp.deepwiki.com · repo NaturalNode/natural · page 6 TF-IDF · fetched 2026-11-19 -->

# TF-IDF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/natural/tfidf/tfidf.js](lib/natural/tfidf/tfidf.js)
- [rollup.config.mjs](rollup.config.mjs)
- [spec/test_data/tfidf_teststopwords.txt](spec/test_data/tfidf_teststopwords.txt)
- [spec/tfidf_spec.ts](spec/tfidf_spec.ts)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document explains the Term Frequency-Inverse Document Frequency (TF-IDF) implementation in the natural.js library. TF-IDF is a statistical measure used to evaluate the importance of a word in a document relative to a collection of documents (corpus). It's commonly used in information retrieval, text mining, and keyword extraction.

For related text analysis techniques, see [N-grams](#7) and [Classifiers](#4).

## Conceptual Overview

TF-IDF combines two metrics:

1. **Term Frequency (TF)**: How frequently a term appears in a document
2. **Inverse Document Frequency (IDF)**: How rare a term is across all documents in the corpus

The formula is: TF-IDF = TF × IDF

### TF-IDF Calculation Process

```mermaid
flowchart TD
    A["Document Text"] --> B["Tokenization"]
    B --> C["Term Frequency Calculation"]
    D["Document Collection"] --> E["IDF Calculation"]
    C --> F["TF-IDF Calculation"]
    E --> F
    F --> G["Term Ranking"]
```

Sources: [lib/natural/tfidf/tfidf.js:78-244]()

## Architecture and Implementation

The TF-IDF functionality in natural.js is implemented in the `TfIdf` class, which manages documents and provides methods to calculate TF-IDF scores.

```mermaid
classDiagram
    class TfIdf {
        +documents: Array
        +_idfCache: Object
        +constructor(deserialized)
        +static tf(term, document)
        +idf(term, force)
        +addDocument(document, key, restoreCache)
        +removeDocument(key)
        +addFileSync(path, encoding, key, restoreCache)
        +tfidf(terms, d)
        +listTerms(d)
        +tfidfs(terms, callback)
        +setTokenizer(t)
        +setStopwords(customStopwords)
    }
```

The implementation uses:
- A document collection stored as an array of term frequency maps
- A caching mechanism for IDF values to improve performance
- A default tokenizer (WordTokenizer) that can be customized
- Optional stopword filtering

Sources: [lib/natural/tfidf/tfidf.js:78-244]()

### Document Representation

Documents are stored as JavaScript objects where:
- Keys are terms
- Values are term frequencies
- A special `__key` property stores the document identifier

```mermaid
flowchart TD
    A["Raw Document"] --> B{"Is String?"}
    B -->|"Yes"| C["Tokenize"]
    B -->|"No"| D{"Is Array?"}
    C --> E["Filter Stopwords"]
    D -->|"Yes"| E
    D -->|"No"| F["Use As Document"]
    E --> G["Build Frequency Map"]
    G --> H["document = {term1: freq1, term2: freq2, __key: id}"]
```

Sources: [lib/natural/tfidf/tfidf.js:30-52]()

## Core API Methods

### Term Frequency (TF)

Term frequency is implemented as a static method that returns the count of a term in a document:

```javascript
static tf(term, document) {
    return document[term] ? document[term] : 0;
}
```

Sources: [lib/natural/tfidf/tfidf.js:88-90]()

### Inverse Document Frequency (IDF)

IDF is calculated using the formula: 1 + log(N / (1 + n)), where:
- N = total number of documents
- n = number of documents containing the term

The implementation includes caching for performance:

```javascript
idf(term, force) {
    if (this._idfCache[term] && force !== true) {
        return this._idfCache[term];
    }
    
    const docsWithTerm = this.documents.reduce(function(count, document) {
        return count + (documentHasTerm(term, document) ? 1 : 0);
    }, 0);
    
    const idf = 1 + Math.log((this.documents.length) / (1 + docsWithTerm));
    
    this._idfCache[term] = idf;
    return idf;
}
```

Sources: [lib/natural/tfidf/tfidf.js:94-113]()

### TF-IDF Calculation

The `tfidf` method calculates the TF-IDF score for terms in a specific document:

```javascript
tfidf(terms, d) {
    // Tokenize terms if not already an array
    if (!_.isArray(terms)) {
        terms = tokenizer.tokenize(terms.toString().toLowerCase());
    }
    
    // Calculate TF-IDF sum for all terms
    return terms.reduce(function(value, term) {
        let idf = _this.idf(term);
        return value + (TfIdf.tf(term, _this.documents[d]) * idf);
    }, 0.0);
}
```

Sources: [lib/natural/tfidf/tfidf.js:176-188]()

## Using the TF-IDF Module

### Basic Document Management

```javascript
const { TfIdf } = require('natural');
const tfidf = new TfIdf();

// Add documents
tfidf.addDocument('this document is about node.js');
tfidf.addDocument('this document is about ruby programming');

// Add document with key
tfidf.addDocument('this document is about javascript', 'js-doc');

// Add document from file
tfidf.addFileSync('document.txt', 'utf8', 'file-doc');

// Remove document
tfidf.removeDocument('js-doc');
```

Sources: [lib/natural/tfidf/tfidf.js:117-152]()

### Analyzing Documents

```javascript
// Get TF-IDF score for a term in a document
const score = tfidf.tfidf('node', 0);  // Score for 'node' in document 0

// Get TF-IDF scores across all documents
tfidf.tfidfs('node', function(docIndex, score, key) {
    console.log(`Document ${key} has score ${score}`);
});

// List terms in a document by TF-IDF score
const terms = tfidf.listTerms(0);  // For document at index 0
terms.forEach(term => {
    console.log(`${term.term}: TF=${term.tf}, IDF=${term.idf}, TF-IDF=${term.tfidf}`);
});
```

Sources: [lib/natural/tfidf/tfidf.js:176-207]()

## Customization Options

### Custom Tokenizers

You can use custom tokenizers for different languages or specific needs:

```javascript
const { TfIdf, TreebankWordTokenizer } = require('natural');
const tfidf = new TfIdf();
tfidf.setTokenizer(new TreebankWordTokenizer());
```

Sources: [lib/natural/tfidf/tfidf.js:222-225]()

### Custom Stopwords

Stopwords are common words that are filtered out during document processing:

```javascript
tfidf.setStopwords(['and', 'the', 'is', 'a', 'an']);
```

Sources: [lib/natural/tfidf/tfidf.js:228-243]()

## Implementation Workflow

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant TfIdf as "TfIdf Class"
    participant TokenizerModule as "WordTokenizer"
    participant DocumentBuilder as "buildDocument Function"
    
    Client->>TfIdf: "new TfIdf()"
    Client->>TfIdf: "addDocument(text, key)"
    TfIdf->>TokenizerModule: "tokenize(text)"
    TokenizerModule-->>TfIdf: "tokens"
    TfIdf->>DocumentBuilder: "buildDocument(tokens, key)"
    DocumentBuilder-->>TfIdf: "document object"
    TfIdf->>TfIdf: "store document"
    TfIdf->>TfIdf: "clear _idfCache"
    
    Client->>TfIdf: "tfidf(term, docIndex)"
    TfIdf->>TfIdf: "calculate tf(term, document)"
    TfIdf->>TfIdf: "calculate idf(term)"
    TfIdf-->>Client: "tf-idf score"
    
    Client->>TfIdf: "listTerms(docIndex)"
    TfIdf->>TfIdf: "calculate tf-idf for all terms"
    TfIdf->>TfIdf: "sort terms by tf-idf"
    TfIdf-->>Client: "sorted term list"
```

Sources: [lib/natural/tfidf/tfidf.js:30-52](), [lib/natural/tfidf/tfidf.js:117-133](), [lib/natural/tfidf/tfidf.js:176-207]()

## Integration with Other Natural.js Modules

TF-IDF works with other natural.js modules to form complete text analysis pipelines:

```mermaid
flowchart TD
    A["Raw Text"] --> B["Tokenizers Module"]
    B --> C["TF-IDF Module"]
    D["Stemmers Module"] --> C
    C --> E["Classifiers Module"]
    C --> F["N-grams Module"]
    
    subgraph "Integration Examples"
        G["tokenize → stem → tf-idf → classify"]
        H["tokenize → tf-idf → extract keywords"]
        I["n-grams → tf-idf → rank phrases"]
    end
```

Sources: [lib/natural/tfidf/tfidf.js:23-26]()

## Performance Considerations

The TF-IDF implementation includes several optimizations:

1. **IDF Caching**: IDF values are cached to avoid recalculation
2. **Lazy Computation**: IDF values are only calculated when needed
3. **Document Key Management**: Documents can be identified by keys for easier reference

When working with large document collections:
- Consider using pre-tokenized documents
- Use the `restoreCache` parameter when adding documents incrementally
- Remove unneeded documents to reduce memory usage

Sources: [lib/natural/tfidf/tfidf.js:85](), [lib/natural/tfidf/tfidf.js:94-113](), [lib/natural/tfidf/tfidf.js:117-133]()

## Example Use Cases

### Document Similarity Calculation

```javascript
const { TfIdf } = require('natural');
const tfidf = new TfIdf();

tfidf.addDocument('this document is about node.js', 'doc1');
tfidf.addDocument('this document is about javascript', 'doc2');

// Calculate similarity by comparing TF-IDF vectors
const compareDocuments = (doc1Index, doc2Index) => {
    const terms1 = tfidf.listTerms(doc1Index);
    const terms2 = tfidf.listTerms(doc2Index);
    
    // Find common terms
    const common = terms1.filter(term1 => 
        terms2.some(term2 => term1.term === term2.term)
    );
    
    return common.length / Math.max(terms1.length, terms2.length);
};
```

### Keyword Extraction

```javascript
const { TfIdf } = require('natural');
const tfidf = new TfIdf();

tfidf.addDocument('Natural language processing (NLP) is a field of computer science, artificial intelligence, and linguistics concerned with the interactions between computers and human languages.');

// Extract top 5 keywords
const keywords = tfidf.listTerms(0)
    .slice(0, 5)
    .map(item => item.term);
```

Sources: [lib/natural/tfidf/tfidf.js:190-207]()

## Table: Method Summary

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `addDocument(doc, key, restoreCache)` | Add document to collection | `doc`: document text or tokens<br>`key`: optional identifier<br>`restoreCache`: whether to rebuild cache |
| `removeDocument(key)` | Remove document from collection | `key`: document identifier |
| `tfidf(terms, docIndex)` | Calculate TF-IDF score | `terms`: term or terms to score<br>`docIndex`: document index |
| `tfidfs(terms, callback)` | Calculate TF-IDF across all docs | `terms`: term or terms to score<br>`callback`: function receiving results |
| `listTerms(docIndex)` | List terms by TF-IDF score | `docIndex`: document index |
| `setTokenizer(tokenizer)` | Set custom tokenizer | `tokenizer`: tokenizer instance |
| `setStopwords(stopwords)` | Set custom stopwords | `stopwords`: array of stopwords |

Sources: [lib/natural/tfidf/tfidf.js:78-244]()

---


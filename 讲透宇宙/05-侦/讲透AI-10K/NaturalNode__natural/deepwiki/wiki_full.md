# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/natural/index.js](lib/natural/index.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



Natural.js is a comprehensive natural language processing (NLP) library for Node.js that provides a wide range of text analysis and manipulation capabilities. The library offers tools for various NLP tasks including tokenization, stemming, classification, sentiment analysis, and more, supporting multiple languages with varying degrees of functionality.

This document introduces the purpose, architecture, and main components of the Natural.js library. For specific installation and usage guidelines, see [Installation and Usage](#1.1).

## Purpose and Scope

Natural.js aims to make natural language processing accessible in JavaScript environments by providing a collection of algorithms and utilities commonly used in NLP applications. The library allows developers to:

- Parse and tokenize text into meaningful units
- Reduce words to their base forms through stemming
- Classify text into categories
- Analyze sentiment in text
- Measure similarity between strings
- Extract features from text (TF-IDF, n-grams)
- Access lexical resources like WordNet

Sources: [package.json:2-4](), [README.md:11-11]()

## Library Architecture

Natural.js is organized as a collection of specialized modules, each focusing on specific NLP functionality. The main library file acts as an aggregator that exports all the functionality from individual modules.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Core Structure"
        main["Main Index"]
        tokenize["Tokenizers"]
        stem["Stemmers"]
        classify["Classifiers"]
        distance["String Distance"]
    end

    subgraph "Analysis Tools"
        pos["POS Tagging"]
        sentiment["Sentiment Analysis"]
        tfidf["TF-IDF"]
        ngrams["N-grams"]
    end

    subgraph "Utilities"
        phonetics["Phonetics"]
        inflectors["Inflectors"]
        normalizers["Normalizers"]
        spellcheck["Spellcheck"]
    end

    subgraph "External Integration"
        wordnet["WordNet"]
    end

    main --> tokenize
    main --> stem
    main --> classify
    main --> distance
    main --> pos
    main --> sentiment
    main --> tfidf
    main --> ngrams
    main --> phonetics
    main --> inflectors
    main --> normalizers
    main --> spellcheck
    main --> wordnet

    tokenize --> stem
    tokenize --> pos
    tokenize --> ngrams
    tokenize --> classify
    tokenize --> tfidf

    stem --> classify
    stem --> tfidf
```

Sources: [lib/natural/index.js:35-53](), [package.json:95-124]()

### Module Organization

The Natural.js codebase is organized into specialized modules that are bundled and exposed through a main index file:

```mermaid
flowchart LR
    subgraph "index.js"
        exportMap["buildExportMap()"]
    end

    subgraph "Core Modules"
        tokenizers["tokenizers"]
        stemmers["stemmers"]
        classifiers["classifiers"]
        distance["distance"]
        inflectors["inflectors"]
        ngrams["ngrams"]
        normalizers["normalizers"]
        phonetics["phonetics"]
        analyzers["analyzers"]
        sentiment["sentiment"]
        spellcheck["spellcheck"]
        tfidf["tfidf"]
        brill["brill_pos_tagger"]
        transliterators["transliterators"]
        trie["trie"]
        util["util"]
        wordnet["wordnet"]
    end

    exportMap --> tokenizers
    exportMap --> stemmers
    exportMap --> classifiers
    exportMap --> distance
    exportMap --> inflectors
    exportMap --> ngrams
    exportMap --> normalizers
    exportMap --> phonetics
    exportMap --> analyzers
    exportMap --> sentiment
    exportMap --> spellcheck
    exportMap --> tfidf
    exportMap --> brill
    exportMap --> transliterators
    exportMap --> trie
    exportMap --> util
    exportMap --> wordnet
```

Sources: [lib/natural/index.js:25-33](), [lib/natural/index.js:35-53]()

## Major Components

Natural.js consists of several major component categories that work together to provide comprehensive NLP functionality:

### Text Tokenization

The tokenization subsystem breaks text into meaningful units such as words, sentences, or custom patterns, serving as the foundation for most other NLP processes.

### Stemming and Word Normalization

Stemmers reduce words to their root forms, allowing applications to treat similar words as equivalent. Natural.js includes multiple stemming algorithms for various languages, including Porter and Lancaster stemmers.

### Text Classification

The classification system allows categorizing text into predefined classes using algorithms such as Naive Bayes and Logistic Regression classifiers.

### String Metrics

String distance modules provide algorithms for measuring similarity between strings, useful for spell checking, fuzzy matching, and more.

### Feature Extraction

Components like TF-IDF and N-grams analyze text to extract features that can be used for classification, search, and other applications.

### Language Processing Pipeline

```mermaid
flowchart LR
    rawText["Raw Text"] --> tokenization["Tokenization"]
    tokenization --> stopwords["Stopwords Removal"]
    stopwords --> stemming["Stemming"]
    stemming --> feature["Feature Extraction"]
    
    feature --> classify["Classification"]
    feature --> sentiment["Sentiment Analysis"]
    feature --> pos["POS Tagging"]
    
    subgraph "Optional Processing"
        spellcheck["Spell Checking"]
        normalization["Text Normalization"]
    end
    
    tokenization -.-> spellcheck
    tokenization -.-> normalization
    normalization -.-> stemming
```

Sources: [package.json:95-124]()

## Language Support

Natural.js provides varying levels of support for different languages, with the most comprehensive support for English. The language support varies by component:

| Language | Tokenizers | Stemmers | POS Tagging | Sentiment | Inflectors |
|----------|------------|----------|-------------|-----------|------------|
| English  | ✓          | ✓        | ✓           | ✓         | ✓          |
| French   | ✓          | ✓        | -           | -         | ✓          |
| Spanish  | ✓          | ✓        | -           | -         | -          |
| Russian  | ✓          | ✓        | -           | -         | -          |
| Italian  | ✓          | -        | -           | -         | -          |
| Dutch    | -          | ✓        | -           | -         | -          |
| German   | ✓          | -        | -           | -         | -          |
| Portuguese | ✓        | -        | -           | -         | -          |
| Japanese | ✓          | -        | -           | -         | -          |
| Indonesian | ✓        | ✓        | -           | -         | -          |

Sources: [package.json:95-124]()

## Core Algorithms

Natural.js implements a variety of NLP algorithms across its different modules:

```mermaid
graph TB
    subgraph "Stemming Algorithms"
        porter["Porter Stemmer"]
        lancaster["Lancaster Stemmer"]
        porterStemmerFr["Porter Stemmer FR"]
        porterStemmerRu["Porter Stemmer RU"]
        indonesianStemmer["Indonesian Stemmer"]
    end

    subgraph "Tokenization Algorithms"
        treebank["Treebank Tokenizer"]
        regexp["RegExp Tokenizer"]
        word["Word Tokenizer"]
        aggressive["Aggressive Tokenizer"]
        sentence["Sentence Tokenizer"]
    end

    subgraph "Classification Algorithms"
        bayes["Naive Bayes"]
        logistic["Logistic Regression"]
        maxent["Maximum Entropy"]
    end

    subgraph "String Distance Metrics"
        levenshtein["Levenshtein Distance"]
        jaroWinkler["Jaro-Winkler Distance"]
        diceCoefficient["Dice's Coefficient"]
    end

    subgraph "Phonetic Algorithms"
        soundex["Soundex"]
        metaphone["Metaphone"]
        doubleMetaphone["Double Metaphone"]
    end
```

Sources: [package.json:95-124]()

## System Relationships

The following diagram illustrates how the different components of Natural.js interact with each other and how they can be combined into processing pipelines:

```mermaid
graph TD
    subgraph "Input Processing"
        input["Text Input"]
        tokenizers["Tokenizers"]
        normalizers["Normalizers"]
    end

    subgraph "Word Processing"
        stemmers["Stemmers"]
        inflectors["Inflectors"]
        phonetics["Phonetics"]
    end

    subgraph "Analysis"
        tfidf["TF-IDF"]
        ngrams["N-grams"]
        pos["POS Tagging"]
        wordnet["WordNet"]
    end

    subgraph "Applications"
        classifiers["Classifiers"]
        sentiment["Sentiment Analysis"]
        spellcheck["Spell Checking"]
        distance["String Distance"]
    end

    input --> tokenizers
    tokenizers --> normalizers
    normalizers --> stemmers
    normalizers --> inflectors
    normalizers --> phonetics
    
    tokenizers --> ngrams
    tokenizers --> pos
    stemmers --> tfidf
    ngrams --> tfidf
    stemmers --> classifiers
    tfidf --> classifiers
    ngrams --> classifiers
    pos --> classifiers
    
    classifiers --> sentiment
    distance --> spellcheck
    phonetics --> spellcheck
    
    wordnet --> classifiers
    wordnet --> sentiment
```

Sources: [lib/natural/index.js:35-53](), [package.json:95-124]()

## Summary

Natural.js provides a comprehensive suite of natural language processing tools for JavaScript environments. Its modular architecture allows developers to use specific NLP functionality as needed or combine multiple components into complex processing pipelines. The library supports various languages and implements common NLP algorithms, making it a versatile choice for text analysis and processing tasks.

For details on how to install and use the library, see the [Installation and Usage](#1.1) page. For information on the core architecture and internal design, see [Core Architecture](#1.2).

Sources: [package.json:2-4](), [README.md:11-11](), [lib/natural/index.js:35-53]()

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)
- [lib/natural/index.js](lib/natural/index.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides instructions for installing the Natural.js library and explains the basic usage patterns. For information about the overall architecture of the library, see [Core Architecture](#1.2).

## Installation

Natural.js is available as an npm package. You can install it using npm or yarn:

### Using npm

```
npm install natural
```

### Using yarn

```
yarn add natural
```

Sources: [package.json:1-147]()

## Basic Usage

Once installed, you can import Natural.js into your project. There are several ways to import the library depending on your needs.

### Importing the Entire Library

```javascript
// CommonJS
const natural = require('natural');

// ES Modules
import natural from 'natural';
```

### Importing Specific Components

```javascript
// CommonJS
const { PorterStemmer, WordTokenizer } = require('natural');

// ES Modules
import { PorterStemmer, WordTokenizer } from 'natural';
```

Sources: [index.js:23](), [lib/natural/index.js:23-53]()

## Library Structure

The Natural.js library is organized as a collection of modules, each providing specific NLP functionality.

```mermaid
flowchart TD
    subgraph "Entry Point"
        entry["natural (main package)"]
    end
    
    subgraph "Core Components"
        tokenizers["Tokenizers"]
        stemmers["Stemmers"]
        classifiers["Classifiers"]
        distance["String Distance"]
        phonetics["Phonetics"]
        tfidf["TF-IDF"]
        wordnet["WordNet"]
        pos["POS Tagger"]
        ngrams["N-grams"]
        sentiment["Sentiment Analysis"]
        inflectors["Inflectors"]
        normalizers["Normalizers"]
        spellcheck["Spellcheck"]
    end
    
    entry --> tokenizers
    entry --> stemmers
    entry --> classifiers
    entry --> distance
    entry --> phonetics
    entry --> tfidf
    entry --> wordnet
    entry --> pos
    entry --> ngrams
    entry --> sentiment
    entry --> inflectors
    entry --> normalizers
    entry --> spellcheck
```

Sources: [lib/natural/index.js:35-52]()

## Common Usage Patterns

Below are examples of common usage patterns with Natural.js. Each example demonstrates the use of a specific component.

### Tokenization

Tokenization is the process of breaking text into individual words or sentences.

```javascript
const natural = require('natural');
const tokenizer = new natural.WordTokenizer();
console.log(tokenizer.tokenize("Your text to tokenize"));
// Output: [ 'Your', 'text', 'to', 'tokenize' ]
```

### Stemming

Stemming reduces words to their root form.

```javascript
const natural = require('natural');
console.log(natural.PorterStemmer.stem("words"));
// Output: 'word'

// Tokenize and stem in one step
console.log(natural.PorterStemmer.tokenizeAndStem("Tokenize and stem these words"));
// Output: [ 'token', 'and', 'stem', 'these', 'word' ]
```

### Classification

Classify text into categories.

```javascript
const natural = require('natural');
const classifier = new natural.BayesClassifier();

classifier.addDocument('I am feeling happy', 'positive');
classifier.addDocument('What a great day!', 'positive');
classifier.addDocument('I am sad', 'negative');
classifier.addDocument('This is terrible', 'negative');

classifier.train();

console.log(classifier.classify('I feel great today'));
// Output: 'positive'
```

Sources: [lib/natural/index.js:35-52]()

## Typical NLP Workflow

This diagram shows a typical workflow for processing text with Natural.js.

```mermaid
flowchart LR
    text["Raw Text"] --> tokenize["tokenize()"]
    tokenize --> stemming["stem()"]
    tokenize --> stopwords["removeStopWords()"]
    stemming --> features["Feature Extraction"]
    stopwords --> features
    features --> classification["classify()"]
    features --> sentiment["analyzeSentiment()"]
    features --> similarity["calculateSimilarity()"]
    
    subgraph "natural Module"
        tokenize
        stemming
        stopwords
        features
        classification
        sentiment
        similarity
    end
```

Sources: [lib/natural/index.js:35-52]()

## Component-to-File Mapping

This diagram shows how the main components of Natural.js map to the file structure in the codebase.

```mermaid
flowchart TD
    natural["natural (Main Package)"] --> index["lib/natural/index.js"]
    
    index --> tokenizers["lib/natural/tokenizers"]
    index --> stemmers["lib/natural/stemmers"]
    index --> classifiers["lib/natural/classifiers"]
    index --> tfidf["lib/natural/tfidf"]
    index --> wordnet["lib/natural/wordnet"]
    index --> phonetics["lib/natural/phonetics"]
    index --> distance["lib/natural/distance"]
    index --> analyzers["lib/natural/analyzers"]
    index --> sentiment["lib/natural/sentiment"]
    index --> inflectors["lib/natural/inflectors"]
    index --> ngrams["lib/natural/ngrams"]
    index --> brill["lib/natural/brill_pos_tagger"]
    index --> normalizers["lib/natural/normalizers"]
    index --> spellcheck["lib/natural/spellcheck"]
    index --> trie["lib/natural/trie"]
    index --> util["lib/natural/util"]
```

Sources: [lib/natural/index.js:35-52]()

## Language Support

Natural.js supports various languages with different levels of functionality.

| Language   | Tokenization | Stemming | Sentiment Analysis | Stopwords |
|------------|:------------:|:--------:|:------------------:|:---------:|
| English    | ✓            | ✓        | ✓                  | ✓         |
| French     | ✓            | ✓        | -                  | ✓         |
| Russian    | ✓            | ✓        | -                  | ✓         |
| Spanish    | ✓            | ✓        | -                  | ✓         |
| Portuguese | ✓            | ✓        | -                  | ✓         |
| Dutch      | ✓            | ✓        | -                  | ✓         |
| Italian    | ✓            | ✓        | -                  | ✓         |
| German     | ✓            | ✓        | -                  | ✓         |
| Indonesian | ✓            | ✓        | -                  | ✓         |
| Japanese   | ✓            | -        | -                  | -         |

Sources: [package.json:95-125]()

## Example Application

Here's an example of a simple application that uses multiple components of Natural.js:

```javascript
const natural = require('natural');

// Tokenize the input text
const tokenizer = new natural.WordTokenizer();
const tokens = tokenizer.tokenize("Natural language processing is fascinating!");

// Stem the tokens
const stemmedTokens = tokens.map(token => natural.PorterStemmer.stem(token));

// Calculate TF-IDF
const tfidf = new natural.TfIdf();
tfidf.addDocument("Natural language processing is fascinating!");
tfidf.addDocument("Machine learning is related to natural language processing.");

// Find terms similar to "processing"
tfidf.tfidfs("processing", function(i, measure) {
    console.log('document #' + i + ' is ' + measure);
});

// Perform sentiment analysis
const analyzer = new natural.SentimentAnalyzer('English', natural.PorterStemmer, 'afinn');
const sentiment = analyzer.getSentiment(stemmedTokens);
console.log('Sentiment score:', sentiment);
```

Sources: [lib/natural/index.js:35-52]()

## Environment Requirements

Natural.js requires Node.js version 0.4.10 or higher.

Sources: [package.json:10-12]()

## Further Reading

For more detailed information about specific components:

- For information about tokenizers, see [Tokenizers](#2)
- For information about stemmers, see [Stemmers](#3)
- For information about classifiers, see [Classifiers](#4)
- For information about string distance metrics, see [String Distance Metrics](#5)
- For information about TF-IDF, see [TF-IDF](#6)

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/natural/index.js](lib/natural/index.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides an overview of the core architecture of natural.js, explaining how the library is structured, the relationships between its components, and how they work together to provide natural language processing capabilities. For information about specific NLP algorithms and functions, see their dedicated wiki pages such as [Tokenizers](#2), [Stemmers](#3), or [Classifiers](#4).

## Module Organization

The natural.js library is organized as a collection of modular components that are exported through a central index file. Each component handles a specific aspect of natural language processing and can be used independently or in combination with others.

```mermaid
graph TD
    subgraph "Module Structure"
        index["natural/index.js (Main Export File)"]
        
        subgraph "NLP Components"
            tok["tokenizers/ (Text Segmentation)"]
            stem["stemmers/ (Word Reduction)"]
            class["classifiers/ (Text Categorization)"]
            dist["distance/ (String Similarity)"]
            phon["phonetics/ (Sound-based Matching)"]
            tfidf["tfidf/ (Term Weighting)"]
            ngram["ngrams/ (Word Sequences)"]
            pos["brill_pos_tagger/ (Grammar Tagging)"]
            sent["sentiment/ (Opinion Analysis)"]
            infl["inflectors/ (Word Forms)"]
            norm["normalizers/ (Text Standardization)"]
            wnet["wordnet/ (Lexical Database)"]
            util["util/ (Common Functions)"]
        end
        
        index --> tok
        index --> stem
        index --> class
        index --> dist
        index --> phon
        index --> tfidf
        index --> ngram
        index --> pos
        index --> sent
        index --> infl
        index --> norm
        index --> wnet
        index --> util
    end
```

The main entry point is `index.js`, which imports and aggregates exports from all modules using a `buildExportMap` function. This approach allows users to import any component from the main package.

Sources: [lib/natural/index.js:25-33](), [lib/natural/index.js:35-53]()

## Core Components and Responsibilities

Natural.js consists of several core components, each with specific responsibilities in the NLP processing pipeline:

| Component | Primary File | Main Classes/Functions | Responsibility |
|-----------|--------------|------------------------|----------------|
| Tokenizers | tokenizers/ | `WordTokenizer`, `SentenceTokenizer` | Split text into words, sentences, or other units |
| Stemmers | stemmers/ | `PorterStemmer`, `LancasterStemmer` | Reduce words to their root form |
| Classifiers | classifiers/ | `BayesClassifier`, `LogisticRegressionClassifier` | Categorize text based on features |
| Distance Metrics | distance/ | `LevenshteinDistance`, `JaroWinklerDistance` | Calculate similarity between strings |
| TF-IDF | tfidf/ | `TfIdf` | Calculate term frequency-inverse document frequency |
| N-grams | ngrams/ | `NGrams`, `BigramFinder`, `TrigramFinder` | Generate contiguous sequences of words |
| POS Tagger | brill_pos_tagger/ | `BrillPOSTagger`, `RuleSet` | Tag words with their part of speech |
| Sentiment | sentiment/ | `SentimentAnalyzer` | Analyze sentiment of text |
| Inflectors | inflectors/ | `NounInflector`, `PresentVerbInflector` | Handle word variations (plurals, etc.) |
| WordNet | wordnet/ | `WordNet`, `Synset` | Interface with Princeton WordNet database |

Each component is implemented as a module with its own directory containing implementation files and an index file that exports the functionality.

Sources: [lib/natural/index.js:35-53](), [package.json:95-124]()

## Component Interaction Architecture

Natural.js uses a layered architecture where higher-level components often utilize lower-level ones. This design creates a hierarchy of dependencies while maintaining loose coupling between components:

```mermaid
graph TD
    subgraph "Component Interaction"
        app["User Application Code"]
        
        subgraph "Analysis Layer (Higher-Level)"
            bayes["BayesClassifier.classify()"]
            tfidf["TfIdf.tfidfs()"]
            pos["BrillPOSTagger.tag()"]
            sent["SentimentAnalyzer.getSentiment()"]
        end
        
        subgraph "Processing Layer (Mid-Level)"
            ngrams["NGrams.ngrams()"]
            phonetic["DoubleMetaphone.process()"]
            dist["LevenshteinDistance.compare()"]
        end
        
        subgraph "Foundation Layer (Core)"
            tok["WordTokenizer.tokenize()"]
            stem["PorterStemmer.stem()"]
            norm["Normalizer.normalize()"]
        end
        
        app --> bayes
        app --> tfidf
        app --> pos
        app --> sent
        
        bayes --> ngrams
        bayes --> tok
        bayes --> stem
        
        tfidf --> tok
        tfidf --> stem
        
        pos --> tok
        sent --> tok
        
        ngrams --> tok
    end
```

This layered design allows for flexibility in how components are used and combined, while also maintaining separation of concerns.

Sources: [lib/natural/index.js:35-53](), [package.json:95-124]()

## Data Flow Architecture

The typical data flow through natural.js components follows a pipeline pattern, where text is progressively transformed and analyzed:

```mermaid
flowchart LR
    text["Raw Text (String)"] --> tokenizer["WordTokenizer.tokenize() → String Array"]
    tokenizer --> processor["PorterStemmer.stem() → Stemmed Array"]
    processor --> analyzer["TfIdf.addDocument() → Document Vector"]
    analyzer --> result["TfIdf.tfidfs() → Score Array"]
```

For example, a common flow might involve:
1. Tokenizing text using `WordTokenizer.tokenize()`, which converts a string into an array of word tokens
2. Stemming the tokens with `PorterStemmer.stem()`, which reduces each word to its root form
3. Adding the processed text to a `TfIdf` instance with `addDocument()`
4. Computing TF-IDF scores with `tfidfs()`

Many components provide convenience methods that combine multiple steps. For instance, stemmers often have a `tokenizeAndStem` method that combines tokenization and stemming in one call.

Sources: [package.json:95-124]()

## Language Support Architecture

Natural.js implements language support through specialized implementations of core algorithms. For example, stemming algorithms have language-specific variants:

```mermaid
classDiagram
    class Stemmer {
        +stem(token): string
        +tokenizeAndStem(text): string[]
        +addStopWord(word): void
        +removeStopWord(word): void
    }
    
    class PorterStemmer {
        +stem(token): string
        -step1a(token): string
        -step1b(token): string
        -step1c(token): string
        -step2(token): string
        -step3(token): string
        -step4(token): string
        -step5a(token): string
        -step5b(token): string
    }
    
    class PorterStemmerFr {
        +stem(token): string
        +prelude(token): string
        +regions(token): object
        -isVowel(letter): boolean
    }
    
    class PorterStemmerRu {
        +stem(token): string
        -findRV(token): number
        -findR2(token): number
    }
    
    Stemmer <|-- PorterStemmer
    Stemmer <|-- PorterStemmerFr
    Stemmer <|-- PorterStemmerRu
```

This approach allows for language-specific optimizations while maintaining a consistent interface across the library. The most comprehensive support is for English, with various levels of support for other languages such as French, Russian, Spanish, Dutch, and Indonesian.

Sources: [package.json:95-124]()

## Integration with Node.js

Natural.js is designed specifically for Node.js environments, leveraging the Node.js module system for its organization and dependency management:

```mermaid
graph LR
    subgraph "Node.js Application"
        app["Application JavaScript Code"]
        npm["npm Modules"]
        
        subgraph "natural Package"
            main["require('natural')"]
            components["Individual Components"]
        end
        
        app --> main
        app --> components
        npm --> main
    end
```

The package can be installed via npm and then imported into Node.js applications using `require('natural')`. Individual components can also be imported directly for more targeted use.

Sources: [package.json:10-12](), [package.json:126-127]()

## Export Mechanism

Natural.js uses a unique export mechanism that combines all module exports into a single object. This is handled by the `buildExportMap` function:

```javascript
function buildExportMap (modules) {
  const result = {}
  modules.forEach(module => {
    Object.keys(module).forEach(key => {
      result[key] = module[key]
    })
  })
  return result
}
```

The main index file then uses this function to collect and export all the library's components:

```javascript
module.exports = buildExportMap([
  require('./brill_pos_tagger'),
  require('./classifiers'),
  require('./distance'),
  require('./inflectors'),
  require('./ngrams'),
  require('./normalizers'),
  require('./phonetics'),
  require('./analyzers'),
  require('./sentiment'),
  require('./spellcheck'),
  require('./stemmers'),
  require('./tfidf'),
  require('./tokenizers'),
  require('./transliterators'),
  require('./trie'),
  require('./util'),
  require('./wordnet')
])
```

This approach creates a flat namespace for all exports, making it easy to access any component directly from the main import.

Sources: [lib/natural/index.js:25-53]()

## Integration with External Resources

Natural.js integrates with external resources, most notably WordNet, to provide additional functionality:

```mermaid
graph TD
    subgraph "Natural.js WordNet Integration"
        app["User Application Code"]
        wordnet["natural.WordNet Class"]
        
        app --> wordnet
        
        subgraph "WordNet Module Internals"
            lookup["lookup() Method"]
            synsets["Synset Objects"]
            indexer["Index Lookup Tools"]
        end
        
        wordnet --> lookup
        lookup --> synsets
        lookup --> indexer
    end
    
    subgraph "External Dependencies"
        db["wordnet-db npm Package"]
    end
    
    indexer -.-> db
```

The WordNet integration provides capabilities for word relationships, synonyms, antonyms, and other semantic operations using Princeton's WordNet database, which is packaged separately as the `wordnet-db` npm module.

Sources: [package.json:13-28]()

## Concurrency and Execution Model

Natural.js follows Node.js's asynchronous, single-threaded execution model. Most operations are synchronous, making the library straightforward to use in sequential code. However, some components, particularly those involving external resources like WordNet, provide asynchronous interfaces to prevent blocking the event loop during I/O operations.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Natural as "natural.js Library"
    participant WordNetDB as "WordNet Database"
    
    App->>Natural: synchronous operations (tokenize, stem, etc.)
    Natural-->>App: immediate results
    
    App->>Natural: wordnet.lookup('word', callback)
    Natural->>WordNetDB: database lookup (async)
    WordNetDB-->>Natural: return results
    Natural-->>App: invoke callback with results
```

This model ensures that the library can be used efficiently in both simple scripts and complex web applications.

Sources: [package.json:10-12]()

## Extensibility

Natural.js is designed to be extensible, allowing developers to create custom implementations of its components. Common extension patterns include:

1. Extending base classes to create specialized implementations
2. Implementing interfaces compatible with existing components
3. Creating new modules that follow the library's architectural patterns

For example, to create a custom stemmer for a new language, one could extend the base `Stemmer` class and implement the required `stem` method with language-specific logic.

Sources: [package.json:95-124]()

## Conclusion

The core architecture of natural.js is built around modular, independent components organized in a layered structure. Each component focuses on a specific NLP task, and they can be used individually or combined to create powerful text processing pipelines. The library's design emphasizes flexibility and extensibility while providing a consistent interface across its various modules.

The architecture enables natural.js to support multiple languages and provide a comprehensive set of NLP capabilities within the Node.js ecosystem. Its modular design also allows for easy extension and customization to meet specific application requirements.

Sources: [lib/natural/index.js:35-53](), [package.json:95-124]()

---

# Page: Tokenizers

# Tokenizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tokenizer/testSentenceTokenizer.js](examples/tokenizer/testSentenceTokenizer.js)
- [lib/natural/stemmers/porter_stemmer_nl.js](lib/natural/stemmers/porter_stemmer_nl.js)
- [lib/natural/stemmers/stemmer_nl.js](lib/natural/stemmers/stemmer_nl.js)
- [lib/natural/tfidf/index.d.ts](lib/natural/tfidf/index.d.ts)
- [lib/natural/tokenizers/aggressive_tokenizer.js](lib/natural/tokenizers/aggressive_tokenizer.js)
- [lib/natural/tokenizers/index.d.ts](lib/natural/tokenizers/index.d.ts)
- [lib/natural/tokenizers/index.js](lib/natural/tokenizers/index.js)
- [lib/natural/tokenizers/regexp_tokenizer.js](lib/natural/tokenizers/regexp_tokenizer.js)
- [lib/natural/tokenizers/sentence_tokenizer.js](lib/natural/tokenizers/sentence_tokenizer.js)
- [lib/natural/tokenizers/sentence_tokenizer_deprecated.js](lib/natural/tokenizers/sentence_tokenizer_deprecated.js)
- [lib/natural/tokenizers/treebank_word_tokenizer.js](lib/natural/tokenizers/treebank_word_tokenizer.js)
- [lib/natural/util/abbreviations_en.js](lib/natural/util/abbreviations_en.js)
- [lib/natural/util/index.js](lib/natural/util/index.js)
- [lib/natural/util/storage/index.js](lib/natural/util/storage/index.js)
- [spec/sentence_tokenizer_spec.ts](spec/sentence_tokenizer_spec.ts)

</details>



This document details the tokenizers available in the natural.js library. Tokenizers are fundamental components that break text into smaller units (tokens) such as words or sentences, serving as the foundation for most natural language processing tasks. For stemming algorithms that reduce words to their root forms, see [Stemmers](#3).

## Tokenizer Architecture

The natural.js library provides a diverse set of tokenizers organized in a hierarchical structure. All tokenizers extend a base `Tokenizer` class and are specialized for different tokenization strategies and languages.

### Tokenizer Class Hierarchy

```mermaid
classDiagram
    class Tokenizer {
        +trim(array)
    }
    
    class RegexpTokenizer {
        +constructor(options)
        +tokenize(text)
        -_pattern
        -_gaps
        -discardEmpty
    }
    
    class AggressiveTokenizer {
        +tokenize(text)
    }
    
    class SentenceTokenizer {
        +constructor(abbreviations)
        +tokenize(text)
        -replacementMap
        -delimiterMap
    }
    
    class TreebankWordTokenizer {
        +tokenize(text)
    }
    
    class WordTokenizer {
        +constructor(options)
        -_pattern
    }
    
    class WordPunctTokenizer {
        +constructor(options)
        -_pattern
    }
    
    class OrthographyTokenizer {
        +constructor(options)
        +tokenize(text)
        -tokenizer
    }
    
    class LanguageSpecificTokenizers {
        +tokenize(text)
    }
    
    Tokenizer <|-- RegexpTokenizer
    Tokenizer <|-- AggressiveTokenizer
    Tokenizer <|-- SentenceTokenizer
    Tokenizer <|-- TreebankWordTokenizer
    
    RegexpTokenizer <|-- WordTokenizer
    RegexpTokenizer <|-- WordPunctTokenizer
    RegexpTokenizer <|-- OrthographyTokenizer
    
    AggressiveTokenizer <|-- LanguageSpecificTokenizers
```

Sources: [lib/natural/tokenizers/index.d.ts:23-141](), [lib/natural/tokenizers/regexp_tokenizer.js:30-57](), [lib/natural/tokenizers/aggressive_tokenizer.js:27-38](), [lib/natural/tokenizers/sentence_tokenizer.js:43-195](), [lib/natural/tokenizers/treebank_word_tokenizer.js:45-72]()

## Core Tokenizers

The library provides several core tokenizer types, each optimized for specific tokenization tasks.

### Regular Expression Tokenizers

These tokenizers use regular expressions to split text into tokens.

#### RegexpTokenizer

The base regular expression tokenizer that allows configurable patterns and options.

```javascript
// Split on whitespace
const regexpTokenizer = new natural.RegexpTokenizer({pattern: /\s+/});
regexpTokenizer.tokenize("hello world");  // ["hello", "world"]

// Match tokens (gaps=false)
const matchTokenizer = new natural.RegexpTokenizer({pattern: /[A-Za-z]+/, gaps: false});
matchTokenizer.tokenize("hello 123 world!");  // ["hello", "world"]
```

Key options:
- `pattern`: The regular expression pattern to use
- `gaps`: When `true` (default), splits on the pattern; when `false`, matches the pattern
- `discardEmpty`: When `true` (default), removes empty tokens

Sources: [lib/natural/tokenizers/regexp_tokenizer.js:30-57]()

#### WordTokenizer

A specialized RegexpTokenizer that splits on non-alphanumeric characters.

```javascript
const wordTokenizer = new natural.WordTokenizer();
wordTokenizer.tokenize("Hello, world! 123");  // ["Hello", "world", "123"]
```

Sources: [lib/natural/tokenizers/regexp_tokenizer.js:90-95]()

#### WordPunctTokenizer

Tokenizes both words and punctuation separately.

```javascript
const wordPunctTokenizer = new natural.WordPunctTokenizer();
wordPunctTokenizer.tokenize("Hello, world!");  // ["Hello", ",", "world", "!"]
```

Sources: [lib/natural/tokenizers/regexp_tokenizer.js:107-117]()

### Aggressive Tokenizer

A simple but effective tokenizer that splits text on any non-word character. Words may contain hyphens, single quotes, and slashes.

```javascript
const aggressiveTokenizer = new natural.AggressiveTokenizer();
aggressiveTokenizer.tokenize("Don't break on apostrophes or hyphens like web-based");
// ["Don't", "break", "on", "apostrophes", "or", "hyphens", "like", "web-based"]
```

Sources: [lib/natural/tokenizers/aggressive_tokenizer.js:27-38]()

### TreebankWordTokenizer

Implements the Penn Treebank tokenization rules, with special handling for contractions and punctuation.

```javascript
const treebankTokenizer = new natural.TreebankWordTokenizer();
treebankTokenizer.tokenize("I can't go, but I'll try.");
// ["I", "ca", "n't", "go", ",", "but", "I", "'ll", "try", "."]
```

Sources: [lib/natural/tokenizers/treebank_word_tokenizer.js:45-72]()

### SentenceTokenizer

Splits text into sentences, handling edge cases like abbreviations, URLs, quoted text, and punctuation.

```javascript
const abbreviations = natural.abbreviations;  // Built-in English abbreviations
const sentenceTokenizer = new natural.SentenceTokenizer(abbreviations);
sentenceTokenizer.tokenize("Dr. Smith visited Washington D.C. He met with Mr. Johnson.");
// ["Dr. Smith visited Washington D.C.", "He met with Mr. Johnson."]
```

Key features:
- Handles abbreviations to avoid false sentence breaks
- Processes URLs and email addresses properly
- Preserves quotation marks and brackets
- Handles ellipses and multiple punctuation marks

Sources: [lib/natural/tokenizers/sentence_tokenizer.js:43-195](), [lib/natural/util/abbreviations_en.js:1-28]()

## Tokenization Process

The following diagram illustrates the typical tokenization process in the natural.js library:

```mermaid
flowchart TD
    A["Input Text"] --> B["Preprocess Text"]
    B --> C["Apply Tokenization Rules"]
    C --> D["Post-process Tokens"]
    D --> E["Return Token Array"]
    
    subgraph "Preprocessing"
        B1["Handle special cases\n(URLs, abbreviations)"]
        B2["Replace/escape characters"]
    end
    
    subgraph "Tokenization Rules"
        C1["RegExp Pattern Matching"]
        C2["Sentence Boundary Detection"]
        C3["Word Boundary Detection"]
    end
    
    subgraph "Post-processing"
        D1["Remove empty tokens"]
        D2["Revert placeholders"]
        D3["Trim whitespace"]
    end
    
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    C --> C3
    D --> D1
    D --> D2
    D --> D3
```

Sources: [lib/natural/tokenizers/sentence_tokenizer.js:147-194](), [lib/natural/tokenizers/regexp_tokenizer.js:45-53]()

## Sentence Tokenization Process

The sentence tokenizer employs a sophisticated multi-phase process to correctly identify sentence boundaries:

```mermaid
flowchart TD
    input["Input Text"] --> phase1["Phase 1: Replace Abbreviations"]
    phase1 --> phase2["Phase 2: Replace URIs with Placeholders"]
    phase2 --> phase3["Phase 3: Replace Numbers with Placeholders"]
    phase3 --> phase4["Phase 4: Replace Delimiters with Placeholders"]
    phase4 --> phase5["Phase 5: Split on Delimiter Placeholders"]
    phase5 --> phase6["Phase 6: Revert All Placeholders"]
    phase6 --> phase7["Phase 7: Trim Empty Sentences"]
    phase7 --> phase8["Phase 8: Trim Whitespace from Sentences"]
    phase8 --> output["Final Sentence Array"]
```

Sources: [lib/natural/tokenizers/sentence_tokenizer.js:147-194]()

## Language Support

The library provides language-specific tokenizers optimized for various languages:

| Language | Tokenizer Class | Features |
|----------|-----------------|----------|
| English | `AggressiveTokenizer` | General purpose English tokenization |
| Dutch | `AggressiveTokenizerNl` | Dutch-specific tokenization |
| French | `AggressiveTokenizerFr` | French-specific tokenization |
| German | `AggressiveTokenizerDe` | German-specific tokenization |
| Russian | `AggressiveTokenizerRu` | Russian-specific tokenization, Cyrillic support |
| Spanish | `AggressiveTokenizerEs` | Spanish-specific tokenization |
| Italian | `AggressiveTokenizerIt` | Italian-specific tokenization |
| Portuguese | `AggressiveTokenizerPt` | Portuguese-specific tokenization |
| Norwegian | `AggressiveTokenizerNo` | Norwegian-specific tokenization |
| Swedish | `AggressiveTokenizerSv` | Swedish-specific tokenization |
| Vietnamese | `AggressiveTokenizerVi` | Vietnamese-specific tokenization |
| Indonesian | `AggressiveTokenizerId` | Indonesian-specific tokenization |
| Hindi | `AggressiveTokenizerHi` | Hindi-specific tokenization |
| Ukrainian | `AggressiveTokenizerUk` | Ukrainian-specific tokenization, Cyrillic support |
| Japanese | `TokenizerJa` | Japanese-specific tokenization |

Sources: [lib/natural/tokenizers/index.js:25-48](), [lib/natural/tokenizers/index.d.ts:27-135]()

## Orthography Tokenizer

The `OrthographyTokenizer` uses language-specific orthography patterns to tokenize text:

```javascript
const orthoTokenizer = new natural.OrthographyTokenizer({ language: 'en' });
orthoTokenizer.tokenize("Hello, world!");
```

Sources: [lib/natural/tokenizers/regexp_tokenizer.js:61-78]()

## Integration with Other Components

Tokenizers are foundational components used by many other parts of the natural.js library:

```mermaid
flowchart LR
    subgraph "Tokenizers"
        wordTokenizers["Word Tokenizers"]
        sentenceTokenizers["Sentence Tokenizers"]
    end
    
    subgraph "Consumers"
        stemmers["Stemmers"]
        tfidf["TF-IDF"]
        ngrams["N-grams"]
        classifiers["Classifiers"]
        pos["POS Tagging"]
        sentiment["Sentiment Analysis"]
    end
    
    wordTokenizers --> stemmers
    wordTokenizers --> tfidf
    wordTokenizers --> ngrams
    wordTokenizers --> classifiers
    wordTokenizers --> pos
    wordTokenizers --> sentiment
    
    sentenceTokenizers --> pos
```

Sources: [lib/natural/stemmers/stemmer_nl.js:36-46](), [lib/natural/tfidf/index.d.ts:43-52]()

## Common Usage Patterns

### Basic Word Tokenization

```javascript
const { WordTokenizer } = require('natural');
const tokenizer = new WordTokenizer();
const tokens = tokenizer.tokenize("Your text to tokenize");
```

### Sentence Tokenization with Custom Abbreviations

```javascript
const { SentenceTokenizer } = require('natural');
const myAbbreviations = ['Dr.', 'Mr.', 'Mrs.', 'Inc.'];
const tokenizer = new SentenceTokenizer(myAbbreviations);
const sentences = tokenizer.tokenize("Dr. Smith works at Acme, Inc. He likes his job.");
```

### Language-Specific Tokenization

```javascript
const { AggressiveTokenizerFr } = require('natural');
const tokenizer = new AggressiveTokenizerFr();
const tokens = tokenizer.tokenize("Le texte français à tokeniser");
```

## Implementation Considerations

- **Memory Usage**: The `SentenceTokenizer` creates replacement maps for special entities like URLs and abbreviations, which could affect memory usage with very large texts.
  
- **Performance**: The aggressive tokenizers tend to be faster as they use simpler splitting patterns, while the sentence tokenizer and treebank tokenizer perform more complex processing.
  
- **Language Support**: When working with non-English text, use the language-specific tokenizers for better results.

- **Integration**: While tokenizers can be used independently, they are often used as the first step in a natural language processing pipeline.

---

# Page: Stemmers

# Stemmers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/natural/stemmers/porter_stemmer_ru.js](lib/natural/stemmers/porter_stemmer_ru.js)
- [lib/natural/stemmers/stemmer.js](lib/natural/stemmers/stemmer.js)
- [lib/natural/stemmers/stemmer_ru.js](lib/natural/stemmers/stemmer_ru.js)
- [lib/natural/tokenizers/aggressive_tokenizer_ru.js](lib/natural/tokenizers/aggressive_tokenizer_ru.js)
- [lib/natural/tokenizers/tokenizer.js](lib/natural/tokenizers/tokenizer.js)
- [lib/natural/util/stopwords_ru.js](lib/natural/util/stopwords_ru.js)

</details>



## Purpose and Scope

This document describes the stemming functionality provided by the natural.js library. Stemmers reduce words to their root forms, removing suffixes and prefixes to obtain the word stem. This process is essential for text analysis tasks such as search, classification, and clustering, as it normalizes different forms of the same word.

For information about tokenizing text before stemming, see [Tokenizers](#2).

## Overview of Stemming

Stemming algorithms normalize words by removing inflectional endings and sometimes derivational suffixes. For example, the words "fishing", "fished", and "fisher" would all be reduced to the stem "fish". This allows NLP applications to treat different forms of a word as a single item.

```mermaid
flowchart LR
    subgraph "Text Processing"
        rawText["Raw Text"] --> tokenization
        tokenization["Tokenization"] --> stemming
        stemming["Stemming"] --> analysis["Further Analysis"]
    end
    
    subgraph "Example Transformations"
        words["'running', 'runs', 'ran'"] --> stems["'run'"]
        fishing["'fishing', 'fished', 'fisher'"] --> fish["'fish'"]
    end
```

Sources: [lib/natural/stemmers/stemmer.js:31-33](), [lib/natural/stemmers/porter_stemmer_ru.js:112-153]()

## Stemmer Architecture

The natural.js library provides a base `Stemmer` class that defines common stemming functionality, with language-specific implementations extending this base. Stemmers can also handle stopwords (common words like "the", "and", etc.) by filtering them out during processing.

```mermaid
classDiagram
    class Stemmer {
        +stem(token)
        +tokenizeAndStem(text, keepStops)
        +addStopWord(stopWord)
        +addStopWords(stopWords)
        +removeStopWord(stopWord)
        +removeStopWords(stopWords)
    }
    
    class PorterStemmerRu {
        +stem(token)
        -perfectiveGerund(token)
        -adjectival(token)
        -verb(token)
        -noun(token)
        -superlative(token)
        -derivational(token)
    }
    
    class PorterStemmerEn {
        +stem(token)
        -step1a(token)
        -step1b(token)
        -step1c(token)
        -step2(token)
        -step3(token)
        -step4(token)
        -step5a(token)
        -step5b(token)
    }
    
    Stemmer <|-- PorterStemmerRu
    Stemmer <|-- PorterStemmerEn
```

Sources: [lib/natural/stemmers/stemmer.js:28-85](), [lib/natural/stemmers/porter_stemmer_ru.js:27-153](), [lib/natural/stemmers/stemmer_ru.js:28-63]()

## Base Stemmer Implementation

The base stemmer provides common functionality for all language-specific stemmers:

1. A default `stem()` method that returns the token unchanged
2. Methods for managing stopwords (`addStopWord`, `removeStopWord`, etc.)
3. A `tokenizeAndStem()` method that combines tokenization and stemming

```mermaid
flowchart TD
    subgraph "tokenizeAndStem() Process"
        text["Input Text"] --> lowercase["Convert to Lowercase"]
        lowercase --> tokenize["Tokenize Text"]
        tokenize --> filter["Filter Stopwords (Optional)"]
        filter --> stemTokens["Stem Each Token"]
        stemTokens --> result["Return Stemmed Tokens"]
    end
```

Sources: [lib/natural/stemmers/stemmer.js:56-72]()

## Language-Specific Stemmers

Natural.js provides stemming algorithms for various languages. Each implements its own `stem()` method with language-specific rules.

### Russian Porter Stemmer

The Russian Porter Stemmer implements a step-by-step algorithm to handle the morphological complexity of Russian words:

1. Convert to lowercase and replace 'ё' with 'е'
2. Identify word regions based on vowel patterns
3. Apply a sequence of rule-based transformations:
   - Remove reflexive suffixes
   - Remove perfective gerund endings
   - Remove adjectival endings
   - Remove verb endings
   - Remove noun endings
   - Remove superlative endings
   - Remove derivational suffixes

```mermaid
flowchart TD
    token["Input Token"] --> lowercase["Lowercase & Replace 'ё' with 'е'"]
    lowercase --> findRV["Find RV Region"]
    findRV --> perfGerund["Try Perfective Gerund"]
    
    perfGerund -- "if successful" --> finalStep["Final Processing"]
    perfGerund -- "if not successful" --> reflexive["Try Reflexive"]
    
    reflexive --> adjectival["Try Adjectival"]
    adjectival -- "if successful" --> finalStep
    adjectival -- "if not successful" --> verb["Try Verb"]
    
    verb -- "if successful" --> finalStep
    verb -- "if not successful" --> noun["Try Noun"]
    
    noun -- "all cases" --> finalStep
    
    finalStep --> superlative["Remove Superlative"]
    superlative --> cleanup["Final Cleanup"]
    cleanup --> result["Return Stemmed Token"]
```

Sources: [lib/natural/stemmers/porter_stemmer_ru.js:112-153](), [lib/natural/stemmers/porter_stemmer_ru.js:30-110]()

## Using Stemmers

### Basic Stemming

To stem individual words:

```javascript
// Example using Porter Stemmer for Russian
const natural = require('natural');
const PorterStemmerRu = natural.PorterStemmerRu;

console.log(PorterStemmerRu.stem('красивого')); // Output: красив
```

### Tokenizing and Stemming

To tokenize text and stem all words in one operation:

```javascript
const text = 'Это был прекрасный и солнечный день.';
const stemmedWords = PorterStemmerRu.tokenizeAndStem(text);
console.log(stemmedWords); // Output: ["прекрасн", "солнечн", "ден"]
```

By default, `tokenizeAndStem()` removes stopwords. To keep them, pass `true` as the second parameter:

```javascript
const stemmedWithStopwords = PorterStemmerRu.tokenizeAndStem(text, true);
```

Sources: [lib/natural/stemmers/stemmer.js:56-72](), [lib/natural/stemmers/stemmer_ru.js:35-50]()

## Stopwords Management

Stemmers integrate with stopword lists to filter common words that typically don't add meaningful value to text analysis.

### Built-in Stopwords

Each language-specific stemmer uses an appropriate stopword list by default.

### Managing Stopwords

You can add or remove stopwords from the default list:

```javascript
// Add a single stopword
PorterStemmerRu.addStopWord('слово');

// Add multiple stopwords
PorterStemmerRu.addStopWords(['первый', 'второй', 'третий']);

// Remove a stopword
PorterStemmerRu.removeStopWord('слово');

// Remove multiple stopwords
PorterStemmerRu.removeStopWords(['первый', 'второй']);
```

Sources: [lib/natural/stemmers/stemmer.js:35-54](), [lib/natural/util/stopwords_ru.js:27-40]()

## Integration with Tokenizers

Stemmers work closely with tokenizers to break text into individual tokens before stemming. By default, each language-specific stemmer uses a corresponding aggressive tokenizer designed for that language.

```mermaid
flowchart LR
    text["Raw Text"] --> tokenizer["AggressiveTokenizer"]
    tokenizer --> tokens["['token1', 'token2', ...]"]
    tokens --> stemmer["Stemmer.stem()"]
    stemmer --> stems["['stem1', 'stem2', ...]"]
    
    subgraph "Example (Russian)"
        exText["'Я читаю книгу'"] --> exTokenizer["AggressiveTokenizerRu"]
        exTokenizer --> exTokens["['я', 'читаю', 'книгу']"]
        exTokens --> exStemmer["PorterStemmerRu.stem()"]
        exStemmer --> exStems["['я', 'чита', 'книг']"]
    end
```

Sources: [lib/natural/stemmers/stemmer.js:56-72](), [lib/natural/stemmers/stemmer_ru.js:35-50](), [lib/natural/tokenizers/aggressive_tokenizer_ru.js:27-42]()

## System Flow

This diagram illustrates how text flows through the stemming process, and how different components of the natural.js library interact to produce stemmed tokens:

```mermaid
flowchart TD
    subgraph "Input"
        text["Raw Text"]
    end
    
    subgraph "Tokenization"
        tokenizer["Tokenizer"]
        aggressive["AggressiveTokenizer"]
        tokenizer --- aggressive
    end
    
    subgraph "Stemming"
        baseStemmer["Stemmer Base Class"]
        langStemmer["Language-Specific Stemmer"]
        baseStemmer --- langStemmer
    end
    
    subgraph "Stopwords"
        stopwordsList["Stopwords List"]
    end
    
    subgraph "Output"
        stemmedTokens["Stemmed Tokens"]
    end
    
    text --> tokenizer
    tokenizer --> langStemmer
    stopwordsList --> langStemmer
    langStemmer --> stemmedTokens
```

Sources: [lib/natural/stemmers/stemmer.js:28-85](), [lib/natural/stemmers/stemmer_ru.js:28-63](), [lib/natural/tokenizers/tokenizer.js:25-35]()

## Performance Considerations

Stemming can be computationally intensive, especially for large texts. Consider these best practices:

1. Stem words once and store the results if they will be reused
2. When working with large document collections, consider stemming during preprocessing rather than at runtime
3. If exact matching is not required, stemming can significantly improve search performance by reducing the vocabulary size

---

# Page: Language-Specific Stemmers

# Language-Specific Stemmers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/natural/stemmers/indonesian/base_stemmer_id.js](lib/natural/stemmers/indonesian/base_stemmer_id.js)
- [lib/natural/stemmers/indonesian/data/kata-dasar.json](lib/natural/stemmers/indonesian/data/kata-dasar.json)
- [lib/natural/stemmers/indonesian/prefix_rules.js](lib/natural/stemmers/indonesian/prefix_rules.js)
- [lib/natural/stemmers/indonesian/removal.js](lib/natural/stemmers/indonesian/removal.js)
- [lib/natural/stemmers/indonesian/stemmer_id.js](lib/natural/stemmers/indonesian/stemmer_id.js)
- [lib/natural/stemmers/indonesian/suffix_rules.js](lib/natural/stemmers/indonesian/suffix_rules.js)
- [lib/natural/stemmers/porter_stemmer_fr.js](lib/natural/stemmers/porter_stemmer_fr.js)
- [lib/natural/stemmers/stemmer_fr.js](lib/natural/stemmers/stemmer_fr.js)
- [lib/natural/tokenizers/aggressive_tokenizer_id.js](lib/natural/tokenizers/aggressive_tokenizer_id.js)
- [lib/natural/util/stopwords_fr.js](lib/natural/util/stopwords_fr.js)
- [lib/natural/util/stopwords_id.js](lib/natural/util/stopwords_id.js)

</details>



## Purpose and Scope

This document covers the language-specific stemmers implemented in the natural.js library. These stemmers reduce words to their root forms according to the morphological rules of specific languages. Unlike the general stemmers covered in [Stemmers](#3), each language-specific stemmer implements rules tailored to the particular language's morphology and affix patterns.

## Overview

Language-specific stemmers are essential for proper text analysis in non-English languages, where word formation rules can differ significantly from English. The natural.js library currently includes dedicated stemmers for:

- French (Porter algorithm adaptation)
- Indonesian (Sastrawi algorithm adaptation)

These stemmers can be used for search optimization, text classification, and other NLP tasks where reducing words to their stems is beneficial.

### Stemmer Architecture

Below is a diagram showing how language-specific stemmers fit into the natural.js stemming subsystem:

```mermaid
classDiagram
    class BaseStemmer {
        +stem(token)
        +tokenizeAndStem(text, keepStops)
        +addStopWord(stopWord)
        +removeStopWord(stopWord)
    }
    
    class FrenchStemmer {
        +stem(token)
    }
    
    class PorterStemmerFr {
        +stem(token)
        +prelude(token)
        +regions(token)
        -isVowel(letter)
        -endsin(token, suffix)
    }
    
    class IndonesianStemmer {
        +stem(token)
        -stemSingularWord(word)
        -stemPluralWord(word)
        -isPlural(token)
    }
    
    BaseStemmer <|-- FrenchStemmer
    FrenchStemmer <|-- PorterStemmerFr
    BaseStemmer <|-- IndonesianStemmer
```

Sources: [lib/natural/stemmers/porter_stemmer_fr.js:1-366](), [lib/natural/stemmers/stemmer_fr.js:1-64](), [lib/natural/stemmers/indonesian/stemmer_id.js:1-294](), [lib/natural/stemmers/indonesian/base_stemmer_id.js:1-86]()

## French Stemmer

The French Porter Stemmer is an adaptation of the Porter stemming algorithm for the French language. It follows the specification from the Snowball project.

### Usage

```javascript
const natural = require('natural');
const stemmer = natural.PorterStemmerFr;

// Stem a single word
console.log(stemmer.stem('chanter')); // Output: 'chant'

// Tokenize and stem text
console.log(stemmer.tokenizeAndStem('Je chante des chansons')); 
// Output: ['chant', 'chans']
```

### Implementation

The French Porter Stemmer operates through the following steps:

```mermaid
flowchart TD
    A["Input Word"] --> B["Prelude (Character Normalization)"]
    B --> C["Region Identification (R1, R2, RV)"]
    C --> D["Step 1: Remove Standard Suffixes"]
    D --> E["Step 2a/2b: Verb Suffixes"]
    E --> F["Step 3: Handle Y and Ç"]
    F --> G["Step 4: Residual Suffix Removal"]
    G --> H["Step 5: Undoubling"]
    H --> I["Step 6: Unaccent"]
    I --> J["Final Stem"]
```

Sources: [lib/natural/stemmers/porter_stemmer_fr.js:1-366]()

#### Key Features

1. **Prelude Processing**: Normalizes the input word, including special handling for semiconsonants.
   ```javascript
   // e.g., transforms 'y' to uppercase when between vowels
   function prelude(token) {
     // ... processing logic
   }
   ```

2. **Region Identification**: Defines regions R1, R2, and RV where different stemming rules apply.
   ```javascript
   function regions(token) {
     // ... logic to identify regions
     return {
       r1: r1,
       r2: r2,
       rv: rv
     }
   }
   ```

3. **Multi-Step Suffix Removal**: Follows a series of rules to remove suffixes based on their position in the identified regions.
   ```javascript
   // Example of a suffix removal rule
   if ((suf = endsinArr(r2txt, ['ance', 'iqUe', 'isme', 'able', 'iste', 'eux', 'ances', 'iqUes', 'ismes', 'ables', 'istes'])) !== '') {
     token = token.slice(0, -suf.length) // delete
   }
   ```

Sources: [lib/natural/stemmers/porter_stemmer_fr.js:48-257](), [lib/natural/stemmers/porter_stemmer_fr.js:264-307](), [lib/natural/stemmers/porter_stemmer_fr.js:314-340]()

## Indonesian Stemmer

The Indonesian Stemmer (Sastrawi) is a reimplementation of an algorithm specifically designed for the Indonesian language, which has complex prefix-suffix combinations (confixes).

### Usage

```javascript
const natural = require('natural');
const stemmer = natural.StemmerID;

// Stem a single word
console.log(stemmer.stem('memakan')); // Output: 'makan'

// Tokenize and stem text
console.log(stemmer.tokenizeAndStem('Saya sedang memakan nasi'));
// Output: ['saya', 'sedang', 'makan', 'nasi']
```

### Implementation

The Indonesian stemmer handles both singular and plural words, and follows a complex process to remove affixes in the correct order:

```mermaid
flowchart TD
    A["Input Word"] --> B{"Is Plural?"}
    B -->|Yes| C["Split Into Root Words"]
    B -->|No| D["Process Singular Word"]
    C --> E["Stem Each Part"]
    D --> F["Dictionary Lookup"]
    F -->|Found| L["Return Stem"]
    F -->|Not Found| G{"Precedence Adjustment?"}
    G -->|Yes| H["Remove Prefixes First"]
    G -->|No| I["Remove Suffixes First"]
    H --> J["Remove Suffixes"]
    I --> K["Remove Prefixes"]
    J --> M["Dictionary Lookup"]
    K --> M
    M -->|Found| L
    M -->|Not Found| N["ECS Loop: Restore Prefixes"]
    N --> O["Dictionary Lookup"]
    O -->|Found| L
    O -->|Not Found| P["Return Original Word"]
```

Sources: [lib/natural/stemmers/indonesian/stemmer_id.js:46-164]()

#### Key Components

1. **Dictionary-Based**: Uses a dictionary of root words to validate stemming results.
   ```javascript
   function find(word) {
     return dictionary.has(word)
   }
   ```

2. **Plural Word Handling**: Detects and processes plural forms (words with hyphens).
   ```javascript
   function isPlural(token) {
     return token.search('-') !== -1
   }
   
   function stemPluralWord(pluralWord) {
     // ... splitting and processing logic
   }
   ```

3. **Affix Rules**: Implements extensive rules for prefixes and suffixes.
   ```javascript
   // Example of a suffix rule
   SuffixRules.RemoveDerivationalSuffix = function(word) {
     const result = word.replace(/(is|isme|isasi|i|kan|an)$/, '')
     return createResultObject(result, word, 'DS')
   }
   ```

4. **Confix Stripping**: Handles the complex interaction between prefixes and suffixes.
   ```javascript
   // Example of precedence adjustment
   function precedenceAdjustmentSpecification(word) {
     const regexRules = [
       /^be(.*)lah$/,
       /^be(.*)an$/,
       // ... more rules
     ]
     
     for (const i in regexRules) {
       if (word.match(regexRules[i])) {
         return true
       }
     }
     return false
   }
   ```

Sources: [lib/natural/stemmers/indonesian/stemmer_id.js:93-164](), [lib/natural/stemmers/indonesian/prefix_rules.js:41-969](), [lib/natural/stemmers/indonesian/suffix_rules.js:28-62]()

### Indonesian Prefix Rules

The Indonesian stemmer includes a complex system of prefix rules to handle the language's rich morphology:

```mermaid
flowchart TD
    subgraph "Prefix Types"
        direction LR
        P1["be- (berV, ber-)"]
        P2["me- (meng-, mem-, men-)"]
        P3["pe- (peng-, pem-, pen-)"]
        P4["ter- (ter-)"]
        P5["di- (di-)"]
        P6["ke- (ke-)"]
        P7["se- (se-)"]
    end
    
    subgraph "Rule Application Process"
        direction TB
        R1["Apply Prefix Rule"]
        R2["Dictionary Lookup"]
        R3["Try Next Rule"]
        R4["Stem Found"]
        
        R1 --> R2
        R2 -->|Found| R4
        R2 -->|Not Found| R3
        R3 --> R1
    end
```

Sources: [lib/natural/stemmers/indonesian/prefix_rules.js:77-1018]()

## Technical Comparison

The following table compares the key characteristics of the implemented language-specific stemmers:

| Feature | French Porter Stemmer | Indonesian Stemmer |
|---------|----------------------|-------------------|
| Algorithm | Porter adaptation | Sastrawi adaptation |
| Affix Handling | Primarily suffixes | Complex prefixes, suffixes, confixes |
| Validation | Rule-based | Dictionary-based |
| Word Forms | Singular only | Singular and plural |
| Region Analysis | R1, R2, RV regions | N/A |
| Implementation Complexity | Medium | High |

Sources: [lib/natural/stemmers/porter_stemmer_fr.js:1-366](), [lib/natural/stemmers/indonesian/stemmer_id.js:1-294]()

## Integration with Natural.js

Language-specific stemmers integrate with other components of the Natural.js library as shown below:

```mermaid
flowchart TB
    subgraph "Natural.js Core"
        direction LR
        Tokenizers["Tokenizers (language-specific)"]
        Stemmers["Stemmers (base)"]
        StopWords["Stopwords (language-specific)"]
    end
    
    subgraph "Language-Specific Stemmers"
        direction LR
        FStem["FrenchStemmer / PorterStemmerFr"]
        IStem["IndonesianStemmer"]
    end
    
    subgraph "Applications"
        direction LR
        Analysis["Text Analysis"]
        Classification["Classification"]
        Search["Search Optimization"]
    end
    
    Tokenizers -->|provides tokens| FStem
    Tokenizers -->|provides tokens| IStem
    StopWords -->|filters common words| FStem
    StopWords -->|filters common words| IStem
    Stemmers -->|extends| FStem
    Stemmers -->|extends| IStem
    
    FStem -->|provides stems| Analysis
    FStem -->|provides stems| Classification
    FStem -->|provides stems| Search
    IStem -->|provides stems| Analysis
    IStem -->|provides stems| Classification
    IStem -->|provides stems| Search
```

Sources: [lib/natural/stemmers/porter_stemmer_fr.js:30-32](), [lib/natural/stemmers/stemmer_fr.js:25-27](), [lib/natural/stemmers/indonesian/stemmer_id.js:23-43](), [lib/natural/stemmers/indonesian/base_stemmer_id.js:25-27]()

## Extending with New Languages

To add a new language-specific stemmer to Natural.js, you would typically need to:

1. Create a base stemmer that implements the core `stem()` and `tokenizeAndStem()` methods
2. Implement language-specific stemming rules based on linguistic research
3. Optionally provide a language-specific tokenizer and stopwords list
4. Integrate with the main Natural.js package

The existing language-specific stemmers provide templates for both medium-complexity (French) and high-complexity (Indonesian) implementations.

Sources: [lib/natural/stemmers/porter_stemmer_fr.js:1-366](), [lib/natural/stemmers/indonesian/stemmer_id.js:1-294]()

---

# Page: Classifiers

# Classifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/classification/try_events.js](examples/classification/try_events.js)
- [lib/natural/classifiers/bayes_classifier.js](lib/natural/classifiers/bayes_classifier.js)
- [lib/natural/classifiers/classifier.js](lib/natural/classifiers/classifier.js)
- [lib/natural/classifiers/logistic_regression_classifier.js](lib/natural/classifiers/logistic_regression_classifier.js)

</details>



## Purpose and Scope

This page documents the text classification capabilities in the Natural.js library. The classifier system allows you to categorize text into predefined classes - a fundamental NLP task used in sentiment analysis, topic categorization, spam detection, and intent recognition. For related string analysis functionality, see [String Distance Metrics](#5) and [TF-IDF](#6).

## Classifier Architecture Overview

The Natural.js library provides a flexible classification system built around a base `Classifier` class with specific algorithm implementations.

```mermaid
classDiagram
    class Classifier {
        +docs: Array
        +features: Object
        +stemmer: Object
        +addDocument(text, classification)
        +removeDocument(text, classification)
        +textToFeatures(observation)
        +train()
        +classify(observation)
        +getClassifications(observation)
        +save(filename, callback)
        +static load(filename, stemmer, callback)
    }
    
    class BayesClassifier {
        +constructor(stemmer, smoothing)
        +static restore(classifier, stemmer)
        +static load(filename, stemmer, callback)
    }
    
    class LogisticRegressionClassifier {
        +constructor(stemmer)
        +static restore(classifier, stemmer)
        +static load(filename, stemmer, callback)
        +train()
    }
    
    Classifier <|-- BayesClassifier
    Classifier <|-- LogisticRegressionClassifier
```

Sources: [lib/natural/classifiers/classifier.js:30-184](), [lib/natural/classifiers/bayes_classifier.js:28-60](), [lib/natural/classifiers/logistic_regression_classifier.js:28-66]()

## Available Classifier Types

### Bayes Classifier

The Bayes Classifier implements a Naive Bayes algorithm for text classification. It's based on applying Bayes' theorem with the "naive" assumption of conditional independence between features (words). Key characteristics:

- Probabilistic classification model
- Optional smoothing parameter to handle unseen features
- Works well even with relatively small training datasets
- Simple and computationally efficient

```javascript
const BayesClassifier = require('natural').BayesClassifier;
const classifier = new BayesClassifier();
// Optional smoothing parameter
// const classifier = new BayesClassifier(null, 1.0);
```

Sources: [lib/natural/classifiers/bayes_classifier.js:28-60]()

### Logistic Regression Classifier

The Logistic Regression Classifier implements a statistical model that uses a logistic function to model the probability of a certain class. Key characteristics:

- Linear model with logistic function for classification
- Often provides better accuracy than Naive Bayes for many complex tasks
- Requires more training data for optimal performance
- Handles training differently from Bayes (resets training state)

```javascript
const LogisticRegressionClassifier = require('natural').LogisticRegressionClassifier;
const classifier = new LogisticRegressionClassifier();
```

Sources: [lib/natural/classifiers/logistic_regression_classifier.js:28-66]()

## Classification Workflow

The diagram below illustrates the end-to-end classification process in Natural.js, from raw text to classification results:

```mermaid
flowchart TD
    A["Raw Text"] --> B["tokenizeAndStem()"]
    B --> C["textToFeatures()"]
    C --> D["classifier.classify()"]
    D --> E["Classification Result"]
    
    subgraph "Preprocessing"
        A
        B["tokenizeAndStem()\n(via stemmer)"]
    end
    
    subgraph "Feature Extraction"
        C["textToFeatures()\n(binary feature vector)"]
    end
    
    subgraph "Model Application"
        D["classifier.classify()\n(algorithm-specific)"]
        E
    end
```

Sources: [lib/natural/classifiers/classifier.js:100-114](), [lib/natural/classifiers/classifier.js:134-140]()

## Training Process

Before classification can occur, the classifier must be trained on example documents. The training process is outlined below:

```mermaid
flowchart TD
    A["addDocument(text, class)"] --> B["Tokenize and Stem Text"]
    B --> C["Store Document"]
    C --> D["Update Feature Dictionary"]
    E["train()"] --> F["Convert Documents to Features"]
    F --> G["Build Classification Model"]
    
    subgraph "Document Addition Phase"
        A
        B
        C
        D
    end
    
    subgraph "Training Phase"
        E
        F
        G
    end
```

Sources: [lib/natural/classifiers/classifier.js:46-71](), [lib/natural/classifiers/classifier.js:116-126]()

## Core Features and Usage

### Document Management

Adding and removing documents for training:

```javascript
// Add document with string text
classifier.addDocument("This movie was excellent!", "positive");

// Add document with pre-tokenized text
classifier.addDocument(["movie", "excellent"], "positive");

// Remove a document
classifier.removeDocument("This movie was excellent!", "positive");
```

Sources: [lib/natural/classifiers/classifier.js:46-71](), [lib/natural/classifiers/classifier.js:73-98]()

### Training

Training the classifier from added documents:

```javascript
// Basic training
classifier.train();

// Listening for training events
classifier.on('trainedWithDocument', (info) => {
  console.log(`Trained document ${info.index+1}/${info.total}: ${info.doc.text}`);
});

classifier.on('doneTraining', () => {
  console.log('Training complete');
});

classifier.train();
```

Sources: [lib/natural/classifiers/classifier.js:116-126](), [examples/classification/try_events.js:9-10]()

### Classification

Classifying new text after training:

```javascript
// Get single best classification
const category = classifier.classify("This movie rocks!");
console.log(category); // "positive"

// Get all possible classifications with confidence scores
const classifications = classifier.getClassifications("This movie rocks!");
console.log(classifications);
// Output: [{ label: 'positive', value: 0.9 }, { label: 'negative', value: 0.1 }]
```

Sources: [lib/natural/classifiers/classifier.js:134-140]()

## Advanced Features

### Feature Extraction

The classifier converts text to features using a binary representation:

```javascript
// Internal representation of text to binary feature vector
const features = classifier.textToFeatures("This is great");
// features might be something like [1, 0, 1, 0, 0, 1]
// where each position represents presence (1) or absence (0) of a feature
```

Sources: [lib/natural/classifiers/classifier.js:100-114]()

### Parallel Training

For large datasets, Natural.js supports parallel training to improve performance:

```javascript
// Basic parallel training
classifier.trainParallel(() => {
  console.log('Training complete');
});

// Parallel training with options
classifier.trainParallel({
  numThreads: 4  // Specify number of threads
}, () => {
  console.log('Training complete');
});
```

Sources: [lib/natural/classifiers/classifier.js:40-43]()

### Persistence

Saving and loading trained classifiers:

```mermaid
flowchart LR
    A["Trained Classifier"] --> B["save()"]
    B --> C["JSON File"]
    C --> D["load()"]
    D --> E["Restored Classifier"]
    
    subgraph "Saving"
        A
        B
        C
    end
    
    subgraph "Loading"
        C
        D
        E
    end
```

```javascript
// Save classifier to file
classifier.save('classifier.json', (err) => {
  if (!err) console.log('Classifier saved');
});

// Load classifier from file
BayesClassifier.load('classifier.json', null, (err, loadedClassifier) => {
  if (!err) console.log(loadedClassifier.classify('Sample text'));
});
```

Sources: [lib/natural/classifiers/classifier.js:147-155](), [lib/natural/classifiers/classifier.js:157-169]()

### Custom Stemmers

By default, classifiers use the Porter Stemmer, but you can specify different stemmers:

```javascript
const natural = require('natural');
const PorterStemmerEs = natural.PorterStemmerEs;

// Create classifier with Spanish Porter Stemmer
const classifier = new natural.BayesClassifier(PorterStemmerEs);

// Now use with Spanish text
classifier.addDocument('me gusta esta película', 'positive');
```

Sources: [lib/natural/classifiers/classifier.js:36](), [examples/classification/try_events.js:3]()

## Complete Usage Example

A complete example showing the core classifier workflow:

```javascript
const natural = require('natural');
const classifier = new natural.BayesClassifier();

// Train with examples
classifier.addDocument('I love this product', 'positive');
classifier.addDocument('This is awesome', 'positive');
classifier.addDocument('I hate this product', 'negative');
classifier.addDocument('This is terrible', 'negative');

// Train the model
classifier.train();

// Use the model
console.log(classifier.classify('This is great')); // 'positive'
console.log(classifier.classify('This is awful')); // 'negative'

// Save for later
classifier.save('product_classifier.json', (err) => {
  if (!err) console.log('Classifier saved successfully');
});
```

Sources: [lib/natural/classifiers/classifier.js](), [lib/natural/classifiers/bayes_classifier.js]()

---

# Page: String Distance Metrics

# String Distance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/natural/distance/jaro-winkler_distance.js](lib/natural/distance/jaro-winkler_distance.js)
- [lib/natural/distance/levenshtein_distance.js](lib/natural/distance/levenshtein_distance.js)

</details>



## Purpose and Scope

This document covers the string distance (or string similarity) metrics implemented in the natural.js library. String distance metrics quantify how similar or different two strings are by measuring the number of operations needed to transform one string into another or by calculating character-level similarity.

These metrics are commonly used in:
- Spell checking
- Fuzzy string matching
- Duplicate detection
- Natural language processing tasks

For phonetic-based string matching algorithms (like Soundex, Metaphone), see [Phonetics](#10).

## Overview of Available Metrics

The natural.js library provides two main families of string distance metrics:

1. **Levenshtein Family**
   - Levenshtein Distance
   - Levenshtein Distance Search
   - Damerau-Levenshtein Distance
   - Damerau-Levenshtein Distance Search

2. **Jaro-Winkler Distance**

```mermaid
graph TD
    subgraph "String Distance Metrics"
        lev["LevenshteinDistance"]
        levSearch["LevenshteinDistanceSearch"]
        damLev["DamerauLevenshteinDistance"]
        damLevSearch["DamerauLevenshteinDistanceSearch"]
        jaroWink["JaroWinklerDistance"]
    end

    subgraph "Levenshtein Options"
        insertCost["insertion_cost"]
        deleteCost["deletion_cost"]
        substCost["substitution_cost"]
        transpCost["transposition_cost"]
        searchOpt["search"]
        restrictedOpt["restricted"]
    end

    subgraph "Jaro-Winkler Options"
        ignoreCase["ignoreCase"]
        dj["dj (pre-computed Jaro distance)"]
    end

    lev --> insertCost
    lev --> deleteCost
    lev --> substCost
    
    levSearch --> insertCost
    levSearch --> deleteCost
    levSearch --> substCost
    levSearch --> searchOpt
    
    damLev --> insertCost
    damLev --> deleteCost
    damLev --> substCost
    damLev --> transpCost
    damLev --> restrictedOpt
    
    damLevSearch --> insertCost
    damLevSearch --> deleteCost
    damLevSearch --> substCost
    damLevSearch --> transpCost
    damLevSearch --> searchOpt
    damLevSearch --> restrictedOpt
    
    jaroWink --> ignoreCase
    jaroWink --> dj
```

Sources: [lib/natural/distance/levenshtein_distance.js:94-121](), [lib/natural/distance/jaro-winkler_distance.js:105-125]()

## Levenshtein Distance

Levenshtein distance measures the minimum number of single-character edits (insertions, deletions, or substitutions) required to change one string into another.

### Implementation

The `LevenshteinDistance` function calculates the standard Levenshtein distance between two strings.

```mermaid
flowchart TD
    A["Inputs: source, target, options"] --> B["Initialize distance matrix"]
    B --> C["Fill first row (deletions from source)"]
    C --> D["Fill first column (insertions to target)"]
    D --> E["For each character in source"]
    E --> F["For each character in target"]
    F --> G["Calculate cost of:"]
    G --> H["Insertion (from previous column)"]
    G --> I["Deletion (from previous row)"]
    G --> J["Substitution (from diagonal)"]
    H & I & J --> K["Select minimum cost operation"]
    K --> L["Store in current cell"]
    L --> F
    F --> M{"End of target?"}
    M -->|"No"| F
    M -->|"Yes"| E
    E --> N{"End of source?"}
    N -->|"No"| E
    N -->|"Yes"| O["Return cost in bottom-right cell"]
```

Sources: [lib/natural/distance/levenshtein_distance.js:117-235]()

### Configuration Options

The Levenshtein distance implementation supports several cost configurations:

| Option | Default | Description |
|--------|---------|-------------|
| `insertion_cost` | 1 | Cost of inserting a character |
| `deletion_cost` | 1 | Cost of deleting a character |
| `substitution_cost` | 1 | Cost of substituting a character |

Sources: [lib/natural/distance/levenshtein_distance.js:123-125]()

### Usage Example

```javascript
const natural = require('natural');
const levenshtein = natural.LevenshteinDistance;

// Basic usage
console.log(levenshtein('kitten', 'sitting')); // 3

// With custom costs
console.log(levenshtein('kitten', 'sitting', {
  insertion_cost: 1,
  deletion_cost: 2,
  substitution_cost: 3
})); // 7
```

## Damerau-Levenshtein Distance

Damerau-Levenshtein distance extends the Levenshtein distance by including transpositions (swapping adjacent characters) as a valid operation. This makes it more suitable for handling typographical errors where characters are swapped.

### Implementation

The natural.js library provides two variants of Damerau-Levenshtein distance:

1. **Unrestricted Damerau-Levenshtein** - Allows transpositions between characters that may not be adjacent in the original string
2. **Restricted Damerau-Levenshtein** - Only allows transpositions between adjacent characters

The algorithm builds on the standard Levenshtein algorithm but adds transposition checks.

```mermaid
flowchart TD
    A["Inputs: source, target, options"] --> B["Initialize matrix & variables"]
    B --> C["Set damerau=true and restricted"]
    C --> D["Loop through characters"]
    D --> E{"Restricted damerau?"}
    E -->|"Yes"| F["Check adjacent transposition"]
    E -->|"No"| G["Check unrestricted transposition"]
    F & G --> H["Add transposition cost to possible operations"]
    H --> I["Select minimum cost operation"]
    I --> J["Update matrix cell"]
    J --> D
    D --> K["Return final distance"]
```

Sources: [lib/natural/distance/levenshtein_distance.js:94-101](), [lib/natural/distance/levenshtein_distance.js:129-135](), [lib/natural/distance/levenshtein_distance.js:184-216]()

### Configuration Options

In addition to the standard Levenshtein options, Damerau-Levenshtein supports:

| Option | Default | Description |
|--------|---------|-------------|
| `transposition_cost` | 1 | Cost of swapping two characters |
| `restricted` | false | When true, only adjacent characters can be transposed |

Sources: [lib/natural/distance/levenshtein_distance.js:96-98]()

### Usage Example

```javascript
const natural = require('natural');
const damerauLevenshtein = natural.DamerauLevenshteinDistance;

// Basic usage
console.log(damerauLevenshtein('abcd', 'acbd')); // 1 (single transposition)

// With restricted option
console.log(damerauLevenshtein('abcdef', 'abfdec', { restricted: true })); // 4
```

## Search Variants

Both Levenshtein and Damerau-Levenshtein distance algorithms have search variants (`LevenshteinDistanceSearch` and `DamerauLevenshteinDistanceSearch`). These search functions find the best matching substring within a larger text.

### Implementation

The search variants modify the standard distance algorithm in two key ways:
1. The first row of the distance matrix is initialized with zeros
2. The function returns the substring with the minimum distance rather than just a distance value

```mermaid
flowchart TD
    A["Inputs: source, target, options"] --> B["Set search=true"]
    B --> C["Initialize first row to zeros"]
    C --> D["Run distance algorithm"]
    D --> E["Find minimum distance in last row"]
    E --> F["Trace back to find match start"]
    F --> G["Return substring, distance, and offset"]
```

Sources: [lib/natural/distance/levenshtein_distance.js:112-115](), [lib/natural/distance/levenshtein_distance.js:103-110](), [lib/natural/distance/levenshtein_distance.js:58-75](), [lib/natural/distance/levenshtein_distance.js:147-151]()

### Return Value

The search functions return an object with three properties:

| Property | Description |
|----------|-------------|
| `substring` | The matching substring from the target |
| `distance` | The Levenshtein distance of the match |
| `offset` | The starting position of the match in the target string |

Sources: [lib/natural/distance/levenshtein_distance.js:74]()

### Usage Example

```javascript
const natural = require('natural');
const levenshteinSearch = natural.LevenshteinDistanceSearch;

// Search for "kitten" in a longer text
const result = levenshteinSearch('kitten', 'I have two sitting kittens');
console.log(result);
// { substring: 'sitting kitten', distance: 5, offset: 9 }
```

## Jaro-Winkler Distance

Jaro-Winkler distance is a string similarity metric that is particularly effective for short strings like names or person identifiers. Unlike Levenshtein, which counts edit operations, Jaro-Winkler measures character-level similarity and gives higher scores to strings that match from the beginning.

### Implementation

The algorithm works in two steps:
1. Calculate the Jaro distance between strings
2. Apply the Winkler modification that increases the score for strings with matching prefixes

```mermaid
flowchart TD
    A["Inputs: s1, s2, options"] --> B{"s1 === s2?"}
    B -->|"Yes"| C["Return 1 (perfect match)"]
    B -->|"No"| D{"ignoreCase option?"}
    D -->|"Yes"| E["Convert strings to lowercase"]
    D -->|"No"| F["Use strings as is"]
    E & F --> G{"dj provided?"}
    G -->|"Yes"| H["Use provided Jaro distance"]
    G -->|"No"| I["Calculate Jaro distance"]
    
    subgraph "Jaro Distance Calculation"
        I --> J["Find matching characters"]
        J --> K["Count transpositions"]
        K --> L["Calculate Jaro similarity"]
    end
    
    H & L --> M["Count matching prefix length (max 4)"]
    M --> N["Apply Winkler modification"]
    N --> O["Return Jaro-Winkler distance"]
```

Sources: [lib/natural/distance/jaro-winkler_distance.js:31-97](), [lib/natural/distance/jaro-winkler_distance.js:105-125]()

### Jaro Distance Formula

The Jaro distance is calculated as:

$Jaro(s1, s2) = \frac{1}{3} \times (\frac{m}{|s1|} + \frac{m}{|s2|} + \frac{m-t/2}{m})$

Where:
- $m$ is the number of matching characters
- $t$ is the number of transpositions
- $|s1|$ and $|s2|$ are the lengths of the two strings

Sources: [lib/natural/distance/jaro-winkler_distance.js:95]()

### Winkler Modification

The Winkler modification increases the similarity for strings that share a common prefix:

$JaroWinkler(s1, s2) = Jaro(s1, s2) + (l \times p \times (1 - Jaro(s1, s2)))$

Where:
- $l$ is the length of the common prefix (up to 4)
- $p$ is the scaling factor (0.1 by default)

Sources: [lib/natural/distance/jaro-winkler_distance.js:116-123]()

### Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| `ignoreCase` | false | When true, comparison is case-insensitive |
| `dj` | undefined | Pre-calculated Jaro distance (optional optimization) |

Sources: [lib/natural/distance/jaro-winkler_distance.js:105-125]()

### Usage Example

```javascript
const natural = require('natural');
const jaroWinkler = natural.JaroWinklerDistance;

// Basic usage
console.log(jaroWinkler('MARTHA', 'MARHTA')); // ~0.961

// Case-insensitive comparison
console.log(jaroWinkler('MARTHA', 'martha', { ignoreCase: true })); // 1.0
```

## Comparison of Metrics

Different string distance metrics have different characteristics and use cases:

```mermaid
graph TD
    subgraph "String Distance Metrics"
        direction TB
        
        subgraph "Edit Distance Metrics"
            lev["LevenshteinDistance"]
            damLev["DamerauLevenshteinDistance"]
        end
        
        subgraph "Similarity Metrics"
            jaroWink["JaroWinklerDistance"]
        end
        
        subgraph "Search Variants"
            levSearch["LevenshteinDistanceSearch"]
            damLevSearch["DamerauLevenshteinDistanceSearch"]
        end
    end
    
    class1["Spell Checking"] --> damLev
    class2["Name Matching"] --> jaroWink
    class3["Fuzzy Substring Search"] --> levSearch
    class3 --> damLevSearch
    class4["General Text Comparison"] --> lev
```

Sources: [lib/natural/distance/levenshtein_distance.js:237-242](), [lib/natural/distance/jaro-winkler_distance.js:127]()

### When to Use Each Metric

| Metric | Best For | Output | Performance |
|--------|----------|--------|-------------|
| Levenshtein | General edit distance, comparing words of similar length | Number of edits (lower is more similar) | O(m*n) |
| Damerau-Levenshtein | Spell checking, handling transpositions | Number of edits (lower is more similar) | O(m*n) |
| Jaro-Winkler | Names, IDs, short strings with potential common prefixes | Similarity score 0-1 (higher is more similar) | O(m*n) |
| Search variants | Finding best matching substring in longer text | Object with match details | O(m*n) |

Sources: [lib/natural/distance/levenshtein_distance.js:77-93](), [lib/natural/distance/jaro-winkler_distance.js:27-29]()

## Code Organization

The string distance metrics in natural.js are organized in the following file structure:

```mermaid
graph TD
    lib["lib/natural"] --> dist["distance/"]
    dist --> lev["levenshtein_distance.js"]
    dist --> jaro["jaro-winkler_distance.js"]
    
    lev --> lev_func["LevenshteinDistance()"]
    lev --> levSearch_func["LevenshteinDistanceSearch()"]
    lev --> damLev_func["DamerauLevenshteinDistance()"]
    lev --> damLevSearch_func["DamerauLevenshteinDistanceSearch()"]
    
    jaro --> jaroWink_func["JaroWinklerDistance()"]
```

Sources: [lib/natural/distance/levenshtein_distance.js:1-243](), [lib/natural/distance/jaro-winkler_distance.js:1-128]()

---

# Page: TF-IDF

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

# Page: N-grams

# N-grams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/natural/ngrams/ngrams.js](lib/natural/ngrams/ngrams.js)
- [lib/natural/phonetics/double_metaphone.js](lib/natural/phonetics/double_metaphone.js)

</details>



N-grams are sequences of n adjacent tokens from a given text. In natural language processing, they serve as fundamental building blocks for tasks such as language modeling, text classification, document similarity analysis, and word prediction. This document covers the N-gram functionality available in the natural.js library.

For information about related text analysis features such as TF-IDF, see [TF-IDF](#6).

## Overview

The N-grams module provides functions for generating sequences of tokens from text. The library supports:

- General n-grams of any length
- Convenience functions for bigrams (n=2) and trigrams (n=3)
- Optional start and end symbols for padding
- Statistical analysis of n-gram frequencies

## N-gram Generation Process

Below is an illustration of how the n-gram generation process works in the library:

```mermaid
flowchart TD
    input["Input Text/Tokens"] --> checkInput["Check Input Type\nngrams.js:78-80"]
    checkInput --> |"String"| tokenize["tokenizer.tokenize()\nngrams.js:79"]
    checkInput --> |"Array"| calcLength["Calculate n-gram count\nngrams.js:82"]
    tokenize --> calcLength
    
    calcLength --> checkStart["Check startSymbol\nngrams.js:85"]
    checkStart --> |"Defined"| leftPad["Generate Left Padding\nngrams.js:87-100"]
    checkStart --> |"Undefined"| mainNgrams["Generate Main N-grams\nngrams.js:104-110"]
    leftPad --> mainNgrams
    
    mainNgrams --> checkEnd["Check endSymbol\nngrams.js:113"]
    checkEnd --> |"Defined"| rightPad["Generate Right Padding\nngrams.js:115-128"]
    checkEnd --> |"Undefined"| checkStats["Check stats flag\nngrams.js:131"]
    rightPad --> checkStats
    
    checkStats --> |"true"| calcStats["Calculate Statistics\nngrams.js:133-147"]
    checkStats --> |"false"| returnNgrams["Return N-grams Array\nngrams.js:149"]
    calcStats --> returnStats["Return N-grams with Statistics\nngrams.js:142-147"]
```

Sources: [lib/natural/ngrams/ngrams.js:73-151]()

## Module Structure

The N-grams module provides several functions for generating n-grams:

```mermaid
graph TD
    subgraph "N-grams Module"
        ngModule["NGrams Module\nngrams.js"]
        ngModule --> setTokenizer["setTokenizer()\nChange the tokenizer used"]
        ngModule --> ngrams["ngrams()\nGeneral n-gram function"]
        ngModule --> bigrams["bigrams()\nGenerate 2-grams"]
        ngModule --> trigrams["trigrams()\nGenerate 3-grams"]
        ngModule --> multrigrams["multrigrams()\nAlias for ngrams()"]
        
        ngrams --> ngramsImpl["ngrams Implementation\nngrams.js:73-151"]
        bigrams --> ngramsImpl
        trigrams --> ngramsImpl
        multrigrams --> ngramsImpl
        
        ngramsImpl --> countNgrams["countNgrams()\nStatistics tracking"]
        ngramsImpl --> arrayToKey["arrayToKey()\nConverts n-gram to key"]
    end
    
    WordTokenizer["RegexpTokenizer.WordTokenizer"] -.-> setTokenizer
```

Sources: [lib/natural/ngrams/ngrams.js:31-50]()

## API Reference

### Setting a Custom Tokenizer

By default, the N-grams module uses a word tokenizer, but you can customize this:

```javascript
const NGrams = require('natural').NGrams;
const CustomTokenizer = require('./my-tokenizer');
const tokenizer = new CustomTokenizer();
NGrams.setTokenizer(tokenizer);
```

The tokenizer must provide a `tokenize()` method that returns an array of tokens.

Sources: [lib/natural/ngrams/ngrams.js:31-34]()

### Generating N-grams

The main function for generating n-grams is:

```javascript
NGrams.ngrams(sequence, n, startSymbol, endSymbol, stats)
```

Parameters:
- `sequence`: Text string or array of tokens
- `n`: Size of each n-gram
- `startSymbol`: Optional symbol to pad the beginning (default: undefined)
- `endSymbol`: Optional symbol to pad the end (default: undefined)
- `stats`: Boolean indicating whether to return statistics (default: false)

Sources: [lib/natural/ngrams/ngrams.js:36-38]()

### Convenience Functions

For common n-gram sizes, the library provides dedicated functions:

```javascript
NGrams.bigrams(sequence, startSymbol, endSymbol, stats)  // n=2
NGrams.trigrams(sequence, startSymbol, endSymbol, stats)  // n=3
```

Sources: [lib/natural/ngrams/ngrams.js:40-46]()

## N-gram Padding

The library supports optional padding of n-grams with start and end symbols. This is useful for capturing boundary conditions, especially in language modeling applications.

```mermaid
graph LR
    text["Text: 'quick brown fox'"]
    
    text --> noPadding["No Padding:\n['quick', 'brown']\n['brown', 'fox']"]
    
    text --> withPadding["With Padding (start='_START_', end='_END_'):\n['_START_', 'quick']\n['quick', 'brown']\n['brown', 'fox']\n['fox', '_END_']"]
```

Sources: [lib/natural/ngrams/ngrams.js:85-100](), [lib/natural/ngrams/ngrams.js:113-129]()

## Statistical Analysis

When the `stats` parameter is set to `true`, the functions return an object with the following properties:

| Property | Description |
|----------|-------------|
| `ngrams` | The array of n-grams |
| `frequencies` | Object mapping n-gram keys to their frequencies |
| `Nr` | Object mapping frequency counts to the number of n-grams with that frequency |
| `numberOfNgrams` | Total count of n-grams |

This is particularly useful for language modeling and other statistical NLP applications.

Sources: [lib/natural/ngrams/ngrams.js:63-70](), [lib/natural/ngrams/ngrams.js:131-148]()

## Usage Examples

### Basic N-gram Generation

```javascript
const natural = require('natural');
const NGrams = natural.NGrams;

// Generate bigrams
const bigrams = NGrams.bigrams('The quick brown fox jumps');
// Result: [['The', 'quick'], ['quick', 'brown'], ['brown', 'fox'], ['fox', 'jumps']]

// Generate trigrams
const trigrams = NGrams.trigrams('The quick brown fox jumps');
// Result: [['The', 'quick', 'brown'], ['quick', 'brown', 'fox'], ['brown', 'fox', 'jumps']]
```

### Using Padding

```javascript
const text = 'quick brown fox';
const bigrams = NGrams.bigrams(text, '_START_', '_END_');
// Result: [['_START_', 'quick'], ['quick', 'brown'], ['brown', 'fox'], ['fox', '_END_']]
```

### Generating Statistics

```javascript
const text = 'the cat in the hat';
const result = NGrams.bigrams(text, null, null, true);
// result contains the n-grams array and statistical information
console.log(result.frequencies);  // Frequency of each bigram
console.log(result.numberOfNgrams);  // Total number of bigrams
```

## Integration with Other Components

N-grams functionality is often used in conjunction with other components in the natural.js library:

```mermaid
graph TD
    subgraph "natural.js Library"
        NGrams["N-grams Module"] -.-> Tokenizers["Tokenizers\nProvide input for n-grams"]
        NGrams -.-> TfIdf["TF-IDF\nCan use n-grams as tokens"]
        NGrams -.-> Classifiers["Classifiers\nUse n-grams as features"]
        NGrams -.-> Phonetics["Phonetics\nCan analyze n-grams of phonemes"]
    end
```

Sources: [lib/natural/ngrams/ngrams.js:25-26]()

## Technical Implementation

The core n-gram generation logic is in the `ngrams` function:

1. If the input is a string, it is tokenized using the configured tokenizer
2. The function calculates how many complete n-grams can be generated
3. If start symbols are provided, it generates left-padded n-grams
4. It then generates all complete n-grams from the sequence
5. If end symbols are provided, it generates right-padded n-grams
6. If statistics are requested, it calculates frequency information

The implementation efficiently handles both string and array inputs, and provides flexible padding options.

Sources: [lib/natural/ngrams/ngrams.js:73-151]()

---

# Page: WordNet Integration

# WordNet Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [io_spec/wordnet_spec.js](io_spec/wordnet_spec.js)
- [lib/natural/wordnet/data_file.js](lib/natural/wordnet/data_file.js)
- [lib/natural/wordnet/index_file.js](lib/natural/wordnet/index_file.js)
- [lib/natural/wordnet/wordnet.js](lib/natural/wordnet/wordnet.js)
- [lib/natural/wordnet/wordnet_file.js](lib/natural/wordnet/wordnet_file.js)

</details>



This document explains how to use WordNet with the Natural.js library. WordNet is a lexical database that groups English words into sets of synonyms (synsets) and provides various semantic relations between these synsets.

## Overview

The WordNet integration in Natural.js provides a JavaScript interface to access the Princeton WordNet® database. It allows you to look up words, find synonyms, and explore semantic relationships between words. The implementation requires the WordNet data files, which can be supplied either through the `wordnet-db` npm package or by specifying a custom data directory.

### WordNet Architecture

```mermaid
classDiagram
    class WordNet {
        -nounIndex: IndexFile
        -verbIndex: IndexFile
        -adjIndex: IndexFile
        -advIndex: IndexFile
        -nounData: DataFile
        -verbData: DataFile
        -adjData: DataFile
        -advData: DataFile
        +lookup(word, callback)
        +lookupSynonyms(word, callback)
        +getSynonyms(synsetOffset, pos, callback)
        +get(synsetOffset, pos, callback)
    }
    
    class IndexFile {
        +lookup(word, callback)
        +find(word, callback)
    }
    
    class DataFile {
        +get(location, callbackFunction)
    }
    
    class WordNetFile {
        +open(callback)
        +appendLineChar()
    }
    
    WordNet --> IndexFile : "has 4 (noun,verb,adj,adv)"
    WordNet --> DataFile : "has 4 (noun,verb,adj,adv)"
    IndexFile --|> WordNetFile : "inherits"
    DataFile --|> WordNetFile : "inherits"
```

Sources: [lib/natural/wordnet/wordnet.js:134-167](), [lib/natural/wordnet/index_file.js:131-143](), [lib/natural/wordnet/data_file.js:84-91](), [lib/natural/wordnet/wordnet_file.js:63-72]()

## Installation and Setup

### Prerequisites

To use the WordNet integration, you need the WordNet lexical database files. You have two options:

1. Install the `wordnet-db` npm package (recommended):
```
npm install wordnet-db
```

2. Use a custom directory containing the WordNet data files

### Basic Setup

```javascript
const natural = require('natural');
const WordNet = natural.WordNet;

// Option 1: Using wordnet-db (automatically loads data files)
const wordnet = new WordNet();

// Option 2: Specify a custom directory containing WordNet data files
const wordnet = new WordNet('/path/to/wordnet/dict');
```

Sources: [lib/natural/wordnet/wordnet.js:134-144]()

## WordNet Data Flow

The following diagram illustrates how a word lookup flows through the WordNet integration:

```mermaid
sequenceDiagram
    participant User
    participant WordNet
    participant IndexFile
    participant DataFile
    
    User->>WordNet: lookup("tree")
    WordNet->>WordNet: normalize word
    loop For each POS (noun, verb, adj, adv)
        WordNet->>IndexFile: lookup("tree")
        IndexFile-->>WordNet: return index record
        loop For each synset offset
            WordNet->>DataFile: get(synsetOffset)
            DataFile-->>WordNet: return synset data
        end
    end
    WordNet-->>User: return results array
```

Sources: [lib/natural/wordnet/wordnet.js:59-68](), [lib/natural/wordnet/wordnet.js:41-57](), [lib/natural/wordnet/wordnet.js:28-39]()

## Basic Usage

### Looking up Words

The `lookup` method searches for a word across all parts of speech (noun, verb, adjective, adverb) and returns an array of synsets.

```javascript
wordnet.lookup('tree', function(results) {
    console.log(results);
    // Results is an array of synset objects
});
```

Each synset object contains detailed information about a particular sense of the word, including:

| Property      | Description                                   |
|---------------|-----------------------------------------------|
| synsetOffset  | Unique identifier for the synset              |
| pos           | Part of speech (n, v, a, r)                   |
| lemma         | The word itself                               |
| synonyms      | Array of words in this synset                 |
| ptrs          | Pointers to related synsets                   |
| gloss         | Full gloss (definition and examples)          |
| def           | Just the definition part                      |
| exp           | Just the examples part                        |

Sources: [lib/natural/wordnet/wordnet.js:59-68](), [lib/natural/wordnet/data_file.js:67-79]()

### Finding Synonyms

To find synonyms for a word, use the `lookupSynonyms` method:

```javascript
wordnet.lookupSynonyms('entity', function(results) {
    console.log(results);
    // Results is an array of synset objects representing synonyms
});
```

Sources: [lib/natural/wordnet/wordnet.js:115-121](), [io_spec/wordnet_spec.js:28-35]()

## Synset Structure

```mermaid
graph TD
    subgraph "Synset Object"
        so["synsetOffset"] --> sid["Unique ID (number)"]
        pos["pos"] --> pt["Part of Speech (n, v, a, r)"]
        lem["lemma"] --> wd["The Word"]
        syn["synonyms"] --> sa["Array of Related Words"]
        ptr["ptrs"] --> pa["Array of Pointers"]
        gl["gloss"] --> gv["Definition + Examples"]
        df["def"] --> dv["Definition"]
        ex["exp"] --> ev["Examples"]
    end
    
    subgraph "Pointer Object"
        ps["pointerSymbol"] --> pst["Relation Type"]
        so2["synsetOffset"] --> sid2["Target Synset ID"]
        p["pos"] --> pt2["Target Part of Speech"]
        st["sourceTarget"] --> stv["Source/Target Word Numbers"]
    end
    
    ptr ---> "Pointer Object"
```

Sources: [lib/natural/wordnet/data_file.js:50-55](), [lib/natural/wordnet/data_file.js:67-79]()

## Advanced Usage

### Working with Synsets Directly

If you already have a synset offset and part of speech, you can retrieve the synset directly:

```javascript
// Get a specific synset by offset and part of speech
wordnet.get(4424418, 'n', function(result) {
    console.log(result);
});
```

You can also get synonyms for a specific synset:

```javascript
// Method 1: Using synset offset and part of speech
wordnet.getSynonyms(4424418, 'n', function(results) {
    console.log(results);
});

// Method 2: Using a synset object
wordnet.lookup('tree', function(results) {
    // Pass the first result to getSynonyms
    wordnet.getSynonyms(results[0], function(synonyms) {
        console.log(synonyms);
    });
});
```

Sources: [lib/natural/wordnet/wordnet.js:70-76](), [lib/natural/wordnet/wordnet.js:123-132](), [io_spec/wordnet_spec.js:44-62]()

## Internal Implementation

### Data Loading and Processing

```mermaid
graph TD
    subgraph "WordNet Files"
        idx_n["index.noun"]
        idx_v["index.verb"]
        idx_a["index.adj"]
        idx_r["index.adv"]
        
        dat_n["data.noun"]
        dat_v["data.verb"]
        dat_a["data.adj"]
        dat_r["data.adv"]
    end
    
    subgraph "Natural.js WordNet Components"
        wn["WordNet Class"]
        if_n["nounIndex: IndexFile"]
        if_v["verbIndex: IndexFile"]
        if_a["adjIndex: IndexFile"]
        if_r["advIndex: IndexFile"]
        
        df_n["nounData: DataFile"]
        df_v["verbData: DataFile"]
        df_a["adjData: DataFile"]
        df_r["advData: DataFile"]
    end
    
    wn --> if_n & if_v & if_a & if_r
    wn --> df_n & df_v & df_a & df_r
    
    if_n --> idx_n
    if_v --> idx_v
    if_a --> idx_a
    if_r --> idx_r
    
    df_n --> dat_n
    df_v --> dat_v
    df_a --> dat_a
    df_r --> dat_r
```

Sources: [lib/natural/wordnet/wordnet.js:146-154]()

The WordNet integration in Natural.js reads and parses the WordNet database files. Index files are used to locate entries, and data files contain the actual synset information. The system employs callback-based asynchronous operations to handle file I/O efficiently.

### Search Algorithm

The search algorithm for finding words in the index files uses a binary search approach:

1. Start in the middle of the file
2. Read the line and compare the key word
3. If the key matches, return the record
4. If the key is less than the search term, search in the upper half
5. If the key is greater than the search term, search in the lower half
6. Repeat until the word is found or determined to be missing

Sources: [lib/natural/wordnet/index_file.js:62-85]()

## Performance Considerations

- The WordNet integration uses asynchronous I/O operations, which allows it to handle large numbers of lookups without blocking the main thread.
- The binary search algorithm in the index files provides efficient lookup times.
- The first use of WordNet in your application may be slower as it initializes the files.

## Limitations

- The current implementation only supports English WordNet.
- The API is callback-based rather than Promise-based or supporting async/await.
- Large numbers of concurrent lookups may cause performance issues.

---

# Page: POS Tagging

# POS Tagging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/natural/brill_pos_tagger/lib/Brill_POS_Tagger.js](lib/natural/brill_pos_tagger/lib/Brill_POS_Tagger.js)
- [lib/natural/brill_pos_tagger/lib/Brill_POS_Tester.js](lib/natural/brill_pos_tagger/lib/Brill_POS_Tester.js)
- [lib/natural/brill_pos_tagger/lib/Brill_POS_Trainer.js](lib/natural/brill_pos_tagger/lib/Brill_POS_Trainer.js)
- [lib/natural/brill_pos_tagger/lib/Corpus.js](lib/natural/brill_pos_tagger/lib/Corpus.js)
- [lib/natural/brill_pos_tagger/lib/Lexicon.js](lib/natural/brill_pos_tagger/lib/Lexicon.js)
- [lib/natural/brill_pos_tagger/lib/Predicate.js](lib/natural/brill_pos_tagger/lib/Predicate.js)
- [lib/natural/brill_pos_tagger/lib/RuleSet.js](lib/natural/brill_pos_tagger/lib/RuleSet.js)
- [lib/natural/brill_pos_tagger/lib/RuleTemplate.js](lib/natural/brill_pos_tagger/lib/RuleTemplate.js)
- [lib/natural/brill_pos_tagger/lib/RuleTemplates.js](lib/natural/brill_pos_tagger/lib/RuleTemplates.js)
- [lib/natural/brill_pos_tagger/lib/Sentence.js](lib/natural/brill_pos_tagger/lib/Sentence.js)
- [lib/natural/brill_pos_tagger/lib/TransformationRule.js](lib/natural/brill_pos_tagger/lib/TransformationRule.js)

</details>



Part-of-Speech (POS) tagging is the process of assigning grammatical categories (such as noun, verb, adjective) to words in text based on their definition and context. This wiki page covers the POS tagging functionality in the Natural.js library, which implements a rule-based approach known as Brill's POS Tagger.

## Overview

The Natural.js library implements Brill's POS tagger, a transformation-based learning approach that operates in two phases:

1. Initial tagging using a lexicon (dictionary)
2. Application of transformation rules to correct errors in the initial tagging

This approach combines the speed of lexicon-based tagging with the accuracy of rule-based corrections.

Sources: [lib/natural/brill_pos_tagger/lib/Brill_POS_Tagger.js:19-38]()

## Architecture

The POS tagging system consists of several key components that work together:

**Brill POS Tagging System Architecture**

```mermaid
graph TD
    subgraph "Core Components"
        BrillTagger["BrillPOSTagger"]
        Lexicon["Lexicon"]
        RuleSet["RuleSet"]
        TransformationRule["TransformationRule"]
        Predicate["Predicate"]
    end
    
    BrillTagger --> Lexicon
    BrillTagger --> RuleSet
    RuleSet --> TransformationRule
    TransformationRule --> Predicate
    
    subgraph "Training Components"
        BrillTrainer["BrillPOSTrainer"]
        Corpus["Corpus"]
        Sentence["Sentence"]
        RuleTemplate["RuleTemplate"]
    end
    
    BrillTrainer --> Corpus
    BrillTrainer --> RuleTemplate
    BrillTrainer --> RuleSet
    Corpus --> Sentence
```

Sources: [lib/natural/brill_pos_tagger/lib/Brill_POS_Tagger.js](), [lib/natural/brill_pos_tagger/lib/Lexicon.js](), [lib/natural/brill_pos_tagger/lib/RuleSet.js]()

## Components

### Lexicon

The `Lexicon` class stores word-to-tag mappings and is used for the initial tagging phase. The library includes pre-built lexicons for English and Dutch, and supports custom lexicons.

Key features:
- Default categories for unknown words
- Support for capitalized word handling
- Methods to add words and retrieve tags

```javascript
// Example of how tags are retrieved from the lexicon
lexicon.tagWord(word)  // Returns an array of possible tags for the word
```

Sources: [lib/natural/brill_pos_tagger/lib/Lexicon.js:26-120]()

### Transformation Rules

Transformation rules correct the tags assigned by the lexicon. Each rule is defined by:
- Old category (tag to change)
- New category (tag to assign)
- Predicate (condition that must be satisfied)

Rules are applied to words in context, allowing the tagger to handle ambiguity.

Sources: [lib/natural/brill_pos_tagger/lib/TransformationRule.js:25-97]()

### Predicates

Predicates are conditions that determine whether a transformation rule should be applied. They examine the context of a word, such as surrounding words and their tags.

Examples of predicate functions:
- `PREV-TAG`: Previous word's tag matches a specific value
- `NEXT-TAG`: Next word's tag matches a specific value
- `CURRENT-WORD-IS-CAP`: Current word is capitalized
- `CURRENT-WORD-ENDS-WITH`: Current word ends with a specific suffix

Sources: [lib/natural/brill_pos_tagger/lib/Predicate.js:26-47](), [lib/natural/brill_pos_tagger/lib/RuleTemplates.js:21-711]()

### Rule Templates

Rule templates provide metadata for generating transformation rules during training. Each template specifies:
- The predicate function to use
- The window of words to consider (relative positions)
- Parameter values to try

Sources: [lib/natural/brill_pos_tagger/lib/RuleTemplate.js:19-34]()

## Tagging Process

The POS tagging process consists of two main steps:

**POS Tagging Process Flow**

```mermaid
sequenceDiagram
    participant Input as "Input Text"
    participant Sentence as "Sentence"
    participant Tagger as "BrillPOSTagger"
    participant Lexicon as "Lexicon"
    participant RuleSet as "RuleSet"
    
    Input->>Tagger: tag(sentence)
    Tagger->>Sentence: Create tagged sentence
    Tagger->>Lexicon: Look up words in lexicon
    Lexicon-->>Sentence: Assign initial tags
    Note over Sentence: Initial tagging complete
    Tagger->>RuleSet: Apply transformation rules
    loop For each word in sentence
        RuleSet->>Sentence: Apply applicable rules
        Note over Sentence: Update tags if conditions met
    end
    RuleSet-->>Tagger: Return updated sentence
    Tagger-->>Input: Return tagged text
```

1. **Initial Tagging**: Words are assigned tags from the lexicon; unknown words get default tags.
2. **Rule Application**: Transformation rules are applied sequentially to improve tagging accuracy.

Sources: [lib/natural/brill_pos_tagger/lib/Brill_POS_Tagger.js:31-62]()

## Training the Tagger

The Brill POS tagger can be trained using a corpus of manually tagged text. The training process generates optimal transformation rules:

**Training Process**

```mermaid
flowchart TD
    A["Training Corpus"] --> B["Apply Lexicon Tagging"]
    B --> C["Generate Candidate Rules"]
    C --> D["Score Rules"]
    D --> E["Select Highest Scoring Rule"]
    E --> F["Apply Rule to Corpus"]
    F --> G{More Rules Needed?}
    G -->|Yes| C
    G -->|No| H["Prune Low-Scoring Rules"]
    H --> I["Final Rule Set"]
```

Key steps in training:
1. Tag the corpus using the lexicon
2. Generate candidate rules based on tagging errors
3. Score each rule by calculating how many errors it fixes vs. creates
4. Select the highest-scoring rule and apply it to the corpus
5. Repeat until no more beneficial rules can be found
6. Prune rules with scores below threshold

Sources: [lib/natural/brill_pos_tagger/lib/Brill_POS_Trainer.js:35-429]()

## Supported Languages

The library provides pre-built lexicons and rule sets for:
- English (EN)
- Dutch (DU)

Custom languages can be supported by providing appropriate lexicons and training rule sets.

Sources: [lib/natural/brill_pos_tagger/lib/Lexicon.js:29-41](), [lib/natural/brill_pos_tagger/lib/RuleSet.js:30-40]()

## Usage

### Basic Usage

```javascript
// Import required modules
const natural = require('natural');
const BrillPOSTagger = natural.BrillPOSTagger;

// Create a new instance with default English lexicon and rule set
const tagger = new BrillPOSTagger('EN');

// Tag a sentence
const sentence = ["I", "see", "the", "man", "with", "a", "telescope"];
const taggedSentence = tagger.tag(sentence);

// Output: array of tagged words
// [["I", "NN"], ["see", "VB"], ["the", "DT"], ["man", "NN"], ["with", "IN"], ["a", "DT"], ["telescope", "NN"]]
```

### Custom Lexicon and Rules

You can also create a tagger with a custom lexicon and rule set:

```javascript
// Create a custom lexicon
const lexicon = new natural.Lexicon('EN', 'NN', 'NNP');
lexicon.addWord('telescope', ['NN']);

// Create a rule set (or load from file)
const ruleSet = new natural.RuleSet();

// Create a tagger with custom components
const tagger = new BrillPOSTagger(lexicon, ruleSet);
```

## Evaluation

The library includes a `BrillPOSTester` class to evaluate tagging accuracy:

```javascript
const BrillPOSTester = natural.BrillPOSTester;
const tester = new BrillPOSTester();

// Test the tagger on a corpus
// Returns [lexiconAccuracy, ruleAccuracy] as percentages
const accuracy = tester.test(testCorpus, tagger);
```

Sources: [lib/natural/brill_pos_tagger/lib/Brill_POS_Tester.js:21-58]()

## Implementation Details

### Corpus Management

The `Corpus` class manages training and testing data:
- Parses Brown corpus format
- Splits corpus into training and testing sets
- Builds lexicons from frequency analysis

Sources: [lib/natural/brill_pos_tagger/lib/Corpus.js:29-189]()

### Rule Templates

The library implements numerous rule templates for common linguistic patterns:
- Word-based predicates (e.g., word capitalization, suffixes)
- Tag-based predicates (surrounding word tags)
- Bigram predicates (word or tag sequences)

These templates generate the candidate rules during training.

Sources: [lib/natural/brill_pos_tagger/lib/RuleTemplates.js:21-711]()

## Related Wiki Pages

For information on tokenizing text before POS tagging, see [Tokenizers](#2).

For information on n-grams, which can be used alongside POS tagging, see [N-grams](#7).

---

# Page: Phonetics

# Phonetics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/natural/inflectors/count_inflector.js](lib/natural/inflectors/count_inflector.js)
- [lib/natural/ngrams/ngrams.js](lib/natural/ngrams/ngrams.js)
- [lib/natural/phonetics/double_metaphone.js](lib/natural/phonetics/double_metaphone.js)
- [lib/natural/phonetics/metaphone.js](lib/natural/phonetics/metaphone.js)
- [lib/natural/phonetics/soundex.js](lib/natural/phonetics/soundex.js)

</details>



The Phonetics system in natural.js provides sound-based string matching capabilities through the implementation of various phonetic algorithms. These algorithms convert words into phonetic codes that represent their pronunciation, allowing for matching words that sound similar but might be spelled differently.

## Overview

Phonetic algorithms address common issues in information retrieval and fuzzy string matching where similar-sounding words need to be matched despite spelling variations or errors. Natural.js implements three key phonetic algorithms:

- **Soundex** - A basic phonetic algorithm focusing on consonant sounds
- **Metaphone** - An improved phonetic algorithm with better encoding rules
- **Double Metaphone** - An advanced algorithm producing two encodings for better matching

These algorithms are particularly useful for:
- Name matching
- Spell checking
- Search systems
- Record linkage

Sources: [lib/natural/phonetics/double_metaphone.js:25-26](), [lib/natural/phonetics/metaphone.js:25-26](), [lib/natural/phonetics/soundex.js:25-26]()

## Architecture

The Phonetics system follows an inheritance pattern where specific algorithm implementations extend a base `Phonetic` class.

```mermaid
classDiagram
    class "Phonetic" {
        +process(token, maxLength)
        +compare(stringA, stringB)
    }
    
    class "Soundex" {
        +process(token, maxLength)
        +transformLipps(token)
        +transformThroats(token)
        +transformToungue(token)
        +transformL(token)
        +transformHum(token)
        +transformR(token)
        +condense(token)
        +padRight0(token)
        +transform(token)
    }
    
    class "Metaphone" {
        +process(token, maxLength)
        +dedup(token)
        +dropInitialLetters(token)
        +dropBafterMAtEnd(token)
        +cTransform(token)
        +dTransform(token)
        +dropG(token)
        +transformG(token)
        +dropH(token)
        +transformCK(token)
        +transformPH(token)
        +transformQ(token)
        +transformS(token)
        +transformT(token)
        +dropT(token)
        +transformV(token)
        +transformWH(token)
        +dropW(token)
        +transformX(token)
        +dropY(token)
        +transformZ(token)
        +dropVowels(token)
    }
    
    class "DoubleMetaphone" {
        +process(token, maxLength)
        +isVowel(c)
        +compare(stringA, stringB)
    }
    
    Phonetic <|-- Soundex
    Phonetic <|-- Metaphone
    Phonetic <|-- DoubleMetaphone
```

Sources: [lib/natural/phonetics/double_metaphone.js:27-28](), [lib/natural/phonetics/metaphone.js:27-28](), [lib/natural/phonetics/soundex.js:27-28]()

## Phonetic Algorithms

### Soundex

Soundex is one of the earliest phonetic algorithms, developed by Robert Russell and Margaret Odell in 1918. It maps similar-sounding consonants to the same numeric code and drops vowels (except for the first letter).

#### Algorithm Process

```mermaid
flowchart TD
    A["Input Token"] --> B["Convert to lowercase"]
    B --> C["Keep first letter"]
    C --> D["Transform remaining letters to digits"]
    D --> E["Remove duplicates"]
    E --> F["Keep only first letter + 3 digits"]
    F --> G["Pad with zeros if needed"]
    G --> H["Return code"]
    
    subgraph "Transformation Rules"
        T1["1: B, F, P, V"]
        T2["2: C, G, J, K, Q, S, X, Z"]
        T3["3: D, T"]
        T4["4: L"]
        T5["5: M, N"]
        T6["6: R"]
    end
```

The Soundex implementation transforms letters by grouping them by sound:
- Labial consonants (B, F, P, V) → 1
- Guttural and sibilant consonants (C, G, J, K, Q, S, X, Z) → 2
- Dental consonants (D, T) → 3
- L → 4
- Nasal consonants (M, N) → 5
- R → 6

Sources: [lib/natural/phonetics/soundex.js:28-71]()

### Metaphone

Metaphone, developed by Lawrence Philips in 1990, offers improved phonetic encoding over Soundex by using more complex transformation rules that better capture English pronunciation patterns.

#### Algorithm Process

```mermaid
flowchart TD
    A["Input Token"] --> B["Convert to lowercase"]
    B --> C["Remove duplicate adjacent consonants"]
    C --> D["Drop initial letters (KN, GN, PN, AE, WR)"]
    D --> E["Drop B after M at end"]
    E --> F["Apply various letter transformations"]
    F --> G["Drop vowels except first letter"]
    G --> H["Return uppercase code"]
    
    subgraph "Key Transformations"
        T1["C → X (before H), S (before I,E,Y), K (otherwise)"]
        T2["D → J (before GE,GY,GI), T (otherwise)"]
        T3["G → F (GH), J (before I,E,Y), K (otherwise)"]
        T4["PH → F"]
        T5["Q → K"]
        T6["S + (H,IO,IA) → X"]
        T7["T + (IA,IO) → X, TH → 0"]
        T8["V → F"]
        T9["X → KS (except initial X → S)"]
        T10["Z → S"]
    end
```

Sources: [lib/natural/phonetics/metaphone.js:28-165]()

### Double Metaphone

Double Metaphone, also created by Lawrence Philips (2000), is an advancement over Metaphone that produces two encodings: a primary and secondary code. This addresses the complexity of English pronunciation, especially for names with various origins.

#### Algorithm Process

```mermaid
flowchart TD
    A["Input Token"] --> B["Convert to uppercase"]
    B --> C["Initialize primary & secondary codes"]
    C --> D["Analyze Germanic/Slavic patterns"]
    D --> E["Process each character with specific rules"]
    E --> F["Apply special case letter handling"]
    F --> G["Return array with primary & secondary codes"]
    
    subgraph "Processing Steps"
        P1["Check for special prefixes (GN, KN, PN, etc.)"]
        P2["Handle each character with letter-specific rules"]
        P3["Add encodings to primary & secondary codes"]
        P4["Truncate to specified max length"]
    end
```

Double Metaphone handles complex pronunciation rules more accurately than the other algorithms. It accounts for:
- Slavic/Germanic naming patterns
- Italian/Spanish/French pronunciation
- Silent consonants
- Similar-sounding letter combinations

The algorithm produces two phonetic encodings to capture different possible pronunciations of the same token.

Sources: [lib/natural/phonetics/double_metaphone.js:32-496]()

## Usage

### Basic Usage Pattern

Each phonetic algorithm follows a similar usage pattern:

```javascript
// Example usage (not actual code)
const natural = require('natural');

// Create an instance of the phonetic algorithm
const soundex = new natural.SoundEx();
const metaphone = new natural.Metaphone();
const doubleMetaphone = new natural.DoubleMetaphone();

// Process a string to get its phonetic code
const soundexCode = soundex.process('phonetic');
const metaphoneCode = metaphone.process('phonetic');
const doubleMetaphoneCodes = doubleMetaphone.process('phonetic');

// Compare two strings for phonetic similarity
const areSimilar = doubleMetaphone.compare('phonetic', 'fonetic');
```

### Key Methods

#### process()

The core method that converts a string to its phonetic representation:

```mermaid
flowchart LR
    A["Token String"] --> B["process()"]
    B --> C["Phonetic Code(s)"]
```

For each algorithm:
- **Soundex**: Returns a single code (e.g., "P532")
- **Metaphone**: Returns a single code (e.g., "FNTK")
- **Double Metaphone**: Returns an array with primary and secondary codes (e.g., ["FNT", "FNTK"])

Sources: [lib/natural/phonetics/soundex.js:28-35](), [lib/natural/phonetics/metaphone.js:136-165](), [lib/natural/phonetics/double_metaphone.js:32-124]()

#### compare()

Available in the `DoubleMetaphone` class, this method determines if two strings are phonetically similar:

```javascript
const doubleMetaphone = new natural.DoubleMetaphone();
const similar = doubleMetaphone.compare('Smith', 'Smyth'); // Returns true
```

The comparison returns true if either the primary or secondary codes match between the two strings.

Sources: [lib/natural/phonetics/double_metaphone.js:489-495]()

## Integration with Other Components

The phonetics system integrates with other natural.js components in the following ways:

```mermaid
flowchart TD
    subgraph "Phonetics"
        phonetics["Phonetics System"]
        soundex["Soundex"]
        metaphone["Metaphone"]
        doubleMetaphone["DoubleMetaphone"]
    end
    
    subgraph "String Distance Metrics"
        distance["String Distance Metrics"]
    end
    
    subgraph "Text Processing"
        tokenizers["Tokenizers"]
        stemmers["Stemmers"]
    end
    
    subgraph "Applications"
        spelling["Spell Checking"]
        matching["Fuzzy Matching"]
        search["Phonetic Search"]
    end
    
    phonetics --- soundex
    phonetics --- metaphone
    phonetics --- doubleMetaphone
    
    tokenizers --> phonetics
    phonetics --> distance
    
    phonetics --> spelling
    phonetics --> matching
    phonetics --> search
```

Sources: [lib/natural/ngrams/ngrams.js](), [lib/natural/phonetics/double_metaphone.js](), [lib/natural/phonetics/metaphone.js](), [lib/natural/phonetics/soundex.js]()

## Performance Considerations

When selecting a phonetic algorithm for your application, consider these trade-offs:

| Algorithm | Accuracy | Complexity | Speed | Use Case |
|-----------|----------|------------|-------|----------|
| Soundex | Basic | Low | Fastest | Simple name matching, historical compatibility |
| Metaphone | Improved | Medium | Fast | General English words, improved accuracy over Soundex |
| Double Metaphone | Highest | High | Slowest | Multilingual names, most accurate matching needs |

For large datasets or performance-critical applications, the simpler algorithms (Soundex, Metaphone) may be preferable when maximum accuracy isn't required.

Sources: [lib/natural/phonetics/double_metaphone.js](), [lib/natural/phonetics/metaphone.js](), [lib/natural/phonetics/soundex.js]()

## Limitations

While phonetic algorithms are valuable tools, they have some inherent limitations:

1. **Language Specificity**: The implemented algorithms are primarily designed for English pronunciation patterns.
2. **Accuracy Trade-offs**: Simplification of pronunciation rules can lead to both false positives and false negatives in matching.
3. **Name Origins**: Names from different cultural origins may not be handled optimally, though Double Metaphone addresses this better than the others.
4. **Short Words**: Very short words may produce less useful encodings.

For applications requiring the highest accuracy in string matching, consider combining phonetic matching with other approaches such as edit distance algorithms (see [String Distance Metrics](#5)).

Sources: [lib/natural/phonetics/double_metaphone.js](), [lib/natural/phonetics/metaphone.js](), [lib/natural/phonetics/soundex.js]()

---

# Page: Inflectors

# Inflectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/natural/inflectors/fr/count_inflector.js](lib/natural/inflectors/fr/count_inflector.js)
- [lib/natural/inflectors/fr/noun_inflector.js](lib/natural/inflectors/fr/noun_inflector.js)
- [lib/natural/inflectors/ja/noun_inflector.js](lib/natural/inflectors/ja/noun_inflector.js)
- [lib/natural/inflectors/noun_inflector.js](lib/natural/inflectors/noun_inflector.js)
- [lib/natural/inflectors/present_verb_inflector.js](lib/natural/inflectors/present_verb_inflector.js)
- [lib/natural/inflectors/singular_plural_inflector.js](lib/natural/inflectors/singular_plural_inflector.js)

</details>



Inflectors in the natural.js library are modules that handle word form transformations, particularly for converting between singular and plural forms of nouns and verbs across multiple languages. The inflection system provides a programmatic way to transform words according to grammatical rules.

## Architecture Overview

The inflection system in natural.js is based on a hierarchical class structure with a common base class that specialized language and word-type-specific inflectors extend.

```mermaid
classDiagram
    class SingularPluralInflector {
        +addSingular(pattern, replacement)
        +addPlural(pattern, replacement)
        +ize(token, formSet, customForms)
        +pluralize(token)
        +singularize(token)
        +addIrregular(singular, plural)
    }
    
    class NounInflector {
        -ambiguous[]
        -customPluralForms[]
        -customSingularForms[]
        -singularForms
        -pluralForms
        +pluralize(token)
        +singularize(token)
    }
    
    class VerbInflector {
        -ambiguous[]
        -customPluralForms[]
        -customSingularForms[]
        -singularForms
        -pluralForms
        +pluralize(token)
        +singularize(token)
    }
    
    class FrenchNounInflector {
        -ambiguous[]
        -customPluralForms[]
        -customSingularForms[]
        -singularForms
        -pluralForms
        +pluralize(token)
        +singularize(token)
    }
    
    class JapaneseNounInflector {
        -ambiguous[]
        -customPluralForms[]
        -customSingularForms[]
        -singularForms
        -pluralForms
        +pluralize(token)
        +singularize(token)
    }
    
    SingularPluralInflector <|-- NounInflector
    SingularPluralInflector <|-- VerbInflector
    SingularPluralInflector <|-- FrenchNounInflector
    SingularPluralInflector <|-- JapaneseNounInflector
```

Sources: [lib/natural/inflectors/singular_plural_inflector.js:22-108](), [lib/natural/inflectors/noun_inflector.js:23-153](), [lib/natural/inflectors/present_verb_inflector.js:23-61](), [lib/natural/inflectors/fr/noun_inflector.js:22-216](), [lib/natural/inflectors/ja/noun_inflector.js:22-113]()

## Base Inflector: SingularPluralInflector

The `SingularPluralInflector` class serves as the foundation for all inflection operations. It provides:

- Methods for adding custom singular and plural transformations
- Case preservation functionality (maintaining uppercase, lowercase, or capitalized words)
- The core inflection algorithm (`ize` method)

### Inflection Process

```mermaid
flowchart TD
    Word["Input Word"] --> CheckCustom["Check Custom Forms"]
    CheckCustom -->|"Match"| Transform1["Apply Transformation"]
    CheckCustom -->|"No Match"| CheckAmbiguous["Check Ambiguous List"]
    CheckAmbiguous -->|"Match"| ReturnSame["Return Same Word"]
    CheckAmbiguous -->|"No Match"| CheckIrregular["Check Irregular Forms"]
    CheckIrregular -->|"Match"| Transform2["Apply Transformation"]
    CheckIrregular -->|"No Match"| ApplyRegExps["Apply Regular Expressions"]
    ApplyRegExps -->|"Match"| Transform3["Apply Transformation"]
    ApplyRegExps -->|"No Match"| ReturnOriginal["Return Original Word"]
    Transform1 --> RestoreCase["Restore Original Case"]
    Transform2 --> RestoreCase
    Transform3 --> RestoreCase
    ReturnSame --> ReturnWord["Return Final Word"]
    ReturnOriginal --> ReturnWord
    RestoreCase --> ReturnWord
```

Sources: [lib/natural/inflectors/singular_plural_inflector.js:44-48]()

The inflection process follows these steps:
1. Check if the word matches any custom forms defined by the user
2. Check if the word is in the list of ambiguous words that don't change form
3. Check if the word is in the list of irregular forms with special transformations
4. Apply regular expression patterns to identify and transform the word
5. If no patterns match, return the original word

## English Inflectors

### NounInflector

The `NounInflector` class handles English noun inflection, converting between singular and plural forms.

#### Key Features

- Lists of ambiguous nouns that have the same form in singular and plural (e.g., "fish", "sheep")
- Irregular noun mappings (e.g., "child" → "children", "foot" → "feet")
- Regular expression patterns for common pluralization rules

#### Regular Pluralization Rules

```
1. Words ending in vowel + 'y': Add 's' (e.g., "day" → "days")
2. Words ending in consonant + 'y': Change 'y' to 'ies' (e.g., "city" → "cities")
3. Words ending in 'ife': Change to 'ives' (e.g., "life" → "lives")
4. Latin/Greek special cases (e.g., "formula" → "formulae", "radius" → "radii")
5. Words ending in 's', 'x', 'z', 'ch', 'sh': Add 'es' (e.g., "box" → "boxes")
6. Most other words: Add 's'
```

Sources: [lib/natural/inflectors/noun_inflector.js:63-74](), [lib/natural/inflectors/noun_inflector.js:124-143]()

### PresentVerbInflector

The `VerbInflector` class handles English verb inflection for present tense forms.

#### Key Features

- Irregular verb mappings (e.g., "am" → "are", "is" → "are")
- Rules for converting between singular and plural verb forms

Sources: [lib/natural/inflectors/present_verb_inflector.js:40-43](), [lib/natural/inflectors/present_verb_inflector.js:45-59]()

## Language-Specific Inflectors

### French Inflectors

French has unique rules for noun pluralization that differ from English.

#### French NounInflector

Key features include:
- Extensive list of invariant words
- Words ending in 'al' typically change to 'aux' (e.g., "cheval" → "chevaux")
- Words ending in 'au', 'eau', 'eu' typically add 'x' (e.g., "château" → "châteaux")

```
Pluralization rules:
1. Words ending in "al" → "als" with specific exceptions
2. Words ending in "ail" → "aux" with specific exceptions
3. Words ending in "au", "eau", "eu", "œu" → add "x"
4. Most other words → add "s"
```

Sources: [lib/natural/inflectors/fr/noun_inflector.js:175-183](), [lib/natural/inflectors/fr/noun_inflector.js:186-194]()

#### French CountInflector

The `CountInflectorFr` class handles French ordinal numbers:
- 1 → "1er" (first)
- Other numbers → add "e" (e.g., 2 → "2e")

Sources: [lib/natural/inflectors/fr/count_inflector.js:46-60]()

### Japanese NounInflector

Japanese generally doesn't distinguish between singular and plural forms in the same way as Western languages. The Japanese noun inflector handles specific suffixes that indicate plurality:

- Words with suffixes like 'たち', '達', '等'
- Contains exceptions for words where these suffixes are part of the base word

Sources: [lib/natural/inflectors/ja/noun_inflector.js:85-101]()

## Using Inflectors

### Basic Usage

To use the inflectors in your application:

```javascript
// English nouns
const NounInflector = require('natural').NounInflector;
const inflector = new NounInflector();

console.log(inflector.pluralize('radius'));  // 'radii'
console.log(inflector.singularize('people')); // 'person'

// Verb inflection
const VerbInflector = require('natural').PresentVerbInflector;
const verbInflector = new VerbInflector();

console.log(verbInflector.pluralize('runs'));  // 'run'
console.log(verbInflector.singularize('run')); // 'runs'
```

### Adding Custom Rules

You can extend inflector functionality by adding your own rules:

```javascript
// Add a custom plural rule
inflector.addPlural(/(quiz)$/i, '$1zes');

// Add a custom singular rule
inflector.addSingular(/(quiz)zes$/i, '$1');

// Add an irregular form
inflector.addIrregular('octopus', 'octopi');
```

## Implementation Details

### FormSet

The `FormSet` class is used to organize transformation rules. Each inflector contains two `FormSet` instances:
- One for singular → plural transformations
- One for plural → singular transformations

Each `FormSet` contains:
- `regularForms`: An array of regex patterns and replacements
- `irregularForms`: An object mapping irregular words directly

### Rule Application Order

The order of rule application is crucial for correct inflection:
1. Custom forms (user-defined rules)
2. Ambiguous forms (words that don't change)
3. Irregular forms (explicit mappings)
4. Regular expressions (pattern-based rules)

### Case Preservation

All inflectors preserve the case of the original word:
- Uppercase words remain uppercase
- Capitalized words remain capitalized
- Lowercase words remain lowercase

This is implemented in the `restoreCase` method of the base inflector class.

Sources: [lib/natural/inflectors/singular_plural_inflector.js:65-75]()

---

# Page: Sentiment Analysis

# Sentiment Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [lib/natural/sentiment/Dutch/negations_du.json](lib/natural/sentiment/Dutch/negations_du.json)
- [lib/natural/sentiment/German/negations_de.json](lib/natural/sentiment/German/negations_de.json)
- [lib/natural/sentiment/German/pattern-sentiment-de.json](lib/natural/sentiment/German/pattern-sentiment-de.json)
- [lib/natural/sentiment/SentimentAnalyzer.js](lib/natural/sentiment/SentimentAnalyzer.js)
- [lib/natural/sentiment/index.d.ts](lib/natural/sentiment/index.d.ts)

</details>



Sentiment Analysis in natural.js provides functionality to analyze and determine the emotional tone expressed in text. This module enables developers to quantify the positivity or negativity of text content across multiple languages using different sentiment lexicon types. The implementation handles word polarity, negations, and offers optional stemming support to improve analysis accuracy.

## Overview

The sentiment analysis system in natural.js processes text to determine its emotional polarity (positive, negative, or neutral), producing a numerical score that represents the overall sentiment. The implementation is language-aware and supports various sentiment vocabularies, making it suitable for multilingual applications.

```mermaid
flowchart TD
    text["Input Text"] --> tokenizer["Tokenization Process"]
    tokenizer --> analyzer["SentimentAnalyzer"]
    
    subgraph "SentimentAnalyzer Components"
        analyzer --> vocab["Sentiment Vocabulary"]
        analyzer --> negations["Negation Words"]
        analyzer --> stemmer["Optional Stemmer"]
    end
    
    vocab --> scoring["Scoring Algorithm"]
    negations --> scoring
    stemmer --> scoring
    
    scoring --> result["Sentiment Score"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class analyzer,vocab,negations,stemmer,scoring component;
```

Sources: [lib/natural/sentiment/SentimentAnalyzer.js:84-163]()

## Architecture

The sentiment analysis module is built around the `SentimentAnalyzer` class, which uses predefined sentiment lexicons to evaluate the emotional content of text.

```mermaid
classDiagram
    class SentimentAnalyzer {
        -language: String
        -stemmer: Stemmer
        -vocabulary: Object
        -negations: Array
        +constructor(language, stemmer, type)
        +getSentiment(words): Number
    }
    
    SentimentAnalyzer --> "0..1" Stemmer: uses
    SentimentAnalyzer --> "1" VocabularyLexicon: references
    SentimentAnalyzer --> "*" NegationWords: uses
    
    class VocabularyLexicon {
        word: polarity
    }
    
    class NegationWords {
        words: Array~String~
    }
    
    class Stemmer {
        +stem(token): String
    }
```

Sources: [lib/natural/sentiment/SentimentAnalyzer.js:84-128](), [lib/natural/sentiment/index.d.ts:37-40]()

### Sentiment Analysis Process

The sentiment analysis process follows these steps:

1. The analyzer receives an array of words (typically from a tokenizer)
2. For each word:
   - Check if it's a negation word; if so, invert the polarity of subsequent words
   - Look up the word in the vocabulary dictionary to get its sentiment score
   - If the word is not found and a stemmer is provided, stem the word and try again
3. Calculate the final sentiment score by averaging all word scores

```mermaid
flowchart LR
    input["Input Words"] --> process["Process Words"]
    
    subgraph "Word Processing"
        process --> checkNeg["Check for Negations"]
        checkNeg --> lookupWord["Lookup Word Score"]
        lookupWord --> tryStem["Try Stemming If Not Found"]
    end
    
    tryStem --> calcScore["Calculate Average Score"]
    calcScore --> output["Output Sentiment Score"]
```

Sources: [lib/natural/sentiment/SentimentAnalyzer.js:132-163]()

## Supported Languages and Vocabularies

The sentiment analyzer supports multiple languages and vocabulary types:

| Vocabulary Type | Supported Languages |
|----------------|---------------------|
| afinn | English, Spanish, Portuguese |
| afinnFinancialMarketNews | English |
| senticon | Spanish, English, Galician, Catalan, Basque |
| pattern | Dutch, Italian, English, French, German |

Each vocabulary type provides different sentiment dictionaries with polarity scores for words. The choice of vocabulary affects the analysis results and should be selected based on your specific needs and language requirements.

Sources: [lib/natural/sentiment/SentimentAnalyzer.js:27-81](), [lib/natural/sentiment/index.d.ts:28-35]()

### Vocabulary Format

Different vocabulary types use slightly different formats, which the `SentimentAnalyzer` class normalizes during initialization:

- **AFINN**: Simple word-to-score mapping
- **Senticon**: Words have a `pol` property for polarity
- **Pattern**: Words have a `polarity` property 

For example, a Pattern vocabulary entry might look like this:
```javascript
{
  "Angst": {
    "form": "Angst",
    "polarity": "-0.514",
    "pos": "NN",
    "sense": "Ängste,Ängsten"
  }
}
```

Sources: [lib/natural/sentiment/SentimentAnalyzer.js:95-115](), [lib/natural/sentiment/German/pattern-sentiment-de.json:302-308]()

## Negation Handling

The sentiment analyzer detects negation words (like "not", "never", etc.) and inverts the polarity of words that follow. This is a simple but effective way to handle negated sentiment expressions.

For example, in the phrase "I am not happy", the negation word "not" would cause the positive sentiment of "happy" to be inverted.

Each supported language has its own list of negation words:

| Language | Examples of Negation Words |
|----------|----------------------------|
| English | "no", "not", "never" |
| Spanish | "no", "nunca", "jamás" |
| German | "kein", "nein", "nicht" |
| Dutch | "niet", "nooit", "niemand" |

Sources: [lib/natural/sentiment/SentimentAnalyzer.js:52-56](), [lib/natural/sentiment/SentimentAnalyzer.js:139-141](), [lib/natural/sentiment/German/negations_de.json:2](), [lib/natural/sentiment/Dutch/negations_du.json:2]()

## Stemming Integration

The `SentimentAnalyzer` can optionally use a stemmer to improve word matching. When a stemmer is provided:

1. The entire vocabulary is stemmed during initialization
2. When analyzing text, if a word is not found in the vocabulary, its stemmed form is checked

This helps match different forms of the same word (e.g., "happy", "happier", "happiest") to the same sentiment value.

```mermaid
flowchart TD
    constructor["Constructor with Stemmer"] --> stemVocab["Stem All Vocabulary Words"]
    stemVocab --> store["Store Stemmed Vocabulary"]
    
    analysis["Analysis Process"] --> wordLookup["Word Lookup"]
    wordLookup -- "Word Not Found" --> stemWord["Stem Word"]
    stemWord --> lookupStem["Look Up Stemmed Word"]
    wordLookup -- "Word Found" --> score["Add to Score"]
    lookupStem --> score
```

Sources: [lib/natural/sentiment/SentimentAnalyzer.js:122-128](), [lib/natural/sentiment/SentimentAnalyzer.js:147-155]()

## Usage Examples

### Basic Sentiment Analysis

```javascript
const natural = require('natural');

// Create a sentiment analyzer for English using AFINN vocabulary
const analyzer = new natural.SentimentAnalyzer('English', null, 'afinn');

// Analyze an array of words
const words = ['I', 'love', 'this', 'product'];
const sentiment = analyzer.getSentiment(words);

console.log(sentiment); // Output: a positive value
```

### With Stemming

```javascript
const natural = require('natural');

// Create a stemmer
const stemmer = natural.PorterStemmer;

// Create a sentiment analyzer with stemming
const analyzer = new natural.SentimentAnalyzer('English', stemmer, 'afinn');

// Words with different forms will be properly analyzed
const words = ['loving', 'loved', 'likes', 'hated'];
const sentiment = analyzer.getSentiment(words);

console.log(sentiment);
```

### Multilingual Analysis

```javascript
const natural = require('natural');

// German sentiment analysis
const germanAnalyzer = new natural.SentimentAnalyzer('German', null, 'pattern');
const germanWords = ['Ich', 'liebe', 'dich'];
console.log(germanAnalyzer.getSentiment(germanWords));

// Spanish sentiment analysis
const spanishAnalyzer = new natural.SentimentAnalyzer('Spanish', null, 'senticon');
const spanishWords = ['Me', 'encanta', 'este', 'producto'];
console.log(spanishAnalyzer.getSentiment(spanishWords));
```

## API Reference

### SentimentAnalyzer Class

The primary class for sentiment analysis.

**Constructor**

```javascript
new SentimentAnalyzer(language, stemmer, type)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| language | String | The language to use (e.g., "English", "Spanish") |
| stemmer | Object/null | Optional stemmer instance to use for word normalization |
| type | String | The vocabulary type to use ("afinn", "senticon", "pattern") |

**Methods**

`getSentiment(words)`

Analyzes an array of words and returns a sentiment score.

| Parameter | Type | Description |
|-----------|------|-------------|
| words | Array<String> | The words to analyze |
| **Returns** | Number | The sentiment score (negative values for negative sentiment, positive for positive sentiment) |

Sources: [lib/natural/sentiment/SentimentAnalyzer.js:84-163](), [lib/natural/sentiment/index.d.ts:37-40]()

## Limitations

- The sentiment analysis is based on lexicons, which means it may not capture context-dependent meanings
- Sarcasm, irony, and other complex linguistic phenomena are difficult for lexicon-based methods to detect
- The analysis treats all matched words equally, so intensifiers like "very" don't increase the sentiment strength
- The negation handling is simplistic, inverting all polarities after a negation word

## Performance Considerations

- The vocabulary size affects memory usage; larger vocabularies provide better coverage but require more memory
- Stemming improves accuracy but adds computational overhead
- For large volumes of text, consider tokenizing and batch processing for better performance

---

# Page: Additional Utilities

# Additional Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/natural/analyzers/sentence_analyzer.js](lib/natural/analyzers/sentence_analyzer.js)
- [lib/natural/ngrams/ngrams_zh.js](lib/natural/ngrams/ngrams_zh.js)
- [lib/natural/normalizers/normalizer_ja.js](lib/natural/normalizers/normalizer_ja.js)
- [lib/natural/spellcheck/spellcheck.js](lib/natural/spellcheck/spellcheck.js)
- [lib/natural/util/utils.js](lib/natural/util/utils.js)

</details>



Natural.js provides several supplementary utilities beyond its core NLP functionality that help with text normalization, sentence analysis, spellchecking, and other text processing tasks. This page documents these additional tools that may not fit cleanly into the other categorized NLP components of the library.

For information about language-specific tokenizers, see [Tokenizers](#2). For stemmers, see [Stemmers](#3). For classification methods, see [Classifiers](#4).

## Utilities Overview

```mermaid
graph TD
    subgraph "Additional Utilities"
        normalizerJa["Japanese Text Normalizer"]
        sentAnalyzer["Sentence Analyzer"]
        spellcheck["Spellchecker"]
        utils["General Utilities"]
    end

    subgraph "Usage Dependencies"
        normalizeJa["normalizeJa()"]
        converters["Converters Class"]
        replacer["replacer()"]
        flip["flip()"]
        merge["merge()"]
        sentenceAnalyzer["SentenceAnalyzer Class"]
        spellcheckClass["Spellcheck Class"]
    end

    normalizerJa --> normalizeJa
    normalizerJa --> converters
    converters --> replacer
    utils --> replacer
    utils --> flip
    utils --> merge
    sentAnalyzer --> sentenceAnalyzer
    spellcheck --> spellcheckClass
    spellcheckClass --> Trie["Trie Data Structure"]
```

Sources: [lib/natural/normalizers/normalizer_ja.js](), [lib/natural/analyzers/sentence_analyzer.js](), [lib/natural/util/utils.js](), [lib/natural/spellcheck/spellcheck.js]()

## Japanese Text Normalizer

The Japanese text normalizer provides utilities for standardizing Japanese text by converting between different character forms (fullwidth/halfwidth) and scripts (hiragana/katakana).

### Functionality Overview

```mermaid
flowchart TD
    input["Japanese Text Input"] --> normalizeJa
    
    subgraph "normalizeJa Function"
        normalizeJa["normalizeJa()"] --> replaceRepeats["Replace Repeat Characters"]
        replaceRepeats --> converter["Apply Converters.normalize()"]
        converter --> fixKana["Fix Fullwidth Kana"]
        fixKana --> fixSymbols["Fix Composite Symbols"]
    end
    
    subgraph "Character Conversions"
        convertersClass["Converters Class"] --> fwToHw["Fullwidth to Halfwidth"]
        convertersClass --> hwToFw["Halfwidth to Fullwidth"]
        convertersClass --> hiraganaToKatakana["Hiragana to Katakana"]
        convertersClass --> katakanaToHiragana["Katakana to Hiragana"]
        
        fwToHw --> alphabet1["Alphabet (ａ→a)"]
        fwToHw --> numbers1["Numbers (１→1)"]
        fwToHw --> symbols1["Symbols (＠→@)"]
        fwToHw --> katakana1["Katakana (ア→ｱ)"]
        
        hwToFw --> alphabet2["Alphabet (a→ａ)"]
        hwToFw --> numbers2["Numbers (1→１)"]
        hwToFw --> symbols2["Symbols (@→＠)"]
        hwToFw --> katakana2["Katakana (ｱ→ア)"]
    end
    
    normalizeJa --> output["Normalized Japanese Text"]
```

Sources: [lib/natural/normalizers/normalizer_ja.js]()

### Using the Japanese Normalizer

The normalizer provides a main function `normalizeJa()` that applies common normalization rules to Japanese text:

1. Replaces repeat characters (e.g., 々)
2. Converts fullwidth alphabets and numbers to halfwidth
3. Converts halfwidth punctuation and katakana to fullwidth
4. Fixes composite symbols

For more granular control, the `Converters` class provides methods for specific transformations:

| Converter Method | Description | Example |
|------------------|-------------|---------|
| `alphabetFH` | Fullwidth to halfwidth alphabets | ａｂｃ → abc |
| `alphabetHF` | Halfwidth to fullwidth alphabets | abc → ａｂｃ |
| `numbersFH` | Fullwidth to halfwidth numbers | １２３ → 123 |
| `numbersHF` | Halfwidth to fullwidth numbers | 123 → １２３ |
| `katakanaFH` | Fullwidth to halfwidth katakana | アイウ → ｱｲｳ |
| `katakanaHF` | Halfwidth to fullwidth katakana | ｱｲｳ → アイウ |
| `hiraganaToKatakana` | Hiragana to katakana | あいう → アイウ |
| `katakanaToHiragana` | Katakana to hiragana | アイウ → あいう |

Sources: [lib/natural/normalizers/normalizer_ja.js:520-628]()

## Sentence Analyzer

The Sentence Analyzer utility analyzes POS-tagged sentence structures to determine sentence types and extract grammatical components.

### Functionality Overview

```mermaid
flowchart TD
    input["POS-Tagged Text"] --> SentenceAnalyzer

    subgraph "SentenceAnalyzer"
        analyze["Constructor"] --> part["part()"]
        analyze --> type["type()"]
        part --> prepositionPhrases["prepositionPhrases()"]
        part --> identifySubject["Identify Subject"]
        part --> identifyPredicate["Identify Predicate"]
        
        type --> determineImplicitYou["Check for Implicit 'You'"]
        type --> checkPunctuation["Check Punctuation"]
        type --> classifySentence["Classify Sentence Type"]
    end
    
    SentenceAnalyzer --> output["Analyzed Sentence"]
    output --> sentenceType["Sentence Type:
    - INTERROGATIVE
    - DECLARATIVE
    - EXCLAMATORY
    - COMMAND
    - UNKNOWN"]
    output --> sentenceParts["Sentence Parts:
    - Subject
    - Predicate
    - Preposition Phrases"]
```

Sources: [lib/natural/analyzers/sentence_analyzer.js]()

### Sentence Types Detection

The sentence analyzer can identify several types of sentences:

- **Interrogative**: Questions (ending with '?', starting with WH-words, etc.)
- **Declarative**: Statements (ending with a period)
- **Exclamatory**: Exclamations (ending with '!')
- **Command**: Imperatives (often with implicit "you" subject)
- **Unknown**: When the type cannot be determined

### Usage Example

The analyzer takes a POS-tagged object and can extract subjects, predicates, and determine sentence types:

```javascript
// Example of using the SentenceAnalyzer
new SentenceAnalyzer(posObject, function(analyzer) {
  analyzer.part(function(analyzer) {
    console.log("Subject: " + analyzer.subjectToString());
    console.log("Predicate: " + analyzer.predicateToString());
    
    analyzer.type(function(analyzer) {
      console.log("Sentence type: " + analyzer.senType);
    });
  });
});
```

Sources: [lib/natural/analyzers/sentence_analyzer.js:47-190]()

## General Utilities

The natural.js library includes several utility functions that support text processing operations.

### Core Utilities

```mermaid
flowchart LR
    subgraph "Utility Functions"
        replacer["replacer()"]
        flip["flip()"]
        merge["merge()"]
    end
    
    subgraph "Usage Examples"
        replacerExample["Create String Replacement Function"]
        flipExample["Exchange Keys and Values"]
        mergeExample["Combine Multiple Objects"]
    end
    
    replacer --> replacerExample
    flip --> flipExample
    merge --> mergeExample
```

Sources: [lib/natural/util/utils.js]()

The utility functions include:

1. **replacer(translationTable)**: Creates a function that efficiently replaces strings based on a translation table.
   - Takes an object mapping strings to their replacements
   - Returns a function that replaces all occurrences in a string
   - Used extensively in normalization procedures

2. **flip(obj)**: Exchanges all keys with their associated values in an object.
   - Useful for creating reverse mappings

3. **merge(...objects)**: Merges multiple objects together.
   - Properties from later objects overwrite earlier ones in case of conflict

Sources: [lib/natural/util/utils.js:34-113]()

## Spellchecker

The natural.js library includes a probabilistic spellchecker based on Peter Norvig's algorithm.

### Spellchecker Architecture

```mermaid
flowchart TD
    input["Misspelled Word"] --> Spellcheck

    subgraph "Spellcheck Class"
        constructor["Initialize with Wordlist"] --> trie["Build Trie Data Structure"]
        constructor --> wordFreq["Calculate Word Frequencies"]
        
        isCorrect["isCorrect() - Check if Word Exists"]
        getCorrections["getCorrections() - Suggest Corrections"]
        editsWithMaxDistance["editsWithMaxDistance() - Generate Candidates"]
        edits["edits() - Calculate Edit Distance 1"]
        
        getCorrections --> editsWithMaxDistance
        editsWithMaxDistance --> edits
        getCorrections --> isCorrect
        getCorrections --> filterAndRank["Filter & Rank Candidates"]
    end
    
    Spellcheck --> suggestions["Correction Suggestions"]
```

Sources: [lib/natural/spellcheck/spellcheck.js]()

### How the Spellchecker Works

1. **Initialization**: The spellchecker is initialized with a wordlist (corpus), which is used to:
   - Build a Trie data structure for efficient word lookup
   - Calculate word frequencies for ranking correction suggestions

2. **Correction Generation**:
   - For a misspelled word, generate all strings within a certain edit distance
   - Filter candidates that are not valid words
   - Rank remaining candidates by their frequency in the corpus
   - Return the ranked list of suggestions

3. **Edit Operations**:
   - Deletions: Remove one character
   - Transpositions: Swap adjacent characters
   - Replacements: Change one character to another
   - Insertions: Add one character

Sources: [lib/natural/spellcheck/spellcheck.js:30-105]()

### Usage Example

```javascript
// Initialize with a wordlist
const spellcheck = new Spellcheck(['apple', 'banana', 'orange', 'pear']);

// Check if a word is spelled correctly
spellcheck.isCorrect('apple');  // true
spellcheck.isCorrect('appel');  // false

// Get correction suggestions
spellcheck.getCorrections('appel', 1);  // ['apple']
```

## Chinese N-grams

Natural.js includes specialized n-gram generation for Chinese text, which treats each character as a token.

```mermaid
flowchart LR
    input["Chinese Text"] --> ngrams["ngrams(sequence, n, startSymbol, endSymbol)"]
    
    subgraph "Specialized Functions"
        bigrams["bigrams(sequence, startSymbol, endSymbol)"]
        trigrams["trigrams(sequence, startSymbol, endSymbol)"]
    end
    
    ngrams --> output["N-gram Sequences"]
    bigrams --> ngrams
    trigrams --> ngrams
```

Sources: [lib/natural/ngrams/ngrams_zh.js]()

The Chinese n-grams module provides functions to generate n-grams, bigrams, and trigrams for Chinese text, with options for start and end symbols. Since Chinese doesn't use spaces between words, each character is treated as a separate token.

Sources: [lib/natural/ngrams/ngrams_zh.js:25-82]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/node.js.yml](.github/workflows/node.js.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [lib/natural/analyzers/SenType.ts](lib/natural/analyzers/SenType.ts)
- [lib/natural/util/storage/docker-compose.yml](lib/natural/util/storage/docker-compose.yml)

</details>



This document provides comprehensive guidance for developers who want to contribute to the natural.js library. It covers the development environment setup, coding standards, testing requirements, and the pull request process. For information about using the library in your own projects, see [Installation and Usage](#1.1).

## Development Environment Setup

Setting up your development environment for natural.js involves a few straightforward steps:

1. **Fork and clone the repository**
   ```bash
   git clone https://github.com/YOUR-USERNAME/natural.git
   cd natural
   ```

2. **Install dependencies**
   ```bash
   npm ci
   ```

3. **Build the project**
   ```bash
   npm run build
   ```

4. **Run tests to verify your setup**
   ```bash
   npm test
   ```

The repository uses TypeScript, with source files in the `lib` directory and compiled output going to the `dist` directory.

### Prerequisites

- Node.js (supported versions: 16.x, 18.x, 20.x)
- Git
- Docker and Docker Compose (optional, for running storage backends)

### Docker Services for Testing

The project uses Docker Compose for providing test services. You can start these services with:

```bash
docker-compose -f lib/natural/util/storage/docker-compose.yml up -d
```

This will start the following services:
- PostgreSQL (port 5432)
- MongoDB (port 27017)
- Redis (port 6379)
- Memcached (port 11211)

Sources: [lib/natural/util/storage/docker-compose.yml:1-29](), [.github/workflows/node.js.yml:20-44]()

## Contribution Workflow

### Contribution Process Diagram

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Push to Fork"]
    F --> G["Create Pull Request"]
    G --> H["CI Pipeline Runs"]
    H -- "Tests Pass" --> I["Code Review"]
    I -- "Approved" --> J["Merged to Master"]
    H -- "Tests Fail" --> D
    I -- "Changes Requested" --> D
```

Sources: [.github/workflows/node.js.yml:9-13]()

### Pull Request Guidelines

1. **Branch naming**: Use descriptive names that reflect the purpose of your changes (e.g., `fix-stemmer-bug`, `add-italian-support`)
2. **Commits**: Write clear, concise commit messages
3. **Testing**: Ensure all tests pass, and add new tests for new functionality
4. **Documentation**: Update relevant documentation for your changes
5. **Code style**: Follow the existing code style of the project

## Project Structure

Understanding the project structure is essential for making contributions in the right places.

### Codebase Organization

```mermaid
flowchart TD
    subgraph "Source Code"
        lib["lib/natural/"]
        tokenizers["tokenizers/"]
        stemmers["stemmers/"]
        classifiers["classifiers/"]
        distance["distance/"]
        tfidf["tfidf/"]
        ngrams["ngrams/"]
        pos["pos/"]
        phonetics["phonetics/"]
        inflectors["inflectors/"]
        sentiment["sentiment/"]
        util["util/"]
        analyzers["analyzers/"]
    end

    subgraph "Tests"
        spec["spec/"]
        unit["unit tests"]
        integration["integration tests"]
    end
    
    subgraph "Build Output"
        dist["dist/"]
    end
    
    subgraph "Documentation"
        docs["docs/"]
    end
    
    lib --> tokenizers & stemmers & classifiers & distance & tfidf & ngrams & pos & phonetics & inflectors & sentiment & util & analyzers
    
    spec --> unit
    spec --> integration
```

Sources: [.gitignore:15-16](), [.npmignore:1-5]()

### Adding New Features

When adding new features or algorithms:

1. Create new files in the appropriate subdirectory of `lib/natural/`
2. Follow the existing patterns for exporting functionality
3. Add comprehensive tests in the `spec/` directory
4. Update the main index file to expose your new functionality
5. Add documentation for your feature

## Testing

Testing is a critical part of the contribution process. All new code should have associated tests.

### Running Tests

```bash
# Run all tests
npm test

# Generate test coverage report
npm run coverage
```

### Test Structure

Tests are organized in the `spec/` directory, mirroring the structure of the `lib/` directory.

### CI/CD Pipeline

```mermaid
flowchart TD
    A["Pull Request Created"] --> B["GitHub Actions CI Triggered"]
    B --> C["Run on Multiple Node Versions"]
    C --> D["Install Dependencies"]
    D --> E["Build Project"]
    E --> F["Run Tests"]
    F --> G["Generate Coverage Report"]
    G --> H["Submit to Coveralls"]
    
    subgraph "Node Versions"
        N16["Node 16.x"]
        N18["Node 18.x"]
        N20["Node 20.x"]
    end
    
    C --> N16 & N18 & N20
```

Sources: [.github/workflows/node.js.yml:45-73]()

## Code Style and Guidelines

### TypeScript Guidelines

The project is written in TypeScript and follows these conventions:

1. Use explicit typing where possible
2. Prefer interfaces over type aliases for object types
3. Use enums for defining related constants
4. Add proper JSDoc comments for public APIs

Example of proper TypeScript usage:

```typescript
// Example from SenType.ts
export const enum SenType {
  Unknown = 'UNKNOWN',
  Command = 'COMMAND',
  Interrogative = 'INTERROGATIVE',
  Exclamatory = 'EXCLAMATORY',
  Declarative = 'DECLARATIVE'
}
```

Sources: [lib/natural/analyzers/SenType.ts:24-30]()

### License Headers

All new files should include the MIT license header as shown in the existing files:

```typescript
/*
Copyright (c) YEAR,
YOUR NAME <YOUR GITHUB URL>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
*/
```

Sources: [lib/natural/analyzers/SenType.ts:1-22]()

## Build and Release Process

The project uses GitHub Actions for building, testing, and releasing to NPM.

### Build Process

```mermaid
flowchart LR
    A["Source Code"] --> B["TypeScript Compiler"]
    B --> C["Output to dist/"]
    C --> D["Package for NPM"]
```

### Release Process

When a new release is created on GitHub, the npm-publish workflow automatically:

1. Builds the project
2. Runs tests to ensure everything works
3. Publishes the package to NPM

```mermaid
flowchart TD
    A["Create GitHub Release"] --> B["Trigger npm-publish Workflow"]
    B --> C["Build Project"]
    C --> D["Run Tests"]
    D --> E["Publish to NPM"]
```

Sources: [.github/workflows/npm-publish.yml:1-37]()

## Common Development Tasks

This table summarizes common development tasks and their associated commands:

| Task | Command | Description |
|------|---------|-------------|
| Install dependencies | `npm ci` | Clean install of dependencies |
| Build | `npm run build` | Compile TypeScript to JavaScript |
| Test | `npm test` | Run all tests |
| Coverage | `npm run coverage` | Generate test coverage report |
| Start test services | `docker-compose -f lib/natural/util/storage/docker-compose.yml up -d` | Start storage services for testing |

## Debugging Tips

When working on natural.js, these debugging techniques may be helpful:

1. Use console.log for basic debugging (but remove before committing)
2. Leverage TypeScript's type checking to catch errors early
3. Use the Node.js debugger or VS Code's debugger for stepping through code
4. Add comprehensive unit tests to isolate issues

## Conclusion

Contributing to natural.js is a rewarding way to improve an important NLP toolkit for the JavaScript ecosystem. By following these guidelines, you'll help maintain the high quality of the codebase and ensure that your contributions are accepted smoothly.

If you have any questions about contributing that aren't covered in this guide, please open an issue on the GitHub repository for clarification.
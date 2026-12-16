<!-- source: DeepWiki mcp.deepwiki.com · repo NaturalNode/natural · page 1 Overview · fetched 2026-11-19 -->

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


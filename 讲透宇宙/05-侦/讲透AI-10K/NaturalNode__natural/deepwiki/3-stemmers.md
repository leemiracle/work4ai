<!-- source: DeepWiki mcp.deepwiki.com · repo NaturalNode/natural · page 3 Stemmers · fetched 2026-11-19 -->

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


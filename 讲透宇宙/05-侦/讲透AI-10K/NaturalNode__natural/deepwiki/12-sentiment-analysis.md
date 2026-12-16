<!-- source: DeepWiki mcp.deepwiki.com · repo NaturalNode/natural · page 12 Sentiment Analysis · fetched 2026-11-19 -->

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


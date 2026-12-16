<!-- source: DeepWiki mcp.deepwiki.com · repo NaturalNode/natural · page 7 N-grams · fetched 2026-11-19 -->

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


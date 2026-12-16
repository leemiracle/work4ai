<!-- source: DeepWiki mcp.deepwiki.com · repo NaturalNode/natural · page 13 Additional Utilities · fetched 2026-11-19 -->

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


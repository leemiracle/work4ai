<!-- source: DeepWiki mcp.deepwiki.com · repo NaturalNode/natural · page 9 POS Tagging · fetched 2026-11-19 -->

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


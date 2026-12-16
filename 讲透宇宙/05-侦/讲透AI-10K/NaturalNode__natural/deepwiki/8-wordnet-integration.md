<!-- source: DeepWiki mcp.deepwiki.com · repo NaturalNode/natural · page 8 WordNet Integration · fetched 2026-11-19 -->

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


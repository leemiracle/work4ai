<!-- source: DeepWiki mcp.deepwiki.com · repo NaturalNode/natural · page 5 String Distance Metrics · fetched 2026-11-19 -->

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


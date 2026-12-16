<!-- source: DeepWiki mcp.deepwiki.com · repo geldata/gel · extra page GROUP and Link Properties · fetched 2026-11-19 -->

# GROUP and Link Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_edgeql_filter.py](tests/test_edgeql_filter.py)
- [tests/test_edgeql_group.py](tests/test_edgeql_group.py)
- [tests/test_edgeql_linkatoms.py](tests/test_edgeql_linkatoms.py)
- [tests/test_edgeql_linkprops.py](tests/test_edgeql_linkprops.py)

</details>



This page documents two powerful features of EdgeQL: the GROUP operation and Link Properties. These features are essential for advanced data modeling and querying in EdgeDB.

## 1. Overview

EdgeDB provides the GROUP operation for organizing query results into groups based on specific criteria, similar to SQL's GROUP BY. Link Properties enable you to attach metadata to relationships between objects, enhancing the expressiveness of your data model.

## 2. GROUP Operation

The GROUP operation aggregates data based on specified grouping keys, allowing for efficient data analysis and summarization.

### 2.1 Basic Syntax

```
GROUP <set> BY <expression>
```

This syntax groups elements of a set by one or more expressions. The result of a GROUP operation has a consistent structure containing:

- `key` - Contains the grouping key values
- `elements` - Contains the grouped elements
- `grouping` - (For advanced grouping) Indicates which fields were used for grouping

```mermaid
flowchart TD
    subgraph "GROUP Operation Result Structure"
        G["GroupResult"]
        K["key"] --> G
        E["elements"] --> G
        GP["grouping?"] --> G
    end
```

Sources: [tests/test_edgeql_group.py:27-104]()

### 2.2 Basic Examples

#### Simple Grouping

```edgeql
GROUP cards::Card {name} BY .element
```

This groups cards by their element (e.g., Water, Fire, Earth, Air) and includes the card name in the result.

#### Using GROUP in a SELECT

```edgeql
SELECT (GROUP cards::Card {name} BY .element)
```

When used within a SELECT statement, the GROUP operation becomes an expression that can be further processed.

Sources: [tests/test_edgeql_group.py:45-103]()

### 2.3 Processing GROUP Results

The result of a GROUP operation can be processed to extract useful information:

```mermaid
flowchart LR
    subgraph "GROUP Results Processing Flow"
        G["GROUP Operation"] --> R["Result Set"]
        R --> S["SELECT Fields"]
        R --> F["Filter"]
        R --> A["Aggregation"]
        R --> O["Order"]
    end
```

#### Selecting Specific Values

```edgeql
SELECT (GROUP Card BY .element) {
    element := .key.element,
    cnt := count(.elements),
}
```

This extracts the element name and counts the number of cards in each group.

#### Filtering GROUP Results

```edgeql
SELECT (GROUP Card BY .element) {
    element := .key.element,
    cnt := count(.elements),
} FILTER .element != 'Water';
```

You can filter group results just like any other query result.

Sources: [tests/test_edgeql_group.py:173-221]()

### 2.4 FOR Loops with GROUP

GROUP results can be iterated over using FOR loops:

```edgeql
FOR g IN (GROUP Card BY .element) UNION (
    element := g.key.element,
    cnt := count(g.elements),
)
```

This pattern is useful for complex transformations of grouped data.

Sources: [tests/test_edgeql_group.py:223-268]()

### 2.5 Advanced Grouping

EdgeDB supports advanced grouping techniques similar to SQL's CUBE and ROLLUP operations.

#### Using CUBE

```edgeql
GROUP Card
USING nowners := count(.owners)
BY CUBE (.element, nowners)
```

This creates groups for all combinations of element and nowners, including partial groups where only one or neither key is specified.

```mermaid
flowchart TD
    subgraph "CUBE Grouping Structure"
        C["CUBE (.element, nowners)"]
        B["Both keys specified"] --> C
        E["Only .element specified"] --> C
        N["Only nowners specified"] --> C
        X["No keys specified (grand total)"] --> C
    end
```

Sources: [tests/test_edgeql_group.py:421-484]()

## 3. Link Properties

Link properties are attributes attached to links (relationships) between objects, providing metadata about the relationship itself.

### 3.1 Link Property Basics

In EdgeDB, links connect object types. Link properties allow you to add attributes to these connections.

```mermaid
flowchart LR
    subgraph "Link Property Concept"
        User["User"] -- "deck link" --> Card["Card"]
        Properties["@count\n@nickname\netc."] -.- "deck link"
    end
```

#### Accessing Link Properties

Link properties are accessed using the `@` symbol after the link name:

```edgeql
SELECT User {
    name,
    deck: {
        name,
        element,
        @count  # Link property
    }
}
```

Sources: [tests/test_edgeql_linkprops.py:37-204]()

### 3.2 Filtering with Link Properties

Link properties can be used in FILTER clauses:

```edgeql
SELECT User {
    name,
    deck: {
        name,
        element,
        @count
    } FILTER .cost = @count
}
```

This example selects only cards where the cost equals the @count link property.

Sources: [tests/test_edgeql_linkprops.py:206-260]()

### 3.3 Using Link Properties with Back-Links

You can access link properties through back-links (reverse traversal of links):

```edgeql
SELECT Card {
    name,
    element,
} FILTER .cost = .<deck[IS User]@count
```

This finds cards where the cost equals the @count property on the back-link from User.

```mermaid
flowchart TD
    subgraph "Back-Link Property Access"
        User["User"] -- "deck (@count)" --> Card["Card"]
        Card -. ".<deck[IS User]@count" .-> User
    end
```

Sources: [tests/test_edgeql_linkprops.py:419-433]()

### 3.4 Aggregating Link Properties

Link properties can be aggregated like regular properties:

```edgeql
SELECT sum(User.deck@count)
```

This calculates the sum of all @count values across all User-to-Card relationships.

Sources: [tests/test_edgeql_linkprops.py:904-923]()

### 3.5 Computed Link Properties

EdgeDB allows for computed link properties:

```edgeql
SELECT User {
    name,
    deck: {
        name, 
        @total_cost
    }
}
```

Where `@total_cost` might be a computed property defined in the schema.

Sources: [tests/test_edgeql_linkprops.py:982-1001]()

## 4. Combining GROUP and Link Properties

You can use link properties in GROUP operations for powerful querying capabilities:

```edgeql
GROUP User.deck BY @count
```

This groups cards in user decks by the @count link property.

```mermaid
flowchart TD
    subgraph "GROUP with Link Properties"
        G["GROUP User.deck BY @count"]
        R1["Group: @count=1"] --> G
        R2["Group: @count=2"] --> G
        R3["Group: @count=3"] --> G
        R4["Group: @count=4"] --> G
    end
```

### 4.1 Advanced Use Cases

#### Grouping and Analyzing Card Distribution

```edgeql
WITH MODULE cards
SELECT (GROUP Card BY .element) {
    element := .key.element,
    by_ownership := (
        GROUP .elements BY .<deck@count
    ) {
        count_in_deck := .key,
        num_cards := count(.elements)
    }
}
```

This query groups cards by element, then within each element group, further groups by the count in users' decks.

Sources: [tests/test_edgeql_group.py:174-221](), [tests/test_edgeql_linkprops.py:684-707]()

## 5. Link Properties vs. Scalar Links

EdgeDB differentiates between link properties and scalar links:

- **Link properties**: Metadata attached to links between objects (annotating relationships)
- **Scalar links**: Direct links to scalar values like strings or numbers (model attributes)

```mermaid
flowchart LR
    subgraph "Link Properties vs. Scalar Links"
        O1["Object"] -- "link with @property" --> O2["Object"]
        O3["Object"] -- "scalar_link" --> S["Scalar Value"]
    end
```

See [test_edgeql_linkatoms.py]() for examples of scalar links.

Sources: [tests/test_edgeql_linkatoms.py:34-87]()

## 6. Best Practices

1. **Clarity in GROUP operations**:
   - Use explicit naming with USING clauses for computed values
   - Consider readability when using complex grouping like CUBE

2. **Link property design**:
   - Use link properties for relationship metadata, not for object attributes
   - Prefer computed link properties for derived values

3. **Performance considerations**:
   - GROUP operations can be resource-intensive with large datasets
   - Be cautious with complex filters on link properties in large datasets

Sources: [tests/test_edgeql_group.py:163-172](), [tests/test_edgeql_linkprops.py:828-851]()

---


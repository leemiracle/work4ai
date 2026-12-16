<!-- source: DeepWiki mcp.deepwiki.com · repo jehna/humanify · extra page Collision Resolution · fetched 2026-11-16 -->

# Collision Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/rename/collision.rs](src/rename/collision.rs)
- [src/rename/safe_name.rs](src/rename/safe_name.rs)

</details>



## Purpose and Scope

The `CollisionResolver` is a scope-aware engine responsible for ensuring that new identifiers suggested by the LLM do not break the semantics of the JavaScript program. Unlike a global "taken names" set, the `CollisionResolver` allows for name reuse in disjoint scopes while strictly preventing shadowing, accidental capture of outer bindings, and collisions with runtime globals.

Sources: [src/rename/collision.rs:47-70]()

## Scope-Aware Detection Logic

The resolver uses a three-pronged approach to detect collisions based on the visibility of identifiers in the JavaScript scope chain.

### 1. Ancestor and Same-Scope Collisions
A candidate name collides if it is already bound in the current scope or any parent scope. This is detected using `Scoping::find_binding`, which traverses the scope tree upwards. This prevents:
*   Redeclaration of a variable in the same scope.
*   Shadowing an existing outer binding that the current scope might need to reference.

Sources: [src/rename/collision.rs:53-55](), [src/rename/collision.rs:168-171]()

### 2. Descendant Scope Collisions (Euler-Tour Indexing)
If a name is already used in a *descendant* scope, renaming an outer variable to that name would cause the descendant's references to be "captured" by the new outer binding. 

To detect this efficiently in $O(\log n)$ time, the `CollisionResolver` implements an **Euler-tour interval index**. Each scope is assigned an `enter` and `exit` index during a depth-first search (DFS). A scope $D$ is a descendant of scope $A$ if and only if:
`enter[A] < enter[D] < exit[A]`

The resolver maintains a `name_scopes` map where each name points to a `BTreeSet` of `enter` indices of scopes where that name is bound. A collision is flagged if any `enter` index for the candidate name falls within the `[enter, exit]` interval of the current declaration scope.

Sources: [src/rename/collision.rs:56-63](), [src/rename/collision.rs:71-79](), [src/rename/collision.rs:99-122]()

### 3. Unresolved Reference Capture
Names that are not declared in the file (e.g., `window`, `process`, or host-provided globals) are tracked as "unresolved references". The resolver prevents renaming a local variable to a global name if that global is referenced anywhere within the local variable's scope chain.

Sources: [src/rename/collision.rs:64-66](), [src/rename/collision.rs:80-83](), [src/rename/collision.rs:134-145]()

## Implementation Data Flow

The following diagram illustrates how `CollisionResolver` builds its internal state from the `oxc_semantic` data structures and validates a candidate name.

```mermaid
graph TD
    subgraph "Initialization: CollisionResolver::new"
        SC["Scoping (oxc)"] --> DFS["DFS Euler Tour"]
        DFS --> EnterExit["enter/exit Maps"]
        SC --> Bindings["iter_bindings()"]
        Bindings --> NameScopes["name_scopes (BTreeSet)"]
        SC --> Unresolved["root_unresolved_references()"]
        Unresolved --> UnresolvedScopes["unresolved_name_scopes"]
    end

    subgraph "Validation: CollisionResolver::collides"
        Candidate["Candidate Name"] --> FindBinding["Scoping::find_binding(ancestors)"]
        Candidate --> RangeQuery["BTreeSet::range(enter..exit)"]
        FindBinding -- "Found" --> Collision["Return: true"]
        RangeQuery -- "In Range" --> Collision
        Candidate --> GlobalCheck["Check unresolved_name_scopes"]
        GlobalCheck -- "Reference in Scope" --> Collision
    end
```

Sources: [src/rename/collision.rs:90-153](), [src/rename/collision.rs:158-208]()

## Deduplication Algorithm

When a collision is detected, the `dedupe` function generates a unique alternative by appending or incrementing a numeric suffix.

### Numeric Suffixing Logic
The algorithm utilizes `split_numeric_suffix` to separate the "stem" from any trailing digits.
*   **New Suffix**: If `index` is taken, it tries `index2`, then `index3`.
*   **Incrementing**: If `index3` is taken, it tries `index4` (avoiding `index32`).
*   **Disjoint Scopes**: Because the resolver is scope-aware, `dedupe` is only invoked when a true visibility collision occurs, preventing the "underscore pileup" common in simpler renamers.

Sources: [src/rename/collision.rs:10-21](), [src/rename/collision.rs:32-45]()

## Identifier Normalization

Before collision resolution, raw LLM suggestions are passed through `to_identifier` in `src/rename/safe_name.rs` to ensure they are valid JavaScript identifiers.

| Input | Output | Reason |
| :--- | :--- | :--- |
| `user-name` | `userName` | Separator collapse & camelCase |
| `this.kLength` | `thisKLength` | Dot separator removal |
| `class` | `_class` | Reserved word protection |
| `123abc` | `_123abc` | Leading digit protection |
| `!!??` | `_` | Empty/Invalid fallback |

Sources: [src/rename/safe_name.rs:10-53](), [src/rename/safe_name.rs:68-147]()

## Relationship to Renaming Pipeline

The `CollisionResolver` is instantiated once per file and updated via the `commit` method whenever a symbol is successfully renamed. This ensures that subsequent renaming operations in the same file respect the newly assigned names.

```mermaid
sequenceDiagram
    participant R as Renamer
    participant CR as CollisionResolver
    participant LLM as LLM Provider

    R->>LLM: Request name for "a"
    LLM-->>R: Suggests "count"
    R->>CR: collides("count", scope_id)
    CR-->>R: false
    R->>CR: commit("count", scope_id)
    Note over CR: Update name_scopes with new enter index
```

Sources: [src/rename/collision.rs:211-218]()

---


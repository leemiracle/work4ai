<!-- source: DeepWiki mcp.deepwiki.com · repo JonathanSalwan/Triton · extra page AST Context and Optimizations · fetched 2026-11-16 -->

# AST Context and Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/ast/ast.cpp](src/libtriton/ast/ast.cpp)
- [src/libtriton/ast/astContext.cpp](src/libtriton/ast/astContext.cpp)
- [src/libtriton/ast/representations/astPythonRepresentation.cpp](src/libtriton/ast/representations/astPythonRepresentation.cpp)
- [src/libtriton/ast/representations/astSmtRepresentation.cpp](src/libtriton/ast/representations/astSmtRepresentation.cpp)
- [src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp](src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp)
- [src/libtriton/bindings/python/objects/pyAstContext.cpp](src/libtriton/bindings/python/objects/pyAstContext.cpp)
- [src/libtriton/includes/triton/ast.hpp](src/libtriton/includes/triton/ast.hpp)
- [src/libtriton/includes/triton/astContext.hpp](src/libtriton/includes/triton/astContext.hpp)
- [src/libtriton/includes/triton/astEnums.hpp](src/libtriton/includes/triton/astEnums.hpp)
- [src/libtriton/includes/triton/astPythonRepresentation.hpp](src/libtriton/includes/triton/astPythonRepresentation.hpp)
- [src/libtriton/includes/triton/astSmtRepresentation.hpp](src/libtriton/includes/triton/astSmtRepresentation.hpp)

</details>



This document describes the `AstContext` class, which serves as a factory for creating AST nodes, and the optimization mechanisms that simplify symbolic expressions during construction. This includes algebraic optimizations, constant folding, garbage collection, and parent-child relationship management.

For information about the structure and types of AST nodes, see [AST Node Types](#3.2.1). For symbolic simplification techniques applied after node construction, see [Symbolic Simplification](#3.3).

---

## Overview

The `AstContext` class implements a factory pattern for creating AST nodes with built-in optimization capabilities. All nodes in Triton's AST system are created through an `AstContext` instance, which applies optimizations during construction based on configured modes. The context also manages node lifecycle through a level-based garbage collection strategy and maintains parent-child relationships using weak pointers to prevent memory leaks.

**Sources:** [src/libtriton/includes/triton/astContext.hpp:51-364](), [src/libtriton/ast/astContext.cpp:23-26]()

---

## AstContext Factory Pattern

The `AstContext` class acts as a centralized factory for creating all AST nodes. Each node creation method follows a consistent pattern: allocate the node, initialize its properties, optionally apply optimizations, and register it for garbage collection.

```mermaid
graph TB
    subgraph "AstContext Factory"
        Factory["AstContext<br/>(Factory)"]
        Modes["modes::SharedModes<br/>(Configuration)"]
        Nodes["std::deque&lt;SharedAbstractNode&gt;<br/>(GC Registry)"]
        ValueMap["valueMapping<br/>(Variable State)"]
        AstRep["AstRepresentation<br/>(Output Format)"]
    end
    
    subgraph "Node Creation Flow"
        Request["bvadd(expr1, expr2)"]
        Check1{"AST_OPTIMIZATIONS<br/>enabled?"}
        Optimize["Apply algebraic rules:<br/>0 + A → A<br/>A + 0 → A"]
        Allocate["std::make_shared<br/>&lt;BvaddNode&gt;(expr1, expr2)"]
        Init["node->init()"]
        Check2{"CONSTANT_FOLDING<br/>enabled?"}
        Fold["node->isSymbolized()?<br/>No: bv(evaluate(), size)"]
        Collect["collect(node)"]
        Return["Return SharedAbstractNode"]
    end
    
    Request --> Check1
    Check1 -->|Yes| Optimize
    Check1 -->|No| Allocate
    Optimize --> Allocate
    Allocate --> Init
    Init --> Check2
    Check2 -->|Yes| Fold
    Check2 -->|No| Collect
    Fold --> Collect
    Collect --> Return
    
    Factory --> Request
    Modes --> Check1
    Modes --> Check2
    Collect --> Nodes
```

### Factory Methods

The `AstContext` provides builder methods for each node type. These methods are responsible for:

1. **Validation**: Checking operand types and sizes
2. **Optimization**: Applying simplification rules before allocation
3. **Allocation**: Creating the shared pointer to the node
4. **Initialization**: Calling `init()` to compute properties (size, eval, hash, level, symbolized)
5. **Collection**: Registering the node for garbage collection
6. **Folding**: Replacing concrete expressions with bitvector constants

Example builder method structure for `bvadd`:

| Step | Code Location | Action |
|------|---------------|--------|
| Check optimizations | [src/libtriton/ast/astContext.cpp:111-119]() | Test if `AST_OPTIMIZATIONS` mode is enabled and apply identity rules |
| Allocate node | [src/libtriton/ast/astContext.cpp:121-123]() | Create `std::make_shared<BvaddNode>` |
| Initialize | [src/libtriton/ast/astContext.cpp:124]() | Call `node->init()` to compute properties |
| Constant folding | [src/libtriton/ast/astContext.cpp:126-130]() | If `CONSTANT_FOLDING` enabled and not symbolized, return concrete value |
| Collect | [src/libtriton/ast/astContext.cpp:132]() | Register node in garbage collection system |

**Sources:** [src/libtriton/ast/astContext.cpp:110-133](), [src/libtriton/includes/triton/astContext.hpp:74-364]()

---

## Algebraic Optimizations

When the `AST_OPTIMIZATIONS` mode is enabled, the `AstContext` applies algebraic simplification rules during node construction. These optimizations reduce AST complexity by recognizing mathematical identities and replacing operations with simpler equivalent expressions.

```mermaid
graph LR
    subgraph "Addition Optimizations"
        Add1["0 + A"] --> A1["A"]
        Add2["A + 0"] --> A2["A"]
    end
    
    subgraph "Bitwise AND Optimizations"
        And1["0 & A"] --> Z1["0"]
        And2["A & 0"] --> Z2["0"]
        And3["A & -1"] --> A3["A"]
        And4["-1 & A"] --> A4["A"]
        And5["A & A"] --> A5["A"]
    end
    
    subgraph "Bitwise OR Optimizations"
        Or1["0 | A"] --> A6["A"]
        Or2["A | 0"] --> A7["A"]
        Or3["-1 | A"] --> M1["-1"]
        Or4["A | -1"] --> M2["-1"]
        Or5["A | A"] --> A8["A"]
    end
    
    subgraph "Bitwise XOR Optimizations"
        Xor1["A ^ 0"] --> A9["A"]
        Xor2["0 ^ A"] --> A10["A"]
        Xor3["A ^ A"] --> Z3["0"]
    end
    
    subgraph "Subtraction Optimizations"
        Sub1["A - 0"] --> A11["A"]
        Sub2["0 - A"] --> N1["-A"]
        Sub3["A - A"] --> Z4["0"]
    end
    
    subgraph "Multiplication Optimizations"
        Mul1["0 * A"] --> Z5["0"]
        Mul2["A * 0"] --> Z6["0"]
        Mul3["1 * A"] --> A12["A"]
        Mul4["A * 1"] --> A13["A"]
    end
    
    subgraph "Division Optimizations"
        Div1["A / 1"] --> A14["A"]
    end
    
    subgraph "Shift Optimizations"
        Shl1["0 << A"] --> Z7["0"]
        Shl2["A << 0"] --> A15["A"]
        Shl3["A << B≥size"] --> Z8["0"]
        Shr1["0 >> A"] --> Z9["0"]
        Shr2["A >> 0"] --> A16["A"]
        Shr3["A >> B≥size"] --> Z10["0"]
    end
```

### Implementation Pattern

Each optimized operation follows this pattern:

1. **Early exit for identity**: Return simplified operand without allocation
2. **Node allocation**: If no optimization applies, allocate the node normally
3. **Deferred folding**: Constant folding happens after allocation

### Optimization Examples

| Operation | Rule | Code Location |
|-----------|------|---------------|
| `bvadd` | `0 + A → A` | [src/libtriton/ast/astContext.cpp:112-114]() |
| `bvadd` | `A + 0 → A` | [src/libtriton/ast/astContext.cpp:116-118]() |
| `bvand` | `0 & A → 0` | [src/libtriton/ast/astContext.cpp:138-140]() |
| `bvand` | `A & -1 → A` | [src/libtriton/ast/astContext.cpp:146-148]() |
| `bvand` | `A & A → A` | [src/libtriton/ast/astContext.cpp:154-156]() |
| `bvor` | `0 | A → A` | [src/libtriton/ast/astContext.cpp:339-341]() |
| `bvor` | `A | A → A` | [src/libtriton/ast/astContext.cpp:355-357]() |
| `bvxor` | `A ^ A → 0` | [src/libtriton/ast/astContext.cpp:734-736]() |
| `bvsub` | `A - A → 0` | [src/libtriton/ast/astContext.cpp:605-607]() |
| `bvmul` | `A * 1 → A` | [src/libtriton/ast/astContext.cpp:253-255]() |
| `bvsdiv` | `A / 1 → A` | [src/libtriton/ast/astContext.cpp:477-479]() |
| `bvshl` | `A << B≥size → 0` | [src/libtriton/ast/astContext.cpp:525-527]() |
| `bvlshr` | `A >> B≥size → 0` | [src/libtriton/ast/astContext.cpp:219-221]() |

### Specialized Optimizations

**Concatenation Simplification** ([src/libtriton/ast/astContext.cpp:770-776]()):
- Merges adjacent `extract` operations into a single extract when possible
- Reduces AST depth for bit-field operations

**Extract Simplification** ([src/libtriton/ast/astContext.cpp:813-823]()):
- Returns the original expression if extracting the full size: `extract(high=size-1, low=0, expr) → expr`
- Simplifies nested extracts into a single extract operation

**Rotation with Symbolic Index** ([src/libtriton/ast/astContext.cpp:399-407](), [441-457]()):
- When `SYMBOLIZE_INDEX_ROTATION` mode is enabled, transforms rotation operations into shifts and ORs
- `bvrol(expr, rot) → (expr << (rot % size)) | (expr >> (size - (rot % size)))`
- Otherwise, concretizes the rotation amount to avoid solver complexity

**Sources:** [src/libtriton/ast/astContext.cpp:110-750](), [src/libtriton/includes/triton/astContext.hpp:88-340]()

---

## Constant Folding

Constant folding evaluates AST subtrees containing only concrete values and replaces them with bitvector constants. This optimization reduces AST size and simplifies solver queries by eliminating trivial computations.

```mermaid
graph TB
    subgraph "Before Constant Folding"
        Before["bvadd(bv(5, 8), bv(3, 8))<br/>Type: BVADD_NODE<br/>Children: 2<br/>Symbolized: false"]
    end
    
    subgraph "After Constant Folding"
        After["bv(8, 8)<br/>Type: BV_NODE<br/>Children: 0<br/>Symbolized: false"]
    end
    
    Before -->|"evaluate() = 8<br/>isSymbolized() = false"| After
    
    subgraph "Mixed Example (No Folding)"
        Mixed["bvadd(var(SymVar_0), bv(3, 8))<br/>Symbolized: true"]
        NoFold["No folding:<br/>contains symbolic variable"]
        Mixed --> NoFold
    end
```

### Folding Conditions

Constant folding applies when:
1. **Mode enabled**: `CONSTANT_FOLDING` mode is set in the context's modes
2. **Not symbolized**: The node's `isSymbolized()` method returns `false`
3. **After initialization**: Folding occurs after `init()` computes the concrete value

### Implementation

The constant folding check appears in most node builders:

```cpp
if (this->modes->isModeEnabled(triton::modes::CONSTANT_FOLDING)) {
  if (node->isSymbolized() == false) {
    return this->bv(node->evaluate(), node->getBitvectorSize());
  }
}
```

**Key Properties:**

| Property | Description | Code Reference |
|----------|-------------|----------------|
| `node->evaluate()` | Returns the concrete value computed during `init()` | [src/libtriton/includes/triton/ast.hpp:154-155]() |
| `node->isSymbolized()` | Returns `true` if the subtree contains a `VARIABLE_NODE` or `REFERENCE_NODE` | [src/libtriton/includes/triton/ast.hpp:133-134]() |
| `node->getBitvectorSize()` | Returns the bit width of the expression | [src/libtriton/includes/triton/ast.hpp:122]() |

### Examples of Folded Operations

| Expression | Before Folding | After Folding |
|------------|----------------|---------------|
| `(5 + 3)` | `BVADD_NODE` with 2 children | `BV_NODE(8)` |
| `(0xFF & 0x0F)` | `BVAND_NODE` with 2 children | `BV_NODE(0x0F)` |
| `(10 << 2)` | `BVSHL_NODE` with 2 children | `BV_NODE(40)` |
| `extract(7, 0, 0x1234)` | `EXTRACT_NODE` with 1 child | `BV_NODE(0x34)` |
| `concat(0x12, 0x34)` | `CONCAT_NODE` with 2 children | `BV_NODE(0x1234)` |

**Sources:** [src/libtriton/ast/astContext.cpp:126-130](), [164-168](), [225-233](), [src/libtriton/includes/triton/astContext.hpp:51-364]()

---

## Garbage Collection Strategy

The `AstContext` implements a level-based garbage collection strategy to prevent stack overflow during recursive destruction of large AST trees. Nodes are kept alive at regular depth intervals (every 10,000 levels), allowing the destructor chain to be broken into manageable chunks.

```mermaid
graph TB
    subgraph "Node Creation and Collection"
        Create["Node created<br/>level = 1"]
        ChildLevel["Child 1: level = 2<br/>Child 2: level = 2"]
        DeepNode["Deep node: level = 10,000"]
        VeryDeep["Very deep: level = 20,000"]
        
        Create --> ChildLevel
        ChildLevel --> DeepNode
        DeepNode --> VeryDeep
    end
    
    subgraph "Collection Registry"
        Deque["std::deque&lt;SharedAbstractNode&gt;<br/>nodes"]
        L10k["node at level 10,000"]
        L20k["node at level 20,000"]
        L30k["node at level 30,000"]
        
        Deque --> L10k
        Deque --> L20k
        Deque --> L30k
    end
    
    subgraph "Garbage Collection"
        GC["garbage() called"]
        Check["For each node:<br/>use_count == 1?"]
        Remove["Remove from deque"]
        Keep["Keep in deque"]
        
        GC --> Check
        Check -->|Yes| Remove
        Check -->|No| Keep
    end
    
    DeepNode -.registered.-> L10k
    VeryDeep -.registered.-> L20k
    
    style L10k fill:#f9f9f9
    style L20k fill:#f9f9f9
    style L30k fill:#f9f9f9
```

### Level-Based Collection

The `collect()` method registers nodes at specific depth levels:

```cpp
SharedAbstractNode AstContext::collect(const SharedAbstractNode& node) {
  triton::uint32 lvl = node->getLevel();
  if (lvl != 0 && (lvl % 10000) == 0) {
    this->nodes.push_front(node);
  }
  return node;
}
```

**How It Works:**

1. **Level calculation**: Each node's level is computed as `max(child->getLevel()) + 1`
2. **Checkpoint registration**: Nodes at levels 10,000, 20,000, 30,000, etc., are kept in `nodes` deque
3. **Reference holding**: The deque holds a `SharedAbstractNode`, keeping the reference count above zero
4. **Controlled destruction**: When the root node is destroyed, recursion stops at checkpoints
5. **Incremental cleanup**: Next allocation triggers `garbage()`, which continues destruction

### Garbage Collection

The `garbage()` method removes nodes that are no longer referenced:

```cpp
void AstContext::garbage(void) {
  this->nodes.erase(std::remove_if(this->nodes.begin(), this->nodes.end(),
    [](const SharedAbstractNode& n) {
      return (n.use_count() == 1 ? true : false);
    }), this->nodes.end()
  );
}
```

**Reference Counting:**
- `use_count() == 1` means only the `nodes` deque holds a reference
- The node and its descendants are safe to delete
- Nodes still referenced elsewhere (use_count > 1) are kept

### Why This Approach?

| Problem | Solution |
|---------|----------|
| Stack overflow on deep AST destruction | Break recursion at regular intervals |
| Memory leaks from circular references | Use weak pointers for parent relationships |
| Premature node deletion | Register checkpoint nodes to keep subtrees alive |
| Manual memory management complexity | Use shared pointers with automatic cleanup |

**Sources:** [src/libtriton/ast/astContext.cpp:46-71](), [src/libtriton/includes/triton/astContext.hpp:64-87]()

---

## Parent-Child Relationship Management

AST nodes track both their children (owned references) and their parents (weak references). This bidirectional relationship enables AST transformations while preventing reference cycles that would cause memory leaks.

```mermaid
graph TB
    subgraph "Node Relationships"
        Parent1["BvaddNode<br/>(parent1)<br/>use_count: 2"]
        Parent2["BvmulNode<br/>(parent2)<br/>use_count: 2"]
        Child["BvNode<br/>(value: 42)<br/>use_count: 3"]
        
        Parent1 -->|"children[0]<br/>SharedAbstractNode"| Child
        Parent2 -->|"children[0]<br/>SharedAbstractNode"| Child
        Child -.->|"parents[parent1*]<br/>WeakAbstractNode"| Parent1
        Child -.->|"parents[parent2*]<br/>WeakAbstractNode"| Parent2
    end
    
    subgraph "Parent Map Structure"
        Map["std::unordered_map<br/>AbstractNode*,<br/>std::pair<uint32, WeakAbstractNode>>"]
        Entry1["parent1* → (count: 1, weak_ptr)"]
        Entry2["parent2* → (count: 2, weak_ptr)"]
        
        Map --> Entry1
        Map --> Entry2
    end
    
    subgraph "Reference Counting"
        SetP["setParent(p)"]
        Check1{"p in map?"}
        Increment["count++"]
        Insert["Insert (p, (1, weak_ptr))"]
        
        SetP --> Check1
        Check1 -->|Yes| Increment
        Check1 -->|No| Insert
    end
```

### Parent Tracking with Weak Pointers

Each `AbstractNode` maintains a map of its parents:

```cpp
std::unordered_map<AbstractNode*, std::pair<triton::uint32, WeakAbstractNode>> parents;
```

**Map Structure:**
- **Key**: Raw pointer to parent node (for fast lookup)
- **Value pair**:
  - `triton::uint32`: Reference count (how many times this parent uses this child)
  - `WeakAbstractNode`: Weak pointer to parent (doesn't increase reference count)

### Parent Management Methods

| Method | Purpose | Code Location |
|--------|---------|---------------|
| `setParent(AbstractNode* p)` | Adds or increments parent reference | [src/libtriton/ast/ast.cpp:205-223]() |
| `removeParent(AbstractNode* p)` | Decrements or removes parent reference | [src/libtriton/ast/ast.cpp:226-235]() |
| `getParents()` | Returns vector of living parent nodes | [src/libtriton/ast/ast.cpp:187-202]() |
| `setChild(index, child)` | Replaces child and updates parent links | [src/libtriton/ast/ast.cpp:250-270]() |
| `initParents()` | Reinitializes parent properties after modification | [src/libtriton/ast/ast.cpp:174-179]() |

### setParent Implementation

The `setParent` method handles reference counting:

1. **Lookup**: Check if parent is already in the map
2. **Existing parent**: Increment the counter
3. **New parent**: Insert with counter = 1 and create weak pointer
4. **Expired weak pointer**: Remove old entry and insert fresh one

### Child Replacement

The `setChild` method maintains parent-child consistency:

```cpp
void AbstractNode::setChild(triton::uint32 index, const SharedAbstractNode& child) {
  if (this->children[index] != child) {
    /* Remove the parent of the old child */
    this->children[index]->removeParent(this);
    
    /* Setup the parent of the child */
    child->setParent(this);
    
    /* Setup the child of the parent */
    this->children[index] = child;
    
    /* Init parents */
    child->initParents();
  }
}
```

### Why Weak Pointers?

| Aspect | With Weak Pointers | Without Weak Pointers |
|--------|-------------------|----------------------|
| Reference cycles | Avoided | Would occur |
| Memory leaks | Prevented | Guaranteed |
| Parent queries | `getParents()` filters expired | N/A |
| Ownership semantics | Clear: children own, parents observe | Ambiguous |

### Parent Reinitialization

After modifying a node, `initParents()` propagates changes upward:

```cpp
void AbstractNode::initParents(void) {
  auto ancestors = parentsExtraction(this->shared_from_this(), false);
  for (auto& sp : ancestors) {
    sp->init();
  }
}
```

This ensures that properties like `symbolized`, `level`, and `hash` remain consistent across the AST.

**Sources:** [src/libtriton/ast/ast.cpp:174-270](), [src/libtriton/includes/triton/ast.hpp:68-189]()

---

## Node Initialization and Properties

Every AST node undergoes initialization to compute its properties. The `init()` method is called immediately after node construction and is responsible for calculating derived attributes.

### Computed Properties

| Property | Type | Purpose | Computation |
|----------|------|---------|-------------|
| `size` | `triton::uint32` | Bitvector size in bits | Inherited from children or specified |
| `eval` | `triton::uint512` | Concrete value | Computed from operation on children's values |
| `hash` | `triton::uint512` | Structural hash | Based on type, children hashes, and level |
| `level` | `triton::uint32` | Tree depth | `max(children[i]->getLevel()) + 1` |
| `symbolized` | `bool` | Contains symbolic variables | OR of all children's `symbolized` flags |
| `logical` | `bool` | Returns boolean (1-bit) | Based on node type |
| `array` | `bool` | Array theory node | Based on node type |

### Initialization Pattern

Each node type implements `init(bool withParents=false)`:

```cpp
void BvaddNode::init(bool withParents) {
  // Validate children
  if (this->children.size() < 2)
    throw triton::exceptions::Ast("BvaddNode::init(): Must take at least two children.");
  
  // Validate sizes match
  if (this->children[0]->getBitvectorSize() != this->children[1]->getBitvectorSize())
    throw triton::exceptions::Ast("BvaddNode::init(): Must take two nodes of same size.");
  
  // Compute properties
  this->size       = this->children[0]->getBitvectorSize();
  this->eval       = ((this->children[0]->evaluate() + this->children[1]->evaluate()) 
                      & this->getBitvectorMask());
  this->level      = 1;
  this->symbolized = false;
  
  // Propagate information from children
  for (triton::uint32 index = 0; index < this->children.size(); index++) {
    this->children[index]->setParent(this);
    this->symbolized |= this->children[index]->isSymbolized();
    this->level = std::max(this->children[index]->getLevel() + 1, this->level);
  }
  
  // Optionally reinitialize parents
  if (withParents) {
    this->initParents();
  }
  
  // Compute hash
  this->initHash();
}
```

### Hash Computation

Hash values enable structural comparison and caching. The hash combines:
- Node type
- Number of children
- Children's hashes (possibly position-dependent)
- Level (via rotation)

Example from `BvaddNode`:

```cpp
void BvaddNode::initHash(void) {
  triton::uint512 s = this->children.size();
  
  this->hash = static_cast<triton::uint64>(this->type);
  if (s) this->hash = this->hash * s;
  for (triton::uint32 index = 0; index < this->children.size(); index++) {
    this->hash = this->hash * this->children[index]->getHash();
  }
  
  this->hash = triton::ast::rotl(this->hash, this->level);
}
```

For non-commutative operations (shifts, extracts), position matters:

```cpp
this->hash = this->hash * triton::ast::hash2n(this->children[index]->getHash(), index+1);
```

**Sources:** [src/libtriton/ast/ast.cpp:483-526](), [src/libtriton/includes/triton/ast.hpp:108-189]()

---

## Integration with Configuration Modes

The `AstContext` behavior is controlled by configuration modes from the `triton::modes::Modes` system. These modes are shared across the entire Triton context and affect optimization strategies.

```mermaid
graph TB
    subgraph "Modes Configuration"
        ModesObj["modes::SharedModes<br/>(shared pointer)"]
        Check["isModeEnabled(mode_e)"]
    end
    
    subgraph "Optimization Modes"
        AstOpt["AST_OPTIMIZATIONS<br/>Enable algebraic rules"]
        ConstFold["CONSTANT_FOLDING<br/>Replace concrete subexprs"]
        SymIdx["SYMBOLIZE_INDEX_ROTATION<br/>Symbolic shift amounts"]
    end
    
    subgraph "Memory Modes"
        MemArray["MEMORY_ARRAY<br/>Use SMT array theory"]
        AlignedMem["ALIGNED_MEMORY<br/>Optimize aligned accesses"]
    end
    
    subgraph "AstContext Methods"
        Bvadd["bvadd(e1, e2)"]
        Bvrol["bvrol(expr, rot)"]
        
        Bvadd -->|check| AstOpt
        Bvadd -->|check| ConstFold
        Bvrol -->|check| SymIdx
    end
    
    ModesObj --> Check
    Check --> AstOpt
    Check --> ConstFold
    Check --> SymIdx
    Check --> MemArray
    Check --> AlignedMem
```

### Mode Effects

| Mode | Effect on AstContext | Code Example |
|------|---------------------|--------------|
| `AST_OPTIMIZATIONS` | Enables algebraic simplifications in node builders | [src/libtriton/ast/astContext.cpp:111]() |
| `CONSTANT_FOLDING` | Replaces concrete expressions with bitvector values | [src/libtriton/ast/astContext.cpp:126-130]() |
| `SYMBOLIZE_INDEX_ROTATION` | Keeps rotation amounts symbolic instead of concretizing | [src/libtriton/ast/astContext.cpp:399-407]() |
| `MEMORY_ARRAY` | Uses `ARRAY_NODE` for memory instead of bitvector loads/stores | Referenced in symbolic engine |
| `ALIGNED_MEMORY` | Enables aligned memory access optimizations | Referenced in symbolic engine |

### Mode Checking Pattern

All mode-dependent optimizations follow this pattern:

```cpp
if (this->modes->isModeEnabled(triton::modes::MODE_NAME)) {
  // Apply optimization or transformation
}
```

### Mode Sharing

The `AstContext` receives a `SharedModes` pointer during construction:

```cpp
AstContext::AstContext(const triton::modes::SharedModes& modes)
  : modes(modes) {
}
```

This ensures that:
- All contexts in a Triton instance share the same configuration
- Mode changes affect all future node creations
- No need to pass modes to individual node builder calls

**Sources:** [src/libtriton/ast/astContext.cpp:23-26](), [src/libtriton/includes/triton/astContext.hpp:55-56](), [src/libtriton/includes/triton/modes.hpp:1-200]()

---

## Representation Modes

The `AstContext` supports multiple output formats for AST nodes through the `AstRepresentation` interface. The representation mode determines how nodes are formatted when printed.

### Supported Representations

| Mode | Description | Example Output |
|------|-------------|----------------|
| `SMT_REPRESENTATION` | SMT-LIB2 format | `(bvadd #x0000000000000005 #x0000000000000003)` |
| `PYTHON_REPRESENTATION` | Python-like syntax | `((0x5 + 0x3) & 0xFF)` |
| `PCODE_REPRESENTATION` | P-Code format | `INT_ADD 0x5:8 0x3:8` |

### Implementation

The `AstContext` holds an `AstRepresentation` object:

```cpp
triton::ast::representations::AstRepresentation astRepresentation;
```

Representation methods are delegated:

```cpp
std::ostream& AstContext::print(std::ostream& stream, AbstractNode* node) {
  return this->astRepresentation.print(stream, node);
}
```

### Setting Representation Mode

```cpp
void AstContext::setRepresentationMode(triton::ast::representations::mode_e mode);
triton::ast::representations::mode_e AstContext::getRepresentationMode(void) const;
```

**Sources:** [src/libtriton/includes/triton/astContext.hpp:59](), [src/libtriton/includes/triton/astRepresentation.hpp:1-100](), [src/libtriton/ast/representations/astSmtRepresentation.cpp:1-500](), [src/libtriton/ast/representations/astPythonRepresentation.cpp:1-500]()

---

## Variable Management

The `AstContext` tracks concrete values for symbolic variables through the `valueMapping` structure. This enables variable evaluation and constraint concretization.

### Value Mapping Structure

```cpp
std::unordered_map<std::string, std::pair<triton::ast::WeakAbstractNode, triton::uint512>> valueMapping;
```

**Map Contents:**
- **Key**: Variable name (e.g., `"SymVar_0"`)
- **Value pair**:
  - `WeakAbstractNode`: Weak pointer to the variable's AST node
  - `triton::uint512`: Current concrete value

### Variable Management Methods

| Method | Purpose | Code Location |
|--------|---------|---------------|
| `initVariable(name, value, node)` | Register a new variable with initial value | [src/libtriton/includes/triton/astContext.hpp:342]() |
| `updateVariable(name, value)` | Update a variable's concrete value | [src/libtriton/includes/triton/astContext.hpp:345]() |
| `getVariableNode(name)` | Retrieve the AST node for a variable | [src/libtriton/includes/triton/astContext.hpp:348]() |
| `getVariableValue(name)` | Retrieve the concrete value of a variable | [src/libtriton/includes/triton/astContext.hpp:354]() |

### Usage Pattern

1. **Creation**: Symbolic variable created by symbolic engine
2. **Registration**: `initVariable()` called with name, value, and node
3. **Evaluation**: Variable node's `evaluate()` returns the registered value
4. **Update**: `updateVariable()` modifies the concrete value
5. **Query**: Nodes referencing the variable see updated values

**Sources:** [src/libtriton/includes/triton/astContext.hpp:61-62](), [src/libtriton/includes/triton/astContext.hpp:341-354]()

---

## Summary

The `AstContext` class implements a sophisticated factory pattern for AST node creation with integrated optimizations. Key design principles include:

- **Factory Pattern**: Centralized node creation with consistent initialization
- **Mode-Based Behavior**: Configurable optimizations through shared modes
- **Algebraic Simplification**: Identity and equivalence rules applied during construction
- **Constant Folding**: Automatic evaluation of concrete expressions
- **Level-Based GC**: Prevention of stack overflow in deep AST destruction
- **Weak Parent Pointers**: Bidirectional relationships without reference cycles
- **Multiple Representations**: Pluggable output formats (SMT-LIB2, Python, P-Code)
- **Variable Tracking**: Concrete value management for symbolic variables

This architecture enables Triton to build and manipulate complex symbolic expressions efficiently while maintaining memory safety and allowing user customization through configuration modes.

**Sources:** [src/libtriton/includes/triton/astContext.hpp:51-374](), [src/libtriton/ast/astContext.cpp:1-1500](), [src/libtriton/includes/triton/ast.hpp:1-850](), [src/libtriton/ast/ast.cpp:1-5000]()

---


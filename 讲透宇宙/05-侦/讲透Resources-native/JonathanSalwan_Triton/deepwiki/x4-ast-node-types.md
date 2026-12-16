<!-- source: DeepWiki mcp.deepwiki.com · repo JonathanSalwan/Triton · extra page AST Node Types · fetched 2026-11-16 -->

# AST Node Types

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



This document describes the 50+ Abstract Syntax Tree (AST) node types available in Triton's AST system. These node types form the building blocks for representing instruction semantics, symbolic expressions, and constraints in a standardized tree structure.

For information about creating and managing AST nodes, see [AST Context and Optimizations](#3.2.2). For the overall symbolic execution system, see [Symbolic Execution System](#3).

---

## Node Type Overview

Triton provides specialized node classes for representing bitvector operations, logical operations, memory access, and symbolic references. Each node type corresponds to an operation in SMT-LIB2 theory or represents a structural element of the AST.

All node types inherit from the `AbstractNode` base class and are identified by the `triton::ast::ast_e` enumeration defined in [src/libtriton/includes/triton/astEnums.hpp:29-87](). Node types use prime number values for efficient hashing.

Sources: [src/libtriton/includes/triton/astEnums.hpp:29-87](), [src/libtriton/includes/triton/ast.hpp:68-189]()

---

## Node Class Hierarchy

```mermaid
graph TB
    AbstractNode["AbstractNode<br/>(Base Class)"]
    
    subgraph Concrete["Concrete Value Nodes"]
        BvNode["BvNode<br/>(_ bv&lt;value&gt; &lt;size&gt;)"]
        IntegerNode["IntegerNode<br/>(integer value)"]
        StringNode["StringNode<br/>(string value)"]
    end
    
    subgraph Arithmetic["Arithmetic Operation Nodes"]
        BvaddNode["BvaddNode<br/>(bvadd x y)"]
        BvsubNode["BvsubNode<br/>(bvsub x y)"]
        BvmulNode["BvmulNode<br/>(bvmul x y)"]
        BvnegNode["BvnegNode<br/>(bvneg x)"]
        BvsdivNode["BvsdivNode<br/>(bvsdiv x y)"]
        BvudivNode["BvudivNode<br/>(bvudiv x y)"]
    end
    
    subgraph Bitwise["Bitwise Operation Nodes"]
        BvandNode["BvandNode<br/>(bvand x y)"]
        BvorNode["BvorNode<br/>(bvor x y)"]
        BvxorNode["BvxorNode<br/>(bvxor x y)"]
        BvnotNode["BvnotNode<br/>(bvnot x)"]
        BvnandNode["BvnandNode<br/>(bvnand x y)"]
        BvnorNode["BvnorNode<br/>(bvnor x y)"]
    end
    
    subgraph Comparison["Comparison Nodes"]
        BvsltNode["BvsltNode<br/>(bvslt x y)"]
        BvultNode["BvultNode<br/>(bvult x y)"]
        EqualNode["EqualNode<br/>(= x y)"]
        DistinctNode["DistinctNode<br/>(distinct x y)"]
    end
    
    subgraph Logical["Logical Operation Nodes"]
        LandNode["LandNode<br/>(and x y)"]
        LorNode["LorNode<br/>(or x y)"]
        LnotNode["LnotNode<br/>(not x)"]
        IteNode["IteNode<br/>(ite if then else)"]
    end
    
    subgraph Memory["Memory/Array Nodes"]
        ArrayNode["ArrayNode<br/>(Array (_ BitVec n) (_ BitVec 8))"]
        SelectNode["SelectNode<br/>(select array index)"]
        StoreNode["StoreNode<br/>(store array index value)"]
    end
    
    subgraph Reference["Reference Nodes"]
        VariableNode["VariableNode<br/>(symbolic variable)"]
        ReferenceNode["ReferenceNode<br/>(ref!&lt;id&gt;)"]
    end
    
    subgraph Structural["Structural Nodes"]
        ConcatNode["ConcatNode<br/>(concat x y ...)"]
        ExtractNode["ExtractNode<br/>((_ extract hi lo) x)"]
        SxNode["SxNode<br/>((_ sign_extend n) x)"]
        ZxNode["ZxNode<br/>((_ zero_extend n) x)"]
    end
    
    AbstractNode --> BvNode
    AbstractNode --> IntegerNode
    AbstractNode --> StringNode
    AbstractNode --> BvaddNode
    AbstractNode --> BvsubNode
    AbstractNode --> BvmulNode
    AbstractNode --> BvandNode
    AbstractNode --> BvorNode
    AbstractNode --> BvxorNode
    AbstractNode --> BvsltNode
    AbstractNode --> BvultNode
    AbstractNode --> EqualNode
    AbstractNode --> LandNode
    AbstractNode --> LorNode
    AbstractNode --> IteNode
    AbstractNode --> ArrayNode
    AbstractNode --> SelectNode
    AbstractNode --> StoreNode
    AbstractNode --> VariableNode
    AbstractNode --> ReferenceNode
    AbstractNode --> ConcatNode
    AbstractNode --> ExtractNode
    AbstractNode --> SxNode
    AbstractNode --> ZxNode
```

Sources: [src/libtriton/includes/triton/ast.hpp:68-836](), [src/libtriton/includes/triton/astEnums.hpp:29-87]()

---

## Node Categories and Types

### Concrete Value Nodes

These nodes represent concrete values without symbolic content.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `BV_NODE` | `BvNode` | `(_ bv<value> <size>)` | Bitvector constant with specified bit width |
| `INTEGER_NODE` | `IntegerNode` | `<integer>` | Integer value used for indices and sizes |
| `STRING_NODE` | `StringNode` | `"<string>"` | String literal for debugging/annotations |

Sources: [src/libtriton/includes/triton/ast.hpp:574-701](), [src/libtriton/ast/ast.cpp:3229-3315]()

### Arithmetic Operation Nodes

Bitvector arithmetic operations following two's complement semantics.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `BVADD_NODE` | `BvaddNode` | `(bvadd x y)` | Bitvector addition modulo 2^n |
| `BVSUB_NODE` | `BvsubNode` | `(bvsub x y)` | Bitvector subtraction modulo 2^n |
| `BVMUL_NODE` | `BvmulNode` | `(bvmul x y)` | Bitvector multiplication modulo 2^n |
| `BVNEG_NODE` | `BvnegNode` | `(bvneg x)` | Two's complement negation |
| `BVSDIV_NODE` | `BvsdivNode` | `(bvsdiv x y)` | Signed division (rounds toward zero) |
| `BVUDIV_NODE` | `BvudivNode` | `(bvudiv x y)` | Unsigned division |
| `BVSMOD_NODE` | `BvsmodNode` | `(bvsmod x y)` | Signed remainder (sign follows divisor) |
| `BVSREM_NODE` | `BvsremNode` | `(bvsrem x y)` | Signed remainder (sign follows dividend) |
| `BVUREM_NODE` | `BvuremNode` | `(bvurem x y)` | Unsigned remainder |

Sources: [src/libtriton/includes/triton/ast.hpp:253-548](), [src/libtriton/ast/ast.cpp:474-2161]()

### Bitwise Operation Nodes

Binary operations on bitvectors at the bit level.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `BVAND_NODE` | `BvandNode` | `(bvand x y)` | Bitwise AND |
| `BVOR_NODE` | `BvorNode` | `(bvor x y)` | Bitwise OR |
| `BVXOR_NODE` | `BvxorNode` | `(bvxor x y)` | Bitwise XOR |
| `BVNOT_NODE` | `BvnotNode` | `(bvnot x)` | Bitwise NOT (one's complement) |
| `BVNAND_NODE` | `BvnandNode` | `(bvnand x y)` | Bitwise NAND |
| `BVNOR_NODE` | `BvnorNode` | `(bvnor x y)` | Bitwise NOR |
| `BVXNOR_NODE` | `BvxnorNode` | `(bvxnor x y)` | Bitwise XNOR |

Sources: [src/libtriton/includes/triton/ast.hpp:264-570](), [src/libtriton/ast/ast.cpp:528-2085]()

### Shift and Rotate Nodes

Bit manipulation operations for shifting and rotating bitvectors.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `BVSHL_NODE` | `BvshlNode` | `(bvshl x y)` | Shift left (fill with zeros) |
| `BVLSHR_NODE` | `BvlshrNode` | `(bvlshr x y)` | Logical shift right (fill with zeros) |
| `BVASHR_NODE` | `BvashrNode` | `(bvashr x y)` | Arithmetic shift right (sign extend) |
| `BVROL_NODE` | `BvrolNode` | `((_ rotate_left n) x)` | Rotate left by n bits |
| `BVROR_NODE` | `BvrorNode` | `((_ rotate_right n) x)` | Rotate right by n bits |

Sources: [src/libtriton/includes/triton/ast.hpp:274-383](), [src/libtriton/ast/ast.cpp:582-1160]()

### Comparison Nodes

Relational operations returning boolean (1-bit bitvector) results.

| Node Type | Class | SMT-LIB2 Syntax | Signedness | Description |
|-----------|-------|-----------------|------------|-------------|
| `BVSLT_NODE` | `BvsltNode` | `(bvslt x y)` | Signed | Signed less than |
| `BVSLE_NODE` | `BvsleNode` | `(bvsle x y)` | Signed | Signed less than or equal |
| `BVSGT_NODE` | `BvsgtNode` | `(bvsgt x y)` | Signed | Signed greater than |
| `BVSGE_NODE` | `BvsgeNode` | `(bvsge x y)` | Signed | Signed greater than or equal |
| `BVULT_NODE` | `BvultNode` | `(bvult x y)` | Unsigned | Unsigned less than |
| `BVULE_NODE` | `BvuleNode` | `(bvule x y)` | Unsigned | Unsigned less than or equal |
| `BVUGT_NODE` | `BvugtNode` | `(bvugt x y)` | Unsigned | Unsigned greater than |
| `BVUGE_NODE` | `BvugeNode` | `(bvuge x y)` | Unsigned | Unsigned greater than or equal |
| `EQUAL_NODE` | `EqualNode` | `(= x y)` | N/A | Equality (works on any type) |
| `DISTINCT_NODE` | `DistinctNode` | `(distinct x y)` | N/A | Disequality |

Sources: [src/libtriton/includes/triton/ast.hpp:397-647](), [src/libtriton/ast/ast.cpp:1758-2906]()

### Logical Operation Nodes

Boolean logic operations on 1-bit bitvectors.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `LAND_NODE` | `LandNode` | `(and x y ...)` | Logical AND |
| `LOR_NODE` | `LorNode` | `(or x y ...)` | Logical OR |
| `LXOR_NODE` | `LxorNode` | `(xor x y ...)` | Logical XOR |
| `LNOT_NODE` | `LnotNode` | `(not x)` | Logical NOT |
| `IFF_NODE` | `IffNode` | `(iff x y)` | If and only if (logical equivalence) |
| `ITE_NODE` | `IteNode` | `(ite cond then else)` | If-then-else conditional |

Sources: [src/libtriton/includes/triton/ast.hpp:678-785](), [src/libtriton/ast/ast.cpp:3091-3488]()

### Structural Manipulation Nodes

Operations for manipulating the structure and size of bitvectors.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `CONCAT_NODE` | `ConcatNode` | `(concat x y ...)` | Concatenate bitvectors (MSB to LSB) |
| `EXTRACT_NODE` | `ExtractNode` | `((_ extract hi lo) x)` | Extract bits [hi:lo] from bitvector |
| `SX_NODE` | `SxNode` | `((_ sign_extend n) x)` | Sign extend by n bits |
| `ZX_NODE` | `ZxNode` | `((_ zero_extend n) x)` | Zero extend by n bits |
| `BSWAP_NODE` | `BswapNode` | `(bswap x)` | Byte swap (reverse byte order) |

Sources: [src/libtriton/includes/triton/ast.hpp:242-249](), [src/libtriton/ast/ast.cpp:418-473](), [src/libtriton/ast/ast.cpp:2982-3228]()

### Memory and Array Nodes

SMT array theory operations for modeling memory.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `ARRAY_NODE` | `ArrayNode` | `(Array (_ BitVec idx) (_ BitVec 8))` | Array declaration (memory model) |
| `SELECT_NODE` | `SelectNode` | `(select array index)` | Read byte from array at index |
| `STORE_NODE` | `StoreNode` | `(store array index value)` | Write byte to array at index |

The `ArrayNode` maintains an internal `std::unordered_map<triton::uint64, triton::uint8>` for concrete memory values, enabling both symbolic and concrete evaluation.

Sources: [src/libtriton/includes/triton/ast.hpp:193-227](), [src/libtriton/ast/ast.cpp:287-363](), [src/libtriton/ast/ast.cpp:3689-3849]()

### Symbolic Reference Nodes

Nodes that reference symbolic variables and expressions.

| Node Type | Class | Syntax | Description |
|-----------|-------|--------|-------------|
| `VARIABLE_NODE` | `VariableNode` | `SymVar_<id>` | Reference to a symbolic variable |
| `REFERENCE_NODE` | `ReferenceNode` | `ref!<id>` | Reference to a symbolic expression (SSA) |

The `VariableNode` wraps a `SharedSymbolicVariable` and the `ReferenceNode` wraps a `SharedSymbolicExpression`, providing the connection between AST nodes and the symbolic engine's state.

Sources: [src/libtriton/includes/triton/ast.hpp:789-819](), [src/libtriton/ast/ast.cpp:3489-3601]()

### Declaration and Quantifier Nodes

Special nodes for SMT-LIB2 declarations and quantified formulas.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `DECLARE_NODE` | `DeclareNode` | `(declare-fun name () sort)` | Variable or array declaration |
| `LET_NODE` | `LetNode` | `(let ((alias expr)) body)` | Local binding |
| `FORALL_NODE` | `ForallNode` | `(forall ((x BitVec)) body)` | Universal quantification |
| `ASSERT_NODE` | `AssertNode` | `(assert expr)` | Assertion statement |

Sources: [src/libtriton/includes/triton/ast.hpp:618-675](), [src/libtriton/ast/ast.cpp:2907-3090]()

### Compound Node

| Node Type | Class | Syntax | Description |
|-----------|-------|--------|-------------|
| `COMPOUND_NODE` | `CompoundNode` | `[expr1 expr2 ...]` | Container for multiple expressions |

Used to group multiple AST nodes together without semantic meaning, primarily for returning multiple results.

Sources: [src/libtriton/includes/triton/ast.hpp:585-597](), [src/libtriton/ast/ast.cpp:3316-3368]()

---

## AbstractNode Core Attributes

All AST nodes inherit common attributes from the `AbstractNode` base class:

```mermaid
graph LR
    AbstractNode["AbstractNode"]
    
    subgraph Identification["Identification"]
        type["type: ast_e<br/>(prime number enum)"]
        hash["hash: uint512<br/>(cached for performance)"]
    end
    
    subgraph Evaluation["Evaluation"]
        eval["eval: uint512<br/>(concrete value)"]
        size["size: uint32<br/>(bitvector width)"]
    end
    
    subgraph Properties["Properties"]
        symbolized["symbolized: bool<br/>(contains symbolic vars)"]
        logical["logical: bool<br/>(1-bit boolean result)"]
        array["array: bool<br/>(array type)"]
    end
    
    subgraph Structure["Structure"]
        children["children: vector&lt;SharedAbstractNode&gt;<br/>(operands)"]
        parents["parents: map&lt;AbstractNode*, pair&lt;count, weak_ptr&gt;&gt;<br/>(reference counting)"]
        level["level: uint32<br/>(tree depth)"]
    end
    
    subgraph Context["Context"]
        ctxt["ctxt: SharedAstContext<br/>(factory context)"]
    end
    
    AbstractNode --> type
    AbstractNode --> hash
    AbstractNode --> eval
    AbstractNode --> size
    AbstractNode --> symbolized
    AbstractNode --> logical
    AbstractNode --> array
    AbstractNode --> children
    AbstractNode --> parents
    AbstractNode --> level
    AbstractNode --> ctxt
```

Sources: [src/libtriton/includes/triton/ast.hpp:68-189](), [src/libtriton/ast/ast.cpp:31-286]()

### Key Attribute Details

| Attribute | Type | Purpose |
|-----------|------|---------|
| `type` | `triton::ast::ast_e` | Node type identifier (prime number for hashing) |
| `hash` | `triton::uint512` | Cached hash value computed during `init()` |
| `eval` | `triton::uint512` | Concrete evaluation result |
| `size` | `triton::uint32` | Bitvector size in bits (0 for arrays, 1 for logical) |
| `symbolized` | `bool` | True if any descendant is a `VARIABLE_NODE` |
| `logical` | `bool` | True if result is 1-bit boolean |
| `array` | `bool` | True for `ARRAY_NODE` and `STORE_NODE` |
| `children` | `std::vector<SharedAbstractNode>` | Ordered child nodes (operands) |
| `parents` | `std::unordered_map` | Parent nodes with reference counts |
| `level` | `triton::uint32` | Maximum depth from leaves (1 + max child level) |
| `ctxt` | `SharedAstContext` | Factory context that created this node |

Sources: [src/libtriton/includes/triton/ast.hpp:74-106](), [src/libtriton/ast/ast.cpp:31-48]()

---

## Node Initialization and Lifecycle

### Creation Through AstContext

All AST nodes are created through factory methods in the `AstContext` class, never directly instantiated.

```mermaid
graph LR
    User["User Code"]
    AstContext["AstContext<br/>(Factory)"]
    Node["Concrete Node<br/>(e.g., BvaddNode)"]
    
    User -->|"ctx->bvadd(x, y)"| AstContext
    AstContext -->|"std::make_shared&lt;BvaddNode&gt;"| Node
    AstContext -->|"node->init()"| Node
    AstContext -->|"collect(node)"| Node
    Node -->|"SharedAbstractNode"| User
    
    subgraph "Init Process"
        direction TB
        Init1["1. Validate children"]
        Init2["2. Compute size/eval"]
        Init3["3. Update symbolized flag"]
        Init4["4. Set parent pointers"]
        Init5["5. Compute level"]
        Init6["6. initHash()"]
        
        Init1 --> Init2 --> Init3 --> Init4 --> Init5 --> Init6
    end
    
    Node -.-> Init1
```

Sources: [src/libtriton/ast/astContext.cpp:110-133](), [src/libtriton/ast/ast.cpp:483-525]()

### Initialization Process

Each node type implements the `init(bool withParents = false)` method following this pattern:

1. **Validation**: Check number and types of children (e.g., matching bitvector sizes)
2. **Size Computation**: Set `size` attribute based on operation semantics
3. **Concrete Evaluation**: Compute `eval` by evaluating operation on children's `eval` values
4. **Symbolization Propagation**: Set `symbolized = true` if any child is symbolized
5. **Parent Registration**: Call `setParent(this)` on each child to establish bidirectional links
6. **Level Computation**: Set `level = 1 + max(child levels)`
7. **Hash Computation**: Call `initHash()` to compute and cache the node's hash

Example from `BvaddNode::init()`:

```cpp
// Validation
if (this->children.size() < 2)
  throw triton::exceptions::Ast("BvaddNode::init(): Must take at least two children.");
if (this->children[0]->getBitvectorSize() != this->children[1]->getBitvectorSize())
  throw triton::exceptions::Ast("BvaddNode::init(): Must take two nodes of same size.");

// Size and evaluation
this->size = this->children[0]->getBitvectorSize();
this->eval = ((this->children[0]->evaluate() + this->children[1]->evaluate()) & this->getBitvectorMask());

// Propagate symbolization and level
for (triton::uint32 index = 0; index < this->children.size(); index++) {
  this->children[index]->setParent(this);
  this->symbolized |= this->children[index]->isSymbolized();
  this->level = std::max(this->children[index]->getLevel() + 1, this->level);
}

// Hash computation
this->initHash();
```

Sources: [src/libtriton/ast/ast.cpp:483-525]()

### Hash Computation

Each node type computes a unique hash combining:
- The node `type` value (prime number)
- The number of children
- The hash values of all children (order-sensitive for non-commutative operations)
- A rotation based on tree `level`

Most operations use commutative hashing (simple multiplication), but non-commutative operations like shifts use `hash2n()` to incorporate position:

```cpp
// Commutative (e.g., BvaddNode)
void BvaddNode::initHash(void) {
  triton::uint512 s = this->children.size();
  this->hash = static_cast<triton::uint64>(this->type);
  if (s) this->hash = this->hash * s;
  for (triton::uint32 index = 0; index < this->children.size(); index++) {
    this->hash = this->hash * this->children[index]->getHash();
  }
  this->hash = triton::ast::rotl(this->hash, this->level);
}

// Non-commutative (e.g., BvshlNode)
void BvshlNode::initHash(void) {
  triton::uint512 s = this->children.size();
  this->hash = static_cast<triton::uint64>(this->type);
  if (s) this->hash = this->hash * s;
  for (triton::uint32 index = 0; index < this->children.size(); index++) {
    this->hash = this->hash * triton::ast::hash2n(this->children[index]->getHash(), index+1);
  }
  this->hash = triton::ast::rotl(this->hash, this->level);
}
```

Sources: [src/libtriton/ast/ast.cpp:515-525](), [src/libtriton/ast/ast.cpp:2148-2161]()

---

## Node Type Queries

### Type Identification

```cpp
// Get node type
triton::ast::ast_e type = node->getType();

// Check specific type
if (node->getType() == triton::ast::BVADD_NODE) { ... }
```

### Property Queries

```cpp
// Check if node contains symbolic variables
bool isSymbolic = node->isSymbolized();

// Check if result is boolean (1-bit)
bool isLogical = node->isLogical();

// Check if node is array type
bool isArray = node->isArray();

// Check if MSB is set (signed interpretation)
bool isSigned = node->isSigned();

// Get bitvector size
triton::uint32 size = node->getBitvectorSize();

// Get concrete value
triton::uint512 value = node->evaluate();
```

The `isLogical()` method returns true for comparison nodes (`BVSLT_NODE`, `EQUAL_NODE`, etc.) and logical operation nodes (`LAND_NODE`, `LNOT_NODE`, etc.). For `ITE_NODE` and `REFERENCE_NODE`, it propagates the `logical` flag from their operands.

Sources: [src/libtriton/ast/ast.cpp:72-135](), [src/libtriton/includes/triton/ast.hpp:118-157]()

---

## Parent-Child Relationships

AST nodes maintain bidirectional relationships between parents and children for efficient tree traversal and garbage collection.

### Parent Tracking

The `parents` map uses reference counting to handle cases where the same parent uses a child multiple times (e.g., `xor rax, rax` where `rax` appears twice):

```cpp
std::unordered_map<AbstractNode*, std::pair<triton::uint32, WeakAbstractNode>> parents;
```

- **Key**: Raw pointer to parent node
- **Value**: Pair of (reference count, weak_ptr to parent)

### Setting Parents

```cpp
void AbstractNode::setParent(AbstractNode* p) {
  auto it = parents.find(p);
  
  if (it == parents.end()) {
    // First time this parent uses this child
    SharedAbstractNode A = p->shared_from_this();
    this->parents.insert(std::make_pair(p, std::make_pair(1, WeakAbstractNode(A))));
  }
  else {
    if (it->second.second.expired()) {
      // Parent was garbage collected, re-add
      parents.erase(it);
      SharedAbstractNode A = p->shared_from_this();
      this->parents.insert(std::make_pair(p, std::make_pair(1, WeakAbstractNode(A))));
    }
    else {
      // Parent already exists, increment count
      it->second.first += 1;
    }
  }
}
```

### Removing Parents

When updating a child, the old parent reference is decremented and removed if count reaches zero:

```cpp
void AbstractNode::removeParent(AbstractNode* p) {
  auto it = this->parents.find(p);
  if (it == parents.end())
    return;
  
  it->second.first--;
  if (it->second.first == 0)
    this->parents.erase(it);
}
```

### Child Replacement

The `setChild(index, child)` method handles parent bookkeeping:

```cpp
void AbstractNode::setChild(triton::uint32 index, const SharedAbstractNode& child) {
  if (this->children[index] != child) {
    // Remove parent from old child
    this->children[index]->removeParent(this);
    
    // Set parent on new child
    child->setParent(this);
    
    // Update child pointer
    this->children[index] = child;
    
    // Reinitialize parent chain
    child->initParents();
  }
}
```

Sources: [src/libtriton/ast/ast.cpp:205-270]()

---

## Logical vs Bitvector Nodes

Triton distinguishes between logical (boolean) nodes and bitvector nodes:

### Logical Nodes

Return 1-bit bitvector results representing boolean values:

- All comparison nodes: `BVSLT_NODE`, `BVULT_NODE`, `EQUAL_NODE`, etc.
- All logical operations: `LAND_NODE`, `LOR_NODE`, `LNOT_NODE`, `IFF_NODE`
- Returns: `(_ bv1 1)` for true, `(_ bv0 1)` for false

### Bitvector Nodes

Return n-bit bitvector results:

- Arithmetic operations: `BVADD_NODE`, `BVMUL_NODE`, etc.
- Bitwise operations: `BVAND_NODE`, `BVOR_NODE`, etc.
- Concrete values: `BV_NODE`
- Size preserved through operations

### Type Propagation

The `ITE_NODE` (if-then-else) propagates the type from its branches:

```cpp
// The condition must be logical
this->children[0]->isLogical() == true

// The result type matches the branches
this->logical = this->children[1]->isLogical();
```

Similarly, `REFERENCE_NODE` propagates types from the referenced expression.

Sources: [src/libtriton/ast/ast.cpp:84-113](), [src/libtriton/ast/ast.cpp:3418-3488]()

---

## Special Node Types

### ArrayNode Memory Model

The `ArrayNode` represents memory as an SMT array with an internal concrete memory map:

```cpp
class ArrayNode : public AbstractNode {
private:
  std::unordered_map<triton::uint64, triton::uint8> memory;  // Concrete values
  triton::uint32 indexSize;  // Address space size in bits
  
public:
  void store(triton::uint64 addr, triton::uint8 value);
  triton::uint8 select(triton::uint64 addr) const;
  std::unordered_map<triton::uint64, triton::uint8>& getMemory(void);
};
```

This dual representation enables:
- **Symbolic reasoning**: Using SMT array theory for solver queries
- **Concrete execution**: Direct memory access for non-symbolic addresses

Sources: [src/libtriton/includes/triton/ast.hpp:193-227](), [src/libtriton/ast/ast.cpp:287-363]()

### VariableNode and SymbolicVariable

The `VariableNode` wraps a `SharedSymbolicVariable` to represent symbolic input:

```cpp
class VariableNode : public AbstractNode {
protected:
  triton::engines::symbolic::SharedSymbolicVariable symVar;
  
public:
  VariableNode(const triton::engines::symbolic::SharedSymbolicVariable& symVar);
  triton::engines::symbolic::SharedSymbolicVariable getSymbolicVariable(void);
};
```

When printed, it displays as `SymVar_<id>` where `<id>` is the unique variable identifier from the symbolic engine.

Sources: [src/libtriton/includes/triton/ast.hpp:789-806](), [src/libtriton/ast/ast.cpp:3489-3538]()

### ReferenceNode and SSA

The `ReferenceNode` implements Single Static Assignment (SSA) by referencing symbolic expressions:

```cpp
class ReferenceNode : public AbstractNode {
protected:
  triton::engines::symbolic::SharedSymbolicExpression expr;
  
public:
  ReferenceNode(const triton::engines::symbolic::SharedSymbolicExpression& expr);
  triton::engines::symbolic::SharedSymbolicExpression getSymbolicExpression(void);
};
```

References appear as `ref!<id>` in output. The AST can be "unrolled" to expand all references into their full expressions.

Sources: [src/libtriton/includes/triton/ast.hpp:789-819](), [src/libtriton/ast/ast.cpp:3540-3601]()

---

## Node Type Enumeration

The complete enumeration from `triton::ast::ast_e`:

| Enum Value | Numeric | Category |
|------------|---------|----------|
| `INVALID_NODE` | 0 | Special |
| `ANY_NODE` | 0 | Special (wildcard) |
| `ASSERT_NODE` | 3 | Declaration |
| `BSWAP_NODE` | 5 | Structural |
| `BVADD_NODE` | 7 | Arithmetic |
| `BVAND_NODE` | 13 | Bitwise |
| `BVASHR_NODE` | 17 | Shift |
| `BVLSHR_NODE` | 19 | Shift |
| `BVMUL_NODE` | 23 | Arithmetic |
| `BVNAND_NODE` | 29 | Bitwise |
| `BVNEG_NODE` | 31 | Arithmetic |
| `BVNOR_NODE` | 37 | Bitwise |
| `BVNOT_NODE` | 41 | Bitwise |
| `BVOR_NODE` | 43 | Bitwise |
| `BVROL_NODE` | 47 | Rotate |
| `BVROR_NODE` | 53 | Rotate |
| `BVSDIV_NODE` | 59 | Arithmetic |
| `BVSGE_NODE` | 61 | Comparison |
| `BVSGT_NODE` | 67 | Comparison |
| `BVSHL_NODE` | 71 | Shift |
| `BVSLE_NODE` | 73 | Comparison |
| `BVSLT_NODE` | 79 | Comparison |
| `BVSMOD_NODE` | 83 | Arithmetic |
| `BVSREM_NODE` | 89 | Arithmetic |
| `BVSUB_NODE` | 97 | Arithmetic |
| `BVUDIV_NODE` | 101 | Arithmetic |
| `BVUGE_NODE` | 103 | Comparison |
| `BVUGT_NODE` | 107 | Comparison |
| `BVULE_NODE` | 109 | Comparison |
| `BVULT_NODE` | 113 | Comparison |
| `BVUREM_NODE` | 127 | Arithmetic |
| `BVXNOR_NODE` | 131 | Bitwise |
| `BVXOR_NODE` | 137 | Bitwise |
| `BV_NODE` | 139 | Concrete |
| `COMPOUND_NODE` | 149 | Structural |
| `CONCAT_NODE` | 151 | Structural |
| `DECLARE_NODE` | 157 | Declaration |
| `DISTINCT_NODE` | 163 | Comparison |
| `EQUAL_NODE` | 167 | Comparison |
| `EXTRACT_NODE` | 173 | Structural |
| `FORALL_NODE` | 179 | Quantifier |
| `IFF_NODE` | 181 | Logical |
| `INTEGER_NODE` | 191 | Concrete |
| `ITE_NODE` | 193 | Logical |
| `LAND_NODE` | 197 | Logical |
| `LET_NODE` | 199 | Declaration |
| `LNOT_NODE` | 211 | Logical |
| `LOR_NODE` | 223 | Logical |
| `LXOR_NODE` | 227 | Logical |
| `REFERENCE_NODE` | 229 | Reference |
| `STRING_NODE` | 233 | Concrete |
| `SX_NODE` | 239 | Structural |
| `VARIABLE_NODE` | 241 | Reference |
| `ZX_NODE` | 251 | Structural |
| `ARRAY_NODE` | 257 | Memory |
| `SELECT_NODE` | 263 | Memory |
| `STORE_NODE` | 269 | Memory |

Prime numbers are used to ensure unique hash values when combined via multiplication.

Sources: [src/libtriton/includes/triton/astEnums.hpp:29-87]()

---

## Python Namespace

All node types are exposed in the Python API through the `AST_NODE` namespace:

```python
from triton import AST_NODE

# Access node type constants
if node.getType() == AST_NODE.BVADD:
    print("This is an addition node")

# Available constants:
# AST_NODE.ANY, AST_NODE.ARRAY, AST_NODE.ASSERT, AST_NODE.BSWAP,
# AST_NODE.BV, AST_NODE.BVADD, AST_NODE.BVAND, AST_NODE.BVASHR,
# ... (all 50+ node types)
```

Sources: [src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp:93-150]()

---


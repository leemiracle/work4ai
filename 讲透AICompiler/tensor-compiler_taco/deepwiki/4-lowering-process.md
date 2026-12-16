<!-- source: DeepWiki mcp.deepwiki.com · repo tensor-compiler/taco · page 4 Lowering Process · fetched 2026-11-17 -->

# Lowering Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/index_notation/index_notation.h](include/taco/index_notation/index_notation.h)
- [include/taco/index_notation/kernel.h](include/taco/index_notation/kernel.h)
- [include/taco/lower/lower.h](include/taco/lower/lower.h)
- [include/taco/lower/lowerer_impl.h](include/taco/lower/lowerer_impl.h)
- [src/index_notation/index_notation.cpp](src/index_notation/index_notation.cpp)
- [src/index_notation/kernel.cpp](src/index_notation/kernel.cpp)
- [src/index_notation/transformations.cpp](src/index_notation/transformations.cpp)
- [src/lower/iteration_graph.cpp](src/lower/iteration_graph.cpp)
- [src/lower/iteration_graph.h](src/lower/iteration_graph.h)
- [src/lower/lower.cpp](src/lower/lower.cpp)
- [src/lower/lowerer_impl.cpp](src/lower/lowerer_impl.cpp)
- [src/lower/merge_lattice.cpp](src/lower/merge_lattice.cpp)
- [src/util/files.cpp](src/util/files.cpp)
- [test/tests-lower.cpp](test/tests-lower.cpp)
- [test/tests-scheduling-eval.cpp](test/tests-scheduling-eval.cpp)
- [test/tests-scheduling.cpp](test/tests-scheduling.cpp)

</details>



The lowering process in TACO (Tensor Algebra Compiler) transforms high-level index notation into a lower-level Intermediate Representation (IR) that can be used for code generation. This crucial step bridges the gap between the mathematical representation of tensor operations and the executable code that implements them. The lowering process handles the complexities of sparse tensor formats, iteration strategies, and optimization opportunities.

## Overview of the Lowering Flow

The lowering process in TACO follows a structured pipeline that transforms high-level tensor expressions into executable code.

```mermaid
flowchart TD
    IndexStmt["Index Statement"] --> LowerStep["Lowering Process"]
    LowerStep --> IR["Intermediate Representation"]
    
    IndexStmt -- "isLowerable()" --> LowerStep
    
    subgraph "Lowering Process"
        Lowerer["Lowerer"] --> LowererImpl["LowererImpl"]
        LowererImpl --> VisitStmts["Visit Statements\n(Assignment, Forall, etc.)"]
        LowererImpl --> VisitExprs["Visit Expressions\n(Access, Literal, etc.)"]
        VisitStmts --> MergeLattice["Merge Lattice Construction"]
        VisitExprs --> MergeLattice
        MergeLattice --> IRGeneration["IR Code Generation"]
    end
    
    IR --> CodeGen["Code Generation"]
    IR --> Execution["Execution"]
```

Sources: [src/lower/lower.cpp:47-64](), [src/lower/lowerer_impl.cpp:25-79]()

### Key Components of the Lowering System

```mermaid
classDiagram
    class Lowerer {
        +LowererImpl* impl
        +Lowerer()
        +Lowerer(LowererImpl*)
        +getLowererImpl()
    }
    
    class LowererImpl {
        +lower(IndexStmt, string, bool, bool, bool, bool) IR::Stmt
        #lowerAssignment(Assignment) IR::Stmt
        #lowerForall(Forall) IR::Stmt
        #lowerAccess(Access) IR::Expr
        #lowerLiteral(Literal) IR::Expr
        -Visitor visitor
    }
    
    class MergeLattice {
        +points() vector~MergePoint~
        +iterators() set~Iterator~
        +tensorRegionsToKeep() set~set~Iterator~~
        +make(Forall, Iterators, ProvenanceGraph, set~IndexVar~)
    }
    
    class MergePoint {
        +iterators() vector~Iterator~
        +locators() vector~Iterator~
        +results() vector~Iterator~
        +isOmitter() bool
    }
    
    Lowerer --> LowererImpl : contains
    LowererImpl --> MergeLattice : creates
    MergeLattice --> MergePoint : contains
```

Sources: [include/taco/lower/lowerer_impl.h:52-133](), [src/lower/merge_lattice.cpp:20-42]()

## The Lowering Pipeline

### 1. Preparation for Lowering

Before lowering begins, TACO ensures that the index statement is in a form that can be lowered:

```cpp
ir::Stmt lower(IndexStmt stmt, std::string name, 
               bool assemble, bool compute, bool pack, bool unpack,
               Lowerer lowerer) {
  string reason;
  taco_iassert(isLowerable(stmt, &reason))
      << "Not lowerable, because " << reason << ": " << stmt;
  
  ir::Stmt lowered = lowerer.getLowererImpl()->lower(stmt, name, assemble, compute, pack, unpack);
  return lowered;
}
```

The `isLowerable` function performs checks to ensure the index statement is in concrete index notation, which is a prerequisite for lowering.

Sources: [src/lower/lower.cpp:47-64]()

### 2. The Lowerer Interface

The `Lowerer` class acts as an interface to the actual lowering implementation, allowing for different lowering strategies:

```cpp
Lowerer::Lowerer() : impl(new LowererImplImperative()) {}

Lowerer::Lowerer(LowererImpl* impl) : impl(impl) {}

std::shared_ptr<LowererImpl> Lowerer::getLowererImpl() {
  return impl;
}
```

Sources: [src/lower/lower.cpp:36-45]()

### 3. LowererImpl and the Visitor Pattern

The core of the lowering process is in the `LowererImpl` class, which uses the visitor pattern to traverse the index notation tree:

```mermaid
flowchart TD
    IndexStmt["IndexStmt"] --> Visitor["LowererImpl::Visitor"]
    Visitor --> AssignmentNode["AssignmentNode"]
    Visitor --> ForallNode["ForallNode"]
    Visitor --> WhereNode["WhereNode"]
    Visitor --> SequenceNode["SequenceNode"]
    
    IndexExpr["IndexExpr"] --> Visitor
    Visitor --> AccessNode["AccessNode"]
    Visitor --> LiteralNode["LiteralNode"]
    Visitor --> BinaryOpNodes["Binary Op Nodes\n(Add, Mul, etc.)"]
    Visitor --> UnaryOpNodes["Unary Op Nodes\n(Neg, Sqrt, etc.)"]
    
    AssignmentNode --> LowerAssignment["lowerAssignment()"]
    ForallNode --> LowerForall["lowerForall()"]
    WhereNode --> LowerWhere["lowerWhere()"]
    SequenceNode --> LowerSequence["lowerSequence()"]
    
    AccessNode --> LowerAccess["lowerAccess()"]
    LiteralNode --> LowerLiteral["lowerLiteral()"]
    BinaryOpNodes --> LowerBinaryOps["lowerAdd(), lowerMul(), etc."]
    UnaryOpNodes --> LowerUnaryOps["lowerNeg(), lowerSqrt(), etc."]
    
    LowerAssignment --> IR["IR"]
    LowerForall --> IR
    LowerWhere --> IR
    LowerSequence --> IR
    LowerAccess --> IR
    LowerLiteral --> IR
    LowerBinaryOps --> IR
    LowerUnaryOps --> IR
```

The visitor traverses the index notation tree and calls the appropriate lowering method for each node type, which then generates the corresponding IR.

Sources: [src/lower/lowerer_impl.cpp:25-79]()

## Merge Lattice: Optimizing Sparse Tensor Iteration

One of the key components in the lowering process is the `MergeLattice`, which optimizes the iteration over sparse tensors.

### What is a Merge Lattice?

A merge lattice is a data structure that represents different ways to iterate over sparse tensors. It optimizes sparse tensor operations by determining the optimal iteration strategy based on the tensor formats and the operations being performed.

```mermaid
flowchart TD
    ForallNode["Forall Node"] --> MergeLatticeBuilder["MergeLatticeBuilder"]
    MergeLatticeBuilder --> BuildLattice["Build Lattice"]
    
    BuildLattice --> IntersectNode["Intersect Node\n(e.g., Multiplication)"]
    BuildLattice --> UnionNode["Union Node\n(e.g., Addition)"]
    BuildLattice --> RegionNode["Region Node"]
    BuildLattice --> ComplementNode["Complement Node"]
    
    IntersectNode --> IntersectLattices["Intersect Lattices"]
    UnionNode --> UnionLattices["Union Lattices"]
    RegionNode --> BuildRegion["Build Region Lattice"]
    ComplementNode --> FlipPoints["Flip Points"]
    
    IntersectLattices --> MergeLattice["Merge Lattice"]
    UnionLattices --> MergeLattice
    BuildRegion --> MergeLattice
    FlipPoints --> MergeLattice
    
    MergeLattice --> LowerForall["Lower Forall"]
```

Sources: [src/lower/merge_lattice.cpp:20-244]()

### Creating Merge Lattices

The `MergeLattice::make` method is responsible for creating a merge lattice for a `Forall` node:

```cpp
MergeLattice MergeLattice::make(Forall forall, Iterators iterators, 
                                ProvenanceGraph provGraph, 
                                std::set<IndexVar> definedIndexVars) {
  MergeLatticeBuilder builder(forall.getIndexVar(), iterators, provGraph, 
                             definedIndexVars);
  return builder.build(forall.getStmt());
}
```

The `MergeLatticeBuilder` visits the index notation beneath the `Forall` node and builds up the merge lattice.

Sources: [src/lower/merge_lattice.cpp:538-616]()

### Operations on Merge Lattices

The merge lattice supports several operations to combine and modify lattices:

1. **Intersect Lattices**: Used for tensor multiplication and similar operations where only the common elements are processed.

```cpp
static MergeLattice intersectLattices(MergeLattice left, MergeLattice right)
```

2. **Union Lattices**: Used for tensor addition and similar operations where all elements from both tensors are processed.

```cpp
static MergeLattice unionLattices(MergeLattice left, MergeLattice right)
```

Sources: [src/lower/merge_lattice.cpp:538-616](), [src/lower/merge_lattice.cpp:622-694]()

## Handling Different Tensor Operations

The lowering process handles different tensor operations by generating the appropriate iteration code based on the operation type and tensor formats.

### Binary Operations

Binary operations like addition and multiplication are handled by different merge lattice operations:

```cpp
void visit(const AddNode* node) {
  lattice = build(new UnionNode(Region(node->a), Region(node->b)));
}

void visit(const MulNode* expr) {
  lattice = build(new IntersectNode(Region(expr->a), Region(expr->b)));
}
```

Addition uses a union of lattices because we need to iterate over all elements from both operands, while multiplication uses an intersection because we only need elements that are present in both operands.

Sources: [src/lower/merge_lattice.cpp:276-290]()

### Tensor Access

Accessing tensor elements involves building a merge point that represents how to iterate through the tensor:

```cpp
void visit(const AccessNode* access) {
  // ... (setup code)
  
  Iterator iterator = getIterator(access, i);
  vector<Iterator> pointIterators = {iterator};
  
  // ... (additional logic based on iterator capabilities)
  
  MergePoint point = (!iterator.hasCoordIter() && !iterator.hasPosIter())
                     ? MergePoint({iterators.modeIterator(i)}, {iterator}, {})
                     : MergePoint(pointIterators, {}, {});
  lattice = MergeLattice({point});
}
```

Sources: [src/lower/merge_lattice.cpp:186-264]()

## Transformations Before Lowering

Before lowering, index notation can be transformed to optimize the computation. These transformations modify the structure of the computation while preserving its semantics.

```mermaid
flowchart TD
    Original["Original IndexStmt"] --> Transformations["Transformations"]
    Transformations --> Transformed["Transformed IndexStmt"]
    Transformed --> Lowering["Lowering Process"]
    
    subgraph "Common Transformations"
        Reorder["Reorder\nChange loop ordering"]
        Split["Split\nDivide loop into nested loops"]
        Parallelize["Parallelize\nTag loop for parallel execution"]
        Precompute["Precompute\nCache intermediate results"]
        Fuse["Fuse\nCombine nested loops"]
    end
    
    Transformations --> Reorder
    Transformations --> Split
    Transformations --> Parallelize
    Transformations --> Precompute
    Transformations --> Fuse
```

Sources: [src/index_notation/transformations.cpp:23-290](), [test/tests-scheduling.cpp:16-123]()

### Common Transformations

1. **Reorder**: Changes the order of index variables to improve locality or enable other optimizations.

```cpp
IndexStmt Reorder::apply(IndexStmt stmt, string* reason) const {
  // ... (validation)
  return ForAllReplace(currentOrdering, getreplacepattern()).apply(stmt, reason);
}
```

2. **Split**: Divides an index variable into two nested variables, often to enable parallelization or blocking.

3. **Parallelize**: Tags an index variable for parallel execution on different hardware units.

```cpp
IndexStmt Parallelize::apply(IndexStmt stmt, string* reason) const {
  // ... (validation and setup)
  Forall parallelForall(foralli.getIndexVar(), 
                       newBody, 
                       geti_parallel_unit(), 
                       getOutputRaceStrategy());
  return parallelForall;
}
```

4. **Precompute**: Computes a subexpression once and stores it in a temporary to avoid redundant computation.

5. **Fuse**: Collapses two nested index variables into one, enabling different optimization opportunities.

Sources: [src/index_notation/transformations.cpp:59-127](), [src/index_notation/transformations.cpp:291-622]()

## Integration with Code Generation

The lowered IR is then passed to the code generation system, which converts it into executable code.

```cpp
Kernel compile(IndexStmt stmt) {
  // ... (validation)
  shared_ptr<ir::Module> module(new ir::Module);
  IndexStmt parallelStmt = parallelizeOuterLoop(stmt);
  module->addFunction(lower(parallelStmt, "compute",  false, true));
  module->addFunction(lower(stmt, "assemble", true, false));
  module->addFunction(lower(stmt, "evaluate", true, true));
  module->compile();

  void* evaluate = module->getFuncPtr("evaluate");
  void* assemble = module->getFuncPtr("assemble");
  void* compute  = module->getFuncPtr("compute");
  return Kernel(stmt, module, evaluate, assemble, compute);
}
```

The result of the lowering process is a set of IR functions for assembly, computation, and evaluation that can be compiled into executable code.

Sources: [src/index_notation/kernel.cpp:111-128]()

## Example: Lowering a Simple Tensor Expression

Let's walk through the lowering process for a simple tensor expression:

```
A(i,j) = B(i,k) * C(k,j)
```

1. The expression is validated using `isLowerable` to ensure it's in concrete index notation.
2. The lowerer creates a visitor to traverse the index notation tree.
3. For the assignment node, the lowerer generates code to store the result in tensor A.
4. For the multiplication, the lowerer builds a merge lattice using the intersection of B and C's lattices.
5. The forall nodes for i, j, and k generate the appropriate loop structures.
6. Access nodes for B and C generate code to read from these tensors.
7. The resulting IR represents the computation with the appropriate loops and tensor accesses.

Sources: [test/tests-lower.cpp:254-307](), [test/tests-scheduling.cpp:125-164]()

## Debugging Lowering Issues

Common issues in the lowering process include:

1. **Non-Lowerable Index Notation**: Ensure your index statement is in concrete index notation.
2. **Incompatible Transformations**: Some transformations may not be compatible with specific tensor formats or operations.
3. **Memory Management**: Ensure proper memory management for temporary tensors and workspaces.

TACO provides several tools to help debug lowering issues:

- `isLowerable` checks if an index statement can be lowered and provides a reason if not.
- The `toString` and `print` methods for index notation and IR help inspect the intermediate representations.
- Test cases in `tests-lower.cpp` and `tests-scheduling.cpp` provide examples of correct lowering.

Sources: [src/lower/lower.cpp:66-84](), [test/tests-lower.cpp:254-307]()

## Summary

The lowering process is a critical step in TACO's compilation pipeline, transforming high-level tensor expressions into efficient low-level code. It handles the complexities of sparse tensor formats, optimizes iteration strategies using merge lattices, and supports various transformations to improve performance. Understanding this process is essential for effective use of TACO and for developing custom tensor operations and optimizations.

Sources: [src/lower/lower.cpp:47-64](), [src/lower/lowerer_impl.cpp:25-79](), [src/lower/merge_lattice.cpp:20-42]()

---


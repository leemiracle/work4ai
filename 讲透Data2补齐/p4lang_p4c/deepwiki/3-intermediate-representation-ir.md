<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/p4c · page 3 Intermediate Representation (IR) · fetched 2026-11-22 -->

# Intermediate Representation (IR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/common/constantFolding.cpp](frontends/common/constantFolding.cpp)
- [frontends/common/constantFolding.h](frontends/common/constantFolding.h)
- [frontends/p4-14/header_type.cpp](frontends/p4-14/header_type.cpp)
- [frontends/p4/directCalls.cpp](frontends/p4/directCalls.cpp)
- [frontends/p4/hierarchicalNames.cpp](frontends/p4/hierarchicalNames.cpp)
- [frontends/p4/reassociation.h](frontends/p4/reassociation.h)
- [frontends/p4/toP4/toP4.cpp](frontends/p4/toP4/toP4.cpp)
- [frontends/p4/toP4/toP4.h](frontends/p4/toP4/toP4.h)
- [frontends/p4/typeChecking/typeChecker.cpp](frontends/p4/typeChecking/typeChecker.cpp)
- [frontends/p4/typeChecking/typeChecker.h](frontends/p4/typeChecking/typeChecker.h)
- [ir/base.cpp](ir/base.cpp)
- [ir/base.def](ir/base.def)
- [ir/dbprint-expression.cpp](ir/dbprint-expression.cpp)
- [ir/dbprint-p4.cpp](ir/dbprint-p4.cpp)
- [ir/dbprint-stmt.cpp](ir/dbprint-stmt.cpp)
- [ir/dbprint-type.cpp](ir/dbprint-type.cpp)
- [ir/dbprint.cpp](ir/dbprint.cpp)
- [ir/dbprint.h](ir/dbprint.h)
- [ir/expression.def](ir/expression.def)
- [ir/indexed_vector.h](ir/indexed_vector.h)
- [ir/ir-inline.h](ir/ir-inline.h)
- [ir/ir.def](ir/ir.def)
- [ir/ir.h](ir/ir.h)
- [ir/json_generator.h](ir/json_generator.h)
- [ir/json_loader.h](ir/json_loader.h)
- [ir/json_parser.h](ir/json_parser.h)
- [ir/namemap.h](ir/namemap.h)
- [ir/node.cpp](ir/node.cpp)
- [ir/node.h](ir/node.h)
- [ir/type.cpp](ir/type.cpp)
- [ir/type.def](ir/type.def)
- [ir/vector.h](ir/vector.h)
- [ir/visitor.cpp](ir/visitor.cpp)
- [ir/visitor.h](ir/visitor.h)
- [ir/write_context.cpp](ir/write_context.cpp)
- [midend/local_copyprop.cpp](midend/local_copyprop.cpp)
- [midend/local_copyprop.h](midend/local_copyprop.h)
- [test/gtest/indexed_vector.cpp](test/gtest/indexed_vector.cpp)
- [tools/ir-generator/ir-generator-lex.l](tools/ir-generator/ir-generator-lex.l)
- [tools/ir-generator/ir-generator.ypp](tools/ir-generator/ir-generator.ypp)
- [tools/ir-generator/irclass.cpp](tools/ir-generator/irclass.cpp)
- [tools/ir-generator/irclass.h](tools/ir-generator/irclass.h)
- [tools/ir-generator/methods.cpp](tools/ir-generator/methods.cpp)
- [tools/ir-generator/type.cpp](tools/ir-generator/type.cpp)
- [tools/ir-generator/type.h](tools/ir-generator/type.h)

</details>



The Intermediate Representation (IR) is the core data structure used throughout the P4C compiler to represent P4 programs. It provides a structured, tree-based representation of all P4 language constructs, from types and expressions to complete program declarations. The IR system supports traversal via the visitor pattern (see [Visitor Pattern](#3.2)), transformation through passes (see [Pass Manager](#3.3)), and serialization for persistence (see [JSON Serialization](#3.4)).

For information about how the IR is populated from source code, see [Parsing and Lexing](#4.1). For details on how the IR is traversed and transformed, see [Visitor Pattern](#3.2).

## IR Node Hierarchy

The IR is organized as a hierarchy of node classes, all inheriting from a common base. This hierarchy is defined declaratively in `.def` files and converted to C++ classes by the `ir-generator` tool. For details on this process, see [IR Structure](#3.1).

### Base Node Classes

```mermaid
graph TB
    INode["IR::INode<br/>(interface)"]
    Node["IR::Node<br/>(base class)"]
    Type["IR::Type<br/>(abstract)"]
    Expression["IR::Expression<br/>(abstract)"]
    Statement["IR::Statement<br/>(abstract)"]
    Declaration["IR::Declaration<br/>(abstract)"]
    Type_Declaration["IR::Type_Declaration<br/>(abstract)"]
    StatOrDecl["IR::StatOrDecl<br/>(abstract)"]
    
    INode --> Node
    Node --> Type
    Node --> Expression
    Node --> Statement
    Node --> StatOrDecl
    StatOrDecl --> Declaration
    Type --> Type_Declaration
    
    Node -.-> SourceInfo["Util::SourceInfo<br/>srcInfo field"]
    Node -.-> NodeID["long id<br/>(unique identifier)"]
```

Sources: [ir/base.def:1-205](), [ir/node.h:1-150]()

The base hierarchy consists of:
- `IR::INode` - The interface that all IR nodes implement, providing `getNode()`, `toJSON()`, `validate()`, and RTTI methods [ir/node.h:53-54]().
- `IR::Node` - The concrete base class containing `srcInfo` (source location) and `id` (unique identifier) [ir/node.h:81-82]().
- `IR::Type` - Abstract base for all type representations [ir/base.def:32-55]().
- `IR::Expression` - Abstract base for all expressions (with optional `type` field) [ir/base.def:174-183]().
- `IR::Statement` - Abstract base for all statements.
- `IR::Declaration` - Abstract base for declarations that introduce names (with `name` and `declid` fields) [ir/base.def:145-154]().
- `IR::Type_Declaration` - Abstract base for declarations that introduce types [ir/base.def:157-171]().
- `IR::StatOrDecl` - Abstract base for either a statement or a declaration [ir/base.def:142]().

### Key Structural Properties

```mermaid
graph LR
    Node["IR::Node"]
    
    Node --> SourceInfo["srcInfo<br/>Util::SourceInfo<br/>(not visited by default)"]
    Node --> ID["id<br/>long<br/>(unique per node)"]
    
    Expression["IR::Expression"] --> Type["type<br/>IR::Type*<br/>(result of type inference)"]
    
    Declaration["IR::Declaration"] --> Name["name<br/>IR::ID"]
    Declaration --> DeclID["declid<br/>long<br/>(distinguishes same-named decls)"]
```

Sources: [ir/base.def:94-174](), [ir/node.h:94-150]()

Important characteristics:
- The `srcInfo` field in `Node` is marked `optional` and tracks source file location [ir/node.h:81]().
- The `type` field in `Expression` is not visited by default - it holds type inference results [ir/base.def:177-180]().
- `Declaration` nodes use both `name` (the identifier) and `declid` (unique distinguisher) [ir/base.def:146-147]().
- All IR node pointers in field declarations are automatically converted to `const T*` unless marked `inline` [ir/ir.def:41-45]().

## Code Generation from .def Files

The IR system uses a code generation approach where IR node classes are declaratively defined in `.def` files and automatically converted to C++ code by the `ir-generator` tool. For a detailed explanation of the `.def` file system and the `ir-generator` toolchain, see [IR Structure](#3.1).

### IR Definition File Structure

```mermaid
graph TB
    DefFiles["IR Definition Files<br/>.def syntax"]
    
    DefFiles --> BaseDef["ir/base.def<br/>- INode, Node<br/>- Type, Expression<br/>- Statement, Declaration<br/>- Path, Annotation"]
    DefFiles --> TypeDef["ir/type.def<br/>- Type hierarchy<br/>- Type_Bits, Type_Boolean<br/>- Type_Struct, Type_Header<br/>- Parameters, TypeParameters"]
    DefFiles --> ExprDef["ir/expression.def<br/>- Literals, Operations<br/>- Constant, BoolLiteral<br/>- Binary/Unary ops<br/>- Member, ArrayIndex"]
    DefFiles --> IrDef["ir/ir.def<br/>- P4Program<br/>- P4Parser, P4Control<br/>- P4Action, P4Table<br/>- High-level constructs"]
    
    DefFiles --> Generator["ir-generator<br/>(parser + code gen)"]
    Generator --> ParseDef["Parse .def syntax<br/>tools/ir-generator/ir-generator.ypp"]
    ParseDef --> IrClass["Build IrClass objects<br/>tools/ir-generator/irclass.cpp"]
    IrClass --> GenCode["Generate C++ code<br/>methods.cpp, generate.cpp"]
    GenCode --> Output["ir/ir-generated.h<br/>ir/ir-generated.cpp"]
```

Sources: [ir/base.def:1-50](), [ir/type.def:1-100](), [ir/expression.def:1-50](), [ir/ir.def:1-100](), [tools/ir-generator/ir-generator.ypp:1-100](), [tools/ir-generator/irclass.cpp:1-50]()

### .def File Syntax

The `.def` files use a domain-specific language with the following constructs:

| Construct | Purpose | Example |
|-----------|---------|---------|
| `class ClassName` | Define concrete IR class | `class Constant : Literal { ... }` [ir/expression.def:268]() |
| `abstract ClassName` | Define abstract IR class | `abstract Operation : Expression { ... }` [ir/base.def:185]() |
| `interface IName` | Define interface | `interface IDeclaration { ... }` [ir/base.def:145]() |
| `FieldType fieldName` | Declare field | `Expression expr;` [ir/expression.def:14]() |
| `optional` | Mark field as optional | `optional inline Vector<Annotation> annotations;` [ir/ir.def:62]() |
| `inline` | Store by value, not pointer | `optional inline IndexedVector<StatOrDecl> components;` [ir/ir.def:63]() |
| `NullOK` | Allow null pointer | `NullOK Expression selectExpression;` [ir/ir.def:65]() |
| `#noconstructor` | Suppress auto constructor | `#noconstructor` [ir/expression.def:85]() |
| `method{ ... }` | Define custom method | `validate{ ... }` [ir/ir.def:81]() |
| `toString` | Define toString method | `toString { return "parser "_cs + externalName(); }` [ir/ir.def:128]() |
| `dbprint` | Define debug print | `dbprint { out << "ANYTYPE/" << declid; }` [ir/type.def:94]() |

Sources: [ir/base.def:1-205](), [tools/ir-generator/ir-generator.ypp:1-500]()

### Generated Code Components

For each IR class defined in `.def` files, `ir-generator` produces:

```mermaid
graph TB
    DefClass["IR Class Definition<br/>in .def file"]
    
    DefClass --> Constructor["Constructor(s)<br/>- All fields as arguments<br/>- Optional overloads<br/>- Copy constructor"]
    DefClass --> Equality["operator==<br/>- Compares all fields<br/>- Excludes srcInfo"]
    DefClass --> Equiv["equiv()<br/>- Semantic equivalence<br/>- Ignores declid"]
    DefClass --> Validate["validate()<br/>- Check invariants<br/>- Debug assertions"]
    DefClass --> ToString["toString()<br/>- String representation"]
    DefClass --> DbPrint["dbprint()<br/>- Debug output"]
    DefClass --> VisitChildren["visit_children()<br/>- Visitor dispatch<br/>- Apply visitor to fields"]
    DefClass --> ToJSON["toJSON()<br/>- JSON serialization"]
    DefClass --> ApplyVisitor["apply_visitor_preorder/postorder<br/>- Visitor integration"]
    
    Constructor --> GenH["ir-generated.h"]
    Equality --> GenCpp["ir-generated.cpp"]
    Equiv --> GenCpp
    Validate --> GenCpp
    ToString --> GenCpp
    DbPrint --> GenCpp
    VisitChildren --> GenCpp
    ToJSON --> GenCpp
    ApplyVisitor --> GenCpp
```

Sources: [tools/ir-generator/methods.cpp:39-520](), [tools/ir-generator/irclass.cpp:1-100]()

### Field Modifiers and Their Effects

```mermaid
graph LR
    Field["IR Field Declaration"]
    
    Field --> Optional["optional<br/>- Creates constructor overloads<br/>- Can be omitted"]
    Field --> NullOK["NullOK<br/>- Pointer can be nullptr<br/>- validate() allows null"]
    Field --> Inline["inline<br/>- Stored by value<br/>- Not converted to pointer"]
    Field --> Default["= value<br/>- Default initializer<br/>- Used if not provided"]
    
    Optional --> Example1["optional Expression init = nullptr"]
    NullOK --> Example2["NullOK Expression condition"]
    Inline --> Example3["inline Vector<Annotation> annotations"]
    Default --> Example4["optional bool absolute = false"]
```

Sources: [ir/base.def:40-60](), [ir/ir.def:62-65]()

## Type System Representation

The IR represents P4's rich type system through a hierarchy of `IR::Type` subclasses.

### Core Type Classes

```mermaid
graph TB
    Type["IR::Type<br/>(abstract base)"]
    
    Type --> TypeBase["IR::Type_Base<br/>Primitive types"]
    Type --> TypeDecl["IR::Type_Declaration<br/>User-defined types"]
    Type --> TypeSpecial["Special types"]
    
    TypeBase --> TypeBits["IR::Type_Bits<br/>bit&lt;W&gt;, int&lt;W&gt;"]
    TypeBase --> TypeBoolean["IR::Type_Boolean<br/>bool"]
    TypeBase --> TypeVarbits["IR::Type_Varbits<br/>varbit&lt;W&gt;"]
    TypeBase --> TypeVoid["IR::Type_Void<br/>void"]
    TypeBase --> TypeString["IR::Type_String<br/>string"]
    
    TypeDecl --> TypeStruct["IR::Type_Struct<br/>struct { ... }"]
    TypeDecl --> TypeHeader["IR::Type_Header<br/>header { ... }"]
    TypeDecl --> TypeHeaderUnion["IR::Type_HeaderUnion<br/>header_union { ... }"]
    TypeDecl --> TypeEnum["IR::Type_Enum<br/>enum { ... }"]
    TypeDecl --> TypeExtern["IR::Type_Extern<br/>extern { ... }"]
    
    TypeSpecial --> TypeInfInt["IR::Type_InfInt<br/>Infinite precision int"]
    TypeSpecial --> TypeUnknown["IR::Type_Unknown<br/>Unknown/unresolved"]
    TypeSpecial --> TypeVar["IR::Type_Var<br/>Type variable"]
    TypeSpecial --> TypeAny["IR::Type_Any<br/>Any type (unification)"]
```

Sources: [ir/base.def:28-46](), [ir/type.def:1-700]()

### Structured Type Components

```mermaid
graph TB
    StructLike["IR::Type_StructLike<br/>(abstract base)"]
    
    StructLike --> Fields["fields<br/>IndexedVector&lt;StructField&gt;<br/>Field declarations"]
    StructLike --> TypeParams["typeParameters<br/>TypeParameters*<br/>Generic type parameters"]
    StructLike --> Annotations["annotations<br/>Vector&lt;Annotation&gt;<br/>Metadata annotations"]
    
    StructField["IR::StructField"]
    StructField --> FieldName["name: IR::ID"]
    StructField --> FieldType["type: IR::Type*"]
    StructField --> FieldAnnot["annotations: Vector&lt;Annotation&gt;"]
    
    Fields --> StructField
    
    TypeParams --> TypeVar["IR::Type_Var<br/>Named type parameter"]
    
    StructLike --> Struct["IR::Type_Struct<br/>struct S { bit&lt;32&gt; x; }"]
    StructLike --> Header["IR::Type_Header<br/>header H { bit&lt;32&gt; x; }"]
    StructLike --> HeaderUnion["IR::Type_HeaderUnion<br/>header_union U { H h; }"]
```

Sources: [ir/type.def:389-446]()

### Type Methods and Properties

Key methods on `IR::Type` classes:

| Method | Purpose | Example Usage |
|--------|---------|---------------|
| `width_bits()` | Return width in bits | `Type_Bits(32)->width_bits() == 32` [ir/type.def:201]() |
| `getP4Type()` | Get corresponding P4 type | Returns `Type_Name` for user types [ir/base.def:54]() |
| `getField(name)` | Get field by name (structs) | `typeStruct->getField("x")` [ir/type.def:409]() |
| `getFieldBitOffset(name)` | Offset of field in bits | `typeHeader->getFieldBitOffset("field")` [frontends/p4-14/header_type.cpp:100-100]() |
| `equiv()` | Semantic equivalence | Ignores `declid`, checks structure [tools/ir-generator/methods.cpp:67-145]() |

Sources: [ir/base.def:28-46](), [ir/type.def:396-445]()

### Parameter and Type Parameter Representation

```mermaid
graph LR
    Parameter["IR::Parameter<br/>Function/method parameter"]
    Parameter --> ParamName["name: IR::ID"]
    Parameter --> ParamType["type: IR::Type*"]
    Parameter --> ParamDir["direction: Direction<br/>(In, Out, InOut, None)"]
    Parameter --> ParamDefault["defaultValue: Expression*<br/>(optional)"]
    
    ParameterList["IR::ParameterList<br/>parameters:<br/>IndexedVector&lt;Parameter&gt;"]
    
    TypeParameters["IR::TypeParameters<br/>parameters:<br/>IndexedVector&lt;Type_Var&gt;"]
    TypeParameters --> TypeVar["IR::Type_Var<br/>Type parameter<br/>(e.g., &lt;T&gt;)"]
```

Sources: [ir/type.def:222-267](), [ir/type.def:365-387]()

## Expression Representation

Expressions in the IR represent all P4 value-producing constructs.

### Expression Hierarchy

```mermaid
graph TB
    Expression["IR::Expression<br/>(abstract base)<br/>type: IR::Type*"]
    
    Expression --> Literal["IR::Literal<br/>(abstract)"]
    Expression --> Operation["IR::Operation<br/>(abstract)"]
    Expression --> PathExpr["IR::PathExpression<br/>Identifier reference"]
    Expression --> Member["IR::Member<br/>expr.member"]
    Expression --> ArrayIndex["IR::ArrayIndex<br/>expr[index]"]
    Expression --> MethodCall["IR::MethodCallExpression<br/>method(args)"]
    Expression --> ConstructorCall["IR::ConstructorCallExpression<br/>Type(args)"]
    Expression --> Cast["IR::Cast<br/>(Type)expr"]
    Expression --> Mux["IR::Mux<br/>cond ? true : false"]
    Expression --> SelectExpr["IR::SelectExpression<br/>select(...) { ... }"]
    Expression --> StructExpr["IR::StructExpression<br/>{ field1=val1, ... }"]
    Expression --> ListExpr["IR::ListExpression<br/>{ val1, val2, ... }"]
    
    Literal --> Constant["IR::Constant<br/>Integer literal"]
    Literal --> BoolLiteral["IR::BoolLiteral<br/>true/false"]
    Literal --> StringLiteral["IR::StringLiteral<br/>String literal"]
    
    Operation --> UnaryOp["IR::Operation_Unary<br/>-expr, ~expr, !expr"]
    Operation --> BinaryOp["IR::Operation_Binary<br/>left + right"]
    Operation --> TernaryOp["IR::Operation_Ternary<br/>e0 ? e1 : e2"]
```

Sources: [ir/base.def:164-174](), [ir/expression.def:1-600]()

### Operation Types

```mermaid
graph TB
    Operation["IR::Operation"]
    
    Operation --> Unary["Unary Operations<br/>expr: Expression"]
    Operation --> Binary["Binary Operations<br/>left, right: Expression"]
    Operation --> Relation["Relation Operations<br/>(return bool)"]
    
    Unary --> Neg["IR::Neg (-expr)"]
    Unary --> Cmpl["IR::Cmpl (~expr)"]
    Unary --> LNot["IR::LNot (!expr)"]
    Unary --> UPlus["IR::UPlus (+expr)"]
    
    Binary --> Arithmetic["Arithmetic<br/>Add, Sub, Mul, Div, Mod<br/>AddSat, SubSat"]
    Binary --> Bitwise["Bitwise<br/>BAnd, BOr, BXor<br/>Shl, Shr"]
    Binary --> Logical["Logical<br/>LAnd, LOr"]
    
    Relation --> Comparison["Comparison<br/>Equ, Neq<br/>Lss, Leq, Grt, Geq"]
```

Sources: [ir/expression.def:9-250]()

### Specialized Expression Forms

```mermaid
graph LR
    SpecializedExpr["Specialized Expression Forms"]
    
    SpecializedExpr --> Member["IR::Member<br/>expr.member<br/>- expr: Expression<br/>- member: IR::ID"]
    
    SpecializedExpr --> ArrayIndex["IR::ArrayIndex<br/>expr[index]<br/>- left: Expression<br/>- right: Expression"]
    
    SpecializedExpr --> Slice["IR::Slice<br/>expr[msb:lsb]<br/>- e0: Expression (base)<br/>- e1: Expression (msb)<br/>- e2: Expression (lsb)"]
    
    SpecializedExpr --> MethodCall["IR::MethodCallExpression<br/>method(args)<br/>- method: Expression<br/>- typeArguments: Vector&lt;Type&gt;<br/>- arguments: Vector&lt;Argument&gt;"]
    
    SpecializedExpr --> Cast["IR::Cast<br/>(destType)expr<br/>- destType: Type<br/>- expr: Expression"]
```

Sources: [ir/expression.def:350-550]()

### Constant Representation

```mermaid
graph TB
    Constant["IR::Constant<br/>Integer literal with arbitrary precision"]
    
    Constant --> Value["value: big_int<br/>Arbitrary precision value"]
    Constant --> Base["base: unsigned<br/>10, 16, 8, or 2"]
    Constant --> Type["type: IR::Type*<br/>Type_Bits or Type_InfInt"]
    
    Constant --> Methods["Key Methods"]
    Methods --> FitsInt["fitsInt() / fitsLong()<br/>Check if fits in native type"]
    Methods --> AsInt["asInt() / asLong()<br/>Convert to native type"]
    Methods --> AsUnsigned["asUnsigned()<br/>Get as unsigned value"]
    
    Constant --> Creation["Creation Methods"]
    Creation --> GetMask["GetMask(width)<br/>Create mask constant"]
    Creation --> Get["get(type, value)<br/>Interned constant"]
```

Sources: [ir/expression.def:268-350]()

## Statement Representation

Statements represent P4 imperative constructs that do not produce values.

### Statement Hierarchy

```mermaid
graph TB
    Statement["IR::Statement<br/>(abstract base)"]
    
    Statement --> EmptyStmt["IR::EmptyStatement<br/>; (no-op)"]
    Statement --> BlockStmt["IR::BlockStatement<br/>{ ... }<br/>components: IndexedVector&lt;StatOrDecl&gt;"]
    Statement --> ReturnStmt["IR::ReturnStatement<br/>return expr;"]
    Statement --> ExitStmt["IR::ExitStatement<br/>exit;"]
    Statement --> IfStmt["IR::IfStatement<br/>if (cond) then else"]
    Statement --> SwitchStmt["IR::SwitchStatement<br/>switch (expr) { cases }"]
    Statement --> Assignment["IR::AssignmentStatement<br/>left = right;"]
    Statement --> MethodCallStmt["IR::MethodCallStatement<br/>method(args);"]
    Statement --> ForLoop["IR::ForStatement<br/>for (...) ..."]
    Statement --> ForInLoop["IR::ForInStatement<br/>for (x in set) ..."]
    Statement --> BreakStmt["IR::BreakStatement<br/>break;"]
    Statement --> ContinueStmt["IR::ContinueStatement<br/>continue;"]
```

Sources: [ir/ir.def:1-100]()

### Control Flow Statements

```mermaid
graph LR
    IfStatement["IR::IfStatement"]
    IfStatement --> Condition["condition: Expression<br/>Boolean expression"]
    IfStatement --> ThenBranch["ifTrue: Statement<br/>Then block"]
    IfStatement --> ElseBranch["ifFalse: Statement*<br/>Else block (optional)"]
    
    SwitchStatement["IR::SwitchStatement"]
    SwitchStatement --> SwitchExpr["expression: Expression<br/>Value to switch on"]
    SwitchStatement --> Cases["cases: Vector&lt;SwitchCase&gt;<br/>Case branches"]
    
    SwitchCase["IR::SwitchCase"]
    SwitchCase --> Label["label: Expression<br/>Case label (or default)"]
    SwitchCase --> CaseStmt["statement: Statement<br/>Case body"]
```

Sources: [ir/ir.def:1-200]()

### Assignment Forms

```mermaid
graph TB
    AssignmentBase["Assignment Statements"]
    
    AssignmentBase --> SimpleAssign["IR::AssignmentStatement<br/>left = right;<br/>- left: Expression (lvalue)<br/>- right: Expression"]
    
    AssignmentBase --> OpAssign["Compound Assignments<br/>(abstract base)"]
    OpAssign --> AddAssign["IR::AddAssign<br/>left += right;"]
    OpAssign --> SubAssign["IR::SubAssign<br/>left -= right;"]
    OpAssign --> MulAssign["IR::MulAssign<br/>left *= right;"]
    OpAssign --> DivAssign["IR::DivAssign<br/>left /= right;"]
    OpAssign --> ModAssign["IR::ModAssign<br/>left %= right;"]
    OpAssign --> AndAssign["IR::BAndAssign<br/>left &= right;"]
    OpAssign --> OrAssign["IR::BOrAssign<br/>left |= right;"]
    OpAssign --> XorAssign["IR::BXorAssign<br/>left ^= right;"]
```

Sources: [ir/expression.def:76-230]()

## Declaration Representation

Declarations introduce named entities in P4 programs.

### P4 Program Structure

```mermaid
graph TB
    P4Program["IR::P4Program<br/>Top-level program"]
    P4Program --> Objects["objects: Vector&lt;Node&gt;<br/>Top-level declarations"]
    
    Objects --> ConstDecl["IR::Declaration_Constant<br/>const Type name = init;"]
    Objects --> VarDecl["IR::Declaration_Variable<br/>Type name = init;"]
    Objects --> InstanceDecl["IR::Declaration_Instance<br/>Type(args) name;"]
    Objects --> TypeDecl["Type Declarations"]
    Objects --> Parser["IR::P4Parser<br/>parser { ... }"]
    Objects --> Control["IR::P4Control<br/>control { ... }"]
    Objects --> Action["IR::P4Action<br/>action { ... }"]
    Objects --> Function["IR::Function<br/>Type name(...) { ... }"]
    Objects --> Extern["IR::Type_Extern<br/>extern { ... }"]
    Objects --> Package["IR::Type_Package<br/>package { ... }"]
    Objects --> Error["IR::Type_Error<br/>error { ... }"]
    Objects --> MatchKind["IR::Declaration_MatchKind<br/>match_kind { ... }"]
```

Sources: [ir/ir.def:437-500](), [ir/base.def:132-162]()

### Parser and Control Representation

```mermaid
graph TB
    P4Parser["IR::P4Parser<br/>Parser declaration"]
    P4Parser --> ParserType["type: IR::Type_Parser<br/>Type signature"]
    P4Parser --> ParserParams["constructorParams: ParameterList<br/>Constructor parameters"]
    P4Parser --> ParserLocals["parserLocals: IndexedVector&lt;Declaration&gt;<br/>Local declarations"]
    P4Parser --> States["states: IndexedVector&lt;ParserState&gt;<br/>Parser states"]
    
    ParserState["IR::ParserState<br/>Individual state"]
    ParserState --> StateName["name: IR::ID<br/>State name"]
    ParserState --> Components["components: IndexedVector&lt;StatOrDecl&gt;<br/>Statements and locals"]
    ParserState --> SelectExpr["selectExpression: Expression<br/>Transition expression"]
    
    P4Control["IR::P4Control<br/>Control declaration"]
    P4Control --> ControlType["type: IR::Type_Control<br/>Type signature"]
    P4Control --> ControlParams["constructorParams: ParameterList"]
    P4Control --> ControlLocals["controlLocals: IndexedVector&lt;Declaration&gt;"]
    P4Control --> Body["body: BlockStatement<br/>Apply body"]
```

Sources: [ir/ir.def:57-156]()

### Action and Table Representation

```mermaid
graph TB
    P4Action["IR::P4Action<br/>Action definition"]
    P4Action --> ActionAnnot["annotations: Vector&lt;Annotation&gt;"]
    P4Action --> ActionParams["parameters: ParameterList<br/>Action parameters"]
    P4Action --> ActionBody["body: BlockStatement<br/>Action implementation"]
    
    P4Table["IR::P4Table<br/>Table definition"]
    P4Table --> TableAnnot["annotations: Vector&lt;Annotation&gt;"]
    P4Table --> Properties["properties: TableProperties<br/>Table properties"]
    
    TableProperties["IR::TableProperties"]
    Properties --> ActionsProperty["actions: ActionList<br/>List of actions"]
    Properties --> KeyProperty["key: Key<br/>Match key"]
    Properties --> DefaultAction["default_action: Expression"]
    Properties --> SizeProperty["size: Constant"]
    Properties --> EntriesProperty["entries: EntriesList"]
    
    Key["IR::Key"]
    Key --> KeyElements["keyElements: Vector&lt;KeyElement&gt;"]
    
    KeyElement["IR::KeyElement"]
    KeyElement --> KeyExpr["expression: Expression<br/>Key field"]
    KeyElement --> MatchType["matchType: PathExpression<br/>Match kind (exact, lpm, etc.)"]
```

Sources: [ir/ir.def:159-384]()

## Container Types

The IR uses specialized container classes for holding collections of IR nodes.

### Vector and IndexedVector

```mermaid
graph TB
    VectorBase["IR::VectorBase<br/>Base for IR vectors<br/>(inherits from IR::Node)"]
    
    VectorBase --> Vector["IR::Vector&lt;T&gt;<br/>Ordered collection<br/>Allows duplicates"]
    VectorBase --> IndexedVector["IR::IndexedVector&lt;T&gt;<br/>Ordered + indexed by name<br/>T must be IDeclaration"]
    
    Vector --> VectorOps["Operations:<br/>- push_back(elem)<br/>- at(index)<br/>- size()<br/>- begin()/end()<br/>- parallel_visit_children()"]
    
    IndexedVector --> IndexOps["Additional:<br/>- getDeclaration(name)<br/>- getDeclarations()<br/>- Name → Declaration map<br/>- Validates no duplicates"]
    
    Vector --> Usage1["Used for:<br/>- Annotations<br/>- Arguments<br/>- Expressions<br/>- Statements"]
    
    IndexedVector --> Usage2["Used for:<br/>- Parameters<br/>- StructFields<br/>- Parser states<br/>- Control locals"]
```

Sources: [ir/vector.h:1-300](), [ir/indexed_vector.h:1-200]()

### Common Usage Patterns

| Container | Element Type | Use Case | Example |
|-----------|--------------|----------|---------|
| `Vector<Annotation>` | `IR::Annotation` | Metadata annotations | `@name("table") @priority(10)` [ir/ir.def:62]() |
| `Vector<Argument>` | `IR::Argument` | Method call arguments | `action(1, 2, 3)` [ir/ir.def:400]() |
| `Vector<Expression>` | `IR::Expression` | Expression lists | `{ expr1, expr2 }` [ir/expression.def:560]() |
| `IndexedVector<Parameter>` | `IR::Parameter` | Parameter lists | `(in bit<32> x, out bit<8> y)` [ir/type.def:266]() |
| `IndexedVector<StructField>` | `IR::StructField` | Struct/header fields | `header H { bit<32> f; }` [ir/type.def:445]() |
| `IndexedVector<ParserState>` | `IR::ParserState` | Parser states | `state start { ... }` [ir/ir.def:94]() |
| `IndexedVector<Declaration>` | `IR::Declaration` | Declarations | Control locals, parser locals [ir/ir.def:93]() |

Sources: [ir/vector.h:30-150](), [ir/indexed_vector.h:35-100]()

## IR Construction and Modification

The IR is designed to be immutable after construction, supporting safe concurrent access and DAG sharing.

### Construction Patterns

```mermaid
graph LR
    Construction["IR Node Construction"]
    
    Construction --> DirectNew["Direct Construction<br/>auto* node = new IR::Constant(42);<br/>- All fields via constructor<br/>- Optional fields can be omitted"]
    
    Construction --> WithSrcInfo["With Source Info<br/>auto* node = new IR::Constant(srcInfo, type, 42);<br/>- First arg is Util::SourceInfo<br/>- Tracks source location"]
    
    Construction --> Clone["Clone with Changes<br/>auto* newNode = oldNode->clone();<br/>- Creates identical copy<br/>- Can modify fields after"]
    
    Construction --> Factory["Factory Methods<br/>IR::Type_Bits::get(32)<br/>IR::Type_Boolean::get()<br/>- Interned singletons<br/>- Memory efficient"]
```

Sources: [ir/base.def:1-205](), [ir/type.def:1-200](), [frontends/p4/typeChecking/typeChecker.cpp:232-480]()

### Immutability and Cloning

The IR follows an immutability pattern to ensure safe sharing and transformation:

```mermaid
graph TB
    Original["Original IR Node<br/>(shared, immutable)"]
    
    Original --> Read["Inspectors read<br/>without modification<br/>- Inspector visitors<br/>- Type checking<br/>- Analysis passes"]
    
    Original --> Transform["Transforms create<br/>modified copies<br/>- Modifier visitors<br/>- Transform visitors<br/>- Clone + modify"]
    
    Transform --> Clone1["clone()<br/>Shallow copy<br/>- Same children<br/>- New id"]
    
    Transform --> Clone2["Modify fields<br/>Replace child nodes"]
    
    Clone2 --> NewNode["New IR Node<br/>(with changes)"]
    
    NewNode --> Return["Return from visitor<br/>Replaces in parent"]
```

Sources: [ir/node.h:94-150](), [ir/visitor.h:75-400]()

### Field Access and Modification

| Access Pattern | Description | Use Case |
|----------------|-------------|----------|
| Direct field access | `node->field` | Read field values |
| Constructor initialization | `new IR::Node(field1, field2)` | Create with all fields |
| Clone + modify | `auto* n = node->clone(); n->field = newVal;` | Modify immutable node |
| Visitor transformation | `return new IR::Node(...)` in `postorder()` | Transform during traversal |

Sources: [ir/node.h:1-150](), [ir/visitor.cpp:1-400]()

## IR Validation

Each IR node can implement a `validate()` method to check invariants.

### Validation Mechanism

```mermaid
graph LR
    Validation["IR Validation"]
    
    Validation --> DefValidate["validate{ } in .def<br/>Define invariants<br/>BUG_CHECK() for violations"]
    
    Validation --> Generated["Generated validate()<br/>- Check null pointers<br/>- Check required fields<br/>- Call custom validation"]
    
    Validation --> Called["Called by:<br/>- Constructor (debug mode)<br/>- After transformations<br/>- Explicit validation passes"]
    
    DefValidate --> Example["Example:<br/>validate{<br/>  BUG_CHECK(left != nullptr);<br/>  BUG_CHECK(size > 0);<br/>}"]
```

Sources: [ir/base.def:77-196](), [ir/ir.def:81-86]()

### Common Validation Patterns

| Pattern | Purpose | Example |
|---------|---------|---------|
| `check_null()` | Ensure non-null | `fields.check_null()` for collections [ir/ir.def:122]() |
| `BUG_CHECK()` | Assert invariant | `BUG_CHECK(expr != nullptr, "...")` [ir/ir.def:82]() |
| Type checks | Validate node types | `BUG_CHECK(expr->is<IR::Constant>())` [frontends/common/constantFolding.cpp:113]() |
| Structure checks | Verify relationships | Check parent-child consistency [ir/ir.def:120]() |

Sources: [ir/ir.def:57-500](), [ir/type.def:183-444]()

## Complete Example: IR for Simple P4 Construct

Consider this P4 code:
```p4
header ethernet_t {
    bit<48> dstAddr;
    bit<48> srcAddr;
    bit<16> etherType;
}
```

The corresponding IR structure:

```mermaid
graph TB
    TypeHeader["IR::Type_Header<br/>name='ethernet_t'"]
    
    TypeHeader --> Annotations["annotations: Vector&lt;Annotation&gt;<br/>(empty)"]
    TypeHeader --> TypeParams["typeParameters: TypeParameters<br/>(empty)"]
    TypeHeader --> Fields["fields: IndexedVector&lt;StructField&gt;<br/>(3 fields)"]
    
    Fields --> Field1["StructField 'dstAddr'<br/>type: Type_Bits(48, false)"]
    Fields --> Field2["StructField 'srcAddr'<br/>type: Type_Bits(48, false)"]
    Fields --> Field3["StructField 'etherType'<br/>type: Type_Bits(16, false)"]
    
    Field1 --> Type1["IR::Type_Bits<br/>size=48<br/>isSigned=false"]
    Field2 --> Type2["IR::Type_Bits<br/>size=48<br/>isSigned=false"]
    Field3 --> Type3["IR::Type_Bits<br/>size=16<br/>isSigned=false"]
```

Sources: [ir/type.def:447-463](), [ir/type.def:173-197](), [ir/type.def:389-446]()

---

The IR system provides a comprehensive, type-safe representation of P4 programs that enables powerful analysis and transformation through the visitor pattern. Its declarative definition approach ensures consistency and reduces boilerplate code, while the generated methods provide rich functionality for traversal, comparison, and serialization.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo geldata/gel · page 3 Schema System · fetched 2026-11-19 -->

# Schema System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/edgeql/ast.py](edb/edgeql/ast.py)
- [edb/edgeql/codegen.py](edb/edgeql/codegen.py)
- [edb/edgeql/declarative.py](edb/edgeql/declarative.py)
- [edb/edgeql/parser/grammar/commondl.py](edb/edgeql/parser/grammar/commondl.py)
- [edb/edgeql/parser/grammar/ddl.py](edb/edgeql/parser/grammar/ddl.py)
- [edb/edgeql/parser/grammar/expressions.py](edb/edgeql/parser/grammar/expressions.py)
- [edb/edgeql/parser/grammar/sdl.py](edb/edgeql/parser/grammar/sdl.py)
- [edb/edgeql/qltypes.py](edb/edgeql/qltypes.py)
- [edb/edgeql/tracer.py](edb/edgeql/tracer.py)
- [edb/pgsql/delta.py](edb/pgsql/delta.py)
- [edb/schema/constraints.py](edb/schema/constraints.py)
- [edb/schema/ddl.py](edb/schema/ddl.py)
- [edb/schema/delta.py](edb/schema/delta.py)
- [edb/schema/expraliases.py](edb/schema/expraliases.py)
- [edb/schema/functions.py](edb/schema/functions.py)
- [edb/schema/indexes.py](edb/schema/indexes.py)
- [edb/schema/inheriting.py](edb/schema/inheriting.py)
- [edb/schema/links.py](edb/schema/links.py)
- [edb/schema/objects.py](edb/schema/objects.py)
- [edb/schema/objtypes.py](edb/schema/objtypes.py)
- [edb/schema/ordering.py](edb/schema/ordering.py)
- [edb/schema/pointers.py](edb/schema/pointers.py)
- [edb/schema/referencing.py](edb/schema/referencing.py)
- [edb/schema/scalars.py](edb/schema/scalars.py)
- [edb/schema/schema.py](edb/schema/schema.py)
- [edb/schema/types.py](edb/schema/types.py)
- [edb/schema/utils.py](edb/schema/utils.py)
- [edb/testbase/lang.py](edb/testbase/lang.py)
- [tests/test_edgeql_data_migration.py](tests/test_edgeql_data_migration.py)
- [tests/test_edgeql_ddl.py](tests/test_edgeql_ddl.py)
- [tests/test_schema.py](tests/test_schema.py)
- [tests/test_schema_syntax.py](tests/test_schema_syntax.py)

</details>



The Schema System in EdgeDB is responsible for defining, managing, and evolving the database schema. It provides a comprehensive object-oriented model representing all schema elements, a delta system for tracking changes, and mechanisms for inheritance and type checking. This page covers the core architecture and components of the schema system.

For information about the Delta and Migration System specifically, see [Delta and Migration System](#3.2).

## Core Architecture

The Schema System's architecture is built around a rich object model with inheritance, field-based properties, and a comprehensive type system. The system is designed to support complex schema relationships while maintaining type safety and consistency.

```mermaid
graph TD
    subgraph "Schema Object Model"
        Object["Object (Base Class)"]
        SubObject["SubclassableObject"]
        InhObject["InheritingObject"]
        
        Object --> SubObject
        SubObject --> InhObject
        
        InhObject --> Type["Type"]
        Type --> ObjectType["ObjectType"]
        Type --> ScalarType["ScalarType"]
        
        InhObject --> Pointer["Pointer"]
        Pointer --> Link["Link"]
        Pointer --> Property["Property"]
        
        InhObject --> Constraint["Constraint"]
        InhObject --> Index["Index"]
        InhObject --> Function["Function"]
    end
    
    subgraph "Field System"
        Field["Field<T>"]
        SchemaField["SchemaField"]
        Field --> SchemaField
    end
    
    subgraph "Schema Management"
        Schema["Schema"]
        Schema --> |"stores"| Object
        Delta["Delta System"]
        Delta --> |"modifies"| Schema
    end
```

Sources:
- [edb/schema/objects.py:111-440](edb/schema/objects.py:111-440)
- [edb/schema/pointers.py:421-600](edb/schema/pointers.py:421-600)
- [edb/schema/types.py:84-320](edb/schema/types.py:84-320)

## Schema Objects

At the core of the Schema System is a hierarchical object model. All schema elements extend from the base `Object` class and gain additional capabilities through inheritance. The system uses a field-based approach to define object properties with rich metadata.

### Object Hierarchy

```mermaid
classDiagram
    Object <|-- QualifiedObject
    Object <|-- GlobalObject
    QualifiedObject <|-- InheritingObject
    InheritingObject <|-- Type
    Type <|-- ObjectType
    Type <|-- ScalarType
    InheritingObject <|-- Pointer
    Pointer <|-- Link
    Pointer <|-- Property
    InheritingObject <|-- Constraint
    InheritingObject <|-- Index
    InheritingObject <|-- Function
    
    class Object {
        +name: str
        +id: UUID
        +get_name()
        +get_id()
    }
    
    class QualifiedObject {
        +module_name: str
    }
    
    class InheritingObject {
        +bases: Set[Object]
        +ancestors: Set[Object]
        +get_bases()
        +get_ancestors()
    }
    
    class Type {
        +is_scalar()
        +is_object()
    }
    
    class ObjectType {
        +links: Set[Link]
        +properties: Set[Property]
        +constraints: Set[Constraint]
        +indexes: Set[Index]
    }
    
    class Pointer {
        +source: Type
        +target: Type
        +cardinality: Cardinality
        +required: bool
    }
```

Sources:
- [edb/schema/objects.py:111-140](edb/schema/objects.py:111-140)
- [edb/schema/types.py:84-320](edb/schema/types.py:84-320)
- [edb/schema/pointers.py:421-600](edb/schema/pointers.py:421-600)

### Fields System

Every schema object property is defined using the Field system, which provides:

- Type checking and validation
- Default values
- Inheritance semantics
- Comparison coefficients for object similarity
- Metadata for reflection

```mermaid
graph TD
    subgraph "Field Definition"
        Field["Field<T>"] --> SchemaField["SchemaField"]
    end
    
    subgraph "Field Attributes"
        SchemaField --> |"has"| Type["type: Type[T]"]
        SchemaField --> |"has"| Inheritable["inheritable: bool"]
        SchemaField --> |"has"| Default["default: Any"]
        SchemaField --> |"has"| CompCoef["compcoef: float"]
        SchemaField --> |"has"| MergeFn["merge_fn: Callable"]
    end
    
    subgraph "Field Usage"
        Object["Object"] --> |"contains"| SchemaField
        SchemaField --> |"stored in"| Schema["Schema"]
    end
```

Sources:
- [edb/schema/objects.py:268-402](edb/schema/objects.py:268-402)

## Type System

EdgeDB's type system is a fundamental component of the Schema System. It supports inheritance, polymorphism, and a variety of type kinds.

### Type Hierarchy

Types in EdgeDB are organized in a hierarchical structure:

| Type Category | Description | Examples |
|---------------|-------------|----------|
| Scalar Types | Primitive data types | `str`, `int64`, `float64`, `decimal`, `uuid`, `json` |
| Object Types | User-defined complex types | Custom entity types with properties and links |
| Collection Types | Container types | `array<T>`, `tuple<T1, T2>` |
| Range Types | Represent ranges | `range<T>` |

```mermaid
graph TD
    subgraph "Type System"
        Type["Type"] --> ScalarType["ScalarType"]
        Type --> ObjectType["ObjectType"]
        Type --> CollectionType["Collection"]
        
        CollectionType --> ArrayType["Array"]
        CollectionType --> TupleType["Tuple"]
        CollectionType --> RangeType["Range"]
        
        ScalarType --> PrimitiveTypes["Primitive Types (str, int64, etc.)"]
        ScalarType --> EnumType["Enum"]
    end
    
    subgraph "Type Features"
        Type --> |"supports"| Inheritance["Inheritance"]
        Type --> |"may have"| ExprAlias["Expression Alias"]
        ObjectType --> |"contains"| Pointers["Pointers (Links/Properties)"]
    end
```

Sources:
- [edb/schema/types.py:84-550](edb/schema/types.py:84-550)
- [edb/schema/scalars.py:1-100](edb/schema/scalars.py:1-100)

## Pointers

Pointers represent connections or attributes in EdgeDB's schema. They come in two primary forms:

1. **Links**: Connect object types to other object types
2. **Properties**: Connect object types to scalar types

```mermaid
graph TD
    subgraph "Pointer System"
        Pointer["Pointer"] --> Link["Link"]
        Pointer --> Property["Property"]
        
        Pointer --> |"has"| Source["source: Type"]
        Pointer --> |"has"| Target["target: Type"]
        Pointer --> |"has"| Cardinality["cardinality: One|Many"]
        Pointer --> |"has"| Required["required: bool"]
        Pointer --> |"may have"| Default["default: Expression"]
        Pointer --> |"may have"| Readonly["readonly: bool"]
    end
    
    subgraph "Link Features"
        Link --> |"may have"| OnTargetDelete["on_target_delete: Action"]
        Link --> |"may have"| LinkProperties["link_properties: Set[Property]"]
    end
```

Sources:
- [edb/schema/pointers.py:421-550](edb/schema/pointers.py:421-550)
- [edb/schema/links.py:53-130](edb/schema/links.py:53-130)
- [edb/schema/pointers.py:137-232](edb/schema/pointers.py:137-232)

### Pointer Attributes

Pointers have several key attributes that define their behavior:

| Attribute | Description | Applicable To |
|-----------|-------------|---------------|
| `required` | Whether the pointer must have a value | Links & Properties |
| `cardinality` | Whether the pointer is single-valued (One) or multi-valued (Many) | Links & Properties |
| `readonly` | Whether the pointer can be modified after creation | Links & Properties |
| `default` | Default value expression | Links & Properties |
| `on_target_delete` | Action to take when target is deleted | Links only |
| `on_source_delete` | Action to take when source is deleted | Links only |

Sources:
- [edb/schema/pointers.py:425-505](edb/schema/pointers.py:425-505)

## Constraints

Constraints define rules and validations that schema objects must adhere to. They can be applied to types, links, and properties.

```mermaid
graph TD
    subgraph "Constraint System"
        Constraint["Constraint"]
        Constraint --> |"has"| Subject["subject: Object"]
        Constraint --> |"has"| Expr["expr: Expression"]
        Constraint --> |"has"| ErrMessage["errmessage: str"]
        Constraint --> |"has"| Params["params: List[Parameter]"]
    end
    
    subgraph "Constraint Types"
        Constraint --> ExclusiveConstraint["exclusive"]
        Constraint --> LengthConstraint["max_len_value, min_len_value"]
        Constraint --> RegexConstraint["regexp"]
        Constraint --> OneOfConstraint["one_of"]
        Constraint --> ExpressionConstraint["expression"]
    end
    
    subgraph "Applications"
        ScalarType["ScalarType"] --> |"can have"| Constraint
        Property["Property"] --> |"can have"| Constraint
        Link["Link"] --> |"can have"| Constraint
        ObjectType["ObjectType"] --> |"can have"| Constraint
    end
```

Sources:
- [edb/schema/constraints.py:119-240](edb/schema/constraints.py:119-240)

## Indexes

Indexes improve query performance and can enforce uniqueness. They are defined with expressions that are evaluated for each object.

```mermaid
graph TD
    subgraph "Index System"
        Index["Index"]
        Index --> |"has"| Subject["subject: ObjectType"]
        Index --> |"has"| Expr["expr: Expression"]
        Index --> |"optional"| Kwargs["kwargs: Dict"]
    end
    
    subgraph "Index Types"
        Index --> BtreeIndex["default (btree)"]
        Index --> FTSIndex["full-text search"]
        Index --> GinIndex["gin"]
        Index --> GistIndex["gist"]
        Index --> BrinIndex["brin"]
    end
```

Sources:
- [edb/schema/indexes.py:89-230](edb/schema/indexes.py:89-230)

## Schema Definition

EdgeDB provides two ways to define schemas:

1. **Schema Definition Language (SDL)**: A declarative approach focused on structure
2. **Data Definition Language (DDL)**: An imperative approach focused on change operations

### SDL Example

SDL provides a way to define schema objects using a declarative syntax:

```edgeql
type User {
    required property name -> str;
    property email -> str {
        constraint exclusive;
    }
    multi link posts -> Post;
}

type Post {
    required property title -> str;
    required property content -> str;
    property created_at -> datetime {
        default := datetime_current();
    }
    link author -> User {
        on target delete delete source;
    }
}
```

The SDL parser converts this declarative syntax into a series of DDL commands that can be applied to the schema.

Sources:
- [edb/edgeql/declarative.py:20-75](edb/edgeql/declarative.py:20-75)
- [edb/edgeql/parser/grammar/sdl.py:1-100](edb/edgeql/parser/grammar/sdl.py:1-100)

### DDL Example

DDL provides a way to perform explicit schema changes:

```edgeql
CREATE TYPE User {
    CREATE REQUIRED PROPERTY name -> str;
    CREATE PROPERTY email -> str {
        CREATE CONSTRAINT exclusive;
    };
    CREATE MULTI LINK posts -> Post;
};

CREATE TYPE Post {
    CREATE REQUIRED PROPERTY title -> str;
    CREATE REQUIRED PROPERTY content -> str;
    CREATE PROPERTY created_at -> datetime {
        SET default := datetime_current();
    };
    CREATE LINK author -> User {
        ON TARGET DELETE DELETE SOURCE;
    };
};
```

Sources:
- [edb/edgeql/parser/grammar/ddl.py:1-100](edb/edgeql/parser/grammar/ddl.py:1-100)

## Schema Inheritance

One of the key features of EdgeDB's schema system is inheritance. Types, pointers, constraints, and other schema elements can inherit from parent objects.

```mermaid
graph TD
    subgraph "Inheritance System"
        InheritingObject["InheritingObject"]
        InheritingObject --> |"has"| Bases["bases: Set[Object]"]
        InheritingObject --> |"has"| Ancestors["ancestors: Set[Object]"]
        
        MergeBehavior["Field Merge Behavior"]
        InheritingObject --> |"uses"| MergeBehavior
    end
    
    subgraph "Inheritance Example"
        Person["Person (Type)"]
        Employee["Employee (Type)"]
        Manager["Manager (Type)"]
        
        Person --> |"base of"| Employee
        Employee --> |"base of"| Manager
        
        NameProp["name (Property)"]
        EmailProp["email (Property)"]
        RoleProp["role (Property)"]
        TeamProp["team (Property)"]
        
        Person --> |"has"| NameProp
        Person --> |"has"| EmailProp
        Employee --> |"has"| RoleProp
        Manager --> |"has"| TeamProp
        
        Manager --> |"inherits"| NameProp
        Manager --> |"inherits"| EmailProp
        Manager --> |"inherits"| RoleProp
    end
```

Sources:
- [edb/schema/inheriting.py:50-100](edb/schema/inheriting.py:50-100)
- [edb/schema/objects.py:139-148](edb/schema/objects.py:139-148)

### Field Inheritance

When a schema object inherits from one or more base objects, the behavior of field inheritance is determined by several factors:

1. Field's inheritable flag
2. Field's merge function
3. Explicit local value

```mermaid
graph TD
    subgraph "Field Inheritance Process"
        Start["Field Access"] --> IsExplicit{"Has explicit local value?"}
        IsExplicit -->|"Yes"| ReturnLocal["Return local value"]
        IsExplicit -->|"No"| IsInheritable{"Is field inheritable?"}
        IsInheritable -->|"No"| ReturnDefault["Return default value"]
        IsInheritable -->|"Yes"| HasBases{"Has bases?"}
        HasBases -->|"No"| ReturnDefault
        HasBases -->|"Yes"| MergeValues["Merge values from bases using merge_fn"]
        MergeValues --> ReturnMerged["Return merged value"]
    end
```

Sources:
- [edb/schema/inheriting.py:82-119](edb/schema/inheriting.py:82-119)

### Special Merge Functions

Different fields have specialized merge functions to handle inheritance properly:

| Field | Merge Behavior |
|-------|---------------|
| `required` | True if any parent is True |
| `cardinality` | Most restrictive wins |
| `readonly` | True if any parent is True |
| `target` | Must be compatible with all parents |
| `constraints` | Union of all parent constraints |

Sources:
- [edb/schema/pointers.py:82-232](edb/schema/pointers.py:82-232)

## Schema Delta System

The Schema Delta System is responsible for:

1. Representing schema changes
2. Applying changes to the schema
3. Validating changes
4. Supporting migration between schema states

```mermaid
graph TD
    subgraph "Delta System Components"
        DeltaRoot["DeltaRoot"]
        Command["Command (Base)"]
        ObjectCommand["ObjectCommand<T>"]
        CreateObject["CreateObject<T>"]
        AlterObject["AlterObject<T>"]
        DeleteObject["DeleteObject<T>"]
        
        Command --> ObjectCommand
        ObjectCommand --> CreateObject
        ObjectCommand --> AlterObject
        ObjectCommand --> DeleteObject
        
        DeltaRoot --> |"contains"| Command
    end
    
    subgraph "Schema Change Process"
        Start["Schema Change Request"] --> ParseDDL["Parse DDL"]
        ParseDDL --> CreateCommands["Create Delta Commands"]
        CreateCommands --> ValidateChanges["Validate Changes"]
        ValidateChanges --> OrderChanges["Linearize Commands"]
        OrderChanges --> ApplyChanges["Apply to Schema"]
    end
```

Sources:
- [edb/schema/delta.py:447-580](edb/schema/delta.py:447-580)
- [edb/schema/delta.py:20-100](edb/schema/delta.py:20-100)

### Command Types

The delta system uses a command hierarchy to represent different kinds of schema changes:

| Command Type | Description | Example |
|--------------|-------------|---------|
| `CreateObject` | Creates a new schema object | `CREATE TYPE User` |
| `AlterObject` | Modifies an existing object | `ALTER TYPE User ADD PROPERTY email -> str` |
| `DeleteObject` | Removes an object | `DROP TYPE User` |
| `RenameObject` | Changes an object's name | `ALTER TYPE User RENAME TO Customer` |
| `AlterObjectProperty` | Changes a property value | `ALTER TYPE User ALTER PROPERTY email SET REQUIRED` |

Sources:
- [edb/schema/delta.py:447-580](edb/schema/delta.py:447-580)

## Schema Storage and Representation

The schema is represented in memory as a collection of objects in the `Schema` class. This class provides methods to look up and modify schema objects.

```mermaid
graph TD
    subgraph "Schema Storage"
        Schema["Schema"] --> |"stores"| ObjectIndex["Object Index"]
        ObjectIndex --> |"contains"| Objects["Schema Objects"]
        
        Schema --> |"has"| GlobalIndex["Global Name Index"]
        Schema --> |"has"| NameIndex["Name Index"]
        Schema --> |"has"| TypeIndex["Type Index"]
        Schema --> |"has"| TypeInheritanceIndex["Type Inheritance Index"]
    end
    
    subgraph "Schema Operations"
        Get["get()"] --> |"uses"| GlobalIndex
        GetByID["get_by_id()"] --> |"uses"| ObjectIndex
        GetChildren["get_children()"] --> |"uses"| TypeInheritanceIndex
        GetReferrers["get_referrers()"] --> |"uses"| ReferrersIndex["Referrers Index"]
    end
```

The `Schema` object is immutable - modifications result in a new Schema instance.

Sources:
- [edb/schema/schema.py:19-100](edb/schema/schema.py:19-100)

## Conclusion

EdgeDB's Schema System provides a rich, object-oriented representation of database schemas with powerful features like inheritance, constraints, and indexes. The system is designed to be type-safe and support schema evolution through a comprehensive delta system.

The schema components work together to provide a high-level abstraction over the underlying PostgreSQL storage, enabling EdgeDB's advanced features while maintaining consistency and safety.

For more information about how schema changes are represented and applied over time, see the [Delta and Migration System](#3.2).

---


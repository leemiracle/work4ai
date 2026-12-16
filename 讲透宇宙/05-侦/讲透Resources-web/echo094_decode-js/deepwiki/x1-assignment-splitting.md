<!-- source: DeepWiki mcp.deepwiki.com · repo echo094/decode-js · extra page Assignment Splitting · fetched 2026-11-16 -->

# Assignment Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/split-assignment.js](src/visitor/split-assignment.js)
- [test/visitor/split-assignment.test.js](test/visitor/split-assignment.test.js)
- [test/visitor/split-assignment/if-assignment-valid.fix.js](test/visitor/split-assignment/if-assignment-valid.fix.js)
- [test/visitor/split-assignment/if-assignment-valid.js](test/visitor/split-assignment/if-assignment-valid.js)
- [test/visitor/split-assignment/if-invalid.js](test/visitor/split-assignment/if-invalid.js)
- [test/visitor/split-assignment/if-member-valid.fix.js](test/visitor/split-assignment/if-member-valid.fix.js)
- [test/visitor/split-assignment/if-member-valid.js](test/visitor/split-assignment/if-member-valid.js)
- [test/visitor/split-assignment/variable-invalid.js](test/visitor/split-assignment/variable-invalid.js)
- [test/visitor/split-assignment/variable-valid.fix.js](test/visitor/split-assignment/variable-valid.fix.js)

</details>



## Purpose and Scope

Assignment Splitting is an AST (Abstract Syntax Tree) transformation that focuses on improving code readability by splitting assignment expressions that are embedded within other constructs. This visitor specifically targets two scenarios:

1. Assignment expressions within `if` statement test conditions
2. Assignment expressions within variable declaration initializers

For more general code structure transformations, see [Code Structure Transformation](#4.3). For related sequence expression splitting, see [Sequence Splitting](#4.3.2).

Sources: [src/visitor/split-assignment.js:3-8]()

## How Assignment Splitting Works

The visitor traverses the AST and identifies assignments embedded in specific locations, extracts them into separate statements, and then simplifies the original context to reference only the result of the assignment.

```mermaid
flowchart TD
    A["Input Code with Embedded Assignments"] --> B["AST Parsing"]
    B --> C{"Identify Assignment Location"}
    C -->|"In if test condition"| D["Extract to statement before if"]
    C -->|"In variable declaration"| E["Extract to statement before declaration"]
    D & E --> F["Replace original with variable reference"]
    F --> G["Updated AST"]
    G --> H["Deobfuscated Output Code"]
```

Sources: [src/visitor/split-assignment.js:9-50]()

### If Statement Assignment Splitting

When an assignment expression appears in the test condition of an `if` statement, it is extracted and placed as a separate statement before the `if`, then the condition is replaced with a reference to the variable.

```mermaid
flowchart LR
    A["Before: if (x = getValue()) {...}"] --> B["After:
x = getValue();
if (x) {...}"]

    C["Before: if ((obj = getObj())[prop = 'name']) {...}"] --> D["After:
obj = getObj();
prop = 'name';
if (obj[prop]) {...}"]
```

This transformation only applies to `if` statements that are direct children of block statements or the program root.

Sources: [src/visitor/split-assignment.js:10-34](), [test/visitor/split-assignment/if-assignment-valid.js](), [test/visitor/split-assignment/if-member-valid.js]()

### Variable Declaration Assignment Splitting

When a variable declaration initializes a variable with an assignment expression, the visitor extracts the assignment as a separate statement and updates the initialization to use the result.

```mermaid
flowchart LR
    A["Before: let x = y = getValue();"] --> B["After:
y = getValue();
let x = y;"]
```

Like with `if` statements, this transformation only applies to variable declarations that are direct children of block statements or the program root.

Sources: [src/visitor/split-assignment.js:35-49](), [test/visitor/split-assignment/variable-valid.js]()

## Implementation Details

The Assignment Splitting visitor is implemented with two primary methods that handle the two cases described above:

1. **IfStatement visitor**: Processes `if` statements with assignments in their test conditions
2. **VariableDeclaration visitor**: Processes variable declarations with assignments in their initializers

### If Statement Processing

```mermaid
flowchart TD
    A["Enter IfStatement visitor"] --> B{"Parent is BlockStatement or Program?"}
    B -->|"No"| C["Skip transformation"]
    B -->|"Yes"| D{"Test is AssignmentExpression?"}
    D -->|"Yes"| E["Insert assignment before if"]
    E --> F["Replace test with assignment's left side"]
    D -->|"No"| G{"Test is MemberExpression?"}
    G -->|"No"| H["Done"]
    G -->|"Yes"| I{"Object is AssignmentExpression?"}
    I -->|"Yes"| J["Insert object assignment before if"]
    J --> K["Replace object with assignment's left side"]
    I -->|"No"| L{"Property is AssignmentExpression?"}
    L -->|"Yes"| M["Insert property assignment before if"]
    M --> N["Replace property with assignment's left side"]
    F & K & N & L -->|"No"| O["Update scope"]
```

Sources: [src/visitor/split-assignment.js:10-34]()

### Variable Declaration Processing

```mermaid
flowchart TD
    A["Enter VariableDeclaration visitor"] --> B{"Parent is BlockStatement or Program?"}
    B -->|"No"| C["Skip transformation"]
    B -->|"Yes"| D["Iterate through all declarations"]
    D --> E{"Init is AssignmentExpression?"}
    E -->|"No"| F["Continue to next declaration"]
    E -->|"Yes"| G["Insert assignment before declaration"]
    G --> H["Replace init with assignment's left side"]
    H --> I["Continue to next declaration"]
    F & I --> J{"More declarations?"}
    J -->|"Yes"| D
    J -->|"No"| K["Update scope"]
```

Sources: [src/visitor/split-assignment.js:35-49]()

## Examples

### If Statement Assignment Splitting

**Before:**
```javascript
let a = 1;
let b;
if (b = a) {}
```

**After:**
```javascript
let a = 1;
let b;
b = a;
if (b) {}
```

Sources: [test/visitor/split-assignment/if-assignment-valid.js](), [test/visitor/split-assignment/if-assignment-valid.fix.js]()

### If Statement with Member Expression Assignment

**Before:**
```javascript
let a = { b: 1 };
let b;
let c;
if ((b = a)[c = 'b']) {}
```

**After:**
```javascript
let a = { b: 1 };
let b;
let c;
b = a;
c = 'b';
if (b[c]) {}
```

Sources: [test/visitor/split-assignment/if-member-valid.js](), [test/visitor/split-assignment/if-member-valid.fix.js]()

### Variable Declaration Assignment Splitting

**Before:**
```javascript
let a = 1;
let b;
let c = a = b;
```

**After:**
```javascript
let a = 1;
let b;
a = b;
let c = a;
```

Sources: [test/visitor/split-assignment/variable-valid.js](), [test/visitor/split-assignment/variable-valid.fix.js]()

## Limitations and Edge Cases

The Assignment Splitting visitor has specific limitations:

1. It only operates on `if` statements and variable declarations that are direct children of block statements or the program root
2. It doesn't handle nested assignments beyond one level in member expressions
3. It doesn't process assignments in loop control structures

For example, the following patterns won't be transformed:

```javascript
// If statement not directly in a block
while (1) if (b = a) {}

// Variable declaration in a loop initialization
for (let c = a = b;;) {}
```

Sources: [test/visitor/split-assignment/if-invalid.js](), [test/visitor/split-assignment/variable-invalid.js]()

## Technical Implementation

The visitor relies on Babel's AST manipulation capabilities to:

1. Create new expression statements for the extracted assignments
2. Insert them before the original node
3. Replace the original assignment with a reference to the left-hand side
4. Update the scope to reflect these changes

After each transformation, the `crawl()` method is called on the scope to ensure variable bindings remain valid.

Sources: [src/visitor/split-assignment.js:18](), [src/visitor/split-assignment.js:32](), [src/visitor/split-assignment.js:48]()

---


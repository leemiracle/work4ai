<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · extra page JSConfuser-Specific Transformers · fetched 2026-11-16 -->

# JSConfuser-Specific Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/transformers/jsconfuser/calculator.ts](src/transformers/jsconfuser/calculator.ts)
- [src/transformers/jsconfuser/controlflow.ts](src/transformers/jsconfuser/controlflow.ts)
- [src/util/translator.ts](src/util/translator.ts)

</details>



## Purpose and Scope

This page documents the two transformers specifically designed to reverse obfuscation patterns from JSConfuser, a different obfuscator than javascript-obfuscator. These transformers handle unique obfuscation techniques that are not addressed by the standard transformer pipeline.

For general transformer architecture, see [Transformer System](#4). For the main deobfuscation transformers targeting javascript-obfuscator patterns, see [StringDecoder](#4.2), [ControlFlow](#4.3), [Simplify](#4.4), and [LiteralMap](#4.5).

The JSConfuser-specific transformers are:
- **JSCCalculator**: Reverses calculator function obfuscation patterns
- **JSCControlFlow**: Reverses control flow flattening specific to JSConfuser

These transformers are optional and can be included in the pipeline when processing JSConfuser-obfuscated code.

Sources: [src/context.ts:22-23](), [src/context.ts:166-171]()

## Transformer Registration

Both JSConfuser transformers are registered in the Context class's transformer factory using lowercase identifiers:

| Transformer Name | Registration Key | Class |
|-----------------|------------------|-------|
| JSCCalculator | `jsc-calculator` | `JSCCalculator` |
| JSCControlFlow | `jsc-controlflow` | `JSCControlFlow` |

When the Context class builds the transformer list, it matches these keys case-insensitively and instantiates the corresponding transformer classes.

Sources: [src/context.ts:166-171]()

## JSCCalculator Transformer

### Overview

The `JSCCalculator` transformer identifies and reverses a specific obfuscation pattern where arithmetic operations are hidden inside calculator functions. These functions use switch statements to select which operation to perform based on a numeric operator parameter.

### Obfuscation Pattern

JSConfuser creates calculator functions with the following characteristics:
- A function with 3+ parameters: operator index, and operands
- A single switch statement in the function body
- Each case returns a binary expression (addition, subtraction, multiplication, division)
- The switch discriminant is an identifier parameter representing the operator

```mermaid
graph TB
    subgraph "Obfuscated Pattern"
        CalcFunc["Calculator Function<br/>function calc(op, a, b)"]
        Switch["Switch Statement<br/>switch(op)"]
        Case0["case 0:<br/>return a + b"]
        Case1["case 1:<br/>return a - b"]
        Case2["case 2:<br/>return a * b"]
        Case3["case 3:<br/>return a / b"]
        
        CalcFunc --> Switch
        Switch --> Case0
        Switch --> Case1
        Switch --> Case2
        Switch --> Case3
    end
    
    subgraph "Call Site"
        Call["calc(1, x, y)"]
    end
    
    subgraph "After Transformation"
        Direct["x - y"]
    end
    
    Call -.->|"replaced by"| Direct
```

Sources: [src/transformers/jsconfuser/calculator.ts:45-121]()

### Detection Process

The `find` method in `JSCCalculator` traverses function declarations and expressions to identify calculator patterns:

1. **Function Structure Validation** [src/transformers/jsconfuser/calculator.ts:48-50]():
   - Function body must contain exactly one statement
   - That statement must be a switch statement
   - Function must have an identifier (name)

2. **Switch Statement Analysis** [src/transformers/jsconfuser/calculator.ts:54-66]():
   - All cases must have exactly one return statement
   - Each return must contain a binary expression
   - Both operands of the binary expression must be identifiers
   - Only arithmetic operators are allowed: `+`, `-`, `*`, `/`

3. **Parameter Mapping** [src/transformers/jsconfuser/calculator.ts:68-77]():
   - Maps parameter positions to their identifier names
   - Identifies which parameter represents the operator index
   - Records which parameters are the operands

4. **Operator Extraction** [src/transformers/jsconfuser/calculator.ts:79-103]():
   - Extracts the numeric test value for each case
   - Maps test values to their corresponding operators
   - Records the parameter indices for left and right operands

The detected calculator functions are stored in a `CalcFunction` data structure:

```typescript
interface CalcFunction {
  identifier: string      // Function name
  operators: Operator[]   // Array of operator mappings
  operIndex: number       // Parameter position of operator
}

interface Operator {
  test: number           // Case test value
  operator: AllowedOperator  // '+' | '-' | '*' | '/'
  lhsIndex: number       // Left operand parameter position
  rhsIndex: number       // Right operand parameter position
}
```

Sources: [src/transformers/jsconfuser/calculator.ts:23-36](), [src/transformers/jsconfuser/calculator.ts:45-121]()

### Replacement Process

The `fix` method replaces calls to identified calculator functions with direct binary expressions:

```mermaid
graph LR
    subgraph "Transformation Flow"
        Find["find()<br/>Identify calculator functions"]
        Walk["Walk AST<br/>Find CallExpressions"]
        Match["Match callee identifier<br/>to known calculator"]
        Extract["Extract operator test value<br/>from arguments"]
        Lookup["Lookup operator<br/>from test value"]
        Replace["Replace CallExpression<br/>with BinaryExpression"]
        
        Find --> Walk
        Walk --> Match
        Match --> Extract
        Extract --> Lookup
        Lookup --> Replace
    end
```

The replacement algorithm [src/transformers/jsconfuser/calculator.ts:123-153]():

1. Walks the AST looking for `CallExpression` nodes
2. Checks if the callee identifier matches a known calculator function
3. Extracts the operator test value from the arguments at `operIndex`
4. Looks up the corresponding operator configuration
5. Constructs a `BinaryExpression` using:
   - Left operand from `arguments[operator.lhsIndex]`
   - Right operand from `arguments[operator.rhsIndex]`
   - Operator from `operator.operator`
6. Replaces the entire call expression with the binary expression

Sources: [src/transformers/jsconfuser/calculator.ts:123-153]()

### Example Transformation

**Before:**
```javascript
function calc(op, x, y) {
  switch(op) {
    case 5: return x + y;
    case 12: return x - y;
    case 8: return x * y;
    case 3: return x / y;
  }
}

let result = calc(12, a, b);  // Obfuscated subtraction
```

**After:**
```javascript
// Calculator function becomes dead code (removed by DeadCode transformer)
let result = a - b;  // Direct binary expression
```

Sources: [src/transformers/jsconfuser/calculator.ts]()

## JSCControlFlow Transformer

### Overview

The `JSCControlFlow` transformer handles two types of JSConfuser control flow obfuscation:
1. Switch discriminant transformations
2. While-loop-based control flow flattening with variable state simulation

This transformer is significantly more complex than `JSCCalculator` and uses sophisticated state tracking to reverse control flow obfuscation.

Sources: [src/transformers/jsconfuser/controlflow.ts:192-442]()

### Switch Discriminant Fix

#### Pattern Description

JSConfuser obfuscates switch statements by applying mathematical transformations to the discriminant and compensating in the case values. For example:

```javascript
// Original
switch(x) {
  case 1: /* ... */
  case 2: /* ... */
}

// Obfuscated
switch((x * 5) - 3) {
  case 2:  // Corresponds to x=1: (1*5)-3=2
  case 7:  // Corresponds to x=2: (2*5)-3=7
}
```

The `fixSwitch` method reverses this transformation.

Sources: [src/transformers/jsconfuser/controlflow.ts:361-437]()

#### Transformation Algorithm

```mermaid
graph TB
    Find["Find switch statement<br/>with identifier discriminant"]
    Locate["Locate variable definition<br/>using scope analysis"]
    Check["Check if init is<br/>BinaryExpression"]
    Extract["Extract transformation<br/>operators and operands"]
    Parse["Parse: (id op1 val1) op2 val2"]
    Inverse["Calculate inverse operators"]
    Transform["Transform each case value<br/>by applying inverse operations"]
    Update["Update discriminant<br/>to original identifier"]
    
    Find --> Locate
    Locate --> Check
    Check --> Extract
    Extract --> Parse
    Parse --> Inverse
    Inverse --> Transform
    Transform --> Update
```

The algorithm [src/transformers/jsconfuser/controlflow.ts:361-437]():

1. **Pattern Detection** [src/transformers/jsconfuser/controlflow.ts:365-375]():
   - Finds switch statements with identifier discriminants
   - Uses scope analysis to locate variable definitions
   - Checks that the initializer is a binary expression

2. **Transformation Extraction** [src/transformers/jsconfuser/controlflow.ts:386-407]():
   - Parses the nested binary expression: `((id * left) + right)`
   - Extracts the transformation operators and numeric values
   - Verifies all case test values are numeric

3. **Inverse Operator Calculation** [src/transformers/jsconfuser/controlflow.ts:37-50]():
   - Applies the `inverseOperator` function to reverse operations:
     - `+` → `-`
     - `-` → `+`
     - `*` → `/`
     - `/` → `*`

4. **Case Value Transformation** [src/transformers/jsconfuser/controlflow.ts:409-422]():
   - For each case, applies the inverse operations in reverse order
   - Updates case test values with the original values
   - Updates switch discriminant to the original identifier

5. **Cleanup** [src/transformers/jsconfuser/controlflow.ts:425-429]():
   - Removes the obfuscated variable declaration from the AST

Sources: [src/transformers/jsconfuser/controlflow.ts:361-437](), [src/transformers/jsconfuser/controlflow.ts:37-50]()

### Control Flow Deflattening

#### Pattern Description

JSConfuser creates complex control flow obfuscation using:
- While loops with additive binary expressions in the test condition
- Switch statements inside the while body
- Sequence expressions that update variable state
- Variables that act as state machines

The obfuscated pattern looks like:
```javascript
let state = <calculation>;
while ((var1 + var2 + ...) !== endValue) {
  switch(state) {
    case X: !(expr1, expr2, var1 += Y, state = Z); break;
    case Y: !(expr3, expr4, var2 -= A, state = B); break;
    // ...
  }
}
```

Sources: [src/transformers/jsconfuser/controlflow.ts:197-359]()

#### Variable State Simulation

The core of control flow deflattening is simulating variable state through the control flow. This is implemented using a `VarStack` map:

```typescript
type VarStack = Map<string, number>
```

The transformer maintains this stack and updates it as it simulates execution through the switch cases.

Sources: [src/transformers/jsconfuser/controlflow.ts:51]()

#### Key Helper Functions

The deflattening process uses several helper functions:

**1. `evaluateAssignmentExpr`** [src/transformers/jsconfuser/controlflow.ts:64-106]()

Evaluates assignment expressions and updates the variable stack:
- Handles all assignment operators: `=`, `+=`, `-=`, `*=`, `/=`, `%=`, `<<=`, `>>=`, `>>>=`, `&=`, `^=`, `|=`
- Updates the stack with the new variable value

**2. `updateIdentifiers`** [src/transformers/jsconfuser/controlflow.ts:107-119]()

Replaces identifiers in an AST node with their current values from the stack:
- Walks the AST
- Finds identifiers that exist in the stack
- Replaces them with numeric literals using `createLiteral`

**3. `evaluateBinaryExpr`** [src/transformers/jsconfuser/controlflow.ts:121-139]()

Evaluates complex binary expressions to numeric values:
- Updates identifiers using current stack values
- Uses the `Simplify` transformer to evaluate math
- Returns the numeric result

**4. `evaluateSequenceAssignments`** [src/transformers/jsconfuser/controlflow.ts:143-190]()

Processes sequence expressions containing assignments:
- Iterates through each expression in the sequence
- Identifies assignment expressions to tracked variables
- Evaluates the right-hand side using simplification passes
- Updates the variable stack with new values
- Marks evaluated assignments as empty statements

Sources: [src/transformers/jsconfuser/controlflow.ts:64-190]()

#### Deflattening Algorithm

```mermaid
graph TB
    FindWhile["Find while statement<br/>with additive test"]
    BuildStack["Build variable stack<br/>from identifiers in test"]
    InitStack["Initialize stack values<br/>from variable definitions"]
    FindSwitch["Find switch statement<br/>in while body"]
    SimLoop["Simulation Loop"]
    EvalTest["Evaluate while test<br/>against end state"]
    CheckEnd{{"While test == end?"}}
    EvalState["Evaluate state expression"]
    FindCase["Find matching switch case"]
    ExtractSeq["Extract sequence expression"]
    EvalSeq["Evaluate sequence assignments<br/>Update stack"]
    CollectExpr["Collect remaining expressions"]
    IncIter["Increment iteration"]
    ReplaceWhile["Replace while with<br/>flattened SequenceExpression"]
    
    FindWhile --> BuildStack
    BuildStack --> InitStack
    InitStack --> FindSwitch
    FindSwitch --> SimLoop
    SimLoop --> EvalTest
    EvalTest --> CheckEnd
    CheckEnd -->|"Yes"| ReplaceWhile
    CheckEnd -->|"No"| EvalState
    EvalState --> FindCase
    FindCase --> ExtractSeq
    ExtractSeq --> EvalSeq
    EvalSeq --> CollectExpr
    CollectExpr --> IncIter
    IncIter --> EvalTest
```

The `deflatten` method implements this algorithm [src/transformers/jsconfuser/controlflow.ts:197-359]():

1. **Pattern Detection** [src/transformers/jsconfuser/controlflow.ts:202-228]():
   - Finds while statements with binary expression tests
   - Verifies the test is additive (contains `+` operators)
   - Builds a variable stack from identifiers in the test expression

2. **Stack Initialization** [src/transformers/jsconfuser/controlflow.ts:229-253]():
   - Uses scope analysis to find variable definitions
   - Extracts initial numeric values
   - Populates the stack with starting values
   - Removes the variable declarations from the AST

3. **Switch Statement Discovery** [src/transformers/jsconfuser/controlflow.ts:254-276]():
   - Finds the switch statement in the while body
   - Locates the state variable definition
   - Extracts the initial state expression

4. **Simulation Loop** [src/transformers/jsconfuser/controlflow.ts:283-345]():
   - Evaluates the while test condition using the current stack
   - If the condition equals the end state, exits the loop
   - Otherwise:
     - Evaluates the state expression to determine which case to execute
     - Finds the matching switch case
     - Validates the case structure (2 consequents: expression + break)
     - Extracts the sequence expression
     - Evaluates assignments in the sequence, updating the stack
     - Collects the remaining (non-assignment) expressions
     - Increments the iteration counter

5. **Replacement** [src/transformers/jsconfuser/controlflow.ts:347-350]():
   - Replaces the entire while statement with a `SequenceExpression`
   - Flattens all collected expressions into a single sequence

Sources: [src/transformers/jsconfuser/controlflow.ts:197-359]()

#### Safety Mechanisms

The deflattening process includes several safety mechanisms:

1. **Iteration Limit** [src/transformers/jsconfuser/controlflow.ts:273-274]():
   - Maximum iterations set to the number of switch cases
   - Prevents infinite loops if simulation fails
   - Throws an error if limit exceeded

2. **Strict Validation** [src/transformers/jsconfuser/controlflow.ts:307-336]():
   - Validates case structure at each iteration
   - Checks for expected consequent types
   - Provides detailed error messages with current state

3. **Type Checking** [src/transformers/jsconfuser/controlflow.ts:73-76]():
   - Verifies stack values are numeric
   - Throws errors if unexpected types encountered

Sources: [src/transformers/jsconfuser/controlflow.ts:197-359]()

## Integration with Deobfuscation Pipeline

The JSConfuser transformers are not included in the default transformer pipeline. They must be explicitly specified when creating a Context or Deobfuscator instance.

### Pipeline Placement

When included, these transformers are typically placed:
- **JSCCalculator**: After initial simplification, before or alongside standard transformers
- **JSCControlFlow**: After StringDecoder but before final simplification passes

The exact placement depends on the specific obfuscation patterns in the target code.

Sources: [src/context.ts:130-179]()

### Interaction with Other Transformers

```mermaid
graph LR
    subgraph "JSConfuser Pipeline"
        Simplify1["Simplify"]
        JSCCalc["JSCCalculator"]
        JSCFlow["JSCControlFlow"]
        Simplify2["Simplify"]
        DeadCode["DeadCode"]
    end
    
    Simplify1 -->|"Evaluates constants"| JSCCalc
    JSCCalc -->|"Creates BinaryExpression nodes"| JSCFlow
    JSCFlow -->|"Uses Simplify internally"| Simplify2
    Simplify2 -->|"Exposes dead code"| DeadCode
```

**JSCCalculator Dependencies:**
- Uses `walk` utility for AST traversal
- Uses `Guard` type checks for node validation
- Uses `literalOrUnaryExpressionToNumber` for numeric extraction
- Generates `BinaryExpression` nodes that are processed by subsequent `Simplify` passes

**JSCControlFlow Dependencies:**
- Uses `Simplify` transformer internally for expression evaluation
- Uses `walk` and `findNodeAt` for AST traversal
- Uses `Guard` extensively for type checking
- Uses `literalOrUnaryExpressionToNumber` and `createLiteral` for numeric conversions
- Uses `mathEval` for binary operations
- Uses `escodegen` for debugging (code generation in logs)
- Requires scope analysis via `context.scopeManager`

Sources: [src/transformers/jsconfuser/calculator.ts:1-21](), [src/transformers/jsconfuser/controlflow.ts:1-35]()

## Technical Implementation Details

### Class Structure

Both transformers extend the abstract `Transformer` base class:

```typescript
export default class JSCCalculator extends Transformer<JSCCalculatorOptions> {
  functions: CalcFunction[] = []
  constructor(options: Partial<JSCCalculatorOptions>) {
    super('JSCCalculator', options)
  }
  public async transform(context: Context) {
    this.find(context).fix(context)
  }
}

export default class JSCControlFlow extends Transformer<JSCControlFlowOptions> {
  constructor(options: Partial<JSCControlFlowOptions>) {
    super('JSCControlFlow', options)
  }
  public async transform(context: Context) {
    this.fixSwitch(context).deflatten(context)
  }
}
```

Both follow a similar pattern:
- Constructor calls `super()` with transformer name
- `transform` method orchestrates the transformation
- Internal state is stored in instance variables
- Methods are chainable (return `this`)

Sources: [src/transformers/jsconfuser/calculator.ts:39-158](), [src/transformers/jsconfuser/controlflow.ts:192-442]()

### Allowed Operators

`JSCCalculator` restricts operator support to basic arithmetic:

| Operator | Description | Symbol |
|----------|-------------|--------|
| Addition | `+` | `+` |
| Subtraction | `-` | `-` |
| Multiplication | `*` | `*` |
| Division | `/` | `/` |

This limitation is enforced at [src/transformers/jsconfuser/calculator.ts:23]().

Sources: [src/transformers/jsconfuser/calculator.ts:23-24]()

### Debugging Support

`JSCControlFlow` includes extensive debugging capabilities:

- **DEBUG_LOG constant** [src/transformers/jsconfuser/controlflow.ts:59](): Enables verbose logging
- **log function** [src/transformers/jsconfuser/controlflow.ts:60-62](): Conditional logging wrapper
- **generateCode function** [src/transformers/jsconfuser/controlflow.ts:52-56](): Converts AST to string for debugging
- Logs variable stack state, expression evaluation steps, and iteration progress

The debugging output helps developers understand the simulation process and diagnose transformation failures.

Sources: [src/transformers/jsconfuser/controlflow.ts:52-62]()

### Error Handling

Both transformers use different error handling strategies:

**JSCCalculator:**
- Returns early from detection when patterns don't match
- No exceptions thrown during normal operation
- Failed matches simply skip the function

**JSCControlFlow:**
- Throws exceptions when patterns are malformed
- Provides detailed error messages with context
- Includes current state in error messages for debugging
- Example: `"Switch case not found (whileState = X, state = Y, stack = {...})"`

Sources: [src/transformers/jsconfuser/calculator.ts](), [src/transformers/jsconfuser/controlflow.ts:307-336]()

### Performance Considerations

**JSCCalculator:**
- O(n) complexity for finding functions
- O(m) complexity for fixing calls, where m is the number of call expressions
- Minimal memory overhead (only stores function metadata)

**JSCControlFlow:**
- Iterative simulation can be expensive for complex control flows
- Maximum iterations bounded by number of switch cases
- Memory usage includes variable stack and expression collections
- Uses immutable copies of expressions during evaluation [src/transformers/jsconfuser/controlflow.ts:124]()

The use of `immutate` (deep copy) in `JSCControlFlow` prevents side effects during evaluation but increases memory usage.

Sources: [src/transformers/jsconfuser/calculator.ts](), [src/transformers/jsconfuser/controlflow.ts:124]()

---


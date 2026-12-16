<!-- source: DeepWiki mcp.deepwiki.com · repo alangpierce/sucrase · page 3 Language Transformations · fetched 2026-11-17 -->

# Language Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CJSImportProcessor.ts](src/CJSImportProcessor.ts)
- [src/TokenProcessor.ts](src/TokenProcessor.ts)
- [src/parser/plugins/jsx/index.ts](src/parser/plugins/jsx/index.ts)
- [src/parser/plugins/typescript.ts](src/parser/plugins/typescript.ts)
- [src/transformers/CJSImportTransformer.ts](src/transformers/CJSImportTransformer.ts)
- [src/transformers/ESMImportTransformer.ts](src/transformers/ESMImportTransformer.ts)
- [src/transformers/FlowTransformer.ts](src/transformers/FlowTransformer.ts)
- [src/transformers/JSXTransformer.ts](src/transformers/JSXTransformer.ts)
- [src/transformers/RootTransformer.ts](src/transformers/RootTransformer.ts)
- [test/flow-test.ts](test/flow-test.ts)
- [test/imports-test.ts](test/imports-test.ts)
- [test/jsx-test.ts](test/jsx-test.ts)
- [test/sucrase-test.ts](test/sucrase-test.ts)
- [test/typescript-test.ts](test/typescript-test.ts)
- [test/util.ts](test/util.ts)

</details>



## Purpose and Scope

This page documents the language transformations available in Sucrase, which convert modern JavaScript syntax and language extensions into standard JavaScript that can run in various environments. These transformations focus on removing type annotations (TypeScript, Flow), converting JSX, and handling module imports/exports as needed.

Sucrase is designed to be fast and focused on specific transformations rather than being a full-featured transpiler. For information about the overall architecture and transformation pipeline, see [Architecture](#2) and [Core Transformation Pipeline](#2.1).

## Transformation Overview

Sucrase provides several language transformations that can be selectively enabled based on your project needs:

```mermaid
flowchart TD
    src["Source Code"] --> token["Token Stream"]
    token --> trans["RootTransformer"]
    
    trans --> ts["TypeScriptTransformer"]
    trans --> flow["FlowTransformer"]
    trans --> jsx["JSXTransformer"]
    trans --> imp["Import/Export Transformer"]
    trans --> opt["OptionalChainingTransformer"]
    trans --> react["ReactDisplayNameTransformer"]
    
    ts & flow & jsx & imp & opt & react --> out["Transformed JavaScript"]
```

Each transformer is specialized to handle a specific language feature or syntax, and they're applied as needed based on the enabled transformations.

Sources: [src/transformers/RootTransformer.ts:28-133]()

## TypeScript Transformation

The TypeScript transformer removes TypeScript-specific syntax to produce standard JavaScript code that can run in any JavaScript environment.

```mermaid
flowchart TD
    input["TypeScript Code"] --> types["Remove Type Annotations"]
    types --> interfaces["Remove Interfaces/Type Aliases"]
    interfaces --> modifiers["Remove Access Modifiers"]
    modifiers --> enums["Transform Enums to Objects"]
    enums --> fields["Process Class Fields"]
    fields --> output["JavaScript Code"]
```

### Type Annotations Removal

The TypeScript transformer removes:

- Type annotations (`x: number`)
- Type assertions (`as string`, `<number>x`)
- Non-null assertions (`x!`)
- Interfaces and type aliases
- Type parameters in generics (`<T>`)
- Type-only imports

Example transformations:

| TypeScript | JavaScript |
|------------|------------|
| `function foo(x: number): string { ... }` | `function foo(x) { ... }` |
| `const x = value as string;` | `const x = value;` |
| `interface User { id: number; }` | *removed entirely* |

Sources: [test/typescript-test.ts:44-67](), [test/typescript-test.ts:309-331]()

### Access Modifiers

TypeScript access modifiers such as `public`, `private`, and `protected` are removed from class properties and methods:

```typescript
class Person {
  private name: string;
  public getGreeting(): string {
    return `Hello, ${this.name}!`;
  }
}
```

Becomes:

```javascript
class Person {
  
  getGreeting() {
    return `Hello, ${this.name}!`;
  }
}
```

Sources: [test/typescript-test.ts:70-89](), [test/typescript-test.ts:991-1006]()

### Class Field Transformations

TypeScript class fields are transformed into code that works in environments that don't support class fields natively:

```typescript
class Counter {
  count = 0;
  increment() {
    this.count++;
  }
}
```

Becomes:

```javascript
class Counter {
  constructor() { Counter.prototype.__init.call(this); }
  __init() {this.count = 0}
  increment() {
    this.count++;
  }
}
```

Static fields are also transformed appropriately:

```typescript
class Config {
  static version = "1.0.0";
}
```

Becomes:

```javascript
class Config {
  static __initStatic() {this.version = "1.0.0"}
} Config.__initStatic();
```

Sources: [test/typescript-test.ts:91-109](), [test/typescript-test.ts:327-340](), [src/transformers/RootTransformer.ts:225-264]()

### Enum Transformation

TypeScript enums are transformed into JavaScript objects with bidirectional mappings:

```typescript
enum Direction {
  Up,
  Down,
  Left,
  Right
}
```

Becomes:

```javascript
var Direction; (function (Direction) {
  const Up = 0; Direction[Direction["Up"] = Up] = "Up";
  const Down = Up + 1; Direction[Direction["Down"] = Down] = "Down";
  const Left = Down + 1; Direction[Direction["Left"] = Left] = "Left";
  const Right = Left + 1; Direction[Direction["Right"] = Right] = "Right";
})(Direction || (Direction = {}));
```

String enums are also supported with a slightly different output format:

```typescript
enum LogLevel {
  Error = "ERROR",
  Warn = "WARN",
  Info = "INFO"
}
```

Becomes:

```javascript
var LogLevel; (function (LogLevel) {
  const Error = "ERROR"; LogLevel["Error"] = Error;
  const Warn = "WARN"; LogLevel["Warn"] = Warn;
  const Info = "INFO"; LogLevel["Info"] = Info;
})(LogLevel || (LogLevel = {}));
```

Sources: [test/typescript-test.ts:537-553](), [test/typescript-test.ts:557-571](), [test/typescript-test.ts:828-843]()

### Type-Only Import Removal

Imports that are only used for types are removed to avoid runtime errors:

```typescript
import type {User} from './types';
import {getData} from './api';

function getUser(): User {
  return getData();
}
```

Becomes:

```javascript
import {getData} from './api';

function getUser() {
  return getData();
}
```

Imports with both type and value usage are preserved but with the type imports removed:

```typescript
import {type User, getData} from './api';

function getUser(): User {
  return getData();
}
```

Becomes:

```javascript
import {getData} from './api';

function getUser() {
  return getData();
}
```

Sources: [test/typescript-test.ts:429-462](), [test/typescript-test.ts:896-906]()

## Flow Transformation

The Flow transformer removes Flow type annotations and transforms Flow-specific syntax:

```mermaid
flowchart TD
    input["Flow Code"] --> types["Remove Flow Type Annotations"]
    types --> imports["Remove Type Imports"]
    imports --> enums["Transform Flow Enums"]
    enums --> output["JavaScript Code"]
```

### Flow Type Removal

The Flow transformer removes:
- Flow type annotations (`x: number`)
- Type imports (`import type`, `import {type X}`)
- Flow-specific syntax like exact object types (`{| x: number |}`)
- Internal slots (`[[slot]]`)

Example:

```javascript
type User = {|
  id: number,
  name: string
|};

function getUserName(user: User): string {
  return user.name;
}
```

Becomes:

```javascript
function getUserName(user) {
  return user.name;
}
```

Sources: [test/flow-test.ts:130-141](), [test/flow-test.ts:384-393](), [test/flow-test.ts:425-439]()

### Flow Enum Transformation

Flow enums are transformed to use the "flow-enums-runtime" library:

```javascript
enum Colors {
  Red,
  Green,
  Blue
}
```

Becomes:

```javascript
const Colors = require("flow-enums-runtime").Mirrored([
  "Red",
  "Green",
  "Blue"
]);
```

Symbol enums are also supported:

```javascript
enum Colors of symbol {
  Red,
  Green,
  Blue
}
```

Becomes:

```javascript
const Colors = require("flow-enums-runtime")({
  Red: Symbol("Red"),
  Green: Symbol("Green"),
  Blue: Symbol("Blue")
});
```

Sources: [test/flow-test.ts:577-608](), [test/flow-test.ts:610-625](), [src/transformers/FlowTransformer.ts:86-157]()

### Flow Type Directives

`@flow` directives are removed from comments:

```javascript
/* @flow */
function foo() {}
```

Becomes:

```javascript
/*  */
function foo() {}
```

Sources: [test/flow-test.ts:314-332]()

## JSX Transformation

The JSX transformer converts JSX syntax to function calls, supporting both "classic" and "automatic" JSX runtimes:

```mermaid
flowchart TD
    input["JSX Code"] --> runtime["Detect JSX Runtime"]
    runtime -- "classic runtime" --> classic["React.createElement"]
    runtime -- "automatic runtime" --> auto["jsx/jsxs Functions"]
    
    classic --> dev1["Add Development Props (if in dev mode)"]
    auto --> dev2["Add Development Properties (if in dev mode)"]
    
    dev1 & dev2 --> output["JavaScript Code"]
```

### Classic JSX Runtime

In the classic runtime, JSX is transformed to `React.createElement` calls:

```jsx
<div className="greeting">Hello, {name}!</div>
```

Becomes:

```javascript
React.createElement('div', { className: "greeting" }, "Hello, ", name, "!");
```

In development mode, additional debugging information is added:

```javascript
React.createElement('div', { 
  className: "greeting",
  __self: this, 
  __source: {fileName: _jsxFileName, lineNumber: 2}
}, "Hello, ", name, "!");
```

Sources: [test/jsx-test.ts:64-90](), [src/transformers/JSXTransformer.ts:184-232]()

### Automatic JSX Runtime

In the automatic runtime (introduced in React 17), JSX is transformed to calls to `jsx` and `jsxs` functions:

```jsx
<div className="greeting">Hello, {name}!</div>
```

Becomes:

```javascript
import {jsxs as _jsxs} from 'react/jsx-runtime';
_jsxs('div', { 
  className: "greeting", 
  children: ["Hello, ", name, "!"] 
});
```

In development mode, the code uses `jsxDEV` with additional debugging information:

```javascript
import {jsxDEV as _jsxDEV} from 'react/jsx-dev-runtime';
_jsxDEV('div', { 
  className: "greeting", 
  children: ["Hello, ", name, "!"] 
}, void 0, true, {
  fileName: _jsxFileName, 
  lineNumber: 2
}, this);
```

Sources: [test/jsx-test.ts:93-143](), [src/transformers/JSXTransformer.ts:124-173]()

### JSX Fragment Support

JSX fragments (`<>...</>`) are transformed appropriately:

```jsx
<>
  <div>First item</div>
  <div>Second item</div>
</>
```

Classic runtime:
```javascript
React.createElement(React.Fragment, null, 
  React.createElement('div', null, "First item"), 
  React.createElement('div', null, "Second item")
);
```

Automatic runtime:
```javascript
import {jsx as _jsx, jsxs as _jsxs, Fragment as _Fragment} from 'react/jsx-runtime';
_jsxs(_Fragment, {
  children: [
    _jsx('div', { children: "First item" }),
    _jsx('div', { children: "Second item" })
  ]
});
```

Sources: [test/jsx-test.ts:147-190](), [src/transformers/JSXTransformer.ts:532-596]()

## Imports/Exports Transformation

The Imports/Exports transformer converts ES modules syntax to CommonJS when targeting CommonJS environments. Sucrase provides two transformers for this:

- `CJSImportTransformer`: Transforms ES modules to CommonJS
- `ESMImportTransformer`: Preserves ES modules but handles type imports

```mermaid
flowchart TD
    input["ES Module Code"] --> target["Target Format"]
    
    target -- "CommonJS" --> cjs["CJSImportTransformer"]
    target -- "ESM" --> esm["ESMImportTransformer"]
    
    cjs --> parse["Parse Imports/Exports"]
    parse --> process["Transform to require/exports"]
    process --> helpers["Inject Helper Functions"]
    helpers --> output1["CommonJS Code"]
    
    esm --> prune["Prune Type-Only Imports"]
    prune --> output2["ESM Code without Types"]
```

### CommonJS Transform

When targeting CommonJS, ES module syntax is transformed to use CommonJS:

```javascript
import defaultExport from 'module';
import {namedExport} from 'module';
export const value = 42;
export default function() { return value; }
```

Becomes:

```javascript
"use strict";
Object.defineProperty(exports, "__esModule", {value: true});
var _module = require('module'); 
var _module2 = _interopRequireDefault(_module);

const value = 42; exports.value = value;
exports.default = function() { return value; }

function _interopRequireDefault(obj) {
  return obj && obj.__esModule ? obj : { default: obj };
}
```

Sources: [test/imports-test.ts:12-21](), [test/imports-test.ts:75-102](), [test/imports-test.ts:275-295](), [src/transformers/CJSImportTransformer.ts:65-80]()

### ESM Type Import Pruning

When preserving ES modules, the `ESMImportTransformer` removes type-only imports:

```javascript
import type {User} from './types';
import {getData, type UserRole} from './api';
```

Becomes:

```javascript
import {getData} from './api';
```

Sources: [test/imports-test.ts:1360-1374](), [src/transformers/ESMImportTransformer.ts:155-185]()

### Dynamic Import Handling

Dynamic imports (`import()`) can be preserved or transformed based on configuration:

With `preserveDynamicImport: false`:
```javascript
async function loadModule() {
  const module = await import('./module');
}
```

Becomes:
```javascript
async function loadModule() {
  const module = await Promise.resolve().then(() => _interopRequireWildcard(require('./module')));
}
```

Sources: [test/imports-test.ts:1126-1136](), [test/imports-test.ts:1156-1174](), [src/transformers/CJSImportTransformer.ts:124-145]()

## Optional Chaining & Nullish Coalescing Transformation

The `OptionalChainingNullishTransformer` converts optional chaining (`?.`) and nullish coalescing (`??`) operators to equivalent code that works in environments that don't support these features.

```mermaid
flowchart TD
    input["Code with ?. and ??"] --> processor["TokenProcessor"]
    processor --> detect["Detect Operators"]
    detect --> transform["Transform to Helper Functions"]
    transform --> inject["Inject Helper Code"]
    inject --> output["Compatible JavaScript"]
```

### Optional Chaining Transformation

Optional chaining is transformed using helper functions:

```javascript
const value = obj?.prop?.method?.();
```

Becomes:
```javascript
const _optionalChain = (ops) => { /* implementation */ };
const value = _optionalChain([obj, 'optionalAccess', _ => _.prop, 
  'optionalAccess', _ => _.method, 'optionalCall', _ => _()]);
```

Sources: [test/sucrase-test.ts:917-935](), [src/TokenProcessor.ts:268-284]()

### Nullish Coalescing Transformation

Nullish coalescing is also transformed with helper functions:

```javascript
const value = a ?? b;
```

Becomes:
```javascript
const _nullishCoalesce = (a, b) => a != null ? a : b();
const value = _nullishCoalesce(a, () => ( b));
```

The helpers ensure correct behavior even with falsy values that aren't `null` or `undefined`:

```javascript
[undefined ?? 7, null ?? 7, 0 ?? 7, false ?? 7, '' ?? 7]
```

Correctly evaluates to:
```javascript
[7, 7, 0, false, ""]
```

Sources: [test/sucrase-test.ts:936-950](), [src/TokenProcessor.ts:268-278]()

## Enabling Transformations

Transformations can be enabled by specifying them in the `transforms` array when using Sucrase:

```javascript
const {transform} = require('sucrase');

const result = transform(code, {
  transforms: ['typescript', 'jsx', 'imports'],
  // Additional options can be specified
});
```

Available transformations:
- `typescript`: Remove TypeScript syntax
- `flow`: Remove Flow syntax
- `jsx`: Transform JSX to function calls
- `imports`: Transform ES modules to CommonJS
- `react-hot-loader`: Add React Hot Loader support

Additional options can control specific behavior, such as:
- `jsxRuntime`: "classic" or "automatic" (React 17+)
- `production`: Whether to include development-only code
- `jsxImportSource`: Import source for automatic JSX runtime
- `preserveDynamicImport`: Whether to keep import() expressions intact

Sources: [src/transformers/RootTransformer.ts:38-133](), [test/jsx-test.ts:21-46]()

---


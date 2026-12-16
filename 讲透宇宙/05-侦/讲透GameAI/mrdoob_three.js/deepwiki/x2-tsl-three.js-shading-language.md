<!-- source: DeepWiki mcp.deepwiki.com · repo mrdoob/three.js · extra page TSL — Three.js Shading Language · fetched 2026-11-12 -->

# TSL — Three.js Shading Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/capabilities/WebGL.js
- examples/jsm/capabilities/WebGPU.js
- src/Three.TSL.js
- src/materials/nodes/NodeMaterial.js
- src/nodes/Nodes.js
- src/nodes/TSL.js
- src/nodes/accessors/BufferAttributeNode.js
- src/nodes/accessors/Position.js
- src/nodes/accessors/ReferenceBaseNode.js
- src/nodes/accessors/ReferenceElementNode.js
- src/nodes/accessors/ReferenceNode.js
- src/nodes/accessors/StorageBufferNode.js
- src/nodes/accessors/UniformArrayNode.js
- src/nodes/accessors/UserDataNode.js
- src/nodes/accessors/VertexColorNode.js
- src/nodes/code/CodeNode.js
- src/nodes/code/ExpressionNode.js
- src/nodes/code/FunctionCallNode.js
- src/nodes/code/FunctionNode.js
- src/nodes/core/AssignNode.js
- src/nodes/core/AttributeNode.js
- src/nodes/core/BypassNode.js
- src/nodes/core/IndexNode.js
- src/nodes/core/InputNode.js
- src/nodes/core/InspectorNode.js
- src/nodes/core/IsolateNode.js
- src/nodes/core/MRTNode.js
- src/nodes/core/Node.js
- src/nodes/core/NodeAttribute.js
- src/nodes/core/NodeBuilder.js
- src/nodes/core/NodeFunction.js
- src/nodes/core/NodeParser.js
- src/nodes/core/OutputStructNode.js
- src/nodes/core/StackNode.js
- src/nodes/core/TempNode.js
- src/nodes/core/UniformNode.js
- src/nodes/core/VarNode.js
- src/nodes/core/VaryingNode.js
- src/nodes/core/constants.js
- src/nodes/math/ConditionalNode.js
- src/nodes/math/MathNode.js
- src/nodes/math/OperatorNode.js
- src/nodes/parsers/GLSLNodeFunction.js
- src/nodes/parsers/GLSLNodeParser.js
- src/nodes/tsl/TSLBase.js
- src/nodes/tsl/TSLCore.js
- src/nodes/utils/DebugNode.js
- src/nodes/utils/LoopNode.js
- src/renderers/common/Color4.js
- src/renderers/webgpu/nodes/WGSLNodeFunction.js
- src/renderers/webgpu/nodes/WGSLNodeParser.js
- test/unit/tsl/cases.js
- test/unit/tsl/code.js
- test/unit/tsl/reference.glsl
- test/unit/tsl/reference.wgsl

</details>



The Three.js Shading Language (TSL) is a JavaScript-based node system designed for composing shaders programmatically within Three.js `[src/Three.TSL.js:1-3]`, `[src/nodes/TSL.js:1-57]()`. It abstracts the complexity of raw shader programming by enabling developers to create complex procedural shader graphs, compute pipelines, and post-processing passes through declarative node compositions. These node graphs compile transparently into target shading languages optimized for the rendering backend, including WebGPU Shading Language (WGSL) and GLSL for WebGL.

TSL is tightly integrated into Three.js’s node material system (`[src/materials/nodes/NodeMaterial.js:34-194]()`), offering a rich set of core nodes, math operations, accessor nodes, and utility functions that facilitate modern GPU shader authoring workflows.

Sources: `[src/Three.TSL.js:1-3]()`, `[src/nodes/TSL.js:1-57]()`, `[src/materials/nodes/NodeMaterial.js:34-194]()`


---

## 1. Core Architecture: `Node` & `TSLCore`

### Base `Node` Class

At the foundation of TSL lies the versatile `Node` class defined in `[src/nodes/core/Node.js:18-299]()`. It is an event dispatcher that represents a single node in the shading graph with a defined type (e.g., `float`, `vec3`) and versioning for change tracking. Nodes expose lifecycle hooks for updates (`update`, `updateBefore`, `updateAfter`) and can signal rebuilds by incrementing their version.

The `Node` class supports features essential for shader node graphs:
- Unique IDs and UUIDs for identity (`[src/nodes/core/Node.js:147-153]`, `[src/nodes/core/Node.js:206-216]()`).
- Update semantics via `onUpdate()`, `onFrameUpdate()`, and `onRenderUpdate()` (`[src/nodes/core/Node.js:237-283]()`).
- Cache keys and versioning for efficient reuse (`[src/nodes/core/Node.js:72-78]`, `[src/nodes/core/Node.js:120-144]()`).
- Stack traces to aid debugging shader compilation (`[src/nodes/core/Node.js:154-166]()`).

### TSLCore Extensions & Prototype Enrichment

`TSLCore` (`[src/nodes/tsl/TSLCore.js:1-210]()`) extends the prototype of `Node` dynamically at runtime with expressive syntax features typically reserved for standalone shading languages:
- **Method Chaining**: Via `addMethodChaining(name, nodeElement)` (`[src/nodes/tsl/TSLCore.js:20-57]()`), functions like `add()`, `mul()`, or user-defined semantic operations become chainable methods on nodes, enabling natural shader expression composition.
- **Swizzling**: Properties like `.xyz`, `.rgba`, `.stpq` and their multi-component versions (up to 4 components) are automatically defined for vectors to generate `SplitNode` subnodes that extract component subsets (`[src/nodes/tsl/TSLCore.js:106-210]()`).
- **Array Element Access**: Numeric indices `[0..31]` are added for vector/array nodes, routing to `ArrayElementNode` (`[src/nodes/tsl/TSLCore.js:214-246]()`).
- **Assignment Support**: The `Node.prototype.assign()` method interacts with the current method `StackNode` for statement tracking or falls back with runtime errors if context is missing (`[src/nodes/tsl/TSLCore.js:62-86]()`).

```mermaid
graph TD
  NodeBase["Node"]
  TSLCoreExtension["TSLCore"]
  MethodChaining["addMethodChaining"]
  Swizzling["setProtoSwizzle"]
  Assignment["assign"]

  NodeBase --> TSLCoreExtension
  TSLCoreExtension --> MethodChaining
  TSLCoreExtension --> Swizzling
  TSLCoreExtension --> Assignment
```
*Diagram 1: Mapping from architectural system concepts to `Node` and `TSLCore` code entities (`[src/nodes/core/Node.js:18-299]`, `[src/nodes/tsl/TSLCore.js:1-210]`).*

Sources: `[src/nodes/core/Node.js:18-299]`, `[src/nodes/tsl/TSLCore.js:1-210]()`


---

## 2. Math, Operators, & Expressions

### `MathNode`

Mathematical expressions in TSL utilize the `MathNode` class (`[src/nodes/math/MathNode.js:17-94]()`) which maps common GPU shader math functions like `sin`, `cos`, `normalize`, `dot`, `mix`, and `clamp`. `MathNode` supports one to three inputs, resolving the output type based on input types and promoting scalars to vectors when appropriate (`[src/nodes/math/MathNode.js:102-138]()`).

`MathNode` handles special method variants such as `ONE_MINUS`, `RECIPROCAL`, `DIFFERENCE`, and coordinate system-specific logic (`[src/nodes/math/MathNode.js:174-213]()`).

### `OperatorNode`

`OperatorNode` (`[src/nodes/math/OperatorNode.js:21-86]()`) represents arithmetic and logical operators such as `+`, `-`, `*`, `/`, `%`, relational (`==`, `<`), and logical (`&&`, `||`) operators. It implements type inference extensively via `generateNodeType()` (`[src/nodes/math/OperatorNode.js:109-193]()`), determining the largest component size or matrix/vector dimensionality involved to assign a suitable output node type.

```mermaid
graph TD
  OpNode["OperatorNode"]
  TypeInf["generateNodeType"]
  MatrixCheck["Matrix Operation Inspection"]
  ComponentPromotion["Component Promotion"]
  
  OpNode --> TypeInf
  TypeInf --> MatrixCheck
  TypeInf --> ComponentPromotion
```
*Diagram 2: Operator type inference architecture bridging `OperatorNode` to type resolution logic (`[src/nodes/math/OperatorNode.js:21-193]`).*

Sources: `[src/nodes/math/MathNode.js:17-213]`, `[src/nodes/math/OperatorNode.js:21-193]()`


---

## 3. Control Flow & Stack-Based Operations

Imperative shading programming requires explicit control flow support. Since TSL nodes represent dataflow graphs, control flow constructs are handled by specialized nodes.

### `StackNode`

`StackNode` (`[src/nodes/core/StackNode.js:13-96]()`) implements block scoping, statement ordering, and constructs like `If`, `ElseIf`, `Else`, `Switch`, and `Case` (`[src/nodes/core/StackNode.js:196-291]()`). It allows grouping of nodes into sequential blocks (`[src/nodes/core/StackNode.js:131-187]()`) and manages symbolic stack frames during shader generation.

### `LoopNode`

Loops are encapsulated by `LoopNode` (`[src/nodes/utils/LoopNode.js:42-60]()`) which manages iteration bounds, loop conditions, and encapsulates logical `break` and `continue` functionality across standard counted loops or `while`-style conditional loops (`[src/nodes/utils/LoopNode.js:133-286]()`).

```js
Loop( 10, ( { i } ) => {
    // Loop body statements
});
```

Sources: `[src/nodes/core/StackNode.js:13-291]`, `[src/nodes/utils/LoopNode.js:42-286]()`


---

## 4. Accessors, Material Integration, & Uniform Buffers

TSL integrates with engine data seamlessly via accessor nodes that bind Three.js objects, camera parameters, geometry attributes, textures, and material states into shader code.

### Notable Accessor Nodes
- **Normals**: `normalLocal`, `normalView`, and `normalWorld` provide geometry normal vectors in different coordinate spaces.
- **`ReferenceNode`**: Represents references to uniform or varying system properties, allowing shader variables to bind to runtime engine data.
- **`UniformArrayNode`**: Manages uniform arrays with correct GPU layout padding, vital for passing bulk uniform data efficiently.
- **Screen Metrics**: `ScreenNode` provides screen coordinate information like UVs, size, and viewport rectangles for post-process effects.
- **Textures**: `TextureNode` represents sampled textures with support for UVs, mipmap bias, comparison samplers, array textures, and automatic UV matrix updates.

Sources: `[src/nodes/accessors/TextureNode.js]`, `[src/nodes/accessors/ReferenceNode.js]`, `[src/nodes/accessors/UniformArrayNode.js]`


---

## 5. MaterialX & Procedural Nodes Integration

TSL supports the MaterialX shading language standard by exposing nodes defined in `[src/nodes/materialx/MaterialXNodes.js]` (`[src/nodes/TSL.js:161-163]()`). This includes a variety of procedural and color adjustment nodes that provide composable color transforms, noise functions, range remapping, and texture handling, enabling physically based rendering and material authoring workflows consistent with industry standards.

Sources: `[src/nodes/TSL.js:161-163]`


---

## 6. Node Utilities & Type/Memory Management

Fundamental utility functions manage hashing, type conversions, and GPU memory layout rules essential for shader graph compilation.
- **Hashing Algorithms**: `hashString()` and `hashArray()` implement efficient hashing, caching shader node results and aiding uniform buffer deduplication.
- **Memory Alignment**: Functions compute uniform data size and alignment according to std140/std430 or WGSL UBO layout rules.
- **Typed Array Mapping**: `getTypedArrayFromType()` provides the typed array constructor that corresponds to a node or uniform type, bridging JS data to GPU buffers.

Sources: `[src/nodes/core/NodeUtils.js]`


---

## 7. Compilation Pipeline & Graph Translation (WGSL / GLSL)

The core compilation system transforms TSL node graphs into backend shader code using modular builders.

### `NodeBuilder`

`NodeBuilder` (`[src/nodes/core/NodeBuilder.js:95-278]()`) orchestrates the multi-stage build process for a given `Object3D` and material. It manages node discovery, dependency analysis, update ordering, sequential node lists, source code generation hooks, uniform/attribute management, and state/observer integration (`[src/nodes/core/NodeBuilder.js:104-278]()`).

### WGSL & GLSL Builders

Subclasses like `WGSLNodeBuilder` and `GLSLNodeBuilder` map TSL nodes to target shading languages, handling precision qualifiers, vector/matrix types, storage buffers, uniform groups, and texture samplers.

```mermaid
graph TD
  TSLGraph["TSL Node Graph"]
  NodeBuilder["NodeBuilder"]
  WGSLBuilder["WGSLNodeBuilder"]
  GLSLBuilder["GLSLNodeBuilder"]
  WGSLOutput["WGSL Shader"]
  GLSLOutput["GLSL Shader"]

  TSLGraph --> NodeBuilder
  NodeBuilder --> WGSLBuilder
  NodeBuilder --> GLSLBuilder
  WGSLBuilder --> WGSLOutput
  GLSLBuilder --> GLSLOutput
```
*Diagram 3: Compilation pipeline mapping `NodeBuilder` implementations to WGSL and GLSL shader outputs (`[src/nodes/core/NodeBuilder.js:95-278]`).*

Sources: `[src/nodes/core/NodeBuilder.js:95-278]()`

---

# Summary

TSL provides a comprehensive node-based shader programming framework in Three.js, integrating:
- A strongly-typed base `Node` class enriched by dynamic `TSLCore` prototype extensions.
- Rich math and operator nodes for shader computations.
- Control flow support through stack and loop nodes enabling imperative-style programming.
- Accessor nodes tightly coupled to Three.js scene, material, and geometry data.
- Utilities for memory layout, hashing, and type inference.
- An extensible compilation pipeline targeting modern shading languages WGSL and GLSL.

# References

- `[src/Three.TSL.js:1-3]()`
- `[src/nodes/TSL.js:1-57]()`
- `[src/nodes/core/Node.js:18-299]()`
- `[src/nodes/tsl/TSLCore.js:1-210]()`
- `[src/nodes/math/MathNode.js:17-94]()`
- `[src/nodes/math/OperatorNode.js:21-86]()`
- `[src/nodes/core/StackNode.js:13-96]()`
- `[src/nodes/utils/LoopNode.js:42-60]()`
- `[src/nodes/core/NodeBuilder.js:95-278]()`
- `[src/materials/nodes/NodeMaterial.js:34-194]()`

---


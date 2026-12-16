<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/DirectXTK · extra page Geometric Primitives · fetched 2026-11-12 -->

# Geometric Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/CommonStates.h
- Inc/GeometricPrimitive.h
- Inc/Model.h
- Inc/PrimitiveBatch.h
- Inc/SpriteBatch.h
- Inc/SpriteFont.h
- Inc/VertexTypes.h
- Src/GeometricPrimitive.cpp
- Src/Geometry.cpp
- Src/Model.cpp
- Src/PrimitiveBatch.cpp
- Src/SharedResourcePool.h
- Src/SpriteBatch.cpp
- Src/SpriteFont.cpp

</details>



The Geometric Primitives system in DirectXTK provides two complementary approaches for 3D geometry rendering: **GeometricPrimitive** for pre-defined shapes and **PrimitiveBatch** for custom dynamic geometry. This system enables efficient creation and rendering of both standard 3D objects (cubes, spheres, cylinders) and custom vertex-based geometry with minimal setup.

**GeometricPrimitive** offers factory methods for common 3D shapes with optimized vertex buffers, while **PrimitiveBatch** provides a dynamic batching system for rendering custom geometry with any vertex type. Together, these components support debugging visualization, prototyping, and creating both simple and complex 3D scenes.

## Core Architecture

The Geometric Primitives system consists of two main components: **GeometricPrimitive** for pre-defined shapes with static geometry, and **PrimitiveBatch** for dynamic custom geometry batching.

#### System Overview

```mermaid
graph TD
    subgraph "Geometric Primitives System"
        GP["GeometricPrimitive<br/>Static pre-defined shapes"]
        PB["PrimitiveBatch&lt;TVertex&gt;<br/>Dynamic custom geometry"]
        
        subgraph "GeometricPrimitive Components"
            GPImpl["GeometricPrimitive::Impl"]
            SR["SharedResources"]
            VB1["Static VertexBuffer"]
            IB1["Static IndexBuffer"]
        end
        
        subgraph "PrimitiveBatch Components"
            PBImpl["PrimitiveBatchBase::Impl"]
            VB2["Dynamic VertexBuffer"]
            IB2["Dynamic IndexBuffer"]
        end
        
        GP --> GPImpl
        GPImpl --> SR
        GPImpl --> VB1
        GPImpl --> IB1
        
        PB --> PBImpl
        PBImpl --> VB2
        PBImpl --> IB2
    end
```

#### GeometricPrimitive Class Structure

```mermaid
classDiagram
    class GeometricPrimitive {
        +Draw(world, view, projection, color, texture, wireframe)
        +Draw(effect, inputLayout, alpha, wireframe)
        +DrawInstanced(effect, inputLayout, instanceCount, alpha, wireframe)
        +CreateInputLayout(effect, inputLayout)
        +static CreateCube(deviceContext, size, rhcoords)
        +static CreateSphere(deviceContext, diameter, tessellation, rhcoords)
        +static CreateCustom(deviceContext, vertices, indices)
    }
    
    class "GeometricPrimitive::Impl" {
        -mVertexBuffer: ComPtr&lt;ID3D11Buffer&gt;
        -mIndexBuffer: ComPtr&lt;ID3D11Buffer&gt;
        -mIndexCount: UINT
        -mResources: shared_ptr&lt;SharedResources&gt;
        +Initialize(deviceContext, vertices, indices)
        +Draw(world, view, projection, color, texture, wireframe)
    }
    
    class "SharedResources" {
        -mDeviceContext: ComPtr&lt;ID3D11DeviceContext&gt;
        -effect: unique_ptr&lt;BasicEffect&gt;
        -inputLayoutTextured: ComPtr&lt;ID3D11InputLayout&gt;
        -inputLayoutUntextured: ComPtr&lt;ID3D11InputLayout&gt;
        -stateObjects: unique_ptr&lt;CommonStates&gt;
        +PrepareForRendering(alpha, wireframe)
    }
    
    GeometricPrimitive *-- "GeometricPrimitive::Impl"
    "GeometricPrimitive::Impl" *-- "SharedResources"
```

#### PrimitiveBatch Class Structure

```mermaid
classDiagram
    class "PrimitiveBatch&lt;TVertex&gt;" {
        +Draw(topology, vertices, vertexCount)
        +DrawIndexed(topology, indices, indexCount, vertices, vertexCount)
        +DrawLine(v1, v2)
        +DrawTriangle(v1, v2, v3)
        +DrawQuad(v1, v2, v3, v4)
        +Begin()
        +End()
    }
    
    class "PrimitiveBatchBase" {
        +Begin()
        +End()
        #Draw(topology, isIndexed, indices, indexCount, vertexCount, pMappedVertices)
    }
    
    class "PrimitiveBatchBase::Impl" {
        -mDeviceContext: ComPtr&lt;ID3D11DeviceContext&gt;
        -mIndexBuffer: ComPtr&lt;ID3D11Buffer&gt;
        -mVertexBuffer: ComPtr&lt;ID3D11Buffer&gt;
        -mMaxIndices: size_t
        -mMaxVertices: size_t
        -mVertexSize: size_t
        +Draw(topology, isIndexed, indices, indexCount, vertexCount, pMappedVertices)
        +FlushBatch()
    }
    
    "PrimitiveBatch&lt;TVertex&gt;" --|> "PrimitiveBatchBase"
    "PrimitiveBatchBase" *-- "PrimitiveBatchBase::Impl"
```

Sources: [Inc/GeometricPrimitive.h:47-218](), [Src/GeometricPrimitive.cpp:24-85](), [Inc/PrimitiveBatch.h:49-177](), [Src/PrimitiveBatch.cpp:22-184]()

## Available Primitive Types

The system provides factory methods to create a variety of geometric shapes:

```mermaid
graph TD
    subgraph "GeometricPrimitive Factory Methods"
        Cube["CreateCube()\nA unit cube with equal dimensions"]
        Box["CreateBox()\nA box with custom width/height/depth"]
        Sphere["CreateSphere()\nSphere using latitude/longitude divisions"]
        GeoSphere["CreateGeoSphere()\nGeodetic sphere from subdivided icosahedron"]
        Cylinder["CreateCylinder()\nCylinder with caps"]
        Cone["CreateCone()\nCone with a cap"]
        Torus["CreateTorus()\nTorus (donut shape)"]
        Tetrahedron["CreateTetrahedron()\n4-sided platonic solid"]
        Octahedron["CreateOctahedron()\n8-sided platonic solid"]
        Dodecahedron["CreateDodecahedron()\n12-sided platonic solid"]
        Icosahedron["CreateIcosahedron()\n20-sided platonic solid"]
        Teapot["CreateTeapot()\nUtah teapot"]
        Custom["CreateCustom()\nCustom vertex and index data"]
    end
```

Sources: [Inc/GeometricPrimitive.h:62-113](), [Src/GeometricPrimitive.cpp:417-847]()

## Creation and Rendering Process

The following diagram illustrates how geometric primitives are created and rendered:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GP as "GeometricPrimitive"
    participant Impl as "GeometricPrimitive::Impl"
    participant Compute as "Geometry Computation"
    participant D3D as "ID3D11DeviceContext"
    
    App->>GP: CreateSphere(deviceContext, diameter, tessellation)
    GP->>Compute: ComputeSphere(vertices, indices, parameters)
    Compute-->>GP: Return vertex and index collections
    GP->>Impl: Initialize(deviceContext, vertices, indices)
    Impl->>D3D: CreateBuffer(vertices) -> mVertexBuffer
    Impl->>D3D: CreateBuffer(indices) -> mIndexBuffer
    
    Note over App,D3D: Later, during rendering
    
    App->>GP: Draw(world, view, projection, color, texture)
    GP->>Impl: Draw(world, view, projection, color, texture)
    Impl->>D3D: SetBlendState, SetDepthStencilState, SetRasterizerState
    Impl->>D3D: IASetVertexBuffers(mVertexBuffer)
    Impl->>D3D: IASetIndexBuffer(mIndexBuffer)
    Impl->>D3D: IASetPrimitiveTopology(TRIANGLELIST)
    Impl->>D3D: DrawIndexed(mIndexCount)
```

Sources: [Src/GeometricPrimitive.cpp:160-186](), [Src/GeometricPrimitive.cpp:189-226]()

## Vertex Structures

The two systems use different approaches to vertex data:

#### GeometricPrimitive Vertex Type

`GeometricPrimitive` uses a fixed `VertexPositionNormalTexture` structure:

| Component | Type | Description |
|-----------|------|-------------|
| Position  | XMFLOAT3 | 3D position of the vertex |
| Normal    | XMFLOAT3 | Surface normal vector |
| TextureCoordinate | XMFLOAT2 | UV texture coordinates |

#### PrimitiveBatch Vertex Types

`PrimitiveBatch<TVertex>` is templated and supports any vertex type, including:

| Vertex Type | Components | Use Case |
|-------------|------------|----------|
| `VertexPositionColor` | Position + Color | Colored lines/shapes |
| `VertexPositionTexture` | Position + Texture coordinates | Textured geometry |
| `VertexPositionNormalTexture` | Position + Normal + Texture | Lit textured geometry |
| Custom vertex types | User-defined | Specialized rendering needs |

Sources: [Inc/GeometricPrimitive.h:56](), [Inc/VertexTypes.h:279-310](), [Inc/PrimitiveBatch.h:86-97]()

## Parameters and Customization

Most primitive factory methods accept the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| deviceContext | ID3D11DeviceContext* | DirectX device context for resource creation |
| size/diameter/height | float | Dimensions of the primitive |
| tessellation | size_t | Level of detail for curved surfaces (more divisions) |
| rhcoords | bool | True for right-handed coordinates, false for left-handed |
| invertn | bool | Invert normals (for drawing interior of shapes) |

Sources: [Inc/GeometricPrimitive.h:62-113]()

## Drawing Methods

### GeometricPrimitive Drawing

The `GeometricPrimitive` class provides several drawing methods for static geometry:

1. **Basic drawing with built-in effect:**
   ```cpp
   void Draw(
       FXMMATRIX world,
       CXMMATRIX view, 
       CXMMATRIX projection,
       FXMVECTOR color = Colors::White,
       ID3D11ShaderResourceView* texture = nullptr,
       bool wireframe = false,
       std::function<void()> setCustomState = nullptr
   );
   ```

2. **Drawing with a custom effect:**
   ```cpp
   void Draw(
       IEffect* effect,
       ID3D11InputLayout* inputLayout,
       bool alpha = false, 
       bool wireframe = false,
       std::function<void()> setCustomState = nullptr
   );
   ```

3. **Instanced drawing:**
   ```cpp
   void DrawInstanced(
       IEffect* effect,
       ID3D11InputLayout* inputLayout,
       uint32_t instanceCount,
       bool alpha = false, 
       bool wireframe = false,
       uint32_t startInstanceLocation = 0,
       std::function<void()> setCustomState = nullptr
   );
   ```

### PrimitiveBatch Drawing

The `PrimitiveBatch` class provides methods for dynamic custom geometry:

1. **Batch drawing methods:**
   ```cpp
   void Draw(
       D3D11_PRIMITIVE_TOPOLOGY topology,
       TVertex const* vertices, 
       size_t vertexCount
   );
   
   void DrawIndexed(
       D3D11_PRIMITIVE_TOPOLOGY topology,
       uint16_t const* indices, 
       size_t indexCount,
       TVertex const* vertices, 
       size_t vertexCount
   );
   ```

2. **Convenience methods:**
   ```cpp
   void DrawLine(TVertex const& v1, TVertex const& v2);
   void DrawTriangle(TVertex const& v1, TVertex const& v2, TVertex const& v3);
   void DrawQuad(TVertex const& v1, TVertex const& v2, TVertex const& v3, TVertex const& v4);
   ```

3. **Batch control:**
   ```cpp
   void Begin();  // Start a batch
   void End();    // Flush and end the batch
   ```

Sources: [Inc/GeometricPrimitive.h:176-197](), [Src/GeometricPrimitive.cpp:189-318](), [Inc/PrimitiveBatch.h:105-176](), [Src/PrimitiveBatch.cpp:187-230]()

## Resource Management

Both systems use different resource management strategies optimized for their use cases:

#### GeometricPrimitive Resource Management

```mermaid
graph TD
    subgraph "GeometricPrimitive Resources"
        GP["GeometricPrimitive"]
        SR["SharedResources"]
        SRP["SharedResourcePool"]
        
        GP -->|owns| VB1["Static VertexBuffer"]
        GP -->|owns| IB1["Static IndexBuffer"]
        GP -->|references| SR
        
        SR -->|owns| "BasicEffect"
        SR -->|owns| "CommonStates"
        SR -->|owns| "InputLayout"
        
        SRP -->|manages| SR
        SRP -.->|one per device context| "DeviceContext"
    end
```

#### PrimitiveBatch Resource Management

```mermaid
graph TD
    subgraph "PrimitiveBatch Resources"
        PB["PrimitiveBatch"]
        PBImpl["PrimitiveBatchBase::Impl"]
        
        PB --> PBImpl
        PBImpl -->|owns| VB2["Dynamic VertexBuffer"]
        PBImpl -->|owns| IB2["Dynamic IndexBuffer"]
        PBImpl -->|uses| DC["ID3D11DeviceContext"]
        
        VB2 -.->|D3D11_USAGE_DYNAMIC| "CPU Write Access"
        IB2 -.->|D3D11_USAGE_DYNAMIC| "CPU Write Access"
    end
```

**Key Differences:**
- **GeometricPrimitive**: Static buffers with shared effects and state objects via `SharedResourcePool`
- **PrimitiveBatch**: Dynamic buffers per instance with direct device context usage
- **GeometricPrimitive**: Optimized for repeated rendering of the same geometry
- **PrimitiveBatch**: Optimized for dynamic geometry that changes every frame

Sources: [Src/GeometricPrimitive.cpp:85-121](), [Src/SharedResourcePool.h:22-110](), [Src/PrimitiveBatch.cpp:115-184]()

## Integration with DirectXTK

Geometric Primitives integrate with other DirectXTK components:

```mermaid
graph TD
    subgraph "DirectXTK System Integration"
        GP["GeometricPrimitive"]
        
        IEffect["IEffect Interface"]
        BasicEffect["BasicEffect"]
        VertexTypes["VertexPositionNormalTexture"]
        CommonStates["CommonStates"]
        BufferHelpers["BufferHelpers"]
        
        GP -->|implements drawing with| IEffect
        GP -->|uses by default| BasicEffect
        GP -->|uses| VertexTypes
        GP -->|uses| CommonStates
        GP -->|uses| BufferHelpers
    end
```

- Uses `IEffect` for shader abstraction
- Uses `BasicEffect` as the default effect for rendering
- Uses `VertexPositionNormalTexture` for storing geometry data
- Uses `CommonStates` for standard DirectX state objects
- Uses `BufferHelpers` for creating vertex and index buffers

Sources: [Src/GeometricPrimitive.cpp:11-18](), [Inc/GeometricPrimitive.h:12-19]()

## Usage Examples

### GeometricPrimitive Examples

#### Basic Usage
```cpp
// Create a sphere
auto sphere = GeometricPrimitive::CreateSphere(deviceContext);

// In your render loop
sphere->Draw(worldMatrix, viewMatrix, projectionMatrix, Colors::White);
```

#### Custom Effect
```cpp
// Create a cube
auto cube = GeometricPrimitive::CreateCube(deviceContext);

// Create and setup a custom effect
auto effect = std::make_shared<BasicEffect>(device);
effect->EnableDefaultLighting();
effect->SetTextureEnabled(true);
effect->SetTexture(textureSRV);

// Create input layout for the effect
ComPtr<ID3D11InputLayout> inputLayout;
cube->CreateInputLayout(effect.get(), inputLayout.GetAddressOf());

// Draw with custom effect
cube->Draw(effect.get(), inputLayout.Get(), false, false);
```

#### Instanced Rendering
```cpp
// Create a primitive
auto cylinder = GeometricPrimitive::CreateCylinder(deviceContext);

// Draw multiple instances
cylinder->DrawInstanced(
    effect.get(),
    inputLayout.Get(),
    100,  // 100 instances
    false,  // not using alpha blending
    false   // not wireframe
);
```

### PrimitiveBatch Examples

#### Basic Dynamic Geometry
```cpp
// Create a batch for colored vertices
PrimitiveBatch<VertexPositionColor> batch(deviceContext);

// Prepare vertex data
VertexPositionColor vertices[] = {
    { XMFLOAT3(-1, -1, 0), XMFLOAT4(1, 0, 0, 1) },  // Red
    { XMFLOAT3( 1, -1, 0), XMFLOAT4(0, 1, 0, 1) },  // Green
    { XMFLOAT3( 0,  1, 0), XMFLOAT4(0, 0, 1, 1) }   // Blue
};

// In your render loop
batch.Begin();
batch.Draw(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST, vertices, 3);
batch.End();
```

#### Convenience Methods
```cpp
PrimitiveBatch<VertexPositionColor> batch(deviceContext);

VertexPositionColor v1(XMFLOAT3(-1, 0, 0), XMFLOAT4(1, 0, 0, 1));
VertexPositionColor v2(XMFLOAT3( 1, 0, 0), XMFLOAT4(0, 1, 0, 1));

batch.Begin();
batch.DrawLine(v1, v2);  // Draw a line
batch.End();
```

#### Indexed Drawing
```cpp
PrimitiveBatch<VertexPositionColor> batch(deviceContext);

VertexPositionColor vertices[4] = { /* quad vertices */ };
uint16_t indices[] = { 0, 1, 2, 0, 2, 3 };

batch.Begin();
batch.DrawIndexed(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST, 
                  indices, 6, vertices, 4);
batch.End();
```

## Performance Considerations

### GeometricPrimitive Performance
- Use appropriate tessellation values - higher values give smoother curves but more geometry
- Use instanced rendering when drawing multiple copies of the same primitive
- Resources are efficiently pooled per device context to avoid redundant allocations
- Static geometry is optimized for repeated rendering with minimal CPU overhead

### PrimitiveBatch Performance
- Batch multiple primitives between `Begin()` and `End()` calls to reduce draw calls
- Default batch size is 2048 vertices - adjust constructor parameters for larger batches
- Use appropriate primitive topologies (`TRIANGLELIST`, `LINELIST`) for efficient batching
- Dynamic buffer mapping has CPU overhead - avoid for static geometry

### Choosing Between Systems
- **Use GeometricPrimitive** for: Static shapes, repeated rendering, standard 3D objects
- **Use PrimitiveBatch** for: Dynamic geometry, custom vertex formats, debug visualization, procedural content

Sources: [Src/GeometricPrimitive.cpp:92-121](), [Inc/PrimitiveBatch.h:89-97](), [Src/PrimitiveBatch.cpp:115-184]()

## Related Components

- For sprite (2D) rendering, see [SpriteBatch and SpriteFont](#2.2.1)
- For custom dynamic geometry, see [PrimitiveBatch](#5.3)
- For loading model files, see [Model Loading and Rendering](#2.4)
- For effects used in rendering, see [Effects System](#2.3)

Sources: [Inc/GeometricPrimitive.h:47-218](), [Src/GeometricPrimitive.cpp:24-85]()

---


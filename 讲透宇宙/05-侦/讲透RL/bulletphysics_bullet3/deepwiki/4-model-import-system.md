<!-- source: DeepWiki mcp.deepwiki.com · repo bulletphysics/bullet3 · page 4 Model Import System · fetched 2026-11-13 -->

# Model Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extras/obj2sdf/obj2sdf.cpp](Extras/obj2sdf/obj2sdf.cpp)
- [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp](examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp)
- [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.h](examples/Importers/ImportMJCFDemo/BulletMJCFImporter.h)
- [examples/Importers/ImportMJCFDemo/ImportMJCFSetup.cpp](examples/Importers/ImportMJCFDemo/ImportMJCFSetup.cpp)
- [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp](examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp)
- [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.h](examples/Importers/ImportMeshUtility/b3ImportMeshUtility.h)
- [examples/Importers/ImportObjDemo/ImportObjExample.cpp](examples/Importers/ImportObjDemo/ImportObjExample.cpp)
- [examples/Importers/ImportObjDemo/LoadMeshFromObj.cpp](examples/Importers/ImportObjDemo/LoadMeshFromObj.cpp)
- [examples/Importers/ImportObjDemo/LoadMeshFromObj.h](examples/Importers/ImportObjDemo/LoadMeshFromObj.h)
- [examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.cpp](examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.cpp)
- [examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.h](examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.h)
- [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp](examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp)
- [examples/Importers/ImportURDFDemo/BulletUrdfImporter.h](examples/Importers/ImportURDFDemo/BulletUrdfImporter.h)
- [examples/Importers/ImportURDFDemo/URDF2Bullet.cpp](examples/Importers/ImportURDFDemo/URDF2Bullet.cpp)
- [examples/Importers/ImportURDFDemo/URDF2Bullet.h](examples/Importers/ImportURDFDemo/URDF2Bullet.h)
- [examples/Importers/ImportURDFDemo/URDFImporterInterface.h](examples/Importers/ImportURDFDemo/URDFImporterInterface.h)
- [examples/Importers/ImportURDFDemo/URDFJointTypes.h](examples/Importers/ImportURDFDemo/URDFJointTypes.h)
- [examples/Importers/ImportURDFDemo/UrdfParser.cpp](examples/Importers/ImportURDFDemo/UrdfParser.cpp)
- [examples/Importers/ImportURDFDemo/UrdfParser.h](examples/Importers/ImportURDFDemo/UrdfParser.h)
- [examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.cpp](examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.cpp)
- [examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.h](examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.h)
- [examples/Tutorial/Tutorial.cpp](examples/Tutorial/Tutorial.cpp)

</details>



## Purpose and Overview

The Model Import System is responsible for loading and converting physical models from various robotics file formats into the Bullet Physics Engine. This system serves as the critical bridge between standardized model descriptions and Bullet's simulation capabilities, specifically targeting `btMultiBody` and `btRigidBody` representations.

The import system supports the following model formats:
- **URDF** (Universal Robot Description Format)
- **SDF** (Simulation Description Format) 
- **MJCF** (MuJoCo XML Format)
- **Asset Formats**: OBJ, STL, and Collada for visual and collision geometries.

For detailed technical pipelines, see:
- [URDF, SDF, and MJCF Importers](#4.1) for XML parsing and physics conversion.
- [Mesh and Asset Loading](#4.2) for geometry processing and convex decomposition.

## Architecture Overview

The Model Import System follows a layered architecture that separates XML parsing, internal model representation, and physics object creation via the `MultiBodyCreationInterface`.

### Model Import Pipeline
The following diagram illustrates the flow from a raw file to a simulation-ready object in the `btDynamicsWorld`.

```mermaid
flowchart TD
    ModelFile["Model File<br/>(URDF/SDF/MJCF)"] --> ImporterInterface["URDFImporterInterface"]
    ImporterInterface --> |implements| Importers
    
    subgraph Importers["Importers"]
        URDF["BulletURDFImporter"] --> Parser
        MJCF["BulletMJCFImporter"] --> Parser
    end
    
    subgraph Parser["Parser"]
        UrdfParser["UrdfParser"] --> |creates| ModelStructure["UrdfModel/UrdfLink/UrdfJoint"]
    end
    
    ModelStructure --> Converter["URDF2Bullet.cpp"]
    
    Converter --> |calls| CreationInterface["MultiBodyCreationInterface"]
    CreationInterface --> |implements| Creator["MyMultiBodyCreator"]
    
    Creator --> PhysicsObjects
    
    subgraph PhysicsObjects["Bullet Physics Objects"]
        RigidBody["btRigidBody"]
        MultiBody["btMultiBody"]
        CollisionShapes["btCollisionShape"]
        Constraints["btTypedConstraint"]
    end
    
    PhysicsObjects --> World["btDynamicsWorld"]
```
Sources: [examples/Importers/ImportURDFDemo/BulletUrdfImporter.h:17-19](), [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.h:23-25](), [examples/Importers/ImportURDFDemo/URDF2Bullet.h:36-44](), [examples/Importers/ImportURDFDemo/UrdfParser.h:281-338]()

## Core Importer Components

### URDFImporterInterface
The `URDFImporterInterface` defines the common API for all robot model importers. It abstracts the underlying format, providing unified access to hierarchy, inertial properties, and joint limits.

| Method | Description |
| :--- | :--- |
| `loadURDF` | Parses URDF XML files [examples/Importers/ImportURDFDemo/URDFImporterInterface.h:15-15](). |
| `getMassAndInertia` | Retrieves link mass properties [examples/Importers/ImportURDFDemo/URDFImporterInterface.h:48-48](). |
| `getJointInfo` | Extracts kinematics and limits [examples/Importers/ImportURDFDemo/URDFImporterInterface.h:57-57](). |
| `convertLinkCollisionShapes` | Generates Bullet collision shapes [examples/Importers/ImportURDFDemo/URDFImporterInterface.h:85-85](). |

Sources: [examples/Importers/ImportURDFDemo/URDFImporterInterface.h:10-108]()

### BulletURDFImporter & BulletMJCFImporter
These classes implement the interface for their respective formats. 
- `BulletURDFImporter` utilizes `UrdfParser` to handle both URDF and SDF files [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp:135-231]().
- `BulletMJCFImporter` manages MuJoCo-specific features like asset directories and default class properties [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp:178-221]().

Sources: [examples/Importers/ImportURDFDemo/BulletUrdfImporter.h:17-97](), [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.h:23-91]()

## Model Representation and Conversion

### Internal Data Structures
The `UrdfParser` populates an `UrdfModel` structure. This structure is a "Code Entity Space" representation of the XML, allowing Bullet to process the model without re-parsing the file.

```mermaid
classDiagram
    class UrdfModel {
        +string m_name
        +btHashMap m_links
        +btHashMap m_joints
        +UrdfDeformable m_deformable
    }
    class UrdfLink {
        +UrdfInertia m_inertia
        +btArray m_visualArray
        +btArray m_collisionArray
    }
    class UrdfJoint {
        +UrdfJointTypes m_type
        +btTransform m_parentLinkToJointTransform
        +double m_lowerLimit
        +double m_upperLimit
    }
    UrdfModel *-- UrdfLink
    UrdfModel *-- UrdfJoint
    UrdfLink *-- UrdfVisual
    UrdfLink *-- UrdfCollision
```
Sources: [examples/Importers/ImportURDFDemo/UrdfParser.h:147-203](), [examples/Importers/ImportURDFDemo/UrdfParser.h:281-301]()

### The URDF2Bullet Converter
The conversion logic in `URDF2Bullet.cpp` bridges the gap between the `UrdfModel` and the physics engine. It iterates through the link tree [examples/Importers/ImportURDFDemo/URDF2Bullet.cpp:202-230]() and invokes the `MultiBodyCreationInterface` to instantiate objects.

Key flags (`ConvertURDFFlags`) control the conversion:
- `CUF_USE_URDF_INERTIA`: Use file-provided inertia instead of calculating from shape [examples/Importers/ImportURDFDemo/URDFJointTypes.h:85-85]().
- `CUF_USE_MJCF`: Specific handling for MuJoCo models [examples/Importers/ImportURDFDemo/URDFJointTypes.h:86-86]().
- `CUF_MERGE_FIXED_LINKS`: Simplifies the multi-body by merging links connected by fixed joints [examples/Importers/ImportURDFDemo/URDFJointTypes.h:103-103]().

## Mesh and Asset Loading
Collision and visual geometries are often defined in external files (OBJ, STL, DAE). The `b3ImportMeshUtility` serves as the primary entry point for loading these assets.

- **OBJ Loading**: Uses `tiny_obj_loader` to parse Wavefront files [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp:67-75]().
- **Collision Shapes**: The system can generate `btConvexHullShape` for convex meshes or `btBvhTriangleMeshShape` for static/concave environments [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp:700-750]().
- **Convex Decomposition**: For complex concave dynamic objects, Bullet integrates **VHACD** to decompose meshes into sets of convex hulls.

For details, see [Mesh and Asset Loading](#4.2).

Sources: [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp:49-197](), [examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.cpp:34-300]()

## Usage in Example Browser
The `ImportURDFSetup` and `ImportMJCFSetup` classes demonstrate how to use these importers in a standalone application.

```cpp
// Snippet from ImportMJCFSetup.cpp
BulletMJCFImporter importer(m_guiHelper, 0, &fileIO, flags);
if (importer.loadMJCF(m_fileName, &logger)) {
    MyMultiBodyCreator creation(m_guiHelper);
    ConvertURDF2Bullet(importer, creation, rootTrans, m_dynamicsWorld, true, importer.getPathPrefix(), CUF_USE_MJCF);
}
```
Sources: [examples/Importers/ImportMJCFDemo/ImportMJCFSetup.cpp:204-230]()

---


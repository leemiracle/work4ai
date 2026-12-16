<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · page 2 OpenDB Database · fetched 2026-11-19 -->

# OpenDB Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbSta/include/db_sta/dbNetwork.hh](src/dbSta/include/db_sta/dbNetwork.hh)
- [src/dbSta/include/db_sta/dbReadVerilog.hh](src/dbSta/include/db_sta/dbReadVerilog.hh)
- [src/dbSta/src/dbEditHierarchy.cc](src/dbSta/src/dbEditHierarchy.cc)
- [src/dbSta/src/dbEditHierarchy.hh](src/dbSta/src/dbEditHierarchy.hh)
- [src/dbSta/src/dbNetwork.cc](src/dbSta/src/dbNetwork.cc)
- [src/dbSta/src/dbReadVerilog.cc](src/dbSta/src/dbReadVerilog.cc)
- [src/dbSta/src/dbSdcNetwork.cc](src/dbSta/src/dbSdcNetwork.cc)
- [src/dbSta/src/dbSdcNetwork.hh](src/dbSta/src/dbSdcNetwork.hh)
- [src/odb/include/odb/db.h](src/odb/include/odb/db.h)
- [src/odb/include/odb/dbObject.h](src/odb/include/odb/dbObject.h)
- [src/odb/src/codeGenerator/schema.json](src/odb/src/codeGenerator/schema.json)
- [src/odb/src/codeGenerator/schema/chip/dbChip.json](src/odb/src/codeGenerator/schema/chip/dbChip.json)
- [src/odb/src/db/CMakeLists.txt](src/odb/src/db/CMakeLists.txt)
- [src/odb/src/db/dbBTerm.cpp](src/odb/src/db/dbBTerm.cpp)
- [src/odb/src/db/dbBTerm.h](src/odb/src/db/dbBTerm.h)
- [src/odb/src/db/dbBlock.cpp](src/odb/src/db/dbBlock.cpp)
- [src/odb/src/db/dbBlock.h](src/odb/src/db/dbBlock.h)
- [src/odb/src/db/dbChip.cpp](src/odb/src/db/dbChip.cpp)
- [src/odb/src/db/dbChip.h](src/odb/src/db/dbChip.h)
- [src/odb/src/db/dbChipBump.cpp](src/odb/src/db/dbChipBump.cpp)
- [src/odb/src/db/dbDatabase.cpp](src/odb/src/db/dbDatabase.cpp)
- [src/odb/src/db/dbDatabase.h](src/odb/src/db/dbDatabase.h)
- [src/odb/src/db/dbITerm.cpp](src/odb/src/db/dbITerm.cpp)
- [src/odb/src/db/dbInsertBuffer.cpp](src/odb/src/db/dbInsertBuffer.cpp)
- [src/odb/src/db/dbInsertBuffer.h](src/odb/src/db/dbInsertBuffer.h)
- [src/odb/src/db/dbInst.cpp](src/odb/src/db/dbInst.cpp)
- [src/odb/src/db/dbInst.h](src/odb/src/db/dbInst.h)
- [src/odb/src/db/dbModBTerm.cpp](src/odb/src/db/dbModBTerm.cpp)
- [src/odb/src/db/dbModITerm.cpp](src/odb/src/db/dbModITerm.cpp)
- [src/odb/src/db/dbModInst.cpp](src/odb/src/db/dbModInst.cpp)
- [src/odb/src/db/dbModNet.cpp](src/odb/src/db/dbModNet.cpp)
- [src/odb/src/db/dbModule.cpp](src/odb/src/db/dbModule.cpp)
- [src/odb/src/db/dbNet.cpp](src/odb/src/db/dbNet.cpp)
- [src/odb/src/db/dbNet.h](src/odb/src/db/dbNet.h)
- [src/odb/src/db/dbObject.cpp](src/odb/src/db/dbObject.cpp)
- [src/odb/src/db/dbTechLayer.cpp](src/odb/src/db/dbTechLayer.cpp)
- [src/odb/src/db/dbTechLayer.h](src/odb/src/db/dbTechLayer.h)
- [src/odb/test/cpp/TestChips.cpp](src/odb/test/cpp/TestChips.cpp)
- [src/rsz/doc/insert_buffer.md](src/rsz/doc/insert_buffer.md)
- [src/rsz/test/cpp/TestInsertBuffer.cpp](src/rsz/test/cpp/TestInsertBuffer.cpp)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case25_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case28_post.v)
- [src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v](src/rsz/test/cpp/TestInsertBuffer_BeforeLoads_Case30_post.v)

</details>



## Purpose and Scope

OpenDB is the core physical design database for OpenROAD, serving as the central data store for all layout and netlist information. This document covers the database schema, object model, API patterns, and integration points. OpenDB provides persistent storage for design data including instances, nets, pins, wiring, technology rules, and hierarchical module structures.

For information about specific file format I/O (LEF/DEF reading/writing), see [Design I/O and File Formats](#2.3). For timing analysis integration, see [Static Timing Analysis Integration](#3.1).

## Database Architecture Overview

### Container Hierarchy

OpenDB uses a hierarchical container structure where design data is organized into nested scopes:

```mermaid
graph TB
    DB["dbDatabase<br/>_dbDatabase<br/>Top-level container"]
    CHIP["dbChip<br/>_dbChip<br/>Physical design container"]
    BLOCK["dbBlock<br/>_dbBlock<br/>Design block/module"]
    TECH["dbTech<br/>_dbTech<br/>Technology data"]
    LIB["dbLib<br/>_dbLib<br/>Cell library"]
    
    DB --> CHIP
    DB --> TECH
    DB --> LIB
    CHIP --> BLOCK
    BLOCK --> |"child blocks"| BLOCK
    
    BLOCK --> INSTS["dbInst[]<br/>Cell instances"]
    BLOCK --> NETS["dbNet[]<br/>Signal nets"]
    BLOCK --> BTERMS["dbBTerm[]<br/>Block terminals"]
    BLOCK --> MODULES["dbModule[]<br/>Hierarchical modules"]
    
    LIB --> MASTERS["dbMaster[]<br/>Cell definitions"]
    TECH --> LAYERS["dbTechLayer[]<br/>Routing layers"]
```

**Database Container Hierarchy**

Sources: [src/odb/src/db/dbDatabase.h:279-331](), [src/odb/src/db/dbBlock.h:1-531](), [src/odb/include/odb/db.h:120-177]()

The database supports two-level hierarchy: a top-level chip block and optional child blocks. Each `dbBlock` contains the physical netlist (instances, nets, terminals) and can optionally contain hierarchical modules represented by `dbModule` objects.

### Core Object Model

OpenDB implements an object-oriented schema with strongly-typed database objects:

```mermaid
graph TB
    subgraph "Design Objects"
        INST["dbInst<br/>_dbInst<br/>Cell instance"]
        NET["dbNet<br/>_dbNet<br/>Signal net"]
        BTERM["dbBTerm<br/>_dbBTerm<br/>Block terminal"]
        ITERM["dbITerm<br/>_dbITerm<br/>Instance pin"]
    end
    
    subgraph "Library Objects"
        MASTER["dbMaster<br/>_dbMaster<br/>Cell definition"]
        MTERM["dbMTerm<br/>_dbMTerm<br/>Cell terminal"]
        MPIN["dbMPin<br/>_dbMPin<br/>Pin geometry"]
    end
    
    subgraph "Hierarchical Objects"
        MODULE["dbModule<br/>_dbModule<br/>Design module"]
        MODINST["dbModInst<br/>_dbModInst<br/>Module instance"]
        MODNET["dbModNet<br/>_dbModNet<br/>Hierarchical net"]
        MODBTERM["dbModBTerm<br/>_dbModBTerm<br/>Module port"]
        MODITERM["dbModITerm<br/>_dbModITerm<br/>Module pin"]
    end
    
    subgraph "Geometry Objects"
        WIRE["dbWire<br/>_dbWire<br/>Routing wire"]
        SWIRE["dbSWire<br/>_dbSWire<br/>Special wire"]
        BOX["dbBox<br/>_dbBox<br/>Rectangle shape"]
        VIA["dbVia<br/>_dbVia<br/>Via structure"]
    end
    
    INST --> |"instantiates"| MASTER
    INST --> |"has iterms"| ITERM
    ITERM --> |"connects to"| NET
    ITERM --> |"maps to"| MTERM
    BTERM --> |"connects to"| NET
    NET --> |"has wire"| WIRE
    MASTER --> |"has mterms"| MTERM
    MTERM --> |"has geometry"| MPIN
    
    MODULE --> |"contains"| MODINST
    MODINST --> |"instantiates"| MODULE
    MODINST --> |"has moditerms"| MODITERM
    MODITERM --> |"connects to"| MODNET
    MODNET --> |"has modbterms"| MODBTERM
```

**Core Database Object Relationships**

Sources: [src/odb/include/odb/db.h:51-407](), [src/odb/src/db/dbInst.cpp:1-1000](), [src/odb/src/db/dbNet.cpp:1-356]()

Each object type is implemented with:
- A public API class (e.g., `dbInst`) defined in [src/odb/include/odb/db.h]()
- An internal implementation class (e.g., `_dbInst`) defined in [src/odb/src/db/]()
- Table-based storage using `dbTable<T>` templates

### Storage Architecture

The database uses table-based storage with efficient indexing:

```mermaid
graph LR
    subgraph "Storage Layer"
        BLOCK["_dbBlock"]
        
        INST_TBL["dbTable&lt;_dbInst&gt;<br/>inst_tbl_"]
        NET_TBL["dbTable&lt;_dbNet&gt;<br/>net_tbl_"]
        ITERM_TBL["dbTable&lt;_dbITerm&gt;<br/>iterm_tbl_"]
        BTERM_TBL["dbTable&lt;_dbBTerm&gt;<br/>bterm_tbl_"]
        
        INST_HASH["dbHashTable&lt;_dbInst&gt;<br/>inst_hash_"]
        NET_HASH["dbHashTable&lt;_dbNet&gt;<br/>net_hash_"]
        BTERM_HASH["dbHashTable&lt;_dbBTerm&gt;<br/>bterm_hash_"]
    end
    
    BLOCK --> INST_TBL
    BLOCK --> NET_TBL
    BLOCK --> ITERM_TBL
    BLOCK --> BTERM_TBL
    
    BLOCK --> INST_HASH
    BLOCK --> NET_HASH
    BLOCK --> BTERM_HASH
    
    INST_HASH -.-> |"index into"| INST_TBL
    NET_HASH -.-> |"index into"| NET_TBL
    BTERM_HASH -.-> |"index into"| BTERM_TBL
```

**Table-Based Storage Architecture**

Sources: [src/odb/src/db/dbBlock.h:29-531](), [src/odb/src/db/dbBlock.cpp:158-409](), [src/odb/src/db/dbTable.hpp]()

Key storage features:
- **dbTable<T>**: Paged vector storage for sequential object allocation at [src/odb/src/db/dbTable.hpp]()
- **dbHashTable<T>**: Hash-based name lookup at [src/odb/src/db/dbHashTable.h]()
- **dbId<T>**: Type-safe object IDs used for references between objects
- **dbSet<T>**: Iterator-based collection interface for traversing related objects

## Physical Design Objects

### Instances and Connectivity

The core physical netlist consists of instances (`dbInst`), nets (`dbNet`), and terminals:

```mermaid
graph TB
    subgraph "Instance Structure"
        INST["dbInst<br/>name_, x_, y_, flags_"]
        MASTER["dbMaster<br/>Cell template"]
        HDR["dbInstHdr<br/>master_, bbox_"]
    end
    
    subgraph "Connectivity"
        ITERM1["dbITerm<br/>inst pin 1"]
        ITERM2["dbITerm<br/>inst pin 2"]
        ITERM3["dbITerm<br/>inst pin 3"]
        NET["dbNet<br/>Signal net<br/>iterms_, bterms_"]
        BTERM["dbBTerm<br/>Block port"]
    end
    
    subgraph "Master Definition"
        MTERM1["dbMTerm<br/>pin A"]
        MTERM2["dbMTerm<br/>pin B"]
        MTERM3["dbMTerm<br/>pin Y"]
    end
    
    INST --> HDR
    HDR --> MASTER
    INST --> ITERM1
    INST --> ITERM2
    INST --> ITERM3
    
    ITERM1 --> |"connects to"| NET
    ITERM2 --> |"connects to"| NET
    ITERM3 --> |"connects to"| NET
    BTERM --> |"connects to"| NET
    
    ITERM1 -.-> |"maps to"| MTERM1
    ITERM2 -.-> |"maps to"| MTERM2
    ITERM3 -.-> |"maps to"| MTERM3
    
    MASTER --> MTERM1
    MASTER --> MTERM2
    MASTER --> MTERM3
```

**Instance and Connectivity Model**

Sources: [src/odb/src/db/dbInst.cpp:88-143](), [src/odb/src/db/dbITerm.cpp:1-500](), [src/odb/src/db/dbNet.cpp:62-122]()

Key classes:
- **dbInst**: Physical cell instance with placement coordinates and orientation at [src/odb/src/db/dbInst.cpp:88-108]()
- **dbITerm**: Instance pin/terminal connecting an instance to a net at [src/odb/src/db/dbITerm.cpp:1-50]()
- **dbNet**: Signal net with connected iterms and bterms at [src/odb/src/db/dbNet.cpp:89-122]()
- **dbBTerm**: Block-level terminal (top-level port) at [src/odb/src/db/dbBTerm.cpp:46-92]()

Instance creation and connection APIs:
- `dbInst::create(dbBlock*, dbMaster*, name)` at [src/odb/src/db/dbInst.cpp:700-800]()
- `dbITerm::connect(dbNet*)` at [src/odb/src/db/dbITerm.cpp:300-400]()
- `dbNet::create(dbBlock*, name)` at [src/odb/src/db/dbNet.cpp:800-900]()

### Geometry and Wiring

Physical layout geometry is represented through boxes, wires, and vias:

| Object Type | Purpose | Key Fields | Source |
|-------------|---------|------------|--------|
| `dbBox` | Rectangle shape | `xMin, yMin, xMax, yMax, layer` | [db.h:189-407]() |
| `dbWire` | Routing wire path | Encoded wire segments | [dbWire.cpp]() |
| `dbSWire` | Special wire (power) | `swire_tbl_` | [dbSWire.cpp]() |
| `dbSBox` | Special box shape | Inherits from `dbBox` | [db.h:414-533]() |
| `dbVia` | Via connection | Via parameters, boxes | [dbVia.cpp]() |

Sources: [src/odb/include/odb/db.h:189-533](), [src/odb/src/db/dbWire.cpp](), [src/odb/src/db/dbBox.cpp]()

Wires use an encoded representation for compact storage, with decoding APIs to extract wire segments. See `dbWire::getWire()` for accessing wire geometry.

## Hierarchical Design Support

### Module Structure

OpenDB supports hierarchical designs through the module system, which allows logical grouping and hierarchical netlists:

```mermaid
graph TB
    subgraph "Top Module"
        TOP["dbModule<br/>top_module_<br/>(Block's top module)"]
        
        MODINST1["dbModInst<br/>u1<br/>parent_: top<br/>master_: ModuleA"]
        MODINST2["dbModInst<br/>u2<br/>parent_: top<br/>master_: ModuleB"]
        
        MODNET1["dbModNet<br/>net1<br/>parent_: top"]
        
        MODBTERM1["dbModBTerm<br/>in<br/>Port of top"]
        MODBTERM2["dbModBTerm<br/>out<br/>Port of top"]
    end
    
    subgraph "Child Module Definition"
        MODA["dbModule<br/>ModuleA<br/>mod_inst_: u1"]
        
        MODA_BTERM["dbModBTerm<br/>a<br/>Port of ModuleA"]
        MODA_INST["dbInst<br/>inst_a<br/>Leaf cell"]
    end
    
    subgraph "Pins and Connectivity"
        MODITERM1["dbModITerm<br/>u1/a<br/>parent_: u1<br/>modbterm_: a"]
        MODITERM2["dbModITerm<br/>u2/b<br/>parent_: u2"]
    end
    
    TOP --> MODINST1
    TOP --> MODINST2
    TOP --> MODNET1
    TOP --> MODBTERM1
    TOP --> MODBTERM2
    
    MODINST1 --> |"instantiates"| MODA
    MODINST1 --> MODITERM1
    MODITERM1 --> |"connects to"| MODNET1
    MODITERM1 -.-> |"maps to"| MODA_BTERM
    
    MODA --> MODA_BTERM
    MODA --> MODA_INST
```

**Hierarchical Module Structure**

Sources: [src/odb/src/db/dbModule.cpp:79-139](), [src/odb/src/db/dbModInst.cpp:79-149](), [src/odb/src/db/dbModNet.cpp:78-149]()

Hierarchical design components:
- **dbModule**: Logical container grouping instances and nets at [src/odb/src/db/dbModule.cpp:79-87]()
  - Contains `dbInst` (flat instances), `dbModInst` (module instances)
  - Has `dbModBTerm` ports for external connectivity
  - Top-level module created automatically per block
- **dbModInst**: Instance of a module at [src/odb/src/db/dbModInst.cpp:79-90]()
  - References parent module and master module
  - Has `dbModITerm` pins connecting to hierarchical nets
- **dbModNet**: Hierarchical net at [src/odb/src/db/dbModNet.cpp:78-80]()
  - Connects `dbModITerm` pins across module boundary
  - Can correspond to flat `dbNet` in flattened view
- **dbModBTerm**: Module port definition at [src/odb/src/db/dbModBTerm.cpp:72-76]()
- **dbModITerm**: Pin on module instance at [src/odb/src/db/dbModITerm.cpp:31-71]()

### Hierarchy Enablement

The database supports both flat and hierarchical flows:

```mermaid
graph LR
    subgraph "Database Configuration"
        DB["dbDatabase<br/>hierarchy_: bool"]
    end
    
    subgraph "Flat Mode"
        FLAT_BLOCK["dbBlock"]
        FLAT_INST["dbInst[]<br/>All instances flat"]
        FLAT_NET["dbNet[]<br/>All nets flat"]
    end
    
    subgraph "Hierarchical Mode"
        HIER_BLOCK["dbBlock"]
        TOP_MOD["dbModule (top)"]
        MODINST["dbModInst[]"]
        MODNET["dbModNet[]"]
        FLAT_INST2["dbInst[]<br/>Leaf instances"]
        FLAT_NET2["dbNet[]<br/>Flat nets"]
    end
    
    DB --> |"hierarchy_ = false"| FLAT_BLOCK
    DB --> |"hierarchy_ = true"| HIER_BLOCK
    
    FLAT_BLOCK --> FLAT_INST
    FLAT_BLOCK --> FLAT_NET
    
    HIER_BLOCK --> TOP_MOD
    TOP_MOD --> MODINST
    TOP_MOD --> MODNET
    TOP_MOD --> FLAT_INST2
    HIER_BLOCK --> FLAT_NET2
```

**Flat vs. Hierarchical Mode**

Sources: [src/odb/src/db/dbDatabase.h:326-327](), [src/dbSta/include/db_sta/dbNetwork.hh:397-400]()

The hierarchy flag in `_dbDatabase` at [src/odb/src/db/dbDatabase.h:326]() controls whether the design uses hierarchical constructs. When enabled:
- Verilog reading creates `dbModule` hierarchy at [src/dbSta/src/dbReadVerilog.cc:200-280]()
- Tools traverse using `dbModule` APIs
- Mixed representation: some nets remain flat (`dbNet`) while others are hierarchical (`dbModNet`)

## Technology and Library Data

### Technology Database

Technology information is stored in `dbTech`:

```mermaid
graph TB
    TECH["dbTech<br/>_dbTech"]
    
    LAYER1["dbTechLayer<br/>Metal1<br/>type_: ROUTING"]
    LAYER2["dbTechLayer<br/>Metal2<br/>type_: ROUTING"]
    CUT1["dbTechLayer<br/>Via1<br/>type_: CUT"]
    
    VIA["dbTechVia<br/>VIA12<br/>Predefined via"]
    
    RULE["dbTechNonDefaultRule<br/>Custom routing rule"]
    
    SITE["dbSite<br/>FreePDK45_38x28_10R_NP_162NW_34O"]
    
    TECH --> LAYER1
    TECH --> LAYER2
    TECH --> CUT1
    TECH --> VIA
    TECH --> RULE
    TECH --> SITE
    
    LAYER1 --> |"spacing rules"| SP_RULES["dbTechLayerSpacingRule[]"]
    LAYER1 --> |"width rules"| W_RULES["Min/max width"]
```

**Technology Database Structure**

Sources: [src/odb/src/db/dbTech.cpp](), [src/odb/src/db/dbTechLayer.cpp:1-100]()

Key technology components:
- **dbTechLayer**: Routing/cut layer with design rules at [src/odb/src/db/dbTechLayer.cpp]()
- **dbTechVia**: Predefined via definitions
- **dbTechNonDefaultRule**: Custom routing rules for specific nets
- **dbSite**: Placement site definition for standard cells

### Library Database

Cell libraries are stored in `dbLib`:

```mermaid
graph TB
    LIB["dbLib<br/>_dbLib<br/>Liberty library"]
    
    MASTER1["dbMaster<br/>BUF_X1<br/>Cell definition"]
    MASTER2["dbMaster<br/>AND2_X1"]
    
    MTERM1["dbMTerm<br/>A<br/>direction: INPUT"]
    MTERM2["dbMTerm<br/>Y<br/>direction: OUTPUT"]
    
    MPIN1["dbMPin<br/>Pin geometry"]
    MPIN2["dbMPin<br/>Pin geometry"]
    
    BOX1["dbBox<br/>Pin shape<br/>Metal1"]
    BOX2["dbBox<br/>Obstruction<br/>Metal2"]
    
    LIB --> MASTER1
    LIB --> MASTER2
    
    MASTER1 --> MTERM1
    MASTER1 --> MTERM2
    MASTER1 --> BOX2
    
    MTERM1 --> MPIN1
    MTERM2 --> MPIN2
    
    MPIN1 --> BOX1
```

**Library Structure**

Sources: [src/odb/src/db/dbLib.cpp](), [src/odb/src/db/dbMaster.cpp](), [src/odb/src/db/dbMTerm.cpp]()

Library objects:
- **dbLib**: Container for cell library at [src/odb/src/db/dbLib.cpp]()
- **dbMaster**: Cell definition with terminals and geometry at [src/odb/src/db/dbMaster.cpp]()
- **dbMTerm**: Terminal/pin on master cell at [src/odb/src/db/dbMTerm.cpp]()
- **dbMPin**: Physical pin geometry for a terminal

## Database Operations and Core APIs

### Object Creation and Destruction

Database objects follow consistent creation/destruction patterns:

```cpp
// Pattern: static create methods
dbInst* inst = dbInst::create(block, master, "inst_name");
dbNet* net = dbNet::create(block, "net_name");
dbBTerm* bterm = dbBTerm::create(net, "port_name");

// Pattern: static destroy methods
dbInst::destroy(inst);  // Disconnects and removes
dbNet::destroy(net);
```

Sources: [src/odb/src/db/dbInst.cpp:700-800](), [src/odb/src/db/dbNet.cpp:800-900](), [src/odb/src/db/dbBTerm.cpp:500-600]()

All database objects support:
- Static `create()` factory methods
- Static `destroy()` methods that handle cleanup
- Iterator-based destruction: `destroy(iterator&)` advances iterator

### Object Traversal

Use `dbSet<T>` for iterating collections:

```cpp
// Iterating instances
dbSet<dbInst> insts = block->getInsts();
for (dbInst* inst : insts) {
  // Process instance
}

// Iterating nets
dbSet<dbNet> nets = block->getNets();
for (dbNet* net : nets) {
  // Get connected pins
  dbSet<dbITerm> iterms = net->getITerms();
  for (dbITerm* iterm : iterms) {
    // Process connection
  }
}
```

Sources: [src/odb/include/odb/dbSet.h](), [src/odb/src/db/dbBlock.cpp:690-864]()

Common iteration patterns:
- `block->getInsts()` - all instances at [src/odb/include/odb/db.h:690]()
- `block->getNets()` - all nets at [src/odb/include/odb/db.h:863]()
- `block->getBTerms()` - all block terminals at [src/odb/include/odb/db.h:630]()
- `net->getITerms()` - instance pins on net
- `net->getBTerms()` - block terminals on net
- `inst->getITerms()` - all pins of instance

### Object Lookup

Fast name-based lookup using hash tables:

```cpp
// Find by name
dbInst* inst = block->findInst("inst_name");
dbNet* net = block->findNet("net_name");
dbBTerm* bterm = block->findBTerm("port_name");

// Find hierarchical objects
dbModule* module = block->findModule("module_name");
dbModInst* modinst = block->findModInst("path/to/modinst");
```

Sources: [src/odb/include/odb/db.h:774-885](), [src/odb/src/db/dbBlock.cpp:900-1100]()

All lookup methods return `nullptr` if not found. The hash tables at [src/odb/src/db/dbBlock.h:335-346]() provide O(1) lookup:
- `inst_hash_` for instances
- `net_hash_` for nets
- `bterm_hash_` for block terminals
- `module_hash_` for modules

### Callbacks and Observers

Observer pattern for monitoring database changes:

```cpp
class MyCallback : public dbBlockCallBackObj {
  void inDbInstCreate(dbInst* inst) override {
    // React to instance creation
  }
  void inDbNetCreate(dbNet* net) override {
    // React to net creation
  }
};

block->addCallBack(new MyCallback());
```

Sources: [src/odb/include/odb/dbBlockCallBackObj.h](), [src/odb/src/db/dbBlock.cpp:497-521]()

Callback events include:
- Instance create/destroy/move
- Net create/destroy
- Connection changes
- Property modifications

Callbacks are invoked at [src/odb/src/db/dbInst.cpp:800-850]() during object creation/modification.

## Integration with Timing Analysis

### dbNetwork Adapter

The `dbNetwork` class in dbSta bridges OpenDB and OpenSTA:

```mermaid
graph TB
    subgraph "OpenSTA"
        STA_NET["sta::Network API"]
        STA_INST["sta::Instance*"]
        STA_PIN["sta::Pin*"]
        STA_TERM["sta::Term*"]
        STA_CELL["sta::Cell*"]
    end
    
    subgraph "dbNetwork Adapter"
        DBNET["dbNetwork<br/>Implements sta::Network"]
        
        DBTOSTAPIN["dbToSta(dbITerm*)<br/>dbToSta(dbBTerm*)<br/>dbToSta(dbModITerm*)"]
        STATODB["staToDb(Pin*)<br/>Returns dbITerm/dbBTerm/dbModITerm"]
        
        ITERATORS["DbInstanceChildIterator<br/>DbNetPinIterator<br/>DbInstancePinIterator"]
    end
    
    subgraph "OpenDB"
        DB_INST["dbInst<br/>_dbInst"]
        DB_NET["dbNet<br/>_dbNet"]
        DB_ITERM["dbITerm<br/>_dbITerm"]
        DB_BTERM["dbBTerm<br/>_dbBTerm"]
        DB_MODITERM["dbModITerm<br/>_dbModITerm"]
        DB_MASTER["dbMaster"]
    end
    
    subgraph "Liberty"
        LIB_CELL["LibertyCell<br/>Timing model"]
        LIB_PORT["LibertyPort<br/>Pin timing"]
    end
    
    STA_NET --> DBNET
    DBNET --> DBTOSTAPIN
    DBNET --> STATODB
    DBNET --> ITERATORS
    
    DBTOSTAPIN --> DB_ITERM
    DBTOSTAPIN --> DB_BTERM
    DBTOSTAPIN --> DB_MODITERM
    
    STATODB --> DB_ITERM
    STATODB --> DB_BTERM
    
    DB_INST -.-> |"getMaster()"| DB_MASTER
    DB_MASTER -.-> |"libertyCell()"| LIB_CELL
```

**dbNetwork Adapter Architecture**

Sources: [src/dbSta/include/db_sta/dbNetwork.hh:62-476](), [src/dbSta/src/dbNetwork.cc:1-2000]()

The adapter provides:

**Type Conversions**:
- `dbToSta(dbInst*)` → `sta::Instance*` at [src/dbSta/src/dbNetwork.cc:358-364]()
- `dbToSta(dbITerm*)` → `sta::Pin*` at [src/dbSta/src/dbNetwork.cc:1600-1650]()
- `dbToSta(dbNet*)` → `sta::Net*` at [src/dbSta/src/dbNetwork.cc:1720-1730]()
- `staToDb(Instance*)` → `dbInst*` at [src/dbSta/include/db_sta/dbNetwork.hh:114]()
- `staToDb(Pin*)` → `dbITerm*/dbBTerm*/dbModITerm*` at [src/dbSta/include/db_sta/dbNetwork.hh:118-122]()

**Object ID Mapping**:
Object IDs are encoded with type tags at [src/dbSta/src/dbNetwork.cc:189-234]():
- Lower 4 bits encode object type (DBITERM_ID, DBBTERM_ID, etc.)
- Upper bits contain actual database ID
- Enables unique IDs across all pin/instance/net types for STA traversal

**Iterator Implementations**:
Custom iterators at [src/dbSta/src/dbNetwork.cc:292-709]():
- `DbInstanceChildIterator`: Traverses child instances/mod instances
- `DbInstanceNetIterator`: Iterates nets in hierarchical/flat mode
- `DbInstancePinIterator`: Iterates instance/block pins
- `DbNetPinIterator`: Iterates pins connected to net
- `DbNetTermIterator`: Iterates terminals on net

**Hierarchical Support**:
- Handles both flat (`dbInst`, `dbNet`) and hierarchical (`dbModInst`, `dbModNet`) objects
- `hasHierarchy()` checks hierarchy mode at [src/dbSta/include/db_sta/dbNetwork.hh:399]()
- Separate code paths for flat vs. hierarchical traversal at [src/dbSta/src/dbNetwork.cc:314-464]()

**Liberty Integration**:
- `libertyCell(dbInst*)` returns timing model at [src/dbSta/src/dbNetwork.cc:2400-2450]()
- `libertyPort(Pin*)` returns pin timing data
- Maps OpenDB cells to Liberty timing libraries

### Pin Pointer Tagging

To avoid hash table lookups, dbNetwork uses pointer tagging for pins:

```mermaid
graph LR
    subgraph "STA Pin Representation"
        STAPIN["sta::Pin*<br/>(void*)"]
    end
    
    subgraph "Tagged Pointers"
        ITERM["dbITerm*<br/>Lower 3 bits = 001"]
        BTERM["dbBTerm*<br/>Lower 3 bits = 010"]
        MODITERM["dbModITerm*<br/>Lower 3 bits = 011"]
    end
    
    subgraph "Tag Extraction"
        MASK["kPointerTagMask = 0b111<br/>Extract type"]
        DECODE["PinPointerTags enum<br/>kDbIterm = 1<br/>kDbBterm = 2<br/>kDbModIterm = 3"]
    end
    
    STAPIN --> ITERM
    STAPIN --> BTERM
    STAPIN --> MODITERM
    
    ITERM --> MASK
    BTERM --> MASK
    MODITERM --> MASK
    
    MASK --> DECODE
```

**Pin Pointer Tagging Scheme**

Sources: [src/dbSta/src/dbNetwork.cc:242-250]()

The lower 3 bits of pointers are used to encode pin type, since all objects have 8-byte alignment. This avoids storing a separate map for pin type discrimination. Type extraction at [src/dbSta/src/dbNetwork.cc:242-250]() enables fast dispatch without virtual calls.

## Storage and Persistence

### Database Serialization

OpenDB supports writing/reading databases to/from disk:

```cpp
// Write database
dbDatabase::writeDb(db, "design.odb");

// Read database  
dbDatabase* db = dbDatabase::readDb("design.odb");
```

Sources: [src/odb/src/db/dbDatabase.cpp:500-800]()

The serialization format:
- Binary format with magic numbers `0x41544845` and `0x4E414442` at [src/odb/src/db/dbDatabase.cpp:68-69]()
- Schema versioning with major/minor version numbers at [src/odb/src/db/dbDatabase.h:48-255]()
- Stream-based I/O using `dbOStream` and `dbIStream` classes
- Each object type implements `operator<<` and `operator>>` for serialization

Schema evolution is handled through version checks:
- `isSchema(uint rev)` checks if database schema is at least `rev` at [src/odb/src/db/dbDatabase.h:294]()
- Code conditionally reads/writes fields based on schema version at [src/odb/src/db/dbBlock.cpp:736-855]()
- Current schema minor version is `kSchemaMinor = 124` at [src/odb/src/db/dbDatabase.h:51]()

### Journal and Undo

Database changes can be recorded for undo/redo:

```mermaid
graph LR
    subgraph "Journal System"
        JOURNAL["dbJournal<br/>_journal"]
        
        ACTION["Action<br/>CREATE/DELETE/UPDATE"]
        PARAMS["Parameters<br/>Object IDs, values"]
        
        STACK["Undo stack<br/>Action sequence"]
    end
    
    subgraph "Recorded Operations"
        CREATE["kCreateObject<br/>dbInst, dbNet"]
        DELETE["kDeleteObject<br/>Restore on undo"]
        UPDATE["kUpdateField<br/>Old/new values"]
        SWAP["kSwapObject<br/>Name swaps"]
    end
    
    JOURNAL --> ACTION
    ACTION --> CREATE
    ACTION --> DELETE  
    ACTION --> UPDATE
    ACTION --> SWAP
    
    ACTION --> PARAMS
    PARAMS --> STACK
```

**Journal/Undo Architecture**

Sources: [src/odb/src/db/dbJournal.h](), [src/odb/src/db/dbBlock.cpp:541-544]()

Journal operations at [src/odb/src/db/dbNet.cpp:405-447]():
- Object creation: Records type, ID, constructor params
- Object deletion: Stores object state for restoration
- Field updates: Stores old and new values
- Complex operations: Name swaps, connections

Undo is triggered by calling `undo()` on the journal, which replays actions in reverse order.

### Memory Management

Database memory is organized for efficiency:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `dbTable<T>` | Paged vector for objects | [dbTable.hpp]() |
| `dbPagedVector<T>` | Large arrays with paging | [dbPagedVector.h]() |
| `dbHashTable<T>` | Name-based lookup | [dbHashTable.h]() |
| `dbVector<T>` | Dynamic arrays | [dbVector.h]() |

Sources: [src/odb/src/db/dbTable.hpp](), [src/odb/src/db/dbPagedVector.h]()

Memory features:
- Objects allocated in pages to reduce fragmentation
- Reference counted for parasitics data (`r_val_tbl_`, `c_val_tbl_`, `cc_val_tbl_`) at [src/odb/src/db/dbBlock.cpp:305-312]()
- Object IDs (`dbId<T>`) are indices into tables, not pointers
- Stable IDs even when objects are destroyed and recreated

The `collectMemInfo()` method on database objects at [src/odb/src/db/dbDatabase.cpp:290-400]() reports memory usage by category for profiling.

---


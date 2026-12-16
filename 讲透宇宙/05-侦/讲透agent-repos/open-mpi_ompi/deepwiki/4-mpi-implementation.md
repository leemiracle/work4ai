<!-- source: DeepWiki mcp.deepwiki.com · repo open-mpi/ompi · page 4 MPI Implementation · fetched 2026-11-19 -->

# MPI Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile.am](docs/Makefile.am)
- [docs/man-openmpi/man3/MPI_Get_hw_resource_info.3.rst](docs/man-openmpi/man3/MPI_Get_hw_resource_info.3.rst)
- [docs/man-openmpi/man3/index.rst](docs/man-openmpi/man3/index.rst)
- [ompi/communicator/comm.c](ompi/communicator/comm.c)
- [ompi/communicator/comm_cid.c](ompi/communicator/comm_cid.c)
- [ompi/communicator/comm_init.c](ompi/communicator/comm_init.c)
- [ompi/communicator/comm_request.c](ompi/communicator/comm_request.c)
- [ompi/communicator/comm_request.h](ompi/communicator/comm_request.h)
- [ompi/communicator/communicator.h](ompi/communicator/communicator.h)
- [ompi/communicator/help-comm.txt](ompi/communicator/help-comm.txt)
- [ompi/file/file.c](ompi/file/file.c)
- [ompi/file/file.h](ompi/file/file.h)
- [ompi/include/Makefile.am](ompi/include/Makefile.am)
- [ompi/include/mpi.h.in](ompi/include/mpi.h.in)
- [ompi/info/Makefile.am](ompi/info/Makefile.am)
- [ompi/info/info.c](ompi/info/info.c)
- [ompi/info/info.h](ompi/info/info.h)
- [ompi/info/info_memkind.c](ompi/info/info_memkind.c)
- [ompi/info/info_memkind.h](ompi/info/info_memkind.h)
- [ompi/instance/instance.c](ompi/instance/instance.c)
- [ompi/instance/instance.h](ompi/instance/instance.h)
- [ompi/mca/common/ompio/common_ompio_buffer.c](ompi/mca/common/ompio/common_ompio_buffer.c)
- [ompi/mca/osc/rdma/osc_rdma_accumulate.h](ompi/mca/osc/rdma/osc_rdma_accumulate.h)
- [ompi/mca/osc/rdma/osc_rdma_active_target.h](ompi/mca/osc/rdma/osc_rdma_active_target.h)
- [ompi/mca/osc/rdma/osc_rdma_passive_target.h](ompi/mca/osc/rdma/osc_rdma_passive_target.h)
- [ompi/mpi/c/Makefile.am](ompi/mpi/c/Makefile.am)
- [ompi/mpi/c/get_hw_resource_info.c.in](ompi/mpi/c/get_hw_resource_info.c.in)
- [ompi/mpi/c/win_allocate.c.in](ompi/mpi/c/win_allocate.c.in)
- [ompi/mpi/c/win_allocate_shared.c.in](ompi/mpi/c/win_allocate_shared.c.in)
- [ompi/mpi/c/win_create.c.in](ompi/mpi/c/win_create.c.in)
- [ompi/mpi/fortran/mpif-h/Makefile.am](ompi/mpi/fortran/mpif-h/Makefile.am)
- [ompi/mpi/fortran/mpif-h/get_hw_resource_info_f.c](ompi/mpi/fortran/mpif-h/get_hw_resource_info_f.c)
- [ompi/mpi/fortran/mpif-h/profile/Makefile.am](ompi/mpi/fortran/mpif-h/profile/Makefile.am)
- [ompi/mpi/fortran/mpif-h/prototypes_mpi.h](ompi/mpi/fortran/mpif-h/prototypes_mpi.h)
- [ompi/mpi/fortran/use-mpi-f08/Makefile.am](ompi/mpi/fortran/use-mpi-f08/Makefile.am)
- [ompi/mpi/fortran/use-mpi-f08/Makefile.prototype_files](ompi/mpi/fortran/use-mpi-f08/Makefile.prototype_files)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.am](ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.am)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.prototype_files](ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.prototype_files)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr-interfaces.h.in](ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr-interfaces.h.in)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr.F90](ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr.F90)
- [ompi/runtime/ompi_info_support.h](ompi/runtime/ompi_info_support.h)
- [ompi/win/win.c](ompi/win/win.c)
- [ompi/win/win.h](ompi/win/win.h)
- [opal/util/info.c](opal/util/info.c)
- [opal/util/info.h](opal/util/info.h)
- [opal/util/info_subscriber.c](opal/util/info_subscriber.c)

</details>



This page covers the core MPI functionality in Open MPI, including the fundamental MPI objects, API definitions with language bindings, and runtime initialization processes that enable MPI applications to run.

For communication system details, see [Communication Systems](5), and for the underlying runtime environment, see [Runtime Environment](3).


## MPI Objects

Open MPI implements the fundamental MPI abstractions as C structures that inherit from the OPAL object system. These objects form the core building blocks of MPI applications.

### MPI Object Hierarchy

```mermaid
classDiagram
    class opal_object_t {
        +opal_atomic_int32_t obj_reference_count
        +opal_class_t *obj_class
    }
    
    class opal_infosubscriber_t {
        +opal_info_t *s_info
        +opal_hash_table_t *s_subscriber_table
    }
    
    class ompi_communicator_t {
        +ompi_comm_extended_cid_t c_contextid
        +ompi_comm_extended_cid_block_t c_contextidb
        +uint32_t c_index
        +int c_my_rank
        +ompi_group_t *c_local_group
        +ompi_group_t *c_remote_group
        +uint32_t c_flags
        +char *c_name
        +mca_coll_base_module_t *c_coll
        +uint32_t c_assertions
        +ompi_errhandler_t *error_handler
        +opal_hash_table_t *c_keyhash
        +ompi_instance_t *instance
    }
    
    class ompi_info_t {
        +int i_f_to_c_index
        +opal_info_t info
    }
    
    class ompi_win_t {
        +ompi_group_t *w_group
        +int w_flavor
        +void *w_baseptr
        +size_t w_size
        +int w_disp_unit
        +opal_hash_table_t *w_keyhash
        +ompi_errhandler_t *error_handler
    }
    
    class ompi_file_t {
        +ompi_communicator_t *f_comm
        +char *f_filename
        +int f_amode
        +ompi_info_t *f_info
        +mca_io_base_module_t *f_io_selected_module
        +ompi_errhandler_t *error_handler
    }
    
    class ompi_request_t {
        +ompi_request_state_t req_state
        +bool req_complete
        +ompi_request_type_t req_type
        +ompi_status_public_t req_status
        +volatile bool req_free_called
        +ompi_communicator_t *req_mpi_object.comm
    }
    
    opal_object_t <|-- opal_infosubscriber_t
    opal_infosubscriber_t <|-- ompi_communicator_t
    opal_infosubscriber_t <|-- ompi_info_t
    opal_object_t <|-- ompi_win_t
    opal_object_t <|-- ompi_file_t
    opal_object_t <|-- ompi_request_t
```

Sources: [ompi/communicator/communicator.h:275-337](), [ompi/info/info.h:67-79](), [ompi/win/win.h:76-154](), [ompi/file/file.h:72-148](), [ompi/request/request.h:178-265]()

### Communicators

The `ompi_communicator_t` structure is the core of MPI communication operations. It manages process groups, context IDs, and collective operations.

#### Key Communicator Components

**Context ID Management**
- `c_contextid`: Extended context ID structure with `cid_base` and `cid_sub` fields
- `c_contextidb`: Block structure for managing context ID allocation
- `c_index`: Local index in the `ompi_mpi_communicators` pointer array

**Process Groups**
- `c_local_group`: Group containing local processes
- `c_remote_group`: Group containing remote processes (for intercommunicators)
- `c_my_rank`: Rank of the current process in this communicator

**Communication Infrastructure**
- `c_coll`: Collective operations module selected for this communicator
- `c_flags`: Flags indicating communicator properties (`OMPI_COMM_INTER`, `OMPI_COMM_CART`, etc.)
- `c_assertions`: User-provided optimization hints

#### Predefined Communicators

```mermaid
flowchart TB
    ompi_mpi_communicators["ompi_mpi_communicators<br/>opal_pointer_array_t"] --> world["Index 0<br/>ompi_mpi_comm_world"]
    ompi_mpi_communicators --> self["Index 1<br/>ompi_mpi_comm_self"]
    ompi_mpi_communicators --> null["Index 2<br/>ompi_mpi_comm_null"]
    
    world --> world_group["c_local_group<br/>All processes"]
    self --> self_group["c_local_group<br/>Current process only"]
    null --> null_group["c_local_group<br/>ompi_mpi_group_null"]
    
    world_group --> world_coll["c_coll<br/>Selected collective module"]
    self_group --> self_coll["c_coll<br/>Basic collective module"]
```

Sources: [ompi/communicator/comm_init.c:156-204](), [ompi/communicator/comm_init.c:214-332]()

### Context ID Allocation

Context IDs enable message matching by providing unique communicator identifiers. Open MPI uses an extended context ID system to support more communicators.

```mermaid
flowchart TB
    ompi_comm_nextcid["ompi_comm_nextcid()"] --> check_extended["Check if PML supports<br/>extended CIDs"]
    check_extended -->|"Yes"| ext_path["ompi_comm_nextcid_ext_nb()"]
    check_extended -->|"No"| legacy_path["Legacy CID algorithm"]
    
    ext_path --> new_block["Need new CID block?"]
    new_block -->|"Yes"| pmix_group["PMIx_Group_construct()"]
    new_block -->|"No"| allocate["Allocate from existing block"]
    
    pmix_group --> block_init["ompi_comm_extended_cid_block_initialize()"]
    block_init --> allocate
    
    legacy_path --> global_agreement["Global agreement via<br/>ompi_comm_allreduce_getnextcid()"]
    global_agreement --> assign_legacy["Assign context ID"]
    
    allocate --> assign_ext["Assign extended context ID"]
    assign_legacy --> done["Context ID assigned"]
    assign_ext --> done
```

Sources: [ompi/communicator/comm_cid.c:501-561](), [ompi/communicator/comm_cid.c:308-499](), [ompi/communicator/comm_cid.c:640-685]()

### Info Objects

The `ompi_info_t` structure implements MPI's key-value info objects, extending the OPAL info infrastructure with MPI-specific functionality.

**Key Info Objects**
- `ompi_mpi_info_null`: The `MPI_INFO_NULL` singleton
- `ompi_mpi_info_env`: The `MPI_INFO_ENV` object containing environment information

**Fortran Handle Translation**
- `i_f_to_c_index`: Index in `ompi_info_f_to_c_table` for Fortran bindings
- Translation between Fortran integer handles and C pointers

Sources: [ompi/info/info.c:92-124](), [ompi/info/info.h:67-85]()

### Windows

The `ompi_win_t` structure implements MPI's window objects for Remote Memory Access (RMA) operations.

**Window Flavors**
- `MPI_WIN_FLAVOR_CREATE`: Created with `MPI_Win_create`
- `MPI_WIN_FLAVOR_ALLOCATE`: Created with `MPI_Win_allocate`
- `MPI_WIN_FLAVOR_DYNAMIC`: Created with `MPI_Win_create_dynamic`
- `MPI_WIN_FLAVOR_SHARED`: Created with `MPI_Win_allocate_shared`

**Memory Models**
- `MPI_WIN_UNIFIED`: Unified memory model
- `MPI_WIN_SEPARATE`: Separate memory model

Sources: [ompi/win/win.c:82-151](), [ompi/win/win.h:76-154]()

### Files

The `ompi_file_t` structure implements MPI-IO file objects for parallel I/O operations.

**Key Components**
- `f_comm`: Communicator used for collective operations
- `f_filename`: Name of the file
- `f_amode`: Access mode flags
- `f_io_selected_module`: Selected I/O component module
- `f_info`: Info object with I/O hints

Sources: [ompi/file/file.c:67-129](), [ompi/file/file.h:72-148]()

### Requests

The `ompi_request_t` structure tracks asynchronous MPI operations.

**Request States**
- `OMPI_REQUEST_INVALID`
- `OMPI_REQUEST_INACTIVE`
- `OMPI_REQUEST_ACTIVE`

**Request Types**
- `OMPI_REQUEST_PML`: Point-to-point requests
- `OMPI_REQUEST_IO`: I/O requests
- `OMPI_REQUEST_WIN`: RMA requests
- `OMPI_REQUEST_COLL`: Collective requests

Sources: [ompi/request/request.h:178-265](), [ompi/request/request.c:1-50]()

## API Definitions and Language Bindings

Open MPI provides the MPI standard API through multiple language bindings, with C as the primary implementation and additional support for Fortran interfaces.

### MPI API Type System

The MPI API defines handles as opaque types that map to internal data structures. The type definitions in `mpi.h` establish this mapping:

#### MPI Handle Type Definitions

```mermaid
flowchart LR
    subgraph "mpi.h Type Definitions"
        MPI_Comm["typedef struct ompi_communicator_t *MPI_Comm"]
        MPI_Datatype["typedef struct ompi_datatype_t *MPI_Datatype"]
        MPI_Request["typedef struct ompi_request_t *MPI_Request"]
        MPI_Group["typedef struct ompi_group_t *MPI_Group"]
        MPI_Info["typedef struct ompi_info_t *MPI_Info"]
        MPI_Win["typedef struct ompi_win_t *MPI_Win"]
        MPI_File["typedef struct ompi_file_t *MPI_File"]
        MPI_Op["typedef struct ompi_op_t *MPI_Op"]
        MPI_Errhandler["typedef struct ompi_errhandler_t *MPI_Errhandler"]
    end
    
    subgraph "Internal Structures"
        ompi_communicator_t
        ompi_datatype_t
        ompi_request_t
        ompi_group_t
        ompi_info_t
        ompi_win_t
        ompi_file_t
        ompi_op_t
        ompi_errhandler_t
    end
    
    MPI_Comm --> ompi_communicator_t
    MPI_Datatype --> ompi_datatype_t
    MPI_Request --> ompi_request_t
    MPI_Group --> ompi_group_t
    MPI_Info --> ompi_info_t
    MPI_Win --> ompi_win_t
    MPI_File --> ompi_file_t
    MPI_Op --> ompi_op_t
    MPI_Errhandler --> ompi_errhandler_t
```

Sources: [ompi/include/mpi.h.in:444-463]()

#### Additional MPI Types

**Scalar Types**
- `MPI_Aint`: Address integer type (`OMPI_MPI_AINT_TYPE`)
- `MPI_Offset`: File offset type (`OMPI_MPI_OFFSET_TYPE`)
- `MPI_Count`: Large count type (`OMPI_MPI_COUNT_TYPE`)
- `MPI_Fint`: Fortran integer type (`ompi_fortran_integer_t`)

**Status Structures**
- `MPI_Status`: C status structure (`ompi_status_public_t`)
- `MPI_F08_status`: Fortran 2008 status structure (`ompi_f08_status_public_t`)

Sources: [ompi/include/mpi.h.in:470-496]()

### Fortran Language Bindings

Open MPI supports three Fortran interfaces with different levels of type safety and features.

#### Fortran Interface Comparison

| Interface | Standard | Type Safety | Implementation |
|-----------|----------|-------------|----------------|
| `mpif.h` | Fortran 77 | Weak | C wrappers + include file |
| `use mpi` | Fortran 90 | Medium | Module interfaces |
| `use mpi_f08` | Fortran 2008 | Strong | Full type checking |

#### mpif.h Interface

The traditional `mpif.h` interface provides Fortran 77 compatibility:

```mermaid
flowchart TB
    fortran_call["Fortran Application<br/>CALL MPI_SEND(...)"] --> wrapper["C Wrapper Function<br/>ompi_send_f()"]
    wrapper --> conversion["Convert Fortran handles<br/>to C pointers"]
    conversion --> c_impl["C Implementation<br/>MPI_Send()"]
    c_impl --> result["Return status to Fortran"]
```

**Key Files**
- Build system: [ompi/mpi/fortran/mpif-h/Makefile.am:134-154]()
- Prototypes: [ompi/mpi/fortran/mpif-h/prototypes_mpi.h:1-50]()
- Profile layer: [ompi/mpi/fortran/mpif-h/profile/Makefile.am:43-74]()

Sources: [ompi/mpi/fortran/mpif-h/Makefile.am:84-133]()

#### use mpi Interface

The `use mpi` interface provides better type checking through Fortran 90 modules:

```mermaid
flowchart TB
    use_mpi["use mpi<br/>Fortran 90 Module"] --> interfaces["Interface blocks<br/>mpi-ignore-tkr-interfaces.h"]
    interfaces --> ignore_tkr["@OMPI_FORTRAN_IGNORE_TKR_TYPE@<br/>Compiler-specific TKR bypass"]
    ignore_tkr --> c_bindings["C function calls<br/>Direct to MPI implementation"]
```

**Implementation Features**
- Type-Kind-Rank (TKR) checking bypass for buffer arguments
- Compile-time interface checking
- Access to MPI constants and parameters

Sources: [ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.am:31-45](), [ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr-interfaces.h.in:25-130]()

#### use mpi_f08 Interface

The modern `use mpi_f08` interface provides full Fortran 2008 support:

```mermaid
flowchart TB
    use_mpi_f08["use mpi_f08<br/>Fortran 2008 Module"] --> type_safe["Type-safe handles<br/>TYPE(MPI_Comm), etc."]
    type_safe --> generated["Generated bindings<br/>api_f08_generated.F90"]
    generated --> c_wrappers["C wrapper functions<br/>with type conversion"]
    c_wrappers --> mpi_impl["MPI implementation"]
    
    templates["Template files<br/>*.c.in"] --> binding_gen["bindings.py"]
    binding_gen --> generated
```

**Key Features**
- Strong type safety with derived types
- Asynchronous attribute support for non-blocking operations
- Assumed-shape and assumed-rank array support
- Generated from templates for consistency

Sources: [ompi/mpi/fortran/use-mpi-f08/Makefile.am:432-448](), [ompi/mpi/fortran/use-mpi-f08/Makefile.prototype_files:5-15]()

### Handle Translation System

Fortran bindings require translation between Fortran integer handles and C pointers. This is implemented through pointer arrays:

#### Handle Translation Tables

```mermaid
flowchart TB
    subgraph "Fortran Handles (INTEGER)"
        f_comm["INTEGER :: comm"]
        f_info["INTEGER :: info"]
        f_req["INTEGER :: request"]
    end
    
    subgraph "Translation Tables"
        comm_table["ompi_comm_f_to_c_table<br/>opal_pointer_array_t"]
        info_table["ompi_info_f_to_c_table<br/>opal_pointer_array_t"]
        req_table["ompi_request_f_to_c_table<br/>opal_pointer_array_t"]
    end
    
    subgraph "C Structures"
        c_comm["ompi_communicator_t *"]
        c_info["ompi_info_t *"]
        c_req["ompi_request_t *"]
    end
    
    f_comm -->|"Index"| comm_table
    comm_table -->|"Lookup"| c_comm
    
    f_info -->|"Index"| info_table
    info_table -->|"Lookup"| c_info
    
    f_req -->|"Index"| req_table
    req_table -->|"Lookup"| c_req
```

**Translation Functions**
- `OMPI_FORTRAN_HANDLE_MAX`: Maximum handle value
- Each object type has `*_f_to_c_index` field for Fortran handle storage
- `opal_pointer_array_init()` initializes translation tables

Sources: [ompi/communicator/comm_init.c:124-155](), [ompi/info/info.c:96-101]()

### C Binding Generation

MPI C bindings are implemented through a combination of manual implementations and generated code from templates:

```mermaid
flowchart TB
    templates["Template files<br/>*.c.in"] --> generator["bindings.py"]
    generator --> c_code["Generated C functions"]
    
    manual["Manual implementations<br/>*.c files"] --> compile["Compile to object files"]
    c_code --> compile
    
    compile --> mpi_lib["libmpi.so"]
    compile --> profile_lib["libmpi_profile.so"]
```

**Generated vs Manual**
- Complex functions with buffer handling: Generated from templates
- Simple functions: Manual implementations
- All functions support both MPI and PMPI profiling interfaces

Sources: [ompi/mpi/c/Makefile.am:52-89](), [ompi/mpi/c/Makefile.am:1-41]()

## Error Handling

MPI operations can encounter various errors. Open MPI implements the MPI error handling infrastructure through:

1. **Error codes**: Predefined and user-defined error codes
2. **Error handlers**: Functions called when errors occur
3. **Error classes**: Categories of errors

Predefined error handlers:
- `MPI_ERRORS_ARE_FATAL`: Aborts the application on error
- `MPI_ERRORS_RETURN`: Returns error codes to the application
- `MPI_ERRORS_ABORT`: Aborts only on errors that cannot be recovered

The error handling system is initialized in `ompi_errhandler_init()` and `ompi_mpi_errcode_init()`.

Sources: [ompi/errhandler/errhandler_predefined.c:1-15](https://github.com/open-mpi/ompi/blob/master/ompi/errhandler/errhandler_predefined.c#L1-L15), [ompi/errhandler/errcode.c:1-15](https://github.com/open-mpi/ompi/blob/master/ompi/errhandler/errcode.c#L1-L15), [ompi/runtime/ompi_mpi_abort.c:1-24](https://github.com/open-mpi/ompi/blob/master/ompi/runtime/ompi_mpi_abort.c#L1-L24)

## Runtime Parameters

Open MPI's MPI implementation offers numerous runtime parameters to control behavior. These are handled through the MCA (Modular Component Architecture) parameter system.

Key runtime parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `mpi_param_check` | Enable/disable parameter checking | true (if compiled in) |
| `mpi_yield_when_idle` | Yield CPU when waiting | Depends on oversubscription |
| `mpi_show_handle_leaks` | Report leaked MPI handles | false |
| `mpi_no_free_handles` | Don't free handles (for debugging) | false |
| `mpi_compat_mpi3` | Control compatibility with MPI-3 | true |
| `ft_enable` | Enable fault tolerance | false (if compiled in) |

These parameters can be set through environment variables, MCA files, or command-line options.

The runtime parameters are registered in `ompi_mpi_register_params()`.

Sources: [ompi/runtime/ompi_mpi_params.c:62-373](https://github.com/open-mpi/ompi/blob/master/ompi/runtime/ompi_mpi_params.c#L62-L373), [ompi/runtime/help-mpi-runtime.txt:1-5](https://github.com/open-mpi/ompi/blob/master/ompi/runtime/help-mpi-runtime.txt#L1-L5)

## MPI Sessions

MPI-4 introduced the Sessions model as an alternative to the World model. Open MPI implements this through the `ompi_instance_t` structure.

Key aspects of the Sessions implementation:

1. **Instance Creation**: Implemented in `MPI_Session_init`
2. **Process Set Management**: Through PMIx-based process set discovery
3. **Group Creation**: Creating groups from process sets
4. **Instance Finalization**: Releasing resources in `MPI_Session_finalize`

The Session model provides more flexibility in resource management and helps with hybrid programming models.

Sources: [ompi/instance/instance.c:102-146](https://github.com/open-mpi/ompi/blob/master/ompi/instance/instance.c#L102-L146), [ompi/instance/instance.c:224-244](https://github.com/open-mpi/ompi/blob/master/ompi/instance/instance.c#L224-L244)

---


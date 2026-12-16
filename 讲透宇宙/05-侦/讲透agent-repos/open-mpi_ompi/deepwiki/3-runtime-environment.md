<!-- source: DeepWiki mcp.deepwiki.com · repo open-mpi/ompi · page 3 Runtime Environment · fetched 2026-11-19 -->

# Runtime Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [3rd-party/Makefile.am](3rd-party/Makefile.am)
- [config/aclocal_subcfg.m4](config/aclocal_subcfg.m4)
- [config/ompi_setup_prrte.m4](config/ompi_setup_prrte.m4)
- [config/opal_check_cuda.m4](config/opal_check_cuda.m4)
- [config/opal_check_rocm.m4](config/opal_check_rocm.m4)
- [config/opal_config_3rdparty.m4](config/opal_config_3rdparty.m4)
- [config/opal_config_hwloc.m4](config/opal_config_hwloc.m4)
- [config/opal_config_libevent.m4](config/opal_config_libevent.m4)
- [config/opal_config_pmix.m4](config/opal_config_pmix.m4)
- [config/opal_expand_tarball.m4](config/opal_expand_tarball.m4)
- [config/opal_subdir_env.m4](config/opal_subdir_env.m4)
- [ompi/dpm/dpm.c](ompi/dpm/dpm.c)
- [ompi/mca/pml/ob1/pml_ob1_progress.c](ompi/mca/pml/ob1/pml_ob1_progress.c)
- [ompi/mpiext/rocm/Makefile.am](ompi/mpiext/rocm/Makefile.am)
- [ompi/mpiext/rocm/c/Makefile.am](ompi/mpiext/rocm/c/Makefile.am)
- [ompi/mpiext/rocm/c/mpiext_rocm_c.h.in](ompi/mpiext/rocm/c/mpiext_rocm_c.h.in)
- [ompi/mpiext/rocm/configure.m4](ompi/mpiext/rocm/configure.m4)
- [ompi/runtime/ompi_rte.c](ompi/runtime/ompi_rte.c)
- [ompi/runtime/ompi_rte.h](ompi/runtime/ompi_rte.h)
- [ompi/tools/mpirun/Makefile.am](ompi/tools/mpirun/Makefile.am)
- [ompi/tools/mpirun/help-mpirun.txt](ompi/tools/mpirun/help-mpirun.txt)
- [ompi/tools/mpirun/main.c](ompi/tools/mpirun/main.c)
- [opal/datatype/Makefile.am](opal/datatype/Makefile.am)
- [opal/datatype/opal_datatype_memcpy.h](opal/datatype/opal_datatype_memcpy.h)
- [opal/datatype/opal_datatype_monotonic.c](opal/datatype/opal_datatype_monotonic.c)
- [opal/include/opal/constants.h](opal/include/opal/constants.h)
- [opal/mca/accelerator/rocm/Makefile.am](opal/mca/accelerator/rocm/Makefile.am)
- [opal/mca/accelerator/rocm/configure.m4](opal/mca/accelerator/rocm/configure.m4)
- [opal/mca/pmix/pmix-internal.h](opal/mca/pmix/pmix-internal.h)
- [opal/runtime/opal.h](opal/runtime/opal.h)
- [opal/runtime/opal_finalize.c](opal/runtime/opal_finalize.c)
- [opal/runtime/opal_init.c](opal/runtime/opal_init.c)
- [opal/runtime/opal_params.c](opal/runtime/opal_params.c)
- [opal/runtime/opal_params.h](opal/runtime/opal_params.h)
- [opal/util/proc.c](opal/util/proc.c)
- [opal/util/proc.h](opal/util/proc.h)

</details>



## Purpose and Scope

The Runtime Environment provides the foundational runtime systems that support MPI and OpenSHMEM execution in Open MPI. This includes process initialization, naming schemes, session management, and integration with external runtime components.

This document covers the core runtime infrastructure and initialization sequences. For detailed information about specific runtime components, see [OPAL Initialization](#3.1), [Process Management](#3.2), [Hardware Locality (HWLOC)](#3.3), and [PMIx Integration](#3.4).

## Runtime Initialization Sequence

The Open MPI runtime initialization follows a layered approach, starting with the OPAL (Open Portable Access Layer) foundation and building up to the MPI layer.

### OPAL Initialization Flow

```mermaid
graph TD
    Start["Application Start"] --> InitUtil["opal_init_util()"]
    InitUtil --> InitOPAL["opal_init()"]
    InitOPAL --> InitFrameworks["Initialize MCA Frameworks"]
    InitFrameworks --> InitEvent["opal_event_init()"]
    InitEvent --> InitDatatype["opal_datatype_init()"]
    InitDatatype --> InitMemory["opal_mem_hooks_init()"]
    InitMemory --> InitProgress["opal_progress_init()"]
    InitProgress --> Complete["OPAL Ready"]
    
    InitFrameworks --> IF["opal_if_base_framework"]
    InitFrameworks --> Threads["opal_threads_base_framework"]  
    InitFrameworks --> HWLOC["opal_hwloc_base_framework"]
    InitFrameworks --> PMIx["opal_pmix_base_framework"]
    InitFrameworks --> Accelerator["opal_accelerator_base_framework"]
```

The initialization process is controlled by the `opal_init_frameworks` array and follows a strict ordering to ensure dependencies are satisfied.

Sources: [opal/runtime/opal_init.c:127-194]()

### Runtime Environment Setup

```mermaid
graph TD
    OMPIInit["ompi_rte_init()"] --> SetupNaming["Setup Process Naming"]
    SetupNaming --> InitPMIx["PMIx_Init()"]
    InitPMIx --> GetProcInfo["Retrieve Process Info"]
    GetProcInfo --> SetupDirs["Setup Session Directories"]
    SetupDirs --> Complete["RTE Ready"]
    
    GetProcInfo --> JobID["opal_process_info.my_name.jobid"]
    GetProcInfo --> VPID["opal_process_info.my_name.vpid"]
    GetProcInfo --> Hostname["opal_process_info.nodename"]
    GetProcInfo --> LocalRank["opal_process_info.my_local_rank"]
    GetProcInfo --> NodeRank["opal_process_info.my_node_rank"]
```

Sources: [ompi/runtime/ompi_rte.c:537-798]()

## Process Naming and Identity

Open MPI uses a hierarchical process naming scheme that integrates with PMIx for distributed process coordination.

### Process Name Structure

The core process identity is managed through the `opal_process_name_t` structure:

```mermaid
graph LR
    ProcessName["opal_process_name_t"] --> JobID["jobid (opal_jobid_t)"]
    ProcessName --> VPID["vpid (opal_vpid_t)"]
    
    JobID --> JobIDDesc["Unique job identifier"]
    VPID --> VPIDDesc["Virtual process ID (rank)"]
```

The process naming system provides conversion utilities and print functions that are overridden by the RTE layer:

- `opal_process_name_print()` - converts process names to strings
- `opal_convert_string_to_process_name()` - parses string representations
- `ompi_rte_compare_name_fields()` - compares process names with wildcards

Sources: [opal/util/proc.h:89-100](), [ompi/runtime/ompi_rte.c:287-405]()

### Process Information Structure

```mermaid
graph TD
    ProcInfo["opal_process_info_t"] --> BasicInfo["Basic Identity"]
    ProcInfo --> LocationInfo["Location Information"]  
    ProcInfo --> SessionInfo["Session Information"]
    ProcInfo --> AppInfo["Application Information"]
    
    BasicInfo --> MyName["my_name"]
    BasicInfo --> ProcID["myprocid (pmix_proc_t)"]
    BasicInfo --> PID["pid"]
    
    LocationInfo --> NodeName["nodename"]
    LocationInfo --> LocalRank["my_local_rank"]
    LocationInfo --> NodeRank["my_node_rank"]
    LocationInfo --> CPUSet["cpuset"]
    LocationInfo --> Locality["locality"]
    
    SessionInfo --> TopSessionDir["top_session_dir"]
    SessionInfo --> JobSessionDir["job_session_dir"]
    SessionInfo --> ProcSessionDir["proc_session_dir"]
    
    AppInfo --> NumProcs["num_procs"]
    AppInfo --> AppNum["app_num"]
    AppInfo --> Command["command"]
```

Sources: [opal/util/proc.h:109-136]()

## Session Management

Open MPI manages hierarchical session directories for temporary files and communication endpoints.

### Session Directory Hierarchy

```mermaid
graph TD
    TopSession["Top Session Directory"] --> JobSession["Job Session Directory"]
    JobSession --> ProcSession["Process Session Directory"]
    
    TopSession --> TopPath["/tmp/ompi.{uid}.{hostname}.{pid}"]
    JobSession --> JobPath["{top}/job.{jobid}"]
    ProcSession --> ProcPath["{job}/proc.{vpid}"]
    
    ProcSession --> TmpFiles["Temporary Files"]
    ProcSession --> Sockets["Unix Domain Sockets"]
    ProcSession --> SharedMem["Shared Memory Segments"]
```

The session directory creation and cleanup is managed by functions in the RTE layer, with flags tracking whether the directories were created by this process for proper cleanup.

Sources: [ompi/runtime/ompi_rte.c:71-76](), [opal/util/proc.h:114-116]()

## Integration Components

The runtime environment integrates several external components that provide essential services.

### External Component Dependencies

```mermaid
graph TD
    Runtime["Open MPI Runtime"] --> PRRTE["PRRTE Process Runtime"]
    Runtime --> PMIxLib["PMIx Library"]
    Runtime --> HWLOC["Hardware Locality (hwloc)"]
    Runtime --> LibEvent["libevent"]
    
    PRRTE --> ProcMgmt["Process Management"]
    PRRTE --> JobLaunch["Job Launch (prterun)"]
    
    PMIxLib --> ProcCoord["Process Coordination"]
    PMIxLib --> DataExchange["Data Exchange"]
    PMIxLib --> EventNotify["Event Notification"]
    
    HWLOC --> TopoDiscovery["Topology Discovery"]
    HWLOC --> ProcBinding["Process Binding"]
    
    LibEvent --> EventLoop["Event Loop"]
    LibEvent --> AsyncIO["Asynchronous I/O"]
```

### Component Configuration

The build system provides extensive configuration options for these components:

- **PRRTE**: Configured via `OMPI_SETUP_PRRTE` macro, can use internal or external builds
- **PMIx**: Configured via `OPAL_CONFIG_PMIX` macro, with version compatibility checks  
- **HWLOC**: Configured via `OPAL_CONFIG_HWLOC` macro, with API version validation
- **libevent**: Configured via `OPAL_CONFIG_LIBEVENT` macro, requires thread support

Sources: [config/ompi_setup_prrte.m4:39-128](), [config/opal_config_pmix.m4:59-161](), [config/opal_config_hwloc.m4:47-91](), [config/opal_config_libevent.m4:49-94]()

### Process Launch Integration

```mermaid
graph LR
    MpiRun["mpirun"] --> FindPRTE["find_prterun()"]
    FindPRTE --> SetEnv["Setup Environment"]
    SetEnv --> ExecPRTE["execv(prterun)"]
    
    SetEnv --> SchizoPRTE["PRTE_MCA_schizo_proxy=ompi"]
    SetEnv --> OMPIVersion["OMPI_VERSION"]
    SetEnv --> MCAPrefixes["OMPI_MCA_PREFIXES"]
    SetEnv --> LibDir["OMPI_LIBDIR_LOC"]
```

The `mpirun` command acts as a proxy that locates and executes `prterun` with appropriate environment variables to integrate Open MPI with the PRRTE runtime.

Sources: [ompi/tools/mpirun/main.c:32-192]()

---


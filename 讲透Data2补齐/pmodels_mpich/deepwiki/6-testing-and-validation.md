<!-- source: DeepWiki mcp.deepwiki.com · repo pmodels/mpich · page 6 Testing and Validation · fetched 2026-11-22 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/mpi/.gitignore](test/mpi/.gitignore)
- [test/mpi/coll/Makefile.am](test/mpi/coll/Makefile.am)
- [test/mpi/coll/allgather_gpu.c](test/mpi/coll/allgather_gpu.c)
- [test/mpi/coll/allgatherv_gpu.c](test/mpi/coll/allgatherv_gpu.c)
- [test/mpi/coll/allred_float.c](test/mpi/coll/allred_float.c)
- [test/mpi/coll/alltoall_gpu.c](test/mpi/coll/alltoall_gpu.c)
- [test/mpi/coll/bcast_gpu.c](test/mpi/coll/bcast_gpu.c)
- [test/mpi/coll/coll_large.c](test/mpi/coll/coll_large.c)
- [test/mpi/coll/neighb_alltoallw2.c](test/mpi/coll/neighb_alltoallw2.c)
- [test/mpi/coll/p_inactive.c](test/mpi/coll/p_inactive.c)
- [test/mpi/coll/testlist.gpu](test/mpi/coll/testlist.gpu)
- [test/mpi/coll/testlist.in](test/mpi/coll/testlist.in)
- [test/mpi/coll/uoplong.c](test/mpi/coll/uoplong.c)
- [test/mpi/datatype/type_large.c](test/mpi/datatype/type_large.c)
- [test/mpi/maint/jenkins/set_xfail.py](test/mpi/maint/jenkins/set_xfail.py)
- [test/mpi/maint/jenkins/xfail.conf](test/mpi/maint/jenkins/xfail.conf)
- [test/mpi/pt2pt/Makefile.am](test/mpi/pt2pt/Makefile.am)
- [test/mpi/pt2pt/huge_dupcomm.c](test/mpi/pt2pt/huge_dupcomm.c)
- [test/mpi/pt2pt/huge_ssend.c](test/mpi/pt2pt/huge_ssend.c)
- [test/mpi/pt2pt/huge_underflow.c](test/mpi/pt2pt/huge_underflow.c)
- [test/mpi/pt2pt/icprobe.c](test/mpi/pt2pt/icprobe.c)
- [test/mpi/pt2pt/icsend.c](test/mpi/pt2pt/icsend.c)
- [test/mpi/pt2pt/inactivereq.c](test/mpi/pt2pt/inactivereq.c)
- [test/mpi/pt2pt/large_tag.c](test/mpi/pt2pt/large_tag.c)
- [test/mpi/pt2pt/many_isend.c](test/mpi/pt2pt/many_isend.c)
- [test/mpi/pt2pt/multi_psend_derived.c](test/mpi/pt2pt/multi_psend_derived.c)
- [test/mpi/pt2pt/pipeline.c](test/mpi/pt2pt/pipeline.c)
- [test/mpi/pt2pt/pt2pt_large.c](test/mpi/pt2pt/pt2pt_large.c)
- [test/mpi/pt2pt/recvnull.c](test/mpi/pt2pt/recvnull.c)
- [test/mpi/pt2pt/send_tests.c](test/mpi/pt2pt/send_tests.c)
- [test/mpi/pt2pt/testlist.gpu](test/mpi/pt2pt/testlist.gpu)
- [test/mpi/pt2pt/testlist.in](test/mpi/pt2pt/testlist.in)
- [test/mpi/rma/rma_contig.c](test/mpi/rma/rma_contig.c)
- [test/mpi/rma/testlist.gpu](test/mpi/rma/testlist.gpu)

</details>



The MPICH Testing and Validation system provides a comprehensive infrastructure for verifying the correctness, performance, and compliance of the MPICH implementation with the MPI standard. This document describes the testing framework, validation strategies, expected failure handling, and continuous integration support that ensure MPICH's quality and reliability across diverse platforms and configurations.

## Overview of Testing and Validation

The MPICH testing and validation system consists of thousands of individual tests that verify different aspects of the MPI implementation, along with sophisticated validation strategies and continuous integration support. Tests are organized by functionality categories (point-to-point communication, collectives, etc.) and support various testing configurations such as different message sizes, data types, and memory types (host/device). The system includes expected failure handling for known issues and platform-specific quirks, enabling comprehensive validation across diverse environments.

```mermaid
flowchart TD
    subgraph "Test Categories"
        direction TB
        pt2pt["Point-to-Point Tests"]
        coll["Collective Operation Tests"]
        datatype["Datatype Tests"]
        rma["Remote Memory Access Tests"]
        comm["Communicator Tests"]
        spawn["Process Spawn Tests"]
        err["Error Handling Tests"]
        ft["Fault Tolerance Tests"]
        io["I/O Tests"]
        gpu["GPU Tests"]
    end

    subgraph "Test Configuration"
        direction TB
        sizes["Message Sizes<br/>(small/medium/large)"]
        types["Data Types<br/>(basic/derived)"]
        memtypes["Memory Types<br/>(host/device)"]
        comms["Communicator Types<br/>(intra/inter)"]
        counts["Element Counts<br/>(incl. large counts)"]
    end

    subgraph "Test Execution"
        direction TB
        testlists["Testlist Files"]
        mtest["MTest Framework"]
        dtp["DTP (Datatype Pool)"]
        runtests["Test Runner"]
    end

    pt2pt --> testlists
    coll --> testlists
    datatype --> testlists
    rma --> testlists
    comm --> testlists
    spawn --> testlists
    err --> testlists
    ft --> testlists
    io --> testlists
    gpu --> testlists

    sizes --> mtest
    types --> mtest
    memtypes --> mtest
    comms --> mtest
    counts --> mtest

    testlists --> runtests
    mtest --> runtests
    dtp --> runtests
```

Sources:
- [test/mpi/.gitignore:1-1560]()
- [test/mpi/coll/testlist.in:1-230]()
- [test/mpi/pt2pt/testlist.in:1-84]()
- [test/mpi/coll/testlist.gpu:1-43]()
- [test/mpi/pt2pt/testlist.gpu:1-23]()

## Test Directory Structure

The tests are organized into directories by MPI functionality categories:

| Directory | Purpose |
|-----------|---------|
| `pt2pt` | Point-to-point communication tests |
| `coll` | Collective operations tests |
| `rma` | Remote memory access tests |
| `datatype` | Datatype handling tests |
| `comm` | Communicator management tests |
| `spawn` | Process creation and management tests |
| `errors` | Error handling tests |
| `f77`, `f90`, `f08` | Fortran interface tests |
| `cxx` | C++ interface tests |
| `io` | I/O tests |
| `threads` | Thread safety tests |
| `perf` | Performance benchmarks |

Sources:
- [test/mpi/.gitignore:1-1560]()

## Test Definition and Execution

### Testlist Files

Tests are defined in testlist files that specify which tests to run and their parameters. Each line in a testlist file defines a single test run with the following format:

```
<test_name> <num_processes> [arg=<value>]... [env=<env_var>=<value>]... [timeLimit=<seconds>] [mem=<MB>]
```

For example, from the collective operations testlist:

```
allred 4 arg=-count=10
allred 7 arg=-count=10
allred 4 arg=-count=100
allredmany 4
```

This runs the `allred` test with 4 and 7 processes and varying count values, followed by the `allredmany` test with 4 processes.

Special testlist files exist for specific environments:
- `testlist.gpu` - Tests specific to GPU acceleration
- `testlist.dtp` - Tests using the Datatype Pool (DTP) framework

Sources:
- [test/mpi/coll/testlist.in:1-230]()
- [test/mpi/pt2pt/testlist.in:1-84]()
- [test/mpi/coll/testlist.gpu:1-43]()
- [test/mpi/pt2pt/testlist.gpu:1-23]()

### Makefile Integration

Tests are built using automake-based Makefiles that define the test programs to be built. These Makefiles include common definitions from `Makefile_single.mtest` and often have custom build rules for specific tests that require special compilation flags.

```mermaid
flowchart LR
    subgraph "Test Building System"
        direction TB
        automake["Automake"]
        makefile_single["Makefile_single.mtest"]
        category_makefile["Category Makefile.am"]
        test_src["Test Source (.c)"]
        test_bin["Test Binary"]
    end

    automake --> category_makefile
    makefile_single --> category_makefile
    category_makefile --> test_bin
    test_src --> test_bin
```

Sources:
- [test/mpi/coll/Makefile.am:1-156]()
- [test/mpi/pt2pt/Makefile.am:1-79]()

## Test Support Frameworks

### MTest Framework

MTest is a utility framework that provides helper functions for test initialization, communication pattern creation, buffer management, and result reporting. Key functions include:

- `MTest_Init()` / `MTest_Finalize()` - Test initialization and cleanup
- `MTestGetIntracomm()` / `MTestGetIntercomm()` - Create test communicators
- `MTestPrintfMsg()` - Controlled test output
- `MTestMalloc()` / `MTestFree()` - Memory management for different memory types

Example usage from tests:

```c
MTest_Init(&argc, &argv);
// Test code here
MTest_Finalize(errs);
return MTestReturnValue(errs);
```

Sources:
- [test/mpi/pt2pt/multi_psend_derived.c:10-89]()
- [test/mpi/pt2pt/many_isend.c:10-73]()
- [test/mpi/coll/uoplong.c:6-114]()

### Datatype Pool (DTP) Framework

The DTP framework provides systematic testing of MPI operations across a wide variety of datatypes. It creates pools of different data types (basic, derived, nested) to test MPI functions with diverse data representations.

This is particularly important for thoroughly testing operations like send/receive and collectives with different data layouts.

Sources:
- [test/mpi/coll/allgather_gpu.c:10-119]()
- [test/mpi/pt2pt/pipeline.c:10-135]()

## Memory Type Testing

MPICH's testing framework has special support for testing with different memory types, particularly important for GPU-accelerated operations. Memory types include:

- Host memory (CPU)
- Registered host memory
- Device memory (GPU)
- Shared memory

Tests can specify different memory types for send and receive buffers to ensure proper handling of heterogeneous memory operations.

```mermaid
flowchart TD
    subgraph "Memory Type Testing Flow"
        direction TB
        testinit["Test Initialization"]
        allocmem["MTestMalloc(size, memtype, ...)"]
        setup["Set up test data in host memory"]
        copy["MTestCopyContent(host, device, ...)"]
        mpiop["Call MPI operation with device buffers"]
        copyback["MTestCopyContent(device, host, ...)"]
        verify["Verify results in host memory"]
    end

    testinit --> allocmem
    allocmem --> setup
    setup --> copy
    copy --> mpiop
    mpiop --> copyback
    copyback --> verify
```

Sources:
- [test/mpi/coll/allgather_gpu.c:48-94]()
- [test/mpi/coll/bcast_gpu.c:38-82]()
- [test/mpi/pt2pt/pipeline.c:43-113]()

## Test Categories and Special Tests

### Basic Functionality Tests

These tests verify that basic MPI operations work correctly under normal conditions. They typically use small messages and simple communicators.

Example: Basic point-to-point communication tests that verify send/receive operations.

Sources:
- [test/mpi/pt2pt/sendrecv1.c]()

### Edge Case Tests

These tests ensure that MPI functions handle extreme conditions correctly:

- Zero-count messages
- Very large messages
- Null processes
- Invalid requests

Example: The `huge_anysrc` test verifies handling of very large messages with wildcard receives:

Sources:
- [test/mpi/pt2pt/huge_anysrc.c:1-54]()
- [test/mpi/pt2pt/huge_dupcomm.c:1-61]()
- [test/mpi/pt2pt/huge_ssend.c:1-46]()
- [test/mpi/pt2pt/huge_underflow.c:1-51]()

### Large Count Tests

These tests verify handling of counts larger than INT_MAX, testing the large-count API extensions in MPI-4.0:

```c
MPI_Count count = (MPI_Count) INT_MAX + 100;
MPI_Send_c(sendbuf, count, datatype, dest, tag, comm);
```

Sources:
- [test/mpi/coll/coll_large.c:1-910]()
- [test/mpi/pt2pt/pt2pt_large.c:1-125]()
- [test/mpi/datatype/type_large.c:1-138]()

### GPU-Aware Tests

These tests verify MPI operations with GPU memory. They use different memory types for send and receive buffers to ensure proper handling of device memory.

```c
// Example GPU test pattern
MTestMalloc(count * size * sizeof(int), memtype, &sendbuf_h, &sendbuf, rank);
set_sendbuf(rank, size, count, sendbuf_h);
MTestCopyContent(sendbuf_h, sendbuf, count * size * sizeof(int), memtype);
MPI_Bcast(sendbuf, count, MPI_INT, root, comm);
MTestCopyContent(sendbuf, sendbuf_h, count * size * sizeof(int), memtype);
check_buf(size, count, &errs, sendbuf_h, root);
```

Sources:
- [test/mpi/coll/bcast_gpu.c:38-82]()
- [test/mpi/coll/allgather_gpu.c:48-94]()
- [test/mpi/coll/allgatherv_gpu.c:52-104]()
- [test/mpi/coll/alltoall_gpu.c:56-102]()

## Test Patterns

### Functional Test Pattern

Most tests follow a common pattern:

1. Initialize the MTest framework
2. Set up test parameters and buffers
3. Execute the MPI operation being tested
4. Verify the results
5. Clean up and report errors

Example from `allgather_gpu.c`:

```c
MTest_Init(&argc, &argv);
// Parse arguments
struct dtp_args dtp_args;
dtp_args_init(&dtp_args, MTEST_COLL_NOCOUNT, argc, argv);
while (dtp_args_get_next(&dtp_args)) {
    errs += test_allgather(dtp_args.u.coll.oddmem, dtp_args.u.coll.evenmem);
}
dtp_args_finalize(&dtp_args);
MTest_Finalize(errs);
return MTestReturnValue(errs);
```

Sources:
- [test/mpi/pt2pt/many_isend.c:18-72]()
- [test/mpi/coll/allgather_gpu.c:96-120]()

### Persistent Operations Test Pattern

Tests for persistent operations typically:
1. Create the persistent request
2. Start the operation
3. Wait for completion
4. Verify the results
5. Free the request

Sources:
- [test/mpi/pt2pt/multi_psend_derived.c:40-85]()
- [test/mpi/pt2pt/inactivereq.c:42-198]()
- [test/mpi/coll/p_inactive.c:15-80]()

## Adding New Tests

When adding a new test to MPICH, follow these guidelines:

1. Place the test in the appropriate category directory
2. Add the test to the corresponding Makefile.am
3. Add the test to the testlist file with appropriate parameters
4. Use the MTest framework for initialization and cleanup
5. For datatype testing, consider using the DTP framework
6. For GPU testing, use MTestMalloc/MTestFree and MTestCopyContent

## Testing Environment Variables

Many tests support environment variables to control their behavior. Common variables include:

| Environment Variable | Purpose |
|---------------------|---------|
| `MPIR_CVAR_*` | Control MPICH runtime configuration variables |
| `MPITEST_VERBOSE` | Control test verbosity level |
| `MTEST_GPU_VISIBILITY_AFFINITY` | Control GPU visibility to processes |

Sources:
- [test/mpi/pt2pt/testlist.in:4-6]()
- [test/mpi/coll/testlist.gpu:12-16]()

## Expected Failure Handling (XFAIL System)

MPICH includes a sophisticated expected failure system that allows tests to be marked as expected to fail under specific conditions. This enables comprehensive testing while accommodating known issues, platform limitations, and temporary regressions.

### XFAIL Configuration Format

The expected failure configuration is defined in `test/mpi/maint/jenkins/xfail.conf` using a condition-based syntax:

```
[jobname] [compiler] [jenkins_configure] [netmod] [queue] [regex] [ticket reference] [testlist]
```

Example configurations:
```
* * * ch4:ofi *         /^idup_comm_gen/ xfail=ticket3794        threads/comm/testlist
* * nofast * *          /^large_acc_flush_local/ xfail=issue4663 rma/testlist
* gnu debug ch3:tcp osx /^namepubx/             xfail=issue3506 cxx/spawn/testlist
```

### XFAIL Application Process

The `set_xfail.py` script processes XFAIL configurations and applies them to testlist files:

```mermaid
flowchart TD
    subgraph "XFAIL Processing Flow"
        direction TB
        xfail_conf["xfail.conf<br/>Configuration File"]
        parse_args["parse_args()<br/>Parse job parameters"]
        load_conf["load_xfail_conf()<br/>Load and match conditions"]
        apply_xfails["apply_xfails()<br/>Modify testlist files"]
        test_execution["Test Execution<br/>with expected failures"]
    end

    xfail_conf --> load_conf
    parse_args --> load_conf
    load_conf --> apply_xfails
    apply_xfails --> test_execution
```

### XFAIL Condition Types

| Condition | Purpose | Examples |
|-----------|---------|----------|
| `jobname` | Jenkins job pattern matching | `mpich-main-tcp`, `*-arm.*` |
| `compiler` | Compiler-specific issues | `gnu`, `solstudio`, `*` |
| `jenkins_configure` | Build configuration | `debug`, `asan`, `pmix` |
| `netmod` | Network module | `ch4:ofi`, `ch3:tcp`, `ch4:ucx` |
| `queue` | Platform/architecture | `ubuntu32`, `freebsd64`, `osx` |

Sources:
- [test/mpi/maint/jenkins/xfail.conf:1-124]()
- [test/mpi/maint/jenkins/set_xfail.py:1-141]()

## Continuous Integration and Jenkins Support

MPICH uses Jenkins for continuous integration with sophisticated job configuration and automated testing across multiple platforms and configurations.

### Jenkins Job States

The CI system tracks multiple state dimensions for each test run:

```mermaid
flowchart LR
    subgraph "Jenkins State Tracking"
        direction TB
        jobname["Job Name<br/>(e.g., mpich-main-tcp)"]
        compiler["Compiler<br/>(gnu, intel, clang)"]
        config["Jenkins Configure<br/>(debug, release, asan)"]
        netmod["Network Module<br/>(ch4:ofi, ch3:tcp)"]
        queue["Queue/Platform<br/>(ubuntu32, freebsd64)"]
    end

    jobname --> match_states
    compiler --> match_states
    config --> match_states
    netmod --> match_states
    queue --> match_states

    match_states["match_states()<br/>Condition Evaluation"] --> apply_xfail["Apply XFAIL Rules"]
```

### Platform-Specific Handling

The CI system handles platform-specific issues through targeted XFAIL rules:

- **32-bit Architectures**: Memory limitations for large count tests
- **ARM Platforms**: Performance-sensitive tests adjusted for slower hardware
- **macOS (OSX)**: C++ exception handling differences
- **FreeBSD**: Threading and mutex fairness issues
- **GPU Platforms**: Device-specific memory handling limitations

Example platform-specific rules:
```
# ARM servers performance adjustments
mpich-.*-arm.* * * * * /^sendflood /          xfail=ticket0       pt2pt/testlist
mpich-.*-arm.* * * * * /^nonblocking3 /       xfail=ticket0       coll/testlist

# 32-bit memory limitations
* * * * ubuntu32        /^getfence1 [0-9]* arg=-type=.* arg=-count=16000000/     xfail=ticket0   rma/testlist.dtp
```

Sources:
- [test/mpi/maint/jenkins/xfail.conf:44-51]()
- [test/mpi/maint/jenkins/xfail.conf:96-101]()
- [test/mpi/maint/jenkins/set_xfail.py:48-56]()

## Validation Strategies

### Multi-Dimensional Test Coverage

MPICH employs several validation strategies to ensure comprehensive coverage:

```mermaid
flowchart TD
    subgraph "Validation Dimensions"
        direction TB
        functionality["Functionality<br/>• Point-to-point<br/>• Collectives<br/>• RMA<br/>• Datatypes"]
        scale["Scale Testing<br/>• Small messages<br/>• Large messages<br/>• Large counts (>INT_MAX)"]
        memory["Memory Types<br/>• Host memory<br/>• Device memory<br/>• Shared memory"]
        platforms["Platform Coverage<br/>• x86/ARM<br/>• 32/64-bit<br/>• Multiple OS"]
        configs["Configuration Matrix<br/>• Debug/Release<br/>• Different netmods<br/>• Threading modes"]
    end

    functionality --> validation_matrix["Comprehensive<br/>Validation Matrix"]
    scale --> validation_matrix
    memory --> validation_matrix
    platforms --> validation_matrix
    configs --> validation_matrix
```

### Edge Case and Stress Testing

Specialized tests verify handling of extreme conditions:

- **Large Count Tests**: Verify MPI-4.0 large count APIs with counts > `INT_MAX`
- **Memory Stress Tests**: Test with very large messages and memory pressure
- **Zero-Count Operations**: Ensure proper handling of empty operations
- **Timeout and Cancellation**: Verify request cancellation and timeout handling

### GPU-Aware Validation

GPU testing uses systematic memory type combinations:

```mermaid
flowchart LR
    subgraph "GPU Memory Type Matrix"
        direction TB
        host_host["Host → Host"]
        host_device["Host → Device"]
        device_host["Device → Host"]
        device_device["Device → Device"]
        shared_shared["Shared → Shared"]
        reg_host["Registered Host"]
    end

    test_framework["GPU Test Framework"] --> host_host
    test_framework --> host_device
    test_framework --> device_host
    test_framework --> device_device
    test_framework --> shared_shared
    test_framework --> reg_host
```

Sources:
- [test/mpi/coll/testlist.gpu:21-36]()
- [test/mpi/pt2pt/testlist.gpu:5-20]()
- [test/mpi/coll/coll_large.c:143-181]()

## Running Tests and Validation

### Test Execution Modes

Tests can be executed in several modes depending on validation needs:

```mermaid
flowchart TD
    subgraph "Test Execution Modes"
        direction TB
        configure["./configure with<br/>test options"]
        make_build["make<br/>(build tests)"]
        individual["Individual Test<br/>./testname args"]
        suite["Test Suite<br/>make testing"]
        ci_mode["CI Mode<br/>Jenkins automation"]
        xfail_apply["set_xfail.py<br/>Apply expected failures"]
    end

    configure --> make_build
    make_build --> individual
    make_build --> suite
    make_build --> ci_mode
    ci_mode --> xfail_apply
    xfail_apply --> suite
```

### Validation Report Generation

The testing system generates comprehensive reports including:
- Pass/fail status for each test
- Expected failure tracking
- Performance metrics where applicable
- Platform-specific result summaries
- Regression detection

Sources:
- [test/mpi/.gitignore:4-5]()
- [test/mpi/maint/jenkins/set_xfail.py:93-122]()

## Special Test Types

### Non-blocking Collective Tests

These tests verify that non-blocking collective operations properly complete and provide the expected results:

```c
MPI_Request req;
MPI_Ibcast_c(buf, count, datatype, root, comm, &req);
MPI_Wait(&req, MPI_STATUS_IGNORE);
```

Sources:
- [test/mpi/coll/testlist.in:147-167]()
- [test/mpi/coll/coll_large.c:261-270]()

### Persistent Collective Tests

These tests verify the new persistent collective operations introduced in MPI-4.0:

```c
MPI_Request req;
MPI_Bcast_init(&a, 1, MPI_INT, 0, MPI_COMM_WORLD, MPI_INFO_NULL, &req);
MPI_Start(&req);
MPI_Wait(&req, &status);
MPI_Request_free(&req);
```

Sources:
- [test/mpi/coll/testlist.in:190-215]()
- [test/mpi/coll/p_inactive.c:15-80]()

### Neighborhood Collective Tests

These tests verify operations on virtual topologies:

Sources:
- [test/mpi/coll/testlist.in:169-176]()
- [test/mpi/coll/neighb_alltoallw2.c:13-74]()

---


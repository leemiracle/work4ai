<!-- source: DeepWiki mcp.deepwiki.com · repo parallel101/course · page 3 Concurrency and Atomic Operations · fetched 2026-11-17 -->

# Concurrency and Atomic Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [05/00_time/01/main.cpp](05/00_time/01/main.cpp)
- [05/00_time/03/CMakeLists.txt](05/00_time/03/CMakeLists.txt)
- [05/00_time/03/main.cpp](05/00_time/03/main.cpp)
- [05/00_time/03/run.sh](05/00_time/03/run.sh)
- [05/07_atomic/06/main.cpp](05/07_atomic/06/main.cpp)
- [05/07_atomic/07/main.cpp](05/07_atomic/07/main.cpp)
- [05/07_atomic/08/CMakeLists.txt](05/07_atomic/08/CMakeLists.txt)
- [05/07_atomic/08/main.cpp](05/07_atomic/08/main.cpp)
- [05/07_atomic/08/run.sh](05/07_atomic/08/run.sh)
- [05/07_atomic/09/pseudo.cpp](05/07_atomic/09/pseudo.cpp)
- [05/slides.pptx](05/slides.pptx)
- [slides/atomic/CMakeLists.txt](slides/atomic/CMakeLists.txt)
- [slides/atomic/armshell.sh](slides/atomic/armshell.sh)
- [slides/atomic/example.cpp](slides/atomic/example.cpp)
- [slides/atomic/fetch_add.cpp](slides/atomic/fetch_add.cpp)
- [slides/atomic/introduction.cpp](slides/atomic/introduction.cpp)
- [slides/atomic/main.cpp](slides/atomic/main.cpp)
- [slides/atomic/memory_order.cpp](slides/atomic/memory_order.cpp)
- [slides/atomic/mtpool.hpp](slides/atomic/mtpool.hpp)
- [slides/atomic/protect_other.cpp](slides/atomic/protect_other.cpp)
- [slides/atomic/run.sh](slides/atomic/run.sh)
- [slides/bench/main.cpp](slides/bench/main.cpp)

</details>



This page documents the concurrency and atomic operations concepts covered in the course, focusing on how modern C++ enables safe multithreaded programming. It explains atomic operations, memory ordering models, and synchronization techniques used throughout the codebase.

For details about the testing framework used to demonstrate these concepts, see [MTTest Framework](#3.1). For implementation of specific synchronization primitives, see [Thread Synchronization Primitives](#3.2).

## Fundamentals of Atomic Operations

Atomic operations are operations that complete in a single step relative to other threads. They are fundamental building blocks for creating thread-safe code without using locks. The C++ Standard Library provides atomic types through the `<atomic>` header.

```mermaid
graph TD
    A["Atomic Operations"] --> B["Atomicity"]
    A --> C["Memory Ordering"]
    B --> D["Indivisible Operations"]
    B --> E["No Race Conditions"]
    C --> F["seq_cst (Sequential Consistency)"]
    C --> G["acq_rel (Acquire-Release)"]
    C --> H["relaxed (Relaxed Ordering)"]
```

Without proper synchronization, threads accessing shared data can lead to race conditions, as demonstrated in the fetch_add example:

Sources:
- [slides/atomic/fetch_add.cpp:3-17]()
- [slides/atomic/introduction.cpp]()

## Memory Ordering Models

C++ provides several memory ordering models that define the constraints on memory operations:

### Sequential Consistency (seq_cst)

The strongest and most intuitive model where all operations appear to execute in program order across all threads. This is the default model but has the highest performance cost.

```cpp
// All memory operations are synchronized across threads
ready.store(1, std::memory_order_seq_cst);
while (ready.load(std::memory_order_seq_cst) == 0);
```

### Acquire-Release Semantics

A middle ground that establishes synchronizes-with relationships:
- `release`: All previous writes by the thread are visible to threads that acquire the same variable
- `acquire`: All subsequent reads will see writes released by other threads

```cpp
// Thread 1 releases (publishes) data
data = 42;
ready.store(1, std::memory_order_release);

// Thread 2 acquires and can see the released data
while (ready.load(std::memory_order_acquire) == 0);
result = data;  // Safe, guaranteed to see 42
```

### Relaxed Ordering

The weakest model providing only atomicity without ordering guarantees, offering best performance but requiring careful use:

```cpp
// No memory ordering guarantees, only atomicity
counter.fetch_add(1, std::memory_order_relaxed);
```

Sources:
- [slides/atomic/memory_order.cpp]()
- [slides/atomic/protect_other.cpp:25-118]()

## Thread Synchronization with Atomic Operations

The codebase demonstrates several thread synchronization techniques using atomic operations:

```mermaid
sequenceDiagram
    participant T1 as "Thread 1"
    participant Memory as "Memory"
    participant T2 as "Thread 2"
    
    T1->>Memory: data = 42 (non-atomic)
    T1->>Memory: flag.store(1, release)
    Note over Memory: Release creates happens-before relationship
    T2->>Memory: while (flag.load(acquire) == 0);
    Note over Memory: Acquire synchronizes-with release
    T2->>Memory: Read data (guaranteed to see 42)
```

Sources:
- [slides/atomic/main.cpp:48-133]()
- [slides/atomic/protect_other.cpp:64-82]()

## Barriers and Synchronization Points

Barriers ensure all threads reach a certain point before any can proceed further:

### Standard Library Barrier

C++20 introduced `std::barrier` for synchronizing multiple threads:

```mermaid
graph LR
    A["Thread 0"] -->|"arrive_and_wait()"| D["std::barrier"]
    B["Thread 1"] -->|"arrive_and_wait()"| D
    C["Thread 2"] -->|"arrive_and_wait()"| D
    D -->|"release when all arrive"| E["Threads continue"]
```

### Custom Spin Barrier Implementation

The course implements a custom spin barrier using atomic operations:

```mermaid
graph TD
    A["MySpinBarrier"] --> B["counter.fetch_sub(1)"]
    B -->|"returns 1"| C["Last thread"]
    B -->|"returns > 1"| D["Not last thread"]
    C --> E["Reset counter"]
    C --> F["Increment step (release)"]
    D --> G["Wait for step change (acquire)"]
    F --> H["All threads continue"]
    G --> H
```

Sources:
- [slides/atomic/main.cpp:21-46]()
- [slides/atomic/main.cpp:141-193]()

## Common Atomic Operations

### Atomic Read-Modify-Write Operations

These operations perform a read and a write as a single indivisible unit:

| Operation | Description | Example |
|-----------|-------------|---------|
| `fetch_add` | Atomically adds a value and returns old value | `counter.fetch_add(1)` |
| `fetch_sub` | Atomically subtracts a value and returns old value | `counter.fetch_sub(1)` |
| `exchange` | Atomically replaces value and returns old value | `counter.exchange(new_value)` |
| `compare_exchange_strong` | Atomically compares and conditionally exchanges | `counter.compare_exchange_strong(expected, desired)` |

Sources:
- [slides/atomic/fetch_add.cpp:19-49]()
- [05/07_atomic/07/main.cpp]()
- [05/07_atomic/08/main.cpp]()

### Race Condition Examples

The codebase demonstrates how race conditions occur and how to avoid them:

```mermaid
sequenceDiagram
    participant T1 as "Thread 1"
    participant Memory as "Memory"
    participant T2 as "Thread 2"
    
    Note over T1, T2: Race Condition
    T1->>Memory: Read data (0)
    T2->>Memory: Read data (0)
    T1->>Memory: Write data+1 (1)
    T2->>Memory: Write data+1 (1)
    Note over Memory: Expected: 2, Actual: 1
    
    Note over T1, T2: Atomic Solution
    T1->>Memory: data.fetch_add(1) → 0→1
    T2->>Memory: data.fetch_add(1) → 1→2
    Note over Memory: Expected: 2, Actual: 2
```

Sources:
- [slides/atomic/fetch_add.cpp:3-65]()

## MTTest Framework for Atomic Testing

The MTTest framework is used throughout the course to test multithreaded behavior:

```mermaid
graph TD
    A["MTTest::runTest<TestClass>"] --> B["Create MTTestPool"]
    B --> C["Launch test threads"]
    C --> D["Run TestClass::entry<N>() methods"]
    D --> E["Collect and display results"]
    
    F["TestClass"] --> G["entry<0>()"]
    F --> H["entry<1>()"]
    F --> I["entry<2>()"]
    F --> J["teardown()"]
```

The framework creates multiple threads that execute different entry points in the test class, allowing the demonstration of concurrency behaviors and race conditions.

Sources:
- [slides/atomic/mtpool.hpp:76-290]()
- [slides/atomic/main.cpp:237-246]()

## Practical Applications

### Thread-Safe Counters

Atomic variables can be used to create thread-safe counters for allocation and coordination:

```cpp
// Thread-safe allocation of indices in an array
int index = counter.fetch_add(1);
data[index] = value;
```

Sources:
- [05/07_atomic/06/main.cpp:10-30]()

### Protecting Non-Atomic Data

Atomic variables can protect access to non-atomic data through proper memory ordering:

```cpp
// Thread 1
data = 42;             // Non-atomic data
flag.store(1, release); // Atomic flag with release ordering

// Thread 2
while (!flag.load(acquire)); // Wait with acquire ordering
use(data);                   // Safe to access non-atomic data
```

Sources:
- [slides/atomic/protect_other.cpp:64-82]()

## Best Practices

1. **Use appropriate memory ordering**: Choose the weakest memory ordering that satisfies your requirements to maximize performance.

2. **Avoid common pitfalls**:
   - Don't use atomic variables like regular variables (`data = data + 1` vs. `data.fetch_add(1)`)
   - Remember that relaxed ordering doesn't provide any synchronization guarantees

3. **Test thoroughly**: Use the MTTest framework to verify concurrent behavior in different scenarios.

4. **Consider performance implications**: Stronger memory ordering models have higher performance costs.

Sources:
- [slides/atomic/fetch_add.cpp:51-65]()
- [slides/atomic/protect_other.cpp:1-22]()

## Conclusion

Understanding atomic operations and memory ordering is essential for writing correct and efficient concurrent code. The course provides comprehensive examples and a testing framework to explore these concepts in practice.

For lock-free data structures built on these concepts, see [Lock-free Data Structures](#3.3).

---


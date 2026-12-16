<!-- source: DeepWiki mcp.deepwiki.com · repo gnuradio/gnuradio · page 2 GNU Radio Runtime · fetched 2026-11-19 -->

# GNU Radio Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Modules/FindMPLIB.cmake](cmake/Modules/FindMPLIB.cmake)
- [cmake/Modules/GrMiscUtils.cmake](cmake/Modules/GrMiscUtils.cmake)
- [cmake/Modules/GrVersion.cmake](cmake/Modules/GrVersion.cmake)
- [config.h.in](config.h.in)
- [gnuradio-runtime/CMakeLists.txt](gnuradio-runtime/CMakeLists.txt)
- [gnuradio-runtime/gnuradio-runtime.pc.in](gnuradio-runtime/gnuradio-runtime.pc.in)
- [gnuradio-runtime/include/gnuradio/CMakeLists.txt](gnuradio-runtime/include/gnuradio/CMakeLists.txt)
- [gnuradio-runtime/include/gnuradio/block.h](gnuradio-runtime/include/gnuradio/block.h)
- [gnuradio-runtime/include/gnuradio/block_detail.h](gnuradio-runtime/include/gnuradio/block_detail.h)
- [gnuradio-runtime/include/gnuradio/buffer.h](gnuradio-runtime/include/gnuradio/buffer.h)
- [gnuradio-runtime/include/gnuradio/buffer_reader.h](gnuradio-runtime/include/gnuradio/buffer_reader.h)
- [gnuradio-runtime/include/gnuradio/flowgraph.h](gnuradio-runtime/include/gnuradio/flowgraph.h)
- [gnuradio-runtime/include/gnuradio/version.h.in](gnuradio-runtime/include/gnuradio/version.h.in)
- [gnuradio-runtime/lib/CMakeLists.txt](gnuradio-runtime/lib/CMakeLists.txt)
- [gnuradio-runtime/lib/block.cc](gnuradio-runtime/lib/block.cc)
- [gnuradio-runtime/lib/block_detail.cc](gnuradio-runtime/lib/block_detail.cc)
- [gnuradio-runtime/lib/block_executor.cc](gnuradio-runtime/lib/block_executor.cc)
- [gnuradio-runtime/lib/buffer.cc](gnuradio-runtime/lib/buffer.cc)
- [gnuradio-runtime/lib/buffer_reader.cc](gnuradio-runtime/lib/buffer_reader.cc)
- [gnuradio-runtime/lib/flat_flowgraph.cc](gnuradio-runtime/lib/flat_flowgraph.cc)
- [gnuradio-runtime/lib/flat_flowgraph.h](gnuradio-runtime/lib/flat_flowgraph.h)
- [gnuradio-runtime/lib/flowgraph.cc](gnuradio-runtime/lib/flowgraph.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt](gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h](gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/buffer_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/buffer_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/buffer_reader_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/buffer_reader_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc](gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/rpccallbackregister_base_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/rpccallbackregister_base_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/rpcmanager_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/rpcmanager_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/rpcserver_booter_base_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/rpcserver_booter_base_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/tagged_stream_block_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/tagged_stream_block_python.cc)
- [gr-blocks/lib/check_lfsr_32k_s_impl.cc](gr-blocks/lib/check_lfsr_32k_s_impl.cc)
- [gr-blocks/lib/qa_block_tags.cc](gr-blocks/lib/qa_block_tags.cc)
- [gr-iio/lib/pluto_utils.cc](gr-iio/lib/pluto_utils.cc)
- [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/CMakeLists.txt)
- [gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt)

</details>



The GNU Radio Runtime is the core foundation of the GNU Radio signal processing framework. It provides the fundamental infrastructure that enables blocks to process data, connect with each other, and create complex signal processing systems. This page explains the key components of the runtime system, how data flows between blocks, and the underlying mechanisms that make GNU Radio work.

For information on specific signal processing blocks, see [Signal Processing Blocks](#4). For information on GNU Radio Companion, see [GNU Radio Companion (GRC)](#3).

## Runtime Architecture

```mermaid
graph TD
    subgraph "GNU Radio Runtime Core"
        Block["gr::block<br/>(Base Signal Processing Block)"]
        Buffer["gr::buffer<br/>(Data Exchange)"]
        BufferReader["gr::buffer_reader<br/>(Buffer Access)"]
        BlockDetail["gr::block_detail<br/>(Block Implementation)"]
        BlockExecutor["block_executor<br/>(Work Function Execution)"]
        Scheduler["gr::scheduler<br/>(Block Execution Scheduling)"]
    end

    Block --- BlockDetail
    Block --> Buffer
    Buffer --> BufferReader
    BlockDetail --> BufferReader
    BlockExecutor --> Block
    Scheduler --> BlockExecutor

    classDef nocolor stroke:#333,stroke-width:1px;
    class Block,Buffer,BlockDetail,Scheduler nocolor;
```

The GNU Radio Runtime consists of several key components that work together to create a signal processing system:

- **Block**: The fundamental signal processing unit
- **Buffer**: Memory management for data exchange between blocks
- **Buffer Reader**: Interface for blocks to read data from buffers
- **Block Detail**: Implementation details of a block
- **Block Executor**: Executes the processing function of a block
- **Scheduler**: Controls when blocks execute

Sources: [gnuradio-runtime/include/gnuradio/block.h](), [gnuradio-runtime/lib/block.cc](), [gnuradio-runtime/include/gnuradio/buffer.h](), [gnuradio-runtime/lib/buffer.cc](), [gnuradio-runtime/lib/block_executor.cc]()

## Block Framework

```mermaid
classDiagram
    class basic_block {
        <<abstract>>
        +unique_id(): long
        +name(): string
        +symbol_name(): string
        +input_signature(): io_signature
        +output_signature(): io_signature
        +message_port_register_in()
        +message_port_register_out()
    }
    
    class block {
        <<abstract>>
        +forecast(noutput_items, ninput_items_required)
        +general_work(noutput_items, ninput_items, input_items, output_items): int
        +start(): bool
        +stop(): bool
        +history(): unsigned
        +set_history(history): void
        +consume(which_input, how_many_items): void
        +consume_each(how_many_items): void
        +produce(which_output, how_many_items): void
    }
    
    class sync_block {
        +work(noutput_items, input_items, output_items): int
    }
    
    class sync_decimator {
        -d_decimation: int
        +work(noutput_items, input_items, output_items): int
    }
    
    class sync_interpolator {
        -d_interpolation: int
        +work(noutput_items, input_items, output_items): int
    }

    class tagged_stream_block {
        +work(noutput_items, input_items, output_items): int
    }
    
    basic_block <|-- block
    block <|-- sync_block
    block <|-- tagged_stream_block
    sync_block <|-- sync_decimator
    sync_block <|-- sync_interpolator
```

The block framework is a hierarchical class structure that defines how signal processing components are built in GNU Radio:

- **basic_block**: The abstract base class for all signal processing blocks, handling message passing, port registration, and I/O signatures
- **block**: The primary abstract class for signal flow graphs, handling data consumption and production, tag propagation, and buffer management
- **sync_block**: A block with synchronous input and output (1:1 ratio)
- **sync_decimator**: A block with decimation (N:1 ratio)
- **sync_interpolator**: A block with interpolation (1:N ratio)
- **tagged_stream_block**: A block that processes data in chunks delineated by stream tags

### Block Life Cycle

1. **Creation**: Blocks are created with input and output signatures defining the number and types of data streams
2. **Connection**: Blocks are connected to form a flowgraph
3. **Execution**: When the flowgraph runs:
   - The scheduler calls `forecast()` to determine input requirements
   - Then calls `general_work()` to process data
   - The block calls `consume()` and `produce()` to manage data flow
4. **Shutdown**: The `stop()` method is called when execution ends

Sources: [gnuradio-runtime/include/gnuradio/block.h:32-749](), [gnuradio-runtime/lib/block.cc:34-822]()

## Buffer System

```mermaid
graph LR
    subgraph "Block A (Producer)"
        A_Work["work()"]
        A_Produce["produce()"]
    end
    
    subgraph "Buffer"
        Write_Index["d_write_index"]
        Base["d_base (memory)"]
        Tags["d_item_tags<br/>(metadata)"]
    end
    
    subgraph "Block B (Consumer)"
        B_Forecast["forecast()"]
        B_Work["work()"]
        B_Consume["consume()"]
    end
    
    subgraph "Buffer Reader"
        Read_Index["d_read_index"]
    end
    
    A_Work --> A_Produce
    A_Produce --> Write_Index
    Write_Index --> Base
    Base --> Read_Index
    Read_Index --> B_Work
    B_Forecast --> B_Work
    B_Work --> B_Consume
    B_Consume --> Read_Index
    
    classDef nocolor stroke:#333,stroke-width:1px;
    class A_Work,Buffer,B_Work nocolor;
```

The buffer system is the foundation for data exchange between blocks. It manages how data moves from one block to another, handling memory allocation and access control.

### Key Components

- **Buffer**: Main memory container that holds data items
  - `d_base`: Base memory address
  - `d_bufsize`: Size in items
  - `d_write_index`: Current write position
  - `d_item_tags`: Tags associated with items

- **Buffer Reader**: Interface for blocks to read from a buffer
  - `d_read_index`: Current read position
  - Connected to a specific block

### Buffer Types

GNU Radio supports two buffer mapping types:

1. **Double-Mapped Buffer**: Maps the same physical memory twice in virtual memory, creating the appearance of a continuous buffer even when wrapping around
2. **Single-Mapped Buffer**: Uses a single memory mapping and handles the wrap-around explicitly

### Data Flow

1. Producer block calls `produce()` to indicate items were added
2. The buffer updates `d_write_index`
3. Consumer block's buffer reader tracks `d_read_index` 
4. Consumer calls `consume()` after processing, advancing `d_read_index`

This circular buffer design efficiently handles continuous data streams without frequent memory allocations.

Sources: [gnuradio-runtime/include/gnuradio/buffer.h:66-362](), [gnuradio-runtime/lib/buffer.cc:58-263](), [gnuradio-runtime/include/gnuradio/buffer_reader.h:52-389](), [gnuradio-runtime/lib/buffer_reader.cc:27-176]()

## Scheduler and Execution

```mermaid
graph TD
    subgraph "Scheduler Execution Flow"
        Start["Scheduler Starts"] --> CheckInput["Check Input Availability"]
        CheckInput -->|"Sufficient Input"| Forecast["Call block.forecast()"]
        CheckInput -->|"Insufficient Input"| BlockedIn["Blocked on Input"]
        Forecast --> CheckOutput["Check Output Space"]
        CheckOutput -->|"Sufficient Space"| ExecuteWork["Call block.general_work()"]
        CheckOutput -->|"Insufficient Space"| BlockedOut["Blocked on Output"]
        ExecuteWork --> ConsumeData["Block consumes input<br/>with consume()/consume_each()"]
        ExecuteWork --> ProduceData["Block produces output<br/>with produce()"]
        PropagateTags["Propagate Tags"]
        ExecuteWork --> PropagateTags
        PropagateTags --> ReadyForNext["Ready for Next Execution"]
    end
    
    classDef nocolor stroke:#333,stroke-width:1px;
    class Start,ExecuteWork,BlockedIn,BlockedOut nocolor;
```

The scheduler is responsible for executing blocks in a flowgraph, ensuring that each block processes data efficiently.

### Block Executor

The `block_executor` class manages the execution of a block:

1. **Input Check**: Determines if sufficient input data is available
2. **Forecast**: Calls the block's `forecast()` method to determine input requirements
3. **Output Check**: Ensures sufficient output buffer space is available
4. **Work Execution**: Calls the block's `general_work()` method
5. **Tag Propagation**: Handles tag propagation between connected blocks

### Execution States

- **READY**: Block is ready to execute
- **BLKD_IN**: Block is waiting for sufficient input data
- **BLKD_OUT**: Block is waiting for output buffer space
- **DONE**: Block has completed processing (e.g., source exhausted)

### Buffer Interaction During Execution

- Before work: Calculate available input items and output space
- During work: Process items, possibly adjust rates (for decimators/interpolators)
- After work: Update read/write pointers, propagate tags

### Thread Management

- Thread Priority: Can be set for each block
- Processor Affinity: Blocks can be assigned to specific CPU cores
- Performance Counters: Track work time, buffer fullness, throughput

Sources: [gnuradio-runtime/lib/block_executor.cc:242-789](), [gnuradio-runtime/include/gnuradio/block_detail.h:35-431](), [gnuradio-runtime/lib/block_detail.cc:26-436]()

## Tag System

The tag system provides a mechanism for associating metadata with stream items.

### Tag Structure

```mermaid
classDiagram
    class tag_t {
        +uint64_t offset
        +pmt::pmt_t key
        +pmt::pmt_t value
        +pmt::pmt_t srcid
    }
```

- **offset**: Sample index position in the stream
- **key**: Identifier for the type of tag (PMT symbol)
- **value**: The data/metadata value (PMT data type)
- **srcid**: Source block identifier (PMT symbol)

### Tag Propagation Policies

| Policy | Description |
|--------|-------------|
| TPP_DONT | Don't propagate tags |
| TPP_ALL_TO_ALL | Propagate tags from all inputs to all outputs |
| TPP_ONE_TO_ONE | Propagate tags from input N to output N (requires equal inputs/outputs) |
| TPP_CUSTOM | Block handles tag propagation in its own implementation |
| TPP_TSB | Special policy for tagged stream blocks |

### Adding and Retrieving Tags

```cpp
// Adding a tag to an output stream
add_item_tag(which_output, tag);

// Retrieving tags from an input stream
std::vector<tag_t> tags;
get_tags_in_range(tags, which_input, start_offset, end_offset);
```

The tag system allows blocks to associate metadata (e.g., timestamps, frequency markers, packet boundaries) with specific samples in a stream, enabling advanced processing scenarios.

Sources: [gnuradio-runtime/lib/block.cc:216-277](), [gnuradio-runtime/lib/block_executor.cc:111-241]()

## Performance Monitoring

GNU Radio includes a comprehensive performance monitoring system to help optimize flowgraphs.

### Performance Counters

- **noutput_items**: Number of items output in the last work call
- **nproduced**: Actual number of items produced
- **input_buffers_full**: How full the input buffers are (0.0-1.0)
- **output_buffers_full**: How full the output buffers are (0.0-1.0)
- **work_time**: Time spent in the work function
- **throughput**: Items per second processed

Each counter has instantaneous, average, and variance values.

### Counter Access

```python
# Python access example
block.pc_work_time()       # Instantaneous work time
block.pc_work_time_avg()   # Average work time
block.pc_throughput_avg()  # Average throughput
```

### Performance Analysis

The performance counters can help identify:
- Blocks that are computationally expensive
- Buffer bottlenecks
- Imbalanced processing rates
- Overall flowgraph throughput

Performance monitoring is conditionally compiled with the `GR_PERFORMANCE_COUNTERS` flag.

Sources: [gnuradio-runtime/include/gnuradio/block.h:578-706](), [gnuradio-runtime/lib/block.cc:554-759](), [gnuradio-runtime/lib/block_detail.cc:250-436]()

## Building Blocks with the Runtime

To create a signal processing block that integrates with the GNU Radio Runtime:

1. **Choose a base class**:
   - `sync_block`: For blocks with 1:1 input/output ratio
   - `sync_decimator`: For blocks that decimate (N:1)
   - `sync_interpolator`: For blocks that interpolate (1:N)
   - `block`: For blocks with variable or complex ratios

2. **Define I/O signatures**:
   - Specify number of input/output ports
   - Specify data types for each port

3. **Implement required methods**:
   - `forecast()`: Predicts input requirements
   - `general_work()` or `work()`: Performs the signal processing
   - Optionally `start()` and `stop()` for initialization/cleanup

4. **Handle data and tags**:
   - Call `consume()` to indicate processed inputs
   - Call `produce()` to indicate created outputs
   - Use tag methods to handle metadata

### Example Flow

```mermaid
sequenceDiagram
    participant Runtime
    participant Block as "Your Block"
    participant Input as "Input Buffer"
    participant Output as "Output Buffer"
    
    Runtime->>Block: start()
    activate Block
    Block->>Runtime: Return success
    deactivate Block
    
    loop For each work call
        Runtime->>Block: forecast(noutput_items, ninput_items_required)
        activate Block
        Block->>Runtime: Return ninput_items_required
        deactivate Block
        
        Runtime->>Block: general_work(noutput, ninput, input_items, output_items)
        activate Block
        Block->>Input: Process input data
        Block->>Output: Write output data
        Block->>Runtime: consume(n_consumed)
        Block->>Runtime: produce(n_produced)
        Block->>Runtime: Return WORK_CALLED_PRODUCE
        deactivate Block
    end
    
    Runtime->>Block: stop()
    activate Block
    Block->>Runtime: Return success
    deactivate Block
```

Sources: [gnuradio-runtime/include/gnuradio/block.h:148-203](), [gnuradio-runtime/lib/block.cc:93-102](), [gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc:69-75]()

## Runtime Configuration

The GNU Radio Runtime has several configuration options that affect performance and behavior:

### Buffer Size

The default buffer size between blocks is 32KB (defined as `GR_FIXED_BUFFER_SIZE`), but can be modified:

```python
# In Python
block.set_max_output_buffer(8192)  # Set max buffer size to 8192 items
block.set_min_output_buffer(1024)  # Set min buffer size to 1024 items
```

### Thread Priority

```python
# In Python
block.set_thread_priority(60)  # Set thread priority
```

### Performance Counter Options

Performance counters can be enabled/disabled at compile time:

```cmake
# In CMake
option(ENABLE_PERFORMANCE_COUNTERS "Enable block performance counters" ON)
```

### Memory Mapping Options

The buffer memory mapping type can be configured based on platform requirements:

```cmake
# In CMake
option(TRY_SHM_VMCIRCBUF "Try SHM VMCIRCBUF" ON)
```

Sources: [gnuradio-runtime/lib/block.cc:28-31](), [CMakeLists.txt:184-191](), [gnuradio-runtime/lib/CMakeLists.txt:295-305]()

## Integration with VOLK

The GNU Radio Runtime integrates with the Vector-Optimized Library of Kernels (VOLK) to accelerate signal processing operations.

```mermaid
graph LR
    subgraph "GNU Radio Runtime"
        Block["gr::block"]
        BufferSystem["Buffer System"]
    end
    
    subgraph "VOLK Library"
        Kernels["Optimized Vector Kernels"]
        Dispatcher["Architecture Dispatcher"]
    end
    
    Block -->|"Uses"| Kernels
    BufferSystem -->|"Memory alignment"| Kernels
    Kernels -->|"Selects optimal implementation"| Dispatcher
```

VOLK integration allows GNU Radio blocks to:
- Use SIMD-optimized implementations for vector operations
- Automatically select the best implementation for the current CPU
- Align memory buffers for optimal SIMD performance

The runtime checks for VOLK availability during configuration and links against it when found.

Sources: [CMakeLists.txt:346-363]()

## GNU Radio Runtime in Python

The GNU Radio Runtime provides Python bindings allowing blocks to be created and used in Python.

```mermaid
graph TD
    subgraph "C++ Runtime"
        BlockImpl["gr::block Implementation"]
        Buffer["gr::buffer"]
        Scheduler["Scheduler"]
    end
    
    subgraph "Python Bindings"
        PyBind11["PyBind11 Bindings"]
        BlockGateway["block_gateway"]
    end
    
    subgraph "Python API"
        PyBlock["gr.block Python Class"]
        PyTopBlock["gr.top_block"]
    end
    
    BlockImpl --> PyBind11
    Buffer --> PyBind11
    Scheduler --> PyBind11
    PyBind11 --> PyBlock
    BlockGateway --> PyBlock
    PyBlock --> PyTopBlock
```

### Python Block Gateway

The `block_gateway` class bridges C++ and Python, allowing Python classes to implement the block interface:

1. Python code inherits from a block class
2. The gateway forwards calls from the C++ scheduler to Python methods
3. Python implements `forecast()`, `general_work()`, etc.
4. Python can access buffer data, tags, and all block functionality

This approach provides full access to the runtime features while allowing blocks to be written in Python.

Sources: [gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc](), [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc](), [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h]()

## Summary

The GNU Radio Runtime is the foundation that enables the modular, efficient signal processing framework that GNU Radio provides. It handles:

- Signal processing block creation and interfacing
- Memory management and data exchange between blocks
- Efficient scheduling of block execution
- Metadata propagation through tag systems
- Performance monitoring and optimization
- Integration with VOLK for acceleration
- Python bindings for language flexibility

Understanding the runtime components is essential for building efficient signal processing systems with GNU Radio, whether using existing blocks or creating custom ones.

---


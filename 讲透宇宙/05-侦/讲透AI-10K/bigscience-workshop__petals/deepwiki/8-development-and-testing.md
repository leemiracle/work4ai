<!-- source: DeepWiki mcp.deepwiki.com · repo bigscience-workshop/petals · page 8 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tests.yaml](.github/workflows/run-tests.yaml)
- [.gitignore](.gitignore)
- [tests/test_aux_functions.py](tests/test_aux_functions.py)
- [tests/test_sequence_manager.py](tests/test_sequence_manager.py)
- [tests/test_server_stats.py](tests/test_server_stats.py)
- [tests/test_tensor_parallel.py](tests/test_tensor_parallel.py)

</details>



This document provides a guide for developers contributing to the Petals project, focusing on development practices, testing infrastructure, and debugging techniques. It covers the essential information needed to effectively test and maintain the codebase.

## Development Environment Setup

### Installing Development Dependencies

To set up a development environment for Petals, install the package with development dependencies:

```bash
pip install .[dev]
```

This command installs both the standard dependencies and additional packages required for testing and development.

Sources: [.github/workflows/run-tests.yaml:44]()

### Recommended Environment

For development, it's recommended to use:
- Python 3.8 - 3.11 (these versions are tested in CI)
- A virtual environment to isolate dependencies
- Git for version control

## Testing Framework

Petals uses PyTest as its primary testing framework, with several custom fixtures and testing patterns.

### Test Organization

```mermaid
graph TD
    TestDir["tests/ directory"]
    AuxTests["test_aux_functions.py<br>Utility function tests"]
    SequenceTests["test_sequence_manager.py<br>Sequence routing tests"]
    ServerTests["test_server_stats.py<br>Server statistics tests"]
    TPTests["test_tensor_parallel.py<br>Tensor parallelism tests"]
    Utils["test_utils.py<br>Shared test utilities"]
    
    TestDir --> AuxTests
    TestDir --> SequenceTests
    TestDir --> ServerTests
    TestDir --> TPTests
    TestDir --> Utils
    
    AuxTests --> Functions["pack_args_kwargs<br>measure_compute_rps<br>etc."]
    SequenceTests --> SeqManager["RemoteSequenceManager<br>make_sequence()"]
    ServerTests --> ServerInfo["Server information<br>cache management"]
    TPTests --> TPBlocks["TensorParallel blocks<br>gradient validation"]
```

Sources: [tests/test_aux_functions.py](), [tests/test_sequence_manager.py](), [tests/test_server_stats.py](), [tests/test_tensor_parallel.py]()

### PyTest Markers

Petals tests use several PyTest markers:

- `@pytest.mark.forked`: Used for tests that must run in a separate process to avoid interference with other tests
- `@pytest.mark.parametrize`: Used to run the same test function with different parameters

Example from the codebase:

```python
@pytest.mark.forked
@pytest.mark.parametrize("inference", [False, True])
@pytest.mark.parametrize("n_tokens", [1, 16])
@pytest.mark.parametrize("tensor_parallel", [False, True])
def test_compute_throughput(inference: bool, n_tokens: int, tensor_parallel: bool):
    # Test implementation
```

Sources: [tests/test_aux_functions.py:29-49]()

## Test Environment Setup

### Test Swarm Architecture

Petals tests use a minimal but complete swarm with multiple components:

```mermaid
graph TD
    TestRunner["PyTest<br>Test Runner"]
    Bootstrap["DHT Bootstrap Node<br>run_dht.py"]
    Server1["Server 1<br>Blocks 0-5<br>Auto-rebalancing"]
    Server2["Server 2<br>Fixed blocks 0-5"]
    Server3["Server 3<br>Blocks 0-14<br>Attn cache & chunking"]
    Server4["Server 4<br>Blocks 0-2<br>Tensor parallelism"]
    Client["Test Client<br>RemoteSequential"]
    
    TestRunner --> Bootstrap
    TestRunner --> Server1
    TestRunner --> Server2
    TestRunner --> Server3
    TestRunner --> Server4
    TestRunner --> Client
    
    Bootstrap -- "peer discovery" --> Server1
    Bootstrap -- "peer discovery" --> Server2
    Bootstrap -- "peer discovery" --> Server3
    Bootstrap -- "peer discovery" --> Server4
    
    Client -- "inference requests" --> Server1
    Client -- "inference requests" --> Server2
    Client -- "inference requests" --> Server3
    Client -- "inference requests" --> Server4
```

Sources: [.github/workflows/run-tests.yaml:52-90]()

### Setting Up a Test Environment Locally

To set up a test environment similar to what's used in CI:

1. Start the DHT bootstrap node:
   ```bash
   python -m petals.cli.run_dht \
     --identity_path tests/bootstrap.id \
     --host_maddrs /ip4/127.0.0.1/tcp/31337
   ```

2. Set up server nodes:
   ```bash
   export INITIAL_PEERS=/ip4/127.0.0.1/tcp/31337/p2p/QmS9KwZptnVdB9FFV7uGgaTq4sEKBwcYeKZDfSpyKDUd1g
   export MODEL_NAME="bigscience/bloom-560m"  # or another supported model
   
   # Server with auto-rebalancing
   python -m petals.cli.run_server $MODEL_NAME \
     --device cpu --torch_dtype float32 --initial_peers $INITIAL_PEERS \
     --num_blocks 5 --throughput 1 --mean_balance_check_period 10
   
   # Server with fixed blocks
   python -m petals.cli.run_server $MODEL_NAME \
     --device cpu --torch_dtype float32 --initial_peers $INITIAL_PEERS \
     --block_indices 0:5 --throughput 1 --identity_path tests/server2.id
   
   # Server for attention cache & chunking tests
   python -m petals.cli.run_server $MODEL_NAME \
     --device cpu --torch_dtype float32 --initial_peers $INITIAL_PEERS \
     --num_blocks 14 --throughput auto \
     --attn_cache_tokens 2048 --max_chunk_size_bytes 1024
   
   # Server for tensor parallelism tests (BLOOM only)
   python -m petals.cli.run_server $MODEL_NAME \
     --device cpu --torch_dtype float32 --initial_peers $INITIAL_PEERS \
     --block_indices 0:2 --throughput auto --tensor_parallel_devices cpu cpu
   ```

Sources: [.github/workflows/run-tests.yaml:54-84]()

## Running Tests

### Running Tests Locally

To run the full test suite:

```bash
pytest tests --durations=0 --durations-min=1.0 -v
```

To run a specific test:

```bash
pytest tests/test_aux_functions.py::test_compute_throughput -v
```

Environment variables used during testing:

```bash
# Share disk cache between Petals servers, clients, and HF Transformers
export TRANSFORMERS_CACHE=~/.cache/petals

# Required for macOS to handle forking correctly
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES

# Limit retries to see tracebacks instead of retrying indefinitely
export PETALS_MAX_RETRIES=10
```

Sources: [.github/workflows/run-tests.yaml:96-105]()

### Key Test Cases

#### 1. Utility Functions

Tests in `test_aux_functions.py` validate core utilities:

- `test_bnb_not_imported_when_unnecessary`: Ensures bitsandbytes is not imported unless needed
- `test_compute_throughput`: Validates throughput measurement functionality
- `test_pack_inputs`: Tests input packing/unpacking with complex nested structures

Sources: [tests/test_aux_functions.py:16-75]()

#### 2. Sequence Manager

Tests in `test_sequence_manager.py` validate routing behavior:

- Tests the creation of sequences in different modes
- Verifies proper shutdown behavior using a custom sequence manager

Sources: [tests/test_sequence_manager.py:16-57]()

#### 3. Server Statistics

Tests in `test_server_stats.py` validate server information:

- Tests cache token management across multiple sessions
- Verifies cache accounting is accurate

Sources: [tests/test_server_stats.py:12-39]()

#### 4. Tensor Parallelism

Tests in `test_tensor_parallel.py` validate tensor-parallel execution:

- Tests different configurations and device counts
- Verifies outputs and gradients match between regular and tensor-parallel blocks

Sources: [tests/test_tensor_parallel.py:13-49]()

## CI/CD Pipeline

### GitHub Actions Workflow

Petals uses GitHub Actions for continuous integration, with a comprehensive test matrix.

```mermaid
flowchart TD
    Trigger["Trigger:<br>Push to main<br>or Pull Request"]
    Setup["Setup:<br>Checkout Code<br>Install Python<br>Install Dependencies"]
    TestSwarm["Set Up Test Swarm:<br>1. Bootstrap DHT<br>2. Start Server 1 (auto-balancing)<br>3. Start Server 2 (fixed blocks)<br>4. Start Server 3 (attn cache)<br>5. Start Server 4 (tensor parallel)"]
    RunTests["Run Tests:<br>pytest tests"]
    Benchmarks["Verify Benchmarks:<br>benchmark_inference.py<br>benchmark_forward.py<br>benchmark_training.py"]
    Cleanup["Cleanup:<br>Stop servers<br>Stop DHT"]
    
    Trigger --> Setup
    Setup --> TestSwarm
    TestSwarm --> RunTests
    RunTests --> Benchmarks
    Benchmarks --> Cleanup
```

Sources: [.github/workflows/run-tests.yaml:9-120]()

### Test Matrix

Tests run across multiple configurations:

| Model | OS | Python Versions |
|-------|----|----|
| bigscience/bloom-560m | Ubuntu | 3.8, 3.11 |
| Maykeye/TinyLLama-v0 | Ubuntu | 3.8, 3.11 |
| Maykeye/TinyLLama-v0 | macOS | 3.10, 3.11 |
| artek0chumak/TestMixtral | Ubuntu | 3.8, 3.11 |

Sources: [.github/workflows/run-tests.yaml:10-21]()

## Writing Tests for Petals

### Test Structure

Tests in Petals follow a consistent pattern:

1. Mark test with appropriate PyTest markers
2. Set up test environment and prerequisites
3. Create test instances of required components
4. Exercise functionality and validate results
5. Clean up resources

Example test structure:

```python
@pytest.mark.forked
def test_component_functionality():
    # 1. Setup
    config = AutoDistributedConfig.from_pretrained(MODEL_NAME)
    dht = DHT(initial_peers=INITIAL_PEERS, client_mode=True, start=True)
    
    # 2. Create test components
    component = ComponentUnderTest(config, dht=dht)
    
    # 3. Exercise functionality
    result = component.some_method(test_input)
    
    # 4. Validate
    assert expected_condition(result)
    
    # 5. Cleanup
    component.shutdown()
    dht.shutdown()
```

### Custom Test Utilities

For complex testing scenarios, Petals uses custom test utilities:

```python
class RemoteSequenceManagerWithChecks(RemoteSequenceManager):
    """A sequence manager that signals if it was shut down"""

    def __init__(self, *args, _was_shut_down: threading.Event, **kwargs):
        super().__init__(*args, **kwargs)
        self._was_shut_down = _was_shut_down

    def shutdown(self):
        super().shutdown()
        assert not self.is_alive()
        self._was_shut_down.set()
```

Sources: [tests/test_sequence_manager.py:46-57]()

## Debugging Tests

### Common Issues

1. **Process Isolation**: Some tests modify global state and require the `@pytest.mark.forked` marker to avoid interference

2. **Resource Cleanup**: Ensure threads and processes are terminated properly after tests

3. **macOS Forking**: On macOS, set `OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES` to handle forking correctly

4. **Memory Requirements**: Tests may need increased swap space:
   ```yaml
   - name: Increase swap space
     if: ${{ matrix.os == 'ubuntu' }}
     uses: pierotofy/set-swap-space@master
     with:
       swap-size-gb: 10
   ```

Sources: [.github/workflows/run-tests.yaml:25-29](), [.github/workflows/run-tests.yaml:99-100]()

### Advanced Debugging Techniques

1. **Examining Server Logs**: Server logs can be monitored during test execution
   ```bash
   tail -n 100 -f bootstrap.log server*.log
   ```

2. **Limiting Retries**: Set `PETALS_MAX_RETRIES` to a low value to see errors instead of endless retries

3. **Test in Isolation**: Run specific tests in isolation to identify interference between tests

Sources: [.github/workflows/run-tests.yaml:87-88](), [.github/workflows/run-tests.yaml:103]()

## Benchmarking

After tests complete successfully, benchmarks are run to verify core functionality:

1. **Inference Benchmark**:
   ```bash
   python benchmarks/benchmark_inference.py --model $MODEL_NAME --initial_peers $INITIAL_PEERS --torch_dtype float32 --seq_len 3
   ```

2. **Forward Pass Benchmark**:
   ```bash
   python benchmarks/benchmark_forward.py --model $MODEL_NAME --initial_peers $INITIAL_PEERS --torch_dtype float32 --seq_len 3 --batch_size 3 --n_steps 1
   ```

3. **Training Benchmarks**:
   ```bash
   python benchmarks/benchmark_training.py --model $MODEL_NAME --initial_peers $INITIAL_PEERS --torch_dtype float32 --seq_len 3 --batch_size 3 --pre_seq_len 1 --n_steps 1 --task cls
   
   python benchmarks/benchmark_training.py --model $MODEL_NAME --initial_peers $INITIAL_PEERS --torch_dtype float32 --seq_len 3 --batch_size 3 --pre_seq_len 1 --n_steps 1 --task causal_lm
   ```

Sources: [.github/workflows/run-tests.yaml:109-116]()
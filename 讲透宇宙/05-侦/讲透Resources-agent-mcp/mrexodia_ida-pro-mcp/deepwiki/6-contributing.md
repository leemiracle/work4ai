<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/ida-pro-mcp · page 6 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CLAUDE.md](CLAUDE.md)
- [LICENSE](LICENSE)
- [src/ida_pro_mcp/ida_mcp/_sigmaker.py](src/ida_pro_mcp/ida_mcp/_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/api_sigmaker.py](src/ida_pro_mcp/ida_mcp/api_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/tests/__init__.py](src/ida_pro_mcp/ida_mcp/tests/__init__.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py](src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py)

</details>



This page outlines the contribution guidelines for the `ida-pro-mcp` project, covering code style conventions, decorator patterns, testing requirements, development workflows, and the submission process.

---

## Code Style and Conventions

The project follows strict Python coding standards tailored for high-performance reverse engineering and MCP protocol compliance. All code must target **Python 3.11+** and run cleanly under modern IDA Pro versions (8.3+, 9.0 recommended) [CLAUDE.md:154-155]().

### Thread Safety and Decorators
Because IDA Pro's internal APIs and Hex-Rays decompiler are strictly single-threaded, all tool functions that interact with the IDB or SDK must execute on the main thread via synchronization decorators [CLAUDE.md:28-29]().

```python
from .rpc import tool, unsafe
from .sync import idasync

@tool
@idasync
def my_tool(addrs: str) -> list[dict]:
    ...

@unsafe
@tool
@idasync
def dangerous_op(addr: str) -> None:
    ...
```

- `@tool`: Registers the function as an exposed MCP tool [CLAUDE.md:32]().
- `@idasync`: Schedules the execution on IDA's main-thread pump [CLAUDE.md:33]().
- `@unsafe`: Gates destructive actions, low-priority tests, or debugger commands behind security profile flags [CLAUDE.md:58-68]().

### API Conventions
- **Batch-First Design**: Design APIs to accept comma-separated strings or lists of addresses/names to minimize RPC round-trips [CLAUDE.md:41-43]().
- **Type Annotations**: Provide full type hints using `Annotated[...]` with clear string descriptions [CLAUDE.md:44](). The docstring automatically serves as the MCP tool description seen by LLM clients [CLAUDE.md:45]().
- **Normalization Helpers**: Use `parse_address()`, `normalize_list_input()`, and `normalize_dict_list()` imported from `utils.py` [CLAUDE.md:53-56]().

Sources: [CLAUDE.md:26-69]()

---

## Development Workflow

Contributions begin with a local clone and `uv`-based dependency management. The development server supports live reloading and direct integration with MCP clients.

```mermaid
graph TD
    Fork["Fork Repository GitHub"] --> Clone["git clone mrexodia/ida-pro-mcp"]
    Clone --> Install["uv pip install -e ."]
    Install --> Symlink["uv run ida-pro-mcp --install"]
    Symlink --> ServerPy["server.py dispatch_proxy"]
    ServerPy --> Inspector["uv run mcp dev src/ida_pro_mcp/server.py"]
    
    Symlink --> PluginLink["Plugin Symlink plugins/"]
    PluginLink --> HotReload["IDA Pro Hot Reload Ctrl+Alt+M"]
```

**Diagram: Development Setup and Execution Flow**

### Useful Development Commands
- Run the proxy server: `uv run ida-pro-mcp` [CLAUDE.md:74]()
- Run over SSE transport: `uv run ida-pro-mcp --transport http://127.0.0.1:8744/sse` [CLAUDE.md:75]()
- Run headless server via `idalib`: `uv run idalib-mcp path/to/binary` [CLAUDE.md:76]()
- Start MCP Inspector for debugging schemas: `uv run mcp dev src/ida_pro_mcp/server.py` [CLAUDE.md:82-84]()
- Install/uninstall plugin integration: `uv run ida-pro-mcp --install` / `--uninstall` [CLAUDE.md:88-89]()

Sources: [CLAUDE.md:70-90]()

---

## Adding New Functionality

New tools and resources should be placed in their respective modules under `src/ida_pro_mcp/ida_mcp/` [CLAUDE.md:14-25](). High-priority modules include `api_analysis.py`, `api_types.py`, and `api_modify.py` [CLAUDE.md:136-144]().

```mermaid
graph TB
    Module["api_analysis.py or api_types.py"] --> Decorate["Apply @tool & @idasync"]
    Decorate --> Annotate["Annotate Parameters Annotated[str, ...]"]
    Annotate --> Logic["Call SDK idautils / ida_funcs"]
    Logic --> TestScript["src/ida_pro_mcp/ida_mcp/tests/ framework.py"]
    TestScript --> Runner["uv run ida-mcp-test tests/crackme03.elf"]
    Runner --> Coverage["uv run coverage run -m ida_pro_mcp.test"]
```

**Diagram: Feature Implementation and Testing Pipeline**

### Module Responsibility Map
- `api_core.py`: IDB metadata, functions, strings, imports [CLAUDE.md:15]()
- `api_analysis.py`: Decompilation, disassembly, xrefs, path/pattern search [CLAUDE.md:16]()
- `api_memory.py`: Byte/integer reads, patching [CLAUDE.md:17]()
- `api_types.py`: Structures, type inference, UDT application [CLAUDE.md:18]()
- `api_modify.py`: Comments, renaming, assembly modifications [CLAUDE.md:19]()
- `api_stack.py`: Stack frame offsets and layout operations [CLAUDE.md:20]()
- `api_sigmaker.py`: Unique byte signatures via `_sigmaker.py` [CLAUDE.md:21]()
- `api_python.py`: Arbitrary Python execution inside IDA context [CLAUDE.md:23]()
- `api_resources.py`: URI-addressable `ida://` MCP resources [CLAUDE.md:24]()

Sources: [CLAUDE.md:14-25](), [CLAUDE.md:134-151]()

---

## Testing Requirements

The project includes a custom headless test runner (`ida-mcp-test` backed by `framework.py`) that executes suites across standard regression binaries [CLAUDE.md:92-120]().

### Running Test Suites
```bash
# Run all tests against crackme03.elf
uv run ida-mcp-test tests/crackme03.elf -q

# Run specific API module tests
uv run ida-mcp-test tests/crackme03.elf -c api_analysis

# Run tests matching a pattern
uv run ida-mcp-test tests/typed_fixture.elf -p "*stack*"
```

### Test Expectations & Coverage
- **Semantic Assertions**: Avoid weak assertions like `assert result is not None`. Validate structural keys, values, and round-trips [CLAUDE.md:121-123]().
- **Mutating Round-Trips**: For modification APIs (e.g., renaming or commenting), write round-trip tests verifying that subsequent reads return the expected state [CLAUDE.md:123]().
- **Coverage Measurement**:
  ```bash
  uv run coverage erase
  uv run coverage run -m ida_pro_mcp.test tests/crackme03.elf -q
  uv run coverage run --append -m ida_pro_mcp.test tests/typed_fixture.elf -q
  uv run coverage report --show-missing
  ```
  [CLAUDE.md:111-115]()

Sources: [CLAUDE.md:92-132]()

---

## Submission Process

### Contribution Checklist
1. **Linting & Formatting**: Ensure code adheres to project standards and passes `ruff` checks.
2. **Type Checking**: Verify all signatures and TypedDict contracts.
3. **Headless Tests**: Confirm that all test suites pass successfully on `crackme03.elf` and `typed_fixture.elf` [CLAUDE.md:118-119]().
4. **Documentation**: Verify that newly added tools feature complete docstrings and `Annotated` type definitions [CLAUDE.md:44-45]().

### Licensing
Contributions to `ida-pro-mcp` are licensed under the **MIT License**. By opening a pull request, you agree to license your code under the terms specified in the repository license [LICENSE:1-21]().

Sources: [LICENSE:1-21]()

---


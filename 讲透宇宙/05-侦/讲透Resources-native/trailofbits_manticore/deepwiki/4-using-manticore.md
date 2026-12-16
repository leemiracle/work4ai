<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/manticore · page 4 Using Manticore · fetched 2026-11-16 -->

# Using Manticore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.txt](docs/requirements.txt)
- [manticore/__main__.py](manticore/__main__.py)
- [manticore/core/state.py](manticore/core/state.py)
- [manticore/core/workspace.py](manticore/core/workspace.py)
- [manticore/utils/helpers.py](manticore/utils/helpers.py)
- [setup.py](setup.py)

</details>



This page provides a comprehensive guide on how to use Manticore, a symbolic execution tool for analyzing smart contracts and binaries. It covers Manticore's various interfaces including the command line interface (CLI), Python API for smart contracts (EVM), Python API for binary analysis, and property verification.

For information about Manticore's architecture and components, see [Architecture](#2). For platform-specific details, see [Execution Platforms](#3).

## Overview of Manticore Usage

Regardless of which interface you use, working with Manticore typically involves these core steps:

```mermaid
flowchart LR
    Load["Load Target<br>Program/Contract"] --> SymbInput["Define Symbolic<br>Inputs"]
    SymbInput --> Exec["Execute<br>Symbolically"]
    Exec --> Analyze["Analyze<br>Results"]
    Exec -- "Path Forking" --> Exec
```

Sources: [README.md:24-32](), [manticore/core/state.py:188-216]()

## Installation

Manticore can be installed through various methods:

```bash
# Basic installation
pip install manticore

# With native binary analysis support
pip install "manticore[native]"

# Development build
pip install --pre "manticore[native]"

# From source
git clone https://github.com/trailofbits/manticore.git
cd manticore
pip install -e ".[native]"

# Via Docker
docker pull trailofbits/manticore
```

For Ethereum smart contracts analysis, you'll need the Solidity compiler (`solc`) in your PATH.

Sources: [README.md:40-69](), [setup.py:58-92]()

## Command Line Interface

The Manticore CLI provides a quick way to analyze binaries and smart contracts without writing Python code.

```bash
manticore [options] <program> [program_args]
```

Manticore automatically detects the input type:
- `.sol` or `.vy` files → Ethereum smart contracts
- `.wasm` or `.wat` files → WebAssembly modules
- Other files → Native binaries

### Common CLI Options

| Option | Description |
|--------|-------------|
| `-v` | Increase verbosity (can be stacked, e.g., `-vvv`) |
| `--workspace <path>` | Directory for output (default: mcore_??????) |
| `--coverage <file>` | Where to write coverage data (default: visited.txt) |
| `--policy <policy>` | Search policy (random, adhoc, uncovered, etc.) |
| `--config <file>` | Custom configuration file |

### Platform-Specific Options

#### Ethereum Options
| Option | Description |
|--------|-------------|
| `--contract <name>` | Specify contract to analyze when source has multiple contracts |
| `--txlimit <n>` | Maximum number of symbolic transactions to run |
| `--list-detectors` | List available vulnerability detectors |
| `--exclude <detectors>` | Exclude specific detectors from analysis |
| `--thorough-mode` | Enable more exhaustive exploration |

#### Native Binary Options
| Option | Description |
|--------|-------------|
| `--entrysymbol <symbol>` | Use specific symbol as entry point |
| `--data <data>` | Initial concrete data for symbolic buffer |
| `--file <path>` | Specify symbolic input file ('+' marks symbolic bytes) |
| `--env <var=value>` | Add environment variable |
| `--pure-symbolic` | Treat all writable memory as symbolic |

### CLI Examples

```bash
# Analyze a smart contract
manticore example.sol

# Analyze a binary with symbolic input file
manticore --file "+++++" ./program

# Analyze a binary with thorough detection
manticore --thorough-mode MyContract.sol
```

Sources: [manticore/__main__.py:28-262](), [README.md:83-87]()

## API Architecture and Components

The following diagram shows the main classes used when working with Manticore programmatically:

```mermaid
classDiagram
    class ManticoreBase {
        +ready_states
        +terminated_states
        +run()
        +finalize()
    }
    
    class ManticoreEVM {
        +create_account()
        +solidity_create_contract()
        +make_symbolic_value()
        +transaction()
    }
    
    class Manticore {
        +stdin_size
        +hook()
        +add_symbolic_file()
    }
    
    class ManticoreWASM {
        +load_module()
        +invoke_function()
    }
    
    class StateBase {
        +constraints
        +platform
        +context
        +new_symbolic_value()
        +constrain()
        +solve_one()
    }
    
    class Workspace {
        +save_state()
        +load_state()
    }
    
    ManticoreBase <|-- ManticoreEVM
    ManticoreBase <|-- Manticore
    ManticoreBase <|-- ManticoreWASM
    ManticoreBase o-- StateBase: manages
    ManticoreBase o-- Workspace: uses
```

Sources: [manticore/core/state.py:188-297](), [manticore/core/workspace.py:416-502]()

## Python API - Common Patterns

When using Manticore's Python API, you'll typically follow this pattern:

```python
# Import appropriate class
from manticore.ethereum import ManticoreEVM  # For Ethereum
# or
from manticore.native import Manticore  # For native binaries
# or
from manticore.wasm import ManticoreWASM  # For WebAssembly

# Initialize Manticore
m = ManticoreEVM()  # or Manticore('./binary') or ManticoreWASM()

# Set up execution environment
# ...

# Create symbolic values
symbolic_value = m.make_symbolic_value(name="input")

# Run symbolic execution
m.run()

# Process results
for state in m.ready_states:
    # Extract information from the state
    # ...

# Generate test cases
m.finalize()  # Important! Don't forget this step
```

Sources: [README.md:135-165]()

## Python API for Smart Contracts (EVM)

### Creating an Instance

```python
from manticore.ethereum import ManticoreEVM

# Create an instance with a workspace
m = ManticoreEVM(workspace="./my_workspace")
```

### Setting Up Accounts and Contracts

```python
# Create user accounts
user_account = m.create_account(balance=10000000)
attacker_account = m.create_account(balance=10000000)

# Deploy a contract from Solidity source
contract_source = """
contract Example {
    function add(uint a, uint b) public pure returns (uint) {
        return a + b;
    }
}
"""
contract = m.solidity_create_contract(contract_source, owner=user_account)

# Or load from a file
contract = m.solidity_create_contract_from_file("Example.sol", owner=user_account)
```

### Creating Symbolic Transactions

```python
# Create a symbolic value
symbolic_value = m.make_symbolic_value()

# Call a contract function with symbolic value
contract.add(symbolic_value, 10)

# Run a symbolic transaction
m.transaction(
    caller=user_account,
    address=contract.address,
    value=0,
    data=m.make_symbolic_buffer(320)
)
```

### Analyzing Results

```python
# Run symbolic execution
m.run()

# Check if a condition is possible
for state in m.ready_states:
    if state.can_be_true(symbolic_value > 100):
        print("Value can be greater than 100")
        
        # Generate a test case for this condition
        m.generate_testcase(
            state,
            "Value greater than 100",
            only_if=symbolic_value > 100
        )
```

### Complete EVM Example

```python
from manticore.ethereum import ManticoreEVM

# Initialize
m = ManticoreEVM()

# Create accounts
user = m.create_account(balance=10000000)
attacker = m.create_account(balance=10000000)

# Deploy contract
source = '''
contract Vulnerable {
    mapping(address => uint) public balances;
    
    function deposit() public payable {
        balances[msg.sender] += msg.value;
    }
    
    function withdraw(uint amount) public {
        require(balances[msg.sender] >= amount);
        
        // Vulnerable to reentrancy
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success);
        
        balances[msg.sender] -= amount;
    }
}
'''
contract = m.solidity_create_contract(source, owner=user)

# Make a deposit
contract.deposit(caller=attacker, value=100)

# Try to withdraw with a symbolic amount
symbolic_amount = m.make_symbolic_value()
m.constrain(symbolic_amount <= 100)
contract.withdraw(symbolic_amount, caller=attacker)

# Run
m.run()

# Generate test cases
m.finalize()
```

Sources: [README.md:140-151]()

## Python API for Binary Analysis

### Creating an Instance

```python
from manticore.native import Manticore

# Load a binary
m = Manticore('./program')

# Or with command-line arguments ('+' indicates symbolic bytes)
m = Manticore('./program', ['arg1', 'arg2', '++++'])
```

### Creating Symbolic Input

```python
# Make stdin symbolic (first 100 bytes)
m.stdin_size = 100

# Create a symbolic file
symbolic_file = m.add_symbolic_file('/tmp/input', size=64)

# Add an environment variable with symbolic contents
m.env['USER'] = '+++++'  # 5 symbolic bytes
```

### Setting Hooks

Hooks allow executing custom code at specific points during execution:

```python
@m.hook(0x400c10)  # Address to hook
def hook_function(state):
    cpu = state.cpu
    
    # Read register value
    eax_value = cpu.EAX
    
    # Read memory
    buffer = cpu.read_bytes(cpu.ESP, 16)
    
    # Print information
    print(f"EAX: {eax_value}")
    
    # Modify state if needed
    cpu.RAX = 0x41424344
```

### Controlling Execution

```python
# Run until completion
m.run()

# Run with timeout (seconds)
m.run(timeout=30)

# Run until a specific address is reached
m.run(until=0x400c10)
```

### Analyzing Native Binary Results

```python
# Check results
for idx, state in enumerate(m.terminated_states):
    # Check if a certain condition is possible
    if state.can_be_true(state.cpu.RAX == 0x41414141):
        print("RAX can be 0x41414141")
        
        # Solve for input that satisfies this condition
        filename = f"input_{idx}.bin"
        with open(filename, 'wb') as f:
            f.write(bytes(state.solve_buffer(state.input_symbols[0])))
        print(f"Generated input: {filename}")

# Generate all test cases
m.finalize()
```

### Complete Native Example

```python
from manticore.native import Manticore

# Initialize with binary
m = Manticore('./vulnerable_program')

# Create symbolic input
m.stdin_size = 256

# Monitor potentially vulnerable function
@m.hook(0x400c10)
def check_buffer_overflow(state):
    # Check return address on stack
    cpu = state.cpu
    return_address = cpu.read_int(cpu.RSP)
    
    # If return address can be controlled
    if state.can_be_true(return_address != 0x400d10):  # Expected return address
        print("Potential buffer overflow detected!")
        m.generate_testcase(state, "Buffer overflow")

# Run analysis
m.run()
m.finalize()
```

Sources: [README.md:172-193]()

## Working with States

Manticore represents each execution path as a state object, which contains:

```mermaid
graph TB
    subgraph "StateBase"
        Constraints["Constraints<br>(Path Conditions)"]
        Platform["Platform<br>(CPU/Memory/etc)"]
        InputSymbols["Input Symbols<br>(Symbolic Variables)"]
        Context["Context<br>(Execution Metadata)"]
    end
```

### Key State Operations

```python
# Create symbolic values
symbolic_value = state.new_symbolic_value(32, "my_variable")
symbolic_buffer = state.new_symbolic_buffer(64, "my_buffer")

# Check if a condition is possible
if state.can_be_true(symbolic_value > 10):
    # Condition is satisfiable

# Get a concrete solution
concrete_value = state.solve_one(symbolic_value)

# Add a constraint
state.constrain(symbolic_value < 100)

# Check if state is still feasible (constraints are satisfiable)
if state.is_feasible():
    # State is feasible
```

Sources: [manticore/core/state.py:298-596]()

## Workspace and Output

Manticore saves execution results in a workspace directory:

### Workspace Structure

| Component | Description |
|-----------|-------------|
| `test_XXXXXXXX.*` | Test cases for different execution paths |
| `global.summary` | Summary of the execution |
| `visited.txt` | Code coverage information |

### Test Case Files

Each test case includes several files:

| Extension | Content |
|-----------|---------|
| `.messages` | Human-readable summary |
| `.trace` | Execution trace |
| `.input` | Concrete input values |
| `.smt` | SMT constraints |
| `.tx` | Transaction data (EVM only) |

### Accessing the Workspace

```python
# Specify a custom workspace
m = ManticoreEVM(workspace="./my_workspace")

# The workspace path is available at
workspace_path = m.workspace
```

Sources: [manticore/core/workspace.py:503-665]()

## Execution Flow Diagram

The following diagram shows the execution flow when using Manticore:

```mermaid
graph TB
    subgraph "Manticore Execution Flow"
        Init["Initialize<br>m = ManticoreEVM()"] --> Setup["Set Up Environment<br>create_account()"]
        Setup --> SymbInput["Create Symbolic Inputs<br>make_symbolic_value()"]
        SymbInput --> RunExec["Run Execution<br>m.run()"]
        RunExec --> StateQueue["State Queue<br>ready_states/busy_states"]
        StateQueue --> StateSelect["State Selection<br>policy.choose_state()"]
        StateSelect --> SymbExec["Symbolic Execution<br>state.execute()"]
        SymbExec --> ConstraintSolve["Constraint Solving<br>solver.solve_one()"]
        SymbExec -- "Fork State" --> StateQueue
        ConstraintSolve --> TestGen["Test Case Generation<br>m.finalize()"]
    end
```

Sources: [manticore/core/state.py:307-313](), [README.md:135-165]()

## Best Practices and Tips

### Performance Considerations

1. **Constrain Symbolic Values**: Limit the range of symbolic values to avoid state explosion.
   ```python
   # Better than unconstrained
   symbolic_value = m.make_symbolic_value()
   m.constrain(symbolic_value < 100)
   ```

2. **Use Appropriate Search Policies**: Different search policies can dramatically affect performance.
   ```python
   # From command line
   manticore --policy=uncovered ./program
   ```

3. **Solver Configuration**: Adjust solver settings for better performance.
   ```python
   from manticore.utils import config
   config.get_group("smt").timeout = 120  # seconds
   config.get_group("smt").solver = "yices"  # or "z3", "cvc4", "boolector"
   ```

### Common Pitfalls

1. **Forgetting `finalize()`**: Always call this method to generate test cases.

2. **Unbounded Symbolic Execution**: Set concrete limits on symbolic values and execution steps.

3. **Not Checking Feasibility**: Always verify if constraints are satisfiable before analyzing a state.

4. **Memory Management**: For large analyses, consider:
   - Running with fewer symbolic variables
   - Using more focused exploration strategies
   - Increasing memory limits or using checkpointing

Sources: [manticore/utils/helpers.py:19-25]()

## Example-Driven Workflow

```mermaid
graph LR
    subgraph "1. Define Target"
        def1["Load Binary/Contract"]
        def2["Identify Entry Points"]
        def3["Determine Analysis Goals"]
    end
    
    subgraph "2. Initial Setup"
        setup1["Create Manticore Instance"]
        setup2["Define Symbolic Inputs"]
        setup3["Set Up Hooks/Detectors"]
    end
    
    subgraph "3. Execute & Analyze"
        exec1["Run Symbolic Execution"]
        exec2["Monitor State Exploration"]
        exec3["Generate Test Cases"]
    end
    
    subgraph "4. Refine Analysis"
        refine1["Adjust Constraints"]
        refine2["Modify Search Strategy"]
        refine3["Focus on Interesting Paths"]
    end
    
    def1 --> def2 --> def3
    def3 --> setup1 --> setup2 --> setup3
    setup3 --> exec1 --> exec2 --> exec3
    exec3 --> refine1 --> refine2 --> refine3
    refine3 -.-> setup2
```

## Conclusion

This guide covered the basics of using Manticore through its various interfaces. For more specific information about platform support, see [EVM (Ethereum Virtual Machine)](#3.1), [Linux Platform](#3.2), or [WASM Support](#3.4). For advanced features like plugins, see [Plugin System](#5.1).

Remember that Manticore is a powerful but complex tool. Start with small examples, gradually building up to more complex analyses as you become familiar with its behavior and capabilities.

Sources: [README.md:40-272](), [manticore/__main__.py:28-262](), [manticore/core/state.py:188-596](), [manticore/core/workspace.py:416-665]()

---


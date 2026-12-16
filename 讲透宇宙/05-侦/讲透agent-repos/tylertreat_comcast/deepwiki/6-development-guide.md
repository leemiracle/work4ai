<!-- source: DeepWiki mcp.deepwiki.com · repo tylertreat/comcast · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [go.mod](go.mod)
- [throttler/pfctl.go](throttler/pfctl.go)
- [throttler/pfctl_test.go](throttler/pfctl_test.go)
- [throttler/tc_test.go](throttler/tc_test.go)

</details>



## Purpose and Scope

This document provides essential information for developers who want to contribute to or modify the Comcast network condition simulator. It covers development environment setup, code architecture, testing methodology, and contribution guidelines. For information about using Comcast, please refer to [Getting Started](#2). For system architecture overview, see [System Architecture](#3).

## Development Environment Setup

### Prerequisites

To develop for Comcast, you'll need:

- Go 1.15 or later
- Access to one of the supported platforms (Linux, macOS, or FreeBSD)
- The appropriate system utilities depending on your platform:
  - Linux: `tc` and `iptables`
  - macOS: `pfctl` and `dnctl` (newer versions) or `ipfw` (older versions)
  - FreeBSD: `ipfw`

### Setting Up Your Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/tylertreat/comcast.git
   cd comcast
   ```

2. Build the binary:
   ```bash
   make
   ```

The built binary will be located in the `bin/` directory.

Sources: [Makefile:10-12]()

## Codebase Structure

### Project Organization

```mermaid
graph TD
    subgraph "Project Structure"
        Root["comcast/"]
        Throttler["throttler/"]
        Main["comcast.go"]
        Build["Makefile"]
        
        Root --> Throttler
        Root --> Main
        Root --> Build
    end
    
    subgraph "Throttler Package"
        ThrottlerGo["throttler.go"]
        TC["tc.go"]
        PFCTL["pfctl.go"]
        IPFW["ipfw.go"]
        Tests["*_test.go"]
        
        Throttler --> ThrottlerGo
        Throttler --> TC
        Throttler --> PFCTL
        Throttler --> IPFW
        Throttler --> Tests
    end
```

The codebase is organized into a simple structure:
- `comcast.go`: Main CLI entrypoint
- `throttler/`: Package containing the core throttling functionality and platform implementations
- `Makefile`: Build and development commands

Sources: [go.mod:1-6](), [Makefile:1-14]()

### Core Interfaces and Types

```mermaid
classDiagram
    class Config {
        +string Device
        +bool Stop
        +int Latency
        +int TargetBandwidth
        +int DefaultBandwidth
        +float64 PacketLoss
        +[]string TargetIps
        +[]string TargetIps6
        +[]string TargetPorts
        +[]string TargetProtos
        +bool DryRun
    }
    
    class Commander {
        <<interface>>
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    class Throttler {
        <<interface>>
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    Commander <|.. ShellCommander
    Commander <|.. DryRunCommander
    Commander <|.. cmdRecorder
    
    Throttler <|.. tcThrottler
    Throttler <|.. pfctlThrottler
    Throttler <|.. ipfwThrottler
    
    tcThrottler o-- Commander
    pfctlThrottler o-- Commander
    ipfwThrottler o-- Commander
```

The code is structured around a few key interfaces:

1. **Commander**: Executes shell commands and reports results
2. **Throttler**: Platform-specific implementations that apply network conditions
3. **Config**: Configuration struct that holds all the throttling parameters

Sources: [throttler/tc_test.go:7-37](), [throttler/pfctl.go:26-113]()

## Development Workflow

### Development Cycle

```mermaid
flowchart LR
    Code["Modify Code"] --> Build["make"]
    Build --> Test["make test"]
    Test --> Verify["Verify Changes"]
    Verify --> Code
    
    Verify --> FmtCheck["make fmt-check"]
    FmtCheck --> Vet["make vet"]
    Vet --> PR["Create Pull Request"]
```

Comcast uses a standard Go development workflow:

1. Make code changes
2. Build using `make`
3. Run tests with `make test`
4. Verify changes work as expected
5. Run `make fmt-check` to ensure code formatting
6. Run `make vet` to check for common issues
7. Create a pull request

Sources: [Makefile:10-42]()

## Testing Methodology

### Test Structure

The project uses Go's built-in testing framework. Tests are located in `*_test.go` files within the throttler package.

```mermaid
graph TD
    subgraph "Test Components"
        TestFile["*_test.go"]
        TestFunctions["Test Functions"]
        CmdRecorder["cmdRecorder"]
        MockData["Test Configuration"]
        
        TestFile --> TestFunctions
        TestFunctions --> CmdRecorder
        TestFunctions --> MockData
    end
    
    subgraph "cmdRecorder"
        Execute["execute()"]
        ExecuteGetLines["executeGetLines()"]
        CommandExists["commandExists()"]
        VerifyCommands["verifyCommands()"]
        
        CmdRecorder --> Execute
        CmdRecorder --> ExecuteGetLines
        CmdRecorder --> CommandExists
        CmdRecorder --> VerifyCommands
    end
```

### Command Recording Approach

The tests use a `cmdRecorder` implementation of the `Commander` interface to:

1. Record commands that would have been executed
2. Provide mock responses for commands
3. Verify the correct sequence of commands is executed

This approach allows testing without actually executing system commands.

Example test:

```go
func TestTcPacketLossSetup(t *testing.T) {
    r := newCmdRecorder()
    th := &tcThrottler{r}
    cfg := defaultTestConfig
    cfg.Device = "eth1"
    cfg.PacketLoss = 0.2
    th.setup(&cfg)
    r.verifyCommands(t, []string{
        "sudo tc qdisc add dev eth1 handle 10: root htb default 1",
        "sudo tc class add dev eth1 parent 10: classid 10:1 htb rate 20000kbit",
        "sudo tc class add dev eth1 parent 10: classid 10:10 htb rate 1000000kbit",
        "sudo tc qdisc add dev eth1 parent 10:10 handle 100: netem loss 0.20%",
        "sudo iptables -A POSTROUTING -t mangle -j CLASSIFY --set-class 10:10 -p tcp --dport 80 -d 10.10.10.10",
    })
}
```

Sources: [throttler/tc_test.go:7-69](), [throttler/tc_test.go:71-85]()

### Running Tests

To run tests for the entire project:

```bash
make test
```

Sources: [Makefile:33-34]()

## Extending the Codebase

### Adding a New Throttler Implementation

To add support for a new platform, you need to:

1. Create a new file in the throttler package (e.g., `newplatform.go`)
2. Implement the `Throttler` interface
3. Add platform detection in the main throttler.go file

```mermaid
flowchart TD
    Start["Create new implementation file"] --> Interface["Implement Throttler interface"]
    Interface --> Methods["Implement required methods:
    - setup()
    - teardown()
    - exists()
    - check()"]
    Methods --> Detection["Add platform detection logic"]
```

The implementation must include:

- `setup(*Config)`: Applies network conditions
- `teardown(*Config)`: Removes network conditions
- `exists()`: Checks if the implementation's throttling is active
- `check()`: Returns a command to check if the required tools are available

Sources: [throttler/pfctl.go:26-113]()

### Modifying the Configuration Structure

The `Config` struct in the throttler package is central to the application. If you need to add new parameters:

1. Add the field to the `Config` struct
2. Update the command line parsing in `comcast.go`
3. Modify each throttler implementation to handle the new parameter
4. Update tests to include the new parameter

### Creating Tests for Your Implementation

Follow the pattern shown in the existing test files:

1. Create a new test file named `yourplatform_test.go`
2. Use the `cmdRecorder` to test command execution
3. Write tests for each important function and edge case
4. Ensure tests cover both setup and teardown

Example test structure:

```go
func TestYourImplementationSetup(t *testing.T) {
    r := newCmdRecorder()
    th := &yourThrottler{r}
    cfg := defaultTestConfig
    // Modify config as needed
    th.setup(&cfg)
    r.verifyCommands(t, []string{
        // Expected commands
    })
}

func TestYourImplementationTeardown(t *testing.T) {
    r := newCmdRecorder()
    th := &yourThrottler{r}
    // Setup mock responses if needed
    th.teardown(&defaultTestConfig)
    r.verifyCommands(t, []string{
        // Expected commands
    })
}
```

Sources: [throttler/tc_test.go:71-207](), [throttler/pfctl_test.go:7-180]()

## Contributing Guidelines

### Code Style

- Follow standard Go code style
- Use `make fmt` to format your code
- Use `make vet` to check for common issues

Sources: [Makefile:19-38]()

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests with `make test`
5. Run `make fmt` and `make vet`
6. Submit a pull request with a clear description of the changes

### Licensing

Comcast is licensed under the Apache License 2.0. All contributions must be compatible with this license.

Sources: [LICENSE:1-203]()

## Building for Distribution

### Building the Binary

```bash
make
```

This creates the binary in the `bin/` directory.

### Cleaning the Build

```bash
make clean
```

This removes the binary and the `bin/` directory.

Sources: [Makefile:10-12](), [Makefile:40-41]()
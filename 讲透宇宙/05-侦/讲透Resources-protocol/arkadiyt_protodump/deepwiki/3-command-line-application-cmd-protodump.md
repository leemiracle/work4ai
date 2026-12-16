<!-- source: DeepWiki mcp.deepwiki.com · repo arkadiyt/protodump · page 3 Command-Line Application (cmd/protodump) · fetched 2026-11-16 -->

# Command-Line Application (cmd/protodump)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/protodump/main.go](cmd/protodump/main.go)
- [cmd/protodump/output.go](cmd/protodump/output.go)

</details>



The `cmd/protodump` package provides the command-line interface binary for the `protodump` utility. It acts as the orchestration layer, accepting a target binary file path, invoking core library routines to scan and parse embedded protobuf definitions, and securely writing the reconstructed `.proto` files to disk.

Sources: `[cmd/protodump/main.go:1-70]`, `[cmd/protodump/output.go:1-55]()`

---

## 3.1. main.go: Flags and Orchestration

The entry point of the CLI application resides in `[cmd/protodump/main.go:22]()`, which parses user-supplied command-line flags such as `-file`, `-output`, and the verbose flag `-v`. It initiates the workflow by calling `protodump.ScanFile` to locate candidate descriptors, iterates through the resulting byte slices, handles errors gracefully without crashing the entire batch on a parse failure, and filters out non-proto outputs by inspecting filenames.

For details, see [main.go: Flags and Orchestration](#3.1).

Sources: `[cmd/protodump/main.go:22-69]()`

---

## 3.2. Secure Output Writing

To prevent path traversal vulnerabilities and malicious overwrites when extracting files from untrusted binaries, the CLI uses handle-based operations centered around `os.Root`. The `openOutputDir` function validates the platform and initializes a secure root handle, while `writeFile` validates filenames, sanitizes paths using `filepath.Localize`, creates nested directories inside the root, and writes files exclusively.

For details, see [Secure Output Writing](#3.2).

Sources: `[cmd/protodump/output.go:11-55]()`

---

### CLI Execution Flow

```mermaid
graph TD
    A["main()"] --> B["flag.Parse()"]
    B --> C["protodump.ScanFile()"]
    C --> D["openOutputDir()"]
    D --> E["protodump.NewFromBytes()"]
    E --> F["definition.Filename()"]
    F --> G["writeFile()"]
```
Sources: `[cmd/protodump/main.go:22-68]`, `[cmd/protodump/output.go:11-54]()`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo gojue/ecapture · page 3 Probe Reference · fetched 2026-11-16 -->

# Probe Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [cli/cmd/bash.go](cli/cmd/bash.go)
- [cli/cmd/gnutls.go](cli/cmd/gnutls.go)
- [cli/cmd/gotls.go](cli/cmd/gotls.go)
- [cli/cmd/mysqld.go](cli/cmd/mysqld.go)
- [cli/cmd/nss.go](cli/cmd/nss.go)
- [cli/cmd/postgres.go](cli/cmd/postgres.go)
- [cli/cmd/tls.go](cli/cmd/tls.go)
- [main.go](main.go)

</details>



The eCapture engine operates by deploying various specialized probes that instrument user-space libraries and kernel-space network stacks. Each probe is designed to hook into specific function symbols (uprobes) or kernel tracepoints (kprobes/TC) to extract plaintext data, cryptographic keys, or system activity. This page serves as a high-level index for all available probes in eCapture.

## Architecture Overview

Probes in eCapture follow a standardized lifecycle managed by the `internal/factory` and `internal/probe` packages. Each probe implements the standardized architecture migrated in v2.0.0 [CHANGELOG.md:97-106](), which defines methods for initialization, starting, and event dispatching.

### Probe Interaction Diagram

The following diagram illustrates how the CLI interacts with the Probe Factory to instantiate and run different probe types, mapping CLI commands to internal code entities.

```mermaid
graph TD
    subgraph "CLI Space (cli/cmd/)"
        ROOT["root.go:rootCmd"] -- "runProbe()" --> RUN["root.go:runProbe()"]
        TLS["tls.go:opensslCmd"] -. "factory.ProbeTypeOpenSSL" .-> RUN
        GOTLS["gotls.go:gotlsCmd"] -. "factory.ProbeTypeGoTLS" .-> RUN
        BASH["bash.go:bashCmd"] -. "factory.ProbeTypeBash" .-> RUN
    end

    subgraph "Code Entity Space (internal/)"
        RUN -- "factory.New()" --> FACT["factory.ProbeFactory"]
        FACT -- "Instantiates" --> PROBE_IF["domain.Probe Interface"]
        
        PROBE_IF <|-- E["openssl.Probe"]
        PROBE_IF <|-- F["gotls.Probe"]
        PROBE_IF <|-- G["gnutls.Probe / nspr.Probe"]
        PROBE_IF <|-- H["bash.Probe / mysql.Probe"]
    end

    subgraph "Target Space (Shared Libs / Binaries)"
        E -- "SSL_read/write" --> I["libssl.so / libcrypto.so"]
        F -- "crypto/tls" --> J["Go Binary"]
        G -- "gnutls_record_recv" --> K["libgnutls.so / libnspr4.so"]
        H -- "readline / dispatch_command" --> L["/bin/bash / mysqld"]
    end
```

**Sources:**
* [cli/cmd/tls.go:79-79]() - Execution of OpenSSL probe via `runProbe`.
* [cli/cmd/gotls.go:72-72]() - Execution of GoTLS probe via `runProbe`.
* [internal/factory/factory.go:25-50]() - Probe registration and creation logic.

---

## 3.1 TLS/SSL Plaintext Capture (OpenSSL / BoringSSL)

The `tls` probe targets the widely used OpenSSL and BoringSSL libraries. It is the primary module for capturing HTTPS traffic from tools like `curl`, `wget`, and web servers like `nginx`.

*   **Mechanism:** Hooks `SSL_read` and `SSL_write` for plaintext and extracts secrets for pcapng output [cli/cmd/tls.go:32-41]().
*   **Key Features:** Automatic library discovery, support for OpenSSL 1.0.x/1.1.x/3.x, and specific optimizations for Android BoringSSL [README.md:103-104]().
*   **Modes:** `text`, `pcap/pcapng`, and `keylog` [cli/cmd/tls.go:53-55]().

For details, see [TLS/SSL Plaintext Capture (OpenSSL / BoringSSL)](#3.1).

**Sources:**
* [cli/cmd/tls.go:29-48]() - OpenSSL command definition and usage.
* [README.md:106-114]() - OpenSSL module overview and search logic.

---

## 3.2 GoTLS Capture

The `gotls` probe is specifically designed for Go binaries. Since Go statically links its standard library (`crypto/tls`), this probe uses symbol table lookups to locate internal functions.

*   **Mechanism:** Instruments Go's internal TLS functions, handling both register-based (Go 1.17+) and stack-based ABIs [README.md:39-39]().
*   **Key Features:** Extraction of `tls.Conn` file descriptors for connection tuple support [CHANGELOG.md:77-78]().
*   **Requirements:** Requires the ELF path to the Go binary via `--elfpath` [cli/cmd/gotls.go:46-46]().

For details, see [GoTLS Capture](#3.2).

**Sources:**
* [cli/cmd/gotls.go:28-43]() - GoTLS command definition and examples.
* [CHANGELOG.md:108-108]() - Standardized architecture migration for GoTLS.

---

## 3.3 GnuTLS Capture

The `gnutls` probe targets applications using the GnuTLS library, common in many Linux distributions and available on Android via Termux [cli/cmd/gnutls.go:32-47]().

*   **Mechanism:** Hooks into library-specific read/write functions and supports keylog output for external decryption [README.md:98-98]().
*   **Configuration:** Allows manual specification of the library path via `--gnutls` [cli/cmd/gnutls.go:52-52]().

For details, see [GnuTLS Capture](#3.3).

**Sources:**
* [cli/cmd/gnutls.go:33-49]() - GnuTLS command definition.
* [internal/factory/factory.go:30-30]() - Registration of `ProbeTypeGnuTLS`.

---

## 3.4 NSS / NSPR Capture

The `nspr` (or `nss`) probe targets the Netscape Portable Runtime library, used by Firefox and some configurations of `curl`.

*   **Mechanism:** Hooks `PR_Read` and `PR_Write` within the NSPR library [README.md:101-101]().
*   **Key Features:** Automatic discovery of `libnspr4.so` [cli/cmd/nss.go:38-38]().

For details, see [NSS / NSPR Capture](#3.4).

**Sources:**
* [cli/cmd/nss.go:30-42]() - NSPR command definition.
* [internal/factory/factory.go:31-31]() - Registration of `ProbeTypeNSPR`.

---

## 3.5 Database Traffic Capture (MySQL / PostgreSQL)

These probes provide auditing for database queries before they are processed by the server.

### Database Probe Mapping

| Probe Type | Internal Constant | Target Binary | Hooked Function |
| :--- | :--- | :--- | :--- |
| **MySQL** | `factory.ProbeTypeMySQL` | `mysqld` | `dispatch_command` |
| **Postgres** | `factory.ProbeTypePostgres` | `postgres` | `exec_simple_query` |

*   **MySQL:** Supports versions 5.6, 5.7, 8.0, and MariaDB [cli/cmd/mysqld.go:33-35]().
*   **Postgres:** Supports PostgreSQL 10+ [cli/cmd/postgres.go:32-32]().

For details, see [Database Traffic Capture (MySQL / PostgreSQL)](#3.5).

**Sources:**
* [cli/cmd/mysqld.go:27-46]() - MySQL configuration and flags.
* [cli/cmd/postgres.go:27-42]() - Postgres configuration and flags.

---

## 3.6 Shell Auditing (Bash / Zsh)

Used for host security auditing, these probes capture shell commands as they are entered.

*   **Mechanism:** Hooks the `readline` function (for Bash) or equivalent line-buffer functions to capture the raw command string [README.md:96-97]().
*   **Key Features:** Auto-finds the shell path from the environment [cli/cmd/bash.go:30-31]().

For details, see [Shell Auditing (Bash / Zsh)](#3.6).

**Sources:**
* [cli/cmd/bash.go:27-39]() - Bash command definition.
* [internal/factory/factory.go:32-33]() - Registration of `ProbeTypeBash` and `ProbeTypeZsh`.

---

## Network Correlation (TC)

While not a standalone subcommand, the Traffic Control (TC) layer is utilized by TLS probes (OpenSSL, GoTLS, GnuTLS) to associate encrypted network packets with plaintext data [cli/cmd/tls.go:33-33]().

```mermaid
flowchart LR
    subgraph "Kernel Space"
        TC_PROG["TC BPF Program"]
        UPROBE_PROG["Uprobe BPF Program"]
        MAP[("Bpf Maps")]
    end

    UPROBE_PROG -- "Write Plaintext" --> MAP
    TC_PROG -- "Read/Correlate" --> MAP
    MAP -- "Perf/Ring Buffer" --> USER["Userspace Dispatcher"]
```

*   **Implementation:** Attaches to network interfaces (e.g., `eth0`, `wlan0`) via the `--ifname` or `-i` flag [cli/cmd/tls.go:56-56]().
*   **Filtering:** Supports BPF filter expressions (e.g., `tcp port 443`) for precise capture [cli/cmd/tls.go:36-36]().

**Sources:**
* [cli/cmd/tls.go:56-56]() - Interface selection flag.
* [cli/cmd/gotls.go:52-52]() - TC support in GoTLS.

---


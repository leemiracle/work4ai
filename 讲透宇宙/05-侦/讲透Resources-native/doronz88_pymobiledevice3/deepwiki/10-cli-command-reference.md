<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/pymobiledevice3 · page 10 CLI Command Reference · fetched 2026-11-16 -->

# CLI Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_hooks/gen_cli_reference.py](docs/_hooks/gen_cli_reference.py)
- [docs/guides/machine-readable-output.md](docs/guides/machine-readable-output.md)
- [docs/guides/restore.md](docs/guides/restore.md)
- [docs/guides/webdav-mounting.md](docs/guides/webdav-mounting.md)
- [mkdocs.yml](mkdocs.yml)
- [pymobiledevice3/__main__.py](pymobiledevice3/__main__.py)
- [pymobiledevice3/cli/cli_common.py](pymobiledevice3/cli/cli_common.py)
- [pymobiledevice3/exceptions.py](pymobiledevice3/exceptions.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)

</details>



This page provides a high-level reference for the `pymobiledevice3` command-line interface, organized by functional category. Every command group is dispatched through the Typer-based entry point `pymobiledevice3/__main__.py` [pymobiledevice3/__main__.py:16-19] using lazy command loading via `Pmd3TyperGroup` [pymobiledevice3/__main__.py:195-195] and the `CLI_GROUPS` registry [pymobiledevice3/__main__.py:122-151]. For detailed command syntax, arguments, and options, refer to the child pages linked below.

---

## Entry Point and Dispatch Architecture

The CLI runner uses an `InjectingTyper` application structure that maps top-level group names to modular command definitions under `pymobiledevice3/cli/` using the `CLI_GROUPS` dictionary [pymobiledevice3/__main__.py:122-151]. When a command is invoked, options are parsed and dependency injection is handled via `cli_common.py` [pymobiledevice3/cli/cli_common.py:21-42].

```mermaid
flowchart TD
    CLI["pymobiledevice3\n(__main__.py:app)"] --> GroupRegistry["CLI_GROUPS\n(__main__.py:122-151)"]
    GroupRegistry --> TyperGroup["Pmd3TyperGroup\n(__main__.py:195)"]
    TyperGroup --> DynamicImport["importlib.import_module()\n(__main__.py:4)"]
    DynamicImport --> SubcommandModules["cli/*.py modules"]
```
Sources: [pymobiledevice3/__main__.py:4-19](), [pymobiledevice3/__main__.py:122-151](), [pymobiledevice3/__main__.py:195-195]()

---

## Global and Device Selection Options

All top-level commands accept global configuration flags (such as `--verbose`, `--color`, and `--reconnect`) alongside shared device selection options injected via `cli_common.py` [pymobiledevice3/cli/cli_common.py:21-42].

```mermaid
flowchart LR
    UserInvocation["pymobiledevice3 [OPTIONS] COMMAND"] --> GlobalOpts["Global Flags\n(--verbose, --color, --reconnect)"]
    UserInvocation --> DeviceOpts["Device Selection\n(--udid, --rsd, --tunnel, --userspace)"]
    DeviceOpts --> ServiceProvider["ServiceProviderDep\n(cli_common.py)"]
```
Sources: [pymobiledevice3/__main__.py:29-42](), [pymobiledevice3/cli/cli_common.py:21-42]()

---

## 10.1. Connection and Remote Commands

Commands for device discovery, usbmux daemon communication, pairing record handling, network tunneling, and mDNS browsing.

- **Key modules**: `pymobiledevice3/cli/usbmux.py`, `pymobiledevice3/cli/bonjour.py`, `pymobiledevice3/cli/remote.py`, `pymobiledevice3/cli/lockdown.py`
- **Capabilities**: Listing connected USB/network devices (`usbmux list`), port forwarding (`usbmux forward`), initiating pairing or trusted sessions, managing `tunneld` instances, and browsing Bonjour services.

For full parameter listings and execution examples, see [Connection and Remote Commands](#10.1).

Sources: [pymobiledevice3/__main__.py:129-143]()

---

## 10.2. Developer and Instrumentation Commands

DVT-based developer tools, performance tracing, process instrumentation, app execution control, screen streaming, and debugserver attachment.

- **Key modules**: `pymobiledevice3/cli/developer.py`, `pymobiledevice3/cli/mounter.py`, `pymobiledevice3/cli/amfi.py`, `pymobiledevice3/cli/cryptex.py`
- **Capabilities**: Enabling Developer Mode (`amfi enable-developer-mode`), mounting disk images (`mounter auto-mount`), running core-profile sessions, `sysmon` resource tracking, application launch/kill/signal controls, screen streaming, and debugserver management.

For full parameter listings and execution examples, see [Developer and Instrumentation Commands](#10.2).

Sources: [pymobiledevice3/__main__.py:125-146]()

---

## 10.3. File System and App Commands

Commands for accessing device filesystems via AFC, mounting volumes over WebDAV, managing application packages, sandboxed containers, and crash reports.

- **Key modules**: `pymobiledevice3/cli/afc.py`, `pymobiledevice3/cli/apps.py`, `pymobiledevice3/cli/crash.py`, `pymobiledevice3/cli/backup.py`
- **Capabilities**: Browsing/pulling/pushing files via AFC shell, exposing AFC/apps via WebDAV mounts [docs/guides/webdav-mounting.md:8-10] (`docs/guides/webdav-mounting.md`), installing/uninstalling apps (`apps install`), inspecting house_arrest containers, and cleaning/fetching crash reports.

For full parameter listings and execution examples, see [File System and App Commands](#10.3).

Sources: [pymobiledevice3/__main__.py:124-140](), [docs/guides/webdav-mounting.md:8-10]()

---

## 10.4. Diagnostics Commands

System diagnostics, real-time log streaming, packet capture, process listing, notification observation, SpringBoard interactions, and profile configuration.

- **Key modules**: `pymobiledevice3/cli/syslog.py`, `pymobiledevice3/cli/diagnostics.py`, `pymobiledevice3/cli/processes.py`, `pymobiledevice3/cli/pcap.py`, `pymobiledevice3/cli/profile.py`, `pymobiledevice3/cli/activation.py`
- **Capabilities**: Streaming device logs (`syslog live`), capturing network traffic (`pcap`), retrieving device diagnostics and MobileGestalt keys, listing running processes (`processes ps`), monitoring notifications, and managing configuration profiles.

For full parameter listings and execution examples, see [Diagnostics Commands](#10.4).

Sources: [pymobiledevice3/__main__.py:122-150]()

---

## 10.5. Web Debugging Commands

Safari and WebInspector automation, JavaScript shell evaluation, remote debugging proxies, and Chrome DevTools Protocol (CDP) server integration.

- **Key modules**: `pymobiledevice3/cli/webinspector.py`
- **Capabilities**: Listing open browser tabs (`webinspector opened-tabs`), opening an interactive JavaScript evaluation shell (`webinspector js-shell`), launching automation sessions, and running a CDP server for `chrome://inspect`.

For full parameter listings and execution examples, see [Web Debugging Commands](#10.5).

Sources: [pymobiledevice3/__main__.py:148-148]()

---

## 10.6. Restore and Recovery Commands

Firmware restoration, update/erase pipelines, personalized image stitching, DFU/recovery state management, and device backups.

- **Key modules**: `pymobiledevice3/cli/restore.py`, `pymobiledevice3/cli/backup.py`
- **Capabilities**: Flashing IPSW firmware packages (`restore update`, `restore erase`), interacting with recovery/DFU mode via `IRecv`, managing `mobilebackup2` archives, and handling device activation/provisioning.

For full parameter listings and execution examples, see [Restore and Recovery Commands](#10.6).

Sources: [pymobiledevice3/__main__.py:127-144]()

---


# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :--- |
| `0.4.x` | :white_check_mark: Yes |
| `< 0.4.0` | :x: No (upgrade to `>= 0.4.0` strongly recommended) |

---

## Safe Operational Guidance

**PackerScope** is designed for analyzing potentially packed, obfuscated, or malicious Windows Portable Executable (PE) files. When operating on untrusted or malicious samples, follow these mandatory safety practices:

1. **Isolated Analysis Environment:** Always run PackerScope inside a dedicated, network-isolated malware analysis virtual machine or container.
2. **Never Execute Untrusted Samples:** PackerScope performs static analysis and controlled unpacking. Never add directories containing untrusted samples to your system `PATH` or `PYTHONPATH`.
3. **Caution with Unpacked Artifacts & Reports:**
   - Unpacked binaries written to `unpacked_samples/` (or `--output`) are live executable payloads and must be handled with standard malware containment procedures.
   - Beginning in **v0.4.0**, HTML, Markdown, Rich CLI/TUI, and CSV reports automatically escape sample-derived strings (such as crafted section names, import names, and filenames) and neutralize CSV spreadsheet formula prefixes (`=`, `+`, `-`, `@`, `\t`, `\r`). Nevertheless, view generated HTML reports in a restricted browser environment.

---

## External Tool Execution (`UPXUnpacker`)

When automatic unpacking is enabled (`--unpack` or `unpack=True`), `UPXUnpacker` invokes the external `upx` binary (`upx -d`).

To prevent **Current Working Directory (CWD) binary hijacking** (where a malicious `upx.exe` placed in the working directory or sample folder could be executed automatically):
- PackerScope resolves `upx` to a verified absolute path (`UPXUnpacker.resolve_executable()`).
- PackerScope **refuses** to execute any `upx` binary located in the current working directory (`Path.cwd()`).
- You can pin a trusted `upx` binary path explicitly via configuration (`upx_path` in YAML/JSON config or `PACKERSCOPE_UPX_PATH=/usr/bin/upx`).

---

## Plugin System Security Warning

PackerScope supports loading external plugins from:
1. The user plugin directory: `~/.packerscope/plugins` (or the path specified via `PACKERSCOPE_PLUGINS_DIR` / `config.plugins_dir`).
2. Installed Python package entry points (`packerscope.detectors`, `packerscope.unpackers`, `packerscope.reporters`).

> **IMPORTANT:** Loading a plugin executes arbitrary Python code via `importlib` / `exec_module`.
> - Only place trusted Python modules inside `~/.packerscope/plugins`.
> - Never point `PACKERSCOPE_PLUGINS_DIR` at an untrusted or world-writable directory.
> - To disable external plugin loading entirely in high-security automated pipelines, set `plugins_enabled: false` in your configuration file or export `PACKERSCOPE_PLUGINS_ENABLED=false`.

---

## Reporting a Vulnerability

If you discover a security vulnerability in PackerScope (such as a parser memory-exhaustion bypass, report injection vector, path traversal in unpacker output, or unsafe subprocess invocation), please report it privately:

1. **GitHub Security Advisories (Preferred):** Open a private security advisory at [https://github.com/salmanmallah/packerscope/security/advisories/new](https://github.com/salmanmallah/packerscope/security/advisories/new).
2. **Email:** Contact the maintainer directly at **mallahsalman06@gmail.com** with the subject line `[SECURITY] PackerScope Vulnerability Report`.

Please include a minimal proof-of-concept (or synthetic PE builder script) and the affected version. We aim to acknowledge reports within 72 hours and publish a coordinated fix and advisory as quickly as possible.

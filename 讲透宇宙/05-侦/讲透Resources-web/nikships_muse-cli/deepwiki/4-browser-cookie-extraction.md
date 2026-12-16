<!-- source: DeepWiki mcp.deepwiki.com · repo nikships/muse-cli · page 4 Browser Cookie Extraction · fetched 2026-11-16 -->

# Browser Cookie Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PROTOCOL.md](docs/PROTOCOL.md)
- [src/muse_cli/browsers.py](src/muse_cli/browsers.py)
- [tests/test_browsers.py](tests/test_browsers.py)

</details>



This page provides an overview of credential acquisition across platforms for `muse-cli`, detailing how authentication tokens (`hatch_sess`) are extracted from local browser profiles to establish communication with the personal VM gateway [docs/PROTOCOL.md:14-16](). 

As a parent page, this document summarizes the cross-platform extraction strategy and links to detailed child pages for macOS automated decryption and cross-platform fallbacks.

## Credential Acquisition Overview

The CLI authenticates with the gateway using browser session cookies, primarily `hatch_sess`. Rather than prompting users for manual credential entry during standard workflows, `muse-cli` inspects local browser storage directories. 

The primary implementation resides in `src/muse_cli/browsers.py`, which targets Chromium-based browsers on macOS. For other operating systems or browsers like Safari, alternative strategies such as remote debugging via `agent-browser` or manual cookie file placement are used.

```mermaid
graph TD
    User["UserCommand"] --> Dispatch["browsers.read_browser_cookies"]
    Dispatch --> PlatformCheck{"sys.platform == 'darwin'"}
    PlatformCheck -- "Yes (macOS)" --> MacExtract["src/muse_cli/browsers.py:read_cookies"]
    PlatformCheck -- "No (Linux/Windows)" --> Fallback["agent-browser Fallback Path (#4.2)"]
    MacExtract --> DBScan["browsers.cookie_stores"]
    DBScan --> SQLiteRead["browsers._muse_rows"]
    SQLiteRead --> Keychain["browsers._safe_storage_key"]
    Keychain --> Decrypt["browsers._decrypt"]
```
Sources: [src/muse_cli/browsers.py:36-64](), [src/muse_cli/browsers.py:153-164]()

## macOS Chromium Cookie Decryption

On macOS, Chromium-based browsers (Google Chrome, Brave, Arc, Microsoft Edge, and Chromium) store cookies in SQLite databases under user application support directories. Values are encrypted using AES-128-CBC with a key derived from the macOS Keychain's "Safe Storage" item.

```mermaid
graph TD
    ProfileDiscovery["browsers.cookie_stores"] --> DBFiles["Cookies / Network/Cookies"]
    DBFiles --> SafeCopy["browsers._muse_rows"]
    SafeCopy --> SQLiteDB[("SQLite DB")]
    KeychainQuery["browsers._safe_storage_key"] --> KeyDerivation["PBKDF2-HMAC-SHA1"]
    KeyDerivation --> Decryption["browsers._aes_cbc_decrypt"]
    SQLiteDB --> Decryption
    Decryption --> OutputJar["Cookie Jar & Source"]
```
Sources: [src/muse_cli/browsers.py:40-64](), [src/muse_cli/browsers.py:75-103](), [src/muse_cli/browsers.py:105-117](), [src/muse_cli/browsers.py:120-133]()

For comprehensive details on profile discovery, WAL file handling, keychain integration, and handling of AES-128-CBC v10/v24 encryption formats, see [macOS Chromium Cookie Decryption (#4.1)]().

## agent-browser Fallback Path

When running on Linux or Windows, or when automated macOS keychain access is unavailable, direct SQLite decryption is not supported by the native Python module. Under these conditions, `muse-cli` falls back to remote-debugging automation via `agent-browser` or relies on manual configuration files like `cookies.txt`.

For details on the remote-debugging protocol, browser automation steps, and manual cookie configuration, see [agent-browser Fallback Path (#4.2)]().

Sources: [docs/PROTOCOL.md:3-6]()

---


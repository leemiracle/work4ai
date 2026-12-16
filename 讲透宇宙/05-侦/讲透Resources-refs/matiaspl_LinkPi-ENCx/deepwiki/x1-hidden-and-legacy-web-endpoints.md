<!-- source: DeepWiki mcp.deepwiki.com · repo matiaspl/LinkPi-ENCx · extra page Hidden and Legacy Web Endpoints · fetched 2026-11-16 -->

# Hidden and Link Legacy Web Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section catalogs the unlinked internal pages, legacy scripts, and engineering demos present within the PHP/HTML web root of the LinkPi ENCx firmware. These endpoints are typically omitted from the main navigation menu but remain accessible via direct URL routing. Understanding their functionality, implementation context, and security risks is critical for system administrators hardening the device against unauthorized access.

Sources: [README.md:68-81]()

---

## Endpoint Catalog and Technical Analysis

The LinkPi web server hosts several internal tools, diagnostic utilities, and legacy demonstration pages originally used during firmware development or hardware testing. 

### Core Factory and Licensing Endpoints
* **`fac.php`**: The low-level factory configuration and model selection interface [README.md:70-70](). It governs hardware profile initialization, loading board-specific parameters from `/link/fac/DEF`, and interacts directly with auxiliary configuration scripts such as `oled.php`, `themes.php`, and `remote.php` [README.md:70-70]().
* **`ndireg.php`**: The registration endpoint utilized for inputting and validating NDI license strings [README.md:71-71](). Because NDI functionality requires paid licensing on certain hardware tiers, this script communicates with backend validation routines to unlock NDI transmission streams.

### Engineering Demos and Hardware Expansion UIs
* **`demo/audio.php`**: A legacy frontend interface acting as an audio mixer specifically designed for the AB33EP hardware expansion board [README.md:75-75]().
* **`demo/audio2.php`**: The corresponding backend processing script supporting `demo/audio.php` [README.md:76-76](), handling raw mixer parameters and audio routing commands.
* **`demo/config.html`**: A static or dynamic utility script used to reset or push baseline configuration defaults during factory staging [README.md:77-77]().
* **`demo/rtmp.html`**: A legacy client-side HTML interface intended for testing RTMP stream publication and playback loops [README.md:78-78]().
* **`demo/netex.php`**: A network extension testing utility used to diagnose auxiliary network interfaces or socket connections [README.md:79-79](). (Note: A copy named `demo/netex - 拷贝.php` existed prior to being purged in `update_20210123` [README.md:80-80]()).
* **`demo/timer.html`**: A client-side JavaScript utility rendering a high-precision timer, frequently used by operators to measure end-to-end glass-to-glass latency [README.md:81-81]().

### Miscellaneous and Legacy Stubs
* **`wxfunc.php`**: A utility script dedicated to WeChat integration functions, linking device telemetry with the `wx.linkpi.cn` remote binding and reverse-proxy ecosystem.
* **`test.html`**: A generic staging stub left over from firmware development used for basic HTML/JS rendering validation.
* **`monitor.php`**: An internal system monitoring script designed to poll CPU, memory, and MPP pipeline states independently of the primary dashboard metrics.
* **`face.php`**: A legacy or specialized script referencing facial detection/processing subsystems, occasionally bundled in firmware builds supporting smart vision SoCs.

Sources: [README.md:68-81]()

---

## Architectural Data Flow

The following diagram illustrates how external HTTP requests access hidden and legacy endpoints within the embedded web root, mapping natural language descriptions to exact file paths and service handlers.

```mermaid
title "Hidden Endpoint Request Routing to System Files"
graph TD
    Client[ClientBrowser] -->|HTTP GET /fac.php| Nginx[NginxWebServer]
    Client -->|HTTP GET /ndireg.php| Nginx
    Client -->|HTTP GET /demo/audio.php| Nginx
    Client -->|HTTP GET /demo/timer.html| Nginx
    
    Nginx -->|FastCGI| PHPFPM[PHP-FPM Backend]
    
    PHPFPM -->|Executes| FacPHP[/link/web/fac.php]
    PHPFPM -->|Executes| NdiRegPHP[/link/web/ndireg.php]
    PHPFPM -->|Executes| AudioPHP[/link/web/demo/audio.php]
    Nginx -->|Serves Static| TimerHTML[/link/web/demo/timer.html]

    FacPHP -->|Reads/Writes| FacDef[/link/fac/DEF]
    AudioPHP -->|Configures| AB33EP[AB33EP Audio Expansion Board]

    subCodeSpace["Code Entity Mapping"]
    class FacPHP,NdiRegPHP,AudioPHP,TimerHTML subCodeSpace
```
Sources: [README.md:68-81]()

---

## Factory Configuration and Licensing Workflow

The interaction between factory initialization routines and licensing endpoints is structured around low-level filesystem states. The sequence below details how `fac.php` and `ndireg.php` process parameters.

```mermaid
title "Factory and License Configuration Processing Flow"
sequenceDiagram
    participant User as "Operator"
    participant FacScript as "fac.php"
    participant NdiScript as "ndireg.php"
    participant ConfigStorage as "/link/fac/DEF"
    participant EncoderBin as "/link/bin/Encoder"

    User->>FacScript: "Submit Model & Hardware Configuration"
    FacScript->>ConfigStorage: "Write profile parameters"
    ConfigStorage-->>FacScript: "Acknowledge write"
    FacScript->>EncoderBin: "Trigger service reload"

    User->>NdiScript: "Submit NDI License String"
    NdiScript->>ConfigStorage: "Store license validation key"
    NdiScript->>EncoderBin: "Restart streaming daemon with NDI enabled"
    NdiScript-->>User: "Return registration status"
```
Sources: [README.md:68-81]()

---

## Security Risks and Threat Modeling

The presence of unlinked and legacy web endpoints introduces several operational and security risks:

1. **Lack of Authentication**: Many legacy demo scripts (`demo/*.php`, `test.html`) bypass session validation checks implemented in the core dashboard, allowing unauthenticated remote clients to trigger administrative actions or query sensitive system metrics.
2. **Hardware State Modification**: Endpoints like `fac.php` permit low-level reconfiguration of hardware profiles and board models. Unauthorized access can corrupt `/link/fac/DEF` [README.md:70-70](), rendering the encoder unbootable or misconfiguring video capture pipelines.
3. **Information Disclosure**: Diagnostic scripts (`monitor.php`, `demo/netex.php`) expose internal network topologies, socket states, and hardware runtime data to arbitrary network users [README.md:79-81]().
4. **Unused Attack Surface**: Retention of abandoned code (`demo/netex - 拷贝.php`, obsolete test stubs) increases the vulnerability footprint of the embedded UBIFS root filesystem [README.md:80-80]().

### Recommended Mitigations
* Remove or restrict access to the entire `demo/` directory and unlinked PHP scripts via Nginx configuration rules (`/link/web/` hardening).
* Enforce HTTP Basic Authentication or integrate session cookie validation across all legacy administrative scripts.

Sources: [README.md:68-81]()

---


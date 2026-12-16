<!-- source: DeepWiki mcp.deepwiki.com · repo Alia5/PiCCANTE · page 6 HTTP Server & REST API · fetched 2026-11-16 -->

# HTTP Server & REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wifi/http/api/about.cpp](src/wifi/http/api/about.cpp)
- [src/wifi/http/api/about.hpp](src/wifi/http/api/about.hpp)
- [src/wifi/http/api/stats.cpp](src/wifi/http/api/stats.cpp)
- [src/wifi/http/api/stats.hpp](src/wifi/http/api/stats.hpp)
- [src/wifi/http/httpd.cpp](src/wifi/http/httpd.cpp)
- [src/wifi/http/httpd.hpp](src/wifi/http/httpd.hpp)
- [src/wifi/http/server/httpserver.c](src/wifi/http/server/httpserver.c)
- [src/wifi/http/server/httpserver.h](src/wifi/http/server/httpserver.h)

</details>



PiCCANTE embeds a lightweight, multi-threaded HTTP server implemented in C (`src/wifi/http/server/httpserver.c` [src/wifi/http/server/httpserver.c:1-540]()) and wrapped with C++ handlers (`src/wifi/http/httpd.cpp` [src/wifi/http/httpd.cpp:1-203]()). This server powers the embedded SvelteKit web frontend by serving static files directly from the LittleFS flash filesystem and providing a RESTful JSON API for configuration management, telemetry, and system inspection.

```mermaid
graph TD
    Client["Client Browser"] -->|HTTP Request| LwIP["lwIP Network Stack"]
    LwIP -->|Socket Connection| Server["http_server_create\nsrc/wifi/http/server/httpserver.h"]
    Server -->|Match Zone| ZoneRouter{"Zone Routing"}
    
    ZoneRouter -->|Prefix: ''| RootZone["root_zone\nsrc/wifi/http/httpd.cpp"]
    ZoneRouter -->|Prefix: '/api'| ApiZone["api_zone\nsrc/wifi/http/httpd.cpp"]
    
    RootZone -->|Serve Asset| FileHandler["file_handler\nsrc/wifi/http/httpd.cpp"]
    ApiZone -->|Dispatch API| ApiHandler["api_handler\nsrc/wifi/http/httpd.cpp"]
    
    FileHandler -->|Read File| LittleFS["piccante::fs::lfs\nsrc/wifi/http/httpd.cpp"]
    ApiHandler -->|Stats / About / Settings| Endpoints["API Endpoints\nsrc/wifi/http/api/"]

    subgraph Code Entity Space
        Server
        RootZone
        ApiZone
        FileHandler
        ApiHandler
        LittleFS
        Endpoints
    end

    Sources: src/wifi/http/server/httpserver.h:37-41, src/wifi/http/httpd.cpp:42-201
```

---

## 6.1 HTTP Server Internals

The HTTP server infrastructure initializes a primary listener socket via `http_server_create()` [src/wifi/http/server/httpserver.h:37-38]() and registers distinct request zones using `http_server_add_zone()` [src/wifi/http/server/httpserver.h:39-41](). Incoming requests are parsed for headers, methods (`HTTP_GET`, `HTTP_POST`), and URI paths [src/wifi/http/server/httpserver.c:161-192](). 

Static asset delivery is handled by `file_handler()` [src/wifi/http/httpd.cpp:60-153](), which maps incoming paths to LittleFS file paths (e.g., translating `/` to `/index.html`) [src/wifi/http/httpd.cpp:70-73](). It implements automatic fallback to `.gz` compressed variants for efficient ROM usage and determines correct MIME types via a lookup map (`mime_map`) [src/wifi/http/httpd.cpp:46-57,80-83](). A thread mutex (`lfs_mutex`) protects concurrent file reads across multiple server worker threads [src/wifi/http/httpd.cpp:58-68]().

For deep technical details on request parsing loops, raw header extraction, buffer management, and connection handling, see [HTTP Server Internals](#6.1).

Sources: `src/wifi/http/server/httpserver.h:17-55`, `src/wifi/http/server/httpserver.c:21-205`, `src/wifi/http/httpd.cpp:42-153`

---

## 6.2 Settings API

The `/api` zone routes API requests through `api_handler()` [src/wifi/http/httpd.cpp:155-190](), which dispatches traffic to specific module handlers depending on the URL path and request method. The settings endpoints (`/api/settings` and `/api/save`) support `GET` and `POST` methods to inspect active configuration structs, apply runtime updates, and persist parameters to non-volatile storage [src/wifi/http/httpd.cpp:159-181]().

POST payloads are parsed and applied atomically before optionally triggering system reboots or subsystem re-initialization. For details on JSON parsing utilities, persistence contracts, and runtime application logic, see [Settings API](#6.2).

Sources: `src/wifi/http/httpd.cpp:155-181`

---

## 6.3 Stats & About APIs

System telemetry and metadata are exposed via dedicated JSON endpoints under the `/api` zone (`/api/stats` and `/api/about`) [src/wifi/http/httpd.cpp:182-187](). 

The about endpoint (`piccante::httpd::api::about::get` [src/wifi/http/api/about.cpp:27-43]()) compiles build constants, firmware version tags (`PICCANTE_VERSION`), target hardware flags (`PICO_RP2040` / `PICO_RP2350`), and compilation timestamps into a lightweight JSON payload [src/wifi/http/api/about.cpp:28-39](). 

```mermaid
graph TD
    ReqStats["GET /api/stats"] --> ApiStats["piccante::httpd::api::stats::get\nsrc/wifi/http/api/stats.cpp"]
    
    ApiStats --> Uptime["sys::stats::get_uptime"]
    ApiStats --> Mem["sys::stats::get_memory_stats"]
    ApiStats --> Cpu["sys::stats::get_task_stats"]
    ApiStats --> Adc["sys::stats::get_adc_stats"]
    ApiStats --> Fs["sys::stats::get_filesystem_stats"]
    ApiStats --> Wifi["wifi::wifi_stats"]
    ApiStats --> Can["can::get_num_busses"]

    Uptime --> JsonBuild["fmt::sprintf JSON Builder"]
    Mem --> JsonBuild
    Cpu --> JsonBuild
    Adc --> JsonBuild
    Fs --> JsonBuild
    Wifi --> JsonBuild
    Can --> JsonBuild

    JsonBuild --> Resp["http_server_write_raw\nsrc/wifi/http/server/httpserver.h"]

    subgraph Code Entity Space
        ApiStats
        Uptime
        Mem
        Cpu
        Adc
        Fs
        Wifi
        Can
        JsonBuild
        Resp
    end

    Sources: src/wifi/http/api/stats.cpp:30-150
```

The stats endpoint (`piccante::httpd::api::stats::get` [src/wifi/http/api/stats.cpp:30-150]()) aggregates core metrics from underlying system subsystems, including FreeRTOS task runtime loads, heap allocation boundaries, ADC channels, LittleFS capacity, CAN bus frame counters, and CYW43 wireless link statistics [src/wifi/http/api/stats.cpp:34-128]().

For detailed payload schemas and data source mappings, see [Stats & About APIs](#6.3).

Sources: `src/wifi/http/api/about.cpp:27-43`, `src/wifi/http/api/stats.cpp:30-150`, `src/wifi/http/server/httpserver.h:44`

---


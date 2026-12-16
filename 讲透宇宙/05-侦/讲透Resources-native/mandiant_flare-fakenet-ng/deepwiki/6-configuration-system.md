<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-fakenet-ng · page 6 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fakenet/configs/debug.ini](fakenet/configs/debug.ini)
- [fakenet/configs/default.ini](fakenet/configs/default.ini)
- [fakenet/listeners/__init__.py](fakenet/listeners/__init__.py)

</details>



## Purpose and Scope

The Configuration System provides INI-based configuration management for FakeNet-NG, controlling all aspects of traffic diversion and service emulation. This system defines how the application intercepts network traffic, which listeners are enabled, and how each service responds to connections.

For information about how configuration is parsed and applied during startup, see [Core Application](#3). For details on how diverter-specific settings control traffic interception, see [Traffic Diverters](#4). For listener-specific configuration details, see [Listeners System](#5).

## Configuration File Structure

FakeNet-NG uses INI format configuration files with three main categories of sections:

```mermaid
graph TB
    ConfigFile["Configuration File<br/>(.ini format)"]
    
    subgraph "Application Settings"
        FakeNetSection["[FakeNet]<br/>DivertTraffic"]
    end
    
    subgraph "Traffic Control"
        DiverterSection["[Diverter]<br/>NetworkMode<br/>DebugLevel<br/>Traffic Redirection<br/>Filtering Rules"]
    end
    
    subgraph "Service Emulation"
        ProxyTCP["[ProxyTCPListener]"]
        ProxyUDP["[ProxyUDPListener]"]
        HTTP80["[HTTPListener80]"]
        HTTP443["[HTTPListener443]"]
        DNS["[DNS Server]"]
        FTP["[FTPListener21]"]
        SMTP["[SMTPListener]"]
        IRC["[IRCServer]"]
        TFTP["[TFTPListener]"]
        POP["[POPServer]"]
        Raw["[RawTCPListener]<br/>[RawUDPListener]"]
    end
    
    ConfigFile --> FakeNetSection
    ConfigFile --> DiverterSection
    ConfigFile --> ProxyTCP
    ConfigFile --> ProxyUDP
    ConfigFile --> HTTP80
    ConfigFile --> HTTP443
    ConfigFile --> DNS
    ConfigFile --> FTP
    ConfigFile --> SMTP
    ConfigFile --> IRC
    ConfigFile --> TFTP
    ConfigFile --> POP
    ConfigFile --> Raw
```

**Sources:** [fakenet/configs/default.ini:1-362](), [fakenet/configs/debug.ini:1-70]()

## Core Application Settings

The `[FakeNet]` section controls fundamental application behavior:

| Setting | Values | Purpose |
|---------|--------|---------|
| `DivertTraffic` | Yes/No | Master switch for traffic interception |

**Sources:** [fakenet/configs/default.ini:4-8]()

## Diverter Configuration

The `[Diverter]` section controls traffic interception behavior and is the most complex configuration section:

### Network Operation Modes

```mermaid
flowchart LR
    NetworkMode["NetworkMode Setting"]
    
    NetworkMode --> SingleHost["SingleHost<br/>Local traffic manipulation"]
    NetworkMode --> MultiHost["MultiHost<br/>Foreign host traffic"]
    NetworkMode --> Auto["Auto<br/>Platform-specific default"]
    
    SingleHost --> WinFunc["Windows: Functional"]
    SingleHost --> LinuxExp["Linux: Experimental"]
    
    MultiHost --> WinNA["Windows: Not Available"]
    MultiHost --> LinuxFunc["Linux: Functional"]
    
    Auto --> WinSingle["Windows → SingleHost"]
    Auto --> LinuxMulti["Linux → MultiHost"]
```

**Sources:** [fakenet/configs/default.ini:15-27]()

### Debug and Logging Control

The `DebugLevel` setting provides granular control over debug output:

| Debug Flag | Purpose |
|------------|---------|
| `GENPKT` | Generic packet information |
| `GENPKTV` | Verbose packet analysis with IP/TCP/UDP fields |
| `CB` | Diverter callback start/finish logging |
| `NONLOC` | Non-local packet verbose logging |
| `DPF` | Dynamic port forwarding decisions |
| `DPFV` | Dynamic port forwarding table activity |
| `IPNAT` | NAT decisions |
| `MANGLE` | Packet modification activity |
| `PCAP` | PCAP write operations |
| `IGN` | Packet forwarding cases |
| `FTP` | FTP-specific logic |
| `MISC` | Miscellaneous debugging |
| `NFQUEUE` | NetfilterQueue activity (Linux only) |
| `PROCFS` | Procfs operations (Linux only) |
| `IPTABLES` | iptables rule activity (Linux only) |

**Sources:** [fakenet/configs/default.ini:29-49]()

### Traffic Filtering and Redirection

```mermaid
graph TB
    RedirectAll["RedirectAllTraffic: Yes"]
    
    RedirectAll --> DefaultTCP["DefaultTCPListener:<br/>ProxyTCPListener"]
    RedirectAll --> DefaultUDP["DefaultUDPListener:<br/>ProxyUDPListener"]
    
    subgraph "Traffic Filtering"
        BlacklistTCP["BlackListPortsTCP:<br/>139"]
        BlacklistUDP["BlackListPortsUDP:<br/>67,68,137,138,443,1900,5355"]
        ProcessBlacklist["ProcessBlackList:<br/>Process exclusions"]
        ProcessWhitelist["ProcessWhiteList:<br/>Process inclusions"]
        HostBlacklist["HostBlackList:<br/>Host exclusions"]
    end
    
    DefaultTCP --> BlacklistTCP
    DefaultUDP --> BlacklistUDP
```

**Sources:** [fakenet/configs/default.ini:97-132]()

## Listener Configuration Framework

All listeners follow a common configuration pattern with both generic and listener-specific settings:

### Generic Listener Settings

| Setting | Purpose | Example Values |
|---------|---------|----------------|
| `Enabled` | Enable/disable listener | True/False |
| `Port` | Port or port range | 80, 21, 60000-60010 |
| `Protocol` | Network protocol | TCP/UDP |
| `Listener` | Listener class name | HTTPListener, DNSListener |
| `ProcessWhiteList` | Process filtering | chrome.exe, wget |
| `ProcessBlackList` | Process exclusion | java.exe |
| `HostWhiteList` | Host filtering | specific IP addresses |
| `HostBlackList` | Host exclusion | specific IP addresses |
| `ExecuteCmd` | Command execution on connection | Format string with {pid}, {procname}, etc. |
| `Hidden` | Hide from certain displays | True/False |

**Sources:** [fakenet/configs/default.ini:143-173]()

### Listener-Specific Settings

Different listeners support additional specialized settings:

| Listener Type | Specific Settings | Purpose |
|---------------|-------------------|---------|
| HTTP/Raw | `UseSSL`, `Timeout`, `Webroot` | SSL support, connection timeout, document root |
| HTTP | `DumpHTTPPosts`, `DumpHTTPPostsFilePrefix` | POST request capture |
| DNS | `ResponseA`, `ResponseMX`, `ResponseTXT`, `NXDomains` | DNS response control |
| FTP | `FTProot`, `PasvPorts`, `Banner`, `ServerName` | FTP server configuration |
| TFTP | `TFTPRoot`, `TFTPFilePrefix` | TFTP file handling |
| IRC | `Banner`, `ServerName`, `Timeout` | IRC server emulation |

**Sources:** [fakenet/configs/default.ini:175-209]()

## Proxy Listener Configuration

The Proxy Listeners serve as intelligent traffic routers and have special configuration requirements:

```mermaid
graph LR
    subgraph "ProxyTCPListener Configuration"
        ProxyTCPPort["Port: 38926"]
        ProxyTCPListeners["Listeners:<br/>HTTPListener,RawListener,<br/>FTPListener,DNSListener,<br/>POPListener,SMTPListener,<br/>TFTPListener,IRCListener"]
        ProxyTCPSSL["Static_CA: No<br/>CA_Cert: configs/fakenet_ca.crt<br/>CA_Key: configs/fakenet_ca.key"]
    end
    
    subgraph "ProxyUDPListener Configuration"
        ProxyUDPPort["Port: 38926"]
        ProxyUDPListeners["Listeners:<br/>RawListener,DNSListener,<br/>TFTPListener,FTPListener"]
    end
```

The `Listeners` setting defines which listeners the proxy can route traffic to based on protocol detection.

**Sources:** [fakenet/configs/default.ini:211-228]()

## Service Listener Examples

### HTTP Listener Configuration

```mermaid
graph TB
    subgraph "HTTP Port 80"
        HTTP80["[HTTPListener80]"]
        HTTP80Enabled["Enabled: True"]
        HTTP80Port["Port: 80"]
        HTTP80SSL["UseSSL: No"]
        HTTP80Root["Webroot: defaultFiles/"]
        HTTP80Posts["DumpHTTPPosts: Yes<br/>DumpHTTPPostsFilePrefix: http"]
    end
    
    subgraph "HTTP Port 443"
        HTTP443["[HTTPListener443]"]
        HTTP443Enabled["Enabled: True"]
        HTTP443Port["Port: 443"]
        HTTP443SSL["UseSSL: Yes"]
        HTTP443Root["Webroot: defaultFiles/"]
        HTTP443Posts["DumpHTTPPosts: Yes<br/>DumpHTTPPostsFilePrefix: http"]
    end
```

**Sources:** [fakenet/configs/default.ini:281-307]()

### DNS Listener Configuration

The DNS listener provides configurable responses for different record types:

| Setting | Purpose | Default Value |
|---------|---------|---------------|
| `ResponseA` | A record response IP | 192.0.2.123 |
| `ResponseMX` | MX record response | mail.evil2.com |
| `ResponseTXT` | TXT record response | FAKENET |
| `NXDomains` | Requests to ignore before responding | 0 |

**Sources:** [fakenet/configs/default.ini:270-279]()

### FTP Listener Configuration

FTP configuration includes passive mode port ranges and banner customization:

```ini
[FTPListener21]
Enabled:     True
Port:        21
Protocol:    TCP
Listener:    FTPListener
FTProot:     defaultFiles/
PasvPorts:   60000-60010
Banner:      !generic
ServerName:  !gethostname
```

The `PasvPorts` setting requires a corresponding listener section for the passive port range:

```ini
[FTPListenerPASV]
Enabled:     True
Port:        60000-60010
Protocol:    TCP
```

**Sources:** [fakenet/configs/default.ini:316-333]()

## Configuration File Variants

FakeNet-NG includes multiple configuration templates:

| File | Purpose |
|------|---------|
| `default.ini` | Full-featured production configuration |
| `debug.ini` | Minimal configuration for debugging |

The debug configuration disables many features and focuses on essential listeners for troubleshooting scenarios.

**Sources:** [fakenet/configs/debug.ini:1-70]()

## Configuration Processing Flow

```mermaid
flowchart TD
    ConfigFile["Configuration File<br/>(default.ini)"]
    
    ConfigFile --> Parser["Configuration Parser<br/>(Core Application)"]
    
    Parser --> FakeNetConfig["FakeNet Settings<br/>DivertTraffic"]
    Parser --> DiverterConfig["Diverter Settings<br/>NetworkMode, Filtering"]
    Parser --> ListenerConfigs["Listener Configurations<br/>Individual Section Settings"]
    
    FakeNetConfig --> CoreApp["Core Application<br/>Startup Control"]
    DiverterConfig --> Diverters["Traffic Diverters<br/>Windows/Linux Implementation"]
    ListenerConfigs --> ListenerFactory["Listener Instantiation<br/>Per Configuration Section"]
    
    ListenerFactory --> HTTPListener["HTTPListener instances"]
    ListenerFactory --> DNSListener["DNSListener instances"]
    ListenerFactory --> ProxyListener["ProxyListener instances"]
    ListenerFactory --> OtherListeners["Other Listener types"]
```

**Sources:** [fakenet/configs/default.ini:1-362](), [fakenet/listeners/__init__.py:1-17]()

---


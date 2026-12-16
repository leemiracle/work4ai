<!-- source: DeepWiki mcp.deepwiki.com · repo firmadyne/firmadyne · page 6 Analysis and Testing Tools · fetched 2026-11-16 -->

# Analysis and Testing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyses/README.md](analyses/README.md)
- [analyses/nmap.sh](analyses/nmap.sh)
- [analyses/runExploits.py](analyses/runExploits.py)
- [analyses/snmpwalk.sh](analyses/snmpwalk.sh)
- [analyses/webAccess.py](analyses/webAccess.py)

</details>



This document covers FIRMADYNE's analysis and testing capabilities that operate on emulated firmware instances. These tools perform vulnerability testing, web interface analysis, and network reconnaissance against running firmware to identify security issues and gather intelligence. For information about the firmware emulation environment these tools target, see [Firmware Emulation](#5).

## Analysis Framework Overview

FIRMADYNE provides multiple categories of analysis tools that work together to comprehensively test emulated firmware:

- **Vulnerability Testing**: Automated exploitation using known CVEs and custom exploits
- **Web Interface Analysis**: Discovery and accessibility testing of web-based management interfaces  
- **Network Analysis**: Port scanning, service enumeration, and protocol-specific testing
- **SNMP Analysis**: Community string testing and MIB traversal

### Analysis Tool Integration Architecture

```mermaid
graph TB
    subgraph "Emulated Firmware Environment"
        QEMU["QEMU Instance"]
        NETWORK["Network Stack"]
        WEB["Web Services"]
        SNMP["SNMP Services"]
    end
    
    subgraph "Analysis Tools"
        EXPLOITS["runExploits.py"]
        WEBACCESS["webAccess.py"]
        NMAP["nmap.sh"]
        SNMPWALK["snmpwalk.sh"]
    end
    
    subgraph "Infrastructure"
        DB[("PostgreSQL<br/>firmware database")]
        WORKDIR["Scratch Directory<br/>${IID}"]
        RUNSH["run.sh<br/>Target IP Config"]
    end
    
    subgraph "External Tools"
        MSF["Metasploit Framework<br/>msfconsole"]
        NMAPTOOL["nmap binary"]
        CURL["curl/HTTP clients"]
    end
    
    QEMU --> NETWORK
    NETWORK --> WEB
    NETWORK --> SNMP
    
    EXPLOITS --> WEB
    EXPLOITS --> MSF
    EXPLOITS --> CURL
    WEBACCESS --> WEB
    WEBACCESS --> DB
    NMAP --> NETWORK
    NMAP --> NMAPTOOL
    SNMPWALK --> SNMP
    
    WORKDIR --> RUNSH
    RUNSH --> NMAP
    RUNSH --> EXPLOITS
    
    DB --> WEBACCESS
```

Sources: [analyses/runExploits.py:1-190](), [analyses/webAccess.py:1-77](), [analyses/nmap.sh:1-54](), [analyses/snmpwalk.sh:1-9]()

## Vulnerability Testing Framework

The `runExploits.py` script provides automated vulnerability testing against emulated firmware using two distinct exploit categories: shell-based exploits and Metasploit exploits.

### Exploit Categories and Execution

| Exploit Type | Count | Execution Method | Verification |
|--------------|-------|------------------|--------------|
| Shell Exploits | 14 | Direct subprocess calls | Output pattern matching |
| Metasploit Exploits | 60+ | msfconsole script generation | Metasploit return codes |

### Shell Exploit Architecture

```mermaid
graph LR
    subgraph "SHELL_EXPLOITS Dictionary"
        E200["200: CVE-2016-1555<br/>boardData102.php"]
        E201["201: CVE-2016-1555<br/>boardData103.php"] 
        E202["202: ROM-0 Attack<br/>zynos vulnerability"]
        E203["203: CVE-2016-1558<br/>dlink_uid overflow"]
        E207["207: CVE-2016-1556<br/>getBoardConfig.php"]
        E209["209: CVE-2016-1559<br/>SNMP enum"]
    end
    
    subgraph "Execution Flow"
        SHELLCMD["exploit_shell()"]
        SUBPROCESS["subprocess.call()"]
        VERIFY["Verification Command"]
        LOGFILE["Output Log File"]
    end
    
    E200 --> SHELLCMD
    E201 --> SHELLCMD
    E202 --> SHELLCMD
    E203 --> SHELLCMD
    E207 --> SHELLCMD
    E209 --> SHELLCMD
    
    SHELLCMD --> SUBPROCESS
    SUBPROCESS --> VERIFY
    VERIFY --> LOGFILE
```

The shell exploit execution follows this pattern from [analyses/runExploits.py:121-138]():

1. **Command Execution**: Each exploit entry contains a curl or snmpwalk command template
2. **Target Substitution**: The `%(target)s` placeholder is replaced with the actual IP address
3. **Verification**: A second command verifies successful exploitation by checking for specific output patterns
4. **Logging**: Results are written to individual log files with return codes

### Metasploit Integration

```mermaid
sequenceDiagram
    participant Main as "process()"
    participant MSF as "exploit_metasploit()"
    participant Script as "script.rc"
    participant Console as "msfconsole"
    
    Main->>MSF: Generate exploit commands
    MSF->>Script: Write script.rc
    Note over Script: setg RHOST target<br/>use exploit/module<br/>exploit -z<br/>sessions -K
    Main->>Console: msfconsole -qnr script.rc
    Console->>Main: Execution results
```

The Metasploit integration in [analyses/runExploits.py:116-119]() and [analyses/runExploits.py:154-169]() generates a resource script that:

- Sets global RHOST/RHOSTS variables
- Loads each exploit module sequentially  
- Attempts exploitation with background execution (`-z` flag)
- Kills all sessions and logs output

### CVE Mapping and Vulnerability Categories

The exploit database includes vulnerabilities across multiple categories:

**Command Injection (CVE-2016-1555)**:
- Exploits 200, 201, 204, 205, 206 target various board data PHP scripts
- Inject shell commands through `macAddress` parameter

**Buffer Overflow Vulnerabilities**:
- CVE-2016-1558: D-Link authentication bypass via cookie overflow
- Multiple Metasploit modules for stack-based overflows

**Information Disclosure**:
- CVE-2016-1556: Configuration exposure via `getBoardConfig.php`
- CVE-2016-1559: SNMP enumeration vulnerabilities

Sources: [analyses/runExploits.py:8-25](), [analyses/runExploits.py:27-99](), [analyses/README.md:8-14]()

## Web Interface Analysis

The `webAccess.py` tool discovers and tests accessibility of web-based management interfaces by correlating filesystem contents with HTTP accessibility.

### Web Analysis Workflow

```mermaid
graph TD
    subgraph "Database Query Phase"
        DB[("PostgreSQL<br/>object_to_image")]
        QUERY["SELECT filename WHERE<br/>filename LIKE '%/www/%'"]
        FILES["File List"]
    end
    
    subgraph "HTTP Testing Phase"
        FILTER["Extension Filter<br/>.htm, .html, .cgi, .asp, .php, etc."]
        URLGEN["URL Generation<br/>http://target_ip/path"]
        HTTPREQ["urllib.request.urlopen()"]
        ANALYSIS["Response Analysis"]
    end
    
    subgraph "Result Categories"
        ACCESSIBLE["Accessible Files"]
        REDIRECTS["Redirects<br/>(location.href detection)"]
        ERRORS["HTTP Errors<br/>Timeouts, 404s"]
    end
    
    DB --> QUERY
    QUERY --> FILES
    FILES --> FILTER
    FILTER --> URLGEN
    URLGEN --> HTTPREQ
    HTTPREQ --> ANALYSIS
    ANALYSIS --> ACCESSIBLE
    ANALYSIS --> REDIRECTS
    ANALYSIS --> ERRORS
```

### Database Integration

The tool queries the PostgreSQL database using the connection parameters from [analyses/webAccess.py:25-26]():

```python
db = psycopg2.connect(database="firmware", user="firmadyne", 
                      password="firmadyne", host=cmd.sql)
```

The query in [analyses/webAccess.py:31-33]() retrieves files matching the web directory pattern:

```sql
SELECT filename FROM object_to_image 
WHERE iid=%s AND filename LIKE %/www/%
```

### Response Classification

The tool categorizes HTTP responses based on content analysis in [analyses/webAccess.py:55-59]():

- **Accessible**: Successful HTTP 200 responses without redirects
- **Redirects**: Responses containing `location.href` or `window.location` JavaScript  
- **Errors**: HTTP errors, timeouts, or connection failures

Sources: [analyses/webAccess.py:1-77](), [analyses/webAccess.py:31-42](), [analyses/webAccess.py:44-74]()

## Network Analysis Tools

FIRMADYNE includes network reconnaissance tools for port scanning and SNMP enumeration against emulated firmware instances.

### Network Scanning with nmap

The `nmap.sh` script performs automated port scanning by extracting target information from the emulation environment:

### Target IP Resolution Process

```mermaid
graph LR
    subgraph "IP Resolution"
        WORKDIR["Scratch Directory<br/>${IID}"]
        RUNSH["run.sh"]
        GREP["grep GUESTIP="]
        TARGETIP["Target IP Address"]
    end
    
    subgraph "Nmap Execution"
        NMAPBIN["nmap binary"]
        OPTS["-v -n -sSV<br/>Verbose, No DNS, Service Detection"]
        OUTPUT["nmap-basic-tcp.*<br/>Multiple formats"]
    end
    
    WORKDIR --> RUNSH
    RUNSH --> GREP
    GREP --> TARGETIP
    TARGETIP --> NMAPBIN
    NMAPBIN --> OPTS
    OPTS --> OUTPUT
```

The script extracts the target IP from [analyses/nmap.sh:40]():
```bash
TARGET_IP=`grep "GUESTIP=" "${WORK_DIR}"/run.sh | cut -d= -f2`
```

And executes nmap with comprehensive output formats in [analyses/nmap.sh:49]():
```bash
sudo nmap ${NMAP_OPTS} "${TARGET_IP}" -oA "$WORK_DIR"nmap-basic-tcp
```

### SNMP Enumeration

The `snmpwalk.sh` tool performs SNMP community string testing using default credentials:

```mermaid
graph LR
    subgraph "SNMP Testing"
        TARGET["Target IP"]
        PUBLIC["snmpwalk -v2c -c public"]
        PRIVATE["snmpwalk -v2c -c private"] 
        PUBLICTXT["snmp.public.txt"]
        PRIVATETXT["snmp.private.txt"]
    end
    
    TARGET --> PUBLIC
    TARGET --> PRIVATE
    PUBLIC --> PUBLICTXT
    PRIVATE --> PRIVATETXT
```

The tool tests both standard community strings in [analyses/snmpwalk.sh:5-6]():
- `public`: Standard read-only community
- `private`: Standard read-write community

Both queries traverse the entire MIB tree using the `.iso` OID root.

Sources: [analyses/nmap.sh:1-54](), [analyses/nmap.sh:20-49](), [analyses/snmpwalk.sh:1-9]()

## Analysis Tool Integration

The analysis tools integrate with FIRMADYNE's emulation environment through standardized interfaces and shared configuration.

### Emulation Environment Integration

```mermaid
graph TB
    subgraph "Emulation Environment"
        QEMU["QEMU Emulated Firmware"]
        NETIF["Network Interface<br/>br0, tap devices"]
        SERVICES["Running Services<br/>HTTP, SNMP, etc."]
    end
    
    subgraph "Configuration Layer"
        WORKDIR["Work Directory<br/>${SCRATCH}/${IID}"]
        RUNSH["run.sh<br/>GUESTIP configuration"]
        CONFIG["firmadyne.config<br/>Global settings"]
    end
    
    subgraph "Analysis Execution"
        MANUAL["Manual Analysis<br/>./runExploits.py -t IP"]
        AUTOMATED["Automated Pipeline<br/>Batch processing"]
        LOGGING["Log Management<br/>Individual exploit logs"]
    end
    
    QEMU --> NETIF
    NETIF --> SERVICES
    WORKDIR --> RUNSH
    CONFIG --> WORKDIR
    
    RUNSH --> MANUAL
    RUNSH --> AUTOMATED
    SERVICES --> MANUAL
    SERVICES --> AUTOMATED
    
    MANUAL --> LOGGING
    AUTOMATED --> LOGGING
```

### Output Management

Analysis tools produce structured output for further processing:

| Tool | Output Format | Location | Content |
|------|---------------|----------|---------|
| `runExploits.py` | Individual log files | `${output}.${exploit_id}.log` | Command output, return codes |
| `webAccess.py` | Text file | User-specified | Accessible URL list |
| `nmap.sh` | Multiple formats | `${WORK_DIR}nmap-basic-tcp.*` | XML, nmap, gnmap formats |
| `snmpwalk.sh` | Text files | `snmp.public.txt`, `snmp.private.txt` | SNMP walk output |

The analysis framework provides comprehensive security testing capabilities for emulated firmware, enabling researchers to identify vulnerabilities, map attack surfaces, and assess the security posture of IoT devices at scale.

Sources: [analyses/runExploits.py:140-186](), [analyses/webAccess.py:71-74](), [analyses/nmap.sh:49-52](), [analyses/README.md:1-11]()

---


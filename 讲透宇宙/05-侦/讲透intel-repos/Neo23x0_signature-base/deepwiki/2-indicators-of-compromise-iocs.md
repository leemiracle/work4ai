<!-- source: DeepWiki mcp.deepwiki.com · repo Neo23x0/signature-base · page 2 Indicators of Compromise (IOCs) · fetched 2026-11-19 -->

# Indicators of Compromise (IOCs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iocs/c2-iocs.txt](iocs/c2-iocs.txt)
- [iocs/filename-iocs.txt](iocs/filename-iocs.txt)
- [iocs/hash-iocs.txt](iocs/hash-iocs.txt)
- [iocs/otx-hash-iocs.txt](iocs/otx-hash-iocs.txt)
- [yara/apt_nk_tradingtech_apr23.yar](yara/apt_nk_tradingtech_apr23.yar)
- [yara/apt_ransom_lockbit_citrixbleed_nov23.yar](yara/apt_ransom_lockbit_citrixbleed_nov23.yar)
- [yara/apt_sofacy.yar](yara/apt_sofacy.yar)
- [yara/apt_turla_kazuar.yar](yara/apt_turla_kazuar.yar)
- [yara/expl_proxyshell.yar](yara/expl_proxyshell.yar)
- [yara/mal_lnx_implant_may22.yar](yara/mal_lnx_implant_may22.yar)
- [yara/thor_inverse_matches.yar](yara/thor_inverse_matches.yar)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Indicators of Compromise (IOCs) subsystem within the signature-base repository. IOCs are forensic artifacts found in systems or networks that indicate potential compromise or malicious activities. The signature-base repository maintains a collection of IOCs to assist security professionals in threat detection and forensic investigations.

This page focuses specifically on the structure, format, and usage of IOC files. For information about YARA rules, see [YARA Rules](#3).

## IOC Types and Structure

The signature-base repository supports multiple types of IOCs, each stored in a dedicated file format optimized for specific detection scenarios:

```mermaid
graph TD
    A["IOC Subsystem"] --> B["Filename IOCs<br>filename-iocs.txt"]
    A --> C["Hash IOCs<br>hash-iocs.txt"]
    A --> D["Command & Control IOCs<br>c2-iocs.txt"]
    A --> E["OTX Hash IOCs<br>otx-hash-iocs.txt"]
    
    B --> B1["File Name Patterns"]
    B --> B2["File Path Patterns"]
    
    C --> C1["MD5 Hashes"]
    C --> C2["SHA1 Hashes"]
    C --> C3["SHA256 Hashes"]
    
    D --> D1["Domain Names"]
    D --> D2["IP Addresses"]
    
    E --> E1["OTX Platform Hashes<br>with References"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [iocs/filename-iocs.txt](), [iocs/hash-iocs.txt](), [iocs/c2-iocs.txt](), [iocs/otx-hash-iocs.txt]()

### Filename IOCs

Filename IOCs identify suspicious files based on their names or paths using regular expressions. These are particularly useful for detecting known malware, suspicious naming patterns, or files in unusual locations.

#### Format

```
# COMMENT
REGEX;SCORE[;EXCEPTION_PATTERN]
```

- **REGEX**: A case-sensitive regular expression to match file paths
- **SCORE**: Numerical value (0-100) indicating confidence level of maliciousness
- **EXCEPTION_PATTERN** (optional): Pattern to exclude false positives

#### Example

```
# Regin malware
\\usbclass\.sys;80
\\msrdc64\.dat;80
\\config\\SystemAudit\.Evt;80
```

This format allows for granular control over detection, with higher scores indicating higher confidence in maliciousness. Scores typically follow these ranges:
- 80-100: High confidence (known malware)
- 60-79: Medium confidence (suspicious)
- 40-59: Low confidence (potentially suspicious)

Sources: [iocs/filename-iocs.txt:1-25]()

### Hash IOCs

Hash IOCs contain cryptographic hashes of known malicious files, allowing for precise identification regardless of filename or location.

#### Format

```
# COMMENT
HASH;COMMENT
```

- Supports MD5, SHA1, and SHA256 hashes
- Comment typically includes malware family, campaign name, or reference

#### Example

```
ad61e8daeeba43e442514b177a1b41ad4b7c6727;Skeleton Key Malware
66da7ed621149975f6e643b4f9886cfd;Symantec Report http://goo.gl/9Tmq2e msuta64.dll
```

Sources: [iocs/hash-iocs.txt:1-16]()

### Command & Control (C2) IOCs

C2 IOCs list domain names and IP addresses used by threat actors for command and control communications.

#### Format

```
# COMMENT
domain.tld
ip-address
```

#### Example

```
# FireEye Operation Snowman https://goo.gl/x1v7mT
suroot.com
58.64.143.244
effers.com
```

Sources: [iocs/c2-iocs.txt:1-30]()

### OTX Hash IOCs

OTX hash IOCs are similar to regular hash IOCs but specifically sourced from the Open Threat Exchange platform, providing additional attribution and reference information.

#### Format

```
HASH;DESCRIPTION URL
```

Sources: [iocs/otx-hash-iocs.txt]()

## IOC Integration and Usage

The IOCs in the signature-base repository are designed to be consumed by security scanning tools, particularly THOR and LOKI (developed by the same author). The following diagram illustrates how IOCs are integrated into the scanning workflow:

```mermaid
graph TD
    A["Scanner<br>(THOR/LOKI)"] --> B["Load IOCs"]
    B --> C1["Parse Filename IOCs"]
    B --> C2["Parse Hash IOCs"]
    B --> C3["Parse C2 IOCs"]
    B --> C4["Load YARA Rules"]
    
    C1 --> D["Scan System"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E1["File Scanning"]
    D --> E2["Memory Scanning"]
    D --> E3["Network Analysis"]
    
    E1 --> F["Match Against IOCs"]
    E2 --> F
    E3 --> F
    
    F --> G["Generate Alerts"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [iocs/filename-iocs.txt](), [iocs/hash-iocs.txt](), [iocs/c2-iocs.txt](), [iocs/otx-hash-iocs.txt]()

## Detailed File Formats

### Filename IOCs Structure

The filename-iocs.txt file contains regex patterns for suspicious file names and paths:

```mermaid
graph LR
    A["filename-iocs.txt"] --> B["Header<br>Comments"]
    A --> C["Pattern<br>Definitions"]
    
    C --> D["REGEX;SCORE;MODIFIER"]
    
    D --> E1["\\svcsstat\.exe;70"]
    D --> E2["ProgramData\\Mail\\MailAg\\;80"]
    D --> E3["(TEMP|Temp)\\[^\\\\\"]+ \.(xmd|yls)$;80"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Filename IOCs are categorized in the file:
- APT group-specific indicators
- Malware family indicators
- Suspicious location/name patterns
- Hacktool indicators

Sources: [iocs/filename-iocs.txt]()

### Hash IOCs Structure

The hash-iocs.txt file organizes hashes by campaigns, threat actors, or malware families:

```mermaid
graph LR
    A["hash-iocs.txt"] --> B["Header<br>Comments"]
    A --> C["Hash<br>Definitions"]
    
    C --> D1["APT Group<br>Hashes"]
    C --> D2["Malware Family<br>Hashes"]
    C --> D3["Campaign<br>Hashes"]
    
    D1 --> E1["Five Eyes QUERTY"]
    D1 --> E2["Equation Group"]
    
    D2 --> F1["Regin"]
    D2 --> F2["Skeleton Key"]
    
    D3 --> G1["Carbanak APT"]
    D3 --> G2["Waterbug Attack"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [iocs/hash-iocs.txt]()

## Scoring System

The signature-base IOC system employs a scoring mechanism for filename IOCs to indicate the confidence level and assist in prioritization:

| Score Range | Confidence Level | Description |
|-------------|-----------------|-------------|
| 80-100      | High            | Known malware indicators, highly suspicious patterns |
| 60-79       | Medium          | Suspicious patterns, may indicate compromise |
| 45-59       | Low             | Former suspicious patterns, higher false positive rate |
| <45         | Informational   | Generic patterns, high false positive rate |

Sources: [iocs/filename-iocs.txt:124-228]()

## Example Use Cases

The IOC files in signature-base are particularly useful for:

1. **Threat Hunting**: Proactively searching for indicators of known threat actors across systems
2. **Incident Response**: Quickly identifying compromised systems during active breaches
3. **Forensic Analysis**: Examining systems for evidence of past compromise
4. **Vulnerability Response**: Identifying exploitation attempts for specific CVEs

Several IOC categories focus on specific threat actors or campaigns:

| Threat Actor/Campaign | IOC Types | Examples |
|-----------------------|-----------|----------|
| Regin | File paths, registry keys, hashes | `\\usbclass\.sys;80`, `\\msrdc64\.dat;80` |
| Equation Group | File paths, hashes | `ystem32\\ee\.dll;80`, `\\fanny\.bmp;80` |
| APT28/Sofacy | File paths, C2 domains | `\\msdeltemp\.dll;50`, `drivres-update.info` |
| Carbanak | Hashes, C2 domains | Multiple MD5 hashes, C2 domains |
| ProxyShell | YARA rules, file paths | Special YARA rules to detect exploitation |

Sources: [iocs/filename-iocs.txt:30-60](), [iocs/c2-iocs.txt:31-36](), [yara/expl_proxyshell.yar]()

## Relationship with YARA Rules

While the IOC files provide static indicators, YARA rules in the signature-base repository offer more complex pattern matching. YARA rules complement IOCs by providing:

1. Content-based detection regardless of filename or hash
2. Detection of previously unknown variants through pattern identification
3. Context-aware matching with condition logic

For exploitation vectors, specialized YARA rules are created to detect attempts and successful compromises, as seen in the ProxyShell exploit detection:

```mermaid
graph TD
    A["IOC Detection<br>Systems"] --> B["Static IOCs"]
    A --> C["YARA Rules"]
    
    B --> B1["Filename Patterns"]
    B --> B2["Hash Values"]
    B --> B3["C2 Indicators"]
    
    C --> C1["Content-Based<br>Detection"]
    C --> C2["Behavior Patterns"]
    C --> C3["Exploitation<br>Attempts"]
    
    C3 --> D1["ProxyShell<br>Exploitation"]
    C3 --> D2["LockBit<br>Indicators"]
    C3 --> D3["BPFDoor<br>Implants"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [yara/expl_proxyshell.yar](), [yara/apt_ransom_lockbit_citrixbleed_nov23.yar](), [yara/mal_lnx_implant_may22.yar]()

## Maintenance and Updates

The IOC files in signature-base are regularly updated to incorporate emerging threats. Updates typically include:

1. New campaigns and threat actors (e.g., recent additions for LockBit, BPFDoor)
2. CVE-specific indicators (e.g., ProxyShell, CitrixBleed)
3. Refinements to reduce false positives

The repository's collaborative nature allows security researchers to contribute new indicators as threats are discovered.

Sources: [yara/apt_ransom_lockbit_citrixbleed_nov23.yar](), [yara/mal_lnx_implant_may22.yar](), [yara/expl_proxyshell.yar]()

## Conclusion

The IOC subsystem in signature-base provides a structured approach to identifying potential security compromises through various indicator types. By offering multiple detection methods (filenames, hashes, C2 servers) with confidence scoring, it allows for flexible and targeted threat hunting and incident response.

When used in conjunction with scanning tools like THOR and LOKI, and complemented by YARA rules, these IOCs form a comprehensive detection framework for a wide range of threats, from common malware to sophisticated APT campaigns.

---


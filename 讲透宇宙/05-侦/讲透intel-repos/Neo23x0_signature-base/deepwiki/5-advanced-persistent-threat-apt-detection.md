<!-- source: DeepWiki mcp.deepwiki.com · repo Neo23x0/signature-base · page 5 Advanced Persistent Threat (APT) Detection · fetched 2026-11-19 -->

# Advanced Persistent Threat (APT) Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yara/apt_apt37.yar](yara/apt_apt37.yar)
- [yara/apt_hafnium.yar](yara/apt_hafnium.yar)
- [yara/apt_hafnium_log_sigs.yar](yara/apt_hafnium_log_sigs.yar)
- [yara/apt_ncsc_report_04_2018.yar](yara/apt_ncsc_report_04_2018.yar)
- [yara/apt_ta18_074A.yar](yara/apt_ta18_074A.yar)
- [yara/expl_cve_2021_26084_confluence_log.yar](yara/expl_cve_2021_26084_confluence_log.yar)
- [yara/yara_mixed_ext_vars.yar](yara/yara_mixed_ext_vars.yar)

</details>



This page documents the Advanced Persistent Threat (APT) detection capabilities of the signature-base repository. It covers the YARA rules and other detection mechanisms specifically designed to identify and analyze APT activity. For more specific information about nation-state actors, see [Nation-State Actor Detection](#5.1), and for details on Turla and NOBELIUM APTs, see [Turla and NOBELIUM Detection](#5.2).

## Overview of APT Detection Approach

The signature-base repository employs a comprehensive approach to detecting Advanced Persistent Threats through carefully crafted YARA rules and Indicators of Compromise (IoCs). These detection mechanisms focus on identifying tools, techniques, and procedures (TTPs) commonly associated with sophisticated threat actors.

The APT detection capabilities are organized by:
- APT group/campaign identifiers
- Exploitation techniques
- Post-exploitation artifacts
- Persistence mechanisms
- Command and control (C2) infrastructure

Sources: [yara/apt_hafnium.yar:18-33](), [yara/apt_hafnium.yar:35-48](), [yara/apt_hafnium_log_sigs.yar:30-46]()

## APT Detection Architecture

The diagram below illustrates the architecture of the APT detection system within the signature-base repository:

```mermaid
graph TD
    A["APT Detection System"] --> B["YARA Rule Detection"]
    A --> C["Forensic Artifact Analysis"]
    A --> D["Log Analysis"]
    
    B --> B1["APT-Specific Rules<br>apt_*.yar"]
    B --> B2["Exploitation Rules<br>expl_*.yar"]
    B --> B3["Webshell Detection<br>webshell_*.yar"]
    
    C --> C1["File Artifacts<br>APT_HAFNIUM_ForensicArtefacts"]
    C --> C2["Registry Artifacts"]
    C --> C3["Memory Artifacts"]
    
    D --> D1["HTTP Log Indicators<br>LOG_APT_HAFNIUM_Exchange_Log_Traces"]
    D --> D2["Application Logs<br>EXPL_LOG_CVE_*"]
    D --> D3["System Event Logs"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [yara/apt_hafnium.yar:18-33](), [yara/apt_hafnium.yar:35-48](), [yara/apt_hafnium_log_sigs.yar:2-13](), [yara/apt_hafnium_log_sigs.yar:15-28](), [yara/apt_hafnium_log_sigs.yar:30-46]()

## APT YARA Rule Structure

The APT detection YARA rules in the signature-base repository follow a consistent structure, as illustrated below:

```mermaid
graph TD
    A["APT YARA Rule"] --> B["Meta Information"]
    A --> C["String Definitions"]
    A --> D["Condition Logic"]
    
    B --> B1["description<br>Describes APT activity"]
    B --> B2["author<br>Rule creator"]
    B --> B3["reference<br>External documentation"]
    B --> B4["date<br>Creation/update date"]
    B --> B5["score<br>Confidence level"]
    
    C --> C1["$s* - ASCII/UTF strings"]
    C --> C2["$x* - High-confidence indicators"]
    C --> C3["$hex* - Byte patterns"]
    C --> C4["$re* - Regex patterns"]
    
    D --> D1["File Type Checks<br>uint16(0) == 0x5a4d"]
    D --> D2["String Presence Logic"]
    D --> D3["File Size Constraints"]
    D --> D4["External Variables<br>(filename, filepath)"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [yara/apt_hafnium.yar:18-33](), [yara/apt_hafnium.yar:50-65](), [yara/apt_ncsc_report_04_2018.yar:9-22]()

## APT Detection Categories

The signature-base contains rules for detecting various aspects of APT operations, organized into the following categories:

| Category | Description | Example Rule | Detection Focus |
|----------|-------------|-------------|-----------------|
| APT Campaign Specific | Rules tailored to specific APT groups | `APT_WEBSHELL_HAFNIUM_SecChecker_Mar21_1` | Tools, artifacts unique to specific threat actors |
| Exploitation | Detects exploitation of vulnerabilities | `EXPL_LOG_CVE_2021_27065_Exchange_Forensic_Artefacts_Mar21_1` | Exploitation patterns, payloads |
| Webshells | Identifies web-based backdoors | `WEBSHELL_ASPX_SportsBall` | Command execution, file upload capabilities |
| Post-Exploitation | Detects activities after initial compromise | `APT_HAFNIUM_Forensic_Artefacts_Mar21_1` | Lateral movement, credential theft |
| Lateral Movement | Identifies attempts to spread within network | `Batch_Script_To_Run_PsExec` | PsExec usage, network scanning |
| Credential Theft | Detects password stealing tools | `HKTL_PS1_PowerCat_Mar21` | PowerShell scripts, memory dumping |

Sources: [yara/apt_hafnium.yar:18-33](), [yara/apt_hafnium.yar:50-65](), [yara/apt_hafnium.yar:139-157](), [yara/apt_hafnium.yar:159-180](), [yara/apt_ncsc_report_04_2018.yar:91-107](), [yara/apt_hafnium.yar:84-103]()

## HAFNIUM APT Detection

The signature-base repository includes extensive coverage for the HAFNIUM APT group, which targeted Microsoft Exchange servers. The detection mechanisms for HAFNIUM include:

```mermaid
graph TD
    A["HAFNIUM Detection<br>System"] --> B["Webshell Detection"]
    A --> C["Exchange Exploit Detection"]
    A --> D["Post-Exploitation Artifacts"]
    A --> E["Log-Based Detection"]
    
    B --> B1["APT_WEBSHELL_HAFNIUM_SecChecker"]
    B --> B2["APT_WEBSHELL_HAFNIUM_Chopper_WebShell"]
    B --> B3["WEBSHELL_ASPX_SportsBall"]
    B --> B4["WEBSHELL_ASP_Embedded"]
    
    C --> C1["EXPL_LOG_CVE_2021_27065"]
    C --> C2["EXPL_LOG_CVE_2021_26858"]
    C --> C3["WEBSHELL_CVE_2021_27065"]
    
    D --> D1["APT_HAFNIUM_ForensicArtefacts"]
    D --> D2["APT_HAFNIUM_ForensicArtefacts_WER"]
    D --> D3["APT_HAFNIUM_ForensicArtefacts_Cab_Recon"]
    
    E --> E1["LOG_APT_HAFNIUM_Exchange_Log_Traces"]
    E --> E2["LOG_Exchange_Forensic_Artefacts_CleanUp"]
    E --> E3["LOG_CVE_2021_27065"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [yara/apt_hafnium.yar:18-33](), [yara/apt_hafnium.yar:50-65](), [yara/apt_hafnium.yar:67-82](), [yara/apt_hafnium.yar:139-157](), [yara/apt_hafnium.yar:159-180](), [yara/apt_hafnium.yar:235-273](), [yara/apt_hafnium_log_sigs.yar:2-13](), [yara/apt_hafnium_log_sigs.yar:15-28](), [yara/apt_hafnium_log_sigs.yar:30-46](), [yara/apt_hafnium_log_sigs.yar:48-65]()

### Exchange Server APT TTPs

The repository contains specialized detection for Exchange Server-targeted APT techniques:

| APT Technique | Detection Mechanism | Indicators |
|---------------|---------------------|------------|
| ProxyLogon Exploitation | `EXPL_LOG_CVE_2021_27055_Exchange_Forensic_Artefacts` | Unique URL patterns, ServerInfo tokens |
| Webshell Deployment | `WEBSHELL_ASPX_SimpleSeeSharp`, `WEBSHELL_ASPX_reGeorgTunnel` | File upload capabilities, socket manipulation |
| Credential Theft | `HKTL_PS1_PowerCat_Mar21`, `APT_HAFNIUM_Forensic_Artefacts_Mar21_1` | PowerShell scripts, LSASS dumping |
| Reconnaissance | `APT_HAFNIUM_ForensicArtefacts_Cab_Recon_Mar21_1` | Network scanning, IP data collection |
| Post-Exploitation Cleanup | `LOG_Exchange_Forensic_Artefacts_CleanUp_Activity_Mar21_1` | Deletion of logs, hiding of artifacts |

Sources: [yara/apt_hafnium.yar:84-103](), [yara/apt_hafnium.yar:105-119](), [yara/apt_hafnium.yar:121-136](), [yara/apt_hafnium.yar:138-157](), [yara/apt_hafnium.yar:159-180](), [yara/apt_hafnium.yar:252-273](), [yara/apt_hafnium_log_sigs.yar:67-90](), [yara/apt_hafnium_log_sigs.yar:48-65]()

## Other APT Groups Detection

Beyond HAFNIUM, the signature-base repository includes detection capabilities for multiple APT groups:

| APT Group/Campaign | Detection Focus | Example Rules |
|-------------------|-----------------|---------------|
| APT37 (North Korea) | User-Agent patterns | `APT_NK_Methodology_Artificial_UserAgent_IE_Win7` |
| COZY BEAR / FANCY BEAR | Modified system utilities | `COZY_FANCY_BEAR_modified_VmUpgradeHelper` |
| NCSC Reported APTs | Byte patterns in AES key generation | `Bytes_used_in_AES_key_generation`, `Partial_Implant_ID` |
| Iron Tiger | RAT variants | `IronTiger_Gh0stRAT_variant` |
| TA18-074A | Screen capture utilities, scripts | `TA18_074A_screen`, `TA18_074A_scripts` |
| RU Snake Malware | Queue files | `APT_MAL_RU_Snake_Malware_Queue_File_May23_1` |

Sources: [yara/apt_apt37.yar:1-17](), [yara/yara_mixed_ext_vars.yar:29-45](), [yara/yara_mixed_ext_vars.yar:47-62](), [yara/apt_ncsc_report_04_2018.yar:9-22](), [yara/apt_ncsc_report_04_2018.yar:24-37](), [yara/apt_ta18_074A.yar:34-51](), [yara/apt_ta18_074A.yar:53-67](), [yara/yara_mixed_ext_vars.yar:486-501]()

## APT Webshell Detection

Webshells are a common tool used by APT actors. The signature-base repository includes specialized detection for APT-related webshells:

```mermaid
graph TD
    A["APT Webshell<br>Detection"] --> B["ASP/ASPX Webshells"]
    A --> C["JSP Webshells"]
    A --> D["PHP Webshells"]
    A --> E["Obfuscated Webshells"]
    
    B --> B1["WEBSHELL_ASP_Embedded_Mar21_1"]
    B --> B2["APT_WEBSHELL_HAFNIUM_Chopper_WebShell"]
    B --> B3["APT_WEBSHELL_Tiny_WebShell"]
    B --> B4["WEBSHELL_ASPX_SimpleSeeSharp"]
    B --> B5["WEBSHELL_ASPX_SportsBall"]
    
    C --> C1["JSP-Based Backdoors"]
    
    D --> D1["PHP Web Backdoors"]
    
    E --> E1["Encoded JavaScript<br>APT_WEBSHELL_HAFNIUM_Chopper_Mar21_4"]
    E --> E2["Base64 Encoded Payload"]
    E --> E3["GIF Cloaked Webshells<br>GIFCloaked_Webshell_A"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [yara/apt_hafnium.yar:2-16](), [yara/apt_hafnium.yar:50-65](), [yara/apt_hafnium.yar:67-82](), [yara/apt_hafnium.yar:121-136](), [yara/apt_hafnium.yar:139-157](), [yara/apt_hafnium.yar:159-180](), [yara/apt_hafnium.yar:218-233](), [yara/yara_mixed_ext_vars.yar:180-201](), [yara/apt_ncsc_report_04_2018.yar:176-192](), [yara/apt_ta18_074A.yar:9-24]()

### Common APT Webshell Characteristics

APT webshells typically exhibit the following characteristics:

| Characteristic | Detection Pattern | Example in Code |
|----------------|------------------|----------------|
| Command Execution | Eval statements with request parameters | `eval(Request[\"` |
| File Upload | Stream writing capabilities | `System.IO.StreamWriter sw = new System.IO.StreamWriter(Request.Form[\"p\"]` |
| Obfuscation | Base64 encoding, character escaping | `.FromBase64String(` |
| Small Size | Minimalistic functionality, low file size | `filesize < 300 and all of ($s*) and $x1` |
| OGNL Injection | Object-Graph Navigation Library exploitation | `[util.velocity.debug.DebugReferenceInsertionEventHandler] referenceInsert` |
| HTTP Header Manipulation | Custom headers for C2 communication | `Request.Headers.Get` |

Sources: [yara/apt_hafnium.yar:50-65](), [yara/apt_hafnium.yar:67-82](), [yara/apt_hafnium.yar:121-136](), [yara/apt_hafnium.yar:159-180](), [yara/apt_hafnium.yar:218-233](), [yara/expl_cve_2021_26084_confluence_log.yar:2-24]()

## APT Log-Based Detection

The signature-base repository includes specialized YARA rules designed for log analysis to detect APT activities:

| Log Type | Rule | Detection Focus |
|----------|------|-----------------|
| HTTP Logs | `LOG_APT_HAFNIUM_Exchange_Log_Traces_Mar21_1` | Suspicious URL patterns, user agents |
| Exchange Server Logs | `EXPL_LOG_CVE_2021_27065_Exchange_Forensic_Artefacts_Mar21_1` | OAB virtual directory modifications |
| Cleanup Activity Logs | `LOG_Exchange_Forensic_Artefacts_CleanUp_Activity_Mar21_1` | Command patterns indicating artifact removal |
| Confluence Server Logs | `LOG_EXPL_Confluence_RCE_CVE_2021_26084_Sep21` | Exploitation of Confluence RCE vulnerability |
| Proxy Logs | `EXPL_LOG_CVE_2021_26858_Exchange_Forensic_Artefacts_Mar21_1` | Suspicious POST requests to specific Exchange paths |

Sources: [yara/apt_hafnium_log_sigs.yar:2-13](), [yara/apt_hafnium_log_sigs.yar:15-28](), [yara/apt_hafnium_log_sigs.yar:30-46](), [yara/apt_hafnium_log_sigs.yar:48-65](), [yara/apt_hafnium_log_sigs.yar:67-90](), [yara/apt_hafnium_log_sigs.yar:92-104](), [yara/expl_cve_2021_26084_confluence_log.yar:2-24]()

## Integration with Detection Tools

The APT detection rules integrate with scanning tools like THOR and LOKI through a standardized structure and external variables:

```mermaid
graph LR
    A["APT Detection<br>YARA Rules"] --> B["External<br>Variables"]
    A --> C["Rule<br>Structure"]
    
    B --> B1["filename"]
    B --> B2["filepath"]
    B --> B3["extension"]
    B --> B4["filetype"]
    B --> B5["owner"]
    
    C --> C1["Meta Section<br>ID & Score"]
    C --> C2["Strings Section"]
    C --> C3["Condition Logic"]
    
    D["THOR/LOKI<br>Scanners"] --> D1["Load Rules"]
    D --> D2["Set External Variables"]
    D --> D3["Execute Scans"]
    D --> D4["Report Matches"]
    
    A -.-> D
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [yara/yara_mixed_ext_vars.yar:1-6](), [yara/yara_mixed_ext_vars.yar:11-27](), [yara/yara_mixed_ext_vars.yar:29-45](), [yara/yara_mixed_ext_vars.yar:134-151](), [yara/yara_mixed_ext_vars.yar:180-201](), [yara/yara_mixed_ext_vars.yar:486-501]()

### External Variables in APT Detection

The signature-base repository uses external variables to enhance APT detection capabilities:

| External Variable | Purpose | Example Usage |
|-------------------|---------|---------------|
| `filename` | Match against specific filenames | `filename == "VmUpgradeHelper.exe" and not all of ($s*)` |
| `filepath` | Check file location | `filepath contains "\\Registration\\"` |
| `extension` | Target specific file types | `extension == ".exe" and not uint16(0) == 0x5a4d and 1 of them` |
| `owner` | Check file ownership | `owner == "confluence" and not filepath contains "/confluence/"` |
| `filetype` | Check file type | `filetype == "EXE"` |

Sources: [yara/yara_mixed_ext_vars.yar:29-45](), [yara/yara_mixed_ext_vars.yar:47-62](), [yara/yara_mixed_ext_vars.yar:395-403](), [yara/yara_mixed_ext_vars.yar:486-501]()

## Conclusion

The signature-base repository provides comprehensive APT detection capabilities through carefully crafted YARA rules targeting various aspects of APT operations. From initial exploitation to post-exploitation activities, the detection mechanisms cover the full attack lifecycle with specialized rules for webshells, forensic artifacts, and log analysis.

For more specific information about nation-state actors, see [Nation-State Actor Detection](#5.1), and for details on Turla and NOBELIUM APTs, see [Turla and NOBELIUM Detection](#5.2).

---


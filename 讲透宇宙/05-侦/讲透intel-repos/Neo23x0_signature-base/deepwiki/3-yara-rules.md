<!-- source: DeepWiki mcp.deepwiki.com · repo Neo23x0/signature-base · page 3 YARA Rules · fetched 2026-11-19 -->

# YARA Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/yara-assemble.yml](.github/workflows/yara-assemble.yml)
- [README.md](README.md)
- [yara/apt_apt29_nobelium_may21.yar](yara/apt_apt29_nobelium_may21.yar)
- [yara/apt_apt37.yar](yara/apt_apt37.yar)
- [yara/apt_ncsc_report_04_2018.yar](yara/apt_ncsc_report_04_2018.yar)
- [yara/apt_ta18_074A.yar](yara/apt_ta18_074A.yar)
- [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar](yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar)
- [yara/expl_cve_2021_26084_confluence_log.yar](yara/expl_cve_2021_26084_confluence_log.yar)
- [yara/gen_fake_amsi_dll.yar](yara/gen_fake_amsi_dll.yar)
- [yara/gen_malware_MacOS_plist_suspicious.yar](yara/gen_malware_MacOS_plist_suspicious.yar)
- [yara/gen_susp_obfuscation.yar](yara/gen_susp_obfuscation.yar)
- [yara/gen_susp_svg_js_phish_mar25.yar](yara/gen_susp_svg_js_phish_mar25.yar)
- [yara/gen_suspicious_strings.yar](yara/gen_suspicious_strings.yar)
- [yara/gen_webshells.yar](yara/gen_webshells.yar)
- [yara/gen_webshells_ext_vars.yar](yara/gen_webshells_ext_vars.yar)
- [yara/mal_octowave_loader_mar25.yar](yara/mal_octowave_loader_mar25.yar)
- [yara/yara_mixed_ext_vars.yar](yara/yara_mixed_ext_vars.yar)

</details>



YARA rules form the core detection mechanism of the signature-base repository. They provide pattern-matching capabilities to identify malicious files, suspicious behaviors, and indicators of compromise across systems. This page covers the structure, organization, and usage of YARA rules within the repository. For information about Indicators of Compromise (IOCs), see [Indicators of Compromise (IOCs)](#2).

## YARA Rule Overview

YARA is a pattern matching tool designed to help malware researchers identify and classify malware samples. In the signature-base repository, YARA rules are used to detect various threats ranging from general malware to specific APT campaigns, web shells, and exploitation techniques.

The YARA rules in this repository follow a specific design philosophy:

1. High quality with minimal false positives
2. Clear structure and organization
3. Consistent rule format
4. Regular updates to address emerging threats

Sources: [README.md:8-13]()

## Rule Structure

A typical YARA rule consists of four main components:

```mermaid
graph TD
    A["YARA Rule"] --> B["Rule Header"]
    A --> C["Meta Section"]
    A --> D["Strings Section"]
    A --> E["Condition Section"]
    
    B --> B1["rule name modifier { ... }"]
    C --> C1["description, author, date, etc."]
    D --> D1["Pattern definitions ($string_name = ...)"]
    E --> E1["Logical conditions that trigger the rule"]
```

### Rule Header

The rule header defines the rule name and optional modifiers. The name should be unique and descriptive of what the rule detects.

### Meta Section

The meta section provides context about the rule, such as:

- Description of what the rule detects
- Author information
- References to related sources
- Creation and modification dates
- Hash values of known samples
- Severity score

Example:
```
meta:
    description = "Detects BoomBox malware used by APT29 / NOBELIUM"
    author = "Florian Roth (Nextron Systems)"
    reference = "https://www.microsoft.com/security/blog/2021/05/28/breaking-down-nobeliums-latest-early-stage-toolset/"
    date = "2021-05-29"
    hash1 = "0acb884f2f4cfa75b726cb8290b20328c8ddbcd49f95a1d761b7d131b95bafec"
```

Sources: [yara/apt_apt29_nobelium_may21.yar:206-215]()

### Strings Section

The strings section defines the patterns to search for within files. These can be:

- Text strings (ASCII or wide character)
- Hex patterns (raw bytes)
- Regular expressions

Example:
```
strings:
    $x1 = "\\Microsoft\\NativeCache\\NativeCacheSvc.dll" wide
    $x2 = "\\NativeCacheSvc.dll _configNativeCache" wide
    $a1 = "/content.dropboxapi.com" wide fullword
```

Sources: [yara/apt_apt29_nobelium_may21.yar:216-221]()

### Condition Section

The condition section defines the logical conditions that must be met for the rule to trigger. This can include:

- Logical operators (and, or, not)
- Count operators
- File properties (filesize, uint16, etc.)
- Position constraints

Example:
```
condition:
    uint16(0) == 0x5a4d and
    filesize < 40KB and
    3 of them or 4 of them
```

Sources: [yara/apt_apt29_nobelium_may21.yar:230-233]()

## Rule Categories

The YARA rules in the signature-base repository are organized into different categories based on their detection focus:

```mermaid
graph LR
    A["YARA Rules"] --> B["Malware Detection"]
    A --> C["APT Detection"]
    A --> D["Webshell Detection"]
    A --> E["Exploit Detection"]
    A --> F["Suspicious Behavior"]
    
    B --> B1["Generic malware patterns"]
    B --> B2["Specific malware families"]
    
    C --> C1["APT group-specific rules"]
    C --> C2["Campaign-specific rules"]
    
    D --> D1["PHP webshells"]
    D --> D2["ASP webshells"]
    D --> D3["JSP webshells"]
    
    E --> E1["Known vulnerability exploitation"]
    E --> E2["Zero-day detection"]
    
    F --> F1["Obfuscation techniques"]
    F --> F2["Suspicious strings"]
    F --> F3["Anomalous behavior"]
```

Sources: [mermaid diagram from core detection capabilities](), [yara/gen_webshells.yar:5-81](), [yara/apt_apt29_nobelium_may21.yar:1-323]()

### Malware Detection

Rules designed to detect generic malware patterns or specific malware families. These rules often look for characteristic code patterns, strings, or behaviors associated with known malware.

### APT Campaign Detection

Rules targeting Advanced Persistent Threats (APTs) and their campaigns. These rules are typically created in response to specific threat intelligence and are designed to detect tools, techniques, and procedures (TTPs) used by known threat actors.

Example: The APT29/NOBELIUM rules detect various components of their toolset including BoomBox, NativeZone, and EnvyScout.

Sources: [yara/apt_apt29_nobelium_may21.yar:56-323]()

### Webshell Detection

Rules for detecting web shells across different technologies. The repository has extensive coverage of web shell detection, particularly for PHP-based web shells.

The PHP webshell detection rules follow a specific approach:

1. Identify payload execution mechanisms (eval, exec, system, etc.)
2. Look for input methods (GET, POST, REQUEST parameters)
3. Check for obfuscation techniques
4. Add constraints to reduce false positives

Sources: [yara/gen_webshells.yar:5-26]()

### Exploit Detection

Rules for detecting exploitation attempts against known vulnerabilities. These rules often look for specific patterns in logs or forensic artifacts that indicate an exploitation attempt.

Example: Rules for detecting exploitation of Citrix NetScaler ADC vulnerability (CVE-2023-3519).

Sources: [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar:1-102]()

### Suspicious Behavior Detection

Rules for flagging potentially suspicious behaviors, obfuscation techniques, or anomalies that may indicate malicious activity. These rules may have a lower confidence score but can help identify subtle indicators of compromise.

Sources: [yara/gen_suspicious_strings.yar:1-457](), [yara/gen_susp_obfuscation.yar:1-136]()

## Detection Methodologies

The YARA rules in the repository employ various detection methodologies to identify threats:

```mermaid
graph TD
    A["Detection Methodologies"] --> B["Signature-Based"]
    A --> C["Behavioral"]
    A --> D["Anomaly-Based"]
    
    B --> B1["String Matching"]
    B --> B2["Byte Pattern Matching"]
    B --> B3["Hash Matching"]
    
    C --> C1["Suspicious API Usage"]
    C --> C2["Command Sequences"]
    C --> C3["Process Activity"]
    
    D --> D1["File Size Anomalies"]
    D --> D2["Extension/Content Mismatch"]
    D --> D3["Entropy Analysis"]
    D --> D4["Obfuscation Detection"]
```

Sources: [mermaid diagram from threat detection methodologies]()

### Signature-Based Detection

This approach matches specific patterns or signatures known to be associated with malicious activity. Examples include:

- String matching: Looking for suspicious function names or command strings
- Byte pattern matching: Identifying specific byte sequences in executable files
- Hash matching: Comparing file hashes against known malicious files

### Behavioral Detection

This approach looks for suspicious behaviors rather than specific signatures. Examples include:

- Identifying suspicious API usage
- Detecting unusual command sequences
- Flagging abnormal process activity

### Anomaly-Based Detection

This approach identifies deviations from normal patterns. Examples include:

- File size anomalies
- Mismatches between file extension and content
- High entropy in file sections (indicating encryption or obfuscation)
- Use of obfuscation techniques

## External Variables in YARA Rules

Some YARA rules in the repository use external variables for context-aware scanning. These rules require scanning tools that support these variables, such as LOKI or THOR.

```mermaid
graph TB
    A["External Variables in YARA Rules"] --> B["filename"]
    A --> C["filepath"]
    A --> D["extension"]
    A --> E["filetype"]
    A --> F["owner"]
    
    B --> B1["Used for checking specific filenames"]
    C --> C1["Used for path-based checks"]
    D --> D1["Used for extension-based filtering"]
    E --> E1["Used for file type validation"]
    F --> F1["Used for file ownership checks"]
    
    G["Example Files"] --> H["generic_anomalies.yar"]
    G --> I["general_cloaking.yar"]
    G --> J["gen_webshells_ext_vars.yar"]
    G --> K["thor_inverse_matches.yar"]
    G --> L["yara_mixed_ext_vars.yar"]
    G --> M["configured_vulns_ext_vars.yar"]
    G --> N["gen_fake_amsi_dll.yar"]
```

Sources: [README.md:23-34](), [yara/yara_mixed_ext_vars.yar:1-557](), [yara/gen_webshells_ext_vars.yar:1-103]()

### Common External Variables

- **filename**: The name of the file being scanned (e.g., checking if a file named "amsi.dll" has abnormal characteristics)
- **filepath**: The complete path of the file (e.g., checking if a file is in a suspicious location)
- **extension**: The file extension (e.g., verifying that the extension matches the file content)
- **filetype**: The determined file type (e.g., ensuring an EXE file isn't pretending to be a document)
- **owner**: The file owner (e.g., detecting when critical system files have unexpected owners)

### Examples of External Variable Usage

```
condition:
    uint16(0) == 0x5a4d and filesize < 3000KB and all of them or 4 of them
    and not filename == "acrotray.exe" and not filename == "AcroTray.exe"
```

```
condition:
    filesize < 10MB and $sa1
    or (
        filepath == "/var/log"
        and filename matches /^(bash|sh)\.log/
        and 1 of ($sb*)
    )
```

Sources: [yara/yara_mixed_ext_vars.yar:23-26](), [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar:19-24]()

## Rule Development Techniques

The repository employs various techniques to create effective YARA rules:

### String Definition Techniques

- **Text strings**: Simple ASCII or wide-character strings
  ```
  $s1 = "suspicious string" ascii
  $s2 = "another string" wide
  ```

- **Hex patterns**: Raw byte sequences
  ```
  $h1 = { 4D 5A 90 00 }
  ```

- **Regular expressions**: Pattern matching with wildcards
  ```
  $r1 = /eval\s*\(\s*\$_POST\[\s*['"]/ nocase
  ```

### Condition Logic

- **Simple conditions**: Basic logical operations
  ```
  condition:
      $s1 and $s2
  ```

- **Counting conditions**: Threshold-based matching
  ```
  condition:
      3 of ($s*)
  ```

- **Complex conditions**: Multi-level logic with grouping
  ```
  condition:
      uint16(0) == 0x5a4d and
      filesize < 1000KB and
      ($x1 or (2 of ($s*) and 1 of ($a*)))
  ```

### False Positive Reduction

- **File properties checks**: Validating file type, size, or structure
  ```
  condition:
      uint16(0) == 0x5a4d and filesize < 100KB and all of ($s*)
  ```

- **Exclusion patterns**: Explicitly excluding known false positives
  ```
  $fp1 = "legitimate string"
  condition:
      all of ($s*) and not any of ($fp*)
  ```

- **Contextual constraints**: Ensuring patterns appear in specific contexts
  ```
  condition:
      $a at 0 and $b in (100..200) and #c > 5
  ```

Sources: [yara/gen_webshells.yar:83-411](), [yara/gen_suspicious_strings.yar:11-31]()

## Rule Organization in the Repository

The YARA rules in the repository are organized into files based on their purpose and focus:

### Naming Conventions

Files follow a consistent naming pattern:

- `apt_*.yar`: Rules for specific APT groups or campaigns
- `gen_*.yar`: Generic rules for various threat types
- `expl_*.yar`: Rules for specific exploits or vulnerabilities
- `mal_*.yar`: Rules for specific malware families

### Rule Assembly

The repository includes a GitHub workflow that assembles individual YARA rule files into a single combined file, excluding those that use external variables.

```
signature-base.yar = all individual .yar files EXCEPT:
- generic_anomalies.yar
- general_cloaking.yar
- gen_webshells_ext_vars.yar
- thor_inverse_matches.yar
- yara_mixed_ext_vars.yar
- configured_vulns_ext_vars.yar
- gen_fake_amsi_dll.yar
- expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar
- yara-rules_vuln_drivers_strict_renamed.yar
```

Sources: [.github/workflows/yara-assemble.yml:1-32]()

## Integration with Scanning Tools

The YARA rules in the signature-base repository are primarily designed for use with:

1. **LOKI**: An open-source scanner for detecting indicators of compromise
2. **THOR Lite**: A commercial endpoint scanner from Nextron Systems

Both tools support the external variables required by some of the rules and are designed to effectively handle and interpret the rule conditions.

## Conclusion

YARA rules in the signature-base repository provide a robust mechanism for detecting various threats, from general malware to specific APT campaigns and exploitation techniques. The rules are organized, well-documented, and designed to minimize false positives while maintaining high detection rates.

The repository continues to evolve, with new rules being added to address emerging threats and existing rules being updated to improve detection capabilities.

---


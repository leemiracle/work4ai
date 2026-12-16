<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · extra page Code Analysis and SAST Rules · fetched 2026-11-16 -->

# Code Analysis and SAST Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py](mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py)
- [mobsf/StaticAnalyzer/models.py](mobsf/StaticAnalyzer/models.py)
- [mobsf/StaticAnalyzer/views/android/code_analysis.py](mobsf/StaticAnalyzer/views/android/code_analysis.py)
- [mobsf/StaticAnalyzer/views/android/db_interaction.py](mobsf/StaticAnalyzer/views/android/db_interaction.py)
- [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml](mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml)
- [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml](mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml)
- [mobsf/StaticAnalyzer/views/android/so.py](mobsf/StaticAnalyzer/views/android/so.py)
- [mobsf/StaticAnalyzer/views/common/appsec.py](mobsf/StaticAnalyzer/views/common/appsec.py)
- [mobsf/StaticAnalyzer/views/ios/db_interaction.py](mobsf/StaticAnalyzer/views/ios/db_interaction.py)
- [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml](mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml)
- [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml](mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml)
- [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml](mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml)
- [mobsf/install/windows/setup.py](mobsf/install/windows/setup.py)
- [mobsf/templates/pdf/android_report.html](mobsf/templates/pdf/android_report.html)
- [mobsf/templates/pdf/ios_report.html](mobsf/templates/pdf/ios_report.html)
- [mobsf/templates/static_analysis/android_binary_analysis.html](mobsf/templates/static_analysis/android_binary_analysis.html)
- [mobsf/templates/static_analysis/android_source_analysis.html](mobsf/templates/static_analysis/android_source_analysis.html)
- [mobsf/templates/static_analysis/ios_binary_analysis.html](mobsf/templates/static_analysis/ios_binary_analysis.html)
- [mobsf/templates/static_analysis/ios_source_analysis.html](mobsf/templates/static_analysis/ios_source_analysis.html)

</details>



## Purpose and Scope

This document describes MobSF's YAML-based Static Application Security Testing (SAST) rule engine used for code-level security analysis. The rule engine performs pattern matching on decompiled code to detect security vulnerabilities, insecure API usage, hardcoded secrets, weak cryptography, and other security issues. 

For information about APK decompilation and extraction, see [APK Processing and Analysis](#2.1.1). For information about certificate validation, see [Certificate Analysis](#2.1.3). For information about malware domain checking (which uses separate signature databases), see [Malware and Tracker Detection](#2.4).

---

## Rule Engine Architecture

The SAST rule engine operates on decompiled source code files (Java for Android, Objective-C/Swift for iOS) and applies YAML-defined pattern matching rules to identify security issues.

### Rule File Organization

```mermaid
graph TB
    subgraph "Android Rules"
        AndroidRules["android_rules.yaml<br/>General security rules"]
        AndroidNIAP["android_niap.yaml<br/>NIAP compliance rules"]
    end
    
    subgraph "iOS Rules"
        ObjCRules["objective_c_rules.yaml<br/>Objective-C rules"]
        SwiftRules["swift_rules.yaml<br/>Swift rules"]
        iOSAPIs["ios_apis.yaml<br/>API detection rules"]
    end
    
    subgraph "Analysis Engine"
        RuleLoader["Rule Loader<br/>Parses YAML files"]
        PatternMatcher["Pattern Matcher<br/>Applies regex patterns"]
        FindingAggregator["Finding Aggregator<br/>Collects and categorizes"]
    end
    
    DecompiledCode["Decompiled Source Code<br/>Java/Objective-C/Swift"]
    
    AndroidRules --> RuleLoader
    AndroidNIAP --> RuleLoader
    ObjCRules --> RuleLoader
    SwiftRules --> RuleLoader
    iOSAPIs --> RuleLoader
    
    RuleLoader --> PatternMatcher
    DecompiledCode --> PatternMatcher
    PatternMatcher --> FindingAggregator
    
    FindingAggregator --> SecurityReport["Security Findings<br/>Categorized by severity"]
```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:1-771](), [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml:1-357](), [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:1-396](), [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1-566](), [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml:1-85]()

---

## Rule File Structure

Each SAST rule is defined as a YAML object with a standardized structure. Rules are organized in arrays within platform-specific YAML files.

### Core Rule Schema

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | Unique identifier for the rule |
| `message` | string | Yes | Human-readable description of the finding |
| `type` | string | Yes | Pattern matching type (Regex, RegexAnd, RegexOr, RegexAndOr, RegexAndNot) |
| `pattern` | string or array | Yes | Regex pattern(s) to match |
| `severity` | string | Yes | Severity level (info, warning, high, good) |
| `input_case` | string | Yes | Case sensitivity (exact, lower) |
| `metadata` | object | Yes | Additional metadata (cvss, cwe, masvs, owasp-mobile, ref) |

### Example Rule Structure

```yaml
- id: android_insecure_ssl
  message: >-
    Insecure Implementation of SSL. Trusting all the certificates or accepting
    self signed certificates is a critical Security Hole. This application is
    vulnerable to MITM attacks
  type: RegexAnd
  pattern:
    - javax\.net\.ssl
    - >-
      TrustAllSSLSocket-Factory|AllTrustSSLSocketFactory|NonValidatingSSLSocketFactory|net\.SSLCertificateSocketFactory|ALLOW_ALL_HOSTNAME_VERIFIER|\.setDefaultHostnameVerifier\(|NullHostnameVerifier\(
  severity: high
  input_case: exact
  metadata:
    cvss: 7.4
    cwe: cwe-295
    owasp-mobile: m3
    masvs: network-3
    ref: https://github.com/MobSF/owasp-mstg/blob/master/Document/0x05g-Testing-Network-Communication.md#android-network-apis
```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:25-42]()

---

## Rule Types and Pattern Matching

MobSF supports multiple pattern matching strategies to accommodate different detection scenarios.

### Pattern Matching Types

```mermaid
graph LR
    subgraph "Simple Matching"
        Regex["Regex<br/>Single pattern match"]
    end
    
    subgraph "Logical Combinations"
        RegexAnd["RegexAnd<br/>All patterns must match"]
        RegexOr["RegexOr<br/>Any pattern can match"]
        RegexAndOr["RegexAndOr<br/>First AND, then OR"]
        RegexAndNot["RegexAndNot<br/>First AND, second NOT"]
    end
    
    SourceCode["Source Code File"]
    
    SourceCode --> Regex
    SourceCode --> RegexAnd
    SourceCode --> RegexOr
    SourceCode --> RegexAndOr
    SourceCode --> RegexAndNot
    
    Regex --> Match{"Match?"}
    RegexAnd --> Match
    RegexOr --> Match
    RegexAndOr --> Match
    RegexAndNot --> Match
    
    Match -->|Yes| Finding["Security Finding"]
    Match -->|No| NextRule["Next Rule"]
```

### Type: Regex

Matches a single regular expression pattern in the code.

**Example:**
```yaml
- id: android_ip_disclosure
  type: Regex
  pattern: '(?<![.\d])(?:(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])\.){3}(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])(?![.\d])'
```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:1-11]()

### Type: RegexAnd

All patterns in the array must match within the same file for a finding to be reported.

**Example:**
```yaml
- id: android_sql_cipher_aes256
  type: RegexAnd
  pattern:
    - SQLiteDatabase\.loadLibs\(
    - net\.sqlcipher\.
```

This detects SQLCipher usage only when both patterns are present.

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:181-195]()

### Type: RegexOr

Any pattern in the array can match to trigger a finding.

**Example:**
```yaml
- id: android_read_write_external
  type: RegexOr
  pattern:
    - \.getExternalStorage
    - \.getExternalFilesDir\(
```

This detects external storage access through multiple APIs.

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:119-134]()

### Type: RegexAndOr

First pattern must match (AND), then at least one pattern from the nested array must match (OR).

**Example:**
```yaml
- id: android_webview_allow_file_from_url
  type: RegexAndOr
  pattern:
    - setJavaScriptEnabled\(true\)
    - - \.setAllowFileAccessFromFileURLs\(true\)
      - \.setAllowUniversalAccessFromFileURLs\(true\)
```

This detects JavaScript-enabled WebViews that also allow file URL access.

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:164-180]()

### Type: RegexAndNot

First pattern must match (AND), but second pattern must NOT match.

**Example:**
```yaml
- id: ios_webview_disable_js
  type: RegexAndNot
  pattern:
    - WKWebView
    - \.javaScriptEnabled = false
```

This detects WKWebView usage where JavaScript is NOT explicitly disabled.

Sources: [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:495-508]()

---

## Android Security Rules

The Android rule set (`android_rules.yaml`) contains comprehensive security checks covering cryptography, data storage, network security, WebView configuration, and anti-tampering mechanisms.

### Rule Categories

```mermaid
graph TB
    AndroidRules["android_rules.yaml<br/>71 security rules"]
    
    AndroidRules --> Crypto["Cryptography Rules<br/>13 rules"]
    AndroidRules --> Storage["Data Storage Rules<br/>12 rules"]
    AndroidRules --> Network["Network Security Rules<br/>8 rules"]
    AndroidRules --> WebView["WebView Security Rules<br/>7 rules"]
    AndroidRules --> AntiTamper["Anti-Tampering Rules<br/>11 rules"]
    AndroidRules --> Misc["Miscellaneous Rules<br/>20 rules"]
    
    Crypto --> CryptoExamples["• Weak encryption (ECB, DES, RC4)<br/>• Weak hashing (MD5, SHA1)<br/>• Insecure random (java.util.Random)<br/>• Weak IV"]
    
    Storage --> StorageExamples["• World readable/writable files<br/>• External storage access<br/>• Temp file creation<br/>• Logging sensitive data"]
    
    Network --> NetworkExamples["• Insecure SSL implementation<br/>• SSL pinning detection<br/>• Certificate transparency<br/>• WebView SSL errors"]
    
    WebView --> WebViewExamples["• JavaScript interface exposure<br/>• File URL access<br/>• Remote debugging enabled<br/>• Loading from external storage"]
    
    AntiTamper --> TamperExamples["• Root detection<br/>• DexGuard checks<br/>• Package signature checks<br/>• Frida detection"]
    
    Misc --> MiscExamples["• IP disclosure<br/>• Hardcoded credentials<br/>• Clipboard usage<br/>• Tapjacking protection"]
```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:1-771]()

### Cryptography Rules

#### Weak Encryption Detection

```yaml
- id: android_aes_ecb
  message: >-
    The App uses ECB mode in Cryptographic encryption algorithm. ECB mode is
    known to be weak as it results in the same ciphertext for identical blocks
    of plaintext.
  type: Regex
  pattern: Cipher\.getInstance\(\s*"\s*AES\/ECB
  severity: high
  metadata:
    cvss: 5.9
    cwe: cwe-327
    owasp-mobile: m5
    masvs: crypto-2
```

**Detection Logic:** Matches `Cipher.getInstance()` calls with AES/ECB mode specification.

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:549-563]()

#### Weak Hashing Detection

| Rule ID | Detects | Pattern Example | CVSS |
|---------|---------|-----------------|------|
| `android_md5` | MD5 usage | `.getInstance(...MD5` | 7.4 |
| `android_sha1` | SHA-1 usage | `.getInstance(...SHA-1` | 5.9 |
| `android_weak_hash` | MD4 usage | `.getInstance(...MD4` | 7.4 |
| `android_weak_iv` | Hardcoded weak IVs | `0x00,0x00,0x00,0x00...` | 9.8 |

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:636-733]()

### Data Storage Rules

#### World-Accessible Files

```yaml
- id: android_world_writable
  message: The file or SharedPreference is World Writable. Any App can write to the file
  type: RegexOr
  pattern:
    - MODE_WORLD_WRITABLE
    - \.getSharedPreferences\(.{0,50}?2\)
    - 'openFileOutput\(\s*".{1,48}"\s*,\s*2\s*\)'
  severity: high
  metadata:
    cvss: 6
    cwe: cwe-276
    owasp-mobile: m2
    masvs: storage-2
```

**Detection Logic:** Detects three methods of creating world-writable files:
1. `MODE_WORLD_WRITABLE` constant usage
2. `getSharedPreferences()` with mode value `2`
3. `openFileOutput()` with mode value `2`

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:594-608]()

### Network Security Rules

#### SSL Pinning Detection (Positive)

```yaml
- id: android_ssl_pinning
  message: >-
    This App uses SSL certificate pinning to detect or 
    prevent MITM attacks in secure communication channel.
  type: RegexAndOr
  pattern:
    - org\.thoughtcrime\.ssl\.pinning|\.getTrustManagers\(|TrustManagerFactory\.|CertificatePinner\.Builder\(|Retrofit\.Builder\(|Picasso\.Builder\(|\.setHostnameVerifier\(
    - - PinningHelper\.getPinnedHttpsURLConnection|PinningHelper\.getPinnedHttpClient|PinningSSLSocketFactory\(
      - \.setCertificateEntry\(|trustedChain|\.init\(
      - \.add\(
      - \.baseUrl\(
      - \.downloader\(
      - PinningHostnameVerifier\(|\.verify\(|DynamicPinningHostnameVerifier\(
  severity: good
```

**Detection Logic:** First checks for SSL/TLS framework usage, then verifies pinning implementation through various library-specific patterns (OkHttp, Retrofit, Picasso, etc.).

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:332-352]()

### WebView Security Rules

#### JavaScript Bridge Vulnerability

```yaml
- id: android_webview
  message: >-
    Insecure WebView Implementation. Execution of user controlled code in
    WebView is a critical Security Hole.
  type: RegexAnd
  pattern:
    - setJavaScriptEnabled\(true\)
    - addJavascriptInterface\(
  severity: warning
  metadata:
    cvss: 8.8
    cwe: cwe-749
    owasp-mobile: m1
    masvs: platform-7
```

**Detection Logic:** Identifies WebViews with both JavaScript enabled AND a JavaScript interface exposed, creating RCE risk.

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:148-163]()

### Anti-Tampering Detection (Positive Findings)

MobSF identifies anti-tampering mechanisms as "good" findings, indicating the app has security protections.

#### DexGuard Detection Suite

| Rule ID | Detects | Pattern |
|---------|---------|---------|
| `android_debuggable` | Debug detection | `DebugDetector.isDebuggable` |
| `android_debugger_detect` | Debugger detection | `DebugDetector.isDebuggerConnected` |
| `android_emulator_detect` | Emulator detection | `EmulatorDetector.isRunningInEmulator` |
| `android_dexguard_root_detection` | Root detection | `RootDetector.isDeviceRooted` |
| `android_tamper_detect` | APK tampering | `TamperDetector.checkApk` |
| `android_certificate_tamper` | Certificate tampering | `CertificateChecker.checkCertificate` |

All use `type: RegexAnd` with two patterns:
1. `import dexguard\.util`
2. Specific DexGuard API call

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:388-488]()

---

## iOS Security Rules

MobSF maintains separate rule sets for Objective-C and Swift due to syntax and API differences between the languages.

### iOS Rule Organization

```mermaid
graph TB
    subgraph "Objective-C Rules"
        ObjCFile["objective_c_rules.yaml<br/>36 rules"]
        ObjCFile --> ObjCCrypto["Cryptography<br/>MD5, SHA1, AES-ECB"]
        ObjCFile --> ObjCStorage["Data Storage<br/>SQLite, Realm, File Protection"]
        ObjCFile --> ObjCNetwork["Network Security<br/>SSL/TLS, Certificate validation"]
        ObjCFile --> ObjCAuth["Authentication<br/>Biometric, Local Auth"]
        ObjCFile --> ObjCJailbreak["Anti-Jailbreak<br/>Path checks, Frida detection"]
    end
    
    subgraph "Swift Rules"
        SwiftFile["swift_rules.yaml<br/>43 rules"]
        SwiftFile --> SwiftCrypto["Cryptography<br/>MD2/4/5/6, SHA1, Random"]
        SwiftFile --> SwiftStorage["Data Storage<br/>Realm, CoreData, Keychain"]
        SwiftFile --> SwiftNetwork["Network Security<br/>TLS version, Certificate pinning"]
        SwiftFile --> SwiftAuth["Authentication<br/>Biometric ACL, Keychain ACL"]
        SwiftFile --> SwiftWebView["WebView Security<br/>JavaScript, UIWebView deprecation"]
    end
    
    subgraph "API Detection"
        APIFile["ios_apis.yaml<br/>13 rules"]
        APIFile --> APICategories["Info-level detection<br/>URLSession, Keychain<br/>WebView, Encryption APIs"]
    end
```

Sources: [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:1-396](), [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1-566](), [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml:1-85]()

### Objective-C Rules

#### Banned API Detection

```yaml
- id: ios_banned_api
  message: >-
    The App may contain banned API(s). These API(s) are insecure and must not be
    used.
  input_case: exact
  pattern: '( strcpy\(| memcpy\(| strcat\(| strncat\(| strncpy\(| sprintf\(| sprintf\(| gets\()'
  severity: high
  type: Regex
  metadata:
    cvss: 2.2
    cwe: cwe-676
    masvs: code-8
    owasp-mobile: m7
```

**Detection Logic:** Identifies buffer overflow-prone C functions that should not be used in modern iOS applications.

Sources: [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:112-125]()

#### Jailbreak Detection (Comprehensive)

```yaml
- id: ios_jailbreak_detect
  message: This App may have Jailbreak detection capabilities.
  input_case: exact
  pattern:
    - /Applications/Cydia\.app
    - /Library/MobileSubstrate/MobileSubstrate\.dylib
    - /usr/sbin/sshd
    - /etc/apt
    - cydia://
    # ... 40+ more jailbreak indicators
  severity: good
  type: RegexOr
```

**Detection Logic:** Checks for references to 40+ jailbreak-related paths, URLs, and files including Cydia, Electra, unc0ver, Checkra1n artifacts.

Sources: [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:53-111]()

### Swift Rules

#### Biometric Authentication Security

Swift rules include sophisticated biometric authentication security checks:

```yaml
- id: ios_biometric_acl
  message: Weak biometric ACL flag is associated with a key stored in Keychain. With `.biometryAny/.userPresence/.touchIDAny` flag, an attacker with the ability to add a biometry to the device can authenticate as the user. Use `.biometryCurrentSet/.touchIDCurrentSet` instead.
  input_case: exact
  pattern:
    - \.biometryAny|\.userPresence|\.touchIDAny
    - SecAccessControlCreateWithFlags\(
  severity: high
  type: RegexAnd
  metadata:
    cvss: 2
    cwe: cwe-305
    masvs: auth-8
    owasp-mobile: m1
```

**Detection Logic:** Identifies weak ACL flags in keychain items that allow new biometrics to authenticate, creating a security bypass opportunity.

Sources: [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:286-299]()

#### TLS Version Detection

```yaml
- id: ios_tls3_not_used
  message: TLS 1.3 should be used. Detected old version
  input_case: exact
  pattern:
    - \.TLSMinimumSupportedProtocolVersion
    - - tls_protocol_version_t\.TLSv10
      - tls_protocol_version_t\.TLSv11
  severity: high
  type: RegexAndOr
  metadata:
    cvss: 7.5
    cwe: cwe-757
    masvs: network-2
    owasp-mobile: m3
```

**Detection Logic:** Uses `RegexAndOr` to detect TLS configuration that explicitly sets minimum version to TLS 1.0 or 1.1.

Sources: [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:509-523]()

### iOS API Detection Rules

The `ios_apis.yaml` file contains informational rules (severity: `info`) for detecting common iOS API usage patterns without implying vulnerabilities:

| Rule ID | Detects | Pattern |
|---------|---------|---------|
| `api_network_calls` | Network APIs | `URLSession\|CFStream\|NSStream` |
| `api_keychain_access` | Keychain usage | `Keychain\|SecItemAdd\|SecItemUpdate` |
| `api_webview` | WebView components | `UIWebView\|WKWebView` |
| `api_encryption` | Encryption APIs | `CommonCrypto\|CryptoKit` |
| `api_local_auth` | Biometric auth | `LAContext` |
| `api_userdefaults` | UserDefaults | `UserDefaults` |

Sources: [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml:1-85]()

---

## NIAP Compliance Rules

The National Information Assurance Partnership (NIAP) ruleset (`android_niap.yaml`) validates compliance with security functional requirements from the Protection Profile for Application Software.

### NIAP Rule Structure

NIAP rules differ from standard security rules in structure:

```yaml
- id: FCS_RBG_EXT.1.1
  type: code
  choice_type: or
  message: Random Bit Generation Services
  selection: 'The application {} for its cryptographic operations.'
  choice:
    - - java\.security\.SecureRandomSpi
      - implement DRBG functionality
    - - java\.security\.SecureRandom
      - invoke platform-provided DRBG functionality
    - - java\.util\.Random
      - use no DRBG functionality
  class: Security Functional Requirements
```

**Key Differences:**
- `choice_type`: Specifies logical operator (or, and, all)
- `selection`: Template string with `{}` placeholder
- `choice`: Array of [pattern, description] pairs
- `class`: NIAP requirement category

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml:1-13]()

### NIAP Rule Categories

```mermaid
graph TB
    NIAP["android_niap.yaml<br/>NIAP Protection Profile Compliance"]
    
    NIAP --> SFR["Security Functional<br/>Requirements<br/>14 rules"]
    NIAP --> SelectionBased["Selection-Based<br/>Requirements<br/>10 rules"]
    NIAP --> Optional["Optional<br/>Requirements<br/>1 rule"]
    
    SFR --> SFRRules["• FCS_RBG_EXT.1.1 - DRBG<br/>• FCS_STO_EXT.1.1 - Credential Storage<br/>• FCS_CKM_EXT.1.1 - Key Generation<br/>• FDP_DEC_EXT.1.1/.2 - Resource Access<br/>• FDP_NET_EXT.1.1 - Network Comms<br/>• FDP_DAR_EXT.1.1 - Encryption<br/>• FMT_MEC_EXT.1.1 - Configuration<br/>• FTP_DIT_EXT.1.1 - Data in Transit"]
    
    SelectionBased --> SelectRules["• FCS_CKM.1.1(1) - Asymmetric Keys<br/>• FCS_CKM.1.1(3) - Password PBKDF<br/>• FCS_COP.1.1(1-4) - Crypto Ops<br/>• FCS_HTTPS_EXT.1.1-3 - HTTPS<br/>• FIA_X509_EXT.1.1-2.2 - X.509<br/>• FPT_TUD_EXT.2.1 - Updates"]
    
    Optional --> OptRules["• FCS_CKM.1.1(2) - Symmetric Keys"]
```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml:1-357]()

### Key NIAP Rules

#### Cryptographic Key Generation (RSA)

```yaml
- id: FCS_CKM.1.1(1)
  type: code
  choice_type: and
  message: Cryptographic Asymmetric Key Generation
  selection: 'The application generate asymmetric cryptographic keys {}.'
  choice:
    - - - 'java\.security\.KeyPairGenerator|\.getInstance\(.{0,48}(?:RSA|rsa)'
        - 512|768|1024
      - >-
        not in accordance with FCS_CKM.1.1(1) using key generation algorithm RSA
        schemes and cryptographic key sizes of 1024-bit or lower
    - - - 'java\.security\.KeyPairGenerator|\.getInstance\(.{0,48}(?:RSA|rsa)'
        - 2048|3072|4096
      - >-
        in accordance with a specified cryptographic key generation algorithm
        RSA schemes using cryptographic key sizes of 2048-bit or greater
```

**Detection Logic:** 
- `choice_type: and` requires all nested patterns to match
- First choice detects weak RSA key sizes (≤1024 bits) as non-compliant
- Second choice detects strong RSA key sizes (≥2048 bits) as compliant

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml:134-150]()

#### X.509 Certificate Validation

```yaml
- id: FIA_X509_EXT.1.1
  type: code
  choice_type: all
  message: X.509 Certificate Validation
  selection: >-
    The application invoked platform-provided functionality to validate
    certificates in accordance with the following rules: {}.
  choice:
    - - X509HostnameVerifier
      - RFC 5280 certificate validation and certificate path validation
    - - checkClientTrusted
      - The certificate path must terminate with a trusted CA certificate
    - - \.getBasicConstraints\(\).{0,48}0|\.getBasicConstraints\(\) >.{0,48} -1
      - >-
        The application validate a certificate path by ensuring the presence of
        the basicConstraints extension and that the CA flag is set to TRUE for
        all CA certificates
    - - \.isRevoked\(|\(PKIXRevocationChecker
      - >-
        The application validate the revocation status of the certificate using
        the Online Certificate Status Protocol (OCSP) as specified in RFC 2560
        or a Certificate Revocation List (CRL) as specified in RFC 5759 or an
        OCSP TLS Status Request Extension (i.e., OCSP stapling) as specified in
        RFC 6066
```

**Detection Logic:** `choice_type: all` checks if the app implements ALL required validation mechanisms:
1. Hostname verification
2. Trusted CA validation
3. Basic constraints validation
4. Revocation checking (OCSP/CRL)

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml:265-289]()

---

## Security Finding Categorization

### Severity Levels

MobSF categorizes findings into four severity levels:

| Severity | CVSS Range | Color Code | Typical Issues |
|----------|------------|------------|----------------|
| `high` | 7.0-10.0 | Red | Weak crypto, world-readable files, SSL bypass, RCE vulnerabilities |
| `warning` | 4.0-6.9 | Orange | Logging, insecure random, hardcoded secrets, deprecated APIs |
| `info` | 0.0-3.9 | Blue | API usage detection, configuration notices |
| `good` | 0.0 | Green | Security controls present (SSL pinning, root detection, anti-debugging) |

### Metadata Schema

Each rule includes comprehensive metadata for compliance mapping:

```mermaid
graph LR
    RuleMetadata["Rule Metadata"]
    
    RuleMetadata --> CVSS["cvss<br/>CVSS v3.1 Score<br/>0.0-10.0"]
    RuleMetadata --> CWE["cwe<br/>Common Weakness<br/>Enumeration ID"]
    RuleMetadata --> MASVS["masvs<br/>Mobile App Security<br/>Verification Standard"]
    RuleMetadata --> OWASP["owasp-mobile<br/>OWASP Mobile Top 10<br/>m1-m10"]
    RuleMetadata --> Ref["ref<br/>Reference URL<br/>OWASP MSTG links"]
    
    CVSS --> SeverityCalc["Severity<br/>Calculation"]
    CWE --> ComplianceMap["Compliance<br/>Mapping"]
    MASVS --> ComplianceMap
    OWASP --> ComplianceMap
    Ref --> Documentation["Additional<br/>Documentation"]
```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:7-11](), [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:37-42]()

### MASVS Categories

Rules are mapped to MASVS (Mobile Application Security Verification Standard) controls:

| MASVS Category | Example Controls | Sample Rules |
|----------------|------------------|--------------|
| `storage-*` | Data storage security | `storage-2` (external storage), `storage-3` (logs), `storage-14` (encryption) |
| `crypto-*` | Cryptographic controls | `crypto-2` (weak cipher), `crypto-3` (weak IV), `crypto-4` (weak hash) |
| `network-*` | Network communication | `network-3` (SSL validation), `network-4` (cert pinning) |
| `platform-*` | Platform interaction | `platform-5` (WebView), `platform-7` (JavaScript interface) |
| `resilience-*` | Anti-reverse engineering | `resilience-1` (root detection), `resilience-2` (debugging) |
| `code-*` | Code quality | `code-2` (IP disclosure), `code-8` (banned APIs) |
| `auth-*` | Authentication | `auth-8` (biometric authentication) |

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:1-771](), [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1-566]()

### OWASP Mobile Top 10 Mapping

| OWASP Mobile | Description | Example Android Rules |
|--------------|-------------|----------------------|
| `m1` | Improper Platform Usage | `android_webview`, `android_hiddenui` |
| `m2` | Insecure Data Storage | `android_world_writable`, `android_read_write_external` |
| `m3` | Insecure Communication | `android_insecure_ssl`, `android_webview_ignore_ssl` |
| `m5` | Insufficient Cryptography | `android_aes_ecb`, `android_weak_ciphers`, `android_md5` |
| `m7` | Client Code Quality | `android_sql_raw_query`, `android_jackson_deserialize` |
| `m9` | Reverse Engineering | `android_hardcoded` |
| `m10` | Extraneous Functionality | N/A (deprecated in newer OWASP Mobile lists) |

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:20-24](), [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:40-41]()

---

## Rule Execution Flow

### Analysis Pipeline

```mermaid
graph TB
    Start["Static Analysis Start"]
    
    Start --> LoadRules["Load YAML Rules<br/>Platform-specific rule files"]
    LoadRules --> ParseRules["Parse Rule Definitions<br/>Extract patterns and metadata"]
    
    ParseRules --> DecompCode["Access Decompiled Code<br/>Java/Objective-C/Swift files"]
    
    DecompCode --> FileLoop{"For Each<br/>Source File"}
    
    FileLoop --> RuleLoop{"For Each<br/>Rule"}
    
    RuleLoop --> CheckType{"Rule Type?"}
    
    CheckType -->|Regex| SimpleMatch["Apply Single Pattern<br/>re.search()"]
    CheckType -->|RegexAnd| AndMatch["Apply All Patterns<br/>All must match"]
    CheckType -->|RegexOr| OrMatch["Apply Any Pattern<br/>One must match"]
    CheckType -->|RegexAndOr| AndOrMatch["Apply First AND<br/>Then nested OR"]
    CheckType -->|RegexAndNot| AndNotMatch["Apply First AND<br/>Second must NOT match"]
    
    SimpleMatch --> MatchCheck{"Match<br/>Found?"}
    AndMatch --> MatchCheck
    OrMatch --> MatchCheck
    AndOrMatch --> MatchCheck
    AndNotMatch --> MatchCheck
    
    MatchCheck -->|Yes| CreateFinding["Create Finding<br/>Store metadata"]
    MatchCheck -->|No| RuleLoop
    
    CreateFinding --> RuleLoop
    
    RuleLoop -->|More Rules| CheckType
    RuleLoop -->|Done| FileLoop
    
    FileLoop -->|More Files| RuleLoop
    FileLoop -->|Done| Aggregate["Aggregate Findings<br/>Group by severity"]
    
    Aggregate --> Categorize["Categorize by<br/>MASVS/OWASP/CWE"]
    Categorize --> Report["Generate Security Report"]
```

### Input Case Handling

Rules specify case sensitivity via the `input_case` field:

- **`exact`**: Case-sensitive matching (most common for API calls)
  ```yaml
  input_case: exact
  pattern: java\.security\.SecureRandom
  ```

- **`lower`**: Convert source to lowercase before matching (used for hardcoded secrets)
  ```yaml
  input_case: lower
  pattern: (password\s*=\s*[\'|\"].{1,100}[\'|\"]\s{0,5})
  ```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:6](), [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:760]()

---

## Rule File Locations

### Directory Structure

```
mobsf/StaticAnalyzer/views/
├── android/
│   └── rules/
│       ├── android_rules.yaml          # 71 general security rules
│       └── android_niap.yaml           # 25 NIAP compliance rules
└── ios/
    └── rules/
        ├── objective_c_rules.yaml      # 36 Objective-C rules
        ├── swift_rules.yaml            # 43 Swift rules
        └── ios_apis.yaml               # 13 API detection rules
```

**Total Rule Count:** 188 security rules across all platforms

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:1](), [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml:1](), [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:1](), [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1](), [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml:1]()

---

## Summary

MobSF's SAST rule engine provides:

1. **Platform Coverage**: Dedicated rule sets for Android (Java), iOS (Objective-C), and iOS (Swift)
2. **Flexible Matching**: Five pattern matching types (Regex, RegexAnd, RegexOr, RegexAndOr, RegexAndNot)
3. **Compliance Mapping**: Automatic mapping to CVSS, CWE, MASVS, and OWASP Mobile Top 10
4. **NIAP Support**: Specialized rules for NIAP Protection Profile validation
5. **Extensibility**: YAML-based rules allow easy customization and extension
6. **Comprehensive Coverage**: 188 built-in rules covering cryptography, data storage, network security, and anti-tampering

The rule engine operates on decompiled source code, identifying security vulnerabilities through regex pattern matching and producing categorized findings with severity ratings and compliance metadata.

---


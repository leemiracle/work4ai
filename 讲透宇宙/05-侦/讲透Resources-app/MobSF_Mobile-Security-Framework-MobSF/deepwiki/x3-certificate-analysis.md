<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · extra page Certificate Analysis · fetched 2026-11-16 -->

# Certificate Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)

</details>



## Purpose and Scope

Certificate Analysis examines the code signing certificates and signature schemes used to sign Android applications (APK, AAR files). This module validates certificate integrity, identifies signature scheme versions (v1-v4), detects security weaknesses such as debug certificates or weak hash algorithms, and locates hardcoded certificates or keystores within the application package.

For general Android static analysis, see [Android Static Analysis](#2.1). For manifest-level security checks, see [Manifest and Network Security Analysis](#2.1.2).

## Architecture Overview

The certificate analysis system consists of three primary extraction methods that work in a fallback chain, supplemented by security validation logic and hardcoded credential detection.

```mermaid
graph TD
    EntryPoint["cert_info()"]
    CheckAndroguard{"Androguard<br/>available?"}
    
    EntryPoint --> CheckAndroguard
    
    CheckAndroguard -->|Yes| AndroguardPath["get_cert_data()"]
    CheckAndroguard -->|No| ApksigtoolPath["apksigtool_cert()"]
    
    AndroguardPath --> ApksignerValidation["get_signature_versions()<br/>apksigner.jar"]
    ApksigtoolPath --> ApksignerValidation
    
    ApksignerValidation --> FallbackCheck{"apksigner<br/>succeeded?"}
    
    FallbackCheck -->|No| AlternativeParsing["Use apksigtool or<br/>Androguard results"]
    FallbackCheck -->|Yes| Combine["Combine Results"]
    
    AlternativeParsing --> Combine
    
    Combine --> CertParsing["get_cert_details()<br/>X.509 parsing"]
    Combine --> KeyParsing["get_pub_key_details()<br/>Public key extraction"]
    
    CertParsing --> SecurityChecks["Security Findings<br/>Generation"]
    KeyParsing --> SecurityChecks
    
    SecurityChecks --> DebugCheck["Debug Certificate"]
    SecurityChecks --> WeakHashCheck["MD5/SHA1 Detection"]
    SecurityChecks --> JanusCheck["Janus Vulnerability"]
    
    DebugCheck --> Results["Certificate Analysis<br/>Results"]
    WeakHashCheck --> Results
    JanusCheck --> Results
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:300-419]()

## Signature Scheme Detection

MobSF identifies which APK signature schemes are used, as Android has evolved through multiple signature scheme versions. Each version has different security properties and version requirements.

### Signature Version Detection Process

```mermaid
graph TB
    Start["APK Path + Tools Dir"]
    
    CheckSigned{"Is APK<br/>signed?"}
    Start --> CheckSigned
    
    CheckSigned -->|No| ReturnFalse["Return v1=False,<br/>v2=False,<br/>v3=False,<br/>v4=False"]
    CheckSigned -->|Yes| RunApksigner["Execute apksigner.jar<br/>--verify --verbose"]
    
    RunApksigner --> ParseOutput["Parse stdout"]
    
    ParseOutput --> CheckV1["Regex: 'v1 scheme<br/>(JAR signing): true'"]
    ParseOutput --> CheckV2["Regex: 'APK Signature<br/>Scheme v2: true'"]
    ParseOutput --> CheckV3["Regex: 'APK Signature<br/>Scheme v3: true'"]
    ParseOutput --> CheckV4["Regex: 'APK Signature<br/>Scheme v4: true'"]
    
    CheckV1 --> SetV1["v1 = True"]
    CheckV2 --> SetV2["v2 = True"]
    CheckV3 --> SetV3["v3 = True"]
    CheckV4 --> SetV4["v4 = True"]
    
    SetV1 --> Return["Return<br/>(v1, v2, v3, v4)"]
    SetV2 --> Return
    SetV3 --> Return
    SetV4 --> Return
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:136-163]()

### Signature Version Characteristics

| Scheme | Android Level | Description | Security Features |
|--------|---------------|-------------|-------------------|
| v1 | All versions | JAR signing (META-INF/ files) | Signature per file, vulnerable to Janus |
| v2 | API 24+ (7.0) | APK Signature Scheme v2 | Whole-file signature, faster verification |
| v3 | API 28+ (9.0) | APK Signature Scheme v3 | Key rotation support, backward compatible |
| v4 | API 30+ (11.0) | APK Signature Scheme v4 | Incremental delivery support |

The `get_signature_versions()` function uses `apksigner.jar` from the Android SDK Build Tools to verify signature schemes. If this fails, MobSF falls back to results from either `apksigtool` library or Androguard's signature detection methods.

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:136-163](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:219-227](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:261-273]()

## Certificate Information Extraction

### Primary Extraction: apksigtool Method

The `apksigtool_cert()` function provides the most comprehensive certificate extraction using the `apksigtool` and `apksigcopier` Python libraries:

```mermaid
graph TD
    Start["apksigtool_cert(checksum,<br/>apk_path, tools_dir)"]
    
    ExtractMeta["extract_meta(apk_path)<br/>Check v1 signatures"]
    Start --> ExtractMeta
    
    ExtractMeta --> CheckV1{"META-INF<br/>signature files<br/>exist?"}
    CheckV1 -->|Yes| SetV1True["av1 = True"]
    CheckV1 -->|No| SetV1False["av1 = False"]
    
    SetV1True --> ExtractV2["extract_v2_sig(apk_path)"]
    SetV1False --> ExtractV2
    
    ExtractV2 --> ParseBlock["parse_apk_signing_block()"]
    
    ParseBlock --> IterateBlocks["Iterate block.pairs"]
    
    IterateBlocks --> CheckScheme{"Is<br/>APKSignatureSchemeBlock?"}
    
    CheckScheme -->|Yes| ExtractCerts["Extract certificates<br/>from signer.signed_data"]
    CheckScheme -->|No| IterateBlocks
    
    ExtractCerts --> ParseCerts["get_cert_details()<br/>for each certificate"]
    ExtractCerts --> ParseKeys["get_pub_key_details()<br/>for public keys"]
    
    ParseCerts --> CheckVersion["Check b.is_v2()<br/>and b.is_v3()"]
    ParseKeys --> CheckVersion
    
    CheckVersion --> ExtractMinSDK["Extract min_sdk<br/>from v3 signer"]
    
    ExtractMinSDK --> BuildResult["Build result dict:<br/>cert_data, signed,<br/>v1, v2, v3, v4,<br/>min_sdk"]
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:166-248]()

### Fallback Extraction: Androguard Method

The `get_cert_data()` function uses Androguard when `apksigtool` is unavailable or as a fallback:

```mermaid
graph LR
    A["APK object (a)"]
    B["a.is_signed()"]
    C["Signature Versions<br/>get_signature_versions()"]
    D["Certificate DER Data<br/>get_certificates_der_v3()<br/>get_certificates_der_v2()<br/>get_certificate_der()"]
    E["Public Key DER Data<br/>get_public_keys_der_v3()<br/>get_public_keys_der_v2()"]
    F["Parse Certificates<br/>get_cert_details()"]
    G["Parse Public Keys<br/>get_pub_key_details()"]
    H["Return Result<br/>Dictionary"]
    
    A --> B
    B --> C
    B --> D
    B --> E
    D --> F
    E --> G
    F --> H
    G --> H
    C --> H
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:251-297]()

### X.509 Certificate Details Parsing

The `get_cert_details()` function extracts comprehensive certificate information:

```python
def get_cert_details(data):
    """Get certificate details."""
    certlist = []
    x509_cert = asn1crypto.x509.Certificate.load(data)
    subject = util.get_certificate_name_string(x509_cert.subject, short=True)
    certlist.append(f'X.509 Subject: {subject}')
    certlist.append(f'Signature Algorithm: {x509_cert.signature_algo}')
    valid_from = x509_cert['tbs_certificate']['validity']['not_before'].native
    certlist.append(f'Valid From: {valid_from}')
    valid_to = x509_cert['tbs_certificate']['validity']['not_after'].native
    certlist.append(f'Valid To: {valid_to}')
    issuer = util.get_certificate_name_string(x509_cert.issuer, short=True)
    certlist.append(f'Issuer: {issuer}')
    certlist.append(f'Serial Number: {hex(x509_cert.serial_number)}')
    certlist.append(f'Hash Algorithm: {x509_cert.hash_algo}')
    for k, v in HASH_FUNCS.items():
        certlist.append(f'{k}: {v(data).hexdigest()}')
    return certlist
```

**Certificate Fields Extracted:**

| Field | Description | Usage |
|-------|-------------|-------|
| X.509 Subject | Distinguished Name (DN) of certificate holder | Identity verification |
| Signature Algorithm | Algorithm used to sign the certificate | Security assessment |
| Valid From / Valid To | Certificate validity period | Expiration detection |
| Issuer | DN of certificate issuer | Trust chain validation |
| Serial Number | Unique identifier for certificate | Certificate tracking |
| Hash Algorithm | Hash algorithm used in signature | Weakness detection (MD5, SHA1) |
| Hash Values | MD5, SHA1, SHA256, SHA512 fingerprints | Certificate identification |

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:81-98](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:37-42]()

## Public Key Analysis

The `get_pub_key_details()` function extracts public key information and generates a fingerprint for key identification:

```mermaid
graph TD
    Start["get_pub_key_details(data)"]
    
    LoadKey["serialization.load_der_public_key()"]
    Start --> LoadKey
    
    CheckType{"Key Type?"}
    LoadKey --> CheckType
    
    CheckType -->|RSAPublicKey| RSAPath["Extract RSA parameters:<br/>modulus (n)<br/>public_exponent (e)"]
    CheckType -->|DSAPublicKey| DSAPath["Extract DSA parameters:<br/>p, q, g, y"]
    CheckType -->|EllipticCurvePublicKey| ECPath["Extract EC parameters:<br/>curve name<br/>public point data"]
    
    RSAPath --> HashRSA["to_hash = 'n:e'"]
    DSAPath --> HashDSA["to_hash = 'p:q:g:y'"]
    ECPath --> HashEC["to_hash = curve + data"]
    
    HashRSA --> GenFingerprint["gen_sha256_hash(to_hash)"]
    HashDSA --> GenFingerprint
    HashEC --> GenFingerprint
    
    GenFingerprint --> BuildResult["Build result:<br/>Algorithm<br/>Bit Size<br/>Fingerprint"]
```

**Public Key Algorithms Supported:**

| Algorithm | Parameters Extracted | Fingerprint Composition |
|-----------|---------------------|-------------------------|
| RSA | modulus (n), public exponent (e) | SHA256(n:e) |
| DSA | p, q, g (domain params), y (public key) | SHA256(p:q:g:y) |
| Elliptic Curve | curve name, public key data | SHA256(curve_name + key_data) |

The fingerprint provides a unique identifier for the public key, useful for detecting key reuse across different applications or certificates.

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:101-133]()

## Security Findings Generation

The `cert_info()` function generates security findings based on certificate analysis. Findings are categorized by severity: `HIGH`, `WARNING`, and `INFO`.

### Finding Categories

```mermaid
graph TB
    CertData["Certificate Data<br/>+ Manifest Data"]
    
    SignCheck["Signed Check"]
    CertData --> SignCheck
    
    SignCheck -->|Not Signed| HighFinding1["HIGH: Missing Code<br/>Signing Certificate"]
    SignCheck -->|Signed| InfoFinding["INFO: Application<br/>is Signed"]
    
    InfoFinding --> V1Check["v1 Signature Check"]
    
    V1Check -->|v1 Present| JanusCheck{"API Level?"}
    
    JanusCheck -->|"< 27 AND<br/>only v1"| HighJanus["HIGH: Janus<br/>Vulnerability"]
    JanusCheck -->|"< 27 AND<br/>v2/v3 present"| WarnJanus["WARNING: Janus<br/>Vulnerability"]
    JanusCheck -->|">= 27"| SafeJanus["INFO"]
    
    InfoFinding --> DebugCheck["Check cert_data<br/>for 'CN=Android Debug'"]
    
    DebugCheck -->|Found| HighDebug["HIGH: Debug<br/>Certificate"]
    
    InfoFinding --> HashCheck["Check Hash Algorithm"]
    
    HashCheck -->|SHA1| SHA1Finding{"SHA256<br/>in manifest?"}
    HashCheck -->|MD5| HighMD5["HIGH: MD5<br/>Hash Algorithm"]
    
    SHA1Finding -->|Yes| WarnSHA1["WARNING: SHA1<br/>might be vulnerable"]
    SHA1Finding -->|No| HighSHA1["HIGH: SHA1<br/>vulnerable to collision"]
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:336-409]()

### Security Finding Details

#### 1. Missing Code Signing Certificate

**Severity:** HIGH

Triggered when `cert_data['signed']` is `False`. Applications must be signed to be installed on Android devices.

```python
if not cert_data['signed']:
    summary[HIGH] += 1
    findings.append((
        HIGH,
        'Code signing certificate not found',
        'Missing Code Signing certificate'))
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:343-348]()

#### 2. Janus Vulnerability (CVE-2017-13156)

**Severity:** HIGH or WARNING (context-dependent)

The Janus vulnerability affects Android 5.0-8.0 devices when APKs are signed with only v1 signature scheme. Attackers can prepend DEX code to the APK without invalidating the v1 signature.

**Detection Logic:**

```python
if cert_data['v1'] and api_level:
    status = HIGH
    summary[HIGH] += 1
    if ((cert_data['v2'] or cert_data['v3'])
            and api_level < ANDROID_8_1_LEVEL):
        status = WARNING
        summary[HIGH] -= 1
        summary[WARNING] += 1
    findings.append((
        status,
        'Application is signed with v1 signature scheme, '
        'making it vulnerable to Janus vulnerability on '
        'Android 5.0-8.0, if signed only with v1 signature'
        ' scheme. Applications running on Android 5.0-7.0'
        ' signed with v1, and v2/v3 '
        'scheme is also vulnerable.',
        'Application vulnerable to Janus Vulnerability'))
```

| Condition | Severity | Reason |
|-----------|----------|--------|
| v1 only, API < 27 | HIGH | Fully vulnerable to Janus |
| v1 + v2/v3, API < 27 | WARNING | Partially vulnerable on Android 5.0-7.0 |
| v1, API >= 27 | Not reported | Android 8.1+ not vulnerable |

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:358-374](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:33]()

#### 3. Debug Certificate

**Severity:** HIGH

Production applications should never be signed with the Android debug certificate (`CN=Android Debug`).

```python
if re.findall(r'CN=Android Debug', cert_data['cert_data']):
    summary[HIGH] += 1
    findings.append((
        HIGH,
        'Application signed with a debug certificate. '
        'Production application must not be shipped '
        'with a debug certificate.',
        'Application signed with debug certificate'))
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:375-382]()

#### 4. Weak Hash Algorithms

**SHA1 Detection:**

```python
if re.findall(r'Hash Algorithm: sha1', cert_data['cert_data']):
    status = HIGH
    summary[HIGH] += 1
    desc = (
        'Application is signed with SHA1withRSA. '
        'SHA1 hash algorithm is known to have '
        'collision issues.')
    title = 'Certificate algorithm vulnerable to hash collision'
    if sha256_digest:
        status = WARNING
        summary[HIGH] -= 1
        summary[WARNING] += 1
        desc += (
            ' The manifest file indicates SHA256withRSA'
            ' is in use.')
        title = ('Certificate algorithm might be '
                 'vulnerable to hash collision')
    findings.append((status, desc, title))
```

**MD5 Detection:**

```python
if re.findall(r'Hash Algorithm: md5', cert_data['cert_data']):
    status = HIGH
    summary[HIGH] += 1
    desc = (
        'Application is signed with MD5. '
        'MD5 hash algorithm is known to have '
        'collision issues.')
    title = 'Certificate algorithm vulnerable to hash collision'
    findings.append((status, desc, title))
```

The `sha256_digest` boolean is determined by checking if the `MANIFEST.MF` file contains `SHA-256-Digest` entries, which indicates that JAR entries are hashed with SHA-256 even if the certificate itself uses SHA1.

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:334](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:383-409]()

## Hardcoded Certificates and Keystores

The `get_hardcoded_cert_keystore()` function scans the application's file list for hardcoded certificates and keystore files, which may indicate security issues such as embedded private keys or test certificates.

```mermaid
graph TD
    Start["get_hardcoded_cert_keystore(app_dic)"]
    
    GetFiles["Get file list from<br/>app_dic['files'] or<br/>app_dic['apk_files']"]
    Start --> GetFiles
    
    InitArrays["Initialize:<br/>certz = []<br/>key_store = []"]
    GetFiles --> InitArrays
    
    IterateFiles["For each file_name<br/>in files"]
    InitArrays --> IterateFiles
    
    CheckExt{"Check file<br/>extension"}
    IterateFiles --> CheckExt
    
    CheckExt -->|".cer, .pem, .cert,<br/>.crt, .pub, .key,<br/>.pfx, .p12, .der"| AddCert["Add to certz[]"]
    CheckExt -->|".jks, .bks"| AddKeystore["Add to key_store[]"]
    CheckExt -->|Other| IterateFiles
    
    AddCert --> IterateFiles
    AddKeystore --> IterateFiles
    
    IterateFiles --> BuildFindings["Build findings list"]
    
    BuildFindings --> CheckCertz{"certz<br/>not empty?"}
    BuildFindings --> CheckKeystore{"key_store<br/>not empty?"}
    
    CheckCertz -->|Yes| CertFinding["Add finding:<br/>'Certificate/Key files<br/>hardcoded inside the app'"]
    CheckKeystore -->|Yes| KeystoreFinding["Add finding:<br/>'Hardcoded Keystore found'"]
    
    CertFinding --> SaveResults["app_dic['file_analysis']<br/>= findings"]
    KeystoreFinding --> SaveResults
```

**File Extensions Detected:**

| Category | Extensions | Risk |
|----------|-----------|------|
| Certificates | .cer, .pem, .cert, .crt, .pub, .key, .pfx, .p12, .der | May contain hardcoded certificates or private keys |
| Keystores | .jks, .bks | Java/Android keystores may contain private keys |

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:45-78]()

## Integration with Static Analysis Pipeline

Certificate analysis is invoked during APK and AAR analysis as part of the broader static analysis workflow.

```mermaid
graph LR
    APKAnalysis["APK Analysis Flow"]
    ManifestData["extract_manifest_data()"]
    CertAnalysis["cert_info(app_dic,<br/>man_dict)"]
    
    APKAnalysis --> ManifestData
    ManifestData --> CertAnalysis
    
    CertAnalysis --> CertResult["Certificate Analysis Dict:<br/>{<br/>  'certificate_info': str,<br/>  'certificate_findings': list,<br/>  'certificate_summary': dict<br/>}"]
    
    CertResult --> SaveDB["save_or_update()<br/>StaticAnalyzerAndroid.CERTIFICATE_ANALYSIS"]
    
    SaveDB --> RenderTemplate["Render android_binary_analysis.html"]
    
    subgraph "AAR Analysis"
        AARFlow["aar_analysis()"]
        AARManifest["get_parsed_manifest()<br/>extract_manifest_data()"]
        AARCert["cert_info()"]
        
        AARFlow --> AARManifest
        AARManifest --> AARCert
    end
```

**Key Integration Points:**

1. **APK Analysis:** [mobsf/StaticAnalyzer/views/android/apk.py]() calls `cert_info()` after manifest extraction
2. **AAR Analysis:** [mobsf/StaticAnalyzer/views/android/jar_aar.py:111]() calls `cert_info()` for AAR files with manifests
3. **Database Storage:** Results stored in `StaticAnalyzerAndroid.CERTIFICATE_ANALYSIS` field [mobsf/StaticAnalyzer/models.py:64]()
4. **Template Rendering:** Certificate information displayed in [mobsf/templates/static_analysis/android_binary_analysis.html:686-691]()

**Sources:** [mobsf/StaticAnalyzer/views/android/jar_aar.py:42-44](), [mobsf/StaticAnalyzer/views/android/jar_aar.py:111](), [mobsf/StaticAnalyzer/views/android/db_interaction.py:68-69](), [mobsf/StaticAnalyzer/views/android/db_interaction.py:209]()

## Data Model

The certificate analysis results are structured as follows:

### Output Dictionary Structure

```python
{
    'certificate_info': str,  # Multi-line string with all certificate details
    'certificate_findings': [  # List of tuples (severity, description, title)
        (severity, description, title),
        ...
    ],
    'certificate_summary': {  # Count of findings by severity
        'high': int,
        'warning': int,
        'info': int
    }
}
```

### Database Storage

The complete result dictionary is stored as a serialized text field in the `StaticAnalyzerAndroid` model:

```python
class StaticAnalyzerAndroid(models.Model):
    # ... other fields ...
    CERTIFICATE_ANALYSIS = models.TextField(default={})
    # ... other fields ...
```

**Sources:** [mobsf/StaticAnalyzer/models.py:64](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:410-414]()

## Report Display

Certificate analysis results are displayed in multiple report formats:

### HTML Report Sections

The analysis results appear in two locations in the HTML templates:

1. **Signer Certificate Section:** Raw certificate information display
   - Location: `#certificate` anchor
   - Template: [mobsf/templates/static_analysis/android_binary_analysis.html:676-698]()

2. **Certificate Analysis Security Findings:** Detailed security findings with severity indicators
   - Location: `#certificate_analysis` anchor  
   - Template: [mobsf/templates/static_analysis/android_binary_analysis.html:1328-1382]()

### PDF Report Display

Certificate information is included in PDF reports with severity-colored badges:

```mermaid
graph LR
    PDFGen["PDF Generation"]
    CertInfo["Certificate Information<br/>Section"]
    CertAnalysis["Certificate Analysis<br/>Findings Section"]
    
    PDFGen --> CertInfo
    PDFGen --> CertAnalysis
    
    CertInfo --> RawCert["Display certificate_info<br/>as pre-formatted text"]
    
    CertAnalysis --> Summary["Summary counts:<br/>HIGH | WARNING | INFO"]
    CertAnalysis --> FindingsTable["Findings table:<br/>Title | Severity | Description"]
    
    Summary --> ColorCode["Color-coded badges:<br/>HIGH = red<br/>WARNING = yellow<br/>INFO = blue"]
    FindingsTable --> ColorCode
```

**Sources:** [mobsf/templates/pdf/android_report.html:202-209](), [mobsf/templates/pdf/android_report.html:459-491]()

## External Tool Dependencies

Certificate analysis relies on several external tools and libraries:

### Tools and Libraries Matrix

| Tool/Library | Purpose | Version Detection | Fallback |
|--------------|---------|-------------------|----------|
| `apksigner.jar` | Verify signature schemes (v1-v4) | [mobsf/StaticAnalyzer/views/android/cert_analysis.py:144-146]() | apksigtool or Androguard |
| `apksigtool` | Extract APK Signature Block, parse v2/v3 certificates | [mobsf/StaticAnalyzer/views/android/cert_analysis.py:177-181]() | Androguard |
| `apksigcopier` | Extract META-INF v1 signature files | [mobsf/StaticAnalyzer/views/android/cert_analysis.py:182-184]() | - |
| `Androguard` | Parse APK, extract certificates via APK object | [mobsf/StaticAnalyzer/views/android/cert_analysis.py:275-277]() | Used as primary if available |
| `asn1crypto` | Parse X.509 ASN.1 certificate structures | [mobsf/StaticAnalyzer/views/android/cert_analysis.py:84]() | Required (no fallback) |
| `cryptography` | Parse public key DER data | [mobsf/StaticAnalyzer/views/android/cert_analysis.py:105-107]() | Required (no fallback) |

**Tool Selection Logic:**

```python
if a:  # Androguard object available
    cert_data = get_cert_data(app_dic['md5'], a, app_dic['app_path'], app_dic['tools_dir'])
else:
    logger.warning('androguard certificate parsing failed, switching to apksigtool')
    cert_data = apksigtool_cert(app_dic['md5'], app_dic['app_path'], app_dic['tools_dir'])
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:312-323]()

## Error Handling and Logging

The certificate analysis module includes comprehensive error handling with status logging:

### Error Handling Strategy

```mermaid
graph TD
    Function["Certificate Analysis<br/>Function"]
    
    TryBlock["Try Block:<br/>Execute Analysis"]
    Function --> TryBlock
    
    TryBlock --> Success["Success:<br/>Return Results"]
    TryBlock --> Exception["Exception Caught"]
    
    Exception --> LogError["logger.exception(msg)"]
    Exception --> AppendStatus["append_scan_status(<br/>checksum, msg, repr(exp))"]
    
    AppendStatus --> ReturnDefault{"Function Type?"}
    
    ReturnDefault -->|get_hardcoded_cert_keystore| ReturnNone1["Continue<br/>(no return)"]
    ReturnDefault -->|get_signature_versions| ReturnFalse["Return<br/>(False, False,<br/>False, False)"]
    ReturnDefault -->|cert_info| ReturnEmpty["Return<br/>empty dict {}"]
```

**Key Error Patterns:**

1. **Signature Version Extraction Failure:**
   ```python
   except Exception as exp:
       msg = 'Failed to get signature versions with apksigner'
       logger.error(msg)
       append_scan_status(checksum, msg, repr(exp))
   return v1, v2, v3, v4  # Returns current values (may be False)
   ```

2. **Certificate Info Failure:**
   ```python
   except Exception as exp:
       msg = 'Reading Code Signing Certificate'
       logger.exception(msg)
       append_scan_status(app_dic['md5'], msg, repr(exp))
       return {}
   ```

3. **apksigtool Parsing Failure:**
   ```python
   except Exception:
       logger.warning('Failed to get signature versions with apksigtool')
   ```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:159-162](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:212-213](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:415-419](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:75-78]()

---


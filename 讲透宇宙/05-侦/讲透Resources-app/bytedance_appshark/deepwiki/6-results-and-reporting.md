<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/appshark · page 6 Results and Reporting · fetched 2026-11-16 -->

# Results and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [appshark-lark.png](appshark-lark.png)
- [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt](src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt)
- [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt](src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt)
- [src/main/kotlin/net/bytedance/security/app/result/model/result.kt](src/main/kotlin/net/bytedance/security/app/result/model/result.kt)
- [src/main/kotlin/net/bytedance/security/app/rules/IRule.kt](src/main/kotlin/net/bytedance/security/app/rules/IRule.kt)

</details>



This page documents the results generation and reporting capabilities of AppShark. It explains how vulnerability findings are processed, formatted, and presented after the static analysis is completed. For information about configuring the analysis itself, see [Usage and Configuration](#5) and [Engine Configuration](#5.2).

## Overview of the Results System

AppShark's result reporting system is responsible for collecting, processing, and formatting the detected vulnerabilities from the taint analysis process. The system outputs two main types of reports:

1. A comprehensive JSON file (`results.json`) containing all findings and app information
2. Detailed HTML reports for individual vulnerability paths

```mermaid
flowchart TD
    A["Taint Analysis Results"] --> B["OutputSecResults"]
    B --> C["Process Results"]
    C --> D["Generate results.json"]
    C --> E["Generate HTML Reports"]
    
    subgraph "Result Processing Steps"
        C --> C1["Initialize Results Structure"]
        C1 --> C2["Add Manifest Info"]
        C2 --> C3["Add Permission Info"]
        C3 --> C4["Process Vulnerabilities"]
        C4 --> C5["Remove Duplicates"]
        C5 --> C6["Group by Category"]
    end
    
    E --> F["Individual HTML Path Reports"]
    D --> G["Consolidated results.json"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:52-230]()

## Results JSON Structure

The `results.json` file is the primary output of AppShark and contains a comprehensive overview of the analysis findings. The file is organized into several main sections:

```mermaid
classDiagram
    class Results {
        +AppInfo: AppInfo
        +ManifestRisk: ManifestRisk
        +SecurityInfo: Map~String, Map~String, SecurityRiskItem~~
        +ComplianceInfo: Map~String, Map~String, SecurityRiskItem~~
        +DeepLinkInfo: Map~String, Set~String~~
        +HTTP_API: List~HttpAPI~
        +JsBridgeInfo: List~JsBridgeAPI~
        +BasicInfo: BasicInfo
        +UsePermissions: Set~String~
        +DefinePermissions: Map~String, String~
        +Profile: String
    }
    
    class AppInfo {
        +AppName: String
        +PackageName: String
        +min_sdk: Int
        +target_sdk: Int
        +versionCode: Int
        +versionName: String
        +classCount: Int
        +methodCount: Int
        +appsharkTakeTime: Long
    }
    
    class SecurityRiskItem {
        +category: String
        +detail: String
        +model: String
        +name: String
        +possibility: String
        +vulnerabilityItemMutableList: List~SecurityVulnerabilityItem~
        +wiki: String
        +deobfApk: String
        +level: String
    }
    
    class SecurityVulnerabilityItem {
        +details: Map~String, Any~
        +hash: String
        +oldHash: String
        +possibility: String
    }
    
    Results *-- AppInfo
    Results *-- ManifestRisk
    Results *-- BasicInfo
    Results o-- SecurityRiskItem
    SecurityRiskItem o-- SecurityVulnerabilityItem
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:35-48](), [src/main/kotlin/net/bytedance/security/app/result/model/result.kt:37-139]()

### Key Sections of the Results File

1. **AppInfo**: Contains basic information about the analyzed application, including package name, version, SDK information, and analysis statistics.

2. **SecurityInfo**: Contains security vulnerabilities grouped by category. Each category contains multiple security risk items.

3. **ComplianceInfo**: Similar to SecurityInfo but specifically for compliance-related issues.

4. **ManifestRisk**: Contains information about risky configurations in the app's manifest file, such as `debuggable`, `allowBackup`, and `usesCleartextTraffic`.

5. **DeepLinkInfo**: Information about deep links discovered in the application.

6. **HTTP_API**: List of HTTP APIs used by the application.

7. **JsBridgeInfo**: Information about JavaScript bridges in the application.

8. **BasicInfo**: Additional basic information about the app components.

9. **Permissions**: Lists of permissions used and defined by the application.

10. **Profile**: Path to the profiler results file that contains performance metrics.

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:35-48](), [src/main/kotlin/net/bytedance/security/app/result/model/result.kt:38-145]()

## Result Generation Process

The result generation process in AppShark involves several key steps to transform raw vulnerability detections into the final output formats. This process is primarily managed by the `OutputSecResults` class.

```mermaid
sequenceDiagram
    participant TaintPathFinder
    participant VulnerabilityItem
    participant OutputSecResults
    participant ResultsJSON
    participant HTMLReports
    
    TaintPathFinder->>OutputSecResults: addOneVulnerability(item)
    Note over OutputSecResults: Collects all vulnerability items during analysis
    
    OutputSecResults->>OutputSecResults: processResult()
    OutputSecResults->>OutputSecResults: init()
    OutputSecResults->>OutputSecResults: insertPerm()
    OutputSecResults->>OutputSecResults: insertMani()
    OutputSecResults->>OutputSecResults: addManifest()
    
    OutputSecResults->>VulnerabilityItem: toSecurityVulnerabilityItem()
    VulnerabilityItem->>VulnerabilityItem: calculateHash()
    VulnerabilityItem-->>OutputSecResults: SecurityVulnerabilityItem
    
    OutputSecResults->>OutputSecResults: removeDup()
    Note over OutputSecResults: Deduplicates vulnerabilities using hash
    
    OutputSecResults->>OutputSecResults: groupResult()
    Note over OutputSecResults: Groups by category and subcategory
    
    OutputSecResults->>ResultsJSON: Write results.json
    OutputSecResults->>HTMLReports: Generate HTML reports
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:192-215]()

### Key Steps in Result Processing

1. **Collection**: Vulnerabilities are collected during analysis using `addOneVulnerability()`
2. **Initialization**: Basic result structure and app information are set up
3. **Manifest/Permission Processing**: Adding manifest risks and permission information
4. **Deduplication**: Removing duplicate vulnerabilities using hash values
5. **Categorization**: Grouping vulnerabilities by category and subcategory
6. **Output Generation**: Writing the final results to JSON and HTML files

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:67-80](), [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:144-186]()

## Vulnerability Representation

Each vulnerability detected by AppShark is represented as a `VulnerabilityItem` that is later converted to a `SecurityVulnerabilityItem` for the final report.

```mermaid
classDiagram
    class IVulnerability {
        <<interface>>
        +toDetail(): Map~String, Any~
        +target: List~String~
        +position: String
    }
    
    class VulnerabilityItem {
        -rule: IRule
        -url: String
        -data: IVulnerability
        +toSecurityVulnerabilityItem(): SecurityVulnerabilityItem
        +calculateHash(): String
    }
    
    class SecurityVulnerabilityItem {
        +details: Map~String, Any~
        +hash: String
        +oldHash: String
        +possibility: String
        +rule: IRule
    }
    
    IVulnerability <-- VulnerabilityItem
    VulnerabilityItem ..> SecurityVulnerabilityItem: creates
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:20-116]()

### Vulnerability Details

Each `SecurityVulnerabilityItem` contains the following important information:

1. **details**: A map containing:
   - **position**: The method where the vulnerability was found
   - **Source**: The source of sensitive data
   - **Sink**: Where the sensitive data reaches
   - **entryMethod**: The entry point of the analysis
   - **target**: The path from source to sink
   - **url**: Path to the HTML report

2. **hash**: A unique identifier generated from the rule name, position, and either source-sink pairs or the target path

3. **possibility**: A rating indicating the likelihood of the vulnerability being exploitable

Sources: [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:56-72](), [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:91-114]()

## Vulnerability Deduplication

AppShark implements a deduplication mechanism to ensure that identical vulnerabilities are not reported multiple times. This is important because different entry points in the analysis might lead to the discovery of the same vulnerability.

```mermaid
flowchart TD
    A["List of VulnerabilityItems"] --> B["Convert to SecurityVulnerabilityItems"]
    B --> C["Generate hash for each item"]
    C --> D["Create Map with hash as key"]
    D --> E["Extract unique values from Map"]
    E --> F["Deduplicated vulnerability list"]
    
    subgraph "Hash Calculation"
        G["Rule name"] --> K
        H["Position"] --> K
        I["Source & Sink or Target path"] --> K
        K["Calculate SHA-1 hash"]
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:144-152](), [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:91-114]()

The deduplication process works as follows:

1. Each `VulnerabilityItem` is converted to a `SecurityVulnerabilityItem`
2. A unique hash is calculated for each item based on:
   - The rule name
   - The position (method) where the vulnerability was found
   - Source and sink pairs (or the full target path if not available)
3. A HashMap is used to ensure only one vulnerability with a given hash is kept
4. The deduplicated list is returned for further processing

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:144-152](), [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:91-114]()

## Results Categorization

After deduplication, vulnerabilities are grouped into categories and subcategories for better organization in the final report.

```mermaid
flowchart TD
    A["Deduplicated Vulnerability List"] --> B["Group by Category"]
    B --> C["Security" Branch]
    B --> D["Compliance" Branch]
    
    C --> E["Group by Subcategory"]
    D --> F["Group by Subcategory"]
    
    E --> G["SecurityInfo Map"]
    F --> H["ComplianceInfo Map"]
    
    G --> I["Results.json"]
    H --> I
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:157-186]()

The categorization process:

1. Determines if a vulnerability is security-related or compliance-related based on the rule
2. Groups vulnerabilities first by main category (e.g., "FileRisk", "CryptoRisk")
3. Within each category, further groups by subcategory (the rule name)
4. Creates a `SecurityRiskItem` for each subcategory that contains all related vulnerabilities

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:157-186](), [src/main/kotlin/net/bytedance/security/app/result/model/result.kt:128-139]()

## HTML Report Generation

In addition to the main results.json file, AppShark generates detailed HTML reports for each vulnerability path, providing a visual representation of how sensitive data flows from source to sink.

```mermaid
flowchart TD
    A["VulnerabilityItem"] --> B["TaintPathModeHtmlWriter"]
    A --> C["ConstExtractModeHtmlWriter"]
    
    B --> D["Generate HTML with Path Visualization"]
    C --> E["Generate HTML for Constant Extractions"]
    
    D --> F["Individual HTML Report Files"]
    E --> F
    
    G["OutputSecResults"] --> H["Include URLs in results.json"]
    F --> H
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:35-36](), [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:66-72]()

Each HTML report includes:

1. **Rule Information**: Name, category, and description of the vulnerability
2. **Path Visualization**: Visual representation of the data flow from source to sink
3. **Code Context**: Relevant code snippets showing where the vulnerability occurs
4. **Entry Method**: The method where the analysis started

The URL to each HTML report is included in the details of the corresponding vulnerability in the results.json file.

Sources: [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:35-36](), [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:66-68]()

## Example Results JSON Structure

Below is a simplified example of the structure of a results.json file:

```json
{
  "AppInfo": {
    "AppName": "example",
    "PackageName": "net.bytedance.security.app",
    "min_sdk": 17,
    "target_sdk": 28,
    "versionCode": 1000,
    "versionName": "1.0.0",
    "classCount": 1234,
    "methodCount": 5678,
    "appsharkTakeTime": 12345
  },
  "SecurityInfo": {
    "FileRisk": {
      "unZipSlip": {
        "category": "FileRisk",
        "detail": "Description of the vulnerability",
        "model": "2",
        "name": "unZipSlip",
        "possibility": "4",
        "vulners": [
          {
            "details": {
              "position": "<com.example.app.ZipUtil: void unzip(String,String)>",
              "Sink": "<com.example.app.ZipUtil: void unzip(String,String)>->$r31",
              "entryMethod": "<com.example.app.MainActivity: void onCreate(Bundle)>",
              "Source": "<com.example.app.ZipUtil: void unzip(String,String)>->$r3",
              "url": "/path/to/html/report.html",
              "target": [
                "<com.example.app.ZipUtil: void unzip(String,String)>->$r3",
                "<com.example.app.ZipUtil: void unzip(String,String)>->$r31"
              ]
            },
            "hash": "ec57a2a3190677ffe78a0c8aaf58ba5aee4d2247",
            "possibility": "4"
          }
        ],
        "wiki": "URL to documentation",
        "deobfApk": "/path/to/deobfuscated.apk"
      }
    }
  },
  "ComplianceInfo": {
    "PrivacyCompliance": {
      "LocationLeak": {
        "category": "PrivacyCompliance",
        "vulners": [
          // Similar structure to SecurityInfo vulnerabilities
        ]
      }
    }
  },
  "ManifestRisk": {
    "debuggable": true,
    "allowBackup": true,
    "usesCleartextTraffic": true
  },
  "DeepLinkInfo": {
    // Deep link information
  },
  "HTTP_API": [
    // HTTP API information
  ],
  "UsePermissions": [
    // Used permissions
  ],
  "DefinePermissions": {
    // Defined permissions
  },
  "Profile": "/path/to/profile.json"
}
```

Sources: [README.md:66-146]()

## Conclusion

AppShark's Results and Reporting system provides comprehensive information about detected vulnerabilities in a structured JSON format, along with detailed HTML reports for individual vulnerability paths. The system handles deduplication, categorization, and proper formatting of the results to make them easy to understand and process.

The results.json file serves as the main output artifact that can be used for further analysis, integration with other security tools, or display in a user interface. The HTML reports provide detailed visual information about each detected vulnerability path, helping developers understand and fix the identified issues.

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:52-230](), [src/main/kotlin/net/bytedance/security/app/result/model/result.kt:37-223]()

---


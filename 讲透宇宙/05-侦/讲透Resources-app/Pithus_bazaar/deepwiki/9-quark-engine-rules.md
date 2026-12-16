<!-- source: DeepWiki mcp.deepwiki.com · repo Pithus/bazaar · page 9 Quark-Engine Rules · fetched 2026-11-16 -->

# Quark-Engine Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/tasks.py](bazaar/core/tasks.py)
- [bazaar/es_mappings/apk_analysis.json](bazaar/es_mappings/apk_analysis.json)

</details>



This page details the `quark-rules/` directory, which contains 153 JSON rule files used by Quark-Engine for Android malware behavior detection. It explains the structure of these rule files, how they are loaded and applied during the `quark_analysis()` task, and provides guidance on how to add new rules to the system.

## Quark-Engine Rule Structure

The `quark-rules/` directory houses 153 JSON files, each representing a specific rule for detecting malicious Android behavior. These rules are based on the Quark-Engine framework. Each JSON rule file adheres to a specific schema, defining the characteristics of a particular "crime" or malicious activity.

A typical Quark-Engine rule JSON file includes the following fields:

*   `crime`: A descriptive name for the malicious behavior.
*   `permission`: A list of Android permissions that must be present for the rule to trigger.
*   `api`: A list of Android API calls that must be observed for the rule to trigger.
*   `score`: An integer value indicating the severity or confidence of the detection. Higher scores typically mean higher severity.
*   `label`: A classification or category for the detected behavior (e.g., "Malware", "Adware", "Riskware").

Here's an example of a simplified rule structure:

```json
{
  "crime": "Sends SMS",
  "permission": [
    "android.permission.SEND_SMS"
  ],
  "api": [
    "Landroid/telephony/SmsManager;->sendTextMessage"
  ],
  "score": 10,
  "label": "Malware"
}
```

Sources:
`quark-rules/`

## Rule Loading and Analysis

The Quark-Engine rules are loaded and applied during the `quark_analysis()` task, which is part of the APK analysis pipeline.

### `quark_analysis()` Function

The `quark_analysis()` function [bazaar/core/tasks.py:409-449]() is responsible for executing the Quark-Engine analysis. It takes the SHA256 hash of an APK as input.

The process involves:
1.  **Temporary File Handling**: The APK is first written to a temporary file [bazaar/core/tasks.py:410-412]() to allow Quark-Engine to access it.
2.  **Quark-Engine Initialization**: A `Quark` object [bazaar/core/tasks.py:414]() is initialized.
3.  **Rule Loading**: The function iterates through all JSON files in the `quark-rules/` directory [bazaar/core/tasks.py:416](). For each file, it reads the JSON content and creates a `QuarkRule` object [bazaar/core/tasks.py:418-420](). These rules are then added to the `Quark` instance [bazaar/core/tasks.py:421]().
4.  **Analysis Execution**: The `quark.start_analysis()` method [bazaar/core/tasks.py:423]() is called with the path to the temporary APK file. This method performs the actual analysis against the loaded rules.
5.  **Result Processing**: The results of the analysis, which include detected "crimes" and their associated scores, are then extracted from the `quark.crimes` attribute [bazaar/core/tasks.py:424-429]().
6.  **Elasticsearch Update**: The analysis results are stored in Elasticsearch. The `quark_analysis` field within the `ELASTICSEARCH_APK_INDEX` is updated with the detected crimes and their details [bazaar/core/tasks.py:431-433](). The `android_api_analysis` field is also updated with the API calls identified by Quark-Engine [bazaar/core/tasks.py:434-436]().
7.  **Task Status Update**: The status of the `quark_analysis` task is marked as complete in the `ELASTICSEARCH_TASKS_INDEX` [bazaar/core/tasks.py:438-440]().

```mermaid
graph TD
    A[Call quark_analysis(sha256)] --> B{APK exists?};
    B -- Yes --> C[Create Temporary APK File];
    C --> D[Initialize Quark-Engine];
    D --> E[Load Rules from quark-rules/];
    E -- For each rule file --> F[Parse JSON & Create QuarkRule Object];
    F --> G[Add QuarkRule to Quark-Engine Instance];
    G --> H[Start Quark-Engine Analysis on APK];
    H --> I[Extract Detected Crimes and API Calls];
    I --> J[Update Elasticsearch APK Index with Quark Results];
    J --> K[Update Elasticsearch Tasks Index (quark_analysis: 1)];
    K --> L[Return Success];
    B -- No --> M[Log Error & Return Failure];
```
**Figure 1: Quark-Engine Analysis Flow**

Sources:
[bazaar/core/tasks.py:409-449]()
[bazaar/es_mappings/apk_analysis.json:32-35]()
[bazaar/es_mappings/apk_analysis.json:409-412]()

## Adding New Rules

To add a new Quark-Engine rule, follow these steps:

1.  **Create a JSON file**: Create a new JSON file in the `quark-rules/` directory. The filename should be descriptive of the rule's purpose.
2.  **Define the rule schema**: Populate the JSON file with the `crime`, `permission`, `api`, `score`, and `label` fields according to the Quark-Engine rule schema.
    *   `crime`: A unique string describing the malicious behavior.
    *   `permission`: An array of strings, where each string is a required Android permission (e.g., `"android.permission.READ_CONTACTS"`).
    *   `api`: An array of strings, where each string is a required Android API call signature (e.g., `"Landroid/telephony/SmsManager;->sendTextMessage"`).
    *   `score`: An integer representing the severity.
    *   `label`: A string categorizing the threat (e.g., "Adware", "Spyware", "Ransomware").
3.  **Ensure proper JSON format**: Verify that the JSON file is correctly formatted.
4.  **Restart the analysis worker**: After adding new rules, the Django-Q worker responsible for running analysis tasks needs to be restarted to pick up the new rule files.

The `quark_analysis()` function will automatically discover and load any new JSON files placed in the `quark-rules/` directory during its execution [bazaar/core/tasks.py:416-421]().

Sources:
[bazaar/core/tasks.py:416-421]()

---


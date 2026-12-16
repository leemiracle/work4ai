<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-turn-detection · page 10 License and Legal · fetched 2026-11-25 -->

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This document explains the licensing terms that govern the use, modification, and distribution of the TEN Turn Detection system. The system is licensed under a modified Apache License 2.0 with additional conditions that restrict certain types of deployments and usage patterns. Understanding these terms is essential for compliance when integrating the system into applications or creating derivative works.

For information about integrating TEN Turn Detection into applications, see [TEN Ecosystem Integration](#9).

---

## License Overview

The TEN Turn Detection system is licensed under **Apache License 2.0 with Additional Conditions**. This is a permissive open source license that allows commercial and non-commercial use, but imposes specific restrictions on deployment scenarios to protect the rights of Agora, the copyright holder.

### License Structure

```mermaid
graph TB
    subgraph "License Framework"
        BASE["Apache License 2.0<br/>Base Permissions"]
        
        subgraph "Additional Conditions"
            COND1["Condition 1:<br/>Device Deployment Restriction"]
            COND2["Condition 2:<br/>Non-Competition Requirement"]
            COND3["Condition 3:<br/>Permitted Deployment Scope"]
            COND4["Condition 4:<br/>Derivative Works Clause"]
            COND5["Condition 5:<br/>Term Definitions"]
        end
        
        COPYRIGHT["Copyright © 2025 Agora"]
    end
    
    subgraph "Covered Components"
        REPO["ten-turn-detection<br/>Repository"]
        INFERENCE["inference.py<br/>Implementation"]
        MODEL["Qwen2.5-7B Model<br/>HuggingFace Hub"]
        DATASETS["TEN-Turn-TestSet/<br/>Test Datasets"]
    end
    
    BASE --> COND1
    BASE --> COND2
    BASE --> COND3
    BASE --> COND4
    BASE --> COND5
    
    COPYRIGHT -.governs.-> REPO
    
    REPO --> INFERENCE
    REPO --> MODEL
    REPO --> DATASETS
    
    COND1 -.restricts.-> INFERENCE
    COND2 -.restricts.-> INFERENCE
    COND3 -.permits.-> INFERENCE
    COND4 -.applies to.-> INFERENCE
```

**Sources:** [LICENSE:1-43]()

---

## Apache License 2.0 Base Terms

The foundational license is Apache License 2.0, which provides the following baseline permissions:

| Permission | Description |
|-----------|-------------|
| **Use** | May use the software for any purpose |
| **Reproduction** | May copy and reproduce the software |
| **Distribution** | May distribute original or modified versions |
| **Modification** | May create derivative works |
| **Patent Grant** | Receives patent license from contributors |
| **No Warranty** | Software provided "as is" without warranties |
| **Liability** | No liability for damages from use |

The standard Apache 2.0 terms are incorporated by reference at [LICENSE:33-43]() and available at http://www.apache.org/licenses/LICENSE-2.0.

**Sources:** [LICENSE:33-43]()

---

## Additional Conditions and Restrictions

The TEN Turn Detection system imposes five additional conditions that modify the standard Apache 2.0 license. These conditions must be followed for all uses of the software.

### Condition 1: Device Deployment Restriction

```mermaid
graph LR
    DEPLOY["Deployment Scenario"]
    
    PROHIBITED_A["End User Device<br/>(Mobile Terminals)"]
    PROHIBITED_B["Direct Device Hosting"]
    
    ALLOWED["Server-Side Deployment<br/>(Backend Systems)"]
    
    DEPLOY --> PROHIBITED_A
    DEPLOY --> PROHIBITED_B
    DEPLOY --> ALLOWED
    
    PROHIBITED_A -.prohibited by.-> COND1["LICENSE:9-14<br/>Condition 1"]
    PROHIBITED_B -.prohibited by.-> COND1
    ALLOWED -.permitted under.-> COND2["LICENSE:16-19<br/>Condition 2"]
```

**Restriction:** You may not host `ten-turn-detection` or its derivative works on any end-user devices, including mobile terminal devices [LICENSE:9-11]().

**Practical Implications:**
- Cannot embed `inference.py` directly in mobile applications
- Cannot deploy the model weights to client devices
- Cannot enable client-side turn detection using this system
- Must deploy on server-side infrastructure where applications make API calls

**Compliant Architecture Example:**
- User device → API Gateway → Backend Server (running `inference.py`) → Response to user

**Sources:** [LICENSE:9-14]()

---

### Condition 2: Non-Competition Requirement

```mermaid
graph TB
    DEPLOYMENT["Deployment Intent"]
    
    CHECK1{"Competes with<br/>Agora offerings?"}
    CHECK2{"Enables others to<br/>compete with Agora?"}
    CHECK3{"Allows third parties<br/>to develop/deploy<br/>Applications?"}
    
    PROHIBITED["PROHIBITED<br/>Violates LICENSE:11-14"]
    PERMITTED["PERMITTED<br/>Complies with LICENSE:16-19"]
    
    DEPLOYMENT --> CHECK1
    CHECK1 -->|Yes| PROHIBITED
    CHECK1 -->|No| CHECK2
    CHECK2 -->|Yes| PROHIBITED
    CHECK2 -->|No| CHECK3
    CHECK3 -->|Yes| PROHIBITED
    CHECK3 -->|No| PERMITTED
```

**Restriction:** You may not deploy `ten-turn-detection` in a way that competes with Agora's offerings or enables third parties to compete with Agora's offerings [LICENSE:11-14]().

**Prohibited Scenarios:**
- Creating a competing turn detection service
- Offering `inference.py` as a service to other developers
- Building a platform that enables third parties to deploy turn detection applications
- Reselling or sublicensing turn detection capabilities

**Permitted Scenarios:**
- Using turn detection in your own application for your own end users
- Integrating into internal enterprise systems
- Building applications where turn detection is a component (not the product)

**Sources:** [LICENSE:11-14]()

---

### Condition 3: Permitted Deployment Scope

**Permitted Use:** You may deploy `ten-turn-detection` solely to create and enable deployment of your Application(s) solely for your benefit and the benefit of your direct End Users [LICENSE:16-19]().

**Key Requirements:**

| Requirement | Interpretation |
|-------------|----------------|
| **"Solely to create Applications"** | Turn detection must be integrated into your application, not offered standalone |
| **"For your benefit"** | You are the application owner/operator |
| **"Benefit of your direct End Users"** | Your users access turn detection through your application |
| **"Direct End Users"** | Users who interact with your application, not downstream customers |

**Optional Attribution:** You may include the following notice in your application documentation: "Powered by ten-turn-detection" [LICENSE:17-19]().

**Sources:** [LICENSE:16-19]()

---

### Condition 4: Derivative Works Licensing

```mermaid
graph TB
    ORIGINAL["ten-turn-detection<br/>Original Work<br/>Apache 2.0 + Conditions"]
    
    DERIVATIVE["Modified inference.py<br/>Custom Wrapper<br/>Extended Features"]
    
    YOUR_APP["Your Application<br/>(e.g., Customer Service Bot)"]
    
    ORIGINAL -->|"fork/modify"| DERIVATIVE
    DERIVATIVE -->|"integrated into"| YOUR_APP
    
    LICENSE_INHERIT["Derivative Works inherit<br/>Open Source License<br/>LICENSE:21-22"]
    
    LICENSE_INHERIT -.applies to.-> DERIVATIVE
    LICENSE_INHERIT -.does not apply to.-> YOUR_APP
```

**Requirement:** Derivative Works of `ten-turn-detection` remain subject to this Open Source License [LICENSE:21-22]().

**What Constitutes a Derivative Work:**
- Modified versions of `inference.py`
- Extensions or wrappers around the core turn detection logic
- Customized versions of the model training or inference pipeline
- Forks of the repository with modifications

**What Is NOT a Derivative Work:**
- Applications that use `inference.py` without modification
- Separate code that calls the inference API
- Independent systems that integrate turn detection as a component

**Compliance:** If you create a derivative work, you must distribute it under the same modified Apache 2.0 license with the additional conditions.

**Sources:** [LICENSE:21-22]()

---

## Key Term Definitions

The license defines specific terms that determine compliance boundaries:

### End Users Definition

```mermaid
graph LR
    YOUR_APP["Your Application<br/>(e.g., Interview Assistant)"]
    
    DIRECT_EU["Direct End User<br/>Job Candidate<br/>Uses your app directly"]
    
    INDIRECT_EU["NOT End User<br/>HR Platform<br/>Uses your app as service"]
    
    YOUR_APP -->|"directly serves"| DIRECT_EU
    YOUR_APP -.cannot serve.-> INDIRECT_EU
    
    DEFINITION["LICENSE:24-26<br/>End Users Definition"]
    
    DEFINITION -.defines.-> DIRECT_EU
```

**Definition:** "End Users" shall mean the end-users of your Application(s) who access `ten-turn-detection` solely to the extent necessary to access and use the Application(s) you create or deploy using `ten-turn-detection` [LICENSE:24-26]().

**Interpretation:**
- End users are **your direct customers/users**
- They access turn detection **only through your application**
- They cannot access turn detection independently
- Cannot be downstream integrators or platforms

**Sources:** [LICENSE:24-26]()

---

### Applications Definition

**Definition:** "Application(s)" shall mean your software programs designed or developed by using `ten-turn-detection` or where deployment is enabled by `ten-turn-detection` [LICENSE:28-29]().

**Valid Application Examples:**
- Customer service chatbot using turn detection for conversation flow
- Academic tutoring system with turn-aware dialogue management
- Interview assistant that detects when candidates finish speaking

**Invalid "Applications" (Violate License):**
- Turn detection API service offered to other developers
- Platform enabling third parties to build turn detection apps
- Standalone turn detection tool for general use

**Sources:** [LICENSE:28-29]()

---

## Copyright and Attribution

### Copyright Holder

```
Copyright © 2025 Agora
```

All rights to the TEN Turn Detection system are held by Agora [LICENSE:31]().

### Required Attribution

While not strictly required, the following attribution is recommended in your application documentation:

```
"Powered by ten-turn-detection"
```

This optional notice is suggested at [LICENSE:17-19]().

**Sources:** [LICENSE:17-19](), [LICENSE:31]()

---

## Deployment Decision Framework

The following flowchart helps determine whether a specific deployment scenario complies with the license terms:

```mermaid
flowchart TB
    START["Deployment Scenario"]
    
    Q1{"Is deployment on<br/>end-user devices<br/>(mobile terminals)?"}
    Q2{"Does it compete with<br/>Agora offerings?"}
    Q3{"Does it enable<br/>third parties to<br/>develop Applications?"}
    Q4{"Is it for your own<br/>Application serving<br/>direct End Users?"}
    Q5{"Are derivative works<br/>under same license?"}
    
    COMPLIANT["✓ COMPLIANT<br/>Permitted under<br/>LICENSE:16-19"]
    VIOLATES_1["✗ VIOLATION<br/>Device restriction<br/>LICENSE:9-11"]
    VIOLATES_2["✗ VIOLATION<br/>Competition clause<br/>LICENSE:11-14"]
    VIOLATES_3["✗ VIOLATION<br/>Third-party enablement<br/>LICENSE:11-14"]
    VIOLATES_4["✗ VIOLATION<br/>Not for direct End Users<br/>LICENSE:24-26"]
    VIOLATES_5["✗ VIOLATION<br/>Derivative work licensing<br/>LICENSE:21-22"]
    
    START --> Q1
    Q1 -->|"Yes"| VIOLATES_1
    Q1 -->|"No"| Q2
    Q2 -->|"Yes"| VIOLATES_2
    Q2 -->|"No"| Q3
    Q3 -->|"Yes"| VIOLATES_3
    Q3 -->|"No"| Q4
    Q4 -->|"No"| VIOLATES_4
    Q4 -->|"Yes"| Q5
    Q5 -->|"No"| VIOLATES_5
    Q5 -->|"Yes"| COMPLIANT
```

**Sources:** [LICENSE:1-43]()

---

## Compliance Checklist

Use this checklist to ensure your deployment complies with the license terms:

| Requirement | Status | Reference |
|------------|--------|-----------|
| **Deployment Location** | | |
| ☐ Not deployed on end-user devices | | [LICENSE:9-11]() |
| ☐ Not deployed on mobile terminals | | [LICENSE:9-11]() |
| ☐ Deployed on server-side infrastructure | | [LICENSE:16-19]() |
| **Competition** | | |
| ☐ Does not compete with Agora offerings | | [LICENSE:11-14]() |
| ☐ Does not enable third-party competition | | [LICENSE:11-14]() |
| ☐ Does not allow third parties to deploy Applications | | [LICENSE:11-14]() |
| **Permitted Use** | | |
| ☐ Used to create your own Application(s) | | [LICENSE:16-19]() |
| ☐ Benefits you and your direct End Users | | [LICENSE:24-26]() |
| ☐ End Users access through your Application only | | [LICENSE:24-26]() |
| **Derivative Works** | | |
| ☐ If modified, derivative work under same license | | [LICENSE:21-22]() |
| ☐ License terms included with distribution | | [LICENSE:21-22]() |
| **Attribution** | | |
| ☐ (Optional) "Powered by ten-turn-detection" notice included | | [LICENSE:17-19]() |

**Sources:** [LICENSE:1-43]()

---

## Code Entity Mapping

The following table maps license terms to specific code components:

| Code Entity | License Application | Restrictions |
|-------------|---------------------|--------------|
| `inference.py` | Covered by full license | Cannot host on end-user devices; cannot compete with Agora |
| `inference.py:load_model()` | Covered by full license | Model loading subject to deployment restrictions |
| `inference.py:infer()` | Covered by full license | Inference execution subject to all conditions |
| `TEN-Turn-TestSet/finished.txt` | Covered by full license | Test data distribution subject to derivative works clause |
| `TEN-Turn-TestSet/unfinished.txt` | Covered by full license | Test data distribution subject to derivative works clause |
| `TEN-Turn-TestSet/wait.txt` | Covered by full license | Test data distribution subject to derivative works clause |
| HuggingFace Model (`TEN-framework/TEN_Turn_Detection`) | Covered by full license | Model weights subject to all restrictions |

**Derivative Work Examples:**

```python
# Example 1: NOT a derivative work (compliant use)
from inference import load_model, infer
model, tokenizer = load_model()
result = infer(model, tokenizer, "user input", "system prompt")
# Your application logic using the result

# Example 2: IS a derivative work (must maintain license)
# Modified version of inference.py with custom preprocessing
def custom_infer(model, tokenizer, input_text, system_prompt, custom_param):
    # Custom preprocessing logic
    preprocessed = custom_preprocessing(input_text)
    # Modified inference logic
    return modified_inference(model, tokenizer, preprocessed, system_prompt)
# This modified function creates a derivative work
```

**Sources:** [LICENSE:1-43](), [inference.py:1-77]()

---

## Legal Disclaimers

### No Warranty

The software is provided "AS IS", WITHOUT WARRANTY OF ANY KIND, express or implied, including but not limited to the warranties of merchantability, fitness for a particular purpose and noninfringement [LICENSE:39-41]().

### Limitation of Liability

In no event shall Agora or contributors be liable for any claim, damages or other liability, whether in an action of contract, tort or otherwise, arising from, out of or in connection with the software or the use or other dealings in the software [LICENSE:42-43]().

**Sources:** [LICENSE:33-43]()

---

## Integration with TEN Ecosystem

When integrating TEN Turn Detection into the broader TEN Ecosystem (see [TEN Ecosystem Integration](#9)), all components must comply with the license terms:

| TEN Component | License Compliance Requirement |
|---------------|-------------------------------|
| **TEN Framework** | Turn detection integration must serve your direct End Users |
| **TEN VAD** | Combined VAD + Turn Detection deployment subject to device restrictions |
| **TEN Agent Examples** | Example applications must not compete with Agora offerings |
| **HuggingFace Space Demo** | Public demos must not enable third-party Application development |
| **Custom Applications** | Must be your Applications serving your End Users |

**Sources:** [LICENSE:1-43]()

---

## Summary of Permitted and Restricted Uses

### ✓ Permitted Uses

- Integrate `inference.py` into your server-side application
- Use turn detection to improve your conversational AI product
- Deploy for your direct end users (customers, employees, students)
- Create internal enterprise tools using turn detection
- Modify the code for your own application's needs
- Include "Powered by ten-turn-detection" attribution (optional)

### ✗ Restricted Uses

- Host turn detection on mobile devices or end-user terminals
- Create a competing turn detection service
- Offer turn detection as a platform for other developers
- Enable third parties to build applications using your deployment
- Distribute derivative works under different license terms
- Use in ways that compete with Agora's business

**Sources:** [LICENSE:1-43]()
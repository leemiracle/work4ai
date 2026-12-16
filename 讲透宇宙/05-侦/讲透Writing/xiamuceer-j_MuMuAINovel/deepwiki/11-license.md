<!-- source: DeepWiki mcp.deepwiki.com · repo xiamuceer-j/MuMuAINovel · page 11 License · fetched 2026-11-12 -->

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE

</details>



This document describes the software license governing the MuMuAINovel project, the rights granted to users and developers, and the obligations that must be followed when using, modifying, or distributing the software.

---

## Overview

MuMuAINovel is licensed under the **GNU General Public License version 3** (GPL-3.0). The complete license text is located in [LICENSE:1-675](). This is a strong copyleft license that ensures the software remains free and open source.

### License File Location

```
LICENSE                    # Full GNU GPL v3 text [LICENSE:1-675]
```

**Sources:** [LICENSE:1-675]()

---

## Key License Provisions

The GNU GPL v3 grants four essential freedoms to all users:

| Freedom | Description | GPL v3 Section |
|---------|-------------|----------------|
| **Freedom 0** | Run the program for any purpose | Section 2 [LICENSE:154-162]() |
| **Freedom 1** | Study and modify the source code | Sections 1, 2 [LICENSE:112-162]() |
| **Freedom 2** | Redistribute copies | Section 4 [LICENSE:195-207]() |
| **Freedom 3** | Distribute modified versions | Section 5 [LICENSE:208-244]() |

### Core Principles

The license is built on the following principles as stated in the Preamble [LICENSE:8-67]():

1. **Free Software**: "Free" refers to freedom, not price [LICENSE:22-27]()
2. **Copyleft**: Modifications must also be licensed under GPL v3 [LICENSE:222-228]()
3. **Source Availability**: "Corresponding Source" code must be accessible [LICENSE:134-152]()
4. **No Additional Restrictions**: Cannot impose further limitations on recipients [LICENSE:388-405]()

**Sources:** [LICENSE:1-70](), [LICENSE:112-162](), [LICENSE:195-244](), [LICENSE:388-405]()

---

## License Scope Diagram

The following diagram maps the logical components of the codebase to their licensing status under the GPL v3. It distinguishes between the "Covered Work" (the codebase) and external entities.

```mermaid
graph TB
    subgraph "GPL_v3_Covered_Work"
        [Backend_Service] --> [api_routers]
        [Backend_Service] --> [ai_services]
        [Frontend_App] --> [react_components]
        [Frontend_App] --> [api_client_layer]
        [Docker_Deployment_Scripts]
    end
    
    subgraph "User_Data_Space"
        [Novel_Database_Content]
        [Generated_Chapters]
        [User_Settings_Storage]
    end
    
    subgraph "External_Entity_Space"
        [FastAPI_Framework]
        [React_Library]
        [OpenAI_Gemini_Claude_APIs]
    end
    
    [Backend_Service] -. "Imports" .-> [FastAPI_Framework]
    [Frontend_App] -. "Imports" .-> [React_Library]
    [Backend_Service] -. "Network_Calls" .-> [OpenAI_Gemini_Claude_APIs]
    
    [Backend_Service] -. "Persists" .-> [Novel_Database_Content]
    [Backend_Service] -. "Outputs" .-> [Generated_Chapters]
```

**Sources:** [LICENSE:1-675](), [LICENSE:89-91](), [LICENSE:159-162]()

---

## User Rights

### What You Can Do

As a user of MuMuAINovel under GPL v3, you have the following rights as defined in [LICENSE:154-207]():

1. **Use the Software**: Run MuMuAINovel for any purpose, commercial or personal [LICENSE:154-158]().
2. **Access Source Code**: The "Corresponding Source" is the preferred form for making modifications [LICENSE:112-114]().
3. **Modify the Software**: Create "modified versions" based on the original [LICENSE:84-88]().
4. **Redistribute**: Convey verbatim copies or modified versions [LICENSE:195-244]().
5. **No Warranty**: The software is provided "AS IS" without warranty [LICENSE:591-599]().

### Content Ownership

**Important**: The GPL v3 only applies to the MuMuAINovel software itself. Content you create using the software (novels, characters, outlines, etc.) belongs to you and is not subject to GPL v3 licensing requirements as stated in [LICENSE:159-162]():

> "The output from running a covered work is covered by this License only if the output, given its content, constitutes a covered work."

User-generated novels are not "covered works" and remain under your copyright.

**Sources:** [LICENSE:84-114](), [LICENSE:154-207](), [LICENSE:591-599]()

---

## Developer Obligations

### Compliance Decision Tree

This diagram illustrates the requirements for developers interacting with the `MuMuAINovel` codebase, mapping actions to specific license sections.

```mermaid
flowchart TD
    [Start_Development] --> [Modifying_Codebase?]
    
    [Modifying_Codebase?] -->| "No - Pure Usage" | [No_Source_Obligations]
    [Modifying_Codebase?] -->| "Yes" | [Internal_Private_Use?]
    
    [Internal_Private_Use?] -->| "Yes" | [Section_2_Permission]
    [Internal_Private_Use?] -->| "No - Conveying_to_Others" | [Distribution_Mode]
    
    [Distribution_Mode] -->| "Object_Code_Binary" | [Section_6_Requirements]
    [Distribution_Mode] -->| "Source_Code" | [Section_5_Requirements]
    
    [Section_6_Requirements] --> [Include_Corresponding_Source]
    [Section_5_Requirements] --> [Apply_Copyleft_to_Work]
    
    [Apply_Copyleft_to_Work] --> [Check_Section_7_Permissions]
    [Check_Section_7_Permissions] --> [Final_Compliant_Package]
```

**Sources:** [LICENSE:154-177](), [LICENSE:195-207](), [LICENSE:208-244](), [LICENSE:245-296]()

---

## Modification and Distribution Requirements

### If You Modify the Code

When modifying MuMuAINovel, you must comply with Section 5 [LICENSE:208-234]():

| Requirement | Description | License Reference |
|-------------|-------------|---------|
| **Mark Changes** | Prominently notice modifications | [LICENSE:211-213]() |
| **License Notice** | State the code is GPL v3 licensed | [LICENSE:214-216]() |
| **Copyleft** | License entire work under GPL v3 | [LICENSE:222-228]() |
| **Copyright Notice** | Maintain existing copyright notices | [LICENSE:196-197]() |

### If You Distribute Modified Code

Distribution (conveying) triggers additional obligations per Section 4 [LICENSE:195-207]() and Section 6 [LICENSE:245-296]():

1. **Source Inclusion**: You must provide the "Corresponding Source" [LICENSE:245-250]().
2. **No Extra Restrictions**: You cannot impose further restrictions on the exercise of the rights granted or affirmed under this License [LICENSE:388-392]().
3. **Legal Notices**: You must keep intact all notices stating that this License and any non-permissive terms added in accord with section 7 apply to the code [LICENSE:196-198]().

**Sources:** [LICENSE:195-207](), [LICENSE:208-244](), [LICENSE:245-296]()

---

## Common Use Cases

### Case 1: Running MuMuAINovel for Personal Use

**Scenario**: You deploy MuMuAINovel using Docker and use it to write novels.

**Obligations**: None. You can use the software freely without any licensing obligations.

**Reference**: [LICENSE:159-162]()

---

### Case 2: Deploying as a Service

**Scenario**: You host MuMuAINovel on a server and let others access it via web interface.

**GPL v3 Position**: Mere interaction with a user through a computer network, with no transfer of a copy, is not conveying [LICENSE:100-101]().

**Important**: If you modify the code, you are not required to release your modifications unless you also distribute the software itself. However, consider AGPL compatibility mentioned in Section 13 [LICENSE:552-561]() if combining with AGPL code.

**Reference**: [LICENSE:99-101](), [LICENSE:552-561]()

---

### Case 3: Forking and Distributing Modified Version

**Scenario**: You fork MuMuAINovel, add custom features, and distribute your version.

**Obligations**:
1. License your entire work under GPL v3 [LICENSE:222-228]().
2. Provide complete source code to recipients [LICENSE:245-250]().
3. Include the GPL v3 license text [LICENSE:1-675]().
4. Document your modifications prominently [LICENSE:211-213]().
5. Maintain all copyright notices from the original [LICENSE:196-197]().

**Reference**: [LICENSE:208-234]()

---

### Case 4: Integrating into Proprietary Software

**Scenario**: You want to include MuMuAINovel code in a closed-source commercial product.

**Answer**: **Not permitted** under GPL v3. 

The copyleft nature of GPL v3 means any work that includes GPL-licensed code must also be licensed under GPL v3 [LICENSE:222-228]():

> "You must license the entire work, as a whole, under this License to anyone who comes into possession of a copy."

**Reference**: [LICENSE:222-228](), [LICENSE:669-674]()

---

## Component-Specific License Notes

### Third-Party Dependencies

MuMuAINovel uses libraries with compatible licenses. MIT-licensed dependencies can be combined with GPL v3 code per Section 7 [LICENSE:345-359]().

| Component | License Type | Compatibility |
|-----------|--------------|---------------|
| FastAPI | MIT | Compatible ✓ |
| SQLAlchemy | MIT | Compatible ✓ |
| React | MIT | Compatible ✓ |
| Ant Design | MIT | Compatible ✓ |

**Note**: External AI API services (OpenAI, Gemini, Claude) are accessed via network calls and are not included in the GPL licensing scope.

**Sources:** [LICENSE:345-405]()

---

## Warranty Disclaimer

MuMuAINovel is provided **without warranty** as explicitly stated in Sections 15 and 16 [LICENSE:589-619]():

### Key Points

1. **NO WARRANTY**: The software is provided "AS IS" [LICENSE:595-599]().
2. **NO LIABILITY**: Developers are not liable for damages [LICENSE:605-619]().
3. **NO GUARANTEE**: No guarantee of fitness for any purpose [LICENSE:595-599]().

**Sources:** [LICENSE:589-619]()

---

## How to Comply

### For End Users

1. No action required - use the software freely [LICENSE:154-158]().
2. Your generated content belongs to you [LICENSE:159-162]().

### For Distributors (Modified Versions)

**Checklist**:

- [ ] Include complete source code [LICENSE:245-250]()
- [ ] Include [LICENSE:1-675]() file
- [ ] Add copyright notices for your modifications [LICENSE:211-213]()
- [ ] Document all changes made [LICENSE:211-213]()
- [ ] License entire work under GPL v3 [LICENSE:222-228]()
- [ ] Do not add additional restrictions [LICENSE:388-405]()

**Sources:** [LICENSE:195-244](), [LICENSE:623-675]()

---


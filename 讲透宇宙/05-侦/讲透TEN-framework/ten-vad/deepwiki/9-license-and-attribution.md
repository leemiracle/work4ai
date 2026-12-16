<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · page 9 License and Attribution · fetched 2026-11-25 -->

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICES](NOTICES)

</details>



This document describes the licensing terms, usage restrictions, and third-party attributions for the TEN VAD project. It covers the base Apache License v2.0, additional conditions imposed by the copyright holder, and attributions for derived code from open source projects.

For information about building and distributing TEN VAD as part of your application, see [Building from Source](#7) and [Python Package Distribution](#7.4).

---

## License Structure Overview

TEN VAD is distributed under a dual-component licensing model: the Apache License v2.0 as the base license, with additional conditions that restrict certain competitive uses while permitting broad commercial and non-commercial deployment.

```mermaid
graph TB
    subgraph "TEN VAD Licensing Model"
        BASE["Apache License v2.0<br/>Base Permissions"]
        ADDITIONAL["Additional Conditions<br/>5 Restrictions"]
        COMBINED["Effective License<br/>Combined Terms"]
        
        BASE --> COMBINED
        ADDITIONAL --> COMBINED
    end
    
    subgraph "License Grants"
        REPRODUCE["Reproduce"]
        DERIVE["Prepare Derivative Works"]
        DISPLAY["Publicly Display/Perform"]
        SUBLICENSE["Sublicense"]
        DISTRIBUTE["Distribute"]
        DEPLOY["Deploy Applications"]
        
        COMBINED --> REPRODUCE
        COMBINED --> DERIVE
        COMBINED --> DISPLAY
        COMBINED --> SUBLICENSE
        COMBINED --> DISTRIBUTE
        COMBINED --> DEPLOY
    end
    
    subgraph "Restrictions"
        NO_COMPETE["No Competing with Agora"]
        DIRECT_USE["Direct End User Applications Only"]
        DERIVATIVES_BOUND["Derivative Works Remain Licensed"]
        
        ADDITIONAL --> NO_COMPETE
        ADDITIONAL --> DIRECT_USE
        ADDITIONAL --> DERIVATIVES_BOUND
    end
    
    COPYRIGHT["Copyright © 2025 Agora"]
    
    COPYRIGHT --> BASE
```

**License Components Explained**

| Component | Source | Key Terms |
|-----------|--------|-----------|
| Base License | Apache License v2.0 | Permissive open source license with patent grants and liability disclaimers |
| Additional Conditions | Agora-specific restrictions | 5 numbered conditions limiting competitive use and defining permitted deployments |
| Copyright Holder | Agora (2025) | Entity holding intellectual property rights to TEN VAD |

**Sources:** [LICENSE:1-48]()

---

## Apache License v2.0 Base Terms

TEN VAD is licensed under the Apache License v2.0, which grants you broad permissions to use, modify, and distribute the software, subject to the additional conditions described in subsequent sections.

### Standard Apache 2.0 Permissions

The Apache License v2.0 grants the following rights:

- **Use**: Right to use the software for any purpose
- **Modification**: Right to prepare derivative works
- **Distribution**: Right to distribute original or modified versions
- **Sublicensing**: Right to sublicense to others
- **Patent Grant**: Implicit patent license for contributions
- **Attribution**: Must include copyright notice and license text

### Apache 2.0 Disclaimer

The software is provided "AS IS" without warranties of any kind. The license includes standard liability disclaimers typical of open source software.

**Sources:** [LICENSE:31-41]()

---

## Additional Conditions and Restrictions

Beyond the Apache 2.0 base terms, TEN VAD includes five additional conditions that must be followed. These conditions are designed to prevent competitive use while enabling broad deployment in end-user applications.

### Condition 1: Non-Competition with Agora

```
You may not Deploy the ten-vad in a way that competes with Agora's 
offerings and/or that allows others to compete with Agora's offerings, 
including without limitation enabling any third party to develop or 
deploy Applications.
```

**Interpretation:**
- Cannot use TEN VAD to build competing products or services
- Cannot enable third parties to compete with Agora's offerings
- Applies to both direct competition and enabling infrastructure

**Sources:** [LICENSE:9-12]()

### Condition 2: Direct End User Deployment Only

```
You may Deploy the ten-vad solely to create and enable deployment 
of your Application(s) solely for your benefit and the benefit of your 
direct End Users.
```

**Key Restrictions:**
- Must deploy for your own application's end users
- Cannot provide TEN VAD as a service to other developers
- Cannot enable others to build their own applications using TEN VAD

**Optional Attribution:** You may include "Powered by ten-vad" in your application documentation.

**Sources:** [LICENSE:14-17]()

### Condition 3: Derivative Works Remain Licensed

```
Derivative Works of the ten-vad remain subject to this Open Source License.
```

Any modifications, extensions, or derivative works you create based on TEN VAD must remain under the same license terms (Apache 2.0 + additional conditions). This is similar to copyleft provisions but applies specifically to the additional conditions.

**Sources:** [LICENSE:19-20]()

### Condition 4: End Users Definition

```
"End Users" shall mean the end-users of your Application(s) who access 
the ten-vad solely to the extent necessary to access and use the 
Application(s) you create or deploy using ten-vad.
```

End users are defined as the final consumers of your application who interact with TEN VAD indirectly through your software, not developers building on top of TEN VAD.

**Sources:** [LICENSE:22-24]()

### Condition 5: Application Definition

```
"Application(s)" shall mean your software programs designed or developed 
by using the ten-vad or where deployment is enabled by the ten-vad.
```

Applications refer to software you create that incorporates TEN VAD functionality for end-user consumption.

**Sources:** [LICENSE:26-27]()

---

## Usage Decision Tree

The following diagram illustrates permitted and restricted uses of TEN VAD under the license terms:

```mermaid
graph TD
    START["Intended Use of TEN VAD"]
    
    Q1{"Does it compete with<br/>Agora's offerings?"}
    Q2{"Are you building an application<br/>for direct end users?"}
    Q3{"Are you enabling third parties<br/>to develop applications?"}
    Q4{"Will derivative works remain<br/>under same license?"}
    
    ALLOWED["✓ Permitted Use"]
    DENIED1["✗ Prohibited: Competition"]
    DENIED2["✗ Prohibited: Platform/Service"]
    DENIED3["✗ Prohibited: Licensing Violation"]
    
    START --> Q1
    Q1 -->|"Yes"| DENIED1
    Q1 -->|"No"| Q2
    Q2 -->|"No"| Q3
    Q2 -->|"Yes"| Q4
    Q3 -->|"Yes"| DENIED2
    Q3 -->|"No"| Q4
    Q4 -->|"No"| DENIED3
    Q4 -->|"Yes"| ALLOWED
```

**Permitted Use Cases:**
- Voice activity detection in conversational AI applications
- Real-time transcription services for end users
- Video conferencing applications with VAD functionality
- Speech-enabled IoT devices
- Mobile applications with voice interaction features

**Prohibited Use Cases:**
- Building a competing VAD-as-a-Service platform
- Reselling TEN VAD as part of a developer toolkit
- Enabling third-party developers to use TEN VAD in their applications
- Competing with Agora's real-time communication products

**Sources:** [LICENSE:1-48]()

---

## Third-Party Attributions

TEN VAD incorporates modified code from the LPCNet open source project. This section provides complete attribution and license information for third-party code.

### LPCNet Attribution Overview

```mermaid
graph LR
    subgraph "TEN VAD Codebase"
        TENVAD["TEN VAD Core<br/>Apache 2.0 + Conditions"]
        LPCNET_FILE["lpcnet_enc.c<br/>Modified from LPCNet"]
        
        TENVAD -.->|"Incorporates"| LPCNET_FILE
    end
    
    subgraph "LPCNet Project"
        UPSTREAM["LPCNet Source<br/>github.com/xiph/LPCNet"]
        BSD2["BSD-2-Clause License<br/>lpcnet_enc.c"]
        BSD3["BSD-3-Clause License<br/>Overall Project"]
        
        UPSTREAM --> BSD2
        UPSTREAM --> BSD3
    end
    
    subgraph "Copyright Holders"
        MOZILLA["Mozilla<br/>2017-2019"]
        VALIN["Jean-Marc Valin<br/>2007-2017"]
        XIPH["Xiph.Org Foundation<br/>2005-2017"]
        BORGERDING["Mark Borgerding<br/>2003-2004"]
        
        BSD2 --> MOZILLA
        BSD3 --> MOZILLA
        BSD3 --> VALIN
        BSD3 --> XIPH
        BSD3 --> BORGERDING
    end
    
    UPSTREAM -.->|"Source for"| LPCNET_FILE
```

**Sources:** [NOTICES:1-69]()

### LPCNet Component 1: lpcnet_enc.c (BSD-2-Clause)

**File Modified:** `lpcnet_enc.c`

**Source Project:** LPCNet (https://github.com/xiph/LPCNet)

**License:** BSD-2-Clause

**Copyright:** Copyright (c) 2017-2019 Mozilla

**License Terms Summary:**
- Redistribution permitted in source and binary forms with/without modification
- Must retain copyright notice, conditions, and disclaimer in source distributions
- Must reproduce copyright notice in documentation for binary distributions
- No warranty provided
- No liability for damages

**Sources:** [NOTICES:3-30]()

### LPCNet Component 2: Overall Project (BSD-3-Clause)

**Source Project:** LPCNet (https://github.com/xiph/LPCNet)

**License:** BSD-3-Clause

**Copyright Holders:**
- Copyright (c) 2017-2018, Mozilla
- Copyright (c) 2007-2017, Jean-Marc Valin
- Copyright (c) 2005-2017, Xiph.Org Foundation
- Copyright (c) 2003-2004, Mark Borgerding

**License Terms Summary:**
- Redistribution permitted in source and binary forms with/without modification
- Must retain copyright notice, conditions, and disclaimer
- Must reproduce copyright notice in documentation for binary distributions
- Cannot use names of copyright holders for endorsement without permission
- No warranty provided
- No liability for damages

**Sources:** [NOTICES:32-67]()

---

## License Comparison Table

| Aspect | TEN VAD License | LPCNet (BSD-2-Clause) | LPCNet (BSD-3-Clause) |
|--------|----------------|----------------------|----------------------|
| Base License | Apache 2.0 | BSD-2-Clause | BSD-3-Clause |
| Permissive | Yes (with restrictions) | Yes | Yes |
| Commercial Use | Allowed (non-competing) | Allowed | Allowed |
| Modification | Allowed | Allowed | Allowed |
| Distribution | Allowed | Allowed | Allowed |
| Patent Grant | Yes (Apache 2.0) | No | No |
| Copyleft | No (but derivatives must use same license) | No | No |
| Attribution Required | Yes | Yes | Yes |
| Endorsement Clause | No | No | Yes (cannot use names) |
| Competition Restriction | Yes | No | No |
| Platform Restriction | Yes (no enabling third parties) | No | No |

**Sources:** [LICENSE:1-48](), [NOTICES:1-69]()

---

## Code Attribution Map

The following diagram maps source files to their licensing origins and copyright holders:

```mermaid
graph TB
    subgraph "TEN VAD Source Tree"
        SRC_DIR["src/<br/>Core Implementation"]
        INCLUDE_DIR["include/<br/>Public Headers"]
        LPCNET_C["src/lpcnet_enc.c<br/>LPCNet Derived"]
        OTHER_SRC["Other Source Files<br/>Original TEN VAD Code"]
        
        SRC_DIR --> LPCNET_C
        SRC_DIR --> OTHER_SRC
    end
    
    subgraph "License Assignments"
        APACHE["Apache 2.0 + Conditions<br/>Agora © 2025"]
        BSD2["BSD-2-Clause<br/>Mozilla © 2017-2019"]
        BSD3["BSD-3-Clause<br/>Multiple © 2003-2019"]
        
        OTHER_SRC --> APACHE
        INCLUDE_DIR --> APACHE
        LPCNET_C --> BSD2
        LPCNET_C -.->|"Part of"| BSD3
    end
    
    subgraph "Distribution Requirements"
        MUST_INCLUDE_APACHE["Must include Apache 2.0 license<br/>and additional conditions"]
        MUST_INCLUDE_NOTICES["Must include NOTICES file<br/>for LPCNet attribution"]
        
        APACHE --> MUST_INCLUDE_APACHE
        BSD2 --> MUST_INCLUDE_NOTICES
        BSD3 --> MUST_INCLUDE_NOTICES
    end
```

**File-Level Attribution Requirements:**

| File Path | License | Copyright | Attribution Required |
|-----------|---------|-----------|---------------------|
| `src/lpcnet_enc.c` | BSD-2-Clause | Mozilla (2017-2019) | Yes - see NOTICES |
| All other source files | Apache 2.0 + Conditions | Agora (2025) | Yes - see LICENSE |
| `include/*.h` | Apache 2.0 + Conditions | Agora (2025) | Yes - see LICENSE |

**Sources:** [NOTICES:3-30](), [LICENSE:29-48]()

---

## Compliance Requirements for Distribution

When distributing TEN VAD or applications incorporating it, you must comply with the following requirements:

### Required Files in Distributions

```mermaid
graph LR
    subgraph "Your Application Distribution"
        APP["Application Binary/Source"]
        LICENSE_FILE["LICENSE file<br/>Apache 2.0 + Conditions"]
        NOTICES_FILE["NOTICES file<br/>LPCNet Attribution"]
        COPYRIGHT["Copyright Notice<br/>© 2025 Agora"]
        
        APP --> LICENSE_FILE
        APP --> NOTICES_FILE
        APP --> COPYRIGHT
    end
    
    subgraph "Compliance Checklist"
        C1["✓ Include LICENSE file"]
        C2["✓ Include NOTICES file"]
        C3["✓ Retain copyright notices"]
        C4["✓ Not competing with Agora"]
        C5["✓ Direct end user deployment"]
        C6["✓ Derivatives use same license"]
    end
    
    LICENSE_FILE --> C1
    NOTICES_FILE --> C2
    COPYRIGHT --> C3
```

### Distribution Checklist

**Legal Files:**
- [ ] Include complete LICENSE file with Apache 2.0 text and all 5 additional conditions
- [ ] Include NOTICES file with LPCNet BSD license text and copyright holders
- [ ] Retain all copyright notices (Agora, Mozilla, Jean-Marc Valin, Xiph.Org, Mark Borgerding)

**Compliance Verification:**
- [ ] Confirm use does not compete with Agora's offerings
- [ ] Confirm deployment is for direct end users only (not enabling third-party developers)
- [ ] Confirm derivative works remain under the same license terms
- [ ] Confirm End Users definition applies to your use case
- [ ] Confirm Applications definition matches your deployment model

**Optional Attribution:**
- [ ] Consider including "Powered by ten-vad" in application documentation ([LICENSE:17]())

**Sources:** [LICENSE:1-48](), [NOTICES:1-69]()

---

## Frequently Asked Questions

### Can I use TEN VAD in a commercial product?

Yes, as long as your product does not compete with Agora's offerings and you deploy it for your direct end users (not as a platform for other developers).

### Can I modify TEN VAD?

Yes, you can create derivative works, but they must remain under the same license (Apache 2.0 + additional conditions).

### Can I distribute TEN VAD as part of a developer SDK?

No, the additional conditions prohibit enabling third parties to develop or deploy applications using TEN VAD.

### Do I need to release my application source code?

No, neither Apache 2.0 nor the additional conditions require source code disclosure. You must only include the LICENSE and NOTICES files.

### What about the LPCNet code?

The BSD-2-Clause and BSD-3-Clause licenses for LPCNet code (`lpcnet_enc.c`) are permissive and only require attribution. You must include the NOTICES file in distributions.

### How do I know if my use competes with Agora?

If you are building real-time communication infrastructure, developer platforms, or services similar to Agora's offerings, consult legal counsel or contact Agora directly.

**Sources:** [LICENSE:1-48](), [NOTICES:1-69]()

---

## Reference Links

| Resource | Location | Purpose |
|----------|----------|---------|
| Full License Text | [LICENSE:1-48]() | Complete Apache 2.0 + additional conditions |
| Third-Party Attributions | [NOTICES:1-69]() | LPCNet BSD license details |
| Apache License v2.0 | http://www.apache.org/licenses/LICENSE-2.0 | Official Apache 2.0 license text |
| LPCNet Project | https://github.com/xiph/LPCNet | Source of derived code |

**Sources:** [LICENSE:34-35](), [NOTICES:4](), [NOTICES:33]()
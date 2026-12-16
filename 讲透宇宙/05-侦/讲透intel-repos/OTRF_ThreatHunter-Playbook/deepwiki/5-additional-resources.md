<!-- source: DeepWiki mcp.deepwiki.com · repo OTRF/ThreatHunter-Playbook · page 5 Additional Resources · fetched 2026-11-19 -->

# Additional Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [resources/README.md](resources/README.md)
- [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf](resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf)
- [resources/papers/20170612_Detecting_LM.pdf](resources/papers/20170612_Detecting_LM.pdf)
- [resources/papers/Network_Profiling_Using_Flow.pdf](resources/papers/Network_Profiling_Using_Flow.pdf)
- [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf](resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf)
- [resources/papers/advanced-threat-detection-and-response-tech-brief.pdf](resources/papers/advanced-threat-detection-and-response-tech-brief.pdf)
- [resources/papers/revoke-obfuscation-report.pdf](resources/papers/revoke-obfuscation-report.pdf)
- [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf](resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf)

</details>



This page compiles valuable supplementary materials provided by the Threat Hunter Playbook project to enhance the capabilities of security professionals. These resources serve as extensions to the core playbook content, offering tools, research papers, blog posts, and presentations that can be used alongside the interactive notebooks and guided hunts.

## Resource Types and Integration

The following diagram illustrates how different types of resources support the threat hunting lifecycle and integrate with the ThreatHunter-Playbook components:

```mermaid
flowchart TD
    subgraph "Resource Categories"
        Tools["Tools & Frameworks"]
        Papers["Papers & Research"]
        Blogs["Blog Posts"]
        Presentations["Presentations"]
    end

    subgraph "Hunting Lifecycle"
        Preparation["Preparation"]
        Detection["Detection Development"]
        Hunting["Hunting Execution"]
        Analysis["Analysis & Validation"]
        Response["Response"]
    end

    subgraph "ThreatHunter-Playbook Integration"
        KnowledgeLibrary["Knowledge Library"]
        GuidedHunts["Guided Hunts"]
        DetectionLogic["Detection Logic"]
        PreHunt["Pre-Hunt Activities"]
    end

    Tools -->|"Supports"| Preparation
    Tools -->|"Enhances"| Detection
    Tools -->|"Automates"| Hunting
    Tools -->|"Integrates with"| DetectionLogic
    
    Papers -->|"Informs"| Preparation
    Papers -->|"Expands"| KnowledgeLibrary
    Papers -->|"Provides context for"| GuidedHunts
    
    Blogs -->|"Shares techniques"| Detection
    Blogs -->|"Enhances"| Analysis
    Blogs -->|"Supplements"| KnowledgeLibrary
    
    Presentations -->|"Demonstrates"| Hunting
    Presentations -->|"Communicates"| Analysis
    Presentations -->|"Complements"| PreHunt
```

Sources: [resources/README.md:1-22](), [README.md:1-33]()

## Tools and Frameworks

The Threat Hunter Playbook community has compiled a collection of tools and frameworks specifically designed for threat hunting activities. These tools help automate analysis, focus review efforts, and enhance detection capabilities.

| Tool | Description | Author |
|------|-------------|--------|
| Hunter | A threat hunting/data analysis environment based on Python, Pandas, PySpark and Jupyter Notebook | David Bianco |
| Clearcut | Uses machine learning to help focus on log entries that need manual review | David Bianco |
| Assimilate | Python scripts using Naïve Bayes algorithm to find potential malicious activity in HTTP headers | Soinull |
| Appcompatprocessor | Efficiently processes and analyzes ShimCache and AmCache data at scale for enterprise-wide hunting | Matias Bevilacqua |
| Get-InjectedThreat | PowerShell tool using PSReflect for automated memory analysis across systems | Jared Catkinson & Dez |
| ACE | Automated Collection and Enrichment platform for collecting and enriching data from many endpoints | Jared Catkinson & Rob Winchester |
| NOAH | Agentless open source Incident Response framework based on PowerShell | P.A. Braeken |
| Invoke-ATTACKAPI | PowerShell script to interact with the MITRE ATT&CK Framework via its API | Roberto Rodriguez |
| Get-ClrReflection | Scans processes for executables in memory regions that are not associated with files on disk | Dez |
| Atomic-Red-Team | Small and portable detection tests mapped to MITRE ATT&CK Framework | Red Canary |

Sources: [resources/README.md:9-22]()

## Tool Relationship with Detection Logic

This diagram illustrates how the tools and frameworks relate to the detection logic components in the ThreatHunter-Playbook:

```mermaid
graph TD
    subgraph "Detection Tools"
        Hunter["Hunter - Python Data Analysis Environment"]
        Clearcut["Clearcut - ML for Log Analysis"]
        Assimilate["Assimilate - HTTP Header Analysis"]
        GetInjected["Get-InjectedThreat - Memory Analysis"]
        ACE["ACE - Automated Collection & Enrichment"]
        ART["Atomic-Red-Team - Detection Tests"]
    end

    subgraph "MITRE Integration"
        InvokeATTACK["Invoke-ATTACKAPI - ATT&CK Integration"]
        ATTCK["MITRE ATT&CK Framework"]
    end

    subgraph "Data Collection & Enrichment"
        NOAH["NOAH - Agentless IR Framework"]
        Appcompat["Appcompatprocessor - ShimCache Analysis"]
        ClrReflection["Get-ClrReflection - Memory Scanner"]
    end

    subgraph "ThreatHunterPlaybook"
        JupyterNotebooks["Interactive Notebooks"]
        SecurityDatasets["Security Datasets"]
        DetectionLogic["Detection Logic"]
    end

    Hunter -->|"Powers"| JupyterNotebooks
    Clearcut -->|"Prioritizes"| DetectionLogic
    Assimilate -->|"Feeds"| DetectionLogic
    GetInjected -->|"Enhances"| DetectionLogic
    ART -->|"Validates"| DetectionLogic
    
    NOAH -->|"Collects from"| SecurityDatasets
    Appcompat -->|"Processes"| SecurityDatasets
    ClrReflection -->|"Feeds"| SecurityDatasets
    
    InvokeATTACK -->|"Queries"| ATTCK
    ATTCK -->|"Categorizes"| DetectionLogic
    
    ACE -->|"Automates"| SecurityDatasets
```

Sources: [resources/README.md:9-22](), [README.md:11-20]()

## Papers and Research

These research papers provide in-depth analysis and methodologies that support threat hunting activities:

| Paper | Description | Author |
|-------|-------------|--------|
| [Subverting Trust in Windows](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf) | Examines trust relationships within Windows and how they can be subverted | Matt Graeber |
| [Revoke-Obfuscation: PowerShell Obfuscation Detection (And Evasion) Using Science](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/papers/revoke-obfuscation-report.pdf) | Techniques for detecting and evading PowerShell obfuscation | Daniel Bohannon & Lee Holmes |
| [Finding Cyber Threats With ATT&CK-Based Analytics](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/papers/16-3713-finding-cyber-threats%20with%20att%26ck-based-analytics.pdf) | Methodology for using MITRE ATT&CK framework to identify relevant defensive sensors and build analytics | MITRE |
| [Advanced Threat Detection And Response](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/papers/advanced-threat-detection-and-response-tech-brief.pdf) | Using Splunk software to defend against advanced threats | Splunk |
| [Network Profiling Using Flow](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/papers/Network_Profiling_Using_Flow.pdf) | Step-by-step guide for profiling networks using netflow data | SEI |
| [Detecting Lateral Movement through Tracking Event Logs](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/papers/20170612_Detecting_LM.pdf) | Research into what logs are left by attacker tools and what settings are needed for evidence collection | JPCERT/CC |

Sources: [resources/README.md:24-33](), [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf:1-100](), [resources/papers/revoke-obfuscation-report.pdf:1-100](), [resources/papers/Network_Profiling_Using_Flow.pdf:1-100](), [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf:1-100]()

## Blog Posts

These blog posts provide practical threat hunting techniques, methodologies, and insights:

| Blog Post | Description | Author |
|-----------|-------------|--------|
| [How Hot is your Hunt Team?](https://cyberwardog.blogspot.com/2017/07/how-hot-is-your-hunt-team.html) | Using MITRE ATT&CK framework as a heat map to measure Hunt Team effectiveness | Roberto Rodriguez |
| [Host-based Threat Modeling & Indicator Design](https://posts.specterops.io/host-based-threat-modeling-indicator-design-a9dbbb53d5ea) | Methodology for threat modeling and designing defensive indicators | Jared Atkinson |
| [Hunting in Memory](https://www.endgame.com/blog/technical-blog/hunting-memory) | Low-noise approach to hunting for adversaries hiding in memory | Dez |
| [Hunting For In-Memory .NET Attacks](https://www.endgame.com/blog/technical-blog/hunting-memory-net-attacks) | Investigation of .NET-based in-memory techniques used to evade detection | Dez |
| [Building Operational Threat Hunting Models](https://happythreathunting.blogspot.com/2017/08/building-operational-threat-hunting.html) | 5 Threat Hunting Models to frame discussions about threat hunting programs | Andrew Tsonchev |
| [How to Use Windows API Knowledge to Be a Better Defender](https://www.redcanary.com/blog/windows-technical-deep-dive/) | How understanding Windows API can improve event analysis and malware analysis skills | B.J. Sarma |
| [Thoughts on Host-based Detection Techniques](https://posts.specterops.io/thoughts-on-host-based-detection-techniques-21d9c97082ce) | Three different concepts used to describe detections | Jared Atkinson |
| [What's in a name? TTPs in InfoSec](https://posts.specterops.io/whats-in-a-name-ttps-in-info-sec-14f24480ddcc) | Definition and explanation of Tactics, Techniques, and Procedures | Rob Winchester |

Sources: [resources/README.md:35-47]()

## Presentations

These presentations provide valuable insights, methodologies, and practical examples for threat hunting:

| Presentation | Description | Speaker | Resource |
|--------------|-------------|---------|----------|
| Revoke-Obfuscation: PowerShell Obfuscation Detection (And Evasion) Using Science | Industry research collaboration on PowerShell obfuscation detection | Daniel Bohannon & Lee Holmes | [Video](https://www.youtube.com/watch?v=x97ejtv56xw) |
| Building A Successful Internal Adversarial Simulation Team | Guidance on creating an effective red team | Chris Gates & Jared Haight | [Video](https://www.youtube.com/watch?v=Q5Fu6AvXi_A&feature=youtu.be) |
| Go to Hunt Then Sleep | Where to start with threat hunting | David Bianco | [Slides](https://speakerdeck.com/davidjbianco/go-to-hunt-then-sleep) |
| Advanced Incident Detection and Threat Hunting using Sysmon and Splunk | Introduction to Sysmon and threat hunting examples | Tom Ueltschi | [Slides](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf) |
| Hunting for Memory-Resident Malware | Techniques for detecting memory-resident threats | Dez | [Video](http://www.irongeek.com/i.php?page=videos/derbycon7/s21-hunting-for-memory-resident-malware-joe-desimone) |
| Blue Team Keeping Tempo with Offense | Building defensive strategies that assume as little as possible | Keith McCammon & Casey Smith | [Video](http://www.irongeek.com/i.php?page=videos/derbycon7/t409-blue-team-keeping-tempo-with-offense-casey-smith-keith-mccammon) |
| Detecting the Elusive. AD Threat Hunting | Active Directory threat hunting techniques | Sean Metcalf | [Video](https://www.youtube.com/watch?v=9Uo7V9OUaUw&feature=youtu.be) |
| Purpose Driven Hunt: What do I do with all this data? | Hunt hypothesis generation to guide targeted collection and analysis | Jared Atkinson & Rob Winchester | [Video](http://www.irongeek.com/i.php?page=videos/derbycon7/t304-purpose-driven-hunt-what-do-i-do-with-all-this-data-jared-atkinson-robby-winchester) |
| Windows Event Logs -- Zero 2 Hero | Logging, consuming, and analyzing Windows Event Logs | Nate Guagenti & Adam Swan | [Video](http://www.irongeek.com/i.php?page=videos/derbycon7/t317-windows-event-logs-zero-2-hero-nate-guagenti-adam-swan) |
| Tracing Adversaries: Detecting Attacks with ETW | Operationalizing ETW to combat intrusion methodologies | Matt Hastings & Dave Hull | [Video](http://www.irongeek.com/i.php?page=videos/derbycon7/s25-tracing-adversaries-detecting-attacks-with-etw-matt-hastings-dave-hull) |

Sources: [resources/README.md:48-62](), [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf:1-100]()

## Resource Usage in Threat Hunting Workflow

The following diagram illustrates how these various resources can be utilized within a typical threat hunting workflow:

```mermaid
graph TD
    subgraph "Preparation Phase"
        HP1["Hypothesis Generation"]
        HP2["Data Source Identification"]
        HP3["Tool Selection"]
    end
    
    subgraph "Execution Phase"
        HE1["Data Collection"]
        HE2["Detection Implementation"]
        HE3["Analysis"]
        HE4["Validation"]
    end
    
    subgraph "Documentation Phase"
        HD1["Documentation"]
        HD2["Knowledge Sharing"]
        HD3["Process Improvement"]
    end
    
    subgraph "Resources"
        Papers["Research Papers"]
        Tools["Tools & Frameworks"]
        Blogs["Blog Posts"]
        Pres["Presentations"]
    end

    Papers -->|"Provides theoretical foundation"| HP1
    Papers -->|"Identifies relevant data sources"| HP2
    
    Tools -->|"Supports"| HP3
    Tools -->|"Automates"| HE1
    Tools -->|"Enhances"| HE2
    
    Blogs -->|"Shares practical techniques"| HE2
    Blogs -->|"Provides analysis methodologies"| HE3
    
    Pres -->|"Demonstrates methods"| HE3
    Pres -->|"Shows validation techniques"| HE4
    
    Papers -.->|"Documents findings"| HD1
    Blogs -.->|"Shares knowledge"| HD2
    Pres -.->|"Improves processes"| HD3
    
    HD3 -->|"Feeds back into"| HP1
```

Sources: [resources/README.md:1-62](), [README.md:11-20]()

## Contributing New Resources

The Threat Hunter Playbook is an open-source, community-driven project that welcomes contributions of additional resources. If you have tools, papers, blog posts, or presentations that would benefit threat hunters, consider contributing them to the repository.

To contribute new resources:

1. Fork the [ThreatHunter-Playbook repository](https://github.com/OTRF/ThreatHunter-Playbook)
2. Add your resource to the appropriate section in the `resources/README.md` file
3. Submit a pull request with a brief description of the resource you're adding

For more detailed information on contributing to the project, please see [Contributing to the Playbook](#6).

Sources: [README.md:22-33](), [LICENSE:1-22]()

---


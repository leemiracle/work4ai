<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei-templates · page 6 Specialized Template Categories · fetched 2026-11-19 -->

# Specialized Template Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml](cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml)
- [cloud/kubernetes/security-compliance/k8s-apiserver-token-auth-file.yaml](cloud/kubernetes/security-compliance/k8s-apiserver-token-auth-file.yaml)
- [dns/azure-takeover-detection.yaml](dns/azure-takeover-detection.yaml)
- [dns/detect-dangling-cname.yaml](dns/detect-dangling-cname.yaml)
- [dns/dmarc-detect.yaml](dns/dmarc-detect.yaml)
- [dns/dns-rebinding.yaml](dns/dns-rebinding.yaml)
- [dns/dns-saas-service-detection.yaml](dns/dns-saas-service-detection.yaml)
- [dns/dns-waf-detect.yaml](dns/dns-waf-detect.yaml)
- [dns/dnssec-detection.yaml](dns/dnssec-detection.yaml)
- [dns/ec2-detection.yaml](dns/ec2-detection.yaml)
- [dns/elasticbeanstalk-takeover.yaml](dns/elasticbeanstalk-takeover.yaml)
- [dns/mx-fingerprint.yaml](dns/mx-fingerprint.yaml)
- [dns/mx-service-detector.yaml](dns/mx-service-detector.yaml)
- [dns/nameserver-fingerprint.yaml](dns/nameserver-fingerprint.yaml)
- [dns/ptr-fingerprint.yaml](dns/ptr-fingerprint.yaml)
- [dns/servfail-refused-hosts.yaml](dns/servfail-refused-hosts.yaml)
- [dns/spoofable-spf-records-ptr.yaml](dns/spoofable-spf-records-ptr.yaml)
- [dns/txt-fingerprint.yaml](dns/txt-fingerprint.yaml)
- [dns/worksites-detection.yaml](dns/worksites-detection.yaml)
- [file/android/adb-backup-enabled.yaml](file/android/adb-backup-enabled.yaml)
- [file/android/content-scheme.yaml](file/android/content-scheme.yaml)
- [file/android/debug-enabled.yaml](file/android/debug-enabled.yaml)
- [headless/dvwa-headless-automatic-login.yaml](headless/dvwa-headless-automatic-login.yaml)
- [headless/extract-urls.yaml](headless/extract-urls.yaml)
- [headless/headless-open-redirect.yaml](headless/headless-open-redirect.yaml)
- [headless/postmessage-outgoing-tracker.yaml](headless/postmessage-outgoing-tracker.yaml)
- [headless/postmessage-tracker.yaml](headless/postmessage-tracker.yaml)
- [headless/prototype-pollution-check.yaml](headless/prototype-pollution-check.yaml)
- [headless/screenshot.yaml](headless/screenshot.yaml)
- [headless/technologies/js-libraries-detect.yaml](headless/technologies/js-libraries-detect.yaml)
- [headless/technologies/sap-spartacus.yaml](headless/technologies/sap-spartacus.yaml)
- [headless/window-name-domxss.yaml](headless/window-name-domxss.yaml)
- [http/cves/2021/CVE-2021-30116.yaml](http/cves/2021/CVE-2021-30116.yaml)
- [http/cves/2021/CVE-2021-42063.yaml](http/cves/2021/CVE-2021-42063.yaml)
- [http/cves/2022/CVE-2022-36553.yaml](http/cves/2022/CVE-2022-36553.yaml)
- [http/cves/2022/CVE-2022-48323.yaml](http/cves/2022/CVE-2022-48323.yaml)
- [http/cves/2023/CVE-2023-0297.yaml](http/cves/2023/CVE-2023-0297.yaml)
- [http/cves/2023/CVE-2023-0669.yaml](http/cves/2023/CVE-2023-0669.yaml)
- [http/cves/2023/CVE-2023-3519.yaml](http/cves/2023/CVE-2023-3519.yaml)
- [http/cves/2023/CVE-2023-43654.yaml](http/cves/2023/CVE-2023-43654.yaml)
- [http/cves/2023/CVE-2023-47211.yaml](http/cves/2023/CVE-2023-47211.yaml)
- [http/cves/2023/CVE-2023-6275.yaml](http/cves/2023/CVE-2023-6275.yaml)
- [http/cves/2023/CVE-2023-6655.yaml](http/cves/2023/CVE-2023-6655.yaml)
- [http/cves/2024/CVE-2024-0204.yaml](http/cves/2024/CVE-2024-0204.yaml)
- [http/cves/2024/CVE-2024-13979.yaml](http/cves/2024/CVE-2024-13979.yaml)
- [http/cves/2024/CVE-2024-1709.yaml](http/cves/2024/CVE-2024-1709.yaml)
- [http/cves/2024/CVE-2024-21644.yaml](http/cves/2024/CVE-2024-21644.yaml)
- [http/cves/2024/CVE-2024-28397.yaml](http/cves/2024/CVE-2024-28397.yaml)
- [http/cves/2024/CVE-2024-8503.yaml](http/cves/2024/CVE-2024-8503.yaml)
- [http/cves/2025/CVE-2025-11750.yaml](http/cves/2025/CVE-2025-11750.yaml)
- [http/cves/2025/CVE-2025-34038.yaml](http/cves/2025/CVE-2025-34038.yaml)
- [http/cves/2025/CVE-2025-53770.yaml](http/cves/2025/CVE-2025-53770.yaml)
- [http/cves/2025/CVE-2025-53771.yaml](http/cves/2025/CVE-2025-53771.yaml)
- [http/cves/2025/CVE-2025-8943.yaml](http/cves/2025/CVE-2025-8943.yaml)
- [http/exposed-panels/connectwise-panel.yaml](http/exposed-panels/connectwise-panel.yaml)
- [http/exposed-panels/craftercms-panel.yaml](http/exposed-panels/craftercms-panel.yaml)
- [http/exposed-panels/matomo-panel.yaml](http/exposed-panels/matomo-panel.yaml)
- [http/exposed-panels/open-web-analytics-panel.yaml](http/exposed-panels/open-web-analytics-panel.yaml)
- [http/misconfiguration/installer/moosocial-installer.yaml](http/misconfiguration/installer/moosocial-installer.yaml)
- [http/technologies/adfs-detect.yaml](http/technologies/adfs-detect.yaml)
- [http/technologies/torchserve-detect.yaml](http/technologies/torchserve-detect.yaml)

</details>



This section provides a high-level overview of the specialized template categories within the nuclei-templates repository that are not covered in other dedicated sections. These categories address specific security concerns and techniques across various domains including cloud infrastructure, local systems, dynamic application security testing (DAST), DNS/SSL threat detection, open-source intelligence (OSINT), token validation, and scan profile configurations.

Each specialized category leverages unique template engines, protocols, or detection methodologies to deliver focused and highly effective security scanning capabilities. For comprehensive technical details, parameters, and usage examples, refer to each linked child page where these categories are explored in depth.

---

## Cloud Security Templates

Cloud security templates cover over 660 distinct detection rules spanning major cloud service providers such as AWS, Azure, Google Cloud Platform (GCP), Alibaba Cloud, as well as Kubernetes clusters. These templates use a code-based engine that executes cloud-native CLI commands (e.g., `aws cli`, `kubectl`, `gcloud`) to interact with cloud APIs, enabling action-based compliance checks rather than simple HTTP probing.

Key security assurance areas include critical compliance verifications like IMDSv2 enforcement, encryption status, Identity and Access Management (IAM) policies, and network segmentation policies. The multi-provider support and modular design allow these templates to be composable and effective across hybrid or multi-cloud environments.

For details, see [Cloud Security Templates](#6.1).

---

## Local System Audit and Privilege Escalation

This category comprises templates designed for local system security auditing across Linux, Windows, and macOS platforms. The templates utilize code-based engines to execute shell scripts such as Bash or PowerShell, enabling runtime environment inspection and privilege escalation detection.

Compliance frameworks like CIS (Center for Internet Security) and KISA (Korea Internet & Security Agency) are supported, which guide the audit logic and policy checks. Additionally, file-based audit templates check configuration files on network devices and appliances from vendors like Cisco, pfSense, and FortiGate, broadening the auditing scope to network infrastructure security.

For details, see [Local System Audit and Privilege Escalation](#6.2).

---

## DAST, DNS, and SSL Templates

The Dynamic Application Security Testing (DAST) templates specialize in fuzzing and probing web applications for a broad spectrum of vulnerabilities such as Cross-Site Scripting (XSS), SQL Injection (SQLi), Server-Side Template Injection (SSTI), Server-Side Request Forgery (SSRF), and Local File Inclusion (LFI). Separate AI security testing templates target attacks like prompt injection and safety bypass scenarios.

DNS-focused templates enable subdomain takeover detection and SaaS service reconnaissance by analyzing DNS records such as CNAMEs and MX entries. SSL/TLS templates provide certificate validation capabilities, including checks for expired, self-signed, or vulnerable encryption protocols, enhancing the detection of cryptographic weaknesses.

For details, see [DAST, DNS, and SSL Templates](#6.3).

---

## OSINT, Token Spray, and Scan Profiles

OSINT templates support user enumeration and phishing detection with hundreds of pre-built templates focused on social media platforms, email platforms, and online services. Token spray templates validate over 240+ API keys and tokens across major cloud and SaaS providers, identifying leaked or weak credentials.

The scan profiles system encapsulates predefined YAML files that configure targeted scanning workflows for diverse goals such as vulnerability discovery (`recommended.yml`), key exposure (`kev.yml`), and compliance enforcement (`compliance.yml`). These profiles unify multiple template categories into cohesive scanning strategies adaptable to different operational needs.

For details, see [OSINT, Token Spray, and Scan Profiles](#6.4).

---

## Diagram: Specialized Categories to Key Template Engines

```mermaid
graph TD
  NATURAL_LANG_SPACE[("Natural Language Security Domains")]
  CODE_ENTITY_SPACE[("Template Engine & Code Entities")]

  NATURAL_LANG_SPACE -->|Cloud APIs| CODE_ENTITY_SPACE["cloud/kubernetes/ security-compliance/*.yaml"]
  NATURAL_LANG_SPACE -->|Local Audit Scripts| CODE_ENTITY_SPACE["local/audit/bash-ps-templates/*.yaml"]
  NATURAL_LANG_SPACE -->|DAST Fuzzing| CODE_ENTITY_SPACE["http/dast/*.yaml"]
  NATURAL_LANG_SPACE -->|DNS & SSL Checks| CODE_ENTITY_SPACE["dns/*.yaml"]
  NATURAL_LANG_SPACE -->|OSINT & Tokens| CODE_ENTITY_SPACE["osint/*.yaml","token-spray/*.yaml"]
  NATURAL_LANG_SPACE -->|Scan Profiles| CODE_ENTITY_SPACE["profiles/*.yml"]
```

---

## Relation Overview: Specialized Categories Within the Repository Structure

```mermaid
graph LR
  S1["Specialized Template Categories (Section 6)"]
  S1 --> CS["6.1 Cloud Security Templates"]
  S1 --> LA["6.2 Local System Audit & Privilege Escalation"]
  S1 --> DAST["6.3 DAST, DNS, and SSL Templates"]
  S1 --> OSINT["6.4 OSINT, Token Spray, and Scan Profiles"]

  CS --> CSEC["Cloud APIs via aws cli, kubectl, gcloud"]
  LA --> LSCRIPT["Bash/PowerShell Engines, CIS & KISA Frameworks"]
  DAST --> DASTFUZZ["Web Vulnerability Fuzzing, AI Security Testing"]
  DAST --> DNSCHECK["DNS Subdomain and SaaS Detection"]
  DAST --> SSLVALID["SSL/TLS Validation Templates"]
  OSINT --> OSINTENUM["User Enumeration, Phishing Templates"]
  OSINT --> TOKSPRAY["API Token Validation Templates"]
  OSINT --> SCANPROF["Predefined Scan Profiles YAML Configs"]
```

---

## Summary

The specialized template categories enrich the nuclei-templates repository with focused scanning capabilities addressing complex and evolving security domains. By modularizing these categories, the repository supports tailored workflows integrating cloud compliance, OS system auditing, application fuzzing, DNS/SSL inspection, and threat intelligence token validations.

Navigating through these categories with their respective child pages will provide thorough operational insights and technical guidance for effective usage and contribution.

---

## Child Page References

- [Cloud Security Templates](#6.1)
- [Local System Audit and Privilege Escalation](#6.2)
- [DAST, DNS, and SSL Templates](#6.3)
- [OSINT, Token Spray, and Scan Profiles](#6.4)

---

**Sources:**   
- `cloud/kubernetes/security-compliance/k8s-apiserver-anonymous-access.yaml` (cloud engine examples)  
- `dns/azure-takeover-detection.yaml` (DNS takeover template)  
- `dns/dns-saas-service-detection.yaml` (DNS SaaS service detection)  
- `dns/mx-service-detector.yaml` (MX email service detection)  
- `headless/prototype-pollution-check.yaml` (DAST fuzzing example)  
- `http/cves/`* (vulnerability detection templates illustrating DAST applications)

---


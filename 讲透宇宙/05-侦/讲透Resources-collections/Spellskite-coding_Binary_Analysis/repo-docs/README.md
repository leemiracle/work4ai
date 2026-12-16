# Malware Analysis & CTI Reports

A collection of independent malware analysis write-ups covering well-known offensive-security
tools, commodity malware families, and a handful of "is this actually malicious?" investigations
on ambiguous or bundled binaries.

Every report follows the same methodology and structure:

1. **Threat intelligence** — hashing, VirusTotal / Hybrid Analysis triage, sandbox telemetry
   (network activity, process trees, registry behaviour, MITRE ATT&CK mapping where available).
2. **Static analysis** — file typing, packer/protector identification (Detect It Easy), entropy,
   import table review, string extraction.
3. **Reverse engineering** — manual disassembly / decompilation (Ghidra, radare2, objdump), with
   annotated screenshots of the actual analysis session and a plain-language explanation of what
   each function or code block does.
4. **Verdict** — a clear, evidence-backed conclusion (malicious / benign / suspicious), including
   false-positive investigations where the initial detection did not hold up.

All screenshots are taken directly from the analyst's own working sessions (VirusTotal, Hybrid
Analysis, Detect It Easy, Ghidra, radare2, terminal output) and are captioned as evidence for the
specific claim they support. No finding in these reports is invented — every hash, IOC, function
name, and address comes from the original investigation.

## Reports

| Report | Verdict | Summary |
|---|---|---|
| [Mimikatz](reports/Mimikatz.pdf) | Malicious / dual-use | Credential-dumping tool — dynamic API dispatch engine behind `sekurlsa::*` and friends |
| [Meterpreter](reports/Meterpreter.pdf) | Malicious | Metasploit `reverse_tcp` stager — PEB walking, ROR13 API hashing, in-memory second-stage execution |
| [RedLine Stealer](reports/RedLine_Stealer.pdf) | Malicious | Multi-stage loader reconstructing its payload through COM/OLE Automation structures |
| [BlackLotus](reports/BlackLotus.pdf) | Malicious | UEFI bootkit — custom PE-parsing API resolver with a proprietary hashing scheme |
| [Webplayer.exe](reports/Webplayer.pdf) | Malicious | UPX-packed AutoIt loader deploying a keylogger/stealer via process hollowing |
| [TheFatRat payload](reports/TheFatRat_Payload.pdf) | Malicious | UPX-packed, heavily obfuscated backdoor generated from an older TheFatRat module |
| [RealPlayer downloader](reports/RealPlayer_Downloader.pdf) | Malicious | MFC-based backdoor/keylogger disguised as a software download |
| [veetle-0.9.19](reports/Veetle-0.9.19.pdf) | Suspicious | Legitimate P2P client bundled with an unrelated, credential-access-capable loader |
| [la_meuh.exe](reports/La_Meuh.pdf) | Benign (false positive) | Author's own `winget` GUI wrapper, cleared after full static + RE investigation |
| [X17-75061.exe](reports/X17-75061.pdf) | Benign (false positive) | ~1 GB unidentified binary, confirmed as a legitimate Office 2010 SP1 (FR) installer |

## Repository structure

```
reports/    All reports (PDF), one file per sample analysed
```

## Tooling used across these reports

- **Triage / threat intel:** VirusTotal, Hybrid Analysis
- **Static analysis:** Detect It Easy (DIE), `file`, `objdump`, `strings`, `binwalk`, entropy analysis
- **Reverse engineering:** Ghidra, radare2 / rabin2
- **Environment:** Kali Linux

## About the analyst

These reports are written by a Security Engineer / CTI & DFIR Analyst currently working in a
purple team role at a cybersecurity company, previously on the SOC/blue team side of the same
organisation. Relevant certifications: Blue Team Level 1, Security Analyst Level 1, Certified
CyberDefender Level 1, Security+, Network+, Pentester (M2i), Security 101, Tosa DigComp,
Administrateur réseau (FormIP), Permis d'OSINT (Oscar Zulu Crew).

## Disclaimer

These reports are shared for educational and portfolio purposes. No live malware samples are
included in this repository — only analysis write-ups, extracted indicators, and screenshots of
the analysis process.

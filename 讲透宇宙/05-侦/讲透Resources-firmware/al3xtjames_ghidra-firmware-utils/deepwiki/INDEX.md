# DeepWiki 索引 — al3xtjames/ghidra-firmware-utils

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 23 页 · 全文 164497 字符

- [1 Overview](1-overview.md)
  - [1.1 Installation and Usage](1.1-installation-and-usage.md)
  - [1.2 Module Layout and Ghidra Integration Points](1.2-module-layout-and-ghidra-integration-points.md)
- [2 Firmware Container File Systems](2-firmware-container-file-systems.md)
  - [2.1 Intel Flash Descriptor (IFD)](2.1-intel-flash-descriptor-ifd.md)
  - [2.2 Coreboot Filesystem (CBFS)](2.2-coreboot-filesystem-cbfs.md)
  - [2.3 Flash Map (FMAP)](2.3-flash-map-fmap.md)
  - [2.4 UEFI Firmware Volumes and FFS](2.4-uefi-firmware-volumes-and-ffs.md)
  - [2.5 PCI Option ROMs](2.5-pci-option-roms.md)
- [3 Binary Loaders](3-binary-loaders.md)
  - [3.1 Terse Executable (TE) Loader](3.1-terse-executable-te-loader.md)
  - [3.2 Legacy x86 Option ROM Loader](3.2-legacy-x86-option-rom-loader.md)
- [4 Decompression Subsystem](4-decompression-subsystem.md)
  - [4.1 Native efidecompress Library](4.1-native-efidecompress-library.md)
  - [4.2 Java JNI Bindings](4.2-java-jni-bindings.md)
- [5 UEFI Analysis Helpers and Data](5-uefi-analysis-helpers-and-data.md)
  - [5.1 UEFIHelper Script](5.1-uefihelper-script.md)
  - [5.2 GUID Database and UUID Utilities](5.2-guid-database-and-uuid-utilities.md)
  - [5.3 UEFI Data Type Libraries (.gdt)](5.3-uefi-data-type-libraries-.gdt.md)
- [6 Build and CI](6-build-and-ci.md)
  - [6.1 Gradle Build and Wrapper](6.1-gradle-build-and-wrapper.md)
  - [6.2 GitHub Actions CI/CD](6.2-github-actions-ci-cd.md)
- [7 Glossary](7-glossary.md)

## 附：结构清单外的页
- [FFS Files and Section Types](x1-ffs-files-and-section-types.md)
- [Firmware Volume Header and Mounting](x2-firmware-volume-header-and-mounting.md)

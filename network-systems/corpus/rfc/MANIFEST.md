# RFC 全量语料清单 — data/rfc/

- **获取日期**：2026-10-09
- **来源**：RFC Editor（https://www.rfc-editor.org/），IETF 官方发布渠道
- **权威基准**：`rfc-index.txt`（官方生成于 2026-10-08，10035 条引用）

## 规模

| 项 | 数值 |
|---|---|
| 索引条目 | 10035 |
| Not Issued 空洞编号 | 188 |
| **已发布 RFC** | **9847** |
| txt/（正本） | 9840 篇，rfc1.txt … rfc10065.txt，约 513 MiB |
| pdf/（无 TXT 的 PDF-only 文档） | 7 篇：RFC 8, 9, 51, 418, 500, 530, 598（索引标注 Format: PDF，扫描件） |
| issued.numbers | 由索引提取的已发布编号清单（增量同步用） |

## 获取方式

官方整包 `ftp.rfc-editor.org/in-notes/tar/RFC-all.tar.gz`（575MB）被弃用：FTP 单流实测
<120KB/s，且 tar/ 目录停更于 2026-05-16（readme 称每周更新，实际未执行）。

实际采用：**索引驱动 HTTPS 并行下载** `https://www.rfc-editor.org/rfc/rfc{N}.txt`
（curl，Cloudflare CDN）。三轮并发收敛：40 并行（9347 成功/500 网络失败）→
8 并行 + 退避（+469）→ 4 并行 + `--retry-all-errors`（+24；剩 7 个 HTTP 404 即
PDF-only 文档，转拉 PDF）。教训：curl `--retry` 默认不覆盖退出码 56/35 等网络错误，
需 `--retry-all-errors`。

## 验证记录（2026-10-09）

- 对账：已发布清单 vs 落盘文件，**missing 0 / extra 0**（字典序 comm 双向）
- 抽查：rfc1（1969 原版题头）、rfc793、rfc9171、rfc10065（现代 IETF 题头 + UTF-8 BOM）均正常
- 小文件：<300B 共 5 篇（rfc570/1119/1124/1129/1131），为官方对 PS/PDF-only 文档发布的
  TXT 存根（指路牌），非残件；无 0 字节文件（目录在 NTFS 上 st_size=0 会误报，需 `-type f`）
- 无错误页混入（首行含 `<html`/`<!DOCTYPE` 的文件数 = 0）

## 增量再同步（将来）

1. 重下 `rfc-index.txt`，`awk` 提取已发布编号（剔除 "Not Issued" 行，见 issued.numbers 生成式）
2. 与 `ls txt/`（去前导零）∪ pdf 清单 diff，对新增编号逐篇拉取
3. 404 者查索引 Format 字段，若 PDF-only 则入 pdf/

## 版权

RFC 文档依 BCP 78 条款可自由分发与引用；语料仅作研究参考用途。

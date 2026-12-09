---
unit: exp-offline-vllm-deploy
title: 经验卡 · 某能源客户 4-9 平台离线内网「文档＋一键部署脚本」六轮实测（工程）
type: card
source: experience/exp-offline-vllm-deploy.md
level: 工程
topics: [一键部署, 幂等部署, 离线内网交付, Docker stargz, containerd image store, Kong 网关, 部署验证, bge 嵌入模型, 供应商交付物核验, 共享机红线]
related: [card-06-deploy-acquire, exp-kccl, card-04-safety-compliance, doc-00-overview]
---
# 离线内网 23 容器平台从写文档到一键部署脚本六轮实测的真仗经验

某能源客户大模型平台的部署文档与一键部署脚本两条线：目标机离线、共享、无 jq/PyYAML，脚本经六轮真实部署迭代到「00-50 幂等全过＋失败即恢复」。回答「离线内网交付怎么做成的、真实跑挂过什么」时一步定位。

## 根本价值

与深研卡（公开仓选型）互补的实战面：同一套脚本被五次真实故障（MySQL 探针、HTTP 码、端口解析、供应商坏 tar、Kong 就绪）反复打脸后长出的幂等设计与验收纪律，每条都可按线内锚回台账原文对读（L8）。

## 关键结论

- 平台侧模型＝bge-large-zh-v1.5（dimensions=1024），xinference:latest-cpu 承载；组件＝Kong＋Dify 定制版＋RAGFlow（L20-21）。运行时 Docker 27.2.1＋stargz（containerd snapshotter）、Python 3.7.9（L22）。
- 脚本只用 bash＋python3 标准库（外加 cryptography）——目标机无 jq/PyYAML 是硬前提（L26）。
- 全链幂等三件套：`.state/` 标记＋镜像 inspect 跳过＋配置改写永远从 `.orig` 再生成；六轮里第二至六轮断点续跑全靠它（L28）。
- 真实续跑验证优于 dry-run：dry-run 跳过真实端口检查，`platform_published_ports` 缺陷只有真实续跑才暴露（L29）。
- 六轮终验＝`deploy.sh all` 00-50 幂等全过＋60 干净终止平台无损＋`check` S01-S19/T-EM 全 PASS；check 第三跑 22 PASS/1 WARN/0 FAIL（L37）。
- MySQL 就绪探针假阳性：`mysqladmin ping` 在 Access denied 时也返回 0，官方镜像首启临时实例→正式实例间 socket 消失 9 秒窗口放行——修法＝带认证 `SELECT 1`（L46）。
- 供应商「前端更新」tar 非合规 `docker save` 产物（7 层中 3 层 sha256≠diff_ids）：经典 graphdriver 不校验所以供应商自机能跑，containerd image store 校验拒绝——唯一未过项，阻塞在交付物本身（L49、L66）。
- 两类 HTTP 判据坑：curl 失败输出 `000000` 假 PASS（修法＝三位数字白名单，L47）；UI 真机是 302/307 而非 200（修法＝`expect_http_ui` 同源跟随，L50）。
- 验收纪律：fixer（glm-5.3）写码＋oracle（glm-5.4）只读交叉核对＋主会话只审查不写码（L22）；审查者误判被工人按「有异议先回源核实」顶回并撤回（L52）。
- 分发对账：节点 16 侧 27 文件 md5 与本地逐一相同；NFS root_squash 挂载 rsync 必加 `--no-o --no-g`（L42、L53）。

## 去哪查

- L8 标题行：卡定位与读法（锚＝台账相对 line_root）
- L12-16 §1 目标与约束：两任务原话、共享机红线、用户「不深挖源文件」裁决
- L18-23 §2 模型与引擎：bge/xinference/Kong/Dify/RAGFlow 与 Docker stargz 栈
- L24-32 §3 关键决策：stdlib-only、IP 三层模型、幂等三件套、真实续跑、失败即恢复、staging 快照
- L34-42 §4 结果与证据：oracle 521 项核对、六轮终验、18→0 POST、解包/load 性能、T-EM 数字
- L44-54 §5 坑与教训：探针/HTTP/端口/坏 tar/UI/Kong/审查误判/md-setext/rsync 八类
- L56-62 §6 可复用资产：deploy.sh、kong_init.py、emb_check、10 套自测、回执模式
- L64-70 §7 未决与边界：前端更新阻塞、docx 版本差、台账矛盾采信、两份套件

## 何时来查

- 问「离线内网/共享机一键部署怎么设计、幂等续跑怎么做」→ 先读本 digest，再读 L28-32
- 问「部署脚本真机挂过什么、探针与 HTTP 判据怎么写才不假阳性」→ L44-54
- 问「docker load 报 wrong diff id / 供应商 tar 不合规怎么处理」→ L49、L66
- 问「某能源客户 4-9 交付还剩什么没收口」→ L64-70

## 局限与勘误

- 卡为台账提炼，未运行线内脚本；所有数字出自台账原文（L10）。
- 台账自相矛盾一处：PROGRESS 早期「修复版未 rsync 到 16」的记录被后续盘点修正推翻（已 rsync、21 文件 md5 全同），卡采信后者（L68）。
- 客户名与内网地址已脱敏，只给源件行号（L10）；文档 ⚠️ 项须客户内网现场确认（L70）。

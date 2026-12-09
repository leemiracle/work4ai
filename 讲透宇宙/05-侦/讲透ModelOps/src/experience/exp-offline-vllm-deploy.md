---
line: offline-vllm-deploy-doc
line_root: /usr-data/data2/aiplus/offline-vllm-deploy-doc
status: 已收官
updated: 2026-12-09
sources: [PROGRESS.md, 一键部署脚本/README.md, review/, draft/]
---
# 经验卡 · 离线内网 23 容器平台「文档＋一键部署脚本」六轮实测收官（某能源客户 4-9 平台，已收官）

> 读法：结论后挂「线内锚」〔文件:L行〕（相对 line_root）；数字照台账原文；客户名写「某能源客户」，内网地址与绝对路径只给源件行号。glm-5.3 提炼，主会话逐锚抽验。

## 1. 目标与约束

- 任务一（文档）：依据部署服务清单、U 盘 4-9 部署文件、内网验证节点上的 vllm:0.8.3 镜像实测 bge 的方法，写《部署与测试一体化文档》〔PROGRESS.md:L3-8〕（地址见源件 L6/L8）。
- 任务二（脚本）：用户原话「写一个串起所有的一键部署脚本（子任务可拆分：ip 这些可能需要灵活）」＋「在节点 16 真实部署测试」〔PROGRESS.md:L23-25〕。
- 硬约束：节点 16 为共享机，只动本平台 23 个容器〔PROGRESS.md:L28〕；绝不 `down`／`--remove-orphans`〔PROGRESS.md:L35〕；目标机离线、无 jq／PyYAML／unrar、Python 3.7.9〔PROGRESS.md:L29〕；用户裁决「不深挖源文件」，以包能部署为前提写文档〔PROGRESS.md:L148〕。

## 2. 模型与引擎（用了什么、为什么）

- 平台侧模型＝bge-large-zh-v1.5（dimensions=1024／max_tokens=512），由 `xinference:latest-cpu` 容器承载〔PROGRESS.md:L171〕；smartAi 镜像包自带 mysql:8.0 等 4 镜像（目标机拉不到 Docker Hub）〔PROGRESS.md:L32〕。
- 平台组件：网关 Kong＋agent＝Dify 定制版＋kg＝RAGFlow（KG compose 用 `include:`，需 Compose v2.20+）〔PROGRESS.md:L172〕。
- 运行时：Docker 27.2.1、storage driver stargz（containerd snapshotter）、compose 插件 v2.29.2〔PROGRESS.md:L29〕；解包用 bsdtar 3.4.3 直读 RAR5〔PROGRESS.md:L29-31〕；Word 版走 pandoc 3.9＋python-docx〔PROGRESS.md:L21〕。分工＝fixer（glm-5.3）写码、oracle（glm-5.4）只读交叉核对、主会话只审查验收〔PROGRESS.md:L18-19, L39〕。

## 3. 关键决策

1. 一键脚本只用 bash＋python3 标准库（外加 cryptography）——目标机无 jq/PyYAML〔一键部署脚本/README.md:L4, PROGRESS.md:L29〕。被否：照搬供应商 jq 脚本。
2. IP 三层模型：`DEPLOY_IP` 内网固定默认／`PUBLIC_ADDR` 只写前端 config.js／`EXTERNAL_REWRITE` 外部映射〔PROGRESS.md:L25〕（默认值见源件 L25）。
3. 全链幂等：文件存在／镜像 inspect＋`.state/` 标记跳过、配置改写从 `.orig` 再生成、Kong 先 GET 再 POST〔PROGRESS.md:L35〕——二至六轮断点续跑全靠它〔PROGRESS.md:L74, L131〕。
4. 真实续跑验证优于 dry-run：dry-run 跳过真实端口检查、第一轮端口全空都没暴露 `platform_published_ports` 缺陷，第二轮真实续跑立即 die〔PROGRESS.md:L76〕。
5. Kong 初始化用 python stdlib 重写（`lib/kong_init.py`），替代供应商 3 个 jq 脚本〔PROGRESS.md:L35〕。
6. 前端更新 tar 判定为不合规交付物后，脚本取「失败即恢复、不带病往下走」（load 后 `docker create` 真解包验证，失败回退 tag／重载旧 tar 再 die）〔PROGRESS.md:L125, L153〕。
7. 并发竞态防护：fixer 并发改 30/50 步前，先把已验收终态快照到 staging 再分发〔PROGRESS.md:L106〕。

## 4. 结果与证据

- 文档：oracle 交叉核对 521 项／497 一致／14 不一致（P0 0、P1 2、P2 12）〔PROGRESS.md:L18〕；v1.1 终稿 1566 行／110,571 B、密钥扫描 0〔PROGRESS.md:L20〕；Word 版 550,291 B〔PROGRESS.md:L21〕；v1.2 md 1715 行〔PROGRESS.md:L135〕。
- 脚本六轮实测收官：终验＝`deploy.sh all` 00–50 幂等全过＋60 干净终止平台无损＋`check` S01–S19／T-EM 全 PASS〔PROGRESS.md:L153〕；check 第三跑 22 PASS／1 WARN／0 FAIL／0 ERROR〔PROGRESS.md:L141〕。
- Kong 幂等实证：第一遍 18 POST 全 OK、第二遍 0 POST〔PROGRESS.md:L63, L131〕。
- 性能：bsdtar 解 20.7 GB RAR 不到 4 分钟〔PROGRESS.md:L60, L31〕；14 GB tar 约 5 分钟〔PROGRESS.md:L60〕；`docker load` 14.7 GB 在 stargz 正常〔PROGRESS.md:L61〕。
- 嵌入测试 T-EM 全 PASS：维度 1024、范数 1.0000、同义 cos 0.9338＞无关 0.1339、批量 32 条 0.563s、并发 10×5 全过〔PROGRESS.md:L134〕。
- 自测 10 套全 FAIL=0（rewrite 44／kong 17／dryrun 41 等，全量计数见源件）〔PROGRESS.md:L125, L139〕。
- 分发对账：节点 16 侧 27 文件 md5 与本地逐一相同〔PROGRESS.md:L140, L191〕。

## 5. 坑与教训

- MySQL 就绪探针假阳性：`mysqladmin ping` 在 Access denied 时也返回 0，官方镜像首启「临时实例→正式实例」间 socket 短暂消失，9 秒窗口放行→50 步 die〔PROGRESS.md:L99〕；修法＝带认证 `SELECT 1`＋连接级重试〔PROGRESS.md:L104〕。
- `http_code` 假阳性：curl 失败时 `-w` 已打 `000`、`|| printf '000'` 追加成 `000000`，被「!= 000」判 PASS〔PROGRESS.md:L115〕；修法＝三位数字白名单〔PROGRESS.md:L125〕。
- `tr -d ':->'` 删不掉 `-`、`grep -oE` 吃不下区间端口、换行 vs 空格分隔——三处叠加误判自家端口为占用〔PROGRESS.md:L76〕。
- 供应商「前端更新」tar 是手工拼装产物、非合规 `docker save` 输出：7 层中 3 层 sha256≠config diff_ids；经典 graphdriver 不校验所以供应商自机能跑，containerd image store 校验拒绝〔PROGRESS.md:L112-114〕。
- UI 判据过严：真机是 302→/register、307→/apps，写死 200 即 die〔PROGRESS.md:L85〕；修法＝`expect_http_ui` 同源跟随 3xx 落地 200〔PROGRESS.md:L86, L90〕。
- Kong 就绪判据：admin 根路径任意码≠查库接口可用（启动期 `/services` reset）〔PROGRESS.md:L62〕；修法＝migration exited 0＋`/services`=200 轮询〔PROGRESS.md:L64〕。
- 审查者也会错：「自造 smart-web-route」误判被 fixer 按供应商脚本回源顶回、成立撤回——「有异议先回源核实」是关键防线〔PROGRESS.md:L39, L55〕。
- md `---` 前必须留空行（setext 陷阱，拼接时跨分段边界）〔PROGRESS.md:L183〕；NFS root_squash 挂载 rsync 必加 `--no-o --no-g`、rsync 不建父目录〔PROGRESS.md:L186, L58〕。
- FORCE_SQL 旋钮只打 warn 不执行（设计缺陷）→改 `RUN_XXX_SQL` 门控＋测试 14/14〔PROGRESS.md:L105, L120〕；打断后先查盘上 `.state/` 与日志再重派——「16 上 DRY-RUN 全链日志」曾被误记作真实第二轮〔PROGRESS.md:L66-69, L74〕。

## 6. 可复用资产

- `一键部署脚本/deploy.sh`：子命令 `preflight|…|check|all [--until]`、`DRY_RUN=1`、`.state/` 断点续跑〔一键部署脚本/README.md:L11-27, L40〕。
- `lib/kong_init.py`：Kong Admin API 幂等初始化（python stdlib，免 jq）〔PROGRESS.md:L35〕。
- `tools/emb_check.py` 等 3 件：嵌入服务三场景自测〔PROGRESS.md:L19〕。
- `tests/` 10 套自测：stub `docker()`／`curl()` 函数级行为断言范式〔PROGRESS.md:L125, L139〕。
- `review/fixer-receipt-*.md`×5＋`oracle-crosscheck-20261130.md`：回执＋只读交叉核对的双代理验收模式〔PROGRESS.md:L18, L86〕；`draft/part1-6.md` 分段拼接管线（setext 自检、密钥扫描）〔PROGRESS.md:L17, L20〕。

## 7. 未决与边界

- 唯一未过＝§7 前端更新：阻塞在供应商交付物，需重新导出；containerd store 节点应用前先 `docker create` 验证〔PROGRESS.md:L114, L153, L160〕。
- .docx 仍是 v1.1 未按 v1.2 md 重生成〔PROGRESS.md:L135, L158〕。
- 台账自矛盾：L68「修复版未 rsync 到 16」被 L74 盘点修正推翻（已 rsync、21 文件 md5 全同）——采信 L74〔PROGRESS.md:L68, L74〕。
- 节点 16 两份套件：实测份（含 `.state/` 31 标记，勿动）与 NFS 干净副本（交付用），同步改动两份都要推〔PROGRESS.md:L192〕。
- 文档 ⚠️ 项须客户内网现场确认（目录层级／助手 id／admin 口令／443 占用）〔PROGRESS.md:L166〕。

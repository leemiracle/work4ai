# 06 · google-cloud-networking-observability/SKILL.md——反循环的 agent 行为宪法

## 角色定位

`skills/cloud/google-cloud-networking-observability/SKILL.md`（130 行）是网络可观测技能的调度文档，但它真正的分量不在网络知识——那些分派给了七篇 references——而在开篇 L9 的 "🛑 Core Directive: Results First"：一份专门写给 agent 的行为宪法，用硬规则压制 LLM 排障时最典型的失控模式（无限探索、二次验证、差异深挖、自造辅助脚本）。把它当"agent 行为约束设计"的教科书读，价值超过网络排障本身。

## 内部结构

L9 起的核心指令群：最多 2 次探索查询就必须产出结果；拿到零流量直接判终态报告"无问题"；NEVER 二次验证已得结论（L103 明确禁查第二数据源复核）；禁差异深挖循环（结果与预期略偏就反复加查询对拍）；禁写辅助分析脚本。数据源纪律（L42-47）：ALWAYS 先查 BigQuery 链接数据集（`_AllLogs` 等）再考虑 Cloud Logging——聚合统计走 BigQuery，原始日志探索才走 Logging；并预告坑：子网配了 `EXCLUDE_ALL_METADATA`（L46-47）会让 VM 名字在 VPC Flow Logs 里变 NULL，此时按 IP 维度重试而非判定数据缺失。错误恢复流（L68-72）：BigQuery 报 'Unrecognized name' 或 schema 不匹配时，先用 `bq query --use_legacy_sql=false --dry_run` 校正查询再重发。末段按"连接慢/谁在连我/Top 会话"等意图路由到七篇分析 references。

## 外部连接

七篇 references 各管一类日志源：vpc-flow-analysis（双日志源 compute+networkmanagement、亚毫秒精度 round_trip_time.median_msec、按 reporter 过滤防双计）、firewall-analysis（DENY 规则聚合）、cloud-nat-analysis（端口耗尽 DROPPED 趋势）、threat-analysis（Firewall Plus+Cloud IDS 联合、snake_case 与 camelCase 混用钉版）、connectivity-tests（REACHABLE 是静态分析须先确认 VM RUNNING、删除测试资源必须是最后一个工具调用）、metrics-analysis（11 指标+ALIGN_PERCENTILE_50 规范）、mcp-usage（BigQuery/Cloud Logging/NetworkManagement/Cloud Monitoring 四 MCP server 总参考）。README 把它列入 Recipe 系（L33）。

## 数据流

标准排障流：用户报"网络慢/不通" → SKILL.md 判断意图命中哪篇 reference → 加载 → 按该篇的 MCP 工具组合查询（如 vpc-flow：Cloud Logging MCP 拿原始样本 ≤2 次 → BigQuery MCP 聚合趋势）→ 出结论带证据 → 停。Connectivity Tests 场景特殊：create 测试 → get 结果 → **delete 清理必须是回结果前的最后一个工具调用并附命令输出为证**——资源清理纪律写进了操作序列本身。

## 设计决策

四个决策全是行为工程：其一，**探索预算硬上限**（2 次）——把"再查一下就好"的滑坡掐死在源头；其二，**BigQuery 优先**——聚合问题用聚合引擎，避免 Logging 逐条翻页的 token 灾难；其三，**禁自造脚本**——agent 排障时常想写个 Python 算一算，本技能明令禁止（脚本即延迟与错误面）；其四，**清理即证明**——删除资源须附输出为证，把卫生习惯变成可审计动作。这组规则与 Tier R/M/D（管权限）、turn-scoped（管状态）并列为本仓三大 agent 行为设计模式，分别治"查不停""干太多""记不住"。

## 新人提示

做网络排障先接受 2 次探索预算的纪律，超预算就基于已有数据下结论并说明置信度。BigQuery 列名坑提前记：顶层 json_payload 是 snake_case，JSON 内嵌字段保留 camelCase（threatDetails/clientIp），混用直接 Unrecognized name（threat-analysis.md 钉版）。VPC Flow 分析记得双日志源与 reporter 过滤，否则流量双计。Connectivity Tests 的 REACHABLE 只是静态配置分析，先确认两端 VM RUNNING 再解读。这份 SKILL 的 Results First 约束模板值得整体抄走用于任何排障型 agent 技能。

# 03 · language-registry —— 41 门语言的注册表与三 Map 检索

> 源码：`packages/core/src/languages/language-registry.ts`（64 行）+ `languages/types.ts`（63 行）+ `languages/configs/`（41 个配置文件 + index.ts，commit fb1356a）

## 一、角色定位

流水线每碰到一个文件，第一个问题就是"这是什么语言？"——answer 由本体系给出。`LanguageRegistry` 是文件路径到 `LanguageConfig` 的唯一裁决者：PluginRegistry 靠它决定派哪个分析器（registry.ts L44-47），graph-builder 靠它标注节点语言（graph-builder.ts L77），language-lesson 靠它取 concepts 生成语言教学课（language-lesson.ts L53-54）。

41 门语言分两代：14 门代码语言（typescript/javascript/python/go/rust/java/ruby/php/swift/kotlin/lua/c/cpp/csharp）带 tree-sitter 文法，走结构提取；27 门非代码语言（markdown/yaml/json/toml/env/xml/dockerfile/sql/graphql/protobuf/terraform/github-actions/makefile/shell/html/css/openapi/kubernetes/docker-compose/json-schema/csv/restructuredtext/powershell/batch/jenkinsfile/plaintext）大多走解析器（parsers/ 目录 12 个）或纯 LLM 分析。每个配置是一份"语言档案"：扩展名、特异文件名、tree-sitter 文法坐标、concepts 概念表（教 LLM 这门语言的思维词汇）、filePatterns（入口/barrel/测试/配置文件的约定形状）。

与它平行的还有 framework-registry（10 框架：django/express/fastapi/flask/gin/nextjs/rails/react/spring/vue）——语言管"怎么解析"，框架管"怎么理解领域结构"，两套注册表同构但正交。

## 二、内部结构

**LanguageRegistry（language-registry.ts）**：三张私有 Map 撑起全部检索——`byId`（语言 id → 配置）、`byExtension`（".ts" → 配置）、`byFilename`（"dockerfile" → 配置）。

`register()`（L14-27）有三道工序：先过 `LanguageConfigSchema.parse(config)` 的 zod 运行时校验（L15）——注意这是**注册时校验**，即便 41 个配置已用 `satisfies` 做过编译期检查，运行时防线仍在；然后扩展名规范化入表（L17-21，剥/补前导点统一成 `.ext` 键）；最后 filenames 小写化入表（L22-26）。

`getForFile()`（L38-48）是检索主入口，**两段式优先级**：先取 basename 查 byFilename（L40-42，注释明言"more specific: docker-compose.yml, Makefile"），未中再退扩展名（L43-47）。这个顺序解决的核心冲突：`docker-compose.yml` 按 `.yml` 会落 yaml，按全名才能精确落 docker-compose；`Makefile` 没有扩展名，只有全名可查。

`createDefault()`（L57-63）静态工厂把 41 个内建配置灌入——流水线脚本清一色走这个入口。

**LanguageConfig schema（languages/types.ts L26-36）**：zod 定义五字段——id/displayName/extensions 必填，filenames/treeSitter 可选。L45-48 另有 `StrictLanguageConfigSchema`：refine 要求至少一个 extension 或 filename，注释（L41-43）自曝家丑——部分内建配置（点名的就是 kubernetes/github-actions）**故意两者皆缺**，靠未来的内容探测补位。

**单个配置（以 typescript.ts 为例）**：L3-30 一个对象字面量收尾 `satisfies LanguageConfig`——编译期校验且**保留字面量类型推断**（比 `: LanguageConfig` 标注更优，拼写错误在编译期暴露同时不损失窄类型）。

## 三、外部连接

- **上游唯一**：`configs/index.ts` 聚合 41 项成 `builtinLanguageConfigs` 数组。该文件是著名的**三段式重复**：L2-42 的 import 块、L44-87 的数组字面量、L89-132 的 re-export 块——同一批 41 个名字手写三遍。加语言必须三处同步，漏一处要么编译错（import 没用）要么静默缺配置（数组没放）。
- **下游消费**：`plugins/registry.ts` 构造函数默认 `LanguageRegistry.createDefault()`（L16-18），`getPluginForFile`/`getLanguageForFile` 都经它路由；`tree-sitter-plugin.ts` 直接吃 `LanguageConfig` 数组（constructor L56-58 过滤 `c.treeSitter` 非空项）；scan-project.mjs 内嵌了自己的扩展名表并注释"与 core configs 镜像，冲突时以 project-scanner.md 为准"——**又一份手工同步的平行表**。
- **探测端**：discovery.ts 的 `DEFAULT_PLUGIN_CONFIG`（L14-24）从 `builtinLanguageConfigs.filter(c => c.treeSitter)` 推导 tree-sitter 插件应注册的语言清单——配置驱动，加语言零改代码。
- **图谱实证**：languages/types.ts 是全图谱**入度第一**的文件节点（57 条入边）——41 个配置文件全部 import 它的 `LanguageConfig` 类型，形成放射状星型。

## 四、数据流

一个文件从路径到语言的判定流：

1. scan 阶段：scan-project.mjs 用自己的 LANGUAGE_BY_EXT 表（不经过 registry）打初标；
2. 结构提取阶段：`PluginRegistry.analyzeFile(path)` → `languageRegistry.getForFile(path)` → 命中 config → `getPluginForLanguage(config.id)` → tree-sitter 插件或 parser 或 null（无插件语言优雅降级，交 LLM）；
3. 语言课阶段：tour 生成时 language-lesson.ts 按节点语言取 `langConfig.concepts`（如 python 的 "decorators"/"generators"）注入教学 prompt；
4. 架构阶段：SKILL.md L428 按扫描出的语言 id 读 `skills/understand/languages/<id>.md` 注入上下文——注意该目录实有 23 个 md，41 语言中过半没有对应讲义（静默跳过）。

死路径注记：kubernetes/json-schema/github-actions 三个配置 extensions 空且无 filenames——`getForFile` 的两段式永远返回不了它们（`.yaml` 落 yaml、`.json` 落 json、`.yml` 落 yaml）。它们的 concepts 因此**不可达**：language-lesson 只对"被检出的文件"取配置，而这三个 id 永远检不出文件。这是一厢情愿的前瞻设计——TODO 注释（kubernetes.ts L3-7、json-schema.ts L3-5）等一个"内容探测"（查 YAML 里的 apiVersion/kind、JSON 根的 $schema）至今未落地。

## 五、设计决策

1. **filename 优先于扩展名**：特异度排序。代价是 `getByExtension` 单独暴露时（L33-36）语义与 getForFile 不同——调用方要清楚自己要哪层。
2. **zod 注册时校验 + satisfies 编译期校验双保险**：前者防外部动态注册（用户配置）的坏数据，后者防内建配置的笔误。两层校验的对象不同，不是冗余。
3. **Strict schema 与 base schema 分离**：内建的"残疾"配置（空扩展名）用 base schema 放行，外部新配置用 strict schema 拦截——宽于内建、严于外来的不对称设计，注释里写得很坦诚。
4. **c 复用 cpp 文法**（c.ts L8-9 wasmPackage 指向 tree-sitter-cpp）：省一个依赖，代价是 C 代码按 C++ 文法解析（tree-sitter-cpp 是 C 超集文法，前向兼容成立）。
5. **concepts 作为 LLM 的领域词汇表**：不是给人看的注释，是注入 prompt 的弹药——python 的 11 个 concept 直接决定 language-lesson 课的质量。concepts 缺失的语言，教学课就退化成泛泛而谈。
6. **三段式重复是刻意的低技术债**：没有用 `import * as` 或目录自动扫描（构建复杂度），选择了复制粘贴三遍的朴素方案——41 项规模下尚可容忍，往 60+ 语言发展时会是首要重构点。

## 六、新人提示

- **加一门语言的最小闭环**：configs/ 新文件（satisfies 收尾）→ index.ts 三处同步 →（可选）treeSitter 字段 + extractor（篇 5）或 parser →（可选）skills/understand/languages/<id>.md 讲义。漏掉讲义不报错只是静默降级。
- **"为什么我的文件被识别成 yaml"**：先查是不是撞上三个死配置之一——k8s manifest、JSON Schema、GitHub Actions workflow 目前都逃不出这个宿命，TODO 注释在两个配置文件头部等着实现者。
- **scan-project.mjs 与 registry 是两套表**：改 core 配置的扩展名不会自动同步 scan 脚本的内嵌表（反之亦然），两侧不一致时扫描标签与插件路由会分叉——排查语言识别问题先确认在看哪一侧的表。
- **registry 实例是可变单例语义**：register/unregister 动态生效，但 `unregister` 后全量重建 languageMap（registry.ts L27-37 的插件版）提示了内部一致性靠重建维护——多用 createDefault 少手动增删。
- 相关深读：篇 5（LanguageConfig.treeSitter 字段如何变成可运行的文法加载）、篇 1（另一个 types.ts——图谱 schema 的姊妹篇）。

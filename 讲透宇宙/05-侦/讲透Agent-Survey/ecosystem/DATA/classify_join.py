#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SYNTHESIS 分类+join：repos-parsed × inventory(stars/tier) × deepwiki 产物实存 → repos-scored.tsv
deepwiki 覆盖以「产物目录实存 INDEX.md」为真值（当前时刻），优于台账字符串快照。"""
import os, re, json, collections

HERE = os.path.dirname(os.path.abspath(__file__))
DB = '/usr-data/data2/repos/agent-repos/deepwiki-batch'
W4A = '/data/usershare/ai/work4ai'

# ---------- 读入 ----------
parse = {}
for line in open(os.path.join(HERE, 'repos-parsed.tsv'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if p[0] == 'path': continue
    d = dict(zip(['path','slug','host','last_commit','n_files','langs','readme_head'], (p + ['']*7)[:7]))
    parse[d['path']] = d

inv = {}
for line in open(os.path.join(DB, 'manifest-inventory.jsonl')):
    d = json.loads(line)
    inv[d['slug']] = d

ars2 = {}
sdir = os.path.join(DB, 'ars2-status')
for f in os.listdir(sdir):
    if f.endswith('.status'):
        ars2[f[:-7].replace('__', '/')] = open(os.path.join(sdir, f)).read().strip()

star2 = {}
for sf in (os.path.join(HERE, 'star-ars2.tsv'), os.path.join(HERE, 'star-fill.tsv')):
    if os.path.exists(sf):
        for line in open(sf):
            p = line.rstrip('\n').split('\t')
            if len(p) == 2 and p[1].lstrip('-').isdigit():
                star2[p[0]] = int(p[1])

# slug → product 目录映射（inventory product + ars2 worklist outdir）
slug2prod = {}
for s, d in inv.items():
    if d.get('product'): slug2prod[s] = d['product']
for line in open(os.path.join(DB, 'ars2-worklist.tsv')):
    s, o = line.rstrip('\n').split('\t')
    slug2prod.setdefault(s, o.replace('/deepwiki', ''))
# 改名仓新家（renamed 轮）
rw = os.path.join(DB, 'renamed-worklist.tsv')
if os.path.exists(rw):
    for line in open(rw):
        q = line.rstrip('\n').split('\t')
        if len(q) >= 2:
            slug2prod.setdefault(q[0], '/data/usershare/ai/work4ai/讲透agent-projects/' + q[1].split('/')[-1])
# oj 轮产物组 + AgentEco 组（10-27 轮 {org}_{name} 格式——inventory product 列缺失这些，须目录扫描补映射）
ojdir = os.path.join(W4A, '讲透openJiuwen-ai')
aeco = os.path.join(W4A, '讲透AgentEco')
for d in os.listdir(aeco):
    p = os.path.join(aeco, d)
    if os.path.isdir(p) and '_' in d:
        org, _, name = d.partition('_')
        slug2prod.setdefault(f'{org}/{name}', p)
for d in os.listdir(ojdir):
    p = os.path.join(ojdir, d)
    if os.path.isdir(p) and d != '.github':
        slug2prod.setdefault(f'openJiuwen-ai/{d}', p)

def dw_status(slug):
    """TRUE=产物实存; NO=明确未收录; MISS=无映射（未探/自建）"""
    prod = slug2prod.get(slug)
    if prod:
        if os.path.isfile(os.path.join(prod, 'deepwiki', 'INDEX.md')): return 'TRUE_100'
    st = ars2.get(slug)
    if st == 'NOT_INDEXED': return 'NOT_INDEXED'
    if prod and os.path.isdir(prod): return 'PRODUCT_NO_DW'  # repo-docs 兜底等
    return 'NO_DATA'

# ---------- 主题分类 ----------
TOPICS = [
 ('coding-agent', r'\bcoding[- ]agent|swe[- ]?(agent|bench)|copilot|code (assistant|agent|review)|dev(eloper)? agent|terminal (agent|assistant)|cli (coding|agent)|ai ?pair|autonomous (coding|programmer)|code generation|program synthesis|devflow|cursor|windsurf|cline|aider|codex|devin\b'),
 ('browser-computer-use', r'browser[- ]?(use|agent|automation)|computer[- ]?use|gui agent|web (agent|automation|interaction)|screen (understand|capture)|playwright|puppeteer|selenium|rpa\b|webui agent|dom tree|visual grounding|os-level|desktop agent|computer control'),
 ('mcp-tools', r'mcp[ -]?(server|client|tool|hub)|model context protocol|mcphub|tool (server|hub)|function[- ]calling (server|tool)|\bmcp\b'),
 ('rag-memory', r'\brag\b|retrieval[- ]augmented|knowledge (base|graph|management)|vector (search|db|database)|embedding|semantic search|long[- ]?term memory|agent memory|memory (system|layer|bank)|mem0|letta|coggraph|hipporag|minirag|lightrag|graphrag|chunking|rerank'),
 ('research-agent', r'deep ?research|research (agent|assistant)|auto ?research|scientific (discovery|agent)|paper (writing|reading|review)|paper2|slides for|literature|arxiv|scholar|hypothesis|data ?scientist|analyst agent|insight engine|survey generation|academic'),
 ('research-artifact', r'(code|implementation|experiments?|model|data(set)?|weights|artifact|evaluation) (for|from|of) the (paper|publication)|official implementation|reproduc|findings|associated with| accompanies the|neurips|iclr|icml|acl\b|emnlp|naacl|cvpr|iccv|eccv|workshop paper|preprint'),
 ('gpu-systems-llm', r'\b(vllm|sglang|triton|tensorrt|tensorrt-llm|llama\.cpp|ollama|onnx|mlc|tvm|wasm|kernel|cuda|gpu|nccl|nvshmem|cutlass|cublas|matmul|gemm|mpi\b|hpc|exasale|inference|serving|quantiz|dequant|kv ?cache|speculative decoding|flash[- ]?attention|transformers? runtime|tokeniz|router|gateway|llm (engine|runtime|server|deploy)|compil|profiler|distri?buted|parallelism|throughput|latency|domain decomposition|cu(dec|blit|fft|rand)|driver|firmware|edk2|bios\b|acpi|telemetry|diagnostic|dcgm|fabri[ck]|netwo?rk(ing)? fabric|nvlink|infiniband|rdma|roce|tcp\b|ethernet|vxlan|storage backend|file ?system|ceph\b|zfs\b|virtualization|container runtime)\b'),
 ('training-data', r'\b(train|training|finetun|fine-tun|sft\b|rlhf|dpo\b|grpo|ppo\b|lora|qlora|peft|distill|pretrain|dataset|synthetic data|data (pipeline|curation|generation)|curriculum|reward model)\b'),
 ('eval-safety', r'\bbenchmark|eval(s|uation)?\b|leaderboard|red[- ]?team|safety|alignment|guardrail|jailbreak|prompt injection|hallucinat|contamination|backdoor|trojan|monitoring llm|trustworthy|interpretab|explainab'),
 ('multimodal', r'\b(vision|image|video|speech|tts|asr|voice|audio|diffusion|3d reconstruction|multimodal|vlm|world model|clip\b|dino\b|sam\b|segmentation|object detection|image gen|photo|caption|ocr|slam|point cloud|neural rendering|gaussian splat|radiance field|cosmos|nerf)\b'),
 ('agent-framework', r'agent (framework|sdk|platform|orchestrat)|multi[- ]?agent|swarm|orchestration|autogen|langgraph|langchain|crewai|llamaindex|agent workflow|agent (loop|runtime)|autonomous agent|agent (builder|engine)|agentverse|agentic|tool[- ]use|planning agent|reasoning agent|agent simulation|society of (mind|agents)|generative agents|agent communication|a2a\b|agent protocol|xagent|openassistant|agent pilot'),
 ('apps-chat', r'chat(bot|ui|interface)|assistant|personal (ai|assistant)|companion|customer support|translation|writing assistant|note[- ]?taking|productivity|email|calendar|resume|legal ai|finance ai|trading|marketing|seo\b|ecommerce|shopping|search engine|qa system|question answer|canvas|dashboard|analytics'),
 ('prompt-skills', r'system prompt|prompt (engineering|library|collection|marketplace)|prompts?\.chat|context (engineering|management|window)|persona|few[- ]?shot|chain[- ]?of[- ]?thought|prompt leak|leaked|claude[- ]skill|skills? (repo|collection|library|market)|\.claude/skills|pattern[- ]skill'),
 ('awesome-learn', r'\bawesome\b|curated (list|resources)|tutorial|course|learn|handbook|cookbook|guide|101\b|beginner|bootcamp|lecture|notes|study|roadmap|recipes|examples? collection|katas?|interview'),
 ('robotics-sim', r'\brobot|robotics|isaac|mujoco|ros2?\b|simulator|manipulation|locomotion|drone|autonomous driving|self[- ]driving|carla|navigation stack|embodiment|vr/|teleoperation'),
 ('science-bio', r'protein|molecule|molecular|drug (discovery|design)|genom|bioinformatics|chemistry|chemoinform|medical imaging|clinical|healthcare|bio\b|dna|rna|cryo[- ]?em|docking|materials science|physics[- ]informed|climate|seismic|quantum|alphafold|bionemo|genomic'),
 ('infra-platform', r'\b(docker|kubernetes|k8s|helm|terraform|cloud[- ]native|microserv|api gateway|load balanc|database|storage|file system|filesystem|monitoring|observab|logging|ci/cd|devops|deployment|infrastructure|web server|reverse proxy|identity|auth|encryption|pki|security tool|vulnerab|jam[- ]player|gha\b|github action)\b'),
]

def clean_readme(t):
    t = re.sub(r'https?://\S+', ' ', t)
    t = re.sub(r'\b(img|badge|shield|svg|png|jpg|license|apache|mit)\b', ' ', t, flags=re.I)
    t = re.sub(r'[^\w\s#+.-]', ' ', t)
    return t.lower()

def index_head_text(slug):
    """deepwiki 产物 INDEX.md 头部——DeepWiki 生成的干净摘要（无 badge 噪声）"""
    prod = slug2prod.get(slug)
    if not prod: return ''
    fp = os.path.join(prod, 'deepwiki', 'INDEX.md')
    if not os.path.isfile(fp): return ''
    try:
        return open(fp, encoding='utf-8', errors='ignore').read(1200)
    except Exception:
        return ''

def classify(slug, readme):
    name = slug.rsplit('/', 1)[-1].lower() if '/' in slug else slug.lower()
    txt_readme = clean_readme(readme or '')
    txt_index = clean_readme(index_head_text(slug))
    scores = collections.Counter()
    for topic, pat in TOPICS:
        n_name = len(re.findall(pat, name, re.I))
        n_txt = len(re.findall(pat, txt_readme))
        n_idx = len(re.findall(pat, txt_index))
        if n_name: scores[topic] += 3 * min(n_name, 3)
        if n_txt: scores[topic] += min(n_txt, 8)
        if n_idx: scores[topic] += 0.5 * min(n_idx, 8)  # wiki 结构描述权重减半
    if not scores:
        return 'other'
    m = max(scores.values())
    top = [t for t, v in scores.items() if v == m]
    # 平分时按列表序（更具体的主题排前）
    for topic, _ in TOPICS:
        if topic in top: return topic
    return top[0]

# ---------- join 输出 ----------
rows = []
for path, d in sorted(parse.items()):
    slug = d['slug']
    org = slug.split('/')[0] if '/' in slug else '(top)'
    name = slug.split('/')[-1] if '/' in slug else slug
    iv = inv.get(slug, {})
    # star2（本轮实测）优先于 inventory 10-30 快照（notfound 仓 stars 键可能为 0 屏蔽新值）
    stars = star2.get(slug, iv.get('stars', ''))
    tier = iv.get('tier', '')
    if tier in ('', '?') and isinstance(stars, int):
        tier = 'A' if stars > 10000 else ('B' if stars > 1000 else 'C')
    topic = classify(slug, d['readme_head']) if slug not in ('NO_REMOTE', 'NON_GITHUB') else 'meta/non-git-target'
    langs = d['langs'].split(';')
    l1 = langs[0].split(':')[0] if langs else ''
    l2 = langs[1].split(':')[0] if len(langs) > 1 else ''
    rows.append({
        'path': path, 'slug': slug, 'org': org, 'name': name,
        'stars': stars, 'tier': tier, 'topic': topic,
        'last_commit': d['last_commit'], 'n_files': d['n_files'],
        'lang1': l1, 'lang2': l2, 'dw': dw_status(slug),
        'graph': iv.get('graph', ''), 'host': d['host'],
    })

cols = ['path','slug','org','name','stars','tier','topic','last_commit','n_files','lang1','lang2','dw','graph','host']
with open(os.path.join(HERE, 'repos-scored.tsv'), 'w', encoding='utf-8') as f:
    f.write('\t'.join(cols) + '\n')
    for r in rows:
        f.write('\t'.join(str(r[c]) for c in cols) + '\n')
print('rows:', len(rows))
print('dw:', dict(collections.Counter(r['dw'] for r in rows)))
print('tier:', dict(collections.Counter(r['tier'] for r in rows if r['tier'])))
print('topic:', dict(collections.Counter(r['topic'] for r in rows).most_common()))

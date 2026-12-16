# kstack

面向多 Agent 协作的个人工程开发 Skill 库（脱胎于 `pstack`，去除 Cursor 插件耦合与低频冗余项，保留高普适工程流程与严格验收纪律）。

核心思路：**主会话控目标、路由剧本与验收，独立子 Agent 隔离执行，真实运行产物作为唯一完成证据。**

---

## 目录结构

```text
kstack/
├── agents/
│   └── k-agent.md                      # 通用执行子 Agent 包装器（加载 k-mode）
├── skills/
│   ├── k-mode/                         # 主控路由、非妥协规则、原则索引与 13 套剧本
│   │   ├── SKILL.md
│   │   ├── worker.md                   # 所有派生子 Agent 首行必读底线
│   │   └── playbooks/                  # 13 个场景剧本
│   ├── doctor/                         # Skill 库健康检查（含无头校验脚本与语言白名单）
│   ├── principle-*/                    # 12 条核心工程原则（按需懒加载）
│   └── <skill>/                        # 24 个专项能力 Skill
├── PRUNE_CHECKLIST.md                  # 初始精简决策记录
└── README.md                           # 本说明（面向用户，使用中文）
```

---

## 核心能力清单

### 1. 主控与剧本（`skills/k-mode/`）
- **入口**：`/k-mode`，根据任务自动匹配以下 13 个剧本并展开待办：
  - 调研与诊断：`investigation`、`runtime-forensics`
  - 开发与重构：`feature`、`bug-fix`、`refactoring`、`prototype`、`visual-parity`、`multi-phase-plan`
  - 性能与评测：`perf-issue`、`hillclimb`、`eval`
  - 断点续接：`pause-safely`、`session-pickup`

### 2. 专项 Skill（25 个，含 `doctor`）
- **需求与澄清**：`in-your-own-words`、`sharpen`、`reframe`
- **代码理解与同步**：`how`、`why`、`teach`、`recall`、`ketchup`
- **设计与并行**：`architect`、`arena`、`swarm`、`figure-it-out`
- **验证与评审**：`interrogate`、`blast-radius`、`benchmark-checklist`、`create-verification-skill`、`statechart`、`show-me-your-work`
- **规范与演进**：`correct`、`reflect`、`no-prose`、`unslop`、`technical-writing`、`typescript-best-practices`
- **库健康检查**：`doctor`

### 3. 12 条核心工程原则（`skills/principle-*/`）
- **核心**：`laziness-protocol`、`foundational-thinking`、`attack-the-premise`、`subtract-before-you-add`、`exhaust-the-design-space`、`build-the-lever`
- **架构**：`model-the-domain`、`boundary-discipline`
- **验证**：`prove-it-works`、`fix-root-causes`
- **委派与元规则**：`guard-the-context-window`、`encode-lessons-in-structure`

---

## 语言规范与健康检查（`/doctor`）

除面向用户的文档（如 `README.md`、`CHANGELOG.md`、`docs/**`）外，**所有 Skill、Playbook、Principle 与 Agent 定义一律使用英文撰写**。

### 运行健康检查

```bash
python skills/doctor/scripts/doctor.py
# 需要机器可读输出时：
python skills/doctor/scripts/doctor.py --json
```

检查项包括：
1. Skill / Agent 的 YAML frontmatter 与目录/文件名一致性；
2. `skills/k-mode/SKILL.md` 与 `playbooks/*.md`、`skills/principle-*/` 的双向索引同步；
3. 相对 Markdown 链接、剧本引用与原则引用的有效性；
4. 是否残留 `pstack` / `poteto-mode` / Cursor 专属路径或已删 Skill 引用；
5. 非英文文本检测（遵循白名单机制）。

### 配置非英文白名单

如果某些 Skill 明确需要中文规则或示例（例如中文技术文档写作 Skill），在 `skills/doctor/config.json` 的 `non_english_whitelist` 中按精确路径加入 glob 即可：

```json
{
  "non_english_whitelist": [
    "skills/chinese-writing/**"
  ]
}
```

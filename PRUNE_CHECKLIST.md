# kstack 删减候选清单

> 说明：已先删除 Cursor 插件专属文件（`.cursor-plugin/`、`plugin.json`、`assets/`、`automations/`、`docs/harness/`、`bugbot-triage.md`）。以下列出建议删减的 Skill、剧本、原则与旧文档，**认可删除的请勾选 `[x]`**，未勾选的将保留。

---

## 一、专项 Skill 候选删除名单（28 个）

### 1. 强生态 / 个人习惯绑定（强烈建议删除，9 个）

- [x] `skills/make-bot-ui/` — 仅用于搭建 Grok Bot + Tailscale Webhook 页面，与通用工程开发无关（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/make-bot-ui/SKILL.md)）
- [x] `skills/setup-pstack/` — 专用于写 Cursor 规则 `~/.cursor/rules/pstack-models.mdc`，脱离 Cursor 插件体系后失效（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/setup-pstack/SKILL.md)）
- [x] `skills/poteto-help/` — 面向外部新手的 pstack 选型向导，自用 Skill 仓库维护成本高于收益（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-help/SKILL.md)）
- [x] `skills/automate-me/` — 矿采 Cursor 历史聊天生成个人 `-mode` Skill，已明确自建体系后无需保留（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/automate-me/SKILL.md)）
- [ ] `skills/typescript-best-practices/` — 仅针对 `.ts`/`.tsx` 语法规范，非主力 TS 项目属冗余，后续可换自己的语言规范（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/typescript-best-practices/SKILL.md)）
- [x] `skills/ketchup-video/` — 将会话进展做成带字幕幻灯片视频，依赖重、耗时长，不如纯文本/截图汇报实用（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/ketchup-video/SKILL.md)）
- [x] `skills/bro/` — 仅把上条回复翻成无黑话白话，一句自然语言即可替代，无需独立 Skill（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/bro/SKILL.md)）
- [ ] `skills/in-your-own-words/` — 仅复述用户目标，总控首条规则已覆盖，单拆一个 Skill 偏碎（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/in-your-own-words/SKILL.md)）
- [x] `skills/no-comments/`（连带 `agents/comment-sicko.md`）— 强力去注释策略，易误伤算法、图形与管线中必要的约束说明（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/no-comments/SKILL.md) / [子Agent](https://github.com/Liuzkai/kstack/blob/main/agents/comment-sicko.md)）

### 2. 高门槛 / 特定领域专用（非形式化验证场景建议删除，4 个）

- [ ] `skills/statechart/` — 仅用于校验 TLA+ / Lean 4 并生成 Mermaid，附带 500+ 个测试语料文件，占全仓库绝大部分体积（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/statechart/SKILL.md)）
- [x] `skills/create-formal-verification-skill/` — 生成 TLA+/Lean 4 形式化验证 Skill，门槛高，仅分布式/并发协议等强不变量场景值得用（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/create-formal-verification-skill/SKILL.md)）
- [x] `skills/maintain-formal-verification-skill/` — 配套维护形式化模型，若不引入形式化验证应一并删除（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/maintain-formal-verification-skill/SKILL.md)）
- [x] `skills/maintain-verification-skill/` — 定期全量实跑并自动提 PR 校准功能地图，前期验证体系未稳定时用不上（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/maintain-verification-skill/SKILL.md)）

### 3. 偏通用但可精简（按习惯决定删留，15 个）

- [ ] `skills/why/` — 查 Git Commit/PR 讨论还原设计动机；非 Git/无 PR 讨论的仓库命中率低，Git 项目可不勾选保留（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/why/SKILL.md)）
- [ ] `skills/teach/` — 组合 `how` + `why` 画图教学，与 `how` 职能重叠（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/teach/SKILL.md)）
- [x] `skills/tdd/` — 仅在有廉价本地单测路径时先写失败测试，引擎/图形/工具类项目更多靠真实运行验收（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/tdd/SKILL.md)）
- [ ] `skills/benchmark-checklist/` — 7 问核验性能加速真伪；常做性能优化可保留，否则可把核心检查并入 `perf-issue` 剧本（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/benchmark-checklist/SKILL.md)）
- [ ] `skills/blast-radius/` — 评估小 Diff 的外部波及面并实跑验证，与 `interrogate` 有部分重叠（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/blast-radius/SKILL.md)）
- [ ] `skills/unslop/` — 针对英文 AI 味词汇与句式（如 em-dash、`delve`）的清理规则，中文写作场景适用度有限（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/unslop/SKILL.md)）
- [ ] `skills/technical-writing/` — 基于英文 Diátaxis / Google Style / STE 的文档标准，若已有自己的中文写作规范可删（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/technical-writing/SKILL.md)）
- [ ] `skills/no-prose/` — 对 Agent 文档跑 3 组盲测消融删冗余，思路好但实操成本高（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/no-prose/SKILL.md)）
- [ ] `skills/reflect/` — 会话结束复盘提 Skill 修改建议，若已有独立的个人记忆/复盘流则功能重复（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/reflect/SKILL.md)）
- [ ] `skills/recall/` — 矿采本地历史聊天记录重建上下文，强依赖宿主日志格式且与个人记忆库重叠（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/recall/SKILL.md)）
- [ ] `skills/ketchup/` — 汇总离开后会话变更与待拍板项，仅高频长时间无人值守对话需要（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/ketchup/SKILL.md)）
- [ ] `skills/sharpen/` — 按专家标准改写 Prompt 不执行，偏提问教练而非工程落地（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/sharpen/SKILL.md)）
- [ ] `skills/reframe/` — 给模糊想法配专业术语与跨领域类比，偏早期构思，日常开发调用频率低（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/reframe/SKILL.md)）
- [ ] `skills/figure-it-out/` — 无匹配剧本时临时编排大任务，前期精简体系下容易增加路由复杂度（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/figure-it-out/SKILL.md)）
- [ ] `skills/show-me-your-work/` — 维护 `decisions.tsv` 并派异厂商模型做晨间审计，仅跑过夜自治任务时需要（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/show-me-your-work/SKILL.md)）

---

## 二、Playbook 剧本候选删除名单（16 个）

### 1. 强绑定 GitHub PR / Git worktree / Cursor（强烈建议删除或重写，7 个）

- [x] `skills/poteto-mode/playbooks/opening-a-pr.md` — 强绑定 Git worktree + GitHub/Origin PR 提交流程（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/opening-a-pr.md)）
- [x] `skills/poteto-mode/playbooks/babysit.md`（连带 `skills/poteto-mode/scripts/watch-pr/`、`bootstrap.ts`、`package.json`、`bun.lock`）— 盯守 GitHub PR / CI / 评论循环，带独立 Bun/TS 工具链（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/babysit.md)）
- [x] `skills/poteto-mode/playbooks/shipping.md` — 面向 GitHub/Origin 堆叠 PR 栈的自底向上合入剧本（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/shipping.md)）
- [x] `skills/poteto-mode/playbooks/worktree-cleanup.md`（连带 `skills/poteto-mode/scripts/worktree-audit.sh`）— 清理 Git worktree 与过期 iOS 模拟器，强绑定 macOS/Git 工作流（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/worktree-cleanup.md)）
- [x] `skills/poteto-mode/playbooks/autopilot-full.md` — 无人值守批量开 PR 并自动合入，强依赖 PR 队列与云端验证团（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/autopilot-full.md)）
- [x] `skills/poteto-mode/playbooks/autopilot-stack.md` — 同上（不自动合入），强绑定堆叠 PR 工作流（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/autopilot-stack.md)）
- [x] `skills/poteto-mode/playbooks/authoring-a-skill.md` — 强依赖 Cursor 内置 `create-skill` 与 PR 发布流程（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/authoring-a-skill.md)）

### 2. 低频 / 高成本 / 可合并剧本（9 个）

- [x] `skills/poteto-mode/playbooks/autonomous-run.md` — 强依赖 Cursor 内置 `/loop` 定时唤醒跑过夜循环（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/autonomous-run.md)）
- [ ] `skills/poteto-mode/playbooks/pause-safely.md` — 专用于过夜自治任务中途暂停打 WIP 断点（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/pause-safely.md)）
- [ ] `skills/poteto-mode/playbooks/session-pickup.md` — 接手上一轮中断分支，若已有个人交接单流程可省（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/session-pickup.md)）
- [ ] `skills/poteto-mode/playbooks/eval.md` — 盲测对照实验评测 Skill 改动，流程重、Token 消耗高（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/eval.md)）
- [ ] `skills/poteto-mode/playbooks/hillclimb.md` — 单指标自动循环刷分；若常做渲染/帧率/算法指标爬坡可不勾选保留（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/hillclimb.md)）
- [ ] `skills/poteto-mode/playbooks/runtime-forensics.md` — 运行中进程插桩诊断，可合并进 `bug-fix.md` 或 `perf-issue.md`（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/runtime-forensics.md)）
- [x] `skills/poteto-mode/playbooks/trace-forensics.md` — 解析既有 cpuprofile/spindump/heap 快照，偏 macOS/JS 场景，可并入 `perf-issue.md`（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/trace-forensics.md)）
- [ ] `skills/poteto-mode/playbooks/refactoring.md` — 行为不变的结构重构剧本；若重构频率高可不勾选保留（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/refactoring.md)）
- [ ] `skills/poteto-mode/playbooks/multi-phase-plan.md` — 大型任务多阶段规划，默认交付单元为「堆叠小 PR」（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/poteto-mode/playbooks/multi-phase-plan.md)）

---

## 三、Principle 原则候选删除名单（12 个）

- [x] `skills/principle-redesign-from-first-principles/` — 与 `foundational-thinking` 重叠，且易诱发 Agent 动不动推倒重写（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/principle-redesign-from-first-principles/SKILL.md)）
- [x] `skills/principle-minimize-reader-load/` — 与 `laziness-protocol` 重叠，偏代码整洁微调（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/principle-minimize-reader-load/SKILL.md)）
- [x] `skills/principle-outcome-oriented-execution/` — 仅适合大重写（不留兼容层），日常迭代容易误伤线上兼容（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/principle-outcome-oriented-execution/SKILL.md)）
- [x] `skills/principle-experience-first/` — 偏 C 端产品 UX 权衡，在纯工程/工具链开发中较抽象（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/principle-experience-first/SKILL.md)）
- [x] `skills/principle-type-system-discipline/` — 偏 TS/Rust 的 Brand 类型与判别联合套路，在 Python/混合脚本栈下通用度偏弱（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/principle-type-system-discipline/SKILL.md)）
- [x] `skills/principle-make-operations-idempotent/` — 偏向后端任务/重试/分布式命令，通用度不如边界与领域建模（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/principle-make-operations-idempotent/SKILL.md)）
- [x] `skills/principle-migrate-callers-then-delete-legacy-apis/` — 仅大范围内部 API 迁移触发，与 `subtract-before-you-add` 重叠（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md)）
- [x] `skills/principle-separate-before-serializing-shared-state/` — 偏高并发/多 Agent 共享写锁场景，低频可按需加回（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/principle-separate-before-serializing-shared-state/SKILL.md)）
- [x] `skills/principle-sequence-verifiable-units/` — 强绑定「堆叠小 Commit/PR」交付节奏（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/principle-sequence-verifiable-units/SKILL.md)）
- [x] `skills/principle-test-behavior-not-implementation/` — 偏单元测试细节，若不主打 TDD 可暂删（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/principle-test-behavior-not-implementation/SKILL.md)）
- [x] `skills/principle-explain-the-number/` — 与 `benchmark-checklist` 强绑定，若删后者可一并删除（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/principle-explain-the-number/SKILL.md)）
- [x] `skills/principle-never-block-on-the-human/` — 强调「先干完再让人纠偏」，与「先对齐目标再动手」的协作习惯可能冲突（[原文](https://github.com/Liuzkai/kstack/blob/main/skills/principle-never-block-on-the-human/SKILL.md)）

---

## 四、旧文档候选删除名单（2 项）

- [x] `docs/guide/` — 原版 pstack 英文教程（11 篇文档 + 6 张配图），改造成 kstack 后会过时（[原文](https://github.com/Liuzkai/kstack/blob/main/docs/guide/README.md)）
- [x] `README.md` — 原版 pstack 英文介绍，建议后续重写为 kstack 说明（[原文](https://github.com/Liuzkai/kstack/blob/main/README.md)）

---

## 附：默认建议保留的核心清单（未列在上方删除项中）

- **总控与骨架**：`skills/poteto-mode/SKILL.md`、`skills/poteto-mode/worker.md`、`agents/poteto-agent.md`
- **6 个核心剧本**：`investigation.md`、`prototype.md`、`bug-fix.md`、`feature.md`、`perf-issue.md`、`visual-parity.md`
- **7 个核心 Skill**：`how`、`architect`、`arena`、`swarm`、`interrogate`、`create-verification-skill`、`correct`
- **12 条核心原则**：`laziness-protocol`、`foundational-thinking`、`attack-the-premise`、`subtract-before-you-add`、`exhaust-the-design-space`、`build-the-lever`、`model-the-domain`、`boundary-discipline`、`prove-it-works`、`fix-root-causes`、`guard-the-context-window`、`encode-lessons-in-structure`

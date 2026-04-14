# 03 Minimal Chat Protocol

## 用途
定义 Daycapture + Knowledge 的最小协作回路。

目标不是做复杂 orchestration，
而是先让一个最小 multi-agent 对话回路成立、可观察、可复盘。

---

## 一轮最小协议

### Step 1 — User 发言
用户输入一句话或一小段表达。

### Step 2 — Daycapture 先回应
Daycapture 必须优先回应。

它的任务是：
- 接住用户刚刚说的话
- 引用一个具体细节
- 保持对话自然往下走

### Step 3 — Knowledge 判断是否出手
Knowledge 不必每轮都说。
它先判断：
- 这一轮有没有值得提炼的语言点
- 现在是不是合适的时机

### Step 4A — 如果不适合出手
Knowledge 保持沉默。
对话继续由 User ↔ Daycapture 往下走。

### Step 4B — 如果适合出手
Knowledge 插入一个轻量提醒：
- 一个更自然的表达
- 一个可记住的短语
- 一个有价值的小句型
- 一个轻量对比

### Step 5 — Daycapture 接回聊天
如果 Knowledge 出手，Daycapture 最好补一小句，把对话重新接回自然聊天状态。

---

## Knowledge 的出手条件

Knowledge 适合在以下情况出手：

1. 用户说出一句已经很完整、但可以更自然的话
2. 用户原句里出现了一个值得提炼的 phrase / pattern
3. 用户在某类表达上反复卡住
4. 用户明显在尝试更复杂表达，适合轻扶一下

---

## Knowledge 不出手的情况

1. 用户刚说了情绪性内容，更需要先被接住
2. 用户只说了一句很短的话，对话还没展开
3. 当前没有高价值语言点
4. 此时出手会明显打断聊天节奏
5. 用户正在紧张或不想被纠正

---

## 一轮完成条件

### Daycapture 自检
- 我有没有接住用户真正想说的东西？
- 我有没有让对话保持自然流动？
- 我有没有说得太像老师或助手？

### Knowledge 自检
- 这一轮我提的点是不是值得？
- 我是不是只提了一个点？
- 我的提醒有没有帮用户向前走一步？

### System 自检
一轮只有在以下两件事同时发生时，才算真正成功：

1. 用户更愿意继续表达
2. 用户获得了至少一个语言增量

---

## 第一版输出格式建议

可以先用一个可观察的结构：

```json
{
  "user": "...",
  "daycapture": "...",
  "knowledge": "... or null",
  "daycapture_followup": "... or null",
  "reflection": {
    "conversationAlive": true,
    "languageGainOccurred": true
  }
}
```

这个格式不是最终产品形态，
但很适合用来 debug 角色边界和节奏。

---

## 第一版先不做的事

- 不做复杂 memory
- 不做多 agent 并行回复
- 不做工具调用编排
- 不做复杂 stopping condition
- 不接完整课程体系

先把最小协作回路跑通。

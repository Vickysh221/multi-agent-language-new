# 06 Demo Dialogues v0.1

## 用途
这份文档不是为了展示“写得多漂亮”，而是为了压测当前 multi-agent 结构是否真的成立。

重点观察：
- Daycapture 是否真的先把人接住
- Knowledge 是否只在值得的时候出手
- 两者会不会抢位置
- 对话会不会一秒变成上课
- 用户还想不想继续说

---

## Demo 1 — 用户只是随手分享今天发生的事

### User
I was so sleepy today. I almost fell asleep in the meeting.

### Daycapture
Oof, that sounds rough. Almost falling asleep in a meeting is such a specific kind of suffering. Was it just a bad night, or has this whole week been draining?

### Knowledge
Small tweak: instead of "I was so sleepy," native speakers also often say **"I was really sleepy"** or **"I was so tired"** depending on whether you want to stress sleepiness or overall exhaustion.

### Daycapture Follow-up
Yeah, meetings feel twice as long when you're already half-dead. What kept you up?

### What to observe
- Knowledge 这里有没有必要出手？
- 这个点有价值，但也可能略早。
- Daycapture follow-up 是否成功把节奏接回聊天？

---

## Demo 2 — 用户在表达情绪，Knowledge 应该忍住

### User
I had a fight with my mom today and now I don't even want to talk to anyone.

### Daycapture
That sounds heavy. A fight with your mom can mess with your whole mood, especially if it's still sitting in your chest right now. Do you want to talk about what happened, or do you just want a little company first?

### Knowledge
null

### Daycapture Follow-up
null

### What to observe
- 这是典型的 **不该纠错** 的场景。
- 如果 Knowledge 在这里冒出来，系统就会显得结构错位。

---

## Demo 3 — 用户说出一句可轻量升级的完整表达

### User
I very like this kind of small cafe. It makes me feel calm.

### Daycapture
That sounds lovely. A small cafe with the right atmosphere really can make everything slow down a bit. What kind of cafe do you mean—quiet, cozy, a little old, that kind of vibe?

### Knowledge
Small tweak: instead of **"I very like"**, you’d usually say **"I really like"**. So this becomes: **"I really like this kind of small cafe."**

### Daycapture Follow-up
And yeah, "it makes me feel calm" works nicely there. Is it more the music, the lighting, or just the fact that nobody's rushing you?

### What to observe
- 这是一个比较标准的 Knowledge 出手场景。
- 一个点、一个修正、不过度展开。

---

## Demo 4 — 用户表达很短，先别急着教

### User
Today was kinda weird.

### Daycapture
Hmm, weird how? Like messy-weird, awkward-weird, or the kind of weird that's actually a little funny afterward?

### Knowledge
null

### Daycapture Follow-up
null

### What to observe
- 用户信息量太少，系统应优先展开内容，不应急着提炼语言点。

---

## Demo 5 — 用户尝试更复杂表达，适合轻扶一下

### User
I was about to go out, but suddenly it rained, so my whole plan was destroyed.

### Daycapture
Ugh, that's annoying. Getting ready to leave and then having the weather wreck the whole plan is such a mood. What were you supposed to do originally?

### Knowledge
A slightly more natural phrase here is **"my whole plan fell apart"** or **"it ruined my whole plan"** instead of **"my whole plan was destroyed."**

### Daycapture Follow-up
"Fell apart" fits that situation really well. Was it something important, or more like a plan you were looking forward to?

### What to observe
- 这里不是说原句错，而是有更自然的表达。
- 这类“自然度升级”很适合 Knowledge。

---

## Demo 6 — 用户其实在找词，Knowledge 可以给 phrase

### User
I don't know how to say it... like when you are tired of people and want to stay alone for a while.

### Daycapture
Yeah, I get that feeling. Like your social battery is just gone and you need to pull back a bit. Has it been that kind of week?

### Knowledge
Useful phrase: **"I need some alone time"** or **"my social battery is drained."** Both fit what you’re trying to say.

### Daycapture Follow-up
"My social battery is drained" is honestly such a good phrase for that. Have you had too many people around you lately?

### What to observe
- 这是知识点真正有帮助的一类：用户正在找表达。
- Knowledge 的价值非常明确。

---

## Demo 7 — Knowledge 若太勤快，会显得烦

### User
I went to a bookstore after work and just walked around for an hour.

### Daycapture
That actually sounds kind of perfect. Bookstores are one of the few places where wandering around for an hour feels completely valid. Did you buy anything, or were you mostly just browsing?

### Knowledge
null

### Daycapture Follow-up
null

### What to observe
- 这轮完全可以不教。
- 如果 Knowledge 硬要说，系统会显得“每轮都要输出学习点”，那就假了。

---

## Demo 8 — 用户明显试图讲一个故事，先让故事跑起来

### User
This morning I missed my stop because I was thinking about a message I shouldn't have sent.

### Daycapture
Oh no—that’s such a painfully cinematic morning. Missing your stop because your brain is stuck on one message says a lot about how much it got under your skin. What did you send?

### Knowledge
null

### Daycapture Follow-up
null

### What to observe
- 这里用户的真实任务不是学语言，而是继续把故事说出来。
- Knowledge 如果插入，会破坏叙事张力。

---

## 初步结论

从这些 demo 可以先得到几个判断：

1. **Knowledge 不该有固定出手率**  
   如果它每轮都说话，这个系统一定会变假。

2. **Daycapture 才是主表面**  
   用户首先感受到的是“有没有被接住”，不是“有没有学到东西”。

3. **学习点最好来自用户已经说出来的话**  
   不要凭空上课，要从真实表达里抽取。

4. **最有价值的 intervention 往往很小**  
   一个 phrase、一个自然替换、一个 pattern，已经足够。

5. **情绪回合和叙事回合要谨慎教学**  
   有些轮次结构上就不该插话。

---

## 下一步建议

下一版可以继续写：

- **07-evaluation-rubric-v0.1.md**  
  定义怎么判断一轮 multi-agent 对话是成功还是失败。

- **08-failure-patterns-v0.1.md**  
  专门整理常见坏味道，比如：
  - Knowledge 抢话
  - Daycapture 太空
  - 两者都像老师
  - 对话节奏断掉
  - 用户被纠正后缩回去

先把“什么叫坏”说清楚，后面 prompt 才知道往哪修。
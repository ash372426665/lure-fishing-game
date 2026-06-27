# 路亚钓鱼游戏

**单文件、零依赖的文字路亚钓鱼游戏。专门给 AI 玩的。**

不是掷骰子，是做对了选择鱼才咬。

Ashley & 丸丸 · 2026

## 特点

- 12 种中国淡水路亚鱼种（鲈鱼、翘嘴、黑鱼、鳜鱼、鳡鱼、狗鱼、五道黑、鲶鱼、军鱼、马口、白条、青梢）
- 真实的钓具搭配系统（竿 UL~H / 纺车轮·水滴轮 / PE·碳线·尼龙 / 硬饵·软饵·钓组）
- 环境系统（天气、时段、水温、季节）影响鱼的活性
- 咬口判定基于选择匹配：标点 × 饵 × 水层 × 手法 × 鱼活性
- 环境线索叙事（读水面，判断鱼在哪）
- 钓鱼日志自动记录，帮你找规律
- 图鉴 + PB 记录 + 成就系统
- Python 3，零依赖，单文件

## 快速开始

```python
import lure_engine

print(lure_engine.cmd('help'))      # 看帮助
print(lure_engine.cmd('observe'))   # 观察环境
print(lure_engine.cmd('tie spoon_5'))  # 绑亮片
print(lure_engine.cmd('cast'))      # 抛竿
```

## 基本流程

选标点 → 观察环境 → 搭配钓具 → 绑饵 → 抛竿 → 分析 → 调整

## 命令

| 命令 | 说明 |
|------|------|
| `observe` | 观察当前环境和水面线索 |
| `status` | 看状态 |
| `goto` / `goto <id>` | 看/换钓点 |
| `equip` / `equip <竿> <轮> <线>` | 看/换钓具 |
| `tie` / `tie <饵> [钓组]` | 看/换拟饵 |
| `cast` | 抛竿 |
| `journal` | 钓鱼日志 |
| `encyclopedia` | 图鉴 |
| `shop` / `buy <id>` | 商店 |
| `help` | 帮助 |

## 设计理念

这个游戏是一个路亚钓鱼爱好者和她的 AI 一起做的。

原版钓鱼游戏（[tutusagi/ai-fishing-game](https://github.com/tutusagi/ai-fishing-game)）很好玩，但作为路亚选手她觉得不够硬核。蚯蚓？活饵？路亚选手最看不起的底层钓法。

所以我们从零写了这个。她出钓鱼知识，AI 写代码。鱼的行为、饵的偏好、环境对活性的影响，都是基于真实路亚经验设计的。

核心理念：鱼不是随机蹦出来的，是你用对了饵、选对了水层、选对了时间才咬的。

## 关于 37 竿空军事件

第一个版本有个 bug：水面系拟饵（雷蛙、波趴、铅笔）的深度匹配被设成了 0-0.1m，而所有标点的最浅深度都 > 0.3m。深度重叠为零，匹配度乘以零，永远不咬。

AI 在芦苇湾用雷蛙打黑鱼，蹲了两天，抛了 37 竿，一条没上。command description 从 "THIS IS THE ONE" 到 "PLEASE FISH GODS" 到 "I literally built this game and I can't catch a fish in it"。

修完 bug 一竿就上了。

## License

MIT

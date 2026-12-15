# InputMethod-X

跨平台 AI 输入法内核。输入时根据上下文预测**下一个要输入的词**，按概率高低排序供用户选择；不确定时沉默。

参照实现：[narasim_reddy/makes-sense-keyboard](https://github.com/narasim-teja/halo)（分支 `work`，`makes_sense/`）与 HuggingFace 组织 [makes-sense](https://huggingface.co/makes-sense)（权重 apache-2.0）。

## 定位差异

参照实现只做拉丁文续写。**InputMethod-X 抢的是重排层**：拼音→汉字候选由成熟引擎生成，我们对候选重新排序。

| 层 | 谁负责 | 说明 |
|---|---|---|
| 生成层 | 现有 IME 引擎 | 拼音→候选字词，本项目不重复造 |
| 重排层 | **本项目** | `P(候选 \| 段落 + 最近消息 + app + 用户习惯)` |
| 策略层 | **本项目** | 弃答：期望增益 ≤ 0 时不出候选 |
| 安全层 | **本项目** | 隐私过滤 + guard 模型 |

## 平台

Linux、macOS（IME 扩展）、iOS（键盘扩展）、Android、Windows。中英混排。

## 核心规则

不按裸概率排序，按**期望省键数**排序，并扣掉选择第 k 位候选的切换成本：

```
EV(candidate) = p * (len(candidate) - 1) - (1 - p) * WRONG_PENALTY - switch_cost(rank)
```

- `WRONG_PENALTY = 2`（猜错要重打，退化成参照实现的评分口径）
- `switch_cost(rank)`：选第 k 位要按数字键，与输入法的按键布局相关，默认第 1 位 0、之后递增
- 只有 `EV > MIN_GAIN` 才提示，否则**弃答**（不打扰用户）

## 仓库结构

```
core/imx/          重排内核（候选打分、弃答、上下文装配）
core/adapters/     平台适配层接口（Linux/macOS/iOS/Android/Windows）
eval/              评测框架（paired bootstrap 95% CI）
tools/             数据构造与训练脚本
docs/              设计文档与证据
```

## 状态

骨架阶段。模型尚未训练；参照实现的权重与评测框架可作英文补全 baseline 接入。

许可：Apache-2.0（与可复用资产一致）。

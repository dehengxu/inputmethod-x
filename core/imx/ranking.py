"""候选打分与排序。

排序依据是**期望省键数**，不是裸概率：

    EV = p * (len - 1) - (1 - p) * wrong_penalty - switch_cost(rank)

裸概率排序会把「概率高但省不了键」的候选顶上来；减去切换成本后，
第 1 位与第 5 位的收益差距才反映真实的按键代价。

弃答规则：最高 EV 不超过 min_gain 时不返回任何候选（沉默优于打扰）。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

__all__ = [
    "Candidate",
    "RankingPolicy",
    "RankedCandidate",
    "rank_candidates",
    "expected_value",
]


@dataclass(frozen=True)
class Candidate:
    """一个待排序的候选。

    text: 候选文本（中文词或英文词）。
    probability: 模型给出的概率，0..1。
    length: 候选字符数（中文每字一键、英文按字符数）。
    """

    text: str
    probability: float
    length: int

    def __post_init__(self) -> None:
        if not self.text:
            raise ValueError("candidate text must not be empty")
        if not 0.0 <= self.probability <= 1.0:
            raise ValueError(f"probability out of range: {self.probability}")
        if self.length < 1:
            raise ValueError(f"length must be >= 1: {self.length}")


@dataclass(frozen=True)
class RankingPolicy:
    """打分与弃答策略。

    wrong_penalty: 猜错的代价（参照实现的评分口径为 2）。
    switch_cost: 选中第 k 位候选的额外按键代价。
        第一个元素对应第 1 位。默认第 1 位 0、第 2 位 1、之后每位 +1。
    min_gain: 最高 EV 的下限；不高于它就弃答。
    max_candidates: 最多返回几个候选。
    """

    wrong_penalty: float = 2.0
    switch_cost: Sequence[float] = (0.0, 1.0, 1.0, 2.0, 2.0)
    min_gain: float = 0.0
    max_candidates: int = 5

    def cost_for_rank(self, rank: int) -> float:
        """rank 从 0 开始（0 = 第 1 位）。"""
        if rank < len(self.switch_cost):
            return float(self.switch_cost[rank])
        # 超出预定义区间时按最后一档线性外推。
        last = len(self.switch_cost) - 1
        base = float(self.switch_cost[last])
        return base + float(rank - last)


@dataclass(frozen=True)
class RankedCandidate:
    candidate: Candidate
    expected_value: float
    rank: int

    @property
    def text(self) -> str:
        return self.candidate.text

    @property
    def probability(self) -> float:
        return self.candidate.probability


def expected_value(candidate: Candidate, policy: RankingPolicy, rank: int) -> float:
    """单候选的期望省键数（已扣选择成本）。"""
    gain = candidate.probability * (candidate.length - 1)
    loss = (1.0 - candidate.probability) * policy.wrong_penalty
    return gain - loss - policy.cost_for_rank(rank)


def rank_candidates(
    candidates: Iterable[Candidate],
    policy: RankingPolicy | None = None,
) -> list[RankedCandidate]:
    """按 EV 排序并应用弃答策略。

    返回空列表表示弃答：这一轮不向用户显示任何候选。
    """
    policy = policy or RankingPolicy()
    pool = list(candidates)
    if not pool:
        return []

    # 先按裸 EV（不含切换成本）定序，名次再由这个顺序决定。
    scored: list[tuple[float, Candidate]] = []
    for candidate in pool:
        gain = candidate.probability * (candidate.length - 1)
        loss = (1.0 - candidate.probability) * policy.wrong_penalty
        scored.append((gain - loss, candidate))

    scored.sort(key=lambda item: (-item[0], item[1].text))
    ordered = [candidate for _, candidate in scored]

    # 切换成本按重排后的名次计算。
    provisional = [
        (expected_value(candidate, policy, index), candidate)
        for index, candidate in enumerate(ordered)
    ]
    provisional.sort(key=lambda item: (-item[0], item[1].text))

    if not provisional:
        return []
    if provisional[0][0] <= policy.min_gain:
        return []  # 弃答

    result: list[RankedCandidate] = []
    for index, (value, candidate) in enumerate(provisional[: policy.max_candidates]):
        result.append(
            RankedCandidate(candidate=candidate, expected_value=value, rank=index)
        )
    return result

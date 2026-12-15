"""平台适配层接口。

各平台（Linux / macOS / iOS / Android / Windows）只需要实现三件事：
1. 取出候选（IME 引擎生成好的候选字词）；
2. 取出上下文（段落、最近消息、app、用户习惯）；
3. 展示排序后的候选并回填用户选择。

重排内核与平台无关，平台差异全部收敛在这三个方法里。
"""

from __future__ import annotations

from typing import Protocol, Sequence, runtime_checkable

from .context import Context
from .ranking import Candidate, RankedCandidate

__all__ = ["PlatformAdapter", "CandidateProvider", "CandidateSink"]


@runtime_checkable
class CandidateProvider(Protocol):
    """提供 IME 引擎生成的候选。"""

    def candidates(self) -> Sequence[Candidate]:
        ...


@runtime_checkable
class CandidateSink(Protocol):
    """接收排序后的候选并回填用户选择。"""

    def show(self, ranked: Sequence[RankedCandidate]) -> None:
        ...

    def commit(self, text: str) -> None:
        ...


@runtime_checkable
class PlatformAdapter(Protocol):
    """平台适配器。"""

    def build_context(self) -> Context:
        ...

    def rank(self) -> Sequence[RankedCandidate]:
        """取出候选 → 安全过滤 → 重排 → 弃答判断。"""
        ...

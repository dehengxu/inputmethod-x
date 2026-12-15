"""InputMethod-X 重排内核。

职责边界：本包只做「重排 + 策略 + 安全」，不做拼音→候选的生成。
"""

from .ranking import (
    Candidate,
    RankingPolicy,
    RankedCandidate,
    rank_candidates,
)
from .context import Context, ContextBuilder, TextContextBuilder
from .safety import filter_sensitive, looks_sensitive

__all__ = [
    "Candidate",
    "RankingPolicy",
    "RankedCandidate",
    "rank_candidates",
    "Context",
    "ContextBuilder",
    "TextContextBuilder",
    "filter_sensitive",
    "looks_sensitive",
]

__version__ = "0.1.0"

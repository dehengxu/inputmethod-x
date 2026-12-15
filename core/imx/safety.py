"""安全过滤。

在打分之前把不该进入模型的候选剔除：密钥、令牌、验证码片段等。
guard 模型放在单独的模块里，规则这一层是确定性的第一道闸。
"""

from __future__ import annotations

import re
from typing import Iterable

__all__ = ["looks_sensitive", "filter_sensitive"]

# 高置信度的秘密形态：足够长的 base64/hex 串、常见前缀的令牌、URL 里的凭据。
_PATTERNS = (
    re.compile(r"\b[A-Za-z0-9_\-]{40,}\b"),  # 长随机串（base64/hex）
    re.compile(r"\b(?:gh[pousr]|sk|xox[baprs])[-_][A-Za-z0-9]{16,}\b"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._\-]{20,}\b", re.IGNORECASE),
    re.compile(r"\b[a-z][a-z0-9+.\-]*://[^\s/@]+:[^\s/@]+@"),  # URL 内嵌凭据
)

# 纯数字串不算秘密，避免误杀正常的数量表达。
_MIN_DIGIT_RUN = 12


def looks_sensitive(text: str) -> bool:
    """判断一个字符串是否疑似秘密。"""
    if not text:
        return False
    for pattern in _PATTERNS:
        if pattern.search(text):
            return True
    if re.fullmatch(r"[\d\s\-\.]+", text):
        digits = re.sub(r"\D", "", text)
        if len(digits) >= _MIN_DIGIT_RUN:
            return True
    return False


def filter_sensitive(candidates: Iterable) -> list:
    """剔除疑似秘密的候选。"""
    return [
        c for c in candidates if not looks_sensitive(getattr(c, "text", str(c)))
    ]

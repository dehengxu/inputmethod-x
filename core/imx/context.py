"""上下文装配。

模型输入 = 段落 + 最近消息 + app + 用户习惯。
本模块只负责把平台侧拿到的东西拼成模型可消费的上下文；脱敏在
:mod:`imx.safety` 与平台侧共同完成。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

__all__ = ["Context", "ContextBuilder", "TextContextBuilder"]


@dataclass(frozen=True)
class Context:
    """一次预测请求的上下文。

    paragraph: 当前段落（用户在写的文本）。
    recent_messages: 最近的消息/对话（跨 app 的历史片段）。
    app: 当前应用标识（如 "slack", "notes"）。
    user_habits: 用户习惯提示（常用短语、偏好术语）。
    """

    paragraph: str = ""
    recent_messages: Sequence[str] = ()
    app: str = ""
    user_habits: Sequence[str] = ()

    def is_empty(self) -> bool:
        return not (
            self.paragraph.strip() or self.recent_messages or self.user_habits
        )

    def as_prompt_parts(self) -> list[str]:
        """按模型可消费的顺序返回各段上下文。"""
        parts: list[str] = []
        if self.app:
            parts.append(f"[app] {self.app}")
        if self.user_habits:
            parts.append("[habits] " + " ".join(self.user_habits))
        if self.recent_messages:
            parts.append("[recent] " + "\n".join(self.recent_messages))
        if self.paragraph.strip():
            parts.append(f"[text] {self.paragraph}")
        return parts


class ContextBuilder:
    """上下文构建器接口。"""

    def build(self, *args, **kwargs) -> Context:  # pragma: no cover - 接口
        raise NotImplementedError


@dataclass
class TextContextBuilder(ContextBuilder):
    """最简实现：调用方把各段文本直接传进来。"""

    app: str = ""
    user_habits: Sequence[str] = field(default_factory=list)

    def build(
        self,
        paragraph: str = "",
        recent_messages: Sequence[str] = (),
    ) -> Context:
        return Context(
            paragraph=paragraph,
            recent_messages=tuple(recent_messages),
            app=self.app,
            user_habits=tuple(self.user_habits),
        )

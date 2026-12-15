"""安全过滤测试。"""

from imx.safety import filter_sensitive, looks_sensitive


def test_detects_token_shaped_strings():
    assert looks_sensitive("ghp_abcdefghijklmnopqrstuvwxyz012345")
    assert looks_sensitive("sk-0123456789abcdefghijklmnop")


def test_keeps_ordinary_chinese_words():
    assert not looks_sensitive("数据库迁移")
    assert not looks_sensitive("hello world")
    assert not looks_sensitive("2026")


def test_filter_removes_only_sensitive_candidates():
    class C:
        def __init__(self, text):
            self.text = text

    kept = filter_sensitive(
        [C("数据库迁移"), C("ghp_abcdefghijklmnopqrstuvwxyz012345")]
    )
    assert [c.text for c in kept] == ["数据库迁移"]

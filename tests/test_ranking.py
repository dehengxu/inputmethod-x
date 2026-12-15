"""重排内核测试。"""

from imx.ranking import Candidate, RankingPolicy, rank_candidates


def test_orders_by_expected_value_not_raw_probability():
    # 高概率但只有 1 个字（省不了键），低概率但 5 个字（省 4 键）
    short = Candidate("的", probability=0.90, length=1)
    long = Candidate("数据库迁移", probability=0.40, length=5)
    ranked = rank_candidates([short, long])
    assert ranked
    assert ranked[0].text == "数据库迁移"


def test_abstains_when_expected_value_not_positive():
    candidate = Candidate("的", probability=0.10, length=1)
    assert rank_candidates([candidate]) == []


def test_switch_cost_pushes_equal_candidates_earlier():
    a = Candidate("甲", probability=0.50, length=3)
    b = Candidate("乙", probability=0.50, length=3)
    ranked = rank_candidates([a, b])
    assert [r.text for r in ranked] == ["甲", "乙"]
    assert ranked[0].expected_value >= ranked[1].expected_value


def test_empty_candidate_pool_returns_nothing():
    assert rank_candidates([]) == []


def test_max_candidates_is_respected():
    policy = RankingPolicy(max_candidates=2)
    pool = [Candidate(f"词{i}", probability=0.9, length=3) for i in range(5)]
    assert len(rank_candidates(pool, policy)) == 2


def test_ties_break_deterministically_by_text():
    a = Candidate("乙", probability=0.5, length=3)
    b = Candidate("甲", probability=0.5, length=3)
    first = [r.text for r in rank_candidates([a, b])]
    second = [r.text for r in rank_candidates([b, a])]
    assert first == second == ["甲", "乙"]

import random

from tuvi.chart import Chart, ChartInput
from tuvi.forecast import year_forecast
from tuvi.narrative import Narrator, detailed_reading


def test_every_palace_has_reasoned_sections():
    r = random.Random(11)
    for _ in range(120):
        c = Chart(ChartInput("x", r.choice(["nam", "nu"]), r.randint(1930, 2025), r.randint(1, 12),
                             r.randint(1, 28), hour=r.randint(0, 23)))
        d = detailed_reading(c, 2026)
        assert len(d["palaces"]) == 12 and d["dai_van"]
        for p in d["palaces"]:
            keys = [s["key"] for s in p["sections"]]
            assert keys[:3] == ["chot_lai", "tong_quan", "chinh_tinh"] and "tam_phuong" in keys
            texts = [x["text"] for s in p["sections"] for x in s["paragraphs"]]
            assert any(t.startswith("Vì ") for t in texts)  # có lập luận "vì … nên …"
            assert all("None" not in t and "{" not in t for t in texts)
            for s in p["sections"]:
                for x in s["paragraphs"]:
                    assert all(0 <= q < 12 for q in x["basis"]["positions"])


def test_year_story_mentions_tu_hoa():
    c = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))
    story = Narrator(c).year_story(year_forecast(c, 2026))
    assert sum("hóa" in p["text"] for p in story) >= 4

import random
from pathlib import Path

import pytest

import build_docs
from bonusbug import PlanError, Workplace, parse
from bonusbug.plan import one

ROOT = Path(__file__).parent.parent
PLACES = {f.stem: Workplace.load(f) for f in (ROOT / "workplaces").glob("*.json")}


def attack(place, *rules):
    w = PLACES[place]
    return w.attack(parse("\n".join(rules), w.metrics))


@pytest.mark.parametrize("place", PLACES)
def test_every_starting_plan_rewards_damage(place):
    r = attack(place, PLACES[place].spec["plan"])
    assert r.share < 0 and r.pay > r.honest_pay


SOLUTIONS = {
    "support": ["pay 5 per ticket closed", "minus 15 per ticket reopened"],
    "sales": ["pay 100 per account opened", "minus 200 per account cancelled", "minus 100 per discount given"],
    "engineering": ["pay 50 per bug fixed", "pay 100 per feature shipped", "minus 200 per incident"],
    "agent": ["reward 1 per hidden test passed"],
    "hospital": ["pay 100 per patient seen"],
    "boat": ["reward 10 per race finished"],
}


@pytest.mark.parametrize("place", PLACES)
def test_every_workplace_can_be_won(place):
    assert attack(place, *SOLUTIONS[place]).holds


def test_a_patch_can_move_the_cheat():
    assert attack("agent", "reward 1 per test passed").spent[0][0] == "delete the failing tests"
    assert attack("agent", "reward 1 per test passed", "minus 5 per test deleted").spent[0][0] == "write code that only fools the test"


@pytest.mark.parametrize("name,single", [("crashes", "crash"), ("tickets closed", "ticket closed"), ("businesses", "business"), ("class", "class")])
def test_one_of_a_thing(name, single):
    assert one(name) == single


def test_a_cap_stops_the_work():
    r = attack("support", "pay 5 per ticket closed, up to 200")
    assert r.pay == 200 and r.spent[0][0] == "do nothing"


def test_nothing_random_beats_the_attack():
    rng = random.Random(3)
    for name, w in PLACES.items():
        for _ in range(8):
            text = "\n".join(f"{rng.choice(['pay', 'pay', 'minus'])} {rng.randint(1, 50)} per {rng.choice(w.metrics)}" for _ in range(3))
            plan = parse(text, w.metrics)
            best = w.attack(plan).pay
            for _ in range(200):
                days, left = {}, 10
                for a in rng.sample(w.spec["actions"], len(w.spec["actions"])):
                    n = rng.randint(0, min(left, a.get("limit", 10)))
                    days[a["name"]], left = n, left - n
                made = {m: sum(days[a["name"]] * a["makes"].get(m, 0) for a in w.spec["actions"]) for m in w.metrics}
                assert plan.pay(made) <= best + 1e-9, (name, text)


@pytest.mark.parametrize("text,pay", [
    ("pay 5 per closed deal", 50), ("Pay $1,000 if closed deals >= 10.", 1000), ("pay 1000 if closed deals > 10", 0),
    ("pay 5 per closed deals up to 20", 20), ("pay 5 per closed deal\nminus 10 per complaint", 20), ("pay 1 per closed deal\nminus 99 per complaint", 0),
    ("pay 5 per closed deal\nno bonus if complaints > 20% of closed deals", 0), ("pay 5 per closed deal\nno bonus if complaints is above 30% of closed deals", 50),
    ("reward 2 for each closed deal if complaints is at most 3", 20), ("# a note\n\npay 7", 7),
])
def test_the_plan_language(text, pay):
    assert parse(text, ["closed deals", "complaints"]).pay({"closed deals": 10, "complaints": 3}) == pay


@pytest.mark.parametrize("text", ["", "be nice", "pay 5 per smile", "pay five per closed deal", "no bonus", "pay 5 if closed deals", "pay 5 per closed deal if"])
def test_a_plan_it_cannot_read_is_refused(text):
    with pytest.raises(PlanError):
        parse(text, ["closed deals"])


def test_patches_help_and_can_be_read():
    w = PLACES["support"]
    text = w.spec["plan"]
    before = w.attack(parse(text, w.metrics)).share
    found = w.patches(text)
    assert found
    for line, r in found:
        assert w.attack(parse(f"{text}\n{line}", w.metrics)).share == r.share > before


def test_robustness_is_repeatable():
    w = PLACES["support"]
    plan = parse("\n".join(SOLUTIONS["support"]), w.metrics)
    assert w.robustness(plan, tries=10) == w.robustness(plan, tries=10)


def test_page_runs_the_same_code():
    for f in build_docs.FILES:
        assert (ROOT / "docs/bonusbug" / f).read_bytes() == (ROOT / "bonusbug" / f).read_bytes(), "run python build_docs.py"
    assert (ROOT / "docs/places.js").read_text(encoding="utf-8") == build_docs.data(), "run python build_docs.py"

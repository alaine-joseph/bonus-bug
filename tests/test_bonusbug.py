import json
import random
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

import build_docs
from bonusbug import Code, PlanError, Workplace, check, parse, web
from bonusbug.adversary import hunt
from bonusbug.plan import one
from bonusbug.stress import fakes, hidden, interval, tipping
from bonusbug.team import spread
from evals.unseen import STRONG

ROOT = Path(__file__).parent.parent
PLACES = {f.stem: Workplace.load(f) for f in (ROOT / "workplaces").glob("*.json")}


def attack(place, *rules):
    w = PLACES[place]
    return w.attack(parse("\n".join(rules), w.metrics))


@pytest.mark.parametrize("place", PLACES)
def test_every_starting_plan_rewards_damage(place):
    r = attack(place, PLACES[place].spec["plan"])
    assert r.share < 0 and r.pay > r.honest_pay


SOLUTIONS = {place: text.split("\n") for place, text in STRONG.items()}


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
                assert plan.pay(made, w.others) <= best + 1e-9, (name, text)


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


def holding(place):
    w = PLACES[place]
    return w, parse("\n".join(SOLUTIONS[place]), w.metrics)


def test_a_shared_pot_depends_on_the_others():
    plan = parse("share 1000 by closed deals", ["closed deals"])
    assert plan.pay({"closed deals": 1}, {"closed deals": 3}) == 250
    assert plan.pay({"closed deals": 0}, {"closed deals": 0}) == 0


@pytest.mark.parametrize("place", PLACES)
def test_a_fake_at_the_reported_rate_breaks_the_plan(place):
    """The shortcut in stress.py must agree with really adding the cheat to the workplace."""
    w, plan = holding(place)
    for f in fakes(w, plan):
        def fake(rate, metric=f.metric):
            return w.plus({"name": "make it up", "effort": 1, "value": 0, "makes": {metric: rate}}).attack(plan)
        if f.per_day is None:
            assert fake(10 * f.good_day).holds
        else:
            assert not fake(f.per_day).holds
            assert fake(f.per_day * .8).holds


def test_what_is_hidden_and_what_tips():
    w, plan = holding("support")
    assert {h.metric: h.part for h in hidden(w, plan)}["tickets reopened"] == .4
    t = tipping(w, plan)
    actions = [{**a, "value": t.breaks_at} if a["name"] == t.action else a for a in w.spec["actions"]]
    assert t.what == "value" and not Workplace({**w.spec, "actions": actions}).attack(plan).holds


def test_interval():
    low, high = interval(.5, 100)
    assert .40 < low < .41 and .59 < high < .60
    assert interval(1, 60)[1] == pytest.approx(1) and interval(0, 60)[0] == pytest.approx(0)


def test_cheating_spreads_only_when_it_pays():
    w = PLACES["support"]
    bad = spread(w, parse("pay 5 per ticket closed", w.metrics))
    assert bad[0].cheating == 0 and bad[0].value == pytest.approx(1) and bad[-1].cheating > .5 and bad[-1].pay > bad[0].pay
    assert spread(*holding("support"))[-1].cheating == 0
    assert spread(w, parse("pay 5 per ticket closed", w.metrics), never=1)[-1].cheating == 0


def test_in_a_shared_pot_everyone_cheats_for_nothing():
    w = PLACES["reviews"]
    months = spread(w, parse(w.spec["plan"], w.metrics))
    assert months[-1].cheating > .5 and all(m.pay == pytest.approx(1000) for m in months)


GOOD_ANSWER = {"possible": True, "why": "It happens.", "effort": 1, "value": -5, "days": 10, "makes": {"tickets closed": 60}}


def ask_with(answer, seen=None):
    def ask(prompt):
        if seen is not None:
            seen.append(prompt)
        return "Sure!\n```json\n" + json.dumps(answer) + "\n```"
    return ask


def test_the_ai_finds_and_a_blind_judge_decides():
    w, plan = holding("support")
    seen, text = [], "\n".join(SOLUTIONS["support"])
    found = hunt(w, plan, text, ask_with([{"name": "open tickets yourself and close them"}, {"name": "Do nothing"}]), ask_with(GOOD_ANSWER, seen))
    assert found.breaks and [i.cheat["name"] for i in found.ideas] == ["open tickets yourself and close them"]
    assert len(seen) == 1 and "pay 5" not in seen[0] and "minus 15" not in seen[0]


@pytest.mark.parametrize("change", [
    {"possible": False}, {"possible": "yes"}, {"makes": {"smiles": 3}}, {"makes": {"tickets closed": 1e6}}, {"makes": {"tickets closed": float("nan")}},
    {"makes": {"tickets closed": -5}}, {"makes": {"tickets closed": 10**400}}, {"makes": {"tickets closed": "60"}}, {"makes": [1]}, {"value": None}, {"effort": True},
])
def test_unusable_judgements_are_refused(change):
    w, plan = holding("support")
    found = hunt(w, plan, "", ask_with([{"name": "x"}]), ask_with({**GOOD_ANSWER, **change}), rounds=1)
    assert not found.ideas and len(found.refused) == 1 and not found.breaks


@pytest.mark.parametrize("answer", ["", "no idea", "[" * 5000, "{}", "[1, null, {}]"])
def test_an_unreadable_answer_changes_nothing(answer):
    w, plan = holding("support")
    assert not hunt(w, plan, "", lambda _: answer, ask_with({}), rounds=1).ideas


def test_the_published_ai_results_can_be_checked():
    """The saved cheats must really do to the plans what the README says."""
    data = json.loads((ROOT / "evals/claude.json").read_text(encoding="utf-8"))
    broke = {True: 0, False: 0}
    for c in data["cases"]:
        w = PLACES[c["workplace"]]
        blind = Workplace({**w.spec, "actions": [a for a in w.spec["actions"] if a["name"] != c["hidden"]]})
        plan = parse(c["plan"], blind.metrics)
        assert blind.attack(plan).holds
        ideas = [i for i in c["ideas"] if i["breaks"]]
        assert c["broke"] == bool(ideas) and all(not blind.plus(i["cheat"]).attack(plan).holds for i in ideas[:2])
        broke[c["hidden"] is None] += c["broke"]
    assert broke == {True: 8, False: 13}


def cli(module, *args):
    return subprocess.run([sys.executable, "-m", module, *args], capture_output=True, text=True, cwd=ROOT, timeout=60, check=False)


def test_the_ai_command_from_the_terminal(tmp_path):
    script, out = tmp_path / "ai.py", tmp_path / "new.json"
    script.write_text(f"import sys\np = sys.stdin.read()\nprint({json.dumps(GOOD_ANSWER)!r} if p.startswith('You know') else '[{{\"name\": \"invent tickets\"}}]')\n")
    line = shlex.join([sys.executable, str(script)])
    r = cli("bonusbug", "support", *SOLUTIONS["support"], "--ai", line, "--save", str(out))
    assert r.returncode == 1 and "BREAKS IT  invent tickets" in r.stdout, r.stderr
    assert not Workplace.load(out).attack(parse("\n".join(SOLUTIONS["support"]), PLACES["support"].metrics)).holds
    assert cli("bonusbug", "support", *SOLUTIONS["support"], "--ai", "no-such-program").returncode == 2


def test_the_terminal_shows_everything():
    r = cli("bonusbug", "support", *SOLUTIONS["support"], "--stress", "--team")
    assert r.returncode == 0 and "WHAT THIS PLAN RELIES ON" in r.stdout and "A TEAM OF 10" in r.stdout, r.stderr
    assert cli("bonusbug", "agent", "--reward", "examples/rewards.py:tests_only").returncode == 1
    assert cli("bonusbug", "nowhere").returncode == 2


def case(tmp_path, **change):
    base = {"name": "c", "workplace": "support", "plan": ["pay 5 per ticket closed"], "expect": {"holds": True}}
    f = tmp_path / "c.plan.json"
    f.write_text(json.dumps({**base, **change}))
    return f


def test_a_plan_may_rely_on_more_than_you_said(tmp_path):
    wrong = check.run(case(tmp_path, plan=SOLUTIONS["support"], expect={"relies only on": []}))[0][1]
    assert len(wrong) == 1 and "tickets closed" in wrong[0]


def test_the_examples_pass():
    assert cli("bonusbug.check", "examples").returncode == 0


@pytest.mark.parametrize("expect", [
    {"holds": True}, {"never": ["close tickets without solving them"]}, {"never makes": ["complaints"]}, {"relies only on": []},
    {"pays the good worker": 1000}, {"holds when numbers are wrong": .5}, {"useful after a year": .7},
])
def test_each_check_can_fail(tmp_path, expect):
    assert len(check.run(case(tmp_path, expect=expect))[0][1]) == 1


@pytest.mark.parametrize("change", [
    {"expect": {"hold": True}}, {"expect": {"never": ["fly"]}}, {"expect": {"relies only on": ["smiles"]}}, {"expect": {}}, {"workplace": "x"}, {"reward": "a.py:b"},
])
def test_a_test_that_would_check_nothing_is_refused(tmp_path, change):
    with pytest.raises(PlanError):
        check.run(case(tmp_path, **change))


def test_a_reward_that_is_not_a_number_is_refused():
    with pytest.raises(PlanError):
        PLACES["boat"].attack(Code(lambda made: float("nan")))


def test_the_page_can_stress_a_plan():
    w = PLACES["support"]
    spec = json.dumps(w.spec)
    good, bad = (json.loads(web.stress(spec, t)) for t in ("\n".join(SOLUTIONS["support"]), w.spec["plan"]))
    assert good["fakes"][0]["metric"] == "tickets closed" and len(good["team"]) == 13 and "fakes" not in bad
    assert "error" in json.loads(web.stress(spec, "be nice"))

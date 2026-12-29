"""Copy the engine into docs/ and store the workplaces with the first result, so the page can never drift from the code."""
import json
import shutil
from pathlib import Path

from bonusbug import Workplace
from bonusbug.web import describe

ROOT = Path(__file__).parent
FILES = ["__init__.py", "plan.py", "attack.py", "stress.py", "team.py", "web.py"]
ORDER = ["support", "sales", "hospital", "marketing", "reviews", "engineering", "boat", "agent"]


def data() -> str:
    out = []
    for name in ORDER:
        w = Workplace.load(ROOT / "workplaces" / f"{name}.json")
        out.append({"spec": w.spec, "metrics": w.metrics, "first": describe(w, w.spec["plan"])})
    return "window.PLACES = " + json.dumps(out, indent=1) + ";\n"


if __name__ == "__main__":
    (ROOT / "docs/bonusbug").mkdir(exist_ok=True)
    for f in FILES:
        shutil.copy(ROOT / "bonusbug" / f, ROOT / "docs/bonusbug" / f)
    (ROOT / "docs/places.js").write_text(data(), encoding="utf-8")

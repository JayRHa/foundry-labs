"""Write a local Markdown review for two policy snapshots and a change briefing."""
import argparse
import json
import re
from pathlib import Path


def text(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 500:
        raise ValueError("Expected a non-empty label of up to 500 characters")
    return re.sub(r"([^\w .,-])", r"\\\1", " ".join(value.split()))


def groups(snapshot, field):
    values = snapshot[field]
    if not isinstance(values, list):
        raise ValueError(f"{field} must be a list")
    return {text(value) for value in values}


def review(before, after, change):
    if before["policy"] != after["policy"]:
        raise ValueError("Snapshots must refer to the same policy")
    lines = ["# " + text(after["policy"]), "", "Briefing scope — " + text(change["scope"]), "",
             "## Direct target changes", ""]
    changes = []
    for field in ("include", "exclude"):
        old, new = groups(before, field), groups(after, field)
        for label, delta in (("Removed", old - new), ("Added", new - old)):
            for name in sorted(delta):
                changes.append(f"- {label} {field} target **{name}**")
    lines.extend(changes or ["No direct assignment changes."])
    lines += ["", "## Questions for " + text(change["owner"]), "",
              "- Does the proposed audience match the scope in the briefing?",
              "- Which devices are in both included and excluded groups?",
              "- Where are the pilot results for each success criterion?",
              "- Who will verify the rollback plan and when?", "",
              "Proposed rollback — " + text(change["rollback"]), "",
              "Group membership, deployment status and actual impact remain unverified."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before", "after", "change.example"):
        parser.add_argument(name, nargs="?", type=Path, default=Path(__file__).with_name(name + ".json"))
    try:
        paths = vars(parser.parse_args()).values()
        print(review(*(json.loads(p.read_text(encoding="utf-8")) for p in paths)), end="")
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))

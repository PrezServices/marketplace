#!/usr/bin/env python3
"""Stop hook: sends back a reply that shows a shape checkpoint `scripts/checkpoint check` never stamped.

A reply shows a checkpoint when a line of it starts with a first-line label of scripts/checkpoint and a line
starts with `Open questions:` or `Spent so far:`. It passes when a `Checked:` line of it holds the `checked` of
the stamp.json of a shape folder whose checkpoint.md has one of those label lines as its first line. Bold marks
are ignored. Every other reply passes, and so does the reply that follows a refusal: it never blocks twice in a
row. It exits 2 with the reason on stderr. A crash exits 1, which blocks nothing.
"""
import glob, json, os, sys
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader

sys.dont_write_bytecode = True  # loading scripts/checkpoint leaves no __pycache__ there
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _pstack import configured, project_root

CHECKPOINT = os.path.join(os.path.dirname(HERE), "scripts", "checkpoint")
SHOWN = ("Open questions:", "Spent so far:")


def labels():
    """The first-line labels, from the script's own table."""
    loader = SourceFileLoader("pstack_rails_checkpoint", CHECKPOINT)
    script = module_from_spec(spec_from_loader(loader.name, loader))
    loader.exec_module(script)
    return tuple(script.FIRST_LINES)


def plain(line):
    """A line as compared: no byte order mark, bold marks or trailing blanks."""
    return line.removeprefix("\ufeff").replace("**", "").replace("__", "").rstrip()


def stamped(root, openings, checked):
    """True when a shape folder's stamp is one of `checked` and its checkpoint.md opens with one of `openings`."""
    for folder in glob.glob(os.path.join(glob.escape(root), ".pstack-rails", "shapes", "*")):
        try:
            with open(os.path.join(folder, "checkpoint.md"), encoding="utf-8-sig") as handle:
                first = plain(handle.readline())
            with open(os.path.join(folder, "stamp.json"), encoding="utf-8") as handle:
                stamp = json.load(handle)
        except (OSError, ValueError, RecursionError):
            continue
        value = stamp.get("checked") if isinstance(stamp, dict) else None
        if first in openings and isinstance(value, str) and value in checked:
            return True
    return False


def main():
    root = project_root()
    if not configured(root):
        return 0
    try:
        event = json.loads(sys.stdin.buffer.read())
    except (ValueError, RecursionError):
        return 0
    if not isinstance(event, dict) or event.get("stop_hook_active"):
        return 0
    reply = event.get("last_assistant_message")
    if not isinstance(reply, str):
        return 0
    lines = [plain(line) for line in reply.split("\n")]
    starts = labels()
    openings = {line for line in lines if line.startswith(starts)}
    if not openings or not any(line.startswith(SHOWN) for line in lines):
        return 0
    checked = {line.removeprefix("Checked:").strip() for line in lines if line.startswith("Checked:")}
    if stamped(root, openings, checked):
        return 0
    print("pstack-rails: this reply shows a checkpoint with no valid `Checked:` line. Run "
          f'`scripts/checkpoint check <folder>` on its shape folder ("{CHECKPOINT}" check '
          ".pstack-rails/shapes/<slug>), fix what it prints, then reply with the text of checkpoint.md plus the "
          "`Checked:` line it prints.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())

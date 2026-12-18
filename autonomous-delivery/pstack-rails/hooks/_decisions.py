"""The decision log: a tab-separated file a session appends one row to per finished unit,
and reads first when it resumes.

Columns: time, unit, decision, evidence, next. The log lives at `decisions.tsv` in a ticket
folder (tickets/<branch>/decisions.tsv), or at `.pstack/decisions.tsv` inside a repo.
Used by the hooks and by scripts/decide, scripts/review-verdict and scripts/break-check.
"""
import datetime, os

COLUMNS = ("time", "unit", "decision", "evidence", "next")
HEADER = "\t".join(COLUMNS)
TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def find_log(start):
    """The log path found walking up from `start`, or None. Each folder is checked for
    decisions.tsv, then .pstack/decisions.tsv. The walk stops after the folder that holds
    .pstack-rails/ (the workspace root) or at the filesystem root."""
    folder = os.path.realpath(start)
    while True:
        for relative in ("decisions.tsv", os.path.join(".pstack", "decisions.tsv")):
            path = os.path.join(folder, relative)
            if os.path.isfile(path):
                return path
        parent = os.path.dirname(folder)
        if os.path.isdir(os.path.join(folder, ".pstack-rails")) or parent == folder:
            return None
        folder = parent


def now():
    return datetime.datetime.utcnow().strftime(TIME_FORMAT)


def parse_time(text):
    """A log time as a datetime, or None when it is not one."""
    try:
        return datetime.datetime.strptime(text.strip(), TIME_FORMAT)
    except (ValueError, AttributeError):
        return None


def read_rows(path):
    """Every row of the log as a dict keyed by COLUMNS, without the header line."""
    rows = []
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError:
        return rows
    for line in lines:
        if not line.strip() or line.startswith("time\tunit"):
            continue
        fields = line.split("\t")
        fields += [""] * (len(COLUMNS) - len(fields))
        rows.append(dict(zip(COLUMNS, fields[:len(COLUMNS)])))
    return rows


def clean(field):
    return str(field).replace("\t", " ").replace("\r", " ").replace("\n", " ").strip()


def append_row(path, unit, decision, evidence, next_step):
    """Append one row stamped with the current UTC time; create the file with its header when missing."""
    row = "\t".join([now(), clean(unit), clean(decision), clean(evidence), clean(next_step)])
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    new = not os.path.isfile(path) or os.path.getsize(path) == 0
    with open(path, "a", encoding="utf-8") as handle:
        if new:
            handle.write(HEADER + "\n")
        elif not _ends_with_newline(path):
            handle.write("\n")
        handle.write(row + "\n")
    return row


def _ends_with_newline(path):
    with open(path, "rb") as handle:
        handle.seek(-1, os.SEEK_END)
        return handle.read(1) == b"\n"

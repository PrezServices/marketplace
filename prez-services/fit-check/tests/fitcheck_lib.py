"""Shared helpers for the fit-check tests and the live harness.

Pure standard library. Nothing here calls a model or the network.
"""

import os
import re

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
PLUGIN_DIR = os.path.dirname(TESTS_DIR)
REPO_ROOT = os.path.dirname(os.path.dirname(PLUGIN_DIR))
FIXTURES_DIR = os.path.join(PLUGIN_DIR, "fixtures")
SKILL_PATH = os.path.join(PLUGIN_DIR, "skills", "fit-check", "SKILL.md")

BOOKING_LINK = "https://prez.services/conversemos"
SHARE_EMAIL = "andres@prez.services"

# The words that must never appear anywhere. Built from parts so this file does
# not contain the literal itself.
FORBIDDEN_RE = re.compile(r"\b" + "a" + "i" + r"[\s_-]*" + "o" + "s" + r"\b", re.IGNORECASE)
# A command line of the online-service CLI, or the bare tool name.
GH_RE = re.compile(r"(?<![\w-])g" + "h" + r"(?![\w-])")

LANGS = ("es", "en")
OUTCOMES = ("not-a-fit", "diagnostico", "sprint")

# Recommendation value (the text after the heading) per outcome and language.
RECOMMENDATION = {
    "not-a-fit": {"es": "No es un buen ajuste por ahora", "en": "Not a good fit for now"},
    "diagnostico": {"es": "Diagnóstico de 30 minutos", "en": "30-minute Diagnóstico"},
    "sprint": {"es": "Sprint acotado en un proceso", "en": "Scoped sprint on one process"},
}

# Headings of fit-check.md that must be present, per language.
RESULT_HEADINGS = {
    "es": [
        "# Prez Fit Check:",
        "## Dónde se frena el trabajo",
        "## Cuello de botella principal:",
        "## Procesos candidatos",
        "## Recomendación:",
        "## Lo que no sabemos",
    ],
    "en": [
        "# Prez Fit Check:",
        "## Where work slows down",
        "## Main bottleneck:",
        "## Candidate processes",
        "## Recommendation:",
        "## What we do not know",
    ],
}
RECOMMENDATION_HEADING = {"es": "## Recomendación:", "en": "## Recommendation:"}
BOTTLENECKS = {"es": ("Adopción", "Confianza", "Velocidad"), "en": ("Adoption", "Trust", "Speed")}
CONFIDENCE_LINE = {"es": "Confianza en esta lectura:", "en": "Confidence in this reading:"}
CLOSING_LINE = {
    "es": "Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.",
    "en": "This report was generated on your machine. It was not sent to anyone. You decide whether to share it.",
}

# Headings of prep-diagnostico.md, per language.
PREP_HEADINGS = {
    "es": [
        "# Prep del Diagnóstico:",
        "## Procesos candidatos",
        "## Respuestas clave",
        "## Lo que no sabemos",
        "## Agenda sugerida (30 min)",
    ],
    "en": [
        "# Diagnóstico prep:",
        "## Candidate processes",
        "## Key answers",
        "## What we do not know",
        "## Suggested agenda (30 min)",
    ],
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
URL_RE = re.compile(r"(?:https?://|www\.)[^\s)>\]`]+", re.IGNORECASE)
REPO_URL_RE = re.compile(r"(?:github\.com|gitlab\.com|bitbucket\.org)[/:]\S+", re.IGNORECASE)

REC_MARK_START = "<!-- recorded:start -->"
REC_MARK_END = "<!-- recorded:end -->"


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def plugin_text_files():
    """Every text file of the plugin, as absolute paths, skipping caches."""
    out = []
    for base, dirs, files in os.walk(PLUGIN_DIR):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
        for name in files:
            if name.endswith((".pyc", ".DS_Store")):
                continue
            out.append(os.path.join(base, name))
    return sorted(out)


def parse_frontmatter(text):
    """Return (dict, body) for a file that starts with a --- block.

    Handles `key: value` and folded `key: >-` scalars, which is all the skill uses.
    """
    if not text.startswith("---\n"):
        raise ValueError("no frontmatter")
    end = text.index("\n---\n", 4)
    block, body = text[4:end], text[end + 5:]
    data, key = {}, None
    for line in block.split("\n"):
        m = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if m and not line.startswith(" "):
            key, val = m.group(1), m.group(2)
            data[key] = "" if val in (">-", ">", "|", "|-") else val
        elif key is not None and line.startswith(" "):
            data[key] = (data[key] + " " + line.strip()).strip()
    return data, body


def fixture_path(lang, outcome):
    return os.path.join(FIXTURES_DIR, "%s-%s.md" % (lang, outcome))


def parse_fixture(path):
    """Parse a fixture file into its declared fields and its recorded sections."""
    text = read(path)
    meta = {}
    for key in ("expected", "language", "mode", "share", "early-stop"):
        m = re.search(r"^%s:\s*(\S.*?)\s*$" % key, text, re.MULTILINE)
        meta[key] = m.group(1) if m else None
    persona = section(text, "## Persona", stop=("<!-- recorded:start -->",))
    recorded = ""
    if REC_MARK_START in text and REC_MARK_END in text:
        recorded = text.split(REC_MARK_START, 1)[1].split(REC_MARK_END, 1)[0]
    return {
        "path": path,
        "text": text,
        "meta": meta,
        "persona": persona,
        "recorded": recorded,
        "result": fenced_after(recorded, "### Result"),
        "prep": fenced_after(recorded, "### Prep sheet"),
    }


def section(text, heading, stop=()):
    """Text from `heading` to the next `## ` heading or a stop marker."""
    if heading not in text:
        return ""
    rest = text.split(heading, 1)[1]
    cut = len(rest)
    for marker in ("\n## ",) + tuple(stop):
        i = rest.find(marker)
        if i != -1:
            cut = min(cut, i)
    return rest[:cut].strip()


def fenced_after(text, heading):
    """The body of the first ```markdown fence after `heading`, or ''."""
    if heading not in text:
        return ""
    rest = text.split(heading, 1)[1]
    m = re.search(r"```markdown\n(.*?)\n```", rest, re.DOTALL)
    return m.group(1) if m else ""


def recorded_tool_calls(recorded):
    """The entries of a fixture's `### Tool calls` section, one string per `- turn N: ...` entry."""
    if "### Tool calls" not in recorded:
        return []
    body = recorded.split("### Tool calls", 1)[1].split("### Transcript", 1)[0]
    entries, current = [], None
    for line in body.split("\n"):
        if line.startswith("- turn "):
            current = [line]
            entries.append(current)
        elif current is not None:
            current.append(line)
    return ["\n".join(e).strip() for e in entries]


def recommendation_of(result_md):
    """The recommendation value of a fit-check.md, in either language, or None."""
    m = re.search(r"^## (?:Recomendación|Recommendation):\s*(.+?)\s*$", result_md, re.MULTILINE)
    return m.group(1) if m else None


def outcome_of(result_md):
    """Map the recommendation value to an outcome key, or None."""
    value = recommendation_of(result_md)
    if value is None:
        return None
    for outcome, per_lang in RECOMMENDATION.items():
        if value in per_lang.values():
            return outcome
    return None


def recommendation_body(result_md):
    """The text under the recommendation heading, up to the next heading."""
    m = re.search(r"^## (?:Recomendación|Recommendation):.*?\n(.*?)(?=^## |\Z)", result_md, re.MULTILINE | re.DOTALL)
    return m.group(1).strip() if m else ""


def recommendation_section(result_md):
    """The recommendation heading line plus its body."""
    m = re.search(r"^## (?:Recomendación|Recommendation):.*$", result_md, re.MULTILINE)
    return (m.group(0) if m else "") + "\n" + recommendation_body(result_md)


def check_routing(result_md, outcome):
    """A Diagnóstico or sprint recommendation names the 30-minute Diagnóstico and the plain booking link."""
    if outcome not in ("diagnostico", "sprint"):
        return []
    problems = []
    if BOOKING_LINK not in recommendation_body(result_md):
        problems.append("recommendation body lacks the booking link")
    if "Diagnóstico" not in recommendation_section(result_md):
        problems.append("recommendation does not route through the Diagnóstico")
    return problems


NONE_CHOSEN_RE = re.compile(r"^(?:Ninguno elegido|None chosen) · ", re.MULTILINE)


def candidate_section(md, lang):
    """The text under the candidate-processes heading, up to the next `## ` heading, or ''."""
    heading = RESULT_HEADINGS[lang][3]
    if heading not in md:
        return ""
    rest = md.split(heading, 1)[1]
    m = re.search(r"^## ", rest, re.MULTILINE)
    return rest[: m.start()] if m else rest


def candidate_entries(md, lang):
    """The numbered candidate lines of a result or prep sheet."""
    return re.findall(r"^\d+\. .+$", candidate_section(md, lang), re.MULTILINE)


def check_candidates(md, lang, early_stop=False):
    """The candidate list holds the two or three processes offered in H1, numbered.

    When none was chosen, an unnumbered `Ninguno elegido · Por qué:` line sits above the list and the list is
    still there. Only an early stop (H1 never reached) may hold fewer than two, and it must say why in that line."""
    problems = []
    section = candidate_section(md, lang)
    entries = candidate_entries(md, lang)
    note = NONE_CHOSEN_RE.search(section)
    if len(entries) > 3:
        problems.append("%d candidate processes, at most 3" % len(entries))
    if early_stop:
        if len(entries) < 2 and not note:
            problems.append("an early stop with fewer than 2 candidates must say why in a 'none chosen' line")
    elif len(entries) < 2:
        problems.append("%d numbered candidate processes, 2 to 3 needed" % len(entries))
    if any(NONE_CHOSEN_RE.match(re.sub(r"^\d+\. ", "", e)) for e in entries):
        problems.append("'none chosen' is a numbered entry, it must be an unnumbered line above the list")
    if note and entries and note.start() > section.index(entries[0]):
        problems.append("the 'none chosen' line must come before the list")
    return problems


def check_result_shape(result_md, lang, early_stop=False):
    """Return a list of problems with a fit-check.md, empty when it follows the template."""
    problems = []
    for heading in RESULT_HEADINGS[lang]:
        if heading not in result_md:
            problems.append("missing heading %r" % heading)
    if CONFIDENCE_LINE[lang] not in result_md:
        problems.append("missing confidence line %r" % CONFIDENCE_LINE[lang])
    if CLOSING_LINE[lang] not in result_md:
        problems.append("missing closing line")
    if not any(name in result_md for name in BOTTLENECKS[lang]):
        problems.append("no bottleneck category named")
    if not re.search(r"^## (?:Cuello de botella principal|Main bottleneck):\s*\S", result_md, re.MULTILINE):
        problems.append("main bottleneck heading has no value")
    problems += check_candidates(result_md, lang, early_stop)
    return problems


def check_prep_shape(prep_md, lang):
    return ["missing prep heading %r" % h for h in PREP_HEADINGS[lang] if h not in prep_md]


def stray_contacts(text):
    """Emails, URLs and repo URLs in `text` that are not on the allow list."""
    problems = []
    for email in EMAIL_RE.findall(text):
        if email.lower() != SHARE_EMAIL:
            problems.append("email %s" % email)
    for url in URL_RE.findall(text):
        if url.rstrip(".,;:") != BOOKING_LINK:
            problems.append("url %s" % url)
    for repo in REPO_URL_RE.findall(text):
        problems.append("repo url %s" % repo)
    return problems

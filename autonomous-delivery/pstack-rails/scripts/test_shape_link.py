#!/usr/bin/env python3
"""Tests for scripts/shape-link: drives the real script in throwaway workspaces whose origin is only a URL in the
git config, and reads each printed link back with urllib.parse.

Run: python3 scripts/test_shape_link.py
"""
import os, shutil, subprocess, sys, tempfile
from urllib.parse import parse_qs, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "shape-link")

# Nothing here reads or writes the user's git config.
ENV = {**{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}

ORIGIN = "https://github.com/Acme/meta.git"
CONFIG = """# pstack-rails config

## Tracker

- **Adapter:** `linear`
- **Shape runs:** `cloud`
- **Shape environment:** `Big box`
- **Shape repos:** `Acme/meta, acme/app`

| Line | Values | When it is missing |
| --- | --- | --- |
| `Shape repos` | the repos | none |
"""


def lines(environment=None, repos=None):
    """A config whose two lines hold these values as written; None leaves the line out."""
    text = "## Tracker\n\n"
    if environment is not None:
        text += f"- **Shape environment:** {environment}\n"
    if repos is not None:
        text += f"- **Shape repos:** {repos}\n"
    return text


def workspace(base, config=CONFIG, origin=ORIGIN, name="meta"):
    root = os.path.join(base, name)
    subprocess.run(["git", "init", "-q", root], env=ENV, check=True, capture_output=True)
    if origin is not None:
        subprocess.run(["git", "-C", root, "remote", "add", "origin", origin], env=ENV, check=True,
                       capture_output=True)
    os.makedirs(os.path.join(root, ".pstack-rails"))
    with open(os.path.join(root, ".pstack-rails", "config.md"), "w", encoding="utf-8") as handle:
        handle.write(config)
    return root


def run(cwd, *args, env=ENV):
    return subprocess.run([SCRIPT, *args], cwd=cwd, env=env, capture_output=True, text=True, timeout=20)


def query(done):
    """{name: value} of the printed link, or None when there is no link of that form."""
    out = done.stdout
    if done.returncode or done.stderr or not out.startswith("https://claude.ai/code?") or out.count("\n") != 1:
        return None
    try:
        found = parse_qs(urlsplit(out.strip()).query, strict_parsing=True)
    except ValueError:
        return None
    return {name: values[0] if len(values) == 1 else values for name, values in found.items()}


def linked(done, idea, repositories, environment=None):
    want = {"prompt": f"/pstack-rails:shape {idea}", "repositories": repositories}
    if environment is not None:
        want["environment"] = environment
    got = query(done)
    return [] if got == want else [f"want {want}, got {got or (done.returncode, done.stdout, done.stderr)}"]


def refused(done, code, *parts):
    ok = done.returncode == code and not done.stdout and done.stderr.startswith("shape-link: ")
    ok = ok and all(part in done.stderr for part in parts)
    return [] if ok else [f"want exit {code} naming {parts}, got {(done.returncode, done.stdout, done.stderr)}"]


def the_idea_comes_back_as_typed(base):
    root = workspace(base)
    problems = []
    for idea in ('a "quoted" idea', "it's the school's app", "inscripción de niños, año 2027: ¿cuánto?",
                 "reports & invoices", "#1 + 100% of $HOME `ls`", "first line\nsecond line", "a/b?c=d&e=f",
                 "-5% for siblings"):
        done = run(root, idea)
        problems += linked(done, idea, "Acme/meta,acme/app", "Big box")
        url = done.stdout.strip()
        problems += [f"{idea!r}: the link holds {char!r}" for char in " \"'#+" if char in url]
        if url.count("&") != 2:
            problems.append(f"{idea!r}: want only the two & that part the three values: {url}")
    return problems


def the_values_are_in_order_and_fully_encoded(base):
    done = run(workspace(base), "  add a & b  ")
    want = ("https://claude.ai/code?prompt=%2Fpstack-rails%3Ashape%20add%20a%20%26%20b"
            "&repositories=Acme%2Fmeta%2Cacme%2Fapp&environment=Big%20box\n")
    return [] if done.stdout == want else [f"got {done.stdout!r} {done.stderr!r}"]


def repos_come_from_the_origin_the_config_and_the_arguments(base):
    root = workspace(base, lines(repos="acme/app, ACME/META"))
    return linked(run(root, "idea", "acme/APP", "other/lib", "acme/meta"), "idea", "Acme/meta,acme/app,other/lib")


def backticks_may_be_around_the_value_or_each_repo(base):
    problems = []
    for number, repos in enumerate(("acme/app, acme/web", "`acme/app, acme/web`", "`acme/app`, `acme/web`",
                                    "`acme/app`, acme/web,")):
        root = workspace(base, lines(environment="env_1", repos=repos), name=f"w{number}")
        problems += linked(run(root, "idea"), "idea", "Acme/meta,acme/app,acme/web", "env_1")
    return problems


def a_missing_line_is_left_out(base):
    problems = []
    for number, (environment, repos) in enumerate((
            (None, None), ("none", "none"), ("`none`", "`None`"), ("", ""),
            ("`<name of the cloud environment, or none>`", "`<owner/repo, owner/repo>`"))):
        root = workspace(base, lines(environment, repos), name=f"w{number}")
        problems += linked(run(root, "idea", "acme/app"), "idea", "Acme/meta,acme/app")
    return problems


def one_repo_is_refused(base):
    root = workspace(base, lines())
    return (refused(run(root, "idea"), 1, "only Acme/meta", "a repo the idea touches")
            + refused(run(root, "idea", "acme/META"), 1, "only Acme/meta"))


def a_bad_repo_is_named(base):
    root = workspace(base)
    problems = []
    for bad in ("app", "acme/app/more", "acme/a b", "https://github.com/acme/app", ""):
        problems += refused(run(root, "idea", bad), 2, f'not an owner/repo: "{bad}"')
    other = workspace(base, lines(repos="acme/app; acme/web"), name="other")
    return problems + refused(run(other, "idea"), 2, 'not an owner/repo: "acme/app; acme/web"')


def a_bad_argument_is_refused(base):
    root = workspace(base)
    return (refused(run(root), 2, "bad arguments") + refused(run(root, " \n "), 2, "the idea is blank")
            + refused(run(root, "--nope"), 2, "bad arguments"))


def each_origin_form_names_the_repo(base):
    problems = []
    for number, origin in enumerate((
            "https://github.com/Acme/meta", "https://github.com/Acme/meta.git/", "https://github.com/Acme/meta/",
            "https://x-access-token:secret@github.com/Acme/meta.git", "http://me@127.0.0.1:8080/git/Acme/meta",
            "ssh://git@github.com:22/Acme/meta.git", "git@github.com:Acme/meta.git", "github.com:Acme/meta")):
        root = workspace(base, origin=origin, name=f"w{number}")
        done = run(root, "idea")
        problems += [f"{origin}: {problem}" for problem in linked(done, "idea", "Acme/meta,acme/app", "Big box")]
        if "secret" in done.stdout + done.stderr:
            problems.append(f"{origin}: the credential is printed")
    return problems


def an_origin_that_names_no_repo_is_refused(base):
    problems = []
    for number, origin in enumerate((None, "https://user:secret@github.com/alone", "/srv/git/meta.git",
                                     "file:///srv/git/meta.git")):
        root = workspace(base, origin=origin, name=f"w{number}")
        done = run(root, "idea", "acme/app", "acme/web")
        problems += refused(done, 1, "cannot name the workspace's repo")
        if "secret" in done.stderr:
            problems.append(f"{origin}: the credential is printed")
    return problems


def a_linked_rails_folder_names_the_repo_that_holds_it(base):
    root = workspace(base)
    beside = os.path.join(base, "beside")
    os.makedirs(os.path.join(beside, "app"))
    os.symlink(os.path.join(root, ".pstack-rails"), os.path.join(beside, ".pstack-rails"))
    problems = []
    for cwd in (beside, os.path.join(beside, "app")):
        problems += linked(run(cwd, "idea"), "idea", "Acme/meta,acme/app", "Big box")
    return problems


def git_variables_of_another_repo_are_ignored(base):
    root = workspace(base)
    other = workspace(base, origin="https://github.com/else/where", name="other")
    done = run(root, "idea", env={**ENV, "GIT_DIR": os.path.join(other, ".git")})
    return linked(done, "idea", "Acme/meta,acme/app", "Big box")


def no_workspace_is_refused(base):
    return refused(run(base, "idea", "acme/app", "acme/web"), 2, "no .pstack-rails/config.md")


CASES = [
    the_idea_comes_back_as_typed,
    the_values_are_in_order_and_fully_encoded,
    repos_come_from_the_origin_the_config_and_the_arguments,
    backticks_may_be_around_the_value_or_each_repo,
    a_missing_line_is_left_out,
    one_repo_is_refused,
    a_bad_repo_is_named,
    a_bad_argument_is_refused,
    each_origin_form_names_the_repo,
    an_origin_that_names_no_repo_is_refused,
    a_linked_rails_folder_names_the_repo_that_holds_it,
    git_variables_of_another_repo_are_ignored,
    no_workspace_is_refused,
]

failed = 0
for case in CASES:
    base = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-shape-link-"))
    try:
        problems = case(base)
    finally:
        shutil.rmtree(base)
    if problems:
        failed += 1
        print(f"FAIL {case.__name__}: " + "; ".join(problems))
print(f"{len(CASES) - failed}/{len(CASES)} pass")
sys.exit(1 if failed else 0)

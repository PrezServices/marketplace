#!/usr/bin/env python3
"""PreToolUse guard on Agent and Task: a subagent runs as a pstack agent.

Passes pstack:poteto-agent, pstack:comment-sicko, a read-only Explore agent,
and any agent whose prompt names the absolute path of an installed pstack
SKILL.md (how pstack's own why, swarm, reflect, arena and interrogate start
general-purpose agents). Refuses everything else, naming the fix. A pstack:poteto-agent call must also
pass model and effort: the agent file's own model line is a Cursor slug.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _pstack import BRIEF, POTETO_AGENT, RULE, allowed, deny, read_event, shown

event = read_event()
tool_input = event.get("tool_input") or {}
agent_type = tool_input.get("subagent_type")
agent_type = agent_type if isinstance(agent_type, str) else None
if not allowed(agent_type, str(tool_input.get("prompt") or "")):
    named = "no subagent_type" if agent_type is None else f'subagent_type "{shown(agent_type)}"'
    deny(f"{RULE} This agent has {named}, which is not a pstack agent. {BRIEF}")
if agent_type == POTETO_AGENT:
    missing = [key for key in ("model", "effort") if not tool_input.get(key)]
    if missing:
        deny(f"{RULE} This {POTETO_AGENT} call has no {' and no '.join(missing)}. Pass both on every call, from the "
             "role's line in .claude/rules/pstack-models.md (the agent file's own model line is not the rule).")

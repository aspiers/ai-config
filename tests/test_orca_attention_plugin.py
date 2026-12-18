#!/usr/bin/env python3
"""
Test suite for the attention-cycling Orca plugin.

Checks the manifest against the rules Orca enforces that matter here (worker
commands need a `main` entry, every keybinding names a contributed command
with a matching context) and drives the worker entry under Node against a
fake host to pin which agents it picks and which host calls it makes.
"""

from __future__ import annotations

import json
import subprocess
import unittest
from pathlib import Path

PLUGIN_DIR = Path(__file__).parents[1] / "orca-plugins" / "attention-cycling"
MANIFEST = json.loads((PLUGIN_DIR / "orca-plugin.json").read_text())

NOW = 10_000_000
MINUTE = 60_000

# The harness reads a scenario as JSON: the host's workspaces, agents per
# workspace, the focused workspace's terminals, and the presses to make.
NODE_HARNESS = """
const m = await import(process.argv[1]);
const scenario = JSON.parse(process.argv[2]);
const calls = [];
const host = {
  call: async (method, params) => {
    calls.push([method, params ?? null]);
    if (method === 'workspace.list') return { workspaces: scenario.workspaces, truncated: false };
    if (method === 'agents.list') {
      const agents = scenario.agents[params.workspaceId];
      if (!agents) throw Object.assign(new Error('gone'), { code: 'invalid_params' });
      return { agents };
    }
    if (method === 'workspace.readContext') {
      return { branch: 'b', displayName: 'w', terminals: scenario.focused.map((id) => ({ id })) };
    }
    if (method === 'terminal.focus') return { focused: true };
    throw new Error('unexpected ' + method);
  },
};
const registered = [];
const handlers = [];
m.default({
  host,
  commands: { register: (id) => registered.push(id) },
  panels: { handle: (name) => handlers.push(name) },
});
const memory = { last: scenario.last ?? null };
const results = [];
for (const direction of scenario.presses) {
  results.push(await m.cycle(host, direction, memory, scenario.now));
}
const focused = calls.filter(([method]) => method === 'terminal.focus').map(([, p]) => p.terminalId);
const listed = calls.filter(([method]) => method === 'agents.list').map(([, p]) => p.workspaceId);
console.log(JSON.stringify({ registered, handlers, results, focused, listed }));
"""


def workspace(wid: str, terminals: int = 1) -> dict:
    return {"id": wid, "status": {"state": "done", "terminalCount": terminals}}


def agent(terminal: str | None, state: str, started: int) -> dict:
    return {
        "terminalId": terminal,
        "title": terminal,
        "agent": "claude",
        "state": state,
        "stateStartedAt": started,
    }


def run(scenario: dict) -> dict:
    scenario = {"now": NOW, "focused": [], **scenario}
    completed = subprocess.run(
        [
            "node",
            "--input-type=module",
            "-e",
            NODE_HARNESS,
            str(PLUGIN_DIR / "main.mjs"),
            json.dumps(scenario),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(completed.stdout)


TWO_WORKSPACES = {
    "workspaces": [workspace("w1"), workspace("w2"), workspace("idle", terminals=0)],
    "agents": {
        "w1": [
            agent("done-new", "done", NOW - 1 * MINUTE),
            agent("working", "working", NOW - 1 * MINUTE),
            agent("stale", "done", NOW - 31 * MINUTE),
        ],
        "w2": [
            agent("waiting-old", "waiting", NOW - 9 * MINUTE),
            agent("blocked-new", "blocked", NOW - 2 * MINUTE),
            agent(None, "waiting", NOW),
        ],
    },
}


class ManifestTests(unittest.TestCase):
    def test_worker_commands_have_a_main_entry_that_exists(self) -> None:
        worker_commands = [
            c for c in MANIFEST["contributes"]["commands"] if "action" not in c
        ]
        self.assertTrue(worker_commands)
        self.assertEqual(MANIFEST["execution"], "trusted-worker")
        self.assertTrue((PLUGIN_DIR / MANIFEST["main"]).is_file())

    def test_keybindings_reference_commands_with_matching_context(self) -> None:
        commands = {c["id"]: c for c in MANIFEST["contributes"]["commands"]}
        for binding in MANIFEST["contributes"]["keybindings"]:
            command = commands[binding["command"]]
            self.assertEqual(binding.get("when"), command.get("context", "global"))

    def test_asks_only_for_the_capabilities_it_calls(self) -> None:
        self.assertEqual(
            sorted(c["kind"] for c in MANIFEST["capabilities"]),
            ["agent:read", "workspace:read", "workspace:write"],
        )


class WorkerEntryTests(unittest.TestCase):
    def test_registers_both_commands_and_the_test_handler(self) -> None:
        result = run({**TWO_WORKSPACES, "presses": []})

        self.assertEqual(
            sorted(result["registered"]),
            ["next-attention-agent", "previous-attention-agent"],
        )
        self.assertEqual(result["handlers"], ["cycle"])

    def test_without_a_known_current_agent_next_starts_from_the_top(self) -> None:
        # The last jump's terminal is not in the focused workspace, so the
        # person has moved on and the cycle restarts.
        result = run({**TWO_WORKSPACES, "last": "done-new", "presses": ["next"]})

        self.assertEqual(result["focused"], ["blocked-new"])

    def test_steps_from_the_last_jump_while_its_workspace_is_focused(self) -> None:
        scenario = {**TWO_WORKSPACES, "focused": ["waiting-old", "blocked-new"]}
        nexts = run({**scenario, "last": "blocked-new", "presses": ["next"]})
        wraps = run({**scenario, "last": "blocked-new", "presses": ["previous"]})

        self.assertEqual(nexts["focused"], ["waiting-old"])
        self.assertEqual(wraps["focused"], ["done-new"])

    def test_previous_without_a_current_agent_starts_from_the_end(self) -> None:
        result = run({**TWO_WORKSPACES, "presses": ["previous"]})

        self.assertEqual(result["focused"], ["done-new"])

    def test_skips_working_stale_and_terminal_less_agents(self) -> None:
        scenario = {
            **TWO_WORKSPACES,
            "focused": ["waiting-old", "blocked-new", "done-new"],
            "presses": ["next"] * 3,
        }
        result = run(scenario)

        self.assertEqual(result["focused"], ["blocked-new", "waiting-old", "done-new"])

    def test_queries_only_workspaces_with_terminals_and_survives_a_vanished_one(
        self,
    ) -> None:
        scenario = {
            "workspaces": [workspace("gone"), workspace("w1"), workspace("idle", 0)],
            "agents": {"w1": [agent("t1", "waiting", NOW)]},
            "presses": ["next"],
        }
        result = run(scenario)

        self.assertEqual(sorted(result["listed"]), ["gone", "w1"])
        self.assertEqual(result["focused"], ["t1"])

    def test_reports_when_no_agent_needs_attention(self) -> None:
        scenario = {
            "workspaces": [workspace("w1")],
            "agents": {"w1": [agent("t1", "working", NOW)]},
            "presses": ["next"],
        }
        result = run(scenario)

        self.assertEqual(result["results"], ["No agent needs attention"])
        self.assertEqual(result["focused"], [])


if __name__ == "__main__":
    unittest.main()

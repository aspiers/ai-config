// Orca plugin worker entry. Jumps to the previous or next agent needing
// attention through Orca's host API, in-process: spawning the orca CLI three
// times per key press cost about 0.9 s.

// Agents that need a person outrank finished ones, as in Orca's "Smart" sort.
const ATTENTION_PRIORITY = { blocked: 2, waiting: 2, done: 1 };
// Mirrors Orca's AGENT_STATUS_STALE_AFTER_MS: an older completion has aged out
// of the sidebar's "done" class, so it stops needing attention.
const DONE_STALE_AFTER_MS = 30 * 60 * 1000;

export function needsAttention(agent, nowMs) {
  if (!agent.terminalId || !(agent.state in ATTENTION_PRIORITY)) return false;
  return agent.state !== "done" || nowMs - agent.stateStartedAt <= DONE_STALE_AFTER_MS;
}

export function attentionAgents(agents, nowMs) {
  return agents
    .filter((agent) => needsAttention(agent, nowMs))
    .sort(
      (a, b) =>
        ATTENTION_PRIORITY[b.state] - ATTENTION_PRIORITY[a.state] ||
        b.stateStartedAt - a.stateStartedAt,
    );
}

export function targetAgent(candidates, currentTerminalId, direction) {
  if (candidates.length === 0) return null;
  const current = candidates.findIndex((a) => a.terminalId === currentTerminalId);
  if (current === -1) return candidates[direction === "next" ? 0 : candidates.length - 1];
  const step = direction === "next" ? 1 : -1;
  return candidates[(current + step + candidates.length) % candidates.length];
}

async function listAgents(host) {
  const { workspaces } = await host.call("workspace.list", { includeStatus: true });
  const withTerminals = workspaces.filter((w) => (w.status?.terminalCount ?? 0) > 0);
  const lists = await Promise.all(
    withTerminals.map((w) =>
      host.call("agents.list", { workspaceId: w.id }).then(
        (r) => r.agents,
        () => [], // a workspace removed since workspace.list answered
      ),
    ),
  );
  return lists.flat();
}

// The host API cannot say which pane has focus, so the last pane this plugin
// focused stands in for it while its workspace stays the focused one.
export async function cycle(host, direction, memory, nowMs = Date.now()) {
  const [agents, context] = await Promise.all([
    listAgents(host),
    host.call("workspace.readContext"),
  ]);
  const focusedTerminals = new Set(context?.terminals.map((t) => t.id) ?? []);
  const current = focusedTerminals.has(memory.last) ? memory.last : null;
  const target = targetAgent(attentionAgents(agents, nowMs), current, direction);
  if (!target) return "No agent needs attention";
  await host.call("terminal.focus", { terminalId: target.terminalId });
  memory.last = target.terminalId;
  return `${target.state} ${target.agent ?? "agent"}: ${target.title ?? target.terminalId}`;
}

export default function activate(orca) {
  const memory = { last: null };
  for (const direction of ["next", "previous"]) {
    orca.commands.register(`${direction}-attention-agent`, () =>
      cycle(orca.host, direction, memory),
    );
  }
  // Lets `orca plugin dev request <dir> cycle` exercise the real host path
  // without a key press.
  orca.panels.handle("cycle", (input) => cycle(orca.host, input?.direction ?? "next", memory));
}

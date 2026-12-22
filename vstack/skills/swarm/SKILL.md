---
name: swarm
description: "Spend cheap parallel compute for breadth across disjoint angles, then one strong lossless pass for truth: optional scouts, 0 to 30 parallel workers, one strong synthesis that reads every report unfiltered, and optional spikes to test what it found. Runs as a Claude Code Workflow. Use for /vstack:swarm, 'swarm this', 'fan out', parallel research, audits, coverage or races."
---

# Swarm

Cheap parallel workers for breadth across **disjoint** angles, then one strong lossless pass for truth. Run it as one Claude Code Workflow script, so worker reports stay on disk and out of this chat.

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`. Invoking this skill is the user's opt-in to a workflow. Inside a vstack run, only tier 1 or 2 swarms; workers never start agents.

## 1. Frame

1. State the done predicate and what the swarm returns: a synthesis, a ranked list, a verdict per slice, a race winner.
2. Choose the shape. **Slices** (coverage: each worker a disjoint angle or area), a **race** (N workers on the same brief; declare `first pass`, `rank all` or `best-of` before spawning), or a mix.
3. Size it to the real unknowns: 0 to 30 workers. Skip the swarm when a few files or one query settle it.
4. Pick the output folder `OUT`: `RUN/research/swarm-<slug>/` inside a vstack run, otherwise `~/.claude/vstack/research/<repo>/swarm-<slug>/`.
5. Pick models. Read-only workers and scouts run on the `swarm workers` line of `~/.claude/rules/pstack-models.md`, else the `workers` line (`builders` in an older file) of `~/.claude/rules/vstack-models.md` (default `opus medium`). A worker that must write or run code takes that `workers` line. The strong pass takes its `orchestrator` line (default `opus high`).

## 2. The pipeline (stages 0 and 3 are optional; never skip stage 2)

- **Stage 0: scout** (when you're cold and don't know the real tracks). 3 to 5 quick `Explore` scouts map the terrain. One schema-forced agent turns their reports into the concrete list of disjoint tracks.
- **Stage 1: parallel workers.** One per track. Pick lenses that don't overlap: prior art and postmortems, primary source and specs, correctness and edge cases, simplify or delete half, API and boundaries, adversarial or negative search, live data and economics, physical floor, hot-path performance and UX torture, plus one or two wildcards. Each writes its raw report to `OUT/worker-<name>.md` and returns a compact summary: verdict (`PASS`, `ISSUES` or `BLOCKED`), concrete numbers, `file:line` or URLs, and contradictions first.
- **Stage 2: one lossless strong pass.** One strong agent reads **every** raw report file in full: no summaries, no pre-filtering. It spot-checks the high-impact claims against the real files and numbers, writes `OUT/synthesis.md`, and returns the synthesis plus any open hypotheses worth a spike.
- **Stage 3: spikes** (when stage 2 left load-bearing guesses, risky fixes or performance claims). A second parallel fan-out runs cheap spikes, prototypes, benchmarks or profiles against the real system. If a measurement contradicts the synthesis, feed the results to the strong agent once to revise. Stop as soon as nothing real turns up.

## 3. Run it

Call the Workflow tool with a script in this shape. Fill the tracks, prompts and models; keep the stages.

```js
export const meta = {
  name: 'swarm',
  description: 'Scout, fan out cheap workers, one strong synthesis, optional spikes',
  phases: [{ title: 'Scout' }, { title: 'Workers' }, { title: 'Synthesis' }, { title: 'Spikes' }],
}
const { goal, out, tracks: given, scout, workerModel, strongModel } = args
const TRACKS = { type: 'object', properties: { tracks: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, brief: { type: 'string' } }, required: ['name', 'brief'] } } }, required: ['tracks'] }
const REPORT = { type: 'object', properties: { verdict: { enum: ['PASS', 'ISSUES', 'BLOCKED'] }, summary: { type: 'string' }, path: { type: 'string' } }, required: ['verdict', 'summary', 'path'] }
const SYNTH = { type: 'object', properties: { synthesis: { type: 'string' }, spikes: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, brief: { type: 'string' } }, required: ['name', 'brief'] } } }, required: ['synthesis', 'spikes'] }

let tracks = given
if (scout) {
  phase('Scout')
  const notes = (await parallel(scout.map((s, i) => () =>
    agent(`Scout for: ${goal}\nAngle: ${s}\nMap the terrain in under 300 words with file:line or URLs.`, { label: `scout-${i}`, agentType: 'Explore', model: workerModel })))).filter(Boolean)
  tracks = (await agent(`Goal: ${goal}\nScout notes:\n${notes.join('\n---\n')}\nReturn 3-12 disjoint tracks for parallel workers.`, { schema: TRACKS, effort: 'low' })).tracks
}

phase('Workers')
const reports = (await parallel(tracks.map(t => () =>
  agent(`Goal: ${goal}\nYour track: ${t.name}. ${t.brief}\nStay on your track. Write your full raw report to ${out}/worker-${t.name}.md.\nReturn: verdict, a compact summary (numbers, file:line or URLs, contradictions first), and the report path.`,
    { label: t.name, phase: 'Workers', model: workerModel, schema: REPORT })))).filter(Boolean)
log(`${reports.length}/${tracks.length} workers reported`)

phase('Synthesis')
const synth = await agent(`Goal: ${goal}\nRead EVERY one of these raw reports in full; do not rely on summaries:\n${reports.map(r => r.path).join('\n')}\nSpot-check high-impact claims against the real files and numbers. Flag contradictions between workers. Write ${out}/synthesis.md. Return the synthesis and any load-bearing hypotheses worth a spike (empty if none).`,
  { model: strongModel, effort: 'high', schema: SYNTH })

if (synth.spikes.length) {
  phase('Spikes')
  const results = (await parallel(synth.spikes.map(s => () =>
    agent(`Spike: ${s.brief}\nMeasure against the real system. Write results to ${out}/spike-${s.name}.md and return what you measured.`, { label: s.name, phase: 'Spikes' })))).filter(Boolean)
  return await agent(`Revise ${out}/synthesis.md once with these measurements:\n${results.join('\n---\n')}\nReturn the final synthesis.`, { model: strongModel, effort: 'high' })
}
return synth.synthesis
```

Pass `args`: `{ goal, out, tracks: [{name, brief}], scout: [angles] | null, workerModel, strongModel }`. Create `OUT` before you call it.

**Without the Workflow tool** (Codex, a host that rules it out, or a subagent without it): run the same stages as `Agent` calls, all of a stage in one message with `run_in_background: false`, then the next stage. The briefs and rules don't change.

## 4. Rules

- **Disjoint lenses.** Two workers on the same angle waste a slot. Overlap only on purpose, for convergence in an audit.
- **Compact returns.** Numbers, `file:line` or URLs, and contradictions up front. Raw dumps stay in `OUT`.
- **Never pre-filter for the strong pass.** It reads the complete reports so it can catch contradictions.
- **Never report unverified cheap-worker claims.** Not even from a one-worker lookup. A number, quote or comparison reaches the user, `COORDINATOR.md` or a spec only through the strong pass or after you check the raw source yourself.
- **Dropouts.** A worker that returns nothing is a gap, not a pass. Re-run it once; after a second miss, name the gap in the report.
- **Limits.** 6 agents run at a time locally and the rest queue. Use `parallel()` so one failure never drops the batch.

## 5. Report

One reply: the synthesis, then a short table (track, verdict, one line), gaps and dropouts, and the race rule when used. Link `OUT/synthesis.md`. Don't paste raw worker output.

---

Built on Kit Langton's `swarm` skill ([skills.kitlangton.com](https://skills.kitlangton.com/)), ported from OpenCode's Code Mode to Claude Code's Workflow tool, with pstack's swarm framing (done predicate, race rules, PASS/ISSUES/BLOCKED).

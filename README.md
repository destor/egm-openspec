# Spec-driven development skills

Agent skills for spec-driven development with [OpenSpec](https://openspec.dev/): an idea is
brainstormed, specified, reviewed by fresh-context reviewers, broken into tasks, and
implemented task by task through a coder → reviewer → gate cycle, with the developer
approving each step. Small tasks and bug fixes have a shorter flow.

Two further skills, `ctx-process` and `ctx-summarize`, are independent of OpenSpec: they file
material from an inbox into a git-backed [context library](#context-library).

The skills live in [`skills/`](skills/). They are written for any agent
harness that loads skills and can start subagents; GitHub Copilot is the primary target.

## Contents

- [Setup](#setup)
- [Skills](#skills)
- [Feature flow](#feature-flow)
- [Epic flow](#epic-flow)
- [Small task and bug flow](#small-task-and-bug-flow)
- [Testing](#testing)
- [Keeping specs and code in step](#keeping-specs-and-code-in-step)
- [Context library](#context-library)
- [Maintaining the skillset](#maintaining-the-skillset)
- [Credits](#credits)
- [License](#license)

## Setup

1. **OpenSpec CLI** (global):

   ```sh
   npm install -g @fission-ai/openspec@latest
   openspec --version    # 2.0.0 or later
   ```

2. **OpenSpec workflows** (global, once per machine): the `sdd-` skills use OpenSpec's
   `new`, `continue`, `update`, `verify`, `sync` and `archive` workflows.

   ```sh
   openspec config set profile custom
   openspec config set workflows '["new","continue","update","verify","sync","archive"]'
   ```

   The default `core` profile lacks `new`, `continue` and `verify`, and adds `propose`,
   `explore` and `apply`, which skip the review gates: proposals go through `sdd-brainstorm`
   and `sdd-create-spec`, implementation through `sdd-orchestrate`. The setting is global, so
   `openspec init` and `openspec update` use it in every project.
3. **OpenSpec in the project:** `openspec init --tools <tool>` (for example
   `github-copilot`) creates the `openspec/` root and writes the `openspec-*` skills to
   `.agents/skills/`. In a project that already uses OpenSpec, run `openspec update`
   instead. The `sdd-` skills never create the `openspec/` root on their own. If your
   OpenSpec configuration installs skills globally, add `--scope project` to keep them in
   the project.
4. **Skills:** from the [latest release](https://github.com/destor/egm-openspec/releases/latest),
   unzip `egm-openspec-skills.zip` into the project's `.agents/skills/`, next to the
   `openspec-*` skills:

   ```sh
   unzip egm-openspec-skills.zip -d .agents/skills
   ```

   GitHub Copilot, Codex and Cursor read that folder. Tools that don't, such as Claude
   Code, need a link per skill in their own folder (`.claude/skills/<skill>` →
   `../../.agents/skills/<skill>`), as `openspec init` creates for its skills. Each skill
   is also released as its own zip (`sdd-epic.zip`, …) with the skill folder at the root,
   for apps that import one skill at a time; files it uses from other skills are bundled
   into it. From a clone, `scripts/build.sh` builds the same zips into `dist/`.
5. **Subagents:** the review, orchestration and quick flows start subagents. In a harness
   without a subagent tool they stop and say so; they never fake a review in the same
   context.
6. **Project configuration:** run `sdd-setup` once. It writes `sdd-config/` and adds a
   short pointer to it in `AGENTS.md` (or `CLAUDE.md`):

   ```text
   sdd-config/
     README.md     settings: backlog, seam registry
     backlog.md    where epics, features, reviews and progress live, and how the skills
                   read and write them — from a preset, then edited to the project's
                   conventions
   ```

   The skills do not choose tools on their own: the backlog file names them. Presets ship
   for local markdown (the default without `sdd-config/`) and Azure DevOps on the Scrum
   process; for another tracker, `sdd-setup` writes the backlog file from your
   description. The seam registry is recommended for large repositories (see
   [Testing](#testing)).

### Suggested tools

- **[pruner](https://github.com/heikki-laitala/pruner)** (MIT) — indexes the repository
  structurally (no LLM, no embeddings) and gives the agent the relevant files, symbols,
  execution paths and tests for a task in one step. Recommended for the review steps: the
  Goldfish reviewers and the coder, reviewer and auditor subagents start without the
  conversation and have to find the code themselves, and pruner saves them that search.
  `pruner init` sets it up for Claude Code, GitHub Copilot and Codex.

## Skills

Skills prefixed `sdd-` are the ones a developer runs. The others are run by those skills, or
are OpenSpec mechanics.

| Skill | Run by | Purpose |
| --- | --- | --- |
| `sdd-setup` | developer | Configure the project: write `sdd-config/` (backlog store and conventions, seam registry) and the pointer in `AGENTS.md` |
| `sdd-epic` | developer | Define an epic: outcomes, stakeholders, constraints, non-goals; review and agree the brief |
| `sdd-epic-to-features` | developer | Slice an agreed epic into features, one wave at a time, as seeds for `sdd-brainstorm` |
| `sdd-draft` | developer, `sdd-epic-to-features`, `sdd-brainstorm` | Rough UI drafts as plain HTML files that open in a browser: 2–3 variants in the style of a reference site, tied to the acceptance criteria, with questions for the designer |
| `sdd-brainstorm` | developer | Stress-test an idea, write the OpenSpec proposal, review it with fresh-context reviewers |
| `sdd-create-spec` | developer | Write the spec deltas and design, one approved artifact at a time |
| `sdd-review` | developer | Fresh-context review gate: `spec` mode before tasks, `tasks` mode before implementation |
| `sdd-spec-to-tasks` | developer | Break the approved spec into phased tasks with per-task definitions and test plans |
| `sdd-orchestrate` | developer | Implement the change task by task, verify, run the manual checks gate, archive |
| `sdd-quick` | developer | Small task or bug fix through the same cycle, without an OpenSpec change |
| `sdd-drift-report` | developer | Compare `openspec/specs/` (or other docs) with the current code |
| `ctx-process` | user | Split an inbox file into new documents in a [context library](#context-library), check them with a fresh-context reviewer, stage the result |
| `ctx-summarize` | user, `ctx-process` | Record in the library's journal what changed and what it supersedes, contradicts or may affect |
| `tdd` | `sdd-` skills | Test rules: seams, good tests, anti-patterns, red → green |
| `roles` | `sdd-orchestrate`, `sdd-quick` | Prompts for the coder, reviewer, security auditor and style auditor subagents |
| `openspec-*` | `sdd-` skills | OpenSpec mechanics: new, continue, update, verify, sync specs, archive. Installed by `openspec init`, not part of this repository |

## Feature flow

```text
 idea
        │
        ▼
 sdd-brainstorm ──► proposal.md + brainstorm.md      (Goldfish review of the proposal)
        │
        ▼
 sdd-create-spec ──► specs/**/spec.md + design.md    (one approved artifact at a time)
        │
        ▼
 sdd-review spec ──► review/*.md                     (offered by default; 4 stages)
        │
        ▼
 sdd-spec-to-tasks ──► tasks.md + task-details/      (phases, files, test plans)
        │
        ▼
 sdd-review tasks ──► review/implementation_readiness_report.md   (offered by default)
        │
        ▼
 sdd-orchestrate ──► code, tests, commits, progress.md
        │            (per task: coder → reviewer → gates; then verify,
        │             manual checks gate, archive)
        ▼
 archived change, main specs updated
```

Each step ends with a gate: the skill shows what it wrote and waits for the developer.
Nothing moves to the next step automatically. After `sdd-create-spec` and after
`sdd-spec-to-tasks`, the first option of the gate is the matching review; skipping it is a
separate choice. If a review was skipped, `sdd-spec-to-tasks` and `sdd-orchestrate` offer
it again before they start.

### Elephant and Goldfish

The flow uses the Elephant–Goldfish model. The **Elephant** is the main conversation: it
holds the project context and the decisions made with the developer, and writes the
artifacts. A **Goldfish** is a subagent started in a fresh context with only the document
under review and the files it is told to read — never the conversation. It sees the
artifact the way a new team member would, so it finds assumptions the Elephant shares with
the developer. The **developer** resolves the trade-offs and approves each step.

A fresh context hides the conversation, not necessarily the project's instruction files.
Assumptions that reviewers must challenge belong in the artifacts themselves.

### 1. Brainstorm — `sdd-brainstorm`

- Asks open-ended questions, one per turn, about the problem, consumers, constraints, edge
  cases, current workaround and success measure. It stress-tests rather than agrees.
- At the readiness gate it summarises the idea in 2–3 sentences and proposes a change id.
- Creates the OpenSpec change and writes `proposal.md`.
- Runs Goldfish reviewers on the proposal in parallel: Contrarian/YAGNI, UX & developer
  ergonomics, migration & compatibility, tech debt, and inventive catalyst. Cost and
  observability reviewers run only when the developer accepts them; the skill suggests them
  when the proposal raises their questions.
- Writes findings, non-goals, rejected alternatives and key decisions to `brainstorm.md`,
  points out the 2–3 strongest objections, and iterates until the developer is satisfied.
- Hands off to `sdd-create-spec`, or keeps the change for later.

### 2. Specify — `sdd-create-spec`

- Synthesises the scope from `proposal.md` and `brainstorm.md`, and asks only what remains
  open.
- Researches the codebase: existing capabilities, reuse candidates (reuse as-is, extract then
  share, new), test seams, and the manual checks the developer will run.
- For every decision with more than one defensible answer, presents up to three unranked
  options and lets the developer choose.
- Writes the spec deltas and `design.md`, one artifact at a time, each followed by an
  approve/revise gate. Spec scenarios use GIVEN/WHEN/THEN and are the source of truth for
  expected values in tests. `design.md` records Reuse, Testing (seams), Manual checks,
  alternatives, risks and open questions.
- Cross-checks the spec against `brainstorm.md` and lists every contradiction for the
  developer to decide.

### 3. Spec review — `sdd-review` (spec mode)

Four fresh-context stages, each ending with a gate:

| Stage | Reviewers | Checks |
| --- | --- | --- |
| 5 Zoom Out | zoom out, inventive catalyst | root problem, simplicity, reuse, false compromises |
| 6 Comprehension | comprehension | can a fresh reader explain the spec back? |
| 7 Critic | design critic, structural, style | feature-spec standard: alternatives, risks, structure, prose |
| 8 Zoom Out again | zoom out | what stages 6–7 added |

At stages 7 and 9 the developer can have the agent resolve findings: each finding is
marked fix, contest (with evidence the reviewer could read), escalate (needs the
developer's knowledge), or decline, and the developer approves the edits. Each stage allows
one re-review. Reports go to `review/` in the change.

### 4. Tasks — `sdd-spec-to-tasks`

- Splits the work into phases; each phase leaves the code buildable and testable and has a
  checkpoint line.
- `tasks.md` holds one checkbox per task (short description, main file, link). The full
  definition of each task is in `task-details/<N.M>-<slug>.md`: blocking tasks, spec
  scenarios, design decisions, `#security` flag, every file to create/modify/delete with
  rationale, and the test plan (Verify via, Preconditions, Test Cases, Not tested).
- No design decision is left to the implementer; a missing one goes back to the developer.
- Ends with an approve/revise gate and a Verification Plan (build, tests, lint, manual
  checks).

### 5. Tasks review — `sdd-review` (tasks mode)

Stage 9, Implementation Readiness: implementation-readiness, codebase-details and style
reviewers check that a fresh coder could execute every task without guessing.

### 6. Implement — `sdd-orchestrate`

The orchestrator never writes code. Per task, once the tasks blocking it are checked:

1. **Security advisory** before the first `#security` task of a phase.
2. **Coder** — a fresh subagent with only the task definition and what it cites. Writes
   tests red → green at the task's seam, changes only the listed files, and stops with a
   plan deviation when the plan does not work.
3. **Reviewer** — correctness, spec conformance, test plan conformance, write boundary,
   tautological or unplanned tests. One fix round and one follow-up review; open blocking
   findings go to the developer.
4. **Checkbox** ticked with a single-line edit.

Per phase: a security gate when it has `#security` tasks, the checkpoint command, and a
commit. Per change: style gate, `openspec validate --strict`, `openspec-verify-change`, the
developer's manual checks, then archive (main specs updated, change moved to the archive).

`tasks.md` checkboxes are the only task state, so a run can resume. `progress.md` in the
change is an append-only journal of the run.

## Epic flow

Work too big for one OpenSpec change starts one level higher. The epic layer holds only
what exists before a change: why the epic exists, the outcomes that end it, how it is split
into features and in which order, and the questions that wait on people outside the
session. Once a feature has a change, OpenSpec owns its requirements, design and tasks;
the epic layer copies none of them.

```text
 sdd-epic ──► epic brief + review + progress        (interview, Goldfish review, agree)
        │
        ▼
 sdd-epic-to-features ──► feature map + features    (one wave at a time:
        │                                            slice, detail, review, accept)
        ▼
 sdd-brainstorm <feature> ──► OpenSpec change       (seeded from the feature)
        │
        ▼
 feature flow as above; status updated at tasks approval and at archive
        │
        ▼
 sdd-epic-to-features again for the next wave, learning from the changes so far
```

What an epic and a feature contain — sections, ids, statuses, which skill changes what,
and the operations the skills use — is fixed in
[`sdd-epic/format.md`](skills/sdd-epic/format.md). Where they are stored is the
project's choice, in `sdd-config/backlog.md`:

- **Local markdown** (default): everything under `docs/epics/<epic-id>/` — `epic.md`,
  `epic-review.md`, `progress.md`, `feature-map.md`, `features-review.md`,
  `features/<feature-id>.md`.
- **Azure DevOps (Scrum)**: the brief is an Epic work item and each feature a child
  Feature work item, with status in State and tags, dependencies as Predecessor links and
  acceptance criteria in the Acceptance Criteria field. The review, progress and feature
  map stay in the repo by default, where fresh-context reviewers and resuming sessions read
  them as files; a documented variant moves them to the project wiki. A customer's own
  conventions (area and iteration paths, tags, how waves and sizes are recorded) are a
  table in the backlog file.

Epic work runs over many sessions while stakeholders answer. Both skills keep a shared
**progress** record per epic: a **Resume** (where the work stands, what is next, what waits
on whom, open proposals, and what the agent noticed but has not raised) rewritten at every
gate and pause, and an append-only **journal**. A new session — in any harness — continues
from the stored brief and the resume without re-asking what is settled.

### Define — `sdd-epic`

- Interviews the user one open-ended question per turn: the problem, who has it, why now,
  users and stakeholders (and who speaks for those not in the session), measurable
  outcomes with baseline and target, constraints including security and privacy, and
  non-goals.
- Looks facts up instead of asking: in the existing specs, changes, other epics, docs and
  open tickets, or through research subagents for outside documentation. It does not read
  source code — an epic may come before any code, and what it needs to know belongs in the
  specs; technical questions the specs cannot answer go to a person who knows. Decisions
  stay with the user; questions for people outside the session stay open with their
  owner.
- Checks size both ways: one outcome that one change can deliver goes to `sdd-brainstorm`;
  outcomes that could be pursued separately become separate epics.
- Estimates work in effort and complexity — feature sizes, the number of features per wave,
  what drives the complexity — never in hours or dates unless asked. Deadlines and budgets
  are recorded as the user states them; the skills do not build schedules on them. This
  holds for every planning skill.
- Saves the draft brief early, as soon as the problem can be named, and updates it and the
  journal after each answer.
- Completes the brief with numbered outcomes (`O1`, `O2`, …) and runs Goldfish reviewers in
  parallel: value and stakeholders, measurable outcomes, security/privacy/compliance, and
  contrarian/YAGNI. They read the brief and the project's specs and tickets, not code, and
  also flag the user's own decisions when their lens shows one to be wrong.
- Sorts the findings into decisions (asked one at a time), fixes (applied) and proposals
  (put to the user together for a yes or no, never written in as decided). Before the
  agreement gate it lists the session's decisions and what each open question blocks, for
  the user to check.
- Ends with an agreement gate. `sdd-epic-to-features` refuses an epic that is not agreed.
  Revising the brief later returns it to draft until it is agreed again; closing records
  for each outcome whether it was met.

### Slice — `sdd-epic-to-features`

- Runs once per wave. The first run proposes the whole shape; later runs refine the next
  wave.
- Every feature is a vertical slice that can be observed working on its own, or an enabler
  that a later slice depends on. Every slice serves an outcome; every outcome has features
  or a *not yet specified* entry. A feature's id is the id of its future OpenSpec change.
- Writes the feature map (Mermaid diagram of waves and dependencies, outcome coverage) and
  one feature per planned feature. The wave being refined gets full features with GIVEN/WHEN/THEN
  acceptance criteria; features that can already be named get stubs; work that cannot be
  named yet stays as *not yet specified* under its outcome.
- Goldfish reviewers check slicing, dependencies and order, and outcome coverage and
  testability; the security lens is offered when the wave handles sensitive data.
- Features become `ready` only at the user's acceptance gate. The handoff lists the
  frontier: ready features whose dependencies are done.
- Later runs read the changes of earlier waves (proposals, specs, design decisions) and
  revise the remaining stubs before refining them.

### Drafts — `sdd-draft`

When a feature has a user interface, `sdd-draft` shows what its screens could look like
before anyone designs them, so the product owner, the team and a designer have something
concrete to react to — or so the work can go on while no designer is available.

- **Style**: the product owner names a reference, usually the company's own front page,
  and how much freedom the drafts have: follow it closely, use it as a starting point, or
  free choice (asked especially in greenfield work). `sdd-epic` asks this in its interview
  when the epic has a user interface. The drafts take colours, fonts, corner radius,
  spacing and the tone of the copy from the reference, never its logo, images or text.
- **Files**: one self-contained HTML file per screen or flow, with no external requests, so
  it opens from disk in any browser and can be sent as it is. A banner marks it as a draft.
- **Variants**: two or three structurally different layouts by default, the number
  confirmed with the product owner, switched with buttons or the arrow keys; a
  phone/desktop toggle.
- **Traceability**: numbered markers tie parts of a screen to the feature's acceptance
  criteria; anything the criteria do not settle is listed as a question for the designer.
- **Choice**: when the product owner picks a variant, the draft and the feature record
  which and why. `sdd-create-spec` reads it for the spec's UI scenarios; the
  implementation follows the project's own UI stack, not the draft's HTML.

`sdd-epic-to-features` offers drafts for the UI features of the wave it is detailing,
`sdd-brainstorm` for a change with a user interface, and a developer can run it directly.

### Feature lifecycle

```text
stub ──► ready ──► brainstorming ──► specified ──► done
  │        │
  └────────┴──► dropped
```

| Status | Set by |
| --- | --- |
| `stub`, `ready`, `dropped` | `sdd-epic-to-features` |
| `brainstorming` (change created; feature body frozen) | `sdd-brainstorm` |
| `specified` (tasks approved) | `sdd-spec-to-tasks` |
| `done` (change archived) | `sdd-orchestrate` |

`sdd-brainstorm` refuses a stub and reads a ready feature as approved input;
`sdd-create-spec` carries its acceptance criteria into the spec scenarios and reports any
it drops. After that the feature is the seed the change started from, and scope changes go
into the change. The three status updates go through the backlog file too, so they work
the same for local files and for Azure DevOps.

### Views

Views are optional and belong to a backlog file, not to the skills. The local preset
offers one: with `Views: obsidian`, the repository opens as an Obsidian vault — the graph
shows epic → features → proposal → tasks — and a `features.base` file (Obsidian Bases)
lists the features by wave and status. In Azure DevOps, the boards, queries and Delivery
Plans are the views.

## Small task and bug flow

`sdd-quick` runs one small task or bug fix through the same cycle without an OpenSpec
change. State lives in the conversation and in git.

1. **Clarify** — Bug: observed, expected, reproduction, impact. Task: outcome, location,
   definition of done.
2. **Size check** — redirects to the feature flow if the work has 5+ sub-tasks, crosses
   services architecturally, needs a schema migration, makes architectural or security-model
   decisions, needs stakeholder alignment, or **changes behaviour described in
   `openspec/specs/`**. In doubt, it redirects.
3. **Plan** in the conversation, approved by the developer: files, seam, test cases with the
   source of each expected value, not tested, `#security`, one manual check. In Bug mode the
   cause is stated first, and the first test reproduces the bug — its failure must show the
   observed behaviour.
4. **Execute** with the same roles: coder, reviewer, security advisory and gate if
   `#security`, style gate.
5. **Finish** — tests and build, the developer's manual check, a conventional commit on
   approval, and a report. The report notes when the fixed behaviour is not described in any
   spec.

## Testing

The internal `tdd` skill sets the test rules for every flow:

- **Seams.** Tests run only at pre-agreed seams — public boundaries where behaviour is
  observable. `sdd-create-spec` agrees them with the developer, each with a note on what it
  catches and misses; tasks name their seam in `Verify via`.
- **Seam registry.** In a large repository, seams are recorded per area: an index maps paths
  to area files that name the seams and the boundaries tests may fake. The project's
  instructions name the registry (`Seam registry: <path>`).
- **Good tests** verify behaviour through public interfaces and survive refactors.
- **Anti-patterns:** implementation-coupled tests; tautological tests (an expected value
  recomputed the way the code computes it, or a constant asserted equal to itself);
  horizontal slicing (all tests first, then all code).
- **Red → green**, one slice at a time; refactoring belongs to review.
- **Against test bloat:** every test case names the source of its expected value (a spec
  scenario, a known literal, a worked example); `Not tested` excludes shape, what tooling
  already proves, and values the code itself declares; reviewers delete unplanned and
  tautological tests.

## Keeping specs and code in step

- **Revising a change:** `openspec-update-change` revises existing artifacts and keeps them
  consistent; it never edits code.
- **Before archive:** `sdd-orchestrate` runs `openspec-verify-change`, which compares the
  implementation with the change.
- **Any time:** `sdd-drift-report` compares the main specs in `openspec/specs/` (or another
  document folder) with the current code and reports only the differences. The developer
  decides whether the spec or the code is wrong; a spec change goes through a new change.

## Context library

A context library is a git repository of documents, read by people and AI agents, in folders
whose `README.md` files say what belongs there. The `ctx-` skills fill it from an inbox. They
need git and a harness with subagents; they do not use OpenSpec, `sdd-config/` or Python.

```text
 inbox/<file>
        │
        ▼
 ctx-process ──► new documents + processed/<date>/<file>   (Goldfish check, staged)
        │
        ▼
 ctx-summarize ──► journal entry                           (staged)
        │
        ▼
 the user reviews the diff and commits
```

- **Configuration**: `ctx-config.md` at the library's root names the input, processed and
  output folders and the journal. `ctx-process` proposes one on the first run.
- **Documents are read-only.** New information becomes a new document. The journal, which is
  append-only, records what it supersedes, contradicts or may affect, and what could not be
  filed.
- **One inbox file per commit.** The skills stage their own files; they never commit, push or
  create branches.
- **Files are read in full or not at all.** A PDF, Word, Excel or image file that the harness
  cannot read completely stays in the inbox, and the skill says which format would work.

To install only these two, unzip `ctx-process.zip` and `ctx-summarize.zip` into the library's
`.agents/skills/`. Both are needed. On Windows:

```powershell
Expand-Archive ctx-process.zip -DestinationPath .agents\skills
Expand-Archive ctx-summarize.zip -DestinationPath .agents\skills
```

## Maintaining the skillset

### OpenSpec versions

The `openspec-*` skills come from the OpenSpec CLI in each project, so a new OpenSpec
version reaches the `sdd-` skills through `openspec update`. After an OpenSpec release,
check that the six workflows still exist and that the CLI commands the `sdd-` skills call
still work: `openspec status --change`, `openspec instructions`, `openspec validate`,
`openspec list` and `openspec show`.

### Conventions

- `sdd-` prefix: skills the developer runs. `ctx-` prefix: context library skills. Internal
  helpers (`tdd`, `roles`) have no prefix.
- One folder per skill in `skills/`; the `name` in a skill's frontmatter is its folder name.
- Skills may link to each other's files with relative links (`../sdd-epic/format.md`). In
  the repository and in an installed `.agents/skills/` they resolve as they are.
  `scripts/build.sh` makes each built skill self-contained: files used from another skill
  are copied into its `references/<skill>/` folder, links to another skill's `SKILL.md`
  become that skill's name, and the build fails if any link in a built skill would point
  outside it. A link that means "read this section of another skill" cannot be bundled
  that way; copy the section instead.
- Text taken from upstream projects is copied verbatim where possible, with a notice line
  naming the source, its licence and the changes. The licence texts are in the repository's
  `LICENSE`; the folders in `skills/` have none, and `scripts/build.sh` adds that file to
  every built skill.


### Verified so far

GitHub Copilot discovers the skills in `.agents/skills/` and starts `sdd-brainstorm`'s
reviewer subagents. OpenSpec 1.17 accepts the extra files and sections these skills add
(`brainstorm.md`, `review/`, `task-details/`, `progress.md` and checkpoint lines). The other
flows have not yet been run end to end. OpenSpec 2.0 with the workflow settings above
installs exactly the six `openspec-*` skills the `sdd-` skills use, and still has the CLI
commands they call. `sdd-epic` has been run once in a simulation (agents
playing a non-technical product owner, an architect and a designer), with the local
backlog. `sdd-epic-to-features` and `sdd-setup` have not been run yet, the `features.base`
view has not been opened in Obsidian, and the Azure DevOps preset's commands have not been
run against a real organisation (details marked *verify* in the preset).

`ctx-process` and `ctx-summarize` have been run once, in Claude Code on macOS, with one Word
file in a small test library; the skill text was corrected afterwards and not run again. They
have not been run in GitHub Copilot or on Windows, and the PowerShell commands, PDF, Excel and
image files, unreadable files, undo and settling a contradiction are untested.

## Credits

- [Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model) (Apache-2.0)
  — the brainstorm, drafting and review workflows, reviewer personas, document standards
  and drift report, and the Goldfish core mandates in the epic-layer lenses. The
  core mandates are also used, adapted, in the `ctx-process` reviewer.
- [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT) — the `tdd` skill and
  its test and mocking guides. Its licence is at the end of [LICENSE](LICENSE). Ideas adapted, not copied, for the
  epic layer: vertical slices, enablers and expand–contract (`to-tickets`); work that
  cannot be named yet kept apart from planned features, and the index-not-store rule
  (`wayfinder`); facts looked up by the agent while decisions stay with the user
  (`grilling`).
- [OpenSpec](https://github.com/Fission-AI/OpenSpec) (MIT) — the change workflow and CLI the
  skills build on. Its `openspec-*` skills are installed by `openspec init` and are not
  part of this repository.
- Birgitta Böckeler, [TDD in the agent loop](https://martinfowler.com/articles/exploring-gen-ai/tdd-in-the-agent-loop.html)
  — the reasoning behind the anti-bloat rules and approved scenarios as the source of truth.

## License

[Apache License 2.0](LICENSE). Files taken from other projects keep their own licence, named in the
file (see [Credits](#credits)); the MIT notice for `tdd` is at the end of `LICENSE`. Not affiliated with Google or the
Elephant-Goldfish Model project.

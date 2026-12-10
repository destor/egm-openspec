# Epic and feature format

The content model of the epic layer: what an epic and its features contain, the statuses
they move through, and which skill may change what. It does not say where anything is
stored; the project's backlog configuration does (see
[Where things are stored](#where-things-are-stored)). [`sdd-epic`](SKILL.md),
[`sdd-epic-to-features`](../sdd-epic-to-features/SKILL.md), and the status updates in
`sdd-brainstorm`, `sdd-spec-to-tasks` and `sdd-orchestrate` follow this file.

## Boundary with OpenSpec

The epic layer holds only what exists **before** an OpenSpec change: why the epic exists,
the outcomes it must reach, how the work is sliced into features and in which order, and
open questions that wait on people outside the session. From the moment a change is
created for a feature, OpenSpec owns its requirements, design and tasks. Nothing in the
epic layer copies them.

## Existing knowledge

The epic layer works from what the project has already specified and recorded, never from
source code: an epic may start before any code exists, and what an epic needs to know about
the system belongs in the specs. The sources, in this order:

- the main specs in `openspec/specs/`;
- active and archived changes in `openspec/changes/`;
- the other epics in the backlog;
- project docs (README, architecture notes, the project's agent instructions);
- open tickets, through the backlog's **List open tickets** operation, where it has one.

A technical question these sources cannot answer goes to a person who knows (an architect,
a lead developer), recorded as an open question with what it needs.

Each decision lives in exactly one place. The epic brief and the feature map are indexes:
they give a one-line gist and link to where the detail lives, and never restate it.

## Where things are stored

The project's agent instructions point to `sdd-config/README.md`. Its **Backlog** setting
names a backlog file, normally `sdd-config/backlog.md`, written by
[`sdd-setup`](../sdd-setup/SKILL.md) from a preset and then edited to the project's
conventions. The backlog file says, for every [artifact](#artifacts), where it lives (in
the repository or in a tracker such as Azure DevOps), and, for every
[operation](#operations), how it is done there.

Skills name the operation ("**Set feature status** to `ready`") and follow the backlog file
for how. They never assume a file path or a tool the backlog file does not name.

Without `sdd-config/`, the [local markdown preset](../sdd-setup/presets/backlog-local.md)
applies with its defaults. When `sdd-config/README.md` exists but names no backlog, the
epic skills stop and point to `sdd-setup`.

## Artifacts

| Artifact | Holds | Owner |
| --- | --- | --- |
| **Epic brief** | [Epic brief](#epic-brief) properties and body | `sdd-epic` |
| **Epic review** | Goldfish findings on the brief and their resolution | `sdd-epic` |
| **Progress** | [Resume and journal](#progress) for the whole epic | `sdd-epic` and `sdd-epic-to-features`, shared |
| **Feature map** | [Waves, dependencies, outcome coverage](#feature-map) | `sdd-epic-to-features`; `sdd-epic` creates it empty |
| **Features review** | Goldfish findings on each wave's slicing | `sdd-epic-to-features` |
| **Feature** (one per feature) | [Feature](#features) properties and body | see [Who edits a feature](#who-edits-a-feature) |
| **Drafts** (per feature, optional) | Plain HTML drafts of the feature's screens ([Drafts and style](#drafts-and-style)) | `sdd-draft`, while the feature is `stub` or `ready` |
| **Style record** (per epic, optional) | The look and feel the drafts follow | `sdd-draft` |
| **Views** (optional) | Read-only views over the features, such as an Obsidian Bases file | written once where the backlog file configures one |

A backlog file may say an artifact is not kept, when its store shows the same thing
natively (for example a tracker's own dependency view instead of a feature map).

## Operations

| Operation | What it does |
| --- | --- |
| **Create epic** | Store a new epic brief and return its reference. |
| **Read epic** / **Update epic** | Read the brief; change named sections or properties. |
| **Set epic status** | Change the epic's status (and `agreed` date). |
| **Create feature** | Store a new feature under an epic and return its reference. |
| **Read feature** / **Update feature** | Read a feature; change its body or properties. |
| **List features** | All features of an epic with their properties. |
| **Set feature status** | Change one feature's status, nothing else. |
| **Link feature to change** | Record the change id on the feature and a link to the change's `proposal.md`; called again when the change is archived and moves. |
| **Find feature by change** | The feature whose change id is the given one: none, one, or several. |
| **Write feature map** | Replace the feature map. |
| **Write epic review** / **Write features review** | Add a new dated review section above the earlier ones. |
| **Read progress** / **Append journal** / **Rewrite resume** | See [Progress](#progress). |
| **Write draft** / **Read drafts** | Store or replace one draft file of a feature; list and read a feature's drafts. |
| **Write style record** / **Read style record** | Store or read the epic's style record. |
| **List open tickets** | Open tickets in the project's tracker, read-only, for overlap checks. |
| **Reference** | How one artifact refers to another (a relative link, a work item link). |
| **Reviewer access** | What a fresh-context reviewer is given to read each artifact, and which read-only commands it may run. |

## Ids

- Epic ids and feature ids are kebab-case. A store's own ids (work item numbers) are kept
  next to them; skills and people refer to epics and features by these ids and titles.
- A feature id is the id of the OpenSpec change that will implement it. It must not clash
  with an existing change (`openspec list`, and the folders in `openspec/changes/archive/`).
- Outcome ids are `O1`, `O2`, … within an epic. They are never renumbered or reused. A
  removed outcome stays in the list, struck through, with the reason.

In chat, refer to features and outcomes by title with the id in brackets
("Guest checkout (`guest-checkout`)", "O1 Fewer abandoned checkouts"), not by bare ids.

## Epic brief

**Properties:** `id`, `status` (`draft` | `agreed` | `closed`), `author`, `created`,
`agreed` (date of the last agreement gate).

**Body:**

```markdown
# <Epic title>

<References to the feature map, the features, the review and the progress, as the backlog makes them>

## Intent

<2–4 sentences: the problem, who has it, why now, what happens if nothing is done.>

## Users and stakeholders

| Who | Need | In the session? |
| --- | --- | --- |
| <person, role or system> | <what they need from this epic> | yes / no — <how to reach them> |

## Outcomes

- **O1** — <observable change>. Measured by: <signal>, <baseline> → <target>.
- ~~**O2** — <text>~~ Removed YYYY-MM-DD: <reason>.

## Constraints

<Hard limits: platforms, regulation, data handling, deadlines, budgets. Security and
privacy constraints are listed explicitly, or the section says "Security and privacy: none
identified" with the reason.>

<When the epic has a user interface: **Look and feel** — reference (a URL, usually the
company's own pages, or none), freedom (follow the reference closely | use it as a
starting point | free choice) and devices (phone first | desktop first | both).>

## Non-goals

- <excluded item> — <why>

## Feature ideas raised

<Ideas the user named during the interview, kept as input for sdd-epic-to-features. Not
commitments; no order, size or acceptance criteria here.>

## Open questions

- [ ] <question> — needs: <user | person or role | research> — blocks: <O-id, feature id, release, or none>

## Decision log

- YYYY-MM-DD — <decision> — <reason>
```

While the brief is a draft, a section not yet discussed holds one line saying so ("Not yet
discussed."), so a reader can tell a gap from an empty answer.

### Epic status

| Status | Meaning | Set by |
| --- | --- | --- |
| `draft` | The brief is being written or revised. `sdd-epic-to-features` refuses to run. | `sdd-epic` |
| `agreed` | The user agreed the brief. Features may be sliced from it. | `sdd-epic` |
| `closed` | The user judged the outcomes met, or abandoned the epic. Closing note in the decision log. | `sdd-epic` |

### Open questions: who answers

Every open question, in the brief or a feature, says what it needs:

- **`user`**: a decision for the user in the session. Asked in the session, never answered
  by the agent on the user's behalf.
- **a person or role** (`Legal`, `payments team`, `architect`): a decision or fact for
  someone outside the session. Recorded and left open; the skill never guesses the answer.
- **`research`**: a fact the agent can find (the project's existing knowledge, outside
  documentation, a third-party API). The skill finds it with a research subagent instead
  of asking the user, records the answer and the source, and ticks the question.

## Features

**Properties:** `epic` (epic id), `id` (feature id), `status`, `kind` (`slice` |
`enabler`), `wave`, `size` (`S` | `M` | `L`), `outcomes` (outcome ids), `depends_on`
(feature ids, earlier waves only), `change` (change id, set by `sdd-brainstorm`).

**Body:**

```markdown
# <Feature title>

<Reference to the epic brief>

**For:** <who> · **Value:** <what changes for them>

## Outcome contribution

<Which part of each listed outcome this feature delivers, and how that is observed.>

## Acceptance criteria

#### Scenario: <name>

- **GIVEN** <starting state>
- **WHEN** <action or event>
- **THEN** <observable result>

## Out of scope

- <item> — <why, or which feature covers it>

## Drafts

<Optional, written by sdd-draft: references to the draft files, the chosen variant and
why ("no variant chosen yet" until then), and how many questions wait for the designer.>

## Open questions

- [ ] <question> — needs: <user | person or role | research>
```

Acceptance criteria use the GIVEN/WHEN/THEN form of OpenSpec spec scenarios, so
`sdd-create-spec` can carry them into the spec deltas without rewording.

### Kinds, stubs and work not yet specified

A **slice** is a vertical slice: a narrow but complete path through every layer it touches
(data, logic, interface, tests) that a user or tester can observe working on its own. A
slice that covers one layer only ("the database tables for X") is not a feature.

An **enabler** is the exception: preparatory work that makes later slices easy ("make the
change easy, then make the easy change"), or the expand step of an expand–contract
migration whose call sites are too many to move in one change. An enabler names no
outcomes of its own; at least one slice in a later wave must list it in `depends_on`, or it
is scope creep.

A **stub** holds the properties, the title, the epic reference, the `For/Value` line and
one sentence under **Outcome contribution**. It has no acceptance criteria.

**Stub or not yet specified?** Write a stub only when the feature can be named and bounded
precisely now, even if its details wait. Work you can tell is coming but cannot yet name
that sharply stays in the **Not yet specified** section of the feature map, under the
outcome it serves. Do not cut it into stubs ahead of time: once earlier waves have shipped,
one such item may become several features, or none.

### Feature status

```text
stub ──► ready ──► brainstorming ──► specified ──► done
  │        │
  └────────┴──► dropped
```

| Status | Meaning | Set by |
| --- | --- | --- |
| `stub` | Shape only: title, outcomes, size, dependencies. Not accepted. | `sdd-epic-to-features` |
| `ready` | Full feature with acceptance criteria, accepted by the user. `sdd-brainstorm` may start from it. | `sdd-epic-to-features` |
| `brainstorming` | The OpenSpec change exists. The body is frozen. | `sdd-brainstorm` |
| `specified` | The change's tasks are approved. | `sdd-spec-to-tasks` |
| `done` | The change is archived. | `sdd-orchestrate` |
| `dropped` | Rejected. A `## Dropped` section gives the date and reason. Only from `stub` or `ready`. | `sdd-epic-to-features` |

### Who edits a feature

- **`stub` and `ready`**: `sdd-epic-to-features` owns the whole feature, except its
  **Drafts** section and draft files, which `sdd-draft` writes.
- **From `brainstorming` on**, the body and its drafts are frozen: they are the seed the
  change started from; new drafts for it go into the change.
  Only two operations touch it, and only in the skills named above: **Set feature status**
  and **Link feature to change**. `sdd-brainstorm` links the change when it creates it;
  `sdd-orchestrate` links it again when it archives the change, because `openspec archive`
  moves the folder to `openspec/changes/archive/YYYY-MM-DD-<change-id>/` and nothing else
  updates the link. The link reads: "requirements now live in the change; this feature is
  the seed it started from".

Scope that grows during brainstorming or spec work goes into the change, not back into the
feature. A difference between the seed and the change is expected and visible.

### Finding the feature for a change

Use **Find feature by change**. No match → the change has no feature; skip the status
update silently. More than one match → stop and tell the user; do not guess.

## Waves, sizes and the frontier

- A **wave** is a set of features that do not depend on each other. `depends_on` may only
  name features in earlier waves. Waves set order, not dates: wave 2 can be refined while
  wave 1 is being built.
- **Size** is the expected size of the OpenSpec change: **S** = one task phase, **M** = two
  or three phases, **L** = more. An **L** feature is split before it can become `ready`.
- The **frontier** is the set of `ready` features whose `depends_on` features are all
  `done`: the features `sdd-brainstorm` can start now. A feature in `brainstorming` or
  later is taken; its status is the claim.

### Estimates

Work is estimated in **effort and complexity**, never in hours, days, weeks or calendar
dates, unless the user explicitly asks for a time estimate. Hours guessed before the work
is understood are rarely right, and a schedule built on them reads as a commitment.

- **A feature**: its size, S, M or L, as above.
- **An epic**: the number of features and their sizes per wave, the stubs and the work not
  yet specified, and what drives the complexity — open unknowns, new integrations, data or
  compliance work, and dependencies on people outside the session.
- **Deadlines and budgets** the user states are constraints, recorded as given. The skills
  do not turn them into a schedule, count the weeks left, or check in hours whether the
  work fits. When the planned work looks too large for a stated deadline or budget, say so
  in effort terms ("wave 1 holds three M features and two open questions that block it")
  and let the user decide what to cut, move or accept.
- **A time estimate someone gives** (an architect, a vendor) is recorded as theirs, with
  who gave it. Nothing is derived from it.

Outcome measures are different: an outcome may well be measured in time (time staff spend
on a task, days until a reply). That measures a change in the world, not the work.

## Drafts and style

A **draft** is a plain, self-contained HTML file that shows what a feature's screens could
look like, written by [`sdd-draft`](../sdd-draft/SKILL.md) from its template. It opens in
any browser from `file://`, offline, and is marked as a draft. It holds two or three
structurally different variants (the number confirmed with the product owner), markers
tying parts of the screens to the feature's acceptance criteria, and the questions still
open for a designer. It is not a design and not code to keep: the implementation follows
the project's own UI stack.

- A draft shows only what the acceptance criteria describe; anything beyond them is a
  question, not a decision.
- When a variant is chosen, the draft's banner and the feature's **Drafts** section say
  which and why. `sdd-create-spec` reads the chosen variant as input for the spec's UI
  scenarios.
- The **style record** holds the look and feel for the epic: the reference, the freedom,
  the devices, the default number of variants, and the tokens taken from the reference
  (colours, fonts, corner radius, spacing, tone of copy). Drafts take their tokens from it
  and never copy the reference's logo, images or text.

## Feature map

Replaced in full by every run of `sdd-epic-to-features`. Before the first run it holds only
the title, the epic reference and "No features yet — run `sdd-epic-to-features
<epic-id>`."

````markdown
# <Epic title> — feature map

<Reference to the epic brief> · Updated YYYY-MM-DD

## Waves

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    guest_checkout["guest-checkout · M"]
  end
  subgraph W2["Wave 2"]
    saved_addresses["saved-addresses · S"]
  end
  guest_checkout --> saved_addresses
```

An arrow `A --> B` means B depends on A. Dropped features are not drawn.

## Features

| Wave | Feature | Outcomes | Size | Depends on |
| --- | --- | --- | --- | --- |
| 1 | <reference to guest-checkout> | O1 | M | — |

## Outcome coverage

| Outcome | Features |
| --- | --- |
| O1 | <reference to guest-checkout> |
| O2 | not yet specified — see below |
| O3 | **gap** — nothing planned |

## Not yet specified

- **O2** — <work you can tell is coming but cannot yet name as features, and what it
  waits on>

## Dropped

| Feature | Date | Reason |
| --- | --- | --- |
````

An outcome with neither features nor a **Not yet specified** entry is a **gap**. A feature
dropped because it lies outside the epic's scope gets the reason `beyond the epic`; the
skill suggests recording it as a non-goal through `sdd-epic`.

Mermaid node ids use the feature id with `-` replaced by `_`; the label keeps the real id.
The map shows structure only; status lives in the features, so the map does not go stale
when a status changes.

## Progress

One progress artifact per epic, shared by `sdd-epic` and `sdd-epic-to-features`. Epic
work runs over many sessions and weeks while stakeholders answer; the progress lets any
fresh session, in any harness, continue from the stored artifacts alone.

```markdown
# <Epic title> — progress

## Resume

- **Where we are:** <skill and step, and what is left in that step>
- **Next:** <the 1–3 questions or actions to take first, and who answers each>
- **Waiting on others:** <question → who → when expected; or none>
- **Proposals awaiting a yes or no:** <proposal → from whom; or none>
- **Changed since the last session:** <one line each, pointing to the decision log or a review>
- **Noticed, not raised yet:** <doubts, contradictions or gaps the agent saw but has not put to the user>

## Journal

### YYYY-MM-DD — <skill>, <step> (session <n>)

- <who answered> — <gist of the answer> → <where it went: section, decision log, open question>
```

- **Rewrite resume** replaces the **Resume** section. It happens at every gate, when the
  user pauses or stops, at the end of a step, and whenever the conversation has grown long
  enough that the skill offers to continue in a fresh session. The test: a fresh session
  given only the stored artifacts can continue without asking anything already settled.
- **Append journal** adds entries under a new dated heading per session; earlier entries
  are never rewritten. One or two lines per exchange, not a transcript.
- The resume is an index: decisions are one-liners pointing to the decision log, never a
  second copy. It keeps decided, proposed and open apart, says who each pending item waits
  on, and carries what the agent noticed but did not raise — that is the first thing lost
  when a conversation ends.

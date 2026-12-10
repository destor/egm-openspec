---
name: sdd-setup
license: Apache-2.0
description: Configures a project for the sdd- skills — explores the repository, asks one section at a time, and writes sdd-config/ (settings, and a backlog file that maps epics, features, reviews and progress onto local markdown or Azure DevOps from a preset) plus a short pointer block in AGENTS.md or CLAUDE.md. Run once per project before the epic skills, and again to switch the backlog or change conventions.
---

# SDD Setup → sdd-config/

The `sdd-` skills follow the project's configuration instead of choosing tools
themselves. This skill writes it:

```text
sdd-config/
  README.md     settings, one line each, and what each file is for
  backlog.md    where epics, features, reviews and progress live, and how each operation is done
```

The agent instructions (`AGENTS.md` or `CLAUDE.md`) get a short pointer to
`sdd-config/README.md`; nothing else goes there.

Which skills need it:

- **`sdd-epic`, `sdd-epic-to-features`** follow `backlog.md` for every read and write.
  Without `sdd-config/` they use the local markdown preset with its defaults.
- **`sdd-brainstorm`, `sdd-spec-to-tasks`, `sdd-orchestrate`** use it only to update a
  feature's status; without it they use the same default.
- **All skills** read the Seam registry setting.

The content of epics and features — sections, statuses, who edits what — is fixed by
[`sdd-epic/format.md`](../sdd-epic/format.md). A backlog file only maps that content onto a
store; it never changes it.

## Presets

| Preset | Store |
| --- | --- |
| [`presets/backlog-local.md`](presets/backlog-local.md) | Markdown files in the repository; optional Obsidian view |
| [`presets/backlog-ado-scrum.md`](presets/backlog-ado-scrum.md) | Azure DevOps work items (Scrum process), working files in the repo or the project wiki |
| other | Written from the user's description, following the structure of the presets |

A new preset follows the same structure: Settings, conventions to edit, where each
artifact lives, properties, reference, every operation in
[`format.md`](../sdd-epic/format.md#operations), and reviewer access.

## Execution Constraints

1.  **Explore before asking.** Answer from the repository what it can answer.
2.  **One section, one question.** Lead with the recommended answer so the user can accept
    it in a word. Skip a section that exploration already settled.
3.  **Show before writing.** Show the drafts of every file and the pointer block; let the
    user edit them; then write.
4.  **Never overwrite silently.** An existing `sdd-config/` is updated in place; an
    existing pointer block is replaced, not duplicated; text around it is kept.
5.  **Check access before relying on it.** For a tracker, run one read-only command and
    stop with what is missing if it fails.

## Workflow

### 1. Explore

- `AGENTS.md`, `CLAUDE.md`: which exists; is there already an `## SDD skills` block; are
  there old setting lines (`Seam registry:`, `Epics:`, `Tickets:`) to move?
- `sdd-config/`: does it exist; which preset was used?
- `git remote -v`: `dev.azure.com` or `visualstudio.com` suggests Azure DevOps; GitHub or
  another host does not decide the backlog by itself.
- `openspec/`: initialised? (`openspec init` is the user's step; this skill never runs it.)
- `docs/epics/` or another epics folder already in use?
- A seam registry file (for example `docs/testing/seams/index.md`)?

### 2. Ask, one section at a time

**A. Backlog.** Where epics and features should live.

- Remote on Azure DevOps, or the user names it → propose **Azure DevOps**.
- Otherwise → propose **local markdown**.
- **Other** (Jira, GitHub issues, Linear …) → ask the user to describe, in one paragraph,
  how epics, features, states, links and tags work there, and write `backlog.md` from that
  description following the preset structure. Mark every command it could not check
  *verify*.

**B. Backlog details.**

- *Local:* the epics folder (default `docs/epics/`); views — none or Obsidian (only offer
  Obsidian if the user uses it); open tickets — none, a folder, or a read-only command.
- *Azure DevOps:* organisation, project, repository web URL; whether the project uses the
  Scrum process (if not, say the preset needs its states and types adapted and ask for
  them); the Customer conventions table, one row at a time, defaults first; where the
  working files live — the repo (default) or the project wiki.

**C. Seam registry.** The path, or none.

### 3. Show drafts

Show the user:

- `sdd-config/README.md`:

  ```markdown
  # SDD configuration

  Read by the sdd- skills. Edit freely; run sdd-setup again to switch the backlog.

  | Setting | Value |
  | --- | --- |
  | Backlog | <local markdown \| Azure DevOps (Scrum) \| other: name> — see [backlog.md](backlog.md) |
  | Seam registry | <path, or none> |

  - `backlog.md` — where epics, features, reviews and progress live, and how the skills
    read and write them. Written from the <preset> preset on YYYY-MM-DD.
  ```

- `sdd-config/backlog.md`: the chosen preset with Settings and conventions filled in.
- The pointer block for `AGENTS.md` (or `CLAUDE.md` if that is the file the project
  uses):

  ```markdown
  ## SDD skills

  Configuration for the sdd- skills: [sdd-config/README.md](sdd-config/README.md).
  ```

  Old setting lines found in step 1 move into `sdd-config/` and are removed from the
  instructions file, with the user's approval.

Let the user change anything, then write.

### 4. Write and check

1.  Write `sdd-config/README.md` and `sdd-config/backlog.md`.
2.  Edit the instructions file: `CLAUDE.md` if it exists, else `AGENTS.md`; if neither
    exists, ask which to create. Replace an existing `## SDD skills` block in place.
3.  Azure DevOps: run the access check — `az boards query` with the WIQL from **List
    features** for a tag that does not exist — and, for the wiki variant,
    `az devops wiki show --wiki <wiki>`. Failure → report what is missing (extension,
    sign-in, defaults, permissions) and leave the files written so the user can fix and
    rerun the check.
4.  Report what was written and the next step: `sdd-epic` to start an epic.

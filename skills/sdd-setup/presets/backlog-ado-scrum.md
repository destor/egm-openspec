# Backlog: Azure DevOps (Scrum process)

Epics and features live as Azure DevOps work items in a project that uses the **Scrum**
process: work item types Epic and Feature, states New, In Progress, Done and Removed. This
file maps the artifacts and operations of the epic layer (`sdd-epic/format.md` in the
skills) onto Azure DevOps. The **Customer conventions** section is the part to edit for an
organisation's own rules; everything else follows from it.

Commands below use the Azure DevOps CLI (`az boards`, `az devops`). Where the harness has
the Azure DevOps MCP server instead, use its equivalent tools for the same operations.
Command details marked *verify* should be checked with `--help` against the installed
version when this file is set up.

## Settings

- **Organization:** `https://dev.azure.com/<org>`
- **Project:** `<project>`
- **Repository web URL:** `<URL of this repository in the browser>` <!-- for links from work items to repo files -->
- **Repo folder for epic files:** `docs/epics/` <!-- holds the artifacts that live in the repo -->
- **Wiki (all-in-ADO variant only):** `<project wiki name>`, path prefix `/Epics`

Prerequisites: the Azure CLI with the extension (`az extension add --name azure-devops`),
signed in (`az login`, or `AZURE_DEVOPS_EXT_PAT` for a personal access token), and defaults
set: `az devops configure --defaults organization=<org URL> project=<project>`. Setup
checks access with one read-only query before anything is written.

## Customer conventions

Edit this section to match the organisation. The defaults are the plain Scrum process.

| Item | Default | This organisation |
| --- | --- | --- |
| Area path | the project root | |
| Iteration path | the project's backlog iteration (waves are not dates) | |
| Tag prefix | `sdd-` | |
| Wave | tag `sdd-wave:<n>` | |
| Size | tag `sdd-size:<S\|M\|L>` (Effort left for the team's own estimate) | |
| Required fields on create | none beyond Title | |
| Title format | `<Epic or feature title>` | |
| Who may change State | anyone with Contributor rights | |
| Description format | HTML (headings, lists, tables, paragraphs) — Markdown if the organisation has enabled it for large text fields (*verify*) | |

## Where each artifact lives

| Artifact | Default | All-in-ADO variant |
| --- | --- | --- |
| Epic brief | Epic work item | Epic work item |
| Feature | Feature work item, child of the Epic | Feature work item, child of the Epic |
| Epic review | repo: `<repo folder>/<epic-id>/epic-review.md` | wiki page `/Epics/<epic-id>/Epic review` |
| Features review | repo: `<repo folder>/<epic-id>/features-review.md` | wiki page `/Epics/<epic-id>/Features review` |
| Progress | repo: `<repo folder>/<epic-id>/progress.md` | wiki page `/Epics/<epic-id>/Progress` |
| Feature map | repo: `<repo folder>/<epic-id>/feature-map.md` | wiki page `/Epics/<epic-id>/Feature map` (Mermaid renders in the ADO wiki) |
| Style record | repo: `<repo folder>/<epic-id>/drafts/style.md` | wiki page `/Epics/<epic-id>/Style` |
| Drafts | repo: `<repo folder>/<epic-id>/drafts/<feature-id>/<name>.html`, linked from the Feature | attachments on the Feature work item |
| Views | not kept: Azure Boards backlogs, queries and Delivery Plans show features by state and dependency | same |

The default keeps the agent's working files in the repo, where fresh-context reviewers and
resuming sessions read them as plain files; the backlog items people work with live in
Azure DevOps. To move everything into Azure DevOps, switch the four rows to the wiki
variant; the operations below give both.

## Properties

| Property | Epic | Feature |
| --- | --- | --- |
| `id` | tag `sdd-epic:<epic-id>` | tag `sdd-feature:<feature-id>` |
| `epic` | — | Parent link to the Epic, and tag `sdd-epic:<epic-id>` |
| `status` | State and tag `sdd-status:<status>`, see below | State and tag `sdd-status:<status>`, see below |
| `author`, `created` | Created By, Created Date | Created By, Created Date |
| `agreed` | line "Agreed: YYYY-MM-DD" under the title in Description | — |
| `kind` | — | tag `sdd-kind:enabler` for enablers; none for slices |
| `wave`, `size` | — | as in Customer conventions |
| `outcomes` | — | tag `sdd-outcome:<O-id>` per outcome |
| `depends_on` | — | Predecessor links to the features it depends on |
| `change` | — | tag `sdd-change:<change-id>` and a Hyperlink to the change's `proposal.md` |

**Status to State:**

| sdd status | Scrum State |
| --- | --- |
| Epic `draft` | New |
| Epic `agreed` | In Progress |
| Epic `closed` | Done (outcomes met) or Removed (abandoned) |
| Feature `stub`, `ready` | New |
| Feature `brainstorming`, `specified` | In Progress |
| Feature `done` | Done |
| Feature `dropped` | Removed |

The `sdd-status:` tag carries the exact status where one State covers several.

**Body:** the Epic's Description holds the whole brief body from `format.md`, with the
sections as level-2 headings. A Feature's Description holds everything except
**Acceptance criteria**, which goes to the Acceptance Criteria field
(`Microsoft.VSTS.Common.AcceptanceCriteria`) in the same GIVEN/WHEN/THEN form.

**Tags:** `System.Tags` is one semicolon-separated value; writing it replaces all tags.
Always read the current tags, change the ones needed, and write the full list back.

## Reference

- To a work item: its title linked to `https://dev.azure.com/<org>/<project>/_workitems/edit/<id>`.
- From a work item to a repo file: a Hyperlink relation to `<repository web URL>` plus the
  file path.
- To a wiki page (all-in-ADO variant): its wiki URL.
- The Epic's reference line in Description links the feature map, the review and the
  progress wherever they live; the features appear as child work items.

## Operations

- **Create epic:** `az boards work-item create --type Epic --title "<title>" --description
  "<body>" --area "<area>" --iteration "<iteration>" --fields "System.Tags=sdd-epic:<epic-id>; sdd-status:draft"`.
  Record the returned id in the progress. Then create the progress and an empty feature
  map where the table above says.
- **Read epic:** `az boards work-item show --id <n> --expand all`; to find it by epic id:
  `az boards query --wiql "SELECT [System.Id] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.WorkItemType] = 'Epic' AND [System.Tags] CONTAINS 'sdd-epic:<epic-id>'"`.
- **Update epic:** `az boards work-item update --id <n> --description "<body>"`, after
  reading the current Description so unauthored parts are kept.
- **Set epic status:** `az boards work-item update --id <n> --state "<State>" --fields
  "System.Tags=<full tag list with the new sdd-status>"`; for `agreed`, also update the
  "Agreed:" line.
- **Create feature:** `az boards work-item create --type Feature --title "<title>"
  --description "<body>" --fields "Microsoft.VSTS.Common.AcceptanceCriteria=<criteria>"
  "System.Tags=<tags>" --area "<area>" --iteration "<iteration>"`, then
  `az boards work-item relation add --id <feature> --relation-type parent --target-id <epic>`
  and one `--relation-type predecessor --target-id <dependency>` per `depends_on` entry
  (*verify* the relation type names with `az boards work-item relation list-type`).
- **Read feature / List features:** `az boards work-item show --id <n> --expand all`;
  `az boards query --wiql "SELECT [System.Id], [System.Title], [System.State], [System.Tags] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.WorkItemType] = 'Feature' AND [System.Tags] CONTAINS 'sdd-epic:<epic-id>'"`.
- **Update feature:** `az boards work-item update --id <n>` with the changed fields; add
  or remove Predecessor links to match `depends_on`.
- **Set feature status:** `az boards work-item update --id <n> --state "<State>" --fields
  "System.Tags=<full tag list with the new sdd-status>"`. Nothing else.
- **Link feature to change:** add the tag `sdd-change:<change-id>` (full tag list), add a
  Hyperlink relation to the change's `proposal.md` in the repository web URL (*verify*:
  `az boards work-item relation add --relation-type Hyperlink --target-url <url>`), and post
  a discussion comment: "Change <change-id>: requirements now live in the change; this
  feature is the seed it started from." On archive, remove the old Hyperlink and add the
  one to `openspec/changes/archive/YYYY-MM-DD-<change-id>/proposal.md`.
- **Find feature by change:** WIQL as in List features, with
  `[System.Tags] CONTAINS 'sdd-change:<change-id>'` instead of the epic tag.
- **Write feature map / Write epic review / Write features review / Rewrite resume /
  Append journal:** default — edit the repo file as the local preset does. All-in-ADO
  variant — read the page with `az devops wiki page show --wiki <wiki> --path "<path>"
  --include-content`, edit the content, and write it back with `az devops wiki page update
  --wiki <wiki> --path "<path>" --file-path <temp file> --version <ETag from show>`
  (`az devops wiki page create` the first time).
- **Write draft / Read drafts:** default — write the file in the repo and add a
  Hyperlink relation from the Feature to it in the repository web URL (once per file).
  All-in-ADO variant — upload the file as a work item attachment and link it to the
  Feature (*verify*: `az devops invoke --area wit --resource attachments --http-method POST
  --in-file <file> --query-parameters fileName=<name>.html`, then `az boards work-item
  update --id <n>` with an `AttachedFile` relation to the returned URL). The Feature's
  **Drafts** section lists the links.
- **Write style record / Read style record:** as **Write feature map**, at the path in the
  table above.
- **List open tickets:** open Product Backlog Items and Bugs in the area path:
  `az boards query --wiql "SELECT [System.Id], [System.Title], [System.WorkItemType] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.WorkItemType] IN ('Product Backlog Item', 'Bug') AND [System.State] NOT IN ('Done', 'Removed') AND [System.AreaPath] UNDER '<area>'"`.

The epic layer creates only Epics and Features. Product Backlog Items, Tasks and Bugs stay
with the team; OpenSpec changes keep their own `tasks.md`.

## Reviewer access

Give reviewers the work item ids of the Epic and the Features under review, and the paths
or wiki pages of the repo-side artifacts. They may run read-only commands only:
`az boards work-item show`, `az boards query`, `az devops wiki page show`, plus `rg`,
`grep`, `ls`, `openspec list`, `openspec show`. Never `create`, `update`, `delete` or
`relation add`.

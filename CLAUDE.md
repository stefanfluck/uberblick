# CLAUDE.md — Uberblick (single-file To Do replacement)

## Purpose
A personal task manager that replaces **Microsoft To Do** for project work.
- Microsoft retires the To Do apps on **30 June 2027**. Existing To Do tasks will **not** move to Planner; they stay visible in Planner's "My tasks" until that date.
- Planner was rejected as too heavy. Requirements: **simple**, **one list per project**, **tasks + subtasks (steps)**, **due dates**, **reminders**.
- Explicitly *not* needed: flagged emails, Outlook/Planner integration, sharing/collaboration.

## Hard constraints (do not break)
- **One self-contained file: `uberblick.html`.** No build step, no framework, no npm, no CDN, no network requests. Vanilla HTML/CSS/JS only.
- Must also run on **managed Windows PCs**: no installs, no admin rights. It is opened as `file://` in **Edge (Chromium)**.
- Data lives in **one JSON file, `tasks.json` by default, in a folder chosen by the user**, normally in OneDrive, with daily backups in `backups/`. A folder can hold several files (`work.json`, `home.json`); only one is open at a time. OneDrive provides sync, backup and version history.
- **Never overwrite a file that failed to parse or validate.** `save()` checks this too: see `changedOnDisk` and `readTasks`. The only ways to replace such a file are buttons the user clicks (`restoreFile`, `replaceDamaged`), and both keep a copy first.
- Keep the JSON **pretty-printed (2 spaces)** and human-readable. If the schema changes, bump `version` and migrate in `normalize()`.
- UI language is English. Dates are Swiss-style (`Fri 19.12.`, `18.12.2026`). "Next week" means next Monday.

### Verified on `file://` in headless Chrome
| Feature | Works on `file://`? |
|---|---|
| `isSecureContext` | ✅ true |
| `showOpenFilePicker` / `showSaveFilePicker` / `showDirectoryPicker` | ✅ |
| IndexedDB, localStorage | ✅ they survive reboots |
| Permission to a stored folder without asking | ❓ ends when Edge closes, unless Edge offers “Allow on every visit” |
| OPFS (`navigator.storage.getDirectory`) | ❌ `SecurityError`, so don't rely on it |
| Windows notifications | ❌ not used: often blocked on managed PCs, and not needed |
| Document Picture-in-Picture (always-on-top window) | ✅ offered by Edge 159; needs a real click |
| Install as an Edge app (PWA) | ❌ needs http(s); shortcuts with `--app` are used instead (`package/Setup.cmd`) |

## Repo layout (suggested)
```
uberblick.html    # the whole app
README.md         # for users: start, desktop shortcut, sharing the app
CLAUDE.md
uberblick.ico     # icon for the desktop shortcut
demo/             # invented example tasks; generate.py rewrites them with current dates
package/          # Setup.cmd (shortcuts), Read me.txt (for recipients), build.py -> dist/Uberblick.zip
tests/package.py  # tests the zip and Setup.cmd in a temporary folder
tests/run.py      # starts the tests in Edge (see Testing)
tests/e2e.html    # the tests
.gitignore        # tasks.json, tasks-backup-*.json
CLAUDE.local.md   # optional private notes, ignored by Git
```

## Data model (`tasks.json`)
```json
{
  "app": "tasks-html",
  "version": 11,
  "updated": "2026-12-18T09:05:00.000Z",
  "profile": { "name": "Anna Muster", "avatar": "🦊", "todayColor": "none", "importantColor": "none", "nextColor": "none", "plannedColor": "none", "waitingColor": "none" },
  "lists": [{ "id": "a1b2c3d4e5f6", "name": "Website", "emoji": "🚀", "color": "blue", "review": true, "order": 0 }],
  "tasks": [{
    "id": "f6e5d4c3b2a1", "listId": "a1b2c3d4e5f6",
    "title": "Write the home page text",
    "done": false, "doneAt": null,
    "status": "open",
    "important": true, "next": false,
    "todayOn": "2026-12-18", "todayOrder": null,
    "due": "2026-12-18",
    "remind": "2026-12-18T09:00",
    "reminded": false, "remindSeen": false,
    "repeat": null,
    "notes": "Max. 200 words",
    "steps": [{ "id": "…", "title": "Collect ideas", "done": true, "doneAt": "2026-12-18T09:00:00.000Z", "due": null }],
    "created": "2026-12-18T08:12:00.000Z",
    "order": -3
  }]
}
```
- **Version 2** (December 2026) added list `emoji`, task `status` and `next`, and step `due`. **Version 3** (December 2026) added `profile` and list `color`. **Version 4** (December 2026) added task `todayOn`. **Version 5** (December 2026) added task `todayOrder`. **Version 6** (December 2026) added task `remindSeen`. **Version 7** (December 2026) added `profile.todayColor`. **Version 8** (December 2026) added step `doneAt` and list `review`. **Version 9** (December 2026) added the fixed list `inbox`. **Version 10** (December 2026) added `profile.importantColor`, `nextColor` and `plannedColor`. **Version 11** (December 2026) added `profile.waitingColor`. `normalize()` fills the defaults for older files and refuses files with a higher version.
- The list with the id `inbox` (`INBOX`) is **New tasks**, the GTD inbox for tasks not sorted into a list yet. It always exists: `normalize()` adds it and resets its name and order, and tasks without a valid list go there. It can't be renamed, moved or deleted and has no emoji and no board, only a color. `sortedLists()` returns it first.
- Tasks can be added in Today (they go to New tasks), in New tasks and in each list (`canAdd`), not in Important, Next steps, Planned and Waiting (owner's decision).
- In the interface a finished task is **Done**, never “completed” (owner's decision).
- `status` is `open | progress | waiting`. The Done column is `done: true`, so `status` never holds `done`; a reopened task returns to its old column.
- `emoji` is one character as the user sees it (`firstChar`, joined emoji stay whole) or `''`.
- `profile.avatar` is an emoji, a 128 px picture as a `data:` URL (a few kB), or `''` (then initials are shown).
- `todayOn` is the day a task was put in Today with the sun. It counts only on that day; an older date makes the task a suggestion. Never clear it at midnight.
- `todayOrder` is the owner's own order in Today (`todaySort`), separate from `order`. Dragging renumbers the open tasks in Today; tasks without a number come first. Today therefore has no Overdue group.
- The name Uberblick is newer than the data: `app: 'tasks-html'`, the IndexedDB name and the `tasksapp.*` keys stay, so existing files and settings are found.
- `color` is one of `COLORS`. `none` is the default for new lists and for files without a color. `profile.todayColor`, `importantColor`, `nextColor`, `plannedColor` and `waitingColor` (view id + `Color`, see `viewColors`) are the same for these views, set with the icon next to the title.
- `due` is a local date (`YYYY-MM-DD`). `remind` is a local datetime (`YYYY-MM-DDTHH:MM`) with no time zone.
- `reminded` stops a reminder from firing twice. `reminded` and `remindSeen` together mean muted: not shown in the sidebar. `removeReminder` (the crossed-out bell) mutes a repeating task this way, so `spawnNext` can still set the next reminder; for other tasks it clears `remind`. Both are reset whenever `remind` changes.
- `repeat` is one of `daily | weekdays | weekly | monthly | yearly | null`.
- `order` sorts ascending. New tasks get `min(order) - 1`, so they appear at the top. Drag-and-drop renumbers open tasks to `0..n`. Done tasks are sorted by `doneAt` (newest first).
- Steps keep their array order; they have no `order` field. A step has its own optional `due`.
- The board uses the same `order` as the list view.
- `notes` is readable text: one line per paragraph, `- ` starts a bullet, `<b>`, `<i>`, `<u>` format text within a line, `\<b>` is a typed `<b>`. Links (`www.…`, `http(s)://…`) are recognized when shown, not stored.
- List `review: false` leaves the list out of the review. A step's `doneAt` is null if it was completed before version 8.
- IDs are 12 hex characters (`crypto.randomUUID`, with a fallback).

## Architecture (`<script>` sections, in order)
| Section | Key items |
|---|---|
| Constants | `FS` (picker detection), `LS_UI='tasksapp.ui'`, `LS_DATA='tasksapp.data'`, `VERSION`, `STATUS` (board columns), `STATUS_COLOR`, `COLORS`, `EMOJI` (picker), `REPEAT`, `ICON` (inline SVG strings) |
| Helpers | `h(tag, props, ...kids)` builds DOM; `ic()`, `uid()`; dates: `ymd`, `parseYmd`, `parseDT`, `fmtDT`, `addDays`, `addMonths` (clamps to month end), `dayDiff`, `nextMonday`, `dueLabel`, `remindLabel`, `nextDate` |
| State | `data`, `mode` (`'file'`\|`'local'`), `fileHandle`, `storedHandle`, `dirHandle`, `storedDir`, `lastModified`, `lastJson`, `version`/`savedVersion`, `saving`, `saveError`, `ui {view, selected, query, collapsed, board, detailsWidth, sideWidth, mini}`, `pip`, `openSteps`, `allDone`, `drag` |
| Validation | `normalize(d)` is the single entry point for loading, importing and migrating; it fills defaults |
| Views | `SMART`: **Today** (`inToday`: due ≤ today or `todayOn` = today; `suggestions()` open in the right pane through `renderSuggest`, which shares the pane with the task details; below it everything completed today, `doneToday`, unfolded again every day), **Important**, **Next steps** (circled N, as in GTD), **Planned** (grouped Overdue / Today / Tomorrow / Next 7 days / Later), **Waiting** (status `waiting`, all lists). List views use `ui.view = 'list:<id>'`. Search uses `ui.query` (title, notes, steps). Today and Planned use `effDue(t)`: the earliest date of the task and its open steps. `ui.board[listId]` shows a list as a board (`boardColumn`); Done shows the newest 20 until **Show all**. |
| Review | `ui.view = 'review'` (`renderReview`, data from `reviewData`): completed tasks and steps of 7, 14 or 28 days (`ui.review`, `reviewBack`), by list or by day, plus tasks in progress or waiting. A step counts on its own only if its task was not completed in the same period. `reviewText` is the copied text. No bars per list: without a target they say nothing (owner's decision). |
| Task ops | `newTask`, `toggleDone` (with Undo through a toast), `spawnNext` (repeat), `promoteStep` (an open step becomes a task in the same list, with its title and due date, and leaves the steps), `moveToColumn` (status and board drops), `moveTask`, `reorder`, `deleteTask` (Undo through a toast) |
| Render | `renderAll` = `renderSidebar` + `renderMain` + `renderDetails` + `renderStatus`. Full rebuild with `replaceChildren` (no virtual DOM). |
| Look | Flat and neutral (owner's decision): rows with hairlines, one accent color, titles in the text color. No gradients, cards with shadows or text characters as icons. Radius 4px for controls, 6px for surfaces; `--float` shadow only for popovers, dialogs and toasts. `.c-<name>` sets `--c`, used for a list's or status's dot. In the sidebar a list shows its emoji, or a dot in its color (`.emo.none`). A list whose color is not `none` also gets a tinted main area (`#main.tint`, only in that list; Today, Important, Next steps, Planned and Waiting can have one too; the task rows in it are neutral, see `--row`, `--row-hover`, `--muted0` etc., and the selected one is the brightest, white in light mode: `--row-sel`), and its tasks get a thin, full-height bar at the left in views that mix lists (`.task.tagged`). The List and Board buttons are always grey: the sidebar background (`--side0`), the active one darker (`--switch`), with the normal control border. Without a tint the selected row is grey (`--sel`), never blue (owner's decision). Exceptions: the yellow Suggestions button and the star. Inactive row icons stay faint until the row is hovered. The check circle, date and icons of a row line up with the first line of the title, so the circle is at the same height in every row. In the details pane the title is 20px like the list name, its sun, N and star are 22px (18px in the rows), steps are 15px and indented to the title text. The title is level with the “Add a task” field, with white space above it, and the outlined notes fill the pane down to the footer (owner's decisions). |
| Small window | `openPip` opens a Document Picture-in-Picture window, always on top. It is a separate document with a copy of the styles, run by the same script. `renderMain` calls `renderPip`, which rebuilds the task rows but keeps the input field. Toasts and reminders go there while the main window is hidden. |
| Save | `commit({details})` → `version++`, re-render, debounced `save()` (350 ms). `save()` writes the whole JSON via `createWritable()`. It flushes when the tab is hidden, and `beforeunload` warns if anything is unsaved. A failed save is retried after 1, 5, 25 and then every 30 s. `saveError` (`{ kind, text }` from `explain`) shows the red `#banner`: at once for an unreadable file or lost permission, otherwise from the second failure. |
| Merge | If the file changed while there are unsaved changes, `save()` calls `mergeFrom`: a three-way merge per field with `lastJson` as the base (tasks, lists, steps, profile). Same field changed on both sides: this window wins, a toast names the task. The other version is always copied to `backups/tasks-other-version-<time>.json`. Task objects are changed in place, because the details pane refers to them. |
| Undo | `commit` → `track` keeps JSON snapshots in memory (100, fewer if the file is huge: `UNDO_CHARS`). Pass `{typing: field}` for text input (merged for 2 s) and `{untracked: true}` for changes the user didn't make. `undo()` replaces `data`, so never keep task objects in long-lived callbacks: look them up with `taskById`. Reloading from disk clears the history. |
| Backups | `dailyBackup` copies `lastJson` (the state on disk) to `backups/<file name>-backup-<day>.json` on load and before the day's first save; 14 are kept. `writeCopy` keeps 5 each of `tasks-before-restore-`, `tasks-before-cleanup-`, `tasks-other-version-` and `tasks-damaged-<time>.json`. The names start with the name of the open file (`stem`; `tasks-` stands for `tasks.json` here), so files in one folder never share, list or prune each other's backups (`ownFile`). `prune` deletes only files with these names. Errors never block saving. |
| Cleanup | `showCleanup`/`cleanUp` (in the Backups dialog) delete tasks completed more than 1, 2 or 3 years ago, only after a click and only if the copy `tasks-before-cleanup-<time>.json` was written. Never automatic. Measured with invented tasks (10 per workday, 645 bytes each): 1.7 MB a year; with 10 years (16 MB) a change takes about 45 ms and a save 70 ms. |
| Files | `connect(handle, ask, isNew, dir)` (first `settle()`: waits for a running save and backup, so two files never get mixed), `chooseFolder`, `chooseFile` (lists the files of `taskFiles`, or opens the only one at the start), `createFile` (never touches an existing file), `switchFile`, `openFile` (single file, no backups), `startLocal` (fallback), `afterLoad` (starts timers once), `checkExternal` |
| Handle persistence | IndexedDB: database `tasks-html`, store `kv`, keys `file` and `dir`. Permission is requested for the folder and covers the file. On start, `queryPermission` loads directly if granted. Otherwise an overlay shows **Open "tasks.json"**: `requestPermission` needs a click, so expect **one click per browser session**. |
| Reminders | `checkReminders` runs every 15 s and on focus. `fireReminder` plays a WebAudio beep and the sidebar section `#reminders` (`renderReminders`) moves the task to the top with a bold title, red time and red bell (no box or colored area, owner's decision); only the small window gets a toast (Open / In 10 min / Dismiss, which also removes the reminder). Tasks can't be completed from the reminders (owner's decision). It also flashes the tab title when the tab is hidden. |
| External changes | `checkExternal` runs on focus and every 30 s, **only when there are no unsaved changes**. It compares `lastModified`, then the content against `lastJson`, and reloads if they differ. If the file can't be read, it shows an error and the tasks stay in the window. |
| Sidebar | `#sideScroll` holds everything below the search and is the only scroller; the sections never scroll on their own (owner's decision). All scrollbars are narrow and without arrows (`::-webkit-scrollbar`; don't set `scrollbar-width` or `scrollbar-color`, they switch this off). The gear (`#setBtn`) next to the name opens `#setPop` with the file name, Backups and Switch file (no separate entry for the folder, owner's decision) (`renderStatus`); it turns red on `saveError` or `backupError`. `fold` collapses `lists` or `reminders` (`ui.collapsed['side:…']`); `checkReminders` opens the reminders when one is due. The number in `.rem-h` counts the reminders that are not muted. |
| Prefs | localStorage `tasksapp.ui`: `view`, `collapsed` (Done is collapsed by default), `board`, `detailsWidth` and `sideWidth` (`applyWidth` and `applySide` limit them to the window without changing the saved value; `resizer` handles both borders) |
| Task menu | `showTaskMenu`: right-click on an open task in `#taskArea` (rows, board cards, review) opens `#taskMenu` (Today, next step, important, due today, due tomorrow, remove due date, Move to…, which shows the lists in the same menu). It doesn't select the task; `.ctx` marks its row. Completed tasks and the small window keep the browser's menu. `closePops` closes it. |
| Keys | `N` new task · `>` search (`/` needs Shift+7 on a Swiss keyboard) · `Esc` close/clear · `Del` delete selected task |

## Gotchas (learned the hard way)
- **Focus vs. re-render:** `commit()` re-renders the sidebar and main area but **not** the details pane, so typing in the title, notes or steps keeps focus. Use `commit({details:true})` only for structural changes (toggles, adding/removing steps, delete).
- **Notes** (`notesEditor`) are a `contenteditable` with the interface of a text field (`value`, `selectionStart`, `setSelectionRange`). `noteNodes` builds the DOM from the text, `noteLines`/`noteText` read it back. Never put note text in through `innerHTML`; paste and drop insert plain text. Formatting uses `execCommand`, which keeps the browser's undo. Opening a note must not change it. Links typed by hand become clickable when the field loses focus.
- **Date and datetime inputs:** never re-render the details pane in their `change` handler. `stepRow` therefore updates its date label in place. Edge fires `change` while the user is still typing segments.
- `renderMain()` skips writing `#titleInput` while it has focus, so list renaming works.
- **`h()`:** a prop is set as a property if `k in el`, otherwise as an attribute; `null`/`false` are skipped. For `<select>`, set `.value` **after** the options exist. Use the `html` prop **only** for static `ICON` strings; user text must always go in as text nodes.
- **`replaceChildren(null)` inserts the text "null".** Use `.filter(Boolean)` on any list that may contain `null`. This bug occurred in `renderStatus`.
- **Toasts are bottom-centre.** At bottom-right they covered the details footer (the delete button). They stay above `#saved`, the line with the time of the last save (`renderSaved`, from `lastModified`, so it is right after opening too; refreshed every 15 s).
- A new file may not exist until the first write, so `connect(..., isNew=true)` treats `NotFoundError` as an empty file. For a **stored** handle, `NotFoundError` means the file was moved or renamed: show the error and clear `storedHandle`. **Never create a blank file silently.**
- `createWritable()` writes through a temporary `tasks.json.crswap` next to the target, and OneDrive may briefly sync it.
- **Repeat:** completing a repeating task creates the next instance. Its steps are reset, `status` goes back to `open` and `next` to false, `remind` and the step dates are shifted by the same number of days, and the next date advances until it is ≥ today. The completed copy gets `repeat = null`. Monthly repeats clamp to month end (a 31st drifts to the 28th/30th; this is accepted).
- `renderMain` calls `renderDetails` only when no task is selected (to show or hide the suggestions). With a task selected it must not, see the first point.
- `renderDetails` replaces `#dBody`, not `#details`, because `#details` also holds the resize border `#grip`. The sidebar has its own, `#sideGrip`.
- **Two documents:** `$()` only searches the main window. Use `pip.document` for the small one. A web page can't minimize its own main window.
- **`dragleave`** also fires on child elements, so check `el.contains(e.relatedTarget)`.
- Date inputs display in the OS/browser locale (for example `de-CH` or `en-US`).
- The reminder has separate date and time fields, because the combined `datetime-local` picker always starts with the current time; `REMIND_TIME` is the default.
- CSS has no selector for an empty date field, so `markEmpty` sets the class `blank`, which hides the `TT.mm.jjjj` text until the field has focus. `commit` and `renderDetails` call it.
- **`Setup.cmd`:** keep it ASCII with CRLF (`build.py` converts). Paths reach PowerShell through environment variables, so spaces, `&`, `%` and umlauts are safe. A shortcut contains the full path, so it can't be shipped ready-made.
- Top-level functions are globals (classic script), so tests can call them via `page.evaluate` (e.g. `checkReminders()`, `checkExternal()`).

## Testing
```bash
python tests/run.py                # add a folder name to also save screenshots (light and dark)
python tests/package.py            # after changes in package/
```
- The tests need no browser automation, because managed PCs often block remote debugging, so **Playwright and Selenium can't be relied on**. Instead, `run.py` (standard library only) serves the app on `127.0.0.1:8765` and opens `e2e.html` in a normal Edge window. That page controls the app in an iframe and reports back. The window closes itself if everything passed.
- The file pickers are mocked with OPFS, which works over http but not on `file://`. Your own `tasks.json` is not touched.
- `frame.contentWindow.eval()` reaches the app's top-level `let`/`const`, e.g. `ev('checkReminders()')`.
- Screenshots are drawn through an SVG `foreignObject`, so they are close to the real page but not pixel-exact.

- The always-on-top window is replaced by an iframe in the tests.

**Manual only (in Edge):** the real always-on-top window, real file picker and permission prompts, mouse feel of drag-and-drop and resizing, Edge sleeping tabs, OneDrive sync behaviour.

After UI changes, check the screenshots in both **light and dark**.

## Known limitations
- Reminders fire **only while the tab is open**. Background timers are throttled to about once per minute, and Edge's sleeping tabs can suspend the page, so the tab should stay pinned.
- No phone access.
- Two PCs: changes are merged (see Merge), but only if OneDrive delivers them to the same file. If both PCs were offline, OneDrive may create a second file such as `tasks-PCNAME.json`, which the app doesn't notice. A repeating task completed on both PCs creates two next tasks.
- If IT disables the File System Access API in Edge, the app falls back to localStorage. The user must then use **Backup**.

## Ideas / backlog (not yet requested; ask before building)
- Converter that imports the **Microsoft To Do export**. Microsoft hasn't published the format yet; the deadline is 30 June 2027.
- Sorting per list (due date, importance, A–Z).
- Quick-add syntax (e.g. `Bericht !morgen *`).
- Export a list as Markdown (for Obsidian/Confluence).
- Optional German UI strings.

## Working on this project
- Keep answers concise and structured. Iterate in small steps.
- Swiss defaults: date formats, de-CH, CHF.
- For comparisons, give a table first, then a short conclusion.
- Before a change, say what will change. After it, run `python tests/run.py`.

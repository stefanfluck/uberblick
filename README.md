# Uberblick

A simple task list in a single file. It runs in Microsoft Edge or Google Chrome, needs no installation and no account, and sends nothing over the network. Your tasks are saved in a folder that you choose.

![The Today view with open tasks, done tasks and the sidebar](docs/assets/today.png)

## Getting started

You need the file `Uberblick.zip`.

1. Right-click `Uberblick.zip`, choose **Extract All…** and select your OneDrive folder. This creates the folder `Uberblick` there.
2. Open that folder and double-click `Setup.cmd`. It adds Uberblick to your desktop and Start menu and opens it. If Windows shows a warning and you trust the person who sent you the file, click **More info > Run anyway**.
3. Click **Choose a folder…** and select the same `Uberblick` folder, then click **Create**. The app creates `tasks.json` and daily backups there. You can also enter another name.
4. Click **Set your name** at the top left to add your name and a picture or emoji.

The app remembers the folder. After Edge was closed, it needs your permission again: press `Enter` and allow access. If Edge offers **Allow on every visit**, choose that, and your tasks open directly from then on.

**Pin it:** search for Uberblick in the Start menu, right-click it and choose **Pin to Start** or **Pin to taskbar**.

**If `Setup.cmd` is blocked on your PC:** double-click `uberblick.html` instead. If it opens in another browser, right-click it and choose **Open with > Microsoft Edge**. You can also [create the shortcut by hand](#create-a-shortcut-by-hand).

## Plan your day

**Today** shows everything that is due or overdue, plus the tasks you add yourself: click the **sun** on a task, or type a new one in the Today view.

Not sure yet where a task belongs? Tasks you add in Today also go to **New tasks**. Sort them when you have time: drag them onto a list on the left, or right-click them and choose **Move to…**. A task you add inside a list stays in that list.

**Right-click** an open task in any list to add it to Today, mark it as next step or important, make it due today or tomorrow, remove its due date, or move it to another list.

Drag the tasks into the order you want. The order in your other lists stays the same. To give Today, Important, Next steps, Planned, Waiting or New tasks its own background color, click the icon next to its title.

The list starts fresh every day. **Suggestions** opens on the right and offers you:

- tasks you had in Today on earlier days but didn't finish
- tasks planned in the next 2 weeks
- tasks planned in 2 to 4 weeks
- your next steps

Click **+** to add one to Today. What you finish stays visible under **Done today**.

## Show a list as a board

Each list can be shown as a list or as a board with the columns Open, In progress, Waiting and Done. Switch with **List** and **Board** at the top right. Drag a task to another column to change its status.

![A list shown as a board with four columns](docs/assets/kanban-view.png)

## Notes

Every task has a note field in the right panel. Click a task to open it.

![A list with the details of a task and its note field on the right](docs/assets/task-edit.png)

- **Format text:** use the buttons above the note, or Ctrl+B (bold), Ctrl+I (italic) and Ctrl+U (underline).
- **Bullet list:** type `- ` at the start of a line, or use the list button. Press Enter twice to end the list.
- **Links:** addresses like `www.example.ch` or `https://example.ch` become links. A link you typed works as soon as you click outside the note. To edit a link, click next to it and move the cursor with the arrow keys.
- **Pasted text** loses its original formatting, except when you copy from another note.

## Review your last weeks

**Review** at the bottom left shows what you got done in the last 1, 2 or 4 weeks, for example for a team meeting. Use the arrows to go back to earlier periods.

![The review of the last two weeks](docs/assets/review.png)

- Click a list to see its done tasks, or choose **By day**. Click a task to open it.
- Steps count too: a done step of a task that is still open is listed with the name of the task.
- **Still going on** shows the tasks with the status In progress or Waiting.
- **Copy as text** copies the whole review, so you can paste it into an email or your notes.
- To leave out a list, for example a private one, point at it and click the crossed-out eye. Click its name under **Left out** to include it again.

Steps you marked as done before this version have no date, so they don't appear.

## Undo and backups

**Saving** is automatic. The line below your tasks shows when they were last saved, for example `Saved 15:51 · 3 min ago`.

**Undo:** press `Ctrl+Z` or click the arrow at the top right. `Ctrl+Y` brings a change back. This works for up to 100 changes, until you close the app.

**Daily backups:** once a day, before your first change, the app saves a copy in the `backups` folder next to your tasks file. The last 14 are kept. To go back to one, click the gear next to your name, then **Backups** and **Restore**. If the gear turns red, there is a problem with saving or the backups. Your current tasks are saved there first.

**If the file is empty or damaged** when you open the app, for example after an interrupted sync, the app changes nothing and offers you the backups to restore.

**If a red banner appears at the top,** your latest changes are not saved. It tells you why and what to do. Keep the window open: the app keeps trying.

**If the file gets big:** done tasks stay in the file, so you can search and review them. With 10 done tasks per workday, it grows by about 1.7 MB a year, which is no problem for several years. To shorten it, click the gear next to your name, then **Backups** and **Delete old done tasks…**, and choose 1, 2 or 3 years. A copy of the whole file is saved first. The last 5 of these copies are kept.

The backups are normal files, so they survive restarts and cleared browser data. They don't help if the PC itself is lost, unless the folder is in OneDrive.

## Create a shortcut by hand

`Setup.cmd` does this for you. Run it again if you move the folder or use a second PC. If it is blocked, create the shortcut yourself. It opens the app in its own window, without tabs or an address bar.

1. Open `uberblick.html` in Edge, click the address bar and copy the address. It looks like `file:///C:/Tools/Uberblick/uberblick.html`.
2. Right-click an empty spot on the desktop and choose **New > Shortcut**.
3. Enter this as the location, with your own address at the end:

   ```
   "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --app="file:///C:/Tools/Uberblick/uberblick.html"
   ```

4. Click **Next**, name it `Uberblick` and click **Finish**.

**Icon (optional):** save `uberblick.ico` next to `uberblick.html`. Right-click the shortcut, choose **Properties > Change Icon… > Browse…** and select `uberblick.ico`.

**Start menu:** press `Win+R`, enter `shell:programs` and copy the shortcut into the folder that opens.

If you move `uberblick.html` later, create the shortcut again, because it contains the full path.

<details>
<summary>The same with PowerShell</summary>

Open PowerShell in the folder that contains `uberblick.html` and `uberblick.ico`, then run:

```powershell
$s = (New-Object -ComObject WScript.Shell).CreateShortcut("$([Environment]::GetFolderPath('Desktop'))\Uberblick.lnk")
$s.TargetPath = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
$s.Arguments = "--app=`"$(([Uri]"$PWD\uberblick.html").AbsoluteUri)`""
$s.IconLocation = "$PWD\uberblick.ico"
$s.Save()
```

</details>

## Good to know

| Topic | Details |
|---|---|
| **Small window** | The button with the two frames at the top right opens a small window that stays on top of all other windows. It shows one list and a field for new tasks. You can minimize the main window, but don't close it. |
| **Sidebar** | Drag its right border to make it wider, for example for long list names. Double-click the border to reset it. The border of the task details works the same way. Click **Lists and Projects** or **Reminders** to fold the section or open it again. The number next to Reminders shows how many are active. When a reminder is due, the section opens by itself. |
| **Reminders** | They are listed at the bottom left. When one is due, it moves to the top with a red time and a sound. It stays there until you click **In 10 min** or the crossed-out bell, which removes the reminder from the task. The task itself stays open. If it repeats, only this reminder is muted, and the next one comes as usual. Click a reminder to open its list and the task. This works only while the app is open; missed reminders appear the next time you open it. |
| **Steps** | To turn a step into its own task, point at the step and click the arrow. The name and due date are kept. |
| **Waiting** | Shows the waiting tasks of all lists, for example when you need an answer from someone. Set the status to **Waiting** in the task details, or drag the task to the Waiting column of the board. |
| **Next steps** | The circled **N** marks a task as a next step, as in Getting Things Done. |
| **Several files** | To keep work and private tasks apart, use one file for each, for example `work.json` and `home.json` in the same folder. Click the gear next to your name, then **Switch file**, to open another file or create a new one, empty or as a copy of your tasks. Each file has its own lists, name and backups. The app opens the last one you used. |
| **Two PCs** | You can use the same OneDrive folder on two PCs. If both changed something, the changes are combined. If both changed the same detail of a task, the window that saves last keeps its version, tells you, and puts a copy of the other one under **Backups**. Wait until OneDrive has synced before you switch PCs. |
| **Keyboard** | `N` new task, `>` search, `Esc` close, `Del` delete the selected task, `Ctrl+Z` undo, `Ctrl+Y` redo. |

## Share the app

Pass on `Uberblick.zip`. It contains the app, its icon, `Setup.cmd` and a short read-me. A OneDrive link works better than an email attachment, because some mail filters block zip files that contain scripts.

**Don't pass on your own `Uberblick` folder.** It contains your tasks, notes, name and picture (`tasks.json` or the names you chose, and `backups`).

**Build the zip** (only if you work on the app itself, needs Python): run `python package/build.py` in the project folder. This creates `dist/Uberblick.zip` from the app files only.

## Update to a new version

Extract the new `Uberblick.zip` to the same place as before and replace the files. Your tasks file stays as it is and is converted the next time something is saved. If you use the app on several PCs, update all of them, because an older version refuses a file saved by a newer one.

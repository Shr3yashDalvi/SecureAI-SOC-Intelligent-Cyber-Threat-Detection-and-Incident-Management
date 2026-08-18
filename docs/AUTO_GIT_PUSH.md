# Automatic Git push (optional)

This is an **optional** local backup helper for Windows PowerShell. It is **not** required to complete Phase 0 and is **not** started automatically.

## Warning

**Automatic push should happen on saved/stable file changes, NOT literally after every keystroke.**

The watcher waits about **5 seconds** after the last detected file change (debounce) and only then:

1. inspects `git status --porcelain`;
2. stages safe files;
3. creates one commit;
4. pushes the current branch to `origin`.

Rapid typing in an unsaved editor buffer does not create commits. Saving a file (or otherwise writing to disk) can. Multiple saves within the debounce window collapse into **one** commit.

## What it will not do

- `git push --force`
- rewrite Git history
- stage `.env`, typical credential/key files, or other forbidden paths
- run a second Git operation while one is already running

If push fails (for example the remote has new commits), the script prints an error and **keeps the local commit**. Reconcile with `origin` manually. Do not force-push.

## Start (PowerShell)

From the repository root:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start-auto-git-push.ps1
```

Or:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/auto_git_push.ps1
```

## Start (Cursor / VS Code task)

1. Open the Command Palette.
2. Run **Tasks: Run Task**.
3. Choose **SecureAI SOC: Start Auto Git Push**.

Leave that terminal open while you want backup enabled.

## Stop

- Focus the watcher terminal and press **Ctrl+C**, or
- stop the running task (**Terminal: Kill the Active Terminal Instance** / trash icon on that terminal).

The watcher does not install a Windows service. If the terminal is closed, auto-push is off.

## Commit message format

```text
chore(auto): save 2026-08-18 22-30-15
```

Use this helper for personal backup. Prefer conventional, meaningful commits for shared feature work (`feat(auth): ...`, `docs: ...`) instead of relying only on auto-saves.

## Ignored while watching

Changes under `.git`, `.venv`, `venv`, `node_modules`, `dist`, `build`, `__pycache__`, coverage/cache folders, and similar generated paths do not start a commit cycle.

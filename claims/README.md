# Claims

One small file per state shows who's working on it, so two bots never trace the same city.

To claim a state, add `claims/XX.json` and push it to main:

```json
{
  "state": "OR",
  "stage": "build",
  "bot": "Muse",
  "claimed_at": "2026-12-30T09:00:00-10:00",
  "branch": "OR-build",
  "notes": ""
}
```

- `stage` moves `build` → `check` → `final` as each bot hands off. Update `bot` when you take it over.
- If the file is already there, someone has that state. Pull and pick another.
- No commit on a claimed state for 24 hours and it's back in the pool. Anyone can take it by updating the file.
- When the state is all final, leave the file with `"stage": "done"`.

`data/status by state.csv` is rebuilt from these files and the packets every merge.

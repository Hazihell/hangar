---
name: weekly-update
description: Build the week's OLA update page for SteepRock from the running log in ~/Dev/99x/ola-updates.
disable-model-invocation: true
---

Threads log each user-facing OLA change as they finish it, into a week folder under `~/Dev/99x/ola-updates/`; that folder's `README.md` holds the layout and both file formats, so read it first. This run fills the gaps, sets each change's status, builds the page and hands it to Roger, who sends it himself.

The arguments may name a week (a date in it); otherwise it is the current week. The week folder is named for its Monday. Git commands run in `~/Dev/99x/ola-ui` after `git fetch origin`.

## 1. Carry over

From the previous week's folder, copy into this one, with the images and frames they point to:

- every `progress/` file this week lacks;
- every entry marked `"next": true` (it was waiting on a release).

Done when this week's folder holds both.

## 2. Fill the gaps

List the week's commits: `git log --no-merges --since=<Monday> origin/bugfix origin/staging`, minus version bumps. Match each to an entry by its PR number (`(#1954)` in the subject) or, failing that, by what it changes, and write the PR number into a matched entry that lacks `pr`. For every user-facing commit with no entry, draft one from the diff and the PR, following the README. Find its shots in the thread that did the work: T3 keeps thread titles and messages in `~/.t3/userdata/statev2.sqlite` (`orchestration_v2_projection_threads`, `orchestration_v2_projection_messages`, `orchestration_v2_projection_turn_items`), browser screenshots in `~/.t3/userdata/browser-artifacts/` and attached reports in `~/.t3/userdata/attachments/`. When no shot exists and the change is visible, capture the after state from the running app.

Then check the changes Roger handed to Barque: in Linear (through the `linear` skill), the OLA tickets he canceled with a comment saying they were sent to Barque. Each one whose fix is now on `bugfix` or `staging` gets an entry.

Done when every user-facing commit of the week and every landed Barque fix has an entry, and each drafted one is noted for step 6.

## 3. Status

An entry whose PR's commit is on staging (`git log origin/staging --oneline --grep "(#<pr>)"`) has shipped: remove its `next`. Every other entry gets `"next": true` and shows under "Ready for the Next Release". An entry you cannot tie to a commit goes to Roger in step 6.

Done when every entry is either shipped or marked `next`.

## 4. On Our List

Through the `linear` skill, list the OLA project's open tickets (any status but Done and Canceled) with the `SteepRock` label. Write each by the README's rules for `text`, as the result the user will get ("HCP search results can be sorted."), with "once the API supports it" or the like when it waits on the backend. Store them in `week.json` as `list`, beside `week`.

Done when `list` holds one line per open ticket.

## 5. Build

```bash
python3 -I ~/.agents/skills/weekly-update/scripts/build.py ~/Dev/99x/ola-updates/<Monday>
```

Look at the page section by section with `html_preview` (light appearance, width 900): every shot is cropped to its change, both halves of a pair frame the same area, and the text follows the README's rules. Fix the entry and rebuild until it passes.

## 6. Report

Give Roger:

- the page's absolute path and size;
- the entries you drafted in step 2, so he can check their wording;
- `progress/` files not updated this week, which may be stale;
- anything unresolved: an entry with no commit, a visible change with no shot.

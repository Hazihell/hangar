---
name: slack-triage
description: Turn the feedback in a Slack conversation into frontend Linear tickets and a backend list, on a split Roger approves before anything is created.
disable-model-invocation: true
---

Stakeholders drop feedback into Slack as loose messages and screenshots. This run turns it into one item per request, sorts each into frontend or backend with evidence from the code, and, once Roger approves the split, files the frontend items through the `linear` skill and hands him the backend list to pass on. Nothing is written to Linear before he approves.

The arguments name the conversation (a Slack link, a channel, or the people in a group DM) and a range: a date ("from Nov 4"), a single message link, or both. A range runs to now unless it says otherwise. Slack shows times in Roger's zone (-03); a day starts at local midnight.

## 1. Gather

Read every message in the range with `slack_read_channel` (`oldest`/`latest` as Unix timestamps), every thread with replies through `slack_read_thread`, and every file through `slack_read_file`. Look at each screenshot. For a video, pull frames (`ffmpeg -loglevel error -ss <s> -i <video> -frames:v 1 <out>.png`) until you can name the screen it shows. A single message link starts a request: read the messages around it until the request ends.

Done when every message, thread and file in the range has been read or looked at.

## 2. List the items

One item per distinct request, even when it spans several messages. Each item carries: who asked, what they asked in their words, the screen or URL, the files, and the permalink of its first message (`https://<workspace>.slack.com/archives/<channel>/p<ts without the dot>`).

Set aside, with the reason:
- **Done:** a reply says it is fixed or in production.
- **Underway:** someone already said they are on it.
- **Question:** a question that is not yet a request (Roger may still want it tracked).
- **Not for us:** chatter, or a request for someone else's work.

Also note what the conversation asks of Roger that is not a ticket, such as an update that is due.

## 3. Sort

Check the code for each item before you call it: what the screen renders, what request it sends, what the response carries. Then:

- **Frontend:** the UI can fix it or work around it. This includes poor data the UI can present better (a small thumbnail stretched into a large card), and an error the server returns on purpose (a 401 for a record outside the account's license) that the UI should explain instead of showing as a crash.
- **Backend:** the fix needs data or an API change the UI cannot make: a wrong match in the data, a missing field, a server error with no reason behind it.
- **Possibly backend:** the answer depends on an investigation (the UI sends the right request and the results still ignore it). It becomes a frontend ticket that says when to hand it over, and it is also listed for the backend.

When something "used to" work, or a screen "lost" a message or a control, look for behaviour the redesign dropped: `git log -S "<text>"`, and the legacy code under `src/pages`. A restored behaviour is a frontend item.

## 4. Approve

Show Roger the split in chat and wait:

- **Frontend:** item, screen, one line of evidence from the code, and the priority the `linear` skill would give it.
- **Backend:** item, example, why the UI cannot fix it.
- **Possibly backend:** item, and what decides it.
- **Set aside:** item, and the reason.

Apply his corrections. A correction that states a rule ("we can improve this on the UI side") applies to every item it fits, not just the one he named.

## 5. File

Through the `linear` skill: one ticket per frontend and possibly-backend item, with every screenshot and video from its messages attached, the reporter's words quoted, the Slack permalink as the source, and the `SteepRock` label when the reporter is at SteepRock.

## 6. Report

- The tickets created, as linked identifiers with titles.
- The backend list, ready to paste to the backend team: for each, what is wrong, an example link, the evidence, and the Slack link.
- Possibly backend, and the set-aside items with reasons.
- Anything the conversation asks of Roger that is not a ticket.

# Consulting outreach

Claude finds consultants worth talking to, writes each one a short email about something they did, and drafts your answers
when they reply. The aim is coffee chats and mentors.

**To start:** open the Claude desktop app, go to **Code**, and paste this:

> Set this up for me: (link to this page)

Claude asks you some questions, connects your email and creates the daily routine. Have your **CV** ready. Allow about an
hour. It then runs in Claude's cloud, so your computer can be off. After that you spend 15 to 20 minutes a day checking drafts and answering replies.

`Guide.pdf` explains how it works and how to change it.

---

## Claude: setup

If the user pasted this link or asked to set it up, do these steps in order. The user may never have used GitHub or a
terminal, so use plain words. Ask questions with question cards where you can, a few at a time, and skip what their CV
already answers. `tools/run.py doctor` always shows what is still missing, so run it to pick up a setup that stopped halfway.

**During setup**
- Never ask for a password or key in chat. The user signs in and types keys into the file themselves.
- Everything personal goes in `my/`. It is saved only to the user's own private repo, by `tools/run.py sync`. Keys never are.
- Email nobody except the user. Tests go to their own address.
- If a step fails, say so and offer the next best option.

**1. Copy it.** If this is not Claude Code, tell the user to paste the link in the Code tab. Ask if they use Windows or a Mac.
- On Windows, install Git for Windows if it is missing. The commands here need its Bash. On a Mac, use the built-in terminal.
- Check for Python 3.10 or newer (`python`, `python3` or `py`) and install it if it is missing. Ask before installing anything.
- Have them make a free GitHub account if they have none. Install the GitHub CLI (`gh`), then have them sign in with
  `gh auth login --web --git-protocol https`, followed by `gh auth setup-git`.
- Copy this repo with `git clone` into `Documents/outreach`. In that folder, make their own **private** copy. The cloud run
  reads and saves there:
  ```
  git remote rename origin updates
  gh repo create outreach --private --source . --remote origin --push
  ```
- Run `PY -m pip install -r requirements.txt`, then `PY tools/run.py init`. PY is the Python command that worked.

**2. CV.** Ask them to upload it. Save a copy as `my/cv.pdf`. Pull out 5 to 10 facts, each with a number from the CV. At least 3 are needed. Where a good fact has no number, ask for it. Never make one up. Read the list back and
have them confirm every line. No first email can be written without this.

**3. Them and their goal.** Collect the answers. Step 4 saves them all at once.
- Full name, school, major and graduation year (`school_names`: the full name first, then short forms)
- Which internship (`recruiting_for`, such as "summer 2028"), and any application dates they know
- Target cities and firms (`target_firms`, empty means all in `firms.json`). Why each firm, in a line
- "What I can offer": two or three small things they would really do, that a consultant could accept from a
  student. Good: a student's view, or sharing something with a campus club. Bad: anything touching client work
- For Singapore or Manila: their link to the city, and whether they can work there. Add it to `about`
- People they already know at these firms. They should write to those themselves, so add them to `do_not_contact`
- How they sign off (`sign_off`), and anyone who must never be contacted (`do_not_contact`)
- Three emails they wrote themselves. Keep the examples and describe the style (`voice`)

**4. Where they are and when they can talk.** This decides which call times and meetings replies offer.
- Where do you live now? City and area (`home_city`, `timezone`)
- Will you be anywhere else in the next 6 months, such as home for a break or studying abroad? With dates
  (`trips`, such as `{"city": "Manila", "from": "2027-06-20", "to": "2027-08-15", "timezone": "Asia/Manila"}`)
- When are you free for a 20-minute call on each weekday? Offer to read a photo of their class timetable (`free_hours`, such
  as `{"Mon": [["09:00", "11:00"], ["20:00", "22:00"]]}`)
- Singapore and Manila are 12 or 13 hours ahead of New York. Can you take calls between about 8 and 11 in the evening, or
  very early? If neither, say that those two cities will be hard to turn into calls
- Video, phone or both (`call_methods`), and how many days' notice you need (`notice_days`)
- Would you meet in person? Which area, and how far would you travel? (`meet_in_person`, `meeting_area`)

Then save everything with one command. It writes every file, refuses mistakes and prints sample call times for each city:
```
PY tools/run.py setup - <<'END'
{"config": {"sign_off": "Sam", "school_names": ["New York University", "NYU"], "recruiting_for": "summer 2028",
  "target_cities": ["New York"], "target_firms": [], "home_city": "New York", "timezone": "America/New_York", "trips": [],
  "free_hours": {"Mon": [["09:00", "11:00"]]}, "call_methods": ["video"], "notice_days": 3, "meet_in_person": true,
  "meeting_area": "near Washington Square"},
 "about": ["Economics at NYU, graduating 2029"], "facts": ["<fact with a number>", "<another>", "<another>"],
 "offers": ["<offer>"], "why_firms": ["<firm: reason>"], "voice": "<style notes and their three emails>", "do_not_contact": []}
END
```
Show them the call times and fix the hours if they look wrong. To change something later, send only the part that changed.

**5. Email.** Ask which address to send from. Have them add Composio under Settings > Connectors, start its Gmail
connection and give them the sign-in link. Read the connected address back, confirm it and save it as `gmail_account`. A
school account may block this. If so, offer a personal Gmail.

Then test it. Have them send that address an email from another account and reply to it. Run `GMAIL_FETCH_EMAILS` with the query
`in:inbox newer_than:1d`, `max_results` 5 and `include_payload` false. The result must show the text, thread id and date. If it
does not, find the options that do and correct step 2 of `prompts/daily.md`.

Test sending too, because the routine sends by itself. Create a draft to their own address with `GMAIL_CREATE_EMAIL_DRAFT`, send
it with `GMAIL_SEND_DRAFT`, and have them confirm it arrived. Then send a reply in the same thread the same way, using its
`thread_id` and no subject, and check it lands in that thread. If either fails, leave `auto_send` false and say so.

**6. Lead tools.** Open each signup page and wait. Open `my/keys.env` in Notepad or TextEdit for them. They paste each key
after its `=` and save.
- **Firecrawl** finds people. Needed.
- **Hunter** finds addresses and each firm's address format. Needed.
- **Lusha** finds more addresses. Optional.
- **Apollo** has no key on its free plan, so the script cannot use it. Offer its Claude connector only for looking up one
  person by hand. Skip RocketReach, whose free plan gives about 5 lookups.

Run `doctor` again until nothing needed is missing. If they added Lusha, add `LUSHA_API_KEY` to `cloud_keys` in
`my/config.json`.

**7. Test.** Nothing here reaches a real person. Run `tools/run.py today --setup`. Show the people it found and why each fits.
Write 3 emails and check them with `tools/run.py check --test -`. That addresses them to the user, with TEST in the subject.
Create those drafts in Gmail and do not run `save`. Ask what sounds wrong, save it in `my/voice.md`, and repeat until they are
happy. Then ask them to delete the TEST drafts.

**8. Cloud.** The routine runs in Claude's cloud, so it works with the computer off. Open each page and wait for the user.
1. Run `PY tools/run.py sync`. It saves `my/` to their private repo, without the keys or the CV file.
2. At claude.ai/code, have them connect GitHub and install the Claude GitHub App for the `outreach` repo only.
3. There, have them create an environment named `Outreach` with **Limited** network access and **Allow package managers** on.
   Under **Network secrets** they add each key. Only they type keys:

   | Allowed website | Header name | Prefix | Value |
   |---|---|---|---|
   | `api.firecrawl.dev` | `Authorization` | `Bearer` | Firecrawl key |
   | `api.hunter.io` | `X-API-KEY` | empty | Hunter key |
   | `api.lusha.com` (optional) | `api_key` | empty | Lusha key |
4. Check that Composio is connected at claude.ai/customize/connectors. The cloud run uses it for Gmail.

**9. Routines.** Automatic sending is the standard. If the send test in step 5 passed, set `auto_send` to true, and tell them:
first emails and follow-ups are sent by themselves at the next morning's run, unless they delete the draft. Answers to replies
are only drafts, for them to read, change and send. Leave it false only if they ask for that. Ask what time they want it to run.

**Create both routines yourself. Do not ask the user to set them up.** These are cloud scheduled tasks, not the desktop app's
local ones, which need the computer on.
- Use the `schedule` skill to find the id of the `Outreach` environment.
- Run `PY tools/run.py routines 08:30 ENVIRONMENT_ID` with their time. It uses Sonnet, which uses less of their plan.
- Create each printed item with `RemoteTrigger`, action `create`, the item as `body`. If one with that name exists, update it, so
  there are never two.
- Run `PY tools/run.py sync`, then show the user both, with their next run times and links.
- On each task's page, have them remove every connector except Composio. Extra ones use more of their plan.

Then run the daily one now with `RemoteTrigger`, action `run`. This is a real first run: it writes up to 5 drafts and sends none,
because drafts wait at least 15 hours. Read its log with `get_run_log`. Check that it searched, found addresses, made the drafts
and ended with "Synced.". Fix anything that failed or stopped to ask for permission, and run it again. Do not finish setup until
one cloud run has worked.

**10. Check the cost.** For the first three runs, they read Settings > Usage before and after. If a run uses 5% or more of a
session, lower `emails_per_day` and measure again. The first weeks send fewer emails, so check once more in week 3.

Finish by telling them what happens tomorrow. To see it, they ask Claude "What's waiting?" in this folder, or open
`my/TODAY.md` in their private repo on GitHub, which also works on a phone.

---

## Things you can say
| Say | Claude runs |
|---|---|
| "What's waiting?" | `sync`, then opens `my/TODAY.md` |
| "Make number 2 shorter" | Rewrites the Gmail draft, keeping to RULES.md |
| "Don't contact Sam" | `block` |
| "Stop sending automatically" | Sets `auto_send` to false. Drafts are still written |
| "I'm in Manila from 20 June to 15 August" | `trip` |
| "I'm free on Tuesday evenings now" | Changes `free_hours` |
| "I have a chat with Sam on Friday" | `mark ID chat DATE`, then writes a brief |
| "I had the chat with Sam" | Asks what they learned (`note`), drafts a thank-you, `mark ID chat-done` |
| "I read the book Sam suggested" | `note`, used in the next update |
| "Only Boston for now" | Changes `target_cities` |
| "Use fewer tokens" | Lowers `emails_per_day` |
| "Pause" or "start again" | `pause` or `resume` |

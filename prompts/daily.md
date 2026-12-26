# Daily run

Aim for about 8 tool calls. Do not explore, re-read files or explain between steps. Run commands with the Bash tool. PY means
the Python command saved in the task. GMAIL means `COMPOSIO_MULTI_EXECUTE_TOOL` on the `account` that step 1 prints. Pass that
account every time. **Never send anything before step 3 has printed its SEND list.**

1. `pip install -q -r requirements.txt; PY tools/run.py sync && cat RULES.md my/profile.md my/voice.md && PY tools/run.py start`
   If sync says NOT SAVED, stop and send nothing.
2. In one GMAIL call, run `GMAIL_FETCH_EMAILS` for every item in `searches`, with its `query` and `max_results`, and with
   `include_payload` false. With no searches, skip this and send empty lists in step 3.
3. Record what came back. Allow 10 minutes, because free search tools are slow.
   ```
   PY tools/run.py today - <<'END'
   {"replies": [{"thread_id": "...", "message_id": "...", "from": "...", "at": "2027-01-12T21:04:00-05:00", "type": "P",
     "text": "their words, without quoted text"}], "answered": [12], "sent": [], "complaint": false, "full": false}
   END
   ```
   - `replies`: mail found by a "replies" search. Types: **P** friendly, **Q** question, **R** names someone else, **N** not
     right now, **X** no or stop, **A** out of office (add `"back": "YYYY-MM-DD"`), **B** bounce. For a bounce, use the thread
     of the email that failed. Leave out newsletters and other mail.
   - `answered`: the `id` of each "answered" search that found a message.
   - `sent`: only from a "sent" search. `{"id": from its ids, "ok": true, "thread_id": "...", "at": "..."}` for each match.
   - `complaint`: true if anyone reports spam. `full`: true if a search returned as many messages as its `max_results`.
4. Write everything the packet asks for, using the Shape given for each new person. Then check it:
   ```
   PY tools/run.py check - <<'END'
   {"drafts": [{"id": 7, "kind": "new", "subject": "...", "body": "Hi ...", "hook_url": "source of the detail",
     "facts": ["F1", "F3"], "offer": "the exact offer sentence", "know": "one line the user should know if they reply"}],
    "skip": {"9": "no specific detail"}}
   END
   ```
   Kinds: `new`, `follow-up`, `reply`, `thanks`, `update`. Only `new` needs subject, hook_url, facts and offer. Emails that
   pass are kept, so fix the failures once and send only those again. Then drop what still fails.
5. In one GMAIL call, after the check:
   - `GMAIL_SEND_DRAFT` for each item in the SEND list.
   - `GMAIL_CREATE_EMAIL_DRAFT` for each email that passed: `recipient_email`, `cc`, `thread_id` and `subject` as the check
     printed them, `body` as you wrote it, `include_signature` false. A follow-up or reply has a thread_id and no subject.

   If a SEND item is "not found", run its `if_not_found` search. A match means the user sent it (`ok` true). No match means
   they deleted it (`"ok": false, "error": "not found"`). After any other error, do not try that draft again today.
6. Save, even when some items failed:
   ```
   PY tools/run.py save - <<'END'
   {"sent": [{"id": 3, "ok": true, "thread_id": "..."}],
    "drafts": [{"id": 7, "kind": "new", "draft_id": "...", "thread_id": "..."}]}
   END
   ```
   If the packet had a BRIEF, write that file and run `PY tools/run.py mark ID brief-done` in the same command.
   Then always run `PY tools/run.py sync`. Without it the next run does not know what was sent. If it fails, run it once more.
7. Finish with two lines: how many were sent and drafted, and what the user must do today (`my/TODAY.md`). Pass on any "tell
   the user" line. If you have a push notification tool, send those two lines with it.

If Gmail or the script fails, run `PY tools/run.py sync`, stop, say what failed (as a push notification if you can), and send nothing by another route.

# Weekly review

At most 5 tool calls. Send nothing and draft nothing.

1. Run `PY tools/run.py sync && PY tools/run.py learn && PY tools/run.py doctor && cat my/TODAY.md`.
2. Write `my/WEEK.md`, under 200 words:
   - Emails, replies and chats, by group and city. With fewer than 30 emails in a group, say it is too early to judge.
   - One change to try next week, or "change nothing". Test one thing at a time with `test_copy` in `my/config.json`.
   - Anything `doctor` calls missing.
   - Three questions for the user: Are you travelling soon? Have your free hours changed? What did you do with anyone's
     advice?
3. Run `PY tools/run.py sync`. Finish with the change you suggest, in one line, as a push notification if you can. Change no setting until the user agrees.

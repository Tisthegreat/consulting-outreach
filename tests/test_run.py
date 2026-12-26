"""Run: python -m unittest discover tests   (no network, no accounts, invented people)"""
import contextlib, io, json, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path

T = Path(tempfile.mkdtemp())
os.environ.update(OUTREACH_MY=str(T / "my"), OUTREACH_RUN=str(T / "run"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import run  # noqa: E402

CONF = dict(gmail_account="me@example.com", sign_off="Sam", recruiting_for="summer 2028", school_names=["New York University", "NYU"], home_city="New York",
            timezone="America/New_York", free_hours={d: [["08:00", "22:00"]] for d in "Mon Tue Wed Thu Fri".split()},
            auto_send=True)
BAIN = next(f for f in run.firms() if f["name"] == "Bain")
BODY = ("Hi Ana,\n\nMoving from a marine biology lab to client work is a switch I'd like to understand. "
        "Lab results take months, and a client wants an answer on Friday.\n\n"
        "I study economics at NYU and I'm recruiting for summer 2028. I tutored 14 students in statistics and cut a club's costs by 22%. "
        "I could put together a short summary of public fisheries data if that saves you time. My resume is yours if you want it. That is me so far.\n\n"
        "Did the lab help in your first year?\n\nSam")
OFFER = "I could put together a short summary of public fisheries data if that saves you time."


def at(s):
    os.environ["OUTREACH_NOW"] = s + "-05:00"


def quiet(f, *a):
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        f(*a)
    return b.getvalue()


def row(title, desc="", sub="www", slug="x"):
    return {"url": f"https://{sub}.linkedin.com/in/{slug}", "title": title, "description": desc}


def someone(i=1, **kw):
    return {**dict(id=i, name="Ana Cruz", firm="Bain", domain="bain.com", city="New York", city_sure=True, group=1, role="Consultant",
                   url=f"https://www.linkedin.com/in/a{i}", text="Worked in a marine biology lab", more=[], status="pool"), **kw}


REAL_SCORE, REAL_ADDRESS, REAL_SEARCH = run.voice.ai_score, run.address, run.search


class Case(unittest.TestCase):
    def setUp(self):
        for d in ("my", "run"):
            for f in (T / d).glob("*") if (T / d).exists() else []:
                if f.is_file():
                    f.unlink()
        at("2027-01-11T08:00:00")
        run.store("config.json", CONF)
        (run.MY / "profile.md").write_text("F1: Tutored 14 students in statistics\nF2: Cut club costs by 22%\n", encoding="utf-8")
        run.address = lambda p, c: (f"p{p['id']}@bain.com", "test")
        run.search = lambda q, limit=10: []
        run.voice.ai_score = lambda body: 0  # slow, so one test uses the real one

    def put(self, name, data):
        run.RUN.mkdir(parents=True, exist_ok=True)
        (run.RUN / name).write_text(json.dumps(data), encoding="utf-8")
        return str(run.RUN / name)

    def draft(self, **kw):
        return {"drafts": [{**dict(id=1, kind="new", subject="from the lab to Bain", body=BODY,
                                   hook_url="https://www.linkedin.com/in/a1", know="k", facts=["F1", "F2"], offer=OFFER), **kw}]}


class Finding(Case):
    def fit(self, title, desc="", sub="www", city="New York"):
        return run.person(row(title, desc, sub), BAIN, city, run.cfg())

    def test_keeps_junior_alumni(self):
        p = self.fit("Ana Cruz - Associate Consultant at Bain & Company", "Education: New York University")
        self.assertEqual((p["name"], p["group"]), ("Ana Cruz", 1))

    def test_mention_of_school_is_not_an_alum(self):
        p = self.fit("Ana Cruz - Consultant at Bain & Company", "New York University. May 2020. Scholar of Distinction")
        self.assertEqual((p["group"], p["mentions_school"]), (2, True))

    def test_rejects_wrong_people(self):
        for t, d in [("Ana Cruz - Campus Recruiter at Bain & Company", ""), ("Ana Cruz - Partner at Bain & Company", ""),
                     ("Ana Cruz - Incoming Consultant at Bain & Company", ""), ("Ana Cruz - Blank Street", "Bain & Company 2019"),
                     ("Ana Cruz - Bain & Company", "Senior partner in Boston"), ("Camille A. - Bain & Company", "")]:
            self.assertIsNone(self.fit(t, d), t)

    def test_school_name_is_not_a_city(self):
        self.assertFalse(self.fit("Ana Cruz - Consultant at Bain & Company", "New York University")["city_sure"])

    def test_firm_name_is_not_a_city(self):
        bcg = next(f for f in run.firms() if f["name"] == "BCG")
        r = row("Ana Cruz - Boston Consulting Group (BCG)", "Boston Consulting Group (BCG). Manila", "ph")
        self.assertEqual(run.person(r, bcg, "Manila", run.cfg())["city"], "Manila")

    def test_other_location_is_rejected(self):
        self.assertIsNone(self.fit("Ana Cruz - Consultant at Bain & Company", "Location: Atlanta \u00b7 335 connections"))

    def test_other_countries(self):
        self.assertIsNone(self.fit("Ana Cruz - Bain & Company", "", "hk"))
        self.assertEqual(self.fit("Ana Cruz - Bain & Company", "Singapore", "sg", "Singapore")["group"], 3)

    def test_pattern(self):
        self.assertEqual(run.pattern_address("Ana Peña", "{f}{last}"), "apena")
        self.assertEqual(run.pattern_address("Søren Groß", "{first}.{last}"), "soren.gross")
        self.assertEqual(run.pattern_address("Анна Cruz", "{first}"), "")
        self.assertEqual(run.pattern_address("Ana de la Cruz", "{first}.{last}"), "")


    def test_directories_and_emails_left_out(self):
        same = {"url": "https://www.linkedin.com/in/a1", "title": "Ana Cruz - Bain", "description": "x@y.com moved from a lab " * 3}
        run.search = lambda q, limit=10: [same] + [{"url": u, "title": "Ana Cruz at Bain & Company", "description": "d"}
                                                   for u in ("https://rocketreach.co/ana", "https://news.example/ana")]
        p, _ = run.enrich(someone())
        self.assertEqual([m["url"] for m in p["more"]], ["https://news.example/ana"])
        self.assertIn("moved from a lab", p["text"])
        self.assertNotIn("@", p["text"])


class Checking(Case):
    def out(self, **kw):
        run.store("people.json", [someone(notes=kw.pop("notes", []))])
        return quiet(run.check, self.put("d.json", self.draft(**kw)))

    def test_good_email_passes(self):
        run.voice.ai_score = REAL_SCORE
        self.assertIn("PASS 1", self.out())

    def test_bad_emails_fail(self):
        for body, why in [(BODY.replace("That is me so far.", "Could we do a quick call?"), "asks for a call"),
                          (BODY.replace("That is me so far.", "Could you refer me?"), "referral"),
                          (BODY.replace("That is me so far.", "I read your thesis."), "has not told us"),
                          (BODY.replace("Hi Ana", "Hi Bob"), "start with"),
                          (BODY.replace("a marine biology lab", "another field"), "work for someone else"),
                          (BODY.replace("14 students", "40 students"), "numbers with no source: 40"),
                          (BODY.replace(" and cut a club's costs by 22%", ""), "two or three CV facts"),
                          (BODY.replace("summer 2028", "a summer"), "say when"),
                          (BODY.replace("My resume is yours if you want it.", "My resume is attached."), "nothing attached"),
                          (BODY.replace("Did the lab help in your first year?", "What did the lab teach you?"), "one word"),
                          (BODY.replace(OFFER, ""), "could do for them"), (BODY + "\nSent by AI", "sign-off")]:
            self.assertIn(why, self.out(body=body))

    def test_claim_allowed_after_note(self):
        self.assertIn("PASS 1", self.out(body=BODY.replace("That is me so far.", "I read your thesis."), notes=["read thesis"]))

    def test_no_cv_means_no_email(self):
        (run.MY / "profile.md").write_text("", encoding="utf-8")
        self.assertIn("two or three CV facts", self.out())

    def test_source_must_be_real(self):
        self.assertIn("hook_url", self.out(hook_url="https://made.up"))

    def test_blocked_person(self):
        run.block("p1@bain.com")
        self.assertIn("do-not-contact", self.out())
        run.block("Ana Cruz")
        self.assertIn("do-not-contact", self.out())

    def test_block_command_is_careful(self):
        run.store("people.json", [someone(), someone(2, name="Ana Lim"), someone(3, name="Samantha Ng")])
        for who in ([], ["Ana"], ["Sam"]):
            with self.assertRaises(SystemExit):
                run.main(["block", *who])
        self.assertEqual({p["status"] for p in run.load("people.json", [])}, {"pool"})

    def test_follow_up_cannot_invent(self):
        run.store("people.json", [someone(status="sent", body=BODY, sent_at="2027-01-02T08:00:00-05:00")])
        self.assertIn("no source: 400", quiet(run.check, self.put("d.json", {"drafts": [
            {**Flow.FU, "body": "Hi Ana,\n\nI tutored 400 students since. Was the lab useful?\n\nSam"}]})))

    def test_no_lookups_left_keeps_the_person(self):
        run.address = lambda p, c: ("", "later")
        self.assertIn("another day", self.out())
        self.assertEqual(run.load("people.json", [])[0]["status"], "pool")

    def test_wrong_address_is_not_guessed(self):
        (run.MY / "keys.env").write_text("HUNTER_API_KEY=x\n", encoding="utf-8-sig")
        run.store("firms.json", {"bain.com": "{first}.{last}"})
        run.http = lambda url, **k: {"data": {"email": "ana.cruz@bain.com", "score": 90, "verification": {"status": "invalid"}}}
        self.assertEqual(REAL_ADDRESS(someone(), run.cfg())[0], "")

    def test_setup_drafts_go_to_the_user(self):
        run.store("people.json", [someone()])
        self.assertIn('"to": "me@example.com"', quiet(run.check, self.put("d.json", self.draft()), True))
        quiet(run.save, self.put("s.json", {"drafts": [dict(id=1, kind="new", draft_id="d")]}))
        self.assertEqual(run.load("people.json", [])[0]["status"], "pool")

    def test_passes_are_kept_between_checks(self):
        run.store("people.json", [someone(), someone(2, name="Bob Reyes")])
        quiet(run.check, self.put("d.json", self.draft()))
        quiet(run.check, self.put("d.json", {"drafts": [dict(id=2, kind="new", body="Hi", subject="x")]}))
        self.assertEqual([o["id"] for o in run.load_run()], [1])


    def test_shape_rules(self):
        for body, why in [(BODY.replace("That is me so far.", "That is really everything about me so far today."), "under 6 words"),
                          (BODY.replace("Lab results take months", "Labs need patience, money and luck"), "list of three")]:
            self.assertIn(why, self.out(body=body))

    def test_batch_must_not_share_openers(self):
        run.store("people.json", [someone(), someone(2, name="Bob Reyes")])
        d = self.draft()["drafts"][0]
        out = quiet(run.check, self.put("d.json", {"drafts": [d, {**d, "id": 2, "body": BODY.replace("Hi Ana", "Hi Bob"),
                                                                  "hook_url": "https://www.linkedin.com/in/a2"}]}))
        self.assertIn("PASS 1", out)
        self.assertIn("opens like Ana Cruz's", out)


class Setup(Case):
    def test_answers_write_every_file(self):
        run.doctor = lambda: None
        quiet(run.setup, self.put("a.json", {"config": {"sign_off": "Kim", "notice_days": 5}, "facts": ["Ran 3 events", "Led 12 people", "Saved $400"],
                                             "offers": ["A survey"], "voice": "Short.", "do_not_contact": ["Pat Lee"]}))
        self.assertEqual((run.cfg()["sign_off"], run.cfg()["notice_days"], run.cfg()["home_city"]), ("Kim", 5, "New York"))
        self.assertEqual(run.cv_facts()[0], {"F1": "Ran 3 events", "F2": "Led 12 people", "F3": "Saved $400"})
        self.assertIn("pat lee", run.block_list())
        quiet(run.setup, self.put("a.json", {"offers": ["Another"]}))
        self.assertEqual(run.cv_facts()[0], {"F1": "Ran 3 events", "F2": "Led 12 people", "F3": "Saved $400"}, "a partial change must keep the rest")

    def test_mistakes_save_nothing(self):
        for bad in ({"facts": ["Hard worker"]}, {"config": {"signoff": "K"}}, {"config": {"free_hours": "Mon"}},
                    {"config": {"free_hours": {"Mon": [["9:00", "11:00"]]}}}, {"config": {"target_cities": ["NYC"]}},
                    {"config": {"school_names": []}}, {"offers": ["..."]}, {"config": {"target_firms": ["Mckinsey Co"]}}):
            with self.assertRaises(SystemExit):
                run.setup(self.put("a.json", bad))
        self.assertEqual(run.cfg()["sign_off"], "Sam")

    def test_routines(self):
        with self.assertRaises(SystemExit):
            run.routines("07:15")
        run.set_cfg(repo="sam/outreach")
        daily, weekly = json.loads(quiet(run.routines, "07:15", "env_1"))
        self.assertEqual(daily["cron_expression"], "CRON_TZ=America/New_York 15 7 * * 1-5")
        c = daily["job_config"]["ccr"]
        self.assertEqual((c["environment_id"], c["session_context"]["sources"][0]["git_repository"]["url"]),
                         ("env_1", "https://github.com/sam/outreach"))
        text = [x["job_config"]["ccr"]["events"][0]["data"]["message"]["content"] for x in (daily, weekly)]
        self.assertIn("SEND list", text[0])
        self.assertNotIn("SEND list", text[1], "the weekly run may not send")

class Flow(Case):
    """Every step runs in the order prompts/daily.md gives."""

    def day(self, when, replies=(), drafts=None, gone=(), **more):
        at(when)
        self.searches = json.loads(quiet(run.start))["searches"]
        self.packet = quiet(run.today, self.put("r.json", {"replies": list(replies), **more}))
        send = json.loads(self.packet.split("SEND: ")[1].split("\n")[0])
        made = []
        if drafts:
            quiet(run.check, self.put("d.json", {"drafts": drafts}))
            made = [dict(id=o["id"], kind=o["kind"], draft_id=f"{o['kind']}{when}", thread_id=f"t{o['id']}") for o in run.load_run()]
        sent = [dict(id=x["id"], ok=False, error="not found") if x["id"] in gone else dict(id=x["id"], ok=True) for x in send]
        quiet(run.save, self.put("s.json", {"sent": sent, "drafts": made}))
        self.p = run.load("people.json", [])[0]
        return [x["id"] for x in send]

    FU = dict(id=1, kind="follow-up", body="Hi Ana,\n\nStill curious about the lab. Was it useful at Bain?\n\nSam", know="k")

    def to_follow_up(self):
        run.store("people.json", [someone()])
        self.assertEqual(self.day("2027-01-11T08:00:00", drafts=self.draft()["drafts"]), [])
        self.assertEqual(self.day("2027-01-11T20:00:00"), [], "sent before the review time")
        self.assertEqual(self.day("2027-01-12T08:00:00"), [1])
        self.assertEqual(self.day("2027-01-12T09:00:00"), [], "sent twice")
        self.day("2027-01-15T08:00:00")
        self.assertNotIn("FOLLOW-UP", self.packet)
        self.day("2027-01-18T08:00:00", drafts=[self.FU])
        self.assertIn("(number 1)", self.packet)

    def test_two_follow_ups_then_stop(self):
        self.to_follow_up()
        self.assertEqual(self.day("2027-01-19T08:00:00"), [1])
        self.day("2027-01-27T09:00:00", drafts=[self.FU])
        self.assertIn("(number 2)", self.packet)
        self.assertEqual(self.day("2027-01-28T09:00:00"), [1])
        self.day("2027-03-01T08:00:00")
        self.assertNotIn("FOLLOW-UP", self.packet)

    def test_overnight_reply_stops_the_follow_up(self):
        for t, status in (("X", "closed"), ("P", "replied"), ("N", "replied"), ("B", "bounced")):
            self.setUp()
            self.to_follow_up()
            self.assertEqual(self.day("2027-01-19T08:00:00", [dict(thread_id="t1", message_id="m", type=t, text="x")]), [], t)
            self.assertEqual(self.p["status"], status)

    def test_reply_is_drafted_but_never_sent(self):
        self.to_follow_up()
        out = [dict(thread_id="t1", message_id="m", type="N", text="Not right now", **{"from": "Ana Cruz <ana@home.com>"})]
        self.day("2027-01-19T08:00:00", out, [dict(id=1, kind="reply", body=BODY, know="k")])
        self.assertIn("REPLY 1", self.packet)
        self.assertIn("20 minutes", self.packet, "the reply rules come with the packet")
        self.assertTrue(self.p["reply_drafted"])
        for d in ("20", "21", "25"):
            self.assertEqual(self.day(f"2027-01-{d}T08:00:00"), [])
        self.assertIn("to:(ana@home.com OR p1@bain.com)", self.searches[-1]["query"])
        self.day("2027-01-26T08:00:00", answered=[1])
        self.assertTrue(self.p["answered"])
        self.day("2027-01-27T08:00:00", [dict(thread_id="t1", message_id="m2", type="P", text="Tuesday?")], answered=[1])
        self.assertFalse(self.p["answered"], "a newer reply still needs an answer")

    def test_deleted_drafts(self):
        run.store("people.json", [someone()])
        self.day("2027-01-11T08:00:00", drafts=self.draft()["drafts"])
        self.day("2027-01-12T08:00:00", gone=[1])
        self.assertEqual(self.p["status"], "closed")
        self.setUp()
        self.to_follow_up()
        self.day("2027-01-19T08:00:00", gone=[1])
        self.day("2027-02-10T08:00:00")
        self.assertNotIn("FOLLOW-UP", self.packet, "deleting a follow-up ends them")
        self.assertIn("replies", [x["for"] for x in self.searches], "but an answer is still looked for")

    def test_crash_after_sending(self):
        run.store("people.json", [someone()])
        self.day("2027-01-11T08:00:00", drafts=self.draft()["drafts"])
        at("2027-01-12T08:00:00")
        quiet(run.start)
        quiet(run.today, self.put("r.json", {}))  # Gmail sent it, then the run died before save
        self.assertEqual(self.day("2027-01-13T08:00:00", [dict(thread_id="t1", message_id="m", type="X", text="stop")]), [])
        self.assertEqual(self.p["status"], "closed")
        self.assertIn("ana cruz", run.block_list())

    def test_stop_from_an_unknown_thread(self):
        self.to_follow_up()
        self.day("2027-01-19T08:00:00", [dict(thread_id="new", message_id="m", type="X", text="stop", **{"from": "A <p1@bain.com>"})])
        self.assertEqual(self.p["status"], "closed")
        self.day("2027-01-20T08:00:00", [dict(thread_id="z", message_id="q", type="P", text="hi", **{"from": "who@x.com"})])
        self.assertIn("NOT MATCHED", self.packet)

    def test_blocked_people_are_never_sent_to(self):
        self.to_follow_up()
        run.block("Ana Cruz")
        self.assertEqual(self.day("2027-01-19T08:00:00"), [])
        self.assertIn("delete these Gmail drafts", self.packet)

    def test_block_during_a_search_survives(self):
        run.store("people.json", [someone(), someone(2, name="Bob Reyes")])

        def slow(q, limit=10):
            if not blocked:
                blocked.append(1)
                quiet(run.main, ["block", "Bob", "Reyes"])
            return []
        blocked, run.search = [], slow
        self.day("2027-01-11T08:00:00")
        self.assertEqual(run.load("people.json", [])[1]["status"], "closed")

    def test_chat_stays_a_chat(self):
        run.store("people.json", [someone(status="chat", chat_on="2027-01-13", sent_at="2027-01-05T08:00:00-05:00", thread_id="t1", email="p1@bain.com")])
        self.day("2027-01-12T08:00:00", [dict(thread_id="t1", message_id="m", type="P", text="See you then")])
        self.assertEqual((self.p["status"], self.p["answered"]), ("chat", False))
        self.assertIn("BRIEF 1", self.packet)

    def test_drafts_sent_by_hand(self):
        run.set_cfg(auto_send=False)
        run.store("people.json", [someone(status="drafted", email="a@bain.com", draft_id="d", draft_time="2027-01-10T08:00:00-05:00")])
        self.assertEqual(self.day("2027-01-12T08:00:00", sent=[dict(id=1, ok=True, at="2027-01-05T08:00:00-05:00")]), [])
        self.assertEqual(self.searches[-1]["ids"], {"a@bain.com": 1})
        self.assertEqual(self.p["status"], "drafted", "an older email is not this draft")
        self.day("2027-01-12T09:00:00", sent=[dict(id=1, ok=True, at="2027-01-11T08:00:00-05:00")])
        self.assertEqual(self.p["status"], "sent")

    def test_waiting_replies_hold_first_emails(self):
        old = dict(status="replied", answered=False, email="z@bain.com", sent_at="2027-01-04T08:00:00-05:00", replied_at="2027-01-08T08:00:00-05:00")
        run.store("people.json", [someone(status="drafted", email="a@bain.com", draft_id="d", draft_time="2027-01-10T08:00:00-05:00")]
                  + [someone(i, name=f"Bo Re{i}", reply_drafted="x", **old) for i in (2, 3, 4)])
        self.assertEqual(self.day("2027-01-12T08:00:00"), [])
        self.assertIn("STOPPED", self.packet)

    def test_bounces_stop_sending(self):
        x = dict(sent_at="2027-01-10T08:00:00-05:00", email="z@bain.com")
        draft = someone(99, status="drafted", email="q@bain.com", draft_id="d", draft_time="2027-01-09T08:00:00-05:00")
        run.store("people.json", [draft, someone(1, status="bounced", **x), someone(2, status="bounced", **x)])
        self.assertEqual(self.day("2027-01-12T08:00:00"), [])
        self.assertIn("STOPPED", self.packet)
        quiet(run.main, ["resume"])
        self.assertEqual(self.day("2027-01-12T09:00:00"), [99])
        many = [someone(i, status="closed", **x) for i in range(2, 31)]
        self.assertEqual(run.stops({**run.cfg(), "bounces_reviewed": 0}, [someone(1, status="bounced", **x)] + many), [], "one bounce in 30")

    def test_same_day_runs_share_the_limits(self):
        x = dict(status="sent", sent_at="2027-01-04T08:00:00-05:00")
        run.store("people.json", [someone(i, follow_drafted="2027-01-11T07:00:00-05:00" if i < 4 else None, **x) for i in range(1, 20)])
        self.assertEqual(len(run.follow_ups(run.cfg(), run.load("people.json", []))), 0)

    def test_build_up(self):
        for day, n in [("2027-01-11", 5), ("2027-01-18", 10), ("2027-01-25", 20)]:
            at(day + "T08:00:00")
            self.assertEqual(run.daily_limit(run.cfg(), [someone(drafted_at="2027-01-11T08:00:00-05:00")]), n)

    def test_office_limit(self):
        run.find = lambda: dict(waiting=9, errors=[])
        run.store("people.json", [someone(i, name=f"Ana Cruz{'abcdefghi'[i]}") for i in range(1, 9)])
        self.assertEqual(quiet(run.today).count("## NEW"), 2)


class Meeting(Case):
    def test_same_city_offers_in_person(self):
        self.assertIn("In person is possible", run.times(someone(), run.cfg()))

    def test_singapore_is_evening_for_new_york(self):
        out = run.times(someone(city="Singapore"), run.cfg())
        self.assertIn("Singapore time", out)
        self.assertIn("Offer a video or phone call", out)
        hours = [int(h) for h in re.findall(r"(\d\d):\d\d Singapore time", out)]
        self.assertTrue(hours and all(9 <= h < 18 for h in hours), out)

    def test_trip_changes_city(self):
        quiet(run.main, ["trip", "Manila", "2027-01-12", "2027-02-20"])
        self.assertIn("In person is possible: the user is in Manila", run.times(someone(city="Manila"), run.cfg()))


class Cloud(Case):
    """The laptop and the cloud run share one private repo."""

    def setUp(self):
        super().setUp()
        self.old, self.http = (run.ROOT, run.MY), run.http
        base = Path(tempfile.mkdtemp())
        self.sh(base, "init", "-q", "--bare", "-b", "main", "origin.git")
        self.sh(base, "clone", "-q", "origin.git", "laptop")
        for f in ("config.example.json", "firms.json", ".gitignore"):
            (base / "laptop" / f).write_bytes((self.old[0] / f).read_bytes())
        self.sh(base / "laptop", "add", "-A")
        self.sh(base / "laptop", "-c", "user.name=t", "-c", "user.email=t@x", "commit", "-qm", "code")
        self.sh(base / "laptop", "push", "-q", "origin", "HEAD:main")
        self.base = base
        self.use("laptop")
        quiet(run.init)
        run.set_cfg(**CONF)

    def tearDown(self):
        run.ROOT, run.MY = self.old
        run.http, run.CLOUD = self.http, False

    def sh(self, where, *a):
        return subprocess.run(["git", *a], cwd=where, check=True, capture_output=True, text=True).stdout

    def use(self, name):
        if not (self.base / name).exists():
            self.sh(self.base, "clone", "-q", "origin.git", name)
        run.ROOT, run.MY = self.base / name, self.base / name / "my"

    def test_both_sides_share_the_tracker(self):
        run.store("people.json", [someone()])
        quiet(run.sync)
        self.use("cloud")
        self.assertEqual(run.cfg()["gmail_account"], "me@example.com")
        run.store("people.json", [someone(status="sent")])
        quiet(run.sync)
        self.use("laptop")
        quiet(run.block, "Bob Reyes")
        quiet(run.sync)
        self.assertEqual(run.load("people.json", [])[0]["status"], "sent")
        self.use("cloud")
        quiet(run.sync)
        self.assertIn("bob reyes", run.block_list())

    def test_keys_and_cv_are_never_saved(self):
        (run.MY / "keys.env").write_text("HUNTER_API_KEY=secret123")
        (run.MY / "cv.pdf").write_text("cv")
        quiet(run.sync)
        names = self.sh(self.base / "origin.git", "ls-tree", "-r", "--name-only", "main")
        self.assertIn("my/config.json", names)
        self.assertNotIn("keys.env", names)
        self.assertNotIn("cv.pdf", names)
        self.assertNotIn("secret123", self.sh(self.base / "origin.git", "log", "-p", "main"))

    def test_public_repo_is_refused(self):
        self.sh(run.ROOT, "remote", "set-url", "origin", "https://github.com/sam/outreach.git")
        for answer in ({"private": False}, {"error": "HTTP 403"}):
            run.http = lambda url, **k: answer
            with self.assertRaises(SystemExit):
                run.sync()
        self.assertNotIn("my/", self.sh(run.ROOT, "ls-files"))
        run.http = lambda url, **k: {"error": "HTTP 404"}
        self.assertEqual(run.private_repo(), "sam/outreach")

    def test_same_person_changed_twice_stops_the_run(self):
        run.store("people.json", [someone()])
        quiet(run.sync)
        self.use("cloud")
        run.store("people.json", [someone(status="sent")])
        self.use("laptop")
        run.store("people.json", [someone(status="closed")])
        quiet(run.sync)
        self.use("cloud")
        with self.assertRaises(SystemExit):
            run.sync()
        self.assertEqual(run.load("people.json", [])[0]["status"], "sent", "nothing is lost")

    def test_cloud_adds_no_key_itself(self):
        run.CLOUD = True
        seen = []

        class Answer(io.BytesIO):
            pass
        real = run.urllib.request.urlopen
        run.urllib.request.urlopen = lambda req, timeout: seen.append(dict(req.header_items())) or Answer(b'{"data": {"web": []}}')
        try:
            REAL_SEARCH("x")
        finally:
            run.urllib.request.urlopen = real
        self.assertNotIn("Authorization", seen[0])


if __name__ == "__main__":
    unittest.main()

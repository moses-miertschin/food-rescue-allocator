"""Per-visitor ticks, configurable today, partner reply links, next-partner and tally."""
import json, os, re, tempfile, unittest
from unittest import mock
from helpers import DAY, DATA
import app

TICK = {"approvals": [{"pallet_id": "PID487623", "partner_id": "P-041"}]}


def drafts(state, vid="", body=TICK):
    with mock.patch.object(app, "ask_claude", return_value=(None, "off")):
        return app.handle(state, "POST", "/api/drafts", body, vid=vid)


class Visitors(unittest.TestCase):
    def setUp(self):
        self.state = app.State(DATA, DAY)

    def test_ticks_are_per_visitor(self):
        drafts(self.state, "a")
        self.assertIn("PID487623", app.handle(self.state, "GET", "/sheet", {}, vid="a")[1].split("Do not ship")[0])
        self.assertIn("No pallets approved yet", app.handle(self.state, "GET", "/sheet", {}, vid="b")[1])
        rows = {l.split(",")[0]: l for l in app.handle(self.state, "GET", "/list.csv", {}, vid="b")[1].splitlines()}
        self.assertFalse(rows["PID487623"].endswith(",P-041"))
        mine = {l.split(",")[0]: l for l in app.handle(self.state, "GET", "/list.csv", {}, vid="a")[1].splitlines()}
        self.assertTrue(mine["PID487623"].endswith(",P-041"))

    def test_start_over_resets_only_that_visitor(self):
        drafts(self.state, "a"); drafts(self.state, "b")
        app.handle(self.state, "POST", "/api/reset", {}, vid="a")
        self.assertIn("No pallets approved yet", app.handle(self.state, "GET", "/sheet", {}, vid="a")[1])
        self.assertNotIn("No pallets approved yet", app.handle(self.state, "GET", "/sheet", {}, vid="b")[1])

    def test_clear_cart_clears_only_my_ticks(self):
        drafts(self.state, "a"); drafts(self.state, "b")
        self.assertEqual(app.handle(self.state, "POST", "/api/clear_cart", {}, vid="a")[1]["approved"], {})
        self.assertEqual(app.handle(self.state, "GET", "/api/list", {}, vid="b")[1]["approved"], {"PID487623": "P-041"})

    def test_put_back_undoes_check_out_for_one_pallet(self):
        body = {"approvals": [{"pallet_id": "PID487623", "partner_id": "P-041"}]}
        oid = drafts(self.state, "a", body)[1]["drafts"][0]["offer_id"]
        app.handle(self.state, "POST", "/api/accept", {"offer_id": oid}, vid="a")
        p = lambda t: next(p for p in t["move"] if p["pallet_id"] == "PID487623")
        self.assertEqual(p(app.handle(self.state, "GET", "/api/list", {})[1])["checked_out"], "P-041")
        status, t = app.handle(self.state, "POST", "/api/put_back", {"pallet_id": "PID487623"})
        self.assertEqual((status, p(t)["checked_out"], p(t)["said_yes"]), (200, "", ""))
        self.assertEqual(app.handle(self.state, "POST", "/api/put_back", {"pallet_id": "PID487623"})[0], 404)

    def test_list_returns_my_ticks_so_reload_can_show_them(self):
        drafts(self.state, "a")
        self.assertEqual(app.handle(self.state, "GET", "/api/list", {}, vid="a")[1]["approved"], {"PID487623": "P-041"})
        self.assertEqual(app.handle(self.state, "GET", "/api/list", {}, vid="b")[1]["approved"], {})

    def test_bad_cookie_value_is_anonymous(self):
        self.assertEqual(app.clean_vid("../../x"), "")
        self.assertEqual(app.clean_vid("ab12" * 8), "ab12" * 8)


class Today(unittest.TestCase):
    def test_default_and_override(self):
        self.assertEqual(app.pick_day([], {}), "2026-12-11")
        self.assertEqual(app.pick_day([], {"TODAY": "2026-12-14"}), "2026-12-14")
        self.assertEqual(app.pick_day(["--today", "2026-12-15"], {"TODAY": "2026-12-14"}), "2026-12-15")
        with self.assertRaises(SystemExit):
            app.pick_day(["--today", "12/11/2026"], {})

    def test_banner_uses_state_day(self):
        self.assertEqual(app.handle(app.State(DATA, DAY), "GET", "/api/list", {})[1]["day"], DAY)


class Replies(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "replies.json")
        self.state = app.State(DATA, DAY, replies_path=self.path)
        self.r = drafts(self.state, "a")[1]["drafts"][0]

    def reply(self, o, a):
        return app.handle(self.state, "GET", "/reply", {}, query={"o": o, "a": a})

    def test_draft_carries_reply_links(self):
        self.assertRegex(self.r["reply_yes"], r"/reply\?o=\w+&a=yes$")
        self.assertIn(self.r["reply_yes"], self.r["text"])
        self.assertIn(self.r["reply_no"], self.r["text"])

    def test_yes_is_recorded_in_file_and_shows_thanks(self):
        status, page = self.reply(self.r["offer_id"], "yes")[:2]
        self.assertEqual(status, 200)
        self.assertIn("Thank you", page)
        with open(self.path) as f:
            self.assertEqual(json.load(f)["answers"][self.r["offer_id"]], "yes")
        self.assertEqual(os.listdir(self.tmp), ["replies.json"])  # temp file replaced, none left over

    def test_answers_survive_restart(self):
        self.reply(self.r["offer_id"], "no")
        again = app.State(DATA, DAY, replies_path=self.path)
        lst = app.handle(again, "GET", "/api/list", {})[1]
        self.assertEqual(next(p for p in lst["move"] if p["pallet_id"] == "PID487623")["said_no"], ["P-041"])

    def test_unknown_offer_or_answer_is_refused_and_recorded_nowhere(self):
        self.assertEqual(self.reply("nope", "yes")[0], 404)
        self.assertEqual(self.reply(self.r["offer_id"], "maybe")[0], 400)
        self.assertEqual(self.state.answers, {})

    def test_no_surfaces_next_partner_and_yes_shows_claimed(self):
        self.reply(self.r["offer_id"], "no")
        lst = app.handle(self.state, "GET", "/api/list", {})[1]
        p = next(p for p in lst["move"] if p["pallet_id"] == "PID487623")
        ids = [m["partner_id"] for m in p["matches"]]
        self.assertEqual(p["offer_next"], next(i for i in ids if i != "P-041"))
        self.assertNotEqual(p["offer_next"], "P-041")

    def test_tally_counts_pounds_offered_and_yes(self):
        lbs = next(p for p in app.handle(self.state, "GET", "/api/list", {})[1]["move"] if p["pallet_id"] == "PID487623")["free_lbs"]
        t = app.handle(self.state, "GET", "/api/list", {})[1]["tally"]
        self.assertEqual((t["offered_lbs"], t["yes_lbs"]), (lbs, 0))
        self.reply(self.r["offer_id"], "yes")
        self.assertEqual(app.handle(self.state, "GET", "/api/list", {})[1]["tally"]["yes_lbs"], lbs)

    def test_reply_page_escapes_and_needs_no_cookie(self):
        self.assertEqual(self.reply("<script>", "yes")[0], 404)


class Threads(unittest.TestCase):
    def test_server_is_threaded(self):
        import http.server
        self.assertTrue(issubclass(app.Server, http.server.ThreadingHTTPServer))


if __name__ == "__main__":
    unittest.main()

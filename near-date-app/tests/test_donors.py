"""Same Day Saver additions: labels, opt-out from the claim page, staff-added food, donor posts with photos."""
import base64, os, sys, tempfile, unittest
from unittest import mock
from helpers import DAY, DATA, partner, dist, data
import app
import nearfood
from test_saver import LOT, FORM

JPG = "data:image/jpeg;base64," + base64.b64encode(b"\xff\xd8\xff\xe0" + b"0" * 50).decode()
FOOD = {"items": "Turkey sandwiches", "count": "40 sandwiches", "lbs": "30", "where": "1 Sample Cafe, Conroe",
        "zip": "77301", "ready_at": "13:00", "use_by": DAY}
DONOR = dict(FOOD, name="Dana Donor", phone="(936) 555-0101", email="dana@example.org")


class Labels(unittest.TestCase):
    def test_most_labels_first_then_by_id_and_opt_out_left_out(self):
        d = data([], [partner("P-003"), partner("P-001", same_day="call first"), partner("P-002", same_day="call first")],
                 [dist("P-001"), dist("P-002"), dist("P-003")])
        m = nearfood.saver_partners(LOT, d, DAY)
        self.assertEqual([(x["partner_id"], len(x["labels"])) for x in m], [("P-003", 2), ("P-001", 1), ("P-002", 1)])
        self.assertEqual([x["partner_id"] for x in nearfood.saver_partners(LOT, d, DAY, {"P-003"})], ["P-001", "P-002"])


class Flow(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "replies.json")
        self.s = app.State(DATA, DAY, replies_path=self.path)

    def saver(self):
        return app.handle(self.s, "GET", "/api/saver", {})[1]

    def test_opt_out_then_staff_match_removes_the_partner(self):
        lot = self.saver()["lots"][0]
        pid = lot["partners"][0]["partner_id"]
        self.assertEqual(app.handle(self.s, "POST", "/api/optout", {"agency": "X"})[0], 400)
        self.assertEqual(app.handle(self.s, "POST", "/api/optout", dict(FORM, address=""))[0], 200)
        self.assertEqual(app.handle(self.s, "POST", "/api/optout_match", {"i": 0, "partner_id": pid})[0], 200)
        t = self.saver()
        self.assertNotIn(pid, [m["partner_id"] for m in t["lots"][0]["partners"]])
        self.assertIn("same-day-optout", next(a for a in t["all_partners"] if a["partner_id"] == pid)["labels"])
        self.assertEqual(app.State(DATA, DAY, replies_path=self.path).opted_out(), {pid})  # saved

    def test_staff_add_food_checks_fields(self):
        self.assertEqual(app.handle(self.s, "POST", "/api/add_lot", dict(FOOD, use_by="2026-12-10"))[0], 400)
        self.assertEqual(app.handle(self.s, "POST", "/api/add_lot", dict(FOOD, ready_at="1pm"))[0], 400)
        status, t = app.handle(self.s, "POST", "/api/add_lot", FOOD)
        self.assertEqual(status, 200)
        new = t["lots"][-1]
        self.assertEqual((new["lot_id"], new["items"]), ("NEW-1", "Turkey sandwiches"))
        self.assertIn("1 Sample Cafe, Conroe", new["text"])
        self.assertTrue(new["partners"])

    def test_donate_page_starts_best_by_at_today(self):
        page = app.handle(self.s, "GET", "/donate", {})[1]
        self.assertIn(f"f.use_by.value='{self.s.day}'", page)
        self.assertIn("Ready for pickup by", page)

    def test_donor_post_counts_as_pending_until_moved(self):
        self.assertEqual(app.handle(self.s, "POST", "/api/donate", dict(DONOR, photos=["data:image/png;base64,AAAA"]))[0], 400)
        self.assertEqual(app.handle(self.s, "POST", "/api/donate", dict(DONOR, email="nope"))[0], 400)
        self.assertEqual(app.handle(self.s, "POST", "/api/donate", dict(DONOR, photos=[JPG]))[0], 200)
        self.assertEqual(app.handle(self.s, "GET", "/api/pending", {})[1], {"pending": 1})
        d = self.saver()["donations"][0]
        status, body, ctype = app.handle(self.s, "GET", "/photo", {}, query={"id": d["id"], "n": "0"})
        self.assertEqual((status, ctype, body[:3]), (200, "image/jpeg", b"\xff\xd8\xff"))
        self.assertEqual(app.handle(self.s, "GET", "/photo", {}, query={"id": "../x", "n": "0"})[0], 404)
        t = app.handle(self.s, "POST", "/api/move", {"id": d["id"]})[1]
        self.assertEqual(t["pending"], 0)
        self.assertEqual(t["lots"][-1]["items"], "Turkey sandwiches")
        app.handle(self.s, "POST", "/api/move", {"id": d["id"]})  # a second press adds nothing
        self.assertEqual(len(self.saver()["lots"]), len(t["lots"]))

    def test_restart_demo_clears_todays_additions(self):
        app.handle(self.s, "POST", "/api/add_lot", FOOD)
        app.handle(self.s, "POST", "/api/donate", DONOR)
        app.handle(self.s, "POST", "/api/reset", {})
        t = self.saver()
        self.assertEqual((t["donations"], t["pending"], [l for l in t["lots"] if l["lot_id"].startswith("NEW")]), ([], 0, []))


class Kpi(unittest.TestCase):
    def test_claim_raises_saved_and_lowers_dumpster(self):
        s = app.State(DATA, DAY, replies_path=os.path.join(tempfile.mkdtemp(), "r.json"))
        k0 = app.handle(s, "GET", "/api/list", {})[1]["kpi"]
        self.assertEqual((k0["saved_lbs"], k0["dumpster_pct"]), (0, 100))
        lot = app.handle(s, "GET", "/api/saver", {})[1]["lots"][0]
        app.handle(s, "POST", "/api/claim", dict(FORM, c=lot["code"]))
        k1 = app.handle(s, "GET", "/api/list", {})[1]["kpi"]
        self.assertEqual(k1["saved_lbs"], int(lot["lbs"]))
        self.assertEqual(k1["dumpster_pct"], round(100 * (k1["at_risk_lbs"] - k1["saved_lbs"]) / k1["at_risk_lbs"], 1))
        self.assertLess(k1["dumpster_pct"], 100)


class Flyer(unittest.TestCase):
    def test_donate_url_and_flyer_links(self):
        s = app.State(DATA, DAY, replies_path=os.path.join(tempfile.mkdtemp(), "r.json"))
        s.base_url = "https://example.test"
        self.assertEqual(app.handle(s, "GET", "/api/saver", {})[1]["donate_url"], "https://example.test/donate")
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
        import make_donor_flyer as f
        sms, mail = f.links("https://example.test/donate")
        self.assertTrue(sms.startswith("sms:?&body=") and mail.startswith("mailto:?subject="))
        self.assertIn("https%3A//example.test/donate", sms)
        out = f.make("https://example.test/donate", os.path.join(tempfile.mkdtemp(), "f.pdf"))
        self.assertTrue(open(out, "rb").read(5) == b"%PDF-")


class Cold(unittest.TestCase):
    def test_no_fridge_food_also_goes_to_partners_without_a_cooler(self):
        d = data([], [partner("P-001", cooler="no"), partner("P-002")], [dist("P-001"), dist("P-002")])
        self.assertEqual([m["partner_id"] for m in nearfood.saver_partners(LOT, d, DAY)], ["P-002"])
        dry = dict(LOT, cold="no")
        self.assertEqual(sorted(m["partner_id"] for m in nearfood.saver_partners(dry, d, DAY)), ["P-001", "P-002"])
        self.assertIn("no fridge needed", nearfood.saver_text(dry, "x"))
        self.assertEqual(app.check_lot(DAY, dict(FOOD, cold="no"))[0]["cold"], "no")
        self.assertEqual(app.check_lot(DAY, FOOD)[0]["cold"], "yes")


class Comment(unittest.TestCase):
    def test_claim_keeps_the_comment(self):
        s = app.State(DATA, DAY, replies_path=os.path.join(tempfile.mkdtemp(), "r.json"))
        lot = app.handle(s, "GET", "/api/saver", {})[1]["lots"][0]
        app.handle(s, "POST", "/api/claim", dict(FORM, c=lot["code"], comment="  Back door,\n ring bell "))
        self.assertEqual(app.handle(s, "GET", "/api/saver", {})[1]["lots"][0]["claim"]["comment"], "Back door, ring bell")


class Checkout(unittest.TestCase):
    def test_partner_accepted_counts_as_saved_once_and_resets(self):
        s = app.State(DATA, DAY, replies_path=os.path.join(tempfile.mkdtemp(), "r.json"))
        lst = app.handle(s, "GET", "/api/list", {})[1]
        p = next(p for p in lst["move"] if p["matches"])
        ap = [{"pallet_id": p["pallet_id"], "partner_id": p["matches"][0]["partner_id"]}]
        no_claude = mock.patch.object(app, "draft_one", lambda g, day, state=None: {"partner_id": g["partner_id"]})
        no_claude.start(); self.addCleanup(no_claude.stop)
        app.handle(s, "POST", "/api/drafts", {"approvals": ap})
        self.assertEqual(app.handle(s, "GET", "/api/list", {})[1]["kpi"]["saved_lbs"], 0)  # plain draft: not saved
        self.assertEqual(app.handle(s, "POST", "/api/accept", {"offer_id": "nope"})[0], 404)
        oid = s.register_offer(ap[0]["partner_id"], [p["pallet_id"]])
        self.assertEqual(app.handle(s, "POST", "/api/accept", {"offer_id": oid})[0], 200)
        after = app.handle(s, "GET", "/api/list", {})[1]
        self.assertEqual(after["kpi"]["saved_lbs"], p["free_lbs"])
        self.assertEqual(after["tally"]["claimed_lbs"], p["free_lbs"])
        self.assertEqual(next(x for x in after["move"] if x["pallet_id"] == p["pallet_id"])["checked_out"], ap[0]["partner_id"])
        app.handle(s, "POST", "/api/reset", {})
        self.assertEqual(app.handle(s, "GET", "/api/list", {})[1]["kpi"]["saved_lbs"], 0)

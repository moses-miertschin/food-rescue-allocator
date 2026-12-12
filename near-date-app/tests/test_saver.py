"""Same Day Saver: prepared food texted to partners who can take it today; first claim wins."""
import json, os, tempfile, unittest
from helpers import DAY, DATA, partner, dist, data
import app
import nearfood

LOT = {"lot_id": "SD-9", "date": DAY, "store_id": "S-03", "store_zip": "77354", "items": "Sandwiches",
       "count": "10 sandwiches", "lbs": "8", "ready_at": "12:00", "use_by": DAY}


def ids(d, lot=LOT):
    return [m["partner_id"] for m in nearfood.saver_partners(lot, d, DAY)]


class Rules(unittest.TestCase):
    def test_needs_a_cooler_and_not_a_no(self):
        d = data([], [partner("P-001", cooler="no"), partner("P-002", same_day="no"), partner("P-003")],
                 [dist("P-001"), dist("P-002"), dist("P-003")])
        self.assertEqual(ids(d), ["P-003"])

    def test_must_hand_out_after_the_food_is_ready_and_by_use_by(self):
        d = data([], [partner("P-001"), partner("P-002"), partner("P-003")],
                 [dist("P-001", start="09:00"), dist("P-002", start="16:00"), dist("P-003", day="2026-12-12")])
        self.assertEqual(ids(d), ["P-002"])

    def test_today_then_same_zip_ranks_first_with_reasons(self):
        near = partner("P-002"); near["zip"] = "77354"
        d = data([], [partner("P-001"), near, partner("P-003")],
                 [dist("P-001"), dist("P-002"), dist("P-003", day="2026-12-12")])
        m = nearfood.saver_partners(dict(LOT, use_by="2026-12-12"), d, DAY)
        self.assertEqual([x["partner_id"] for x in m], ["P-002", "P-001", "P-003"])
        self.assertIn("same ZIP code as the store (77354)", m[0]["reasons"])

    def test_text_has_the_link_and_no_dashes(self):
        t = nearfood.saver_text(LOT, "http://x/claim?c=abc")
        self.assertIn("http://x/claim?c=abc", t)
        self.assertNotIn("—", t)


FORM = {"agency": "Sample Pantry", "name": "Sam Test", "phone": "(936) 555-0100", "email": "sam@example.org",
        "address": "1 Sample St, Conroe", "by_phone": "on"}


class Claims(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "replies.json")
        self.state = app.State(DATA, DAY, replies_path=self.path)
        self.lot = self.lots()[0]
        self.a, self.b = self.lot["partners"][0]["partner_id"], self.lot["partners"][1]["partner_id"]

    def lots(self, state=None):
        return app.handle(state or self.state, "GET", "/api/saver", {})[1]["lots"]

    def claim(self, agency="Sample Pantry", **form):
        return app.handle(self.state, "POST", "/api/claim", dict(FORM, c=self.lot["code"], agency=agency, **form))

    def test_one_text_and_link_per_item(self):
        self.assertIn(f"/claim?c={self.lot['code']}", self.lot["text"])
        self.assertEqual(len({l["code"] for l in self.lots()}), len(self.lots()))

    def test_opening_the_link_shows_the_form_and_does_not_claim(self):
        status, page = app.handle(self.state, "GET", "/claim", {}, query={"c": self.lot["code"]})
        self.assertEqual(status, 200)
        for bit in ("value='Burgers R US'", "name='comment'", "Your agency", "Your name", "Phone", "Email", "Delivery address", "by_phone' checked", "by_email' checked"):
            self.assertIn(bit, page)
        for m in self.lot["partners"]:  # our partner list is never shown to the person claiming
            self.assertNotIn(m["partner_id"], page)
        self.assertIsNone(self.lots()[0]["claim"])

    def test_form_must_be_complete_and_agency_on_the_list(self):
        self.assertEqual(self.claim(address=" ")[0], 400)
        self.assertEqual(self.claim(" ")[0], 400)
        self.assertEqual(self.claim(email="")[0], 400)
        self.assertEqual(self.claim(email="sam@nowhere")[0], 400)
        self.assertEqual(self.claim(phone="555-0100")[0], 400)
        self.assertIsNone(self.lots()[0]["claim"])

    def test_first_claim_wins_and_is_saved_with_details(self):
        status, r = self.claim()
        self.assertEqual(status, 200)
        self.assertIn("1 Sample St, Conroe", r["message"])
        self.assertEqual(self.claim("Other Pantry")[0], 409)
        self.assertIn("already claimed", app.handle(self.state, "GET", "/claim", {}, query={"c": self.lot["code"]})[1])
        want = dict(FORM, partner_id="", by_phone=True, by_email=False, comment="")
        self.assertEqual(self.lots()[0]["claim"], want)
        again = app.State(DATA, DAY, replies_path=self.path)  # survives a restart
        self.assertEqual(self.lots(again)[0]["claim"], want)

    def test_restart_demo_clears_todays_claims(self):
        self.claim()
        app.handle(self.state, "POST", "/api/reset", {})
        self.assertIsNone(self.lots()[0]["claim"])
        self.assertIsNone(self.lots(app.State(DATA, DAY, replies_path=self.path))[0]["claim"])  # also on disk
        self.assertEqual(self.claim("Other Pantry")[0], 200)

    def test_staff_assign_typed_agency_to_our_partner(self):
        lot_id = self.lot["lot_id"]
        assign = lambda pid: app.handle(self.state, "POST", "/api/assign", {"lot_id": lot_id, "partner_id": pid})
        self.assertEqual(assign(self.a)[0], 404)  # nothing claimed yet
        self.claim()
        self.assertEqual(assign("P-999")[0], 400)
        status, r = assign(self.a)
        self.assertEqual(status, 200)
        self.assertEqual(r["lots"][0]["claim"]["partner_id"], self.a)
        self.assertEqual(r["lots"][0]["claim"]["agency"], "Sample Pantry")
        self.assertIn(self.b, [p["partner_id"] for p in r["all_partners"]])
        self.assertEqual(self.lots(app.State(DATA, DAY, replies_path=self.path))[0]["claim"]["partner_id"], self.a)

    def test_send_is_logged_with_how_when_and_who(self):
        send = lambda **b: app.handle(self.state, "POST", "/api/send", dict({"lot_id": self.lot["lot_id"], "how": "text",
                                                                          "partners": [self.a], "text": "hi"}, **b))
        self.assertEqual(send(how="fax")[0], 400)
        self.assertEqual(send(partners=[])[0], 400)
        self.assertEqual(send(partners=["P-999"])[0], 400)
        self.assertEqual(send(text=" ")[0], 400)
        self.assertEqual(send(lot_id="nope")[0], 404)
        status, r = send(partners=[self.b, self.a], how="email")
        self.assertEqual(status, 200)
        x = r["lots"][0]["sends"][0]
        self.assertEqual((x["how"], x["partners"], x["text"]), ("email", [self.a, self.b], "hi"))
        self.assertRegex(x["at"], r"^\d{1,2}:\d\d [AP]M$")
        self.assertEqual(len(self.lots(app.State(DATA, DAY, replies_path=self.path))[0]["sends"]), 1)  # saved
        app.handle(self.state, "POST", "/api/reset", {})
        self.assertEqual(self.lots()[0]["sends"], [])

    def test_unknown_link(self):
        self.assertEqual(app.handle(self.state, "GET", "/claim", {}, query={"c": "nope"})[0], 404)
        self.assertEqual(app.handle(self.state, "POST", "/api/claim", dict(FORM, c="nope"))[0], 404)

"""Same Day Saver lifecycle: close a lot (picked up / expired / gone), duplicate flag, report on confirmed pounds."""
import csv, io, os, tempfile, unittest
from helpers import DAY, DATA
import app
import sameday

FORM = {"agency": "Sample Pantry", "name": "Sam Test", "phone": "(936) 555-0100", "email": "sam@example.org",
        "address": "1 Sample St, Conroe"}
NEW = {"items": "Wraps", "count": "30 wraps", "lbs": "25", "where": "Store dock", "zip": "77380",
       "ready_at": "15:00", "use_by": DAY}


class Duplicates(unittest.TestCase):
    def lot(self, lot_id, ready, store="S-06", cold="yes"):
        return {"lot_id": lot_id, "store_id": store, "store_zip": "77380", "ready_at": ready, "cold": cold}

    def test_same_store_and_cold_within_two_hours(self):
        lots = [self.lot("A", "13:00"), self.lot("B", "14:30"), self.lot("C", "16:00"),
                self.lot("D", "13:30", store="S-07"), self.lot("E", "13:15", cold="no")]
        self.assertEqual(sameday.duplicates(lots), {"B": "A", "C": "B"})

    def test_typed_address_when_no_store_id(self):
        a = {"lot_id": "NEW-1", "store_id": "", "store_zip": "77380", "where": "Store  dock", "ready_at": "15:00"}
        b = dict(a, lot_id="NEW-2", where="store dock", ready_at="15:45")
        self.assertEqual(sameday.duplicates([a, b]), {"NEW-2": "NEW-1"})


class Closing(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "replies.json")
        self.state = app.State(DATA, DAY, replies_path=self.path)
        self.lot = self.lots()[0]

    def lots(self, state=None):
        return app.handle(state or self.state, "GET", "/api/saver", {})[1]["lots"]

    def close(self, **b):
        return app.handle(self.state, "POST", "/api/close", dict({"lot_id": self.lot["lot_id"]}, **b))

    def claim(self):
        return app.handle(self.state, "POST", "/api/claim", dict(FORM, c=self.lot["code"]))

    def test_picked_up_needs_a_claim_and_confirmed_pounds(self):
        self.assertEqual(self.close(outcome="picked_up", lbs_confirmed="50")[0], 400)  # nobody claimed it
        self.claim()
        self.assertEqual(self.close(outcome="picked_up", lbs_confirmed="")[0], 400)
        self.assertEqual(self.close(outcome="picked_up", lbs_confirmed="about 50")[0], 400)
        status, r = self.close(outcome="picked_up", lbs_confirmed="48")
        self.assertEqual(status, 200)
        self.assertEqual(r["lots"][0]["closed"], {"outcome": "picked_up", "lbs_confirmed": 48, "reason": "picked_up"})
        self.assertEqual(self.lots(app.State(DATA, DAY, replies_path=self.path))[0]["closed"]["lbs_confirmed"], 48)  # saved

    def test_expired_or_gone_needs_a_reason_and_closes_once(self):
        self.assertEqual(self.close(outcome="gone")[0], 400)
        self.assertEqual(self.close(outcome="gone", reason="because")[0], 400)
        self.assertEqual(self.close(outcome="lost", reason="not_at_store")[0], 400)
        self.assertEqual(self.close(outcome="gone", reason="not_at_store")[0], 200)
        self.assertEqual(self.close(outcome="expired", reason="past_use_by")[0], 400)  # already closed

    def test_closed_lot_cannot_be_claimed_or_sent(self):
        self.close(outcome="expired", reason="no_claim_before_pickup")
        self.assertEqual(self.claim()[0], 409)
        pid = self.lot["partners"][0]["partner_id"]
        r = app.handle(self.state, "POST", "/api/send", {"lot_id": self.lot["lot_id"], "how": "text",
                                                        "partners": [pid], "text": "hi"})
        self.assertEqual(r[0], 400)

    def test_saved_pounds_use_confirmed_weight(self):
        before = app.handle(self.state, "GET", "/api/list", {})[1]["kpi"]["saved_lbs"]
        self.claim()
        claimed = app.handle(self.state, "GET", "/api/list", {})[1]["kpi"]["saved_lbs"]
        self.assertEqual(claimed - before, int(self.lot["lbs"]))  # estimate while only claimed
        self.close(outcome="picked_up", lbs_confirmed="7")
        self.assertEqual(app.handle(self.state, "GET", "/api/list", {})[1]["kpi"]["saved_lbs"] - before, 7)

    def test_restart_demo_reopens_todays_lots(self):
        self.close(outcome="gone", reason="store_withdrew")
        app.handle(self.state, "POST", "/api/reset", {})
        self.assertIsNone(self.lots()[0]["closed"])

    def test_staff_added_twice_is_flagged(self):
        app.handle(self.state, "POST", "/api/add_lot", NEW)
        lots = app.handle(self.state, "POST", "/api/add_lot", dict(NEW, ready_at="16:00"))[1]["lots"]
        self.assertEqual(lots[-1]["duplicate_of"], lots[-2]["lot_id"])

    def test_report_csv_counts_confirmed_pounds_only(self):
        self.claim()
        self.close(outcome="picked_up", lbs_confirmed="48")
        other = self.lots()[1]
        app.handle(self.state, "POST", "/api/close", {"lot_id": other["lot_id"], "outcome": "gone", "reason": "not_at_store"})
        status, text, ctype = app.handle(self.state, "GET", "/same_day.csv", {})
        self.assertEqual((status, ctype.split(";")[0]), (200, "text/csv"))
        rows = {r[1]: r for r in csv.reader(io.StringIO(text)) if len(r) > 1 and r[0] == DAY}
        self.assertEqual(rows[self.lot["lot_id"]][sameday.REPORT_COLUMNS.index("lbs_confirmed")], "48")
        self.assertEqual(rows[other["lot_id"]][sameday.REPORT_COLUMNS.index("status")], "gone")
        self.assertEqual(rows[other["lot_id"]][sameday.REPORT_COLUMNS.index("lbs_confirmed")], "")
        self.assertIn("48 lb confirmed picked up", text)
        for word in ("Sam Test", "555-0100", "sam@example.org"):  # IDs and totals, no contact details
            self.assertNotIn(word, text)


if __name__ == "__main__":
    unittest.main()

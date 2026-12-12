import csv, io, unittest
from unittest import mock
from helpers import DAY, DATA
import app


class Outputs(unittest.TestCase):
    def setUp(self):
        self.state = app.State(DATA, DAY)

    def test_sheet_before_approvals_still_lists_checks_and_warnings(self):
        status, page = app.handle(self.state, "GET", "/sheet", {})[:2]
        self.assertEqual(status, 200)
        for bit in ["Warehouse sheet", "Friday 12/11/2026", "No pallets approved yet", "Do not ship",
                    "PID487148", "Oldest first would pull PID487141"]:
            self.assertIn(bit, page)

    def test_sheet_after_approval_lists_pull_with_rack_partner_and_truck(self):
        with mock.patch.object(app, "ask_claude", return_value=(None, "off")):
            app.handle(self.state, "POST", "/api/drafts", {"approvals": [{"pallet_id": "PID487614", "partner_id": "P-033"}]})
        page = app.handle(self.state, "GET", "/sheet", {})[1]
        for bit in ["PID487614", "D-18-4", "P-033", "Driver D"]:
            self.assertIn(bit, page)
        self.assertNotIn("No pallets approved yet", page)

    def test_sheet_escapes_text(self):
        self.state.data["pallets"][0]["item_description"] = "<b>X</b>"
        self.state.data["pallets"][0]["est_days_left"] = "-1"
        self.assertIn("&lt;b&gt;X", app.handle(self.state, "GET", "/sheet", {})[1])

    def test_csv(self):
        status, text, ctype = app.handle(self.state, "GET", "/list.csv", {})
        self.assertEqual((status, ctype), (200, "text/csv; charset=utf-8"))
        rows = list(csv.DictReader(io.StringIO(text)))
        self.assertEqual(len(rows), 48)
        bread = next(r for r in rows if r["pallet_id"] == "PID487623")
        self.assertEqual(bread["list"], "must move")
        self.assertTrue(bread["suggested_partners"].startswith("P-041"))  # hands out food 5 times this week
        self.assertEqual(next(r for r in rows if r["pallet_id"] == "PID487148")["list"], "staff check first")


if __name__ == "__main__":
    unittest.main()

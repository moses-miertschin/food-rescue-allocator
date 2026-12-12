"""Findings from code review on the official-data branch, fixed test-first."""
import os, shutil, tempfile, unittest
from helpers import DAY, DATA, pallet, partner, dist, data
import nearfood
import app


class ReviewFixes(unittest.TestCase):
    def test_fully_promised_pallet_is_not_offered(self):
        d = data([pallet(cases="5", promised="5")], [partner()], [dist()])
        p = nearfood.morning_list(d, DAY)["move"][0]
        self.assertEqual(p["matches"], [])
        self.assertIn("already promised", p["no_match"])

    def test_bad_number_in_export_is_a_clear_error_not_a_crash(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        for f in os.listdir(DATA):
            shutil.copy(os.path.join(DATA, f), tmp)
        path = os.path.join(tmp, "p1_inventory_on_hand.csv")
        with open(path) as f:
            text = f.read()
        with open(path, "w") as f:
            f.write(text.replace("PID487623,B3001,BREAD ASST,Bakery,Dry,Retail rescue,2026-12-10,2026-12-10,,,1,",
                                 "PID487623,B3001,BREAD ASST,Bakery,Dry,Retail rescue,2026-12-10,2026-12-10,,,one,"))
        status, body = app.handle(app.State(tmp, DAY), "GET", "/api/list", {})
        self.assertEqual(status, 500)
        self.assertIn("PID487623", body["error"])


if __name__ == "__main__":
    unittest.main()

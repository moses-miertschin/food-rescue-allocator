import os, shutil, tempfile, unittest
from helpers import DAY, DATA, pallet, data
import nearfood


class MorningList(unittest.TestCase):
    def test_sorted_fewest_days_first_then_most_free_pounds(self):
        d = data([pallet("A", days="3"), pallet("B", days="1", lbs="100"), pallet("C", days="1", lbs="900"),
                  pallet("D", days="9")])
        out = nearfood.morning_list(d, DAY)
        self.assertEqual([p["pallet_id"] for p in out["move"]], ["C", "B", "A"])

    def test_ready_made_goes_first_within_the_same_day(self):
        d = data([pallet("BREAD", days="1", lbs="900"), pallet("SAND", days="1", lbs="100", category="Deli / prepared"),
                  pallet("TODAY", days="0", lbs="50")])
        out = nearfood.morning_list(d, DAY)["move"]
        self.assertEqual([p["pallet_id"] for p in out], ["TODAY", "SAND", "BREAD"])
        self.assertIn("ready-made food, about 48 hours: move first", out[1]["reasons"])
        self.assertNotIn("ready-made food, about 48 hours: move first", out[2]["reasons"])

    def test_past_date_goes_to_staff_check_and_non_food_is_skipped(self):
        d = data([pallet("OLD", days="-2"), pallet("NF", days="", basis="n/a"), pallet("OK", days="0")])
        out = nearfood.morning_list(d, DAY)
        self.assertEqual([p["pallet_id"] for p in out["staff_check"]], ["OLD"])
        self.assertEqual([p["pallet_id"] for p in out["move"]], ["OK"])
        self.assertIn("2 days past", " ".join(out["staff_check"][0]["reasons"]))

    def test_free_cases_and_reasons(self):
        d = data([pallet("A", days="1", cases="50", promised="10", lbs="1000", posted="no", location="DOCK")])
        p = nearfood.morning_list(d, DAY)["move"][0]
        self.assertEqual((p["free_cases"], p["free_lbs"]), (40, 800))
        text = " ".join(p["reasons"])
        for bit in ["1 day left", "shelf life", "40 of 50 cases free", "not on the portal", "on the dock"]:
            self.assertIn(bit, text)

    def test_label_reason_and_overpromised_pallet(self):
        d = data([pallet("A", days="2", basis="label", label="2026-12-13", cases="5", promised="9")])
        p = nearfood.morning_list(d, DAY)["move"][0]
        self.assertEqual(p["free_cases"], 0)
        self.assertIn("label date 12/13/2026", " ".join(p["reasons"]))

    def test_real_export_counts(self):
        out = nearfood.morning_list(nearfood.load_data(DATA), DAY)
        self.assertEqual((len(out["staff_check"]), len(out["move"])), (13, 35))
        self.assertIn("PID487623", [p["pallet_id"] for p in out["move"]])

    def test_missing_file_or_column_is_a_clear_error(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        with self.assertRaisesRegex(nearfood.DataError, "p1_inventory_on_hand.csv"):
            nearfood.load_data(tmp)
        for f in os.listdir(DATA):
            shutil.copy(os.path.join(DATA, f), tmp)
        with open(os.path.join(tmp, "shared_partners.csv"), "w") as f:
            f.write("partner_id,label\nP-1,x\n")
        with self.assertRaisesRegex(nearfood.DataError, "has_cooler"):
            nearfood.load_data(tmp)


if __name__ == "__main__":
    unittest.main()

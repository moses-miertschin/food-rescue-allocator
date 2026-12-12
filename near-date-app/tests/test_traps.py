import unittest
from helpers import DAY, DATA, pallet, data
import nearfood


class OldestFirst(unittest.TestCase):
    def test_warns_when_oldest_received_is_not_the_one_running_out(self):
        d = data([pallet("OLDREC", code="M3000", received="2026-12-08", donated="2026-12-07", days="4"),
                  pallet("SORTED", code="M3000", received="2026-12-09", donated="2026-12-06", sorted_on="2026-12-09", days="1")])
        p = nearfood.morning_list(d, DAY)["move"][0]
        self.assertEqual(p["pallet_id"], "SORTED")
        text = " ".join(p["traps"])
        self.assertIn("Oldest first would pull OLDREC (received 12/08/2026, 4 days left)", text)
        self.assertIn("Sorted box: food donated 12/06/2026, sorted 12/09/2026", text)

    def test_ties_on_received_date_are_not_flagged(self):
        d = data([pallet("A", days="5"), pallet("B", days="1")])
        self.assertEqual(nearfood.morning_list(d, DAY)["move"][0]["traps"], [])

    def test_trap_also_shows_in_staff_check(self):
        d = data([pallet("OLD", received="2026-12-01", days="3"), pallet("PAST", received="2026-12-05", days="-1")])
        self.assertIn("Check this one first", nearfood.morning_list(d, DAY)["staff_check"][0]["traps"][0])

    def test_real_export_flags_mixed_produce_box(self):
        out = nearfood.morning_list(nearfood.load_data(DATA), DAY)
        p = next(p for p in out["staff_check"] if p["pallet_id"] == "PID487148")
        self.assertIn("PID487141", " ".join(p["traps"]))


if __name__ == "__main__":
    unittest.main()

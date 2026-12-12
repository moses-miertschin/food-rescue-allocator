import unittest
from helpers import DAY, DATA, pallet, partner, dist, stop, data
import nearfood

TOMORROW = "2026-12-12"


def ids(d, which=0):
    return [m["partner_id"] for m in nearfood.morning_list(d, DAY)["move"][which]["matches"]]


class Matches(unittest.TestCase):
    def test_storage_must_fit(self):
        cold = pallet(storage="Refrigerated")
        d = data([cold], [partner("P-001", cooler="no"), partner("P-002", cooler="yes")],
                 [dist("P-001"), dist("P-002")])
        self.assertEqual(ids(d), ["P-002"])
        frozen = pallet(storage="Frozen")
        d = data([frozen], [partner("P-001", freezer="no"), partner("P-002", freezer="yes")],
                 [dist("P-001"), dist("P-002")])
        self.assertEqual(ids(d), ["P-002"])

    def test_partners_who_said_no_are_left_out_and_known_yes_ranks_first(self):
        d = data([pallet()], [partner("P-001", same_day="no"), partner("P-002", same_day=""),
                              partner("P-003", same_day="call first"), partner("P-004", same_day="yes")],
                 [dist(p) for p in ("P-001", "P-002", "P-003", "P-004")])
        self.assertEqual(ids(d), ["P-004", "P-003", "P-002"])

    def test_truck_already_going_ranks_first(self):
        d = data([pallet()], [partner("P-001", same_day="yes"), partner("P-009", same_day="")],
                 [dist("P-001"), dist("P-009", day=TOMORROW)],
                 [stop("P-009", driver="Driver B", window="07:00-09:00"), stop("P-001", day="2026-12-10")])
        m = nearfood.morning_list(d, DAY)["move"][0]["matches"]
        self.assertEqual([x["partner_id"] for x in m], ["P-009", "P-001"])
        self.assertIn("truck already going there today (Driver B, 07:00-09:00)", m[0]["reasons"])

    def test_a_truck_alone_is_not_enough_food_must_be_handed_out_in_time(self):
        d = data([pallet(days="0")], [partner("P-009")], [dist("P-009", day=TOMORROW)], [stop("P-009")])
        self.assertEqual(ids(d), [])

    def test_top_pick_spreads_once_a_partner_is_full(self):
        d = data([pallet("A", days="0"), pallet("B", days="1")], [partner("P-001", dry="1"), partner("P-002", same_day="")],
                 [dist("P-001"), dist("P-002")])
        self.assertEqual([ids(d, 0)[0], ids(d, 1)[0]], ["P-001", "P-002"])

    def test_handout_must_be_before_the_food_runs_out_and_within_two_days(self):
        d = data([pallet(days="0"), pallet("B", days="3")],
                 [partner("P-001"), partner("P-002"), partner("P-003")],
                 [dist("P-001", day=TOMORROW), dist("P-002", day="2026-12-14"), dist("P-003", cancelled="yes")])
        out = nearfood.morning_list(d, DAY)["move"]
        self.assertEqual(out[0]["matches"], [])
        self.assertIn("No partner", out[0]["no_match"])
        self.assertEqual([m["partner_id"] for m in out[1]["matches"]], ["P-001"])
        self.assertIn("Pantry day tomorrow at 16:00, about 40 households", out[1]["matches"][0]["reasons"])

    def test_at_most_three(self):
        ps = [partner(f"P-00{i}") for i in range(1, 6)]
        d = data([pallet()], ps, [dist(p["partner_id"]) for p in ps])
        self.assertEqual(len(ids(d)), 3)

    def test_top3_shown_rest_in_more_and_tickable(self):
        d = nearfood.load_data(DATA)
        lst = nearfood.morning_list(d, DAY)
        p = next(p for p in lst["move"] if p["more"])
        self.assertEqual(len(p["matches"]), nearfood.TOP)
        self.assertFalse({m["partner_id"] for m in p["matches"]} & {m["partner_id"] for m in p["more"]})
        last = p["more"][-1]["partner_id"]  # a partner only in Show all can still be ticked and offered
        out = nearfood.group_offers(lst, d, [{"pallet_id": p["pallet_id"], "partner_id": last}])
        self.assertIn(last, str(out))

    def test_real_bread_pallet_has_matches(self):
        out = nearfood.morning_list(nearfood.load_data(DATA), DAY)
        bread = next(p for p in out["move"] if p["pallet_id"] == "PID487623")
        self.assertTrue(bread["matches"])
        self.assertNotIn("PID487623", [p["pallet_id"] for p in out["staff_check"]])


if __name__ == "__main__":
    unittest.main()


class PoundsCap(unittest.TestCase):
    def test_second_pallet_goes_to_the_bigger_distribution(self):
        # 6 households x 60 lb = 360 lb; 40 households = 2,400 lb. Small pantry ranks first (known yes).
        d = data([pallet("PID1", lbs="300"), pallet("PID2", lbs="300")],
                 [partner("P-001", same_day="yes"), partner("P-002", same_day="call first")],
                 [dist("P-001", households="6"), dist("P-002", households="40")])
        self.assertEqual(ids(d, 0)[0], "P-001")
        m = nearfood.morning_list(d, DAY)["move"][1]["matches"]
        self.assertEqual([x["partner_id"] for x in m], ["P-002", "P-001"])
        self.assertIn("already offered about 300 lb for about 6 households today", m[1]["reasons"])

    def test_one_pallet_too_big_for_the_households_drops_below(self):
        d = data([pallet(lbs="2000")], [partner("P-001", same_day="yes"), partner("P-002", same_day="call first")],
                 [dist("P-001", households="6"), dist("P-002", households="40")])
        self.assertEqual(ids(d), ["P-002", "P-001"])

    def test_partner_who_hands_out_more_this_week_ranks_first(self):
        week = [dist("P-002", day=f"2026-12-{n}") for n in (13, 15, 17)]  # 3 more this week; the 18th is past the week
        d = data([pallet()], [partner("P-001"), partner("P-002")],
                 [dist("P-001"), dist("P-002"), dist("P-001", day="2026-12-18"), dist("P-001", day="2026-12-13", cancelled="yes")] + week)
        m = nearfood.morning_list(d, DAY)["move"][0]["matches"]
        self.assertEqual([x["partner_id"] for x in m], ["P-002", "P-001"])
        self.assertIn("hands out food 4 times this week, so it can move short-life food fast", m[0]["reasons"])
        self.assertIn("hands out food 1 time this week", m[1]["reasons"])

    def test_profile_most_pounds_drops_partner_below(self):
        d = data([pallet(lbs="500")], [partner("P-001"), partner("P-002", same_day="call first")],
                 [dist("P-001"), dist("P-002")])
        d["profiles"] = {"P-001": {"partner_id": "P-001", "max_lbs_per_delivery": 300}}
        m = nearfood.morning_list(d, DAY)["move"][0]["matches"]
        self.assertEqual([x["partner_id"] for x in m], ["P-002", "P-001"])
        self.assertIn("its profile says it takes up to about 300 lb per delivery", m[1]["reasons"])

    def test_profiles_load_from_sample_data_and_are_optional(self):
        profiles = nearfood.load_profiles(DATA)
        self.assertEqual(len(profiles), 95)
        self.assertIsInstance(profiles["P-041"]["max_lbs_per_delivery"], int)
        self.assertEqual(nearfood.load_profiles("/nonexistent-folder"), {})

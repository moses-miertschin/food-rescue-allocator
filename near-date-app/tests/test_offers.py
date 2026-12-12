import unittest
from unittest import mock
from helpers import DAY, DATA, pallet, partner, dist, stop, data
import nearfood
import app


def small():
    d = data([pallet("PID1", days="1", cases="10", lbs="500"), pallet("PID2", days="2", storage="Refrigerated", cases="4", lbs="200"),
              pallet("PID3", days="1", storage="Refrigerated"), pallet("OLD", days="-1")],
             [partner("P-001", cold="1"), partner("P-002", same_day="call first", gets="Pickup at MCFB dock")],
             [dist("P-001"), dist("P-002")], [stop("P-001", driver="Driver D", window="08:00-10:00")])
    return d, nearfood.morning_list(d, DAY)


class Grouping(unittest.TestCase):
    def test_groups_by_partner_with_room_warning(self):
        d, lst = small()
        groups, warnings = nearfood.group_offers(lst, d, [{"pallet_id": "PID1", "partner_id": "P-001"},
            {"pallet_id": "PID2", "partner_id": "P-001"}, {"pallet_id": "PID3", "partner_id": "P-001"}])
        self.assertEqual([(g["partner_id"], [p["pallet_id"] for p in g["pallets"]]) for g in groups],
                         [("P-001", ["PID1", "PID3", "PID2"])])
        self.assertEqual(groups[0]["kind"], "message")
        self.assertIn("P-001: 2 cold pallets approved", warnings[0])

    def test_rejects_past_date_unknown_unmatched_and_double_ticked(self):
        d, lst = small()
        for bad in ([{"pallet_id": "OLD", "partner_id": "P-001"}], [{"pallet_id": "NOPE", "partner_id": "P-001"}],
                    [{"pallet_id": "PID1", "partner_id": "P-999"}],
                    [{"pallet_id": "PID1", "partner_id": "P-001"}, {"pallet_id": "PID1", "partner_id": "P-002"}], [], ["PID1"]):
            with self.assertRaises(nearfood.DataError):
                nearfood.group_offers(lst, d, bad)

    def test_template_message_and_call_script(self):
        d, lst = small()
        groups, _ = nearfood.group_offers(lst, d, [{"pallet_id": "PID1", "partner_id": "P-001"},
                                                   {"pallet_id": "PID2", "partner_id": "P-002"}])
        msg = nearfood.template_offer(groups[0], DAY)
        for bit in ["PID1", "BREAD ASST", "10 cases", "500 lb", "1 day left", "today's delivery (Driver D, 08:00-10:00)",
                    "reply YES", "First yes gets it"]:
            self.assertIn(bit, msg)
        script = nearfood.template_offer(groups[1], DAY)
        self.assertEqual(groups[1]["kind"], "call script")
        self.assertIn("pick up at our dock", script)
        self.assertNotIn("—", msg + script)
        facts = nearfood.offer_facts(groups[0], DAY)
        self.assertTrue(nearfood.numbers_ok(msg, facts))
        # a call script may say "we have 1 pallet"; the count is in the facts so it passes the check
        self.assertTrue(nearfood.numbers_ok("We have 1 pallet", nearfood.offer_facts(groups[1], DAY)))

    def test_numbers_check(self):
        self.assertTrue(nearfood.numbers_ok("PID1 has 10 cases", "PID1: 10 cases, 500 lb"))
        self.assertFalse(nearfood.numbers_ok("about 1,200 lb", "1 case, 200 lb"))
        # step numbers in a call script are not facts
        self.assertTrue(nearfood.numbers_ok("1. Say hello\n2. Offer PID1\n 3) Note the answer", "PID1"))
        self.assertFalse(nearfood.numbers_ok("1. Offer 7 cases", "PID1"))


class DraftRoute(unittest.TestCase):
    def setUp(self):
        self.state = app.State(DATA, DAY)
        lst = self.state.listing()
        bread = next(p for p in lst["move"] if p["pallet_id"] == "PID487623")
        self.body = {"approvals": [{"pallet_id": "PID487623", "partner_id": bread["matches"][0]["partner_id"]}]}

    def draft(self, reply):
        with mock.patch.object(app, "ask_claude", return_value=reply):
            return app.handle(self.state, "POST", "/api/drafts", self.body)

    def test_claude_draft_used_when_numbers_check_out(self):
        status, r = self.draft(("Hi, PID487623 bread is ready — reply YES PID487623 to take it.", None))
        self.assertEqual(status, 200)
        self.assertEqual(r["drafts"][0]["source"], "claude")
        self.assertNotIn("—", r["drafts"][0]["text"])
        self.assertEqual(self.state.approvals, self.body["approvals"])

    def test_invented_number_falls_back_to_template(self):
        status, r = self.draft(("PID487623: 999 cases, reply YES PID487623", None))
        self.assertEqual(r["drafts"][0]["source"], "template")
        self.assertIn("number", r["drafts"][0]["note"])

    def test_draft_missing_a_pallet_id_falls_back(self):
        status, r = self.draft(("Bread is ready, reply YES.", None))
        self.assertEqual(r["drafts"][0]["source"], "template")

    def test_claude_down_falls_back_with_note(self):
        status, r = self.draft((None, "Claude could not be started (No such file)."))
        self.assertEqual(r["drafts"][0]["source"], "template")
        self.assertIn("could not be started", r["drafts"][0]["note"])
        self.assertIn("PID487623", r["drafts"][0]["text"])

    def test_bad_approval_is_400(self):
        status, r = app.handle(self.state, "POST", "/api/drafts", {"approvals": [{"pallet_id": "X", "partner_id": "Y"}]})
        self.assertEqual(status, 400)
        self.assertTrue(r["error"])


if __name__ == "__main__":
    unittest.main()

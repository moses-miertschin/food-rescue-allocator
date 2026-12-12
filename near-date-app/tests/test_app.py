import os, shutil, tempfile, unittest
from helpers import DAY, DATA
import app


class AppList(unittest.TestCase):
    def setUp(self):
        self.state = app.State(DATA, DAY)

    def test_list_route(self):
        status, body = app.handle(self.state, "GET", "/api/list", {})
        self.assertEqual(status, 200)
        self.assertEqual(body["day_label"], "Friday 12/11/2026")
        self.assertEqual(len(body["move"]), 35)
        self.assertEqual(len(body["staff_check"]), 13)

    def test_missing_data_shows_error(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        status, body = app.handle(app.State(tmp, DAY), "GET", "/api/list", {})
        self.assertEqual(status, 500)
        self.assertIn("Cannot find", body["error"])

    def test_unknown_route(self):
        self.assertEqual(app.handle(self.state, "GET", "/nope", {})[0], 404)


if __name__ == "__main__":
    unittest.main()

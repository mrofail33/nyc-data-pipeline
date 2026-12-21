from dashboard import aggregate, build, render
import unittest


class Acceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build()

    def test_A1_volume(self):
        rows = self.data["city"]["All types"]
        self.assertEqual(sum(r[1] for r in rows), 10000)
        self.assertEqual(sum(r[2] for r in rows), 9220)

    def test_A2_filter(self):
        self.assertEqual(sum(r[1] for r in self.data["city"]["Illegal Parking"]), 1616)

    def test_A3_missing(self):
        rows = aggregate(
            [
                {"unique_key": "1"},
                {
                    "unique_key": "2",
                    "created_date": "2026-05-07",
                    "closed_date": "2026-05-05",
                },
            ]
        )
        self.assertEqual(rows["All types"][0], ["Unspecified", 2, 0, None])

    def test_A4_ids(self):
        with self.assertRaises(ValueError):
            aggregate([{"unique_key": "1"}] * 2)

    def test_A5_privacy(self):
        page = render(self.data)
        self.assertNotIn("incident_zip", page)
        self.assertNotIn("unique_key", page)
        self.assertNotIn("latitude", page)

    def test_A6_escaping(self):
        self.assertNotIn("</script><img", render({"city": "</script><img src=x>"}))

    def test_A7_simulation(self):
        self.assertEqual(self.data["units"][2], ("SURG", 2890, 86.0, 47))
        self.assertEqual(self.data["prediction"]["test_days"], 29)

    def test_A8_total(self):
        groups = self.data["city"]
        self.assertEqual(
            sum(r[1] for k, rows in groups.items() if k != "All types" for r in rows),
            10000,
        )

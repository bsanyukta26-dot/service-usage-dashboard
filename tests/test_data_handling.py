
import unittest

from backend.main import load_usage_data


class TestDataHandling(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.records, cls.quality = load_usage_data()

    def test_duplicate_records_removed(self):
        self.assertEqual(len(self.records), 240)
        self.assertEqual(
            self.quality["duplicates_removed"], 1
        )

    def test_service_names_normalized(self):
        services = {
            record["service"] for record in self.records
        }

        self.assertIn("payments-api", services)
        self.assertNotIn("Payments-API", services)

    def test_missing_latency_values_preserved(self):
        missing = [
            record for record in self.records
            if record["p95_ms"] is None
        ]

        self.assertEqual(len(missing), 2)

    def test_negative_costs_excluded(self):
        costs = [
            record["cost_usd"] for record in self.records
            if record["cost_usd"] is not None
        ]

        self.assertTrue(all(cost >= 0 for cost in costs))
        self.assertEqual(
            self.quality["negative_cost_values"], 1
        )

    def test_eight_services_present(self):
        services = {
            record["service"] for record in self.records
        }

        self.assertEqual(len(services), 8)


if __name__ == "__main__":
    unittest.main()

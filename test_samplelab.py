import random, unittest
from samplelab import allocate, draw, estimate, sample_size

ROWS = [{"g": "a" if i < 60 else "b", "v": "1" if i < 60 else "3"} for i in range(100)]

class Tests(unittest.TestCase):
    def test_sample_size(self):
        self.assertEqual(sample_size(0.05, 5000), 357)

    def test_allocation_is_proportional_with_a_minimum(self):
        self.assertEqual(allocate({"a": 60, "b": 40}, 10), {"a": 6, "b": 4})
        self.assertEqual(allocate({"a": 98, "b": 2}, 10), {"a": 8, "b": 2})

    def test_same_seed_same_sample(self):
        self.assertEqual(draw(ROWS, 10, random.Random(3), "g"), draw(ROWS, 10, random.Random(3), "g"))

    def test_weighted_estimate(self):
        mean, margin = estimate(ROWS, draw(ROWS, 10, random.Random(1), "g"), "v", "g")
        self.assertAlmostEqual(mean, 1.8)
        self.assertEqual(margin, 0)

if __name__ == "__main__":
    unittest.main()

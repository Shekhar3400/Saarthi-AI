import unittest
from app import route, routine

class CompanionTests(unittest.TestCase):
    def test_routing(self):
        for prompt in ["I fell", "share OTP", "medicine", "remind me"]:
            self.assertTrue(route(prompt))
        self.assertIsNone(route("Tell me a story"))

    def test_baseline(self):
        self.assertIn("Learning", routine([470]*6, 720))
        self.assertIn("different", routine([470]*7, 720))
        self.assertIn("fits", routine([470]*7, 490))

if __name__ == "__main__":
    unittest.main()

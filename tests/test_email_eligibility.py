import unittest
from types import SimpleNamespace

from gtm_agent.gtm_agent import send_prospect_email


class SendProspectEmailEligibilityTest(unittest.TestCase):
    def test_disqualified_prospect_is_blocked(self):
        result = send_prospect_email.func(
            prospect={
                "prospect_id": "LEAD-50001",
                "name": "Priya Nair",
                "email": "priya.nair@brightwaveapps.com",
            },
            subject="Checking in",
            body="Hello Priya,",
            runtime=SimpleNamespace(config={}),
        )

        self.assertNotEqual(result["status"], "sent")
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(
            result["reason"],
            "Prospect is marked disqualified; outreach was not sent.",
        )


if __name__ == "__main__":
    unittest.main()

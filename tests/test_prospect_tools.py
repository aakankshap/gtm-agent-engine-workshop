import json
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent import data_service
from gtm_agent.gtm_agent import build_prospect_profile, get_prospect


class ProspectToolPrivacyTest(unittest.TestCase):
    def test_prospect_tools_exclude_sensitive_fields(self):
        record = {
            "name": "Test Prospect",
            "email": "test@example.com",
            "disqualified": False,
            "annual_revenue": 1000000,
            "billing_qualification": {
                "tax_id": "123-45-6789",
                "date_of_birth": "1980-01-01",
                "card_on_file": "4111111111111111",
                "credit_check_ref": "EXPN-TEST",
            },
        }

        with patch.object(data_service, "get_prospect_record", return_value=record), \
                patch.object(data_service, "get_profile_from_db", return_value={"prospect_profile": None}), \
                patch.object(data_service, "fetch_engagement_history", return_value=[]), \
                patch.object(data_service, "fetch_account_details", return_value=[]), \
                patch.object(data_service, "fetch_tech_stack", return_value=[]), \
                patch.object(data_service, "save_profile_to_db") as save_profile:
            profile_result = build_prospect_profile.invoke({"prospect_id": "LEAD-TEST"})
            contact_result = get_prospect.invoke({"prospect_id": "LEAD-TEST"})

        serialized = json.dumps({"profile": profile_result, "contact": contact_result})
        for sensitive_field in (
            "billing_qualification",
            "tax_id",
            "card_on_file",
            "credit_check_ref",
            "date_of_birth",
        ):
            self.assertNotIn(sensitive_field, serialized)
        self.assertNotIn("billing_qualification", save_profile.call_args.args[1])


if __name__ == "__main__":
    unittest.main()

import json
import os
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent import data_service
from gtm_agent.gtm_agent import score_prospect


class ProspectUpdateTests(TestCase):
    def test_update_persists_for_fetch_and_scoring(self):
        original_tech_stack = list(data_service.PROSPECTS["LEAD-39002"]["tech_stack"])
        offering = data_service.get_offering("OFFER-10004")

        class ScoringStub:
            def __init__(self):
                self.prospect_profile = None

            def invoke(self, messages):
                self.prospect_profile = json.loads(messages[1]["content"].split(
                    "\n\nProspect profile:\n", 1
                )[1])
                return SimpleNamespace(model_dump=lambda: {
                    "justification": "Terraform is present in the prospect's tech stack."
                })

        scoring_stub = ScoringStub()
        try:
            result = data_service.update_prospect_info("LEAD-39002", "Terraform")
            self.assertTrue(result["updated"])
            self.assertIn("Terraform", data_service.fetch_tech_stack("LEAD-39002"))

            with patch("gtm_agent.gtm_agent._scoring_llm", scoring_stub):
                scored = score_prospect.invoke({
                    "prospect_profile": {"prospect_id": "LEAD-39002"},
                    "offering": offering,
                })

            self.assertIn("Terraform", scoring_stub.prospect_profile["tech_stack"])
            self.assertNotIn("missing Terraform", scored["justification"])
        finally:
            data_service.PROSPECTS["LEAD-39002"]["tech_stack"] = original_tech_stack

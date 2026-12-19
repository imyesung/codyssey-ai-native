#!/usr/bin/env python3
"""Pure and CLI tests. No requests leave this process."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

MODEL = Path(__file__).resolve().parents[1] / "model"
sys.path.insert(0, str(MODEL))
from recovery_policy import classify


class RecoveryPolicyTests(unittest.TestCase):
    def decide(self, stage="read_source", **values):
        return classify({
            "day": "2026-12-19", "article_key": "3188119",
            "round_key": "0" * 64, "stage": stage, **values,
        })

    def test_transient_read_budget(self):
        self.assertEqual(
            [self.decide(http_status=503, retries_used=i)["delay_seconds"] for i in range(3)],
            [5, 30, None],
        )
        self.assertEqual(self.decide(http_status=503, retries_used=2)["next_action"], "alert")

    def test_missing_source_is_not_a_retry(self):
        d = self.decide(http_status=404)
        self.assertFalse(d["automatic_safe"])
        self.assertEqual(d["category"], "source_missing")

    def test_unauthorized_overrides_claimed_no_effect(self):
        for status, category in ((401, "authentication"), (403, "permission")):
            with self.subTest(status=status):
                d = self.decide("write_sheet", http_status=status, outcome="verified_no_effect")
                self.assertFalse(d["automatic_safe"])
                self.assertEqual(d["category"], category)

    def test_lost_writes_select_readback_first(self):
        for stage, target in (
            ("upload_cover", "readback_cover"),
            ("create_sheet", "readback_sheet"),
            ("write_sheet", "readback_sheet"),
        ):
            for evidence in ("unknown", "not_found"):
                with self.subTest(stage=stage, evidence=evidence):
                    d = self.decide(stage, issue="response_lost", outcome=evidence)
                    self.assertEqual((d["next_action"], d["target"]), ("reconcile", target))

    def test_confirmed_write_skips_replay(self):
        d = self.decide("write_sheet", outcome="verified_match")
        self.assertEqual(d["next_action"], "continue")
        self.assertEqual(d["category"], "write_verified")

    def test_verified_absence_allows_one_matching_write(self):
        d = self.decide("write_sheet", outcome="verified_no_effect")
        self.assertEqual((d["next_action"], d["target"]), ("retry_stage", "write_sheet"))
        self.assertEqual(
            self.decide("write_sheet", outcome="verified_no_effect", retries_used=1)["next_action"],
            "alert",
        )
        self.assertEqual(
            self.decide("write_sheet", outcome="verified_no_effect", round_key=None)["category"],
            "unbound_round",
        )

    def test_mismatch_cannot_overwrite(self):
        d = self.decide("write_sheet", issue="mismatch", outcome="verified_no_effect")
        self.assertFalse(d["automatic_safe"])
        self.assertEqual(d["category"], "mismatch")

    def test_never_retry_ambiguous_generation(self):
        for stage in ("generate_text", "generate_cover"):
            d = self.decide(stage, http_status=503, outcome="unknown")
            self.assertFalse(d["automatic_safe"])
            self.assertEqual(d["next_action"], "alert")

    def test_only_confirmed_unsent_generation_can_retry(self):
        d = self.decide("generate_cover", issue="transport", outcome="not_sent")
        self.assertEqual(d["next_action"], "retry_stage")
        self.assertEqual(
            self.decide("generate_cover", issue="transport", outcome="not_sent", retries_used=2)["next_action"],
            "alert",
        )

    def test_format_repair_is_one_platform_and_one_try(self):
        d = self.decide("validate_text", platform="x", issue="invalid_format")
        self.assertEqual((d["next_action"], d["target"]), ("repair_platform", "x"))
        self.assertEqual(
            self.decide("validate_text", platform="x", issue="invalid_format", retries_used=1)["next_action"],
            "alert",
        )
        self.assertFalse(self.decide("validate_cover", issue="invalid_format")["automatic_safe"])

    def test_quota_does_not_auto_retry(self):
        d = self.decide("readback_sheet", http_status=429, issue="quota")
        self.assertFalse(d["automatic_safe"])
        self.assertEqual(d["category"], "quota")

    def test_unknown_event_does_not_echo_sensitive_fields(self):
        d = self.decide(
            stage="secret_OAUTH", completed_steps=["generate_text", "secret_payload"],
            body="private", issue="secret", platform="private",
        )
        self.assertEqual(d["next_action"], "inspect")
        self.assertEqual(d["completed_steps"], ["generate_text"])
        self.assertNotIn("secret", json.dumps(d))
        self.assertNotIn("private", json.dumps(d))
        self.assertFalse(d["automatic_safe"])

    def test_bad_round_or_date_fail_closed(self):
        for fields in (
            {"day": "2026-02-31"}, {"article_key": "private@example.com"},
            {"article_key": "manual", "round_key": None}, {"retries_used": True},
        ):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.decide(**fields)

    def test_cli_uses_no_side_effect_executor(self):
        command = [sys.executable, str(MODEL / "recovery_policy.py")]
        result = subprocess.run(
            command, input='{"day":"2026-12-19","article_key":"3188119","stage":"upload_cover","issue":"response_lost"}',
            text=True, capture_output=True, check=True,
        )
        self.assertEqual(json.loads(result.stdout)["next_action"], "reconcile")
        bad = subprocess.run(command, input="partial token secret", text=True, capture_output=True)
        self.assertEqual(bad.returncode, 2)
        self.assertNotIn("secret", bad.stdout + bad.stderr)


if __name__ == "__main__":
    unittest.main()

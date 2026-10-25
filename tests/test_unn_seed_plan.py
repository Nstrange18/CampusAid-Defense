"""Pure fictional-plan/fixture checks: no application or production database access."""
import importlib.util
from pathlib import Path
from decimal import Decimal
import unittest

spec = importlib.util.spec_from_file_location("unn_seed_plan", Path(__file__).resolve().parents[1] / "scripts/seed_unn_demo.py")
seed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seed)


class UNNSeedPlanTests(unittest.TestCase):
    def test_reserved_unique_fictional_emails(self):
        names = [r[0] for r in seed.STUDENTS] + seed.DONORS + seed.ADMINS
        emails = [seed.email(n) for n in names]
        self.assertEqual(len(set(emails)), 33)
        self.assertTrue(all(e.endswith(".unn-demo@example.com") for e in emails))

    def test_exact_contribution_totals_and_unique_references(self):
        rows = seed.donations_plan()
        self.assertEqual(len(rows), 40)
        self.assertEqual(len({r["reference"] for r in rows}), 40)
        for index in seed.PARTIAL | seed.FUNDED:
            target = Decimal(seed.REQUESTS[index][2])
            verified = sum((Decimal(r["amount"]) for r in rows if r["student"] == index and r["state"] == "verified"), Decimal(0))
            self.assertEqual(verified, target * (Decimal("0.45") if index in seed.PARTIAL else 1))
        self.assertTrue(all(Decimal(r["amount"]) > 0 for r in rows))

    def test_consent_and_private_text_not_diagnoses(self):
        self.assertFalse(seed.details(8)["public_consent"])
        self.assertEqual(len(seed.REQUESTS), 20)
        for i in range(20):
            values = seed.details(i)
            self.assertGreaterEqual(len(values["explanation"]), 20)
            self.assertGreaterEqual(len(values["public_story"]), 20)
            self.assertNotIn("student_account_number", values)
        self.assertTrue(seed.details(9)["custom_support"])

    def test_pdf_fixture_is_visibly_simulated_and_has_xref(self):
        pdf = seed.fixture_pdf("No actual institutional confirmation.")
        self.assertTrue(pdf.startswith(b"%PDF-1.4"))
        self.assertIn(b"SIMULATION ONLY", pdf)
        self.assertIn(b"NOT VALID EVIDENCE OR PAYMENT", pdf)
        self.assertIn(b"xref\n", pdf)
        offset = int(pdf.split(b"startxref\n")[1].splitlines()[0])
        self.assertEqual(pdf[offset:offset + 4], b"xref")

    def test_asgi_harness_preserves_auth_and_request_body(self):
        async def app(scope, receive, send):
            body = (await receive())["body"]
            self.assertIn((b"authorization", b"Bearer fictional"), scope["headers"])
            self.assertIn(b"support", body)
            await send({"type": "http.response.start", "status": 201,
                        "headers": [(b"content-type", b"application/json")]})
            await send({"type": "http.response.body", "body": b'{"ok":true}'})
        client = seed.LocalASGIClient(app)
        for options in ({"json": {"support": "fixture"}}, {"data": {"support": "fixture"}},
                        {"files": {"file": ("support.pdf", b"%PDF-fixture", "application/pdf")}}):
            response = client.request("POST", "/fixture", headers={"Authorization": "Bearer fictional"}, **options)
            self.assertEqual(response.status_code, 201)
            self.assertTrue(response.json()["ok"])
        with self.assertRaises(AssertionError):
            client.request("GET", "https://example.com")


if __name__ == "__main__":
    unittest.main()

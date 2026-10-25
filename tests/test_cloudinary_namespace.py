import io
import os
import unittest
from unittest.mock import patch

from fastapi import UploadFile
from starlette.datastructures import Headers

from backend import cloudinary_helper


class CloudinaryNamespaceTests(unittest.TestCase):
    def file(self):
        return UploadFile(
            io.BytesIO(b"%PDF-1.4 synthetic only"),
            filename="synthetic.pdf",
            headers=Headers({"content-type": "application/pdf"}),
        )

    def upload_result(self, public_id):
        return {
            "public_id": public_id,
            "resource_type": "raw",
            "format": "pdf",
            "version": 1,
            "secure_url": "https://example.invalid/synthetic",
        }

    def test_default_prefix_preserves_existing_folder_mode_and_security(self):
        with patch.dict(os.environ, {"STORAGE_BACKEND": "cloudinary"}, clear=False):
            os.environ.pop("CLOUDINARY_FOLDER_PREFIX", None)
            with patch.object(
                cloudinary_helper.cloudinary.uploader,
                "upload",
                return_value=self.upload_result(
                    "CampusAid/verification_documents/synthetic"
                ),
            ) as upload:
                asset = cloudinary_helper.upload_private_document(
                    self.file(), "verification_documents"
                )

        options = upload.call_args.kwargs
        self.assertEqual(options["folder"], "CampusAid/verification_documents")
        self.assertNotIn("asset_folder", options)
        self.assertNotIn("public_id_prefix", options)
        self.assertEqual(options["type"], "authenticated")
        self.assertEqual(options["resource_type"], "auto")
        self.assertFalse(options["use_filename"])
        self.assertTrue(options["unique_filename"])
        self.assertTrue(cloudinary_helper.cloudinary.config().secure)
        self.assertEqual(
            asset["storage_key"], "CampusAid/verification_documents/synthetic"
        )

    def test_custom_prefix_applies_to_public_and_private_uploads(self):
        results = [
            self.upload_result("CampusAid/demo/campaigns/synthetic"),
            self.upload_result(
                "CampusAid/demo/verification_documents/synthetic"
            ),
        ]
        with patch.dict(
            os.environ,
            {
                "STORAGE_BACKEND": "cloudinary",
                "CLOUDINARY_FOLDER_PREFIX": "CampusAid/demo",
            },
            clear=False,
        ):
            with patch.object(
                cloudinary_helper.cloudinary.uploader,
                "upload",
                side_effect=results,
            ) as upload:
                public_url = cloudinary_helper.upload_to_cloudinary(
                    self.file(), "campaigns"
                )
                private_asset = cloudinary_helper.upload_private_document(
                    self.file(), "verification_documents"
                )

        self.assertEqual(
            upload.call_args_list[0].kwargs["folder"], "CampusAid/demo/campaigns"
        )
        self.assertEqual(
            upload.call_args_list[1].kwargs["folder"],
            "CampusAid/demo/verification_documents",
        )
        self.assertEqual(public_url, "https://example.invalid/synthetic")
        self.assertEqual(
            private_asset["storage_key"],
            "CampusAid/demo/verification_documents/synthetic",
        )

    def test_legacy_download_uses_stored_public_id_without_new_prefix(self):
        legacy_key = "CampusAid/verification_documents/legacy-document"
        with patch.dict(
            os.environ,
            {
                "STORAGE_BACKEND": "cloudinary",
                "CLOUDINARY_FOLDER_PREFIX": "CampusAid/demo",
            },
            clear=False,
        ):
            with patch("time.time", return_value=1_000_000):
                with patch.object(
                    cloudinary_helper.cloudinary.utils,
                    "private_download_url",
                    return_value="https://example.invalid/signed",
                ) as signed_url:
                    url, expires_at = (
                        cloudinary_helper.create_private_download_url_from_fields(
                            legacy_key, "pdf", "raw", 300
                        )
                    )

        signed_url.assert_called_once_with(
            legacy_key,
            "pdf",
            resource_type="raw",
            type="authenticated",
            expires_at=1_000_300,
            attachment=False,
        )
        self.assertEqual(url, "https://example.invalid/signed")
        self.assertEqual(expires_at, 1_000_300)

    def test_unsafe_prefix_values_fail_before_upload(self):
        unsafe_values = (
            "",
            " CampusAid/demo",
            "/CampusAid/demo",
            "CampusAid/demo/",
            "CampusAid//demo",
            "CampusAid/../demo",
            "CampusAid\\demo",
            "CampusAid/v123",
            "CampusAid/demo?environment=online",
        )
        with patch.object(
            cloudinary_helper.cloudinary.uploader, "upload"
        ) as upload:
            for value in unsafe_values:
                with self.subTest(prefix=value):
                    with patch.dict(
                        os.environ,
                        {
                            "STORAGE_BACKEND": "cloudinary",
                            "CLOUDINARY_FOLDER_PREFIX": value,
                        },
                        clear=False,
                    ):
                        with self.assertRaises(RuntimeError):
                            cloudinary_helper.upload_private_document(
                                self.file(), "verification_documents"
                            )
        upload.assert_not_called()

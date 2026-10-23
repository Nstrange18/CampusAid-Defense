import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from fastapi import HTTPException,UploadFile
from starlette.datastructures import Headers
from backend import local_storage


class LocalStorageTests(unittest.TestCase):
    def setUp(self):
        self.scratch=Path(tempfile.mkdtemp(prefix="campusaid-stage1b-storage-"))
        self.env=patch.dict("os.environ",{"ENVIRONMENT":"development","STORAGE_BACKEND":"local","LOCAL_STORAGE_ROOT":str(self.scratch)})
        self.env.start()

    def tearDown(self):
        self.env.stop()

    def file(self,content=b"%PDF-1.4 synthetic only"):
        return UploadFile(io.BytesIO(content),filename="synthetic.pdf",headers=Headers({"content-type":"application/pdf"}))

    def test_private_file_round_trip_and_scoped_ticket(self):
        asset=local_storage.upload(self.file())
        self.assertEqual(local_storage.path_for(asset["storage_key"]).read_bytes(),b"%PDF-1.4 synthetic only")
        url,_=local_storage.download_ticket(asset["storage_key"],300)
        self.assertEqual(local_storage.ticket_key(url.rsplit("/",1)[1]),asset["storage_key"])

    def test_traversal_bad_content_and_expired_ticket_rejected(self):
        for value in ("../secret","local/../../secret","local/not-a-uuid.pdf"):
            with self.assertRaises(HTTPException): local_storage.path_for(value)
        with self.assertRaises(HTTPException): local_storage.upload(self.file(b"not a pdf"))
        asset=local_storage.upload(self.file())
        with patch.object(local_storage.time,"time",return_value=0):
            url,_=local_storage.download_ticket(asset["storage_key"],1)
        with self.assertRaises(HTTPException): local_storage.ticket_key(url.rsplit("/",1)[1])

    def test_failed_write_is_controlled_and_can_retry(self):
        with patch.object(Path,"open",side_effect=OSError("synthetic disk failure")):
            with self.assertRaises(HTTPException) as error: local_storage.upload(self.file())
            self.assertEqual(error.exception.status_code,503)
        self.assertTrue(local_storage.path_for(local_storage.upload(self.file())["storage_key"]).exists())

    def test_production_cannot_select_local_or_silently_fallback(self):
        with patch.dict("os.environ",{"ENVIRONMENT":"production"}):
            with self.assertRaises(RuntimeError): local_storage.storage_backend()
        from backend.cloudinary_helper import create_private_download_url_from_fields
        with self.assertRaises(HTTPException): create_private_download_url_from_fields("historical-cloud","pdf","raw")

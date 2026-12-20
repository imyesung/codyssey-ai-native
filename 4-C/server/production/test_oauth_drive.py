import io
import unittest
import ssl
from unittest.mock import patch
from urllib.error import HTTPError,URLError
from urllib.parse import parse_qs,urlsplit
from google_writer import WriterError
from oauth_drive import OAuth,SCOPE

class OAuthDiagnostics(unittest.TestCase):
    def setUp(self):
        self.time=1000
        self.client=OAuth('123456-example.apps.googleusercontent.com','example-secret','https://example.onrender.com',clock=lambda:self.time)
        url,self.nonce=self.client.start()
        self.state=parse_qs(urlsplit(url).query)['state'][0]

    def test_browser_binding_cannot_be_skipped(self):
        with patch('oauth_drive.build_opener') as client:
            with self.assertRaisesRegex(WriterError,'oauth_browser_mismatch'):
                self.client.exchange(self.state,'example-code','different')
            client.assert_not_called()

    def test_expiry_cannot_be_skipped(self):
        self.time=1600
        with self.assertRaisesRegex(WriterError,'oauth_session_expired'):
            self.client.exchange(self.state,'example-code',self.nonce)

    def test_google_error_drops_raw_detail(self):
        with patch('oauth_drive.build_opener') as client:
            client.return_value.open.side_effect=HTTPError('https://oauth2.googleapis.com/token',400,'Bad Request',{},io.BytesIO(b'{"error":"invalid_grant","error_description":"sensitive example"}'))
            with self.assertRaisesRegex(WriterError,'^oauth_google_invalid_grant$'):
                self.client.exchange(self.state,'example-code',self.nonce)
        with self.assertRaisesRegex(WriterError,'oauth_session_missing'):
            self.client.exchange(self.state,'example-code',self.nonce)

    def test_tls_error_has_no_raw_detail(self):
        with patch('oauth_drive.build_opener') as client:
            client.return_value.open.side_effect=URLError(ssl.SSLCertVerificationError('private response'))
            with self.assertRaisesRegex(WriterError,'^oauth_google_tls_trust$'):
                self.client.exchange(self.state,'example-code',self.nonce)

    def test_only_one_scope_and_no_refresh(self):
        payload='{"token_type":"Bearer","scope":"'+SCOPE+'","access_token":"example-access","expires_in":3599}'
        with patch('oauth_drive.build_opener') as client:
            client.return_value.open.return_value.__enter__.return_value.read.return_value=payload.encode()
            self.client.exchange(self.state,'example-code',self.nonce)
        self.assertEqual(self.client.token(),'example-access')
        for modified in [payload.replace(SCOPE,SCOPE+' wider'),payload[:-1]+',"refresh_token":"do-not-accept"}']:
            url,nonce=self.client.start()
            with patch('oauth_drive.build_opener') as client:
                client.return_value.open.return_value.__enter__.return_value.read.return_value=modified.encode()
                with self.assertRaisesRegex(WriterError,'oauth_scope_policy'):
                    self.client.exchange(parse_qs(urlsplit(url).query)['state'][0],'example-code',nonce)

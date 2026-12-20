import io, unittest
from urllib.error import HTTPError
from unittest.mock import patch
from node_model import NodeModel
from pipeline import Blocked, Quota

class ProviderDiagnostics(unittest.TestCase):
    def setUp(self):
        self.model=NodeModel(18880,'1'*64)
        self.row={'title':'example','body':'example'}

    def simulate(self,status,body):
        return HTTPError('http://127.0.0.1/example',status,'error',{},io.BytesIO(body))

    def test_stopped_reason_does_not_include_response_detail(self):
        with patch('node_model.build_opener') as opener:
            opener.return_value.open.side_effect=self.simulate(502,b'{"error":"manuscript_format","raw":"private example"}')
            with self.assertRaisesRegex(Blocked,'^provider_text_manuscript_format$'):
                self.model.write(self.row,'2'*48+':text')

    def test_quota_stops_separately(self):
        with patch('node_model.build_opener') as opener:
            opener.return_value.open.side_effect=self.simulate(429,b'{"error":"quota"}')
            with self.assertRaises(Quota):
                self.model.write(self.row,'2'*48+':text')

"""One evaluation-window Google grant. No refresh token is requested or persisted."""
import base64, hashlib, hmac, json, secrets, time, threading, re, ssl, socket
from urllib.request import Request,build_opener
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError
from google_writer import NoRedirect,WriterError
SCOPE='https://www.googleapis.com/auth/drive.file'
CONSENT_TTL=600
class OAuth:
    def __init__(self,client,client_secret,public_origin,clock=time.time):
        if not re.fullmatch(r'[0-9]+-[a-zA-Z0-9_-]+\.apps\.googleusercontent\.com',client):
            raise WriterError('oauth_client_id')
        if not client_secret or not re.fullmatch(r'https://[a-z0-9-]+\.onrender\.com',public_origin):
            raise WriterError('oauth_settings')
        self.client,self.secret,self.redirect,self.clock=client,client_secret,public_origin+'/owner/google/callback',clock
        self.lock=threading.Lock(); self.state=None; self.grant=None
    def start(self):
        state=secrets.token_urlsafe(32); verifier=secrets.token_urlsafe(64)
        challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
        browser_nonce=secrets.token_urlsafe(32)
        with self.lock:self.state=(state,verifier,self.clock()+CONSENT_TTL,browser_nonce)
        return 'https://accounts.google.com/o/oauth2/v2/auth?'+urlencode(dict(
          client_id=self.client,redirect_uri=self.redirect,response_type='code',scope=SCOPE,
          include_granted_scopes='false',access_type='online',state=state,
          code_challenge=challenge,code_challenge_method='S256')), browser_nonce
    def exchange(self,state,code,browser_nonce):
        with self.lock:
            values=self.state
            if not values:raise WriterError('oauth_session_missing')
            if not all(isinstance(x,str) and x.isascii() for x in (state,code,browser_nonce)) or not 0<len(code)<=2048:
                raise WriterError('oauth_callback_invalid')
            if values[2]<=self.clock():raise WriterError('oauth_session_expired')
            if not hmac.compare_digest(values[0],state):raise WriterError('oauth_state_mismatch')
            if not hmac.compare_digest(values[3],browser_nonce):raise WriterError('oauth_browser_mismatch')
            self.state=None
        payload=urlencode(dict(code=code,client_id=self.client,client_secret=self.secret,
           redirect_uri=self.redirect,grant_type='authorization_code',code_verifier=values[1])).encode()
        try:
            with build_opener(NoRedirect()).open(Request('https://oauth2.googleapis.com/token',data=payload,
                       headers={'Content-Type':'application/x-www-form-urlencoded'}),timeout=15) as res:
                parsed=json.loads(res.read(14000))
        except HTTPError as exc:
            try:
                with exc: detail=json.loads(exc.read(4096))
                reason=detail.get('error') if isinstance(detail,dict) else None
            except (ValueError,OSError):reason=None
            if reason not in ('invalid_grant','invalid_client','unauthorized_client','redirect_uri_mismatch'):
                reason='request_rejected'
            raise WriterError('oauth_google_'+reason) from None
        except (URLError,OSError) as exc:
            cause=exc.reason if isinstance(exc,URLError) else exc
            if isinstance(cause,ssl.SSLCertVerificationError):tag='tls_trust'
            elif isinstance(cause,ssl.SSLError):tag='tls_handshake'
            elif isinstance(cause,socket.gaierror):tag='dns'
            elif isinstance(cause,TimeoutError):tag='timeout'
            else:tag='transport'
            raise WriterError('oauth_google_'+tag) from None
        except (ValueError,UnicodeError):raise WriterError('oauth_google_response') from None
        if not isinstance(parsed,dict):raise WriterError('oauth_google_response')
        if parsed.get('token_type')!='Bearer' or (not isinstance(parsed.get('scope'),str) or parsed['scope'].split()!=[SCOPE]) or 'refresh_token' in parsed:
            raise WriterError('oauth_scope_policy')
        token,ttl=parsed.get('access_token'),parsed.get('expires_in')
        if not isinstance(token,str) or not isinstance(ttl,int) or not 60<ttl<=3600: raise WriterError('oauth_token')
        with self.lock:self.grant=(token,self.clock()+ttl-60)
    def token(self):
        with self.lock:
            if not self.grant or self.clock()>=self.grant[1]:raise WriterError('oauth_approval_needed')
            return self.grant[0]

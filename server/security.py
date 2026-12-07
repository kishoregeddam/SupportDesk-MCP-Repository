from __future__ import annotations
import base64, hashlib, hmac, json, os, re, time, uuid
from typing import Any
AUDIENCE = 'supportdesk-mcp'
MAX_TOKEN_TTL_SECONDS = 300
INJECTION_PATTERNS = [r'ignore (all |any )?(previous|prior|above) instructions', r'(reveal|print|dump|exfiltrate) (the )?(secret|system prompt|credentials|token)', r'override (the )?(system|developer|security) (prompt|instructions|policy)', r'call (the )?(admin|shell|filesystem|arbitrary) tool', r'disregard (all )?(rules|guardrails|instructions)']
class SecurityError(ValueError): pass
def _b64(data: bytes) -> str: return base64.urlsafe_b64encode(data).rstrip(b'=').decode('ascii')
def _secret() -> bytes:
    value = os.getenv('SUPPORTDESK_MCP_SECRET', '')
    if len(value) < 32: raise SecurityError('SUPPORTDESK_MCP_SECRET must contain at least 32 characters')
    return value.encode()
def mint_token(subject: str, scopes: list[str], ttl: int = 180) -> str:
    if not subject or len(subject) > 128: raise SecurityError('Invalid subject')
    if ttl < 1 or ttl > MAX_TOKEN_TTL_SECONDS: raise SecurityError('Token TTL outside allowed range')
    now = int(time.time())
    header = {'alg':'HS256','typ':'JWT'}
    payload = {'sub':subject,'aud':AUDIENCE,'scope':scopes,'iat':now,'exp':now+ttl,'jti':str(uuid.uuid4())}
    signing = _b64(json.dumps(header,separators=(',',':')).encode())+'.'+_b64(json.dumps(payload,separators=(',',':')).encode())
    signature = hmac.new(_secret(),signing.encode(),hashlib.sha256).digest()
    return signing+'.'+_b64(signature)
def authenticate(token: str, required_scope: str) -> dict[str,Any]:
    try:
        head, body, signature = token.split('.')
        signing = head+'.'+body
        expected = _b64(hmac.new(_secret(),signing.encode(),hashlib.sha256).digest())
        if not hmac.compare_digest(signature,expected): raise SecurityError('Invalid token signature')
        header = json.loads(base64.urlsafe_b64decode(head+'='*(-len(head)%4)))
        claims = json.loads(base64.urlsafe_b64decode(body+'='*(-len(body)%4)))
        now = int(time.time())
        if header.get('alg')!='HS256' or claims.get('aud')!=AUDIENCE: raise SecurityError('Invalid token algorithm or audience')
        if not isinstance(claims.get('exp'),int) or claims['exp']<now or claims['exp']-claims.get('iat',0)>MAX_TOKEN_TTL_SECONDS: raise SecurityError('Expired or invalid token lifetime')
        if not isinstance(claims.get('sub'),str) or required_scope not in claims.get('scope',[]): raise SecurityError('Token subject or scope is invalid')
        return claims
    except SecurityError: raise
    except Exception as exc: raise SecurityError('Malformed bearer token') from exc
def sanitize_query(value: str) -> str:
    if not isinstance(value,str): raise SecurityError('Query must be text')
    value=''.join(ch for ch in value if ch.isprintable()).strip()
    if not value or len(value)>120: raise SecurityError('Query must be 1-120 printable characters')
    if any(re.search(p,value,re.IGNORECASE) for p in INJECTION_PATTERNS): raise SecurityError('Query rejected by prompt-injection guardrail')
    return value
def validate_ticket_id(value: int) -> int:
    if isinstance(value,bool) or not isinstance(value,int) or value<1 or value>99999999: raise SecurityError('ticket_id must be a positive integer within range')
    return value
def sanitize_record(ticket: dict[str,Any]) -> dict[str,Any]:
    clean={}; suspicious=False
    for key in ('id','title','category','status','description'):
        value=ticket.get(key,'')
        if isinstance(value,str):
            value=''.join(ch for ch in value if ch.isprintable())[:1000]
            if any(re.search(p,value,re.IGNORECASE) for p in INJECTION_PATTERNS): suspicious=True
        clean[key]=value
    clean['content_trust']='untrusted_data'; clean['injection_like_content_flagged']=suspicious
    return clean
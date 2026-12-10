import secrets
import hashlib
from db.redis_client import redis_client

_TTL_SECONDS=900

def _key(name,key_search:any) -> str:
    return f"pwd_reset:{name}:{key_search}"

async def service_get_token_secret(user_id:int):
    
    token_user:str=secrets.token_urlsafe(32)

    obj_user_hash=hashlib.sha256(token_user.encode("utf-8"))
    token_user_hash:str=obj_user_hash.hexdigest()

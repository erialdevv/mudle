from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from db.config import HashConfig
import re

ph = PasswordHasher(time_cost=HashConfig.time_cost, memory_cost=HashConfig.memory_cost, parallelism=HashConfig.parallelism)

#"^$" asegura que se valide todo el texto de principio a fin
#(?=.*[A-ZÁÉÍÓÚÜÑ]) almenos un caracter en mayuscula
#(?=.*[a-záéíóúüñ]) almenos un caracter en minuscula
#(?=.*\d)    almenos un numero
#(?=.*[!@#$%^&*()\-_=+\[\]{}|;:,.<>?]) almenos un caracter especial
#.{8,128}
PATTERN = r"^(?=.*[A-ZÁÉÍÓÚÜÑ])(?=.*[a-záéíóúüñ])(?=.*\d)(?=.*[!@#$%^&*()\-_=+\[\]{}|;:,.<>?]).{8,128}$"



def validate_pattern(password:str)->str:
    return bool(re.match(PATTERN,password))
         
def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(password: str, db_hash: str) -> dict:
    try:
        ph.verify(db_hash, password)
        return {
            "status": True,
            "msg": "Password verified successfully."
        }
    except VerifyMismatchError:
        return {
            "status": False,
            "msg": "Incorrect password or user."
        }
    except Exception:
        return {
            "status": False,
            "msg": "Authentication error."
        }

def core_hash_token_secret(token:str):
    return ph.hash(token)
import os
import json
import urllib.request
from jose import jwt
from fastapi import HTTPException

# Load Auth0 Config
AUTH0_DOMAIN = os.getenv("AUTH0_DOMAIN")
AUTH0_AUDIENCE = os.getenv("AUTH0_AUDIENCE")
ALGORITHMS = ["RS256"]

class VerifyToken:
    """
    Verifies the Auth0 Access Token (RS256).
    """
    def __init__(self, token):
        self.token = token
        self.jwks_url = f"https://{AUTH0_DOMAIN}/.well-known/jwks.json"
        self.issuer = f"https://{AUTH0_DOMAIN}/"

    def verify(self):
        # 1. Fetch JWKS (Public Keys)
        try:
            with urllib.request.urlopen(self.jwks_url) as response:
                jwks = json.loads(response.read())
        except Exception as e:
            print(f"Failed to fetch JWKS: {e}")
            raise HTTPException(status_code=500, detail="Auth configuration error")

        # 2. Get Header from Token
        try:
            unverified_header = jwt.get_unverified_header(self.token)
        except jwt.JWTError:
            raise HTTPException(status_code=401, detail="Invalid token header")

        # 3. Find Matching Key
        rsa_key = {}
        if "kid" not in unverified_header:
             raise HTTPException(status_code=401, detail="Invalid token header (missing kid)")

        for key in jwks["keys"]:
            if key["kid"] == unverified_header["kid"]:
                rsa_key = {
                    "kty": key["kty"],
                    "kid": key["kid"],
                    "use": key["use"],
                    "n": key["n"],
                    "e": key["e"]
                }
                break
        
        if not rsa_key:
            raise HTTPException(status_code=401, detail="Invalid token signature (key not found)")

        # 4. Decode & Verify
        try:
            payload = jwt.decode(
                self.token,
                rsa_key,
                algorithms=ALGORITHMS,
                audience=AUTH0_AUDIENCE,
                issuer=self.issuer
            )
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token is expired")
        except jwt.JWTClaimsError:
            raise HTTPException(status_code=401, detail="Incorrect claims (audience/issuer)")
        except Exception as e:
            raise HTTPException(status_code=401, detail="Unable to parse authentication token")

        return payload

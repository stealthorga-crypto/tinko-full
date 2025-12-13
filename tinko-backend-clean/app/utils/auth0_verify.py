import os
import json
import urllib.request
from jose import jwt
from fastapi import HTTPException

# Load Auth0 Config
AUTH0_DOMAIN = os.getenv("AUTH0_DOMAIN")
AUTH0_AUDIENCE = os.getenv("AUTH0_AUDIENCE")
# Add Client ID to allowed audiences to support ID Tokens from frontend
VALID_AUDIENCES = [AUTH0_AUDIENCE, "mwXrWjQ75jsqOQLxiTgESqLBhAU4yMS0"]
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
        # 1. Fetch JWKS (Public Keys) - With Caching
        jwks = self._get_jwks()

        # 2. Get Header from Token
        try:
            unverified_header = jwt.get_unverified_header(self.token)
        except jwt.JWTError:
            raise HTTPException(status_code=401, detail="Invalid token header")

        # 3. Find Matching Key
        rsa_key = self._find_rsa_key(jwks, unverified_header)

        # Retry logic: If key not found, maybe cache is stale? Refresh and try once more.
        if not rsa_key:
             print("Key not found in cached JWKS, refreshing...")
             self._get_jwks(force_refresh=True)
             jwks = self._get_jwks()
             rsa_key = self._find_rsa_key(jwks, unverified_header)
        
        if not rsa_key:
            raise HTTPException(status_code=401, detail="Invalid token signature (key not found)")

        # 4. Decode & Verify
        try:
            payload = jwt.decode(
                self.token,
                rsa_key,
                algorithms=ALGORITHMS,
                algorithms=ALGORITHMS,
                audience=VALID_AUDIENCES,
                issuer=self.issuer
            )
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token is expired")
        except jwt.JWTClaimsError:
            raise HTTPException(status_code=401, detail="Incorrect claims (audience/issuer)")
        except Exception as e:
            raise HTTPException(status_code=401, detail="Unable to parse authentication token")

        return payload

    # --- Cache Logic ---
    _jwks_cache = None

    def _get_jwks(self, force_refresh=False):
        if VerifyToken._jwks_cache and not force_refresh:
            return VerifyToken._jwks_cache
        
        try:
            # print("Fetching JWKS from Auth0...")
            with urllib.request.urlopen(self.jwks_url) as response:
                VerifyToken._jwks_cache = json.loads(response.read())
            return VerifyToken._jwks_cache
        except Exception as e:
            print(f"Failed to fetch JWKS: {e}")
            # If fetch fails but we have stale cache, return it as hail mary? 
            # No, security risk if revoked. 
            if VerifyToken._jwks_cache:
                 return VerifyToken._jwks_cache
            raise HTTPException(status_code=500, detail="Auth configuration error")

    def _find_rsa_key(self, jwks, unverified_header):
        if "kid" not in unverified_header:
             return None
             
        for key in jwks["keys"]:
            if key["kid"] == unverified_header["kid"]:
                return {
                    "kty": key["kty"],
                    "kid": key["kid"],
                    "use": key["use"],
                    "n": key["n"],
                    "e": key["e"]
                }
        return None

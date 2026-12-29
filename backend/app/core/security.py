
import os
from dotenv import load_dotenv
import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

load_dotenv()

security_scheme = HTTPBearer(auto_error=False)


def get_current_candidate_id(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme)
):
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    secret = os.getenv("JWT_SECRET_KEY")
    algorithm = os.getenv("JWT_ALGORITHM", "HS256")

    if not secret:
        raise HTTPException(
            status_code=500,
            detail="Authentication service is not configured"
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            secret,
            algorithms=[algorithm],
            issuer=os.getenv(
                "JWT_ISSUER",
                "intelliglobe-candidate-agent"
            ),
            audience=os.getenv(
                "JWT_AUDIENCE",
                "intelliglobe-candidates"
            ),
            options={
                "require": ["exp", "iat", "sub", "iss", "aud"]
            }
        )

        candidate_id = payload.get("sub")

        if not isinstance(candidate_id, str) or not candidate_id.strip():
            raise jwt.InvalidTokenError("Invalid subject")

        return candidate_id

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="Token expired. Please authenticate again."
        )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

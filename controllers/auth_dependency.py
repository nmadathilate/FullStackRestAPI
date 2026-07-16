from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from services.auth_service import AuthService
from services.user_service import UserService

# One shared user/auth service pair for the dependency.
user_service = UserService()
auth_service = AuthService(user_service)

# Tells FastAPI to read the "Authorization: Bearer <token>" header and hands us
# the raw credentials. A missing/malformed header auto-returns 403 before our code runs.
bearer_scheme = HTTPBearer()


# Turns an incoming bearer token into the real user document. Any route that
# depends on this can trust WHO is calling instead of believing the request body.
def get_current_user(creds: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    payload = auth_service.decode_token(creds.credentials)
    if payload is None or "sub" not in payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    # The login route stores the id in "sub", so look the user up by it.
    user = user_service.get_user_by_id(int(payload["sub"]))
    if user is None:
        raise HTTPException(status_code=401, detail="User no longer exists")
    return user

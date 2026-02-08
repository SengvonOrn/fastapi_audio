# from fastapi import FastAPI, APIRouter, Depends, HTTPException
# import jwt
# from fastapi import Header
# def auth_middleware(x_auth_token = Header()): 
#     try:
#         if not x_auth_token:
#             raise HTTPException(401, "Not auth token, access denied")
#         verified_token = jwt.decode(x_auth_token, "password_key", ["HS256"])
#         if not verified_token:
#             raise HTTPException(401, "Token verification failed, authorization")
#         uid = verified_token.get("id")
#         return {'uid': uid, 'token': x_auth_token}

#     except:
#         raise HTTPException(401, "Token is not valid, authorization faile")

# app/middleware/auth_middleware.py

from fastapi import Header, HTTPException
import jwt

async def auth_middleware(x_auth_token: str = Header()):
    """
    Verify JWT token from x_auth_token header
    
    Header format:
    x-auth-token: your_jwt_token_here
    """
    try:
        if not x_auth_token:
            raise HTTPException(
                status_code=401,
                detail="Not auth token, access denied"
            )
        
        # Decode token
        verified_token = jwt.decode(
            x_auth_token,
            "password_key",
            algorithms=["HS256"]
        )
        
        if not verified_token:
            raise HTTPException(
                status_code=401,
                detail="Token verification failed, authorization"
            )
        
        uid = verified_token.get("id")
        
        return {
            'uid': uid,
            'token': x_auth_token
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=401,
            detail=f"Token is not valid, authorization failed: {str(e)}"
        )
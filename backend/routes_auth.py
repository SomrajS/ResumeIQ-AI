
import psycopg

from fastapi import (
    APIRouter,
    HTTPException,
    Depends,
    Request
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from pydantic import (
    BaseModel,
    EmailStr,
    Field
)

from auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

from database import (
    create_user,
    get_user_by_email,
    get_user_by_id
)

from rate_limiter import limiter


# =====================================
# INITIALIZE AUTHENTICATION ROUTER
# =====================================

router = APIRouter(
    tags=["Authentication"]
)

security = HTTPBearer(
    auto_error=False
)


# =====================================
# REGISTRATION REQUEST MODEL
# =====================================

class RegisterRequest(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )


# =====================================
# LOGIN REQUEST MODEL
# =====================================

class LoginRequest(BaseModel):

    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=128
    )


# =====================================
# USER REGISTRATION API
# =====================================

@router.post("/register", status_code=201)
@limiter.limit("3/minute")
def register(
    request: Request,
    data: RegisterRequest
):

    full_name = data.full_name.strip()

    email = data.email.lower()

    if len(full_name) < 2:

        raise HTTPException(
            status_code=400,
            detail="Please enter a valid full name."
        )

    if get_user_by_email(email):

        raise HTTPException(
            status_code=409,
            detail="Email is already registered."
        )

    hashed_password = hash_password(
        data.password
    )

    try:

        user_id = create_user(
            full_name,
            email,
            hashed_password
        )

    except psycopg.errors.UniqueViolation:

        raise HTTPException(
            status_code=409,
            detail="Email is already registered."
        )

    return {
        "message": "Account created successfully!",
        "user": get_user_by_id(user_id),
        "status": "success"
    }


# =====================================
# USER LOGIN API
# =====================================

@router.post("/login")
@limiter.limit("5/minute")
def login(
    request: Request,
    data: LoginRequest
):

    user = get_user_by_email(
        data.email.lower()
    )

    if not user or not verify_password(
        data.password,
        user["password_hash"]
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    access_token = create_access_token(
        user["id"]
    )

    return {
        "message": "Login successful!",
        "access_token": access_token,
        "token_type": "bearer",
        "user": get_user_by_id(user["id"]),
        "status": "success"
    }


# =====================================
# VERIFY CURRENT AUTHENTICATED USER
# =====================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        security
    )
):

    if credentials is None:

        raise HTTPException(
            status_code=401,
            detail="Authentication required.",
            headers={
                "WWW-Authenticate": "Bearer"
            }
        )

    user_id = decode_access_token(
        credentials.credentials
    )

    if user_id is None:

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token.",
            headers={
                "WWW-Authenticate": "Bearer"
            }
        )

    user = get_user_by_id(user_id)

    if user is None:

        raise HTTPException(
            status_code=401,
            detail="User not found."
        )

    return user


# =====================================
# GET CURRENT USER PROFILE
# =====================================

@router.get("/me")
@limiter.limit("30/minute")
def current_user(
    request: Request,
    user: dict = Depends(get_current_user)
):

    return {
        "user": user,
        "status": "success"
    }


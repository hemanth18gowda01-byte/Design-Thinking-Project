from fastapi import APIRouter, Header, HTTPException, status, Depends
from datetime import timedelta
from app.models.schemas import UserCreate, UserLogin, UserResponse
from app.database import db
from app.utils.security import security

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/register", response_model=dict)
async def register(user_data: UserCreate):
    """Register a new user"""
    try:
        with db.get_cursor() as cursor:
            # Check if username exists
            check_query = "SELECT id FROM users WHERE username = %s OR email = %s"
            cursor.execute(check_query, (user_data.username, user_data.email))
            
            if cursor.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username or email already exists"
                )
            
            # Hash password
            hashed_password = security.hash_password(user_data.password)
            
            # Insert new user
            insert_query = """
                INSERT INTO users (username, email, password_hash, user_type, is_active)
                VALUES (%s, %s, %s, %s, TRUE)
            """
            cursor.execute(insert_query, (
                user_data.username,
                user_data.email,
                hashed_password,
                user_data.user_type
            ))
            
            user_id = cursor.lastrowid
            
            return {
                "success": True,
                "message": "User registered successfully",
                "user_id": user_id,
                "username": user_data.username
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.post("/login")
async def login(credentials: UserLogin):
    """Login user and return JWT token"""
    try:
        with db.get_cursor() as cursor:
            # Get user
            query = """
                SELECT id, username, email, password_hash, user_type, is_active
                FROM users
                WHERE username = %s OR email = %s
            """
            cursor.execute(query, (credentials.username, credentials.username))
            user = cursor.fetchone()
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials"
                )
            
            if not user['is_active']:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User account is inactive"
                )
            
            # Verify password
            if not security.verify_password(credentials.password, user['password_hash']):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials"
                )
            
            # Create access token
            access_token_expires = timedelta(minutes=30)
            token_data = {
                "sub": str(user['id']),
                "username": user['username'],
                "user_type": user['user_type']
            }
            access_token = security.create_access_token(
                data=token_data,
                expires_delta=access_token_expires
            )
            
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "user_id": user['id'],
                "username": user['username'],
                "email": user['email'],
                "user_type": user['user_type']
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.post("/logout")
async def logout():
    """Logout user (token invalidation handled by frontend)"""
    return {"message": "Logged out successfully"}

@router.get("/me")
async def get_current_user(authorization: str = Header(default=None), token: str = None):
    """Get current user info"""
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1]

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No token provided"
        )
    
    try:
        payload = security.decode_token(token)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        user_id = int(payload['sub'])
        
        with db.get_cursor() as cursor:
            query = "SELECT id, username, email, user_type FROM users WHERE id = %s"
            cursor.execute(query, (user_id,))
            user = cursor.fetchone()
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            return user
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

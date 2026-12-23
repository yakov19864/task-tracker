from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHash
from app.config import settings

# Инициализируем хешер Argon2id (рекомендованный стандарт безопасности)
ph = PasswordHasher()

def hash_password(password: str) -> str:
    """Хеширует пароль с помощью Argon2id."""
    return ph.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяет пароль против хеша."""
    try:
        # verify возвращает True, если пароль совпадает
        # Если не совпадает или хеш битый, выбрасывается исключение
        ph.verify(hashed_password, plain_password)
        
        # Опционально: проверяем, нужно ли перехешировать (если параметры изменились)
        if ph.check_needs_rehash(hashed_password):
            pass # В реальном проекте здесь можно обновить хеш в БД
        return True
    except (VerifyMismatchError, InvalidHash):
        return False

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Создает JWT access token."""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[dict]:
    """Проверяет JWT токен и возвращает payload."""
    try:
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

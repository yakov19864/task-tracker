from fastapi import APIRouter, Depends
from app.models.user import User
from app.schemas.user import UserResponse
from app.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """
    Получение профиля текущего пользователя.
    
    - Требует валидный JWT токен в заголовке Authorization
    - Возвращает данные пользователя (без пароля)
    - Возвращает 401 при отсутствии или невалидности токена
    """
    return current_user

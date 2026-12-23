import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    """Тест 1: Успешная регистрация."""
    response = await client.post(
        "/auth/register",
        json={"email": "test1@example.com", "password": "StrongPass123!"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test1@example.com"
    assert "id" in data
    assert "created_at" in data
    # Пароль не должен возвращаться
    assert "password" not in data
    assert "password_hash" not in data

@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    """Тест 2: Повторная регистрация с тем же email."""
    # Сначала регистрируем пользователя
    await client.post(
        "/auth/register",
        json={"email": "duplicate@example.com", "password": "StrongPass123!"}
    )
    
    # Пытаемся зарегистрировать снова с тем же email
    response = await client.post(
        "/auth/register",
        json={"email": "duplicate@example.com", "password": "AnotherPass456!"}
    )
    assert response.status_code == 409
    assert "already registered" in response.json()["detail"].lower()

@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    """Тест 3: Успешный вход."""
    # Регистрируем пользователя
    await client.post(
        "/auth/register",
        json={"email": "login@example.com", "password": "StrongPass123!"}
    )
    
    # Входим
    response = await client.post(
        "/auth/login",
        json={"email": "login@example.com", "password": "StrongPass123!"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    
    # Проверяем, что токен работает
    token = data["access_token"]
    me_response = await client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "login@example.com"

@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    """Тест 4: Неверный пароль при входе."""
    # Регистрируем пользователя
    await client.post(
        "/auth/register",
        json={"email": "wrongpass@example.com", "password": "StrongPass123!"}
    )
    
    # Пытаемся войти с неверным паролем
    response = await client.post(
        "/auth/login",
        json={"email": "wrongpass@example.com", "password": "WrongPassword!"}
    )
    assert response.status_code == 401
    assert "incorrect" in response.json()["detail"].lower()

@pytest.mark.asyncio
async def test_protected_route_no_token(client: AsyncClient):
    """Тест 5: Доступ к защищенному маршруту без токена."""
    response = await client.get("/users/me")
    assert response.status_code == 401 or response.status_code == 403

@pytest.mark.asyncio
async def test_protected_route_invalid_token(client: AsyncClient):
    """Тест 6: Доступ с поврежденным или просроченным токеном."""
    # Невалидный токен
    response = await client.get(
        "/users/me",
        headers={"Authorization": "Bearer invalid_token_here"}
    )
    assert response.status_code == 401
    
    # Токен с битой подписью
    response = await client.get(
        "/users/me",
        headers={"Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U"}
    )
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_crud_own_tasks(client: AsyncClient):
    """Тест 7: CRUD собственных задач."""
    # Регистрируем и входим
    await client.post(
        "/auth/register",
        json={"email": "crud@example.com", "password": "StrongPass123!"}
    )
    login_response = await client.post(
        "/auth/login",
        json={"email": "crud@example.com", "password": "StrongPass123!"}
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # CREATE: Создаем задачу
    create_response = await client.post(
        "/tasks",
        json={"title": "Test Task", "description": "Test Description", "status": "new"},
        headers=headers
    )
    assert create_response.status_code == 201
    task_id = create_response.json()["id"]
    
    # READ: Получаем список задач
    list_response = await client.get("/tasks", headers=headers)
    assert list_response.status_code == 200
    tasks = list_response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Test Task"
    
    # READ: Получаем одну задачу
    get_response = await client.get(f"/tasks/{task_id}", headers=headers)
    assert get_response.status_code == 200
    assert get_response.json()["title"] == "Test Task"
    
    # UPDATE: Обновляем задачу
    update_response = await client.patch(
        f"/tasks/{task_id}",
        json={"title": "Updated Task", "status": "in_progress"},
        headers=headers
    )
    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Updated Task"
    assert update_response.json()["status"] == "in_progress"
    
    # DELETE: Удаляем задачу
    delete_response = await client.delete(f"/tasks/{task_id}", headers=headers)
    assert delete_response.status_code == 204
    
    # Проверяем, что задача удалена
    get_deleted_response = await client.get(f"/tasks/{task_id}", headers=headers)
    assert get_deleted_response.status_code == 404

@pytest.mark.asyncio
async def test_isolation_between_users(client: AsyncClient):
    """Тест 8: Изоляция данных между пользователями."""
    # Регистрируем пользователя A
    await client.post(
        "/auth/register",
        json={"email": "userA@example.com", "password": "StrongPass123!"}
    )
    login_a = await client.post(
        "/auth/login",
        json={"email": "userA@example.com", "password": "StrongPass123!"}
    )
    token_a = login_a.json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}
    
    # Регистрируем пользователя B
    await client.post(
        "/auth/register",
        json={"email": "userB@example.com", "password": "StrongPass123!"}
    )
    login_b = await client.post(
        "/auth/login",
        json={"email": "userB@example.com", "password": "StrongPass123!"}
    )
    token_b = login_b.json()["access_token"]
    headers_b = {"Authorization": f"Bearer {token_b}"}
    
    # Пользователь A создает задачу
    create_response = await client.post(
        "/tasks",
        json={"title": "User A Task", "status": "new"},
        headers=headers_a
    )
    assert create_response.status_code == 201
    task_id = create_response.json()["id"]
    
    # Пользователь B пытается получить задачу пользователя A
    get_response = await client.get(f"/tasks/{task_id}", headers=headers_b)
    assert get_response.status_code == 404  # Должен получить 404, как будто задачи не существует
    
    # Пользователь B пытается обновить задачу пользователя A
    update_response = await client.patch(
        f"/tasks/{task_id}",
        json={"title": "Hacked!"},
        headers=headers_b
    )
    assert update_response.status_code == 404
    
    # Пользователь B пытается удалить задачу пользователя A
    delete_response = await client.delete(f"/tasks/{task_id}", headers=headers_b)
    assert delete_response.status_code == 404
    
    # Пользователь B не видит задач пользователя A в списке
    list_response = await client.get("/tasks", headers=headers_b)
    assert list_response.status_code == 200
    assert len(list_response.json()) == 0
    
    # Пользователь A видит свою задачу
    list_response_a = await client.get("/tasks", headers=headers_a)
    assert list_response_a.status_code == 200
    assert len(list_response_a.json()) == 1

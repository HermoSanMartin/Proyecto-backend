def test_perfil_sin_token_rechaza_acceso(client):
    respuesta = client.get("/api/v1/auth/me")
    assert respuesta.status_code in (401, 403)
    assert "error" in respuesta.json()


def test_perfil_con_bearer_invalido_devuelve_401(client):
    respuesta = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer token.jwt.invalido"},
    )
    assert respuesta.status_code == 401
    assert respuesta.json()["error"]["code"] == "UNAUTHORIZED"


def test_refresh_con_token_inexistente_devuelve_401(client):
    respuesta = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "token-opaco-inexistente-12345"},
    )
    assert respuesta.status_code == 401
    assert respuesta.json()["error"]["code"] == "UNAUTHORIZED"


def test_logout_con_token_inexistente_es_idempotente(client):
    respuesta = client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": "token-opaco-inexistente-12345"},
    )
    assert respuesta.status_code == 200
    assert "mensaje" in respuesta.json()

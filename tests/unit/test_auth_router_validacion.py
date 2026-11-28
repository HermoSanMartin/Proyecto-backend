import pytest
from starlette.requests import Request
from starlette.responses import Response

from app.domain.excepciones import NoAutenticado
from app.main import verificar_salud
from app.presentation.routers.auth import cerrar_sesion, refrescar_sesion


def _crear_request_sin_cookies() -> Request:
    return Request({"type": "http", "headers": []})


def test_refrescar_sesion_sin_token_lanza_no_autenticado():
    with pytest.raises(NoAutenticado, match="refresh token"):
        refrescar_sesion(
            request=_crear_request_sin_cookies(),
            response=Response(),
            datos=None,
            servicio=None,
        )


def test_cerrar_sesion_sin_token_lanza_no_autenticado():
    with pytest.raises(NoAutenticado, match="refresh token"):
        cerrar_sesion(
            request=_crear_request_sin_cookies(),
            response=Response(),
            datos=None,
            servicio=None,
        )


def test_verificar_salud_retorna_estado_ok():
    assert verificar_salud() == {"estado": "ok"}

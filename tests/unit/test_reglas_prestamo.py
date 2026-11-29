from datetime import date
from unittest.mock import MagicMock

import pytest

from app.application.services.solicitud_service import SolicitudService
from app.domain.excepciones import ReglaDeNegocioViolada
from app.domain.exposicion import MAX_OBRAS_PRESTADAS, Exposicion
from app.domain.obra_de_arte import ObraDeArte
from app.domain.solicitud_prestamo import EstadoSolicitud, SolicitudPrestamo


def _obra(disponible: bool = True) -> ObraDeArte:
    return ObraDeArte(
        id=1,
        titulo="Obra de prueba",
        precio_estimado=1000.0,
        anio_creacion=2000,
        estilo="Surrealismo",
        artista_id=1,
        disponible=disponible,
    )


def _exposicion() -> Exposicion:
    return Exposicion(
        id=1,
        nombre_evento="Expo de prueba",
        lugar="Temuco",
        fecha_inicio=date(2026, 12, 1),
        fecha_fin=date(2026, 12, 31),
    )


def _servicio(obra: ObraDeArte, aprobadas: int = 0) -> tuple[SolicitudService, MagicMock]:
    repo_solicitudes = MagicMock()
    repo_obras = MagicMock()
    repo_exposiciones = MagicMock()
    repo_obras.obtener_por_id.return_value = obra
    repo_exposiciones.obtener_por_id.return_value = _exposicion()
    repo_solicitudes.contar_aprobadas.return_value = aprobadas
    return SolicitudService(repo_solicitudes, repo_obras, repo_exposiciones), repo_solicitudes


def test_regla_1_no_se_puede_solicitar_una_obra_no_disponible():
    servicio, repo_solicitudes = _servicio(_obra(disponible=False))

    with pytest.raises(ReglaDeNegocioViolada, match="no está disponible"):
        servicio.crear(SolicitudPrestamo(obra_id=1, exposicion_id=1, dias_prestamo=5))

    repo_solicitudes.crear.assert_not_called()


def test_regla_2_exposicion_con_cinco_obras_rechaza_la_sexta():
    servicio, repo_solicitudes = _servicio(_obra(), aprobadas=MAX_OBRAS_PRESTADAS)
    solicitud = SolicitudPrestamo(id=7, obra_id=1, exposicion_id=1, dias_prestamo=5)
    repo_solicitudes.obtener_por_id.return_value = solicitud

    with pytest.raises(ReglaDeNegocioViolada, match="máximo de 5 obras"):
        servicio.aprobar(7)

    repo_solicitudes.guardar_aprobacion.assert_not_called()


def test_regla_2_con_cuatro_obras_aun_se_puede_aprobar_la_quinta():
    obra = _obra()
    servicio, repo_solicitudes = _servicio(obra, aprobadas=MAX_OBRAS_PRESTADAS - 1)
    solicitud = SolicitudPrestamo(id=7, obra_id=1, exposicion_id=1, dias_prestamo=5)
    repo_solicitudes.obtener_por_id.return_value = solicitud

    servicio.aprobar(7)

    assert solicitud.estado_solicitud == EstadoSolicitud.APROBADO
    assert obra.disponible is False
    repo_solicitudes.guardar_aprobacion.assert_called_once()


def test_regla_3_fecha_fin_es_solicitud_mas_dias_y_nunca_anterior():
    solicitud = SolicitudPrestamo(
        obra_id=1, exposicion_id=1, dias_prestamo=10, fecha_solicitud=date(2026, 12, 1)
    )

    assert solicitud.fecha_fin_prestamo == date(2026, 12, 11)
    assert solicitud.fecha_fin_prestamo > solicitud.fecha_solicitud


@pytest.mark.parametrize("dias", [0, -3])
def test_regla_3_dias_de_prestamo_menores_a_uno_se_rechazan(dias):
    with pytest.raises(ReglaDeNegocioViolada):
        SolicitudPrestamo(obra_id=1, exposicion_id=1, dias_prestamo=dias)


def test_solo_una_solicitud_pendiente_puede_resolverse():
    solicitud = SolicitudPrestamo(obra_id=1, exposicion_id=1, dias_prestamo=5)
    solicitud.rechazar()

    with pytest.raises(ReglaDeNegocioViolada, match="pendiente"):
        solicitud.aprobar()

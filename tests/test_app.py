import pytest
from datetime import datetime, timedelta
from app import (
    Cita, Solicitud, EstadoCita, EstadoSolicitud, validar_estudiante,
    validar_servicio, validar_duracion, validar_fecha_cita, crear_cita,
    hay_conflicto, agendar_cita, cancelar_cita, reprogramar_cita,
    completar_cita, crear_solicitud, cambiar_estado_solicitud
)

AHORA = datetime(2030, 1, 1, 8, 0)
FUTURA = datetime(2030, 1, 2, 9, 0)


def cita(estudiante="E01", inicio=FUTURA, duracion=30, estado=EstadoCita.PROGRAMADA):
    return Cita(estudiante, "Asesoría", inicio, duracion, estado)


def test_estudiante_valido():
    assert validar_estudiante("E01") is True

def test_estudiante_vacio():
    assert validar_estudiante("   ") is False

def test_servicio_valido():
    assert validar_servicio("Tutoría") is True

def test_servicio_demasiado_corto():
    assert validar_servicio("AB") is False

def test_duracion_minima_valida():
    assert validar_duracion(10) is True

def test_duracion_maxima_valida():
    assert validar_duracion(180) is True

def test_duracion_fuera_de_rango():
    assert validar_duracion(181) is False

def test_fecha_futura_valida():
    assert validar_fecha_cita(FUTURA, AHORA) is True

def test_fecha_pasada_invalida():
    assert validar_fecha_cita(AHORA - timedelta(days=1), AHORA) is False

def test_crear_cita_correctamente():
    resultado = crear_cita(" E01 ", " Asesoría ", FUTURA, AHORA, 45)
    assert (resultado.estudiante_id, resultado.servicio, resultado.duracion_minutos) == ("E01", "Asesoría", 45)

def test_crear_cita_rechaza_estudiante_vacio():
    with pytest.raises(ValueError):
        crear_cita("", "Asesoría", FUTURA, AHORA)

def test_crear_cita_rechaza_servicio_corto():
    with pytest.raises(ValueError):
        crear_cita("E01", "AB", FUTURA, AHORA)

def test_crear_cita_rechaza_fecha_pasada():
    with pytest.raises(ValueError):
        crear_cita("E01", "Asesoría", AHORA, AHORA)

def test_crear_cita_rechaza_duracion_invalida():
    with pytest.raises(ValueError):
        crear_cita("E01", "Asesoría", FUTURA, AHORA, 5)

def test_detecta_conflicto_de_horario():
    existente = cita()
    nueva = cita(inicio=FUTURA + timedelta(minutes=15))
    assert hay_conflicto(nueva, [existente]) is True

def test_no_hay_conflicto_en_horarios_separados():
    existente = cita()
    nueva = cita(inicio=FUTURA + timedelta(minutes=30))
    assert hay_conflicto(nueva, [existente]) is False

def test_cita_cancelada_no_genera_conflicto():
    existente = cita(estado=EstadoCita.CANCELADA)
    assert hay_conflicto(cita(inicio=FUTURA + timedelta(minutes=5)), [existente]) is False

def test_agendar_agrega_cita():
    lista = []
    nueva = cita()
    assert agendar_cita(nueva, lista) is nueva
    assert len(lista) == 1

def test_agendar_rechaza_conflicto():
    lista = [cita()]
    with pytest.raises(ValueError):
        agendar_cita(cita(inicio=FUTURA + timedelta(minutes=10)), lista)

def test_cancelar_cita_programada():
    item = cita()
    assert cancelar_cita(item).estado == EstadoCita.CANCELADA

def test_no_cancelar_cita_completada():
    with pytest.raises(ValueError):
        cancelar_cita(cita(estado=EstadoCita.COMPLETADA))

def test_no_cancelar_dos_veces():
    item = cita(estado=EstadoCita.CANCELADA)
    with pytest.raises(ValueError):
        cancelar_cita(item)

def test_reprogramar_cita():
    item = cita()
    nuevo = FUTURA + timedelta(days=1)
    assert reprogramar_cita(item, nuevo, AHORA, [item]).inicio == nuevo

def test_reprogramar_rechaza_fecha_pasada():
    with pytest.raises(ValueError):
        reprogramar_cita(cita(), AHORA, AHORA, [])

def test_reprogramar_rechaza_conflicto():
    item = cita()
    otra = cita(estudiante="E01", inicio=FUTURA + timedelta(days=1))
    with pytest.raises(ValueError):
        reprogramar_cita(item, otra.inicio, AHORA, [item, otra])

def test_completar_cita():
    assert completar_cita(cita()).estado == EstadoCita.COMPLETADA

def test_no_completar_cita_cancelada():
    with pytest.raises(ValueError):
        completar_cita(cita(estado=EstadoCita.CANCELADA))

def test_crear_solicitud_valida():
    s = crear_solicitud(" E02 ", "Necesito certificado")
    assert (s.estudiante_id, s.descripcion, s.estado) == ("E02", "Necesito certificado", EstadoSolicitud.RECIBIDA)

def test_crear_solicitud_rechaza_descripcion_corta():
    with pytest.raises(ValueError):
        crear_solicitud("E02", "Ayuda")

def test_solicitud_pasa_a_proceso():
    s = Solicitud("E02", "Solicitud de certificado")
    assert cambiar_estado_solicitud(s, EstadoSolicitud.EN_PROCESO).estado == EstadoSolicitud.EN_PROCESO

def test_solicitud_se_resuelve():
    s = Solicitud("E02", "Solicitud de certificado", EstadoSolicitud.EN_PROCESO)
    assert cambiar_estado_solicitud(s, EstadoSolicitud.RESUELTA).estado == EstadoSolicitud.RESUELTA

def test_solicitud_no_puede_reabrirse():
    s = Solicitud("E02", "Solicitud de certificado", EstadoSolicitud.RESUELTA)
    with pytest.raises(ValueError):
        cambiar_estado_solicitud(s, EstadoSolicitud.EN_PROCESO)

def test_solicitud_puede_rechazarse():
    s = Solicitud("E02", "Solicitud de certificado")
    assert cambiar_estado_solicitud(s, EstadoSolicitud.RECHAZADA).estado == EstadoSolicitud.RECHAZADA


def test_reprogramar_cita_no_programada():
    with pytest.raises(ValueError):
        reprogramar_cita(cita(estado=EstadoCita.CANCELADA), FUTURA + timedelta(days=2), AHORA, [])

def test_crear_solicitud_rechaza_estudiante_vacio():
    with pytest.raises(ValueError):
        crear_solicitud("   ", "Necesito certificado")

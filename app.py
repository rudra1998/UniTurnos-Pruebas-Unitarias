from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum


class EstadoCita(str, Enum):
    PROGRAMADA = "programada"
    CANCELADA = "cancelada"
    COMPLETADA = "completada"


class EstadoSolicitud(str, Enum):
    RECIBIDA = "recibida"
    EN_PROCESO = "en_proceso"
    RESUELTA = "resuelta"
    RECHAZADA = "rechazada"


@dataclass
class Cita:
    estudiante_id: str
    servicio: str
    inicio: datetime
    duracion_minutos: int = 30
    estado: EstadoCita = EstadoCita.PROGRAMADA

    @property
    def fin(self):
        return self.inicio + timedelta(minutes=self.duracion_minutos)


@dataclass
class Solicitud:
    estudiante_id: str
    descripcion: str
    estado: EstadoSolicitud = EstadoSolicitud.RECIBIDA


def validar_estudiante(estudiante_id: str) -> bool:
    return isinstance(estudiante_id, str) and bool(estudiante_id.strip())


def validar_servicio(servicio: str) -> bool:
    return isinstance(servicio, str) and len(servicio.strip()) >= 3


def validar_duracion(duracion_minutos: int) -> bool:
    return isinstance(duracion_minutos, int) and 10 <= duracion_minutos <= 180


def validar_fecha_cita(inicio: datetime, ahora: datetime) -> bool:
    return isinstance(inicio, datetime) and isinstance(ahora, datetime) and inicio > ahora


def crear_cita(estudiante_id, servicio, inicio, ahora, duracion_minutos=30):
    if not validar_estudiante(estudiante_id):
        raise ValueError("El identificador del estudiante es obligatorio.")
    if not validar_servicio(servicio):
        raise ValueError("El servicio debe tener al menos 3 caracteres.")
    if not validar_fecha_cita(inicio, ahora):
        raise ValueError("La cita debe programarse en una fecha futura.")
    if not validar_duracion(duracion_minutos):
        raise ValueError("La duración debe estar entre 10 y 180 minutos.")
    return Cita(estudiante_id.strip(), servicio.strip(), inicio, duracion_minutos)


def hay_conflicto(nueva: Cita, existentes: list[Cita]) -> bool:
    for cita in existentes:
        if cita.estado != EstadoCita.CANCELADA:
            mismo_estudiante = cita.estudiante_id == nueva.estudiante_id
            se_superponen = nueva.inicio < cita.fin and cita.inicio < nueva.fin
            if mismo_estudiante and se_superponen:
                return True
    return False


def agendar_cita(nueva: Cita, existentes: list[Cita]) -> Cita:
    if hay_conflicto(nueva, existentes):
        raise ValueError("El estudiante ya tiene una cita en ese horario.")
    existentes.append(nueva)
    return nueva


def cancelar_cita(cita: Cita) -> Cita:
    if cita.estado == EstadoCita.COMPLETADA:
        raise ValueError("No se puede cancelar una cita completada.")
    if cita.estado == EstadoCita.CANCELADA:
        raise ValueError("La cita ya está cancelada.")
    cita.estado = EstadoCita.CANCELADA
    return cita


def reprogramar_cita(cita: Cita, nuevo_inicio: datetime, ahora: datetime,
                     existentes: list[Cita]) -> Cita:
    if cita.estado != EstadoCita.PROGRAMADA:
        raise ValueError("Solo se pueden reprogramar citas programadas.")
    if not validar_fecha_cita(nuevo_inicio, ahora):
        raise ValueError("La nueva fecha debe estar en el futuro.")
    temporal = Cita(cita.estudiante_id, cita.servicio, nuevo_inicio,
                    cita.duracion_minutos)
    otros = [x for x in existentes if x is not cita]
    if hay_conflicto(temporal, otros):
        raise ValueError("El nuevo horario presenta un conflicto.")
    cita.inicio = nuevo_inicio
    return cita


def completar_cita(cita: Cita) -> Cita:
    if cita.estado != EstadoCita.PROGRAMADA:
        raise ValueError("Solo se pueden completar citas programadas.")
    cita.estado = EstadoCita.COMPLETADA
    return cita


def crear_solicitud(estudiante_id: str, descripcion: str) -> Solicitud:
    if not validar_estudiante(estudiante_id):
        raise ValueError("El identificador del estudiante es obligatorio.")
    if not isinstance(descripcion, str) or len(descripcion.strip()) < 10:
        raise ValueError("La descripción debe tener al menos 10 caracteres.")
    return Solicitud(estudiante_id.strip(), descripcion.strip())


def cambiar_estado_solicitud(solicitud: Solicitud, nuevo_estado: EstadoSolicitud):
    transiciones = {
        EstadoSolicitud.RECIBIDA: {EstadoSolicitud.EN_PROCESO, EstadoSolicitud.RECHAZADA},
        EstadoSolicitud.EN_PROCESO: {EstadoSolicitud.RESUELTA, EstadoSolicitud.RECHAZADA},
        EstadoSolicitud.RESUELTA: set(),
        EstadoSolicitud.RECHAZADA: set(),
    }
    if nuevo_estado not in transiciones[solicitud.estado]:
        raise ValueError("Transición de estado no permitida.")
    solicitud.estado = nuevo_estado
    return solicitud

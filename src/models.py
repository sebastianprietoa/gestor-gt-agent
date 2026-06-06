"""Modelos simples para proyectos de Gestor GT."""

from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass
class Project:
    """Representa un proyecto normalizado desde Notion."""

    cliente: str = ""
    proyecto: str = ""
    tipo_proyecto: str = ""
    responsable: str = ""
    estado: str = ""
    fecha_entrega: str = ""
    riesgo: str = ""
    proximo_hito: str = ""
    fecha_proximo_hito: str = ""
    pendiente_cliente: bool = False
    pendiente_interno: bool = False
    link_carpeta: str = ""
    ultima_actualizacion: str = ""
    url: str = ""
    riesgo_sugerido: str = ""

    def to_dict(self) -> dict:
        """Convierte el modelo a diccionario."""

        return asdict(self)


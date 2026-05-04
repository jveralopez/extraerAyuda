import json
import re
from pathlib import Path

from app.config import settings


TOKEN_RE = re.compile(r"[^\w]+", re.UNICODE)
VERSION_RE = re.compile(r"\b(?:version|versi[oó]n|v)\s*[:\-]?\s*(\d{2}(?:\.\d{2}[a-z]?)?)\b", re.IGNORECASE)


def tokenize(text: str) -> list[str]:
    return [token for token in TOKEN_RE.split(text.lower()) if len(token) > 2]


def infer_version(question: str, version: str | None) -> str:
    cleaned_version = (version or "").strip()
    if cleaned_version:
        return cleaned_version

    match = VERSION_RE.search(question)
    if match:
        return match.group(1).strip()
    return ""


def version_matches(chunk_version: str, requested_version: str) -> bool:
    if not requested_version:
        return True

    normalized_chunk = chunk_version.strip().lower()
    normalized_requested = requested_version.strip().lower()

    if normalized_chunk == normalized_requested:
        return True

    if normalized_requested.isdigit() and normalized_chunk.startswith(f"{normalized_requested}."):
        return True

    return normalized_chunk.startswith(normalized_requested)


def version_rank(version_text: str) -> int:
    match = re.match(r"^(\d{2})\.(\d{2})([a-z]?)$", version_text.strip().lower())
    if not match:
        return 0
    major = int(match.group(1))
    minor = int(match.group(2))
    suffix = match.group(3)
    family_priority = {
        23: 3000,
        21: 2000,
        19: 1000,
        24: 300,
        22: 200,
        20: 100,
    }.get(major, 50)
    suffix_score = ord(suffix) - 96 if suffix else 0
    return family_priority + minor * 10 + suffix_score


def version_family(version_text: str) -> str:
    match = re.match(r"^(\d{2})\.", version_text.strip().lower())
    return match.group(1) if match else ""


def relevance_boost(question: str, chunk: dict) -> int:
    q = question.lower()
    q_tokens = set(tokenize(q))
    source = str(chunk.get("source", "")).lower()
    section = str(chunk.get("section", "")).lower()
    text = str(chunk.get("text", "")).lower()
    boost = 0

    legajo_creation_query = "legajo" in q and (
        any(token in q_tokens for token in ("crear", "nuevo", "alta", "generar", "ingresar"))
        or "dar de alta" in q
    )
    legajo_modify_query = "legajo" in q and any(token in q_tokens for token in ("modificar", "consultar", "editar"))
    legajo_reingreso_query = "legajo" in q and (
        any(token in q_tokens for token in ("reingresar", "reingreso"))
        or "volver a activar" in q
    )
    legajo_activate_query = "legajo" in q and ("activar" in q_tokens or "egreso por error" in q)
    legajo_egreso_query = "legajo" in q and (any(token in q_tokens for token in ("egresar", "baja")) or "dar de baja" in q)
    legajo_fecha_query = "legajo" in q and ("fecha de ingreso" in q or "cambiar fecha" in q or "recalcular trayectoria" in q)
    close_liquidation_query = ("liquidacion" in q or "liquidación" in q) and any(token in q_tokens for token in ("cerrar", "cierre", "cerrada", "cerrado"))
    manual_novedades_query = "novedad" in q or "novedades" in q
    training_dictado_query = "dictado" in q or "inscrip" in q
    embargo_query = "embargo" in q or "cuota alimentaria" in q or "base alimentaria" in q
    liquidacion_alta_query = "liquidacion" in q and any(token in q_tokens for token in ("alta", "crear", "abrir", "generar"))
    liquidacion_procesar_query = "liquidacion" in q and any(token in q_tokens for token in ("procesar", "ejecutar"))
    liquidacion_reabrir_query = "liquidacion" in q and any(token in q_tokens for token in ("reabrir", "reabrir", "abrir"))
    liquidacion_vacaciones_query = "vacacion" in q and "liquidacion" in q
    ccosto_query = "centro de costo" in q or "centro de costos" in q or "ccosto" in q
    visita_query = "visita" in q and any(token in q_tokens for token in ("cargar", "alta", "crear", "registrar"))
    tercero_dictado_query = "tercero" in q or "terceros" in q
    liquidacion_consulta_query = "liquidacion" in q and any(token in q_tokens for token in ("consultar", "ver", "donde", "dónde", "mostrar"))
    recibo_legajo_query = "recibo" in q and "legajo" in q

    if legajo_creation_query:
        if "docpap_altalegajo" in source:
            boost += 70
            if section == "pasos":
                boost += 300
            if "cuándo usarlo" in section or "cuando usarlo" in section:
                boost += 180
            if "datos" in section:
                boost += 150
        if "docpap_altalegajo" in source or "alta de legajo" in section or "alta de nuevo legajo" in text:
            boost += 120
        if "docpap_altanuevoempleado" in source or "nuevo empleado" in text or "ingreso de empleado" in text:
            boost += 90
        if "docpap_modificarlegajo" in source:
            boost += 15
        if source.endswith("indice.md"):
            boost -= 40
        if any(term in source for term in ("valorizarlegajos", "crearliquidvaciones", "liquidacion", "presupuesto")):
            boost -= 30

    if legajo_modify_query:
        if "docpap_modificarlegajo" in source:
            boost += 220
            if section == "pasos":
                boost += 150
        if "docpap_cambiarfechaingreso" in source:
            boost += 50

    if legajo_reingreso_query:
        if "docpap_reingresolegajo" in source:
            boost += 260
            if section == "pasos":
                boost += 180
            if section == "validaciones":
                boost += 80
        if "docpap_activarlegajo" in source and not legajo_activate_query:
            boost += 210
            if section == "pasos":
                boost += 120
            if section == "validaciones":
                boost += 60

    if legajo_activate_query:
        if "docpap_activarlegajo" in source:
            boost += 320
            if section == "pasos":
                boost += 180
            if section == "validaciones":
                boost += 80

    if legajo_egreso_query:
        if "egresarlegajo" in source or "docpap_egresolegajo" in source:
            boost += 260
            if section == "pasos":
                boost += 180

    if legajo_fecha_query:
        if "docpap_cambiarfechaingreso" in source:
            boost += 260
            if section == "pasos":
                boost += 180
            if section == "validaciones":
                boost += 80

    if close_liquidation_query:
        if "cerrarliquidacion" in source or "cierreliquidacion" in source:
            boost += 280
            if section == "pasos":
                boost += 220
            if section in ("¿cómo cerrar una liquidación?", "como cerrar una liquidacion?", "cierre liquidacion"):
                boost += 120
        if source.endswith("indice.md"):
            boost -= 60

    if liquidacion_alta_query:
        if "altaliquidacion" in source:
            boost += 260
            if section == "pasos":
                boost += 180
        if source.endswith("indice.md"):
            boost -= 50

    if liquidacion_procesar_query:
        if "procesarliquidacion" in source:
            boost += 260
            if section == "pasos":
                boost += 180
        if source.endswith("indice.md"):
            boost -= 50

    if liquidacion_reabrir_query:
        if "liquidacionreap" in source:
            boost += 260
            if section == "pasos":
                boost += 180
        if source.endswith("indice.md"):
            boost -= 50

    if liquidacion_vacaciones_query:
        if "liquidacionporvacaciones" in source:
            boost += 280
            if section == "pasos":
                boost += 180
        if source.endswith("indice.md"):
            boost -= 50

    if liquidacion_consulta_query:
        if "administrarlegajos" in source:
            boost += 620
            if section == "pasos":
                boost += 200
            if section in ("ver recibo", "ver legajo"):
                boost += 120
        if any(term in source for term in ("indice.md", "cerrarliquidacion", "procesarliquidacion", "altaliquidacion", "liquidacionreap")):
            boost -= 200

    if recibo_legajo_query:
        if "administrarlegajos" in source:
            boost += 700
            if section == "pasos":
                boost += 180
            if section in ("ver recibo", "ver legajo"):
                boost += 220
        if any(term in source for term in ("indice.md", "cerrarliquidacion", "procesarliquidacion", "altaliquidacion", "liquidacionreap")):
            boost -= 250

    if manual_novedades_query:
        if "cargarmanualnov" in source or "cargarmanualvarnovedad" in source:
            boost += 220
            if section == "pasos":
                boost += 140
        if "cargarnovedadlegajo" in source:
            boost += 180
            if section == "pasos":
                boost += 120
        if "visitas/indice.md" in source:
            boost -= 80

    if embargo_query:
        if any(term in source for term in ("comocargarbasealimentaria", "cuotaalimentaria")):
            boost += 360
            if section == "pasos":
                boost += 180
            if section in ("carga de embargos o cuotas alimentarias", "cómo cargar una cuota de embargo o cuota alimentaria?"):
                boost += 120
        if "listadoembargos" in source:
            boost += 150
        if source.endswith("indice.md"):
            boost -= 70
        if any(term in source for term in ("cargarmanualnov", "cargarnovedadlegajo", "liquidacionreap", "procesarliquidacion")):
            boost -= 120

    if training_dictado_query:
        if "inscripciondictado" in source:
            boost += 240
            if section == "pasos":
                boost += 160
        if "inscribirterceros" in source:
            boost += 200
            if section == "pasos":
                boost += 140
        if any(term in source for term in ("valorizarlegajos", "presupuesto", "liquidacion")):
            boost -= 60

    if ccosto_query:
        if "docpap_cambiarcc" in source:
            boost += 260
            if section == "pasos":
                boost += 180
        if any(term in source for term in ("migcentroscostoslegajos", "migr", "indice")):
            boost -= 40

    if visita_query:
        if "administrarvisitas" in source:
            boost += 260
            if section == "pasos":
                boost += 180
        if "listadovisitas" in source:
            boost -= 80

    if tercero_dictado_query:
        if "inscribirterceros" in source:
            boost += 300
            if section == "pasos":
                boost += 180
        if "inscripciondictado" in source:
            boost += 120

    return boost


class ChunkFileRetriever:
    def __init__(self, chunks_file: str):
        self.chunks_file = Path(chunks_file)
        self.chunks = self._load_chunks()

    def _load_chunks(self) -> list[dict]:
        if not self.chunks_file.exists():
            raise FileNotFoundError(f"No encuentro {self.chunks_file}")

        items = []
        with self.chunks_file.open("r", encoding="utf-8-sig") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                item = json.loads(line)
                item["_text_lower"] = item.get("text", "").lower()
                items.append(item)
        return items

    def search(self, question: str, version: str | None, module: str | None, top_k: int) -> list[dict]:
        requested_version = infer_version(question, version)
        tokens = tokenize(question)
        if not tokens:
            return []

        results = []
        for chunk in self.chunks:
            if not version_matches(str(chunk.get("version", "")), requested_version):
                continue
            if module and not chunk.get("module", "").startswith(module):
                continue

            score = 0
            for token in tokens:
                score += chunk["_text_lower"].count(token)
                score += chunk.get("process", "").lower().count(token) * 3
                score += chunk.get("section", "").lower().count(token) * 2

            if score <= 0:
                continue

            if not requested_version:
                score += version_rank(str(chunk.get("version", ""))) // 10

            score += relevance_boost(question, chunk)

            enriched = dict(chunk)
            enriched["score"] = score
            results.append(enriched)

        results.sort(key=lambda item: item["score"], reverse=True)

        if not requested_version:
            selected = []
            remaining = []
            family_counts: dict[str, int] = {}
            max_per_family = 3 if top_k >= 8 else 2

            for item in results:
                family = version_family(str(item.get("version", "")))
                if family and family_counts.get(family, 0) >= max_per_family:
                    remaining.append(item)
                    continue
                if family:
                    family_counts[family] = family_counts.get(family, 0) + 1
                selected.append(item)
                if len(selected) >= top_k:
                    break

            if len(selected) < top_k:
                seen_ids = {id(item) for item in selected}
                for item in results:
                    if id(item) in seen_ids:
                        continue
                    selected.append(item)
                    if len(selected) >= top_k:
                        break

            return selected[:top_k]

        return results[:top_k]


def build_retriever() -> ChunkFileRetriever:
    return ChunkFileRetriever(settings.chunks_file)

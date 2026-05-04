import unittest

from app.services.retrieval import build_retriever


class LegajoRetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retriever = build_retriever()

    def assert_top_chunk(self, question: str, source_fragment: str, section_fragment: str | None = None) -> None:
        chunks = self.retriever.search(question=question, version=None, module=None, top_k=8)
        self.assertGreater(len(chunks), 0, msg=f"No hubo resultados para: {question}")
        top = chunks[0]
        self.assertIn(source_fragment.lower(), str(top.get("source", "")).lower(), msg=f"Fuente incorrecta para: {question}")
        if section_fragment:
            self.assertIn(section_fragment.lower(), str(top.get("section", "")).lower(), msg=f"Seccion incorrecta para: {question}")

    def test_alta_legajo(self):
        self.assert_top_chunk("como dar de alta un legajo?", "DocPaP_AltaLegajo", "pasos")

    def test_nuevo_empleado(self):
        self.assert_top_chunk("como ingresar un nuevo empleado al sistema?", "DocPaP_altaNuevoEmpleado")

    def test_reingreso_legajo(self):
        self.assert_top_chunk("como reingresar un legajo?", "DocPaP_ReingresoLegajo", "pasos")

    def test_activar_legajo_por_error(self):
        self.assert_top_chunk("como activar un legajo que se egreso por error?", "DocPaP_Activarlegajo", "pasos")

    def test_egreso_legajo(self):
        self.assert_top_chunk("como egresar un legajo?", "EgresarLegajo", "pasos")

    def test_modificar_legajo(self):
        self.assert_top_chunk("como modificar un legajo?", "DocPaP_ModificarLegajo", "pasos")

    def test_cambiar_fecha_ingreso(self):
        self.assert_top_chunk("como cambiar la fecha de ingreso de un legajo?", "DocPaP_cambiarFechaIngreso", "pasos")

    def test_cerrar_liquidacion(self):
        chunks = self.retriever.search(question="como cerrar una liquidacion?", version=None, module=None, top_k=8)
        self.assertGreater(len(chunks), 0, msg="No hubo resultados para cerrar una liquidacion")
        top = chunks[0]
        self.assertIn("cerrarliquidacion", str(top.get("source", "")).lower(), msg="Fuente incorrecta para cerrar una liquidacion")
        self.assertIn("cerrar", str(top.get("section", "")).lower(), msg="Seccion incorrecta para cerrar una liquidacion")

    def test_recibos_liquidacion_specifica_diversifica_versiones(self):
        chunks = self.retriever.search(
            question="donde puedo acceder a los recibos de una liquidacion especifica?",
            version=None,
            module=None,
            top_k=12,
        )
        self.assertGreater(len(chunks), 0, msg="No hubo resultados para recibos de una liquidacion especifica")
        families = {str(chunk.get("version", "")).split(".", 1)[0] for chunk in chunks if chunk.get("version")}
        self.assertGreaterEqual(len(families), 2, msg="La consulta quedo sesgada a una sola familia de versiones")
        self.assertIn("23", families, msg="Se esperaba al menos una version 23.x en la consulta")


if __name__ == "__main__":
    unittest.main()

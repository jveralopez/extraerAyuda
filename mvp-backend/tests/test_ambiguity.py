import unittest

from app.main import apply_selected_choice, detect_ambiguity, retriever


class AmbiguityTests(unittest.TestCase):
    def test_carga_manual_novedades_repregunta(self):
        chunks = retriever.search(
            question="como hacer una carga manual de novedades",
            version=None,
            module=None,
            top_k=25,
        )
        candidates = detect_ambiguity("como hacer una carga manual de novedades", chunks)
        self.assertGreaterEqual(len(candidates), 2)
        names = {str(chunk.get("source", "")).lower() for chunk in candidates}
        self.assertGreaterEqual(len(names), 2)

    def test_selected_choice_filters_ambiguity(self):
        chunks = retriever.search(
            question="cargar datos de empresas",
            version=None,
            module=None,
            top_k=12,
        )
        self.assertGreaterEqual(len(chunks), 2)
        selected_source = str(chunks[0].get("source", ""))
        selected = {
            "source": selected_source,
            "module": str(chunks[0].get("module", "")),
            "version": str(chunks[0].get("version", "")),
        }
        filtered = apply_selected_choice(chunks, selected)
        self.assertGreater(len(filtered), 0)
        self.assertEqual(
            {str(chunk.get("source", "")).lower() for chunk in filtered},
            {selected_source.lower()},
        )


if __name__ == "__main__":
    unittest.main()

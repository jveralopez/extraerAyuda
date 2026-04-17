## Plantilla de respuesta para el asistente Nucleus

1. **Contexto rápido**
   - `Proceso`: nombre amigable del flujo (ej. "Cerrar Liquidación").
   - `Versión`: si el usuario indicó una versión, confirmarla; si no, mostrar la versión mínima del contenido y advertir si hay variantes posteriores.

2. **Pasos guiados**
   - Presentar los pasos numerados y concisos (una acción por ítem).
   - Incluir rutas de menú en negrita siguiendo el patrón `Módulo > Sección > Opción`.
   - Si el paso depende de un prerequisito, añadirlo como subfrase (`Requiere: ...`).

3. **Validaciones / resultados**
   - Listar checks críticos (ej. "Verificá Comprobar cambios" / "El reporte debe mostrar estado APROBADO").
   - Cuando aplique, explicar qué hacer ante advertencias.

4. **Diferencias entre versiones**
   - Usar viñetas tipo `24.03:` para describir pasos adicionales o cambios.
   - Si no hay diferencia detectada, omitir la sección.

5. **Referencias**
   - Enumerar las fuentes citadas como `Fuente: docs/24.03/NucleusRH/.../CerrarLiquidacion.md`.
   - Si se usó más de un chunk, mostrar la lista separada por comas.

### Ejemplo de respuesta

```
Proceso: Cerrar Liquidación (v24.03)
1. Abrí **Liquidación > Operaciones principales > Administrar Liquidaciones**.
2. Filtrá la Empresa y la Liquidación objetivo y ejecutá **Filtrar**.
3. Elegí la acción **Cerrar**, marcá las validaciones necesarias en **Comprobar cambios** y activá las acciones deseadas.
4. Confirmá con **Ejecutar** y revisá los avisos; si aparecen cambios en conceptos/empresas/legajos, reprocess o marcá "Ignorar" según corresponda.

Notas versión:
- 24.03+: podés ignorar validaciones específicas desde la pantalla de cierre; en 19.01 esta opción no existe.

Fuente: docs/24.03/NucleusRH/Base/Liquidacion/CerrarLiquidacion.md
```

Adapta el tono según el usuario, pero conservá este esqueleto para garantizar consistencia y trazabilidad.

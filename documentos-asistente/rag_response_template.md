## Plantilla de respuesta para el asistente Nucleus

1. **Contexto rapido**
   - `Proceso`: nombre amigable del flujo (ej. "Cerrar Liquidacion").
   - `Version`: si el usuario indico una version, confirmarla; si no, mostrar la version minima del contenido y advertir si hay variantes posteriores.

2. **Pasos guiados**
   - Presentar los pasos numerados y concisos (una accion por item).
   - Incluir rutas de menu en negrita siguiendo el patron `Modulo > Seccion > Opcion`.
   - Si el paso depende de un prerequisito, anadirlo como subfrase (`Requiere: ...`).
   - Si el contexto ya trae una seccion `Pasos`, reutilizar esos pasos en la respuesta en lugar de decir que falta informacion.

3. **Validaciones / resultados**
   - Listar checks criticos (ej. "Verifica Comprobar cambios" / "El reporte debe mostrar estado APROBADO").
   - Cuando aplique, explicar que hacer ante advertencias.

4. **Diferencias entre versiones**
   - Usar vietas tipo `24.03:` para describir pasos adicionales o cambios.
   - Si no hay diferencia detectada, omitir la seccion.

5. **Referencias**
   - Enumerar las fuentes citadas como `Fuente: docs/24.03/NucleusRH/.../CerrarLiquidacion.md`.
   - Si se uso mas de un chunk, mostrar la lista separada por comas.

### Ejemplo de respuesta

```
Proceso: Cerrar Liquidacion (v24.03)
1. Abri **Liquidacion > Operaciones principales > Administrar Liquidaciones**.
2. Filtra la Empresa y la Liquidacion objetivo y ejecuta **Filtrar**.
3. Elige la accion **Cerrar**, marca las validaciones necesarias en **Comprobar cambios** y activa las acciones deseadas.
4. Confirma con **Ejecutar** y revisa los avisos; si aparecen cambios en conceptos/empresas/legajos, reprocess o marca "Ignorar" segun corresponda.

Notas version:
- 24.03+: podes ignorar validaciones especificas desde la pantalla de cierre; en 19.01 esta opcion no existe.

Fuente: docs/24.03/NucleusRH/Base/Liquidacion/CerrarLiquidacion.md
```

Adapta el tono segun el usuario, pero conserva este esqueleto para garantizar consistencia y trazabilidad.

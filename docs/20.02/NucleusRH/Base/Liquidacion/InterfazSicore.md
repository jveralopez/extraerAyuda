# Sicore
  

Existen dos interfaces de Sicore:
  * **Sicore Mensual:** Emite un archivo con las retenciones y devoluciones del mes.
  * **Sicore Liquidación Anual:** Emite un archivo con las retenciones y devoluciones correspondientes a liquidaciones anuales de ajuste de ganancias liquidadas en el mes. Esto se usa normalmente en el mes de febrero cuando se efectúa la liquidación anual de ganancias.

Estos archivos pueden ser importados en el aplicativo Sicore perteneciente al Siap.

**Nota**
<code>
Incluso en el mes de la liquidación anual de ganancias, se pueden importar ambos archivos
(mensual y anual) dentro de la misma declaración jurada, sin necesidad de unificar los datos en un solo archivo.
</code>
  
  
## Configuración
Para emitir las interfaces de Sicore se deben configurar dos __Variables Totalizadoras__ FIXME :
  * **IGRET:** Contiene los conceptos de retención y devolución de ganancias del mes que se liquida.
  * **IGRETAA:** Contiene los conceptos de retención y devolución anual de ganancias del año anterior.

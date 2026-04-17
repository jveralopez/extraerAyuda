# Interfaces de Entrada

## Consumos

La interfaz de consumos es una manera de cargar masivamente los consumos realizados en el mes, para que se puedan descontar en las liquidaciones.

Para cargar la interfaz de Consumos nos dirigimos a:

 *  Liquidación
     * Procesos
       * Interfaces de Entrada
         * **Interfaz de Consumos**

El archivo que vayamos a importar deberá tener el siguiente **diseño de Registros**:

   nroComprobante;CodigoEmpresa;NumeroLegajo;CodigoConsumo;FechaConsumo;Importe;Observaciones

Además, deberá contar con las siguientes **Validaciones**:

* Nro comprobante

* Empresa

* Legajo

* Consumo 

* Fecha Consumo (DD/MM/AAAA)

* Importe (0000,00)

* Que la empresa exista

* Que el legajo exista y perteneza a la empresa

* El consumo exista
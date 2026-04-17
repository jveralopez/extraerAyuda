### Importar Solicitudes de Vacaciones

Acceder al módulo ![image](../../../Nomad/Imagenes/vacaciones.gif), Procesos para Vacaciones ![image](../../../Nomad/Imagenes/procesos.gif), en la  sección Interfaces, entrar a la opción Importar Solicitudes de Vacaciones.

![image](Imagenes/Solic Masiva 1.JPG)

En la pantalla Importar Solicitudes de Vacaciones, seleccione la empresa y el archivo con los datos. Luego presione el botón Ejecutar ![image](../../../Nomad/Imagenes/btnEjecutar2.gif).

![image](Imagenes/Solic Masiva 2.JPG)

Una vez ejecutado el proceso, aparecerá la pantalla de Batch. Validar si es que arroja advertencias y/o logs de error.

![image](Imagenes/Solic Masiva 3.JPG)

**Formato del archivo para importar solicitudes:**  
  *El archivo debe estar en formato  .csv  
  *El diseño de registro es: Legajo;Fecha de inicio;Fecha de fin;Motivo;Observaciones  
(Siendo los items "Motivo" y "Observaciones", campos opcionales).

![image](Imagenes/Solic Masiva 4.JPG)

**Errores más comunes en el armado del archivo .CSV:**  
Ejemplos de archivos que NO cumplen con el diseño de registro:

  *El archivo contiene datos que no se corresponden con los esperados por Nucleus:

![image](Imagenes/Solic Masiva 5.JPG)

  *El archivo contiene renglones (filas/columnas del Excel) en blanco:

![image](Imagenes/Solic Masiva 6.JPG)

  *Faltan datos obligatorios (Legajo, Fecha inicio o fecha de fin):

![image](Imagenes/Solic Masiva 7.JPG)
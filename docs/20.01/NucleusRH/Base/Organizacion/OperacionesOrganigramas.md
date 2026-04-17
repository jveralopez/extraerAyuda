# Operaciones sobre los organigramas (Jerárquicos / Funcionales)
### Funciones de organigramas "Estados" Versionado
El sistema permite la administración de versiones de organigramas. Los estados posibles de una versión del organigrama son:
  * Vigente: Al crear un Organigrama por primera vez, el mismo se encuentra en estado Vigente asignándose en ese momento la fecha desde vigencia. 
  * Discontinuado: El objetivo de indicar un organigrama como Discontinuado, radica en la posibilidad de mantener un historial de los organigramas creados.
  * Planificado: Crear un organigrama planificado permite idealizar un organigrama para que pueda pasarse a Vigente una vez que el mismo cumpla con nuestras expectativas; es decir, permite realizar pruebas sobre como quedaría organizado sin causar consecuencias sobre los legajos existentes.
  * Rechazado: Un Organigrama Planificado, en caso de no necesitarse más, puede ser Rechazado.


Las principales funciones a realizar son:
  * Crear Traza 
  * Planificar 
  * Rechazar
  * Establecer Vigencia
### Vistas del organigrama
 
El sistema permite la creación de vistas de un organigrama. Las vistas de un organigrama son suborganigramas que facilitan la administración de organigramas muy complejos y extensos. Además, permiten la definición de políticas de seguridad para la visualización y mantenimiento de los mismos.
#### Posición (Solo para Jerárquicos)
Funciones que permite la administración del organigrama en forma gráfica. Las principales funciones a realizar son:
  * Asignar / Agregar / Modificar / Mover  / Eliminar una posición
  * Marcar / Desmarcar Staff una posición
  * Consultar Posición
#### Estructuras (Solo para Funcionales)
Funciones que permite la administración del organigrama en forma gráfica. Las principales funciones a realizar son:
  * Agregar / Modificar / Mover  / Eliminar / Separar una nodo
  * Marcar / Desmarcar Staff un nodo
#### Persona / Legajo
Funciones que permiten la administración de los legajos sobre un nodo del organigrama. Las principales funciones a realizar son:
  * Agregar /  Mover / Quitar legajos

A partir, por ejemplo, del siguiente organigrama:
{{ wiki:/Imagenes/Organigrama3.gif }}
Seleccionando un nodo y presionando el botón ![image](../../../Nomad/Imagenes/btnConsultar.gif), aparecerá una imagen como la siguiente. A partir de esta, puede realizar las diferentes operaciones sobre los legajos.

{{ wiki:/Imagenes/Organigrama4.gif }}
Presionando ![image](../../../Nomad/Imagenes/btnAgregar4.gif), podrá adicionar un nuevo legajo al nodo seleccionado. De esta manera, aparecerá una pantalla en la que podrá buscar y seleccionar el legajo a agregar.

Seleccionando un legajo, y presionando el botón ![image](../../../Nomad/Imagenes/btnMover.gif), podrá cambiar de nodo el legajo.

Presionando el botón ![image](../../../Nomad/Imagenes/btnQuitar.gif), puede sacar del nodo el legajo seleccionado.

  * Marcar / Quitar responsable

Siguiendo la imagen del ejemplo anterior, seleccionando una persona del nodo y presionando ![image](../../../Nomad/Imagenes/btnMarcarResponsable.gif), se indica al responsable del nodo.

De manera similar, presionando ![image](../../../Nomad/Imagenes/btnQuitarResponsable.gif), se excluye el legajo como responsable del nodo.

  * Administrar Persona / Legajos

Seleccionando una persona del nodo, podrá consultar/modificar los datos de la persona presionando ![image](../../../Nomad/Imagenes/btnAdministrarPersona.gif). De la misma manera pero presionando ![image](../../../Nomad/Imagenes/btnAdministrarLegajo.gif), podrá consultar o modificar los datos del legajo elegido.

  * Consultar Legajo

Mediante el botón ![image](../../../Nomad/Imagenes/btnConsultar2.gif), podrá emitir el reporte Legajo del personal del empleado seleccionado.
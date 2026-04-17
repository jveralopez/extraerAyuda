# Esperanza de la Persona

La esperanza personal es la representación del itinerario de trabajo para una persona. Es una serie de hitos que indican los horarios de entrada y salida con los diferentes tipos de hora que la persona debe o puede cumplir.

La esperanza está constituida básicamente por la suma de la [esperanza de los horarios](wiki:NucleusRH.Base.Tiempos_Trabajados.EsperanzaHor) asignados para la persona, pero que puede ser modificada por ciertas particularidades adicionales, tales como [novedades](wiki:NucleusRH.Base.Tiempos_Trabajados.Novedades), [licencias](wiki:NucleusRH.Base.Tiempos_Trabajados.Licencias) y [autorización de horas](wiki:NucleusRH.Base.Tiempos_Trabajados.AutorizacionHoras).

## Definiciones técnicas
El [DDO](wiki:Nomad.Definiciones.DDO) de la esperanza personal es el resultado de la generación de la esperanza personal y representa una semana. Estructuralmente,l este DDO está compuesto por 3 clases: Cabecera, Día y Detalle.

Por razones de velocidad, tanto este DDO como el de la [esperanza horaria](wiki:NucleusRH.Base.Tiempos_Trabajados.EsperanzaHor) no se graban en la base de datos.

### Cabecera
La cabecera es la clase fundamental y es la que reúne la información principal sobre la esperanza de una persona para una semana en particular.

Está compuesta por los siguientes campos:

  * **Semana**: Entero que indica el número de semana a la que pertenece siendo el 0 para la semana del Domingo 2 de Enero de 2000.
  * **Descripción**: Descripción útil para consultas.
  * **Persona**: [Personal Empresa](wiki:NucleusRH.Base.Tiempos_Trabajados.Personal) a la cual pertenece la semana de esperanza.
  * **Hash**: Identificador único conformado con Información de los [Calendarios asignados](wiki:NucleusRH.Base.Organizacion.CalendarioFeriado), [Horarios asignados](wiki:NucleusRH.Base.Tiempos_Trabajados.Horarios), [Licencias](wiki:NucleusRH.Base.Personal.Licencias), [novedades](wiki:NucleusRH.Base.Tiempos_Trabajados.Novedades), [horas autorizadas](wiki:NucleusRH.Base.Tiempos_Trabajados.AutorizacionHoras) e información sobre [tipos de horas](wiki:NucleusRH.Base.Tiempos_Trabajados.TiposHoras).

### Día
Contenida dentro de la cabecera, es la única clase "hijo" de la semana. Representa un día en la esperanza y siempre existirán 7 (uno por cada día de la semana).

Está compuesta por los siguientes campos:
  * **Fecha** (f_dia): Fecha que representa el día.
  * **Tipo de Día** (c_tipo): Indica si en un día normal, feriado, domingo o domingo feriado.
  * **Calendario** (oi_calendario): Calendario asignado a la persona para ese día. Una persona solo puede tener un único calendario por día.
  * **Horario** (oi_horario): Horario asignado a la persona para ese día. Una persona solo puede tener un único horario por día.
  * **Posición** (e_posicion): Posición correspondiente al día dentro del horario.
  * **Turno** (oi_turno): [Turno](wiki:NucleusRH.Base.Tiempos_Trabajados.Turnos) correspondiente al día.
  * **Escuadra** (oi_escuadra): [Escuadra](wiki:NucleusRH.Base.Tiempos_Trabajados.Escuadra) correspondiente al día.

### Detalle
Contenido dentro del día, es la única clase "hijo" del día. Representa un rango Desde/Hasta y pueden existir //n// detalles.

Esta compuesto por los siguientes campos:
  * **Hora Desde** (e_horainicio): Hora inicio del rango. Entero en minutos. Es la cantidad de minutos desde la hora 0. El valor puede ser negativo, en tal caso se indica que el detalle comienza el día anterior al cual se imputarán las horas.
  * **Hora Hasta** (e_horafin): Hora fin del rango. Entero en minutos. Es la cantidad de minutos desde a la hora 0.
  * **Tipo Hora** (oi_tipohora): Tipo de Hora correspondiente al rango.
  * **Autorizada** (l_autorizada): Indica si es una hora extra autorizada o no.
  * **Estructura** (oi_estructura): Indica en que [estructura](wiki:NucleusRH.Base.Organizacion.Estructura) se espera que fiche la persona.

## Funciones

### GetHope
Retorna el DDO de la esperanza de la persona para una semana especificada, de **domingo a sabado**. Este proceso busca y obtiene la esperanza para la semana indicada, en caso de no existir la [generará automáticamente](wiki:NucleusRH.Base.Tiempos_Trabajados.GenEsperanzaPer).  

La semana 0 se considera a la semana del //Domingo 2 de Enero de 2000//.

#### Parámetros
  * Semana
  * **[Persona](wiki:NucleusRH.Base.Tiempos_Trabajados.Personal)**

#### Resultado
[DDO](wiki:Nomad.Definiciones.DDO) de la esperanza de la persona para esa semana.

### GetRangeHope
Obtención de la esperanza de la persona para una rango de días especificados. Al igual que el método anterior, si la esperanza no existe la generará automáticamente.

#### Parámetros
  * Fecha Inicio
  * Fecha Fin
  * **[Persona](wiki:NucleusRH.Base.Tiempos_Trabajados.Personal)**

#### Resultado
Retorna un XML con los días concatenados.



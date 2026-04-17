# Esperanza del Horario

FIXME Agregar una buena descripcion de la Esperanza del Horario.

## Definiciones
El [DDO](wiki:Nomad.Definiciones.DDO) de esperanza esta compuesto por 3 clases.

### Cabecera
Este objeto representa una semana de esperanza del horario, de **domingo a sabado**.  
Esta compuesta por los siguientes campos:
  * **Descripcion**: descripcion util para consultas
  * **Semana**: entero que indica la semana a que pertenece la consulta (el 0 es para la semana de 2/1/2000 //domingo//)
  * **Horario**: [Horario](wiki:NucleusRH.Base.Tiempos_Trabajados.Horarios) de la generacion.
  * **Escuadra**: [Escuadra](wiki:NucleusRH.Base.Tiempos_Trabajados.Escuadra) de la generacion.
  * **Calendario**: [Calendario](wiki:NucleusRH.Base.Organizacion.Calendario_Feriado) de la generacion.
  * **Hash**: identificador unico formado con Informacion del [HORARIO](wiki:NucleusRH.Base.Tiempos_Trabajados.Horarios)+[TURNO](wiki:NucleusRH.Base.Tiempos_Trabajados.Turnos)+[CALENDARIO](wiki:NucleusRH.Base.Organizacion.Calendario_Feriado)

### Dia
Esta contenida en la Cabecera, hay 7 por cada cabecera, y representa un dia en la esperanza.  
Esta compuesta por los siguientes campos:
  * **Fecha**: fecha que representa el dia.
  * **Posicion**: posicion del horario.
  * **Tipo de Dia**: indica si en un dia normal/feriado/domingo/domingo feriado.
  * **Turno**: indica el [turno](wiki:NucleusRH.Base.Tiempos_Trabajados.Turnos) tocaba ese dia.

### Detalle
Esta contenido en el Dia, y representa el detalle de horas de un Horario.  
Esta compuesta por los siguientes campos:
  * **Tiempo Inicio**: tiempo en minutos donde inicia la definicion (puede ser menor a 0 cuando el inicio de dia es menor a 0).
  * **Tiempo Fin**: tiempo en minutos donde finaliza la definicion (puede ser mayor a 1440 cuando el inicio de dia es mayor a 0).
  * **Tipo de Hora**: indica el [tipo de hora](wiki:NucleusRH.Base.Tiempos_Trabajados.Tipo_Horas) asignada.
  * **Estructura**: indica en que [estructura](wiki:NucleusRH.Base.Organizacion.Estructura) se espera la persona.

## Funciones

### GetHope
Obtencion de la esperanza del Horario para una semana especificada, de **domingo a sabado**  
La semana 0 se considera a la semana del //Domingo 2 de Enero de 2000//.

#### Parametros
  * Semana
  * **[Horario](wiki:NucleusRH.Base.Tiempos_Trabajados.Horarios)**
  * **[Escuadra](wiki:NucleusRH.Base.Tiempos_Trabajados.Escuadra)**
  * **[Calendario](wiki:NucleusRH.Base.Organizacion.Calendario_Feriado)**

#### Resultado
Obtencion del [DDO](wiki:Nomad.Definiciones.DDO) de la esperanza del horario para esa semana.

#### Descripcion

  - Verifica si esta el [DDO](wiki:Nomad.Definiciones.DDO) en el [CACHE](wiki:Nomad.Definiciones.CACHE) del [PROXY](wiki:Nomad.Definiciones.PROXY).
    * si existe, lo devuelve y finaliza.
    * si no continua.
  - Ejecuta el [QUERY](wiki:Nomad.Definiciones.QUERY) de [HORARIO](wiki:NucleusRH.Base.Tiempos_Trabajados.Horarios)+[TURNO](wiki:NucleusRH.Base.Tiempos_Trabajados.Turnos)+[CALENDARIO](wiki:NucleusRH.Base.Organizacion.Calendario_Feriado) y calcula el [HASH](wiki:Nomad.Definiciones.HASH).
  - Carga el [DDO](wiki:Nomad.Definiciones.DDO) de la esperanza
    * si existe y los [HASH](wiki:Nomad.Definiciones.HASH) son iguales, lo devuelve y finaliza.
    * si no continua.
  - Genera la CABECERA
  - Recorre y Genera los 7 DIAS
    - Calcula: Fecha
    - Calcula: Posicion
      * **Fijo y Libre** (fecha-2/1/2002) % largo
      * **Rotativo** (fecha-2/1/2002+avance) % largo
    - Busca: si es Feriado
    - Busca: el [Turno](wiki:NucleusRH.Base.Tiempos_Trabajados.Turnos)
  - A partir del [Turno](wiki:NucleusRH.Base.Tiempos_Trabajados.Turnos) genera el DETALLE
  - Guarda el [DDO](wiki:Nomad.Definiciones.DDO)
  - Guarda el [DDO](wiki:Nomad.Definiciones.DDO) en el [CACHE](wiki:Nomad.Definiciones.CACHE) del [PROXY](wiki:Nomad.Definiciones.PROXY).
  - Debuelve el [DDO](wiki:Nomad.Definiciones.DDO) generado.


### GetHope (sobrecarga)
Obtencion de la esperanza del Horario para una Rango de Dias especificados.

#### Parametros
  * Fecha Inicio
  * Fecha Fin
  * **[Horario](wiki:NucleusRH.Base.Tiempos_Trabajados.Horarios)**
  * **[Escuadra](wiki:NucleusRH.Base.Tiempos_Trabajados.Escuadra)**
  * **[Calendario](wiki:NucleusRH.Base.Organizacion.Calendario_Feriado)**

#### Resultado
Obtencion del [DDO](wiki:Nomad.Definiciones.DDO) de la esperanza del horario para esa semana.

#### Descripcion

  - Calcula: la Semana Inicial.
  - Calcula: la Semana Final.
  - Crea un [XML](wiki:Nomad.Definiciones.XML) de CABECERA.
  - Recorre la lista de semanas.
  - Llama a la funcion GETHOPE por semana.
  - Recorre la lista de dias.
    *si el dia esta en el rango lo agrega al [XML](wiki:Nomad.Definiciones.XML).
  - debuelve el [XML](wiki:Nomad.Definiciones.XML).





































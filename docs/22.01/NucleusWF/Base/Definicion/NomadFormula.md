## Definición de Formulas en los Workflows

### Variables
  *[Lógicas](wiki:NucleusWF.Base.Definicion.Variables.BOOL)
  *[Números Enteros](wiki:NucleusWF.Base.Definicion.Variables.INT)
  *[Números Decimales](wiki:NucleusWF.Base.Definicion.Variables.DOUBLE)
  *[Fechas](wiki:NucleusWF.Base.Definicion.Variables.DATE)
  *[Textos Simples](wiki:NucleusWF.Base.Definicion.Variables.STRING)
  *[Enumeraciones](wiki:NucleusWF.Base.Definicion.Variables.ENUM)
  *[Listas Externas](wiki:NucleusWF.Base.Definicion.Variables.FK)
  *[Textos Largos](wiki:NucleusWF.Base.Definicion.Variables.TEXT)
  *[Archivos](wiki:NucleusWF.Base.Definicion.Variables.FILE)

### Parámetros
  *[Lógicas](wiki:NucleusWF.Base.Definicion.Parametros.BOOL)
  *[Números Enteros](wiki:NucleusWF.Base.Definicion.Parametros.INT)
  *[Números Decimales](wiki:NucleusWF.Base.Definicion.Parametros.DOUBLE)
  *[Fechas](wiki:NucleusWF.Base.Definicion.Parametros.DATE)
  *[Textos](wiki:NucleusWF.Base.Definicion.Parametros.STRING)
  *[Estructuras](wiki:NucleusWF.Base.Definicion.Parametros.STRUCT)
  *[Colección de Estructuras](wiki:NucleusWF.Base.Definicion.Parametros.ARRAY)

### Funciones y Controladores
##### Conversión
  *[[wiki:NucleusWF.Base.Definicion.Formulas.ISNULL|IsNull([valor])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.TOBOOLEAN|ToBoolean([valor])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.TONUMBER|ToNumber([valor])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.TODATETIME|ToDateTime([valor])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.TOSTRING|ToString([valor])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.FORMAT|Format([fecha],[formato])]]

##### Lógicas
  *[true](wiki:NucleusWF.Base.Definicion.Formulas.TRUE)
  *[false](wiki:NucleusWF.Base.Definicion.Formulas.FALSE)
  *[[wiki:NucleusWF.Base.Definicion.Formulas.NOT|Not([valor])]]

##### Numéricas
  *[[wiki:NucleusWF.Base.Definicion.Formulas.ABS|Abs([numero])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.NEG|Neg([numero])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.INV|Inv([numero])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.CEIL|Ceil([numero])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.FLOOR|Floor([numero])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.ROUND|Round([numero])]]

##### Fecha y Hora
  *[Now](wiki:NucleusWF.Base.Definicion.Formulas.NOW)
  *[[wiki:NucleusWF.Base.Definicion.Formulas.DATE|Date([fecha/hora])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.TIME|Time([fecha/hora])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.YEAR|Year([fecha/hora])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.MONTH|Month([fecha/hora])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.DAY|Day([fecha/hora])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.WDAY|WDay([fecha/hora])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.HOUR|Hour([fecha/hora])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.MINUTE|Minute([fecha/hora])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.SECOND|Second([fecha/hora])]]

##### Texto
  *[[wiki:NucleusWF.Base.Definicion.Formulas.LEN|Len([texto])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.SUBSTR|SubStr([texto],[inicio],[largo])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.LEFT|Left([texto],[largo])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.RIGHT|Right([texto],[largo])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.NORMALIZE|Normalize([texto])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.UCASE|UCase([texto])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.LCASE|LCase([texto])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.CONTAINS|Contains([texto], [buscar])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.STARTWITH|StartWith([texto], [buscar])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.ENDWITH|EndWith([texto], [buscar])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.SUBSTRBEFORE|SubStrBefore([texto], [buscar])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.SUBSTRAFTER|SubStrAfter([texto], [buscar])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.PADLEFT|PadLeft([texto], [relleno], [largo])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.PADRIGHT|PadRight([texto], [relleno], [largo])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.REPLACE|Replace([texto], [buscar], [reemplazar])]]

##### Colecciones
  *[[wiki:NucleusWF.Base.Definicion.Formulas.SETITEMCURSOR|SetItemCursor([grupo],[indice])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.GETITEMCURSOR|GetItemCursor([grupo])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.GETLENGTH|GetLength([grupo])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.ADDITEM|AddItem([grupo])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.DELITEM|DelItem([grupo])]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.CLEARITEMS|ClearItems([grupo])]]

##### Control y Flujo
  *[[wiki:NucleusWF.Base.Definicion.Formulas.IF|if([condicion]){ } else { }]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.FOREACH|foreach([@variable]){ }]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.FOR|for([@variable],[inicio],[fin]){ }]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.WHILE|while([condición]){ }]]
  *[[wiki:NucleusWF.Base.Definicion.Formulas.DO|do { } while([condición])]]
  *[break](wiki:NucleusWF.Base.Definicion.Formulas.BREAK)
  *[return [valor](wiki:NucleusWF.Base.Definicion.Formulas.RETURN)]

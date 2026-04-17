# JScript String
### Description
Allows manipulation and formatting of text strings and determination and location of substrings within strings.

  newString = new String(["stringLiteral"])

### Arguments
##### newString
Required. The variable name to which the String object is assigned.
##### stringLiteral
Optional. Any group of Unicode characters.

### Remarks
JScript provides escape sequences that you can include in strings to create characters that you cannot type directly. For example, \t specifies a tab character. For more information, see Data Types (Windows Scripting - JScript).

#### Data Types
A string literal is zero or more characters enclosed in single or double quotation marks. A string literal has a primary (primitive) data type of string. A String object is created by using the new Operator, and has a data type of object.

The following example defines a string literal and a string object and determines their data types.

<code>
// Define a string literal and a string object.
var strLit = "This is a string literal.";
var strObj = new String("This is a string object.");

// Display the types of the string literal and object.

alert(typeof strLit);
// Output: string

alert(typeof strObj);
// Output: object
</code>

#### Methods for String Literals
When JScript accesses a method of a primitive string, the string is temporarily converted to a string wrapper object. JScript accesses the method from the wrapper object. The primitive string is treated as if the new operator were used to create it.

The following example applies the toUpperCase method to a primitive string.

<code>
var strLit = "This is a string literal.";
// Return a string converted to uppercase.
// The strLit primitive string is converted to a temporary
// wrapper object that accesses the toUpperCase method.

var result = strLit.toUpperCase();
// This statement is equivalent to the above statement.

var result = (new String(strLit)).toUpperCase();
// Output: THIS IS A STRING LITERAL.
</code>

### Properties
  *[length](wiki:NucleusWF.Base.Definicion.JScript.String.length)

### Methods
  *[anchor](wiki:NucleusWF.Base.Definicion.JScript.String.anchor)
  *[big](wiki:NucleusWF.Base.Definicion.JScript.String.big)
  *[blink](wiki:NucleusWF.Base.Definicion.JScript.String.blink)
  *[bold](wiki:NucleusWF.Base.Definicion.JScript.String.bold)
  *[charAt](wiki:NucleusWF.Base.Definicion.JScript.String.charAt)
  *[charCodeAt](wiki:NucleusWF.Base.Definicion.JScript.String.charCodeAt)
  *[concat](wiki:NucleusWF.Base.Definicion.JScript.String.concat)
  *[fixed](wiki:NucleusWF.Base.Definicion.JScript.String.fixed)
  *[fontcolor](wiki:NucleusWF.Base.Definicion.JScript.String.fontcolor)
  *[fontsize](wiki:NucleusWF.Base.Definicion.JScript.String.fontsize)
  *[fromCharCode](wiki:NucleusWF.Base.Definicion.JScript.String.fromCharCode)
  *[indexOf](wiki:NucleusWF.Base.Definicion.JScript.String.indexOf)
  *[italics](wiki:NucleusWF.Base.Definicion.JScript.String.italics)
  *[lastIndexOf](wiki:NucleusWF.Base.Definicion.JScript.String.lastIndexOf)
  *[link](wiki:NucleusWF.Base.Definicion.JScript.String.link)
  *[localeCompare](wiki:NucleusWF.Base.Definicion.JScript.String.localeCompare)
  *[match](wiki:NucleusWF.Base.Definicion.JScript.String.match)
  *[replace](wiki:NucleusWF.Base.Definicion.JScript.String.replace)
  *[search](wiki:NucleusWF.Base.Definicion.JScript.String.search)
  *[slice](wiki:NucleusWF.Base.Definicion.JScript.String.slice)
  *[small](wiki:NucleusWF.Base.Definicion.JScript.String.small)
  *[split](wiki:NucleusWF.Base.Definicion.JScript.String.split)
  *[strike](wiki:NucleusWF.Base.Definicion.JScript.String.strike)
  *[sub](wiki:NucleusWF.Base.Definicion.JScript.String.sub)
  *[substr](wiki:NucleusWF.Base.Definicion.JScript.String.substr)
  *[substring](wiki:NucleusWF.Base.Definicion.JScript.String.substring)
  *[sup](wiki:NucleusWF.Base.Definicion.JScript.String.sup)
  *[toJSON](wiki:NucleusWF.Base.Definicion.JScript.String.toJSON)
  *[toLocaleLowerCase](wiki:NucleusWF.Base.Definicion.JScript.String.toLocaleLowerCase)
  *[toLocaleUpperCase](wiki:NucleusWF.Base.Definicion.JScript.String.toLocaleUpperCase)
  *[toLowerCase](wiki:NucleusWF.Base.Definicion.JScript.String.toLowerCase)
  *[toUpperCase](wiki:NucleusWF.Base.Definicion.JScript.String.toUpperCase)
  *[toString](wiki:NucleusWF.Base.Definicion.JScript.String.toString)
  *[valueOf](wiki:NucleusWF.Base.Definicion.JScript.String.valueOf)



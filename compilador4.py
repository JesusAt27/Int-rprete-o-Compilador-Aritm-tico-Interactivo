import re

def numero_a_letras_entero(n):
    if n == 0: 
        return "cero"
        
    if n < 0:
        return "menos " + numero_a_letras_entero(abs(n))

    unidades = ["", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez",
                "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte"]
    decenas = ["", "diez", "veinte", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"]
    centenas = ["", "ciento", "doscientos", "trescientos", "cuatrocientos", "quinientos", "seiscientos", "setecientos", "ochocientos", "novecientos"]

    miles_digito = n // 1000
    resto_miles = n % 1000
    
    resultado_partes = []

    if miles_digito > 0:
        if miles_digito == 1:
            resultado_partes.append("mil")
        else:
            texto_miles = numero_a_letras_entero(miles_digito)
            if texto_miles == "uno":
                texto_miles = "un"
            elif texto_miles == "veintiuno":
                texto_miles = "veintiún"
            elif texto_miles.endswith("ciento uno"):
                texto_miles = texto_miles[:-3] + "un"
            elif texto_miles.endswith(" y uno"):
                texto_miles = texto_miles[:-3] + "ún"
            elif texto_miles.endswith("uno") and not texto_miles.endswith("veintiuno"):
                texto_miles = texto_miles[:-3] + "un"
                
            resultado_partes.append(f"{texto_miles} mil")

    if resto_miles > 0:
        c_digito = resto_miles // 100
        r_decena = resto_miles % 100

        if c_digito > 0:
            if c_digito == 1 and r_decena == 0:
                resultado_partes.append("cien")
            else:
                resultado_partes.append(centenas[c_digito])

        if r_decena > 0:
            if r_decena <= 20:
                resultado_partes.append(unidades[r_decena])
            elif r_decena < 30:
                resultado_partes.append("veinti" + unidades[r_decena - 20])
            else:
                dec = r_decena // 10
                uni = r_decena % 10
                if uni == 0:
                    resultado_partes.append(decenas[dec])
                else:
                    resultado_partes.append(f"{decenas[dec]} y {unidades[uni]}")

    return " ".join(resultado_partes)

def numero_a_letras(n):
    n = round(n, 4)
    parte_entera = int(abs(n))
    if parte_entera > 999999:
        raise ValueError("El número supera el rango permitido (-999,999 a 999,999).")

    if n.is_integer():
        return numero_a_letras_entero(int(n))
        
    str_n = f"{n:.4f}".rstrip('0')
    p_entera_str, p_decimal_str = str_n.split('.')
    
    p_entera_val = int(p_entera_str)
    txt_entera = numero_a_letras_entero(p_entera_val)
    if txt_entera == "" and p_entera_val == 0:
        txt_entera = "cero"
    elif n < 0 and p_entera_val == 0:
        txt_entera = "menos cero"

    digitos_map = {"0": "cero", "1": "uno", "2": "dos", "3": "tres", "4": "cuatro", 
                   "5": "cinco", "6": "seis", "7": "siete", "8": "ocho", "9": "nueve"}
    
    txt_decimal_partes = [digitos_map[d] for d in p_decimal_str]
    txt_decimal = " ".join(txt_decimal_partes)
    
    return f"{txt_entera} punto {txt_decimal}"

def lexer(codigo):
    patrones = [
        ('NUM',    r'\d+\.\d+|\d+'),
        ('SUMA',   r'\+'),
        ('RESTA',  r'-'),
        ('MULT',   r'\*'),
        ('DIV',    r'/'),
        ('LPAREN', r'\('),
        ('RPAREN', r'\)'),
        ('SKIP',   r'[ \t]+'), 
    ]
    
    tokens = []
    pos = 0
    while pos < len(codigo):
        match = None
        for tipo, patron in patrones:
            regex = re.compile(patron)
            match = regex.match(codigo, pos)
            if match:
                texto = match.group(0)
                if tipo != 'SKIP':
                    tokens.append((tipo, texto))
                pos = match.end()
                break
        if not match:
            raise SyntaxError(f"Carácter ilegal detectado en la posición {pos}: {codigo[pos]}")
    
    tokens.append(('EOF', '')) 
    return tokens

class NodoNumero:
    def __init__(self, valor, texto):
        self.valor = valor
        self.texto = texto

    def evaluar(self):
        return self.valor, self.texto

    def mostrar_arbol(self, prefijo="", es_ultimo=True):
        print(prefijo + ("└── " if es_ultimo else "├── ") + f"NUM ({self.valor}) -> {self.texto}")

class NodoOpBinaria:
    def __init__(self, izq, op, der):
        self.izq = izq
        self.op = op
        self.der = der

    def evaluar(self):
        izq_val, izq_txt = self.izq.evaluar()
        der_val, der_txt = self.der.evaluar()
        
        if self.op == 'SUMA':
            return izq_val + der_val, f"{izq_txt} más {der_txt}"
        elif self.op == 'RESTA':
            return izq_val - der_val, f"{izq_txt} menos {der_txt}"
        elif self.op == 'MULT':
            return izq_val * der_val, f"{izq_txt} multiplicado por {der_txt}"
        elif self.op == 'DIV':
            if der_val == 0:
                raise ZeroDivisionError("No se puede dividir por cero.")
            return izq_val / der_val, f"{izq_txt} dividido por {der_txt}"

    def mostrar_arbol(self, prefijo="", es_ultimo=True):
        print(prefijo + ("└── " if es_ultimo else "├── ") + f"OP_BINARIA ({self.op})")
        nuevo_prefijo = prefijo + ("    " if es_ultimo else "│   ")
        self.izq.mostrar_arbol(nuevo_prefijo, False)
        self.der.mostrar_arbol(nuevo_prefijo, True)

class NodoOpUnaria:
    def __init__(self, op, nodo):
        self.op = op
        self.nodo = nodo

    def evaluar(self):
        val, txt = self.nodo.evaluar()
        if self.op == 'RESTA':
            return -val, f"menos {txt}"
        return val, txt

    def mostrar_arbol(self, prefijo="", es_ultimo=True):
        print(prefijo + ("└── " if es_ultimo else "├── ") + f"OP_UNARIA ({self.op})")
        nuevo_prefijo = prefijo + ("    " if es_ultimo else "│   ")
        self.nodo.mostrar_arbol(nuevo_prefijo, True)

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.token_actual = self.tokens[self.pos]

    def avanzar(self):
        self.pos += 1
        if self.pos < len(self.tokens):
            self.token_actual = self.tokens[self.pos]

    def consumir(self, tipo_esperado):
        if self.token_actual[0] == tipo_esperado:
            self.avanzar()
        else:
            raise SyntaxError(f"Se esperaba {tipo_esperado} pero se encontró {self.token_actual[0]}")

    def factor(self):
        token = self.token_actual
        
        if token[0] == 'LPAREN':
            self.consumir('LPAREN')
            nodo = self.expresion()
            self.consumir('RPAREN')
            return nodo
            
        elif token[0] == 'RESTA':
            self.consumir('RESTA')
            nodo = self.factor()
            return NodoOpUnaria('RESTA', nodo)
        elif token[0] == 'SUMA':
            self.consumir('SUMA')
            return self.factor()
        elif token[0] == 'NUM':
            val = float(token[1])
            texto = numero_a_letras(val)
            self.consumir('NUM')
            return NodoNumero(val, texto)
        raise SyntaxError(f"Sintaxis inválida. Se esperaba un número o '(' pero se halló: {token[0]}")

    def termino(self):
        nodo_izq = self.factor()
        while self.token_actual[0] in ('MULT', 'DIV'):
            op = self.token_actual[0]
            self.avanzar()
            nodo_der = self.factor()
            nodo_izq = NodoOpBinaria(nodo_izq, op, nodo_der)
        return nodo_izq

    def expresion(self):
        nodo_izq = self.termino()
        while self.token_actual[0] in ('SUMA', 'RESTA'):
            op = self.token_actual[0]
            self.avanzar()
            nodo_der = self.termino()
            nodo_izq = NodoOpBinaria(nodo_izq, op, nodo_der)
        return nodo_izq

if __name__ == "__main__":
    while True:
        print("\n   COMPILADOR INTERACTIVO CON PARÉNTESIS Y DECIMAL  ")
        print("1. Modo Traducción Directa")
        print("2. Modo Inspección de Árbol Sintáctico (AST)")
        print("3. Salir\n")
        
        opcion = input("Selecciona una opción (1-3): ").strip()
        
        if opcion == '3':
            print("¡Hasta luego!")
            break
            
        if opcion in ('1', '2'):
            entrada = input("\nIntroduce la operación (ej: (1 + 2) * 3): ").strip()
            if not entrada:
                continue
                
            try:
                tokens = lexer(entrada)
                analizador = Parser(tokens)
                arbol_ast = analizador.expresion()
                resultado, texto_traducido = arbol_ast.evaluar()
                resultado_letras = numero_a_letras(resultado)
                
                if opcion == '1':
                    print("\n--- RESULTADO DE LA TRADUCCIÓN ---")
                    print(f" -> Resultado Real: {resultado}")
                    print(f" -> Operación Evaluada: {texto_traducido}")
                    print(f" -> Resultado en Letras: {resultado_letras}\n")
                elif opcion == '2':
                    print("\n--- ÁRBOL DE SINTAXIS ABSTRACTA (AST) ---")
                    arbol_ast.mostrar_arbol()
                    print(f"\n -> Evaluación matemática del árbol: {resultado}\n")
                    
            except (SyntaxError, ZeroDivisionError, ValueError) as e:
                print(f"\n[Error de Compilación]: {e}\n")
            except Exception as e:
                print(f"\n[Error Inesperado]: {e}\n")
        else:
            print("\nOpción no válida. Intenta de nuevo.\n")
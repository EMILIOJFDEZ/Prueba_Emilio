import sys

# Esta clase representa una pieza del puzzle con sus lados
class Piezas:
    def __init__(self, piezas_id, lados):
        # Cada pieza tiene un ID único (número) y sus lados en el orden: izquierda, arriba, derecha, abajo
        self.id = piezas_id
        self.lados = lados
        # Los lados funcionan en este orden específico: [izquierda, arriba, derecha, abajo]
        """
        Ejemplo visual de la pieza:
        
        [1, 2, 3, 4]

         ___2___  <- lado superior
        |       |
       1|       |3 <- 1 es la izquierda y 3 es la derecha
        |_______|
            4   <- lado inferior
        
        Nota: el puzzle permite girar las piezas, pero no voltearlas.
        """

    def get_rotaciones(self):
        # Devuelve todas las rotaciones posibles de la pieza en sentido horario
        # Se devuelve como una lista de tuplas únicas
        s = self.lados[:]  # Copiamos la lista de lados para no modificar el original
        rots = []
        for _ in range(4):  # 4 rotaciones posibles: 0°, 90°, 180°, 270°
            rots.append(tuple(s))  # Guardamos la rotación actual como tupla
            # Rotación: movemos cada lado una posición en sentido horario
            # izquierda->arriba, arriba->derecha, derecha->abajo, abajo->izquierda
            s = [s[3], s[0], s[1], s[2]]
        # Eliminamos duplicados por si la pieza es simétrica y genera rotaciones repetidas
        return list(dict.fromkeys(rots))  

# Clase que resuelve el puzzle
class Resolver:
    def __init__(self, width, height, listapiezas):
        self.width = width
        self.height = height
        self.listapiezas = listapiezas
        self.board = [None] * (width * height)
        self.used = [False] * (len(listapiezas) + 1)  # array para marcar piezas ya usadas (indexado por ID de pieza)
        self.found_solutions = []  # aquí guardaremos todas las soluciones únicas
        self.seen_signatures = set()  # conjunto de "firmas" de tableros ya vistos (para evitar duplicados por rotación)

    # Comprueba si una pieza (con una rotación específica) cabe en la posición 'pos' del tablero
    def fits(self, pos, rotation):
        row, col = divmod(pos, self.width) # Calculamos fila y columna de la posición
        left, top, right, bottom = rotation # Desempaquetamos los lados de la pieza

        # Calculamos si es una esquina, borde o interior para controlar los ceros.
        zeros = rotation.count(0)  # contamos cuántos lados son 0 (el borde)
        is_corner = (row in (0, self.height-1)) and (col in (0, self.width-1))  # Si es una esquina devuelve True
        is_edge = not is_corner and (row in (0, self.height-1) or col in (0, self.width-1))  # True si es borde pero no esquina

        # Comprobaciones específicos para bordes y esquinas
        if is_corner and zeros < 2: return False  # las esquinas necesitan al menos 2 lados 0
        if is_edge and zeros != 1: return False   # los bordes necesitan exactamente 1 lado 0
        if not is_corner and not is_edge and zeros != 0: return False  # piezas internas no pueden tener 0

        # Comprobación del lado superior: si está en la primera fila, el top debe ser 0
        if row == 0:
            if top != 0: return False
        else:
            # Si no está en la primera fila, el lado superior debe coincidir con el inferior de la pieza de arriba
            if self.board[pos - self.width][1][3] != top: return False

        # Comprobación del lado izquierdo: si está en la primera columna, left debe ser 0
        if col == 0:
            if left != 0: return False
        else:
            # Si no está en la primera columna, left debe coincidir con right de la pieza de la izquierda
            if self.board[pos - 1][1][2] != left: return False

        # Comprobación del borde derecho
        if col == self.width - 1 and right != 0: return False
        # Comprobación del borde inferior
        if row == self.height - 1 and bottom != 0: return False

        # Si pasa todas las comprobaciones, la pieza encaja
        return True

    # Función recursiva que comprueba todas las combinaciones posibles
    def solve(self, pos=0):
        # Caso base: llegamos al final del tablero
        if pos == len(self.board):
            self.save_unique_solution()  # guardamos la solución única
            return

        # Recorremos todas las piezas
        for p in self.listapiezas:
            if self.used[p.id]: continue  # si ya usamos la pieza, saltamos

            # Prueba todas las rotaciones de la pieza
            for rot in p.get_rotaciones():
                if self.fits(pos, rot):
                    # Si la pieza cabe la colocamos
                    self.board[pos] = (p.id, rot)
                    self.used[p.id] = True
                    self.solve(pos + 1)  # Hacemos una recursión a la siguiente posición
                    # Backtracking: deshacemos los cambios realizados
                    self.used[p.id] = False
                    self.board[pos] = None

    # Guardamos la solución sólo si no está duplicada (incluyendo rotaciones de 90°, 180°, y 270°)
    def save_unique_solution(self):
        grid = []
        for r in range(self.height):
            grid.append([self.board[r * self.width + c][0] for c in range(self.width)])  # guardamos sólo los IDs de las piezas

        grids_to_check = []

        current = grid
        for _ in range(4):
            # Lo pasamos a tupla para fijar su valor y que lo podamos guardar en un set
            grids_to_check.append(tuple(tuple(row) for row in current))
            # Rotación 90° clockwise: zip + reverse filas
            current = [list(reversed(col)) for col in zip(*current)]

        # Si alguna rotación ya ha sido vista, no se guarda
        for g in grids_to_check:
            if g in self.seen_signatures:
                return  # solución duplicada por rotación, no hacer nada

        # Si no se vió antes, guarda la solución
        self.found_solutions.append(grid)
        # Marca todas las rotaciones como vistas para posibles comparaciones futuras
        self.seen_signatures.update(grids_to_check)

    # Función que imprime todas las soluciones encontradas
    def output(self):
        results = []
        for sol in self.found_solutions:
            # Cada fila tendrá sus IDs separados por espacios
            results.append("\n".join(" ".join(map(str, row)) for row in sol))
        # Separamos soluciones con doble salto de línea
        print("\n\n".join(results))

# Función principal: maneja los argumentos y lectura del archivo
def main():
    if len(sys.argv) < 2: return  # si no pasaron el archivo, no se hace nada

    with open(sys.argv[1], 'r') as f:
        # Leemos las líneas y eliminamos las que hay vacías
        lines = [line.strip() for line in f if line.strip()]

    # Primera línea: ancho y alto del puzzle
    w, h = map(int, lines[0].split())
    # Crea una lista de piezas (El ID empieza en 1)
    listapiezas = [Piezas(i, list(map(int, l.split()))) for i, l in enumerate(lines[1:], 1)]

    # Llamamos a resolver
    resolver = Resolver(w, h, listapiezas)
    # Resolución del puzzle
    resolver.solve()
    # Devuelve las soluciones
    resolver.output()

# Ejecuta main si el script funciona bien
if __name__ == "__main__":
    main()
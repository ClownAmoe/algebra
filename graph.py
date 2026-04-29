from collections import deque
from matrix import Matrix


class Graph:
    """
    Граф, побудований з матриці СЛАР.
    Вершини = рядки/стовпці матриці.
    Ребро (i, j) існує, якщо A[i][j] != 0  та  i != j.
    """

    def __init__(self, matrix: Matrix):
        n = matrix.rows
        self.n = n
        self.adj = [[] for _ in range(n)]

        for i in range(n):
            for j in range(n):
                if i != j and abs(matrix.data[i][j]) > 1e-12:
                    if j not in self.adj[i]:
                        self.adj[i].append(j)

        # сортуємо сусідів за ступенем (потрібно для Катхіл-Маккі)
        for i in range(n):
            self.adj[i].sort(key=lambda v: len(self.adj[v]))

    # ------------------------------------------------------------------
    # 1. Перевірка шляху та його довжини
    # ------------------------------------------------------------------

    def bfs_distances(self, start: int) -> list:
        """BFS від start. Повертає масив відстаней (-1 = недосяжно)."""
        dist = [-1] * self.n
        dist[start] = 0
        q = deque([start])
        while q:
            u = q.popleft()
            for v in self.adj[u]:
                if dist[v] == -1:
                    dist[v] = dist[u] + 1
                    q.append(v)
        return dist

    def bfs_path(self, start: int, end: int):
        """BFS: повертає список вершин найкоротшого шляху або []."""
        prev = [-1] * self.n
        visited = [False] * self.n
        visited[start] = True
        q = deque([start])
        while q:
            u = q.popleft()
            if u == end:
                break
            for v in self.adj[u]:
                if not visited[v]:
                    visited[v] = True
                    prev[v] = u
                    q.append(v)

        if not visited[end]:
            return []

        path = []
        cur = end
        while cur != -1:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        return path

    def check_path(self, i: int, j: int):
        """
        Перевіряє наявність шляху від i до j.
        Повертає (exists: bool, length: int, path: list, log: list[str]).
        """
        logs = ["=== Перевірка шляху між вершинами ===",
                f"Від вершини {i + 1} до вершини {j + 1}"]

        if i == j:
            logs.append("Вершини однакові — шлях тривіальний (довжина 0).")
            return True, 0, [i], logs

        path = self.bfs_path(i, j)
        if not path:
            logs.append(f"✗ Шляху від {i + 1} до {j + 1} НЕ ІСНУЄ.")
            return False, -1, [], logs

        length = len(path) - 1
        path_str = " → ".join(str(v + 1) for v in path)
        logs.append(f"✓ Шлях знайдено: {path_str}")
        logs.append(f"  Довжина шляху: {length} ребро(а)")
        return True, length, path, logs

    # ------------------------------------------------------------------
    # 2. Метод Гібса (псевдопериферійна вершина)
    # ------------------------------------------------------------------

    def _bfs_levels(self, start: int):
        """BFS: повертає рівні (список списків) і масив відстаней."""
        dist = self.bfs_distances(start)
        max_d = max(d for d in dist if d != -1)
        levels = [[] for _ in range(max_d + 1)]
        for v, d in enumerate(dist):
            if d != -1:
                levels[d].append(v)
        return levels, dist

    def gibbs_pseudo_peripheral(self, start: int = 0):
        """
        Алгоритм Гібса для знаходження псевдопериферійної вершини.
        Повертає (vertex: int, log: list[str]).
        """
        logs = ["=== Алгоритм Гібса: пошук псевдопериферійної вершини ===",
                f"Стартова вершина: {start + 1}"]

        u = start
        for iteration in range(self.n + 1):
            levels, dist = self._bfs_levels(u)
            ecc_u = len(levels) - 1
            last_level = levels[-1]
            # Серед вершин останнього рівня обираємо з мін. ступенем
            v = min(last_level, key=lambda x: len(self.adj[x]))

            logs.append(
                f"Ітерація {iteration + 1}: u={u + 1}, "
                f"ексцентриситет={ecc_u}, "
                f"останній рівень={[x + 1 for x in last_level]}, "
                f"кандидат v={v + 1} (ступінь {len(self.adj[v])})"
            )

            levels_v, dist_v = self._bfs_levels(v)
            ecc_v = len(levels_v) - 1

            if ecc_v <= ecc_u:
                logs.append(f"✓ Псевдопериферійна вершина: {v + 1}  (ексцентриситет={ecc_u})")
                return v, logs

            u = v

        logs.append(f"Результат (ліміт ітерацій): {u + 1}")
        return u, logs

    # ------------------------------------------------------------------
    # 3. Метод Катхіл-Маккі (Reverse Cuthill-McKee)
    # ------------------------------------------------------------------

    def cuthill_mckee(self):
        """
        Reverse Cuthill-McKee (RCM).
        Повертає (perm: list[int], log: list[str]).
        perm[new_index] = old_index
        """
        logs = ["=== Алгоритм Катхіл-Маккі (Reverse Cuthill-McKee) ==="]

        start, gibbs_logs = self.gibbs_pseudo_peripheral()
        logs.extend(gibbs_logs)
        logs.append(f"\nСтарт BFS (RCM) з вершини {start + 1}")

        visited = [False] * self.n
        order = []

        def bfs_component(root):
            visited[root] = True
            q = deque([root])
            while q:
                u = q.popleft()
                order.append(u)
                # сусіди, відсортовані за ступенем
                nbrs = sorted(
                    [v for v in self.adj[u] if not visited[v]],
                    key=lambda v: len(self.adj[v])
                )
                for v in nbrs:
                    if not visited[v]:
                        visited[v] = True
                        q.append(v)

        bfs_component(start)

        # Обробка незв'язних компонент
        for v in range(self.n):
            if not visited[v]:
                logs.append(f"  Незв'язна компонента — додаємо вершину {v + 1}")
                bfs_component(v)

        perm = list(reversed(order))

        logs.append(f"\nПорядок CM:  {[x + 1 for x in order]}")
        logs.append(f"Порядок RCM: {[x + 1 for x in perm]}")
        logs.append(f"Ширина смуги ДО  перестановки: {self.bandwidth()}")
        logs.append(f"Ширина смуги ПІСЛЯ перестановки: {self.bandwidth(perm)}")

        return perm, logs

    # ------------------------------------------------------------------
    # Допоміжні утиліти
    # ------------------------------------------------------------------

    def bandwidth(self, perm: list = None) -> int:
        """Ширина смуги матриці (з урахуванням перестановки)."""
        if perm is None:
            perm = list(range(self.n))
        inv = [0] * self.n
        for new_idx, old_idx in enumerate(perm):
            inv[old_idx] = new_idx

        bw = 0
        for old_i in range(self.n):
            for old_j in self.adj[old_i]:
                bw = max(bw, abs(inv[old_i] - inv[old_j]))
        return bw

    def reorder_matrix(self, matrix: Matrix, perm: list) -> Matrix:
        """Переставити рядки та стовпці матриці згідно з перестановкою."""
        n = matrix.rows
        data = [[matrix.data[perm[i]][perm[j]] for j in range(n)] for i in range(n)]
        return Matrix(data=data)

    def reorder_vector(self, b: Matrix, perm: list) -> Matrix:
        """Переставити вектор b згідно з перестановкою."""
        data = [[b.data[perm[i]][0]] for i in range(b.rows)]
        return Matrix(data=data)

    def adjacency_str(self) -> str:
        """Текстове представлення списку суміжності."""
        lines = []
        for i, nbrs in enumerate(self.adj):
            nbr_str = ", ".join(str(v + 1) for v in nbrs) if nbrs else "—"
            lines.append(f"  Вершина {i + 1}: {nbr_str}")
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # 3 готові приклади розріджених матриць
    # ------------------------------------------------------------------

    @staticmethod
    def example_sparse_1() -> Matrix:
        """5×5 трьохдіагональна матриця (стрічкова)."""
        n = 5
        data = [[0.0] * n for _ in range(n)]
        for i in range(n):
            data[i][i] = 4.0
            if i > 0:
                data[i][i - 1] = -1.0
                data[i - 1][i] = -1.0
        return Matrix(data=data)

    @staticmethod
    def example_sparse_2() -> Matrix:
        """7×7 розріджена матриця (зірка + деякі додаткові зв'язки)."""
        n = 7
        data = [[0.0] * n for _ in range(n)]
        diag = [10, 8, 6, 9, 7, 5, 11]
        for i in range(n):
            data[i][i] = diag[i]
        edges = [(0, 1), (0, 3), (1, 2), (1, 4), (2, 5), (3, 4), (4, 6), (5, 6)]
        for i, j in edges:
            data[i][j] = -1.0
            data[j][i] = -1.0
        return Matrix(data=data)

    @staticmethod
    def example_sparse_3() -> Matrix:
        """6×6 розріджена SPD матриця з великим бенд-відступом."""
        data = [
            [10, -1,  0,  0, -2,  0],
            [-1,  8,  0, -3,  0,  0],
            [ 0,  0,  9, -1,  0, -2],
            [ 0, -3, -1, 11,  0,  0],
            [-2,  0,  0,  0,  7, -1],
            [ 0,  0, -2,  0, -1,  6],
        ]
        return Matrix(data=[[float(v) for v in row] for row in data])

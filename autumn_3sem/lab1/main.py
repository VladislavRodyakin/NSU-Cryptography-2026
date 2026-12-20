from collections import deque


class MeshPKI:
    def __init__(self, adjacency_list=None, adjacency_matrix=None):
        """
        Архитектура задается либо списком смежности, либо матрицей смежности.
        """
        if adjacency_list is not None:
            self.graph = adjacency_list
        elif adjacency_matrix is not None:
            self.graph = self._matrix_to_list(adjacency_matrix)
        else:
            self.graph = {}

    @staticmethod
    def _matrix_to_list(matrix):
        """Преобразование матрицы смежности в список смежности."""
        nodes = list(matrix.keys())
        graph = {node: [] for node in nodes}
        for u in nodes:
            for v in nodes:
                if matrix[u].get(v, 0) == 1:
                    graph[u].append(v)
        return graph

    def build_trust_chain(self, start_node, target_root):
        """
        Построение цепочки доверия с помощью BFS (поиск кратчайшего пути).
        Возвращает список узлов от start_node до target_root.
        """
        if start_node not in self.graph or target_root not in self.graph:
            return None

        queue = deque([[start_node]])
        visited = {start_node}

        while queue:
            path = queue.popleft()
            current = path[-1]

            if current == target_root:
                return path

            for neighbor in self.graph.get(current, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(path + [neighbor])

        return None  # Цепочка не найдена


# --- Пример использования (Список смежности) ---
# Узлы: Пользователь_А -> ЦС_1 -> ЦС_2 -> Корневой_ЦС
#                     \-> ЦС_3 -> Корневой_ЦС
adj_list = {
    "Пользователь_А": ["ЦС_1", "ЦС_4"],
    "ЦС_1": ["Корневой_ЦС"],
    "Корневой_ЦС": ["ЦС_1"],
    "ЦС_4": ["ЦС_5"],
    "ЦС_5": ["Корневой_ЦС"]
}

mesh_pki = MeshPKI(adjacency_list=adj_list)
chain = mesh_pki.build_trust_chain("Пользователь_А", "Корневой_ЦС")
print("Сетевой PKI (список смежности):", " -> ".join(chain) if chain else "Не найдено")

# --- Пример использования (Матрица смежности) ---
matrix = [
    [0, 1, 0, 1, 0],  # Пользователь_А
    [0, 0, 1, 0, 0],  # ЦС_1
    [1, 0, 0, 0, 0],  # Корневой_ЦС
    [0, 0, 0, 0, 1],  # ЦС_4
    [0, 0, 1, 0, 0],  # ЦС_5
]
nodes = ["Пользователь_А", "ЦС_1", "Корневой_ЦС", "ЦС_4", "ЦС_5"]
adj_matrix = {
    nodes[i]: {nodes[j]: matrix[i][j] for j in range(len(nodes))}
    for i in range(len(nodes))
}

mesh_pki_matrix = MeshPKI(adjacency_matrix=adj_matrix)
chain_matrix = mesh_pki_matrix.build_trust_chain("Пользователь_А", "Корневой_ЦС")
print("Сетевой PKI (матрица смежности):", " -> ".join(chain_matrix) if chain_matrix else "Не найдено")

# ---------------------------------------------
# ---------------------------------------------
# ---------------------------------------------

class HierarchicalPKI:
    def __init__(self, owner_to_ca: dict):
        """
        owner_to_ca: словарь соответствий <владелец ключа, ЦС>
        Пример: {'Иван': 'Отдел_ЦС', 'Отдел_ЦС': 'Корневой_ЦС', 'Корневой_ЦС': None}
        """
        self.owner_to_ca = owner_to_ca

    def build_trust_chain(self, owner: str, target_root: str = None):
        """
        Строит цепочку доверия от владельца ключа до корневого ЦС.
        """
        if owner not in self.owner_to_ca:
            return None

        chain = [owner]
        current = owner
        visited = {owner}

        while True:
            issuer_ca = self.owner_to_ca.get(current)

            # Достигли корня (издатель не указан / None / сам является корнем)
            if issuer_ca is None or issuer_ca == current:
                if target_root is None or current == target_root:
                    return chain
                else:
                    return None

            # Если задан конкретный доверенный корень и мы дошли до него
            if target_root and issuer_ca == target_root:
                chain.append(issuer_ca)
                return chain

            # Защита от циклов (на случай некорректных данных)
            if issuer_ca in visited or issuer_ca not in self.owner_to_ca:
                return None

            visited.add(issuer_ca)
            chain.append(issuer_ca)
            current = issuer_ca


# --- Пример использования ---
hierarchy = {
    "Пользователь_Б": "ЦС_Департамента",
    "ЦС_Департамента": "Промежуточный_ЦС",
    "Промежуточный_ЦС": "Корневой_ЦС",
    "Корневой_ЦС": None,  # Самоподписанный корень
    "Другой_ЦС": "Корневой_ЦС",
}

hier_pki = HierarchicalPKI(hierarchy)

# Построение цепочки от пользователя до корня
trust_chain = hier_pki.build_trust_chain("Пользователь_Б")
print("\nИерархический PKI:")
print(" -> ".join(trust_chain) if trust_chain else "Цепочка не найдена")
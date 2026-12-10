"""Поиск кратчайших путей в ориентированном взвешенном графе."""

from collections.abc import Iterable
from dataclasses import dataclass
from heapq import heappop, heappush


Edge = tuple[int, int, int]
Graph = tuple[tuple[tuple[int, int], ...], ...]


def build_graph(vertex_count: int, edges: Iterable[Edge]) -> Graph:
    """Проверяет дуги и строит списки смежности для вершин от 1 до N."""
    if vertex_count < 1:
        raise ValueError("число вершин должно быть положительным")

    adjacency: list[list[tuple[int, int]]] = [[] for _ in range(vertex_count + 1)]
    for start, end, weight in edges:
        if not (1 <= start <= vertex_count and 1 <= end <= vertex_count):
            raise ValueError(f"вершины дуги {start} -> {end} должны быть в диапазоне 1..{vertex_count}")
        if weight < 0:
            raise ValueError(f"отрицательный вес дуги {start} -> {end}: {weight}")
        adjacency[start].append((end, weight))
    return tuple(tuple(neighbors) for neighbors in adjacency)


@dataclass
class ShortestPaths:
    distance: list[int | None]
    predecessor: list[int | None]
    settled: list[int]

    def path_to(self, target: int) -> list[int] | None:
        """Возвращает последовательность вершин от источника до цели."""
        if not 1 <= target < len(self.distance):
            raise ValueError(f"целевая вершина должна быть в диапазоне 1..{len(self.distance) - 1}")
        if self.distance[target] is None:
            return None

        path = []
        current: int | None = target
        while current is not None:
            path.append(current)
            current = self.predecessor[current]
        return path[::-1]


def dijkstra(graph: Graph, source: int) -> ShortestPaths:
    """Вычисляет расстояния от источника в графе из build_graph."""
    if not 1 <= source < len(graph):
        raise ValueError(f"начальная вершина должна быть в диапазоне 1..{len(graph) - 1}")

    distance: list[int | None] = [None] * len(graph)
    predecessor: list[int | None] = [None] * len(graph)
    settled: list[int] = []
    distance[source] = 0
    heap = [(0, source)]

    while heap:
        current_distance, vertex = heappop(heap)
        if current_distance != distance[vertex]:
            continue  # После улучшения прежняя метка остаётся в куче.

        settled.append(vertex)
        for neighbor, weight in graph[vertex]:
            candidate = current_distance + weight
            previous = distance[neighbor]
            if previous is None or candidate < previous:
                distance[neighbor] = candidate
                predecessor[neighbor] = vertex
                heappush(heap, (candidate, neighbor))

    return ShortestPaths(distance, predecessor, settled)

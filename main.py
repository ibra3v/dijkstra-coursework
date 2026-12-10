"""Консольная программа для демонстрации алгоритма Дейкстры."""

import argparse
import sys
from pathlib import Path

from dijkstra import Edge, Graph, build_graph, dijkstra


def read_graph(path: Path) -> Graph:
    text = path.read_text(encoding="utf-8-sig")
    rows = (line.split("#", 1)[0].split() for line in text.splitlines())
    lines = [row for row in rows if row]
    if not lines or len(lines[0]) != 2:
        raise ValueError("в первой строке ожидаются два числа: N M")
    count, edge_count = map(int, lines[0])
    if edge_count < 0 or len(lines) - 1 != edge_count:
        raise ValueError("число строк с дугами должно совпадать с неотрицательным M")

    edges: list[Edge] = []
    for number, row in enumerate(lines[1:], 1):
        if len(row) != 3:
            raise ValueError(f"дуга {number}: ожидаются три числа u v w")
        start, end, weight = map(int, row)
        edges.append((start, end, weight))
    return build_graph(count, edges)


def format_route(path: list[int] | None) -> str:
    return " -> ".join(map(str, path)) if path is not None else "нет пути"


def main() -> int:
    parser = argparse.ArgumentParser(description="Кратчайшие пути по алгоритму Дейкстры.")
    example = Path(__file__).resolve().parent / "examples" / "demo.txt"
    parser.add_argument("graph", nargs="?", type=Path, default=example, help="файл графа")
    parser.add_argument("source", nargs="?", type=int, default=1, help="номер начальной вершины")
    parser.add_argument("--target", type=int, help="показать путь только до указанной вершины")
    parser.add_argument("--steps", action="store_true", help="показать порядок фиксации вершин")
    args = parser.parse_args()

    try:
        graph = read_graph(args.graph)
        result = dijkstra(graph, args.source)
        if args.target is not None:
            result.path_to(args.target)  # Проверка цели до вывода результатов.
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 2

    print(f"Файл: {args.graph.name}  |  Старт: {args.source}")
    if args.steps:
        order = " -> ".join(f"{v} ({result.distance[v]})" for v in result.settled)
        print(f"Порядок фиксации [вершина (расстояние)]: {order}")
    print(f"{'Вершина':>7}  {'Расстояние':>10}  Маршрут")
    targets = range(1, len(graph)) if args.target is None else (args.target,)
    for target in targets:
        distance = result.distance[target]
        label = "—" if distance is None else str(distance)
        print(f"{target:>7}  {label:>10}  {format_route(result.path_to(target))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

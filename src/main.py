"""CLI-инструмент визуализации графа зависимостей (этап 3)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config, ConfigError, build_config, parse_args, print_config
from fetcher import FetchError, fetch_package_metadata
from graph import Graph
from test_repo import RepoError, load_graph_from_file

def _build_graph_from_npm(graph: Graph, package_name: str, version: str, depth: int, max_depth: int):
    """Рекурсивно (DFS) собирает граф зависимостей из npm registry."""
    if depth > max_depth:
        return
    
    graph.add_node(package_name)
    
    try:
        metadata = fetch_package_metadata(package_name, version)
    except FetchError:
        return 

    deps = metadata.get("dependencies", {})
    for dep_name in deps.keys():
        graph.add_edge(package_name, dep_name)
        _build_graph_from_npm(graph, dep_name, "latest", depth + 1, max_depth)

def _print_dfs_tree(graph: Graph, root: str, max_depth: int):
    """Выводит дерево обхода в консоль."""
    print("\n=== Анализ графа зависимостей (DFS) ===")
    print(f"Стартовый узел: {root}")
    print("Обход графа:")
    visited: set[str] = set()

    def _dfs_print(node: str, depth: int, prefix: str = "") -> None:
        if depth > max_depth:
            print(f"{prefix}└── {node} (лимит глубины)")
            return
        if node in visited:
            print(f"{prefix}└── {node} (цикл/посещен)")
            return
        visited.add(node)
        print(f"{prefix}├── {node}")
        children = graph.children(node)
        for i, child in enumerate(children):
            is_last = (i == len(children) - 1)
            new_prefix = prefix + ("    " if is_last else "│   ")
            _dfs_print(child, depth + 1, new_prefix)

    _dfs_print(root, 0)
    print(f"\nОбход завершен. Всего узлов: {len(visited)}.")

def run_stage_three(config: Config) -> int:
    print_config(config)
    graph = Graph()
    
    if config.test_mode:
        try:
            graph = load_graph_from_file(config.source)
            if config.package not in graph.adjacency:
                graph.add_node(config.package)
        except (RepoError, ValueError) as error:
            print(f"Ошибка сбора данных: {error}", file=sys.stderr)
            return 4
    else:
        try:
            _build_graph_from_npm(graph, config.package, config.version, 0, config.max_depth)
        except Exception as e:
            print(f"Ошибка: {e}", file=sys.stderr)
            return 4

    _print_dfs_tree(graph, config.package, config.max_depth)
    return 0

def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        config = build_config(args)
    except ConfigError as error:
        print(f"Ошибка конфигурации: {error}", file=sys.stderr)
        return 2
    return run_stage_three(config)

if __name__ == "__main__":
    raise SystemExit(main())
"""Human-readable formatting for graph algorithm results."""


def _format_arguments(arguments: dict) -> str:
    if not arguments:
        return "none"
    return ", ".join(f"{name}={value}" for name, value in arguments.items())


def _format_edges(edges, formatter) -> str:
    if not edges:
        return "none"
    return ", ".join(formatter(edge) for edge in edges)


def format_result(algorithm: str, arguments: dict, result: dict) -> str:
    """Format one algorithm result with its name, arguments, and all fields."""
    lines = [f"Algorithm: {algorithm}", f"Arguments: {_format_arguments(arguments)}"]

    if algorithm in ("DFS", "BFS"):
        lines.append("Visit order: " + " -> ".join(map(str, result["visit_order"])))
        lines.append(
            "Tree edges: "
            + _format_edges(result["tree_edges"], lambda edge: f"({edge[0]}, {edge[1]})")
        )
    elif algorithm == "Dijkstra":
        lines.append(f"Status: {result['status']}")
        if result["status"] == "unreachable":
            lines.append("No path found")
        else:
            lines.append("Path: " + " -> ".join(map(str, result["path"])))
            lines.append(f"Total weight: {result['total_weight']}")
    elif algorithm in ("Prim", "Kruskal"):
        lines.append(f"Status: {result['status']}")
        if result["status"] == "msf":
            lines.append("Graph is disconnected; MST does not exist")
            lines.append(f"Component count: {result['component_count']}")
            components = "; ".join(
                "[" + ", ".join(map(str, component)) + "]"
                for component in result["components"]
            )
            lines.append("Components: " + (components or "none"))
            lines.append(
                "MSF edges: "
                + _format_edges(
                    result["edges"], lambda edge: f"({edge[0]}, {edge[1]}, {edge[2]})"
                )
            )
        else:
            lines.append(
                "MST edges: "
                + _format_edges(
                    result["edges"], lambda edge: f"({edge[0]}, {edge[1]}, {edge[2]})"
                )
            )
            lines.append(f"Component count: {result['component_count']}")
            components = "; ".join(
                "[" + ", ".join(map(str, component)) + "]"
                for component in result["components"]
            )
            lines.append("Components: " + (components or "none"))
        lines.append(f"Total weight: {result['total_weight']}")
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")

    return "\n".join(lines)

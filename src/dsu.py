"""Disjoint-set union data structure used by Kruskal's algorithm."""


class DisjointSet:
    """Track disjoint groups of vertices with efficient merge operations."""

    def __init__(self, size: int) -> None:
        if not isinstance(size, int) or isinstance(size, bool) or size < 0:
            raise ValueError("Size must be a non-negative integer.")

        self.parent = list(range(size))
        self.group_size = [1] * size

    def find(self, vertex: int) -> int:
        """Return the representative of ``vertex`` using path compression."""
        self._validate_vertex(vertex)

        root = vertex
        while root != self.parent[root]:
            root = self.parent[root]

        while vertex != root:
            parent = self.parent[vertex]
            self.parent[vertex] = root
            vertex = parent

        return root

    def union(self, first: int, second: int) -> bool:
        """Merge two groups and return whether a merge happened.

        The smaller group becomes a child of the larger group.  Returning
        ``False`` means both vertices already belonged to the same group.
        """
        first_root = self.find(first)
        second_root = self.find(second)
        if first_root == second_root:
            return False

        if self.group_size[first_root] < self.group_size[second_root]:
            first_root, second_root = second_root, first_root

        self.parent[second_root] = first_root
        self.group_size[first_root] += self.group_size[second_root]
        return True

    def _validate_vertex(self, vertex: int) -> None:
        if (
            not isinstance(vertex, int)
            or isinstance(vertex, bool)
            or not 0 <= vertex < len(self.parent)
        ):
            raise ValueError("Vertex must be an integer in the disjoint set.")

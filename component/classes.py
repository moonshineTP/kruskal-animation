"""
classes.py

Defines core data structures shared across the Kruskal Animation App.
Responsible for Graph, Vertex, Edge, and DSU state representations.
"""

from dataclasses import dataclass, field
from typing import List, Dict


@dataclass(frozen=True)
class Vertex:
    """
    Represents a graph vertex.
    Immutable data class.
    """
    id: int
    x: int
    y: int


@dataclass(frozen=True)
class Edge:
    """
    Represents a graph edge.
    Immutable data class.
    """
    id: int
    u: int
    v: int
    weight: int

    def __lt__(self, other: 'Edge') -> bool:
        return self.weight < other.weight


class Graph:
    """
    Represents the input graph.
    Immutable structure during a session.
    """
    def __init__(self, vertices: List[Vertex], edges: List[Edge]):
        self._vertices: Dict[int, Vertex] = {v.id: v for v in vertices}
        self._edges: List[Edge] = edges
        self._n: int = len(vertices)
        self._m: int = len(edges)


    @property
    def vertices(self) -> Dict[int, Vertex]:
        return self._vertices

    @property
    def edges(self) -> List[Edge]:
        return self._edges

    @property
    def n(self) -> int:
        return self._n

    @property
    def m(self) -> int:
        return self._m


    @staticmethod
    def from_file(path: str) -> 'Graph':
        """
        Parses a graph from a .inp file.
        Format:
        N M
        *
        ID X Y
        ...
        *
        U V W
        ...
        """
        with open(path, 'r') as f:
            content = f.read().strip()

        # Split by '*' separator
        parts = [p.strip() for p in content.split('*')]
        
        if len(parts) < 3:
             raise ValueError(f"Invalid graph file format: {path}. Expected 3 sections separated by '*'.")

        # Header
        header_lines = parts[0].split()
        if not header_lines:
             raise ValueError("Empty header")
        
        # n_val = int(header_lines[0]) # Unused, we trust the vertex list length but could validate

        # Vertices
        vertex_lines = parts[1].split('\n')
        vertices = []
        for line in vertex_lines:
            line = line.strip()
            if not line:
                continue
            parts_v = line.split()
            if len(parts_v) >= 3:
                vid, x, y = map(int, parts_v[:3])
                vertices.append(Vertex(vid, x, y))

        # Edges
        edge_lines = parts[2].split('\n')
        edges = []
        eid = 0
        for line in edge_lines:
            line = line.strip()
            if not line:
                continue
            parts_e = line.split()
            if len(parts_e) >= 3:
                u, v, w = map(int, parts_e[:3])
                edges.append(Edge(eid, u, v, w))
                eid += 1

        return Graph(vertices, edges)


    def copy(self) -> 'Graph':
        """
        Returns a new Graph instance.
        """
        return Graph(list(self._vertices.values()), list(self._edges))



class Dsu:
    """
    Disjoint Set Union data structure.
    Holds state (parent, size, rank).
    Strategies for union/find are implemented in algo.py,
    but this class holds the data they operate on.
    """
    
    @dataclass
    class Array:
        """
        Snapshot of DSU state as arrays.
        Used for visualization and internal state.
        """
        parent: List[int]
        size: List[int]
        rank: List[int]

    @dataclass
    class Node:
        """
        Node in the DSU forest view.
        """
        id: int
        children: List['Dsu.Node'] = field(default_factory=list)

    @dataclass
    class Forest:
        """
        Snapshot of DSU state as a forest.
        Used for visualization.
        """
        roots: List['Dsu.Node']

    def __init__(self, n: int):
        self.n = n
        # 1-based indexing, index 0 is unused
        self.array = self.Array(
            parent=list(range(n + 1)),
            size=[1] * (n + 1),
            rank=[0] * (n + 1)
        )

    @property
    def parent(self) -> List[int]:
        return self.array.parent

    @property
    def size(self) -> List[int]:
        return self.array.size

    @property
    def rank(self) -> List[int]:
        return self.array.rank

    def copy(self) -> 'Dsu':
        """
        Creates a deep copy of the DSU state.
        """
        new_dsu = Dsu(self.n)
        new_dsu.array.parent = list(self.parent)
        new_dsu.array.size = list(self.size)
        new_dsu.array.rank = list(self.rank)
        return new_dsu

    def get_array_view(self) -> 'Dsu.Array':
        """
        Returns a snapshot of the internal arrays.
        """
        return self.Array(
            parent=list(self.parent),
            size=list(self.size),
            rank=list(self.rank)
        )

    def get_forest_view(self) -> 'Dsu.Forest':
        """
        Constructs a forest representation of the current DSU state.
        """
        # Create all nodes first
        nodes = {i: self.Node(id=i) for i in range(1, self.n + 1)}
        roots = []

        # Link them based on parent array
        for i in range(1, self.n + 1):
            p = self.parent[i]
            if p == i:
                roots.append(nodes[i])
            else:
                nodes[p].children.append(nodes[i])
        
        # Sort for deterministic output
        roots.sort(key=lambda x: x.id)
        for node in nodes.values():
            node.children.sort(key=lambda x: x.id)

        return self.Forest(roots=roots)

"""
algo.py

Encapsulates Kruskal's algorithm logic and DSU strategies.
Responsible for maintaining algorithm state and advancing iterations.
"""

import abc
from typing import List, Optional, Tuple, Dict, Any
import copy
from .classes import Graph, Dsu, Edge


class FindStrategy(abc.ABC):
    """
    Abstract base class for DSU Find strategies.
    """
    @abc.abstractmethod
    def find(self, dsu: Dsu, node: int) -> int:
        """
        Finds the representative (root) of the set containing node.
        May modify DSU state (e.g., path compression).
        """
        pass


class UnionStrategy(abc.ABC):
    """
    Abstract base class for DSU Union strategies.
    """
    @abc.abstractmethod
    def union(self, dsu: Dsu, root1: int, root2: int) -> None:
        """
        Unions the sets containing root1 and root2.
        Assumes root1 and root2 are distinct roots.
        Modifies DSU state.
        """
        pass


class FindWithTraversal(FindStrategy):
    """
    Find strategy without path compression.
    Simply traverses up the parent pointers.
    """
    def find(self, dsu: Dsu, node: int) -> int:
        current = node
        while dsu.parent[current] != current:
            current = dsu.parent[current]
        return current


class FindWithPathCompression(FindStrategy):
    """
    Find strategy with path compression.
    Makes nodes on the path point directly to the root.
    """
    def find(self, dsu: Dsu, node: int) -> int:
        if dsu.parent[node] == node:
            return node
        dsu.parent[node] = self.find(dsu, dsu.parent[node])
        return dsu.parent[node]


class UnionByRootIndex(UnionStrategy):
    """
    Union strategy based on root index.
    Deterministic: Smaller index becomes parent of larger index.
    """
    def union(self, dsu: Dsu, root1: int, root2: int) -> None:
        # Ensure deterministic behavior: min -> max
        small = min(root1, root2)
        large = max(root1, root2)
        dsu.parent[large] = small
        dsu.size[small] += dsu.size[large]


class UnionBySmallToLargeBySize(UnionStrategy):
    """
    Union strategy: Small to Large by Size.
    The root of the smaller tree points to the root of the larger tree.
    Tie-break: Smaller index becomes parent.
    """
    def union(self, dsu: Dsu, root1: int, root2: int) -> None:
        size1 = dsu.size[root1]
        size2 = dsu.size[root2]

        if size1 < size2:
            dsu.parent[root1] = root2
            dsu.size[root2] += size1
        elif size1 > size2:
            dsu.parent[root2] = root1
            dsu.size[root1] += size2
        else:
            # Tie-break by index
            small = min(root1, root2)
            large = max(root1, root2)
            dsu.parent[large] = small
            dsu.size[small] += size1


class UnionBySmallToLargeByDepth(UnionStrategy):
    """
    Union strategy: Small to Large by Depth (Rank).
    The root of the shallower tree points to the root of the deeper tree.
    Tie-break: Smaller index becomes parent.
    """
    def union(self, dsu: Dsu, root1: int, root2: int) -> None:
        rank1 = dsu.rank[root1]
        rank2 = dsu.rank[root2]

        if rank1 < rank2:
            dsu.parent[root1] = root2
            dsu.size[root2] += dsu.size[root1]
        elif rank1 > rank2:
            dsu.parent[root2] = root1
            dsu.size[root1] += dsu.size[root2]
        else:
            # Tie-break by index
            small = min(root1, root2)
            large = max(root1, root2)
            dsu.parent[large] = small
            dsu.size[small] += dsu.size[large]
            dsu.rank[small] += 1


class KruskalRunner:
    """
    Encapsulates the Kruskal algorithm execution.
    """
    def __init__(self, graph: Graph):
        self._graph = graph
        self._sorted_edges = sorted(graph.edges)
        self._n = graph.n
        
        # Strategies
        self._find_strategy: FindStrategy = FindWithTraversal()
        self._union_strategy: UnionStrategy = UnionByRootIndex()
        
        # State
        self._dsu = Dsu(self._n)
        self._accepted_edges: List[Edge] = []
        self._rejected_edge: Optional[Edge] = None
        self._current_edge_idx = 0
        self._iteration = 0
        
        # Statistics
        self._edges_considered_count = 0
        self._edges_rejected_count = 0
        
    def set_strategies(self, find_strategy: FindStrategy, union_strategy: UnionStrategy):
        """
        Updates the DSU strategies.
        """
        self._find_strategy = find_strategy
        self._union_strategy = union_strategy

    def step_forward(self) -> bool:
        """
        Advances the algorithm by one accepted edge.
        Returns True if an edge was accepted, False if MST is complete or no more edges.
        """
        if len(self._accepted_edges) >= self._n - 1:
            return False
            
        if self._current_edge_idx >= len(self._sorted_edges):
            return False

        # Loop until we accept an edge or run out
        while self._current_edge_idx < len(self._sorted_edges):
            edge = self._sorted_edges[self._current_edge_idx]
            self._current_edge_idx += 1
            self._edges_considered_count += 1
            
            root_u = self._find_strategy.find(self._dsu, edge.u)
            root_v = self._find_strategy.find(self._dsu, edge.v)
            
            if root_u != root_v:
                self._union_strategy.union(self._dsu, root_u, root_v)
                self._accepted_edges.append(edge)
                self._iteration += 1
                self._rejected_edge = None # Clear rejected edge on success
                return True
            else:
                self._rejected_edge = edge
                self._edges_rejected_count += 1
                # Continue loop to find next accepted edge
                
        return False

    def expose_state(self) -> Dict[str, Any]:
        """
        Returns a snapshot of the current state.
        """
        return {
            'accepted_edges': list(self._accepted_edges),
            'rejected_edge': self._rejected_edge,
            'dsu_array': self._dsu.get_array_view(),
            'dsu_forest': self._dsu.get_forest_view(),
            'iteration': self._iteration,
            'mst_weight': sum(e.weight for e in self._accepted_edges),
            'stats': {
                'considered': self._edges_considered_count,
                'rejected': self._edges_rejected_count,
                'total_edges': len(self._sorted_edges)
            }
        }

    def reset(self):
        """
        Resets the algorithm to initial state.
        """
        self._dsu = Dsu(self._n)
        self._accepted_edges = []
        self._rejected_edge = None
        self._current_edge_idx = 0
        self._iteration = 0
        self._edges_considered_count = 0
        self._edges_rejected_count = 0
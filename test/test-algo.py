import sys
import os
import unittest

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from component.classes import Graph, Vertex, Edge
from component.algo import (
    KruskalRunner, 
    FindWithTraversal, 
    FindWithPathCompression, 
    UnionBySmallToLargeBySize, 
    UnionBySmallToLargeByDepth
)


class TestKruskalAlgo(unittest.TestCase):
    def setUp(self):
        # Create a simple graph for testing
        # 1 --(10)-- 2 --(5)-- 3
        # |          |
        # (20)       (15)
        # |          |
        # 4 --(30)-- 5
        #
        # Edges sorted:
        # 2-3 (5)
        # 1-2 (10)
        # 2-5 (15)
        # 1-4 (20)
        # 4-5 (30)
        
        self.vertices = [
            Vertex(1, 0, 0), Vertex(2, 10, 0), Vertex(3, 20, 0),
            Vertex(4, 0, 10), Vertex(5, 10, 10)
        ]
        self.edges = [
            Edge(0, 1, 2, 10),
            Edge(1, 2, 3, 5),
            Edge(2, 1, 4, 20),
            Edge(3, 2, 5, 15),
            Edge(4, 4, 5, 30)
        ]
        self.graph = Graph(self.vertices, self.edges)


    def test_basic_execution(self):
        """Test basic execution with default strategies"""
        runner = KruskalRunner(self.graph)
        
        # Step 1: Accept 2-3 (5)
        self.assertTrue(runner.step_forward())
        state = runner.expose_state()
        self.assertEqual(len(state['accepted_edges']), 1)
        self.assertEqual(state['accepted_edges'][0].weight, 5)
        
        # Step 2: Accept 1-2 (10)
        self.assertTrue(runner.step_forward())
        state = runner.expose_state()
        self.assertEqual(len(state['accepted_edges']), 2)
        self.assertEqual(state['accepted_edges'][1].weight, 10)
        
        # Step 3: Accept 2-5 (15)
        self.assertTrue(runner.step_forward())
        state = runner.expose_state()
        self.assertEqual(len(state['accepted_edges']), 3)
        self.assertEqual(state['accepted_edges'][2].weight, 15)
        
        # Step 4: Accept 1-4 (20)
        self.assertTrue(runner.step_forward())
        state = runner.expose_state()
        self.assertEqual(len(state['accepted_edges']), 4)
        self.assertEqual(state['accepted_edges'][3].weight, 20)
        
        # Step 5: Reject 4-5 (30) - Cycle 4-1-2-5-4
        # step_forward should return False because MST is complete (n-1 = 4 edges)
        self.assertFalse(runner.step_forward())
        
        state = runner.expose_state()
        self.assertEqual(state['mst_weight'], 5 + 10 + 15 + 20)


    def test_strategies_path_compression_union_size(self):
        """Test with Path Compression and Union by Size"""
        runner = KruskalRunner(self.graph)
        runner.set_strategies(FindWithPathCompression(), UnionBySmallToLargeBySize())
        
        # Run to completion
        while runner.step_forward():
            pass
            
        state = runner.expose_state()
        self.assertEqual(len(state['accepted_edges']), 4)
        self.assertEqual(state['mst_weight'], 50)
        
        # Verify DSU structure (indirectly via size)
        # All nodes should be in one set
        dsu = state['dsu_array']
        root = runner._find_strategy.find(runner._dsu, 1)
        self.assertEqual(dsu.size[root], 5)


    def test_strategies_traversal_union_depth(self):
        """Test with Traversal and Union by Depth"""
        runner = KruskalRunner(self.graph)
        runner.set_strategies(FindWithTraversal(), UnionBySmallToLargeByDepth())
        
        while runner.step_forward():
            pass
            
        state = runner.expose_state()
        self.assertEqual(state['mst_weight'], 50)


    def test_strategy_switching(self):
        """Test switching strategies mid-execution"""
        runner = KruskalRunner(self.graph)
        
        # Start with defaults
        runner.step_forward() # 2-3
        
        # Switch to Path Compression + Union by Size
        runner.set_strategies(FindWithPathCompression(), UnionBySmallToLargeBySize())
        runner.step_forward() # 1-2
        
        # Switch to Union by Depth
        runner.set_strategies(FindWithPathCompression(), UnionBySmallToLargeByDepth())
        runner.step_forward() # 2-5
        
        state = runner.expose_state()
        self.assertEqual(len(state['accepted_edges']), 3)
        
        # Ensure consistency
        dsu = state['dsu_array']
        # Check that 1, 2, 3, 5 are in the same set
        root1 = runner._find_strategy.find(runner._dsu, 1)
        root5 = runner._find_strategy.find(runner._dsu, 5)
        self.assertEqual(root1, root5)


    def test_reset(self):
        """Test reset functionality"""
        runner = KruskalRunner(self.graph)
        runner.step_forward()
        runner.step_forward()
        
        runner.reset()
        state = runner.expose_state()
        
        self.assertEqual(state['iteration'], 0)
        self.assertEqual(len(state['accepted_edges']), 0)
        self.assertIsNone(state['rejected_edge'])
        
        # Should be able to run again
        self.assertTrue(runner.step_forward())
        self.assertEqual(runner.expose_state()['accepted_edges'][0].weight, 5)


if __name__ == '__main__':
    unittest.main()

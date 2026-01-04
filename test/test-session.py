import sys
import os
import unittest

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from component.classes import Graph, Vertex, Edge
from component.algo import FindWithTraversal, UnionByRootIndex, FindWithPathCompression, UnionBySmallToLargeBySize
from component.session import KruskalSession


class TestKruskalSession(unittest.TestCase):
    def setUp(self):
        # Simple graph: 1-2 (10), 2-3 (5)
        self.vertices = [Vertex(1, 0, 0), Vertex(2, 10, 0), Vertex(3, 20, 0)]
        self.edges = [Edge(0, 1, 2, 10), Edge(1, 2, 3, 5)]
        self.graph = Graph(self.vertices, self.edges)
        self.session = KruskalSession()


    def test_lifecycle(self):
        """Test full session lifecycle: start -> step -> finish -> stop"""
        self.session.start_session(self.graph, FindWithTraversal(), UnionByRootIndex())
        
        # Initial state
        snap = self.session.get_current_snapshot()
        self.assertIsNotNone(snap)
        if snap is None: return

        self.assertEqual(snap.iteration, 0)
        self.assertEqual(len(snap.accepted_edges), 0)
        self.assertFalse(self.session.finished)
        
        # Step 1: Accept 2-3 (5)
        self.assertTrue(self.session.step_forward())
        snap = self.session.get_current_snapshot()
        self.assertIsNotNone(snap)
        if snap is None: return

        self.assertEqual(snap.iteration, 1)
        self.assertEqual(snap.accepted_edges[0].weight, 5)
        
        # Step 2: Accept 1-2 (10)
        self.assertTrue(self.session.step_forward())
        snap = self.session.get_current_snapshot()
        self.assertIsNotNone(snap)
        if snap is None: return

        self.assertEqual(snap.iteration, 2)
        self.assertEqual(snap.accepted_edges[1].weight, 10)
        
        # Step 3: Finished
        self.assertFalse(self.session.step_forward())
        self.assertTrue(self.session.finished)
        
        # Stop
        self.session.stop_session()
        self.assertIsNone(self.session.get_current_snapshot())
        self.assertFalse(self.session.finished)


    def test_history_navigation(self):
        """Test stepping backward and forward through history"""
        self.session.start_session(self.graph, FindWithTraversal(), UnionByRootIndex())
        
        # Run to end
        while self.session.step_forward():
            pass
            
        # Should be at iteration 2
        snap = self.session.get_current_snapshot()
        self.assertIsNotNone(snap)
        if snap is None: return
        self.assertEqual(snap.iteration, 2)
        
        # Step back
        self.assertTrue(self.session.step_backward())
        snap = self.session.get_current_snapshot()
        self.assertIsNotNone(snap)
        if snap is None: return
        self.assertEqual(snap.iteration, 1)
        
        # Step back again
        self.assertTrue(self.session.step_backward())
        snap = self.session.get_current_snapshot()
        self.assertIsNotNone(snap)
        if snap is None: return
        self.assertEqual(snap.iteration, 0)
        
        # Step back at start (should fail)
        self.assertFalse(self.session.step_backward())
        snap = self.session.get_current_snapshot()
        self.assertIsNotNone(snap)
        if snap is None: return
        self.assertEqual(snap.iteration, 0)
        
        # Step forward (replay)
        self.assertTrue(self.session.step_forward())
        snap = self.session.get_current_snapshot()
        self.assertIsNotNone(snap)
        if snap is None: return
        self.assertEqual(snap.iteration, 1)


    def test_timing(self):
        """Test automatic stepping based on time updates"""
        self.session.start_session(self.graph, FindWithTraversal(), UnionByRootIndex())
        self.session.set_iteration_duration(0.5)
        self.session.resume_session()
        self.assertTrue(self.session.is_playing)
        
        # Update with 0.2s (not enough)
        self.session.update(0.2)
        snap = self.session.get_current_snapshot()
        self.assertIsNotNone(snap)
        if snap is None: return
        self.assertEqual(snap.iteration, 0)
        
        # Update with 0.4s (total 0.6s > 0.5s) -> Should step
        self.session.update(0.4)
        snap = self.session.get_current_snapshot()
        self.assertIsNotNone(snap)
        if snap is None: return
        self.assertEqual(snap.iteration, 1)
        
        # Update with large dt (should handle multiple steps or stop at finish)
        # Here we only have 1 step left.
        self.session.update(2.0)
        self.assertTrue(self.session.finished)
        self.assertFalse(self.session.is_playing)


    def test_pause_resume(self):
        """Test pause and resume functionality"""
        self.session.start_session(self.graph, FindWithTraversal(), UnionByRootIndex())
        self.assertFalse(self.session.is_playing)
        
        self.session.resume_session()
        self.assertTrue(self.session.is_playing)
        
        self.session.pause_session()
        self.assertFalse(self.session.is_playing)
        
        # Update should do nothing when paused
        self.session.update(10.0)
        snap = self.session.get_current_snapshot()
        self.assertIsNotNone(snap)
        if snap is None: return
        self.assertEqual(snap.iteration, 0)


    def test_configuration(self):
        """Test configuration methods"""
        self.session.start_session(self.graph, FindWithTraversal(), UnionByRootIndex())
        
        # Duration bounds
        self.session.set_iteration_duration(0.01)
        self.assertEqual(self.session.iteration_duration, 0.1)
        
        self.session.set_iteration_duration(20.0)
        self.assertEqual(self.session.iteration_duration, 10.0)
        
        # Strategy switching
        # We can't easily inspect the internal runner strategies, 
        # but we can verify the method call doesn't crash and affects future steps if we had a complex graph.
        self.session.set_strategies(FindWithPathCompression(), UnionBySmallToLargeBySize())
        self.assertTrue(self.session.step_forward())


    def test_edge_cases(self):
        """Test edge cases like calling methods before start"""
        # Not started
        self.assertFalse(self.session.step_forward())
        self.assertFalse(self.session.step_backward())
        self.assertIsNone(self.session.get_current_snapshot())
        
        # Resume not started
        self.session.resume_session()
        self.assertFalse(self.session.is_playing)


if __name__ == '__main__':
    unittest.main()

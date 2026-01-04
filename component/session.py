"""
session.py

Orchestrates algorithm execution, state history, and visualization snapshots.
Manages the session lifecycle and timing.
"""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any

from .classes import Graph
from .algo import KruskalRunner, FindStrategy, UnionStrategy


@dataclass(frozen=True)
class KruskalSnapshot:
    """
    Immutable snapshot of the algorithm state for visualization.
    Wraps the dictionary returned by KruskalRunner.expose_state().
    """
    data: Dict[str, Any]

    @property
    def iteration(self) -> int:
        return self.data['iteration']

    @property
    def mst_weight(self) -> int:
        return self.data['mst_weight']
    
    @property
    def accepted_edges(self) -> list:
        return self.data['accepted_edges']
    
    @property
    def rejected_edges(self) -> list:
        return self.data.get('rejected_edges', [])
    
    @property
    def dsu_array(self):
        return self.data['dsu_array']
    
    @property
    def dsu_forest(self):
        return self.data['dsu_forest']
    
    @property
    def stats(self) -> Dict[str, int]:
        return self.data.get('stats', {})


class KruskalSession:
    """
    Manages the Kruskal algorithm session.
    Handles history, timing, and interaction with the runner.
    """
    def __init__(self):
        self._runner: Optional[KruskalRunner] = None
        self._history: List[KruskalSnapshot] = []
        self._view_index: int = -1
        self._is_playing: bool = False
        self._iteration_duration: float = 1.0 # Default 1.0s
        self._time_accumulator: float = 0.0
        self._finished: bool = False


    def start_session(self, graph: Graph, find_strategy: FindStrategy, union_strategy: UnionStrategy):
        """
        Initializes and starts a new session with the given graph and strategies.
        """
        self._runner = KruskalRunner(graph)
        self._runner.set_strategies(find_strategy, union_strategy)
        
        # Initial state (Iteration 0)
        initial_state = self._runner.expose_state()
        self._history = [KruskalSnapshot(initial_state)]
        self._view_index = 0
        self._is_playing = False
        self._time_accumulator = 0.0
        self._finished = False


    def stop_session(self):
        """
        Stops the current session and clears state.
        """
        self._runner = None
        self._history = []
        self._view_index = -1
        self._is_playing = False
        self._finished = False


    def pause_session(self):
        """
        Pauses automatic execution.
        """
        self._is_playing = False


    def resume_session(self):
        """
        Resumes automatic execution.
        """
        if self._runner and not self._finished:
            self._is_playing = True


    def step_forward(self) -> bool:
        """
        Moves the visualization forward by one step.
        If at the end of history, advances the algorithm.
        Returns True if stepped forward, False if at end of algorithm.
        """
        if not self._runner:
            return False

        # If we are viewing past history, just move forward in history
        if self._view_index < len(self._history) - 1:
            self._view_index += 1
            return True

        # If we are at the latest state, try to advance the algorithm
        if self._finished:
            return False

        success = self._runner.step_forward()
        if success:
            new_state = self._runner.expose_state()
            self._history.append(KruskalSnapshot(new_state))
            self._view_index += 1
            return True
        else:
            # Algorithm finished (or no more edges)
            self._finished = True
            self._is_playing = False
            return False


    def step_backward(self) -> bool:
        """
        Moves the visualization backward by one step.
        Returns True if stepped backward, False if at start.
        """
        if not self._runner:
            return False

        if self._view_index > 0:
            self._view_index -= 1
            return True
        return False


    def update(self, dt: float):
        """
        Updates the session timing. Should be called every frame.
        dt: Time delta in seconds.
        """
        if self._is_playing and not self._finished:
            self._time_accumulator += dt
            if self._time_accumulator >= self._iteration_duration:
                # Perform step(s)
                # We usually just do one step per duration interval
                # Reset accumulator, keeping remainder to maintain average speed
                while self._time_accumulator >= self._iteration_duration:
                    self._time_accumulator -= self._iteration_duration
                    if not self.step_forward():
                        break # Finished or stopped


    def get_current_snapshot(self) -> Optional[KruskalSnapshot]:
        """
        Returns the snapshot at the current view index.
        """
        if 0 <= self._view_index < len(self._history):
            return self._history[self._view_index]
        return None


    def set_strategies(self, find_strategy: FindStrategy, union_strategy: UnionStrategy):
        """
        Updates strategies for future algorithm steps.
        """
        if self._runner:
            self._runner.set_strategies(find_strategy, union_strategy)


    def set_iteration_duration(self, duration: float):
        """
        Sets the time duration for each iteration in seconds.
        """
        self._iteration_duration = max(0.1, min(10.0, duration))


    @property
    def is_playing(self) -> bool:
        return self._is_playing

    @property
    def iteration_duration(self) -> float:
        return self._iteration_duration
    
    @property
    def finished(self) -> bool:
        return self._finished

    @property
    def can_step_forward(self) -> bool:
        if not self._runner:
            return False
        # Can step forward if we are in history OR if algorithm is not finished
        return (self._view_index < len(self._history) - 1) or (not self._finished)


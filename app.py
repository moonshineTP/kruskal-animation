"""
app.py

Main entry point for the Kruskal Animation App.
Initializes Pygame, Session, and UI components.
Manages the main application loop.
"""

import sys
import os
import pygame

# Add project root to path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from component.session import KruskalSession
from component.panel import KruskalPanel
from component.board import KruskalBoard


# --- Constants ---
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
PANEL_HEIGHT = 80
FPS = 60

# Gradient Colors
COLOR_BG_TOP = (255, 210, 225)
COLOR_BG_BOTTOM = (255, 235, 210)



class KruskalApp:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Kruskal Algorithm Animator")
        self.window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        # Initialize Components
        self.session = KruskalSession()
        
        # Initialize Board (Visualizer)
        # Board takes up the space below the panel
        self.board = KruskalBoard(
            0, PANEL_HEIGHT, WINDOW_WIDTH, WINDOW_HEIGHT - PANEL_HEIGHT, self.session
        )
        
        # Graph directory
        graph_dir = os.path.join(os.path.dirname(__file__), 'graph')

        # Initialize Panel (Handles graph loading, strategies, and session start)
        # Now passing board instead of session to panel, as requested
        self.panel = KruskalPanel(
            0, 0, WINDOW_WIDTH, PANEL_HEIGHT, self.board, graph_dir
        )


    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0 # Delta time in seconds

            # Event Handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                self.panel.handle_event(event)

            # Update
            self.session.update(dt)
            
            # Sync Panel State
            # Use board proxy properties
            snap = self.board.get_current_snapshot()
            if snap:
                # UI is "finished" (locked forward) only if we can't step forward
                ui_finished = not self.board.can_step_forward
                
                self.panel.update_state(
                    self.board.is_playing, 
                    snap.iteration, 
                    snap.mst_weight,
                    ui_finished,
                    self.board.finished,
                    snap.stats
                )

            # Draw
            self.panel.draw_background(self.window)
            
            self.board.draw(self.window)
            self.panel.draw(self.window)

            pygame.display.flip()

        pygame.quit()
        sys.exit()




if __name__ == "__main__":
    app = KruskalApp()
    app.run()

"""
panel.py

Defines the user interface controls for the Kruskal Animation App.
Implements custom UI widgets (Button, Slider) using Pygame.
Follows the visual style defined in STYLES.md.
"""

import pygame
import math
import os
from typing import Callable, List, Optional, Dict
from .classes import Graph
from .algo import (
    FindWithTraversal, FindWithPathCompression,
    UnionByRootIndex, UnionBySmallToLargeBySize, UnionBySmallToLargeByDepth
)

# --- Style Constants ---
COLOR_PANEL_BG = (255, 220, 200)
COLOR_BORDER = (120, 90, 90)
COLOR_TEXT = (60, 40, 40)
COLOR_BUTTON_NORMAL = (255, 220, 200)
COLOR_BUTTON_HOVER = (255, 235, 210) # Slightly brighter/lighter
COLOR_BUTTON_ACTIVE = (255, 135, 95) # Coral orange
COLOR_BUTTON_DISABLED = (170, 160, 160)
COLOR_DROPDOWN_BG = (255, 245, 235)
COLOR_BG_TOP = (255, 210, 225)
COLOR_BG_BOTTOM = (255, 235, 210)

FONT_SIZE_LABEL = 16
FONT_SIZE_BUTTON = 14

BORDER_WIDTH = 2
BORDER_RADIUS = 8


class UIWidget:
    def __init__(self, x: int, y: int, width: int, height: int):
        self.rect = pygame.Rect(x, y, width, height)
        self.enabled = True
        self.visible = True

    def handle_event(self, event: pygame.event.Event) -> bool:
        return False

    def draw(self, surface: pygame.Surface):
        pass


class Dropdown(UIWidget):
    def __init__(
            self,
            x: int, y: int, width: int, height: int, options: List[str],
            initial_index: int, callback: Callable[[int], None]
        ):
        super().__init__(x, y, width, height)
        self.options = options
        self.selected_index = initial_index
        self.callback = callback
        self.expanded = False
        self.font = pygame.font.SysFont("Arial", FONT_SIZE_LABEL)
        self.hovered_index = -1


    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled or not self.visible:
            return False

        if self.expanded:
            # Check clicks outside to close
            if event.type == pygame.MOUSEBUTTONDOWN:
                # Calculate expanded rect
                expanded_height = len(self.options) * self.rect.height
                expanded_rect = pygame.Rect(self.rect.x, self.rect.bottom, self.rect.width, expanded_height)
                
                if expanded_rect.collidepoint(event.pos):
                    # Clicked inside expanded list
                    idx = (event.pos[1] - self.rect.bottom) // self.rect.height
                    if 0 <= idx < len(self.options):
                        self.selected_index = idx
                        self.expanded = False
                        self.callback(idx)
                        return True
                else:
                    # Clicked outside, just close
                    self.expanded = False
                    # If clicked on the header, consume event so it doesn't re-open immediately
                    if self.rect.collidepoint(event.pos):
                        return True
                    return False # Let other widgets handle it

            elif event.type == pygame.MOUSEMOTION:
                expanded_height = len(self.options) * self.rect.height
                expanded_rect = pygame.Rect(self.rect.x, self.rect.bottom, self.rect.width, expanded_height)
                if expanded_rect.collidepoint(event.pos):
                    self.hovered_index = (event.pos[1] - self.rect.bottom) // self.rect.height
                else:
                    self.hovered_index = -1
                return True

        else:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.rect.collidepoint(event.pos) and event.button == 1:
                    self.expanded = True
                    return True

        return False


    def draw(self, surface: pygame.Surface):
        if not self.visible:
            return

        # Draw main box
        pygame.draw.rect(surface, COLOR_BUTTON_NORMAL, self.rect, border_radius=BORDER_RADIUS)
        pygame.draw.rect(surface, COLOR_BORDER, self.rect, width=BORDER_WIDTH, border_radius=BORDER_RADIUS)

        # Draw selected text
        text = self.options[self.selected_index] if 0 <= self.selected_index < len(self.options) else ""
        # Truncate if too long
        text_surf = self.font.render(text, True, COLOR_TEXT)
        if text_surf.get_width() > self.rect.width - 10:
            # Simple truncation
            text = text[:10] + "..."
            text_surf = self.font.render(text, True, COLOR_TEXT)
             
        text_rect = text_surf.get_rect(midleft=(self.rect.left + 5, self.rect.centery))
        surface.blit(text_surf, text_rect)
        
        # Draw arrow
        arrow_points = [
            (self.rect.right - 15, self.rect.centery - 2),
            (self.rect.right - 5, self.rect.centery - 2),
            (self.rect.right - 10, self.rect.centery + 3)
        ]
        pygame.draw.polygon(surface, COLOR_TEXT, arrow_points)


    def draw_overlay(self, surface: pygame.Surface):
        """Draws the expanded list. Must be called after all other widgets."""
        if not self.visible or not self.expanded:
            return

        item_height = self.rect.height
        total_height = len(self.options) * item_height
        overlay_rect = pygame.Rect(self.rect.x, self.rect.bottom, self.rect.width, total_height)

        # Draw background
        pygame.draw.rect(surface, COLOR_DROPDOWN_BG, overlay_rect)
        pygame.draw.rect(surface, COLOR_BORDER, overlay_rect, width=1)

        for i, option in enumerate(self.options):
            item_rect = pygame.Rect(self.rect.x, self.rect.bottom + i * item_height, self.rect.width, item_height)
            
            # Highlight hover
            if i == self.hovered_index:
                pygame.draw.rect(surface, COLOR_BUTTON_HOVER, item_rect)
            
            # Draw text
            text_surf = self.font.render(option, True, COLOR_TEXT)
            text_rect = text_surf.get_rect(midleft=(item_rect.left + 5, item_rect.centery))
            surface.blit(text_surf, text_rect)
            
            # Divider
            if i < len(self.options) - 1:
                pygame.draw.line(surface, COLOR_BORDER, item_rect.bottomleft, item_rect.bottomright, 1)


class Button(UIWidget):
    def __init__(
            self, x: int, y: int, width: int, height: int,
            text: str, callback: Callable[[], None]
        ):
        super().__init__(x, y, width, height)
        self.text = text
        self.callback = callback
        self.hovered = False
        self.pressed = False
        self.font = pygame.font.SysFont("Arial", FONT_SIZE_BUTTON, bold=True)


    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled or not self.visible:
            return False

        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.hovered and event.button == 1:
                self.pressed = True
                return True
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if self.pressed and event.button == 1:
                self.pressed = False
                if self.hovered:
                    self.callback()
                    return True
        
        return False


    def draw(self, surface: pygame.Surface):
        if not self.visible:
            return

        # Determine color
        if not self.enabled:
            color = COLOR_BUTTON_DISABLED
        elif self.pressed:
            color = COLOR_BUTTON_ACTIVE
        elif self.hovered:
            color = COLOR_BUTTON_HOVER
        else:
            color = COLOR_BUTTON_NORMAL

        # Draw background
        pygame.draw.rect(surface, color, self.rect, border_radius=BORDER_RADIUS)
        
        # Draw border
        pygame.draw.rect(surface, COLOR_BORDER, self.rect, width=BORDER_WIDTH, border_radius=BORDER_RADIUS)

        # Draw text
        text_surf = self.font.render(self.text, True, COLOR_TEXT)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)


class Slider(UIWidget):
    def __init__(
            self, x: int, y: int, width: int, height: int,
            min_val: float, max_val: float, initial: float, callback: Callable[[float], None]
        ):
        super().__init__(x, y, width, height)
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial
        self.callback = callback
        self.dragging = False
        self.handle_width = 16
        self.font = pygame.font.SysFont("Arial", FONT_SIZE_LABEL)


    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled or not self.visible:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos) and event.button == 1:
                self.dragging = True
                self._update_value(event.pos[0])
                return True
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if self.dragging and event.button == 1:
                self.dragging = False
                return True
        
        elif event.type == pygame.MOUSEMOTION:
            if self.dragging:
                self._update_value(event.pos[0])
                return True
        
        return False


    def _update_value(self, mouse_x: int):
        # Clamp mouse_x to slider range
        x = max(self.rect.left, min(mouse_x, self.rect.right))
        ratio = (x - self.rect.left) / self.rect.width
        
        # Exponential scaling: value = min * (max/min)^ratio
        # Ensure min_val > 0 for log scale
        safe_min = max(0.01, self.min_val)
        self.value = safe_min * (self.max_val / safe_min) ** ratio
        
        self.callback(self.value)


    def draw(self, surface: pygame.Surface):
        if not self.visible:
            return

        # Draw track
        track_rect = pygame.Rect(self.rect.left, self.rect.centery - 2, self.rect.width, 4)
        pygame.draw.rect(surface, COLOR_BORDER, track_rect, border_radius=2)

        # Draw handle
        safe_min = max(0.01, self.min_val)
        if self.value <= safe_min:
            ratio = 0.0
        else:
            ratio = math.log(self.value / safe_min) / math.log(self.max_val / safe_min)
            
        handle_x = self.rect.left + ratio * self.rect.width - (self.handle_width / 2)
        handle_rect = pygame.Rect(handle_x, self.rect.top, self.handle_width, self.rect.height)
        
        color = COLOR_BUTTON_ACTIVE if self.dragging else COLOR_BUTTON_NORMAL
        pygame.draw.rect(
            surface, color, handle_rect, border_radius=BORDER_RADIUS
        )
        pygame.draw.rect(
            surface, COLOR_BORDER, handle_rect, width=BORDER_WIDTH, border_radius=BORDER_RADIUS
        )

        # Draw value label
        val_text = f"{self.value:.2f}s"
        text_surf = self.font.render(val_text, True, COLOR_TEXT)
        text_rect = text_surf.get_rect(midtop=(handle_rect.centerx, self.rect.bottom + 2))
        surface.blit(text_surf, text_rect)


class Label(UIWidget):
    def __init__(self, x: int, y: int, text: str, font_size: int = FONT_SIZE_LABEL):
        super().__init__(x, y, 0, 0)
        self.text = text
        self.font = pygame.font.SysFont("Arial", font_size)


    def set_text(self, text: str):
        self.text = text


    def draw(self, surface: pygame.Surface):
        if not self.visible:
            return
        text_surf = self.font.render(self.text, True, COLOR_TEXT)
        surface.blit(text_surf, (self.rect.x, self.rect.y))


class KruskalPanel:
    """
    Top fixed option panel containing all controls.
    Handles interaction logic by delegating to the Board object.
    Also manages graph loading and strategy configuration.
    """
    def __init__(self, x: int, y: int, width: int, height: int, board, graph_dir: str):
        self.rect = pygame.Rect(x, y, width, height)
        self.board = board
        self.graph_dir = graph_dir
        
        # Load graph files
        self.graph_files = [f for f in os.listdir(graph_dir) if f.endswith('.inp')]
        # Sort naturally (inst2 before inst10)
        self.graph_files.sort(key=lambda f: int(''.join(filter(str.isdigit, f))) if any(c.isdigit() for c in f) else f)
        self.current_graph_idx = 0
        self.current_graph: Optional[Graph] = None
        
        # Default Strategies
        self.find_strategy = FindWithTraversal()
        self.union_strategy = UnionByRootIndex()

        self.widgets: List[UIWidget] = []
        self.dropdowns: List[Dropdown] = [] # Keep separate list for drawing order
        
        # Layout configuration
        padding = 10
        btn_height = 28
        center_y = y + (height - btn_height) // 2
        
        # Row 1: Controls
        current_x = padding

        # --- Graph Selection ---
        self.lbl_graph = Label(current_x, y + 5, "Graph:", FONT_SIZE_LABEL)
        self.widgets.append(self.lbl_graph)
        
        self.dd_graph = Dropdown(
            current_x, y + 25, 120, btn_height, self.graph_files, 0, 
            self._handle_graph_change
        )
        self.widgets.append(self.dd_graph)
        self.dropdowns.append(self.dd_graph)
        current_x += 130 + padding

        # --- Find Strategy ---
        self.lbl_find = Label(current_x, y + 5, "Find Strategy:", FONT_SIZE_LABEL)
        self.widgets.append(self.lbl_find)
        
        find_opts = ["Traversal", "Path Compression"]
        self.dd_find = Dropdown(current_x, y + 25, 140, btn_height,
        find_opts, 0, self._handle_strategy_change
        )
        self.widgets.append(self.dd_find)
        self.dropdowns.append(self.dd_find)
        current_x += 150 + padding
        
        # --- Union Strategy ---
        self.lbl_union = Label(current_x, y + 5, "Union Strategy:", FONT_SIZE_LABEL)
        self.widgets.append(self.lbl_union)
        
        union_opts = ["Root Index", "Size", "Depth"]
        self.dd_union = Dropdown(current_x, y + 25, 100, btn_height,
        union_opts, 0, self._handle_strategy_change
        )
        self.widgets.append(self.dd_union)
        self.dropdowns.append(self.dd_union)
        current_x += 110 + padding

        # --- Playback Controls ---
        self.btn_start = Button(current_x, center_y, 60, btn_height,
        "New", self._on_start
        )
        self.widgets.append(self.btn_start)
        current_x += 60 + padding

        self.btn_reset = Button(current_x, center_y, 60, btn_height,
        "Reset", self._on_reset
        )
        self.widgets.append(self.btn_reset)
        current_x += 60 + padding

        self.btn_back = Button(current_x, center_y, 30, btn_height,
        "<", self._on_step_back
        )
        self.widgets.append(self.btn_back)
        current_x += 30 + padding

        self.btn_pause_play = Button(current_x, center_y, 50, btn_height,
        "Play", self._on_play_pause
        )
        self.widgets.append(self.btn_pause_play)
        current_x += 50 + padding

        self.btn_fwd = Button(current_x, center_y, 30, btn_height,
        ">", self._on_step_fwd
        )
        self.widgets.append(self.btn_fwd)
        current_x += 30 + padding

        # --- Speed Control ---
        self.lbl_speed = Label(current_x, y + 5, "Speed:", FONT_SIZE_LABEL)
        self.widgets.append(self.lbl_speed)
        
        self.slider_speed = Slider(current_x, y + 25, 100, btn_height, 
        0.1, 10.0, 1.0, self._on_set_speed
        )
        self.widgets.append(self.slider_speed)
        current_x += 110 + padding

        # --- Info Labels ---
        self.lbl_info = Label(current_x, center_y, "Iterations: 0")
        self.widgets.append(self.lbl_info)
        
        # --- Stats Overlay (Hidden by default) ---
        self.show_stats = False
        self.stats_data = {}
        
        # Initial Load
        if self.graph_files:
            self._load_graph(0)
            self._start_new_session()


    def _load_graph(self, idx: int):
        if 0 <= idx < len(self.graph_files):
            self.current_graph_idx = idx
            filename = self.graph_files[idx]
            try:
                self.current_graph = Graph.from_file(os.path.join(self.graph_dir, filename))
            except Exception as e:
                print(f"Error loading graph {filename}: {e}")
                self.current_graph = None


    def _start_new_session(self):
        if self.current_graph:
            self.board.start_session(self.current_graph, self.find_strategy, self.union_strategy)


    def _handle_graph_change(self, idx: int):
        self._load_graph(idx)
        self._start_new_session()


    def _handle_strategy_change(self, idx: int):
        # Determine strategies based on dropdown indices
        find_idx = self.dd_find.selected_index
        union_idx = self.dd_union.selected_index
        
        if find_idx == 0:
            self.find_strategy = FindWithTraversal()
        else:
            self.find_strategy = FindWithPathCompression()
            
        if union_idx == 0:
            self.union_strategy = UnionByRootIndex()
        elif union_idx == 1:
            self.union_strategy = UnionBySmallToLargeBySize()
        else:
            self.union_strategy = UnionBySmallToLargeByDepth()
            
        self.board.set_strategies(self.find_strategy, self.union_strategy)


    def _on_start(self):
        self._start_new_session()
        self.show_stats = False


    def _on_reset(self):
        self.board.stop_session()
        self._start_new_session()
        self.show_stats = False


    def _on_step_back(self):
        self.board.step_backward()


    def _on_play_pause(self):
        if self.board.is_playing:
            self.board.pause_session()
        else:
            self.board.resume_session()


    def _on_step_fwd(self):
        self.board.step_forward()


    def _on_set_speed(self, val):
        self.board.set_iteration_duration(val)


    def update_state(
            self, is_playing: bool, iteration: int, mst_weight: int, ui_finished: bool,
            algorithm_done: bool, stats: Optional[Dict] = None
        ):
        self.btn_pause_play.text = "Pause" if is_playing else "Play"
        self.lbl_info.set_text(f"Iterations: {iteration}")
        
        # Fix: Allow stepping back even if finished
        self.btn_back.enabled = True 
        
        # Play button is frozen if algorithm is done (until reset)
        if algorithm_done:
            self.btn_pause_play.enabled = False
        else:
            self.btn_pause_play.enabled = True

        # Forward button is disabled if we can't step forward (end of history)
        if ui_finished:
            self.btn_fwd.enabled = False
            # Show stats if we are at the end
            self.show_stats = True
            if stats:
                self.stats_data = stats.copy()
                self.stats_data['mst_weight'] = mst_weight
        else:
            self.btn_fwd.enabled = True
            self.show_stats = False


    def handle_event(self, event: pygame.event.Event):
        # Handle dropdowns first (they might be expanded on top)
        for dd in self.dropdowns:
            if dd.handle_event(event):
                return # Consumed

        for widget in self.widgets:
            if widget not in self.dropdowns:
                if widget.handle_event(event):
                    break 


    def draw(self, surface: pygame.Surface):
        # Draw panel background
        pygame.draw.rect(surface, COLOR_PANEL_BG, self.rect)
        pygame.draw.line(surface, COLOR_BORDER, self.rect.bottomleft,
        self.rect.bottomright, width=BORDER_WIDTH
        )

        # Draw widgets
        for widget in self.widgets:
            widget.draw(surface)
            
        # Draw dropdown overlays last
        for dd in self.dropdowns:
            dd.draw_overlay(surface)
            
        # Draw Stats Overlay if finished
        if self.show_stats and self.stats_data:
            self._draw_stats(surface)


    def draw_background(self, surface: pygame.Surface):
        """Draws the application background gradient."""
        width, height = surface.get_size()
        for y in range(height):
            ratio = y / height
            r = COLOR_BG_TOP[0] + (COLOR_BG_BOTTOM[0] - COLOR_BG_TOP[0]) * ratio
            g = COLOR_BG_TOP[1] + (COLOR_BG_BOTTOM[1] - COLOR_BG_TOP[1]) * ratio
            b = COLOR_BG_TOP[2] + (COLOR_BG_BOTTOM[2] - COLOR_BG_TOP[2]) * ratio
            pygame.draw.line(surface, (int(r), int(g), int(b)), (0, y), (width, y))


    def _draw_stats(self, surface: pygame.Surface):
        # Draw a semi-transparent box in top right
        box_width = 200
        box_height = 120

        # Position at bottom right of forest view
        forest_rect = self.board.dsu_forest_rect
        x = forest_rect.right - box_width - 20
        y = forest_rect.bottom - box_height - 20

        # Define box rect
        rect = pygame.Rect(x, y, box_width, box_height)
        
        # Shadow
        s = pygame.Surface((box_width, box_height))
        s.set_alpha(200)
        s.fill((255, 255, 255))
        surface.blit(s, (x, y))

        # Border
        pygame.draw.rect(surface, COLOR_BORDER, rect, width=2)

        # Draw stats text
        font = pygame.font.SysFont("Arial", FONT_SIZE_LABEL)
        title = pygame.font.SysFont("Arial", FONT_SIZE_LABEL, bold=True)\
                        .render("Session Statistics", True, COLOR_TEXT)
        surface.blit(title, (x + 10, y + 10))

        lines = [
            f"Total Edges: {self.stats_data.get('total_edges', 0)}",
            f"Considered: {self.stats_data.get('considered', 0)}",
            f"Rejected: {self.stats_data.get('rejected', 0)}",
            f"MST Weight: {self.stats_data.get('mst_weight', 0)}",
        ]
        
        curr_y = y + 35
        for line in lines:
            surf = font.render(line, True, COLOR_TEXT)
            surface.blit(surf, (x + 10, curr_y))
            curr_y += 20

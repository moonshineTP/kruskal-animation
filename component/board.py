"""
board.py

Visualizes the graph and DSU state.
Orchestrates rendering and animation logic.
Acts as the bridge between the UI (Panel) and the Logic (Session).
"""
from typing import Tuple, Optional

import pygame
from .classes import Graph, Vertex
from .session import KruskalSession, KruskalSnapshot


# --- Style Constants (from STYLES.md) ---
# Color Constants
COLOR_NODE_FILL = (255, 210, 225) # Light pink
COLOR_NODE_BORDER = (60, 40, 40) # Dark brown
COLOR_EDGE_DEFAULT = (170, 160, 160) # Warm gray
COLOR_EDGE_CONSIDER = (255, 165, 0) # Orange glow (approx)
COLOR_EDGE_ACCEPTED = (255, 135, 95) # Coral orange
COLOR_EDGE_REJECTED = (0, 200, 0) # Green
COLOR_TEXT = (60, 40, 40)

# Size Constants
NODE_RADIUS_BASE = 16
EDGE_WIDTH_DEFAULT = 2
EDGE_WIDTH_ACCEPTED = 4
EDGE_WIDTH_REJECTED = 3

# DSU Visualization Constants
DSU_NODE_RADIUS = 12
DSU_LEVEL_HEIGHT = 50
DSU_SIBLING_SPACING = 40

# Font Constants
FONT_NAME = "Arial"
LARGE_FONT_SIZE = 16
MEDIUM_FONT_SIZE = 14
SMALL_FONT_SIZE = 12

class GraphRepresenter:
    """
    Handles rendering of the graph structure (vertices and edges).
    """
    def __init__(self, graph: Graph, rect: pygame.Rect):
        self.graph = graph
        self.rect = rect
        self.font = pygame.font.SysFont(FONT_NAME, LARGE_FONT_SIZE, bold=True)
        self.edge_font = pygame.font.SysFont(FONT_NAME, MEDIUM_FONT_SIZE, bold=True)

        # Calculate scaling to fit graph in rect
        self.scale_x = 1.0
        self.scale_y = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self._calculate_layout()


    def _calculate_layout(self):
        if not self.graph.vertices:
            return

        min_x = min(v.x for v in self.graph.vertices.values())
        max_x = max(v.x for v in self.graph.vertices.values())
        min_y = min(v.y for v in self.graph.vertices.values())
        max_y = max(v.y for v in self.graph.vertices.values())

        graph_width = max_x - min_x
        graph_height = max_y - min_y

        # Add padding
        padding = 40
        avail_width = self.rect.width - 2 * padding
        avail_height = self.rect.height - 2 * padding

        if graph_width > 0:
            self.scale_x = avail_width / graph_width
        if graph_height > 0:
            self.scale_y = avail_height / graph_height

        # Keep aspect ratio? Usually better for graphs
        scale = min(self.scale_x, self.scale_y) if graph_width > 0 and graph_height > 0 else 1.0
        self.scale_x = scale
        self.scale_y = scale

        # Center
        content_width = graph_width * scale
        content_height = graph_height * scale

        # Centering offsets
        self.offset_x = (
            self.rect.left + padding + (avail_width - content_width) / 2 - min_x * scale
        )
        self.offset_y = (
            self.rect.top + padding + (avail_height - content_height) / 2 - min_y * scale
        )


    def _get_screen_pos(self, v: Vertex) -> Tuple[int, int]:
        return (int(v.x * self.scale_x + self.offset_x), int(v.y * self.scale_y + self.offset_y))


    def draw(self, surface: pygame.Surface, snapshot: Optional[KruskalSnapshot]):
        # Draw Label
        label = self.font.render("Graph Visualization", True, COLOR_TEXT)
        surface.blit(label, (self.rect.left + 10, self.rect.top + 5))

        # Draw Edges
        accepted_ids = set(e.id for e in snapshot.accepted_edges) if snapshot else set()
        rejected_ids = set(e.id for e in snapshot.rejected_edges) if snapshot else set()

        # Draw non-highlighted edges first
        for edge in self.graph.edges:
            u_pos = self._get_screen_pos(self.graph.vertices[edge.u])
            v_pos = self._get_screen_pos(self.graph.vertices[edge.v])
            
            # Configure style based on state
            color = COLOR_EDGE_DEFAULT
            width = EDGE_WIDTH_DEFAULT
            if edge.id in accepted_ids:
                color = COLOR_EDGE_ACCEPTED
                width = EDGE_WIDTH_ACCEPTED
            elif edge.id in rejected_ids:
                color = COLOR_EDGE_REJECTED
                width = EDGE_WIDTH_REJECTED

            pygame.draw.line(surface, color, u_pos, v_pos, width)
            
            # Draw weight
            mid_x = (u_pos[0] + v_pos[0]) // 2
            mid_y = (u_pos[1] + v_pos[1]) // 2
            
            # Draw background for weight for readability
            weight_surf = self.edge_font.render(str(edge.weight), True, COLOR_TEXT)
            bg_rect = weight_surf.get_rect(center=(mid_x, mid_y))
            bg_rect.inflate_ip(4, 4)
            pygame.draw.rect(surface, (255, 255, 255), bg_rect, border_radius=4)
            surface.blit(weight_surf, weight_surf.get_rect(center=(mid_x, mid_y)))

        # Draw Vertices
        for v in self.graph.vertices.values():
            pos = self._get_screen_pos(v)
            pygame.draw.circle(surface, COLOR_NODE_FILL, pos, NODE_RADIUS_BASE)
            pygame.draw.circle(surface, COLOR_NODE_BORDER, pos, NODE_RADIUS_BASE, 2)
            
            id_surf = self.font.render(str(v.id), True, COLOR_TEXT)
            surface.blit(id_surf, id_surf.get_rect(center=pos))


class DsuForestRepresenter:
    """
    Visualizes the DSU state as a forest of trees.
    """
    def __init__(self, rect: pygame.Rect):
        self.rect = rect
        self.font = pygame.font.SysFont(FONT_NAME, MEDIUM_FONT_SIZE)


    def _get_subtree_leaves(self, node) -> int:
        if not node.children:
            return 1
        return sum(self._get_subtree_leaves(child) for child in node.children)


    def draw(self, surface: pygame.Surface, snapshot: Optional[KruskalSnapshot]):
        if not snapshot:
            return
            
        forest = snapshot.dsu_forest
        if not forest:
            return

        # Tree layout algorithm:
        # Allocate width proportional to the number of leaves in the subtree.
        # This prevents deep, narrow subtrees from being squeezed into tiny widths.
        label = self.font.render("DSU Forest", True, COLOR_TEXT)
        surface.blit(label, (self.rect.left + 10, self.rect.top + 5))

        roots = forest.roots
        if not roots:
            return
            
        # Calculate total leaves for all roots to allocate section widths
        total_root_leaves = sum(self._get_subtree_leaves(r) for r in roots)
        if total_root_leaves == 0: 
            return
        
        current_x = self.rect.left
        
        # Draw each tree
        for root in roots:
            leaves = self._get_subtree_leaves(root)
            section_width = (leaves / total_root_leaves) * self.rect.width
            
            root_x = current_x + section_width / 2
            root_y = self.rect.top + 40
            
            self._draw_subtree(surface, root, root_x, root_y, section_width, 0)
            
            current_x += section_width


    def _draw_subtree(self, surface: pygame.Surface, node, x: float, y: float, width: float, depth: int):
        # Draw node
        pygame.draw.circle(surface, COLOR_NODE_FILL, (int(x), int(y)), DSU_NODE_RADIUS)
        pygame.draw.circle(surface, COLOR_NODE_BORDER, (int(x), int(y)), DSU_NODE_RADIUS, 1)
        
        # Draw node id
        text = self.font.render(str(node.id), True, COLOR_TEXT)
        surface.blit(text, text.get_rect(center=(int(x), int(y))))


        # //// Draw children recursively
        children = node.children
        if not children:
            return

        child_y = y + DSU_LEVEL_HEIGHT

        # Calculate weights (leaves) for children
        child_leaves = [self._get_subtree_leaves(c) for c in children]
        total_leaves = sum(child_leaves)

        # Start from left edge of the sector
        current_x = x - width / 2

        for i, child in enumerate(children):
            # Proportional width allocation
            w_ratio = child_leaves[i] / total_leaves
            c_width = width * w_ratio
            
            c_center_x = current_x + c_width / 2
            
            # Draw edge to parent
            pygame.draw.line(
                surface, COLOR_EDGE_DEFAULT, (int(x), int(y + DSU_NODE_RADIUS)), 
                (int(c_center_x), int(child_y - DSU_NODE_RADIUS)), 1
            )

            self._draw_subtree(surface, child, c_center_x, child_y, c_width, depth + 1)

            current_x += c_width


class DsuArrayRepresenter:
    """
    Visualizes the DSU state as an array.
    """
    def __init__(self, rect: pygame.Rect):
        self.rect = rect
        self.font = pygame.font.SysFont("Consolas", MEDIUM_FONT_SIZE)
        self.label_font = pygame.font.SysFont("Arial", MEDIUM_FONT_SIZE)

    def draw(self, surface: pygame.Surface, snapshot: Optional[KruskalSnapshot]):
        if not snapshot:
            return
            
        dsu_array = snapshot.dsu_array
        if not dsu_array:
            return
            
        # dsu_array is a Dsu.Array object, which has a 'parent' list
        # We skip index 0 as it's unused in 1-based indexing
        parents = dsu_array.parent
        n = len(parents) - 1 # Actual number of elements
        
        cell_width = min(42, (self.rect.width - 20) / n)
        cell_height = 32
        start_x = self.rect.left + (self.rect.width - n * cell_width) / 2
        start_y = self.rect.centery
        
        # Draw Label
        label = self.label_font.render("Parent Array", True, COLOR_TEXT)
        surface.blit(label, (self.rect.left + 10, self.rect.top + 5))

        for i in range(1, n + 1):
            x = start_x + (i - 1) * cell_width
            rect = pygame.Rect(x, start_y, cell_width, cell_height)
            
            # Draw cell
            pygame.draw.rect(surface, (255, 255, 255), rect)
            pygame.draw.rect(surface, COLOR_NODE_BORDER, rect, 1)
            
            # Draw index (top)
            idx_surf = self.label_font.render(str(i), True, COLOR_TEXT)
            surface.blit(idx_surf, idx_surf.get_rect(midbottom=(rect.centerx, rect.top - 2)))
            
            # Draw value (center)
            val = parents[i]
            val_surf = self.font.render(str(val), True, COLOR_TEXT)
            surface.blit(val_surf, val_surf.get_rect(center=rect.center))


class KruskalBoard:
    """
    Main visualization component.
    Composes GraphRepresenter and DSU representers.
    """
    def __init__(self, x: int, y: int, width: int, height: int, session: KruskalSession):
        self.rect = pygame.Rect(x, y, width, height)
        self.session = session
        
        # Layout: Graph on left (60%), DSU on right (40%)
        graph_width = int(width * 0.6)
        dsu_width = width - graph_width
        
        self.graph_rect = pygame.Rect(x, y, graph_width, height)
        
        # DSU Layout: Forest on top (70%), Array on bottom (30%)
        dsu_forest_height = int(height * 0.7)
        dsu_array_height = height - dsu_forest_height
        
        self.dsu_forest_rect = pygame.Rect(x + graph_width, y, dsu_width, dsu_forest_height)
        self.dsu_array_rect = pygame.Rect(x + graph_width, y + dsu_forest_height, dsu_width, dsu_array_height)
        
        self.graph_rep: Optional[GraphRepresenter] = None
        self.dsu_forest_rep = DsuForestRepresenter(self.dsu_forest_rect)
        self.dsu_array_rep = DsuArrayRepresenter(self.dsu_array_rect)
        
        self.current_graph_id = -1 # To detect graph changes


    def update_graph(self, graph: Graph):
        # Re-initialize graph representer if graph changes
        if graph and id(graph) != self.current_graph_id:
            self.graph_rep = GraphRepresenter(graph, self.graph_rect)
            self.current_graph_id = id(graph)


    def draw(self, surface: pygame.Surface):
        # Draw backgrounds/borders for sections
        # Graph Area
        # pygame.draw.rect(surface, (255, 255, 255), self.graph_rect, 1) # Debug border
        
        # DSU Area Background
        pygame.draw.rect(surface, (255, 245, 240), self.dsu_forest_rect)
        pygame.draw.rect(surface, (255, 240, 235), self.dsu_array_rect)
        
        # Borders
        pygame.draw.line(surface, COLOR_NODE_BORDER, self.graph_rect.topright, self.graph_rect.bottomright, 2)
        pygame.draw.line(surface, COLOR_NODE_BORDER, self.dsu_forest_rect.bottomleft, self.dsu_forest_rect.bottomright, 2)

        snapshot = self.session.get_current_snapshot()
        
        if self.graph_rep:
            self.graph_rep.draw(surface, snapshot)
            
        self.dsu_forest_rep.draw(surface, snapshot)
        self.dsu_array_rep.draw(surface, snapshot)


    # --- Proxy methods for Session Control (as requested) ---
    def start_session(self, graph: Graph, find_strategy, union_strategy):
        self.update_graph(graph)
        self.session.start_session(graph, find_strategy, union_strategy)

    def stop_session(self):
        self.session.stop_session()

    def pause_session(self):
        self.session.pause_session()

    def resume_session(self):
        self.session.resume_session()

    def step_forward(self):
        self.session.step_forward()

    def step_backward(self):
        self.session.step_backward()
        
    def set_iteration_duration(self, duration: float):
        self.session.set_iteration_duration(duration)
        
    def set_strategies(self, find_strategy, union_strategy):
        self.session.set_strategies(find_strategy, union_strategy)


    @property
    def is_playing(self):
        return self.session.is_playing
        
    @property
    def finished(self):
        return self.session.finished
        
    @property
    def can_step_forward(self):
        return self.session.can_step_forward
        
    def get_current_snapshot(self):
        return self.session.get_current_snapshot()

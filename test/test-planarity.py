import sys
import os
import glob

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from component.classes import Graph

def on_segment(p, q, r):
    """Checks if point q lies on segment pr"""
    if (q[0] <= max(p[0], r[0]) and q[0] >= min(p[0], r[0]) and
        q[1] <= max(p[1], r[1]) and q[1] >= min(p[1], r[1])):
        return True
    return False

def orientation(p, q, r):
    """
    0: Collinear
    1: Clockwise
    2: Counterclockwise
    """
    val = (q[1] - p[1]) * (r[0] - q[0]) - (q[0] - p[0]) * (r[1] - q[1])
    if val == 0: return 0
    return 1 if val > 0 else 2

def do_intersect(p1, q1, p2, q2):
    """
    Check if segment p1q1 intersects segment p2q2
    """
    o1 = orientation(p1, q1, p2)
    o2 = orientation(p1, q1, q2)
    o3 = orientation(p2, q2, p1)
    o4 = orientation(p2, q2, q1)

    # General case
    if o1 != o2 and o3 != o4:
        return True

    # Special Cases
    # p1, q1 and p2 are collinear and p2 lies on segment p1q1
    if o1 == 0 and on_segment(p1, p2, q1): return True
    if o2 == 0 and on_segment(p1, q2, q1): return True
    if o3 == 0 and on_segment(p2, p1, q2): return True
    if o4 == 0 and on_segment(p2, q1, q2): return True

    return False

def test_graph_planarity(graph_path):
    print(f"Testing {os.path.basename(graph_path)}...")
    try:
        g = Graph.from_file(graph_path)
    except Exception as e:
        print(f"  Failed to load graph: {e}")
        return False

    edges = g.edges
    vertices = g.vertices
    
    collision_found = False
    
    for i in range(len(edges)):
        for j in range(i + 1, len(edges)):
            e1 = edges[i]
            e2 = edges[j]
            
            # Check if they share a vertex
            if e1.u == e2.u or e1.u == e2.v or e1.v == e2.u or e1.v == e2.v:
                continue
                
            # Get coordinates
            p1 = (vertices[e1.u].x, vertices[e1.u].y)
            q1 = (vertices[e1.v].x, vertices[e1.v].y)
            p2 = (vertices[e2.u].x, vertices[e2.u].y)
            q2 = (vertices[e2.v].x, vertices[e2.v].y)
            
            if do_intersect(p1, q1, p2, q2):
                print(f"  Intersection found between Edge {e1.id} ({e1.u}-{e1.v}) and Edge {e2.id} ({e2.u}-{e2.v})")
                collision_found = True
                break
        if collision_found:
            break
            
    if not collision_found:
        print("  Planarity check PASSED")
        return True
    else:
        print("  Planarity check FAILED")
        return False

def main():
    graph_dir = os.path.join(os.path.dirname(__file__), '../graph')
    inp_files = glob.glob(os.path.join(graph_dir, '*.inp'))
    
    if not inp_files:
        print("No .inp files found in graph directory.")
        return

    all_passed = True
    for f in inp_files:
        if not test_graph_planarity(f):
            all_passed = False
            
    if all_passed:
        print("\nAll graphs passed planarity check.")
        sys.exit(0)
    else:
        print("\nSome graphs failed planarity check.")
        sys.exit(1)

if __name__ == "__main__":
    main()

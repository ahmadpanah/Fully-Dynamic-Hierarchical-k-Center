import numpy as np
import matplotlib.pyplot as plt
from typing import List, Dict, Tuple, Optional
import random
import math

# ==============================================================================
# PART 1: THE MATHEMATICAL ENGINE
# Implementation of "Fully Dynamic Hierarchical k-Center" (Theorem 1)
# ==============================================================================

class Point:
    """A point in the d-dimensional space with hierarchical links."""
    def __init__(self, coords: np.ndarray, uid: int):
        self.coords = coords
        self.uid = uid
        self.parent: Optional['Point'] = None
        self.children: List['Point'] = []
        self.levels: List[int] = [] # Levels i where this point is a representative

    def __repr__(self):
        return f"P{self.uid}"

class DynamicHierarchicalKCenter:
    """
    Maintains a dynamic hierarchical clustering.
    The core algorithm from Schmidt & Sohler (2019).
    """
    def __init__(self, delta: int, d: int):
        self.delta = delta
        self.d = d
        # Number of hierarchy levels
        self.M = int(np.ceil(math.log2(math.sqrt(d) * delta))) + 2
        
        # The Sets P_i. Key: Grid Cell, Value: Point Object
        self.levels: List[Dict[Tuple[int, ...], Point]] = [{} for _ in range(self.M)]
        
        # Quick lookup for points
        self.points: Dict[int, Point] = {}

    def _get_grid_cell(self, coords: np.ndarray, level: int) -> Tuple[int, ...]:
        """Calculates the hash key for a point at a specific hierarchy level."""
        # Grid cell diameter grows as 2^level
        diameter = 2 ** level
        side_len = diameter / math.sqrt(self.d)
        if side_len < 1: side_len = 1
        
        grid_coords = tuple(int(c // side_len) for c in coords)
        return grid_coords

    def insert(self, coords: np.ndarray, uid: int):
        """
        Inserts a point into the hierarchy. 
        Time: O_d(log Delta * log n).
        """
        if uid in self.points:
            return

        p = Point(coords, uid)
        self.points[uid] = p
        
        # Try to insert from bottom up
        current_p = p
        for i in range(self.M):
            cell_key = self._get_grid_cell(current_p.coords, i)
            level_map = self.levels[i]
            
            if cell_key not in level_map:
                # Empty cell: This point becomes a representative here
                level_map[cell_key] = current_p
                current_p.levels.append(i)
                current_p.parent = None # Independent at this level
            else:
                # Occupied cell: Link to the existing point and stop climbing
                q = level_map[cell_key]
                current_p.parent = q
                q.children.append(current_p)
                break

    def delete(self, uid: int):
        """
        Deletes a point and promotes children if necessary.
        Time: O_d(log^2 Delta * log n).
        """
        if uid not in self.points:
            return
            
        p = self.points[uid]
        
        # Remove p from all levels
        for i in p.levels:
            cell_key = self._get_grid_cell(p.coords, i)
            if self.levels[i].get(cell_key) == p:
                del self.levels[i][cell_key]
        
        # Remove from parent's child list
        if p.parent:
            if p in p.parent.children:
                p.parent.children.remove(p)
        
        # Promote children to fill the gap
        for child in list(p.children):
            self._try_promote(child)
            
        del self.points[uid]

    def _try_promote(self, p: Point):
        """Attempts to move a point up the hierarchy now that space is available."""
        p.parent = None
        for i in range(self.M):
            cell_key = self._get_grid_cell(p.coords, i)
            level_map = self.levels[i]
            
            if cell_key not in level_map:
                # Take the spot
                level_map[cell_key] = p
                if i not in p.levels:
                    p.levels.append(i)
                p.parent = None
            else:
                # Link to existing point
                q = level_map[cell_key]
                p.parent = q
                if p not in q.children:
                    q.children.append(p)
                break

    def get_k_centers(self, k: int) -> List[Point]:
        """Returns the representatives for the k-center clustering."""
        if k <= 0: return []
        
        # Find highest level i where |Pi| <= k
        target_level = -1
        sizes = [len(l) for l in self.levels]
        
        for i in range(self.M - 1, -1, -1):
            if sizes[i] <= k:
                target_level = i
                break
        
        if target_level == -1: target_level = self.M - 1
        return list(self.levels[target_level].values())


# ==============================================================================
# PART 2: THE CONTAINER SECURITY LAYER
# Application Logic (Orchestrator) wrapping the engine
# ==============================================================================

class ContainerSecurityOrchestrator:
    def __init__(self):
        # Initialize Engine with Delta=100, d=2 (2D for visualization)
        self.engine = DynamicHierarchicalKCenter(delta=100, d=2)
        self.containers = {} # uid -> metadata
        
        # For visualization
        self.point_coords = {} # uid -> coords

    def on_container_start(self, container_id, image_type):
        """
        Triggered when a container starts.
        1. Vectorizes behavior.
        2. Inserts into Engine.
        3. Determines Domain.
        4. Applies Security Policy.
        """
        print(f"--> [START] Container: {container_id} (Type: {image_type})")
        
        # 1. Mock Vectorization
        # We map 'image_type' to a region in 2D space to simulate behavioral similarity
        # Web -> (20,20), DB -> (80,80), Malicious -> (50,50)
        base_centers = {
            "Web": np.array([20.0, 20.0]),
            "DB": np.array([80.0, 80.0]),
            "Malicious": np.array([50.0, 50.0])
        }
        
        base = base_centers.get(image_type, np.array([50.0, 50.0]))
        # Add random noise to simulate unique syscall signatures
        noise = np.random.normal(0, 5, 2)
        behavior_vector = base + noise
        
        self.point_coords[container_id] = behavior_vector

        # 2. Insertion
        self.engine.insert(behavior_vector, container_id)
        
        # 3. Determine Domain (Assume we want k=3 security domains for this demo)
        k = 3
        rep_uid = self._get_representative(container_id, k)
        
        # 4. Enforcement
        if rep_uid == container_id:
            print(f"    [SECURITY] NEW DOMAIN HEAD: {container_id}. Creating Isolated Sandbox.")
            self._apply_sandbox(container_id)
        else:
            print(f"    [SECURITY] JOIN DOMAIN: Led by {rep_uid}. Inheriting Policies.")
            self._inherit_policy(container_id, rep_uid)
            
        self.containers[container_id] = {
            'image': image_type,
            'rep': rep_uid
        }

    def on_container_stop(self, container_id):
        print(f"--> [STOP] Container: {container_id}")
        self.engine.delete(container_id)
        if container_id in self.point_coords:
            del self.point_coords[container_id]

    def _get_representative(self, uid, k):
        """Finds the domain head for this container."""
        centers = self.engine.get_k_centers(k)
        center_ids = {c.uid for c in centers}
        
        if uid in center_ids:
            return uid
        
        # Walk up the tree
        if uid in self.engine.points:
            curr = self.engine.points[uid]
            while curr:
                if curr.uid in center_ids:
                    return curr.uid
                curr = curr.parent
        return uid

    def _apply_sandbox(self, uid):
        # In real life: K8s NetworkPolicy deny all
        pass

    def _inherit_policy(self, uid, rep):
        # In real life: Apply rules from Domain Head
        pass


# ==============================================================================
# PART 3: VISUALIZATION & MAIN LOOP
# ==============================================================================

def visualize(orchestrator):
    plt.clf()
    
    # Plot all points
    if not orchestrator.point_coords: return
    
    all_ids = list(orchestrator.point_coords.keys())
    coords = np.array([orchestrator.point_coords[i] for i in all_ids])
    
    # Determine colors based on Image Type
    colors = []
    for cid in all_ids:
        img = orchestrator.containers[cid]['image']
        if img == 'Web': colors.append('blue')
        elif img == 'DB': colors.append('green')
        else: colors.append('red')
        
    plt.scatter(coords[:, 0], coords[:, 1], c=colors, s=100, zorder=2)
    
    # Draw Hierarchy Links (from Level 2 usually)
    k = 3
    centers = orchestrator.engine.get_k_centers(k)
    
    # Mark Centers
    center_coords = []
    for c in centers:
        plt.text(c.coords[0]+2, c.coords[1]+2, f"Head\n{c.uid}", fontsize=9, fontweight='bold')
        center_coords.append(c.coords)
        
    # Draw lines
    for cid in all_ids:
        curr = orchestrator.engine.points.get(cid)
        while curr and curr.parent:
            # Only draw lines between levels for clarity
            p1 = curr.coords
            p2 = curr.parent.coords
            plt.plot([p1[0], p2[0]], [p1[1], p2[1]], 'k-', alpha=0.2, zorder=1)
            curr = curr.parent
            # Limit depth of drawing to avoid clutter
            # if some condition: break

    plt.title(f"Dynamic Container Security Domains (k={k})")
    plt.xlim(0, 100)
    plt.ylim(0, 100)
    plt.grid(True, linestyle='--')
    plt.pause(0.01)

def main():
    print("--- Dynamic Container Security Simulation ---")
    
    # Setup visualization
    plt.ion()
    plt.figure(figsize=(8, 8))
    
    orchestrator = ContainerSecurityOrchestrator()
    
    # Scenario: Spin up services
    # 1. Web Cluster
    orchestrator.on_container_start("Web-01", "Web")
    orchestrator.on_container_start("Web-02", "Web")
    orchestrator.on_container_start("Web-03", "Web")
    
    # 2. DB Cluster
    orchestrator.on_container_start("DB-01", "DB")
    orchestrator.on_container_start("DB-02", "DB")
    
    # 3. Outlier/Malicious
    orchestrator.on_container_start("Mal-01", "Malicious")
    
    visualize(orchestrator)
    
    print("\n--- Event: Scaling Down (Deleting Web-01) ---")
    # If Web-01 was the head, Web-02 or 03 should get promoted
    orchestrator.on_container_stop("Web-01")
    
    visualize(orchestrator)
    
    print("\n--- Event: Adding more Web traffic ---")
    orchestrator.on_container_start("Web-04", "Web")
    orchestrator.on_container_start("Web-05", "Web")
    
    visualize(orchestrator)
    
    plt.ioff()
    plt.show()

if __name__ == "__main__":
    main()
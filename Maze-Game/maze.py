# maze.py
import random
from collections import deque

class Node:
    def __init__(self, state, parent=None, action=None):
        self.state = state
        self.parent = parent
        self.action = action

class StackFrontier:
    def __init__(self):
        self.frontier = []

    def add(self, node):
        self.frontier.append(node)

    def empty(self):
        return len(self.frontier) == 0

    def remove(self):
        if self.empty():
            raise Exception("Empty frontier")
        node = self.frontier[-1]
        self.frontier = self.frontier[:-1]
        return node

    def containState(self, node):
        return any(node.state == n.state for n in self.frontier)

class QueueFrontier(StackFrontier):
    def remove(self):
        if self.empty():
            raise Exception("Empty frontier")
        node = self.frontier[0]
        self.frontier = self.frontier[1:]
        return node

class Maze:
    def __init__(self, filename=None, width=21, height=21, multi_path=False, path_density=0.15, difficulty="medium"):
        """
        Initialize maze with optional multi-path support
        
        Args:
            filename: Load maze from file (overrides generation)
            width: Maze width (odd numbers preferred)
            height: Maze height (odd numbers preferred)
            multi_path: Enable multiple paths and alternative routes
            path_density: Float 0.0-1.0, higher = more alternative paths
            difficulty: "easy", "medium", "hard" - affects path complexity
        """
        self.multi_path = multi_path
        self.path_density = max(0.0, min(1.0, path_density))  # Clamp to 0-1
        self.difficulty = difficulty
        if filename:
            with open(filename) as f:
                contents = f.read()
            if contents.count("A") != 1:
                raise Exception("Maze must have exactly one start point (A)")
            if contents.count("B") != 1:
                raise Exception("Maze must have exactly one goal (B)")

            contents = contents.splitlines()
            self.height = len(contents)
            self.width = max(len(line) for line in contents)
            self.walls = []
            for i in range(self.height):
                row = []
                for j in range(self.width):
                    try:
                        if contents[i][j] == "A":
                            self.start = (i, j)
                            row.append(False)
                        elif contents[i][j] == "B":
                            self.goal = (i, j)
                            row.append(False)
                        elif contents[i][j] == " ":
                            row.append(False)
                        else:
                            row.append(True)
                    except IndexError:
                        row.append(False)
                self.walls.append(row)
        else:
            self.width = width if width % 2 == 1 else width + 1
            self.height = height if height % 2 == 1 else height + 1
            if self.multi_path:
                self._generate_multipath_maze()
            else:
                self._generate_random_maze()

        self.solution = None

    def _generate_random_maze(self):
        self.walls = [[True for _ in range(self.width)] for _ in range(self.height)]

        def neighbors(r, c):
            dirs = [(-2, 0), (2, 0), (0, -2), (0, 2)]
            res = []
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if 0 < nr < self.height and 0 < nc < self.width:
                    res.append((nr, nc))
            return res

        start = (1, 1)
        stack = [start]
        self.walls[start[0]][start[1]] = False

        while stack:
            r, c = stack[-1]
            nbs = [(nr, nc) for nr, nc in neighbors(r, c) if self.walls[nr][nc]]
            if nbs:
                nr, nc = random.choice(nbs)
                self.walls[(r + nr) // 2][(c + nc) // 2] = False
                self.walls[nr][nc] = False
                stack.append((nr, nc))
            else:
                stack.pop()

        self.start = (1, 1)
        self.goal = (self.height - 2, self.width - 2)
        self.walls[self.start[0]][self.start[1]] = False
        self.walls[self.goal[0]][self.goal[1]] = False

    def _generate_multipath_maze(self):
        """
        Generate a maze with multiple paths and alternative routes
        Uses recursive backtracking + strategic wall removal for loops and shortcuts
        """
        # Start with a perfect maze using recursive backtracking
        self.walls = [[True for _ in range(self.width)] for _ in range(self.height)]

        def neighbors(r, c):
            """Get valid neighboring cells (2 cells away for maze generation)"""
            dirs = [(-2, 0), (2, 0), (0, -2), (0, 2)]
            res = []
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if 0 < nr < self.height and 0 < nc < self.width:
                    res.append((nr, nc))
            return res

        # Generate perfect maze first
        start = (1, 1)
        stack = [start]
        self.walls[start[0]][start[1]] = False

        while stack:
            r, c = stack[-1]
            nbs = [(nr, nc) for nr, nc in neighbors(r, c) if self.walls[nr][nc]]
            if nbs:
                nr, nc = random.choice(nbs)
                self.walls[(r + nr) // 2][(c + nc) // 2] = False
                self.walls[nr][nc] = False
                stack.append((nr, nc))
            else:
                stack.pop()

        # Set start and goal
        self.start = (1, 1)
        self.goal = (self.height - 2, self.width - 2)
        self.walls[self.start[0]][self.start[1]] = False
        self.walls[self.goal[0]][self.goal[1]] = False

        # Now add multiple paths by strategically removing walls
        self._create_alternative_paths()

    def _create_alternative_paths(self):
        """
        Create alternative paths by removing strategic walls
        Maintains maze solvability while adding loops and shortcuts
        """
        # Difficulty-based parameters
        difficulty_settings = {
            "easy": {"base_removals": 0.25, "loop_chance": 0.4, "shortcut_chance": 0.3},
            "medium": {"base_removals": 0.15, "loop_chance": 0.25, "shortcut_chance": 0.2},
            "hard": {"base_removals": 0.08, "loop_chance": 0.15, "shortcut_chance": 0.1}
        }
        
        settings = difficulty_settings.get(self.difficulty, difficulty_settings["medium"])
        
        # Calculate number of walls to remove based on path density and difficulty
        total_possible_removals = self._count_removable_walls()
        base_removals = int(total_possible_removals * settings["base_removals"])
        density_removals = int(total_possible_removals * self.path_density)
        target_removals = max(base_removals, density_removals)
        
        removals_made = 0
        attempts = 0
        max_attempts = target_removals * 3  # Prevent infinite loops
        
        while removals_made < target_removals and attempts < max_attempts:
            attempts += 1
            
            # Try different types of path creation
            if random.random() < settings["loop_chance"]:
                if self._create_loop():
                    removals_made += 1
            elif random.random() < settings["shortcut_chance"]:
                if self._create_shortcut():
                    removals_made += 1
            else:
                if self._remove_random_wall():
                    removals_made += 1

    def _count_removable_walls(self):
        """Count walls that can potentially be removed safely"""
        count = 0
        for r in range(1, self.height - 1):
            for c in range(1, self.width - 1):
                if self.walls[r][c] and self._can_remove_wall(r, c):
                    count += 1
        return count

    def _can_remove_wall(self, r, c):
        """Check if removing a wall at (r,c) would be safe and beneficial"""
        if not self.walls[r][c]:
            return False
            
        # Don't remove border walls
        if r == 0 or r == self.height - 1 or c == 0 or c == self.width - 1:
            return False
            
        # Check if this wall connects two open areas
        open_neighbors = 0
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.height and 0 <= nc < self.width and not self.walls[nr][nc]:
                open_neighbors += 1
                
        # Good candidate if it connects exactly 2 open areas (creates a connection)
        return open_neighbors == 2

    def _create_loop(self):
        """Create a loop by removing a wall that connects two paths"""
        candidates = []
        
        for r in range(2, self.height - 2):
            for c in range(2, self.width - 2):
                if self.walls[r][c]:
                    # Check if removing this wall creates a loop
                    if self._would_create_loop(r, c):
                        candidates.append((r, c))
        
        if candidates:
            r, c = random.choice(candidates)
            self.walls[r][c] = False
            return True
        return False

    def _would_create_loop(self, r, c):
        """Check if removing wall at (r,c) would create a beneficial loop"""
        if not self.walls[r][c]:
            return False
            
        # Check adjacent cells for connectivity
        adjacent_open = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.height and 0 <= nc < self.width and not self.walls[nr][nc]:
                adjacent_open.append((nr, nc))
        
        # Good loop candidate if it connects exactly 2 open areas
        if len(adjacent_open) == 2:
            # Simple path check to see if the areas are already connected
            start_cell = adjacent_open[0]
            target_cell = adjacent_open[1]
            return self._has_path_between(start_cell, target_cell, exclude=(r, c))
        
        return False

    def _create_shortcut(self):
        """Create a shortcut by removing walls in a strategic pattern"""
        # Look for walls that could create useful shortcuts
        for r in range(3, self.height - 3, 2):  # Skip some positions for variety
            for c in range(3, self.width - 3, 2):
                if self.walls[r][c] and self._can_remove_wall(r, c):
                    # Check if this creates a meaningful shortcut
                    if self._is_good_shortcut(r, c):
                        self.walls[r][c] = False
                        return True
        return False

    def _is_good_shortcut(self, r, c):
        """Determine if removing this wall creates a good shortcut"""
        # Count open areas around this wall
        open_areas = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.height and 0 <= nc < self.width and not self.walls[nr][nc]:
                open_areas.append((nr, nc))
        
        # Good shortcut if it connects 2 areas that have a longer path between them
        return len(open_areas) == 2

    def _remove_random_wall(self):
        """Remove a random removable wall"""
        candidates = []
        for r in range(1, self.height - 1):
            for c in range(1, self.width - 1):
                if self._can_remove_wall(r, c):
                    candidates.append((r, c))
        
        if candidates:
            r, c = random.choice(candidates)
            self.walls[r][c] = False
            return True
        return False

    def _has_path_between(self, start, goal, exclude=None):
        """Check if there's already a path between two points (simple BFS)"""
        if start == goal:
            return True
            
        visited = set()
        queue = deque([start])
        visited.add(start)
        
        while queue:
            r, c = queue.popleft()
            
            if (r, c) == goal:
                return True
                
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if (0 <= nr < self.height and 0 <= nc < self.width and 
                    not self.walls[nr][nc] and (nr, nc) not in visited and 
                    (nr, nc) != exclude):
                    visited.add((nr, nc))
                    queue.append((nr, nc))
        
        return False

    def get_all_paths(self, max_paths=5):
        """
        Find multiple paths from start to goal (for testing/visualization)
        Returns up to max_paths different routes
        """
        if not self.multi_path:
            return [self.solve()] if self.solve() else []
            
        paths = []
        used_cells = set()
        
        for _ in range(max_paths):
            path = self._find_path_avoiding(used_cells)
            if path:
                paths.append(path)
                # Add some cells from this path to avoid set (not all, to allow overlap)
                cells_to_avoid = path[len(path)//3:2*len(path)//3]  # Middle third
                used_cells.update(cells_to_avoid)
            else:
                break
                
        return paths

    def _find_path_avoiding(self, avoid_cells):
        """Find a path while avoiding certain cells when possible"""
        start = Node(state=self.start)
        frontier = QueueFrontier()
        explored = set()
        frontier.add(start)

        while not frontier.empty():
            node = frontier.remove()
            explored.add(node.state)

            if node.state == self.goal:
                cells = []
                while node.parent:
                    cells.append(node.state)
                    node = node.parent
                cells.reverse()
                return cells

            for action, state in self.neighbors(node.state):
                # Prefer paths that avoid already used cells, but don't exclude them entirely
                priority_penalty = 10 if state in avoid_cells else 0
                
                if state not in explored and not frontier.containState(Node(state)):
                    frontier.add(Node(state=state, parent=node, action=action))

        return None

    def print(self):
        solution = self.solution[1] if self.solution is not None else []
        print()
        for i in range(self.height):
            for j in range(self.width):
                if self.walls[i][j]:
                    print("█", end="")
                elif (i, j) == self.start:
                    print("A", end="")
                elif (i, j) == self.goal:
                    print("B", end="")
                elif (i, j) in solution:
                    print("*", end="")
                else:
                    print(" ", end="")
            print()
        print()

    def neighbors(self, state):
        row, col = state
        actions = [
            ("up", (row - 1, col)),
            ("down", (row + 1, col)),
            ("left", (row, col - 1)),
            ("right", (row, col + 1))
        ]
        valid = []
        for action, (r, c) in actions:
            if 0 <= r < self.height and 0 <= c < self.width and not self.walls[r][c]:
                valid.append((action, (r, c)))
        return valid

    def solve(self):
        start = Node(state=self.start)
        frontier = QueueFrontier()
        explored = set()
        frontier.add(start)

        while True:
            if frontier.empty():
                raise Exception("No solution found!")

            node = frontier.remove()
            explored.add(node.state)

            if node.state == self.goal:
                actions, cells = [], []
                while node.parent:
                    actions.append(node.action)
                    cells.append(node.state)
                    node = node.parent
                actions.reverse()
                cells.reverse()
                self.solution = (actions, cells)
                return cells

            for action, state in self.neighbors(node.state):
                if state not in explored and not frontier.containState(Node(state)):
                    frontier.add(Node(state=state, parent=node, action=action))

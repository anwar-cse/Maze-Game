#!/usr/bin/env python3
"""
Multi-Path Maze Generation Example
This file demonstrates how to use and configure the new multi-path maze generation features.
"""

import maze as mz

def demonstrate_multipath_features():
    """
    Demonstrate different multi-path maze configurations
    """
    print("=== MULTI-PATH MAZE GENERATION DEMO ===\n")
    
    # Example 1: Basic multi-path maze
    print("1. Basic Multi-Path Maze (Medium difficulty, 15% path density)")
    maze1 = mz.Maze(width=21, height=21, multi_path=True, path_density=0.15, difficulty="medium")
    paths1 = maze1.get_all_paths(max_paths=3)
    print(f"   Found {len(paths1)} different paths")
    if paths1:
        path_lengths = [len(path) for path in paths1]
        print(f"   Path lengths: {path_lengths}")
        print(f"   Shortest: {min(path_lengths)}, Longest: {max(path_lengths)}")
    
    # Example 2: Easy maze with more paths
    print("\n2. Easy Maze (More open paths)")
    maze2 = mz.Maze(width=21, height=21, multi_path=True, path_density=0.25, difficulty="easy")
    paths2 = maze2.get_all_paths(max_paths=5)
    print(f"   Found {len(paths2)} different paths")
    
    # Example 3: Hard maze with fewer paths
    print("\n3. Hard Maze (Strategic paths only)")
    maze3 = mz.Maze(width=21, height=21, multi_path=True, path_density=0.08, difficulty="hard")
    paths3 = maze3.get_all_paths(max_paths=5)
    print(f"   Found {len(paths3)} different paths")
    
    # Example 4: Traditional single-path maze for comparison
    print("\n4. Traditional Single-Path Maze")
    maze4 = mz.Maze(width=21, height=21, multi_path=False)
    path4 = maze4.solve()
    print(f"   Single path length: {len(path4) if path4 else 'No solution'}")
    
    return maze1, maze2, maze3, maze4

def customize_maze_generation():
    """
    Show how to customize maze generation parameters
    """
    print("\n=== CUSTOMIZATION EXAMPLES ===\n")
    
    # Custom settings for different gameplay experiences
    configs = {
        "Speedrun": {"path_density": 0.3, "difficulty": "easy"},     # Many shortcuts
        "Puzzle": {"path_density": 0.1, "difficulty": "hard"},      # Few strategic paths
        "Exploration": {"path_density": 0.2, "difficulty": "medium"}, # Balanced exploration
        "Challenge": {"path_density": 0.05, "difficulty": "hard"}    # Minimal alternatives
    }
    
    for game_type, config in configs.items():
        print(f"{game_type} Mode:")
        maze = mz.Maze(width=25, height=25, multi_path=True, **config)
        paths = maze.get_all_paths(max_paths=4)
        print(f"  - Path density: {config['path_density']}")
        print(f"  - Difficulty: {config['difficulty']}")
        print(f"  - Alternative paths found: {len(paths)}")
        if paths:
            lengths = [len(p) for p in paths]
            print(f"  - Path variety: {max(lengths) - min(lengths)} step difference")
        print()

def test_maze_quality():
    """
    Test maze generation quality and performance
    """
    print("=== QUALITY AND PERFORMANCE TEST ===\n")
    
    import time
    
    sizes = [(21, 21), (31, 31), (41, 41)]
    
    for width, height in sizes:
        print(f"Testing {width}x{height} maze:")
        
        # Time the generation
        start_time = time.time()
        maze = mz.Maze(width=width, height=height, multi_path=True, 
                      path_density=0.15, difficulty="medium")
        generation_time = time.time() - start_time
        
        # Test path finding
        start_time = time.time()
        paths = maze.get_all_paths(max_paths=5)
        pathfinding_time = time.time() - start_time
        
        print(f"  Generation time: {generation_time:.3f}s")
        print(f"  Pathfinding time: {pathfinding_time:.3f}s")
        print(f"  Paths found: {len(paths)}")
        print(f"  Memory efficiency: Good" if generation_time < 1.0 else "  Memory efficiency: Consider optimization")
        print()

if __name__ == "__main__":
    try:
        # Run demonstrations
        demonstrate_multipath_features()
        customize_maze_generation()
        test_maze_quality()
        
        print("=== INTEGRATION GUIDE ===")
        print("""
To integrate multi-path mazes into your game:

1. Enable multi-path in load_maze():
   maze = mz.Maze(width=31, height=31, multi_path=True, 
                  path_density=0.15, difficulty="medium")

2. Adjust difficulty settings:
   - Easy: path_density=0.2-0.3, more shortcuts and loops
   - Medium: path_density=0.1-0.2, balanced paths
   - Hard: path_density=0.05-0.1, minimal alternatives

3. Test different paths:
   - Press 'T' key in game to see path analysis
   - Use maze.get_all_paths() to verify multiple routes exist

4. Fine-tune for gameplay:
   - Higher path_density = easier, more forgiving
   - Lower path_density = challenging, strategic choices matter
   - Difficulty setting affects dead ends and loop placement
        """)
        
    except Exception as e:
        print(f"Error during demonstration: {e}")
        print("Make sure maze.py is in the same directory and properly configured.")
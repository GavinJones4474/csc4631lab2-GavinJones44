import collections
import random
import sys
from queue import PriorityQueue

from environment import Thing
from problem import MazeNavigation, Problem
from problem import Node

def random_search(problem: Problem) -> list[str]:
    initial_state = problem.initial_state
    num_steps = 10
    curr_node = Node(initial_state)
    for i in range(num_steps):
        # Generate nodes that hold the neighboring states.
        neighbors = Node.expand(curr_node, problem)
        if len(neighbors) == 0:
            break
        # Pick a neighbor at random to become the new current node.
        curr_node = random.choice(neighbors)
    # See get_path() documentation for how it recreates the path
    # from the current node and expand for what information is
    # baked into each node.
    path = Node.path_actions(curr_node)
    return path

def breadth_first_search(problem: Problem) -> list[str]:
    """Implements early-goal test BFS"""
    #TODO Implement this method.
    return random_search(problem)

def depth_limited_search(problem: Problem, limit:int) -> list[str]:
    """Implements depth-limited DFS"""
    #TODO Implement this method.
    return random_search(problem)

def depth_first_search(problem: Problem) -> list[str]:
    """Implements DFS by using depth-limited DFS with
    a very large (i.e., infinite) limit."""
    #TODO Implement this method. Use sys.maxsizve for the very large value.
    return random_search(problem)

def iterative_deepening(problem: Problem) -> list[str]:
    """Implements Iterative Deepening by using depth-limited DFS."""
    #TODO Implement this method.
    return random_search(problem)

def uniform_search(problem: Problem) -> list[str]:
    """Implements Uniform Search by hardcoding the frontier behavior of best-first search as
    a priority queue that uses the path_cost of a node as its priority.
    """
    #TODO Implement this method. Look at pq_example.py for how to use a priority queue.
    return random_search(problem)

def astar_search(problem: Problem) -> list[str]:
    """Implements A* Search."""
    #TODO Implement this method. Make sure you implement the heuristic methods h() in
    # DustMaze before running the dust maze tests.
    return random_search(problem)

def greedy_search(problem: Problem) -> list[str]:
    """Implements Greedy Search."""
    #TODO Implement this method. Make sure you implement the heuristic methods h() in
    # DustMaze before running the dust maze tests.
    return random_search(problem)

class DustMaze(MazeNavigation):
    """
    Search problem for cleaning dust in a 2D maze.

    A state is a tuple of locations of things in the maze, with the first tuple being the agent
    location and the remaining tuples corresponding to Dust.

    Overrides is_goal() to check if any dust is left. Also overrides h().
    """

    def __init__(self, thing_locations: tuple[tuple[int, int], ...], goal_state: tuple[int, int],
                 maze: list[Thing], width: int, height: int):
        """
        Initializes a DustMaze problem.

        Args:
            thing_locations (tuple[tuple[int, int], ...]): Locations of things.
            First tuple corresponds to the agent and the rest corresponds to Dust.
            maze (list[Thing]): Flat list representation of the maze.
            width (int): Maze width.
            height (int): Maze height.
            goal_state (tuple[int, int]): Goal location.
        """
        super().__init__(thing_locations, goal_state, maze, width, height)

    def is_goal(self, curr_state: tuple[tuple[int, int], ...]) -> bool:
        """
        Checks if all dust has been cleaned.

        Args:
            curr_state (tuple[tuple[int, int], ...]): Locations of things.
            First tuple corresponds to the agent and the rest are Dust.

        Returns:
            bool: True if no dust remains, False otherwise.
        """
        # If only the agent's location remains, there is no dust.
        return len(curr_state) == 1

    def h(self, curr_state: tuple[tuple[int, int], ...]) -> float:
        """
        Heuristic for cleaning dust in the maze.

        Args:
            curr_state (tuple[tuple[int, int], ...]): Locations of things.
            First tuple corresponds to the agent and the rest are Dust.

        Returns:
            float: heuristic value of this problem
        """
        # number of Dust objects left
        #TODO: Create a heuristic for the DustMaze problem. If you
        # get stuck please come talk to me
        return 1

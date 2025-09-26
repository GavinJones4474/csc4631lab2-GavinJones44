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
    path = Node.path_actions(curr_node)
    return path

def breadth_first_search(problem: Problem) -> list[str]:
    """Implements early-goal test BFS"""
    #TODO Implement this method.
    initial_state = problem.initial_state
    curr_node = Node(initial_state)
    if problem.is_goal(curr_node.state):
        return Node.path_actions(curr_node)
    frontier = collections.deque([curr_node])
    reached = {problem.initial_state}
    while frontier:
        node = frontier.popleft()
        for child in Node.expand(node, problem):
            s = child.state
            if problem.is_goal(s):
                return Node.path_actions(child)
            if s not in reached:
                reached.add(s)
                frontier.append(child)
    return []

def depth_limited_search(problem: Problem, limit:int) -> list[str]:
    """Implements depth-limited DFS"""
    #TODO Implement this method.
    initial_state = problem.initial_state
    curr_node = Node(initial_state)
    frontier = collections.deque([curr_node])
    while frontier:
        node = frontier.pop()
        if problem.is_goal(node.state):
            return Node.path_actions(node)
        if node.depth < limit and not Node.is_cycle(node):
            for child in Node.expand(node, problem):
                frontier.append(child)
    return []

def depth_first_search(problem: Problem) -> list[str]:
    """Implements DFS by using depth-limited DFS with
    a very large (i.e., infinite) limit."""
    #TODO Implement this method. Use sys.maxsizve for the very large value.
    return depth_limited_search(problem, sys.maxsize)

def iterative_deepening(problem: Problem) -> list[str]:
    """Implements Iterative Deepening by using depth-limited DFS."""
    #TODO Implement this method.
    for depth in range(sys.maxsize):
        result = depth_limited_search(problem, depth)
        if result:
            return result
    return []


def uniform_search(problem: Problem) -> list[str]:
    """Implements Uniform Search by hardcoding the frontier behavior of best-first search as
    a priority queue that uses the path_cost of a node as its priority.
    """
    #TODO Implement this method. Look at pq_example.py for how to use a priority queue.
    initial_state = problem.initial_state
    curr_node = Node(initial_state)
    frontier = PriorityQueue()
    reached = {initial_state: curr_node}
    entry = 0
    frontier.put((curr_node.path_cost, entry, curr_node))
    while frontier.qsize() != 0:
        node = frontier.get()[2]
        if problem.is_goal(node.state):
            return Node.path_actions(node)
        for child in Node.expand(node, problem):
            s = child.state
            if s not in reached or child.path_cost < reached[s].path_cost:
                reached[s] = child
                entry += 1
                frontier.put((child.path_cost, entry, child))
    return []

def astar_search(problem: Problem) -> list[str]:
    """Implements A* Search."""
    #TODO Implement this method. Make sure you implement the heuristic methods h() in
    # DustMaze before running the dust maze tests.
    # Base Priority Queue on f(n) below instead of the path cost
    #  f(n) = g(n) + h(n)
    # g(n) can be the entry value here for number of steps taken
    initial_state = problem.initial_state
    curr_node = Node(initial_state)
    frontier = PriorityQueue()
    reached = {initial_state: curr_node}
    entry = 0
    f = entry + problem.h(curr_node.state)
    frontier.put((f, entry, curr_node))
    while frontier.qsize() != 0:
        node = frontier.get()[2]
        if problem.is_goal(node.state):
            return Node.path_actions(node)
        for child in Node.expand(node, problem):
            s = child.state
            if s not in reached or child.path_cost < reached[s].path_cost:
                reached[s] = child
                entry += 1
                f = entry + problem.h(child.state)
                frontier.put((f, entry, child))
    return []

def greedy_search(problem: Problem) -> list[str]:
    """Implements Greedy Search."""
    #TODO Implement this method. Make sure you implement the heuristic methods h() in
    # DustMaze before running the dust maze tests.
    # This one just use f(n) = h(n), no need for g(n)
    initial_state = problem.initial_state
    curr_node = Node(initial_state)
    frontier = PriorityQueue()
    reached = {initial_state: curr_node}
    entry = 0
    f = problem.h(curr_node.state)
    frontier.put((f, entry, curr_node))
    while frontier.qsize() != 0:
        node = frontier.get()[2]
        if problem.is_goal(node.state):
            return Node.path_actions(node)
        for child in Node.expand(node, problem):
            s = child.state
            if s not in reached or child.path_cost < reached[s].path_cost:
                reached[s] = child
                entry += 1
                f = problem.h(child.state)
                frontier.put((f, entry, child))
    return []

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
        num_dust = len(curr_state) - 1
        return num_dust

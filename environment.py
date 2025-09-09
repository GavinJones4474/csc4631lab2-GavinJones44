import math
from math import sqrt
from random import random, randint, sample
from typing import Callable

from typing_extensions import Optional

class Thing:
    """This represents any physical object that can appear in an Environment.
    You subclass Thing to get the things you want. Each thing can have a
    .__name__  slot (used for output only)."""
    def __init__(self, location: Optional[tuple[int, int]] = None):
        self.location = location #:Optional[tuple[int, int]] = None
        self.env:Optional[XYEnvironment] = None
        self.color:str = "white"
        self.shape:str = "rectangle"
        self.d1:float = 0.5
        self.cost:float = 0 #cost to move through this thing

    def __repr__(self) -> str:
        return '<{}>'.format(getattr(self, '__name__', self.__class__.__name__))
    def __str__(self) -> str:
        return self.__repr__()

    def __eq__(self, other):
        return isinstance(other, Thing) and other.location == self.location
    def __hash__(self):
        return hash((self.location, self.__repr__()))


class Obstacle(Thing):
    """Something that can cause a bump, preventing an agent from
    moving into the same square it's in."""
    def __init__(self, location: Optional[tuple[int, int]] = None):
        super().__init__(location)
        self.cost = math.inf
    pass

class Wall(Obstacle):
    def __init__(self, location: Optional[tuple[int, int]] = None):
        super().__init__(location)
        self.color = "black"
        self.d1 = 0.9
    pass

class Agent(Obstacle):
    def __init__(self, location: Optional[tuple[int, int]] = None):
        super().__init__(location)
        self.performance: float = 0
        self._alive:bool = True
        self.color:str = "red"
        self.shape:str = "circle"
        self.d1:float = 0.9

        # following are carried over from aima, but are not used or tested
        # see the execute_actions method in XYEnvironment
        self.bump:bool = False
        self.holding:list[Thing] = []
        self.can_grab:bool = False

    def program(self, percept: list[str]) -> list[str]:
        return eval(input('Percept={}; action? '.format(percept)))

    @property
    def alive(self) -> bool:
        return self._alive

    @alive.setter
    def alive(self, value) -> None:
        self._alive = value

    def __repr__(self) -> str:
        return '<Agnt>'

class Walkable(Thing):
    """Something that can be moved through"""
    def __init__(self, cost:float = 1):
        super().__init__()
        self.cost = cost
    def __repr__(self) -> str:
        return '<Walk>'
    pass

class Dust(Walkable):
    def __init__(self):
        super().__init__()
        self.color = "grey"
        self.shape = "circle"
        self.d1 = 0.75
    def __repr__(self) -> str:
        return '<Dust>'
    pass

class Goal(Walkable):
    def __init__(self):
        super().__init__()
        self.color = "green"
        self.shape = "square"
        self.d1 = 0.95


class Environment:
    """
    Abstract base class for an Environment. Does not factor in the location of
    Things or Agents. Can be extended to 3D domains or other domains that don't
    have location, but can use online agents.
    """
    def __init__(self):
        self.things: list[Thing] = []
        self.agents: list[Agent] = []
        self.actions: list[str] = []

    def percept(self, agent) -> list[str]:
        """Return the percept that the agent sees at this point. (Implement this.)"""
        raise NotImplementedError

    def execute_action(self, agent, action) -> list[str]:
        """Change the world to reflect this action. (Implement this.)"""
        raise NotImplementedError

    def exogenous_change(self) -> None:
        """If there is spontaneous change in the world, override this."""
        pass

    def is_done(self) -> bool:
        """By default, we're done when we can't find a live agent."""
        return not any(agent.alive for agent in self.agents)

    def step(self) -> None:
        """Run the environment for one time step. If the
        actions and exogenous changes are independent, this method will
        do. If there are interactions between them, you'll need to
        override this method."""
        if not self.is_done():
            actions = []
            for agent in self.agents:
                if agent.alive:
                    actions.append(agent.program(self.percept(agent)))
                else:
                    actions.append("")
            for (agent, action) in zip(self.agents, actions):
                self.execute_action(agent, action[0])
            self.exogenous_change()

    def run(self, steps=1000) -> None:
        """Run the Environment for given number of time steps."""
        for step in range(steps):
            if self.is_done():
                return
            self.step()

class XYEnvironment(Environment):
    """This class is for environments on a 2D plane, with locations
    labelled by (x, y) points, either discrete or continuous.

    Agents perceive things within a radius. Each agent in the
    environment has a .location slot which should be a location such
    as (0, 1), and a .holding slot, which should be a list of things
    that are held."""
    def __init__(self, width:int=10, height:int=10):
        super().__init__()

        self.width = width
        self.height = height
        # Sets iteration start and end (no walls).
        self.x_start, self.y_start = (0, 0)
        self.x_end, self.y_end = (self.width, self.height)

    def percept(self, agent) -> list[str]:
        """By default, agent perceives things within a default radius."""
        return self.things_near(agent.location)

    DIRECTIONS = ['Up', 'Right', 'Down', 'Left']

    def new_location(self, from_location, direction) -> Optional[tuple[int, int]]:
        if direction not in self.DIRECTIONS:
            # print(f"Invalid direction {direction}")
            return None
        else:
            x, y = from_location
            if direction == self.DIRECTIONS[0]: #'Up'
                return x, y - 1
            elif direction == self.DIRECTIONS[1]: #'Right'
                return x + 1, y
            elif direction == self.DIRECTIONS[2]: #'Down'
                return x, y + 1
            else: #self.DIRECTIONS[3] 'Left'
                return x - 1, y

    def get_neighbors(self, from_location) -> list[tuple[int,int]]:
        ret = []
        for d in self.DIRECTIONS:
            ret.append(self.new_location(from_location, d))
        return ret

    def execute_action(self, agent:Agent, action:str) -> None:
        agent.bump = False
        if action in self.DIRECTIONS:
            new_location = self.new_location(agent.location, action)
            agent.bump = self.move_to(agent, new_location)
        # elif action == 'Grab': # untested
        #     things = [thing for thing in self.list_things_at(agent.location) if agent.can_grab(thing)]
        #     if things:
        #         agent.holding.append(things[0])
        # elif action == 'Release':
        #     if agent.holding:
        #         agent.holding.pop()
        else:
            print(f"Invalid action {action}")

    def default_location(self, thing:Thing):
        location = self.random_location_inbounds()
        while self.some_things_at(location, Obstacle):
            # we will find a random location with no obstacles
            location = self.random_location_inbounds()
        return location

    perceptible_distance: int = 1
    """Distance an agent can see in things_near"""

    def things_near(self, location:tuple[int, int], radius:int=Optional[int]) -> list[str]:
        """Return all things within radius of location."""

        def distance_squared(a:tuple[int, int], b:tuple[int, int]) -> int:
            """The square of the distance between two (x, y) points."""
            xA, yA = a
            xB, yB = b
            return (xA - xB) ** 2 + (yA - yB) ** 2

        if radius is None:
            radius = self.perceptible_distance
        radius2 = radius * radius

        things_distance = [(str(thing), str(radius2 - distance_squared(location, thing.location)))
                for thing in self.things if distance_squared(location, thing.location) <= radius2]

        # flatten the percept to go from [(a,b), (c,d)] to [a,b,c,d]
        return [item for tup in things_distance for item in tup]

    def list_things_at(self, location:Optional[tuple[int, int]], t_class:type[Thing]) ->list[Thing]:
        """Return all things exactly at a given location."""
        return [thing for thing in self.things
                if thing.location == location and isinstance(thing, t_class)]

    def some_things_at(self, location:Optional[tuple[int, int]], t_class:type[Thing]) ->bool:
        """Return true if at least one of the things at location
        is an instance of class tclass (or a subclass)."""
        return self.list_things_at(location, t_class) != []

    def move_to(self, thing: Thing, destination: tuple[int, int]) -> bool:
        """Move a thing to a new location. Returns True on success or False if there is an Obstacle.
        If thing is holding anything, they move with him."""
        thing.bump = self.some_things_at(destination, Obstacle)
        if not thing.bump:
            thing.location = destination
            # for t in thing.holding:
            #     self.delete_thing(t)
            #     self.add_thing(t, destination)
            #     t.location = destination
        return thing.bump

    def _add_thing(self, thing:Thing|Callable[[list[str]], list[str]], location:Optional[tuple[int, int]] = None) -> None:
        """Add a thing to the environment, setting its location. For
        convenience, if thing is an agent program we make a new agent
        for it. (Shouldn't need to override this.)"""
        # if not isinstance(thing, Thing):
        #     thing = Agent(thing)
        if thing in self.things:
            print("Can't add the same thing twice")
        else:
            thing.location = location if location is not None else self.default_location(thing)
            thing.env = self
            self.things.append(thing)
            if isinstance(thing, Agent):
                self.agents.append(thing)

    def add_thing(self, thing:Thing, location:Optional[tuple[int, int]] = None, exclude_duplicate_class_items=False):
        """Add things to the world. If (exclude_duplicate_class_items) then the item won't be
        added if the location has at least one item of the same class."""
        if location is None:
            self._add_thing(thing)
        elif self.is_inbounds(location):
            if exclude_duplicate_class_items and self.some_things_at(location, thing.__class__):
                return
                    # any(isinstance(t, thing.__class__) for t in self.list_things_at(location))):
            self._add_thing(thing, location)

    def is_inbounds(self, location):
        """Checks to make sure that the location is inbounds (within walls if we have walls)"""
        x, y = location
        return not (x < self.x_start or x > self.x_end or y < self.y_start or y > self.y_end)

    def random_location_inbounds(self, exclude=None) -> tuple[int, int]:
        """Returns a random location that is inbounds (within walls if we have walls)"""
        location = (randint(self.x_start, self.x_end), randint(self.y_start, self.y_end))
        if exclude is not None:
            while location == exclude:
                location = (randint(self.x_start, self.x_end), randint(self.y_start, self.y_end))
        return location

    def _delete_thing(self, thing) -> None:
        """Remove a thing from the environment."""
        try:
            self.things.remove(thing)
        except ValueError as e:
            print(e)
            print("  in Environment delete_thing")
            print("  Thing to be removed: {} at {}".format(thing, thing.location))
            print("  from list: {}".format([(thing, thing.location) for thing in self.things]))
        if thing in self.agents:
            self.agents.remove(thing)

    def delete_thing(self, thing):
        """Deletes thing, and everything it is holding (if thing is an agent)"""
        if isinstance(thing, Agent):
            for obj in thing.holding:
                self._delete_thing(obj)
        self._delete_thing(thing)

    def add_walls(self):
        """Put walls around the entire perimeter of the grid."""
        for x in range(self.width):
            self.add_thing(Wall(), (x, 0))
            self.add_thing(Wall(), (x, self.height - 1))
        for y in range(1, self.height - 1):
            self.add_thing(Wall(), (0, y))
            self.add_thing(Wall(), (self.width - 1, y))

        # Updates iteration start and end (with walls).
        self.x_start, self.y_start = (1, 1)
        self.x_end, self.y_end = (self.width - 1, self.height - 1)

class DustEnvironment(XYEnvironment):
    def __init__(self, width:int=10, height:int=10):
        super().__init__(width, height)
        self.dust:list[Thing] = []
        self.actions:list[str] = self.DIRECTIONS
        self.num_clear:int = 0

    def percept(self, agent) -> list[str]:
        """
        Returns a list of items north, east, west, and south of the agent
        :param agent:
        :return:
        """
        ret = []
        for d in self.DIRECTIONS:
            new_location = self.new_location(agent.location, d)
            if not self.some_things_at(new_location, Thing):
                ret.append(None)
            else:
                ret.append(str(self.list_things_at(new_location, Thing)[0]))
        return ret

    def execute_action(self, agent, action) -> None:
        super().execute_action(agent, action)
        dust = self.list_things_at(agent.location, Dust)
        if dust != []:
            for d in dust:
                self.delete_thing(d)
                self.num_clear += 1
        agent.performance = self.num_clear/ (len(self.dust) + self.num_clear)

    def add_thing(self, thing:Thing, location:Optional[tuple[int, int]] = None, exclude_duplicate_class_items=False):
        super().add_thing(thing, location, exclude_duplicate_class_items=exclude_duplicate_class_items)
        if isinstance(thing, Dust):
            self.dust.append(thing)

    def delete_thing(self, thing:Thing) -> None:
        super().delete_thing(thing)
        if isinstance(thing, Dust):
            self.dust.remove(thing)

    def random_dust(self, percentage:float = 0.5):
        w1 = abs(self.x_end - self.x_start)
        h1 = abs(self.y_end - self.y_start)
        self.num_clear = w1 * h1
        dust_indices = range(0, self.num_clear)
        dust_indices = sample(dust_indices, int(percentage * self.num_clear))
        for i in dust_indices:
            x = i % w1
            y = i // h1
            self.add_thing(Dust(), (self.x_start + x, self.y_start + y))
            self.num_clear -= 1

    def recursive_random(self, x:int, y:int, clear_chance:float, split:int):
        """
        Helper method that produces a maze with all points reachable from the initial (x,y).

        This method fans at from the starting (x,y) location and adds a walkable or dust tile. By
        spanning out from a specific (x,y) and laying down non-wall tiles, this ensures that every
        piece of dust should be reachable from the initial (x,y)

        :param x: x location to fan out from.
        :param y: y location to fan out from.
        :param clear_chance: chance to clear this tile
        :param split: number of steps to recursively fan out
        """
        dust_chance = 0.5
        #only continue if the current (x,y) is still within the bounds of the maze
        if self.x_start <= x < self.x_end and self.y_start <= y < self.y_end:
            current = self.list_things_at((x, y), Wall)
            if current != [] and random() < clear_chance:
                #remove the wall at this location
                self.delete_thing(current[0])
                if random() < dust_chance:
                    #replace the wall with Dust
                    self.add_thing(Dust(), (x, y))
                    # print(f"dust num {len(self.dust)}")
                else:
                    #remove the wall
                    #self.things.remove(current[0])
                    self.num_clear += 1
                if split > 0:
                    directions = self.get_neighbors((x,y))
                    #by having the first branch always have a 100% clear
                    #chance we ensure we get at least one path that is
                    #length of the initial split value. These other probabilities
                    #were chosen by producing random mazes and finding values that
                    #produced the desired about of free space and branching
                    # chances = [1, 0.45, .15, .05]
                    chances = [1, 1, .20, .10]
                    #filter out the out of bounds location
                    directions = [d for d in directions if self.x_start <= d[0] < self.x_end and self.y_start <= d[1] < self.y_end]
                    count = 0
                    while len(directions) > 0:
                        i = randint(0,len(directions)-1)
                        d = directions.pop(i)
                        self.recursive_random(d[0], d[1], chances[count], split - 1)
                        count += 1

    def random_walls_dust(self) -> None:
        """
        Generates a random maze filled with walls and dust. The agent starts
        in the upper left corner. All dust should be accessible to the agent.

        :param width:
        :param height:
        :param wall_chance:
        :param dust_chance:
        :return:
        """

        for i in range(self.y_start, self.y_end):
            for j in range (self.x_start, self.x_end):
                #set everything to walls
                self.add_thing(Wall(), (j, i))

        split_iterations = int(sqrt(pow(self.height,2) + pow(self.width,2)))
        # split_iterations = 100
        self.recursive_random(self.x_start, self.y_start, 1, split_iterations)

        # clear the starting tile for the agent
        for t in self.list_things_at((self.x_start, self.y_start), Thing):
            self.delete_thing(t)


import heapq
import math
import random
from collections import deque


class SimpleReflexAgent:
    """A simple reflex agent that reacts only to the current percept."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']

    def sense_and_act(self, percept: dict) -> str:
        if percept.get('food_here'):
            return 'Up'

        if percept.get('wall_ahead'):
            return 'Left'

        return 'Right'


class ModelBasedAgent:
    """A model-based agent that stores recent state to avoid repeating failures."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']
        self._last_percept = None
        self._last_action = None
        self._history = set()
        self._index = 0

    def sense_and_act(self, percept: dict) -> str:
        state_key = (bool(percept.get('wall_ahead')), bool(percept.get('food_here')))

        if state_key in self._history and self._last_action is not None:
            if percept.get('wall_ahead'):
                action = 'Right'
            else:
                action = 'Down'
        else:
            self._history.add(state_key)
            if percept.get('food_here'):
                action = 'Up'
            elif percept.get('wall_ahead'):
                action = 'Left'
            else:
                action = 'Right'

        self._last_percept = percept
        self._last_action = action
        return action


class SearchAgent:
    """Problem-solving agent that plans a route using different uninformed search strategies."""

    def __init__(self):
        self.moves = {
            'Up': (0, 1),
            'Down': (0, -1),
            'Left': (-1, 0),
            'Right': (1, 0),
        }
        self.plan = []
        self.active_algo = 'BFS'

    def bfs_search(self, start_pos, goal_pos, walls, grid_size):
        width, height = grid_size
        walls = set(walls)

        if start_pos == goal_pos:
            return []

        queue = deque([(start_pos, [])])
        reached = {start_pos}

        while queue:
            current_pos, path = queue.popleft()
            x, y = current_pos

            for action, (dx, dy) in self.moves.items():
                nx, ny = x + dx, y + dy
                if not (0 <= nx < width and 0 <= ny < height):
                    continue

                next_pos = (nx, ny)
                if next_pos in walls or next_pos in reached:
                    continue

                new_path = path + [action]
                if next_pos == goal_pos:
                    return new_path

                reached.add(next_pos)
                queue.append((next_pos, new_path))

        return None

    def dfs_search(self, start_pos, goal_pos, walls, grid_size):
        width, height = grid_size
        walls = set(walls)

        if start_pos == goal_pos:
            return []

        stack = [(start_pos, [])]
        reached = {start_pos}

        while stack:
            current_pos, path = stack.pop()
            x, y = current_pos

            for action, (dx, dy) in reversed(list(self.moves.items())):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < width and 0 <= ny < height):
                    continue

                next_pos = (nx, ny)
                if next_pos in walls or next_pos in reached:
                    continue

                new_path = path + [action]
                if next_pos == goal_pos:
                    return new_path

                reached.add(next_pos)
                stack.append((next_pos, new_path))

        return None

    def ucs_search(self, start_pos, goal_pos, walls, grid_size):
        width, height = grid_size
        walls = set(walls)

        if start_pos == goal_pos:
            return []

        frontier = [(0, start_pos, [])]
        reached = {start_pos: 0}

        while frontier:
            cost, current_pos, path = heapq.heappop(frontier)
            x, y = current_pos

            if current_pos == goal_pos:
                return path

            for action, (dx, dy) in self.moves.items():
                nx, ny = x + dx, y + dy
                if not (0 <= nx < width and 0 <= ny < height):
                    continue

                next_pos = (nx, ny)
                if next_pos in walls:
                    continue

                next_cost = cost + 1
                if next_pos in reached and next_cost >= reached[next_pos]:
                    continue

                reached[next_pos] = next_cost
                heapq.heappush(frontier, (next_cost, next_pos, path + [action]))

        return None

    def manhattan_distance(self, pos, goal):
        x1, y1 = pos
        x2, y2 = goal
        return abs(x1 - x2) + abs(y1 - y2)

    def euclidean_distance(self, pos, goal):
        x1, y1 = pos
        x2, y2 = goal
        return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)

    def astar_search(self, start_pos, goal_pos, walls, grid_size, heuristic_type='manhattan'):
        width, height = grid_size
        walls = set(walls)

        if start_pos == goal_pos:
            return []

        heuristic_map = {
            'manhattan': self.manhattan_distance,
            'euclidean': self.euclidean_distance,
        }
        heuristic = heuristic_map.get(heuristic_type, self.manhattan_distance)

        frontier = []
        reached_states = set()
        start_h = heuristic(start_pos, goal_pos)
        heapq.heappush(frontier, (start_h, 0, start_pos, []))

        while frontier:
            f_cost, g_cost, current_pos, path = heapq.heappop(frontier)

            if current_pos in reached_states:
                continue

            if current_pos == goal_pos:
                return path

            reached_states.add(current_pos)
            x, y = current_pos

            for action, (dx, dy) in self.moves.items():
                nx, ny = x + dx, y + dy
                if not (0 <= nx < width and 0 <= ny < height):
                    continue

                next_pos = (nx, ny)
                if next_pos in walls or next_pos in reached_states:
                    continue

                new_g = g_cost + 1
                new_h = heuristic(next_pos, goal_pos)
                new_f = new_g + new_h
                heapq.heappush(frontier, (new_f, new_g, next_pos, path + [action]))

        return None

    def sense_and_act(self, percept: dict) -> str:
        if self.plan:
            return self.plan.pop(0)

        all_food = percept.get('all_food', [])
        if not all_food:
            return 'Up'

        agent_pos = tuple(percept.get('agent_pos', (0, 0)))
        target = min(all_food, key=lambda food: abs(food[0] - agent_pos[0]) + abs(food[1] - agent_pos[1]))
        walls = percept.get('walls', [])
        grid_size = percept.get('grid_size', (0, 0))

        algo_map = {
            'BFS': self.bfs_search,
            'DFS': self.dfs_search,
            'UCS': self.ucs_search,
            'AStar': self.astar_search,
        }
        search_fn = algo_map.get(self.active_algo, self.bfs_search)

        if self.active_algo == 'AStar':
            self.plan = search_fn(agent_pos, target, walls, grid_size, heuristic_type='manhattan') or []
        else:
            self.plan = search_fn(agent_pos, target, walls, grid_size) or []

        if not self.plan:
            return 'Up'

        return self.plan.pop(0)


class GreedyGridAgent:
    """A simple agent that tries to move around systematically to clear the grid."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']
        self._sweep_index = 0

    def sense_and_act(self, percept: dict) -> str:
        if percept.get('smells_food'):
            return 'Up'

        action = self.actions_pool[self._sweep_index]
        self._sweep_index = (self._sweep_index + 1) % len(self.actions_pool)
        return action
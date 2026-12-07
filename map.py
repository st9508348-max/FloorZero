import random

import pygame

from settings import GRID_HEIGHT, GRID_WIDTH, TILE_SIZE


class Interactable:
	def __init__(self, rect, kind, label):
		self.rect = rect
		self.kind = kind
		self.label = label

	def interact(self, player):
		if self.kind == "door":
			if self.locked and not player.has_key:
				return "The door is locked. A brass key might fit."
			self.open = not self.open
			return "The door opens." if self.open else "The door closes."
		if self.kind == "breaker":
			if not self.active:
				self.floor.puzzle_active = True
				return f"Breaker sequence: {' '.join(self.floor.puzzle_sequence)}"
			return "The breaker is already on."
		if self.kind == "elevator":
			if not player.has_key:
				return "The elevator needs a brass key."
			if not self.floor.powered:
				return "No power. Find the breaker."
			self.floor.complete = True
			return "The elevator descends."
		return None


class HotelFloor:
	ROOM_NAMES = ("ASH", "MERCY", "NORTH", "VALE", "CINDER", "ORCHARD")

	def __init__(self, floor_number=1):
		self.floor_number = floor_number
		self.seed = 941 + floor_number * 7919
		self.random = random.Random(self.seed)
		self.grid = [[1 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
		self.doors = []
		self.interactables = []
		self.obstacles = []
		self.keys = []
		self.complete = False
		self.powered = False
		self.puzzle_active = False
		self.puzzle_progress = 0
		self.puzzle_sequence = [self.random.choice(("W", "A", "S", "D")) for _ in range(3)]
		self.rooms = []
		self._generate()

	@property
	def world_width(self):
		return GRID_WIDTH * TILE_SIZE

	@property
	def world_height(self):
		return GRID_HEIGHT * TILE_SIZE

	def _carve(self, x, y):
		if 0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT:
			self.grid[y][x] = 0

	def _generate(self):
		for y in range(1, GRID_HEIGHT - 1):
			for x in range(1, GRID_WIDTH - 1):
				if 18 <= x <= 21 or 12 <= y <= 15:
					self._carve(x, y)

		room_specs = [
			(2, 2, 15, 9, "east"),
			(23, 2, 15, 9, "west"),
			(2, 17, 15, 9, "east"),
			(23, 17, 15, 9, "west"),
		]
		for index, (x, y, width, height, side) in enumerate(room_specs):
			for room_y in range(y, y + height):
				for room_x in range(x, x + width):
					if room_x in (x, x + width - 1) or room_y in (y, y + height - 1):
						continue
					self._carve(room_x, room_y)
			self.rooms.append((x, y, width, height))
			door_y = y + height // 2
			if side == "east":
				door_x = x + width - 1
				self._carve(door_x, door_y)
				self._carve(door_x + 1, door_y)
			else:
				door_x = x
				self._carve(door_x, door_y)
				self._carve(door_x - 1, door_y)
			door = Interactable(
				pygame.Rect(door_x * TILE_SIZE, door_y * TILE_SIZE, TILE_SIZE, TILE_SIZE),
				"door",
				"door",
			)
			door.open = False
			door.locked = index == (self.floor_number - 1) % len(room_specs)
			self.doors.append(door)
			self.interactables.append(door)

		self._add_room_obstacles()
		key_room = (self.floor_number + 1) % len(self.rooms)
		self.keys.append(self._room_point(key_room, 0))

		breaker = Interactable(pygame.Rect(8 * TILE_SIZE, 13 * TILE_SIZE, 30, 38), "breaker", "breaker")
		breaker.active = False
		breaker.rect.center = (8 * TILE_SIZE, 13 * TILE_SIZE)
		breaker.floor = self
		elevator = Interactable(pygame.Rect(31 * TILE_SIZE, 12 * TILE_SIZE, 48, 68), "elevator", "elevator")
		elevator.floor = self
		self.breaker = breaker
		self.elevator = elevator
		self.interactables.extend((breaker, elevator))

	def submit_puzzle_key(self, key):
		if not self.puzzle_active:
			return None
		if key != self.puzzle_sequence[self.puzzle_progress]:
			self.puzzle_progress = 0
			return "Wrong sequence. The breaker resets."
		self.puzzle_progress += 1
		if self.puzzle_progress == len(self.puzzle_sequence):
			self.puzzle_active = False
			self.breaker.active = True
			self.powered = True
			return "The breaker groans to life. The elevator is powered."
		return f"Correct. {len(self.puzzle_sequence) - self.puzzle_progress} input(s) remaining."

	def _room_point(self, room_index, inset=1):
		x, y, width, height = self.rooms[room_index]
		tx = self.random.randint(x + inset, x + width - inset - 1)
		ty = self.random.randint(y + 1, y + height - 2)
		return pygame.Vector2((tx + 0.5) * TILE_SIZE, (ty + 0.5) * TILE_SIZE)

	def _add_room_obstacles(self):
		for room_index, (x, y, width, height) in enumerate(self.rooms):
			for _ in range(2 + self.floor_number % 3):
				for _attempt in range(20):
					tx = self.random.randint(x + 2, x + width - 3)
					ty = self.random.randint(y + 2, y + height - 3)
					rect = pygame.Rect(tx * TILE_SIZE + 5, ty * TILE_SIZE + 5, 34, 34)
					if any(rect.inflate(70, 70).colliderect(door.rect) for door in self.doors):
						continue
					if any(rect.colliderect(other) for other in self.obstacles):
						continue
					self.obstacles.append(rect)
					break

	def collision_rects(self):
		walls = []
		for y, row in enumerate(self.grid):
			for x, tile in enumerate(row):
				if tile:
					walls.append(pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
		walls.extend(self.obstacles)
		walls.extend(door.rect for door in self.doors if not door.open)
		return walls

	def nearby_interactables(self):
		return self.interactables

	def collect_key(self, player):
		for key in self.keys[:]:
			if player.rect.collidepoint(key.x, key.y):
				self.keys.remove(key)
				player.has_key = True
				return True
		return False

	def draw(self, surface, camera):
		start_x = max(0, int(camera.x // TILE_SIZE))
		end_x = min(GRID_WIDTH, int((camera.x + surface.get_width()) // TILE_SIZE) + 2)
		start_y = max(0, int(camera.y // TILE_SIZE))
		end_y = min(GRID_HEIGHT, int((camera.y + surface.get_height()) // TILE_SIZE) + 2)
		for y in range(start_y, end_y):
			for x in range(start_x, end_x):
				rect = pygame.Rect(x * TILE_SIZE - camera.x, y * TILE_SIZE - camera.y, TILE_SIZE, TILE_SIZE)
				if self.grid[y][x]:
					pygame.draw.rect(surface, (12, 14, 16), rect)
					pygame.draw.rect(surface, (24, 27, 28), rect, 1)
				else:
					variation = (x * 17 + y * 31 + self.seed) % 5
					shade = 27 + variation
					pygame.draw.rect(surface, (shade, shade + 1, shade), rect)
					pygame.draw.line(surface, (shade - 4, shade - 3, shade - 3), rect.topleft, rect.topright, 1)

		for obstacle in self.obstacles:
			rect = obstacle.move(-camera.x, -camera.y)
			pygame.draw.rect(surface, (43, 40, 35), rect)
			pygame.draw.rect(surface, (70, 63, 53), rect, 1)

		for door in self.doors:
			rect = door.rect.move(-camera.x, -camera.y)
			if not door.open:
				color = (108, 72, 43) if not door.locked else (107, 39, 43)
				pygame.draw.rect(surface, color, rect.inflate(-10, -5))

		for key in self.keys:
			point = (round(key.x - camera.x), round(key.y - camera.y))
			pygame.draw.circle(surface, (194, 162, 85), point, 7)
			pygame.draw.circle(surface, (245, 220, 145), point, 3)

		breaker_rect = self.breaker.rect.move(-camera.x, -camera.y)
		pygame.draw.rect(surface, (73, 81, 76), breaker_rect)
		pygame.draw.rect(surface, (119, 147, 112) if self.breaker.active else (139, 54, 53), breaker_rect, 3)
		elevator_rect = self.elevator.rect.move(-camera.x, -camera.y)
		pygame.draw.rect(surface, (42, 47, 48), elevator_rect)
		pygame.draw.rect(surface, (120, 124, 119), elevator_rect, 2)

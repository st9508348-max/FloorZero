import math
import random

import pygame


class Enemy:
	PERSONALITIES = ("stalker", "hunter", "drifter")

	def __init__(self, x, y, personality="stalker", seed=1):
		self.rect = pygame.Rect(0, 0, 30, 38)
		self.rect.center = (x, y)
		self.position = pygame.Vector2(self.rect.center)
		self.personality = personality if personality in self.PERSONALITIES else "stalker"
		self.random = random.Random(seed)
		self.state = "patrol"
		self.speed = {"stalker": 105, "hunter": 145, "drifter": 85}[self.personality]
		self.sight_range = {"stalker": 330, "hunter": 430, "drifter": 250}[self.personality]
		self.last_seen = pygame.Vector2(self.position)
		self.search_time = 0
		self.attack_cooldown = 0
		self.patrol_target = pygame.Vector2(x, y)

	def update(self, dt, player, walls, flashlight_on=False):
		distance = self.position.distance_to(player.position)
		detection_range = self.sight_range * (1.35 if flashlight_on else 1.0)
		if distance < detection_range:
			self.state = "chase"
			self.last_seen.update(player.position)
			self.search_time = 3.5
		elif self.state == "chase":
			self.state = "search"
		elif self.state == "search":
			self.search_time -= dt
			if self.search_time <= 0:
				self.state = "patrol"

		self.attack_cooldown = max(0, self.attack_cooldown - dt)
		if self.state == "chase":
			self._move_toward(dt, player.position, walls, self.speed)
			if self.rect.colliderect(player.rect) and self.attack_cooldown <= 0:
				player.take_damage(18 if self.personality == "hunter" else 12)
				self.attack_cooldown = 1.1
		elif self.state == "search":
			self._move_toward(dt, self.last_seen, walls, self.speed * 0.72)
		else:
			if self.position.distance_to(self.patrol_target) < 16:
				self.patrol_target.update(
					self.position.x + self.random.randint(-200, 200),
					self.position.y + self.random.randint(-150, 150),
				)
			self._move_toward(dt, self.patrol_target, walls, self.speed * 0.45)

	def _move_toward(self, dt, target, walls, speed):
		direction = pygame.Vector2(target) - self.position
		if direction.length_squared() == 0:
			return
		direction = direction.normalize()
		self._move_axis(direction.x * speed * dt, 0, walls)
		self._move_axis(0, direction.y * speed * dt, walls)

	def _move_axis(self, dx, dy, walls):
		if dx:
			self.position.x += dx
			self.rect.centerx = round(self.position.x)
			for wall in walls:
				if self.rect.colliderect(wall):
					self.rect.right = wall.left if dx > 0 else self.rect.right
					self.rect.left = wall.right if dx < 0 else self.rect.left
					self.position.x = self.rect.centerx
		if dy:
			self.position.y += dy
			self.rect.centery = round(self.position.y)
			for wall in walls:
				if self.rect.colliderect(wall):
					self.rect.bottom = wall.top if dy > 0 else self.rect.bottom
					self.rect.top = wall.bottom if dy < 0 else self.rect.top
					self.position.y = self.rect.centery

	def draw(self, surface, camera):
		rect = self.rect.move(-camera.x, -camera.y)
		color = (130, 37, 43) if self.state == "chase" else (83, 39, 42)
		pygame.draw.ellipse(surface, color, rect)
		pygame.draw.circle(surface, (222, 195, 164), (rect.centerx - 5, rect.centery - 3), 2)
		pygame.draw.circle(surface, (222, 195, 164), (rect.centerx + 5, rect.centery - 3), 2)


def create_floor_enemies(floor, count=2):
	enemies = []
	room_indices = list(range(len(floor.rooms)))
	floor.random.shuffle(room_indices)
	for index in range(min(count, len(room_indices))):
		point = floor._room_point(room_indices[index], 2)
		enemies.append(Enemy(point.x, point.y, Enemy.PERSONALITIES[(floor.floor_number + index) % 3], floor.seed + index))
	return enemies

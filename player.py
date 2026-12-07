import math

import pygame

from settings import (
	PLAYER_MAX_BATTERY,
	PLAYER_MAX_HEALTH,
	PLAYER_MAX_STAMINA,
	PLAYER_SPEED,
	PLAYER_SPRINT_SPEED,
	WIDTH,
	HEIGHT,
)


class Player:
	def __init__(self, x, y):
		self.rect = pygame.Rect(0, 0, 25, 30)
		self.rect.center = (x, y)
		self.position = pygame.Vector2(self.rect.center)
		self.health = PLAYER_MAX_HEALTH
		self.stamina = PLAYER_MAX_STAMINA
		self.battery = PLAYER_MAX_BATTERY
		self.flashlight_on = True
		self.has_key = False
		self.invulnerability = 0.0
		self.facing = pygame.Vector2(1, 0)
		self.darkness_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

	def update(self, dt, keys, walls):
		direction = pygame.Vector2(
			int(keys[pygame.K_d]) - int(keys[pygame.K_a]),
			int(keys[pygame.K_s]) - int(keys[pygame.K_w]),
		)
		moving = direction.length_squared() > 0
		if moving:
			direction = direction.normalize()
			self.facing = direction

		sprinting = moving and (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]) and self.stamina > 0
		speed = PLAYER_SPRINT_SPEED if sprinting else PLAYER_SPEED
		if sprinting:
			self.stamina = max(0, self.stamina - 30 * dt)
		else:
			self.stamina = min(PLAYER_MAX_STAMINA, self.stamina + 18 * dt)

		self._move_axis(direction.x * speed * dt, 0, walls)
		self._move_axis(0, direction.y * speed * dt, walls)

		if self.flashlight_on:
			self.battery = max(0, self.battery - 2.3 * dt)
			if self.battery <= 0:
				self.flashlight_on = False
		else:
			self.battery = min(PLAYER_MAX_BATTERY, self.battery + 0.8 * dt)

		self.invulnerability = max(0, self.invulnerability - dt)

	def _move_axis(self, dx, dy, walls):
		if dx:
			self.position.x += dx
			self.rect.centerx = round(self.position.x)
			for wall in walls:
				if self.rect.colliderect(wall):
					if dx > 0:
						self.rect.right = wall.left
					else:
						self.rect.left = wall.right
					self.position.x = self.rect.centerx
		if dy:
			self.position.y += dy
			self.rect.centery = round(self.position.y)
			for wall in walls:
				if self.rect.colliderect(wall):
					if dy > 0:
						self.rect.bottom = wall.top
					else:
						self.rect.top = wall.bottom
					self.position.y = self.rect.centery

	def toggle_flashlight(self):
		if self.flashlight_on:
			self.flashlight_on = False
		elif self.battery > 1:
			self.flashlight_on = True

	def take_damage(self, amount):
		if self.invulnerability > 0:
			return False
		self.health = max(0, self.health - amount)
		self.invulnerability = 0.9
		return True

	def interact(self, objects):
		for obj in objects:
			if self.rect.inflate(56, 56).colliderect(obj.rect):
				action = getattr(obj, "interact", None)
				if action:
					return action(self)
		return None

	def draw(self, surface, camera):
		draw_rect = self.rect.move(-camera.x, -camera.y)
		color = (207, 204, 190)
		if self.invulnerability and int(self.invulnerability * 12) % 2:
			color = (130, 45, 48)
		pygame.draw.ellipse(surface, color, draw_rect)
		eye = pygame.Vector2(draw_rect.center) + self.facing * 6
		pygame.draw.circle(surface, (28, 20, 19), (round(eye.x), round(eye.y)), 2)

	def flashlight_cone(self, surface, camera):
		if not self.flashlight_on:
			return
		center = pygame.Vector2(self.rect.center) - camera
		end = center + self.facing * 280
		angle = math.atan2(self.facing.y, self.facing.x)
		left = center + pygame.Vector2(math.cos(angle - 0.42), math.sin(angle - 0.42)) * 280
		right = center + pygame.Vector2(math.cos(angle + 0.42), math.sin(angle + 0.42)) * 280
		light = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
		pygame.draw.polygon(light, (191, 184, 146, 23), (center, left, end, right))
		surface.blit(light, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)

	def draw_darkness(self, surface, camera):
		darkness = self.darkness_surface
		darkness.fill((0, 0, 0, 232))
		center = pygame.Vector2(self.rect.center) - camera
		center_point = (round(center.x), round(center.y))

		ambient_radius = 54 if self.flashlight_on else 38
		for level in range(20, 0, -1):
			radius = max(2, round(ambient_radius * level / 20))
			alpha = round(20 + 212 * level / 20)
			pygame.draw.circle(darkness, (0, 0, 0, alpha), center_point, radius)

		if self.flashlight_on:
			angle = math.atan2(self.facing.y, self.facing.x)
			for level in range(64, 0, -1):
				radius = 300 * level / 64
				alpha = round(20 + 212 * level / 64)
				points = [center_point]
				for step in range(41):
					beam_angle = angle - 0.48 + 0.96 * step / 40
					points.append((
						round(center.x + math.cos(beam_angle) * radius),
						round(center.y + math.sin(beam_angle) * radius),
					))
				pygame.draw.polygon(darkness, (0, 0, 0, alpha), points)

		surface.blit(darkness, (0, 0))

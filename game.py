import asyncio

import pygame

from enemy import create_floor_enemies
from map import HotelFloor
from player import Player
from settings import COLOR_ACCENT, COLOR_BG, COLOR_MUTED, COLOR_TEXT, FPS, HEIGHT, TITLE, WIDTH


class FloorZeroGame:
	def __init__(self):
		pygame.init()
		pygame.display.set_caption(TITLE)
		self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
		self.clock = pygame.time.Clock()
		self.font = pygame.font.Font(None, 30)
		self.small_font = pygame.font.Font(None, 22)
		self.title_font = pygame.font.Font(None, 112)
		self.state = "menu"
		self.floor_number = 1
		self.message = ""
		self.message_time = 0
		self.buttons = []
		self.settings_index = 0
		self.running = True
		self.start_floor()

	def start_floor(self):
		self.floor = HotelFloor(self.floor_number)
		self.player = Player(20 * 48, 14 * 48)
		self.enemies = create_floor_enemies(self.floor, 2 + self.floor_number // 3)
		self.camera = pygame.Vector2()

	async def run(self):
		while self.running:
			dt = min(self.clock.tick(FPS) / 1000, 0.05)
			self.handle_events()
			if self.state == "playing":
				self.update(dt)
			self.draw()
			await asyncio.sleep(0)

	def handle_events(self):
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				self.running = False
			elif event.type == pygame.KEYDOWN:
				if self.state == "playing":
					if self.floor.puzzle_active and event.key in (pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d):
						key = pygame.key.name(event.key).upper()
						self.message = self.floor.submit_puzzle_key(key)
						self.message_time = 2.5
					elif event.key == pygame.K_ESCAPE:
						self.state = "paused"
					elif event.key == pygame.K_f:
						self.player.toggle_flashlight()
					elif event.key == pygame.K_e:
						result = self.player.interact(self.floor.nearby_interactables())
						if result:
							self.message = result
							self.message_time = 2.5
				elif self.state == "paused":
					if event.key == pygame.K_ESCAPE:
						self.state = "playing"
					elif event.key == pygame.K_q:
						self.state = "menu"
				elif self.state in ("menu", "settings", "gameover", "complete"):
					if event.key == pygame.K_ESCAPE:
						self.state = "menu"
			elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
				self.handle_click(event.pos)

	def handle_click(self, position):
		for label, rect, action in self.buttons:
			if rect.collidepoint(position):
				if action == "play":
					self.floor_number = 1
					self.start_floor()
					self.state = "playing"
				elif action == "settings":
					self.state = "settings"
				elif action == "quit":
					self.running = False
				elif action == "back":
					self.state = "menu"
				elif action == "resume":
					self.state = "playing"
				elif action == "menu":
					self.state = "menu"
				elif action == "next":
					self.floor_number += 1
					self.start_floor()
					self.state = "playing"
				break

	def update(self, dt):
		keys = pygame.key.get_pressed()
		walls = self.floor.collision_rects()
		if not self.floor.puzzle_active:
			self.player.update(dt, keys, walls)
		if self.floor.collect_key(self.player):
			self.message = "Brass key acquired. Find the elevator breaker."
			self.message_time = 3
		for enemy in self.enemies:
			enemy.update(dt, self.player, walls, self.player.flashlight_on)
		self.message_time = max(0, self.message_time - dt)
		if self.player.health <= 0:
			self.state = "gameover"
		elif self.floor.complete:
			self.state = "complete"
		self.camera.x = max(0, min(self.player.rect.centerx - WIDTH // 2, self.floor.world_width - WIDTH))
		self.camera.y = max(0, min(self.player.rect.centery - HEIGHT // 2, self.floor.world_height - HEIGHT))

	def draw(self):
		self.screen.fill(COLOR_BG)
		if self.state == "menu":
			self.draw_menu()
		elif self.state == "settings":
			self.draw_settings()
		elif self.state in ("playing", "paused", "complete", "gameover"):
			self.draw_game()
			if self.state == "paused":
				self.draw_overlay("PAUSED", ("RESUME", "MAIN MENU"), ("resume", "menu"))
			elif self.state == "complete":
				self.draw_overlay(f"FLOOR {self.floor_number} CLEARED", ("DESCEND", "MAIN MENU"), ("next", "menu"))
			elif self.state == "gameover":
				self.draw_overlay("YOU WERE TAKEN", ("MAIN MENU",), ("menu",))
		pygame.display.flip()

	def draw_menu(self):
		self._draw_atmosphere()
		self.buttons = []
		title = self.title_font.render("FLOOR ZERO", True, (218, 215, 203))
		self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 228)))
		subtitle = self.small_font.render("THE HOTEL HAS NO GROUND FLOOR", True, (151, 145, 130))
		self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 288)))
		self._button("PLAY", pygame.Rect(510, 386, 260, 54), "play")
		self._button("SETTINGS", pygame.Rect(510, 454, 260, 54), "settings")
		self._button("QUIT", pygame.Rect(510, 522, 260, 54), "quit")
		self._footer("A HOTEL THAT REMEMBERS EVERY GUEST")

	def draw_settings(self):
		self._draw_atmosphere()
		self.buttons = []
		self._heading("SETTINGS", 250)
		self._text("WASD    MOVE         SHIFT    SPRINT", (WIDTH // 2, 360), self.font, COLOR_TEXT)
		self._text("F    FLASHLIGHT         E    INTERACT         ESC    PAUSE", (WIDTH // 2, 407), self.small_font, COLOR_MUTED)
		self._button("BACK", pygame.Rect(510, 520, 260, 54), "back")

	def draw_game(self):
		self.floor.draw(self.screen, self.camera)
		for enemy in self.enemies:
			enemy.draw(self.screen, self.camera)
		self.player.draw(self.screen, self.camera)
		self.player.draw_darkness(self.screen, self.camera)
		self.draw_hud()

	def draw_hud(self):
		pygame.draw.rect(self.screen, (8, 10, 11), (24, 22, 300, 112))
		pygame.draw.rect(self.screen, (61, 64, 62), (24, 22, 300, 112), 1)
		self._text(f"FLOOR {self.floor_number:02d}", (42, 43), self.font, COLOR_TEXT, center=False)
		self._bar(42, 73, 120, 8, self.player.health, 100, (160, 49, 50))
		self._bar(42, 91, 120, 6, self.player.stamina, 100, (174, 158, 111))
		self._bar(42, 106, 120, 6, self.player.battery, 100, (135, 160, 142))
		objective = "KEY" if not self.player.has_key else ("BREAKER" if not self.floor.powered else "ELEVATOR")
		self._text(f"OBJECTIVE  {objective}", (180, 77), self.small_font, COLOR_MUTED, center=False)
		if self.message_time > 0:
			box = pygame.Rect(300, HEIGHT - 83, 680, 48)
			pygame.draw.rect(self.screen, (9, 11, 12), box)
			pygame.draw.rect(self.screen, (66, 65, 58), box, 1)
			self._text(self.message, box.center, self.small_font, COLOR_TEXT)

	def draw_overlay(self, title, labels, actions):
		shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
		shade.fill((0, 0, 0, 205))
		self.screen.blit(shade, (0, 0))
		self.buttons = []
		self._heading(title, 285)
		start_y = 360 if len(labels) > 1 else 390
		for index, (label, action) in enumerate(zip(labels, actions)):
			self._button(label, pygame.Rect(510, start_y + index * 68, 260, 54), action)

	def _draw_atmosphere(self):
		for y in range(0, HEIGHT, 4):
			shade = 10 + round(7 * y / HEIGHT)
			pygame.draw.line(self.screen, (shade, shade + 1, shade + 1), (0, y), (WIDTH, y))
		pygame.draw.rect(self.screen, (17, 19, 20), (0, 0, 13, HEIGHT))
		pygame.draw.rect(self.screen, (39, 22, 23), (WIDTH - 9, 0, 9, HEIGHT))
		for x in range(30, WIDTH, 80):
			if (x * 7) % 5 == 0:
				pygame.draw.line(self.screen, (19, 21, 21), (x, 0), (x + 30, HEIGHT), 1)

	def _heading(self, text, y):
		heading = self.title_font.render(text, True, COLOR_TEXT)
		self.screen.blit(heading, heading.get_rect(center=(WIDTH // 2, y)))

	def _button(self, label, rect, action):
		hovered = rect.collidepoint(pygame.mouse.get_pos())
		fill = (35, 29, 29) if hovered else (18, 20, 21)
		pygame.draw.rect(self.screen, fill, rect)
		pygame.draw.rect(self.screen, COLOR_ACCENT if hovered else (73, 68, 62), rect, 1)
		text = self.font.render(label, True, (230, 225, 214) if hovered else COLOR_MUTED)
		self.screen.blit(text, text.get_rect(center=rect.center))
		self.buttons.append((label, rect, action))

	def _text(self, text, position, font, color, center=True):
		rendered = font.render(text, True, color)
		rect = rendered.get_rect(center=position) if center else rendered.get_rect(topleft=position)
		self.screen.blit(rendered, rect)

	def _bar(self, x, y, width, height, value, maximum, color):
		pygame.draw.rect(self.screen, (39, 41, 40), (x, y, width, height))
		fill_width = round(width * max(0, value) / maximum)
		pygame.draw.rect(self.screen, color, (x, y, fill_width, height))

	def _footer(self, text):
		footer = self.small_font.render(text, True, (91, 91, 84))
		self.screen.blit(footer, footer.get_rect(center=(WIDTH // 2, HEIGHT - 34)))
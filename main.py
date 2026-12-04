#William
#Start Date: 11/19/2026
#Top down Survival Game based on dead town, with Mechcanics from the long dark.

#V0.1
#the starting foundation, with movement, stats, and pickups.
#you can build a fire, drink water, and eat food.

#v0.2
#Increased the world size, added cabins with stoves, and temperature variations, increased the food and wate limit.
#changed the screen size and added a menu, pause menu thats pause the game world.

import math
import random
import sys
import pygame

# --- INITIALIZATION ---
pygame.init()
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w ,info.current_h - 60
VIEW_HEIGHT = HEIGHT - 100  # Playable area above the bottom HUD
WORLD_WIDTH, WORLD_HEIGHT = 3000, 3000

screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)



pygame.display.set_caption("FrostBite - 2D Survival Prototype")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 18)
large_font = pygame.font.SysFont("consolas", 36, bold=True)

# --- COLORS ---
SNOW_DAY = (210, 225, 235)
SNOW_NIGHT = (40, 55, 75)
ICE_DAY = (155, 205, 235)
ICE_NIGHT = (25, 65, 95)
CABIN_FLOOR = (115, 85, 60)
CABIN_WALL = (65, 45, 30)
STOVE_OFF = (45, 45, 50)
STOVE_ON = (255, 95, 25)
TREE_TRUNK = (75, 50, 35)
TREE_LEAVES = (30, 80, 45)
PLAYER_COLOR = (50, 120, 200)
FIRE_COLOR = (255, 120, 20)
FIRE_GLOW = (255, 200, 80)
TREE_COLOR = (35, 85, 50)
LOOT_COLOR = (180, 130, 70)
METAL_CRATE = (95, 179, 87)
PLASTIC_TUB = (209, 209, 197)
UI_BG = (20, 25, 30)
WHITE = (255, 255, 255)
RED = (220, 60, 60)
BLUE = (70, 170, 255)
ORANGE = (240, 150, 50)
GREEN = (80, 200, 100)

"""World"""
class World:

  def __init__(self):
    self.lakes = []
    self.cabins = []  # Dicts containing floor_rect and list of wall_rects
    self.trees = []  # List of dicts with pos and trunk_radius
    self.generate_world()

  def generate_world(self):
    # 1. Generate Frozen Lakes
    lake_coords = [
        (500, 500, 450, 320),
        (2100, 700, 520, 400),
        (1400, 2200, 600, 380),
        (450, 2300, 380, 350),
    ]
    for x, y, w, h in lake_coords:
      self.lakes.append(pygame.Rect(x, y, w, h))

    # 2. Generate Ruined Cabins with rotated doorways & wood stoves
    # Format: (x, y, w, h, door_side, stove_size)
    cabin_spots = [
        (500, 125, 360, 290, "bottom", "large"),  # Near The Upper Left Lake
        (175, 500, 200, 300, "right", "standard"),
        (1100, 400, 280, 240, "left", "standard"),

        (1700, 2550, 250, 200, "top", "large"),
        (2400, 350, 220, 260, "left", "standard"),
    ]
    wall_t = 16
    door_w = 64

    for x, y, w, h, door_side, stove_size in cabin_spots:
      floor_rect = pygame.Rect(x, y, w, h)
      walls = []

      # Top wall
      if door_side == "top":
        walls.append(pygame.Rect(x, y, (w - door_w) // 2, wall_t))
        walls.append(pygame.Rect(x + (w + door_w) // 2, y, (w - door_w) // 2, wall_t))
      else:
        walls.append(pygame.Rect(x, y, w, wall_t))

      # Bottom wall
      if door_side == "bottom":
        walls.append(pygame.Rect(x, y + h - wall_t, (w - door_w) // 2, wall_t))
        walls.append(pygame.Rect(x + (w + door_w) // 2, y + h - wall_t, (w - door_w) // 2, wall_t))
      else:
        walls.append(pygame.Rect(x, y + h - wall_t, w, wall_t))

      # Left wall
      if door_side == "left":
        walls.append(pygame.Rect(x, y, wall_t, (h - door_w) // 2))
        walls.append(pygame.Rect(x, y + (h + door_w) // 2, wall_t, (h - door_w) // 2))
      else:
        walls.append(pygame.Rect(x, y, wall_t, h))

      # Right wall
      if door_side == "right":
        walls.append(pygame.Rect(x + w - wall_t, y, wall_t, (h - door_w) // 2))
        walls.append(pygame.Rect(x + w - wall_t, y + (h + door_w) // 2, wall_t, (h - door_w) // 2,))
      else:
        walls.append(pygame.Rect(x + w - wall_t, y, wall_t, h))

      if stove_size == "large":
        long_side, short_side = 68, 38
        heat_bonus = 40
        glow_radius = 68
      else:  # "standard"
        long_side, short_side = 42, 32
        heat_bonus = 25
        glow_radius = 48

      if door_side == "bottom":
        sw, sh = long_side, short_side
        sx, sy = x + w // 2 - sw // 2, y + wall_t + 12
      elif door_side == "top":
        sw, sh = long_side, short_side
        sx, sy = x + w // 2 - sw // 2, y + h - wall_t - sh - 12
      elif door_side == "right":
        sw, sh = short_side, long_side
        sx, sy = x + wall_t + 12, y + h // 2 - sh // 2
      else:  # "left"
        sw, sh = short_side, long_side
        sx, sy = x + w - wall_t - sw - 12, y + h // 2 - sh // 2

      stove = {
          "rect": pygame.Rect(sx, sy, sw, sh),
          "fuel": 0.0,
          "size": stove_size,
          "heat": heat_bonus,
          "glow": glow_radius,
      }
      self.cabins.append({"floor": floor_rect, "walls": walls, "stove": stove})

    # 3. Generate Forest Trees (avoiding cabins, lakes, and player spawn)
    spawn_zone = pygame.Rect(1300, 1300, 400, 400)
    for _ in range(180):
      tx = random.randint(60, WORLD_WIDTH - 60)
      ty = random.randint(60, WORLD_HEIGHT - 60)
      tree_point = pygame.Rect(tx - 30, ty - 30, 60, 60)

      if tree_point.colliderect(spawn_zone):
        continue
      if any(tree_point.colliderect(lake) for lake in self.lakes):
        continue
      if any(tree_point.colliderect(c["floor"].inflate(40, 40))
             for c in self.cabins
      ):
        continue

      self.trees.append({
          "pos": pygame.Vector2(tx, ty),
          "trunk_r": 12,
          "canopy_r": random.randint(32, 46),
      })

  def get_wall_rects(self):
    all_walls = []
    for cabin in self.cabins:
      all_walls.extend(cabin["walls"])
    return all_walls

  def is_indoors(self, pos):
    for cabin in self.cabins:
      if cabin["floor"].collidepoint(pos.x, pos.y):
        return True
    return False

  def is_on_ice(self, pos):
    for lake in self.lakes:
      if lake.collidepoint(pos.x, pos.y):
        return True
    return False

  def update_stoves(self, dt):
    for cabin in self.cabins:
      if cabin["stove"]["fuel"] > 0:
        cabin["stove"]["fuel"] = max(0.0, cabin["stove"]["fuel"] - dt)

  def get_cabin_heat(self, pos):
    for cabin in self.cabins:
      if cabin["floor"].collidepoint(pos.x, pos.y):
        # +15°C base shelter bonus, +25°C extra if the cabin's stove is lit
        stove = cabin["stove"]
        return 15 + (stove["heat"] if stove["fuel"] > 0 else 0)
    return 0


"""Player"""
class Player:

  def __init__(self, x, y):
    self.pos = pygame.Vector2(x, y)
    self.base_speed = 220  # Renamed from self.speed
    self.radius = 16
    self.angle = 0

    self.health = 100.0
    self.max_health = 100.0

    self.warmth = 350.0
    self.max_warmth = 500.0

    self.calories = 3000.0
    self.max_calories = 3000.0

    self.hydration = 3000.0
    self.max_hydration = 3000.0
    
    self.inventory = {"wood": 2, "food": 1, "water": 1}

    

  # NEW METHOD: Handles wall and tree collisions inside the 3000x3000 world
  def move_and_collide(self, dx, dy, walls, trees):
    self.pos.x += dx
    self.pos.x = max(self.radius, min(WORLD_WIDTH - self.radius, self.pos.x))
    player_rect = pygame.Rect(
        self.pos.x - self.radius,
        self.pos.y - self.radius,
        self.radius * 2,
        self.radius * 2,
    )
    for wall in walls:
      if player_rect.colliderect(wall):
        if dx > 0:
          self.pos.x = wall.left - self.radius
        elif dx < 0:
          self.pos.x = wall.right + self.radius
        player_rect.x = self.pos.x - self.radius

    self.pos.y += dy
    self.pos.y = max(self.radius, min(WORLD_HEIGHT - self.radius, self.pos.y))
    player_rect.y = self.pos.y - self.radius
    for wall in walls:
      if player_rect.colliderect(wall):
        if dy > 0:
          self.pos.y = wall.top - self.radius
        elif dy < 0:
          self.pos.y = wall.bottom + self.radius
        player_rect.y = self.pos.y - self.radius

    for tree in trees:
      diff = self.pos - tree["pos"]
      dist = diff.length()
      min_dist = self.radius + tree["trunk_r"]
      if 0 < dist < min_dist:
        self.pos += diff.normalize() * (min_dist - dist)

  # UPDATED METHOD: Accepts camera_offset and world
  def update(
      self,
      dt,
      keys,
      mouse_screen_pos,
      camera_offset,
      effective_temp,
      campfires,
      world,
  ):
    # Slippery ice speed boost
    current_speed = (
        self.base_speed * 1.35
        if world.is_on_ice(self.pos)
        else self.base_speed
    )

    move = pygame.Vector2(0, 0)
    if keys[pygame.K_w]:
      move.y -= 1
    if keys[pygame.K_s]:
      move.y += 1
    if keys[pygame.K_a]:
      move.x -= 1
    if keys[pygame.K_d]:
      move.x += 1

    if move.length() > 0:
      move = move.normalize() * current_speed * dt
      solid_rects = world.get_wall_rects() + [
          c["stove"]["rect"] for c in world.cabins
      ]
      self.move_and_collide(move.x, move.y, solid_rects, world.trees)

    # Translate screen mouse position to world position
    mouse_world_x = mouse_screen_pos[0] + camera_offset.x
    mouse_world_y = mouse_screen_pos[1] + camera_offset.y
    self.angle = math.atan2(
        mouse_world_y - self.pos.y, mouse_world_x - self.pos.x
    )

    near_fire = any(
        self.pos.distance_to(fire["pos"]) < 120 for fire in campfires
    )

    self.calories = max(0.0, self.calories - 0.2 * dt)
    self.hydration = max(0.0, self.hydration - 0.6 * dt)

    if near_fire:
      self.warmth = min(self.max_warmth, self.warmth + 12.0 * dt)
    elif effective_temp >= 5:
      self.warmth = min(self.max_warmth, self.warmth + 3.0 * dt)
    else:
      cold_drain = max(0.5, (15 - effective_temp) * 0.15)
      self.warmth = max(0.0, self.warmth - cold_drain * dt)

    if self.warmth <= 0:
      self.health -= 4.0 * dt
    if self.calories <= 0:
      self.health -= 2.0 * dt
    if self.hydration <= 0:
      self.health -= 3.5 * dt

    if (
        self.warmth > self.max_warmth * 0.5
        and self.calories > self.max_calories * 0.5
        and self.hydration > self.max_hydration * 0.5
        and self.health < self.max_health
    ):
      self.health = min(100.0, self.health + 1.5 * dt)

  # UPDATED METHOD: Draws player shifted by camera_offset
  def draw(self, surface, camera_offset):
    screen_pos = (
        int(self.pos.x - camera_offset.x),
        int(self.pos.y - camera_offset.y),
    )
    pygame.draw.circle(surface, PLAYER_COLOR, screen_pos, self.radius)
    end_x = screen_pos[0] + math.cos(self.angle) * 24
    end_y = screen_pos[1] + math.sin(self.angle) * 24
    pygame.draw.line(surface, WHITE, screen_pos, (end_x, end_y), 4)


def spawn_loot(world, count=45):
  items = []
  types = ["wood", "food", "water"]
  for _ in range(count):
    if random.random() < 0.35 and world.cabins:
      cabin = random.choice(world.cabins)["floor"]
      x = random.randint(cabin.left + 25, cabin.right - 25)
      y = random.randint(cabin.top + 25, cabin.bottom - 25)
      loot_type = random.choice(["food", "water"])
    else:
      x = random.randint(60, WORLD_WIDTH - 60)
      y = random.randint(60, WORLD_HEIGHT - 60)
      loot_type = random.choice(types)
    items.append({"pos": pygame.Vector2(x, y), "type": loot_type})
  return items


def draw_bar(surface, x, y, width, height, value, max_value, color, label):
  pygame.draw.rect(surface, (50, 50, 50), (x, y, width, height))
  ratio = max(0.0, min(1.0, value / max_value))
  fill_w = int(ratio * width)
  pygame.draw.rect(surface, color, (x, y, fill_w, height))
  pygame.draw.rect(surface, WHITE, (x, y, width, height), 1)
  
  pct = int(ratio * 100)
  text = font.render(f"{label}: {pct}%", True, WHITE)
  surface.blit(text, (x + 6, y + 2))

def draw_button(surface, rect, text, mouse_pos, base_color=(45, 55, 70), hover_color=(75, 95, 120)):
  is_hovered = rect.collidepoint(mouse_pos)
  color = hover_color if is_hovered else base_color
  pygame.draw.rect(surface, color, rect, border_radius=8)
  pygame.draw.rect(surface, WHITE, rect, 2, border_radius=8)

  label = font.render(text, True, WHITE)
  surface.blit(
    label,
    (
      rect.centerx - label.get_width() // 2,
      rect.centery - label.get_height() // 2,
    ),
  )
  return is_hovered


def main():
  
  world = World()
  player = Player(1480, 1560)
  loot_items = spawn_loot(world, 45)
  campfires = []
  camera_offset = pygame.Vector2(1480 - WIDTH // 2, 1560 - VIEW_HEIGHT // 2)


  game_time = 0.0  # Seconds elapsed (60s = 1 full day/night cycle)
  pending_respawns = []
  game_state = "MENU"  # States: "MENU", "PLAYING", "PAUSED", "GAME_OVER"

  # Main Menu Buttons
  start_btn = pygame.Rect(WIDTH // 2 - 120, HEIGHT // 2 - 10, 240, 48)
  quit_btn = pygame.Rect(WIDTH // 2 - 120, HEIGHT // 2 + 55, 240, 48)

  # Pause Menu Buttons
  resume_btn = pygame.Rect(WIDTH // 2 - 120, HEIGHT // 2 - 40, 240, 48)
  restart_btn = pygame.Rect(WIDTH // 2 - 120, HEIGHT // 2 + 25, 240, 48)
  menu_btn = pygame.Rect(WIDTH // 2 - 120, HEIGHT // 2 + 90, 240, 48)

  DAY_LENGTH = 180.0  # 180 seconds = 3 minutes per full day/night (90s day, 90s night)
  current_day = 1
  day_temp = random.randint(-6, 3)      # Milder to chilly daytime (-6°C to +3°C)
  night_temp = random.randint(-26, -14) # Freezing to brutal night (-26°C to -14°C)
  effective_temp = day_temp



  while True:
    dt = clock.tick(60) / 1000.0
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit()

      # --- MOUSE CLICKS FOR MENUS ---
      if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        if game_state == "MENU":
          if start_btn.collidepoint(mouse_pos):
            game_state = "PLAYING"
          elif quit_btn.collidepoint(mouse_pos):
            pygame.quit()
            sys.exit()

        elif game_state == "PAUSED":
          if resume_btn.collidepoint(mouse_pos):
            game_state = "PLAYING"
          elif restart_btn.collidepoint(mouse_pos):
            main()
            return
          elif menu_btn.collidepoint(mouse_pos):
            main()
            return

      # --- KEYBOARD INPUTS ---
      if event.type == pygame.KEYDOWN:
        if game_state == "MENU":
          if event.key in (pygame.K_RETURN, pygame.K_SPACE):
            game_state = "PLAYING"
          elif event.key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()

        elif game_state == "PLAYING":
          if event.key in (pygame.K_ESCAPE, pygame.K_p):
            game_state = "PAUSED"
          # Eat Food
          elif event.key == pygame.K_1 and player.inventory["food"] > 0:
            player.inventory["food"] -= 1
            player.calories = min(player.max_calories, player.calories + 35.0)
          # Drink Water
          elif event.key == pygame.K_2 and player.inventory["water"] > 0:
            player.inventory["water"] -= 1
            player.hydration = min(player.max_hydration, player.hydration + 40.0)
          # Build Campfire
          elif event.key == pygame.K_3 and player.inventory["wood"] >= 2:
            player.inventory["wood"] -= 2
            campfires.append({"pos": player.pos.copy(), "fuel": 25.0})
          # [E] Light / Fuel Stove
          elif event.key == pygame.K_e and player.inventory["wood"] >= 1:
            for cabin in world.cabins:
              stove = cabin["stove"]
              if player.pos.distance_to(stove["rect"].center) < 65:
                player.inventory["wood"] -= 1
                stove["fuel"] += 45.0
                break

        elif game_state == "PAUSED":
          if event.key in (pygame.K_ESCAPE, pygame.K_p):
            game_state = "PLAYING"

        elif game_state == "GAME_OVER":
          if event.key == pygame.K_r:
            main()
            return
          elif event.key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()



    if game_state == "PLAYING":
      game_time += dt
      

      # Check if a new day has started and roll new random weather
      new_day = int(game_time // DAY_LENGTH) + 1
      if new_day > current_day:
        current_day = new_day
        day_temp = random.randint(-6, 3)
        night_temp = random.randint(-26, -14)

        for entry in pending_respawns[:]:
          entry["days_left"] -= 1
          if entry["days_left"] <= 0:
            if random.random() < 0.50:  # 50% chance to respawn today
              loot_items.extend(spawn_loot(world, 1))
              pending_respawns.remove(entry)
            else:
              # Failed roll: reroll another 2 to 4 days before trying again
              entry["days_left"] = random.randint(5, 15)



      # Day/Night Cycle based on DAY_LENGTH
      cycle = (game_time % DAY_LENGTH) / DAY_LENGTH
      is_night = cycle > 0.5
      ambient_temp = night_temp if is_night else day_temp

      # 2. Shelter bonus (+15°C inside cabins)
      world.update_stoves(dt)
      effective_temp = ambient_temp + world.get_cabin_heat(player.pos)

      
      # 4. Update campfires
      for fire in campfires[:]:
        fire["fuel"] -= dt
        if fire["fuel"] <= 0:
          campfires.remove(fire)

      # 5. Update Player (single call with all 7 arguments)
      keys = pygame.key.get_pressed()
      player.update(
          dt, keys, mouse_pos, camera_offset, effective_temp, campfires, world

          
      )

      # 6. Center camera on player and clamp to world edges
      camera_offset.x = max(
          0, min(WORLD_WIDTH - WIDTH, player.pos.x - WIDTH // 2)
      )
      camera_offset.y = max(
          0, min(WORLD_HEIGHT - VIEW_HEIGHT, player.pos.y - VIEW_HEIGHT // 2)
      )

      # 7. Scavenging collision
      for item in loot_items[:]:
        if player.pos.distance_to(item["pos"]) < player.radius + 12:
          player.inventory[item["type"]] += 1
          loot_items.remove(item)

          pending_respawns.append({"days_left": random.randint(4, 12)})

      if player.health <= 0:
        game_state = "GAME_OVER"



    # --- RENDERING ---
    is_night = (game_time % DAY_LENGTH) > (DAY_LENGTH / 2)
    bg_color = SNOW_NIGHT if is_night else SNOW_DAY
    screen.fill(bg_color)

    is_night = (game_time % DAY_LENGTH) > (DAY_LENGTH / 2)

    # 1. Draw Frozen Lakes
    ice_color = ICE_NIGHT if is_night else ICE_DAY
    for lake in world.lakes:
      pygame.draw.rect(
          screen,
          ice_color,
          lake.move(-camera_offset.x, -camera_offset.y),
          border_radius=40,
      )


    # 2. Draw Ruined Cabins & Stoves
    for cabin in world.cabins:
      pygame.draw.rect(
          screen,
          CABIN_FLOOR,
          cabin["floor"].move(-camera_offset.x, -camera_offset.y),
      )
      for wall in cabin["walls"]:
        pygame.draw.rect(
            screen, CABIN_WALL, wall.move(-camera_offset.x, -camera_offset.y)
        )

      stove = cabin["stove"]
      shifted_stove = stove["rect"].move(-camera_offset.x, -camera_offset.y)
      if stove["fuel"] > 0:
        pygame.draw.circle(screen, FIRE_GLOW, shifted_stove.center, stove["glow"], 2)
        pygame.draw.rect(screen, STOVE_ON, shifted_stove, border_radius=4)
      else:
        pygame.draw.rect(screen, STOVE_OFF, shifted_stove, border_radius=4)
      pygame.draw.rect(screen, WHITE, shifted_stove, 1, border_radius=4)


    # 3. Draw Campfires
    for fire in campfires:
      pos = (
          int(fire["pos"].x - camera_offset.x),
          int(fire["pos"].y - camera_offset.y),
      )
      pygame.draw.circle(screen, FIRE_GLOW, pos, 110, 2)
      pygame.draw.circle(screen, FIRE_COLOR, pos, 14)

    # 4. Draw Scavenging Nodes
    for item in loot_items:
      pos = (
          int(item["pos"].x - camera_offset.x),
          int(item["pos"].y - camera_offset.y),
      )
      if -30 < pos[0] < WIDTH + 30 and -30 < pos[1] < VIEW_HEIGHT + 30:
        pygame.draw.rect(screen, LOOT_COLOR, (pos[0] - 12, pos[1] - 10, 24, 20))
        tag = font.render(item["type"][:2].upper(), True, WHITE)
        screen.blit(tag, (pos[0] - tag.get_width() // 2, pos[1] - tag.get_height() // 2))

    # 5. Draw Player
    player.draw(screen, camera_offset)

    # 6. Draw Forest Trees
    for tree in world.trees:
      pos = (
          int(tree["pos"].x - camera_offset.x),
          int(tree["pos"].y - camera_offset.y),
      )
      if -60 < pos[0] < WIDTH + 60 and -60 < pos[1] < VIEW_HEIGHT + 60:
        pygame.draw.circle(screen, TREE_TRUNK, pos, tree["trunk_r"])
        pygame.draw.circle(screen, TREE_LEAVES, pos, tree["canopy_r"], 3)

    # 7. Stove Interaction Prompt
    for cabin in world.cabins:
      stove = cabin["stove"]
      if player.pos.distance_to(stove["rect"].center) < 65:
        action = "Add Wood" if stove["fuel"] > 0 else "Light Stove"
        prompt = font.render(f"[E] {action} (1 Wood)", True, FIRE_GLOW)
        screen.blit(
            prompt,
            (
                stove["rect"].centerx - camera_offset.x - prompt.get_width() // 2,
                stove["rect"].top - camera_offset.y - 26,
            ),
        )



    # --- BOTTOM HUD PANEL ---
    pygame.draw.rect(screen, UI_BG, (0, HEIGHT - 100, WIDTH, 100))
    draw_bar(screen, 20, HEIGHT - 85, 180, 24, player.health, player.max_health, RED, "Health")
    draw_bar(screen, 20, HEIGHT - 45, 180, 24, player.warmth, player.max_warmth, BLUE, "Warmth")
    draw_bar(screen, 220, HEIGHT - 85, 180, 24, player.calories, player.max_calories, ORANGE, "Calories")
    draw_bar(screen, 220, HEIGHT - 45, 180, 24, player.hydration, player.max_hydration, GREEN, "Hydration")

    # Inventory & Controls Display
    inv_text = font.render(
        f"Inventory -> Wood: {player.inventory['wood']} | Food:"
        f" {player.inventory['food']} | Water: {player.inventory['water']}",
        True,
        WHITE,
    )
    ctrl_text = font.render(
        "[WASD] Move  [1] Food  [2] Water  [3] Campfire  [E] Stove",
        True,
        (180, 200, 220),
    )


    time_label = f"NIGHT ({effective_temp}°C)" if is_night else f"DAY ({effective_temp}°C)"
    env_text = font.render(
        f"Day {current_day} | {time_label} | Pos: ({int(player.pos.x)}, {int(player.pos.y)})",
        True,
        FIRE_GLOW,
    )

    screen.blit(inv_text, (430, HEIGHT - 85))
    screen.blit(ctrl_text, (430, HEIGHT - 58))
    screen.blit(env_text, (430, HEIGHT - 30))

    # --- MENU & OVERLAY SCREENS ---
    if game_state == "MENU":
      screen.fill((20, 28, 38))
      title = large_font.render("FROSTBITE", True, BLUE)
      subtitle = font.render(
          "Survive the cold. Scavenge cabins. Keep the fire lit.",
          True,
          (190, 205, 220),
      )
      screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 120))
      screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, HEIGHT // 2 - 70))

      draw_button(screen, start_btn, "Start Survival", mouse_pos)
      draw_button(screen, quit_btn, "Quit Game", mouse_pos)

    elif game_state == "PAUSED":
      overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
      overlay.fill((0, 0, 0, 165))
      screen.blit(overlay, (0, 0))

      pause_title = large_font.render("GAME PAUSED", True, WHITE)
      screen.blit(
          pause_title,
          (WIDTH // 2 - pause_title.get_width() // 2, HEIGHT // 2 - 110),
      )

      draw_button(screen, resume_btn, "Resume [ESC]", mouse_pos)
      draw_button(screen, restart_btn, "Restart Run", mouse_pos)
      draw_button(screen, menu_btn, "Main Menu", mouse_pos)

    elif game_state == "GAME_OVER":
      overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
      overlay.fill((0, 0, 0, 180))
      screen.blit(overlay, (0, 0))
      msg = large_font.render(
          f"YOU PERISHED - Survived {int(game_time)}s", True, RED
      )
      sub = font.render("Press [R] to Restart or [ESC] to Quit", True, WHITE)
      screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2 - 30))
      screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, HEIGHT // 2 + 20))

    pygame.display.flip()


if __name__ == "__main__":
  main()
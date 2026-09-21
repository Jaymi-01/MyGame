"""
The Knight & Hornet character controllers with dedicated, non-conflicting control schemes:
1. 'hollow_knight' (Default): Arrow keys for movement + ZXCA for actions (Zero conflict!)
2. 'wasd': WASD for movement + Space/J/K/E/U for actions
Safe ground spike respawn, Verlet cloaks, water swimming, and bench resting.
"""

import math
import pygame
from src.settings import (
    GRAVITY,
    MAX_FALL_SPEED,
    KNIGHT_SPEED,
    KNIGHT_ACCEL,
    KNIGHT_JUMP,
    KNIGHT_SLASH_DAMAGE,
    KNIGHT_SLASH_COOLDOWN,
    KNIGHT_DASH_SPEED,
    KNIGHT_DASH_DURATION,
    HORNET_SPEED,
    HORNET_ACCEL,
    HORNET_JUMP,
    HORNET_SLASH_DAMAGE,
    HORNET_SLASH_COOLDOWN,
    HORNET_DASH_SPEED,
    HORNET_DASH_DURATION,
    WALL_SLIDE_SPEED,
    WALL_JUMP_X,
    WALL_JUMP_Y,
    COYOTE_FRAMES,
    JUMP_BUFFER_FRAMES,
    SLASH_DURATION,
    POGO_BOUNCE_VELOCITY,
    KNOCKBACK_X,
    DASH_COOLDOWN,
    MAX_SOUL,
    INITIAL_SOUL,
    SOUL_PER_HIT,
    SPELL_COST,
    FOCUS_HEAL_TIME,
    FOCUS_COST,
    COLOR_MASK_BONE,
    COLOR_SOUL_CYAN,
    COLOR_SILK_RED,
    WATER_GRAVITY,
    WATER_MAX_FALL,
    WATER_SPEED,
    WATER_BUOYANCY
)
from src.combat import SlashAttack, SpellProjectile, GhostAfterimage
from src.graphics import create_hornet_sprite

class CloakNode:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.old_x = x
        self.old_y = y

class VerletCloak:
    def __init__(self, num_nodes: int = 5, spacing: float = 4.5):
        self.spacing = spacing
        self.nodes = [CloakNode(0.0, float(i * spacing)) for i in range(num_nodes)]

    def update(self, anchor_x: float, anchor_y: float, player_vx: float, player_vy: float, is_dashing: bool):
        self.nodes[0].x = anchor_x
        self.nodes[0].y = anchor_y

        for i in range(1, len(self.nodes)):
            node = self.nodes[i]
            vx = (node.x - node.old_x) * 0.88
            vy = (node.y - node.old_y) * 0.88
            node.old_x = node.x
            node.old_y = node.y

            vy += 0.35
            if is_dashing:
                vx -= player_vx * 0.22
                vy += 0.05
            else:
                vx -= player_vx * 0.12
                vy -= player_vy * 0.08

            node.x += vx
            node.y += vy

        for _ in range(3):
            self.nodes[0].x = anchor_x
            self.nodes[0].y = anchor_y
            for i in range(len(self.nodes) - 1):
                n1 = self.nodes[i]
                n2 = self.nodes[i + 1]
                dx = n2.x - n1.x
                dy = n2.y - n1.y
                dist = math.hypot(dx, dy)
                if dist > 0.001:
                    diff = (dist - self.spacing) / dist
                    if i == 0:
                        n2.x -= dx * diff
                        n2.y -= dy * diff
                    else:
                        n1.x += dx * diff * 0.5
                        n1.y += dy * diff * 0.5
                        n2.x -= dx * diff * 0.5
                        n2.y -= dy * diff * 0.5

class Player:
    def __init__(self, x: float, y: float, character: str = 'knight'):
        self.spawn_pos = (x, y)
        self.checkpoint_pos = (x, y)
        self.last_safe_ground = (x, y)
        self.character = character
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0

        self.width = 24
        self.height = 40
        self.rect = pygame.Rect(int(self.x), int(self.y), self.width, self.height)

        self.on_ground = False
        self.facing_right = True
        self.on_wall = 0
        self.is_wall_sliding = False
        self.in_water = False
        self.was_in_water = False

        self.coyote_timer = 0
        self.jump_buffer = 0
        self.jump_held = False

        # Health & SOUL / Silk
        self.max_health = 5
        self.health = self.max_health
        self.soul = float(INITIAL_SOUL)
        self.max_soul = float(MAX_SOUL)
        self.invincible_timer = 0

        # Combat
        self.slash_cooldown = 0
        self.active_slash: SlashAttack = None
        self.up_held = False
        self.down_held = False

        # Dash
        self.is_dashing = False
        self.dash_timer = 0
        self.dash_cooldown = 0
        self.dash_dir = 1
        self.has_air_dash = True

        # Focus / Healing
        self.is_focusing = False
        self.focus_timer = 0
        self.feedback_message = ""
        self.feedback_timer = 0

        # Bench resting
        self.is_sitting = False

        # Fluid Animation & Verlet Cloak
        self.cloak = VerletCloak(num_nodes=6, spacing=5.0)
        self.body_tilt = 0.0
        self.anim_tick = 0
        self.squash_x = 1.0
        self.squash_y = 1.0
        self.ghost_afterimages: list[GhostAfterimage] = []

    def set_character(self, char_name: str):
        self.character = char_name

    def sit_on_bench(self, bench_rect: pygame.Rect, sound_mgr=None):
        self.is_sitting = True
        self.rect.centerx = bench_rect.centerx
        self.rect.bottom = bench_rect.bottom - 2
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.vx = 0.0
        self.vy = 0.0
        self.checkpoint_pos = (self.x, self.y)
        self.last_safe_ground = (self.x, self.y)
        self.health = self.max_health
        self.soul = self.max_soul
        self.has_air_dash = True
        if sound_mgr:
            sound_mgr.play('bench_rest')

    def stand_up_from_bench(self):
        self.is_sitting = False

    def warp_to_safe_ground(self):
        self.x = float(self.last_safe_ground[0])
        self.y = float(self.last_safe_ground[1])
        self.rect.topleft = (int(self.x), int(self.y))
        self.vx = 0.0
        self.vy = -2.5
        self.invincible_timer = 75
        self.is_dashing = False
        self.is_focusing = False
        self.focus_timer = 0

    def reset(self, x: float = None, y: float = None):
        target_pos = (x, y) if (x is not None and y is not None) else self.checkpoint_pos
        self.x = float(target_pos[0])
        self.y = float(target_pos[1])
        self.vx = 0.0
        self.vy = 0.0
        self.rect.topleft = (int(self.x), int(self.y))
        self.last_safe_ground = target_pos
        self.health = self.max_health
        self.soul = float(INITIAL_SOUL)
        self.invincible_timer = 0
        self.slash_cooldown = 0
        self.active_slash = None
        self.is_dashing = False
        self.dash_timer = 0
        self.dash_cooldown = 0
        self.is_focusing = False
        self.focus_timer = 0
        self.is_sitting = False
        self.ghost_afterimages.clear()

    def handle_input(self, keys, control_scheme: str = 'hollow_knight'):
        if self.is_sitting:
            if any(keys[k] for k in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
                                     pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s,
                                     pygame.K_z, pygame.K_x, pygame.K_SPACE)):
                self.stand_up_from_bench()
            else:
                return

        # -------------------------------------------------------------
        # SEPARATED INPUTS ACCORDING TO CONTROL SCHEME (NO CONFLICTS!)
        # -------------------------------------------------------------
        if control_scheme == 'hollow_knight':
            # Official Hollow Knight:
            # Arrows for movement, Z=Jump, X=Attack, C=Dash, A=Focus Heal (Hold A)
            self.up_held = keys[pygame.K_UP]
            self.down_held = keys[pygame.K_DOWN]
            self.jump_held = keys[pygame.K_z] or keys[pygame.K_SPACE]
            focus_key = keys[pygame.K_a]  # Hold A to Heal! (Never moves left!)
            left_key = keys[pygame.K_LEFT]
            right_key = keys[pygame.K_RIGHT]
        else:
            # Modern WASD Scheme:
            # WASD for movement, Space=Jump, J=Attack, K/Shift=Dash, E/Q/H=Focus Heal
            self.up_held = keys[pygame.K_w] or keys[pygame.K_UP]
            self.down_held = keys[pygame.K_s] or keys[pygame.K_DOWN]
            self.jump_held = keys[pygame.K_SPACE]
            focus_key = keys[pygame.K_e] or keys[pygame.K_q] or keys[pygame.K_h]  # Hold E or Q to Heal!
            left_key = keys[pygame.K_a] or keys[pygame.K_LEFT]  # A moves left!
            right_key = keys[pygame.K_d] or keys[pygame.K_RIGHT] # D moves right!

        if self.is_dashing:
            return

        # Focus / Healing logic
        if focus_key:
            if self.health >= self.max_health:
                self.feedback_message = "Masks Full!"
                self.feedback_timer = 25
                self.is_focusing = False
                self.focus_timer = 0
            elif self.soul < FOCUS_COST:
                self.feedback_message = "Need 33 SOUL / Silk to Heal!"
                self.feedback_timer = 30
                self.is_focusing = False
                self.focus_timer = 0
            else:
                self.is_focusing = True
                self.vx *= 0.4
                return
        else:
            self.is_focusing = False
            self.focus_timer = 0

        # Horizontal movement
        speed_stat = HORNET_SPEED if self.character == 'hornet' else KNIGHT_SPEED
        accel_stat = HORNET_ACCEL if self.character == 'hornet' else KNIGHT_ACCEL
        if self.in_water:
            speed_stat = WATER_SPEED

        move_dir = 0
        if left_key:
            move_dir -= 1
        if right_key:
            move_dir += 1

        target_vx = move_dir * speed_stat
        if move_dir != 0:
            self.vx += (target_vx - self.vx) * accel_stat
            self.facing_right = (move_dir > 0)
        else:
            self.vx += (0 - self.vx) * 0.75
            if abs(self.vx) < 0.1:
                self.vx = 0.0

    def trigger_attack(self, sound_mgr=None):
        if self.is_sitting:
            self.stand_up_from_bench()

        cooldown = HORNET_SLASH_COOLDOWN if self.character == 'hornet' else KNIGHT_SLASH_COOLDOWN
        if self.slash_cooldown > 0 or self.is_dashing:
            return None

        self.slash_cooldown = cooldown

        if self.up_held:
            slash_dir = 'up'
        elif self.down_held and not self.on_ground:
            slash_dir = 'down'
        else:
            slash_dir = 'forward'

        self.active_slash = SlashAttack(self.rect.centerx, self.rect.centery, slash_dir, self.facing_right)
        if sound_mgr:
            sound_mgr.play('needle' if self.character == 'hornet' else 'slash')
        return self.active_slash

    def trigger_dash(self, sound_mgr=None, particle_mgr=None):
        if self.is_sitting:
            self.stand_up_from_bench()

        if self.dash_cooldown > 0 or self.is_dashing:
            return False
        if not self.on_ground and not self.has_air_dash:
            return False

        dash_spd = HORNET_DASH_SPEED if self.character == 'hornet' else KNIGHT_DASH_SPEED
        dash_dur = HORNET_DASH_DURATION if self.character == 'hornet' else KNIGHT_DASH_DURATION

        self.is_dashing = True
        self.dash_timer = dash_dur
        self.dash_cooldown = DASH_COOLDOWN
        self.dash_dir = 1 if self.facing_right else -1
        self.vx = self.dash_dir * dash_spd
        self.vy = 0.0
        if not self.on_ground:
            self.has_air_dash = False

        if sound_mgr:
            sound_mgr.play('dash')
        if particle_mgr:
            particle_mgr.spawn_dash_cloud(self.rect.centerx, self.rect.centery, self.dash_dir)

        self._spawn_afterimage()
        return True

    def cast_spell(self, sound_mgr=None) -> SpellProjectile:
        if self.is_sitting:
            self.stand_up_from_bench()

        if self.soul >= SPELL_COST:
            self.soul -= SPELL_COST
            offset_x = self.rect.right if self.facing_right else self.rect.left - 58
            proj = SpellProjectile(offset_x, self.rect.centery - 16, self.facing_right)
            self.vx = -KNOCKBACK_X if self.facing_right else KNOCKBACK_X
            if sound_mgr:
                sound_mgr.play('needle_throw' if self.character == 'hornet' else 'spell')
            return proj
        else:
            self.feedback_message = "Need 33 SOUL / Silk for Spell!"
            self.feedback_timer = 25
            if sound_mgr:
                sound_mgr.play('error')
        return None

    def execute_pogo(self, sound_mgr=None, particle_mgr=None):
        self.vy = POGO_BOUNCE_VELOCITY
        self.has_air_dash = True
        self.squash_x = 0.75
        self.squash_y = 1.35
        if sound_mgr:
            sound_mgr.play('pogo')
        if particle_mgr:
            particle_mgr.spawn_pogo_spark(self.rect.centerx, self.rect.bottom)

    def gain_soul(self, amount: float = SOUL_PER_HIT):
        self.soul = min(self.max_soul, self.soul + amount)

    def _spawn_afterimage(self):
        snap = self._render_character_surface()
        self.ghost_afterimages.append(GhostAfterimage(snap, int(self.rect.centerx - snap.get_width() // 2),
                                                     int(self.rect.bottom - snap.get_height())))

    def update(self, tiles: list[pygame.Rect], water_rects: list[pygame.Rect],
               moving_platforms: list, hazard_spikes: list, particle_mgr, sound_mgr):
        self.anim_tick += 1
        if self.coyote_timer > 0:
            self.coyote_timer -= 1
        if self.jump_buffer > 0:
            self.jump_buffer -= 1
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        if self.slash_cooldown > 0:
            self.slash_cooldown -= 1
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1
        if self.feedback_timer > 0:
            self.feedback_timer -= 1

        if self.active_slash:
            if not self.active_slash.update():
                self.active_slash = None

        self.ghost_afterimages = [g for g in self.ghost_afterimages if g.update()]

        self.was_in_water = self.in_water
        self.in_water = any(self.rect.colliderect(w) for w in water_rects)

        if not self.was_in_water and self.in_water:
            self.has_air_dash = True
            if sound_mgr:
                sound_mgr.play('splash')
            if particle_mgr:
                particle_mgr.spawn_pogo_spark(self.rect.centerx, self.rect.bottom)

        if self.is_sitting:
            self.vx = 0.0
            self.vy = 0.0
            return

        if self.is_focusing:
            self.focus_timer += 1
            if particle_mgr and self.focus_timer % 3 == 0:
                particle_mgr.spawn_focus_charge(self.rect.centerx, self.rect.centery)

            if self.focus_timer >= FOCUS_HEAL_TIME:
                self.health = min(self.max_health, self.health + 1)
                self.soul -= FOCUS_COST
                self.focus_timer = 0
                if sound_mgr:
                    sound_mgr.play('heal')
                if particle_mgr:
                    particle_mgr.spawn_pogo_spark(self.rect.centerx, self.rect.centery)

        if self.is_dashing:
            self.dash_timer -= 1
            self.vy = 0.0
            dash_spd = HORNET_DASH_SPEED if self.character == 'hornet' else KNIGHT_DASH_SPEED
            self.vx = self.dash_dir * dash_spd
            if self.dash_timer % 2 == 0:
                self._spawn_afterimage()
            if self.dash_timer <= 0:
                self.is_dashing = False
                self.vx = self.dash_dir * (HORNET_SPEED if self.character == 'hornet' else KNIGHT_SPEED) * 0.85

        self._check_wall_contact(tiles)

        if not self.is_dashing:
            if self.in_water:
                self.vy += WATER_GRAVITY
                if self.jump_held:
                    self.vy = -3.5
                else:
                    self.vy = min(self.vy, WATER_MAX_FALL)
            elif self.is_wall_sliding and self.vy > 0:
                self.vy = min(self.vy + GRAVITY * 0.4, WALL_SLIDE_SPEED)
                if particle_mgr and self.anim_tick % 5 == 0:
                    wall_side = self.rect.right if self.on_wall == 1 else self.rect.left
                    particle_mgr.spawn_wall_dust(wall_side, self.rect.centery, self.on_wall == 1)
            else:
                self.vy = min(self.vy + GRAVITY, MAX_FALL_SPEED)

            if not self.jump_held and self.vy < -4.5 and not self.in_water:
                self.vy = -4.5

        jump_force = HORNET_JUMP if self.character == 'hornet' else KNIGHT_JUMP
        if self.jump_buffer > 0 and not self.is_dashing and not self.is_focusing:
            if self.in_water:
                self.vy = jump_force * 0.85
                self.jump_buffer = 0
                if sound_mgr:
                    sound_mgr.play('splash')
            elif self.coyote_timer > 0:
                self.vy = jump_force
                self.jump_buffer = 0
                self.coyote_timer = 0
                self.squash_x = 0.75
                self.squash_y = 1.3
                if sound_mgr:
                    sound_mgr.play('jump')
                if particle_mgr:
                    particle_mgr.spawn_jump_dust(self.rect.centerx, self.rect.bottom)
            elif self.is_wall_sliding or (self.on_wall != 0 and not self.on_ground):
                self.vx = -self.on_wall * WALL_JUMP_X
                self.vy = WALL_JUMP_Y
                self.facing_right = (self.vx > 0)
                self.jump_buffer = 0
                self.has_air_dash = True
                self.squash_x = 0.8
                self.squash_y = 1.25
                if sound_mgr:
                    sound_mgr.play('jump')
                if particle_mgr:
                    wall_x = self.rect.right if self.on_wall == 1 else self.rect.left
                    particle_mgr.spawn_jump_dust(wall_x, self.rect.centery)

        self.x += self.vx
        self.rect.x = int(self.x)
        for tile in tiles:
            if self.rect.colliderect(tile):
                if self.vx > 0:
                    self.rect.right = tile.left
                    self.x = float(self.rect.x)
                    self.vx = 0
                elif self.vx < 0:
                    self.rect.left = tile.right
                    self.x = float(self.rect.x)
                    self.vx = 0

        was_on_ground = self.on_ground
        self.y += self.vy
        self.rect.y = int(self.y)
        self.on_ground = False

        for tile in tiles:
            if self.rect.colliderect(tile):
                if self.vy > 0:
                    self.rect.bottom = tile.top
                    self.y = float(self.rect.y)
                    self.vy = 0
                    self.on_ground = True
                elif self.vy < 0:
                    self.rect.top = tile.bottom
                    self.y = float(self.rect.y)
                    self.vy = 0

        for mp in moving_platforms:
            mp_rect = mp.rect
            if self.rect.colliderect(mp_rect):
                if self.vy >= 0 and (self.rect.bottom - self.vy) <= mp_rect.top + 10:
                    self.rect.bottom = mp_rect.top
                    self.y = float(self.rect.y)
                    self.vy = 0
                    self.on_ground = True
                    self.x += mp.dx
                    self.y += mp.dy
                    self.rect.x = int(self.x)
                    self.rect.y = int(self.y)

        if self.on_ground and not self.in_water:
            near_spike = any(self.rect.inflate(12, 12).colliderect(hr) for hr, _ in hazard_spikes)
            if not near_spike:
                self.last_safe_ground = (float(self.rect.x), float(self.rect.y))

        if self.on_ground:
            self.has_air_dash = True
            self.coyote_timer = COYOTE_FRAMES
        elif was_on_ground and self.vy >= 0:
            self.coyote_timer = COYOTE_FRAMES

        if not was_on_ground and self.on_ground:
            self.squash_x = 1.3
            self.squash_y = 0.72
            if particle_mgr:
                particle_mgr.spawn_land_dust(self.rect.centerx, self.rect.bottom)

        cur_speed = HORNET_SPEED if self.character == 'hornet' else KNIGHT_SPEED
        target_tilt = (self.vx / cur_speed) * 12.0
        self.body_tilt += (target_tilt - self.body_tilt) * 0.2

        neck_x = self.rect.centerx - (4.0 if self.facing_right else -4.0)
        neck_y = self.rect.top + 14
        self.cloak.update(neck_x, neck_y, self.vx, self.vy, self.is_dashing)

    def _check_wall_contact(self, tiles: list[pygame.Rect]):
        self.on_wall = 0
        self.is_wall_sliding = False
        if self.on_ground:
            return

        left_sensor = pygame.Rect(self.rect.left - 2, self.rect.top + 4, 2, self.rect.height - 8)
        right_sensor = pygame.Rect(self.rect.right, self.rect.top + 4, 2, self.rect.height - 8)

        for tile in tiles:
            if left_sensor.colliderect(tile):
                self.on_wall = -1
            elif right_sensor.colliderect(tile):
                self.on_wall = 1

        if self.on_wall == -1 and not self.facing_right and self.vy > 0:
            self.is_wall_sliding = True
            self.has_air_dash = True
        elif self.on_wall == 1 and self.facing_right and self.vy > 0:
            self.is_wall_sliding = True
            self.has_air_dash = True

    def take_damage(self, sound_mgr=None, particle_mgr=None) -> bool:
        if self.invincible_timer > 0 or self.is_dashing:
            return False
        if self.is_sitting:
            self.stand_up_from_bench()

        self.health -= 1
        self.invincible_timer = 75
        self.vy = -6.8
        self.vx = -KNOCKBACK_X if self.facing_right else KNOCKBACK_X
        self.is_focusing = False
        self.focus_timer = 0
        if sound_mgr:
            sound_mgr.play('hurt')
        if particle_mgr:
            particle_mgr.spawn_nail_spark(self.rect.centerx, self.rect.centery)
        return self.health <= 0

    def _render_character_surface(self) -> pygame.Surface:
        if self.character == 'hornet':
            return create_hornet_sprite(
                active_slash=bool(self.active_slash),
                slash_dir=self.active_slash.direction if self.active_slash else 'forward',
                facing_right=self.facing_right,
                is_sitting=self.is_sitting
            )
        else:
            w, h = 42, 52
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            cx, cy = w // 2, h // 2

            if self.is_sitting:
                pygame.draw.ellipse(surf, (15, 17, 24), (cx - 7, cy + 4, 14, 16))
                head_w, head_h = 18, 19
                pygame.draw.ellipse(surf, COLOR_MASK_BONE, (cx - head_w // 2, cy - 8, head_w, head_h))
                l_horn = [(cx - 4, cy - 2), (cx - 10, cy - 18), (cx - 6, cy - 18), (cx - 1, cy - 4)]
                pygame.draw.polygon(surf, COLOR_MASK_BONE, l_horn)
                r_horn = [(cx + 4, cy - 2), (cx + 10, cy - 18), (cx + 6, cy - 18), (cx + 1, cy - 4)]
                pygame.draw.polygon(surf, COLOR_MASK_BONE, r_horn)
                pygame.draw.ellipse(surf, (12, 14, 18), (cx - 6, cy - 2, 5, 8))
                pygame.draw.ellipse(surf, (12, 14, 18), (cx + 1, cy - 2, 5, 8))
                return surf

            body_rect = pygame.Rect(cx - 7, cy + 2, 14, 18)
            pygame.draw.ellipse(surf, (15, 17, 24), body_rect)

            nail_len = 22
            if self.active_slash:
                if self.active_slash.direction == 'up':
                    nail_pts = [(cx + 4, cy - 2), (cx + 4, cy - 2 - nail_len), (cx + 2, cy - 2 - nail_len)]
                elif self.active_slash.direction == 'down':
                    nail_pts = [(cx + 4, cy + 12), (cx + 4, cy + 12 + nail_len), (cx + 2, cy + 12 + nail_len)]
                else:
                    nail_pts = [(cx + 6, cy + 4), (cx + 6 + nail_len, cy + 4), (cx + 6 + nail_len, cy + 2)]
            else:
                nail_pts = [(cx + 6, cy + 6), (cx + 10, cy + 20), (cx + 7, cy + 20)]

            pygame.draw.polygon(surf, (225, 235, 245), nail_pts)
            pygame.draw.polygon(surf, (140, 160, 180), nail_pts, 1)

            head_w, head_h = 18, 19
            head_rect = pygame.Rect(cx - head_w // 2, cy - 14, head_w, head_h)
            pygame.draw.ellipse(surf, COLOR_MASK_BONE, head_rect)
            pygame.draw.ellipse(surf, (175, 175, 170), head_rect, 1)

            l_horn = [(cx - 4, cy - 8), (cx - 10, cy - 24), (cx - 6, cy - 24), (cx - 1, cy - 10)]
            pygame.draw.polygon(surf, COLOR_MASK_BONE, l_horn)
            pygame.draw.polygon(surf, (175, 175, 170), l_horn, 1)

            r_horn = [(cx + 4, cy - 8), (cx + 10, cy - 24), (cx + 6, cy - 24), (cx + 1, cy - 10)]
            pygame.draw.polygon(surf, COLOR_MASK_BONE, r_horn)
            pygame.draw.polygon(surf, (175, 175, 170), r_horn, 1)

            pygame.draw.ellipse(surf, (12, 14, 18), (cx - 6, cy - 8, 5, 8))
            pygame.draw.ellipse(surf, (12, 14, 18), (cx + 1, cy - 8, 5, 8))

            if not self.facing_right:
                surf = pygame.transform.flip(surf, True, False)

            return surf

    def draw(self, surface: pygame.Surface, camera_offset: tuple[float, float]):
        cam_x, cam_y = camera_offset

        for afterimage in self.ghost_afterimages:
            afterimage.draw(surface, camera_offset)

        if self.invincible_timer > 0 and (self.invincible_timer // 4) % 2 == 0:
            return

        if not self.is_sitting:
            cloak_pts_left = []
            cloak_pts_right = []
            neck_pt = (self.cloak.nodes[0].x - cam_x, self.cloak.nodes[0].y - cam_y)

            for i, node in enumerate(self.cloak.nodes):
                nx = node.x - cam_x
                ny = node.y - cam_y
                width = 5.0 + i * 2.2
                cloak_pts_left.append((nx - width, ny))
                cloak_pts_right.append((nx + width, ny))

            full_cloak_poly = [neck_pt] + cloak_pts_right + list(reversed(cloak_pts_left))
            if len(full_cloak_poly) >= 4:
                cloak_color = (200, 35, 55) if self.character == 'hornet' else (30, 34, 46)
                highlight_color = (235, 75, 95) if self.character == 'hornet' else (45, 52, 70)
                pygame.draw.polygon(surface, cloak_color, full_cloak_poly)
                inner_poly = [neck_pt] + [(p[0] * 0.9 + neck_pt[0] * 0.1, p[1]) for p in cloak_pts_right]
                if len(inner_poly) >= 3:
                    pygame.draw.lines(surface, highlight_color, False, inner_poly, 2)

        char_surf = self._render_character_surface()
        orig_w = char_surf.get_width()
        orig_h = char_surf.get_height()
        target_w = max(6, int(orig_w * self.squash_x))
        target_h = max(6, int(orig_h * self.squash_y))

        scaled_surf = pygame.transform.scale(char_surf, (target_w, target_h))
        if abs(self.body_tilt) > 0.5 and not self.is_sitting:
            scaled_surf = pygame.transform.rotate(scaled_surf, -self.body_tilt)

        draw_x = int(self.rect.centerx - cam_x - scaled_surf.get_width() // 2)
        draw_y = int(self.rect.bottom - cam_y - scaled_surf.get_height())
        surface.blit(scaled_surf, (draw_x, draw_y))

        if self.is_focusing:
            prog = min(1.0, self.focus_timer / FOCUS_HEAL_TIME)
            ring_r = 28
            rx = int(self.rect.centerx - cam_x)
            ry = int(self.rect.centery - cam_y)
            ring_surf = pygame.Surface((ring_r * 2 + 4, ring_r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(ring_surf, (*COLOR_SOUL_CYAN, 80), (ring_r + 2, ring_r + 2), ring_r, 2)
            if prog > 0.05:
                rect_box = pygame.Rect(2, 2, ring_r * 2, ring_r * 2)
                pygame.draw.arc(ring_surf, (255, 255, 255), rect_box, -math.pi * 0.5, -math.pi * 0.5 + prog * 2 * math.pi, 4)
            surface.blit(ring_surf, (rx - ring_r - 2, ry - ring_r - 2))

        if self.active_slash:
            self.active_slash.draw(surface, camera_offset)

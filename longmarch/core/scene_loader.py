"""Scene loader and Level implementation."""

from pathlib import Path
import pygame
from ..constants import (
    COLOR_PLATFORM,
    COLOR_TEXT,
    DEBUG_RIVER,
    DEBUG_RIVER_POLY,
    DEBUG_DRAW_ZONES,
    DEBUG_DRAW_GROUND,
    COLOR_RIVER,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    GRAVITY,
)
from ..config.level_config import LevelConfig
from ..entities.factory import EntityFactory
from ..entities.player import Player
from ..entities.enemy import PatrolEnemy, WanderEnemy, PathEnemy
from ..entities.pickups import MedkitPickup, SupplyPickup
from ..entities.hazards import PitTrap, RiverZone
from ..entities.exit import ExitTrigger
from ..entities.projectile import Bullet
from ..systems.physics import PhysicsSystem
from ..systems.cold import ColdSystem
from ..systems.timer_system import TimerSystem
from ..systems.ground_polyline import GroundSurface
from ..utils.assets import load_image
from ..utils.timer import Cooldown

_BACKGROUND_CACHE = {}


def _resolve_background(config_path: str | None, allow_fallback: bool) -> Path | None:
    base = Path(__file__).resolve().parents[1] / "assets" / "backgrounds"
    if config_path:
        candidate = Path(config_path)
        if not candidate.is_absolute():
            candidate = Path(__file__).resolve().parents[2] / config_path
        if candidate.exists():
            return candidate
    if not allow_fallback:
        return None
    pngs = list(base.glob("*.png"))
    if len(pngs) == 1:
        return pngs[0]
    print("Level1 background not found or ambiguous; using solid color.")
    return None


def _load_background(path: Path | None) -> pygame.Surface | None:
    if path is None:
        return None
    key = str(path)
    if key in _BACKGROUND_CACHE:
        return _BACKGROUND_CACHE[key]
    image = pygame.image.load(path).convert()
    image = pygame.transform.smoothscale(image, (SCREEN_WIDTH, SCREEN_HEIGHT))
    _BACKGROUND_CACHE[key] = image
    return image


class Level:
    """Runtime level with entities and systems."""

    def __init__(self, config: LevelConfig, difficulty, event_bus, font) -> None:
        self.config = config
        self.difficulty = difficulty
        self.event_bus = event_bus
        self.font = font
        self.is_topdown = config.controlMode == "topdown"
        base_platforms = [pygame.Rect(*rect) for rect in config.platforms]
        self.start_platform = None
        if config.startPlatform:
            self.start_platform = pygame.Rect(
                config.startPlatform["x"],
                config.startPlatform["y"],
                config.startPlatform["w"],
                config.startPlatform["h"],
            )
        self.safe_platforms = []
        if config.safePlatforms:
            for entry in config.safePlatforms:
                rect = pygame.Rect(entry["x"], entry["y"], entry["w"], entry["h"])
                self.safe_platforms.append(rect)
        if self.start_platform or self.safe_platforms:
            self.platforms = []
            if self.start_platform:
                self.platforms.append(self.start_platform)
            self.platforms.extend(self.safe_platforms)
            self.platforms.extend(base_platforms)
        else:
            self.platforms = base_platforms
        self.player = Player(pygame.Rect(config.playerSpawn[0], config.playerSpawn[1], 32, 40),
                             max_hp=difficulty.playerMaxHp,
                             event_bus=event_bus)
        self.bullets = []
        self._fire_cooldown = Cooldown(0.2)
        self._fire_was_down = False
        self.kill_count = 0
        self.kill_required = None
        self.entities = []
        for entry in config.entities:
            entity = EntityFactory.create(entry["type"], difficulty, **entry)
            self.entities.append(entity)
        if config.enemies:
            for entry in config.enemies:
                if entry.get("type") != "patrol_enemy":
                    continue
                spawn = entry.get("spawn", {})
                width = entry.get("w", 40)
                height = entry.get("h", 30)
                rect = pygame.Rect(0, 0, width, height)
                rect.centerx = spawn.get("x", rect.centerx)
                rect.centery = spawn.get("y", rect.centery)
                base_speed = entry.get("speed", 80.0)
                speed = base_speed * difficulty.enemySpeedMul
                patrol_points = entry.get("patrolPoints", [])
                self.entities.append(PathEnemy(rect, patrol_points, speed))
        self.river_zones = []
        if config.riverZones:
            for zone in config.riverZones:
                rect = pygame.Rect(zone["x"], zone["y"], zone["w"], zone["h"])
                self.river_zones.append(RiverZone(rect))
        self.swamp_zones = []
        if config.swampZones:
            for zone in config.swampZones:
                rect = pygame.Rect(zone["x"], zone["y"], zone["w"], zone["h"])
                self.swamp_zones.append(rect)
        self.spike_zones = []
        if config.spikeZones:
            for zone in config.spikeZones:
                rect = pygame.Rect(zone["x"], zone["y"], zone["w"], zone["h"])
                self.spike_zones.append(rect)
        self.river_polygons = config.riverPolygons or []
        self.ground_surface = None
        self.ground_polylines = self._build_ground_polylines(config)
        self._ground_current = []
        if self.ground_polylines:
            self.ground_surface = GroundSurface(self.ground_polylines)
        self.river_mask = None
        self._river_surface = None
        self._player_mask = pygame.mask.Mask((self.player.rect.width, self.player.rect.height), fill=True)
        self._player_mask_count = self._player_mask.count()
        self._current_poly = []
        self._all_polys = list(self.river_polygons)
        if self.river_polygons:
            self._build_river_mask()
        self.physics = PhysicsSystem()
        self.cold_system = ColdSystem(difficulty.coldDamagePerSec) if config.needSupply else None
        time_limit = config.timeLimitOverride if config.timeLimitOverride else difficulty.timeLimit
        self.timer_system = TimerSystem(time_limit, event_bus) if config.name == "Level3" else None
        if self.timer_system:
            self.timer_system.reset()
        self.need_supply = config.needSupply
        if config.name == "Level2":
            supply_map = {"Easy": 4, "Normal": 5, "Hard": 6}
            self.need_supply = supply_map.get(getattr(difficulty, "name", ""), self.need_supply)
        self.cleared = False
        self.blocked_message = ""
        self.message_timer = 0.0
        self._timer_failed = False
        self._river_failed = False
        self._fall_failed = False
        self._enemy_damage_accum = 0.0
        self._enemy_damage_max = 0.0
        self._hazard_damage_per_sec = 0.0
        self._hazard_damage_accum = 0.0
        difficulty_name = getattr(difficulty, "name", "")
        if difficulty_name == "Easy":
            self._enemy_damage_max = 5.0
        elif difficulty_name == "Hard":
            self._enemy_damage_max = 20.0
        else:
            self._enemy_damage_max = 10.0
        if self.swamp_zones or self.spike_zones:
            self._hazard_damage_per_sec = getattr(difficulty, "hazardDamagePerSec", 0.0)
        if self._hazard_damage_per_sec > 0:
            print(f"{config.name} hazard DPS: {self._hazard_damage_per_sec}")
        self.unsafe_damage_per_sec = config.unsafeDamagePerSec or 0.0
        self._unsafe_accum = 0.0
        self._unsafe_exposed = False
        self._unsafe_warning = False
        self.platform_tile_path = None
        if config.name == "Level2":
            self.platform_tile_path = Path(__file__).resolve().parents[1] / "assets" / "tiles" / "sgrass5-1.png"
        if config.name == "Level3":
            self.kill_required = getattr(difficulty, "level3KillRequired", 0)
        self.event_bus.emit("level_started", name=config.name, kill_required=self.kill_required)
        self.player.reset_stats()
        self.player.reset_motion()
        self.background = None
        if config.background:
            allow_fallback = config.name == "Level1"
            path = _resolve_background(config.background, allow_fallback)
            self.background = _load_background(path)
        elif config.name == "Level1":
            path = _resolve_background(None, True)
            self.background = _load_background(path)

    def _build_river_mask(self) -> None:
        surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        for poly in self._all_polys:
            if len(poly) >= 3:
                pygame.draw.polygon(surface, COLOR_RIVER, poly)
        self.river_mask = pygame.mask.from_surface(surface)
        self._river_surface = surface

    def _build_ground_polylines(self, config: LevelConfig):
        if config.name != "Level3":
            return []
        if config.groundPolylines:
            return [[(p["x"], p["y"]) for p in line] for line in config.groundPolylines]
        if config.groundPolyline:
            return [[(p["x"], p["y"]) for p in config.groundPolyline]]
        return []

    def handle_event(self, event) -> None:
        if DEBUG_RIVER_POLY and self.config.name == "Level1":
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self._current_poly.append([event.pos[0], event.pos[1]])
                elif event.button == 3 and self._current_poly:
                    self._current_poly.pop()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and len(self._current_poly) >= 3:
                    self._all_polys.append(list(self._current_poly))
                    self._current_poly.clear()
                    self._build_river_mask()
                elif event.key == pygame.K_BACKSPACE:
                    self._current_poly.clear()
                elif event.key == pygame.K_s:
                    print("riverPolygons:", self._all_polys)
            return
        if DEBUG_DRAW_GROUND and self.config.name == "Level3":
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self._ground_current.append((event.pos[0], event.pos[1]))
                elif event.button == 3 and self._ground_current:
                    self._ground_current.pop()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and len(self._ground_current) >= 2:
                    self.ground_polylines.append(list(self._ground_current))
                    self._ground_current.clear()
                    self.ground_surface = GroundSurface(self.ground_polylines)
                elif event.key == pygame.K_BACKSPACE:
                    self._ground_current.clear()
                elif event.key == pygame.K_s:
                    output = [
                        [{"x": int(x), "y": int(y)} for x, y in line]
                        for line in self.ground_polylines
                    ]
                    print("groundPolylines:", output)

    def update(self, dt: float, keys) -> None:
        if self.timer_system:
            self.timer_system.update(dt)
            if self.timer_system.expired() and not self._timer_failed:
                self._timer_failed = True
                self.event_bus.emit("player_died")
        if self.cold_system:
            self.cold_system.update(self.player, dt)
        if self.is_topdown:
            key_map = {
                "left": keys[pygame.K_LEFT] or keys[pygame.K_a],
                "right": keys[pygame.K_RIGHT] or keys[pygame.K_d],
                "up": keys[pygame.K_UP] or keys[pygame.K_w],
                "down": keys[pygame.K_DOWN] or keys[pygame.K_s],
                "jump": keys[pygame.K_SPACE],
            }
            self.player.handle_topdown_input(key_map)
            self.player.update_topdown(dt, SCREEN_WIDTH, SCREEN_HEIGHT)
        else:
            in_hazard = self._in_hazard_zone()
            if self.config.name == "Level3" and self.ground_surface:
                self._fire_cooldown.update(dt)
                self._handle_fire(keys)
                self._apply_ground_physics(dt, keys)
            else:
                input_state = (
                    keys[pygame.K_LEFT] or keys[pygame.K_a],
                    keys[pygame.K_RIGHT] or keys[pygame.K_d],
                    keys[pygame.K_SPACE],
                )
                self.player.handle_input(input_state, 1.0)
                self.physics.apply(self.player, self.platforms, dt)
                ground_platform = self._get_ground_platform()
                self._update_unsafe_cold(dt, ground_platform)
            self._update_hazard_damage(dt, in_hazard)
            if not self._fall_failed and self.player.rect.top > SCREEN_HEIGHT + 20:
                self._fall_failed = True
                self.event_bus.emit("player_died")
        self.player.update(dt)
        for entity in self.entities:
            entity.update(dt)
        if self.config.name == "Level3":
            self._update_bullets(dt)
            self._handle_bullet_hits()
        self._apply_enemy_proximity_damage(dt)
        self._handle_collisions()
        if self.message_timer > 0.0:
            self.message_timer = max(0.0, self.message_timer - dt)

    def _handle_collisions(self) -> None:
        if self.player.z <= 0.0 and not self._river_failed:
            if self.river_mask:
                center = (self.player.rect.centerx, self.player.rect.centery)
                if 0 <= center[0] < SCREEN_WIDTH and 0 <= center[1] < SCREEN_HEIGHT:
                    if self.river_mask.get_at(center):
                        self._river_failed = True
                        self.event_bus.emit("player_died")
            for zone in self.river_zones:
                if zone.rect.collidepoint(self.player.rect.center):
                    self._river_failed = True
                    self.event_bus.emit("player_died")
        for entity in list(self.entities):
            if not entity.active:
                continue
            if isinstance(entity, MedkitPickup) and self.player.rect.colliderect(entity.rect):
                self.player.add_hp(entity.amount)
                entity.active = False
            elif isinstance(entity, SupplyPickup) and self.player.rect.colliderect(entity.rect):
                self.player.add_supply(entity.amount)
                entity.active = False
            elif isinstance(entity, PitTrap) and self.player.rect.colliderect(entity.rect):
                if entity.cooldown.ready():
                    self.player.apply_damage(entity.damage)
                    entity.cooldown.trigger()
            elif isinstance(entity, ExitTrigger) and self.player.rect.colliderect(entity.rect):
                self._attempt_clear()
        self.entities = [e for e in self.entities if e.active]

    def _attempt_clear(self) -> None:
        if self.timer_system and self.timer_system.expired():
            return
        if self.config.name == "Level3" and self.kill_required is not None:
            if self.kill_count < self.kill_required:
                self.blocked_message = f"击杀数不足：{self.kill_count}/{self.kill_required}"
                self.message_timer = 1.5
                return
        if self.need_supply is not None and self.player.supply < self.need_supply:
            self.blocked_message = "Not enough supply!"
            self.message_timer = 1.5
            return
        self.cleared = True

    def _get_ground_platform(self) -> pygame.Rect | None:
        if not self.player.on_ground:
            return None
        feet = pygame.Rect(self.player.rect.left, self.player.rect.bottom, self.player.rect.width, 2)
        for plat in self.platforms:
            if feet.colliderect(plat):
                return plat
        return None

    def _handle_fire(self, keys) -> None:
        firing = keys[pygame.K_f]
        if firing and not self._fire_was_down and self._fire_cooldown.ready():
            self._spawn_bullet()
            self._fire_cooldown.trigger()
        self._fire_was_down = firing

    def _spawn_bullet(self) -> None:
        facing = 1 if self.player.facing >= 0 else -1
        offset = 18
        x_pos = self.player.rect.centerx + (facing * offset)
        y_pos = self.player.rect.centery
        rect = pygame.Rect(0, 0, 24, 8)
        rect.center = (x_pos, y_pos)
        speed = 520.0 * facing
        self.bullets.append(Bullet(rect, speed, facing))

    def _update_bullets(self, dt: float) -> None:
        for bullet in self.bullets:
            bullet.update(dt)
        self.bullets = [bullet for bullet in self.bullets if bullet.active]

    def _handle_bullet_hits(self) -> None:
        if not self.bullets:
            return
        for bullet in self.bullets:
            if not bullet.active:
                continue
            for enemy in self.entities:
                if not enemy.active:
                    continue
                if not isinstance(enemy, (PatrolEnemy, WanderEnemy, PathEnemy)):
                    continue
                if bullet.rect.colliderect(enemy.rect):
                    bullet.active = False
                    enemy.active = False
                    self.kill_count += 1
                    self.event_bus.emit("enemy_killed", kill_count=self.kill_count)
                    break
        self.bullets = [bullet for bullet in self.bullets if bullet.active]
        self.entities = [entity for entity in self.entities if entity.active]

    def _apply_ground_physics(self, dt: float, keys) -> None:
        input_state = (
            keys[pygame.K_LEFT] or keys[pygame.K_a],
            keys[pygame.K_RIGHT] or keys[pygame.K_d],
            keys[pygame.K_SPACE],
        )
        self.player.handle_input(input_state, 1.0)
        self.player.vel_y += GRAVITY * dt
        self.player.rect.x += int(self.player.vel_x * dt)
        self.player.rect.y += int(self.player.vel_y * dt)
        foot_x = self.player.rect.centerx
        ground_y = self.ground_surface.get_ground_y(foot_x) if self.ground_surface else None
        if ground_y is not None and self.player.vel_y >= 0 and self.player.rect.bottom >= ground_y:
            self.player.rect.bottom = int(ground_y)
            self.player.vel_y = 0.0
            self.player.on_ground = True
            self.player.jump_count = 0
        else:
            self.player.on_ground = False

    def _update_unsafe_cold(self, dt: float, ground_platform: pygame.Rect | None) -> None:
        if not self.start_platform or not self.safe_platforms or self.unsafe_damage_per_sec <= 0:
            return
        if not self._unsafe_exposed:
            if ground_platform is None or ground_platform is not self.start_platform:
                self._unsafe_exposed = True
        if not self._unsafe_exposed:
            self._unsafe_warning = False
            return
        if ground_platform in self.safe_platforms:
            self._unsafe_warning = False
            return
        if ground_platform is None:
            self._unsafe_warning = False
            return
        self._unsafe_warning = True
        self._unsafe_accum += self.unsafe_damage_per_sec * dt
        if self._unsafe_accum >= 1.0:
            damage = int(self._unsafe_accum)
            self._unsafe_accum -= damage
            self.player.apply_true_damage(damage)

    def _in_hazard_zone(self) -> bool:
        if self.swamp_zones:
            for rect in self.swamp_zones:
                if self.player.rect.colliderect(rect):
                    return True
        if self.spike_zones:
            for rect in self.spike_zones:
                if self.player.rect.colliderect(rect):
                    return True
        return False

    def _update_hazard_damage(self, dt: float, in_hazard: bool) -> None:
        if self._hazard_damage_per_sec <= 0:
            return
        if not in_hazard:
            self._hazard_damage_accum = 0.0
            return
        self._hazard_damage_accum += self._hazard_damage_per_sec * dt
        if self._hazard_damage_accum >= 1.0:
            damage = int(self._hazard_damage_accum)
            self._hazard_damage_accum -= damage
            self.player.apply_true_damage(damage)

    def _apply_enemy_proximity_damage(self, dt: float) -> None:
        if self._enemy_damage_max <= 0 or self.player.hp <= 0:
            return
        nearest = None
        player_center = self.player.rect.center
        for entity in self.entities:
            if not entity.active:
                continue
            if isinstance(entity, (PatrolEnemy, WanderEnemy, PathEnemy)):
                dist = ((player_center[0] - entity.rect.centerx) ** 2 +
                        (player_center[1] - entity.rect.centery) ** 2) ** 0.5
                if nearest is None or dist < nearest:
                    nearest = dist
        radius = 200.0
        if nearest is None or nearest > radius:
            return
        t = max(0.0, min(1.0, 1.0 - (nearest / radius)))
        factor = t ** 2
        damage_per_sec = self._enemy_damage_max * factor
        self._enemy_damage_accum += damage_per_sec * dt
        if self._enemy_damage_accum >= 1.0:
            damage = int(self._enemy_damage_accum)
            self._enemy_damage_accum -= damage
            self.player.apply_true_damage(damage)

    def _depth_scale(self, y_pos: int) -> float:
        t = max(0.0, min(1.0, y_pos / SCREEN_HEIGHT))
        return 1.10 + (0.85 - 1.10) * t

    def draw(self, screen) -> None:
        if self.background:
            screen.blit(self.background, (0, 0))
        if not self.is_topdown:
            if self.platforms:
                if self.platform_tile_path:
                    for plat in self.platforms:
                        tile = load_image(self.platform_tile_path, (plat.width, plat.height))
                        if tile:
                            screen.blit(tile, plat.topleft)
                        else:
                            pygame.draw.rect(screen, COLOR_PLATFORM, plat)
                else:
                    for plat in self.platforms:
                        pygame.draw.rect(screen, COLOR_PLATFORM, plat)
            if self.config.name == "Level3":
                for bullet in self.bullets:
                    bullet.draw(screen, self.font)
            if DEBUG_DRAW_GROUND and self.config.name == "Level3":
                if self.ground_surface:
                    self.ground_surface.debug_draw(screen, self.font)
                    foot_x = self.player.rect.centerx
                    ground_y = self.ground_surface.get_ground_y(foot_x)
                    if ground_y is not None:
                        pygame.draw.circle(screen, (80, 220, 240), (foot_x, int(ground_y)), 4)
                if len(self._ground_current) >= 2:
                    pygame.draw.lines(screen, (255, 255, 255), False, self._ground_current, 2)
                elif len(self._ground_current) == 1:
                    point = self._ground_current[0]
                    pygame.draw.circle(screen, (255, 255, 255), (int(point[0]), int(point[1])), 3)
                hint = self.font.render("LMB add point | RMB undo | Enter commit | Backspace clear | S print", True, COLOR_TEXT)
                screen.blit(hint, (10, SCREEN_HEIGHT - 24))
            if DEBUG_DRAW_ZONES and (self.swamp_zones or self.spike_zones):
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                for rect in self.swamp_zones:
                    pygame.draw.rect(overlay, (60, 180, 90, 120), rect)
                for rect in self.spike_zones:
                    pygame.draw.rect(overlay, (200, 60, 60, 120), rect)
                screen.blit(overlay, (0, 0))
        if self.is_topdown:
            draw_items = []
            for entity in self.entities:
                if isinstance(entity, RiverZone) and not DEBUG_RIVER:
                    continue
                draw_items.append((entity.rect.bottom, "entity", entity))
            scale = self._depth_scale(self.player.rect.y)
            draw_rect = pygame.Rect(self.player.rect)
            draw_rect.width = int(self.player.rect.width * scale)
            draw_rect.height = int(self.player.rect.height * scale)
            draw_rect.centerx = self.player.rect.centerx
            draw_rect.centery = int(self.player.rect.centery - self.player.z)
            draw_items.append((draw_rect.bottom, "player", draw_rect))
            for _, kind, obj in sorted(draw_items, key=lambda item: item[0]):
                if kind == "entity":
                    obj.draw(screen, self.font)
                else:
                    frame = self.player.image
                    if frame:
                        scaled = pygame.transform.smoothscale(frame, (obj.width, obj.height))
                        screen.blit(scaled, obj.topleft)
                    else:
                        pygame.draw.rect(screen, self.player.color, obj)
                        label = self.font.render("P", True, (0, 0, 0))
                        screen.blit(label, (obj.x + 4, obj.y + 2))
            if DEBUG_RIVER and self.river_zones:
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                for zone in self.river_zones:
                    pygame.draw.rect(overlay, (*COLOR_RIVER, 90), zone.rect)
                screen.blit(overlay, (0, 0))
            if DEBUG_RIVER_POLY:
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                if self._river_surface:
                    overlay.blit(self._river_surface, (0, 0))
                for poly in self._all_polys:
                    if len(poly) >= 3:
                        pygame.draw.polygon(overlay, (*COLOR_RIVER, 90), poly)
                if len(self._current_poly) >= 2:
                    pygame.draw.lines(overlay, (255, 255, 255, 160), False, self._current_poly, 2)
                elif len(self._current_poly) == 1:
                    pygame.draw.circle(overlay, (255, 255, 255, 160), self._current_poly[0], 3)
                screen.blit(overlay, (0, 0))
                hint = self.font.render("LMB add point | RMB undo | Enter close | Backspace clear | S print", True, COLOR_TEXT)
                screen.blit(hint, (10, SCREEN_HEIGHT - 24))
        else:
            for entity in self.entities:
                entity.draw(screen, self.font)
            self.player.draw(screen, self.font)
        if self.message_timer > 0.0:
            text = self.font.render(self.blocked_message, True, COLOR_TEXT)
            screen.blit(text, (screen.get_width() // 2 - text.get_width() // 2, 20))
        if self._unsafe_warning:
            warning = self.font.render("Unsafe cold!", True, (255, 210, 70))
            screen.blit(warning, (10, 10))


def load_level(config: LevelConfig, difficulty, event_bus, font) -> Level:
    """Create a Level from config data."""

    return Level(config, difficulty, event_bus, font)

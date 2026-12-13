
"""
Program Name: Starbase Defender
Author: Makaden Eveland
Purpose: Run Starbase Defender with custom artwork, Silkscreen fonts,
         gameplay music, sound effects, animated explosions, staggered
         alien formations, shooting, collision detection, scoring,
         and restart functionality.
Starter Code Links:
    https://github.com/RedBeard41/alien_Invasion_starter
Date Updated: 2026-12-13
"""

import sys
import math
from pathlib import Path

import pygame
from pygame.sprite import Group

from settings import Settings
from ship import Ship
from bullet import Bullet
from alien import Alien


class AlienInvasion:
    """Manage the Starbase Defender game."""

    def __init__(self):
        """Initialize the game, assets, audio, and game objects."""
        pygame.init()

        self.audio_enabled = False
        self.laser_sound = None
        self.impact_sound = None
        self.button_sound = None

        try:
            pygame.mixer.init()
            self.audio_enabled = True
            print("Audio system initialized.")
        except pygame.error as error:
            print(f"Audio initialization failed: {error}")

        self.settings = Settings()

        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height)
        )

        pygame.display.set_caption("Starbase Defender - Track 2")

        self.clock = pygame.time.Clock()

        self.asset_path = Path(__file__).parent / "Assets"

        # Load background.
        background_path = (
            self.asset_path / "images" / "Starbasesnow.png"
        )

        self.background = pygame.image.load(
            str(background_path)
        ).convert()

        self.background = pygame.transform.scale(
            self.background,
            (
                self.settings.screen_width,
                self.settings.screen_height
            )
        )

        # Load fonts.
        font_path = self.asset_path / "Fonts" / "Silkscreen"

        self.font = pygame.font.Font(
            str(font_path / "Silkscreen-Regular.ttf"),
            20
        )

        self.big_font = pygame.font.Font(
            str(font_path / "Silkscreen-Bold.ttf"),
            40
        )

        # Load audio.
        self._load_audio()

        # Create game objects.
        self.ship = Ship(self)
        self.bullets = Group()
        self.aliens = Group()

        # Store active explosion animations.
        self.explosions = []

        self.ships_left = self.settings.ship_limit
        self.score = 0
        self.game_active = True

        self.play_button = pygame.Rect(0, 0, 240, 65)

        self.play_button.center = (
            self.settings.screen_width // 2,
            self.settings.screen_height // 2 + 100
        )

        self._create_fleet()

        # Start gameplay music.
        self._play_gameplay_music()

    def _load_audio(self):
        """Load music and sound effects."""
        if not self.audio_enabled:
            print("Audio is disabled.")
            return

        sound_path = self.asset_path / "sound"

        laser_path = sound_path / "laser.mp3"
        impact_path = sound_path / "impactSound.mp3"

        self.gameplay_music = sound_path / "gameplay.mp3"
        self.gameover_music = sound_path / "gameover.mp3"

        try:
            self.laser_sound = pygame.mixer.Sound(str(laser_path))
            self.laser_sound.set_volume(0.8)
            print("Laser sound loaded.")
        except (pygame.error, FileNotFoundError) as error:
            print(f"Laser sound failed: {error}")

        try:
            self.impact_sound = pygame.mixer.Sound(str(impact_path))
            self.impact_sound.set_volume(0.8)
            print("Impact sound loaded.")
        except (pygame.error, FileNotFoundError) as error:
            print(f"Impact sound failed: {error}")

        # Use the laser sound for the Play Again button.
        self.button_sound = self.laser_sound

        # Verify music files.
        for music_file in (
            self.gameplay_music,
            self.gameover_music
        ):
            if music_file.is_file():
                print(f"Found music: {music_file.name}")
            else:
                print(f"Music file missing: {music_file}")

    def _play_gameplay_music(self):
        """Play looping gameplay background music."""
        if not self.audio_enabled:
            return

        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.load(str(self.gameplay_music))
            pygame.mixer.music.set_volume(0.8)
            pygame.mixer.music.play(-1)

            print(
                "Gameplay music started:",
                pygame.mixer.music.get_busy()
            )

        except (pygame.error, FileNotFoundError) as error:
            print(f"Gameplay music failed: {error}")

    def _play_gameover_music(self):
        """Play looping game-over music."""
        if not self.audio_enabled:
            return

        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.load(str(self.gameover_music))
            pygame.mixer.music.set_volume(0.8)
            pygame.mixer.music.play(-1)

            print(
                "Game-over music started:",
                pygame.mixer.music.get_busy()
            )

        except (pygame.error, FileNotFoundError) as error:
            print(f"Game-over music failed: {error}")

    def run_game(self):
        """Run the main game loop."""
        while True:
            self._check_events()

            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()

            self._update_explosions()
            self._update_screen()

            self.clock.tick(self.settings.frame_rate)

    def _check_events(self):
        """Handle keyboard, mouse, and window events."""
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                self._quit_game()

            elif event.type == pygame.KEYDOWN:

                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    self._quit_game()

                elif self.game_active and event.key in (
                    pygame.K_RIGHT, pygame.K_d
                ):
                    self.ship.moving_right = True

                elif self.game_active and event.key in (
                    pygame.K_LEFT, pygame.K_a
                ):
                    self.ship.moving_left = True

                elif self.game_active and event.key == pygame.K_SPACE:
                    self._fire_bullet()

                elif not self.game_active and event.key == pygame.K_r:
                    self._restart_game()

            elif event.type == pygame.KEYUP:

                if event.key in (pygame.K_RIGHT, pygame.K_d):
                    self.ship.moving_right = False

                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    self.ship.moving_left = False

            elif event.type == pygame.MOUSEBUTTONDOWN:

                if (
                    not self.game_active
                    and event.button == 1
                    and self.play_button.collidepoint(event.pos)
                ):
                    if self.button_sound:
                        self.button_sound.play()

                    self._restart_game()

    def _fire_bullet(self):
        """Fire a bullet and play the laser sound."""
        if len(self.bullets) < self.settings.bullets_allowed:
            self.bullets.add(Bullet(self))

            if self.laser_sound:
                self.laser_sound.play()

    def _create_fleet(self):
        """Create aliens in a staggered formation."""
        self.aliens.empty()

        sample = Alien(self)

        alien_width, alien_height = sample.rect.size

        horizontal_spacing = alien_width * 2
        vertical_spacing = alien_height * 2

        rows = 5
        columns = 8

        for row in range(rows):
            for column in range(columns):

                alien = Alien(self)

                # Offset every other row.
                row_offset = (
                    horizontal_spacing // 2
                    if row % 2 == 1
                    else 0
                )

                alien.x = (
                    alien_width
                    + column * horizontal_spacing
                    + row_offset
                )

                alien.rect.x = round(alien.x)

                alien.rect.y = (
                    alien_height
                    + row * vertical_spacing
                )

                # Only add aliens that fit on screen.
                if (
                    alien.rect.right < self.settings.screen_width
                    and alien.rect.bottom < self.settings.screen_height
                ):
                    self.aliens.add(alien)

    def _create_explosion(self, position):
        """Create an explosion animation at an alien's position."""
        self.explosions.append({
            "center": position,
            "age": 0
        })

    def _update_explosions(self):
        """Advance explosion animations and remove finished ones."""
        for explosion in self.explosions[:]:
            explosion["age"] += 1

            if explosion["age"] >= 18:
                self.explosions.remove(explosion)

    def _draw_explosions(self):
        """Draw animated pixel-style explosions."""
        for explosion in self.explosions:
            center_x, center_y = explosion["center"]
            age = explosion["age"]

            radius = 5 + age * 2

            # Change colors as the explosion progresses.
            if age < 6:
                color = (255, 255, 180)
            elif age < 12:
                color = (255, 150, 40)
            else:
                color = (220, 65, 35)

            # Draw the expanding outer ring.
            pygame.draw.circle(
                self.screen,
                color,
                (center_x, center_y),
                radius,
                width=3
            )

            # Draw the central burst.
            pygame.draw.circle(
                self.screen,
                (255, 230, 100),
                (center_x, center_y),
                max(2, 8 - age // 2)
            )

            # Draw eight outward-moving sparks.
            for angle in range(0, 360, 45):
                radians = math.radians(angle)

                inner_radius = radius // 2
                outer_radius = radius + 8

                start = (
                    center_x + int(math.cos(radians) * inner_radius),
                    center_y + int(math.sin(radians) * inner_radius)
                )

                end = (
                    center_x + int(math.cos(radians) * outer_radius),
                    center_y + int(math.sin(radians) * outer_radius)
                )

                pygame.draw.line(
                    self.screen,
                    color,
                    start,
                    end,
                    3
                )

    def _update_bullets(self):
        """Update bullets and detect alien collisions."""
        self.bullets.update()

        for bullet in list(self.bullets):
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        collisions = pygame.sprite.groupcollide(
            self.bullets,
            self.aliens,
            True,
            True
        )

        if collisions:
            hit_count = 0

            for hit_aliens in collisions.values():
                for alien in hit_aliens:
                    hit_count += 1

                    # Create an explosion where the alien was hit.
                    self._create_explosion(alien.rect.center)

            self.score += 10 * hit_count

            if self.impact_sound:
                self.impact_sound.play()

        if not self.aliens:
            self.bullets.empty()
            self.settings.alien_speed *= 1.15
            self._create_fleet()

    def _update_aliens(self):
        """Move aliens and check for collisions with the player."""
        if any(alien.check_edges() for alien in self.aliens):
            self._change_fleet_direction()

        self.aliens.update()

        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()

        for alien in self.aliens:
            if alien.rect.bottom >= self.settings.screen_height:
                self._ship_hit()
                break

    def _change_fleet_direction(self):
        """Move the fleet downward and reverse its direction."""
        for alien in self.aliens:
            alien.rect.y += self.settings.fleet_drop_speed

        self.settings.fleet_direction *= -1

    def _ship_hit(self):
        """Remove a life or end the game."""
        if self.ships_left > 1:
            self.ships_left -= 1
            self.bullets.empty()
            self._create_fleet()
            self.ship.center_ship()

            pygame.time.delay(350)

        else:
            self.ships_left = 0
            self.game_active = False
            self._play_gameover_music()

    def _restart_game(self):
        """Restart the game and restore gameplay music."""
        self.score = 0
        self.ships_left = self.settings.ship_limit

        self.settings.alien_speed = 1.0
        self.settings.fleet_direction = 1

        self.bullets.empty()
        self.explosions.clear()

        self.ship.center_ship()

        self._create_fleet()

        self.game_active = True

        self._play_gameplay_music()

    def _update_screen(self):
        """Draw the background, game objects, effects, and HUD."""
        self.screen.blit(self.background, (0, 0))

        self.ship.blitme()

        for bullet in self.bullets:
            bullet.draw_bullet()

        self.aliens.draw(self.screen)

        # Draw explosion animations above the game objects.
        self._draw_explosions()

        # Draw HUD.
        score_image = self.font.render(
            f"Score: {self.score}",
            True,
            (255, 255, 255)
        )

        lives_image = self.font.render(
            f"Ships: {self.ships_left}",
            True,
            (255, 255, 255)
        )

        self.screen.blit(score_image, (15, 12))
        self.screen.blit(lives_image, (15, 44))

        # Draw game-over screen.
        if not self.game_active:
            title = self.big_font.render(
                "GAME OVER",
                True,
                (255, 100, 100)
            )

            prompt = self.font.render(
                "Press R to restart or Q to quit",
                True,
                (255, 255, 255)
            )

            self.screen.blit(
                title,
                title.get_rect(
                    center=self.screen.get_rect().center
                ).move(0, -70)
            )

            self.screen.blit(
                prompt,
                prompt.get_rect(
                    center=self.screen.get_rect().center
                ).move(0, -15)
            )

            # Draw clickable Play Again button.
            pygame.draw.rect(
                self.screen,
                (40, 130, 70),
                self.play_button,
                border_radius=8
            )

            pygame.draw.rect(
                self.screen,
                (255, 255, 255),
                self.play_button,
                width=3,
                border_radius=8
            )

            button_text = self.font.render(
                "PLAY AGAIN",
                True,
                (255, 255, 255)
            )

            self.screen.blit(
                button_text,
                button_text.get_rect(
                    center=self.play_button.center
                )
            )

        pygame.display.flip()

    @staticmethod
    def _quit_game():
        """Close Pygame and exit the program."""
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = AlienInvasion()
    game.run_game()


"""Main entry point for the Pac-Man application."""

import logging
import sys
import traceback

try:
    import pygame

    from src.core.game import Game, GameState
    from src.views.game_view import GameView
    from src.shared.errors import BackendError
    from src.services.paths import default_config_path, is_packaged
    from src.views.input_handler import InputHandler
    from src.views.menu import MainMenu, MenuAction
    from src.views.screens import (
        PauseScreen,
        PauseAction,
        EndScreen,
        HighScoreScreen,
        HelpScreen,
    )

except ImportError as error:
    print(f"Import Error: {error}", file=sys.stderr)
    sys.exit(1)


class PacManApp:
    """Manage the Pac-Man application lifecycle."""

    FPS = 60

    CHEAT_KEYS: dict[int, str] = {
        pygame.K_i: "invincible",
        pygame.K_f: "freeze_ghosts",
        pygame.K_e: "extra_life",
        pygame.K_p: "fast_player",
        pygame.K_l: "skip_level",
    }

    def __init__(self, config_path: str) -> None:
        """Initialize the game and its UI components."""

        self.game = Game(config_path)
        self.view = GameView()

        self.menu = MainMenu()
        self.pause_screen = PauseScreen()
        self.end_screen = EndScreen()
        self.highscore_screen = HighScoreScreen()
        self.help_screen = HelpScreen()
        self.input_handler = InputHandler()

        self.running = True
        self.show_highscores = False
        self.show_instructions = False
        self.end_screen_initialized = False

    def run(self) -> None:
        """Execute the application main loop."""

        while self.running:
            dt = self.view.clock.tick(self.FPS) / 1000.0

            self.handle_events()

            if not self.running:
                break

            self.update(dt)
            self.render(dt)

            pygame.display.flip()

    def handle_events(self) -> None:
        """Process Pygame events."""

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN:
                self.handle_keydown(event)

    def handle_keydown(self, event: pygame.event.Event) -> None:
        """Route keyboard input to the active screen."""

        if self.show_instructions:
            if event.key == pygame.K_ESCAPE:
                self.show_instructions = False
            return

        if self.show_highscores:
            if event.key == pygame.K_ESCAPE:
                self.show_highscores = False
            return

        state = self.game.state

        if state == GameState.MENU:
            self.handle_menu_input(event)

        elif state == GameState.PLAYING:
            self.handle_game_input(event)

        elif state == GameState.PAUSED:
            self.handle_pause_input(event)

        elif state in (GameState.GAMEOVER, GameState.VICTORY):
            self.handle_end_input(event)

    def handle_menu_input(self, event: pygame.event.Event) -> None:
        """Handle main menu selections."""

        key = pygame.key.name(event.key)
        action = self.menu.handle_input(key)

        if action == MenuAction.START:
            self.game.start_game()

        elif action == MenuAction.HIGHSCORES:
            self.highscore_screen.set_up(
                self.game.get_highscores()
            )
            self.show_highscores = True

        elif action == MenuAction.INSTRUCTIONS:
            self.show_instructions = True

        elif action == MenuAction.EXIT:
            self.running = False

    def handle_game_input(self, event: pygame.event.Event) -> None:
        """Handle gameplay movement and cheats."""

        if event.key == pygame.K_ESCAPE:
            self.game.pause_game()
            return

        cheat_name = self.CHEAT_KEYS.get(event.key)

        if cheat_name is not None:
            self.game.use_cheat(cheat_name)
            return

        direction = self.input_handler.get_direction(
            pygame.key.name(event.key)
        )

        if direction is not None:
            self.game.move_player(direction)

    def handle_pause_input(self, event: pygame.event.Event) -> None:
        """Handle pause screen selections."""

        if event.key == pygame.K_ESCAPE:
            self.game.resume_game()
            return

        action = self.pause_screen.handle_input(
            pygame.key.name(event.key)
        )

        if action == PauseAction.RESUME:
            self.game.resume_game()

        elif action == PauseAction.MAIN_MENU:
            self.game.restart_game()

    def handle_end_input(self, event: pygame.event.Event) -> None:
        """Handle the end screen and highscore submission."""

        if event.key == pygame.K_ESCAPE:
            self.game.restart_game()
            return

        name = self.end_screen.handle_input(
            pygame.key.name(event.key),
            event.unicode,
        )

        if name:
            try:
                self.game.save_final_score(name)
            except BackendError as error:
                print(f"Backend Error: {error}", file=sys.stderr)
            self.game.restart_game()

    def update(self, dt: float) -> None:
        """Update the game engine and screen state."""

        if self.game.state == GameState.PLAYING:
            self.game.update(dt)

        if self.game.state not in (
            GameState.GAMEOVER,
            GameState.VICTORY,
        ):
            self.end_screen_initialized = False

    def render(self, dt: float) -> None:
        """Draw the currently active screen."""

        if self.show_instructions:
            self.help_screen.draw(self.view.screen)
            return

        if self.show_highscores:
            self.highscore_screen.draw(self.view.screen)
            return

        state = self.game.state

        if state == GameState.MENU:
            self.menu.draw(self.view.screen)

        elif state == GameState.PLAYING:
            self.view.draw_game(
                self.game.get_game_data(),
                dt,
            )

        elif state == GameState.PAUSED:
            self.view.draw_game(
                self.game.get_game_data(),
                0.0,
            )
            self.pause_screen.draw(self.view.screen)

        elif state in (GameState.GAMEOVER, GameState.VICTORY):
            self.render_end_screen()

    def render_end_screen(self) -> None:
        """Initialize and draw the final score screen."""

        if not self.end_screen_initialized:
            self.end_screen.set_up(
                score=self.game.score_manager.total_score,
                won=(self.game.state == GameState.VICTORY),
            )
            self.end_screen_initialized = True

        self.end_screen.draw(self.view.screen)

    def close(self) -> None:
        """Release Pygame resources."""

        self.view.close()


def main() -> int:
    """Validate arguments and launch the application."""

    args = sys.argv[1:]

    # itch.io launches the packaged game without arguments.
    if not args and is_packaged():
        args = [default_config_path()]

    if len(args) != 1:
        print(
            f"Usage: python3 {sys.argv[0]} <config.json>",
            file=sys.stderr,
        )
        return 1

    logging.basicConfig(format="%(message)s")

    app: PacManApp | None = None

    try:
        app = PacManApp(args[0])
        app.run()
        return 0

    except KeyboardInterrupt:
        print("\nGame interrupted by user.")
        return 130

    except BackendError as error:
        print(f"Backend Error: {error}", file=sys.stderr)
        return 1

    except ImportError as error:
        print(f"Import Error: {error}", file=sys.stderr)
        return 1

    except pygame.error as error:
        print(f"Pygame Error: {error}", file=sys.stderr)
        return 1

    except (OSError, ValueError) as error:
        print(f"Application Error: {error}", file=sys.stderr)
        return 1

    except Exception:
        print("Unexpected application error:", file=sys.stderr)
        traceback.print_exc()
        return 1

    finally:
        if app is not None:
            app.close()
        else:
            pygame.quit()


if __name__ == "__main__":
    sys.exit(main())

"""Homemade engine playing a known game."""
from homemade import ExampleEngine
import chess.engine
from lib.config import Configuration
from lib import model
from lib.makruk import Board
from lib.lichess_types import OPTIONS_GO_TYPE, COMMANDS_TYPE, MOVE
from test_bot.test_games import short_game

# ruff: noqa: ARG002

class ShortGame(ExampleEngine):
    """A homemade engine that plays the moves of `short_game`."""

    def __init__(self, commands: COMMANDS_TYPE, options: OPTIONS_GO_TYPE, stderr: int | None,
                 draw_or_resign: Configuration, game: model.Game | None, debug: bool, **popen_args: str) -> None:
        """Set up engine."""
        super().__init__(commands, options, stderr, draw_or_resign, game, debug, **popen_args)

    def search(self, board: Board, time_limit: chess.engine.Limit, ponder: bool, draw_offered: bool,
               root_moves: MOVE) -> chess.engine.PlayResult:
        """Get the next move."""
        move_number = len(board.move_stack)
        move = board.parse_uci(short_game[move_number])
        return chess.engine.PlayResult(move, None)

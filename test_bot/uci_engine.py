"""An engine mimics a UCI engine."""

import typing

if typing.TYPE_CHECKING:
    from test_bot.test_games import short_game
else:
    from test_games import short_game

assert input() == "uci"


def send_command(command: str) -> None:
    """Send UCI commands to lichess-bot without output buffering."""
    print(command, flush=True)  # noqa: T201 (print() found)


send_command("id name UCI_Test_Bot")
send_command("id author lichess-bot-devs")
send_command("option name UCI_Variant type combo default chess var chess var makruk")
send_command("uciok")

move_count = 0
while True:
    command, *remaining = input().split()
    if command == "quit":
        break
    elif command == "isready":
        send_command("readyok")
    elif command == "position":
        move_count = len(remaining) - remaining.index("moves") - 1 if "moves" in remaining else 0
    elif command == "go":
        move = short_game[move_count]
        send_command(f"bestmove {move}")

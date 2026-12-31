"""An engine that takes too much time to make a move during tests."""

import time
import typing

if typing.TYPE_CHECKING:
    from test_bot.test_games import short_game
else:
    from test_games import short_game

assert input() == "uci"


def send_command(command: str) -> None:
    """Send UCI commands to lichess-bot without output buffering."""
    print(command, flush=True)  # noqa: T201 (print() found)


send_command("id name Procrastinator")
send_command("id author lichess-bot-devs")
send_command("option name UCI_Variant type combo default chess var chess var makruk")
send_command("uciok")

delay_performed = False
just_started = True
move_count = 0
while True:
    command, *remaining = input().split()
    if command == "quit":
        break
    elif command == "isready":
        send_command("readyok")
    elif command == "position":
        move_count = len(remaining) - remaining.index("moves") - 1 if "moves" in remaining else 0
        if just_started and move_count > 1:
            delay_performed = True
    elif command == "go":
        if move_count == 3 and not delay_performed:
            send_command("info string delaying move")
            delay_performed = True
            time.sleep(11)
        move = short_game[move_count]
        send_command(f"bestmove {move}")
        just_started = False

"""The rules of makruk and its relatives, and how to talk about them with Fairy-Stockfish."""
from __future__ import annotations
import re
from collections.abc import Iterable
from dataclasses import dataclass
from functools import cached_property
from typing import Any, ClassVar, Self
import chess
import chess.engine
import pyffish


@dataclass(frozen=True)
class Variant:
    """
    A variant of limakruk.org.

    The site calls the met `q` and the khon `b` in every variant. Fairy-Stockfish has its own letters.
    """

    key: str
    """The name that the site uses in its API."""
    engine_name: str
    """The name that Fairy-Stockfish uses."""
    queen: str = "m"
    bishop: str = "s"

    @property
    def start_fen(self) -> str:
        """The usual starting position, in the letters of the engine."""
        return str(pyffish.start_fen(self.engine_name))

    def to_engine_fen(self, fen: str) -> str:
        """Change the piece letters of the site to those of the engine."""
        return self._rename_pieces(fen, {"q": self.queen, "b": self.bishop})

    def from_engine_fen(self, fen: str) -> str:
        """Change the piece letters of the engine to those of the site."""
        return self._rename_pieces(fen, {self.queen: "q", self.bishop: "b"})

    def _rename_pieces(self, fen: str, names: dict[str, str]) -> str:
        placement, *rest = fen.split()
        names |= {old.upper(): new.upper() for old, new in names.items()}
        renamed = "".join(names.get(letter, letter) for letter in placement if letter != "~")
        return " ".join([renamed, *rest])

    def to_engine_uci(self, move: chess.Move) -> str:
        """Write a move for the engine."""
        uci = move.uci()
        return uci[:4] + self.queen if move.promotion == chess.QUEEN else uci

    def from_engine_line(self, line: str) -> str:
        """Change the promotions in a line sent by the engine to what python-chess understands."""
        return re.sub(rf"\b([a-h][1-8][a-h][1-8]){self.queen}\b", r"\1q", line)


VARIANTS = {variant.key: variant for variant in (
    Variant("makruk", "makruk"),
    Variant("makruk960", "makruk"),
    Variant("makpong", "makpong"),
    Variant("oukChaktrang", "cambodian"),
    Variant("asean", "asean", queen="q", bishop="b"),
    Variant("aiWok", "ai-wok", queen="a"))}


def perf_key(variant: str, speed: str) -> str:
    """Get the name of a rating. Makruk has one for each speed, and its relatives have one each."""
    return speed if variant == "makruk" else variant


class Board:
    """
    A position and the moves that led to it.

    It has the methods of `chess.Board` that this program needs, with the rules of Fairy-Stockfish.
    The site applies the counting rules and decides when a game ends.
    """

    def __init__(self, variant: str = "makruk", fen: str | None = None) -> None:
        """
        Set up a position.

        :param variant: The key of the variant, one of `VARIANTS`.
        :param fen: The position in the letters of the site. The usual starting position if missing or "startpos".
        """
        self.variant = VARIANTS[variant]
        is_start = fen is None or fen == "startpos"
        self.root_fen = self.variant.start_fen if is_start else self.variant.to_engine_fen(str(fen))
        """The first position, in the letters of the engine."""
        self.move_stack: list[chess.Move] = []
        self._fens = [self.root_fen]

    __hash__: ClassVar[None]  # type: ignore[assignment]

    def __eq__(self, other: object) -> bool:
        """Whether it is the same position of the same variant."""
        return isinstance(other, Board) and (self.variant, self.engine_fen()) == (other.variant, other.engine_fen())

    def engine_fen(self) -> str:
        """Get the position in the letters of the engine."""
        return self._fens[-1]

    def fen(self) -> str:
        """Get the position in the letters of the site."""
        return self.variant.from_engine_fen(self.engine_fen())

    @property
    def turn(self) -> chess.Color:
        """Whose turn it is."""
        return self.engine_fen().split()[1] == "w"

    @property
    def legal_moves(self) -> list[chess.Move]:
        """All legal moves."""
        moves = pyffish.legal_moves(self.variant.engine_name, self.engine_fen(), [])
        return [chess.Move.from_uci(self.variant.from_engine_line(move)) for move in moves]

    def piece_count(self) -> int:
        """Get how many pieces are on the board, kings included."""
        return sum(letter.isalpha() for letter in self.engine_fen().split()[0])

    def parse_uci(self, uci: str) -> chess.Move:
        """
        Read a move.

        Raises a ValueError if it is illegal.
        """
        move = chess.Move.from_uci(uci)
        if move not in self.legal_moves:
            raise chess.IllegalMoveError(f"illegal move: {uci} in {self.variant.key} {self.fen()}")
        return move

    def push(self, move: chess.Move) -> None:
        """Play a legal move."""
        self._fens.append(pyffish.get_fen(self.variant.engine_name, self.engine_fen(), [self.variant.to_engine_uci(move)]))
        self.move_stack.append(move)

    def push_uci(self, uci: str) -> chess.Move:
        """Read and play a move."""
        move = self.parse_uci(uci)
        self.push(move)
        return move

    def pop(self) -> chess.Move:
        """Take the last move back."""
        self._fens.pop()
        return self.move_stack.pop()

    def copy(self, *, stack: bool = True) -> Self:
        """
        Copy the board.

        :param stack: Whether to copy the moves too. Otherwise, the copy starts from the current position.
        """
        board = type(self)(self.variant.key)
        board.root_fen = self.root_fen if stack else self.engine_fen()
        board.move_stack = self.move_stack.copy() if stack else []
        board._fens = self._fens.copy() if stack else [self.engine_fen()]  # noqa: SLF001
        return board

    def san(self, move: chess.Move) -> str:
        """Write a move in short notation, with the letters of the engine."""
        return str(pyffish.get_san(self.variant.engine_name, self.engine_fen(), self.variant.to_engine_uci(move)))

    def variation_san(self, moves: Iterable[chess.Move]) -> str:
        """Write moves in short notation, with move numbers."""
        board = self.copy(stack=False)
        text = []
        for index, move in enumerate(moves):
            number = board.engine_fen().split()[-1]
            if board.turn == chess.WHITE:
                text.append(f"{number}. {board.san(move)}")
            else:
                text.append(board.san(move) if index else f"{number}... {board.san(move)}")
            board.push(move)
        return " ".join(text)


class UciProtocol(chess.engine.UciProtocol):
    """The UCI protocol of python-chess, for a `Board` and Fairy-Stockfish."""

    board: Any
    variant: Variant | None = None

    @cached_property
    def supported_variants(self) -> list[str]:
        """The variants that the engine knows, by the names that it uses."""
        option = self.options.get("UCI_Variant")
        return list(option.var or []) if option else []

    def _position(self, board: Any) -> None:
        self.variant = board.variant
        if board.variant.engine_name not in self.supported_variants:
            raise chess.engine.EngineError(f"The engine does not support {board.variant.engine_name}. Use Fairy-Stockfish.")
        self._setoption("UCI_Variant", board.variant.engine_name)
        moves = "".join(f" {board.variant.to_engine_uci(move)}" for move in board.move_stack)
        self.send_line(f"position fen {board.root_fen}" + (f" moves{moves}" if moves else ""))
        self.board = board.copy(stack=False)

    def _go(self, limit: chess.engine.Limit, *, root_moves: Iterable[chess.Move] | None = None, ponder: bool = False,
            infinite: bool = False) -> None:
        # Fairy-Stockfish 14 lets the met of ouk chaktrang capture with its first leap, which is illegal.
        if root_moves is None and self.board.variant.key == "oukChaktrang":
            root_moves = self.board.legal_moves
        super()._go(limit, root_moves=root_moves, ponder=ponder, infinite=infinite)

    def send_line(self, line: str) -> None:
        """Send a command to the engine."""
        if self.variant and line.startswith("go ") and " searchmoves " in line:
            before, moves = line.split(" searchmoves ")
            line = f"{before} searchmoves " + re.sub(r"\b(\w{4})q\b", rf"\1{self.variant.queen}", moves)
        super().send_line(line)

    def _line_received(self, line: str) -> None:
        if self.variant:
            line = self.variant.from_engine_line(line)
            if self.variant.key == "oukChaktrang":
                line = self._without_illegal_moves(line)
        super()._line_received(line)

    def _without_illegal_moves(self, line: str) -> str:
        """Cut the expected moves of the engine before the first one that is illegal, see `_go`."""
        before, separator, moves = line.partition(" pv " if line.startswith("info ") else "bestmove ")
        board = self.board.copy(stack=False)
        legal = []
        for word in moves.split():
            try:
                if word != "ponder":
                    board.push_uci(word)
            except ValueError:
                break
            legal.append(word)
        return before + separator + " ".join(legal).removesuffix(" ponder") if legal else before or line

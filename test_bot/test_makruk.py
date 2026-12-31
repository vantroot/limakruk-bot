"""Tests for the rules of makruk and its relatives."""
import chess
import pytest
from lib.makruk import Board, UciProtocol, VARIANTS, perf_key


@pytest.mark.parametrize(("variant", "fen"), [
    ("makruk", "rnbqkbnr/8/pppppppp/8/8/PPPPPPPP/8/RNBKQBNR w - - 0 1"),
    ("makpong", "rnbqkbnr/8/pppppppp/8/8/PPPPPPPP/8/RNBKQBNR w - - 0 1"),
    ("oukChaktrang", "rnbqkbnr/8/pppppppp/8/8/PPPPPPPP/8/RNBKQBNR w DEde - 0 1"),
    ("asean", "rnbqkbnr/8/pppppppp/8/8/PPPPPPPP/8/RNBQKBNR w - - 0 1"),
    ("aiWok", "rnbqkbnr/8/pppppppp/8/8/PPPPPPPP/8/RNBKQBNR w - - 0 1")])
def test_start(variant: str, fen: str) -> None:
    """The starting positions are those of the site."""
    assert Board(variant).fen() == fen
    assert Board(variant, "startpos") == Board(variant, fen)


@pytest.mark.parametrize(("variant", "fen", "promotions"), [
    ("makruk", "4k3/8/8/P7/8/8/8/4K3 w - - 0 1", {"a5a6q"}),
    ("aiWok", "4k3/8/8/P7/8/8/8/4K3 w - - 0 1", {"a5a6q"}),
    ("asean", "4k3/P7/8/8/8/8/8/4K3 w - - 0 1", {"a7a8q", "a7a8r", "a7a8b", "a7a8n"})])
def test_promotion(variant: str, fen: str, promotions: set[str]) -> None:
    """Promotions are written like on the site."""
    board = Board(variant, fen)
    assert {move.uci() for move in board.legal_moves if move.promotion} == promotions
    for uci in promotions:
        copy = board.copy()
        copy.push_uci(uci)
        assert copy.turn == chess.BLACK
        assert uci[4].upper() in copy.fen().split()[0]
        assert copy.pop().uci() == uci
        assert copy == board


def test_illegal_move() -> None:
    """The pawns of makruk move one square, and the met of ouk chaktrang does not capture with its first leap."""
    with pytest.raises(chess.IllegalMoveError):
        Board().push_uci("e3e5")
    leap = Board("oukChaktrang", "rnbqkbnr/8/pppppppp/8/8/PPPP1PPP/8/RNBKQBNR w DEde - 0 1")
    assert chess.Move.from_uci("e1e3") in leap.legal_moves
    capture = Board("oukChaktrang", "rnbqkbnr/8/pppp1ppp/8/8/PPPPpPPP/8/RNBKQBNR w DEde - 0 1")
    assert chess.Move.from_uci("e1e3") not in capture.legal_moves


def test_engine_lines() -> None:
    """The lines of the engine are translated, and its illegal expectations are dropped."""
    assert VARIANTS["makruk"].from_engine_line("bestmove a5a6m ponder e8e7") == "bestmove a5a6q ponder e8e7"
    assert VARIANTS["asean"].from_engine_line("bestmove a7a8r") == "bestmove a7a8r"
    protocol = object.__new__(UciProtocol)  # without an engine
    protocol.board = Board("oukChaktrang")
    clean = protocol._without_illegal_moves
    assert clean("info depth 2 score cp 1 pv e3e4 e6e4 d3d4") == "info depth 2 score cp 1 pv e3e4"
    assert clean("info depth 2 score cp 1 pv e3e5") == "info depth 2 score cp 1"
    assert clean("bestmove e3e4 ponder e6e4") == "bestmove e3e4"
    assert clean("bestmove e3e4 ponder e6e5") == "bestmove e3e4 ponder e6e5"
    assert clean("bestmove (none)") == "bestmove (none)"
    assert clean("info string hello") == "info string hello"


def test_perf_key() -> None:
    """Makruk is rated by speed, and its relatives by variant."""
    assert perf_key("makruk", "blitz") == "blitz"
    assert perf_key("aiWok", "blitz") == "aiWok"

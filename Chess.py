class Chess:

    start_position_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

    class Board:

        def __init__(self, fen = None) -> None:
            """Create the board placement from a FEN string."""

            self.board_state = self.fen_to_board(fen, empty=".")


        @staticmethod
        def board_to_fen(
            board: list[list[str]],
            active_color: str,
            castling_rights: str,
            en_passant_target: str,
            halfmove_clock: str,
            fullmove_number: str,
        ) -> str:
            """Serialize the board and metadata as a complete FEN string."""
            if len(board) != 8 or any(len(row) != 8 for row in board):
                raise ValueError("Invalid board: expected 8 ranks of 8 squares")

            fen_ranks = []
            for row in board:
                rank_chars = []
                empty_count = 0

                for cell in row:
                    if cell == ".":
                        empty_count += 1
                    elif cell in "pnbrqkPNBRQK":
                        if empty_count > 0:
                            rank_chars.append(str(empty_count))
                            empty_count = 0
                        rank_chars.append(cell)
                    else:
                        raise ValueError(f"Invalid board piece: {cell!r}")

                if empty_count > 0:
                    rank_chars.append(str(empty_count))

                fen_ranks.append("".join(rank_chars))

            return " ".join((
                "/".join(fen_ranks),
                active_color,
                castling_rights,
                en_passant_target,
                halfmove_clock,
                fullmove_number,
            ))

        @classmethod
        def fen_to_board(cls, fen: str, empty: str = ".") -> list[list[str]]:
            """Parse FEN piece placement into an 8×8 board."""

            placement = fen.strip().split()[0]
            ranks = placement.split("/")
            if len(ranks) != 8:
                raise ValueError("Invalid FEN: expected 8 ranks")

            board: list[list[str]] = []
            for rank in ranks:
                row: list[str] = []
                for ch in rank:
                    if ch in "12345678":
                        row.extend([empty] * int(ch))
                    elif ch in "PNBRQKpnbrqk":
                        row.append(ch)
                    else:
                        raise ValueError(f"Invalid FEN character: {ch!r}")
                if len(row) != 8:
                    raise ValueError("Invalid FEN: rank does not sum to 8 squares")
                board.append(row)
            return board



    def __init__(self, fen = None) -> None:
            """Initialize the board and game metadata from a FEN string."""
            fen = fen if fen is not None else self.start_position_fen
            fen_fields = fen.strip().split()
            self.board = Chess.Board(fen)
            self.active_color = fen_fields[1] if len(fen_fields) > 1 else "w"
            self.castling_rights = fen_fields[2] if len(fen_fields) > 2 else "-"
            self.en_passant_target = fen_fields[3] if len(fen_fields) > 3 else "-"
            self.halfmove_clock = fen_fields[4] if len(fen_fields) > 4 else "0"
            self.fullmove_number = fen_fields[5] if len(fen_fields) > 5 else "1"



if __name__ == "__main__":

    inp = input("Enter a valid FEN expression: ")

    if inp != "":
        chess = Chess(inp)

    else:

        chess = Chess()

    print(chess.board.board_state)
    print(f"Lelele {[len(x) for x in chess.board.board_state]} {len(chess.board.board_state)}")
    print(Chess.Board.board_to_fen(
        chess.board.board_state,
        chess.active_color,
        chess.castling_rights,
        chess.en_passant_target,
        chess.halfmove_clock,
        chess.fullmove_number,
    ))

import numpy as np



class Chess:



    start_position_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

    class Board:

        pice_to_ml = {

            # values are now lists of real numbers (ints), not strings
            ".": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], #empty
            "p": [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], #pawn black
            "r": [0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], #rook black
            "n": [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0], #knight black
            "b": [0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0], #bishop black
            "q": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0], #queen black
            "k": [0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0], #king black
            "P": [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0], #pawn white
            "R": [0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0], #rook white
            "N": [0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0], #knight white
            "B": [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0], #bishop white
            "Q": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0], #queen white
            "K": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1], #king white


        }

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

        @classmethod
        def row_in_fen_to_ml_notation(cls, fen_row: str) -> list[int]:
            """Turn one FEN rank (e.g. "4p3") into a flat list of 8*12 = 96 numbers."""

            out = []  # plain Python list: it has .append/.extend, np.array doesn't

            for squer in fen_row:

                if squer in cls.pice_to_ml:

                    # extend (not append) keeps the list flat: adds 12 numbers, not 1 nested list
                    out.extend(cls.pice_to_ml[squer])

                else:

                    # a digit = that many empty squares; list * n repeats the list n times
                    out.extend(cls.pice_to_ml["."] * int(squer))

            return out


        @classmethod
        def fen_to_ml_notation(cls, fen: str) -> np.ndarray:
            """Turn a full FEN into a flat array of 768 + 1 + 4 + 8 = 781 numbers."""

            out = []

            fen_board, fen_additional = fen.strip().split(" ", 1)

            # split the board part into its 8 ranks first, then encode each rank
            for row in fen_board.split("/"):

                out.extend(cls.row_in_fen_to_ml_notation(row))

            # split the *additional* part (side, castling, en passant, clocks)
            fen_additional = fen_additional.split(" ")
            side, castling, en_passant = fen_additional[0], fen_additional[1], fen_additional[2]

            # side to move: always exactly 1 number, so every position has the same length
            out.append(1 if side == "w" else 0)

            # castling: 4 independent yes/no numbers (not one-hot: several can be 1 at once)
            for right in "KQkq":
                out.append(1 if right in castling else 0)

            # en passant: one-hot over the 8 files a-h (all zeros if there is none)
            ep_files = [0] * 8
            if en_passant != "-":
                ep_files["abcdefgh".index(en_passant[0])] = 1
            out.extend(ep_files)

            # convert to a numpy array of float32 only once, at the end (what PyTorch expects)
            return np.array(out, dtype=np.float32)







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

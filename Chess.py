class Chess:

    start_position_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

    class Board:

        def __init__(self, fen = None) -> None:

            self.board_state = self.fen_to_board(fen, empty=".")


        @classmethod
        def board_to_fen(cls, board: list[list[str]], empty: str = ".") -> str:

            fen_ranks = []
            for row in board:
                rank_chars = []
                empty_count = 0

                for cell in row:
                    if cell == empty:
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

            return "/".join(fen_ranks)

        @classmethod
        def fen_to_board(cls, fen: str, empty: str = ".") -> list[list[str]]:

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
            fen = fen if fen is not None else self.start_position_fen
            fen_fields = fen.strip().split()
            self.board = Chess.Board(fen)
            self.active_color = fen_fields[1] if len(fen_fields) > 1 else "w"
            self.castling_rights = fen_fields[2] if len(fen_fields) > 2 else "-"
            self.en_passant_target = fen_fields[3] if len(fen_fields) > 3 else "-"
            self.halfmove_clock = fen_fields[4] if len(fen_fields) > 4 else "0"
            self.fullmove_number = fen_fields[5] if len(fen_fields) > 5 else "1"

    def to_fen(self) -> str:
        return " ".join((
            self.board.board_to_fen(self.board.board_state),
            self.active_color,
            self.castling_rights,
            self.en_passant_target,
            self.halfmove_clock,
            self.fullmove_number,
        ))



if __name__ == "__main__":

    inp = input("Enter a valid FEN expression: ")

    if inp != "":
        chess = Chess(inp)

    else:

        chess = Chess()

    print(chess.board.board_state)
    print(f"Lelele {[len(x) for x in chess.board.board_state]} {len(chess.board.board_state)}")
    print(chess.to_fen())

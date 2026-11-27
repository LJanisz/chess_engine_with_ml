class Chess:

    start_position_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

    class Board:

        def __init__(self, fen = None) -> None:

            self.fen_state = fen
            self.board_state = self.fen_to_board(self.fen_state, empty=".")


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
            if fen is not None:

                self.board = Chess.Board(fen)

            else:

                self.board = Chess.Board(self.start_position_fen)



if __name__ == "__main__":

    inp = input("Enter a valid FEN expression: ")

    if inp != "":
        chess = Chess(inp)

    else:

        chess = Chess()

    print(chess.board.board_state)
    print(chess.board.fen_state)
    print(f"Lelele {[len(x) for x in chess.board.board_state]} {len(chess.board.board_state)}")
    print(chess.board.board_to_fen(chess.board.board_state))

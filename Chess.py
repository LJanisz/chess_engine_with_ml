class Chess:

    class Board:

        def __init__(self, fen: str) -> None:

            self.board_state: list[list[str]] = [[]*8 for _ in range(8)]
            self.fen_state = fen



    def __init__(self):

            self.board = Chess.Board()
            self.fen_state = self.board_to_fen(self.board, empty=".")

    def fen_to_board(self, fen: str, empty: str = ".") -> list[list[str]]:
        placement = fen.strip().split()[0]
        ranks = placement.split("/")
        if len(ranks) != 8:
            raise ValueError("Invalid FEN: must have 8 ranks")

        board: list[list[str]] = []
        for rank in ranks:
            row: list[str] = []
            for ch in rank:
                if ch in "12345678":
                    row.extend([empty] * int(ch))
                elif ch in "pnbrqkPNBRQK":
                    row.append(ch)
                else:
                    raise ValueError(f"Invalid FEN character: {ch!r}")
            if len(row) != 8:
                raise ValueError(f"Invalid FEN rank length: {rank!r}")
            board.append(row)

        return board

    def board_to_fen(board: list[list[str]], empty: str = ".") -> str:
        if len(board) != 8 or any(len(row) != 8 for row in board):
            raise ValueError("Invalid board: must be 8x8")

        fen_ranks: list[str]
        for row in board:
            rank_chars: list[str]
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


if __name__ == "__main__":
    chess = Chess()
    board = chess.Board()
    print(chess.fen_to_board("rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1"))
    print(chess.board_to_fen(board, empty="0"))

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


    def all_legal_moves(self, board: list[list[str]], color: str) -> list[str]:
        """Return the side's legal moves in standard algebraic notation."""
        if color not in ("w", "b"):
            raise ValueError("Color must be 'w' or 'b'")
        if len(board) != 8 or any(len(row) != 8 for row in board):
            raise ValueError("Invalid board: expected 8 ranks of 8 squares")
        if any(piece not in ".pnbrqkPNBRQK" for row in board for piece in row):
            raise ValueError("Invalid board piece")
        if sum(piece == "K" for row in board for piece in row) != 1:
            raise ValueError("Board must contain exactly one white king")
        if sum(piece == "k" for row in board for piece in row) != 1:
            raise ValueError("Board must contain exactly one black king")

        legal_moves = self.legal_moves(
            board, color, self.castling_rights, self.en_passant_target
        )
        san_moves = []
        opponent = "b" if color == "w" else "w"

        for move in legal_moves:
            from_row, from_column, to_row, to_column, promotion, special = move
            piece = board[from_row][from_column]
            destination = self.coords_to_square(to_row, to_column)

            if special == "castle_k":

                notation = "O-O"

            elif special == "castle_q":

                notation = "O-O-O"

            else:

                is_capture = board[to_row][to_column] != "." or special == "en_passant"

                if piece.lower() == "p":

                    notation = ("abcdefgh"[from_column] if is_capture else "")
                    if is_capture:

                        notation += "x"

                    notation += destination

                    if promotion:

                        notation += f"={promotion}"

                else:

                    notation = piece.upper()
                    alternatives = [
                        other for other in legal_moves
                        if other != move
                        and other[2:4] == (to_row, to_column)
                        and board[other[0]][other[1]].lower() == piece.lower()
                    ]
                    if alternatives:
                        same_file = any(other[1] == from_column for other in alternatives)
                        same_rank = any(other[0] == from_row for other in alternatives)
                        if not same_file:
                            notation += "abcdefgh"[from_column]
                        elif not same_rank:
                            notation += str(8 - from_row)
                        else:
                            notation += self.coords_to_square(from_row, from_column)
                    if is_capture:
                        notation += "x"
                    notation += destination

            next_board, next_rights, next_en_passant = self.apply_move(
                board, move, self.castling_rights
            )
            king_square = self.find_king(next_board, opponent)
            if king_square is not None and self.is_square_attacked(
                next_board, king_square[0], king_square[1], color
            ):
                replies = self.legal_moves(
                    next_board, opponent, next_rights, next_en_passant
                )
                notation += "#" if not replies else "+"

            san_moves.append(notation)

        return san_moves

    @staticmethod
    def coords_to_square(row: int, column: int) -> str:
        """Convert zero-based board coordinates to algebraic notation."""
        return "abcdefgh"[column] + str(8 - row)

    @staticmethod
    def square_to_coords(square: str) -> tuple[int, int] | None:
        """Convert an algebraic square to zero-based board coordinates."""
        if len(square) != 2 or square[0] not in "abcdefgh" or square[1] not in "12345678":
            return None
        return 8 - int(square[1]), "abcdefgh".index(square[0])

    @staticmethod
    def is_enemy_piece(piece: str, color: str) -> bool:
        """Return whether a non-empty piece belongs to the opposing side."""
        return piece != "." and piece.isupper() != (color == "w")

    @staticmethod
    def find_king(board: list[list[str]], color: str) -> tuple[int, int] | None:
        """Find the specified king and return its board coordinates."""
        king = "K" if color == "w" else "k"
        for row in range(8):
            for column in range(8):
                if board[row][column] == king:
                    return row, column
        return None

    @staticmethod
    def is_square_attacked(
        board: list[list[str]], row: int, column: int, by_color: str
    ) -> bool:
        """Check whether the specified side attacks a board square."""
        pawn = "P" if by_color == "w" else "p"
        pawn_source_row = row + (1 if by_color == "w" else -1)
        for pawn_column in (column - 1, column + 1):
            if (0 <= pawn_source_row < 8 and 0 <= pawn_column < 8
                    and board[pawn_source_row][pawn_column] == pawn):
                return True

        knight = "N" if by_color == "w" else "n"
        for row_delta, column_delta in (
            (-2, -1), (-2, 1), (-1, -2), (-1, 2),
            (1, -2), (1, 2), (2, -1), (2, 1),
        ):
            source_row = row + row_delta
            source_column = column + column_delta
            if (0 <= source_row < 8 and 0 <= source_column < 8
                    and board[source_row][source_column] == knight):
                return True

        king = "K" if by_color == "w" else "k"
        for row_delta in (-1, 0, 1):
            for column_delta in (-1, 0, 1):
                if row_delta == 0 and column_delta == 0:
                    continue
                source_row = row + row_delta
                source_column = column + column_delta
                if (0 <= source_row < 8 and 0 <= source_column < 8
                        and board[source_row][source_column] == king):
                    return True

        for row_delta, column_delta, attackers in (
            (-1, -1, "bq"), (-1, 1, "bq"), (1, -1, "bq"), (1, 1, "bq"),
            (-1, 0, "rq"), (1, 0, "rq"), (0, -1, "rq"), (0, 1, "rq"),
        ):
            source_row = row + row_delta
            source_column = column + column_delta
            while 0 <= source_row < 8 and 0 <= source_column < 8:
                piece = board[source_row][source_column]
                if piece != ".":
                    if piece.lower() in attackers and piece.isupper() == (by_color == "w"):
                        return True
                    break
                source_row += row_delta
                source_column += column_delta

        return False

    def pseudo_legal_moves(
        self,
        board: list[list[str]],
        color: str,
        castling_rights: str,
        en_passant_target: str,
    ) -> list[tuple[int, int, int, int, str | None, str | None]]:
        """Generate candidate moves before checking king safety."""
        moves = []
        direction = -1 if color == "w" else 1
        pawn_start_row = 6 if color == "w" else 1
        promotion_row = 0 if color == "w" else 7
        en_passant = self.square_to_coords(en_passant_target)

        def add_move(from_row, from_column, to_row, to_column, special=None):
            """Add a candidate move, expanding pawn promotions as needed."""
            if to_row == promotion_row and board[from_row][from_column].lower() == "p":
                for promoted_piece in "QRBN":
                    moves.append((from_row, from_column, to_row, to_column, promoted_piece, special))
            else:
                moves.append((from_row, from_column, to_row, to_column, None, special))

        for row in range(8):
            for column in range(8):
                piece = board[row][column]
                if piece == "." or piece.isupper() != (color == "w"):
                    continue

                kind = piece.lower()
                if kind == "p":
                    next_row = row + direction
                    if 0 <= next_row < 8 and board[next_row][column] == ".":
                        add_move(row, column, next_row, column)
                        double_row = row + 2 * direction
                        if row == pawn_start_row and board[double_row][column] == ".":
                            add_move(row, column, double_row, column)
                    for target_column in (column - 1, column + 1):
                        if not (0 <= next_row < 8 and 0 <= target_column < 8):
                            continue
                        target = board[next_row][target_column]
                        if self.is_enemy_piece(target, color) and target.lower() != "k":
                            add_move(row, column, next_row, target_column)
                        elif (en_passant == (next_row, target_column)
                              and target == "."
                              and board[row][target_column] == ("p" if color == "w" else "P")):
                            add_move(row, column, next_row, target_column, "en_passant")
                elif kind == "n":
                    for row_delta, column_delta in (
                        (-2, -1), (-2, 1), (-1, -2), (-1, 2),
                        (1, -2), (1, 2), (2, -1), (2, 1),
                    ):
                        target_row = row + row_delta
                        target_column = column + column_delta
                        if not (0 <= target_row < 8 and 0 <= target_column < 8):
                            continue
                        target = board[target_row][target_column]
                        if target == "." or (
                            self.is_enemy_piece(target, color) and target.lower() != "k"
                        ):
                            add_move(row, column, target_row, target_column)
                elif kind in "brq":
                    directions = []
                    if kind in "bq":
                        directions.extend(((-1, -1), (-1, 1), (1, -1), (1, 1)))
                    if kind in "rq":
                        directions.extend(((-1, 0), (1, 0), (0, -1), (0, 1)))
                    for row_delta, column_delta in directions:
                        target_row = row + row_delta
                        target_column = column + column_delta
                        while 0 <= target_row < 8 and 0 <= target_column < 8:
                            target = board[target_row][target_column]
                            if target == ".":
                                add_move(row, column, target_row, target_column)
                            else:
                                if (self.is_enemy_piece(target, color)
                                        and target.lower() != "k"):
                                    add_move(row, column, target_row, target_column)
                                break
                            target_row += row_delta
                            target_column += column_delta
                elif kind == "k":
                    for row_delta in (-1, 0, 1):
                        for column_delta in (-1, 0, 1):
                            if row_delta == 0 and column_delta == 0:
                                continue
                            target_row = row + row_delta
                            target_column = column + column_delta
                            if not (0 <= target_row < 8 and 0 <= target_column < 8):
                                continue
                            target = board[target_row][target_column]
                            if target == "." or (
                                self.is_enemy_piece(target, color) and target.lower() != "k"
                            ):
                                add_move(row, column, target_row, target_column)

                    home_row = 7 if color == "w" else 0
                    enemy_color = "b" if color == "w" else "w"
                    if (row == home_row and column == 4
                            and not self.is_square_attacked(board, row, column, enemy_color)):
                        king_right = "K" if color == "w" else "k"
                        queen_right = "Q" if color == "w" else "q"
                        rook = "R" if color == "w" else "r"
                        if (king_right in castling_rights and board[home_row][7] == rook
                                and board[home_row][5] == board[home_row][6] == "."
                                and not self.is_square_attacked(board, home_row, 5, enemy_color)
                                and not self.is_square_attacked(board, home_row, 6, enemy_color)):
                            add_move(row, column, home_row, 6, "castle_k")
                        if (queen_right in castling_rights and board[home_row][0] == rook
                                and board[home_row][1] == board[home_row][2] == board[home_row][3] == "."
                                and not self.is_square_attacked(board, home_row, 3, enemy_color)
                                and not self.is_square_attacked(board, home_row, 2, enemy_color)):
                            add_move(row, column, home_row, 2, "castle_q")

        return moves

    def apply_move(self, board, move, castling_rights):
        """Apply a move to a copy of the board and update special-move rights."""
        from_row, from_column, to_row, to_column, promotion, special = move
        moving_piece = board[from_row][from_column]
        color = "w" if moving_piece.isupper() else "b"
        next_board = [row[:] for row in board]
        next_board[from_row][from_column] = "."
        if special == "en_passant":
            next_board[from_row][to_column] = "."
        next_board[to_row][to_column] = (
            promotion if color == "w" else promotion.lower()
        ) if promotion else moving_piece

        if special in ("castle_k", "castle_q"):
            home_row = 7 if color == "w" else 0
            rook_from = 7 if special == "castle_k" else 0
            rook_to = 5 if special == "castle_k" else 3
            next_board[home_row][rook_to] = next_board[home_row][rook_from]
            next_board[home_row][rook_from] = "."

        rights = set("" if castling_rights == "-" else castling_rights)
        if moving_piece == "K":
            rights.difference_update("KQ")
        elif moving_piece == "k":
            rights.difference_update("kq")
        elif moving_piece == "R":
            if (from_row, from_column) == (7, 0):
                rights.discard("Q")
            elif (from_row, from_column) == (7, 7):
                rights.discard("K")
        elif moving_piece == "r":
            if (from_row, from_column) == (0, 0):
                rights.discard("q")
            elif (from_row, from_column) == (0, 7):
                rights.discard("k")

        captured_piece = board[to_row][to_column]
        if captured_piece == "R":
            if (to_row, to_column) == (7, 0):
                rights.discard("Q")
            elif (to_row, to_column) == (7, 7):
                rights.discard("K")
        elif captured_piece == "r":
            if (to_row, to_column) == (0, 0):
                rights.discard("q")
            elif (to_row, to_column) == (0, 7):
                rights.discard("k")

        ordered_rights = "".join(right for right in "KQkq" if right in rights) or "-"
        next_en_passant = "-"
        if moving_piece.lower() == "p" and abs(to_row - from_row) == 2:
            next_en_passant = self.coords_to_square((from_row + to_row) // 2, from_column)
        return next_board, ordered_rights, next_en_passant

    def legal_moves(self, board, color, castling_rights, en_passant_target):
        """Keep candidate moves that leave the moving side's king safe."""
        opponent = "b" if color == "w" else "w"
        legal_moves = []
        for move in self.pseudo_legal_moves(
            board, color, castling_rights, en_passant_target
        ):
            next_board, _, _ = self.apply_move(board, move, castling_rights)
            king_square = self.find_king(next_board, color)
            if king_square is not None and not self.is_square_attacked(
                next_board, king_square[0], king_square[1], opponent
            ):
                legal_moves.append(move)
        return legal_moves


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

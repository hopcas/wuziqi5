"""格子状态、走子规则、成阵（小豆 2×2）判定与完整对局状态机。"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

EMPTY = 0
BLACK = 1
WHITE = 2

SIZE = 5
# 小豆：最小正方形边长（格子数差为 1，共 4 子）
SQUARE_SIDE = 2
FORMATION_PIECES = SQUARE_SIDE * SQUARE_SIDE  # 4
PIECES_PER_SIDE = 4

STATE_LABELS = {
    EMPTY: "空位",
    BLACK: "黑子",
    WHITE: "白子",
}

SIDE_LABELS = {
    BLACK: "黑方",
    WHITE: "白方",
}

# 四邻（上下左右），不含对角
NEIGHBOR_DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


class GamePhase(Enum):
    PLACE = "place"
    MOVE = "move"
    CAPTURE = "capture"
    GAME_OVER = "game_over"


@dataclass
class ClickResult:
    ok: bool
    message: str
    error: bool = False
    formed_xiaodou: bool = False
    captured: bool = False
    game_over: bool = False


def create_empty_board(size: int = SIZE) -> list[list[int]]:
    """创建 size×size 的全空棋盘。"""
    return [[EMPTY] * size for _ in range(size)]


def create_demo_board(size: int = SIZE) -> list[list[int]]:
    """演示布局：黑方已成小豆，白方 4 子散落（调试用）。"""
    board = create_empty_board(size)
    board[1][1] = BLACK
    board[1][2] = BLACK
    board[2][1] = BLACK
    board[2][2] = BLACK
    board[0][0] = WHITE
    board[0][4] = WHITE
    board[4][0] = WHITE
    board[4][4] = WHITE
    return board


def in_bounds(board: list[list[int]], row: int, col: int) -> bool:
    n = len(board)
    return 0 <= row < n and 0 <= col < n


def is_adjacent(r1: int, c1: int, r2: int, c2: int) -> bool:
    """是否为四邻接（上下左右）。"""
    return (r2 - r1, c2 - c1) in NEIGHBOR_DIRS


def get_pieces(board: list[list[int]], side: int | None = None) -> list[tuple[int, int]]:
    """返回棋子坐标；side 为 None 时返回全部非空格。"""
    cells: list[tuple[int, int]] = []
    for row, line in enumerate(board):
        for col, state in enumerate(line):
            if state == EMPTY:
                continue
            if side is None or state == side:
                cells.append((row, col))
    return cells


def count_pieces(board: list[list[int]], side: int) -> int:
    return len(get_pieces(board, side))


def can_move(
    board: list[list[int]],
    fr: int,
    fc: int,
    tr: int,
    tc: int,
    side: int,
) -> bool:
    """起点为己方、终点为空且四邻接时可走。"""
    if not in_bounds(board, fr, fc) or not in_bounds(board, tr, tc):
        return False
    if board[fr][fc] != side:
        return False
    if board[tr][tc] != EMPTY:
        return False
    return is_adjacent(fr, fc, tr, tc)


def move_piece(
    board: list[list[int]],
    fr: int,
    fc: int,
    tr: int,
    tc: int,
    side: int,
) -> bool:
    """合法则移动棋子，返回是否成功。"""
    if not can_move(board, fr, fc, tr, tc, side):
        return False
    board[tr][tc] = board[fr][fc]
    board[fr][fc] = EMPTY
    return True


def place_piece(board: list[list[int]], row: int, col: int, side: int) -> bool:
    """空位落子。"""
    if not in_bounds(board, row, col) or board[row][col] != EMPTY:
        return False
    board[row][col] = side
    return True


def remove_piece(board: list[list[int]], row: int, col: int, side: int) -> bool:
    """移除指定方棋子。"""
    if not in_bounds(board, row, col) or board[row][col] != side:
        return False
    board[row][col] = EMPTY
    return True


def opponent(side: int) -> int:
    return WHITE if side == BLACK else BLACK


def check_xiaodou(cells: list[tuple[int, int]]) -> bool:
    """判定恰好 4 个格子是否围成最小 2×2 正方形（小豆）。"""
    if len(cells) != FORMATION_PIECES:
        return False

    rows = sorted({r for r, _ in cells})
    cols = sorted({c for _, c in cells})
    if len(rows) != SQUARE_SIDE or len(cols) != SQUARE_SIDE:
        return False
    if rows[1] != rows[0] + 1 or cols[1] != cols[0] + 1:
        return False

    expected = {
        (rows[0], cols[0]),
        (rows[0], cols[1]),
        (rows[1], cols[0]),
        (rows[1], cols[1]),
    }
    return set(cells) == expected


def find_xiaodou_square(cells: list[tuple[int, int]]) -> list[tuple[int, int]] | None:
    """若 cells 成小豆则返回这 4 个坐标，否则返回 None。"""
    if check_xiaodou(cells):
        return sorted(cells)
    return None


def find_xiaodou_on_board(board: list[list[int]], side: int) -> list[tuple[int, int]] | None:
    """
    非线性图匹配：用 2×2 滑动窗口扫盘，查找任意同色最小正方形。
    返回找到的第一组 4 坐标；否则 None。
    """
    n = len(board)
    for r in range(n - 1):
        for c in range(n - 1):
            cells = [(r, c), (r, c + 1), (r + 1, c), (r + 1, c + 1)]
            if all(board[rr][cc] == side for rr, cc in cells):
                return cells
    return None


def has_xiaodou(board: list[list[int]], side: int) -> bool:
    """专项识别器：该方是否存在小豆成阵。"""
    return find_xiaodou_on_board(board, side) is not None


class GameState:
    """同屏双人完整对局：落子 → 走子 → 小豆成阵吃子 → 终局。"""

    def __init__(
        self,
        *,
        size: int = SIZE,
        pieces_per_side: int = PIECES_PER_SIDE,
    ) -> None:
        self.size = size
        self.pieces_per_side = pieces_per_side
        self.board: list[list[int]] = []
        self.current_side = BLACK
        self.phase = GamePhase.PLACE
        self.selected: tuple[int, int] | None = None
        self.xiaodou_cells: list[tuple[int, int]] | None = None
        self.placed: dict[int, int] = {BLACK: 0, WHITE: 0}
        self.winner: int | None = None
        self.reset()

    def reset(self) -> None:
        self.board = create_empty_board(self.size)
        self.current_side = BLACK
        self.phase = GamePhase.PLACE
        self.selected = None
        self.xiaodou_cells = None
        self.placed = {BLACK: 0, WHITE: 0}
        self.winner = None

    def placement_done(self) -> bool:
        return (
            self.placed[BLACK] >= self.pieces_per_side
            and self.placed[WHITE] >= self.pieces_per_side
        )

    def neighbor_empties(self) -> set[tuple[int, int]]:
        if self.selected is None:
            return set()
        sr, sc = self.selected
        result: set[tuple[int, int]] = set()
        for dr, dc in NEIGHBOR_DIRS:
            r, c = sr + dr, sc + dc
            if in_bounds(self.board, r, c) and self.board[r][c] == EMPTY:
                result.add((r, c))
        return result

    def capturable_cells(self) -> set[tuple[int, int]]:
        if self.phase != GamePhase.CAPTURE:
            return set()
        return set(get_pieces(self.board, opponent(self.current_side)))

    def status_hint(self) -> str:
        side = SIDE_LABELS[self.current_side]
        if self.phase == GamePhase.GAME_OVER:
            if self.winner is None:
                return "对局结束"
            return f"{SIDE_LABELS[self.winner]}获胜（对方棋子少于 {FORMATION_PIECES}）"
        if self.phase == GamePhase.CAPTURE:
            return f"{side}成阵（小豆）— 请点击对方一子吃掉"
        if self.phase == GamePhase.PLACE:
            left = self.pieces_per_side - self.placed[self.current_side]
            return f"{side}落子（还需落 {left} 子）"
        if self.selected:
            r, c = self.selected
            return f"{side}走子 — 已选中 ({r + 1},{c + 1})"
        return f"{side}走子 — 请点击己方棋子"

    def handle_click(self, row: int, col: int) -> ClickResult:
        if not in_bounds(self.board, row, col):
            return ClickResult(False, "超出棋盘", error=True)

        if self.phase == GamePhase.GAME_OVER:
            return ClickResult(False, "对局已结束，请开新局", error=True)
        if self.phase == GamePhase.PLACE:
            return self._handle_place(row, col)
        if self.phase == GamePhase.CAPTURE:
            return self._handle_capture(row, col)
        return self._handle_move(row, col)

    def _handle_place(self, row: int, col: int) -> ClickResult:
        side = self.current_side
        if self.placed[side] >= self.pieces_per_side:
            return ClickResult(False, f"{SIDE_LABELS[side]}已落满", error=True)
        if self.board[row][col] != EMPTY:
            return ClickResult(False, "该格已有棋子", error=True)

        place_piece(self.board, row, col, side)
        self.placed[side] += 1
        self.selected = None

        square = find_xiaodou_on_board(self.board, side)
        if square:
            self.xiaodou_cells = square
            self.phase = GamePhase.CAPTURE
            return ClickResult(
                True,
                f"{SIDE_LABELS[side]}成阵（小豆），请吃掉对方一子",
                formed_xiaodou=True,
            )

        self._pass_turn_after_action()
        return ClickResult(True, self.status_hint())

    def _handle_move(self, row: int, col: int) -> ClickResult:
        side = self.current_side
        cell = self.board[row][col]

        if self.selected is None:
            if cell == side:
                self.selected = (row, col)
                self.xiaodou_cells = None
                return ClickResult(True, f"已选中 ({row + 1},{col + 1})，请点相邻空位")
            return ClickResult(False, f"请先点击{SIDE_LABELS[side]}棋子", error=True)

        sr, sc = self.selected

        if (row, col) == (sr, sc):
            self.selected = None
            return ClickResult(True, "已取消选中")

        if cell == side:
            self.selected = (row, col)
            self.xiaodou_cells = None
            return ClickResult(True, f"已改选 ({row + 1},{col + 1})")

        if can_move(self.board, sr, sc, row, col, side):
            move_piece(self.board, sr, sc, row, col, side)
            self.selected = None
            self.xiaodou_cells = None

            square = find_xiaodou_on_board(self.board, side)
            if square:
                self.xiaodou_cells = square
                self.phase = GamePhase.CAPTURE
                return ClickResult(
                    True,
                    f"{SIDE_LABELS[side]}成阵（小豆），请吃掉对方一子",
                    formed_xiaodou=True,
                )

            self._pass_turn_after_action()
            return ClickResult(True, self.status_hint())

        if cell != EMPTY:
            hint = "目标格已有棋子"
        elif not is_adjacent(sr, sc, row, col):
            hint = "只能走到相邻空位（上下左右）"
        else:
            hint = "无法移动"
        return ClickResult(False, hint, error=True)

    def _handle_capture(self, row: int, col: int) -> ClickResult:
        side = self.current_side
        opp = opponent(side)
        if self.board[row][col] != opp:
            return ClickResult(False, "请点击对方棋子予以吃掉", error=True)

        remove_piece(self.board, row, col, opp)
        self.selected = None
        self.xiaodou_cells = None

        if count_pieces(self.board, opp) < FORMATION_PIECES:
            self.phase = GamePhase.GAME_OVER
            self.winner = side
            return ClickResult(
                True,
                f"{SIDE_LABELS[side]}获胜（对方棋子少于 {FORMATION_PIECES}）",
                captured=True,
                game_over=True,
            )

        self._pass_turn_after_action()
        return ClickResult(True, f"已吃子 — {self.status_hint()}", captured=True)

    def _pass_turn_after_action(self) -> None:
        """行动结束且未进入吃子时：换手，并按落子进度切换 PLACE/MOVE。"""
        self.current_side = opponent(self.current_side)
        self.selected = None
        if self.placement_done():
            self.phase = GamePhase.MOVE
        else:
            self.phase = GamePhase.PLACE
            if self.placed[self.current_side] >= self.pieces_per_side:
                self.current_side = opponent(self.current_side)
                if self.placement_done():
                    self.phase = GamePhase.MOVE

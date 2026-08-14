# 走子 · 成阵（小豆）— 同屏双人单机版

基于点对点走子的 5×5 本地对局：黑白同机轮流落子/走子，**同色 4 子围成最小 2×2 正方形（小豆）** 后吃掉对方一子，对方棋子少于 4 则获胜（无 AI）。

由 `wuziqi4-main`（三邪直线成阵）改造：成阵识别改为非线性 2×2 方块图匹配。

## 功能说明

| 功能 | 说明 |
|------|------|
| 5×5 棋盘 | 可修改 `board/model.py` 中 `SIZE` |
| 落子阶段 | 空盘开始，双方各落 `PIECES_PER_SIDE`（默认 4）子 |
| 走子阶段 | 选中 → 邻接空位移动；再点同格取消，点另一己方棋改选 |
| 邻接限制 | 仅上下左右四邻，不含对角 |
| 小豆成阵 | 任意 2×2 同色四格成阵后进入吃子态，必须点击对方一子移除 |
| 终局 | 对方棋子少于 4 则当前方获胜；可点「新局」重开 |

## 小豆识别器（专项）

`find_xiaodou_on_board` / `has_xiaodou`：用 2×2 滑动窗口扫盘，匹配同色最小正方形——非线性图形匹配，而非直线扫描。

```python
from board.model import BLACK, create_demo_board, has_xiaodou, find_xiaodou_on_board

board = create_demo_board()
assert has_xiaodou(board, BLACK)
print(find_xiaodou_on_board(board, BLACK))  # [(1,1),(1,2),(2,1),(2,2)]
```

## 目录结构

```
wuziqi5/
  board/
    model.py    # 规则与 GameState；小豆 2×2 识别
    gui.py      # Tkinter 界面
  board_app.py  # 入口（纯 Tkinter）
  gui_app.py    # 入口（CustomTkinter 外壳）
```

## 运行方式

需要 Python 3.10+。

```bash
cd E:\wuziqi5
pip install -r requirements.txt   # 仅 gui_app.py 需要
python board_app.py               # 推荐：仅 stdlib
python gui_app.py                 # CustomTkinter 外壳
```

## 对局流程

1. **落子**：黑方先行，轮流点击空位；各落满 4 子后进入走子
2. **走子**：点击己方棋子选中（金色描边；邻接空位浅绿提示），再点相邻空位
3. **小豆成阵**：同色围成 2×2 后弹窗，对方棋子浅红高亮，必须点吃一子
4. **终局**：被吃方少于 4 子则对方获胜

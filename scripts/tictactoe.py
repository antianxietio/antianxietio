import os
import random
import re

README_PATH = "README.md"
USER = "antianxietio"
REPO = "antianxietio"

WIN_COMBOS = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # cols
    (0, 4, 8), (2, 4, 6)              # diagonals
]

def check_winner(board):
    for a, b, c in WIN_COMBOS:
        if board[a] != "." and board[a] == board[b] == board[c]:
            return board[a]
    if "." not in board:
        return "DRAW"
    return None

def ai_move(board):
    empty = [i for i, v in enumerate(board) if v == "."]
    if not empty:
        return
    # 1. Win if possible, 2. Block player, 3. Center, 4. Random
    for mark in ("O", "X"):
        for idx in empty:
            test = board[:]
            test[idx] = mark
            if check_winner(test) == mark:
                board[idx] = "O"
                return
    if 4 in empty:
        board[4] = "O"
        return
    board[random.choice(empty)] = "O"

def render_board(board, status_text, game_over=False):
    lines = [
        "<!-- TTT_START -->",
        f"<!-- STATE:{''.join(board)} -->",
        "<div align=\"center\">\n",
        f"**{status_text}**\n",
        "| | | |",
        "| :---: | :---: | :---: |"
    ]
    for r in range(3):
        row_cells = []
        for c in range(3):
            idx = r * 3 + c
            cell = board[idx]
            if cell == "X":
                row_cells.append("![X](https://img.shields.io/badge/X-00F5FF?style=for-the-badge)")
            elif cell == "O":
                row_cells.append("![O](https://img.shields.io/badge/O-9200FF?style=for-the-badge)")
            elif game_over:
                row_cells.append("![-](https://img.shields.io/badge/%20-0d1117?style=for-the-badge)")
            else:
                url = f"https://github.com/{USER}/{REPO}/issues/new?title=ttt%7C{idx}&body=Click+%27Submit+new+issue%27+to+make+your+move!"
                row_cells.append(f"[![Play](https://img.shields.io/badge/%20-161b22?style=for-the-badge)]({url})")
        lines.append(f"| {' | '.join(row_cells)} |")

    if game_over:
        reset_url = f"https://github.com/{USER}/{REPO}/issues/new?title=ttt%7Creset&body=Click+%27Submit+new+issue%27+to+start+a+new+game!"
        lines.append(f"\n[![Play Again](https://img.shields.io/badge/Play%20Again-00C9A7?style=for-the-badge)]({reset_url})")

    lines.append("\n</div>")
    lines.append("<!-- TTT_END -->")
    return "\n".join(lines)

def main():
    title = os.environ.get("ISSUE_TITLE", "").strip().lower()
    if not title.startswith("ttt|"):
        return

    action = title.split("|", 1)[1]
    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    state_match = re.search(r"<!-- STATE:([XO\.]{9}) -->", content)
    board = list(state_match.group(1)) if state_match else ["."] * 9

    if action == "reset":
        board = ["."] * 9
        status = "Your turn (❌) — click any square to play!"
        rendered = render_board(board, status, game_over=False)
    else:
        try:
            move = int(action)
        except ValueError:
            return

        if not (0 <= move <= 8) or board[move] != "." or check_winner(board):
            return

        board[move] = "X"
        winner = check_winner(board)

        if not winner:
            ai_move(board)
            winner = check_winner(board)

        if winner == "X":
            status = "🎉 You won! Nice move."
            rendered = render_board(board, status, game_over=True)
        elif winner == "O":
            status = "🤖 Profile AI wins this round!"
            rendered = render_board(board, status, game_over=True)
        elif winner == "DRAW":
            status = "🤝 It's a draw!"
            rendered = render_board(board, status, game_over=True)
        else:
            last_actor = os.environ.get("ISSUE_AUTHOR", "someone")
            status = f"Last move by **@{last_actor}** • Your turn (❌) — click a square!"
            rendered = render_board(board, status, game_over=False)

    new_content = re.sub(
        r"<!-- TTT_START -->.*?<!-- TTT_END -->",
        rendered,
        content,
        flags=re.DOTALL
    )
    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(new_content)

if __name__ == "__main__":
    main()

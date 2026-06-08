
from flask import Flask, render_template, request, jsonify
import math
import random

app = Flask(__name__)

AI = "O"
HUMAN = "X"


def check_winner(board):
    lines = []

    for row in board:
        lines.append(row)

    for col in range(3):
        lines.append([board[0][col], board[1][col], board[2][col]])

    lines.append([board[0][0], board[1][1], board[2][2]])
    lines.append([board[0][2], board[1][1], board[2][0]])

    for line in lines:
        if line == [AI, AI, AI]:
            return AI
        if line == [HUMAN, HUMAN, HUMAN]:
            return HUMAN

    return None


def is_draw(board):
    return all(cell != "" for row in board for cell in row)


def minimax(board, depth, alpha, beta, maximizing):

    winner = check_winner(board)

    if winner == AI:
        return 10 - depth

    if winner == HUMAN:
        return depth - 10

    if is_draw(board):
        return 0

    if maximizing:
        best = -math.inf

        for r in range(3):
            for c in range(3):
                if board[r][c] == "":
                    board[r][c] = AI

                    score = minimax(
                        board,
                        depth + 1,
                        alpha,
                        beta,
                        False
                    )

                    board[r][c] = ""

                    best = max(best, score)
                    alpha = max(alpha, best)

                    if beta <= alpha:
                        break

        return best

    else:
        best = math.inf

        for r in range(3):
            for c in range(3):
                if board[r][c] == "":
                    board[r][c] = HUMAN

                    score = minimax(
                        board,
                        depth + 1,
                        alpha,
                        beta,
                        True
                    )

                    board[r][c] = ""

                    best = min(best, score)
                    beta = min(beta, best)

                    if beta <= alpha:
                        break

        return best


def best_move(board, difficulty='hard'):
    best_score = -math.inf
    move = None

    for r in range(3):
        for c in range(3):
            if board[r][c] == "":
                # Easy: pick a random available move
                if difficulty == 'easy':
                    empties = [(rr, cc) for rr in range(3) for cc in range(3) if board[rr][cc] == ""]
                    return random.choice(empties) if empties else None

                # Medium: sometimes pick random, otherwise optimal
                if difficulty == 'medium' and random.random() < 0.5:
                    empties = [(rr, cc) for rr in range(3) for cc in range(3) if board[rr][cc] == ""]
                    return random.choice(empties) if empties else None

                board[r][c] = AI

                score = minimax(
                    board,
                    0,
                    -math.inf,
                    math.inf,
                    False
                )

                board[r][c] = ""

                if score > best_score:
                    best_score = score
                    move = (r, c)

    return move


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/move", methods=["POST"])
def move():

    board = request.json["board"]
    difficulty = request.json.get("difficulty", "hard")

    winner = check_winner(board)
    draw = is_draw(board) and (winner is None)

    if winner or draw:
        return jsonify({
            "board": board,
            "winner": winner,
            "draw": draw
        })

    ai_move = best_move(board, difficulty)

    if ai_move:
        r, c = ai_move
        board[r][c] = AI

    winner = check_winner(board)

    return jsonify({
        "board": board,
        "winner": winner,
        "draw": is_draw(board)
    })


if __name__ == "__main__":
    app.run(debug=True)
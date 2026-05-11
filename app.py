from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import math

app = Flask(__name__)
CORS(app)

HUMAN = 'X'
AI = 'O'
EMPTY = ''


def check_winner(board):
    lines = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],  # rows
        [0, 3, 6], [1, 4, 7], [2, 5, 8],  # cols
        [0, 4, 8], [2, 4, 6]               # diagonals
    ]
    for line in lines:
        a, b, c = line
        if board[a] == board[b] == board[c] and board[a] != EMPTY:
            return board[a], line
    return None, None


def is_board_full(board):
    return all(cell != EMPTY for cell in board)


def minimax(board, depth, is_maximizing, alpha, beta):
    winner, _ = check_winner(board)

    if winner == AI:
        return 10 - depth
    if winner == HUMAN:
        return depth - 10
    if is_board_full(board):
        return 0

    if is_maximizing:
        best_score = -math.inf
        for i in range(9):
            if board[i] == EMPTY:
                board[i] = AI
                score = minimax(board, depth + 1, False, alpha, beta)
                board[i] = EMPTY
                best_score = max(score, best_score)
                alpha = max(alpha, score)
                if beta <= alpha:
                    break
        return best_score
    else:
        best_score = math.inf
        for i in range(9):
            if board[i] == EMPTY:
                board[i] = HUMAN
                score = minimax(board, depth + 1, True, alpha, beta)
                board[i] = EMPTY
                best_score = min(score, best_score)
                beta = min(beta, score)
                if beta <= alpha:
                    break
        return best_score


def get_best_move(board):
    best_score = -math.inf
    best_move = None

    for i in range(9):
        if board[i] == EMPTY:
            board[i] = AI
            score = minimax(board, 0, False, -math.inf, math.inf)
            board[i] = EMPTY
            if score > best_score:
                best_score = score
                best_move = i

    return best_move


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/move', methods=['POST'])
def make_move():
    data = request.json
    board = data.get('board', [''] * 9)

    winner, winning_line = check_winner(board)
    if winner or is_board_full(board):
        return jsonify({
            'board': board,
            'winner': winner,
            'winning_line': winning_line,
            'game_over': True
        })

    ai_move = get_best_move(board)
    if ai_move is not None:
        board[ai_move] = AI

    winner, winning_line = check_winner(board)
    game_over = winner is not None or is_board_full(board)

    return jsonify({
        'board': board,
        'ai_move': ai_move,
        'winner': winner,
        'winning_line': winning_line,
        'game_over': game_over
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)

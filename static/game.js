const cells = document.querySelectorAll('.cell');
const statusEl = document.getElementById('status');
const resetBtn = document.getElementById('resetBtn');
const humanScoreEl = document.getElementById('humanScore');
const drawScoreEl = document.getElementById('drawScore');
const aiScoreEl = document.getElementById('aiScore');

let board = Array(9).fill('');
let gameOver = false;
let scores = { human: 0, ai: 0, draw: 0 };

function updateBoard() {
    cells.forEach((cell, i) => {
        cell.textContent = board[i];
        cell.className = 'cell';
        if (board[i] === 'X') cell.classList.add('x', 'taken');
        if (board[i] === 'O') cell.classList.add('o', 'taken');
    });
}

function setStatus(message, type = '') {
    statusEl.textContent = message;
    statusEl.className = 'status ' + type;
}

function highlightWinner(line) {
    if (line) {
        line.forEach(i => cells[i].classList.add('winner'));
    }
}

async function makeMove(index) {
    if (gameOver || board[index] !== '') return;

    board[index] = 'X';
    updateBoard();
    setStatus('AI is thinking...');

    try {
        const response = await fetch('/api/move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ board })
        });

        const data = await response.json();
        board = data.board;
        updateBoard();

        if (data.game_over) {
            gameOver = true;
            if (data.winner === 'X') {
                setStatus('🎉 You won! Impressive!', 'win');
                scores.human++;
            } else if (data.winner === 'O') {
                setStatus('🤖 AI wins! Try again.', 'lose');
                scores.ai++;
            } else {
                setStatus("🤝 It's a draw!", 'draw');
                scores.draw++;
            }
            highlightWinner(data.winning_line);
            updateScores();
        } else {
            setStatus('Your turn — choose a cell');
        }
    } catch (err) {
        setStatus('Connection error. Try again.');
        board[index] = '';
        updateBoard();
    }
}

function updateScores() {
    humanScoreEl.textContent = scores.human;
    aiScoreEl.textContent = scores.ai;
    drawScoreEl.textContent = scores.draw;
}

function resetGame() {
    board = Array(9).fill('');
    gameOver = false;
    updateBoard();
    setStatus('Your turn — choose a cell');
}

cells.forEach((cell, i) => {
    cell.addEventListener('click', () => makeMove(i));
});

resetBtn.addEventListener('click', resetGame);

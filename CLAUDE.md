# Chess bot with ML — learning project

## How to work with me (IMPORTANT)
- This is my first proper ML project. I want to LEARN, not get finished code.
- Explain concepts, ask guiding questions, point out bugs and say *why* — but let me write the code.
- When a NEW library function/concept is needed (numpy, pandas, PyTorch…): first show a small
  standalone example on toy data and explain it (what it does, arguments, return value).
  Only then let me write the real project code.
- Never write plain Python logic for me — hints and questions only.
- Focus is ONLY the ML part (training the evaluation model). Move generation / search come later
  and I want to write those myself too.
- Remind me to print shapes — it has caught most of my bugs.

## Setup on a new machine
1. `python -m venv .venv` and install: `.venv/bin/pip install -r requirements.txt`
   (laptop without GPU: `pip install torch --index-url https://download.pytorch.org/whl/cpu`)
2. Dataset is NOT in git (~800 MB). Download "chess-evaluations" by ronakbadhe from Kaggle and put
   `chessData.csv` in the project root.

## Decisions made so far
- **Input encoding** (`Chess.Board.fen_to_ml_notation` in `Chess.py`): 781 float32 numbers
  - [0..767]   board: 64 squares × 12 one-hot slots (order p r n b q k P R N B Q K, empty = all 0)
  - [768]      side to move (1 = white, 0 = black)
  - [769..772] castling rights K Q k q (independent 0/1)
  - [773..780] en passant file a–h (one-hot, all 0 if none)
- **Target** (`convert_eval_to_range` in the notebook): `tanh(centipawns / 567)`; mates = exactly ±1.0
  (567 is a hyperparameter that can be tuned).
- **Data**: first 100k rows of the CSV for development. Split 80/10/10 train/val/test WITHOUT
  shuffling, because consecutive rows come from the same game (avoid leakage).
  Shuffle only the training set, during training.
- Develop on the laptop (CPU), do big runs on the home PC (NVIDIA GPU) — code should pick the
  device automatically.

## Where we are
- Done: encoding, target conversion, X/y arrays (float32), train/val/test split.
- Next: PyTorch basics (tensors, device), then define a small model, loss, training loop with batches.

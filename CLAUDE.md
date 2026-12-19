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
- Git: NO `Co-Authored-By: Claude` line (or any Claude attribution) in commits or PRs — the code is mine.

## Setup on a new machine
1. `python -m venv .venv` and install: `.venv/bin/pip install -r requirements.txt`
   - Plain `pip install torch` on Windows gives the CPU-only build (`+cpu`)! Install torch explicitly:
   - Home PC (RTX 2060 Super, driver supports CUDA 13.5): `pip install torch --index-url https://download.pytorch.org/whl/cu132`
   - Laptop without GPU: `pip install torch --index-url https://download.pytorch.org/whl/cpu`
   - Check: `python -c "import torch; print(torch.__version__, torch.cuda.is_available())"` → `+cu132 True` on the PC.
     Restart the Jupyter kernel after reinstalling torch.
2. Dataset is NOT in git (~800 MB). Download "chess-evaluations" by ronakbadhe from Kaggle and put
   `chessData.csv` in the project root. With the Kaggle CLI (token in `~/.kaggle/kaggle.json`):
   `kaggle datasets download -d ronakbadhe/chess-evaluations -f chessData.csv -p .` (unzip if it arrives zipped).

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
- Done: PyTorch basics — device auto-pick (GPU works on PC), numpy `*_np` splits → tensors on device,
  Y reshaped to (N, 1) with `unsqueeze(1)` (learned: broadcasting (N,1)-(N,) silently gives (N,N);
  torch methods return NEW tensors, must assign). 100k rows fit on GPU (~250 MB); full CSV (~40 GB)
  will need per-batch loading later.
- Done: model `ChessEvalNet` (Linear 781→256, ReLU, Linear 256→1, `nn.Tanh()` output), moved to device,
  forward pass on `X_train[:64]` gives (64, 1) in [-1, 1]. Learned: no /567 inside the model (weights
  learn the scale; 567 only for targets and converting back to centipawns via atanh); `math.tanh` only
  works on single numbers; ReLU/Tanh have no parameters; re-run the class cell after editing it.
- `toy_examples.ipynb` = scratch notebook with all toy examples (sections 1–5); add new ones there.
- Next: loss function (MSE). Open question I haven't answered yet: why is the error SQUARED instead of
  just averaging (pred − target)? Then `nn.MSELoss` toy example (section 6), optimizer, training loop
  with batches.
- Still open from before: first-layer parameter count with 256 hidden (count weights + biases);
  optional cleanup: reshape Y once before the split instead of 3× unsqueeze; print val/test shapes too.

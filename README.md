# Stockfish Live Analyzer

A Python project that integrates the **Stockfish chess engine** with Selenium to analyze live chess.com games in real time.

## This project integrates the **Stockfish chess engine** with Python for chess analysis.

## Requirements

- **Linux / macOS / Windows**
- **Python 3.8+**
- Git
- Stockfish binary (downloaded or compiled)

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/chess-analyzer.git
cd chess-analyzer
```

---

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate   # On Linux/macOS
# .venv\Scripts\activate    # On Windows PowerShell
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Add Stockfish engine

Download the latest Stockfish binary from the [official releases](https://stockfishchess.org/download/).

- Choose the binary executable based on your os and machine architecture

- Then create a folder called 'Stockfish' and move the executable into that folder. Make sure to define the path in the main file too.

---

### 5. Add chromium/chrome and chrome driver

This project uses Selenium + ChromeDriver to capture the live chess board from chess.com

- download chromium/chrome browser

- download chrome driver in website and make sure the version is  exact same major version of the installed chrome/chromium browser, use this link if it help: https://googlechromelabs.github.io/chrome-for-testing/#stable

- Create a 'driver' folder and add the chrome driver inside. Make sure to make it executable if using linux/macOS. 

---

### 6. Run the Python analyzer

```bash
python main.py
```

- It now supposed to open a chrome/chromium browser in selenium controlled mode. Now you can open chess.com, and choose play with a bot first to test the engine suggestions using a guest account. You can tweak to use your real account but this project does not cover that. Once you or your opponet made a move, the console terminal should output like this below to give next move suggestion and display the current state of board:

![alt text](image.png)

---

## Notes

- Stockfish is written in **C++**, but we interact with it using the **UCI protocol**.
- This project uses Stockfish as an **external engine** — it doesn’t reimplement chess logic.

---

Disclaimer: This project is for educational and analysis purposes only. It does not support cheating in online games, and the author is not responsible for any misuse.

## References

- [Stockfish Official Site](https://stockfishchess.org)
- [UCI Protocol Docs](https://www.shredderchess.com/chess-info/features/uci-universal-chess-interface.html)

---

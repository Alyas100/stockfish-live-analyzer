import time
import re
import chess
import chess.engine
from selenium import webdriver
import selenium
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from dotenv import load_dotenv
import os

load_dotenv()

#Get paths from .env
chrome_driver_path = os.getenv("CHROMEDRIVER_PATH")
chrome_user_data_dir = os.getenv("CHROME_USER_DATA_DIR")
chrome_profile_dir = os.getenv("CHROME_PROFILE_DIR", "Default")  # Default fallback

# Setup ChromeDriver
service = Service(executable_path=chrome_driver_path)
options = Options()
options.add_argument("--disable-gpu")
options.add_argument("--disable-software-rasterizer")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--no-sandbox")
options.add_argument(f"--user-data-dir={chrome_user_data_dir}")
options.add_argument(f"--profile-directory={chrome_profile_dir}")


driver = webdriver.Chrome(service=service, options=options)
driver.get("https://www.chess.com")  # navigate to homepage or a specific game URL
wait = WebDriverWait(driver, 60)

# Wait for presence 
board_element = wait.until(EC.presence_of_element_located((By.ID, "board-layout-chessboard")))
print("Board loaded successfully!")

# Map Chess.com square number to standard chess coordinates
def square_num_to_coord(square_num):
    """
    Convert Chess.com .square-XY number to standard chess coordinates.
    Chess.com numbers squares as XY where X=column (1..8 a..h), Y=row (1..8 1..8)
    Example: square-11 = a1, square-88 = h8
    """
    square_str = str(square_num)
    if len(square_str) != 2:
        raise ValueError(f"Invalid square number: {square_num}")

    col_num = int(square_str[0])  # 1..8
    row_num = int(square_str[1])  # 1..8
    

    file = chr(ord('a') + col_num - 1)
    rank = str(row_num)
    return f"{file}{rank}"

# Function to read board pieces
VALID_SQUARES = {f"{f}{r}" for f in "abcdefgh" for r in range(1, 9)}

def read_board():
    board_elem = WebDriverWait(driver, 30).until(
        EC.visibility_of_element_located((By.ID, "board-layout-chessboard"))
    )
    pieces = board_elem.find_elements(By.CSS_SELECTOR, ".piece")
    board_state = {}

    for piece in pieces:
        classes = piece.get_attribute("class").split()
        if len(classes) < 3:
            continue

        color_type = classes[1]
        square_class = classes[2]

        if not square_class.startswith("square-"):
            continue

        square_num = int(square_class.split("-")[1])
        coord = square_num_to_coord(square_num)

        # Skip invalid coordinates
        if coord not in VALID_SQUARES:
            continue

        # If multiple pieces occupy the same square, take the last one
        board_state[coord] = color_type

    return board_state


# Initialize Stockfish
engine_path = "./stockfish/stockfish/stockfish-ubuntu-x86-64-avx2"
engine = chess.engine.SimpleEngine.popen_uci(engine_path)

# Helper: Check if board has both kings
def is_board_valid(chess_board):
    """Return True if both white and black kings are present."""
    return chess_board.king(chess.WHITE) is not None and \
           chess_board.king(chess.BLACK) is not None
           


# Track live board + Stockfish inference
previous_state = {}

try:
    while True:
        try:
            try:
                current_state = read_board()
            except selenium.common.exceptions.StaleElementReferenceException:
                time.sleep(0.1)
                current_state = read_board()  # retry

            if not current_state:
                time.sleep(1)
                continue

            if current_state != previous_state:
                time.sleep(0.3)  # wait for animation to finish
                current_state = read_board()
                print("Board updated:")
                for square, piece in sorted(current_state.items()):
                    print(f"{square}: {piece}")
                previous_state = current_state

                # Build python-chess board and set pieces based on html element defined for the information of initial state of each pieces in chess.com
                chess_board = chess.Board()
                chess_board.clear()
                valid = True
                for square, piece in current_state.items():
                    try:
                        sq_index = chess.parse_square(square)
                        piece_letter = piece[1].lower()
                        color = chess.WHITE if piece[0] == 'w' else chess.BLACK
                        kind_map = {'p': chess.PAWN, 'n': chess.KNIGHT, 'b': chess.BISHOP,
                                    'r': chess.ROOK, 'q': chess.QUEEN, 'k': chess.KING}
                        if piece_letter not in kind_map:
                            raise ValueError("unknown piece type")
                        piece_obj = chess.Piece(kind_map[piece_letter], color)
                        chess_board.set_piece_at(sq_index, piece_obj)
                    except Exception as ex:
                        print(f"[warning] skipping invalid piece {piece} at {square}: {ex}")
                        valid = False

                if not is_board_valid(chess_board):
                    print("[info] Skipping Stockfish call, board missing a king")
                else:
                    try:
                        result = engine.play(chess_board, chess.engine.Limit(time=0.2))
                        print("Stockfish suggests move:", result.move)
                    except (chess.engine.EngineTerminatedError, chess.engine.EngineError):
                        print("[info] Stockfish crashed, restarting...")
                        try:
                            engine.quit()
                        except Exception:
                            pass
                        engine = chess.engine.SimpleEngine.popen_uci(engine_path)
                        try:
                            result = engine.play(chess_board, chess.engine.Limit(time=0.2))
                            print("Stockfish suggests move after restart:", result.move)
                        except Exception as ex:
                            print("[warning] Failed to get move after restart:", ex)

        except Exception as e:
            print("Error reading board or feeding Stockfish:", e)

        time.sleep(0.5)

# to stop whole ai inference + browser (CTRL+C)
except KeyboardInterrupt:
    print("Stopped by user.")

finally:
    engine.quit()
    driver.quit()

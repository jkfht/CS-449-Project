'''Contains the PegSolitaireController class for the Peg Solitaire game.'''

from functools import partial
import sys, random
from pathlib import Path
from copy import deepcopy
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QThread, QTimer
from game_gui import GameGUI
from game_logic import GameLogic

class PegSolitaireController:
    '''Handles communication between game logic and GUI'''
    def __init__(self, keep_open = True):
        self.gui_app= QApplication.instance() or QApplication(sys.argv)
        self.logic = GameLogic()
        self.gui = GameGUI(self)
        self.auto_thread = QThread()
        self.game_history = []
        self.replay = False
        self.replay_step = 0
        self.selected_piece = None
        self.gameover_lock = False
        self.autoplay = False
        self.autoplay_timer = QTimer()
        self.autoplay_delay = 250
        self.gui.show()
        self.new_game("english", 7)
        
        # Block to prevent unnecessary exception
        try:
            if keep_open:
                sys.exit(self.gui_app.exec())
        except:
            pass

    def __exit__(self, exc_type, exc, tb):
        '''Shuts down app instance upon close'''
        if QApplication.instance() is not None:
            QApplication.shutdown(self.gui_app)

    def new_game(self, board_type, size):
        self.logic.new_game(board_type, size)
        self.gui.deselect_all()
        board = self.logic.get_board()
        self.gui.update_board(board)
        self.game_history = []
        self.game_history.append(deepcopy(board))
        self.gui.update_parameters(board_type, size)
        self.gameover_lock = False  # Reset the game over lock for a new game

    def click_position(self, position):
        if self.gameover_lock:
            return  # Ignore clicks if the game is over
        # If peg at the clicked position
        if self.logic.get_board()[position] == 1:
            self.selected_piece = position
            self.gui.select(position)  # Highlight the selected piece in the GUI
        elif self.selected_piece is not None:
            if self.send_move(self.selected_piece, position):
                self.selected_piece = None
                self.gui.update_board(self.logic.get_board())
                self.gui.deselect_all()
                gameover_score = self.logic.game_over()
                if gameover_score > 0:  # If game is over
                    self.gameover_lock = True  # Lock the game
                    self.autoplay = False
                    self.gui.display_game_over(gameover_score)

    def change_board_parameters(self, board_type, size):
        validation = self.logic.validate_board_parameters(board_type, size)
        # Change gui size to match logic
        self.gui.update_parameters(board_type, validation["size"])
        if validation["new_game"]:
            self.new_game(validation["board_type"], validation["size"])

    def get_board_type_data(self):
        return self.logic.get_valid_sizes()

    def send_move(self, from_pos, to_pos):
        if self.logic.make_move(from_pos, to_pos):
            board = self.logic.get_board()
            self.gui.update_board(board)
            self.game_history.append(deepcopy(board))
            return True
        else:
            return False

    def toggle_autoplay(self):
        self.autoplay = not self.autoplay
        if self.autoplay:
            self.run_autoplay()

    def run_autoplay(self, next_move=None):
        if self.autoplay:
            move_options = self.logic.get_valid_moves()
            if next_move is not None:
                self.click_position(next_move)
                self.autoplay_timer.singleShot(self.autoplay_delay, self.run_autoplay)
            else:
                move = move_options[random.randint(0,len(move_options) - 1)]
                self.click_position(move[0])
                self.autoplay_timer.singleShot(self.autoplay_delay,partial(self.run_autoplay, move[1]))
        elif self.replay:
            board = self.game_history[self.replay_step]
            self.logic.override_board(board)
            self.gui.update_board(board)
            gameover_score = self.logic.game_over()
            if gameover_score > 0:  # If game is over
                self.gameover_lock = True  # Lock the game
                self.autoplay = False
                self.replay = False
                self.gui.display_game_over(gameover_score)
                return
            self.replay_step += 1
            self.autoplay_timer.singleShot(self.autoplay_delay, self.run_autoplay)

    def randomize_board(self):
        self.logic.randomize_board()
        self.selected_piece = None
        self.gui.deselect_all()
        board = self.logic.get_board()
        self.gui.update_board(board)
        self.game_history.append(deepcopy(board))
        gameover_score = self.logic.game_over()
        if gameover_score > 0:  # If game is over
            self.gameover_lock = True  # Lock the game
            self.autoplay = False
            self.replay = False
            self.gui.display_game_over(gameover_score)

    def save_game(self, filename):
        with open(filename, 'w') as f:
            for board in self.game_history:
                f.write(str(board) + '\n')

    def load_game(self, filename):
        if not Path.is_file(filename):
            return False
        with open(filename, 'r') as f:
            self.game_history = [eval(line.strip()) for line in f]
        return True

    def start_replay(self, filename):
        self.replay_step = 0
        self.autoplay = False
        self.replay = True
        self.gui.deselect_all()
        self.selected_piece = None
        self.gameover_lock = False  # Reset the game over lock for replay
        if self.load_game(filename):
            if not self.game_history:
                return  # No game history to replay
            self.run_autoplay()
            return True
        self.gui.new_game()
        return False


if __name__ == "__main__":
    controller = PegSolitaireController()

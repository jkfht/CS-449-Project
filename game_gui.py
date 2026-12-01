'''Contains the GameGUI class for the Peg Solitaire game.'''

from functools import partial
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QStackedWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QPushButton,
                               QLabel, QButtonGroup, QRadioButton, QComboBox,
                               QGraphicsView, QGraphicsScene)

class GameGUI(QStackedWidget):
    '''Class to handle the GUI of the Peg Solitaire game'''
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.board_type = None
        self.size = None
        self.selected = None

        self.landing = self.build_landing_screen()
        self.game = self.build_game_screen()
        self.game_over = self.build_game_over_screen()
        self.addWidget(self.landing)
        self.addWidget(self.game)
        self.addWidget(self.game_over)

        self.setWindowTitle("Peg Solitaire")
        self.setGeometry(100, 100, 700, 400)
        self.setCurrentWidget(self.landing)

    def new_game(self):
        self.controller.new_game(self.board_type, self.size)
        self.setCurrentWidget(self.game)
    
    def replay_game(self, filename):
        self.setCurrentWidget(self.game)
        self.controller.start_replay(filename)
        

    def update_board(self, board):
        new_board = QGridLayout()
        new_go_board = QGridLayout()
        for i in [new_board, new_go_board]:
            for pos in board.keys():
                btn = QPushButton(str(board[pos]))
                btn.setFixedWidth(30)
                btn.clicked.connect(partial(self.click_position, pos))
                i.addWidget(btn,pos[0],pos[1])

        old_board = QWidget()
        old_board.setLayout(self.board.layout())
        old_board.hide()
        old_board.deleteLater()
        self.board.setLayout(new_board)
        old_board = QWidget()
        old_board.setLayout(self.g_o_board.layout())
        old_board.hide()
        old_board.deleteLater()
        self.g_o_board.setLayout(new_go_board)
        self.update()

    def get_board(self):
        board_representation = {}
        grid = self.board.layout()
        for i in range(grid.rowCount()):
            for j in range(grid.columnCount()):
                if grid.itemAtPosition(i,j) is not None:
                    board_representation[(i,j)] = grid.itemAtPosition(i,j).widget().text()
        return board_representation

    def update_board_type(self, board_type):
        new_type = str(board_type)
        if self.board_type != new_type:
            self.board_type = new_type
            self.controller.change_board_parameters(self.board_type, self.size)

    def update_size(self, size):
        new_size = int(size)
        if self.size != new_size:
            self.size = new_size
            self.controller.change_board_parameters(self.board_type, self.size)

    def update_parameters(self, board_type, size):
        self.board_type = board_type
        ind = 0
        for button in self.game_type_select.buttons():
            if button.text() == board_type:
                button.setChecked(True)
                break
            ind += 1
        for selector in [self.landing_type_select, self.game_type_select, self.game_over_type_select]:
            selector.buttons()[ind].setChecked(True)

        self.size = size
        for selector in [self.landing_size_select, self.game_size_select, self.game_over_size_select]:
            selector.set_type(self.board_type)
            selector.setCurrentIndex(selector.findText(str(size)))

    def click_position(self, position):
        self.controller.click_position(position)

    def select(self, position):
        self.deselect_all()
        self.selected = self.board.layout().itemAtPosition(position[0],position[1]).widget()
        self.selected.setStyleSheet("background-color: #BBBBBB; color: white")

    def deselect_all(self):
        if self.selected is not None:
            self.selected.setStyleSheet("")
            self.selected = None

    def display_game_over(self, score):
        #self.game_over_bar.setText("Game Over\nScore: " + str(score))
        self.game_over_score.setText("Score: " + str(score))
        self.setCurrentWidget(self.game_over)

    def build_landing_screen(self):
        screen = QWidget()
        landing_layout = QVBoxLayout()
        title_label = QLabel("Peg Solitaire")
        #title_label.setFont(title_label.font().setPointSize(20))
        fnt = title_label.font()
        fnt.setPointSize(50)
        title_label.setFont(fnt)
        landing_layout.addWidget(title_label, alignment=Qt.AlignmentFlag.AlignCenter)
        by_label = QLabel("By Jacob Kupperman")
        fnt = by_label.font()
        fnt.setPointSize(20)
        by_label.setFont(fnt)
        landing_layout.addWidget(by_label, alignment=Qt.AlignmentFlag.AlignCenter)
        play_button = QPushButton("Play")
        play_button.clicked.connect(partial(self.new_game))
        landing_layout.addWidget(play_button, alignment=Qt.AlignmentFlag.AlignCenter)
        replay_button = QPushButton("Replay Saved Game")
        replay_button.clicked.connect(partial(self.replay_game, 'last_save.txt'))
        landing_layout.addWidget(replay_button, alignment=Qt.AlignmentFlag.AlignCenter)

        type_box = QHBoxLayout()
        #type_box.setSpacing(0)
        #type_box.setContentsMargins(0, 0, 0, 0)
        type_box.addStretch()
        type_box.addWidget(QLabel("Board Type:"))
        self.landing_type_select = BoardTypeSelect(self, self.controller.get_board_type_data().keys())
        for btn in self.landing_type_select.buttons():
            type_box.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)
        type_box.addStretch()
        landing_layout.addLayout(type_box)

        size_box = QHBoxLayout()
        size_box.addWidget(QLabel("Board Size:"), alignment=Qt.AlignmentFlag.AlignRight)
        self.landing_size_select = BoardSizeSelect(self, self.controller.get_board_type_data())
        size_box.addWidget(self.landing_size_select, alignment=Qt.AlignmentFlag.AlignLeft)
        landing_layout.addLayout(size_box)
        
        screen.setLayout(landing_layout)
        return screen

    def build_game_screen(self):
        screen = QWidget()
        game_layout = QHBoxLayout()
        
        left_bar = QVBoxLayout()

        type_box = QVBoxLayout()
        type_box.addWidget(QLabel("Board Type:"), alignment=Qt.AlignmentFlag.AlignCenter)
        self.game_type_select = BoardTypeSelect(self, self.controller.get_board_type_data().keys())
        for button in self.game_type_select.buttons():
            type_box.addWidget(button)

        size_box = QVBoxLayout()
        size_box.addWidget(QLabel("Board Size:"), alignment=Qt.AlignmentFlag.AlignCenter)
        self.game_size_select = BoardSizeSelect(self, self.controller.get_board_type_data())
        size_box.addWidget(self.game_size_select)
        
        left_bar.addLayout(type_box)
        left_bar.addLayout(size_box)

        mid_bar = QVBoxLayout()
        self.board = QWidget()
        self.board.setLayout(QGridLayout())
        mid_bar.addWidget(self.board)

        right_bar = QVBoxLayout()
        new_game_button = QPushButton("New Game")
        new_game_button.clicked.connect(self.new_game)
        autoplay_button = QPushButton("Toggle Autoplay")
        autoplay_button.clicked.connect(self.controller.toggle_autoplay)
        randomize_button = QPushButton("Randomize Board")
        randomize_button.clicked.connect(self.controller.randomize_board)
        right_bar.addWidget(new_game_button)
        right_bar.addWidget(autoplay_button)
        right_bar.addWidget(randomize_button)

        game_layout.addLayout(left_bar)
        game_layout.addLayout(mid_bar)
        game_layout.addLayout(right_bar)
        screen.setLayout(game_layout)
        return screen

    def build_game_over_screen(self):
        screen = QWidget()
        game_over_layout = QVBoxLayout()
        game_over_label = QLabel("Game Over")
        fnt = game_over_label.font()
        fnt.setPointSize(50)
        game_over_label.setFont(fnt)
        game_over_layout.addWidget(game_over_label, alignment=Qt.AlignmentFlag.AlignCenter)

        game_over_side_by_side = QHBoxLayout()
        game_over_layout.addLayout(game_over_side_by_side)

        game_over_stuff = QVBoxLayout()
        score_label = QLabel("Score: ")
        score_label.setFont(fnt)
        self.game_over_score = score_label
        game_over_stuff.addWidget(self.game_over_score, alignment=Qt.AlignmentFlag.AlignCenter)
        play_button = QPushButton("Play")
        play_button.clicked.connect(partial(self.new_game))
        replay_box = QHBoxLayout()
        replay_box.addStretch()
        save_button = QPushButton("Save Game")
        save_button.clicked.connect(partial(self.controller.save_game, 'last_save.txt'))
        replay_button = QPushButton("Replay Saved Game")
        replay_button.clicked.connect(partial(self.replay_game, 'last_save.txt'))
        replay_box.addWidget(save_button)
        replay_box.addWidget(replay_button)
        replay_box.addStretch()
        game_over_stuff.addLayout(replay_box)

        type_box = QHBoxLayout()
        type_box.addStretch()
        type_box.addWidget(QLabel("Board Type:"))
        self.game_over_type_select = BoardTypeSelect(self, self.controller.get_board_type_data().keys())
        for btn in self.game_over_type_select.buttons():
            type_box.addWidget(btn)
        type_box.addStretch()
        game_over_stuff.addLayout(type_box)

        size_box = QHBoxLayout()
        size_box.addWidget(QLabel("Board Size:"), alignment=Qt.AlignmentFlag.AlignRight)
        self.game_over_size_select = BoardSizeSelect(self, self.controller.get_board_type_data())
        size_box.addWidget(self.game_over_size_select, alignment=Qt.AlignmentFlag.AlignLeft)
        game_over_stuff.addLayout(size_box)
        game_over_stuff.addWidget(play_button, alignment=Qt.AlignmentFlag.AlignCenter)
        game_over_layout.addLayout(game_over_stuff)

        self.g_o_board = QWidget()
        game_over_side_by_side.addWidget(self.g_o_board)

        screen.setLayout(game_over_layout)
        return screen
        

class BoardTypeSelect(QButtonGroup):
    def __init__(self, parent, types):
        super().__init__()
        ind = 0
        for board_type in types:
            rad = QRadioButton(board_type)
            rad.clicked.connect(partial(parent.update_board_type, board_type))
            self.addButton(rad, ind)
            ind += 1

class BoardSizeSelect(QComboBox):
    def __init__(self, parent, type_data):
        super().__init__()
        self.type_data = type_data
        self.parent = parent
    def set_type(self, type):
        while self.count() > 0:
            self.removeItem(0)
        self.addItems(map(str, self.type_data[type]))
        self.activated.connect(lambda size: self.parent.update_size(self.currentText()))

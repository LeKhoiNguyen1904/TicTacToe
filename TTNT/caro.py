import tkinter as tk
from tkinter import messagebox, simpledialog
import time
import random

BOARD_SIZE = 8
CELL_SIZE = 60
PADDING = 20
WINDOW_SIZE = BOARD_SIZE * CELL_SIZE + PADDING * 2

class ChessGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Cờ Vua Python với AI (Tối ưu hóa)")
        
        # Khởi tạo trạng thái game
        self.board = self.initialize_board()
        self.current_player = 'white'
        self.selected_piece = None
        self.valid_moves = []
        self.game_over = False
        self.difficulty = tk.StringVar(value="Trung bình")
        self.move_history = []
        
        # Bảng điểm cho các quân cờ (theo chuẩn cờ vua)
        self.piece_values = {
            'p': 100, 'n': 320, 'b': 330, 'r': 500, 'q': 900, 'k': 20000
        }
        
        # Bảng điểm vị trí cho các quân cờ (positional scoring)
        self.pawn_position_scores = [
            [0,  0,  0,  0,  0,  0,  0,  0],
            [50, 50, 50, 50, 50, 50, 50, 50],
            [10, 10, 20, 30, 30, 20, 10, 10],
            [5,  5, 10, 25, 25, 10,  5,  5],
            [0,  0,  0, 20, 20,  0,  0,  0],
            [5, -5,-10,  0,  0,-10, -5,  5],
            [5, 10, 10,-20,-20, 10, 10,  5],
            [0,  0,  0,  0,  0,  0,  0,  0]
        ]
        
        self.knight_position_scores = [
            [-50,-40,-30,-30,-30,-30,-40,-50],
            [-40,-20,  0,  0,  0,  0,-20,-40],
            [-30,  0, 10, 15, 15, 10,  0,-30],
            [-30,  5, 15, 20, 20, 15,  5,-30],
            [-30,  0, 15, 20, 20, 15,  0,-30],
            [-30,  5, 10, 15, 15, 10,  5,-30],
            [-40,-20,  0,  5,  5,  0,-20,-40],
            [-50,-40,-30,-30,-30,-30,-40,-50]
        ]
        
        self.bishop_position_scores = [
            [-20,-10,-10,-10,-10,-10,-10,-20],
            [-10,  0,  0,  0,  0,  0,  0,-10],
            [-10,  0,  5, 10, 10,  5,  0,-10],
            [-10,  5,  5, 10, 10,  5,  5,-10],
            [-10,  0, 10, 10, 10, 10,  0,-10],
            [-10, 10, 10, 10, 10, 10, 10,-10],
            [-10,  5,  0,  0,  0,  0,  5,-10],
            [-20,-10,-10,-10,-10,-10,-10,-20]
        ]
        
        self.rook_position_scores = [
            [0,  0,  0,  0,  0,  0,  0,  0],
            [5, 10, 10, 10, 10, 10, 10,  5],
            [-5,  0,  0,  0,  0,  0,  0, -5],
            [-5,  0,  0,  0,  0,  0,  0, -5],
            [-5,  0,  0,  0,  0,  0,  0, -5],
            [-5,  0,  0,  0,  0,  0,  0, -5],
            [-5,  0,  0,  0,  0,  0,  0, -5],
            [0,  0,  0,  5,  5,  0,  0,  0]
        ]
        
        self.queen_position_scores = [
            [-20,-10,-10, -5, -5,-10,-10,-20],
            [-10,  0,  0,  0,  0,  0,  0,-10],
            [-10,  0,  5,  5,  5,  5,  0,-10],
            [-5,  0,  5,  5,  5,  5,  0, -5],
            [0,  0,  5,  5,  5,  5,  0, -5],
            [-10,  5,  5,  5,  5,  5,  0,-10],
            [-10,  0,  5,  0,  0,  0,  0,-10],
            [-20,-10,-10, -5, -5,-10,-10,-20]
        ]
        
        self.king_position_scores = [
            [-30,-40,-40,-50,-50,-40,-40,-30],
            [-30,-40,-40,-50,-50,-40,-40,-30],
            [-30,-40,-40,-50,-50,-40,-40,-30],
            [-30,-40,-40,-50,-50,-40,-40,-30],
            [-20,-30,-30,-40,-40,-30,-30,-20],
            [-10,-20,-20,-20,-20,-20,-20,-10],
            [20, 20,  0,  0,  0,  0, 20, 20],
            [20, 30, 10,  0,  0, 10, 30, 20]
        ]

        # Tạo giao diện
        self.create_gui()
        self.draw_board()
        
        # Biến cho AI
        self.ai_thinking = False
        self.ai_player = 'black'
        self.nodes_evaluated = 0

    def initialize_board(self):
        board = [['' for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        
        # Sắp xếp quân đen
        board[0] = ['br', 'bn', 'bb', 'bq', 'bk', 'bb', 'bn', 'br']
        board[1] = ['bp' for _ in range(BOARD_SIZE)]
        
        # Sắp xếp quân trắng
        board[6] = ['wp' for _ in range(BOARD_SIZE)]
        board[7] = ['wr', 'wn', 'wb', 'wq', 'wk', 'wb', 'wn', 'wr']
        
        return board

    def create_gui(self):
        main_frame = tk.Frame(self.root)
        main_frame.pack(padx=10, pady=10)
        
        self.canvas = tk.Canvas(main_frame, width=WINDOW_SIZE, height=WINDOW_SIZE, 
                               bg="#f0d9b5", highlightthickness=0)
        self.canvas.grid(row=0, column=0, padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.click)
        
        control_frame = tk.Frame(main_frame)
        control_frame.grid(row=0, column=1, sticky="n", padx=10)
        
        tk.Label(control_frame, text="♔ CỜ VUA AI ♚", font=("Arial", 16, "bold")).pack(pady=10)
        
        tk.Label(control_frame, text="🎯 Độ khó AI", font=("Arial", 12, "bold")).pack(pady=5)
        tk.OptionMenu(control_frame, self.difficulty, "Dễ", "Trung bình", "Khó").pack()
        
        tk.Button(control_frame, text="🔄 Chơi lại", command=self.reset_game, 
                 bg="#b58900", fg="white", font=("Arial", 10)).pack(pady=10)
        
        tk.Button(control_frame, text="↩️ Đi lại", command=self.undo_move, 
                 bg="#dc322f", fg="white", font=("Arial", 10)).pack(pady=5)
        
        self.turn_label = tk.Label(control_frame, text="Lượt: TRẮNG", 
                                  font=("Arial", 12, "bold"), fg="#073642")
        self.turn_label.pack(pady=10)
        
        self.ai_time_label = tk.Label(control_frame, text="", font=("Arial", 10), fg="gray")
        self.ai_time_label.pack(pady=5)
        
        self.nodes_label = tk.Label(control_frame, text="Nodes: 0", font=("Arial", 10), fg="blue")
        self.nodes_label.pack(pady=2)
        
        tk.Label(control_frame, text="📜 Nhật ký ván chơi", font=("Arial", 12, "bold")).pack(pady=(20, 5))
        
        self.log_text = tk.Text(control_frame, height=15, width=30, state="disabled", 
                               bg="#fdf6e3", font=("Arial", 9))
        self.log_text.pack(pady=5)

    def draw_board(self):
        self.canvas.delete("all")
        
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                x1 = PADDING + col * CELL_SIZE
                y1 = PADDING + row * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE
                
                color = "#f0d9b5" if (row + col) % 2 == 0 else "#b58863"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")
                
                piece = self.board[row][col]
                if piece:
                    self.draw_piece(row, col, piece)
        
        if self.selected_piece:
            row, col = self.selected_piece
            x1 = PADDING + col * CELL_SIZE
            y1 = PADDING + row * CELL_SIZE
            x2 = x1 + CELL_SIZE
            y2 = y1 + CELL_SIZE
            self.canvas.create_rectangle(x1, y1, x2, y2, outline="#ff9900", width=3)
            
            for move_row, move_col in self.valid_moves:
                center_x = PADDING + move_col * CELL_SIZE + CELL_SIZE // 2
                center_y = PADDING + move_row * CELL_SIZE + CELL_SIZE // 2
                
                if self.board[move_row][move_col]:
                    self.canvas.create_oval(center_x-15, center_y-15, center_x+15, center_y+15, 
                                          outline="#dc322f", width=3)
                else:
                    self.canvas.create_oval(center_x-5, center_y-5, center_x+5, center_y+5, 
                                          fill="#268bd2", outline="")

    def draw_piece(self, row, col, piece):
        x = PADDING + col * CELL_SIZE + CELL_SIZE // 2
        y = PADDING + row * CELL_SIZE + CELL_SIZE // 2
        
        color = "white" if piece[0] == 'w' else "black"
        outline_color = "#666666" if piece[0] == 'w' else "#333333"
        text_color = "black" if piece[0] == 'w' else "white"
        
        self.canvas.create_oval(x-25, y-25, x+25, y+25, fill=color, outline=outline_color, width=2)
        
        piece_type = piece[1]
        symbols = {'p': '♙', 'n': '♘', 'b': '♗', 'r': '♖', 'q': '♕', 'k': '♔'}
        symbol = symbols.get(piece_type, '?')
        
        self.canvas.create_text(x, y, text=symbol, font=("Arial", 20, "bold"), fill=text_color)

    def click(self, event):
        if self.game_over or self.ai_thinking:
            return
            
        col = (event.x - PADDING) // CELL_SIZE
        row = (event.y - PADDING) // CELL_SIZE
        
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            if self.selected_piece is None:
                piece = self.board[row][col]
                if piece and piece[0] == self.current_player[0]:
                    self.selected_piece = (row, col)
                    self.valid_moves = self.get_valid_moves(row, col)
                    self.draw_board()
            else:
                if (row, col) in self.valid_moves:
                    self.make_move(self.selected_piece[0], self.selected_piece[1], row, col)
                    self.selected_piece = None
                    self.valid_moves = []
                    
                    if not self.game_over and self.current_player == self.ai_player:
                        self.ai_thinking = True
                        self.root.after(100, self.ai_move)
                else:
                    piece = self.board[row][col]
                    if piece and piece[0] == self.current_player[0]:
                        self.selected_piece = (row, col)
                        self.valid_moves = self.get_valid_moves(row, col)
                    else:
                        self.selected_piece = None
                        self.valid_moves = []
                    self.draw_board()

    def get_valid_moves(self, row, col):
        piece = self.board[row][col]
        if not piece:
            return []
            
        color = piece[0]
        piece_type = piece[1]
        moves = []
        
        if piece_type == 'p': 
            moves = self.get_pawn_moves(row, col, color)
        elif piece_type == 'r': 
            moves = self.get_rook_moves(row, col, color)
        elif piece_type == 'n': 
            moves = self.get_knight_moves(row, col, color)
        elif piece_type == 'b': 
            moves = self.get_bishop_moves(row, col, color)
        elif piece_type == 'q': 
            moves = self.get_queen_moves(row, col, color)
        elif piece_type == 'k': 
            moves = self.get_king_moves(row, col, color)
            
        valid_moves = []
        for move_row, move_col in moves:
            if not self.would_be_in_check(row, col, move_row, move_col, color):
                valid_moves.append((move_row, move_col))
                
        return valid_moves

    def would_be_in_check(self, from_row, from_col, to_row, to_col, color):
        original_piece = self.board[to_row][to_col]
        moving_piece = self.board[from_row][from_col]
        
        self.board[to_row][to_col] = moving_piece
        self.board[from_row][from_col] = ''
        
        in_check = self.is_check(color)
        
        self.board[from_row][from_col] = moving_piece
        self.board[to_row][to_col] = original_piece
        
        return in_check

    def is_check(self, color):
        king_pos = None
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and piece[0] == color and piece[1] == 'k':
                    king_pos = (row, col)
                    break
            if king_pos:
                break
                
        if not king_pos:
            return False
            
        opponent_color = 'w' if color == 'b' else 'b'
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and piece[0] == opponent_color:
                    moves = self.get_pseudo_legal_moves(row, col)
                    if king_pos in moves:
                        return True
        return False

    def get_pseudo_legal_moves(self, row, col):
        piece = self.board[row][col]
        if not piece:
            return []
            
        color = piece[0]
        piece_type = piece[1]
        
        if piece_type == 'p': 
            return self.get_pawn_moves(row, col, color)
        elif piece_type == 'r': 
            return self.get_rook_moves(row, col, color)
        elif piece_type == 'n': 
            return self.get_knight_moves(row, col, color)
        elif piece_type == 'b': 
            return self.get_bishop_moves(row, col, color)
        elif piece_type == 'q': 
            return self.get_queen_moves(row, col, color)
        elif piece_type == 'k': 
            return self.get_king_moves(row, col, color)
        return []

    def get_pawn_moves(self, row, col, color):
        moves = []
        direction = -1 if color == 'w' else 1
        start_row = 6 if color == 'w' else 1
        
        if 0 <= row + direction < BOARD_SIZE and not self.board[row + direction][col]:
            moves.append((row + direction, col))
            if row == start_row and not self.board[row + 2 * direction][col]:
                moves.append((row + 2 * direction, col))
        
        for dc in [-1, 1]:
            if (0 <= row + direction < BOARD_SIZE and 0 <= col + dc < BOARD_SIZE and
                self.board[row + direction][col + dc] and 
                self.board[row + direction][col + dc][0] != color):
                moves.append((row + direction, col + dc))
        return moves

    def get_rook_moves(self, row, col, color):
        moves = []
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        for dr, dc in directions:
            for i in range(1, BOARD_SIZE):
                r, c = row + dr * i, col + dc * i
                if not (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE):
                    break
                if not self.board[r][c]:
                    moves.append((r, c))
                elif self.board[r][c][0] != color:
                    moves.append((r, c))
                    break
                else:
                    break
        return moves

    def get_knight_moves(self, row, col, color):
        moves = []
        knight_moves = [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]
        for dr, dc in knight_moves:
            r, c = row + dr, col + dc
            if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                if not self.board[r][c] or self.board[r][c][0] != color:
                    moves.append((r, c))
        return moves

    def get_bishop_moves(self, row, col, color):
        moves = []
        directions = [(1,1),(1,-1),(-1,1),(-1,-1)]
        for dr, dc in directions:
            for i in range(1, BOARD_SIZE):
                r, c = row + dr * i, col + dc * i
                if not (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE):
                    break
                if not self.board[r][c]:
                    moves.append((r, c))
                elif self.board[r][c][0] != color:
                    moves.append((r, c))
                    break
                else:
                    break
        return moves

    def get_queen_moves(self, row, col, color):
        return self.get_rook_moves(row, col, color) + self.get_bishop_moves(row, col, color)

    def get_king_moves(self, row, col, color):
        moves = []
        king_moves = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
        for dr, dc in king_moves:
            r, c = row + dr, col + dc
            if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                if not self.board[r][c] or self.board[r][c][0] != color:
                    moves.append((r, c))
        return moves

    def make_move(self, from_row, from_col, to_row, to_col):
        piece = self.board[from_row][from_col]
        captured_piece = self.board[to_row][to_col]
        
        if piece[1] == 'p':
            promotion_row = 0 if piece[0] == 'w' else 7
            if to_row == promotion_row:
                piece = self.promote_pawn(piece)
        
        self.board[to_row][to_col] = piece
        self.board[from_row][from_col] = ''
        
        move_notation = self.get_move_notation(from_row, from_col, to_row, to_col, captured_piece)
        self.move_history.append((from_row, from_col, to_row, to_col, piece, captured_piece))
        
        player_name = "TRẮNG" if self.current_player == 'white' else "ĐEN"
        self.log(f"{player_name}: {move_notation}")
        
        if captured_piece and captured_piece[1] == 'k':
            self.end_game(f"{self.current_player.capitalize()} thắng!")
            return
            
        if self.is_checkmate(self.get_opponent_color()):
            self.end_game(f"{self.current_player.capitalize()} thắng bằng chiếu bí!")
            return
            
        if self.is_check(self.get_opponent_color()):
            self.log("⚠️ CHIẾU TƯỚNG!")
        
        self.current_player = self.get_opponent_color()
        self.update_turn_display()
        self.draw_board()

    def promote_pawn(self, pawn_piece):
        choice = simpledialog.askstring("Phong cấp Tốt", "Chọn quân phong cấp:\nQ-Hậu, R-Xe, B-Tượng, N-Mã", initialvalue="Q")
        if choice and choice.upper() in ['Q', 'R', 'B', 'N']:
            piece_map = {'Q': 'q', 'R': 'r', 'B': 'b', 'N': 'n'}
            new_piece = pawn_piece[0] + piece_map[choice.upper()]
            self.log(f"♛ Tốt phong cấp thành {self.get_piece_name(new_piece)}")
            return new_piece
        return pawn_piece[0] + 'q'

    def get_piece_name(self, piece):
        names = {'p': 'Tốt', 'n': 'Mã', 'b': 'Tượng', 'r': 'Xe', 'q': 'Hậu', 'k': 'Vua'}
        color = "Trắng" if piece[0] == 'w' else "Đen"
        return f"{color} {names[piece[1]]}"

    def get_move_notation(self, from_row, from_col, to_row, to_col, captured_piece):
        piece_type = self.board[to_row][to_col][1].upper()
        files = 'abcdefgh'
        ranks = '87654321'
        from_square = f"{files[from_col]}{ranks[from_row]}"
        to_square = f"{files[to_col]}{ranks[to_row]}"
        
        if captured_piece:
            return f"{piece_type}{from_square}x{to_square}"
        return f"{piece_type}{from_square}-{to_square}"

    def get_opponent_color(self):
        return 'black' if self.current_player == 'white' else 'white'

    def is_checkmate(self, color):
        if not self.is_check(color):
            return False
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and piece[0] == color[0]:
                    if self.get_valid_moves(row, col):
                        return False
        return True

    def ai_move(self):
        start_time = time.time()
        self.nodes_evaluated = 0
        
        self.ai_time_label.config(text="🤖 AI đang suy nghĩ...")
        self.root.update()
        
        depth_map = {"Dễ": 2, "Trung bình": 3, "Khó": 4}
        depth = depth_map.get(self.difficulty.get(), 3)
        
        best_move = self.get_best_move(depth)
        
        end_time = time.time()
        thinking_time = end_time - start_time
        
        if best_move:
            from_row, from_col, to_row, to_col = best_move
            self.make_move(from_row, from_col, to_row, to_col)
            self.ai_time_label.config(text=f"🤖 {thinking_time:.2f}s")
            self.nodes_label.config(text=f"Nodes: {self.nodes_evaluated}")
        else:
            self.end_game(f"{self.get_opponent_color().capitalize()} thắng!")
            
        self.ai_thinking = False

    def get_best_move(self, depth):
        best_score = float('-inf')
        best_moves = []
        
        all_moves = self.get_all_valid_moves(self.ai_player)
        if not all_moves:
            return None
            
        # Sắp xếp nước đi theo điểm heuristic để cải thiện alpha-beta pruning
        all_moves.sort(key=lambda move: self.get_move_priority(move), reverse=True)
        
        alpha = float('-inf')
        beta = float('inf')
        
        for move in all_moves:
            from_row, from_col, to_row, to_col = move
            
            piece = self.board[from_row][from_col]
            captured_piece = self.board[to_row][to_col]
            
            self.board[to_row][to_col] = piece
            self.board[from_row][from_col] = ''
            
            score = self.minimax(depth - 1, alpha, beta, False)
            
            self.board[from_row][from_col] = piece
            self.board[to_row][to_col] = captured_piece
            
            if score > best_score:
                best_score = score
                best_moves = [move]
            elif score == best_score:
                best_moves.append(move)
                
            alpha = max(alpha, best_score)
            if beta <= alpha:
                break
                
        return random.choice(best_moves) if best_moves else None

    def get_move_priority(self, move):
        from_row, from_col, to_row, to_col = move
        piece = self.board[from_row][from_col]
        captured_piece = self.board[to_row][to_col]
        
        priority = 0
        
        # Ưu tiên ăn quân (MVV-LVA: Most Valuable Victim - Least Valuable Aggressor)
        if captured_piece:
            victim_value = self.piece_values.get(captured_piece[1], 0)
            aggressor_value = self.piece_values.get(piece[1], 0)
            priority += victim_value * 10 - aggressor_value
        
        # Ưu tiên di chuyển đến vị trí tốt
        if piece[0] == 'b':  # Quân đen (AI)
            position_score = self.get_position_score(piece, to_row, to_col)
            priority += position_score
        
        # Ưu tiên phát triển quân ở đầu game
        if len(self.move_history) < 10:
            if piece[1] in ['n', 'b']:
                priority += 20
            # Ưu tiên nhập thành
            if piece[1] == 'k' and from_col == 4 and abs(to_col - from_col) == 2:
                priority += 50
        
        return priority

    def get_position_score(self, piece, row, col):
        piece_type = piece[1]
        if piece[0] == 'b':  # Đảo ngược bảng điểm cho quân đen
            row = 7 - row
        
        if piece_type == 'p':
            return self.pawn_position_scores[row][col]
        elif piece_type == 'n':
            return self.knight_position_scores[row][col]
        elif piece_type == 'b':
            return self.bishop_position_scores[row][col]
        elif piece_type == 'r':
            return self.rook_position_scores[row][col]
        elif piece_type == 'q':
            return self.queen_position_scores[row][col]
        elif piece_type == 'k':
            return self.king_position_scores[row][col]
        return 0

    def minimax(self, depth, alpha, beta, maximizing_player):
        self.nodes_evaluated += 1
        
        if depth == 0:
            return self.quiescence_search(alpha, beta, maximizing_player)
        
        if maximizing_player:
            max_eval = float('-inf')
            moves = self.get_all_valid_moves(self.ai_player)
            
            if not moves:
                if self.is_check(self.ai_player):
                    return -100000  # Chiếu bí
                return 0  # Hòa
            
            moves.sort(key=lambda move: self.get_move_priority(move), reverse=True)
            
            for move in moves:
                from_row, from_col, to_row, to_col = move
                
                piece = self.board[from_row][from_col]
                captured_piece = self.board[to_row][to_col]
                
                self.board[to_row][to_col] = piece
                self.board[from_row][from_col] = ''
                
                eval = self.minimax(depth - 1, alpha, beta, False)
                
                self.board[from_row][from_col] = piece
                self.board[to_row][to_col] = captured_piece
                
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                
                if beta <= alpha:
                    break
                    
            return max_eval
        else:
            min_eval = float('inf')
            moves = self.get_all_valid_moves(self.get_opponent_color())
            
            if not moves:
                if self.is_check(self.get_opponent_color()):
                    return 100000  # Chiếu bí
                return 0  # Hòa
            
            moves.sort(key=lambda move: self.get_move_priority(move), reverse=True)
            
            for move in moves:
                from_row, from_col, to_row, to_col = move
                
                piece = self.board[from_row][from_col]
                captured_piece = self.board[to_row][to_col]
                
                self.board[to_row][to_col] = piece
                self.board[from_row][from_col] = ''
                
                eval = self.minimax(depth - 1, alpha, beta, True)
                
                self.board[from_row][from_col] = piece
                self.board[to_row][to_col] = captured_piece
                
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                
                if beta <= alpha:
                    break
                    
            return min_eval

    def quiescence_search(self, alpha, beta, maximizing_player):
        """Tìm kiếm tĩnh - chỉ xem xét các nước đi ăn quân"""
        stand_pat = self.evaluate_board()
        
        if maximizing_player:
            if stand_pat >= beta:
                return beta
            alpha = max(alpha, stand_pat)
            
            moves = self.get_all_capture_moves(self.ai_player)
            moves.sort(key=lambda move: self.get_move_priority(move), reverse=True)
            
            for move in moves:
                from_row, from_col, to_row, to_col = move
                
                piece = self.board[from_row][from_col]
                captured_piece = self.board[to_row][to_col]
                
                self.board[to_row][to_col] = piece
                self.board[from_row][from_col] = ''
                
                score = self.quiescence_search(alpha, beta, False)
                
                self.board[from_row][from_col] = piece
                self.board[to_row][to_col] = captured_piece
                
                if score >= beta:
                    return beta
                alpha = max(alpha, score)
                
            return alpha
        else:
            if stand_pat <= alpha:
                return alpha
            beta = min(beta, stand_pat)
            
            moves = self.get_all_capture_moves(self.get_opponent_color())
            moves.sort(key=lambda move: self.get_move_priority(move), reverse=True)
            
            for move in moves:
                from_row, from_col, to_row, to_col = move
                
                piece = self.board[from_row][from_col]
                captured_piece = self.board[to_row][to_col]
                
                self.board[to_row][to_col] = piece
                self.board[from_row][from_col] = ''
                
                score = self.quiescence_search(alpha, beta, True)
                
                self.board[from_row][from_col] = piece
                self.board[to_row][to_col] = captured_piece
                
                if score <= alpha:
                    return alpha
                beta = min(beta, score)
                
            return beta

    def get_all_capture_moves(self, color):
        capture_moves = []
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and piece[0] == color[0]:
                    moves = self.get_pseudo_legal_moves(row, col)
                    for move_row, move_col in moves:
                        if self.board[move_row][move_col] and self.board[move_row][move_col][0] != color[0]:
                            if not self.would_be_in_check(row, col, move_row, move_col, color[0]):
                                capture_moves.append((row, col, move_row, move_col))
        return capture_moves

    def get_all_valid_moves(self, color):
        moves = []
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and piece[0] == color[0]:
                    valid_moves = self.get_valid_moves(row, col)
                    for move_row, move_col in valid_moves:
                        moves.append((row, col, move_row, move_col))
        return moves

    def evaluate_board(self):
        """Hàm đánh giá bàn cờ với heuristic tối ưu"""
        score = 0
        
        # Đánh giá vật chất
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece:
                    value = self.piece_values.get(piece[1], 0)
                    position_score = self.get_position_score(piece, row, col)
                    
                    if piece[0] == 'w':
                        score += value + position_score
                    else:
                        score -= value + position_score
        
        # Đánh giá thế trận
        score += self.evaluate_position()
        
        return score

    def evaluate_position(self):
        """Đánh giá các yếu tố chiến thuật"""
        score = 0
        
        # Đánh giá khả năng di chuyển
        white_mobility = len(self.get_all_valid_moves('white'))
        black_mobility = len(self.get_all_valid_moves('black'))
        score += (white_mobility - black_mobility) * 0.5
        
        # Đánh giá cặp tượng
        white_bishops = 0
        black_bishops = 0
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and piece[1] == 'b':
                    if piece[0] == 'w':
                        white_bishops += 1
                    else:
                        black_bishops += 1
        
        if white_bishops >= 2:
            score += 30
        if black_bishops >= 2:
            score -= 30
        
        # Đánh giá vua an toàn
        score += self.evaluate_king_safety()
        
        return score

    def evaluate_king_safety(self):
        """Đánh giá an toàn của vua"""
        score = 0
        
        # Tìm vị trí vua
        white_king_pos = None
        black_king_pos = None
        
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and piece[1] == 'k':
                    if piece[0] == 'w':
                        white_king_pos = (row, col)
                    else:
                        black_king_pos = (row, col)
        
        # Phạt nếu vua ở trung tâm trong giai đoạn đầu
        if white_king_pos and white_king_pos[0] >= 4:
            score -= 20
        if black_king_pos and black_king_pos[0] <= 3:
            score += 20
            
        return score

    def update_turn_display(self):
        player_text = "TRẮNG" if self.current_player == 'white' else "ĐEN"
        color = "#073642" if self.current_player == 'white' else "#dc322f"
        self.turn_label.config(text=f"Lượt: {player_text}", fg=color)

    def log(self, message):
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")

    def reset_game(self):
        self.board = self.initialize_board()
        self.current_player = 'white'
        self.selected_piece = None
        self.valid_moves = []
        self.game_over = False
        self.move_history = []
        self.ai_thinking = False
        
        self.draw_board()
        self.update_turn_display()
        self.ai_time_label.config(text="")
        self.nodes_label.config(text="Nodes: 0")
        
        self.log_text.config(state="normal")
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state="disabled")
        
        self.log("🔄 Trò chơi mới bắt đầu!")
        self.log("TRẮNG đi trước")

    def undo_move(self):
        if len(self.move_history) < 1:
            self.log("⚠️ Không có nước đi để hoàn tác")
            return
            
        from_row, from_col, to_row, to_col, piece, captured_piece = self.move_history.pop()
        
        self.board[from_row][from_col] = piece
        self.board[to_row][to_col] = captured_piece
        
        self.current_player = self.get_opponent_color()
        self.update_turn_display()
        
        self.draw_board()
        self.log(f"↩️ Đã hoàn tác nước đi")

    def end_game(self, message):
        self.game_over = True
        self.log(f"🎉 {message}")
        messagebox.showinfo("Kết thúc game", message)

if __name__ == "__main__":
    root = tk.Tk()
    game = ChessGame(root)
    root.mainloop()
import pygame
import sys

pygame.init()

WINDOW_WIDTH = 900
WINDOW_HEIGHT = 650
BOARD_SIZE = 8
CELL_SIZE = 60
BOARD_OFFSET_X = (WINDOW_WIDTH - CELL_SIZE * BOARD_SIZE) // 2
BOARD_OFFSET_Y = (WINDOW_HEIGHT - CELL_SIZE * BOARD_SIZE) // 2 - 30

COLOR_BOARD_LIGHT = (240, 217, 181)
COLOR_BOARD_DARK = (181, 136, 99)
COLOR_HIGHLIGHT = (186, 202, 68)
COLOR_POSSIBLE = (0, 255, 0, 128)
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
COLOR_TEXT = (50, 50, 50)
COLOR_BUTTON = (100, 100, 200)
COLOR_BUTTON_HOVER = (150, 150, 250)

EMPTY = 0
WHITE_MAN = 1
WHITE_KING = 2
BLACK_MAN = -1
BLACK_KING = -2

DIRECTIONS = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 24)

class CheckersGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Русские шашки")
        self.clock = pygame.time.Clock()
        self.mode = None
        self.running = True
        self.show_menu()

    def show_menu(self):
        menu_active = True
        while menu_active:
            self.screen.fill((50, 50, 50))
            title = font.render("Русские шашки", True, COLOR_WHITE)
            title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 100))
            self.screen.blit(title, title_rect)

            forced_rect = pygame.Rect(WINDOW_WIDTH // 2 - 150, 250, 300, 60)
            optional_rect = pygame.Rect(WINDOW_WIDTH // 2 - 150, 350, 300, 60)

            mouse_pos = pygame.mouse.get_pos()
            mouse_clicked = False
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    menu_active = False
                    return
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_clicked = True

            color_forced = COLOR_BUTTON_HOVER if forced_rect.collidepoint(mouse_pos) else COLOR_BUTTON
            color_optional = COLOR_BUTTON_HOVER if optional_rect.collidepoint(mouse_pos) else COLOR_BUTTON
            pygame.draw.rect(self.screen, color_forced, forced_rect, border_radius=10)
            pygame.draw.rect(self.screen, color_optional, optional_rect, border_radius=10)

            forced_text = font.render("С обязательным взятием", True, COLOR_WHITE)
            optional_text = font.render("Без обязательного взятия", True, COLOR_WHITE)
            self.screen.blit(forced_text, forced_text.get_rect(center=forced_rect.center))
            self.screen.blit(optional_text, optional_text.get_rect(center=optional_rect.center))

            if mouse_clicked:
                if forced_rect.collidepoint(mouse_pos):
                    self.mode = "forced"
                    menu_active = False
                elif optional_rect.collidepoint(mouse_pos):
                    self.mode = "optional"
                    menu_active = False

            pygame.display.flip()
            self.clock.tick(60)

        self.reset_game()

    def reset_game(self):
        self.board = [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        for row in range(5, 8):
            for col in range(BOARD_SIZE):
                if (row + col) % 2 == 1:
                    self.board[row][col] = WHITE_MAN
        for row in range(3):
            for col in range(BOARD_SIZE):
                if (row + col) % 2 == 1:
                    self.board[row][col] = BLACK_MAN

        self.current_player = WHITE_MAN
        self.selected_piece = None
        self.possible_moves = []
        self.game_over = False
        self.winner = None

        self.white_captured = 0
        self.black_captured = 0
        self.moves_without_capture = 0
        self.max_moves_without_capture = 60

        self.draw_button_rect = pygame.Rect(WINDOW_WIDTH - 150, 10, 120, 40)

        self.update_possible_moves()

    def is_valid_cell(self, row, col):
        return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE

    def get_player_pieces(self, player):
        pieces = []
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c] != EMPTY and (self.board[r][c] > 0) == (player > 0):
                    pieces.append((r, c))
        return pieces

    def get_captures_from(self, row, col):
        piece = self.board[row][col]
        if piece == EMPTY:
            return []
        player = WHITE_MAN if piece > 0 else BLACK_MAN
        is_king = abs(piece) == 2
        captures = []

        for dr, dc in DIRECTIONS:
            if not is_king:
                r, c = row + dr, col + dc
                if self.is_valid_cell(r, c):
                    if self.board[r][c] != EMPTY and (self.board[r][c] > 0) != (player > 0):
                        nr, nc = r + dr, c + dc
                        if self.is_valid_cell(nr, nc) and self.board[nr][nc] == EMPTY:
                            captures.append((nr, nc, (r, c)))
            else:
                r, c = row + dr, col + dc
                while self.is_valid_cell(r, c):
                    if self.board[r][c] != EMPTY:
                        if (self.board[r][c] > 0) != (player > 0):
                            nr, nc = r + dr, c + dc
                            if self.is_valid_cell(nr, nc) and self.board[nr][nc] == EMPTY:
                                captures.append((nr, nc, (r, c)))
                        break
                    r += dr
                    c += dc
        return captures

    def get_moves_from(self, row, col):
        piece = self.board[row][col]
        if piece == EMPTY:
            return []
        player = WHITE_MAN if piece > 0 else BLACK_MAN
        is_king = abs(piece) == 2
        moves = []

        if is_king:
            for dr, dc in DIRECTIONS:
                r, c = row + dr, col + dc
                while self.is_valid_cell(r, c) and self.board[r][c] == EMPTY:
                    moves.append((r, c))
                    r += dr
                    c += dc
        else:
            # Для простых шашек: белые ходят вверх (-1 по ряду), чёрные вниз (+1)
            forward = -1 if player == WHITE_MAN else 1
            for dc in (-1, 1):
                nr = row + forward
                nc = col + dc
                if self.is_valid_cell(nr, nc) and self.board[nr][nc] == EMPTY:
                    moves.append((nr, nc))
        return moves

    def get_all_captures_for_player(self, player):
        captures = []
        pieces = self.get_player_pieces(player)
        for r, c in pieces:
            caps = self.get_captures_from(r, c)
            for to_r, to_c, cap in caps:
                captures.append((r, c, to_r, to_c, cap))
        return captures

    def get_all_moves_for_player(self, player):
        moves = []
        pieces = self.get_player_pieces(player)
        for r, c in pieces:
            mvs = self.get_moves_from(r, c)
            for to_r, to_c in mvs:
                moves.append((r, c, to_r, to_c))
        return moves

    def has_any_move(self, player):
        if self.get_all_captures_for_player(player):
            return True
        if self.get_all_moves_for_player(player):
            return True
        return False

    def update_possible_moves(self):
        if self.selected_piece is None:
            self.possible_moves = []
            return
        r, c = self.selected_piece
        piece = self.board[r][c]
        if piece == EMPTY or (piece > 0) != (self.current_player > 0):
            self.selected_piece = None
            self.possible_moves = []
            return

        all_captures = self.get_all_captures_for_player(self.current_player)
        captures_from_here = [(to_r, to_c) for fr, fc, to_r, to_c, cap in all_captures if fr == r and fc == c]

        if self.mode == "forced":
            if all_captures:
                self.possible_moves = captures_from_here
            else:
                self.possible_moves = self.get_moves_from(r, c)
        else:
            self.possible_moves = captures_from_here + self.get_moves_from(r, c)

    def try_move(self, to_r, to_c):
        if self.selected_piece is None or (to_r, to_c) not in self.possible_moves:
            return False

        fr, fc = self.selected_piece
        piece = self.board[fr][fc]
        is_capture = abs(fr - to_r) > 1 or abs(fc - to_c) > 1

        captured_piece = None
        captured_pos = None
        if is_capture:
            all_captures = self.get_all_captures_for_player(self.current_player)
            for (cfr, cfc, cto_r, cto_c, cap) in all_captures:
                if cfr == fr and cfc == fc and cto_r == to_r and cto_c == to_c:
                    captured_pos = cap
                    captured_piece = self.board[cap[0]][cap[1]]
                    break
            if captured_pos is None:
                return False

        self._apply_move(fr, fc, to_r, to_c, captured_pos)

        if captured_piece is not None:
            if self.current_player > 0:
                self.white_captured += 1
            else:
                self.black_captured += 1

        if captured_piece is not None:
            self.moves_without_capture = 0
        else:
            self.moves_without_capture += 1

        if self.moves_without_capture >= self.max_moves_without_capture:
            self.game_over = True
            self.winner = None
            return True

        if captured_piece is not None:
            next_captures = self.get_captures_from(to_r, to_c)
            if next_captures:
                self.selected_piece = (to_r, to_c)
                self.possible_moves = [(nr, nc) for nr, nc, _ in next_captures]
                return True

        self.selected_piece = None
        self.possible_moves = []
        self.switch_player()
        return True

    def _apply_move(self, fr, fc, to_r, to_c, captured=None):
        piece = self.board[fr][fc]
        self.board[fr][fc] = EMPTY
        self.board[to_r][to_c] = piece
        if captured:
            cr, cc = captured
            self.board[cr][cc] = EMPTY

        if piece == WHITE_MAN and to_r == 0:
            self.board[to_r][to_c] = WHITE_KING
        elif piece == BLACK_MAN and to_r == 7:
            self.board[to_r][to_c] = BLACK_KING

    def switch_player(self):
        self.current_player = -self.current_player
        if not self.has_any_move(self.current_player):
            self.game_over = True
            self.winner = -self.current_player

    def handle_draw_button(self, pos):
        if self.draw_button_rect.collidepoint(pos):
            self.game_over = True
            self.winner = None

    def draw_board(self):
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                x = BOARD_OFFSET_X + col * CELL_SIZE
                y = BOARD_OFFSET_Y + row * CELL_SIZE
                color = COLOR_BOARD_LIGHT if (row + col) % 2 == 0 else COLOR_BOARD_DARK
                pygame.draw.rect(self.screen, color, (x, y, CELL_SIZE, CELL_SIZE))

        if self.selected_piece:
            r, c = self.selected_piece
            x = BOARD_OFFSET_X + c * CELL_SIZE
            y = BOARD_OFFSET_Y + r * CELL_SIZE
            pygame.draw.rect(self.screen, COLOR_HIGHLIGHT, (x, y, CELL_SIZE, CELL_SIZE), 3)

        for r, c in self.possible_moves:
            x = BOARD_OFFSET_X + c * CELL_SIZE
            y = BOARD_OFFSET_Y + r * CELL_SIZE
            s = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
            s.fill(COLOR_POSSIBLE)
            self.screen.blit(s, (x, y))

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece == EMPTY:
                    continue
                x = BOARD_OFFSET_X + col * CELL_SIZE + CELL_SIZE // 2
                y = BOARD_OFFSET_Y + row * CELL_SIZE + CELL_SIZE // 2
                color = COLOR_WHITE if piece > 0 else COLOR_BLACK
                if abs(piece) == 1:
                    pygame.draw.circle(self.screen, color, (x, y), CELL_SIZE // 2 - 5)
                    pygame.draw.circle(self.screen, COLOR_BLACK, (x, y), CELL_SIZE // 2 - 5, 2)
                else:
                    pygame.draw.circle(self.screen, color, (x, y), CELL_SIZE // 2 - 5)
                    pygame.draw.circle(self.screen, COLOR_BLACK, (x, y), CELL_SIZE // 2 - 5, 2)
                    crown_points = [
                        (x - 10, y - 5), (x - 5, y - 12), (x, y - 5),
                        (x + 5, y - 12), (x + 10, y - 5)
                    ]
                    pygame.draw.polygon(self.screen, (255, 215, 0), crown_points)

        white_text = small_font.render(f"Белые съели: {self.white_captured}", True, COLOR_WHITE)
        black_text = small_font.render(f"Чёрные съели: {self.black_captured}", True, COLOR_BLACK)
        self.screen.blit(white_text, (10, 10))
        self.screen.blit(black_text, (10, 40))

        moves_text = small_font.render(f"Ходов без взятия: {self.moves_without_capture}/{self.max_moves_without_capture}", True, COLOR_TEXT)
        moves_rect = moves_text.get_rect(center=(WINDOW_WIDTH // 2, 20))
        self.screen.blit(moves_text, moves_rect)

        pygame.draw.rect(self.screen, COLOR_BUTTON, self.draw_button_rect, border_radius=5)
        draw_text = small_font.render("Ничья", True, COLOR_WHITE)
        self.screen.blit(draw_text, draw_text.get_rect(center=self.draw_button_rect.center))

        if not self.game_over:
            player_str = "Белые" if self.current_player > 0 else "Чёрные"
            color = COLOR_WHITE if self.current_player > 0 else COLOR_BLACK
            player_text = font.render(f"Ход: {player_str}", True, color)
            player_rect = player_text.get_rect(center=(WINDOW_WIDTH // 2, BOARD_OFFSET_Y + BOARD_SIZE * CELL_SIZE + 30))
            self.screen.blit(player_text, player_rect)

            if self.mode == "forced" and self.get_all_captures_for_player(self.current_player):
                capture_warning = small_font.render("Обязательное взятие!", True, (255, 0, 0))
                warning_rect = capture_warning.get_rect(center=(WINDOW_WIDTH // 2, BOARD_OFFSET_Y + BOARD_SIZE * CELL_SIZE + 60))
                self.screen.blit(capture_warning, warning_rect)

        if self.game_over:
            if self.winner is None:
                result_text = "Ничья!"
            elif self.winner > 0:
                result_text = "Победили белые!"
            else:
                result_text = "Победили чёрные!"
            result_surf = font.render(result_text, True, (255, 0, 0))
            result_rect = result_surf.get_rect(center=(WINDOW_WIDTH // 2, 100))
            self.screen.blit(result_surf, result_rect)
            restart_text = font.render("Нажмите R для новой игры", True, COLOR_TEXT)
            restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, 150))
            self.screen.blit(restart_text, restart_rect)

    def handle_click(self, pos):
        if self.game_over:
            return

        if self.draw_button_rect.collidepoint(pos):
            self.game_over = True
            self.winner = None
            return

        x, y = pos
        if x < BOARD_OFFSET_X or x > BOARD_OFFSET_X + BOARD_SIZE * CELL_SIZE:
            return
        if y < BOARD_OFFSET_Y or y > BOARD_OFFSET_Y + BOARD_SIZE * CELL_SIZE:
            return

        col = (x - BOARD_OFFSET_X) // CELL_SIZE
        row = (y - BOARD_OFFSET_Y) // CELL_SIZE

        if self.selected_piece and (row, col) in self.possible_moves:
            self.try_move(row, col)
        else:
            if self.is_valid_cell(row, col):
                piece = self.board[row][col]
                if piece != EMPTY and (piece > 0) == (self.current_player > 0):
                    self.selected_piece = (row, col)
                    self.update_possible_moves()

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.show_menu()

            self.screen.fill((50, 50, 50))
            self.draw_board()
            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = CheckersGame()
    game.run()
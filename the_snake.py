"""Классическая игра «Змейка» на Pygame.

Управление: стрелки, выход: Escape или закрытие окна.
"""

from random import choice

import pygame

SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
SPEED = 20
CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
ALL_CELLS = tuple(
    (x, y)
    for x in range(0, SCREEN_WIDTH, GRID_SIZE)
    for y in range(0, SCREEN_HEIGHT, GRID_SIZE)
)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 93, 93)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()


class GameObject:
    """Общий объект игрового поля."""

    def __init__(self):
        """Задать начальные позицию и цвет."""
        self.position = CENTER
        self.body_color = None

    def draw(self, screen):
        """Переопределить отрисовку в дочернем классе."""
        pass


class Apple(GameObject):
    """Яблоко, появляющееся на свободной клетке."""

    def __init__(self, occupied=()):
        """Создать яблоко вне занятых клеток."""
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position(occupied)

    def randomize_position(self, occupied=()):
        """Выбрать свободную клетку; при заполнении поля убрать яблоко."""
        occupied = set(occupied)
        free_cells = [cell for cell in ALL_CELLS if cell not in occupied]
        self.position = choice(free_cells) if free_cells else None

    def draw(self, screen):
        """Нарисовать яблоко, если оно находится на поле."""
        if self.position is not None:
            rect = pygame.Rect(*self.position, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Змейка и правила её движения."""

    def __init__(self):
        """Создать змейку, движущуюся вправо."""
        super().__init__()
        self.body_color = SNAKE_COLOR
        self.reset(initial=True)

    def update_direction(self):
        """Применить выбранное направление один раз за игровой шаг."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Переместить голову на клетку с переходом через края поля."""
        x, y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        self.position = new_head

    def draw(self, screen):
        """Нарисовать все сегменты змейки."""
        for position in self.positions:
            rect = pygame.Rect(*position, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

    def get_head_position(self):
        """Вернуть координаты головы."""
        return self.positions[0]

    def reset(self, initial=False):
        """Вернуть змейку в центр; после столкновения выбрать направление."""
        self.length = 1
        self.positions = [CENTER]
        self.position = CENTER
        self.direction = RIGHT if initial else choice(DIRECTIONS)
        self.next_direction = None
        self.last = None


def handle_keys(snake):
    """Обработать выход и один допустимый поворот за шаг.

    Вернуть False при запросе выхода, иначе True.
    """
    keys = {
        pygame.K_UP: UP,
        pygame.K_DOWN: DOWN,
        pygame.K_LEFT: LEFT,
        pygame.K_RIGHT: RIGHT,
    }
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        if event.type != pygame.KEYDOWN:
            continue
        if event.key == pygame.K_ESCAPE:
            return False
        new_direction = keys.get(event.key)
        if new_direction is not None and snake.next_direction is None:
            dx, dy = snake.direction
            if new_direction != (-dx, -dy):
                snake.next_direction = new_direction
    return True


def main():
    """Запустить игровой цикл и освободить ресурсы при выходе."""
    pygame.display.set_caption('Изгиб Питона')
    snake = Snake()
    apple = Apple(snake.positions)

    try:
        running = True
        while running:
            clock.tick(SPEED)
            if not handle_keys(snake):
                break
            snake.update_direction()
            snake.move()
            if snake.get_head_position() in snake.positions[1:]:
                snake.reset()
                if apple.position in snake.positions:
                    apple.randomize_position(snake.positions)
            elif snake.get_head_position() == apple.position:
                # Вернуть удалённый хвост: рост происходит на этом же шаге.
                snake.length += 1
                if snake.last is not None:
                    snake.positions.append(snake.last)
                    snake.last = None
                apple.randomize_position(snake.positions)
                if apple.position is None:
                    # Всё поле занято: игрок победил.
                    pygame.display.set_caption('Изгиб Питона — победа!')
                    running = False
            screen.fill(BOARD_BACKGROUND_COLOR)
            apple.draw(screen)
            snake.draw(screen)
            pygame.display.update()
    finally:
        pygame.quit()


if __name__ == '__main__':
    main()

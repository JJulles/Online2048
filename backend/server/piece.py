class Piece:
    def __init__(self, value:int, x:int, y:int):
        self.value = value
        self.moved = False

        self.abs = x
        self.ord = y

    def get_value(self) -> int:
        return self.value

    # --- Places check ---
    def empty_left(self, grid:list[list[Piece]]) -> bool:
        if self.abs != 0:
            if grid[self.ord][self.abs - 1].value == 0:
                return True
        return False

    def empty_right(self, grid:list[list[Piece]]):
        if self.abs != 3:
            if grid[self.ord][self.abs + 1].value == 0:
                return True
        return False

    def empty_up(self, grid:list[list[Piece]]):
        if self.ord != 0:
            if grid[self.ord-1][self.abs].value == 0:
                return True
        return False

    def empty_down(self, grid:list[list[Piece]]):
        if self.ord != 3:
            if grid[self.ord + 1][self.abs].value == 0:
                return True
        return False

    # --- Movements ---
    def move_left(self, grid:list[list[Piece]]):
        if self.empty_left(grid):
            grid[self.ord][self.abs] = Piece(0, self.abs, self.ord)
            self.abs -= 1
            grid[self.ord][self.abs] = self
        return grid

    def move_right(self, grid:list[list[Piece]]):
        if self.empty_right(grid):
            grid[self.ord][self.abs] = Piece(0, self.abs, self.ord)
            self.abs += 1
            grid[self.ord][self.abs] = self
        return grid

    def move_up(self, grid:list[list[Piece]]):
        if self.empty_up(grid):
            grid[self.ord][self.abs] = Piece(0, self.abs, self.ord)
            self.ord -= 1
            grid[self.ord][self.abs] = self
        return grid

    def move_down(self, grid:list[list[Piece]]):
        if self.empty_down(grid):
            grid[self.ord][self.abs] = Piece(0, self.abs, self.ord)
            self.ord += 1
            grid[self.ord][self.abs] = self
        return grid


t_grid = [[Piece(0, x, y) for x in range(4)] for y in range(4)]
for i in range(len(t_grid)):
    for j in range(len(t_grid)):
        t_grid[i][j] = Piece(0, i, j)

assert not Piece(4, 0, 0).empty_left(t_grid), 'C\'est un non pour le joueur français.'
assert Piece(4, 1, 0).empty_left(t_grid), 'C\'est un non pour le joueur français.'

assert not Piece(4, 3, 0).empty_right(t_grid), 'C\'est un non pour le joueur français.'
assert Piece(4, 2, 0).empty_right(t_grid), 'C\'est un non pour le joueur français.'

assert not Piece(4, 0, 0).empty_up(t_grid), 'C\'est un non pour le joueur français.'
assert Piece(4, 0, 1).empty_up(t_grid), 'C\'est un non pour le joueur français.'

assert not Piece(4, 0, 3).empty_down(t_grid), 'C\'est un non pour le joueur français.'
assert Piece(4, 0, 0).empty_down(t_grid), 'C\'est un non pour le joueur français.'

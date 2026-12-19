import random
from piece import Piece


def same_grid(g1:list[list[Piece]], g2:list[list[Piece]]) -> bool:
    """
    Function comparing two grid based on their values

    :param g1: List[List[Piece]]
    :param g2: List[List[Piece]]
    :return: Boolean
    """
    if len(g1) != len(g2):
        return False
    else:
        for i in range(len(g1)):
            for j in range(len(g1[0])):
                if g1[i][j].value != g2[i][j].value:
                    return False
    return True


def more_moves(grid:list[list[Piece]]) -> bool:
    """
    Function checking if a movement is still available through the grid, based on 2048 movement

    :param grid: List[List[Piece]], grid we want to check
    :return: Boolean
    """
    move = False
    # Horizontal
    for i in range(len(grid)):
        for k in range(len(grid)-1):
            if (grid[i][k].value == grid[i][k+1].value
                    or grid[i][k].value == 0 or grid[i][k+1].value==0):
                move = True

    # Vertical
    for j in range(len(grid[0])):
        for k in range(len(grid[0]) - 1):
            if (grid[k][j].value == grid[k+1][j].value
                    or grid[k][j].value == 0 or grid[k+1][j].value==0):
                move = True
    return move


def full(grid:list[list[Piece]]) -> bool:
    """
    Function checking if the grid is full - no value == 0

    :param grid: List[List[Piece]], grid we want to check
    :return: Boolean
    """
    for i in range(len(grid)):
        for j in range(len(grid[0])):
            if grid[i][j].value == 0:
                return False
    return True


def new_piece(grid:list[list[Piece]]) -> list[list[Piece]]:
    """
    Set a new tile in the game at an empty position of the grid

    :param grid: List[List[Piece]], grid to inspect
    :return: List[List[Piece]]
    """
    if not full(grid):
        r = random.randint(1, 2)
        x, y = random.randint(0, 3), random.randint(0, 3)
        while grid[y][x].value != 0:
            x, y = random.randint(0, 3), random.randint(0, 3)
        value = 2**r # Can be 2 or 4
        grid[y][x] = Piece(value, x, y)

    return grid


class Arcade2048:
    def __init__(self, player_uuid:str):
        #  Create the grid
        self.grid = [[Piece(0, x, y) for x in range(4)] for y in range(4)]
        randomX = random.randint(0, 3)
        randomY = random.randint(0, 3)

        # Random piece to start the game
        self.grid[randomX][randomY].value = 2

        # Init score
        self.score = 0

        self.id = None
        self.player_reference = player_uuid

    def set_uuid(self, new_uuid:str):
        self.id = new_uuid

    def get_id(self) -> int:
        return self.id

    def get_score(self) -> int:
        return self.score

    def get_more_moves(self):
        return more_moves(self.grid)

    def get_credential(self) -> dict:
        """
        Return the player uuid stored as player reference
        :return:
        """
        return {'player_uuid':self.player_reference}

    def get_grid(self) -> list[list[int]]:
        """
        Return the grid used for the game
        Piece variable are translated into integers for the frontend

        :return: list[list[int]], grid transformed
        """
        grid = [[self.grid[y][x].value for x in range(len(self.grid[0]))] for y in range(len(self.grid))]
        return grid

    def won(self) -> bool:
        """
        Check through the whole grid if there is a 2048 piece

        :return: boolean
        """
        for i in range(len(self.grid)):
            for j in range(len(self.grid[0])):
                if self.grid[i][j].value == 2048:
                    return True
        return False

    def reset(self) -> tuple[bool, list[list[int]], int] | tuple[bool, Exception]:
        """
        Reset the game, clear the grid and reset the score

        :return: (true, grid, new score) | (false, exception)
        """
        try:
            self.grid = [[Piece(0, x, y) for x in range(4)] for y in range(4)]
            randomX = random.randint(0, 3)
            randomY = random.randint(0, 3)

            # Random piece to start the game
            self.grid[randomX][randomY].value = 2

            # reset score
            self.score = 0
            return True,self.get_grid(),0
        except Exception as e:
            return False,e

    def move_left(self):
        """
        Move the grid of the game to the left

        In the first place, the code copy the current grid to see if the move has an impact on the grid.
        This part of the code create grid_before_changes and grid_after_changes

        Then the movement to the left is done in grid_after_changes.

        If the two refs are different, then the movement is done, else it is not saved.

        :return: None
        """
        grid_before_changes, grid_after_changes = [], []
        # Filling grid_before_changes and grid_after_changes with the initial grid to compare them later
        for i in range(len(self.grid)):
            t1, t2 = [], []
            for j in range(len(self.grid[0])):
                t1.append(Piece(self.grid[i][j].value, j, i))
                t2.append(Piece(self.grid[i][j].value, j, i))
            grid_before_changes.append(t1)
            grid_after_changes.append(t2)

        # Modification of the grid_after_changes grid
        for k in range(3):
            for i in range(0, len(grid_after_changes)):
                for j in range(0, len(grid_after_changes[0])):
                    # If the current case grid[i][j] is not empty
                    if grid_after_changes[i][j].value != 0:
                        # If this tile is not already at the extreme left
                        if grid_after_changes[i][j].abs == 0:
                            continue
                        # If the tile to its left is empty
                        elif grid_after_changes[i][j].empty_left(grid_after_changes):
                            # Current tile is moved to its left
                            grid_after_changes = grid_after_changes[i][j].move_left(grid_after_changes)
                        # Else
                        else:
                            # If the tile at its left has the same value
                            if grid_after_changes[i][j - 1].value == grid_after_changes[i][j].value:
                                # If both tile have not already moved during this movement
                                if not grid_after_changes[i][j - 1].moved and not grid_after_changes[i][j].moved:
                                    # Score is increased before moving the tile
                                    self.score += grid_after_changes[i][j - 1].value + grid_after_changes[i][j].value
                                    # Tile at the left has now the value of the sum of both tile
                                    grid_after_changes[i][j - 1].value += grid_after_changes[i][j].value
                                    # Current tile is emptied
                                    grid_after_changes[i][j] = Piece(0, j, i)
                                    grid_after_changes[i][j - 1].moved = True

        # If the grid_after_changes contains new movements compared to grid_before_changes, new movements are applied,
        # elsewhere not need to store grid_after_changes
        if not same_grid(grid_before_changes, grid_after_changes):
            self.grid = []
            for i in range(len(grid_after_changes)):
                temp = []
                for j in range(len(grid_after_changes[0])):
                    temp.append(Piece(grid_after_changes[i][j].value, j, i))
                self.grid.append(temp)

            # Add a new tile to play with
            self.grid = new_piece(self.grid)

    def move_right(self):
        """
        Move the grid of the game to the right

        In the first place, the code copy the current grid to see if the move has an impact on the grid.
        This part of the code create grid_before_changes and grid_after_changes

        Then the movement to the right is done in grid_after_changes.

        If the two refs are different, then the movement is done, else it is not saved.

        :return: None
        """
        c1, c2 = [], []
        for i in range(len(self.grid)):
            t1, t2 = [], []
            for j in range(len(self.grid[0])):
                t1.append(Piece(self.grid[i][j].value, j, i))
                t2.append(Piece(self.grid[i][j].value, j, i))
            c1.append(t1)
            c2.append(t2)

        for k in range(3):
            for i in range(len(c2)):
                for j in range(len(c2[0])-1, -1, -1):
                    # Si la case actuelle n'est pas vide
                    if c2[i][j].value != 0:
                        # Si la case actuelle n'est pas déjà tout à droite
                        if c2[i][j].abs == 3:
                            pass
                        # Sinon si la case de droite est vide
                        elif c2[i][j].empty_right(c2):
                            # On déplace à droite
                            c2 = c2[i][j].move_right(c2)
                        # sinon s'il y a déjà une case avec une valeur
                        else:
                            # Si la case de droite a la même valeur que celle actuelle
                            if c2[i][j + 1].value == c2[i][j].value:
                                # Si la case de droite et celle actuelle n'ont pas bougé
                                if not c2[i][j + 1].moved and not c2[i][j].moved:
                                    # On augmente le score avant de bouger les cases
                                    self.score += c2[i][j + 1].value + c2[i][j].value
                                    c2[i][j + 1].value += c2[i][j].value
                                    c2[i][j] = Piece(0, j, i)
                                    c2[i][j + 1].moved = True

        if not same_grid(c1, c2):
            self.grid = []
            for i in range(len(c2)):
                temp = []
                for j in range(len(c2[0])):
                    temp.append(Piece(c2[i][j].value, j, i))
                self.grid.append(temp)
            self.grid = new_piece(self.grid)

    def move_up(self):
        """
        Move the grid of the game to the top

        In the first place, the code copy the current grid to see if the move has an impact on the grid.
        This part of the code create grid_before_changes and grid_after_changes

        Then the movement to the top is done in grid_after_changes.

        If the two refs are different, then the movement is done, else it is not saved.

        :return: None
        """
        c1, c2 = [], []
        for i in range(len(self.grid)):
            t1, t2 = [], []
            for j in range(len(self.grid[0])):
                t1.append(Piece(self.grid[i][j].value, j, i))
                t2.append(Piece(self.grid[i][j].value, j, i))
            c1.append(t1)
            c2.append(t2)

        for k in range(3):
            for i in range(len(c2)):
                for j in range(len(c2[0])):
                    if c2[i][j].value != 0:
                        if c2[i][j].ord == 0:
                            pass
                        elif c2[i][j].empty_up(c2):
                            c2 = c2[i][j].move_up(c2)
                        else:
                            if c2[i - 1][j].value == c2[i][j].value:
                                if not c2[i - 1][j].moved and not c2[i][j].moved:
                                    # On augmente le score avant de bouger les cases
                                    self.score += c2[i - 1][j].value + c2[i][j].value
                                    c2[i - 1][j].value += c2[i][j].value
                                    c2[i][j] = Piece(0, j, i)
                                    c2[i - 1][j].moved = True

        if not same_grid(c1, c2):
            self.grid = []
            for i in range(len(c2)):
                temp = []
                for j in range(len(c2[0])):
                    temp.append(Piece(c2[i][j].value, j, i))
                self.grid.append(temp)
            self.grid = new_piece(self.grid)

    def move_down(self):
        """
        Move the grid of the game to the bottom

        In the first place, the code copy the current grid to see if the move has an impact on the grid.
        This part of the code create grid_before_changes and grid_after_changes

        Then the movement to the bottom is done in grid_after_changes.

        If the two refs are different, then the movement is done, else it is not saved.

        :return: None
        """
        c1, c2 = [], []
        for i in range(len(self.grid)):
            t1, t2 = [], []
            for j in range(len(self.grid[0])):
                t1.append(Piece(self.grid[i][j].value, j, i))
                t2.append(Piece(self.grid[i][j].value, j, i))
            c1.append(t1)
            c2.append(t2)

        for k in range(3):
            for i in range(len(c2)-1, -1, -1):
                for j in range(len(c2[0])-1, -1, -1):
                    if c2[i][j].value != 0:
                        if c2[i][j].ord == 3:
                            pass
                        elif c2[i][j].empty_down(c2):
                            c2 = c2[i][j].move_down(c2)
                        else:
                            if c2[i + 1][j].value == c2[i][j].value:
                                if not c2[i + 1][j].moved and not c2[i][j].moved:
                                    self.score += c2[i + 1][j].value + c2[i][j].value
                                    c2[i + 1][j].value += c2[i][j].value
                                    c2[i][j] = Piece(0, j, i)
                                    c2[i + 1][j].moved = True

        if not same_grid(c1, c2):
            self.grid = []
            for i in range(len(c2)):
                temp = []
                for j in range(len(c2[0])):
                    temp.append(Piece(c2[i][j].value, j, i))
                self.grid.append(temp)

            self.grid = new_piece(self.grid)

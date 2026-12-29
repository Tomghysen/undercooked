from display import AbstractGrid, DisplayException

# FoodType Constants
FOOD = "F"
BREAD = "B"
HAM = "H"
SANDWICH = "S"
DOUBLE = "D"

# Tile Constants
TILE = "T"
TIMED = "I"
FLOOR = " "
WALL = "W"
SPAWNER = "E"
COMBINER = "C"
PATRON = "A"

# Player Constants
PLAYER = "P"

# Controller Constants
WIN_MSG = "You Win!"
LOSE_MSG = "You Lose..."
CMD_PROMPT = "Please Enter Action: "
INVALID_MSG = "\nInvalid Action!"
NO_FILE_MESSAGE = "File does not exist!"

UP = "w"
LEFT = "a"
DOWN = "s"
RIGHT = "d"
WAIT = "x"
QUIT = "q"
INTERACT = "e"
LOAD = "load"
SAVE = "save"

# Display Constants
DISPLAY_WIDTH = 80
PLAYER_TEMPLATE = [
    " O ",
    "/|\\",
    "/ \\",
]
WALL_DISPLAY = [
    "+-+",
    "| |",
    "+-+",
]
SPAWNER_TEMPLATE = ["","="]
COMBINER_TEMPLATE = ["","+"]
PATRON_ORDER = "->"
PATRON_SATISFIED = ":)"
PATRON_ANGRY = ":{"
UNDRAWN_MSG = "You need to call `draw_kitchen` and `draw_player` first!"

class UndercookedView(AbstractGrid):
    """
    View class, displaying Undercooked Kitchen Grid with player overlaid.
    """
    CELL_SIZE = 3

    def __init__(self):
        """
        Initialise new View Class with placeholder data.
        """
        # Dummy initial dims, will be filled out upon drawing kitchen
        super().__init__(None, (1,1), 1, 1, AbstractGrid.GRID_SQUARE)

    def draw_kitchen(self, kitchen: list[list["Tile"]]):
        """
        Computes display of kitchen grid. This should be called before 
        draw_player.

        Args:
            kitchen (list[list[Tile]]): Kitchen to draw. Precondition:
                kitchen is rectangular.
        """
        # Reshape Grid
        rows = len(kitchen)
        cols = max([len(row) for row in kitchen]) # Ideally is rectangular.
        self.set_height(rows * self.CELL_SIZE)
        self.set_width(cols * self.CELL_SIZE)
        self.set_dims((rows, cols))
        
        # Populate Grid
        for i, row in enumerate(kitchen):
            for j, tile in enumerate(row):
                tile_type = tile.get_type()
                if tile_type == WALL:
                    display = WALL_DISPLAY
                elif tile_type == SPAWNER:
                    display = [
                        SPAWNER_TEMPLATE[0],
                        str(tile),
                        SPAWNER_TEMPLATE[-1],
                    ]
                elif tile_type == COMBINER:
                    display = [
                        COMBINER_TEMPLATE[0],
                        str(tile),
                        COMBINER_TEMPLATE[-1],
                    ]
                elif tile_type == PATRON:
                    if tile.is_satisfied():
                        patience = PATRON_SATISFIED
                    elif tile.is_angry():
                        patience = PATRON_ANGRY
                    else:
                        patience = str(tile.get_patience())
                    display = [
                        patience,
                        str(tile),
                        PATRON_ORDER + tile.get_order()
                    ]
                else:
                    display = [str(tile)]
                
                self.get_cell(i,j).set_content(display)

    def draw_player(self, player: "Player"):
        """
        Draws player instance on top of kitchen. This should be called after
        draw_kitchen.

        Args:
            player (Player): Player to draw on top of kitchen grid.
        """
        player_display = [row for row in PLAYER_TEMPLATE] # Copy by value
        held = player.get_held()
        if held is not None:
            # replace arm with held item
            player_display[1] = player_display[1][:-1] + str(held)
        
        self.get_cell(*player.get_position()).set_content(player_display)

    def draw_game(self):
        """
        Print game state to the screen in visually pleasing format.
        draw_kitchen and draw_player should first be used to set up the content 
        to be printed.
        """
        if self.get_dims == (1,1):
            raise DisplayException(self, UNDRAWN_MSG)
        self.display()
        print()

# Constants for File parsing
ROW_SEP = ","
CHUNK_SEP = "-"

# Type alias otherwise function signature would be ridiculous. 
PlayerStats = tuple[int, int, str] | tuple[int, int]
TimedTileStats = tuple[int, int, str, int, int]
SpawnerStats = tuple[int, int, str, int, int, str]
PatronStats = tuple[int, int, str, int, int, str, int]
TimedStats = dict[tuple[int, int], TimedTileStats | SpawnerStats | PatronStats]
FoodStats = dict[tuple[int, int], str]

def parse_state(state: str) -> tuple[PlayerStats, FoodStats, TimedStats, str]:
    """
    Parses stats of game objects from string representation of an 
    UndercookedModel. TimedTile and FoodItem statistics are keyed by position 
    in kitchen. The grid of characters representing the kitchen is returned
    unmodified.

    Args:
        state (str): String representation of an UndercookedModel. Precondition: 
                well formed.

    Returns:
        tuple[PlayerStats, TimedStats, FoodStats, str]: (Player Statistics, 
                TimedTile Statistics, FoodItem Statistics, Kitchen tile layout)
    """
    
    player_rep, grid, held_rep, special_details = [
        text.lstrip("\n") for text in state.split("\n"+CHUNK_SEP)]

    # Extract player stats
    player_params = player_rep.split(ROW_SEP)
    player_stats = tuple([int(coord) for coord in player_params[1:3]])
    if len(player_params) > 3:
        player_stats += (player_params[-1],)

    # Extract food stats
    food_stats = {}
    for line in held_rep.split("\n"):
        if not line:
             continue # could be no held food
        row, col, food = line.split(ROW_SEP)
        food_stats[(int(row), int(col))] = food

    # Extract Timed stats
    timed_stats = {}
    for line in special_details.split("\n"):
        row, col, tile_type, params = line.split(ROW_SEP, 3)

        # Cast as required
        params = params.split(ROW_SEP)
        cast = [int(params[0]), int(params[1])]
        if tile_type in (SPAWNER, PATRON):
            cast.append(params[2])
        if tile_type == PATRON:
            cast.append(int(params[-1]),)
        
        timed_stats[(int(row), int(col))] = tuple(cast)

    return player_stats, food_stats, timed_stats, grid
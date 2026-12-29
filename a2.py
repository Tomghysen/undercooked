# DO NOT modify or add any import statements
from support import *

# Name: Tom Ghysen
# Student Number: 49543467
# Least Favorite Doorway: Hume 92 x 19mm Door Jamb Pine Prehung Hinge Only
# ------------------------------------------------------------------------------


class FoodItem():
    """Abstract food item from which all specific food types inherit."""

    def __init__(self) -> None:
        """Instantiate a new food item."""
        self._name = FOOD

    def __str__(self) -> str:
        return self._name

    def __repr__(self) -> str:
        return f"{type(self).__name__}()"

    def recipes(self) -> dict[str, str]:
        """
        Return the valid recipes for this food item.

        Returns:
            dict[str, str]: A mapping of combinable food identifiers to the
                resulting food identifier.
        """
        return {}


class Ham(FoodItem):
    """A ham food item."""

    def __init__(self) -> None:
        """Instantiate a new ham."""
        super().__init__()
        self._name = HAM

    def recipes(self) -> dict[str, str]:
        return {BREAD: SANDWICH}


class Bread(FoodItem):
    """A bread food item."""

    def __init__(self) -> None:
        """Instantiate a new piece of bread."""
        super().__init__()
        self._name = BREAD

    def recipes(self) -> dict[str, str]:
        return {HAM: SANDWICH, SANDWICH: DOUBLE}


class Sandwich(FoodItem):
    """A sandwich food item."""

    def __init__(self) -> None:
        """Instantiate a new sandwich."""
        super().__init__()
        self._name = SANDWICH

    def recipes(self) -> dict[str, str]:
        return {BREAD: DOUBLE}


class DoubleDecker(FoodItem):
    """A double decker food item."""

    def __init__(self) -> None:
        """Instantiate a new double decker."""
        super().__init__()
        self._name = DOUBLE


class Tile():
    """A single tile of the kitchen, optionally holding a food item."""

    def __init__(self, held: FoodItem | None):
        """
        Instantiate a new tile.

        Parameters:
            held (FoodItem | None): The food item on this tile, or None.
        """
        self._held = held

    def __str__(self) -> str:
        if self._held:
            return str(self._held)
        return self.get_type()

    def __repr__(self) -> str:
        return f"{type(self).__name__}({repr(self._held)})"

    def get_type(self) -> str:
        """Return this tile's type identifier."""
        return TILE

    def is_blocking(self) -> bool:
        """
        Return whether the player is blocked from entering this tile.

        Returns:
            bool: True if the tile blocks movement, False otherwise.
        """
        return False

    def check_food(self) -> FoodItem | None:
        """
        Return the food item held by this tile.

        Returns:
            FoodItem | None: The held food item, or None if empty.
        """
        if self._held:
            return self._held
        return None

    def add_food(self, food: FoodItem) -> bool:
        """
        Place a food item on this tile if empty.

        Parameters:
            food (FoodItem): The food item to place on this tile.

        Returns:
            bool: True if the food was successfully placed, False otherwise.
        """
        if self._held is None:
            self._held = food
            return True
        return False

    def remove_food(self) -> FoodItem | None:
        """
        Remove and return the held food item.

        Returns:
            FoodItem | None: The food item that was held, or None if empty.
        """
        give_back = None
        if self._held:
            give_back = self._held
            self._held = None
        return give_back


class Floor(Tile):
    """A walkable floor tile."""

    def get_type(self) -> str:
        return FLOOR


class Wall(Tile):
    """A blocking wall tile."""

    def get_type(self) -> str:
        return WALL

    def is_blocking(self) -> bool:
        return True


class Combiner(Tile):
    """A tile that combines two food items into a new one via recipes."""

    def get_type(self) -> str:
        return COMBINER

    def add_food(self, food: FoodItem) -> bool:
        """
        Place food on the combiner, combining with the held item if possible.

        Parameters:
            food (FoodItem): The food item to place or combine.

        Returns:
            bool: True if the food was placed or combined, False otherwise.
        """
        if self._held is None:
            self._held = food
            return True

        # Check if the food being added can combine with the held food.
        elif str(food) in self._held.recipes():
            # Replace held food with the recipe result.
            new_food_identifier = self._held.recipes()[str(food)]
            self._held = get_food_class(new_food_identifier)()
            return True

        else:
            return False


class TimedTile(Tile):
    """Abstract tile with an internal timer that triggers an event."""

    def __init__(
        self,
        held: FoodItem | None,
        interval: int,
        remaining: int,
    ) -> None:
        """
        Instantiate a new timed tile.

        Parameters:
            held (FoodItem | None): The food item on this tile, or None.
            interval (int): The number of ticks between events.
            remaining (int): The number of ticks until the next event.
        """
        super().__init__(held)
        self._interval = interval
        self._remaining = remaining

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}({repr(self._held)}, "
            f"{self._interval}, {self._remaining})"
        )

    def get_type(self) -> str:
        return TIMED

    def event(self):
        """Execute this tile's event. Override in subclasses."""
        pass

    def get_timer(self) -> int:
        """Return the remaining time on this tile's current timer."""
        return self._remaining

    def get_interval(self) -> int:
        """Return this tile's interval."""
        return self._interval

    def tick(self):
        """Decrease the timer by 1; trigger event and reset on zero."""
        self._remaining -= 1
        if self._remaining == 0:
            self.event()
            self._remaining = self._interval


class Spawner(TimedTile):
    """A timed tile that periodically spawns a food item."""

    def __init__(
        self,
        held: FoodItem | None,
        interval: int,
        remaining: int,
        food_type: str,
    ):
        """
        Instantiate a new spawner.

        Parameters:
            held (FoodItem | None): The food item on this tile, or None.
            interval (int): The number of ticks between spawns.
            remaining (int): The number of ticks until the next spawn.
            food_type (str): The identifier of the food this spawner produces.
        """
        super().__init__(held, interval, remaining)
        self._food_type = food_type

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}({repr(self._held)}, "
            f"{self._interval}, {self._remaining}, '{self._food_type}')"
        )

    def get_type(self) -> str:
        return SPAWNER

    def event(self):
        """Spawn a food item if not already holding one."""
        if self._held is None:
            self._held = get_food_class(self._food_type)()

    def get_spawned(self) -> str:
        """Return the identifier of the food this spawner produces."""
        return self._food_type


class Patron(TimedTile):
    """A timed tile representing a customer with an order and patience."""

    def __init__(
        self,
        held: FoodItem | None,
        interval: int,
        remaining: int,
        order: str,
        patience: int,
    ):
        """
        Instantiate a new patron.

        Parameters:
            held (FoodItem | None): The food item on this tile, or None.
            interval (int): The number of ticks between patience reductions.
            remaining (int): The number of ticks until the next reduction.
            order (str): The identifier of the food this patron has ordered.
            patience (int): The number of patience reductions before anger.
        """
        super().__init__(held, interval, remaining)
        self._order = order
        self._patience = patience

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}({repr(self._held)}, "
            f"{self._interval}, {self._remaining}, "
            f"'{self._order}', {self._patience})"
        )

    def get_type(self) -> str:
        return PATRON

    def event(self):
        """Reduce patience by 1 if not yet satisfied."""
        if not self.is_satisfied():
            self._patience -= 1

    def get_order(self) -> str:
        """Return the food identifier this patron has ordered."""
        return self._order

    def get_patience(self) -> int:
        """Return this patron's remaining patience."""
        return self._patience

    def is_satisfied(self) -> bool:
        """
        Return whether the patron is holding their ordered food.

        Returns:
            bool: True if the patron's order is fulfilled, False otherwise.
        """
        return get_food_class(self._order) == type(self._held)

    def is_angry(self) -> bool:
        """
        Return whether the patron has run out of patience unsatisfied.

        Returns:
            bool: True if patience is exhausted and order unfulfilled.
        """
        return self._patience <= 0 and not self.is_satisfied()


class Player():
    """The player entity, with a position and optionally a held food item."""

    def __init__(
        self,
        position: tuple[int, int],
        held: FoodItem | None,
    ):
        """
        Instantiate a new player.

        Parameters:
            position (tuple[int, int]): The player's starting position as
                (row, col).
            held (FoodItem | None): The food item the player is holding,
                or None.
        """
        self._position = position
        self._held = held

    def __str__(self) -> str:
        if self._held:
            return (
                f"{PLAYER},{self._position[0]},"
                f"{self._position[1]},{str(self._held)}"
            )
        return f"{PLAYER},{self._position[0]},{self._position[1]}"

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self._position}, {repr(self._held)})"

    def get_position(self) -> tuple[int, int]:
        """Return the player's current position."""
        return self._position

    def get_held(self) -> FoodItem | None:
        """Return the food item the player is holding, or None."""
        return self._held

    def set_position(self, new_position: tuple[int, int]):
        """
        Move the player to the specified position.

        Parameters:
            new_position (tuple[int, int]): The new position as (row, col).
        """
        self._position = new_position

    def pick_up(self, tile: Tile) -> bool:
        """
        Attempt to pick up the food item from the given tile.

        Parameters:
            tile (Tile): The tile to pick up from.

        Returns:
            bool: True if a food item was successfully picked up.
        """
        if tile.check_food() and not self._held:
            self._held = tile.check_food()
            tile.remove_food()
            return True
        return False

    def put_down(self, tile: Tile) -> bool:
        """
        Attempt to put the held food item down on the given tile.

        Parameters:
            tile (Tile): The tile to place food onto.

        Returns:
            bool: True if the food item was successfully placed.
        """
        if self._held:
            if tile.add_food(self._held):
                self._held = None
                return True
        return False

    def interact(self, tile: Tile) -> bool:
        """
        Pick up from or put down onto the given tile, as appropriate.

        Parameters:
            tile (Tile): The tile to interact with.

        Returns:
            bool: True if the interaction was successful.
        """
        if self._held:
            return self.put_down(tile)
        return self.pick_up(tile)


class UndercookedModel():
    """The logical state of a game of Undercooked."""

    def __init__(self, kitchen: list[list[Tile]], player: Player):
        """
        Instantiate a new model.

        Parameters:
            kitchen (list[list[Tile]]): The 2D grid of tiles representing
                the kitchen.
            player (Player): The player instance for this game.
        """
        self._kitchen = kitchen
        self._player = player

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}({repr(self._kitchen)}, "
            f"{repr(self._player)})"
        )

    def __str__(self) -> str:
        return gamestate_to_string(self._kitchen, self._player)

    def get_kitchen(self) -> list[list[Tile]]:
        """Return this model's kitchen."""
        return self._kitchen

    def get_player(self) -> Player:
        """Return this model's player instance."""
        return self._player

    def has_won(self) -> bool:
        """
        Return whether all patrons in the kitchen are satisfied.

        Returns:
            bool: True if every patron has received their order.
        """
        for row in self._kitchen:
            for tile in row:
                if tile.get_type() == PATRON and not tile.is_satisfied():
                    return False
        return True

    def has_lost(self) -> bool:
        """
        Return whether any patron in the kitchen has become angry.

        Returns:
            bool: True if at least one patron has run out of patience.
        """
        for row in self._kitchen:
            for tile in row:
                if tile.get_type() == PATRON and tile.is_angry():
                    return True
        return False

    def tick(self):
        """Reduce the timer of all timed tiles in the kitchen by one."""
        for row in self._kitchen:
            for tile in row:
                if tile.get_type() == SPAWNER or tile.get_type() == PATRON:
                    tile.tick()

    def attempt_interaction(self) -> bool:
        """
        Attempt to interact with the tile at the player's position.

        Returns:
            bool: True if a food item was successfully picked up or put down.
        """
        row, col = self._player.get_position()
        tile = self._kitchen[row][col]
        if self._player.interact(tile):
            self.tick()
            return True
        return False

    def attempt_move(self, move: str) -> bool:
        """
        Attempt to move the player in the specified direction.

        Parameters:
            move (str): The direction to move ('w', 'a', 's', or 'd').

        Returns:
            bool: True if the player successfully moved.
        """
        row, col = self._player.get_position()
        move = move.lower()

        if move == UP:
            new_position = (row - 1, col)
        elif move == LEFT:
            new_position = (row, col - 1)
        elif move == DOWN:
            new_position = (row + 1, col)
        elif move == RIGHT:
            new_position = (row, col + 1)
        else:
            return False

        if not self._kitchen[new_position[0]][new_position[1]].is_blocking():
            self._player.set_position(new_position)
            self.tick()
            return True
        return False


class Undercooked():
    """Controller class managing model, view, and player input."""

    def __init__(self, state: UndercookedModel):
        """
        Instantiate the controller.

        Parameters:
            state (UndercookedModel): The initial game state to manage.
        """
        self._state = state
        self._view = UndercookedView()

    def __repr__(self) -> str:
        return f"{type(self).__name__}({repr(self._state)})"

    def __str__(self) -> str:
        return str(self._state)

    def save_game(self, file_path: str):
        """
        Write the current model state to the specified file.

        Parameters:
            file_path (str): The path of the file to save to.
        """
        with open(file_path, 'w') as f:
            f.write(str(self._state))

    def load_game(self, file_path: str):
        """
        Replace the current state with the one loaded from the specified file.

        Parameters:
            file_path (str): The path of the file to load from.
        """
        try:
            kitchen, player = read_file(file_path)
            self._state = UndercookedModel(kitchen, player)
        except FileNotFoundError:
            print(NO_FILE_MESSAGE)

    def display(self):
        """Draw the current game state to the screen."""
        self._view.draw_kitchen(self._state.get_kitchen())
        self._view.draw_player(self._state.get_player())
        return self._view.draw_game()

    def play(self):
        """Conduct a game of Undercooked from start to finish."""
        while True:
            self.display()

            if self._state.has_won():
                print(WIN_MSG)
                break
            elif self._state.has_lost():
                print(LOSE_MSG)
                break

            user_input = input(CMD_PROMPT)
            cmd = user_input.lower()

            if cmd == UP:
                if not self._state.attempt_move(UP):
                    print(INVALID_MSG)

            elif cmd == LEFT:
                if not self._state.attempt_move(LEFT):
                    print(INVALID_MSG)

            elif cmd == DOWN:
                if not self._state.attempt_move(DOWN):
                    print(INVALID_MSG)

            elif cmd == RIGHT:
                if not self._state.attempt_move(RIGHT):
                    print(INVALID_MSG)

            elif cmd == INTERACT:
                if not self._state.attempt_interaction():
                    print(INVALID_MSG)

            elif cmd == WAIT:
                self._state.tick()

            elif cmd == QUIT:
                break

            elif user_input.split() and user_input.split()[0].lower() == SAVE:
                self.save_game(user_input.split()[1])

            elif user_input.split() and user_input.split()[0].lower() == LOAD:
                self.load_game(user_input.split()[1])

            else:
                print(INVALID_MSG)


def play_game(file: str):
    """
    Load a game from the given file and play it from start to finish.

    Parameters:
        file (str): The path to the game state file to load.
    """
    try:
        kitchen, player = read_file(file)
    except FileNotFoundError:
        print(NO_FILE_MESSAGE)
        return

    cooked = UndercookedModel(kitchen, player)
    undercooked = Undercooked(cooked)
    undercooked.play()


def read_file(file_path: str) -> tuple[list[list[Tile]], Player]:
    """
    Load a kitchen and player from a game state file.

    Parameters:
        file_path (str): The path to the game state file.

    Returns:
        tuple[list[list[Tile]], Player]: The reconstructed kitchen grid and
            player instance.
    """
    with open(file_path, 'r') as f:
        state = f.read()

    player_stats, food_stats, timed_stats, grid = parse_state(state)

    # Build the kitchen grid tile-by-tile.
    rows = grid.split('\n')
    kitchen = []
    r = 0
    for row in rows:
        kitchen_row = []
        c = 0
        for char in row:
            if char == SPAWNER:
                params = timed_stats[(r, c)]
                kitchen_row.append(
                    Spawner(None, params[0], params[1], params[2])
                )
            elif char == PATRON:
                params = timed_stats[(r, c)]
                kitchen_row.append(
                    Patron(None, params[0], params[1], params[2], params[3])
                )
            else:
                kitchen_row.append(get_basic_tile_class(char)(None))
            c += 1
        kitchen.append(kitchen_row)
        r += 1

    # Place food items on their respective tiles.
    for position in food_stats:
        row, col = position
        kitchen[row][col].add_food(get_food_class(food_stats[position])())

    # Place the player, optionally holding a food item.
    position = (player_stats[0], player_stats[1])
    if len(player_stats) > 2:
        held = get_food_class(player_stats[2])()
    else:
        held = None
    player = Player(position, held)

    return kitchen, player


def get_food_class(food_identifier: str) -> type[FoodItem]:
    """
    Return the FoodItem subclass matching the given identifier.

    Parameters:
        food_identifier (str): The string identifier of the food type.

    Returns:
        type[FoodItem]: The corresponding FoodItem subclass.
    """
    food_classes = {
        BREAD: Bread,
        HAM: Ham,
        SANDWICH: Sandwich,
        DOUBLE: DoubleDecker,
    }
    return food_classes[food_identifier]


def get_basic_tile_class(tile_identifier: str) -> type[Tile]:
    """
    Return the Tile subclass matching the given identifier.

    Parameters:
        tile_identifier (str): The string identifier of the tile type.

    Returns:
        type[Tile]: The corresponding Tile subclass.
    """
    tile_classes = {
        WALL: Wall,
        COMBINER: Combiner,
        FLOOR: Floor,
    }
    return tile_classes[tile_identifier]


def gamestate_to_string(
    kitchen: list[list[Tile]],
    player: Player,
) -> str:
    """
    Encode the given kitchen and player as a game state string.

    Parameters:
        kitchen (list[list[Tile]]): The 2D grid of tiles to encode.
        player (Player): The player instance to encode.

    Returns:
        str: The serialised game state string.
    """
    # Player position and held item.
    player_state = str(player)

    # Layout of tile types.
    tile_state = ''
    for row in kitchen:
        for tile in row:
            tile_state += tile.get_type()
        tile_state += '\n'

    # Food items held by tiles, sorted top-to-bottom, left-to-right.
    food_state = ''
    r = 0
    for row in kitchen:
        c = 0
        for tile in row:
            if tile.check_food():
                food_state += f'{r},{c},{str(tile.check_food())}\n'
            c += 1
        r += 1

    # Details on all timed tiles.
    timed_tiles_state = ''
    r = 0
    for row in kitchen:
        c = 0
        for tile in row:
            if tile.get_type() == SPAWNER:
                timed_tiles_state += (
                    f'{r},{c},{SPAWNER},{tile.get_interval()},'
                    f'{tile.get_timer()},{tile.get_spawned()}\n'
                )
            elif tile.get_type() == PATRON:
                timed_tiles_state += (
                    f'{r},{c},{PATRON},{tile.get_interval()},'
                    f'{tile.get_timer()},{tile.get_order()},'
                    f'{tile.get_patience()}\n'
                )
            c += 1
        r += 1

    return '\n-\n'.join([
        player_state,
        tile_state[:-1],
        food_state[:-1],
        timed_tiles_state[:-1],
    ])


def main() -> None:
    """Entry point: play a game using the chosen level file."""
    play_game("levels/level2.txt")


if __name__ == "__main__":
    main()

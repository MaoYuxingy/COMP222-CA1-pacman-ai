# YUXING.MAO 201850509 COMP222 Assignment 
from GameObject import GameObject
from GameDefs import SpriteType, Direction, globals, Pos

class Ghost(GameObject):
    def __init__(self, p):
        super().__init__(p, SpriteType.GHOST)
        
        # FSM setup
        self.state = "CHASE"
        self.homePos = Pos(1, 1)

        # State transitions based on assignment FSM diagram [cite: 20, 22]
        self.transitions = {
            "pillEaten": {
                "CHASE": "FLEE"
            },
            "pillExpired": {
                "FLEE": "CHASE",
                "RETURN_HOME": "CHASE"  
            },
            "eaten": {
                "FLEE": "RETURN_HOME"
            },
            "pacManEaten": {
                "CHASE": "GAME_OVER"
            }
        }

    def _change_state(self, event):
        # Handle state transitions
        if event in self.transitions and self.state in self.transitions[event]:
            self.state = self.transitions[event][self.state]

    # --- FSM Events ---
    def pillEaten(self):
        self._change_state("pillEaten")

    def pillExpired(self):
        self._change_state("pillExpired")

    def eaten(self):
        self._change_state("eaten")

    def pacManEaten(self):
        self._change_state("pacManEaten")

    # --- Main Move Logic ---
    def move(self):
        # Stop moving on game over [cite: 25, 26]
        if self.state == "GAME_OVER":
            return Direction.NONE

        target = None
        seek = True 

        # Set target and behavior based on state [cite: 23, 24, 25, 26]
        if self.state == "CHASE":
            target = globals.pacman.position
            seek = True
        elif self.state == "FLEE":
            target = globals.pacman.position
            seek = False
        elif self.state == "RETURN_HOME":
            target = self.homePos
            seek = True
            # Wait at home for Pill Expired event
            if self.position.x == self.homePos.x and self.position.y == self.homePos.y:
                return Direction.NONE

        if target is None:
            return Direction.NONE

        return self._get_best_direction(target, seek)

    # --- Pathfinding ---
    def _get_best_direction(self, target, seek):
        possible_dirs = [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]
        best_dir = Direction.NONE
        
        # Init worst-case distance
        best_dist = 999999 if seek else -999999
        
        for d in possible_dirs:
            nx, ny = self.position.x, self.position.y
            
            # Calculate next position
            if d == Direction.LEFT: nx -= 1
            elif d == Direction.RIGHT: nx += 1
            elif d == Direction.UP: ny -= 1
            elif d == Direction.DOWN: ny += 1
            
            # Handle screen wrap-around
            nx = (nx + globals.gameSize) % globals.gameSize
            ny = (ny + globals.gameSize) % globals.gameSize
            
            # Avoid walls
            if globals.game.checkPosition(Pos(nx, ny)) == SpriteType.WALL:
                continue
                
            # Manhattan distance to target
            dist = abs(target.x - nx) + abs(target.y - ny)
            
            # Update best direction
            if seek:
                if dist < best_dist:
                    best_dist = dist
                    best_dir = d
            else:
                if dist > best_dist: 
                    best_dist = dist
                    best_dir = d
                    
        return best_dir
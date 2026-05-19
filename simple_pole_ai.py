from pole_hand import Pole, Hand
import numpy as np

class SimpleAIHand(Hand):
    def __init__(self, pole):
        super().__init__(pole)
        self.timer = 1_000
        self.moving_right = False
        self.moving_left = False
    
    def calculate_move(self):
        # AI is unbeatable, purposeful nerf
        self.timer = 0
        self.moving_left = False
        self.moving_right = False
        ai_rng = np.random.default_rng()
        ai_decision = ai_rng.uniform(1, 100)
        if ai_decision>15:
            if self.pole.angle > np.pi/2:
                self.move_left()
                self.moving_left = True
            elif self.pole.angle==np.pi/2:
                pass
            else:
                self.move_right()
                self.moving_right = True
        elif ai_decision>5:
            pass
        else:
            if self.pole.angle > np.pi/2:
                self.move_right()
                self.moving_right = True
            else:
                self.move_left()
                self.moving_left = True

    def keep_moving(self):
        if self.moving_right:
            self.move_right()
        else:
            self.move_left()
      

class SimpleAIPole(Pole):
    def __init__(self, length):
        super().__init__(length, (100, 100, 100))
    
    
import pygame
import numpy as np

class Hand:
    def __init__(self, pole):
        self.x = pole.anchor[0]
        self.pole = pole

    def update(self):
        pygame.draw.rect(self.pole.screen, (0, 0, 0), (self.x-50, 375, 100, 20))

    def move_right(self):
        if self.x < 700:
            self.x += 10
            self.pole.move_right()

    def move_left(self):
        if self.x>50:
            self.x -= 10
            self.pole.move_left()


class Pole:
    def __init__(self, self_screen, length=250, color = (245, 75, 45)):
        #Top left corner position
        self.width = 20
        self.length = length
        self.anchor = np.array([375, 375])
        self.vel = np.array([0])
        self.angle = np.array([(np.pi) / 2])
        self.acc = np.array([0])
        self.mass = 1
        self.color = color
        self.game_over = False
        self.screen = self_screen

    
    def update(self):
        pygame.draw.line(self.screen, self.color, 
                         (self.anchor + np.hstack((np.cos(self.angle)*self.length, 
                                                 -np.sin(self.angle)*self.length))), 
                          (self.anchor), 
                          self.width) 

    
    def calculate_force_perp(self, force, force_angle):
        return force*np.cos(np.pi/2 - force_angle + self.angle)

    def calculate_position(self, force_perp):
        # THIS FUNCTION ASSUMES F IS PERPENDICULAR TO POLE
        # Self.acc and self.vel uses ANGULAR acceleration and velocity
        torque = force_perp*self.length
        self.acc = torque/(self.mass*(self.length**2))
        self.vel = self.acc + self.vel
        self.angle = self.angle + self.vel
    
    def calculate_gravity(self):
        GRAVITY_CONSTANT = 0.75
        return -np.cos(self.angle) * GRAVITY_CONSTANT
    
    def move_right(self):
        MOVING_FORCE = 0.8
        self.anchor = self.anchor + np.array([10, 0])
        self.calculate_position(MOVING_FORCE)
    
    def move_left(self):
        MOVING_FORCE = 0.8
        self.anchor = self.anchor - np.array([10, 0])
        self.calculate_position(-1*MOVING_FORCE)

    def check_game_over(self):
        if self.angle<=0 or self.angle>=np.pi:
            self.game_over = True
            return True
        else:
            return False
     
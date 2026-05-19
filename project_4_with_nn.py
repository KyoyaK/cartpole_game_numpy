import pygame
import numpy as np
from pole_balancing_ai import NeuralNetworkAI, NeuralNetworkAIHand
from pole_hand import Pole, Hand
from simple_pole_ai import SimpleAIHand, SimpleAIPole


class Wind:
    def __init__(self):
        self.speed = 0
        self.angle = 0
    
    def random_activation(self):
        WIND_MAX_SPEED = 30
        rng = np.random.default_rng()
        self.speed = rng.uniform(0, WIND_MAX_SPEED)
        self.angle = rng.uniform(0, 2*np.pi)
        force = self.speed/100
        return force, self.angle, self.speed

      

# Pre Game

two_players = False
vs_ai = False
training = False
        
valid_ans = False
while not valid_ans:
    players = input("Please choose number of players (1 / 2): ")
    if players=="1":
        valid_ans=True
        play_ai = input("Play against AI? (y/n) ")
        if play_ai.lower() == "y":
            vs_ai = True
        elif play_ai.lower() == "n":
            break
        else:
            print("Please enter valid response. ")
            valid_ans = False
    elif players=="2":
        two_players = True
        valid_ans = True
    elif players=="0":
        print("Training Neural Network")
        valid_ans = True
        training = True
    else:
        print("Please enter valid response. ")

valid_ans = False
# pole_length = 250

while not valid_ans:
    difficulty = input("Please choose difficulty (Easy/Medium/Hard): ")
    if difficulty.lower()=="easy":
        pole_length = 400
        valid_ans = True
    elif difficulty.lower()=="medium":
        pole_length = 250
        valid_ans = True
    elif difficulty.lower()=="hard":
        pole_length = 150
        valid_ans = True
    else:
        print("Please enter valid response. ")
    
# while True:

pygame.init()
running = True

game_over = False
started = False


screen = pygame.display.set_mode((750, 750))
screen.fill(color=(70, 200, 255))
pygame.display.set_caption("Pygame")

clock = pygame.time.Clock()
timer = 0.0

font = pygame.font.Font(None, 25)
title_font = pygame.font.Font(None, 40)
timer_text = font.render(f"{timer/1000 :.3} s", True, (0, 0, 0))

rng = np.random.default_rng()
random_number = 0
wind_activated = False
items_screen = pygame.Surface((300, 300), pygame.SRCALPHA)
wind_screen = pygame.Surface((200, 200), pygame.SRCALPHA)

p1_pole = Pole(screen, pole_length)
poles = [p1_pole]
if two_players:
    p2_pole = Pole(screen, pole_length, (30, 150, 120))
    poles.append(p2_pole)
elif vs_ai:
    # ai_pole = SimpleAIPole(pole_length)
    ai_pole = NeuralNetworkAI(screen, pole_length)
    ai_pole.generate_neural_networks()
    poles.append(ai_pole)

p1_hand = Hand(p1_pole)
hands = [p1_hand]
if two_players:
    p2_hand = Hand(p2_pole)
    hands.append(p2_hand)
elif vs_ai:
    # ai_hand = SimpleAIHand(ai_pole)
    ai_hand = NeuralNetworkAIHand(ai_pole)
    hands.append(ai_hand)

if training:
    poles.clear()
    hands.clear()
    for i in range(26):
        ai_pole = NeuralNetworkAI(screen, pole_length, rng.uniform(0, 255, 3))
        ai_pole.generate_neural_networks()
        poles.append(ai_pole)
        ai_hand = NeuralNetworkAIHand(ai_pole)
        hands.append(ai_hand)
    gen_text = font.render(f"Generation {poles[0].ai.check_generation()}", 
                        True, (0,0,0))
    started = True
    score_sheets = {}


wind = Wind()

while running:

    for event in pygame.event.get():
            if event.type==pygame.QUIT:
                running = False


    while not game_over:
        #TIMER
        clock.tick(30)
        if started:
            timer += clock.get_time()
            random_number = rng.integers(0, 100)
            

        #INPUTS
        key = pygame.key.get_pressed()
        if (key[pygame.K_RIGHT] or key[pygame.K_LEFT] or 
            key[pygame.K_d] or key[pygame.K_a]):
            started = True

        
        if key[pygame.K_RIGHT]:
            p1_hand.move_right()

        if key[pygame.K_LEFT]:
            p1_hand.move_left()

        if key[pygame.K_d]:
            p2_hand.move_right()

        if key[pygame.K_a]:
            p2_hand.move_left()

        
        screen.fill(color=(70, 200, 255))

        # RNG
        if random_number==1 and not wind_activated:
            # Wind Activation
            wind_activated = True
            wind_force, wind_angle, wind_speed = wind.random_activation()
        if random_number>98 and wind_activated:
            # Wind Deactivation
            wind_activated = False
        
        if wind_activated:
            # DRAW WIND
            items_screen.fill((0, 0, 0, 0))
            wind_screen.fill((0, 0, 0, 0))
            wind_text = font.render(f"""Wind speed: {wind_speed:.2f} miles/hour
Wind Angle: {wind_angle*180/np.pi:.2f}""", 
                                    True, (0, 0, 0))
            pygame.draw.lines(wind_screen, (0, 0, 0), False, 
                            ((50, 50), 
                            (50 + 50*np.cos(wind_angle), 50 + -50*np.sin(wind_angle)), 
                            (50 + 40*np.cos(wind_angle+0.1), 50+ -40*np.sin(wind_angle+0.1)), 
                            (50 + 50*np.cos(wind_angle), 50 + -50*np.sin(wind_angle)), 
                            (50 + 40*np.cos(wind_angle-0.1), 50+ -40*np.sin(wind_angle-0.1))), 
                                5)
            items_screen.blit(wind_text, (0,0))
            screen.blit(items_screen, (0, 0))
            screen.blit(wind_screen, (100, 100))

            # CALCULATE FORCES
            for pole in poles:
                if not pole.game_over:
                    fperp = pole.calculate_force_perp(wind_force, wind_angle)
                    pole.calculate_position(fperp)

        # AI
        if vs_ai:
            # ai_hand.timer += clock.get_time()
            # if ai_hand.timer>=50:
            #     ai_hand.calculate_move()
            # else:
            #     ai_hand.keep_moving()

            ai_pole.add_to_timer(clock.get_time()/1000)
            ai_pole.update_positional_data()
            moves = ai_pole.calculate_moves(False)
            ai_hand.move(moves)
        
        if training:
            screen.blit(gen_text, (620, 20))
            for i in range(len(poles)):
                if not poles[i].game_over:
                    poles[i].add_to_timer(clock.get_time()/1000)
                    poles[i].update_positional_data()
                    move = poles[i].calculate_moves()
                    hands[i].move(move)
                    # poles[i].calculate_error()




        #POLE
        for pole in poles:
            if not pole.game_over:
                grav = pole.calculate_gravity()
                pole.calculate_position(grav)
                pole.update()


        # HAND
        for hand in hands:
            if not hand.pole.game_over:
                hand.update()


        timer_text = font.render(f"{round(timer/1000, 2)} s", True, (0, 0, 0))
        screen.blit(timer_text, (50, 50))

        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                game_over = True
                running = False
        if not training:
            for pole in poles:
                if pole.check_game_over():
                    game_over = True
        else: # Training
            surviving = 0
            for i in range(len(poles)):
                if not poles[i].check_game_over(): # If alive
                    surviving += 1
                else: # If game over
                    score = poles[i].calculate_score()
                    score_sheets[score] = score_sheets.get(score, poles[i])
            if surviving == 0:
                game_over = True
                best = sorted(score_sheets.keys())[-1]
                total=0
                for i in score_sheets.keys():
                    total += i
                avg = total/len(score_sheets.keys())
                score_sheets[best].ai.save_parameters(best, avg)
                running = False
            
            
                

        pygame.display.update()
    
    #GAME OVER
    game_over_text = title_font.render(f"You balanced the pole for {timer/1000 :.3} s!", 
                        True, (0, 0, 0))
    screen.blit(game_over_text, (150, 200))
    pygame.display.update()


pygame.quit()

############
# POSTGAME #
############

valid_ans = False

while not valid_ans:
    save_game = input("Would you like to save your score? (Y/N)")
    if save_game.lower()=="y":
        valid_ans = True
        username = input("Input username: ")
        with open("high_scores.txt", "a", encoding="utf8") as file:
            file.write(f"{username} : {timer/1000 :.3} s\n")
    elif save_game.lower()=="n":
        valid_ans = True
    else:
        print("Invalid response. Please try again.")

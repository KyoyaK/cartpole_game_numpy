import numpy as np
from pole_hand import Pole, Hand
import ast



class Neuron:
    def __init__(self, inputs, outputs):
        rng = np.random.default_rng()
        self.w = rng.uniform(-1, 1, (inputs, outputs))
        self.b = rng.uniform(-1, 1, (1, 1))
        self.zs = []
        self.outputs = []

    def calc_z(self, input):
        # (batch size, output)
        return np.dot(input, self.w)
    
    
class NeuralNetwork:
    def __init__(self, neurons: list, initial_input):
        self.neurons = neurons
        self.initial_input = initial_input

    def forward_propagate(self, input_conditions):
        previous_out = input_conditions
        for i in range(len(self.neurons)):
            z = self.neurons[i].calc_z(previous_out)
            previous_out = np.tanh(z)
            self.neurons[i].zs.append(z)
            self.neurons[i].outputs.append(previous_out)
        return previous_out
    
    def check_generation(self):
        generation = 1
        with open("pole_parameters.txt", "r+", encoding="utf8") as file:
            file.readline()
            generation = file.readline()
            if generation:
                generation = int(generation) + 1
            else:
                generation = 1
        return generation
    
    def save_score(self):
        with open("pole_parameters.txt", "r+", encoding="utf8") as file:
            scores_list = []
            for line in file.readlines():
                if "***" in line:
                    scores_list.append(line)
            return scores_list


    
    def save_parameters(self, score, avg):
        generation = self.check_generation()
        scores = self.save_score()
        with open("pole_parameters.txt", "w+", encoding="utf8") as file:
            layer = 0
            file.write(f"Generation:\n{generation}")
            for neuron in self.neurons:
                layer+=1
                file.write("\n\n"+f"@Layer {layer}" + "\n\n")
                file.write("@start weights\n")
                for row in neuron.w:
                    file.write("[")
                    for num in row:
                        if num==row[-1]:
                            file.write(str(num))
                        else:
                            file.write(f"{num}, ")
                    if np.array_equal(row, neuron.w[-1]):
                        file.write("]")
                    else:
                        file.write("]\n")
                file.write("\n@end weights")
                file.write("\n")
                file.write("@start biases\n")
                file.write(str(neuron.b))
                file.write("\n@end biases")
                file.write("\n")
            for line in scores:
                file.write(line)
            file.write(f"***Gen {generation} Avg: {avg:.2f} Best: {score:.2f}***\n")

    def inherit_parameters(self, weights_list, bias_list):
        for i in range(len(self.neurons)):
            self.neurons[i].w = weights_list[i]
            self.neurons[i].b = bias_list[i]

    def mutate_genes(self, TEMP=0.001):
        rng = np.random.default_rng()
        for neuron in self.neurons:
            neuron.w = neuron.w + rng.uniform(-1*TEMP, TEMP, neuron.w.shape)
            neuron.w = neuron.w + rng.uniform(-1*TEMP, TEMP, neuron.b.shape)

            
class NeuralNetworkAI(Pole):
    def __init__(self, self_screen, length, color=(0, 0, 0)):
        super().__init__(self_screen, length, color)
        # Edit values for now so they are similar values
        self.positional_data = np.hstack([self.anchor[0]/750, self.angle/np.pi, 
                                         self.vel, self.acc])
        self.ai = None
        self.error = 0
        self.moves = 0
        self.time = 0

    def update_positional_data(self):
        self.positional_data = np.hstack([self.anchor[0]/750, self.angle/np.pi, 
                                         self.vel*10, self.acc*1000])


    def generate_neural_networks(self):
        ai = NeuralNetwork([Neuron(4, 6), 
                                Neuron(6, 4), 
                                Neuron(4, 1)], 
                                self.positional_data)
        if ai.check_generation()==1:
            pass
        else:
            weights, bias = get_parameters()
            ai.inherit_parameters(weights, bias)
            ai.mutate_genes(0.01)
        self.ai = ai
    
    def calculate_moves(self, training = True):
        rng = np.random.default_rng()
        move = 0
        move = self.ai.forward_propagate(self.positional_data)
        if training:
            move += rng.uniform(-0.2, 0.2)
        if move>0.2:
            move=1
        elif move<-0.2:
            move=-1
        else:
            move=0
        if self.time <= 0.24:
            move = rng.choice((-1, 1))
        return move
    
    def calculate_error(self):
        if not self.game_over:
            self.error = self.error + abs(np.pi/2 - self.angle[0])

    def add_to_timer(self, frames):
        if not self.game_over:
            self.time = self.time + frames

    def calculate_score(self):
        # Rewards long time, punishes large error
        return self.time - self.moves/500
            

class NeuralNetworkAIHand(Hand):
    def __init__(self, pole):
        super().__init__(pole)
        

    def move(self, move):
        if move==1:
            self.move_right()
            self.pole.moves += 1
        elif move==0:
            pass
        else:
            self.move_left()
            self.pole.moves += 1
            

def get_parameters():
    with open("pole_parameters.txt", "r+", encoding="utf8") as file:
        weights = []
        biases = []
        temp_weight = []
        read_weight = False
        read_bias = False
        for line in file.readlines():
            if line.startswith("@end"):
                if read_weight:
                    read_weight = False
                    weights.append(np.array(temp_weight))
                    temp_weight = []
                else:
                    read_bias = False
            if read_weight:
                temp_weight.append(ast.literal_eval(line.strip()))
            if read_bias:
                biases.append(np.array(ast.literal_eval(line.strip())))
            if line.startswith("@start"):
                if "weights" in line:
                    read_weight = True
                else:
                    read_bias = True
        return weights, biases




    





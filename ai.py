import numpy as np
import time
import pygame as pg
import random

pop_size = 200
mutateRate = 0.015

class Network:
    def __init__(self, sizes):
        self.num_layers = len(sizes)
        self.sizes = sizes
        self.fitness = 0

        self.biases = [
            np.random.randn(y, 1)
            for y in sizes[1:]
        ]

        self.weights = [
            np.random.randn(y, x)
            for x, y in zip(sizes[:-1], sizes[1:])
        ]

    def feedforward(self, a):
        for b, w in zip(self.biases, self.weights):
            a = sigmoid(np.dot(w, a) + b)

        return a
    def crossover(self, partner):

        child = Network(self.sizes)

        #Calculate Child's Weights
        for weight_index in range(len(self.weights)):
            for row in range(len(self.weights[weight_index])):
                for weight in range(len(self.weights[weight_index][row])):
                    
                    child.weights[weight_index][row][weight] = random.choice([self.weights[weight_index][row][weight], partner.weights[weight_index][row][weight]])
        
        #Calculate Child Biases
        for bias_col in range(len(self.biases)):
            for bias in range(len(self.biases[bias_col])):
                
                child.biases[bias_col][bias] = random.choice([self.biases[bias_col][bias], partner.biases[bias_col][bias]])

        return child

    def mutate(self, mutateRate):
        #Mutate Weights
        for weight_index in range(len(self.weights)):
            for row in range(len(self.weights[weight_index])):
                for weight in range(len(self.weights[weight_index][row])):
                    if random.uniform(0, 1) < mutateRate:
                        self.weights[weight_index][row][weight] += np.random.normal(0, 0.1)

        #Mutate Bias
        for bias_col in range(len(self.biases)):
            for bias in range(len(self.biases[bias_col])):
                if random.uniform(0, 1) < mutateRate:
                    self.biases[bias_col][bias] += np.random.normal(0, 0.1)
    
    def calculateFitness(self, startTime, score):
        currentTime = pg.time.get_ticks()
        self.fitness = currentTime - startTime + (score**2) * 1000

def weightedSelection(population):
    totalFitness = sum(dna.fitness for dna in population)
    start = random.uniform(0, totalFitness)
    index = 0

    while start > 0:
        start -= population[index].fitness
        index += 1
   
    return population[index - 1]

def nextGeneration(population):
    
    newPopulation = []

    bestFive = sorted(
        population,
        key=lambda brain: brain.fitness,
        reverse=True
    )[:10]

    newPopulation.extend(bestFive)

    for i in range(len(population) - 10):

        parentA = weightedSelection(population)
        parentB = weightedSelection(population)

        child = parentA.crossover(parentB)
        child.mutate(mutateRate)

        newPopulation.append(child)

    # Selection is completely finished now
    for brain in newPopulation:
        brain.fitness = 0

    return newPopulation


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

def get_inputs(player, pipe_group): #adapt inputs so 2 sets of pipes can be seen at a time
    pipes = pipe_group.sprites()

    x_distance = None
    y_distance = 0

    x2_distance = 0
    y2_distance = 0

    for i in range(0, len(pipes) - 1, 2):

        if pipes[i].rect.right > player.hitbox.left:

            x_distance = (
                pipes[i].rect.left
                - player.rect.centerx
            )

            pipe_center_y = int(
                (
                    pipes[i].rect.top
                    + pipes[i + 1].rect.bottom
                ) / 2
            )

            y_distance = (
                player.rect.centery
                - pipe_center_y
            )
            if i + 3 < len(pipes):
                x2_distance = (
                    pipes[i+2].rect.left
                    - player.rect.centerx
                )

                pipe_center_y2 = int(
                    (
                        pipes[i+2].rect.top
                        + pipes[i + 3].rect.bottom
                    ) / 2
                )

                y2_distance = (
                    player.rect.centery
                    - pipe_center_y2
                )
            break
    if x_distance is None:
        return None

    y_velocity = player.vel
    bird_y = player.rect.centery

    ny_velocity = y_velocity / 10
    nx_distance = x_distance / 864
    nbird_y = bird_y / 768
    ny_distance = y_distance / 768
    nx2_distance = x2_distance / 864
    ny2_distance = y2_distance / 768

    return np.array([
        [ny_velocity],
        [nx_distance],
        [nbird_y],
        [ny_distance],
        [nx2_distance],
        [ny2_distance]
    ])
import numpy as np
import random

target  = 100000000
pop_size = 100
list_size = 100
mutateRate = 0.01
population = []

class DNA:
    def __init__(self, length): #length = no. nums in list
        self.genes = []
        self.fitness = 0
        for i in range(length):
            self.genes.append(random.randint(0, target))

    def calculateFitness(self,target):
        score = 0
        diffFromTarget = abs(sum(self.genes) - target)
        self.fitness = 1/(1+diffFromTarget)

    def crossover(self, partner):
        child = DNA(len(self.genes))
        midpoint = random.randrange(len(self.genes))
        for i in range(len(self.genes)):
            if i < midpoint:
                child.genes[i] = self.genes[i]
            else:
                child.genes[i] = partner.genes[i]
        return child
    
    def mutate(self,mutateRate):
        for i in range(len(self.genes)):
            if random.uniform(0,1) < mutateRate:
                self.genes[i] = random.randint(0,target)
    

def draw():
    for sum in population:
        sum.calculateFitness(target)


def weightedSelection():
    totalFitness = sum(dna.fitness for dna in population)
    start = random.uniform(0, totalFitness)
    index = 0

    while start > 0:
        start -= population[index].fitness
        index += 1
   
    return population[index - 1]

def setup():
    for i in range(pop_size):
        population.append(DNA(list_size))


def nextGeneration():
    for dna in population:
        dna.calculateFitness(target)
    
    newPopulation = []

    for i in range(pop_size):
        parentA = weightedSelection()
        parentB = weightedSelection()

        child = parentA.crossover(parentB)

        child.mutate(mutateRate)

        newPopulation.append(child)

    return newPopulation

setup()

generation = 0
found = False

while not found:
    # Calculate fitness
    for dna in population:
        dna.calculateFitness(target)

    # Find best DNA
    best = max(population, key=lambda dna: dna.fitness)

    bestSum = sum(best.genes)
    difference = abs(bestSum - target)

    print(
        "Generation:", generation,
        "Best sum:", bestSum,
        "Difference:", difference
    )

    # Close enough to target
    if difference == 0:
        found = True
        print("FOUND!")
        print(best.genes)
        print("Sum:", bestSum)

    else:
        population = nextGeneration()
        generation += 1
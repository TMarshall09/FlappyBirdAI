import pygame as pg
import random
from ai import Network, get_inputs, nextGeneration, weightedSelection

pg.init()

clock = pg.time.Clock()
fps = 60

screenWidth = 864
screenHeight = 936

screen = pg.display.set_mode((screenWidth,screenHeight))
pg.display.set_caption('Flappy AI')

bg = pg.image.load('img/bg.png')
ground = pg.image.load('img/ground.png')
buttonimg = pg.image.load('img/restart.png')

font = pg.font.SysFont('Bauhaus 93', 60)
colour = (255,255,255)
smallFont = pg.font.SysFont('Bauhaus 93', 30)

#Define Ai Variables
pop_size = 300
maxScore = 0
startDelay = 1500 #ms
generationRunning = False

#Define game variables
gameOver = False
startTime = 0
groundScroll = 0
scrollSpeed = 4
pipe_gap = 150
pipeSpacing = 420
pipeTimer = 1750 #ms
lastPipe = pg.time.get_ticks() - pipeTimer
score = 0

def drawText(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img,(x,y))

def StartGeneration(birds, pipes):
    global score, lastPipe, groundScroll

    score = 0
    pass_pipe = False
    groundScroll = 0
    lastPipe = pg.time.get_ticks() - pipeTimer

    birds.empty()
    pipes.empty()

    for brain in population:
        bird = Player(
            100,
            int(screenHeight / 2),
            brain
        )
        birds.add(bird)

    return pg.time.get_ticks()
class Player(pg.sprite.Sprite):

    def __init__(self, x, y, brain):
        pg.sprite.Sprite.__init__(self)

        self.images = []
        self.index = 0
        self.counter = 0

        for num in range(1, 4):
            img = pg.image.load(f'img/bird{num}.png')
            self.images.append(img)

        self.image = self.images[self.index]
        self.rect = self.image.get_rect()
        self.rect.center = [x,y]
        self.hitbox = self.rect.copy()
        self.hitbox.width = int(self.rect.width * 0.75)
        self.hitbox.right = self.rect.right
        self.vel = 0
        self.clicked = False
        self.flying = True

        self.brain = brain

    def jump(self):
        self.vel =-10

    def update(self):
        
        if self.flying:
            #Gravity

            self.vel += 0.5
            if self.vel > 8:
                self.vel = 8

            if self.rect.bottom < 768:
                self.rect.y += int(self.vel)

        if gameOver == False:
                #Handle Animation
            self.counter += 1

            flap_cooldown = 10

            if self.counter > flap_cooldown:
                self.counter = 0
                self.index += 1

                if self.index >= len(self.images):
                    self.index = 0

            self.image = self.images[self.index]     

            #Rotate Bird
            self.image = pg.transform.rotate(self.images[self.index], self.vel * -3)  

        else:
            self.image = pg.transform.rotate(self.images[self.index], -90) 

        self.hitbox.width = int(self.rect.width)
        self.hitbox.right = self.rect.right
        self.hitbox.centery = self.rect.centery

class Pipe(pg.sprite.Sprite):

    def __init__(self, x, y, position):
        pg.sprite.Sprite.__init__(self)

        self.image = pg.image.load('img/pipe.png')
        self.rect = self.image.get_rect()

        #position 1 is top -1 bottom
        if position == 1:
            self.image = pg.transform.flip(self.image, False, True)
            self.rect.bottomleft = [x, y - int(pipe_gap / 2)]

        if position == -1:
            self.rect.topleft = [x, y + int(pipe_gap / 2)]
        self.position = position
        self.scored = False
        
    def update(self):

        self.rect.x -= scrollSpeed

        if self.rect.right < 0:
            self.kill()

class Button():
    def __init__(self, x , y, image):

        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x,y)

    def draw(self):
        action = False

        #get mouse pos
        pos = pg.mouse.get_pos()

        #check if mouse over button
        if self.rect.collidepoint(pos):

            if pg.mouse.get_pressed()[0] == 1:
                action = True

        screen.blit(self.image, (self.rect.x, self.rect.y))

        return action

bird_group = pg.sprite.Group() #keep track of all entities
pipe_group = pg.sprite.Group()

button = Button(int(screenWidth/2)- 60, int(screenHeight/2)-50, buttonimg)

generation = 0

for i in range(pop_size):
    bird_group.add(Player(100,int(screenHeight) / 2, Network([6, 8, 8, 1])))

population = [bird.brain for bird in bird_group]

generationStartTime = StartGeneration(bird_group,pipe_group)
 
run = True
while run:

    clock.tick(fps)

    screen.blit(bg, (0,0)) #Draw backround

    bird_group.draw(screen)
    bird_group.update()
    pipe_group.draw(screen)
    
    #Draw Ground
    screen.blit(ground, (groundScroll, 768))

    # Score - only use bottom pipes so each pair counts once
    for pipe in pipe_group:
        if pipe.position == -1:

            if pipe.rect.right < 100 and not pipe.scored:
                score += 1
                pipe.scored = True

    # Track highest score ever reached
    if score > maxScore:
        maxScore = score

    drawText(f"Score: {score}", font, colour, int(screenWidth / 2), 20)
    drawText(f"Best: {maxScore}", font, colour, int(screenWidth / 2), 80)

    #collision checks
    for bird in bird_group.sprites():
        for pipe in pipe_group:

            if bird.hitbox.colliderect(pipe.rect):
                bird.brain.calculateFitness(generationStartTime,score)
                bird.kill()
                break

    for bird in bird_group:
        if bird.hitbox.top < 0:
            bird.brain.calculateFitness(generationStartTime,score)
            bird.flying = False
            bird.kill()

    #Check if hit Ground
    for bird in bird_group:
        if bird.rect.bottom >= 768:
            bird.brain.calculateFitness(generationStartTime,score)
            bird.flying = False
            bird.kill()

    
    if len(pipe_group) == 0:
        spawnPipe = True

    else:
        pipes = pipe_group.sprites()
        lastPipeObject = pipes[-1]

        spawnPipe = (
            screenWidth - lastPipeObject.rect.x
            >= pipeSpacing
        )

    if spawnPipe:
        pipe_height = random.randint(-200, 200)

        btm_pipe = Pipe(
            screenWidth,
            int(screenHeight / 2) + pipe_height,
            -1
        )

        top_pipe = Pipe(
            screenWidth,
            int(screenHeight / 2) + pipe_height,
            1
        )

        pipe_group.add(btm_pipe)
        pipe_group.add(top_pipe)

    
        
    #Scroll Ground
    groundScroll -= scrollSpeed
    if abs(groundScroll) >= 35:
        groundScroll = 0
    pipe_group.update()

    if len(pipe_group) >= 2:
        for bird in bird_group:
            array = get_inputs(bird, pipe_group)

            if array is not None:
                output = bird.brain.feedforward(array)

                if output[0, 0] > 0.5:
                    bird.jump()

    if len(bird_group) == 0:

        bestFitness = max(
            brain.fitness for brain in population
        )

        averageFitness = sum(
            brain.fitness for brain in population
        ) / len(population)

        print(
            f"Generation {generation} | "
            f"Best Fitness: {bestFitness:.0f} | "
            f"Average Fitness: {averageFitness:.0f}"
        )

        population = nextGeneration(population)
        generation += 1
        generationStartTime = StartGeneration(
            bird_group,
            pipe_group
        )
    
    drawText(
    f"Generation: {generation}",
    smallFont,
    colour,
    10,
    10
    )
    drawText(
    f"Alive: {len(bird_group)}",
    smallFont,
    colour,
    10,
    45
    )

    #check for game over

    for event in pg.event.get():

        if event.type == pg.QUIT:
            run = False

    pg.display.update()

pg.quit()
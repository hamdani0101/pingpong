import turtle
import time
import random
import pygame

pygame.mixer.init()

pygame.mixer.set_num_channels(8)

bounce_sound = pygame.mixer.Sound("sound/tunetank.com_boing-digital-cartoon.wav")
score_sound = pygame.mixer.Sound("sound/tunetank.com_match-1.wav")

bounce_sound.set_volume(0.5)
score_sound.set_volume(0.7)

wn = turtle.Screen()
wn.title("Ping Pong V.2")
wn.setup(width=800, height=600)
wn.bgcolor("black")
wn.tracer(0)

score_a = 0
score_b = 0

paddle_a = turtle.Turtle()
paddle_a.speed(0)
paddle_a.shape("square")
paddle_a.color("white")
paddle_a.shapesize(stretch_wid=5, stretch_len=0.5)
paddle_a.penup()
paddle_a.goto(-350, 0)

paddle_b = turtle.Turtle()
paddle_b.speed(0)
paddle_b.shape("square")
paddle_b.color("white")
paddle_b.shapesize(stretch_wid=5, stretch_len=0.5)
paddle_b.penup()
paddle_b.goto(350, 0)

BASE_SPEED = 0.35
SPEED_MULTIPLIER = 1.25
MIN_SPEED = 0.3
MAX_SPEED = 2.0

ball = turtle.Turtle()
ball.speed(0)
ball.shape("circle")
ball.shapesize(stretch_wid=0.8, stretch_len=0.8)
ball.color("white")
ball.penup()
ball.goto(0, 0)
ball.dx = BASE_SPEED
ball.dy = -BASE_SPEED

pen=turtle.Turtle()
pen.speed(0)
pen.color("white")
pen.penup()
pen.goto(0, 260)
pen.hideturtle()
pen.write("Player: 0  Computer: 0", align="center", font=("Courier", 20, "normal"))

def paddle_a_up():
    y = paddle_a.ycor()
    y += 20
    paddle_a.sety(y)

def paddle_a_down():
    y = paddle_a.ycor()
    y -= 20
    paddle_a.sety(y)
    
def normalize_speed():
    speed = (ball.dx**2 + ball.dy**2) ** 0.5

    if speed < MIN_SPEED:
        factor = MIN_SPEED / speed
        ball.dx *= factor
        ball.dy *= factor
    
    if speed > MAX_SPEED:
        factor = MAX_SPEED / speed
        ball.dx *= factor
        ball.dy *= factor
    
def paddle_b_ai():
    if ball.dx <= 0:
        return

    target_y = predict_ball_y()
    
    if paddle_b.ycor() < target_y:
        paddle_b.sety(max(min(paddle_b.ycor() + 5, 250), -250))
    elif paddle_b.ycor() > target_y:
        paddle_b.sety(max(min(paddle_b.ycor() - 5, 250), -250))
            
def predict_ball_y():
    x = ball.xcor()
    y = ball.ycor()
    dx = ball.dx
    dy = ball.dy

    steps = 0
    while x < 350 and dx > 0 and steps < 2000:
        x += dx
        y += dy

        if y > 290:
            y = 290
            dy *= -1
        elif y < -290:
            y = -290
            dy *= -1

        steps += 1

    return y

wn.listen()
wn.onkeypress(paddle_a_up, "w")
wn.onkeypress(paddle_a_down, "s")

collision_cooldown = 0

while True:
    wn.update()
    time.sleep(0.01) 

    ball.setx(ball.xcor() + ball.dx)
    ball.sety(ball.ycor() + ball.dy)

    if (ball.ycor() > 290):
        ball.sety(290)
        ball.dy *= -1
        bounce_sound.play()

    if (ball.ycor() < -290):
        ball.sety(-290)
        ball.dy *= -1
        bounce_sound.play()

    if (ball.xcor() > 390):
        ball.goto(0, 0)

        ball.dx = BASE_SPEED if random.choice([True, False]) else -BASE_SPEED
        ball.dy = random.choice([-BASE_SPEED, BASE_SPEED])
        pen.clear()
        score_sound.play()
        score_a += 1
        pen.write("Player: {}  Computer: {}".format(score_a, score_b), align="center", font=("Courier", 20, "normal"))

    if (ball.xcor() < -390):
        ball.goto(0, 0)

        ball.dx = BASE_SPEED if random.choice([True, False]) else -BASE_SPEED
        ball.dy = random.choice([-BASE_SPEED, BASE_SPEED])
        pen.clear()
        score_sound.play()
        score_b += 1
        pen.write("Player: {}  Computer: {}".format(score_a, score_b), align="center", font=("Courier", 20, "normal"))

    if ball.dx > 0:
        paddle_b_ai()

    if (335 < ball.xcor() < 355) and ball.dx > 0 and collision_cooldown <= 0 and (paddle_b.ycor() - 50 < ball.ycor() < paddle_b.ycor() + 50):
        ball.setx(335)

        relative_y = (ball.ycor() - paddle_b.ycor()) / 50

        ball.dx = -abs(ball.dx)
        ball.dy = relative_y * 1.2
        ball.dx *= SPEED_MULTIPLIER
        ball.dy *= SPEED_MULTIPLIER

        ball.dy = max(min(ball.dy, 1.5), -1.5)

        if abs(ball.dy) < 0.3:
            ball.dy = 0.3 if ball.dy >= 0 else -0.3
        
        normalize_speed()
        
        collision_cooldown = 10
        bounce_sound.play()

    if (-355 < ball.xcor() < -335) and ball.dx < 0 and collision_cooldown <= 0 and (paddle_a.ycor() - 50 < ball.ycor() < paddle_a.ycor() + 50):
        ball.setx(-335)

        relative_y = (ball.ycor() - paddle_a.ycor()) / 50

        ball.dx = abs(ball.dx)
        ball.dy = relative_y * 1.2
        ball.dx *= SPEED_MULTIPLIER
        ball.dy *= SPEED_MULTIPLIER

        ball.dy = max(min(ball.dy, 1.5), -1.5)

        if abs(ball.dy) < 0.3:
            ball.dy = 0.3 if ball.dy >= 0 else -0.3

        normalize_speed()
        
        collision_cooldown = 10
        bounce_sound.play()
    
    collision_cooldown = max(0, collision_cooldown - 1)
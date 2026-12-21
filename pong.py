import logging
import random
import time
import turtle

from controller import AIController, BarController, ScoreController, SoundController

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Screen setup
wn = turtle.Screen()
wn.title("Ping Pong V.2")
wn.setup(width=800, height=600)
wn.bgcolor("black")
wn.tracer(0)

# Controllers
sound_controller = SoundController()
sound_controller.load_sound("bounce", "sound/tunetank.com_boing-digital-cartoon.wav", volume=0.5)
sound_controller.load_sound("score", "sound/tunetank.com_match-1.wav", volume=0.7)

score_controller = ScoreController(
    color="white",
    font=("Courier", 20, "normal"),
    position=(0, 260),
    left_label="Player",
    right_label="Computer",
)

paddle_a = BarController(
    screen=wn,
    x=-350,
    y=0,
    width_stretch=0.5,
    height_stretch=5.0,
    color="white",
    move_speed=20,
)
paddle_b = BarController(
    screen=wn,
    x=350,
    y=0,
    width_stretch=0.5,
    height_stretch=5.0,
    color="white",
    move_speed=20,
)

ai_controller = AIController(reaction_speed=5.0, difficulty="normal")

# Ball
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

collision_cooldown = 0


def normalize_speed() -> None:
    speed = (ball.dx**2 + ball.dy**2) ** 0.5
    if speed == 0:
        return

    if speed < MIN_SPEED:
        factor = MIN_SPEED / speed
        ball.dx *= factor
        ball.dy *= factor

    if speed > MAX_SPEED:
        factor = MAX_SPEED / speed
        ball.dx *= factor
        ball.dy *= factor


def reset_ball() -> None:
    ball.goto(0, 0)
    ball.dx = BASE_SPEED if random.choice([True, False]) else -BASE_SPEED
    ball.dy = random.choice([-BASE_SPEED, BASE_SPEED])


def handle_paddle_collision(paddle: BarController, is_right_paddle: bool) -> None:
    global collision_cooldown

    if is_right_paddle:
        ball.setx(paddle.xcor() - 15)
        relative_y = (ball.ycor() - paddle.ycor()) / 50
        ball.dx = -abs(ball.dx)
    else:
        ball.setx(paddle.xcor() + 15)
        relative_y = (ball.ycor() - paddle.ycor()) / 50
        ball.dx = abs(ball.dx)

    ball.dy = relative_y * 1.2
    ball.dx *= SPEED_MULTIPLIER
    ball.dy *= SPEED_MULTIPLIER
    ball.dy = max(min(ball.dy, 1.5), -1.5)

    if abs(ball.dy) < 0.3:
        ball.dy = 0.3 if ball.dy >= 0 else -0.3

    normalize_speed()
    collision_cooldown = 10
    sound_controller.play("bounce")


# Input bindings (kept simple; handlers delegate to bar controller)
wn.listen()
wn.onkeypress(paddle_a.move_up, "w")
wn.onkeypress(paddle_a.move_down, "s")

logger.info("Ping Pong started.")

while True:
    wn.update()
    time.sleep(0.01)

    # Ball movement
    ball.setx(ball.xcor() + ball.dx)
    ball.sety(ball.ycor() + ball.dy)

    # Top/bottom wall collisions
    if ball.ycor() > 290:
        ball.sety(290)
        ball.dy *= -1
        sound_controller.play("bounce")

    if ball.ycor() < -290:
        ball.sety(-290)
        ball.dy *= -1
        sound_controller.play("bounce")

    # Right goal (player scores)
    if ball.xcor() > 390:
        reset_ball()
        score_controller.add_point_a()
        sound_controller.play("score")

    # Left goal (computer scores)
    if ball.xcor() < -390:
        reset_ball()
        score_controller.add_point_b()
        sound_controller.play("score")

    # AI movement (bar follows ball target but is clamped inside canvas)
    if ball.dx > 0:
        ai_controller.update(ball, paddle_b, target_x=paddle_b.xcor())

    # Keep both bars fully inside the canvas (handles resize/movement edge cases)
    paddle_a.clamp_to_canvas()
    paddle_b.clamp_to_canvas()

    # Paddle collisions (preserve original hit windows/behavior)
    if (
        (335 < ball.xcor() < 355)
        and ball.dx > 0
        and collision_cooldown <= 0
        and (paddle_b.ycor() - 50 < ball.ycor() < paddle_b.ycor() + 50)
    ):
        handle_paddle_collision(paddle_b, is_right_paddle=True)

    if (
        (-355 < ball.xcor() < -335)
        and ball.dx < 0
        and collision_cooldown <= 0
        and (paddle_a.ycor() - 50 < ball.ycor() < paddle_a.ycor() + 50)
    ):
        handle_paddle_collision(paddle_a, is_right_paddle=False)

    collision_cooldown = max(0, collision_cooldown - 1)

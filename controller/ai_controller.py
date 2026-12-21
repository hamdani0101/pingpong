import logging
from typing import Any


class AIController:
    """Controls AI paddle movement and ball trajectory prediction."""

    def __init__(
        self,
        reaction_speed: float = 5.0,
        difficulty: str = "normal",
        track_x_threshold: float = 0.0,
    ) -> None:
        self._logger = logging.getLogger(__name__)
        self._difficulty = difficulty
        self._reaction_speed = float(reaction_speed)
        self._track_x_threshold = float(track_x_threshold)
        self._state = "idle"  # idle | tracking
        self.set_difficulty(difficulty)

    @property
    def state(self) -> str:
        return self._state

    @property
    def reaction_speed(self) -> float:
        return self._reaction_speed

    def set_difficulty(self, difficulty: str) -> None:
        """Configure AI speed using a named difficulty preset."""
        presets = {
            "easy": 3.0,
            "normal": 5.0,
            "hard": 7.0,
        }
        self._difficulty = difficulty
        self._reaction_speed = presets.get(difficulty, self._reaction_speed)

    def update(self, ball: Any, paddle: Any, target_x: float = 350) -> str:
        """Move paddle toward predicted ball position when ball approaches."""
        try:
            ball_dx = float(getattr(ball, "dx"))
        except Exception:
            self._logger.exception("Ball is missing dx; skipping AI update.")
            self._state = "idle"
            return self._state

        if ball_dx <= self._track_x_threshold:
            self._state = "idle"
            # Clamp defensively in case canvas was resized.
            if hasattr(paddle, "clamp_to_canvas"):
                paddle.clamp_to_canvas()
            return self._state

        self._state = "tracking"
        target_y = self.predict_ball_y(ball, target_x=target_x)

        current_y = float(paddle.ycor())
        if current_y < target_y:
            paddle.set_y(current_y + self._reaction_speed)
        elif current_y > target_y:
            paddle.set_y(current_y - self._reaction_speed)
        else:
            # Keep position valid even when no movement is needed.
            if hasattr(paddle, "clamp_to_canvas"):
                paddle.clamp_to_canvas()

        return self._state

    def predict_ball_y(
        self,
        ball: Any,
        target_x: float = 350,
        top_bound: float = 290,
        bottom_bound: float = -290,
        max_steps: int = 2000,
    ) -> float:
        """Predict where the ball will be vertically when it reaches target_x."""
        try:
            x = float(ball.xcor())
            y = float(ball.ycor())
            dx = float(getattr(ball, "dx"))
            dy = float(getattr(ball, "dy"))
        except Exception:
            self._logger.exception("Ball is missing position/velocity; using paddle fallback.")
            return 0.0

        steps = 0
        while x < target_x and dx > 0 and steps < max_steps:
            x += dx
            y += dy

            if y > top_bound:
                y = top_bound
                dy *= -1
            elif y < bottom_bound:
                y = bottom_bound
                dy *= -1

            steps += 1

        return y

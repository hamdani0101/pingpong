import logging
import turtle


class ScoreController:
    """Manages score state and on-screen score display."""

    def __init__(
        self,
        color: str = "white",
        font: tuple[str, int, str] = ("Courier", 20, "normal"),
        position: tuple[float, float] = (0, 260),
        left_label: str = "Player",
        right_label: str = "Computer",
    ) -> None:
        self._logger = logging.getLogger(__name__)
        self._left_label = left_label
        self._right_label = right_label
        self._font = font
        self._position = position
        self._score_a = 0
        self._score_b = 0
        self._high_score = 0

        self._pen = turtle.Turtle()
        self._pen.speed(0)
        self._pen.color(color)
        self._pen.penup()
        self._pen.goto(self._position[0], self._position[1])
        self._pen.hideturtle()
        self.render()

    @property
    def score_a(self) -> int:
        return self._score_a

    @property
    def score_b(self) -> int:
        return self._score_b

    @property
    def high_score(self) -> int:
        return self._high_score

    def add_point_a(self, points: int = 1) -> None:
        self._score_a = max(0, self._score_a + int(points))
        self._update_high_score()
        self.render()

    def add_point_b(self, points: int = 1) -> None:
        self._score_b = max(0, self._score_b + int(points))
        self._update_high_score()
        self.render()

    def reset_scores(self) -> None:
        self._score_a = 0
        self._score_b = 0
        self.render()

    def _update_high_score(self) -> None:
        self._high_score = max(self._high_score, self._score_a, self._score_b)

    def render(self) -> None:
        """Redraw the score display."""
        self._pen.clear()
        self._pen.write(
            f"{self._left_label}: {self._score_a}  {self._right_label}: {self._score_b}",
            align="center",
            font=self._font,
        )

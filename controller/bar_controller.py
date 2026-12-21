import logging
import turtle


class BarController:
    """Manages a game bar/paddle (position, size, movement, and canvas clamping)."""

    DEFAULT_TURTLE_SHAPE_PX = 20  # turtle square shape base size in pixels

    def __init__(
        self,
        screen: turtle.Screen,
        x: float = 0,
        y: float = 0,
        width_stretch: float = 0.5,
        height_stretch: float = 5.0,
        color: str = "white",
        shape: str = "square",
        move_speed: float = 20.0,
    ) -> None:
        self._logger = logging.getLogger(__name__)
        if screen is None:
            raise ValueError("screen is required")

        self._screen = screen
        self._move_speed = float(move_speed)

        self._turtle = turtle.Turtle()
        self._turtle.speed(0)
        self._turtle.shape(shape)
        self._turtle.color(color)
        self._turtle.shapesize(stretch_wid=height_stretch, stretch_len=width_stretch)
        self._turtle.penup()
        self._turtle.goto(x, y)
        self.clamp_to_canvas()

    @property
    def turtle(self) -> turtle.Turtle:
        """Underlying turtle object (used for compatibility with existing logic)."""
        return self._turtle

    @property
    def x(self) -> float:
        return self._turtle.xcor()

    @property
    def y(self) -> float:
        return self._turtle.ycor()

    @property
    def move_speed(self) -> float:
        return self._move_speed

    @move_speed.setter
    def move_speed(self, value: float) -> None:
        self._move_speed = max(0.0, float(value))

    def get_size_px(self) -> tuple[float, float]:
        """Return (width_px, height_px) for the current bar shape."""
        stretch_wid, stretch_len, _ = self._turtle.shapesize()
        width_px = float(stretch_len) * self.DEFAULT_TURTLE_SHAPE_PX
        height_px = float(stretch_wid) * self.DEFAULT_TURTLE_SHAPE_PX
        return width_px, height_px

    def get_canvas_bounds(self) -> tuple[float, float]:
        """Return canvas half-bounds (half_width, half_height) in turtle coords."""
        width = float(self._screen.window_width())
        height = float(self._screen.window_height())
        return width / 2, height / 2

    def clamp_to_canvas(self) -> None:
        """Keep the entire bar inside the canvas, accounting for its width/height."""
        half_w, half_h = self.get_canvas_bounds()
        width_px, height_px = self.get_size_px()
        half_bar_w = width_px / 2
        half_bar_h = height_px / 2

        # Centered-coordinate canvas: valid center range keeps full bar visible.
        min_x = -half_w + half_bar_w
        max_x = half_w - half_bar_w
        min_y = -half_h + half_bar_h
        max_y = half_h - half_bar_h

        clamped_x = max(min_x, min(self._turtle.xcor(), max_x))
        clamped_y = max(min_y, min(self._turtle.ycor(), max_y))
        self._turtle.goto(clamped_x, clamped_y)

    def move_up(self, amount: float | None = None) -> None:
        step = self._move_speed if amount is None else float(amount)
        self._turtle.sety(self._turtle.ycor() + step)
        self.clamp_to_canvas()

    def move_down(self, amount: float | None = None) -> None:
        step = self._move_speed if amount is None else float(amount)
        self._turtle.sety(self._turtle.ycor() - step)
        self.clamp_to_canvas()

    def move_to(self, x: float, y: float) -> None:
        self._turtle.goto(x, y)
        self.clamp_to_canvas()

    def set_position(self, x: float, y: float) -> None:
        self.move_to(x, y)

    def set_y(self, y: float) -> None:
        self._turtle.sety(y)
        self.clamp_to_canvas()

    def set_x(self, x: float) -> None:
        self._turtle.setx(x)
        self.clamp_to_canvas()

    def set_color(self, color: str) -> None:
        self._turtle.color(color)

    def ycor(self) -> float:
        return self._turtle.ycor()

    def xcor(self) -> float:
        return self._turtle.xcor()

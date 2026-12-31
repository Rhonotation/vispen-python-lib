"""
Vispen v1.6

Ugh, if you really want to look at the docs, look at the GitHub repo. I am not pasting +1250 lines of docs into this +1250-line source file.
"""
from __future__ import annotations
from typing import Sequence
import time
import tkinter
import turtle
import random
import numpy as np # For matrix multiplication (rotations). Yes, linear algebra exists here.
from typing import Any, Dict, List, Optional
from vispen import utils

tkinter.NoDefaultRoot()

def MonteCarlo(hitbox : Hitbox | HitboxObject, samples: int = 100, bound: Optional[List[Coord]]=None):
    """Turns a hitbox into a hitbox object of points using Monte Carlo sampling."""
    if bound is None:
        bound = [Coord(0, 0), Coord(1, 1)]
    points = []
    for _ in range(samples):
        x = bound[0].x + (bound[1].x - bound[0].x) * random.random()
        y = bound[0].y + (bound[1].y - bound[0].y) * random.random()
        point = Coord(x, y)
        if hitbox.intersects(HitboxPoint(None, point, hitbox.master)):
            points.append(point)
    return Hitbox(points, hitbox.master)

class Coord:
    """Class for coordinates that behave like complex numbers."""

    def __init__(self, x: int | float, y: int | float) -> None:
        """Initialize a coordinate at (x, y)."""
        self.x: float = float(x)
        self.y: float = float(y)

    def __str__(self) -> str:
        """Return string representation of the coordinate."""
        return f"Coord({self.x}, {self.y})"

    def __repr__(self) -> str:
        """Return string representation of the coordinate."""
        return f"Coord({self.x}, {self.y})"

    def __add__(self, other: Coord) -> Coord:
        """Add two coordinates."""
        if not isinstance(other, Coord):
            raise ValueError(
                f"Attempted to add Coord to {type(other).__name__}. "
                "Can only add Coord to Coord."
            )
        return Coord(self.x + other.x, self.y + other.y)

    def __iadd__(self, other: Coord) -> Coord:
        """Add a coordinate to self in-place."""
        if not isinstance(other, Coord):
            raise ValueError(
                f"Attempted to add Coord to {type(other).__name__}. "
                "Can only add Coord to Coord."
            )
        self.x += other.x
        self.y += other.y
        return self

    def __mul__(self, other: Coord | int | float | np.matrix | Rotation | List[Rotation]) -> Coord:
        """Multiply two coordinates, or a coordinate by a scalar. Also handles rotations and linear transformations (2x2 matrices)."""
        if isinstance(other, (int, float)):
            return Coord(self.x * other, self.y * other)
        elif isinstance(other, Coord):
            return Coord(
                self.x * other.x - self.y * other.y,
                self.x * other.y + self.y * other.x,
            )
        elif isinstance(other, np.matrix):
            vec = np.matrix([[self.x], [self.y]])
            result = other * vec
            return Coord(result[0, 0], result[1, 0])
        elif isinstance(other, Rotation):
            return other.pivot + (self - other.pivot) * other.rot_matrix()
        elif isinstance(other, list) and all(isinstance(r, Rotation) for r in other):
            result = self
            for r in other:
                result = result * r
            return result
        elif isinstance(other, list) and len(other) == 0:
            return self
        else:
            raise ValueError(
                f"Attempted to multiply Coord by {type(other).__name__}. "
                "Can only multiply Coord by int, float, Coord, np.matrix, Rotation, or List[Rotation]."
            )

    def __sub__(self, other: Coord) -> Coord:
        """Subtract one coordinate from another."""
        if not isinstance(other, Coord):
            raise ValueError(
                f"Attempted to subtract {type(other).__name__} from Coord. "
                "Can only subtract Coord from Coord."
            )
        return Coord(self.x - other.x, self.y - other.y)

    def __truediv__(self, other: Coord | int | float) -> Coord:
        """Divide one coordinate by another or by a scalar."""
        if isinstance(other, (int, float)):
            return Coord(self.x / other, self.y / other)
        elif isinstance(other, Coord):
            denom = other.x**2 + other.y**2
            if denom == 0:
                raise ValueError("Attempted to divide by zero Coord.")
            return Coord(
                (self.x * other.x + self.y * other.y) / denom,
                (self.y * other.x - self.x * other.y) / denom,
            )
        else:
            raise ValueError(
                f"Attempted to divide Coord by {type(other).__name__}. "
                "Can only divide Coord by int, float, or Coord."
            )


class RGB(Coord):
    def __init__(self, r: float, g: float, b: float) -> None:
        self.r: float = r
        self.g: float = g
        self.b: float = b

    def __repr__(self) -> str:
        return f"RGB(r={self.r}, g={self.g}, b={self.b})"

    def __str__(self) -> str:
        return f"#{int(self.r):02x}{int(self.g):02x}{int(self.b):02x}"

    def clamp(self) -> RGB:
        """Clamp the RGB values to the range [0, 255]."""
        self.r = max(0, min(255, self.r))
        self.g = max(0, min(255, self.g))
        self.b = max(0, min(255, self.b))
        return self

    def __add__(self, other: RGB) -> RGB:
        """Add two RGB colors."""
        if not isinstance(other, RGB):
            raise ValueError(
                f"Attempted to add {type(other).__name__} to RGB. "
                "Can only add RGB to RGB."
            )
        return RGB(self.r + other.r, self.g + other.g, self.b + other.b).clamp()

    def __iadd__(self, other: RGB) -> RGB:
        """In-place addition of two RGB colors."""
        if not isinstance(other, RGB):
            raise ValueError(
                f"Attempted to add {type(other).__name__} to RGB. "
                "Can only add RGB to RGB."
            )
        self.r += other.r
        self.g += other.g
        self.b += other.b
        return self.clamp()

    def __mul__(self, other: int |float) -> RGB:
        """Multiply the RGB color by a scalar."""
        if not isinstance(other, (int, float)):
            raise ValueError(
                f"Attempted to multiply RGB by {type(other).__name__}. "
                "Can only multiply RGB by int or float."
            )
        return RGB(self.r * other, self.g * other, self.b * other).clamp()

    def __sub__(self, other: RGB) -> RGB:
        """Subtract two RGB colors."""
        if not isinstance(other, RGB):
            raise ValueError(
                f"Attempted to subtract {type(other).__name__} from RGB. "
                "Can only subtract RGB from RGB."
            )
        return RGB(self.r - other.r, self.g - other.g, self.b - other.b).clamp()


class Rotation:
    def __init__(self, pivot : Coord, angle: float) -> None:
        self.pivot: Coord = pivot
        self.angle: float = angle

    def rot_by(self, angle: float) -> Rotation:
        self.angle += angle
        return self

    def rot_to(self, angle: float) -> Rotation:
        self.angle = angle
        return self

    def rot_matrix(self) -> np.matrix:
        return np.matrix([
            [np.cos(self.angle), -np.sin(self.angle)],
            [np.sin(self.angle), np.cos(self.angle)]
        ])


class Shape:
    """Base class for drawable shapes."""

    def __init__(self, origin: Coord, specs: Optional[Dict[str, Any]] = None) -> None:
        """
        Initialize the shape.

        origin: relative origin of the shape.
        specs: drawing specifications (color, fill_color, width, etc.).
        """
        self.origin: Coord = origin
        self.specs: Dict[str, Any] = specs if specs is not None else {}

    def modify_specs(self, new_specs: Dict[str, Any]) -> None:
        """Update the shape's drawing specifications."""
        self.specs.update(new_specs)

    def shift(self, point: Coord) -> None:
        """Shift the shape by a coordinate acting as a vector."""
        raise NotImplementedError("Subclasses must implement the shift method.")

    def draw(self, master: Display | Screen, specs: dict | None = None, shift: Coord = Coord(0, 0), rots: List[Rotation] = []) -> None:
        """Draw the shape using the given master."""
        raise NotImplementedError("Subclasses must implement the draw method.")


class Text(Shape):
    """Text shape."""

    def __init__(self, origin: Coord, text: str, specs: Optional[Dict[str, Any]] = None) -> None:
        """
        Initialize text.

        origin: relative origin.
        text: string to display.
        specs: drawing specifications.
        """
        super().__init__(origin, specs)
        self.text: str = text

    def shift(self, point: Coord) -> None:
        """Shift the text by a coordinate acting as a vector."""
        self.origin = self.origin + point

    def draw(self, master: "Display | Screen", specs: Optional[Dict[str, Any]] = None, shift: Coord = Coord(0, 0), rots: List[Rotation] = []) -> None:
        """Draw the text using the given master."""
        if specs is None:
            specs = self.specs
        master.create_text((self.origin + shift) * rots, self.text, specs)


class Segment(Shape):
    """Line segment shape."""

    def __init__(self, origin: Coord, end: Coord, specs: Optional[Dict[str, Any]] = None) -> None:
        """Initialize a segment from origin to end."""
        super().__init__(origin, specs)
        self.end: Coord = end

    def shift(self, point: Coord) -> None:
        """Shift the segment by a coordinate acting as a vector."""
        self.origin = self.origin + point
        self.end = self.end + point

    def draw(self, master: "Display | Screen", specs: Optional[Dict[str, Any]] = None, shift: Coord = Coord(0, 0), rots: List[Rotation] = []) -> None:
        """Draw the segment using the given master."""
        if specs is None:
            specs = self.specs
        master.create_line((self.origin + shift) * rots, (self.end + shift) * rots, specs)


class Rect(Shape):
    """Rectangle shape."""

    def __init__(self, origin: Coord, top_right: Coord, specs: Optional[Dict[str, Any]] = None) -> None:
        """Initialize a rectangle from origin to top_right."""
        super().__init__(origin, specs)
        self.top_right: Coord = top_right

    def shift(self, point: Coord) -> None:
        """Shift the rectangle by a coordinate acting as a vector."""
        self.origin = self.origin + point
        self.top_right = self.top_right + point

    def draw(self, master: "Display | Screen", specs: Optional[Dict[str, Any]] = None, shift: Coord = Coord(0, 0), rots: List[Rotation] = []) -> None:
        """Draw the rectangle using the given master."""
        if specs is None:
            specs = self.specs
        master.create_rectangle((self.origin + shift) * rots, (self.top_right + shift) * rots, specs)


class Circle(Shape):
    """Circle shape."""

    def __init__(self, origin: Coord, radius: int | float, specs: Optional[Dict[str, Any]] = None) -> None:
        """Initialize a circle at origin with given radius."""
        super().__init__(origin, specs)
        self.radius: float = float(radius)

    def shift(self, point: Coord) -> None:
        """Shift the circle by a coordinate acting as a vector."""
        self.origin = self.origin + point

    def draw(self, master: "Display | Screen", specs: Optional[Dict[str, Any]] = None, shift: Coord = Coord(0, 0), rots: List[Rotation] = []) -> None:
        """Draw the circle using the given master."""
        if specs is None:
            specs = self.specs
        master.create_circle((self.origin + shift) * rots, self.radius, specs)


class Polygon(Shape):
    """Polygon shape."""

    def __init__(self, points: List[Coord], specs: Optional[Dict[str, Any]] = None) -> None:
        """Initialize a polygon with a list of points."""
        super().__init__(points[0] if points else Coord(0, 0), specs)
        self.points: List[Coord] = points

    def shift(self, point: Coord) -> None:
        """Shift the polygon by a coordinate acting as a vector."""
        self.origin = self.origin + point
        self.points = [z + point for z in self.points]

    def draw(self, master: "Display | Screen", specs: Optional[Dict[str, Any]] = None, shift: Coord = Coord(0, 0), rots: List[Rotation] = []) -> None:
        """Draw the polygon using the given master."""
        if specs is None:
            specs = self.specs
        master.create_polygon([(point + shift) * rots for point in self.points], specs)


class Hitbox:
    """Hitbox composed of shapes for collision detection."""

    def __init__(self, shapes: List[HitboxObject | Hitbox], master: Display | Screen) -> None:
        """Initialize a hitbox with a list of hitbox shapes."""
        self.shapes: List[HitboxObject | Hitbox] = shapes
        self.master: Display | Screen = master

    def add_hitboxobject(self, shape:HitboxObject | Hitbox) -> None:
        """Adds an object to the hitbox."""
        self.shapes.append(shape)

    def shift(self, point: Coord) -> None:
        """Shift all shapes in the hitbox."""
        for shape in self.shapes:
            shape.shift(point)

    def intersects(self, other: "Hitbox | HitboxObject") -> bool:
        """Check intersection with another hitbox or hitbox object."""
        if isinstance(other, HitboxObject):
            for shape in self.shapes:
                if shape.intersects(other):
                    return True
            return False
        elif isinstance(other, Hitbox):
            for shape1 in self.shapes:
                for shape2 in other.shapes:
                    if shape1.intersects(shape2):
                        return True
            return False
        else:
            raise NotImplementedError("Intersection not implemented for this shape type.")

    def on_mouse(self) -> bool:
        """Check intersection with mouse."""
        for shape in self.shapes:
            if shape.intersects(shape.master.get_mouse_as_hitbox()):
                return True
        return False


class HitboxObject:
    """Base class for hitbox shapes."""

    def __init__(self, hitbox: Optional[Hitbox], origin: Coord, master: Display) -> None:
        """Initialize a hitbox object."""
        self.hitbox: Optional[Hitbox] = hitbox
        self.origin: Coord = origin
        self.master: Display = master

    def convert(self) -> Coord:
        """Convert local origin to screen coordinates."""
        return self.master.convert(self.origin)

    def shift(self, point: Coord) -> None:
        """Shift the hitbox object."""
        raise NotImplementedError("Subclasses must implement the shift method.")

    def intersects(self, other: "HitboxObject | Hitbox") -> bool:
        """Check intersection with another hitbox object or hitbox."""
        raise NotImplementedError("Subclasses must implement the intersects method.")

    def on_mouse(self) -> bool:
        """Check intersection with mouse."""
        return self.intersects(self.master.get_mouse_as_hitbox())


class HitboxRect(HitboxObject):
    """Rectangular hitbox."""

    def __init__(self, hitbox: Optional[Hitbox], origin: Coord, top_right: Coord, master: Display) -> None:
        """Initialize a rectangular hitbox."""
        super().__init__(hitbox, origin, master)
        self.top_right: Coord = top_right

    def shift(self, point: Coord) -> None:
        """Shift the rectangular hitbox."""
        self.origin = self.origin + point
        self.top_right = self.top_right + point

    def convert(self) -> tuple[Coord, Coord, Coord, Coord]:
        """Convert rectangle corners to screen coordinates."""
        return self.master.convert(self.origin), self.master.convert(self.top_right), self.master.convert(Coord(self.origin.x, self.top_right.y)), self.master.convert(Coord(self.top_right.x, self.origin.y))

    def intersects(self, other: "HitboxObject | Hitbox") -> bool:
        """Check intersection with another hitbox object or hitbox."""
        if isinstance(other, HitboxRect):
            return not (
                self.convert()[1].x < other.convert()[0].x
                or self.convert()[0].x > other.convert()[1].x
                or self.convert()[1].y < other.convert()[0].y
                or self.convert()[0].y > other.convert()[1].y
            )
        elif isinstance(other, HitboxCircle):
            closest_x = max(self.convert()[0].x, min(other.origin.x, self.convert()[1].x))
            closest_y = max(self.convert()[0].y, min(other.origin.y, self.convert()[1].y))
            distance = utils.distance(Coord(closest_x, closest_y), other.origin)
            return distance < other.convertrad()
        elif isinstance(other, HitboxPoint):
            return (
                other.convert().x >= self.convert()[0].x
                and other.convert().x <= self.convert()[1].x
                and other.convert().y >= self.convert()[0].y
                and other.convert().y <= self.convert()[1].y
            )
        elif isinstance(other, Hitbox):
            for shape in other.shapes:
                if self.intersects(shape):
                    return True
            return False
        elif isinstance(other, HitboxTriangle):
            segment_intersection_list = [utils.segments_intersect(Q1, Q2, P1, P2) for Q1, Q2 in zip([other.convert()[0], other.convert()[1], other.convert()[2]], [other.convert()[1], other.convert()[2], other.convert()[0]]) for P1, P2 in zip([self.convert()[0], self.convert()[2], self.convert()[1], self.convert()[3]], [self.convert()[2], self.convert()[1], self.convert()[3], self.convert()[0]])]
            segment_intersection = any(segment_intersection_list)
            return (self.intersects(other.pointhitbox(0)) or self.intersects(other.pointhitbox(1)) or self.intersects(other.pointhitbox(2))) or (other.intersects(self.pointhitbox(0)) or other.intersects(self.pointhitbox(1)) or other.intersects(self.pointhitbox(2)) or other.intersects(self.pointhitbox(3))) or segment_intersection
        else:
            raise NotImplementedError("Intersection not implemented for this shape type.")

    def pointhitbox(self, point):
        """Gets a point of self as a HitboxPoint."""
        #21
        #03
        if point == 0:
            return HitboxPoint(self.hitbox, self.origin, self.master)
        if point == 1:
            return HitboxPoint(self.hitbox, self.top_right, self.master)
        if point == 2:
            return HitboxPoint(self.hitbox, Coord(self.origin.x, self.top_right.y), self.master)
        if point == 3:
            return HitboxPoint(self.hitbox, Coord(self.top_right.x, self.origin.y), self.master)
        else:
            raise KeyError("Point does not exist.")

class HitboxCircle(HitboxObject):
    """Circular hitbox."""

    def __init__(self, hitbox: Optional[Hitbox], origin: Coord, radius: int | float, master: Display | Screen) -> None:
        """Initialize a circular hitbox."""
        super().__init__(hitbox, origin, master)
        self.radius: float = float(radius)

    def shift(self, point: Coord) -> None:
        """Shift the circular hitbox."""
        self.origin = self.origin + point

    def convert(self) -> Coord:
        """Convert circle center to screen coordinates."""
        return self.master.convert(self.origin)

    def convertrad(self) -> float:
        """Convert circle radius to screen radius."""
        try:
            return self.master.zoom_factor * self.radius # type: ignore
        except AttributeError:
            return self.radius

    def intersects(self, other: "HitboxObject | Hitbox") -> bool:
        """Check intersection with another hitbox object or hitbox."""
        if isinstance(other, HitboxCircle):
            distance = utils.distance(self.convert(), other.convert())
            return distance < (self.convertrad() + other.convertrad())
        elif isinstance(other, HitboxRect):
            closest_x = max(other.convert()[0].x, min(self.convert().x, other.convert()[1].x))
            closest_y = max(other.convert()[0].y, min(self.convert().y, other.convert()[1].y))
            distance = utils.distance(self.convert(), Coord(closest_x, closest_y))
            return distance < self.radius
        elif isinstance(other, HitboxPoint):
            distance = utils.distance(self.convert(), other.convert())
            return distance < self.radius
        elif isinstance(other, Hitbox):
            for shape in other.shapes:
                if self.intersects(shape):
                    return True
            return False
        elif isinstance(other, HitboxTriangle):
            return (other.intersects(self.originhitbox())) or (utils.circle_intersect(self.convert(), self.convertrad(), other.convert()[0], other.convert()[1]) or utils.circle_intersect(self.convert(), self.convertrad(), other.convert()[0], other.convert()[2]) or utils.circle_intersect(self.convert(), self.convertrad(), other.convert()[1], other.convert()[2]))
        else:
            raise NotImplementedError("Intersection not implemented for this shape type.")

    def originhitbox(self):
        """Gets self's center as a hitbox point."""
        return HitboxPoint(self.hitbox, self.origin, self.master)


class HitboxPoint(HitboxObject):
    """Point hitbox."""

    def __init__(self, hitbox: Optional[Hitbox], origin: Coord, master: Display) -> None:
        """Initialize a point hitbox."""
        super().__init__(hitbox, origin, master)

    def shift(self, point: Coord) -> None:
        """Shift the point hitbox."""
        self.origin = self.origin + point

    def convert(self) -> Coord:
        """Convert point to screen coordinates."""
        return self.master.convert(self.origin)

    def intersects(self, other: "HitboxObject | Hitbox") -> bool:
        """Check intersection with another hitbox object or hitbox."""
        if isinstance(other, HitboxCircle):
            distance = utils.distance(self.convert(), other.convert())
            return distance < other.convertrad()
        elif isinstance(other, HitboxRect):
            return (
                self.convert().x >= other.convert()[0].x
                and self.convert().x <= other.convert()[1].x
                and self.convert().y >= other.convert()[0].y
                and self.convert().y <= other.convert()[1].y
            )
        elif isinstance(other, HitboxPoint):
            return (
                self.convert().x == other.convert().x
                and self.convert().y == other.convert().y
            )
        elif isinstance(other, Hitbox):
            for shape in other.shapes:
                if self.intersects(shape):
                    return True
            return False
        elif isinstance(other, HitboxTriangle):
            return utils.area(other.convert()[0], other.convert()[1], other.convert()[2]) - utils.area(other.convert()[0], other.convert()[1], self.convert()) - utils.area(other.convert()[0], self.convert(), other.convert()[2]) - utils.area(self.convert(), other.convert()[1], other.convert()[2]) < 10e-8
        else:
            raise NotImplementedError("Intersection not implemented for this shape type.")


class HitboxTriangle(HitboxObject):
    """Triangle hitbox."""
    def __init__(self, hitbox: Optional[Hitbox], origin: Coord, point1: Coord, point2: Coord, master: Display) -> None:
        """Initialize a triangle hitbox."""
        super().__init__(hitbox, origin, master)
        self.point1 = point1
        self.point2 = point2

    def shift(self, point: Coord) -> None:
        """Shift the point hitbox."""
        self.origin = self.origin + point
        self.point1 = self.point1 + point
        self.point2 = self.point2 + point

    def convert(self) -> tuple[Coord, Coord, Coord]:
        """Convert point to screen coordinates."""
        return self.master.convert(self.origin), self.master.convert(self.point1), self.master.convert(self.point2)

    def intersects(self, other: "HitboxObject | Hitbox") -> bool:
        """Check intersection with another hitbox object or hitbox."""
        if isinstance(other, HitboxPoint):
            return utils.area(self.convert()[0], self.convert()[1], self.convert()[2]) - utils.area(self.convert()[0], self.convert()[1], other.convert()) - utils.area(self.convert()[0], other.convert(), self.convert()[2]) - utils.area(other.convert(), self.convert()[1], self.convert()[2]) < 10e-8
        elif isinstance(other, HitboxCircle):
            return (self.intersects(other.originhitbox())) or (utils.circle_intersect(other.convert(), other.convertrad(), self.convert()[0], self.convert()[1]) or utils.circle_intersect(other.convert(), other.convertrad(), self.convert()[0], self.convert()[2]) or utils.circle_intersect(other.convert(), other.convertrad(), self.convert()[1], self.convert()[2]))
        elif isinstance(other, HitboxRect):
            segment_intersection_list = [utils.segments_intersect(P1, P2, Q1, Q2) for P1, P2 in zip([self.convert()[0], self.convert()[1], self.convert()[2]], [self.convert()[1], self.convert()[2], self.convert()[0]]) for Q1, Q2 in zip([other.convert()[0], other.convert()[2], other.convert()[1], other.convert()[3]], [other.convert()[2], other.convert()[1], other.convert()[3], other.convert()[0]])]
            segment_intersection = any(segment_intersection_list)
            return (other.intersects(self.pointhitbox(0)) or other.intersects(self.pointhitbox(1)) or other.intersects(self.pointhitbox(2))) or (self.intersects(other.pointhitbox(0)) or self.intersects(other.pointhitbox(1)) or self.intersects(other.pointhitbox(2)) or self.intersects(other.pointhitbox(3))) or segment_intersection
        elif isinstance(other, HitboxTriangle):
            segment_intersection_list = [utils.segments_intersect(P1, P2, Q1, Q2) for P1, P2 in zip([self.convert()[0], self.convert()[1], self.convert()[2]], [self.convert()[1], self.convert()[2], self.convert()[0]]) for Q1, Q2 in zip([other.convert()[0], other.convert()[1], other.convert()[2]], [other.convert()[1], other.convert()[2], other.convert()[0]])]
            segment_intersection = any(segment_intersection_list)
            return (other.intersects(self.pointhitbox(0)) or other.intersects(self.pointhitbox(1)) or other.intersects(self.pointhitbox(2))) or (self.intersects(other.pointhitbox(0)) or self.intersects(other.pointhitbox(1)) or self.intersects(other.pointhitbox(2))) or segment_intersection
        elif isinstance(other, Hitbox):
            for shape in other.shapes:
                if self.intersects(shape):
                    return True
            return False
        else:
            raise NotImplementedError("Intersection not implemented for this shape type.")          

    def pointhitbox(self, point:int) -> HitboxPoint:
        """Gets a point of self as a HitboxPoint."""
        if point == 0:
            return HitboxPoint(self.hitbox, self.origin, self.master)
        if point == 1:
            return HitboxPoint(self.hitbox, self.point1, self.master)
        if point == 2:
            return HitboxPoint(self.hitbox, self.point2, self.master)
        else:
            raise KeyError("Point does not exist.")

class HitboxPoly(HitboxObject):
    """Polygonal hitbox object."""

    def __init__(self, hitbox: Hitbox, points: List[Coord], master: "Display | Screen") -> None:
        """Initialize a polygonal hitbox object. Points must be defined counterclockwise or this method will not work."""
        super().__init__(hitbox, points[0], master)
        self.hitbox: Hitbox = hitbox
        self.origin: Coord = points[0]
        self.points: List[Coord] = points

    def triextract(self):
        '''Extracts one triangle from the polygon and returns the resulting one.'''
        if len(self.points) == 3:
            return HitboxTriangle(self.hitbox, self.origin, self.points[1], self.points[2], self.master), HitboxPoly(self.hitbox, [self.origin], self.master)
        elif len(self.points) == 4:
            if utils.orient(self.origin, self.points[2], self.points[1]) < 0:
                '''Valid triangle.'''
                return HitboxTriangle(self.hitbox, self.origin, self.points[1], self.points[2], self.master), HitboxPoly(self.hitbox, [self.origin, self.points[2], self.points[3]], self.master)
            else:
                '''Cut the other diagonal instead.'''
                return HitboxTriangle(self.hitbox, self.origin, self.points[1], self.points[3], self.master), HitboxPoly(self.hitbox, [self.points[1], self.points[2] - self.points[1], self.points[3] - self.points[1]], self.master) # origin adjustment
        else:
            '''We will be studying the first 4 vertices of the polygon.'''
            if utils.orient(self.origin, self.points[2], self.points[1]) < 0:
                '''Valid triangle.'''
                return HitboxTriangle(self.hitbox, self.origin, self.points[1], self.points[2], self.master), HitboxPoly(self.hitbox, [self.points[i] for i in range(len(self.points)) if i != 1], self.master)
            elif utils.orient(self.points[2], self.points[4], self.points[3]) < 0:
                '''Valid triangle.'''
                return HitboxTriangle(self.hitbox, self.points[2], self.points[3], self.points[4], self.master), HitboxPoly(self.hitbox, [self.points[i] for i in range(len(self.points)) if i != 3], self.master)
            else:
                '''Both vertices are in, so we can cut out the inner triangle.'''
                return HitboxTriangle(self.hitbox, self.points[1], self.points[2], self.points[3], self.master), HitboxPoly(self.hitbox, [self.points[i] for i in range(len(self.points)) if i != 2], self.master)

    def triangulate(self):
        '''Triangulate the polygon into a list of triangles.'''
        triangles = Hitbox([], self.master)
        poly = self
        while len(poly.points) >= 3:
            triangle, poly = poly.triextract()
            triangles.add_hitboxobject(triangle)
        return triangles

    def intersects(self, other: "HitboxObject | Hitbox") -> bool:
        '''Check if this hitbox intersects with another hitbox.'''
        return self.triangulate().intersects(other)

class HitboxIntersection(HitboxObject):
    """Represents the intersection area of two hitboxes."""

    def __init__(self, hitbox1: Optional[Hitbox], hitbox2: Optional[Hitbox], origin: Coord, master: Display) -> None:
        """Initialize the intersection hitbox object."""
        self.hitbox1: Optional[Hitbox] = hitbox1
        self.hitbox2: Optional[Hitbox] = hitbox2
        self.origin: Coord = origin
        self.master: Display = master

    def shift(self, point: Coord) -> None:
        """Shift the intersection hitbox."""
        self.origin = self.origin + point

    def intersects(self, other: "HitboxObject | Hitbox", samples: int = 100, bound: List[Coord]=[Coord(0,0),Coord(1,1)]) -> bool:
        """Check intersection with another hitbox object or hitbox."""
        if self.hitbox1 is None or self.hitbox2 is None:
            return False
        elif isinstance(other, HitboxPoint):
            return self.hitbox1.intersects(other) and self.hitbox2.intersects(other)
        else:
            return MonteCarlo(self, samples=samples, bound=bound).intersects(other)

class HitboxMinus(HitboxObject):
    """Represents the difference of two hitboxes (hitbox1 - hitbox2)."""

    def __init__(self, hitbox1: Optional[Hitbox], hitbox2: Optional[Hitbox], origin: Coord, master: Display) -> None:
        """Initialize the hitbox minus object."""
        self.hitbox1: Optional[Hitbox] = hitbox1
        self.hitbox2: Optional[Hitbox] = hitbox2
        self.origin: Coord = origin
        self.master: Display = master

    def shift(self, point: Coord) -> None:
        """Shift the hitbox minus object."""
        self.origin = self.origin + point

    def intersects(self, other: "HitboxObject | Hitbox", samples: int = 100, bound: List[Coord]=[Coord(0,0),Coord(1,1)]) -> bool:
        """Check intersection with another hitbox object or hitbox."""
        if self.hitbox1 is None:
            return False
        elif self.hitbox2 is None:
            return self.hitbox1.intersects(other)
        elif isinstance(other, HitboxPoint):
            return self.hitbox1.intersects(other) and not self.hitbox2.intersects(other)
        else:
            return MonteCarlo(self, samples=samples, bound=bound).intersects(other)

class Object:
    """Drawable object composed of shapes, with an optional hitbox."""

    def __init__(self, master: "Display | Screen", origin: Coord, id: str, shapes: Optional[List[Shape|Object]] = None, hitbox: Optional[Hitbox] = None, rotations: Optional[List[Rotation]] = None) -> None:
        """Initialize an object with shapes and optional hitbox."""
        self.master: Display | Screen = master
        self.origin: Coord = origin
        self.id: str = id
        self.shapes: List[Shape | Object] = shapes if shapes is not None else []
        self.hitbox: Hitbox = hitbox if hitbox is not None else Hitbox([], self.master)
        self.rotations: List[Rotation] = rotations if rotations is not None else []

    def shift(self, point: Coord) -> None:
        """Shift the object and its shapes/hitbox."""
        self.origin = self.origin + point
        if self.hitbox:
            self.hitbox.shift(point)

    def move(self, point: Coord) -> None:
        """Move the object to a new position."""
        self.shift(point - self.origin)
        self.draw()

    def draw(self, shift=Coord(0, 0), rots: List[Rotation] = []) -> None:
        """Draw all shapes of the object."""
        if self.shapes:
            for shape in self.shapes:
                if isinstance(shape, Object):
                    shape.draw(shift=shift, rots=(rots+shape.rotations))
                else:
                    shape.draw(self.master, shape.specs, shift=shift + self.origin, rots=rots)

    def intersects(self, other: "Object") -> bool:
        """Check intersection with another object."""
        if self.hitbox and other.hitbox:
            return self.hitbox.intersects(other.hitbox)
        return False

    def convert(self, point: Coord) -> Coord:
        """Convert a local point to master's coordinates."""
        return point + self.origin

    def add_shape(self, shape:Shape | Object) -> None:
        """Adds a shape to self."""
        self.shapes.append(shape)

    def add_hitboxobject(self, hitbox:HitboxObject) -> None:
        """Adds a hitbox object to the hitbox."""
        self.hitbox.add_hitboxobject(hitbox)

    def set_hitbox(self, hitbox:Hitbox) -> None:
        """Sets the hitbox of self."""
        self.hitbox = hitbox


class Interpolation:
    """Base class for interpolation between two points."""

    def __init__(self, start: float, duration: float, point1: Coord, point2: Coord) -> None:
        """Initialize interpolation."""
        self.start: float = start
        self.duration: float = duration
        self.point1: Coord = point1
        self.point2: Coord = point2

    def finished(self) -> bool:
        """Return True if interpolation has finished."""
        current_time = time.time()
        return current_time > self.start + self.duration

    def active(self) -> bool:
        """Return True if interpolation is currently active."""
        current_time = time.time()
        return self.start <= current_time <= self.start + self.duration

    def interpolate(self) -> Coord:
        """Return interpolated coordinate."""
        raise NotImplementedError("Subclasses must implement the interpolate method.")


class LinTerp(Interpolation):
    """Linear interpolation between two points."""

    def interpolate(self) -> Coord:
        """Return linearly interpolated coordinate."""
        current_time = time.time()
        if current_time < self.start:
            return self.point1
        elif current_time > self.start + self.duration:
            return self.point2
        else:
            t = (current_time - self.start) / self.duration
            return self.point1 * (1 - t) + self.point2 * t


class SmoothStep(Interpolation):
    """Smoothstep interpolation between two points."""

    def interpolate(self) -> Coord:
        """Return smoothstep interpolated coordinate."""
        current_time = time.time()
        if current_time < self.start:
            return self.point1
        elif current_time > self.start + self.duration:
            return self.point2
        else:
            t = (current_time - self.start) / self.duration
            t = t * t * (3 - 2 * t)
            x = (1 - t) * self.point1.x + t * self.point2.x
            y = (1 - t) * self.point1.y + t * self.point2.y
            return Coord(x, y)


class SmootherStep(Interpolation):
    """Smootherstep interpolation between two points."""

    def interpolate(self) -> Coord:
        """Return smootherstep interpolated coordinate."""
        current_time = time.time()
        if current_time < self.start:
            return self.point1
        elif current_time > self.start + self.duration:
            return self.point2
        else:
            t = (current_time - self.start) / self.duration
            t = t * t * t * (t * (6 * t - 15) + 10)
            x = (1 - t) * self.point1.x + t * self.point2.x
            y = (1 - t) * self.point1.y + t * self.point2.y
            return Coord(x, y)


class TanhTween(Interpolation):
    """Tanh-based easing interpolation between two points."""

    def __init__(
        self,
        start: float,
        duration: float,
        point1: Coord,
        point2: Coord,
        sharpness: float = 3.0,
    ) -> None:
        """Initialize tanh tween."""
        super().__init__(start, duration, point1, point2)
        self.sharpness: float = sharpness

    def interpolate(self) -> Coord:
        """Return tanh-eased interpolated coordinate."""
        current_time = time.time()
        if current_time < self.start:
            return self.point1
        elif current_time > self.start + self.duration:
            return self.point2
        else:
            t = (current_time - self.start) / self.duration
            t = utils.tanhtween(t, self.sharpness)
            x = (1 - t) * self.point1.x + t * self.point2.x
            y = (1 - t) * self.point1.y + t * self.point2.y
            return Coord(x, y)


class MultInterp:
    """Sequence of interpolations executed in order."""

    def __init__(self, tweens: Sequence[Interpolation]) -> None:
        """Initialize a multi-interpolation chain."""
        self.tweens: Sequence[Interpolation] = tweens
        self.index: int = 0

    def active(self) -> bool:
        """Return True if there are remaining active tweens."""
        return self.index < len(self.tweens)

    def finished(self) -> bool:
        """Return True if all tweens have finished."""
        return self.index >= len(self.tweens)

    def interpolate(self) -> Coord:
        """Return current interpolated coordinate from active tween."""
        if not self.active():
            return self.tweens[-1].point2

        current = self.tweens[self.index]
        value = current.interpolate()

        if current.finished():
            self.index += 1

        return value


class Looper(MultInterp):
    """Looping sequence of interpolations."""

    def __init__(self, tweens: Sequence[Interpolation | MultInterp]) -> None:
        """Initialize a looping interpolation chain."""
        self.tweens: Sequence[Interpolation | MultInterp] = tweens
        self.index: int = 0
        self.start_time: float = time.time()

    def interpolate(self) -> Coord:
        """Return current interpolated coordinate, looping when finished."""
        if not self.active():
            delta = time.time() - self.start_time
            for tween in self.tweens:
                if isinstance(tween, MultInterp):
                    tween.index = 0
                    for stween in tween.tweens:
                        stween.start += delta
                else:
                    tween.start += delta
            self.start_time = time.time()
            self.index = 0

        current = self.tweens[self.index]
        value = current.interpolate()

        if current.finished():
            self.index += 1

        return value

class Generator:
    def __init__(self, tween) -> None:
        self.tween = tween
        self.tween.duration = 1 # Important!!!!! REEEEEE

    def generate(self, steps: float, start: float=0, end: float=1) -> list[Coord]:
        '''Generates a sequence of coordinates from the tween.'''
        coords: list[Coord] = []
        step_size = (end - start) / steps
        t = start
        for _ in range(int(steps)):
            self.tween.start = time.time() - t
            coords.append(self.tween.interpolate())
            t += step_size
        return coords

class VizWiz:
    """Visualization wrapper around turtle for drawing displays."""

    def __init__(self, width: int = 800, height: int = 600, title: str = "VizWiz Visualization") -> None:
        """Initialize VizWiz with a turtle screen."""
        self.screen = turtle.Screen()
        self.screen.tracer(0)
        self.screen.setup(width, height)
        self.screen.title(title)
        self.screen.bgcolor("white")
        self.mouse = Mouse()

        self.turtle: turtle.Turtle = turtle.Turtle()
        self.turtle.hideturtle()
        self.turtle.speed(0)
        self.turtle.penup()

        self.displays: Dict[str, Display | Screen] = {}

        def on_move(event):
            # Convert TK coordinates to turtle coordinates
            x = event.x - self.screen.window_width() / 2
            y = self.screen.window_height() / 2 - event.y
            self.mouse.mouse_pos = (x, y)

        canvas = self.screen.getcanvas()
        canvas.bind("<Motion>", lambda e: on_move(e))
        canvas.bind("<Button-1>", lambda e: self.mouse.on_left_click(e.x, e.y))
        canvas.bind("<Button-2>", lambda e: self.mouse.on_middle_click(e.x, e.y))
        canvas.bind("<Button-3>", lambda e: self.mouse.on_right_click(e.x, e.y))
        canvas.bind("<ButtonRelease-1>", lambda e: self.mouse.on_release(e.x, e.y))
        canvas.bind("<ButtonRelease-2>", lambda e: self.mouse.on_release(e.x, e.y))
        canvas.bind("<ButtonRelease-3>", lambda e: self.mouse.on_release(e.x, e.y))

    def add_display(self, obj: "Display | Screen") -> None:
        """Add a display or screen to the visualization."""
        self.displays[obj.id] = obj

    def remove_display(self, id: str) -> None:
        """Remove a display by id."""
        if id in self.displays:
            del self.displays[id]

    def draw_frame(self) -> None:
        """Draw a single frame for all displays."""
        for display in self.displays.values():
            display.update_tweens()
            display.draw()
        self.screen.update()

    def create_rectangle(self, origin: Coord, top_right: Coord, fill: bool = True, color: str = "black", fill_color: str = "black", width: int = 1) -> None:
        """Draw a rectangle using turtle."""
        self.turtle.color(color)
        self.turtle.width(width)
        if fill:
            self.turtle.begin_fill()
            self.turtle.fillcolor(fill_color)
        self.turtle.goto(origin.x, origin.y)
        self.turtle.pendown()
        self.turtle.goto(top_right.x, origin.y)
        self.turtle.goto(top_right.x, top_right.y)
        self.turtle.goto(origin.x, top_right.y)
        self.turtle.goto(origin.x, origin.y)
        self.turtle.penup()
        if fill:
            self.turtle.end_fill()

    def create_circle(self, origin: Coord, radius: float, fill: bool = True, color: str = "black", fill_color: str = "black", width: int = 1) -> None:
        """Draw a circle using turtle."""
        self.turtle.color(color)
        self.turtle.width(width)
        if fill:
            self.turtle.begin_fill()
            self.turtle.fillcolor(fill_color)
        self.turtle.goto(origin.x, origin.y - radius)
        self.turtle.pendown()
        self.turtle.circle(radius)
        self.turtle.penup()
        if fill:
            self.turtle.end_fill()

    def create_line(self, origin: Coord, end: Coord, color: str = "black", width: int = 1) -> None:
        """Draw a line using turtle."""
        self.turtle.color(color)
        self.turtle.width(width)
        self.turtle.goto(origin.x, origin.y)
        self.turtle.pendown()
        self.turtle.goto(end.x, end.y)
        self.turtle.penup()

    def create_text(self, origin: Coord, text: str, color: str = "black", align: str = "left", font: tuple[str, int, str] = ("Arial", 12, "normal")) -> None:
        """Draw text using turtle."""
        self.turtle.color(color)
        self.turtle.goto(origin.x, origin.y)
        self.turtle.write(text, align=align, font=font)

    def create_polygon(self, points: List[Coord], fill: bool = True, color: str = "black", fill_color: str = "black", width: int = 1) -> None:
        """Draw a polygon using turtle."""
        self.turtle.color(color)
        self.turtle.width(width)
        if fill:
            self.turtle.begin_fill()
            self.turtle.fillcolor(fill_color)
        self.turtle.goto(points[0].x, points[0].y)
        self.turtle.pendown()
        for point in points[1:]:
            self.turtle.goto(point.x, point.y)
        self.turtle.goto(points[0].x, points[0].y)  # Close the polygon
        self.turtle.penup()
        if fill:
            self.turtle.end_fill()


class Display:
    """Fixed display for drawing objects."""

    def __init__(self, master: VizWiz, origin: Coord, top_right: Coord, id: str, objects: Optional[Dict[str, Object]] = None, scale: int = 20) -> None:
        """Initialize a display."""
        self.master: VizWiz = master
        self.origin: Coord = origin
        self.top_right: Coord = top_right
        self.id: str = id
        self.objects: Dict[str, Object] = objects if objects is not None else {}
        self.scale: int = scale
        self.tweens: Dict[str, MultInterp | Looper | Interpolation] = {}

    def add_tween(self, id: str, tween: MultInterp | Looper | Interpolation) -> None:
        """Add a tween for an object by id."""
        self.tweens[id] = tween

    def remove_tween(self, id: str) -> None:
        """Remove a tween by id."""
        if id in self.tweens:
            del self.tweens[id]

    def update_tweens(self) -> None:
        """Update all tweens and move their objects."""
        for id, tween in self.tweens.items():
            new_position = tween.interpolate()
            self.objects[id].move(new_position)

    def add_object(self, id: str, object: Object) -> None:
        """Add an object by id."""
        self.objects[id] = object

    def remove_object(self, id: str) -> None:
        """Remove an object by id."""
        if id in self.objects:
            del self.objects[id]

    def draw(self) -> None:
        """Draw all objects in the display."""
        for obj in self.objects.values():
            if isinstance(obj, Object):
                obj.draw(rots=obj.rotations)
            else:
                obj.draw()

    def create_rectangle(self, origin: Coord, top_right: Coord, specs: Optional[Dict[str, Any]] = None) -> None:
        """Create a rectangle in display coordinates."""
        if specs is None:
            specs = {}
        self.master.create_rectangle(
            self.convert(origin),
            self.convert(top_right),
            **specs,
        )

    def create_circle(self, origin: Coord, radius: float, specs: Optional[Dict[str, Any]] = None) -> None:
        """Create a circle in display coordinates."""
        if specs is None:
            specs = {}
        self.master.create_circle(
            self.convert(origin),
            (self.convert(origin + Coord(radius, 0)) - self.convert(origin)).x,
            **specs,
        )

    def create_line(self, origin: Coord, end: Coord, specs: Optional[Dict[str, Any]] = None) -> None:
        """Create a line in display coordinates."""
        if specs is None:
            specs = {}
        self.master.create_line(
            self.convert(origin),
            self.convert(end),
            **specs,
        )

    def create_polygon(self, points: List[Coord], specs: Optional[Dict[str, Any]] = None) -> None:
        """Create a polygon in display coordinates."""
        if specs is None:
            specs = {}
        scaled_points = [self.convert(point) for point in points]
        self.master.create_polygon(scaled_points, **specs)

    def create_text(self, origin: Coord, text: str, specs: Optional[Dict[str, Any]] = None) -> None:
        """Create text in display coordinates."""
        if specs is None:
            specs = {}
        self.master.create_text(self.convert(origin), text, **specs)

    def get_mouse_as_coord(self):
        """Gets the mouse as a coordinate."""
        new_x = (self.master.mouse.mouse_pos[0] - self.origin.x) / self.scale
        new_y = (self.master.mouse.mouse_pos[1] - self.origin.y) / self.scale
        return Coord(new_x, new_y)

    def get_mouse_as_hitbox(self):
        """Gets the mouse as a hitbox."""
        coord = self.get_mouse_as_coord()
        hitbox = Hitbox([], self)
        hitbox.shapes.append(HitboxPoint(hitbox, coord, self))
        return hitbox

    def convert(self, point:Coord) -> Coord:
        """Convert a local point to screen coordinates."""
        return point * self.scale + self.origin


class Screen(Display):
    """Display that supports panning and zooming."""

    def __init__(self, master: VizWiz, origin: Coord, top_right: Coord, id: str, objects: Optional[Dict[str, Object]] = None, scale: int = 20) -> None:
        """Initialize a screen."""
        super().__init__(master, origin, top_right, id, objects, scale)
        self.pan_offset: Coord = Coord(0, 0)
        self.zoom_factor: float = 1.0

    def pan(self, offset: Coord) -> None:
        """Pan the screen by a given offset."""
        self.pan_offset += offset

    def zoom(self, factor: float) -> None:
        """Zoom the screen by a given factor."""
        self.zoom_factor *= factor

    def convert(self, point: Coord) -> Coord:
        """Convert a local point to screen coordinates."""
        return (point * self.scale * self.zoom_factor) + self.origin + self.pan_offset

    def get_mouse_as_coord(self):
        """Gets the mouse as a coordinate."""
        new_x = (self.master.mouse.mouse_pos[0] - self.origin.x - self.pan_offset.x) / self.scale / self.zoom_factor
        new_y = (self.master.mouse.mouse_pos[1] - self.origin.y - self.pan_offset.y) / self.scale / self.zoom_factor
        return Coord(new_x, new_y)


class Engine:
    """Engine that manages VizWiz and displays."""

    def __init__(self) -> None:
        """Initialize the engine."""
        self.viz: Optional[VizWiz] = None

    def draw_frame(self) -> None:
        """Draw a frame for all displays."""
        if self.viz:
            self.viz.turtle.clear()
            self.viz.draw_frame()
        else:
            raise RuntimeError("VizWiz instance not initialized in Engine.")

    def quit(self) -> None:
        """Quit the engine and close the VizWiz window."""
        if self.viz:
            self.viz.screen.bye()
        else:
            raise RuntimeError("VizWiz instance not initialized in Engine.")

class Mouse:
    """Class for a mouse."""
    def __init__(self) -> None:
        """Initializes the mouse."""
        self.mouse_pos: tuple[float, float] = (utils.loop, utils.loop)
        self.mouse_state: dict[str, bool] = {
            "LMB": False,
            "RMB": False,
            "MMB": False,
            "MBD": False,
        }
        self.click_start_time: dict[str, Optional[float]] = {
            "LMB": None,
            "RMB": None,
            "MMB": None,
            "MBD": None,
        }
        self.click_start_loc: dict[str, Optional[tuple[float, float]]] = {
            "LMB": None,
            "RMB": None,
            "MMB": None,
            "MBD": None,
        }

    def __getitem__(self, key: str) -> bool:
        """Get the state of a mouse button."""
        return self.mouse_state[key]

    def __setitem__(self, key: str, value: bool) -> None:
        """Set the state of a mouse button."""
        self.mouse_state[key] = value

    def on_left_click(self, x: float, y: float) -> None:
        """Handle left mouse button down."""
        self["LMB"] = True
        self["MBD"] = True
        self.click_start_loc["LMB"] = self.mouse_pos
        self.click_start_loc["MBD"] = self.mouse_pos
        self.click_start_time["LMB"] = time.time()
        self.click_start_time["MBD"] = time.time()

    def on_right_click(self, x: float, y: float) -> None:
        """Handle right mouse button down."""
        self["RMB"] = True
        self["MBD"] = True
        self.click_start_loc["RMB"] = self.mouse_pos
        self.click_start_loc["MBD"] = self.mouse_pos
        self.click_start_time["RMB"] = time.time()
        self.click_start_time["MBD"] = time.time()

    def on_middle_click(self, x: float, y: float) -> None:
        """Handle middle mouse button down."""
        self["MMB"] = True
        self["MBD"] = True
        self.click_start_loc["MMB"] = self.mouse_pos
        self.click_start_loc["MBD"] = self.mouse_pos
        self.click_start_time["MMB"] = time.time()
        self.click_start_time["MBD"] = time.time()

    def on_release(self, x: float, y: float) -> None:
        """Handle mouse button release."""
        self["LMB"] = False
        self["RMB"] = False
        self["MMB"] = False
        self["MBD"] = False

    def click_duration(self, button: str) -> Optional[float]:
        """Get the duration of a mouse button click."""
        start_time = self.click_start_time[button]
        if start_time is not None:
            return time.time() - start_time
        return None

    def click_displacement(self, button: str) -> Optional[float]:
        """Get the displacement of a mouse button click."""
        loc = self.click_start_loc[button]
        if loc is None:
            return None
        start_x, start_y = loc
        current_x, current_y = self.mouse_pos
        return ((current_x - start_x) ** 2 + (current_y - start_y) ** 2) ** 0.5

    def gesture(self) -> str:
        """Get a string representation of the current mouse gesture."""
        output = ""
        if self["MBD"]:
            if self["LMB"]:
                output += "L"
            if self["RMB"]:
                output += "R"
            if self["MMB"]:
                output += "M"
            if self.click_start_loc["MBD"] is not None:
                displacement = self.click_displacement("MBD")
                if displacement != None and displacement > 10:
                    duration = self.click_duration("MBD")
                    if duration is not None:
                        output += f"D{duration}"
                else:
                    duration = self.click_duration("MBD")
                    if duration is not None:
                        output += f"C{duration}"
            else:
                output += "~~"
            return output
        else:
            return "none"

class Keyboard:
    '''Class for keyboards.'''
    def __init__(self, screen: turtle._Screen) -> None:
        '''Initialize the keyboard.'''
        self.screen = screen
        self.keystamps = {}
        self.keystates = {}

    def hook_button(self, keyname: str) -> None:
        '''Hook a button to press and release functions.'''
        self.keystamps[keyname] = time.time()
        self.keystates[keyname] = False
        self.screen.onkeypress(lambda: self.presskey(keyname), keyname)
        self.screen.onkeyrelease(lambda: self.releasekey(keyname), keyname)
        self.screen.listen()

    def presskey(self, keyname: str) -> None:
        '''Handle key press event.'''
        self.keystates[keyname] = True
        self.keystamps[keyname] = time.time()

    def releasekey(self, keyname: str) -> None:
        '''Handle key release event.'''
        self.keystates[keyname] = False

    def down(self, keyname: str) -> bool:
        '''Check if a key is currently pressed down.'''
        return self.keystates.get(keyname, False)

    def up(self, keyname: str) -> bool:
        '''Check if a key is currently released.'''
        return not self.keystates.get(keyname, True)
#leet
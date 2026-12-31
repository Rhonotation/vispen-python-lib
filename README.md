# Vispen v1.6 Documentation

## 1. Overview
Vispen is a "game" engine for making basic games. It's easy to learn and use.

---

## 2. Installation

Vispen is distributed as a standard Python package and can be installed directly from source or in editable mode for development.

### Requirements

- Python 3.10+
- `pip` available in your environment
- (Optional) `pytest` for running tests

### Installing from source

    pip install .

This installs Vispen as a normal package.

### Installing in editable mode (recommended for development)

Editable mode lets you modify the source code and immediately test changes without reinstalling:

    pip install -e .

### Verifying installation

You can confirm Vispen is installed and importable:

    python -c "import vispen; print('Vispen imported successfully')"

### Direct installation

You can run

    pip install git+https://github.com/Rhonotation/vispen-python-lib.git

to easily install Vispen. For editable mode, run

    git clone https://github.com/Rhonotation/vispen-python-lib.git
    cd vispen-python-lib
    pip install -e .

to install Vispen in editable mode.

---

## 3. Quickstart
Here is an example script in tests/test_basic.py.
```text
import time
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from vispen.vizwiz import (
    Engine,
    VizWiz,
    Display,
    Object,
    Coord,
    Rect,
    TanhTween
)

# 1. Create the engine
engine = Engine()

# 2. Create VizWiz explicitly (required in v1.1.2b)
viz = VizWiz()
engine.viz = viz

# 3. Create the display and add it to VizWiz
display = Display(
    master=viz,
    origin=Coord(-200, -150),
    top_right=Coord(200, 150),
    id="main",
    scale=20
)
viz.add_display(display)

# 4. Create objects
obj1 = Object(
    master=display,
    origin=Coord(0, 0),
    id="box1",
    shapes=[Rect(Coord(0, 0), Coord(2, 2))]
)

obj2 = Object(
    master=display,
    origin=Coord(5, 0),
    id="box2",
    shapes=[Rect(Coord(0, 0), Coord(1, 3))]
)

# 5. Add objects to the display
display.add_object("box1", obj1)
display.add_object("box2", obj2)

# 6. Add tweens
start_time = time.time()

display.add_tween(
    "box1",
    TanhTween(
        start=start_time,
        duration=3,
        point1=Coord(0, 0),
        point2=Coord(10, 10),
        sharpness=3
    )
)

display.add_tween(
    "box2",
    TanhTween(
        start=start_time,
        duration=5,
        point1=Coord(5, 0),
        point2=Coord(-5, 10),
        sharpness=4
    )
)

# 7. Run the engine loop
fps = 60
while True:
    engine.draw_frame()
    time.sleep(1 / fps)
```

---

## 4. Core Concepts
### VizWiz
VizWiz is the main container that is for rendering everything.
### Engine
Engine contains the VizWiz and acts like a root.
### Display
Displays are things that the VizWiz contains, and they contain Objects.
### Object
Objects are collections of shapes and/or hitboxes contained by a Display.
### Coord
Coords are coordinates that act like complex numbers. They are relative to whatever they're in, whether it be a shape or an object.
### Utils
utils.py contains some helpful functions that are used by some of the vizwiz.py classes. One important constant is utils.loop, which represents 10<sup>8</sup>. Using a 1:1s conversion rate, it would last ~3.17 years. It can be used in subclasses of Interpolation for looping movement.

---

## 5. API Reference

### 5.1 vizwiz.py

Classes:
- Coord
  - RGB(Coord)
- Rotation
- Shape
  - Text
  - Segment
  - Rect
  - Circle
  - Polygon
- Hitbox
- HitboxObject
  - HitboxRect
  - HitboxCircle
  - HitboxPoint
  - HitboxTriangle
  - HitboxPoly
- Object
- Interpolation
  - LinTerp
  - SmoothStep
  - SmootherStep
  - TanhTween
- MultInterp
  - Looper
- Generator
- VizWiz
- Display
  - Screen
- Engine
- Mouse
- Keyboard

### 5.2 vizwiz.Coord

Class for coordinates that behave like complex numbers. Supports coordinate arithmetic, scalar multiplication, matrix transformations, and rotations.

Attributes:
- `Coord.x`: The x-coordinate, stored as a float.
- `Coord.y`: The y-coordinate, stored as a float.

Methods:
- `def __init__(self, x: int | float, y: int | float) -> None:` Initialize a coordinate at (x, y).
- `def __str__(self) -> str:` Return the string representation of the coordinate.
- `def __repr__(self) -> str:` Return the representation of the coordinate.
- `def __add__(self, other: Coord) -> Coord:` Add two coordinates.
- `def __iadd__(self, other: Coord) -> Coord:` Add another coordinate to self in-place.
- `def __sub__(self, other: Coord) -> Coord:` Subtract one coordinate from another.
- `def __mul__(self, other: Coord | int | float | np.matrix | Rotation | List[Rotation]) -> Coord:` Multiply coordinates as complex numbers, multiply by a scalar, apply a 2×2 transformation matrix, or apply one or more rotations.
- `def __truediv__(self, other: Coord | int | float) -> Coord:` Divide one coordinate by another using complex division, or divide by a scalar.

Additional notes:
- Multiplication by another `Coord` follows complex-number multiplication.
- Multiplication by a `Rotation` rotates the coordinate around the specified pivot.
- Multiplication by a list of rotations applies each rotation sequentially.
- Rotation angles are measured in radians.
- Invalid operand types raise `ValueError`.

### 5.3 vizwiz.RGB

Subclass of `Coord` for representing RGB colors.

Attributes:
- `RGB.r`: Red component.
- `RGB.g`: Green component.
- `RGB.b`: Blue component.

Methods:
- `def __init__(self, r: float, g: float, b: float) -> None:` Initialize an RGB color.
- `def __repr__(self) -> str:` Return a representation containing the red, green, and blue values.
- `def __str__(self) -> str:` Return the color as a hexadecimal string.
- `def clamp(self) -> RGB:` Clamp all color components to the range [0, 255].
- `def __add__(self, other: RGB) -> RGB:` Add two RGB colors and clamp the result.
- `def __iadd__(self, other: RGB) -> RGB:` Add another RGB color in-place and clamp the result.
- `def __mul__(self, other: int | float) -> RGB:` Multiply the RGB components by a scalar and clamp the result.
- `def __sub__(self, other: RGB) -> RGB:` Subtract two RGB colors and clamp the result.

Additional notes:
- Arithmetic results are clamped automatically.
- `RGB` inherits from `Coord`, but its initialization stores `r`, `g`, and `b` rather than coordinate attributes.

### 5.4 vizwiz.Rotation

Class for representing rotations around a specified pivot.

Attributes:
- `Rotation.pivot`: Coordinate around which the rotation occurs.
- `Rotation.angle`: Rotation angle in radians.

Methods:
- `def __init__(self, pivot: Coord, angle: float) -> None:` Initialize a rotation with a pivot and angle.
- `def rot_by(self, angle: float) -> Rotation:` Increase the current rotation angle by the specified amount.
- `def rot_to(self, angle: float) -> Rotation:` Set the rotation angle to the specified value.
- `def rot_matrix(self) -> np.matrix:` Return the 2×2 rotation matrix corresponding to the current angle.

Additional notes:
- Positive angles produce counterclockwise rotations in the standard Cartesian coordinate system.
- Both `rot_by()` and `rot_to()` modify the existing rotation and return self.
- Rotations can be applied to coordinates through `Coord.__mul__()`.

### 5.5 vizwiz.Shape

`Shape` is a base class used for drawable shapes.

Attributes:
- `Shape.origin`: Relative origin of the shape.
- `Shape.specs`: Dictionary containing drawing specifications.

Methods:
- `def __init__(self, origin: Coord, specs: Optional[Dict[str, Any]] = None) -> None:` Initialize the shape.
- `def modify_specs(self, new_specs: Dict[str, Any]) -> None:` Update the shape's drawing specifications.
- `def shift(self, point: Coord) -> None:` Shift the shape by a coordinate acting as a vector. Must be implemented by subclasses.
- `def draw(self, master: Display | Screen, specs: dict | None = None, shift: Coord = Coord(0, 0), rots: List[Rotation] = []) -> None:` Draw the shape using the given master, translation, and rotations. Must be implemented by subclasses.

There are currently five subclasses:

**Text:** Text shape.

Additional attributes:
- `Text.text`: String to display.

Modified methods:
- `def __init__(self, origin: Coord, text: str, specs: Optional[Dict[str, Any]] = None) -> None:` Initialize text at the specified origin.
- `def shift(self, point: Coord) -> None:` Shift the text.
- `def draw(self, master: Display | Screen, specs: Optional[Dict[str, Any]] = None, shift: Coord = Coord(0, 0), rots: List[Rotation] = []) -> None:` Draw the text at its transformed position.

**Segment:** Line segment shape.

Additional attributes:
- `Segment.end`: Endpoint of the segment.

Modified methods:
- `def __init__(self, origin: Coord, end: Coord, specs: Optional[Dict[str, Any]] = None) -> None:` Initialize a segment.
- `def shift(self, point: Coord) -> None:` Shift both endpoints.
- `def draw(self, master: Display | Screen, specs: Optional[Dict[str, Any]] = None, shift: Coord = Coord(0, 0), rots: List[Rotation] = []) -> None:` Draw the segment using transformed endpoints.

**Rect:** Rectangle shape.

Additional attributes:
- `Rect.top_right`: Top-right corner of the rectangle.

Modified methods:
- `def __init__(self, origin: Coord, top_right: Coord, specs: Optional[Dict[str, Any]] = None) -> None:` Initialize a rectangle.
- `def shift(self, point: Coord) -> None:` Shift the rectangle.
- `def draw(self, master: Display | Screen, specs: Optional[Dict[str, Any]] = None, shift: Coord = Coord(0, 0), rots: List[Rotation] = []) -> None:` Draw the rectangle using its transformed corner coordinates.

**Circle:** Circle shape.

Additional attributes:
- `Circle.radius`: Radius of the circle.

Modified methods:
- `def __init__(self, origin: Coord, radius: int | float, specs: Optional[Dict[str, Any]] = None) -> None:` Initialize a circle.
- `def shift(self, point: Coord) -> None:` Shift the circle's center.
- `def draw(self, master: Display | Screen, specs: Optional[Dict[str, Any]] = None, shift: Coord = Coord(0, 0), rots: List[Rotation] = []) -> None:` Draw the circle at its transformed center.

**Polygon:** Polygon shape.

Additional attributes:
- `Polygon.points`: List of polygon vertices.
- `Polygon.origin`: Origin initialized from the first point, or (0, 0) if the list is empty.

Modified methods:
- `def __init__(self, points: List[Coord], specs: Optional[Dict[str, Any]] = None) -> None:` Initialize a polygon from a list of vertices.
- `def shift(self, point: Coord) -> None:` Shift the polygon and its vertices.
- `def draw(self, master: Display | Screen, specs: Optional[Dict[str, Any]] = None, shift: Coord = Coord(0, 0), rots: List[Rotation] = []) -> None:` Draw the polygon using its transformed vertices.

### 5.6 vizwiz.Hitbox

Class for hitboxes composed of one or more hitbox objects.

Attributes:
- `Hitbox.shapes`: List of hitbox objects.

Methods:
- `def __init__(self, shapes: List[HitboxObject]) -> None:` Initialize a hitbox.
- `def add_hitboxobject(self, shape: HitboxObject) -> None:` Add a hitbox object.
- `def shift(self, point: Coord) -> None:` Shift all hitbox objects.
- `def intersects(self, other: Hitbox | HitboxObject) -> bool:` Check whether any component intersects another hitbox or hitbox object.
- `def on_mouse(self) -> bool:` Check whether the mouse intersects the hitbox.

### 5.7 vizwiz.HitboxObject

`HitboxObject` is a base class for individual hitbox shapes.

Attributes:
- `HitboxObject.hitbox`: Parent hitbox, if assigned.
- `HitboxObject.origin`: Relative origin.
- `HitboxObject.master`: Display associated with the hitbox object.

Methods:
- `def __init__(self, hitbox: Optional[Hitbox], origin: Coord, master: Display) -> None:` Initialize a hitbox object.
- `def convert(self) -> Coord:` Convert the local origin to screen coordinates.
- `def shift(self, point: Coord) -> None:` Shift the hitbox object. Must be implemented by subclasses.
- `def intersects(self, other: HitboxObject | Hitbox) -> bool:` Check intersection. Must be implemented by subclasses.
- `def on_mouse(self) -> bool:` Check intersection with the mouse.

There are currently seven subclasses:

**HitboxRect:** Rectangular hitbox.

Additional attributes:
- `HitboxRect.top_right`: Top-right corner.

Additional methods:
- `def pointhitbox(self, point):` Return a specified corner as a `HitboxPoint`. Accepts indices 0–3.

Modified methods:
- `def __init__(self, hitbox: Optional[Hitbox], origin: Coord, top_right: Coord, master: Display) -> None:` Initialize a rectangular hitbox.
- `def shift(self, point: Coord) -> None:` Shift the rectangle.
- `def convert(self) -> tuple[Coord, Coord, Coord, Coord]:` Return the four rectangle corners in screen coordinates.
- `def intersects(self, other: HitboxObject | Hitbox) -> bool:` Check intersection with supported hitbox types, including triangles.

**HitboxCircle:** Circular hitbox.

Additional attributes:
- `HitboxCircle.radius`: Radius of the circle.

Additional methods:
- `def convertrad(self) -> float:` Convert the circle's radius using the master's zoom factor when available.
- `def originhitbox(self):` Return the circle's center as a `HitboxPoint`.

Modified methods:
- `def __init__(self, hitbox: Optional[Hitbox], origin: Coord, radius: int | float, master: Display | Screen) -> None:` Initialize a circular hitbox.
- `def shift(self, point: Coord) -> None:` Shift the circle.
- `def convert(self) -> Coord:` Convert the circle's center to screen coordinates.
- `def intersects(self, other: HitboxObject | Hitbox) -> bool:` Check intersection with supported hitbox types.

**HitboxPoint:** Point hitbox.

Additional attributes: None.

Modified methods:
- `def __init__(self, hitbox: Optional[Hitbox], origin: Coord, master: Display) -> None:` Initialize a point hitbox.
- `def shift(self, point: Coord) -> None:` Shift the point.
- `def convert(self) -> Coord:` Convert the point to screen coordinates.
- `def intersects(self, other: HitboxObject | Hitbox) -> bool:` Check intersection with supported hitbox types.

**HitboxTriangle:** Triangular hitbox.

Additional attributes:
- `HitboxTriangle.point1`: Second triangle vertex.
- `HitboxTriangle.point2`: Third triangle vertex.

Additional methods:
- `def pointhitbox(self, point: int) -> HitboxPoint:` Return one of the three triangle vertices as a point hitbox.

Modified methods:
- `def __init__(self, hitbox: Optional[Hitbox], origin: Coord, point1: Coord, point2: Coord, master: Display) -> None:` Initialize a triangular hitbox.
- `def shift(self, point: Coord) -> None:` Shift all three vertices.
- `def convert(self) -> tuple[Coord, Coord, Coord]:` Return the triangle vertices in screen coordinates.
- `def intersects(self, other: HitboxObject | Hitbox) -> bool:` Check intersection with points, circles, rectangles, triangles, or composite hitboxes.

**HitboxPoly:** Polygonal hitbox.

Additional attributes:
- `HitboxPoly.points`: List of polygon vertices.
- `HitboxPoly.origin`: First vertex of the polygon.

Additional methods:
- `def triextract(self):` Extract a triangle from the polygon and return the extracted triangle together with the remaining polygon.
- `def triangulate(self):` Decompose the polygon into triangular hitbox objects and return them inside a `Hitbox`.
- `def intersects(self, other: HitboxObject | Hitbox) -> bool:` Check intersection by triangulating the polygon and testing the resulting hitbox.

Modified methods:
- `def __init__(self, hitbox: Hitbox, points: List[Coord], master: Display | Screen) -> None:` Initialize a polygonal hitbox.

Additional notes:
- Polygon vertices must be supplied in counterclockwise order.
- Polygon intersection relies on triangulation.
- The polygonal hitbox implementation does not always work for concave polygons. It will be improved. Eventually.

**HitboxIntersection:** Intersection of hitboxes.

Additional attributes:
- `self.hitbox1`: First hitbox.
- `self.hitbox2`: Second hitbox.

Modified methods:
- `def intersects(self, other: "HitboxObject | Hitbox", samples: int = 100, bound: List[Coord]=[Coord(0,0),Coord(1,1)]) -> bool:` Check intersection with points, circles, rectangles, triangles, or composite hitboxes.

**HitboxMinus:** Hitbox-minus. I guess... minus of hitboxes.

Additional attributes:
- `self.hitbox1`: Minuend hitbox.
- `self.hitbox2`: Subtrahend hitbox.

Modified methods:
- `def intersects(self, other: "HitboxObject | Hitbox", samples: int = 100, bound: List[Coord]=[Coord(0,0),Coord(1,1)]) -> bool:` Check intersection with points, circles, rectangles, triangles, or composite hitboxes.

### 5.8 vizwiz.Object

Class for drawable objects composed of shapes and/or other objects, with an optional hitbox.

Attributes:
- `Object.master`: Display or Screen containing the object.
- `Object.origin`: Relative origin.
- `Object.id`: String identifier.
- `Object.shapes`: List of shapes and nested objects.
- `Object.hitbox`: Hitbox associated with the object.
- `Object.rotations`: List of rotations applied during drawing.

Methods:
- `def __init__(self, master: Display | Screen, origin: Coord, id: str, shapes: Optional[List[Shape | Object]] = None, hitbox: Optional[Hitbox] = None, rotations: Optional[List[Rotation]] = None) -> None:` Initialize an object.
- `def shift(self, point: Coord) -> None:` Shift the object and its hitbox.
- `def move(self, point: Coord) -> None:` Move the object to a new position.
- `def draw(self, shift=Coord(0, 0), rots: List[Rotation] = []) -> None:` Draw all contained shapes and objects using the supplied translation and rotations.
- `def intersects(self, other: Object) -> bool:` Check intersection with another object's hitbox.
- `def convert(self, point: Coord) -> Coord:` Convert a local point to the object's master's coordinates.
- `def add_shape(self, shape: Shape | Object) -> None:` Add a shape or nested object.
- `def add_hitboxobject(self, hitbox: HitboxObject) -> None:` Add a hitbox object to the object's hitbox.
- `def set_hitbox(self, hitbox: Hitbox) -> None:` Replace the object's hitbox.

Additional notes:
- Objects can contain other objects.
- Objects support lists of rotations.
- During drawing, nested objects receive inherited rotations combined with their own rotations.
- The display passes top-level object rotations into the drawing process.

### 5.9 vizwiz.Interpolation

Base class for interpolation between two points.

Attributes:
- `Interpolation.start`: Start time.
- `Interpolation.duration`: Duration.
- `Interpolation.point1`: Starting coordinate.
- `Interpolation.point2`: Ending coordinate.

Methods:
- `def __init__(self, start: float, duration: float, point1: Coord, point2: Coord) -> None:` Initialize the interpolation.
- `def finished(self) -> bool:` Return True if the interpolation has finished.
- `def active(self) -> bool:` Return True if the interpolation is currently active.
- `def interpolate(self) -> Coord:` Return the interpolated coordinate. Must be implemented by subclasses.

There are currently four subclasses:

**LinTerp:** Linear interpolation.

Modified methods:
- `def interpolate(self) -> Coord:` Return a linearly interpolated coordinate.

**SmoothStep:** Smoothstep interpolation.

Modified methods:
- `def interpolate(self) -> Coord:` Return a coordinate using smoothstep easing.

**SmootherStep:** Smootherstep interpolation.

Modified methods:
- `def interpolate(self) -> Coord:` Return a coordinate using smootherstep easing.

**TanhTween:** Hyperbolic tangent interpolation.

Additional attributes:
- `TanhTween.sharpness`: Controls the sharpness of the easing curve.

Modified methods:
- `def __init__(self, start: float, duration: float, point1: Coord, point2: Coord, sharpness: float = 3.0) -> None:` Initialize a tanh-based interpolation.
- `def interpolate(self) -> Coord:` Return a coordinate using hyperbolic tangent easing.

### 5.10 vizwiz.MultInterp

Class for executing multiple interpolations sequentially.

Attributes:
- `MultInterp.tweens`: Sequence of interpolations.
- `MultInterp.index`: Index of the current interpolation.

Methods:
- `def __init__(self, tweens: Sequence[Interpolation]) -> None:` Initialize an interpolation sequence.
- `def active(self) -> bool:` Return True if there are remaining interpolations.
- `def finished(self) -> bool:` Return True if all interpolations have finished.
- `def interpolate(self) -> Coord:` Return the current interpolation's coordinate and advance when appropriate.

There is currently one subclass:

**Looper:** Looping interpolation sequence.

Additional attributes:
- `Looper.start_time`: Start time of the most recent loop.

Modified methods:
- `def __init__(self, tweens: Sequence[Interpolation | MultInterp]) -> None:` Initialize a looping interpolation sequence.
- `def interpolate(self) -> Coord:` Return the current interpolated coordinate and restart the sequence when it finishes.

### 5.11 vizwiz.Generator

Class for generating a sequence of coordinates from an interpolation.

Attributes:
- `Generator.tween`: Interpolation used to generate coordinates.

Methods:
- `def __init__(self, tween) -> None:` Initialize the generator with an interpolation and set its duration to 1.
- `def generate(self, steps: float, start: float = 0, end: float = 1) -> list*A potentially unsafe link has been removed* Generate a list of coordinates by sampling the interpolation between the specified start and end values.

Additional notes:
- The generator modifies the supplied tween's timing attributes.
- `steps` determines the number of generated coordinates, using its integer value.
- The default sampling interval is from 0 to 1.

### 5.12 vizwiz.VizWiz

Visualization wrapper around turtle for drawing displays.

Attributes:
- `VizWiz.screen`: Turtle screen.
- `VizWiz.mouse`: Mouse object.
- `VizWiz.turtle`: Turtle used for rendering.
- `VizWiz.displays`: Dictionary of displays and screens.

Methods:
- `def __init__(self, width: int = 800, height: int = 600, title: str = "VizWiz Visualization") -> None:` Initialize VizWiz.
- `def add_display(self, obj: Display | Screen) -> None:` Add a display or screen.
- `def remove_display(self, id: str) -> None:` Remove a display by ID.
- `def draw_frame(self) -> None:` Draw a single frame for all displays.
- `def create_rectangle(self, origin: Coord, top_right: Coord, fill: bool = True, color: str = "black", fill_color: str = "black", width: int = 1) -> None:` Draw a rectangle.
- `def create_circle(self, origin: Coord, radius: float, fill: bool = True, color: str = "black", fill_color: str = "black", width: int = 1) -> None:` Draw a circle.
- `def create_line(self, origin: Coord, end: Coord, color: str = "black", width: int = 1) -> None:` Draw a line.
- `def create_text(self, origin: Coord, text: str, color: str = "black", align: str = "left", font: tuple[str, int, str] = ("Arial", 12, "normal")) -> None:` Write text.
- `def create_polygon(self, points: List[Coord], fill: bool = True, color: str = "black", fill_color: str = "black", width: int = 1) -> None:` Draw a polygon.

### 5.13 vizwiz.Display

Fixed display for drawing objects.

Attributes:
- `Display.master`: VizWiz containing the display.
- `Display.origin`: Relative origin.
- `Display.top_right`: Top-right corner.
- `Display.id`: String identifier.
- `Display.objects`: Dictionary of objects.
- `Display.scale`: Coordinate scale.
- `Display.tweens`: Dictionary of interpolations assigned to objects.

Methods:
- `def __init__(self, master: VizWiz, origin: Coord, top_right: Coord, id: str, objects: Optional[Dict[str, Object]] = None, scale: int = 20) -> None:` Initialize a display.
- `def add_tween(self, id: str, tween: MultInterp | Looper | Interpolation) -> None:` Assign a tween to an object.
- `def remove_tween(self, id: str) -> None:` Remove a tween.
- `def update_tweens(self) -> None:` Update interpolations and move their corresponding objects.
- `def add_object(self, id: str, object: Object) -> None:` Add an object.
- `def remove_object(self, id: str) -> None:` Remove an object.
- `def draw(self) -> None:` Draw all objects, passing their rotations to the drawing methods.
- `def create_rectangle(self, origin: Coord, top_right: Coord, specs: Optional[Dict[str, Any]] = None) -> None:` Create a rectangle.
- `def create_circle(self, origin: Coord, radius: float, specs: Optional[Dict[str, Any]] = None) -> None:` Create a circle.
- `def create_line(self, origin: Coord, end: Coord, specs: Optional[Dict[str, Any]] = None) -> None:` Create a line.
- `def create_polygon(self, points: List[Coord], specs: Optional[Dict[str, Any]] = None) -> None:` Create a polygon.
- `def create_text(self, origin: Coord, text: str, specs: Optional[Dict[str, Any]] = None) -> None:` Create text.
- `def get_mouse_as_coord(self):` Get the mouse position in display coordinates.
- `def get_mouse_as_hitbox(self):` Return the mouse position as a point hitbox.
- `def convert(self, point: Coord) -> Coord:` Convert a local coordinate to screen coordinates.

There is currently one subclass:

**Screen:** Pannable and zoomable display.

Additional attributes:
- `Screen.pan_offset`: Current pan offset.
- `Screen.zoom_factor`: Current zoom factor.

Additional methods:
- `def pan(self, offset: Coord) -> None:` Pan the screen by a given offset.
- `def zoom(self, factor: float) -> None:` Multiply the current zoom factor by the specified value.

Modified methods:
- `def __init__(self, master: VizWiz, origin: Coord, top_right: Coord, id: str, objects: Optional[Dict[str, Object]] = None, scale: int = 20) -> None:` Initialize a screen.
- `def convert(self, point: Coord) -> Coord:` Convert a local coordinate while accounting for zoom and panning.
- `def get_mouse_as_coord(self):` Convert the mouse position into local coordinates while accounting for zoom and panning.

### 5.14 vizwiz.Engine

Class for managing VizWiz and displays.

Attributes:
- `Engine.viz`: VizWiz instance associated with the engine. Initially None.

Methods:
- `def __init__(self) -> None:` Initialize the engine.
- `def draw_frame(self) -> None:` Clear the turtle and draw a frame for all displays.
- `def quit(self) -> None:` Close the VizWiz window.

### 5.15 vizwiz.Mouse

Class for tracking mouse input and gestures.

Attributes:
- `Mouse.mouse_pos`: Current mouse position.
- `Mouse.mouse_state`: Dictionary recording mouse-button states.
- `Mouse.click_start_time`: Dictionary recording click start times.
- `Mouse.click_start_loc`: Dictionary recording click start positions.

Mouse button keys:
- `LMB`: Left mouse button.
- `RMB`: Right mouse button.
- `MMB`: Middle mouse button.
- `MBD`: Any mouse button down.

Methods:
- `def __init__(self) -> None:` Initialize the mouse.
- `def __getitem__(self, key: str) -> bool:` Get the state of a mouse button.
- `def __setitem__(self, key: str, value: bool) -> None:` Set the state of a mouse button.
- `def on_left_click(self, x: float, y: float) -> None:` Handle left-button down.
- `def on_middle_click(self, x: float, y: float) -> None:` Handle middle-button down.
- `def on_right_click(self, x: float, y: float) -> None:` Handle right-button down.
- `def on_release(self, x: float, y: float) -> None:` Handle mouse-button release.
- `def click_duration(self, button: str) -> Optional*A potentially unsafe link has been removed* Return the elapsed time since the specified button was pressed, or None if unavailable.
- `def click_displacement(self, button: str) -> Optional*A potentially unsafe link has been removed* Return the distance traveled since the specified button was pressed, or None if unavailable.
- `def gesture(self) -> str:` Return a string describing the current mouse gesture.

Gesture representation:
- `L`: Left button.
- `R`: Right button.
- `M`: Middle button.
- `D`: Dragging, followed by elapsed time.
- `C`: Clicking or holding without significant displacement, followed by elapsed time.
- `~~`: A button is down but its starting location is unavailable.
- `none`: No mouse button is down.

A displacement greater than 10 is classified as dragging.

### 5.16 vizwiz.Keyboard

Class for handling keyboard input.

Attributes:
- `Keyboard.screen`: Turtle screen associated with the keyboard.
- `Keyboard.keystamps`: Dictionary recording timestamps for registered or pressed keys.
- `Keyboard.keystates`: Dictionary recording whether keys are currently pressed.

Methods:
- `def __init__(self, screen: turtle._Screen) -> None:` Initialize the keyboard.
- `def hook_button(self, keyname: str) -> None:` Register a key for press and release events.
- `def presskey(self, keyname: str) -> None:` Record a key press and update its timestamp.
- `def releasekey(self, keyname: str) -> None:` Record a key release.
- `def down(self, keyname: str) -> bool:` Return True if the key is currently pressed.
- `def up(self, keyname: str) -> bool:` Return True if the key is currently released.

### 5.17 utils.py

Contains mathematical utilities for interpolation and geometric calculations.

Constants:
- `loop`: Value equal to `10 ** 8`, used as a large duration for looping movement.
- `halfrot`: Value equal to `math.pi`, representing half a full rotation in radians.

Methods:
- `def distance(point1, point2):` Calculate the Euclidean distance between two points.
- `def tanhtween(t, sharpness):` Calculate a normalized hyperbolic tangent easing value.
- `def area(point1, point2, point3):` Calculate the area of the triangle defined by three points.
- `def circle_intersect(O, radius, P1, P2):` Check whether a circle intersects a line segment.
- `def orient(a, b, c):` Calculate the orientation of three points using the 2D cross product.
- `def on_segment(A, B, C):` Check whether point B lies on segment AC.
- `def segments_intersect(P1, P2, Q1, Q2):` Check whether two line segments intersect, including collinear cases.
- `def MonteCarlo(hitbox : vizwiz.Hitbox | vizwiz.HitboxObject, samples: int = 100, bound: List[vizwiz.Coord]=[vizwiz.Coord(0,0),vizwiz.Coord(1,1)]):` Turns a hitbox into a hitbox object of points using Monte Carlo sampling.

Additional notes:
- `distance()` returns a nonnegative distance.
- `area()` returns the absolute triangle area.
- `orient()` returns a signed value indicating orientation.
- `on_segment()` includes segment endpoints.
- `segments_intersect()` handles both ordinary intersections and collinear overlaps.
- `tanhtween()` is used by the `TanhTween` interpolation class.
- `MonteCarlo()` is used by the `HitboxMinus` and `HitboxIntersection` classes.

## 6. Examples
Here is an example from tests/test_square.py.
```text
import time
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from vispen.vizwiz import (
    Engine,
    VizWiz,
    Display,
    Object,
    Coord,
    Rect,
    TanhTween,
    Looper,
    MultInterp
)


# 1. Create the engine
engine = Engine()

# 2. Create VizWiz explicitly (required in v1.1.2b)
viz = VizWiz()
engine.viz = viz

# 3. Create the display and add it to VizWiz
display = Display(
    master=viz,
    origin=Coord(-200, -150),
    top_right=Coord(200, 150),
    id="main",
    scale=20
)
viz.add_display(display)

# 4. Create the box object
box = Object(
    master=display,
    origin=Coord(0, 0),
    id="box",
    shapes=[
        Rect(
            origin=Coord(0, 0),
            top_right=Coord(2, 2),
            specs={"fill_color": "blue", "color": "green", "width": 5}
        )
    ]
)
display.add_object("box", box)

# 5. Let VizWiz initialize
time.sleep(0.1)
start = time.time()

# 6. Create the four tweens for the square path
tweens = [
    TanhTween(start,     2, Coord(0, 0),  Coord(10, 0),  3),
    TanhTween(start + 2, 2, Coord(10, 0), Coord(10, 10), 3),
    TanhTween(start + 4, 2, Coord(10, 10), Coord(0, 10),  3),
    TanhTween(start + 6, 2, Coord(0, 10),  Coord(0, 0),   3),
]

# 7. Wrap them in a looping chain
chain = Looper([MultInterp(tweens)])

# 8. Add tween to display
display.add_tween("box", chain)

# 9. Run the engine loop
fps = 60
while True:
    engine.draw_frame()
    time.sleep(1 / fps)
```
And here is an example from tests/test_button.py.
```text
import time
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from vispen.vizwiz import (
    Engine, VizWiz, Display, Object, Coord, Rect, Hitbox, HitboxRect, Text
)

engine = Engine() # First step, creating the engine
vizwiz = VizWiz() # Next, we create the VizWiz
engine.viz = vizwiz
display = Display(
    master=engine.viz,
    origin=Coord(0, 0),
    top_right=Coord(400, 300),
    id="main",
    scale=20
) # This is how you create the display.
vizwiz.add_display(display)

button = Object(
    master=display,
    origin=Coord(9,6.5),
    id="button"
) # We create a button object. Now it's time to give it its shape.

button_body = Rect(
    origin=Coord(0, 0),
    top_right=Coord(2, 2),
    specs={
        "fill_color":"pink",
        "color":"purple",
        "width":3
        }
)
button.add_shape(button_body)
button_hitbox = Hitbox([]) # We initialize an empty hitbox.
button_hitbox.add_hitboxobject(HitboxRect(button_hitbox, Coord(0,0), Coord(2,2), display)) # We add a button hitbox to it.
button.set_hitbox(button_hitbox) # We set the hitbox.
# Now, let's add some text!
button_text = Text(
    origin=Coord(1,1),
    text="Click me to swap my color scheme!"
    )
# We will have to add it to the button.
button.add_shape(button_text)
# Finally, we'll add the button to the display.
display.add_object("button", button)
fps = 60
time.sleep(0.1)

while True:
    if vizwiz.mouse["MBD"]:
        if button.hitbox.on_mouse():
            # We'll swap the color scheme.
            button_body.specs = {
                "fill_color":"purple",
                "color":"pink",
                "width":3
                }
    engine.draw_frame() # Finally, we draw the frame.
    time.sleep(1 / fps)
```
Here is an example from tests/test_grid.py:
```text
import time
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from vispen.vizwiz import (
    Engine,
    VizWiz,
    Display,
    Object,
    Coord,
    Segment
)

engine = Engine() # First step, creating the engine
vizwiz = VizWiz() # Next, we create the VizWiz
engine.viz = vizwiz
display = Display(
    master=engine.viz,
    origin=Coord(0, 0),
    top_right=Coord(400, 300),
    id="main",
    scale=20
) # This is how you create the display.
vizwiz.add_display(display)

# In this project, we'll draw a bunch of segments! So, we'll create a grid object.
grid = Object(
    master=display,
    origin=Coord(0, 0),
    id="grid"
)
# First, we'll draw the vertical segments.
for x in range(0, 21):
    segment = Segment(
        origin=Coord(x, 0),
        end=Coord(x, 15),
        specs={"color":"black", "width":1}
    )
    grid.add_shape(segment)
# Next, we'll draw the horizontal segments.
for y in range(0, 16):
    segment = Segment(
        origin=Coord(0, y),
        end=Coord(20, y),
        specs={"color":"black", "width":1}
    )
    grid.add_shape(segment)
display.add_object("grid", grid) # Finally, we add the grid to the display.

# Time for the engine loop!
fps = 60
while True:
    engine.draw_frame()
    time.sleep(1 / fps)
```
And here is an example from tests/test_platformer.py:
```text
import time
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from vispen.vizwiz import (
    Engine,
    VizWiz,
    Display,
    Object,
    Coord,
    Rect,
    Hitbox,
    HitboxRect,
    Keyboard
)

engine = Engine() # First step, creating the engine
vizwiz = VizWiz(width=600, height=400, title="Platformer") # Next, we create the VizWiz
engine.viz = vizwiz
display = Display(
    master=engine.viz,
    origin=Coord(-300, -200),
    top_right=Coord(300, 200),
    id="main",
    scale=50
) # This is how you create the display.
vizwiz.add_display(display)
keyboard_0 = Keyboard(vizwiz.screen) # This is how you create the keyboard. The 0 is simply an identifier. It is really not required.
keyboard_0.hook_button("Up")
keyboard_0.hook_button("Right")
keyboard_0.hook_button("Left")

#Presetting
global level
global levels
global colors
level = 0
levels = {
0: [
    [0,0,0,0,0,0,0,0,0,0,0,4],
    [0,0,0,1,2,1,1,1,5,1,1,1],
    [0,0,0,3,0,1,0,0,0,0,0,0],
    [0,0,0,0,0,1,0,0,0,0,0,0],
    [0,0,0,1,2,1,0,0,0,0,0,0],
    [0,0,0,0,0,1,0,0,0,0,0,0],
    [1,6,7,1,1,1,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0]
],
1: [
    [0,0,0,0,0,0,0,0,0,0,0,0],
    [4,1,2,2,2,2,1,0,0,0,0,0],
    [1,1,5,5,5,5,5,1,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,1,1,0,0,0],
    [0,1,0,0,0,0,0,0,1,0,7,0],
    [0,0,0,0,0,0,0,1,1,0,1,0],
    [1,1,0,0,0,0,0,1,1,0,1,0]
]
}
colors = ['#FFFFFF', '#000000', '#777777', '#2A1503', '#00ED00', '#FF0000', '#FFED00', '#BBBB00']
color_to_number = {color: index for index, color in enumerate(colors)}
#colors 0 'Air    '1 'Ground '2 'One-Way'3 'Sticky '4 'Goal   '5 'Lava   '6 'Jump   '7 'Bounce '.

player = Object(
    master=display,
    origin=Coord(0.1, 2.1),
    id="player",
    shapes=[
        Rect(
            origin=Coord(0, 0),
            top_right=Coord(0.8, 0.8),
            specs={"fill_color": "#6B7AC6", "color": "#6B7AC6", "width": 0}
        )
    ]
)
player_hitbox = Hitbox([])
player_hitbox_rect = HitboxRect(player_hitbox, Coord(0.1, 2.1), Coord(0.9, 2.9), display)
player_hitbox.add_hitboxobject(player_hitbox_rect)
player.set_hitbox(player_hitbox)
xvel = 0
yvel = 0
falling = 0
buffer = 0
# This is gonna be a bit weird. We'll need to create a function for creating objects, which are cells, but those objects will also be in an object.

def create_level(level_data):
    global display
    level_object = Object(
        master=display,
        origin=Coord(0, 0),
        id="level"
    )
    for y, row in enumerate(level_data[::-1]):
        for x, cell in enumerate(row):
            if cell != 0:
                if cell == 2:
                    cell_object = Object(
                        master=display,
                        origin=Coord(x, y+0.9),
                        id=f"cell_{x}_{y}"
                    )
                    rect = Rect(
                        origin=Coord(0, 0),
                        top_right=Coord(1, 0.1),
                        specs={"fill_color": colors[cell], "color": colors[cell], "width": 0}
                    )
                else:
                    cell_object = Object(
                        master=display,
                        origin=Coord(x, y),
                        id=f"cell_{x}_{y}"
                    )
                    rect = Rect(
                        origin=Coord(0, 0),
                        top_right=Coord(1, 1),
                        specs={"fill_color": colors[cell], "color": colors[cell], "width": 0}
                    )
                cell_object.add_shape(rect)
                # now we'll add a hitbox
                hitbox = Hitbox([])
                if cell == 2:
                    hitbox_rect = HitboxRect(hitbox, Coord(x, y+0.9), Coord(x + 1, y + 1), display)
                else:
                    hitbox_rect = HitboxRect(hitbox, Coord(x, y), Coord(x + 1, y + 1), display)
                hitbox.add_hitboxobject(hitbox_rect)
                cell_object.set_hitbox(hitbox)
                level_object.add_shape(cell_object)
    return level_object

def get_collisions(player: Object, level_object):
    global color_to_number
    collisions = set()
    for shape in level_object.shapes:
        if isinstance(shape, Object) and shape.hitbox and shape.id.startswith("cell_") and isinstance(shape.shapes[0], Rect):
            if player.intersects(shape):
                collisions.add(color_to_number[shape.shapes[0].specs["fill_color"]])
    return collisions

level_object = create_level(levels[level])
level_object.add_shape(player)
display.add_object("level", level_object)

fps = 60
while True:
    yvel -= 1/300
    falling += 1
    xvel *= 0.9
    if xvel < 0.01 and xvel > -0.01:
        xvel = 0
    player.shift(Coord(0, yvel))
    collisions = get_collisions(player, level_object)
    if 1 in collisions or 3 in collisions or (2 in collisions and yvel < 0):
        while 1 in collisions or 2 in collisions or 3 in collisions:
            player.shift(Coord(0, -abs(yvel)/(300 * yvel)))
            collisions = get_collisions(player, level_object)
            if yvel < 0:
                falling = 0
            else:
                falling = 5
        yvel = 0
    if keyboard_0.down("Up") and falling <= 4:
        yvel = 0.07
    if 6 in collisions:
        yvel = 0.13
    if 7 in collisions:
        yvel = 0.17
    if keyboard_0.down("Right"):
        xvel += 0.02
    if keyboard_0.down("Left"):
        xvel -= 0.02
    player.shift(Coord(xvel, 0))
    collisions = get_collisions(player, level_object)
    if 1 in collisions or 3 in collisions or player.origin.x < 0 or player.origin.x > 11.1:
        edge = player.origin.x < 0 or player.origin.x > 11.1
        if 1 in collisions:
            s = -0.25 * abs(xvel)/(xvel)
        if 3 in collisions:
            s = 0
        while 1 in collisions or 3 in collisions or player.origin.x < 0 or player.origin.x > 11.1:
            player.shift(Coord(-abs(xvel)/(300 * xvel), 0))
            collisions = get_collisions(player, level_object)
        player.shift(Coord(-abs(xvel)/(300 * xvel), 0))
        xvel = 0
        if keyboard_0.down("Up") and not edge:
            yvel = 0.07
            xvel = s
    engine.draw_frame()
    collisions = get_collisions(player, level_object)
    if 4 in collisions:
        level += 1
        if level < len(levels):
            player.move(Coord(0.1, 2.1))
            display.remove_object("level")
            level_object = create_level(levels[level])
            level_object.add_shape(player)
            display.add_object("level", level_object)
        else:
            engine.quit()
    if 5 in collisions or player.origin.y < 0:
        player.move(Coord(0.1, 2.1))
        display.remove_object("level")
        level_object = create_level(levels[level])
        level_object.add_shape(player)
        display.add_object("level", level_object)
    time.sleep(1 / fps)
```
Here is an example from tests/test_circle_gradient.py:
```
import time
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from vispen.vizwiz import (
    Engine,
    VizWiz,
    Display,
    Object,
    Coord,
    Circle
)

engine = Engine() # First step, creating the engine
vizwiz = VizWiz() # Next, we create the VizWiz
engine.viz = vizwiz
display = Display(
    master=engine.viz,
    origin=Coord(0, 0),
    top_right=Coord(400, 300),
    id="main",
    scale=20
) # This is how you create the display.
vizwiz.add_display(display)

# In this project, we'll create a fake gradient.
gradient = Object(
    master=display,
    origin=Coord(0, 0),
    id="gradient"
)

for x in range(51):
    segment = Circle(
        origin=Coord(0,0),
        radius=(50-x)/20,
        specs={"color": f"#{round(255-x*5.1):02x}{round(255-x*5.1):02x}{round(255-x*5.1):02x}", "width": 3}
    )
    gradient.add_shape(segment)
display.add_object("gradient", gradient) # Finally, we add the gradient to the display.

fps = 60
while True:
    engine.draw_frame()
    time.sleep(1 / fps)

# This looks very good! Gradients coming by or in Vispen v2.0!
```
---

## 7. Project Structure

Vispen uses a simple, readable layout that keeps the core library inside `src/vispen` and metadata at the top level.

### Folder layout

```text
    vispen/
    ├── src/
    │   └── vispen/
    │       ├── __init__.py
    │       ├── vizwiz.py
    │       ├── display.py
    │       ├── object.py
    │       ├── coord.py
    │       └── utils.py
    ├── tests/
    ├── pyproject.toml
    ├── README.md
    └── LICENSE
```

### Explanation of `src/vispen`

- `vizwiz.py` — main engine logic (VizWiz, Screen, Engine, Mouse)  
- `display.py` — Display and Screen classes  
- `object.py` — Object definitions and behavior  
- `coord.py` — coordinate math utilities  
- `utils.py` — shared helpers and internal utilities  

---

## 8. Versioning

### Current version

Vispen stores its version in `src/vispen/__init__.py`:

    __version__ = "0.x.y"

### How versioning works

Vispen follows a semantic-style pattern:

- **MAJOR** — breaking API changes  
- **MINOR** — new features, no breaking changes  
- **PATCH** — bug fixes and small improvements  

### How to check `vispen.__version__`

    import vispen
    print(vispen.__version__)

or:

    python -c "import vispen; print(vispen.__version__)"

---

## 9. Contributing

### How to clone

    git clone https://github.com/Rhonotation/vispen-python-lib.git
    cd vispen-python-lib

### How to install in editable mode

    pip install -e .

### How to submit feedback or PRs

1. Open an issue describing the bug or feature request  
2. Fork the repository  
3. Create a branch for your changes  
4. Run tests:

       pytest

5. Open a pull request explaining your changes  

---

## 10. License

### License type

Vispen is released under the **Apache 2.0 License**.

### Link to LICENSE file

    LICENSE

at the root of the repository. Actually, I can't find it. Could somebody please help?
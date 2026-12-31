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

engine = Engine()

viz = VizWiz()
engine.viz = viz

display = Display(
    master=viz,
    origin=Coord(-200, -150),
    top_right=Coord(200, 150),
    id="main",
    scale=20
)

viz.add_display(display)

box = Object(
    master=display,
    origin=Coord(0, 0),
    id="box",
    shapes=[
        Rect(Coord(0, 0), Coord(2, 2))
    ]
)

display.add_object("box", box)

tween = TanhTween(
    start=time.time(),
    duration=3,
    point1=Coord(0, 0),
    point2=Coord(10, 10),
    sharpness=3
)

display.add_tween("box", tween)

while True:
    engine.draw_frame()
    time.sleep(1 / 60)
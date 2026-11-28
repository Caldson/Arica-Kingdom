"""Arica Kingdom entry point."""
from __future__ import annotations

import argparse
import multiprocessing
import os
import sys


def _bootstrap_path():
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)


def main():
    multiprocessing.freeze_support()
    _bootstrap_path()
    from arica import app, config

    parser = argparse.ArgumentParser(prog="Arica Kingdom")
    parser.add_argument("--preset", default="medium", choices=["low", "medium", "high"])
    parser.add_argument("--shot", default="")
    parser.add_argument("--pos", default="")
    parser.add_argument("--look", default="")
    parser.add_argument("--hour", default="")
    parser.add_argument("--weather", default="")
    parser.add_argument("--frames", type=int, default=45)
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--cam-height", type=float, default=14.0)
    parser.add_argument("--no-city", action="store_true")
    parser.add_argument("--skip-road", action="store_true")
    parser.add_argument("--grant-all", action="store_true")
    parser.add_argument("--autoplay", action="store_true")
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--enter", default="")
    parser.add_argument("--screen", default="")
    parser.add_argument("--debug-text", action="store_true")
    parser.add_argument("--debug-shadow", action="store_true")
    parser.add_argument("--no-hud", action="store_true")
    parser.add_argument("--debug-fps", action="store_true")
    args = parser.parse_args()

    app.CLI["preset"] = args.preset
    app.CLI["shot"] = args.shot
    if args.pos:
        x, z = args.pos.split(",")
        app.CLI["pos"] = (float(x), float(z))
    if args.look:
        x, z = args.look.split(",")
        app.CLI["look"] = (float(x), float(z))
    if args.hour:
        app.CLI["hour"] = float(args.hour)
    app.CLI["weather"] = args.weather
    app.CLI["frames"] = args.frames
    app.CLI["height"] = args.cam_height
    app.CLI["size"] = (args.width, args.height)
    app.CLI["grant_all"] = args.grant_all
    app.CLI["no_city"] = args.no_city
    app.CLI["skip_road"] = args.skip_road
    app.CLI["autoplay"] = args.autoplay
    app.CLI["play"] = args.play
    app.CLI["enter"] = args.enter
    app.CLI["screen"] = args.screen
    app.CLI["debug_text"] = args.debug_text
    app.CLI["debug_shadow"] = args.debug_shadow
    app.CLI["no_hud"] = args.no_hud
    app.CLI["debug_fps"] = args.debug_fps
    print(f"{config.GAME_NAME} {config.GAME_VERSION}")
    app.run()


if __name__ == "__main__":
    main()

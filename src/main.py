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
    parser.add_argument("--bottle-test", action="store_true")
    parser.add_argument("--bottles", type=int, default=0)
    parser.add_argument("--no-login", action="store_true")
    parser.add_argument("--login-screen", action="store_true")
    parser.add_argument("--fullscreen", action="store_true")
    parser.add_argument("--auto-e", action="store_true")
    parser.add_argument("--worldmap", action="store_true")
    parser.add_argument("--save-test", action="store_true")
    parser.add_argument("--load-test", action="store_true")
    parser.add_argument("--sprint-test", action="store_true")
    parser.add_argument("--metro-flow", action="store_true")
    parser.add_argument("--platform-shot", action="store_true")
    parser.add_argument("--line-shot", type=int, default=0)
    parser.add_argument("--map-zoom", type=float, default=0.0)
    parser.add_argument("--map-cx", type=float, default=0.0)
    parser.add_argument("--map-cz", type=float, default=0.0)
    parser.add_argument("--e-test", action="store_true")
    parser.add_argument("--exit-test", action="store_true")
    parser.add_argument("--fake-library", default="")
    parser.add_argument("--ride-test", action="store_true")
    parser.add_argument("--bus-test", action="store_true")
    parser.add_argument("--close-test", action="store_true")
    parser.add_argument("--resort-test", action="store_true")
    parser.add_argument("--title-esc-test", action="store_true")
    parser.add_argument("--taxi-test", action="store_true")
    parser.add_argument("--speed-test", action="store_true")
    parser.add_argument("--hide-hud", action="store_true")
    parser.add_argument("--hide-player", action="store_true")
    parser.add_argument("--gui-scale", type=float, default=0.0)
    parser.add_argument("--font-scale", type=float, default=0.0)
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
    app.GameApp.window_size = (args.width, args.height)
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
    app.CLI["bottle_test"] = args.bottle_test
    app.CLI["bottles"] = args.bottles
    app.CLI["no_login"] = args.no_login
    app.CLI["login_screen"] = args.login_screen
    app.CLI["fullscreen"] = args.fullscreen
    app.CLI["auto_e"] = args.auto_e
    app.CLI["worldmap"] = args.worldmap
    app.CLI["save_test"] = args.save_test
    app.CLI["load_test"] = args.load_test
    app.CLI["sprint_test"] = args.sprint_test
    app.CLI["metro_flow"] = args.metro_flow
    app.CLI["platform_shot"] = args.platform_shot
    app.CLI["line_shot"] = args.line_shot
    app.CLI["map_zoom"] = args.map_zoom
    app.CLI["map_cx"] = args.map_cx
    app.CLI["map_cz"] = args.map_cz
    app.CLI["e_test"] = args.e_test
    app.CLI["exit_test"] = args.exit_test
    app.CLI["fake_library"] = args.fake_library
    app.CLI["ride_test"] = args.ride_test
    app.CLI["bus_test"] = args.bus_test
    app.CLI["close_test"] = args.close_test
    app.CLI["resort_test"] = args.resort_test
    app.CLI["title_esc_test"] = args.title_esc_test
    app.CLI["taxi_test"] = args.taxi_test
    app.CLI["speed_test"] = args.speed_test
    app.CLI["hide_hud"] = args.hide_hud
    app.CLI["hide_player"] = args.hide_player
    app.CLI["gui_scale"] = args.gui_scale
    app.CLI["font_scale"] = args.font_scale
    print(f"{config.GAME_NAME} {config.GAME_VERSION}")
    app.run()


if __name__ == "__main__":
    main()

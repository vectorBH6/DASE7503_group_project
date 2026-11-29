"""Export the mission planner's field coordinates and read-only navigation display."""

import json
import math
from pathlib import Path
import time


class NavigationMap:
    def __init__(self, directory, field, start_zone):
        self.directory = directory
        self.field = field
        self.start_zone = start_zone
        self.origin = ((start_zone[0]+start_zone[1])/2, (start_zone[2]+start_zone[3])/2)
        self.state = dict(xy=None, yaw_deg=None, path=[], stage="等待底盘就绪", rack=None,
                          delivered=[], carrying=False, status="running")

    def xy(self, internal):
        forward, left = internal[:2]
        return [round(self.origin[1]-left, 8), round(forward-self.origin[0], 8)]

    def box(self, forward_min, forward_max, left_min, left_max):
        return self.xy((forward_min, left_max)) + self.xy((forward_max, left_min))

    def write(self, order, legs, live):
        field = self.field
        rack_size = [2*field.half_width, 2*field.half_depth]
        racks = [dict(id=k, center=self.xy(p), size=rack_size, yaw_deg=math.degrees(field.rack_yaws[k]))
                 for k, p in field.racks.items()]
        slots = [dict(id=str(i+1), center=self.xy(p), size=rack_size, yaw_deg=math.degrees(field.drop_yaw))
                 for i, p in enumerate(field.drop_slots)]
        posts = [dict(id=k, center=self.xy((x,y)), size=[2*hy, 2*hx])
                 for k, (x,y,hx,hy) in field.posts.items()]
        view_legs = []
        for leg in legs:
            item = dict(leg, points=[self.xy(p) for p in leg["points"]])
            if "scan" in leg:
                item["scan"] = {k: self.xy(v) if k.endswith("_xy") else v for k, v in leg["scan"].items()}
            view_legs.append(item)
        payload = dict(bounds=self.box(0, field.size[0], 0, field.size[1]),
                       start_zone=self.box(*self.start_zone), destination_zone=self.box(*field.destination),
                       robot_size=[2*field.empty_half[1], 2*field.empty_half[0]], racks=racks,
                       slots=slots, posts=posts, order=order, live=live, legs=view_legs)
        template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
        encoded = json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        page = self.directory / "navigation.html"
        page.write_text(template.replace("__ROUTE_JSON__", encoded.replace("<", r"\u003c")), encoding="utf-8")
        if live:
            self.publish()
        print(f"导航网页：{page.resolve()}", flush=True)

    def publish(self):
        self.state["updated_unix_s"] = time.time()
        tmp = self.directory / "navigation_state.tmp"
        tmp.write_text(json.dumps(self.state, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        tmp.replace(self.directory / "navigation_state.json")

    def serve(self):
        """Serve the current run until the mission exits."""
        from functools import partial
        from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
        from threading import Thread

        class NavigationHandler(SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass  # The map polls once per second; keep the driving terminal readable.

        handler = partial(NavigationHandler, directory=str(self.directory.resolve()))
        try:
            server = ThreadingHTTPServer(("127.0.0.1", 8766), handler)
        except OSError as exc:
            print(f"实时导航未开启（8766）：{exc}", flush=True)
            return None
        Thread(target=server.serve_forever, daemon=True).start()
        print("实时导航 http://127.0.0.1:8766/navigation.html", flush=True)
        return server

    def update(self, event, values, shift):
        # The chassis reports anchored odometry. Mission stages and landmark
        # fixes already include the field translation correction.
        pose = values.get("pose")
        if event in ("robot_ready", "odometry", "move_done", "move_sent") and pose is not None:
            pose = (pose[0]+shift[0], pose[1]+shift[1], pose[2])
        elif event not in ("path", "stage", "qr_map_fix", "wall_map_fix", "failed", "delivered"):
            return
        if pose is not None:
            self.state.update(xy=self.xy(pose), yaw_deg=math.degrees(pose[2]))
        if event == "path":
            self.state["path"] = [self.xy(p) for p in [values["start"], *values["waypoints"]]]
        elif event in ("stage", "qr_map_fix", "wall_map_fix", "failed"):
            self.state["path"] = []
        if event == "stage":
            self.state.update(stage=values["stage"], rack=values.get("rack"), delivered=list(values["delivered"]))
            if values["stage"] == "完成":
                self.state["status"] = "complete"
        if event == "delivered":
            self.state.update(carrying=False, delivered=[*self.state["delivered"], values["rack"]])
        if event == "failed":
            self.state.update(status="failed", reason=values["reason"])
        if "carrying" in values:
            self.state["carrying"] = values["carrying"]
        self.publish()

#!/usr/bin/env python3
"""四货架搬运任务。实车步骤见工作区 README_AUTO.md。

plan 生成导航网页，simulate 离线演练，run 从蓝区中心起步并控制底盘与 S2。
inspect 静止读码，calibrate-dock 在架前测量举升偏移，calibrate-camera 拟合棋盘内参。
"""

import argparse
import heapq
import itertools
import json
import math
import re
import signal
import tempfile
import time
from collections.abc import Mapping
from pathlib import Path
from statistics import median

# Keep the camera helpers available to calibration tools importing rack_mission.
from rack_qr_scan import (DEFAULT_VISION, Vision, VisionCalibrationError, VisionTimeout,
                          decode_finders, rotated, scan_and_approach)


# Metres, radians. Origin is the start-side right corner, looking toward the
# destination. CAD edge dimensions (game-field sheet p.2) and labels (p.3)
# determine the approximate initial centres. Stage and engagement are tunable.
DEFAULT_FIELD = {
    "size_m": [3.02, 2.00],
    "start_zone_m": [0, 0.60, 0.60, 1.40],  # xmin, xmax, ymin, ymax
    "destination_zone_m": [2.22, 3.02, 0.30, 1.70],
    "start_pose": [0.30, 1.00, 0.0],
    "rack_centers_m": {
        "A": [1.895, 1.465], "B": [1.195, 0.625],
        "C": [1.695, 0.315], "D": [1.095, 1.605],
    },
    # Rack depth runs along yaw, width across it. 0 means its broad face
    # opens toward the start when driven into in the +x direction.
    "center_aisle_y_m": 1.045,
    "fixed_posts_m": {"START": [0.52, 1.34, 0.075, 0.075],
                      "END": [2.26, 1.64, 0.075, 0.075]},  # x,y,half-length,half-width
    "post_uncertainty_m": 0.025,
    "rack_staging_m": {"A": None, "B": None, "C": 0.245, "D": None},
    "drop_staging_m": 0.26,
    "rack_depth_m": 0.15,
    "rack_width_m": 0.37,
    "rack_yaw_rad": {"A": 0, "B": 0, "C": 0, "D": 0},
    "entry_yaw_rad": {"A": 0, "B": 0, "C": 0, "D": 0},
    # Centre of engaged rack relative to robot centre in body axes [forward, left].
    "lift_center_offset_m": [0.0, 0.0],
    "staging_distance_m": 0.30,  # additional travel from staging to engagement
    "robot_radius_m": 0.22,     # swept disk, including clearance/rotation
    "loaded_radius_m": 0.24,    # increase for off-centre payloads or protrusions
    "tracking_margin_m": 0.030,  # extra clearance on every segment for positioning error
    "corner_margin_m": 0.02,     # room beyond inflated corners at direction changes
    "drop_centers_m": [[2.78, 1.10], [2.78, 0.59], [2.44, 1.10], [2.44, 0.59]],
    "drop_yaw_rad": 0.0,
}


def _field_vector(values, length, label):
    if len(values) != length:
        raise ValueError(f"{label} 需要 {length} 个数值")
    result = tuple(float(value) for value in values)
    if not all(math.isfinite(value) for value in result):
        raise ValueError(f"{label} 含无效数值")
    return result


def _field_shift(pose, distance):
    x, y, yaw = pose
    return (x + distance * math.cos(yaw), y + distance * math.sin(yaw), yaw)


class Field:
    """Plan horizontal and vertical centreline segments in the field frame.

    obstacles is a mapping from ID to (x, y), or (x, y, rack_yaw_rad) to
    specify a new orientation after depositing a rack. Rays and paths use
    continuous segment checks, including the first and last positions.
    """

    def __init__(self, config, robot_config=None):
        data = {**DEFAULT_FIELD, **config}
        self.size = _field_vector(data["size_m"], 2, "size_m")
        self.start = _field_vector(data["start_pose"], 3, "start_pose")
        self.destination = _field_vector(data["destination_zone_m"], 4, "destination_zone_m")
        self.racks = {key: _field_vector(value, 2, key)
                      for key, value in data["rack_centers_m"].items()}
        self.drop_slots = [_field_vector(value, 2, "drop_centers_m")
                           for value in data["drop_centers_m"]]
        rack_yaws = {**DEFAULT_FIELD["rack_yaw_rad"], **data["rack_yaw_rad"]}
        entry_yaws = {**DEFAULT_FIELD["entry_yaw_rad"], **data["entry_yaw_rad"]}
        self.rack_yaws = {key: float(rack_yaws[key]) for key in self.racks}
        self.entry_yaws = {key: float(entry_yaws[key]) for key in self.racks}
        self.drop_yaw = float(data["drop_yaw_rad"])
        self.lift_offset = _field_vector(data["lift_center_offset_m"], 2, "lift_center_offset_m")
        self.staging = float(data["staging_distance_m"])
        self.radius = float(data["robot_radius_m"])
        self.loaded_radius = float(data["loaded_radius_m"])
        robot = DEFAULT_ROBOT if robot_config is None else {**DEFAULT_ROBOT, **robot_config}
        self.empty_half = float(robot["half_length_m"]), float(robot["half_width_m"])
        self.loaded_half = float(robot["loaded_half_length_m"]), float(robot["loaded_half_width_m"])
        self.aisle_y = float(data["center_aisle_y_m"])
        if not 0 < self.aisle_y < self.size[1]:
            raise ValueError("中央通道 y 坐标必须在场内")
        self.posts = {k: _field_vector(v, 4, k) for k, v in data["fixed_posts_m"].items()}
        if set(self.posts) != {"START", "END"}:
            raise ValueError("须配置 START 和 END 两个实体柱")
        for key, (x, y, hx, hy) in self.posts.items():
            if min(hx, hy) <= 0 or not (hx <= x <= self.size[0]-hx and hy <= y <= self.size[1]-hy):
                raise ValueError(f"{key} 实体柱尺寸或位置无效")
        self.rack_staging = {k: float(v) for k, v in data["rack_staging_m"].items() if v is not None}
        self.drop_staging = float(data["drop_staging_m"])
        self.post_uncertainty = float(data["post_uncertainty_m"])
        if not math.isfinite(self.post_uncertainty) or self.post_uncertainty < 0:
            raise ValueError("固定柱位置不确定量须为非负数")
        if (set(self.rack_staging) - set(self.racks) or
                any(not math.isfinite(d) or d <= 0 for d in self.rack_staging.values())):
            raise ValueError("货架接近距离无效")
        if (min(*self.empty_half, *self.loaded_half) <= 0 or
                any(u > v for u, v in zip(self.empty_half, self.loaded_half)) or
                math.hypot(*self.empty_half) > self.radius or
                math.hypot(*self.loaded_half) > self.loaded_radius):
            raise ValueError("空载/载货转向包络半径或行驶尺寸不足")

        self.half_depth = float(data["rack_depth_m"]) / 2
        self.half_width = float(data["rack_width_m"]) / 2
        self.tracking_margin = float(data["tracking_margin_m"])
        if self.tracking_margin + 1e-9 < robot["clearance_m"] + 0.005:
            raise ValueError("路径跟踪余量至少为雷达净空加 5 mm")
        self.corner_margin = float(data["corner_margin_m"])
        sizes = (*self.size, self.staging, self.drop_staging, self.radius, self.loaded_radius, self.corner_margin,
                 self.half_depth, self.half_width)
        angles = (*self.rack_yaws.values(), *self.entry_yaws.values(), self.drop_yaw)
        if not all(math.isfinite(n) and n > 0 for n in sizes):
            raise ValueError("场地、货架、接近距离及车体包络尺寸须为正数")
        if not math.isfinite(self.tracking_margin) or self.tracking_margin < 0:
            raise ValueError("路径跟踪余量须为非负有限数值")
        if not all(math.isfinite(n) for n in angles):
            raise ValueError("朝向和举升偏移须为有限数值")
        if self.loaded_radius < self.radius:
            raise ValueError("装载包络半径须覆盖车体")
        for letter in self.racks:
            angle = self.rack_yaws[letter] - self.entry_yaws[letter]
            cs, sn = math.cos(angle), math.sin(angle)
            for u, v in itertools.product((-self.half_depth, self.half_depth),
                                          (-self.half_width, self.half_width)):
                dx = self.lift_offset[0] + cs * u - sn * v
                dy = self.lift_offset[1] + sn * u + cs * v
                if (math.hypot(dx, dy) > self.loaded_radius or
                        abs(dx) > self.loaded_half[0] + 1e-9 or abs(dy) > self.loaded_half[1] + 1e-9):
                    raise ValueError(f"装载包络半径未覆盖货架 {letter}，请核对举升偏移和尺寸")
        xmin, xmax, ymin, ymax = self.destination
        if not (0 <= xmin < xmax <= self.size[0] and 0 <= ymin < ymax <= self.size[1]):
            raise ValueError("卸货区坐标超出场地")
        for index, (x, y) in enumerate(self.drop_slots):
            # By default the rack stays aligned with the incoming fork at drop.
            # If a rack is picked up sideways, its final angle depends on the
            # source; check its exact footprint again when selecting the slot.
            if not (xmin <= x <= xmax and ymin <= y <= ymax):
                raise ValueError(f"卸货点 {index + 1} 不在卸货区")

    def _engaged_pose(self, rack_xy, yaw):
        forward, left = self.lift_offset
        c, s = math.cos(yaw), math.sin(yaw)
        return (rack_xy[0] - c * forward + s * left,
                rack_xy[1] - s * forward - c * left, yaw)

    def pickup(self, letter):
        return self._engaged_pose(self.racks[letter], self.entry_yaws[letter])

    def approach(self, letter):
        return _field_shift(self.pickup(letter), -self.rack_staging.get(letter, self.staging))

    def drop(self, index):
        return self._engaged_pose(self.drop_slots[index], self.drop_yaw)

    def drop_approach(self, index):
        return _field_shift(self.drop(index), -self.drop_staging)

    def dropped_obstacle(self, letter, index, chassis_pose=None):
        """Check the whole oriented rack at the planned or measured release pose."""
        cx, cy, heading = self.drop(index) if chassis_pose is None else chassis_pose
        ox, oy = rotated(*self.lift_offset, heading)
        x, y = cx + ox, cy + oy
        yaw = heading + self.rack_yaws[letter] - self.entry_yaws[letter]
        dx = abs(math.cos(yaw)) * self.half_depth + abs(math.sin(yaw)) * self.half_width
        dy = abs(math.sin(yaw)) * self.half_depth + abs(math.cos(yaw)) * self.half_width
        xmin, xmax, ymin, ymax = self.destination
        if x - dx < xmin or x + dx > xmax or y - dy < ymin or y + dy > ymax:
            raise ValueError(f"货架 {letter} 在卸货点 {index + 1} 将超出卸货区")
        return (x, y, yaw)

    def _boxes(self, obstacles, radius, ignore=None):
        if not isinstance(obstacles, Mapping):
            raise ValueError("障碍物须按名称提供中心位置")
        boxes = []
        for name, pose in obstacles.items():
            if name == ignore:
                continue
            if len(pose) == 2:
                x, y = _field_vector(pose, 2, str(name))
                yaw = self.rack_yaws.get(name, 0.0)
            else:
                x, y, yaw = _field_vector(pose, 3, str(name))
            boxes.append((x, y, math.cos(yaw), math.sin(yaw),
                          self.half_depth + radius, self.half_width + radius))
        # Permanent map obstacles survive pickup/ignore and every approach.
        for x, y, hx, hy in self.posts.values():
            boxes.append((x, y, 1.0, 0.0, hx+radius+self.post_uncertainty, hy+radius+self.post_uncertainty))
        return boxes

    def _clear(self, a, b, boxes, radius):
        # The playable rectangle is convex: both endpoints inside its inset
        # imply that the entire segment clears all four walls.
        for x, y in (a, b):
            if not (radius <= x <= self.size[0] - radius and
                    radius <= y <= self.size[1] - radius):
                return False
        for x, y, cos_yaw, sin_yaw, hx, hy in boxes:
            ax = (a[0] - x) * cos_yaw + (a[1] - y) * sin_yaw
            ay = -(a[0] - x) * sin_yaw + (a[1] - y) * cos_yaw
            dx = (b[0] - a[0]) * cos_yaw + (b[1] - a[1]) * sin_yaw
            dy = -(b[0] - a[0]) * sin_yaw + (b[1] - a[1]) * cos_yaw
            enter, leave = 0.0, 1.0
            # Clip the segment against the two slabs of the inflated rectangle.
            # Its squared-off corners conservatively enclose a swept disk.
            for origin, delta, half in ((ax, dx, hx), (ay, dy, hy)):
                if abs(delta) < 1e-12:
                    if abs(origin) > half:
                        break
                else:
                    t0, t1 = (-half - origin) / delta, (half - origin) / delta
                    enter = max(enter, min(t0, t1))
                    leave = min(leave, max(t0, t1))
                    if enter > leave:
                        break
            else:
                return False
        return True

    def rotation_clear(self, pose, obstacles, carrying=False):
        radius = (self.loaded_radius if carrying else self.radius) + self.tracking_margin
        p = tuple(pose[:2])
        return self._clear(p, p, self._boxes(obstacles, radius), radius)

    def turn_clear(self, pose, target_yaw, obstacles, carrying=False):
        """Enclose the swept footprint through a scan turn or heading correction."""
        delta = math.atan2(math.sin(target_yaw-pose[2]), math.cos(target_yaw-pose[2]))
        # A left-to-right QR sweep spans 60 degrees, plus small tracking errors.
        # Preserve the full turn envelope for larger manoeuvres.
        if abs(delta) > math.radians(65):
            return self.rotation_clear(pose, obstacles, carrying)
        n = max(1, math.ceil(abs(delta)/math.radians(1)))
        radius = math.hypot(*(self.loaded_half if carrying else self.empty_half))
        # An arbitrary orientation is at most half a sample interval away from
        # a tested orientation. This bounds the chord swept by the furthest corner.
        extra = 2*radius*math.sin(abs(delta)/(4*n))
        p=tuple(pose[:2])
        return all(self._travel_clear(p, p, self._travel_boxes(
            obstacles, carrying, pose[2]+delta*i/n, extra_m=extra)) for i in range(n+1))

    def _travel_boxes(self, obstacles, carrying, yaw, ignore=None, extra_m=0.):
        # For a translated fixed-heading rectangle the separating axes are the
        # two edge normals of each box. Inflate its projections independently.
        cx, sx = math.cos(yaw), math.sin(yaw)
        length, width = self.loaded_half if carrying else self.empty_half
        margin = self.tracking_margin + extra_m
        def extent(nx, ny):
            return (length*abs(nx*cx+ny*sx) + width*abs(-nx*sx+ny*cx) + margin)
        inset = extent(1., 0.), extent(0., 1.)
        boxes = []
        for x, y, c, s, hx, hy in self._boxes(obstacles, 0., ignore):
            axes = [(c, s), (-s, c)]
            if abs(c*sx-s*cx) > 1e-9 and abs(c*cx+s*sx) > 1e-9:
                axes.extend(((cx, sx), (-sx, cx)))
            slabs = []
            for nx, ny in axes:
                half = hx*abs(c*nx+s*ny) + hy*abs(-s*nx+c*ny) + extent(nx, ny)
                slabs.append((nx, ny, nx*x+ny*y, half))
            boxes.append(slabs)
        return inset, boxes

    def _travel_clear(self, a, b, geometry):
        (ex, ey), boxes = geometry
        if any(not (ex <= x <= self.size[0]-ex and ey <= y <= self.size[1]-ey) for x,y in (a,b)):
            return False
        dx, dy = b[0]-a[0], b[1]-a[1]
        for slabs in boxes:
            enter, leave = 0., 1.
            for nx, ny, center, half in slabs:
                origin = nx*a[0]+ny*a[1]-center
                delta = nx*dx+ny*dy
                if abs(delta) < 1e-12:
                    if abs(origin) > half:
                        break
                else:
                    t0, t1 = (-half-origin)/delta, (half-origin)/delta
                    enter, leave = max(enter, min(t0,t1)), min(leave, max(t0,t1))
                    if enter > leave:
                        break
            else:
                return False
        return True

    def segment_clear(self, a, b, obstacles, carrying=False, ignore=None, yaw=0.):
        return self._travel_clear(tuple(a[:2]), tuple(b[:2]),
                                  self._travel_boxes(obstacles, carrying, yaw, ignore))

    def insertion_clear(self, a, b, obstacles, target, carrying=False, yaw=None):
        if yaw is None:
            yaw = b[2] if len(b)>2 else (a[2] if len(a)>2 else 0.)
        return self.segment_clear(a, b, obstacles, carrying, target, yaw)

    def _planning_grid(self, start, goal, geometry):
        """Grid lines around the exact configuration-space polygons of the obstacles."""
        (ex, ey), boxes = geometry
        limits = [(ex, self.size[0] - ex), (ey, self.size[1] - ey)]
        cuts = [set(limits[0]), set(limits[1])]
        for slabs in boxes:
            for (ax, ay, ac, ah), (bx, by, bc, bh) in itertools.combinations(slabs, 2):
                det = ax*by - ay*bx
                if abs(det) < 1e-9:
                    continue
                for sa, sb in itertools.product((-1, 1), repeat=2):
                    av, bv = ac + sa*ah, bc + sb*bh
                    x, y = (av*by-ay*bv)/det, (ax*bv-av*bx)/det
                    if all(abs(nx*x + ny*y - center) <= half + 1e-8
                           for nx, ny, center, half in slabs):
                        cuts[0].add(round(x, 9))
                        cuts[1].add(round(y, 9))

        axes = []
        for dim, (lo, hi) in enumerate(limits):
            lines = {lo, hi, start[dim], goal[dim]}
            if dim == 1:
                lines.add(self.aisle_y)
            boundaries = sorted({lo, hi} | {v for v in cuts[dim] if lo < v < hi})
            for a, b in zip(boundaries, boundaries[1:]):
                # Keep a lane down the middle when a passage is narrower
                # than twice the extra space normally left around corners.
                if b-a <= 2 * self.corner_margin:
                    lines.add((a+b)/2)
                else:
                    lines.update((a+self.corner_margin, b-self.corner_margin))
            axes.append(sorted(v for v in lines if lo <= v <= hi))
        return axes

    def _clear_path(self, start, goal, geometry):
        """Manhattan A* with swept-rectangle checks on every edge."""
        clear = self._travel_clear
        if not all(clear(p, p, geometry) for p in (start, goal)):
            raise ValueError(f"起点或终点与货架、木桩或墙体的净空不足：{start} → {goal}")
        if start == goal:
            return []
        if (start[0] == goal[0] or start[1] == goal[1]) and clear(start, goal, geometry):
            return [goal]
        # An unobstructed elbow is already a shortest rectilinear route.
        # Prefer the elbow whose lengthwise leg lies nearer the centre aisle.
        elbows = [((start[0], goal[1]), goal[1]), ((goal[0], start[1]), start[1])]
        for elbow, _ in sorted(elbows, key=lambda item: abs(item[1]-self.aisle_y)):
            if clear(start, elbow, geometry) and clear(elbow, goal, geometry):
                return [elbow, goal]

        xs, ys = self._planning_grid(start, goal, geometry)
        initial = (xs.index(start[0]), ys.index(start[1]), -1)
        best = {initial: 0.}
        parent = {}
        frontier = [(0., 0., initial)]
        while frontier:
            _, cost, state = heapq.heappop(frontier)
            if cost > best[state]:
                continue
            i, j, previous_axis = state
            current = (xs[i], ys[j])
            if current == goal:
                route = []
                while state != initial:
                    i, j, _ = state
                    route.append((xs[i], ys[j]))
                    state = parent[state]
                return self._compress(start, reversed(route))
            for ni, nj, axis in ((i-1,j,0), (i+1,j,0), (i,j-1,1), (i,j+1,1)):
                if not (0 <= ni < len(xs) and 0 <= nj < len(ys)):
                    continue
                point = (xs[ni], ys[nj])
                distance = abs(point[axis] - current[axis])
                # Prefer fewer bends and lengthwise travel nearer the aisle
                # when several clear grid paths have similar lengths.
                if axis == 0:
                    distance *= 1 + abs(ys[j]-self.aisle_y) / self.size[1] * 0.1
                if previous_axis != -1 and previous_axis != axis:
                    distance += self.corner_margin
                total = cost + distance
                following = (ni, nj, axis)
                if total >= best.get(following, math.inf) or not clear(current, point, geometry):
                    continue
                best[following], parent[following] = total, state
                heuristic = abs(goal[0]-point[0]) + abs(goal[1]-point[1])
                heapq.heappush(frontier, (total+heuristic, total, following))
        raise ValueError(f"没有满足车身净空的 X/Y 平移路径：{start} → {goal}")

    @staticmethod
    def _compress(start, points):
        """Merge consecutive collinear legs with the same direction."""
        path = [start]
        for point in points:
            if point == path[-1]:
                continue
            if len(path) >= 2:
                a, b = path[-2:]
                if ((a[0] == b[0] == point[0] and (b[1]-a[1])*(point[1]-b[1]) > 0)
                        or (a[1] == b[1] == point[1] and (b[0]-a[0])*(point[0]-b[0]) > 0)):
                    path.pop()
            path.append(point)
        return path[1:]

    def route(self, start_xy, goal_xy, obstacles, carrying=False, heading=0.0, rack=None):
        """Return exclusively field-axis translations for the current footprint and map."""
        start = _field_vector(start_xy[:2], 2, "起点")
        goal = _field_vector(goal_xy[:2], 2, "终点")
        if not math.isfinite(heading):
            raise ValueError("行驶航向须为有限数")
        if rack is not None and rack not in self.racks:
            raise ValueError(f"未知货架编号：{rack}")
        geometry = self._travel_boxes(obstacles, carrying, heading)
        if start != goal and rack is not None:
            entry = (start[0], self.aisle_y)
            cross = (goal[0], self.aisle_y)
            # Empty approaches prefer a lateral exit from the aisle. When
            # carrying, take a clear central crossing if it adds no distance.
            crossing = min(start[1], goal[1]) <= self.aisle_y <= max(start[1], goal[1])
            if (not carrying or crossing) and self._travel_clear(cross, goal, geometry):
                if (self._travel_clear(start, entry, geometry)
                        and self._travel_clear(entry, cross, geometry)):
                    return self._compress(start, (entry, cross, goal))
                if not carrying:
                    try:
                        path = self._clear_path(start, cross, geometry)
                    except ValueError:
                        pass  # Access to this side of the aisle is blocked.
                    else:
                        return self._compress(start, [*path, goal])
        return self._clear_path(start, goal, geometry)


# Example envelope and mount dimensions, all measured from the chassis centre.
DEFAULT_ROBOT = {
    "imu_heading": True, "imu_max_disagreement_deg": 20.0,
    "laser_topic": "/scan", "laser_x_m": 0.0, "laser_y_m": 0.0, "laser_yaw_deg": 0.0,
    "laser_timeout_s": 0.5, "status_timeout_s": 1.0, "laser_max_gap_deg": 30.0,
    "half_length_m": 0.13, "half_width_m": 0.12,
    "loaded_half_length_m": 0.14, "loaded_half_width_m": 0.19,
    "loaded_echo_boxes_m": [],  # measured payload returns [xmin, xmax, ymin, ymax] in body frame
    "clearance_m": 0.025, "linear_mps": 0.22, "angular_deg_s": 35.0,
    "precision_mps": 0.085, "dock_mps": 0.045, "dock_max_m": 0.45,
    "dock_half_width_m": 0.065, "dock_tolerance_m": 0.025,
    "servo_id": 2, "up_angle_deg": 0, "down_angle_deg": 125,
    "servo_deg_s": 50.0, "servo_settle_s": 0.45,
}


def validate_robot(settings):
    for name in DEFAULT_ROBOT:
        value = settings[name]
        if name == "imu_heading":
            if type(value) is not bool:
                raise ValueError("robot.imu_heading 须为布尔值")
        elif name == "laser_topic":
            if not isinstance(value, str) or not value.strip():
                raise ValueError("laser_topic 须为非空 ROS 话题名")
        elif name == "loaded_echo_boxes_m":
            if not isinstance(value, list):
                raise ValueError("loaded_echo_boxes_m 须为实测回波框列表")
            for box in value:
                if (not isinstance(box, (list, tuple)) or len(box) != 4
                        or not all(type(v) in (int, float) and math.isfinite(v) for v in box)
                        or not (-settings["loaded_half_length_m"] <= box[0] < box[1]
                                <= settings["loaded_half_length_m"])
                        or not (-settings["loaded_half_width_m"] <= box[2] < box[3]
                                <= settings["loaded_half_width_m"])):
                    raise ValueError("实测回波框应位于载货底盘外廓内，格式为 [xmin,xmax,ymin,ymax]")
        elif type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError(f"robot.{name} 须为有限数")
        elif name not in ("laser_x_m", "laser_y_m", "laser_yaw_deg",
                          "up_angle_deg", "down_angle_deg") and value <= 0:
            raise ValueError(f"robot.{name} 须大于零")
    if (type(settings["servo_id"]) is not int or settings["servo_id"] not in (1, 2)
            or not 1 <= settings["servo_deg_s"] <= 180
            or any(type(settings[k]) is not int or not 0 <= settings[k] <= 180
                   for k in ("up_angle_deg", "down_angle_deg"))
            or settings["up_angle_deg"] == settings["down_angle_deg"]):
        raise ValueError("请检查舵机接口、升降角度与限速")
    if not (settings["imu_max_disagreement_deg"] <= 90
            and settings["dock_mps"] <= settings["precision_mps"] <= settings["linear_mps"] <= 0.25
            and math.radians(settings["angular_deg_s"]) <= 1.5
            and settings["laser_max_gap_deg"] <= 90
            and settings["half_width_m"] <= settings["loaded_half_width_m"]
            and settings["half_length_m"] <= settings["loaded_half_length_m"]
            and settings["dock_half_width_m"] < settings["half_width_m"]
            and settings["dock_tolerance_m"] < settings["half_length_m"]):
        raise ValueError("请检查底盘限速、激光覆盖角以及车身与对接尺寸")


class Robot:
    def __init__(self, config, log, node, *, require_lidar=True):
        import rclpy
        from chassis_interfaces.msg import ChassisStatus, RelativeMove, ServoCommand, ServoStatus
        from std_msgs.msg import UInt32
        from std_srvs.srv import SetBool

        self.require_lidar = require_lidar
        self.cfg = {**DEFAULT_ROBOT, **config["robot"]}
        validate_robot(self.cfg)
        self.node, self.log, self.ros = node, log, rclpy
        self.imu_service = node.create_client(SetBool, "/chassis/imu_heading")
        self.imu_request = SetBool.Request
        self.imu_epoch = None
        self.imu_sample_at = float("-inf")
        self.start = config["field"]["start_pose"]
        self.lift_offset = config["field"]["lift_center_offset_m"]
        self.rack_half_depth = config["field"]["rack_depth_m"] / 2
        self.move_type, self.servo_type, self.cancel_type = RelativeMove, ServoCommand, UInt32
        self.move_pub = node.create_publisher(RelativeMove, "/chassis/move", 10)
        self.servo_pub = node.create_publisher(ServoCommand, "/servo/command", 10)
        self.cancel_pub = node.create_publisher(UInt32, "/chassis/cancel", 10)
        self.chassis_sub = node.create_subscription(ChassisStatus, "/chassis/status", self._on_status, 1)
        self.servo_sub = node.create_subscription(ServoStatus, "/servo/status", self._on_servo, 10)
        if self.require_lidar:
            from rclpy.qos import QoSProfile, ReliabilityPolicy
            from sensor_msgs.msg import LaserScan
            lidar_qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
            node.create_subscription(LaserScan, self.cfg["laser_topic"], self._on_scan, lidar_qos)
        self.status = self.anchor = None
        self.status_at = self.scan_at = float("-inf")
        self.scan_error = "等待激光雷达" if self.require_lidar else ""
        self.points = []
        self.carrying, self.deadline = False, None
        self._owned, self._last_id = None, 0
        self._servo_id = time.monotonic_ns() % 0xFFFFFFFF + 1
        self._servo_reply = self._last_angle = None

    def _on_status(self, msg):
        self.status, self.status_at = msg, time.monotonic()

    def _on_servo(self, msg):
        if msg.request_id == self._servo_id and msg.servo_id == self.cfg["servo_id"]:
            self._servo_reply = msg

    def _on_scan(self, msg):
        c = self.cfg
        self.scan_error = "激光扫描数据无效"
        if not (all(math.isfinite(v) for v in (msg.angle_min, msg.angle_increment,
                                               msg.range_min, msg.range_max))
                and msg.angle_increment != 0 and 0 <= msg.range_min < msg.range_max):
            return
        stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        age = self.node.get_clock().now().nanoseconds * 1e-9 - stamp
        if stamp <= 0 or not -0.1 <= age < c["laser_timeout_s"]:
            self.scan_error = "激光数据时间戳过期或与 ROS 时钟不符"
            return
        angles, points = [], []
        first = math.radians(c["laser_yaw_deg"]) + msg.angle_min
        for i, distance in enumerate(msg.ranges):
            angle = first + i * msg.angle_increment
            if msg.range_min <= distance <= msg.range_max and distance > 0:
                points.append((c["laser_x_m"] + distance * math.cos(angle),
                               c["laser_y_m"] + distance * math.sin(angle)))
            elif distance != math.inf:
                continue
            angles.append(angle % math.tau)
        if not points or len(angles) < 2:
            self.scan_error = "激光扫描没有有效回波"
            return
        angles.sort()
        gaps = (b - a for a, b in zip(angles, angles[1:]))
        if max(max(gaps), angles[0] + math.tau - angles[-1]) > math.radians(c["laser_max_gap_deg"]):
            self.scan_error = "激光扫描存在过大盲区，请核对 360° 雷达安装与配置"
            return
        self.points, self.scan_at, self.scan_error = points, time.monotonic() - max(0, age), ""

    def _spin(self, timeout=0.04):
        if not self.ros.ok():
            raise RuntimeError("ROS 已关闭")
        self.ros.spin_once(self.node, timeout_sec=timeout)

    def _health(self):
        now, status = time.monotonic(), self.status
        if self.deadline is not None and now >= self.deadline:
            raise RuntimeError("比赛计时已到")
        if status is None or now - self.status_at >= self.cfg["status_timeout_s"]:
            raise RuntimeError("底盘状态超时")
        if status.emergency_stopped or status.fault:
            raise RuntimeError(f"底盘急停或故障，fault={status.fault}")
        if not all(math.isfinite(v) for v in (status.x_m, status.y_m, status.yaw_rad,
                                              status.vx_mps, status.vy_mps, status.wz_rad_s)):
            raise RuntimeError("底盘里程计无效")
        if status.action_state == status.ACTION_RUNNING and status.action_id != self._owned:
            raise RuntimeError("底盘正在执行其他客户端的动作")
        if self.require_lidar and (self.scan_error or now - self.scan_at >= self.cfg["laser_timeout_s"]):
            raise RuntimeError(self.scan_error or "激光数据超时")

    def ready(self, require_servo=True):
        end = time.monotonic() + 10.0
        while time.monotonic() < end:
            self._spin()
            if (self.status and not self.scan_error
                    and self.move_pub.get_subscription_count() and self.cancel_pub.get_subscription_count()
                    and (not require_servo or (self.servo_pub.get_subscription_count()
                                               and self.servo_sub.get_publisher_count()))):
                self._health()
                s = self.status
                if math.hypot(s.vx_mps, s.vy_mps) > 0.012 or abs(s.wz_rad_s) > 0.06:
                    raise RuntimeError("请让底盘停稳后启动")
                self.capture_anchor()
                self.log("robot_ready", pose=list(self.pose()), lidar_enabled=self.require_lidar)
                return
        devices = ["底盘"]
        if require_servo:
            devices.append("举升舵机")
        if self.require_lidar:
            devices.append("激光雷达")
        raise RuntimeError(f"等待{'、'.join(devices)}超时。" + self.scan_error)

    def _read_imu(self, initial=False):
        """The firmware SetBool service returns a fresh gyro sample with an epoch."""
        enabled = self.cfg["imu_heading"]
        end = time.monotonic() + (5.0 if initial else 1.5)
        while not self.imu_service.service_is_ready():
            self.wait(0.04)
            if time.monotonic() >= end:
                raise RuntimeError("未发现 /chassis/imu_heading 服务")
        while True:
            s = self.status
            while math.hypot(s.vx_mps, s.vy_mps) > 0.012 or abs(s.wz_rad_s) > 0.06:
                self.wait(0.02)
                s = self.status
                if time.monotonic() >= end:
                    raise RuntimeError("采集 IMU 航向时底盘未停稳")
            if s.action_state == s.ACTION_RUNNING:
                raise RuntimeError("采集 IMU 航向时底盘动作仍在运行")
            sent = time.monotonic()
            future = self.imu_service.call_async(self.imu_request(data=enabled))
            try:
                while not future.done():
                    self.wait(0.01)
                    if time.monotonic() >= min(end, sent + 1.0):
                        raise RuntimeError("等待 /chassis/imu_heading 回执超时")
                response = future.result()
            finally:
                if not future.done():
                    future.cancel()
            self._health()
            if time.monotonic() - sent > 1.0:
                raise RuntimeError("IMU 航向回执过期")
            if response is not None and response.success:
                break
            reason = response.message if response is not None else "没有回执"
            if initial and "calibrating" in reason and time.monotonic() + 0.2 < end:
                self.wait(0.2)
                continue
            raise RuntimeError(f"ESP32 未确认 IMU 航向开关：{reason}")
        fields = dict(item.split("=", 1) for item in response.message.split() if "=" in item)
        if fields.get("enabled") != str(int(enabled)) or fields.get("active") != "0":
            raise RuntimeError(f"IMU 开关或静止状态与请求不符：{response.message}")
        if not enabled:
            return None, None
        try:
            epoch = int(fields["epoch"])
            gyro = math.radians(float(fields["gyro_yaw_deg"]))
        except (KeyError, ValueError) as exc:
            raise RuntimeError(f"固件未返回有效的 IMU 航向和 epoch：{response.message}") from exc
        if not math.isfinite(gyro) or not 0 <= epoch <= 0xFFFFFFFF:
            raise RuntimeError(f"IMU 航向不可用：{response.message}")
        return epoch, gyro

    def capture_anchor(self):
        """Anchor field X/Y and heading once, while physically aligned at START."""
        if self.anchor is not None:
            return
        self._health()
        epoch, gyro = self._read_imu(initial=True)
        s = self.status
        self.anchor = s.x_m, s.y_m, s.yaw_rad
        self.imu_epoch, self.imu_gyro = epoch, gyro
        self.imu_map_yaw, self.imu_odom_yaw = self.start[2], s.yaw_rad
        self.imu_sample_at = time.monotonic()
        self.log("heading_anchor", enabled=self.cfg["imu_heading"], epoch=epoch,
                 gyro_rad=gyro, map_yaw_rad=self.imu_map_yaw, odom_yaw_rad=s.yaw_rad)

    def sync_heading(self, force=False):
        """Return gyro-referenced field yaw while stopped; reuse consecutive reads at one stop."""
        self._health()
        if self.anchor is None:
            raise RuntimeError("尚未在起点建立航向基准")
        if not self.cfg["imu_heading"]:
            return self.start[2] + self.status.yaw_rad - self.anchor[2]
        if self._owned is not None or self.status.action_state == self.status.ACTION_RUNNING:
            raise RuntimeError("航向复测需要已完成的底盘动作")
        if (not force and time.monotonic() - self.imu_sample_at <= 0.5
                and abs(self.status.yaw_rad - self.imu_odom_yaw) < math.radians(0.1)
                and math.hypot(self.status.vx_mps, self.status.vy_mps) <= 0.012
                and abs(self.status.wz_rad_s) <= 0.06):
            return self.imu_map_yaw
        epoch, gyro = self._read_imu()
        if epoch != self.imu_epoch:
            raise RuntimeError(f"IMU epoch 已变化 {self.imu_epoch} → {epoch}，原航向基准已失效")
        odom = self.status.yaw_rad
        odom_delta, gyro_delta = odom - self.imu_odom_yaw, gyro - self.imu_gyro
        # Production firmware exports continuous gyro yaw. Accept signed-angle
        # firmware at its ±180° boundary while preserving commanded turn direction.
        if (abs(self.imu_gyro) <= math.pi and abs(gyro) <= math.pi and abs(gyro_delta) >= math.pi):
            gyro_delta = min((gyro_delta, gyro_delta - math.tau, gyro_delta + math.tau),
                             key=lambda change: abs(change - odom_delta))
        # Allow the controller's maximum 1.5 rad/s, plus message and quantization latency.
        if abs(gyro_delta) > 1.5 * (time.monotonic() - self.imu_sample_at + 0.1) + math.radians(2):
            raise RuntimeError("IMU 航向在两次测量间发生不合理跳变")
        disagreement = gyro_delta - odom_delta
        if abs(disagreement) > math.radians(self.cfg["imu_max_disagreement_deg"]):
            raise RuntimeError(f"IMU 与本段里程计航向变化相差 {math.degrees(disagreement):+.1f}°，请核对定位")
        self.imu_map_yaw += gyro_delta
        self.imu_gyro, self.imu_odom_yaw = gyro, odom
        self.imu_sample_at = time.monotonic()
        self.log("imu_heading", epoch=epoch, gyro_rad=gyro, map_yaw_rad=self.imu_map_yaw,
                 odom_yaw_rad=odom, discrepancy_rad=disagreement)
        return self.imu_map_yaw

    def pose(self):
        self._health()
        if self.anchor is None:
            raise RuntimeError("尚未在起点建立坐标基准")
        x0, y0, yaw0 = self.anchor
        x, y, yaw = self.start
        rot = yaw - yaw0
        dx, dy = self.status.x_m - x0, self.status.y_m - y0
        if self._owned is None:
            heading = self.sync_heading()
        elif self.cfg["imu_heading"]:
            # Moving status at 10 Hz propagates the last stopped gyro fix.
            # Firmware uses the gyro itself during assisted translation.
            heading = self.imu_map_yaw + self.status.yaw_rad - self.imu_odom_yaw
        else:
            heading = self.status.yaw_rad + rot
        return (x + dx * math.cos(rot) - dy * math.sin(rot),
                y + dx * math.sin(rot) + dy * math.cos(rot), heading)

    def wait(self, seconds):
        if not math.isfinite(seconds) or seconds < 0:
            raise ValueError("等待时间无效")
        end = time.monotonic() + seconds
        while True:
            self._spin(max(0, min(0.04, end - time.monotonic())))
            self._health()
            if time.monotonic() >= end:
                return

    def stationary_scan(self):
        if not self.require_lidar:
            raise RuntimeError("无雷达模式下无法采集激光扫描")
        stopped_at = time.monotonic()
        while time.monotonic() - stopped_at < self.cfg["laser_timeout_s"] + 0.2:
            self.wait(0.02)
            s = self.status
            if math.hypot(s.vx_mps, s.vy_mps) > 0.012 or abs(s.wz_rad_s) > 0.06:
                return []
            if self.scan_at >= stopped_at:
                return self.points
        return []

    def _guard(self, dx, dy, dyaw, start, speed, docking):
        if not self.require_lidar:
            return
        c, s = self.cfg, self.status
        length, width = ((c["loaded_half_length_m"], c["loaded_half_width_m"]) if self.carrying
                         else (c["half_length_m"], c["half_width_m"]))
        dist = math.hypot(dx, dy)
        ox, oy, yaw0 = start
        gx = ox + dx * math.cos(yaw0) - dy * math.sin(yaw0)
        gy = oy + dx * math.sin(yaw0) + dy * math.cos(yaw0)
        wx, wy = gx - s.x_m, gy - s.y_m
        remaining = math.hypot(wx, wy)
        rotating = abs(dyaw) > 1e-6
        if dist and remaining > 0.008:
            angle = math.atan2(wy, wx) - s.yaw_rad
        else:
            # Within tolerance the firmware requests zero velocity. Keep
            # guarding the original braking direction until action success.
            angle = math.atan2(dy, dx) + yaw0 - s.yaw_rad
        ux, uy = math.cos(angle), math.sin(angle)
        margin = c["clearance_m"]
        # 0.35 m/s² is the ESP32's configured linear deceleration.
        braking = speed * (c["laser_timeout_s"] + 0.12) + speed ** 2 / (2 * 0.35)
        actual_speed = math.hypot(s.vx_mps, s.vy_mps)
        ahead = max(min(remaining, braking), actual_speed * 0.12 + actual_speed ** 2 / (2 * 0.35))
        hx, hy = length + margin, width + margin
        end_x, end_y = ahead * ux, ahead * uy
        x_min, x_max = min(0., end_x) - hx, max(0., end_x) + hx
        y_min, y_max = min(0., end_y) - hy, max(0., end_y) + hy
        lateral_limit = hx * abs(uy) + hy * abs(ux)
        radius = math.hypot(length, width) + margin
        turn_samples = []
        turn_margin = margin
        remaining_turn = yaw0 + dyaw - s.yaw_rad
        if (rotating and not dist and max(abs(dyaw), abs(remaining_turn)) <= math.radians(6)):
            # Use the same one-degree orientation intervals as Field.turn_clear.
            steps = max(1, math.ceil(abs(remaining_turn) / math.radians(1)))
            turn_margin += 2 * math.hypot(length, width) * math.sin(abs(remaining_turn) / (4 * steps))
            turn_samples = [(math.cos(remaining_turn*i/steps), math.sin(remaining_turn*i/steps))
                            for i in range(steps + 1)]
        expected_x = self.lift_offset[0] + wx * math.cos(s.yaw_rad) + wy * math.sin(s.yaw_rad)
        expected_y = self.lift_offset[1] - wx * math.sin(s.yaw_rad) + wy * math.cos(s.yaw_rad)
        for px, py in self.points:
            if self.carrying and any(x1 <= px <= x2 and y1 <= py <= y2
                                     for x1, x2, y1, y2 in c["loaded_echo_boxes_m"]):
                continue
            along = px * ux + py * uy
            if turn_samples:
                if not any(abs(px*co + py*si) <= length + turn_margin
                           and abs(-px*si + py*co) <= width + turn_margin for co, si in turn_samples):
                    continue
            elif rotating:
                # A rotation sweeps the corners through a disk. A combined
                # move translates the disk along the same braking segment.
                t = min(max(along, 0.), ahead) if dist else 0.
                if math.hypot(px - t * ux, py - t * uy) > radius:
                    continue
            else:
                # The translated body rectangle has three separating axes:
                # body X, body Y, and the normal to the braking segment.
                if (not x_min <= px <= x_max or not y_min <= py <= y_max
                        or abs(py * ux - px * uy) > lateral_limit):
                    continue
                gap_x, gap_y = abs(px) - length, abs(py) - width
                separating = ((gap_x >= gap_y and px * ux <= 0)
                              or (gap_y >= gap_x and py * uy <= 0))
                if along < 0 and abs(px) <= hx and abs(py) <= hy and separating:
                    # A rack echo already behind the motion is being left
                    # behind on withdrawal. New swept area stays guarded.
                    continue
            if (docking and dx > 0 and not self.carrying
                    and abs(py - expected_y) <= c["dock_half_width_m"]
                    and abs(px - expected_x) <= self.rack_half_depth + c["dock_tolerance_m"]):
                continue
            raise RuntimeError(f"雷达检测到运动路径内的障碍，车体坐标 ({px:.2f}, {py:.2f}) m")

    def move(self, dx, dy, dyaw, *, docking=False, precision=False):
        if sum(value != 0 for value in (dx, dy, dyaw)) > 1:
            raise ValueError("每次动作仅允许沿一个轴平移或原地旋转")
        if not all(math.isfinite(v) for v in (dx, dy, dyaw)):
            raise ValueError("底盘动作含非有限数")
        if docking and (abs(dy) > 1e-6 or abs(dyaw) > 1e-6 or abs(dx) > self.cfg["dock_max_m"]):
            raise ValueError("对接仅允许限距的纵向直线运动")
        self.wait(0)
        if not any((dx, dy, dyaw)):
            return
        self.sync_heading()
        s, c = self.status, self.cfg
        if self._owned is not None:
            raise RuntimeError("上一步底盘动作尚未结束")
        start = s.x_m, s.y_m, s.yaw_rad
        speed = c["dock_mps"] if docking else c["precision_mps"] if precision else c["linear_mps"]
        angular = math.radians(c["angular_deg_s"])
        self._guard(dx, dy, dyaw, start, speed, docking)
        request = max(self._last_id, s.last_command_id, s.action_id) + 1
        if request > 0xFFFFFFFF:
            raise RuntimeError("底盘请求号已用尽，需要重启 ESP32")
        timeout = 8 + max(math.hypot(dx, dy) / speed, abs(dyaw) / angular)
        if self.deadline is not None:
            timeout = min(timeout, self.deadline - time.monotonic())
        if timeout < 0.001:
            raise RuntimeError("任务剩余时间不足以发起动作")
        msg = self.move_type(request_id=request, dx_m=float(dx), dy_m=float(dy),
                             dyaw_rad=float(dyaw), max_linear_speed_mps=float(speed),
                             max_angular_speed_rad_s=angular, timeout_ms=int(timeout * 1000))
        self._owned = self._last_id = request
        try:
            self.move_pub.publish(msg)
            self.log("move_sent", request_id=request, dx_m=dx, dy_m=dy, dyaw_rad=dyaw,
                     docking=docking, carrying=self.carrying, pose=list(self.pose()))
            began, accepted, next_sample = time.monotonic(), False, 0.0
            while True:
                self.wait(0.02)
                s = self.status
                if s.last_command_id == request and s.last_command_result == s.COMMAND_REJECTED:
                    self._owned = None
                    raise RuntimeError(f"底盘拒绝动作 {request}，错误码 {s.last_command_error}")
                if s.last_command_id == request and s.last_command_result == s.COMMAND_ACCEPTED:
                    accepted = True
                if s.last_command_id > request:
                    raise RuntimeError("其他客户端在任务中发出了底盘动作")
                if accepted and s.action_id == request:
                    if time.monotonic() >= next_sample or s.action_state == s.ACTION_SUCCEEDED:
                        self.log("odometry", request_id=request, pose=list(self.pose()), carrying=self.carrying,
                                 yaw_source="gyro_anchor_and_onboard_delta" if c["imu_heading"] else "encoder",
                                 remaining_x_m=s.remaining_x_m, remaining_y_m=s.remaining_y_m,
                                 remaining_yaw_rad=s.remaining_yaw_rad, vx_mps=s.vx_mps,
                                 vy_mps=s.vy_mps, wz_rad_s=s.wz_rad_s)
                        next_sample = time.monotonic() + 0.5
                    if s.action_state == s.ACTION_SUCCEEDED:
                        self._owned = None
                        self.sync_heading(force=True)
                        self.log("move_done", request_id=request, pose=list(self.pose()))
                        return
                    if s.action_state in (s.ACTION_CANCELLED, s.ACTION_FAULT, s.ACTION_TIMED_OUT):
                        self._owned = None
                        raise RuntimeError(f"底盘动作 {request} 失败，state={s.action_state}")
                if time.monotonic() - began >= (timeout + 1 if accepted else min(2, timeout)):
                    raise RuntimeError(f"底盘动作 {request} 等待回执超时")
                self._guard(dx, dy, dyaw, start, speed, docking)
        except BaseException:
            self.stop()
            raise

    def servo(self, up):
        self.wait(0)
        c = self.cfg
        angle = c["up_angle_deg"] if up else c["down_angle_deg"]
        self._servo_id = self._servo_id % 0xFFFFFFFF + 1
        self._servo_reply = None
        msg = self.servo_type(request_id=self._servo_id, servo_id=c["servo_id"],
                              angle_deg=angle, speed_deg_s=float(c["servo_deg_s"]))
        self.servo_pub.publish(msg)
        end = time.monotonic() + 3
        while self._servo_reply is None:
            self.wait(0.02)
            if time.monotonic() >= end and self._servo_reply is None:
                raise RuntimeError("未收到举升舵机回执")
        if not self._servo_reply.accepted or self._servo_reply.angle_deg != angle:
            raise RuntimeError(f"举升舵机目标未确认，错误码 {self._servo_reply.error_code}")
        speed = c["servo_deg_s"]
        travel = (max(angle, 180 - angle) if self._last_angle is None else abs(self._last_angle - angle))
        settle = travel / speed + speed / 180.0 + c["servo_settle_s"]
        self.log("servo_accepted", servo_id=c["servo_id"], angle_deg=angle, wait_s=settle)
        self.wait(settle)
        self._last_angle, self.carrying = angle, bool(up)

    def stop(self):
        request = self._owned
        if request is None:
            return
        until, next_cancel = time.monotonic() + 1.5, 0.0
        try:
            while self.ros.ok() and time.monotonic() < until:
                if time.monotonic() >= next_cancel:
                    self.cancel_pub.publish(self.cancel_type(data=request))
                    next_cancel = time.monotonic() + 0.2
                self._spin()
                s = self.status
                if s is not None and s.action_id == request and s.action_state in (
                        s.ACTION_CANCELLED, s.ACTION_TIMED_OUT, s.ACTION_FAULT, s.ACTION_SUCCEEDED):
                    self._owned = None
                    self.log("move_stopped", request_id=request, state=s.action_state)
                    return
        except Exception as exc:
            self.log("cancel_error", request_id=request, detail=str(exc))
        self.log("cancel_unconfirmed", request_id=request)


def calibrate_camera(images, cols, rows, square_m, run_dir):
    """Fit raw, fixed-resolution pinhole intrinsics from tilted chessboard photographs."""
    import cv2
    import numpy as np

    if any(type(count) is not int or count < 3 for count in (cols, rows)):
        raise ValueError("棋盘格参数应为横、纵两个方向的内角点数，每个方向至少 3 个")
    if not math.isfinite(square_m) or square_m <= 0:
        raise ValueError("square_m 应为单个格子的实测边长（米）")
    images = list(images)
    if len(images) < 6:
        raise ValueError("至少需要 6 张不同视角的原始照片，建议准备 10～15 张")
    board = np.zeros((rows * cols, 3), dtype=np.float32)
    board[:, :2] = np.mgrid[:cols, :rows].T.reshape(-1, 2)
    board *= square_m
    points, accepted, rejected, quads, constraints = [], [], [], [], []
    size = None
    for path in images:
        path = Path(path)
        # imdecode leaves the pixels in their original sensor orientation.
        gray = cv2.imdecode(np.fromfile(path, dtype=np.uint8),
                            cv2.IMREAD_GRAYSCALE | cv2.IMREAD_IGNORE_ORIENTATION)
        if gray is None:
            raise ValueError(f"无法读取标定照片 {path}")
        this_size = (gray.shape[1], gray.shape[0])
        if size is not None and this_size != size:
            raise ValueError(f"{path} 分辨率 {this_size} 与首张照片 {size} 不一致")
        size = this_size
        width, height = size
        found, corners = cv2.findChessboardCornersSB(gray, (cols, rows), cv2.CALIB_CB_NORMALIZE_IMAGE)
        if not found:
            rejected.append({"image": str(path), "reason": "未读到完整内角点"})
            continue
        xy = corners.reshape(-1, 2)
        quad = xy[[0, cols-1, -1, -cols]].copy()
        diag = math.hypot(width, height)
        # Compare physical quadrilaterals, including boards detected in reverse order.
        duplicate = any(min(np.sqrt(np.mean(np.sum((quad - np.roll(q, shift, axis=0))**2, axis=1)))
                            for q in (old, old[::-1]) for shift in range(4)) < diag * 0.012
                        for old in quads)
        if duplicate:
            rejected.append({"image": str(path), "reason": "与已有照片的棋盘姿态重复"})
            continue

        # Calibrating a planar target needs independent homographies. Test the
        # observability of focal lengths / principal point in normalized pixel units.
        uv = (xy - np.array([width/2, height/2])) / diag
        homography, _ = cv2.findHomography(board[:, :2], uv, 0)
        if homography is None:
            rejected.append({"image": str(path), "reason": "退化的棋盘投影"})
            continue
        a, b = homography[:, 0], homography[:, 1]

        def zhang_constraint(l, r):
            return np.array([l[0]*r[0], l[0]*r[1] + l[1]*r[0], l[1]*r[1],
                             l[2]*r[0] + l[0]*r[2], l[2]*r[1] + l[1]*r[2], l[2]*r[2]])

        for equation in (zhang_constraint(a, b), zhang_constraint(a, a) - zhang_constraint(b, b)):
            constraints.append(equation / max(np.linalg.norm(equation), 1e-12))
        quads.append(quad)
        points.append(corners)
        accepted.append(str(path))
    if len(points) < 6:
        raise ValueError(f"只有 {len(points)} 张完整且不同的棋盘姿态（至少需要 6 张），剔除：{rejected}")
    singular = np.linalg.svd(np.array(constraints), compute_uv=False)
    observability = float(singular[-2] / singular[0])
    if observability < 0.015:
        raise ValueError("棋盘视角不足以分离焦距与距离，请在水平及垂直方向改变棋盘倾斜角，再重新拍摄")
    coverage = np.ptp(np.concatenate(points).reshape(-1, 2), axis=0) / np.array(size)
    if min(coverage) < 0.45:
        raise ValueError("角点只集中在局部区域，请在画面边缘和中心补拍完整棋盘")
    rms, matrix, distortion, rvecs, tvecs = cv2.calibrateCamera([board] * len(points), points, size, None, None)
    errors = []
    for target, rv, tv in zip(points, rvecs, tvecs):
        projected = cv2.projectPoints(board, rv, tv, matrix, distortion)[0]
        errors.append(float(np.sqrt(np.mean(np.sum((projected - target)**2, axis=2)))))
    fx, fy, cx, cy = map(float, (matrix[0, 0], matrix[1, 1], matrix[0, 2], matrix[1, 2]))
    if (not np.isfinite(matrix).all() or not np.isfinite(distortion).all() or fx <= 0 or fy <= 0
            or not 0 < cx < width or not 0 < cy < height or not 0.5 < fx/fy < 2.0):
        raise ValueError("标定得到不合理的焦距或主点，请确认内角点顺序、固定焦距并补拍倾斜视角")
    limit = max(1.0, diag * 0.001)
    report = {"image_size": list(size), "inner_corners": [cols, rows], "square_m": square_m,
              "rms_px": float(rms), "rms_limit_px": limit, "coverage_xy": coverage.tolist(),
              "pose_diversity": observability, "rejected": rejected,
              "views": [{"image": path, "rms_px": error} for path, error in zip(accepted, errors)]}
    if not math.isfinite(rms) or rms > limit or not all(math.isfinite(e) and e <= 2*limit for e in errors):
        worst = int(np.argmax(errors))
        raise ValueError(f"重投影误差过大，整体 {rms:.2f} px（上限 {limit:.2f}），"
                         f"误差最大照片 {accepted[worst]} 为 {errors[worst]:.2f} px")
    cal = {"width": width, "height": height, "fx": fx, "fy": fy, "cx": cx, "cy": cy,
           "distortion_model": "plumb_bob", "distortion": distortion.ravel().tolist()}
    fragment = {"vision": {"intrinsics": cal}}
    directory = Path(run_dir)
    directory.mkdir(parents=True, exist_ok=True)
    for name, data in (("camera_calibration_report.json", report), ("camera_intrinsics.json", fragment)):
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=directory, delete=False) as tmp:
            json.dump(data, tmp, indent=2, ensure_ascii=False, allow_nan=False)
            tmp.write("\n")
        Path(tmp.name).replace(directory / name)
    return fragment


# Stationary scans only. The correction estimates map translation at the known
# chassis yaw; it requires four independently visible, sufficiently long walls.
DEFAULT_WALL_FIX = {
    "enabled": True, "search_m": 0.12, "max_correction_m": 0.08,
    "inlier_m": 0.015, "opposite_tolerance_m": 0.025, "min_span_m": 0.50,
    "min_points": 8, "self_exclusion_m": 0.28,
}


def _wall_offset(samples, options):
    """Estimate one plane using spatially separated inliers; reject rival planes."""
    band = options["inlier_m"]
    search = options["search_m"]
    span = options["min_span_m"]
    # Bin along the wall, so a dense patch at a single azimuth has little weight.
    candidates = []
    for i in range(1 + math.ceil(2 * search / band)):
        seed = -search + i * band
        bins = {}
        along = []
        for error, position in samples:
            if abs(error - seed) <= band:
                bins.setdefault(math.floor(position / (span / 4)), []).append(error)
                along.append(position)
        if (len(along) >= options["min_points"] and len(bins) >= 4
                and max(along) - min(along) >= span):
            fit = median(median(values) for values in bins.values())
            candidates.append((len(bins), len(along), fit))
    if not candidates:
        return None
    offsets = [fit for _, _, fit in candidates]
    if max(offsets) - min(offsets) > 2 * band:
        return None
    return max(candidates)[2]


def wall_fix(pose, points_body, field_size, options):
    """Return (map dx,dy) from opposing wall pairs, or None on insufficient data.

    points_body contains planar lidar returns already transformed into chassis
    coordinates. No correction is made from one wall, using yaw alone, or when
    competing surfaces are supported. Call while stopped, outside QR docking.
    """
    o = {**DEFAULT_WALL_FIX, **options}
    if type(o["enabled"]) is not bool:
        raise ValueError("雷达墙面定位 enabled 须为布尔值")
    if not o["enabled"]:
        return None
    distances = [o[k] for k in ("search_m", "max_correction_m", "inlier_m",
                                "opposite_tolerance_m", "min_span_m", "self_exclusion_m")]
    if (not all(type(v) in (int, float) and math.isfinite(v) and v > 0 for v in distances)
            or type(o["min_points"]) is not int or o["min_points"] < 4
            or not o["max_correction_m"] <= o["search_m"]
            or not 1 < o["search_m"] / o["inlier_m"] <= 100):
        raise ValueError("请检查雷达墙面定位的距离、采样数和拟合容差")
    if (len(pose) != 3 or len(field_size) != 2 or not all(
            isinstance(v, (int, float)) and math.isfinite(v) for v in (*pose, *field_size))):
        return None
    x, y, yaw = pose
    length, width = field_size
    if not (0 <= x <= length and 0 <= y <= width and min(length, width) > o["min_span_m"]):
        return None
    c, s = math.cos(yaw), math.sin(yaw)
    walls = ([], [], [], [])
    search = o["search_m"]
    for point in points_body:
        if (not isinstance(point, (tuple, list)) or len(point) != 2 or
                not all(isinstance(v, (int, float)) and math.isfinite(v) for v in point)):
            continue
        bx, by = point
        distance = math.hypot(bx, by)
        if distance <= o["self_exclusion_m"]:
            continue
        dx, dy = c*bx - s*by, s*bx + c*by
        wx, wy = x + dx, y + dy
        # Ignore grazing beams and corners, where either wall could explain a return.
        if search < wy < width - search and abs(dx) >= 0.4 * distance:
            idx, error = (0, -wx) if dx < 0 else (1, length - wx)
            if abs(error) <= search:
                walls[idx].append((error, wy))
        if search < wx < length - search and abs(dy) >= 0.4 * distance:
            idx, error = (2, -wy) if dy < 0 else (3, width - wy)
            if abs(error) <= search:
                walls[idx].append((error, wx))
    offsets = [_wall_offset(samples, o) for samples in walls]
    if any(v is None for v in offsets):
        return None
    xmin, xmax, ymin, ymax = offsets
    if max(abs(xmin - xmax), abs(ymin - ymax)) > o["opposite_tolerance_m"]:
        return None
    dx, dy = (xmin + xmax) / 2, (ymin + ymax) / 2
    if math.hypot(dx, dy) > o["max_correction_m"] or not (0 < x + dx < length and 0 < y + dy < width):
        return None
    return dx, dy


# field.fixed_posts_m supplies the plan-view footprint [cx, cy, half_x, half_y].
# Survey each code centre relative to its post centre in FIELD x/y, plus its
# height above the course floor. A floor sticker may have a substantial XY
# offset. A board fixed to the wood may place its centre beyond the footprint.
# The stand-off bounds below use horizontal chassis-centre → post-centre distance.
DEFAULT_POSTS = {
    name: {
        "observe_pose": None,
        "standoff_m": 0.34 if name == "START" else 0.51,
        **({"alternative_poses": [[1.61, 1.71, 0.0]]} if name == "END" else {}),
        "tag_offset_m": None,
        "range_min_m": 0.26, "range_max_m": 0.80,
        # Operating envelope for tag centre, not a measurement of the post.
        "tag_height_bounds_m": [0.0, 1.0],
        "color_hsv": [[92, 65, 40], [138, 255, 255]] if name == "START"
                     else [[3, 75, 55], [26, 255, 255]],
        "color_min_fraction": 0.035,
        "map_tolerance_m": 0.07, "height_tolerance_m": 0.05,
        "view_tolerance_m": 0.06, "view_yaw_tolerance_deg": 8.0,
    } for name in ("START", "END")
}


def station_pose(cfg, field, name):
    """Park on the front side of the post while holding the initial rack heading."""
    spec = cfg["stations"][name]
    if spec["observe_pose"] is not None:
        return _field_vector(spec["observe_pose"], 3, f"stations.{name}.observe_pose")
    distance = spec["standoff_m"]
    if type(distance) not in (int, float) or not math.isfinite(distance) or distance <= 0:
        raise ValueError(f"stations.{name}.standoff_m 须为正的有限数")
    x, y = field.posts[name][:2]
    return _field_shift((x, y, field.start[2]), -distance)


def station_geometry(cfg, field, name, view=None):
    """Validate the surveyed fixture before motion; return post/tag/observation geometry."""
    if name not in ("START", "END"):
        raise ValueError("场地柱站只接受 START 或 END")
    spec = cfg["stations"][name]
    post = _field_vector(cfg["field"]["fixed_posts_m"][name], 4, f"field.fixed_posts_m.{name}")
    cx, cy, hx, hy = post
    if min(hx, hy) <= 0:
        raise ValueError(f"{name} 柱脚半尺寸必须为正")
    offset = spec["tag_offset_m"]
    target = None
    zmin, zmax = _field_vector(spec["tag_height_bounds_m"], 2, f"stations.{name}.tag_height_bounds_m")
    if not 0 <= zmin < zmax:
        raise ValueError(f"{name} 标签高度范围无效")
    if offset is not None:
        dx, dy, height = _field_vector(offset, 3, f"stations.{name}.tag_offset_m")
        if not zmin <= height <= zmax:
            raise ValueError(f"{name} 标签实测离地高度超出 tag_height_bounds_m")
        target = (cx+dx, cy+dy, height)
    hsv = spec["color_hsv"]
    if (not isinstance(hsv, (list, tuple)) or len(hsv) != 2
            or any(not isinstance(bound, (list, tuple)) or len(bound) != 3 for bound in hsv)
            or any(type(a) is not int or type(b) is not int or not 0 <= a <= b <= cap
                   for a,b,cap in zip(*hsv, (179,255,255)))):
        raise ValueError(f"{name} color_hsv 需要 OpenCV HSV 的上下界数组")
    if not 0 < spec["color_min_fraction"] <= 1:
        raise ValueError(f"{name} color_min_fraction 应为 (0, 1] 内的占比")
    for key in ("range_min_m", "range_max_m", "map_tolerance_m", "height_tolerance_m",
                "view_tolerance_m", "view_yaw_tolerance_deg"):
        value = spec[key]
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"stations.{name}.{key} 须为正的有限数")
    if spec["range_min_m"] >= spec["range_max_m"] or spec["view_yaw_tolerance_deg"] > 180:
        raise ValueError(f"stations.{name} 的柱距范围或观察朝向容差无效")
    view = (station_pose(cfg, field, name) if view is None
            else _field_vector(view, 3, f"stations.{name} 观察位姿"))
    axis = field.start[2]
    forward, lateral = rotated(cx - view[0], cy - view[1], -axis)
    face_half_width = abs(math.sin(axis)) * hx + abs(math.cos(axis)) * hy
    if (abs(wrap(view[2] - axis)) > 1e-5 or forward <= 0
            or abs(lateral) > face_half_width + 1e-8):
        raise ValueError(f"{name} 观察位须保持起始车头方向，使前向轴线穿过木桩正面")
    if not spec["range_min_m"] <= math.hypot(view[0]-cx, view[1]-cy) <= spec["range_max_m"]:
        raise ValueError(f"{name} 标定观察位到柱脚中心的水平距离超出配置范围")
    if math.hypot(max(abs(view[0]-cx)-hx, 0), max(abs(view[1]-cy)-hy, 0)) <= field.radius:
        raise ValueError(f"{name} 观察位置距固定柱体不足以容纳车体外廓")
    return tuple(post), target, view


def station_sight_clear(field, name, view, obstacles, *, tag_xy=None, camera_offset=(0., 0.),
                        tag_width=0.):
    """Check sight from the camera to the centre and both edges of the printed code."""
    off_x, off_y = rotated(*camera_offset, view[2])
    origin = view[0]+off_x, view[1]+off_y
    tx, ty = field.posts[name][:2] if tag_xy is None else tag_xy
    dx, dy = tx-origin[0], ty-origin[1]
    distance = math.hypot(dx, dy)
    if distance <= 0 or dx*math.cos(view[2]) + dy*math.sin(view[2]) <= 0:
        return False
    boxes = []
    for rack, pose in obstacles.items():
        yaw = pose[2] if len(pose) == 3 else field.rack_yaws[rack]
        boxes.append((*pose[:2], math.cos(yaw), math.sin(yaw), field.half_depth, field.half_width))
    for key, (x, y, hx, hy) in field.posts.items():
        if key != name:
            boxes.append((x, y, 1., 0., hx+field.post_uncertainty, hy+field.post_uncertainty))
    # Trace the full horizontal silhouette; a narrow intervening post can also
    # intersect the triangle between its centre ray and the rays to its edges.
    pad = tag_width/2
    perp_x, perp_y = -dy/distance*pad, dx/distance*pad
    edge1, edge2 = (tx+perp_x, ty+perp_y), (tx-perp_x, ty-perp_y)
    if not all(field._clear(a, b, boxes, 0.) for a, b in
               ((origin,(tx,ty)), (origin,edge1), (origin,edge2), (edge1,edge2))):
        return False
    # A box entirely inside the sight triangle intersects none of its edges.
    for x, y, _, _, _, _ in boxes:
        along = ((x-origin[0])*dx + (y-origin[1])*dy) / distance
        cross = abs((y-origin[1])*dx - (x-origin[0])*dy) / distance
        if 0 <= along <= distance and cross <= pad*along/distance:
            return False
    return True


def station_visible(cfg, field, name, view, obstacles):
    spec = cfg["stations"][name]
    cx, cy = field.posts[name][:2]
    offset = spec["tag_offset_m"]
    target = (cx+offset[0], cy+offset[1]) if offset is not None else (cx, cy)
    mount = cfg["vision"]["mount"]
    camera = (mount["forward_m"] or 0., mount["left_m"] or 0.)
    side = cfg["vision"]["qr_side_overrides_m"].get(name, cfg["vision"]["qr_side_m"])
    return station_sight_clear(field, name, view, obstacles, tag_xy=target, camera_offset=camera,
                               tag_width=side)


def station_color(frame, corners, spec, color_name):
    """Largest connected HSV patch outside and adjacent to this code, on the same exposure."""
    import cv2
    import numpy as np

    poly = np.rint(corners).astype(np.int32).reshape(4, 2)
    h, w = frame.shape[:2]
    x, y, width, height = cv2.boundingRect(poly)
    # Include a cap/shaft below the card and a post behind a floor sticker.
    pad_x = round(min(width * 0.9, w * 0.13))
    x0, x1 = max(0, x-pad_x), min(w, x+width+pad_x)
    y0 = max(0, y-round(min(height, h*.18)))
    y1 = min(h, y+height+round(min(height*1.7, h*.25)))
    if x1 <= x0 or y1 <= y0:
        raise RuntimeError("柱站二维码在画面范围外")
    crop = frame[y0:y1, x0:x1]
    valid = np.full(crop.shape[:2], 255, np.uint8)
    cv2.fillConvexPoly(valid, poly-[x0,y0], 0)
    valid = cv2.erode(valid, np.ones((3,3), np.uint8))  # Exclude the QR edge as well.
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    low, high = spec["color_hsv"]
    mask = cv2.inRange(hsv, tuple(low), tuple(high)) & valid
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3,3), np.uint8))
    _, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    near = cv2.distanceTransform(valid, cv2.DIST_L2, 3) <= max(4, min(width,height)*.7)
    adjacent = np.unique(labels[near & (mask != 0)])
    best = max(adjacent, key=lambda i: stats[i,cv2.CC_STAT_AREA]) if len(adjacent) else None
    area = int(stats[best,cv2.CC_STAT_AREA]) if best is not None else 0
    fraction = area / max(1, np.count_nonzero(valid))
    accepted = bool(area >= 16 and fraction >= spec["color_min_fraction"])
    marked = frame.copy()
    ink = (0,175,45) if accepted else (0,40,220)
    cv2.rectangle(marked, (x0,y0), (x1-1,y1-1), ink, 2)
    cv2.polylines(marked, [poly], True, (240,240,240), 1, cv2.LINE_AA)
    blob_box = None
    if best is not None:
        bx,by,bw,bh = map(int, stats[best,:4])
        blob_box = [x0+bx, y0+by, bw, bh]
        cv2.rectangle(marked, (x0+bx,y0+by), (x0+bx+bw-1,y0+by+bh-1), (0,225,255), 2)
    cv2.putText(marked, f"{color_name} {fraction:.1%}", (x0,max(18,y0-3)),
                cv2.FONT_HERSHEY_SIMPLEX, .55, ink, 2, cv2.LINE_AA)
    return {"expected": color_name, "accepted": accepted, "fraction": float(fraction), "blob_px": area,
            "roi_xyxy": [x0,y0,x1,y1], "blob_xywh": blob_box}, marked


def observe_station(mission, name, view=None):
    """Verify the registered post's QR after parking. Issues no chassis commands."""
    cfg, field = mission.cfg, mission.field
    spec = cfg["stations"][name]
    post, target, view = station_geometry(cfg, field, name, view)

    def parked():
        pose = mission.pose()
        if (math.dist(pose[:2], view[:2]) > spec["view_tolerance_m"] or
                abs(wrap(pose[2] - view[2])) > math.radians(spec["view_yaw_tolerance_deg"])):
            raise RuntimeError(f"未到达 {name} 标定观察位姿，当前 {pose}，目标 {view}")
        if (not field.segment_clear(pose, pose, mission.obstacles, yaw=pose[2])
                or not station_visible(cfg, field, name, pose, mission.obstacles)):
            raise RuntimeError(f"{name} 实际停车点净空不足或木桩二维码被遮挡")
        return pose

    parked()
    sample = mission.vision.observe(name, timeout=cfg["task"]["qr_timeout_s"], metric=True)
    pose = parked()
    if sample["text"] != name:
        raise RuntimeError(f"{name} 柱站码文不符，实际为 {sample['text']}")
    x, y, z = _field_vector([sample["x"], sample["y"], sample["z"]], 3, f"{name} 码中心实测车体坐标")
    dx, dy = rotated(x, y, pose[2])
    observed = (pose[0]+dx, pose[1]+dy, z)
    cx, cy, hx, hy = post
    tol = spec["map_tolerance_m"]
    zmin, zmax = spec["tag_height_bounds_m"]
    if target is None:
        # With no measured tag offset, its horizontal projection must land at the
        # column. Bound possible post-centre distance using the full footprint.
        ox, oy = abs(observed[0]-cx), abs(observed[1]-cy)
        xy_error = math.hypot(max(ox-hx, 0), max(oy-hy, 0))
        vx, vy = abs(dx), abs(dy)
        nominal = math.hypot(pose[0]-cx, pose[1]-cy)
        near = max(0., math.hypot(max(vx-hx,0),max(vy-hy,0))-tol, nominal-tol)
        far = min(math.hypot(vx+hx,vy+hy)+tol, nominal+tol)
        centre, measured, range_m = (cx,cy), None, None
        height_error = max(zmin-z, z-zmax, 0.)
    else:
        # A surveyed offset may put a board/floor label beside the post.
        centre = (observed[0]-(target[0]-cx), observed[1]-(target[1]-cy))
        measured = centre
        range_m = near = far = math.dist(pose[:2], centre)
        xy_error, height_error = math.dist(observed[:2], target[:2]), abs(z-target[2])
    body_gap = math.hypot(max(abs(pose[0]-centre[0])-hx, 0),
                          max(abs(pose[1]-centre[1])-hy, 0)) - field.radius
    color_name = "blue" if name == "START" else "orange"
    marked = None
    if isinstance(mission.vision, SimVision) and sample.get("simulated") is True:
        color = {"expected": color_name, "accepted": sample.get("post_color") == color_name, "simulated": True}
    else:
        color, marked = station_color(sample["_image"], sample["corners"], spec, color_name)
    details = dict(station=name, expected_qr_m=target, measured_qr_m=observed, post_center_m=post[:2],
                   measured_post_m=measured, range_m=range_m, range_interval_m=[near,far],
                   footprint_clearance_m=body_gap, xy_error_m=xy_error, height_error_m=height_error,
                   color=color, pose=pose)
    height_ok = (height_error <= spec["height_tolerance_m"] if target is not None
                 else zmin <= z <= zmax)
    if (xy_error > tol or not height_ok or not spec["range_min_m"]-1e-8 <= near <= far <= spec["range_max_m"]+1e-8
            or body_gap <= 0 or not color["accepted"]):
        if marked is not None:
            import cv2
            path = mission.vision.run_dir / "diagnostics" / f"{name}_station_{time.time_ns()}.png"
            path.parent.mkdir(parents=True, exist_ok=True)
            if cv2.imwrite(str(path), marked):
                details["image"] = str(path)
        mission.log("station_rejected", **details)
        raise RuntimeError(f"{name} 柱站验证失败：水平误差 {xy_error:.3f} m，高度误差 {height_error:.3f} m，"
                           f"柱心距范围 {near:.3f}～{far:.3f} m，邻近颜色 {color}")
    mission.log("station_verified", **details)
    sample = dict(sample, station_check=details)
    if marked is not None:
        sample["_image"] = marked
    return sample

RACK_ORDER = "ACDB"  # Their four fixed slots, far pair first.

DEFAULT_TASK = {
    "time_limit_s": 180.0, "qr_timeout_s": 4.0,
    # Observed QR centre in chassis coordinates when correctly under the rack.
    "tag_at_pickup_m": None, "rack_tag_at_pickup_m": {},
    "handoff_m": 0.215, "dock_tolerance_m": 0.012, "max_visual_step_m": 0.10,
    "max_map_correction_m": 0.16, "max_iterations": 8,
    "axis_deadband_deg": 1.8, "axis_max_realign_deg": 6.0,
}


def wrap(yaw):
    return math.atan2(math.sin(yaw), math.cos(yaw))


def route_length(start, points):
    return sum(math.dist(a[:2], b[:2]) for a, b in zip([start, *points], points))


def check_turn(field, pose, yaw, obstacles, carrying=False):
    if abs(wrap(pose[2]-yaw)) > math.radians(1) and not field.turn_clear(pose, yaw, obstacles, carrying):
        raise ValueError("观察位或航点没有航向修正净空")


def feasible_leg(field, start, goal, obstacles, carrying=False, rack=None):
    heading = field.start[2]
    check_turn(field, start, heading, obstacles, carrying)
    check_turn(field, (*goal[:2], heading), goal[2], obstacles, carrying)
    return field.route(start, goal, obstacles, carrying, heading=heading, rack=rack)


def drop_index(field, key, order):
    # A shorter, deliberately configured list of slots is filled in task order.
    return RACK_ORDER.index(key) if len(field.drop_slots) >= len(RACK_ORDER) else order.index(key)


def delivery_plan(field, letters, fixed_order, end_views, *, start_view, cfg, legs=None):
    """Preflight the exact pickup, transport, withdrawal and station legs used on the robot."""
    order = tuple(letters if fixed_order else (key for key in RACK_ORDER if key in letters))
    for yaw in (field.start[2], field.drop_yaw, *(field.entry_yaws[key] for key in order)):
        if abs(math.remainder(yaw, math.pi/2)) > 1e-7:
            raise ValueError("正交路线要求初始车头、进叉和卸货朝向平行于场地 X 或 Y 轴")
    obstacles = dict(field.racks)
    itinerary = []
    pos = field.start

    def leg(name, points, *, rack=None, carrying=False, **details):
        path = [tuple(pos[:2])]
        for point in points:
            x, y = point[:2]
            dx, dy = x - path[-1][0], y - path[-1][1]
            if min(abs(dx), abs(dy)) > 1e-8:
                raise ValueError(f"{name} 含有斜向平移")
            if max(abs(dx), abs(dy)) > 1e-9:
                path.append((x, y))
        itinerary.append(dict(name=name, rack=rack, carrying=carrying, points=path, **details))

    if not station_visible(cfg, field, "START", start_view, obstacles):
        raise ValueError("蓝色 START 木桩正面视线被遮挡")
    leg("前往蓝桩 · 识别 START", feasible_leg(field, pos, start_view, obstacles))
    pos = start_view
    for key in order:
        index = drop_index(field, key, order)
        pre, pick = field.approach(key), field.pickup(key)
        drop_pre, drop = field.drop_approach(index), field.drop(index)
        leg(f"前往 {key} 架", feasible_leg(field, pos, pre, obstacles, rack=key), rack=key)
        pos = pre
        if not field.insertion_clear(pre, pick, obstacles, key, yaw=pick[2]):
            raise ValueError(f"{key} 的进叉通道被挡住")
        leg(f"识别 {key} 架并进叉", [pick], rack=key)
        pos = pick
        leg(f"举升 {key} 架", [], rack=key, action="pickup")
        del obstacles[key]
        leg(f"运送 {key} 架", feasible_leg(field, pos, drop_pre, obstacles, True, rack=key),
            rack=key, carrying=True)
        pos = drop_pre
        if not field.segment_clear(drop_pre, drop, obstacles, carrying=True, yaw=drop[2]):
            raise ValueError(f"卸货位 {index+1} 被挡住")
        leg(f"进入卸货位 {index+1}", [drop], rack=key, carrying=True)
        pos = drop
        leg(f"放下 {key} 架", [], rack=key, action="drop", slot=str(index+1))
        obstacles[key] = field.dropped_obstacle(key, index)
        if not field.insertion_clear(drop, drop_pre, obstacles, key, yaw=drop[2]):
            raise ValueError(f"卸货位 {index+1} 无法退叉")
        leg(f"{key} 架退叉", [drop_pre], rack=key)
        pos = drop_pre
    for view in end_views:
        if not station_visible(cfg, field, "END", view, obstacles):
            continue
        try:
            path = feasible_leg(field, pos, view, obstacles)
        except ValueError:
            continue
        leg("前往橙桩 · 识别 END", path)
        if legs is not None:
            legs.extend(itinerary)
        distance = sum(route_length(item["points"][0], item["points"][1:]) for item in itinerary)
        return distance, order, view
    raise ValueError("橙色 END 木桩前方没有兼具行驶净空和可见视线的停车位")


class Mission:
    def __init__(self, cfg, field, robot, vision, log):
        self.cfg, self.field = cfg, field
        self.task, self.robot, self.vision, self.log = cfg["task"], robot, vision, log
        self.obstacles = dict(field.racks)
        self.shift = [0.0, 0.0]
        self.commanded_yaw = field.start[2]
        self.delivered = []
        self.stage = "准备"

    def pose(self):
        x, y, yaw = self.robot.pose()
        return x + self.shift[0], y + self.shift[1], yaw

    def stage_at(self, stage, **values):
        self.stage = stage
        self.log("stage", stage=stage, delivered=list(self.delivered), carrying=self.robot.carrying,
                 pose=self.pose(), **values)

    def marker(self, name, *, views=None):
        """Translate at the rack heading to one clear frontal view, stop, and read the post."""
        spec = self.cfg["stations"][name]
        if name == "START":
            initial = self.pose()
            if (math.dist(initial[:2], self.field.start[:2]) > spec["view_tolerance_m"]
                    or abs(wrap(initial[2]-self.field.start[2])) > math.radians(spec["view_yaw_tolerance_deg"])
                    or not self.field.segment_clear(initial, initial, self.obstacles, yaw=initial[2])):
                raise RuntimeError("起步位姿与标定起点不符或车身净空不足")
        if views is None:
            views = [station_pose(self.cfg, self.field, name)]
        for candidate in views:
            _, _, candidate = station_geometry(self.cfg, self.field, name, candidate)
            if not station_visible(self.cfg, self.field, name, candidate, self.obstacles):
                self.log("station_view_blocked", station=name, view=candidate, reason="二维码视线被遮挡")
                continue
            try:
                feasible_leg(self.field, self.pose(), candidate, self.obstacles, self.robot.carrying)
            except ValueError as exc:
                self.log("station_view_blocked", station=name, view=candidate, reason=str(exc))
                continue
            self.stage_at(f"平移至 {name} 木桩前方", view=candidate)
            self.navigate(candidate)
            self.stage_at(f"停车识别 {name} 木桩", view=candidate)
            return observe_station(self, name, view=candidate)
        raise RuntimeError(f"{name} 木桩没有路径净空和二维码视线均满足要求的正面观察位")

    def move_to(self, goal, *, ignore=None, precision=False, hold_yaw=0.):
        # Each command uses exactly one body axis so the ESP32 keeps IMU heading
        # hold active. Check its actual swept segment at the measured heading.
        for _ in range(6):
            x, y, yaw = self.pose()
            if math.hypot(goal[0]-x, goal[1]-y) <= 0.012:
                return
            self.face(hold_yaw, correction=True, at_rack=ignore is not None)
            x, y, yaw = self.pose()
            remaining = (goal[0]-x, goal[1]-y)
            basis = ((math.cos(yaw), math.sin(yaw)), (-math.sin(yaw), math.cos(yaw)))
            for axis in sorted((0, 1), key=lambda i: -abs(remaining[i])):
                if abs(remaining[axis]) < 0.001:
                    continue
                body = max((0, 1), key=lambda i: abs(basis[i][axis]))
                length = remaining[axis] / basis[body][axis]
                end = (x+length*basis[body][0], y+length*basis[body][1])
                if self.field.segment_clear((x,y), end, self.obstacles, self.robot.carrying, ignore, yaw=yaw):
                    dx, dy = (length, 0.) if body == 0 else (0., length)
                    self.robot.move(dx, dy, 0., precision=precision)
                    break
            else:
                raise RuntimeError(f"单轴运动段净空不足 {(x,y)} → {goal[:2]}")
        if math.dist(self.pose()[:2], goal[:2]) > 0.012:
            raise RuntimeError("底盘回报完成，但里程计未到达航点")

    def face(self, yaw, *, correction=False, at_rack=False):
        correction = correction or abs(wrap(yaw - self.commanded_yaw)) < math.radians(0.1)
        self.commanded_yaw = yaw
        for _ in range(2):
            pose = self.pose()
            delta = wrap(yaw - pose[2])
            if abs(delta) <= math.radians(self.task["axis_deadband_deg"]):
                return
            if correction and abs(delta) > math.radians(self.task["axis_max_realign_deg"]):
                raise RuntimeError(f"IMU 航向偏离行驶轴 {math.degrees(delta):+.1f}°，停止当前行程")
            if not self.field.turn_clear(pose, yaw, self.obstacles, self.robot.carrying):
                # At the rack mouth a small residual is safer held by the gyro.
                # The final visual alignment is computed in the actual body axes.
                if at_rack and abs(delta) <= math.radians(2.5):
                    self.log("heading_held_at_rack", error_deg=math.degrees(delta))
                    return
                raise RuntimeError("当前点没有足够的航向修正净空")
            self.log("heading_correction" if correction else "heading_turn",
                     target_deg=math.degrees(yaw), measured_deg=math.degrees(pose[2]),
                     command_deg=math.degrees(delta))
            self.robot.move(0., 0., delta)
        if abs(wrap(yaw-self.pose()[2])) > math.radians(2.5):
            raise RuntimeError("航向修正后仍未对准货架轴线")

    def fix_from_walls(self):
        if not self.cfg["wall_fix"]["enabled"]:
            return
        pose = self.pose()
        delta = wall_fix(pose, self.robot.stationary_scan(), self.field.size, self.cfg["wall_fix"])
        if delta and self.field.segment_clear(pose, (pose[0]+delta[0], pose[1]+delta[1]),
                                              self.obstacles, self.robot.carrying, yaw=pose[2]):
            self.shift[0] += delta[0]
            self.shift[1] += delta[1]
            self.log("wall_map_fix", correction_m=delta, pose=self.pose())
        else:
            self.log("wall_fix_skipped", pose=pose)

    def navigate(self, goal, *, rack=None):
        if not self.robot.carrying:
            self.fix_from_walls()
        path = feasible_leg(self.field, self.pose(), goal, self.obstacles, self.robot.carrying, rack=rack)
        axis = self.field.start[2]
        self.face(axis)
        self.log("path", stage=self.stage, rack=rack, start=self.pose(), waypoints=path,
                 carrying=self.robot.carrying, hold_yaw_rad=axis)
        for point in path:
            self.move_to(point, hold_yaw=axis)
        self.face(goal[2])

    def pickup(self, key):
        self.stage_at("前往货架", rack=key)
        self.navigate(self.field.approach(key), rack=key)
        self.stage_at("扫码对接", rack=key)
        forward = scan_and_approach(self, key)
        pick = self.field.pickup(key)
        self.stage_at("直线进叉", rack=key, remaining_m=forward)
        x, y, current_yaw = self.pose()
        dx, dy = rotated(forward, 0., current_yaw)
        end = (x+dx, y+dy)
        if (not self.field.insertion_clear((x,y), end, self.obstacles, key, yaw=current_yaw)
                or math.dist(end, pick[:2]) > 0.055):
            raise RuntimeError("预测的举升中心或进叉通道超出地图允许范围")
        self.robot.move(forward, 0., 0., docking=True)
        arrived = self.pose()
        if math.dist(arrived[:2], end) > 0.02:
            raise RuntimeError("进叉里程计未到位，取消举升")
        if not self.field.insertion_clear(arrived, arrived, self.obstacles, key, carrying=True, yaw=arrived[2]):
            raise RuntimeError("载货外廓与墙体或其他货架净空不足，取消举升")
        self.stage_at("举升", rack=key)
        self.robot.servo(True)
        del self.obstacles[key]

    def deliver(self, key, index):
        pre, drop = self.field.drop_approach(index), self.field.drop(index)
        self.stage_at("运往卸货位", rack=key, slot=index+1)
        self.navigate(pre, rack=key)
        self.fix_from_walls()
        self.move_to(pre, precision=True, hold_yaw=drop[2])
        self.move_to(drop, precision=True, hold_yaw=drop[2])
        self.stage_at("放下", rack=key, slot=index+1)
        placed = self.field.dropped_obstacle(key, index, self.pose())
        self.robot.servo(False)
        self.obstacles[key] = placed
        self.delivered.append(key)
        self.log("delivered", rack=key, slot=index+1, load_sensor_confirmed=False, center=self.obstacles[key][:2],
                 pose=self.pose(), count=len(self.delivered))
        self.stage_at("退叉", rack=key)
        self.move_to(pre, ignore=key, precision=True, hold_yaw=drop[2])

    def run(self, order, end_views):
        self.robot.ready()
        self.vision.ready_metric()
        self.robot.servo(False)
        sample = self.marker("START")
        clock = getattr(self.robot, "clock", time.monotonic)
        self.robot.deadline = clock() + self.task["time_limit_s"]
        self.vision.evidence(sample)
        self.log("started", order=order, time_limit_s=self.task["time_limit_s"])
        for key in order:
            self.pickup(key)
            self.deliver(key, drop_index(self.field, key, order))
        self.vision.evidence(self.marker("END", views=end_views))
        self.robot.wait(0)
        self.stage_at("完成", elapsed_s=self.task["time_limit_s"]-(self.robot.deadline-clock()))


class SimRobot:
    """A holonomic kinematic fixture. Tracks ideal encoder motion and a slipping chassis separately."""
    def __init__(self, cfg, log):
        self.cfg, self.log = cfg["robot"], log
        self.odom = list(cfg["field"]["start_pose"])
        self.size = cfg["field"]["size_m"]
        self.actual = list(self.odom)
        self.elapsed, self.deadline, self.carrying = 0., None, False

    def ready(self, require_servo=True):
        self.log("robot_ready", pose=self.odom, simulated=True)
        self.log("heading_anchor", enabled=self.cfg["imu_heading"], map_yaw_rad=self.actual[2], simulated=True)

    def clock(self):
        return self.elapsed

    def wait(self, seconds):
        self.elapsed += seconds
        if self.deadline is not None and self.elapsed >= self.deadline:
            raise RuntimeError("模拟比赛计时已到")

    def pose(self):
        yaw = self.actual[2] if self.cfg["imu_heading"] else self.odom[2]
        return self.odom[0], self.odom[1], yaw

    def stationary_scan(self):
        x, y, yaw = self.actual
        length, width = self.size
        points = []
        for i in range(51):
            u = i / 50
            for a,b in ((0.,u*width),(length,u*width),(u*length,0.),(u*length,width)):
                points.append(rotated(a-x,b-y,-yaw))
        return points

    def move(self, dx, dy, dyaw, *, docking=False, precision=False):
        if sum(value != 0 for value in (dx, dy, dyaw)) > 1:
            raise ValueError("每次动作仅允许沿一个轴平移或原地旋转")
        speed = self.cfg["dock_mps" if docking else "precision_mps" if precision else "linear_mps"]
        self.wait(0.18 + max(math.hypot(dx, dy)/speed, abs(dyaw)/math.radians(self.cfg["angular_deg_s"])))
        for pose, scale in ((self.odom, 1.), (self.actual, 0.988)):
            heading = self.pose()[2] if pose is self.odom else pose[2]
            wx, wy = rotated(dx*scale, dy*scale, heading)
            pose[:] = [pose[0]+wx, pose[1]+wy, pose[2]+dyaw]
        # Small residual slip after board heading hold. Only the simulated gyro sees it.
        self.actual[2] += math.radians(0.09) * math.hypot(dx,dy)
        self.log("odometry", pose=self.pose(), true_pose=self.actual, carrying=self.carrying, simulated_s=self.elapsed)

    def servo(self, up):
        speed = self.cfg["servo_deg_s"]
        self.wait(abs(self.cfg["up_angle_deg"]-self.cfg["down_angle_deg"])/speed
                  + speed/180. + self.cfg["servo_settle_s"])
        self.carrying = bool(up)

    def stop(self):
        pass


class SimVision:
    """Synthetic landmarks exercise the same docking controller without generating competition evidence."""
    def __init__(self, field, cfg, robot, log):
        self.field, self.task, self.robot, self.log = field, cfg["task"], robot, log
        self.stations = cfg["stations"]

    def ready_metric(self):
        pass

    def observe(self, expected, timeout=4., metric=True):
        self.robot.wait(0.22)
        if not metric:
            return {"text": expected, "simulated": True}
        if expected in ("START", "END"):
            cx, cy, _, _ = self.field.posts[expected]
            # Stand-ins only for offline fixtures. Live measurements use the
            # actual image, camera calibration, marker location and colour.
            offset = self.stations[expected]["tag_offset_m"] or [0.,0.,0.16]
            physical = self.robot.actual
            x,y = rotated(cx+offset[0]-physical[0], cy+offset[1]-physical[1], -physical[2])
            if x <= 0 or abs(math.atan2(y,x)) > math.radians(40):
                raise VisionTimeout(f"模拟 {expected} 木桩不在相机视野中")
            return {"text":expected, "x":x, "y":y, "z":offset[2], "simulated":True,
                    "post_color":"blue" if expected=="START" else "orange"}
        key = expected[4]
        text = f"RACK{key}_SIM1"
        if expected not in ("RACK"+key, text):
            raise VisionTimeout("模拟码文不符")
        offset = self.task["rack_tag_at_pickup_m"].get(key, self.task["tag_at_pickup_m"])
        px, py, yaw = self.field.pickup(key)
        mx, my = rotated(*offset, yaw)
        actual = self.robot.actual
        x, y = rotated(px+mx-actual[0], py+my-actual[1], -actual[2])
        if x <= 0 or abs(math.atan2(y, x)) > math.radians(40):
            raise VisionTimeout("模拟目标超出相机视野")
        return {"text": text, "x": x, "y": y, "z": 0.12, "simulated": True}

    def evidence(self, sample):
        self.log("simulated_qr", **sample)


class RunLog:
    def __init__(self, directory, *, dock_debug=False):
        self.directory = directory
        self.live_map = None
        self.dock_debug = dock_debug
        self.stream = (directory/"events.jsonl").open("x", encoding="utf-8", buffering=1)
        self.started = time.monotonic()
        self.shift = [0., 0.]
        self.order = []
        self.legs = []
        self.last_xy = None
        self.new_leg = True
        self.active_rack = None
        self.failed_stage = None
        self.carrying = self.simulated = False
        self.drops, self.scans = {}, {}

    def __call__(self, event, **values):
        row = dict(t_s=round(time.monotonic()-self.started, 3), event=event, **values)
        self.stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False)+"\n")
        if event == "plan":
            self.order = list(values["order"])
            self.simulated = bool(values.get("simulated"))
        elif event == "failed":
            self.failed_stage = values.get("stage", "任务")
        elif event == "stage" and "rack" in values:
            self.active_rack = values["rack"]
        elif event in ("qr_map_fix", "wall_map_fix"):
            delta = values["correction_m"]
            self.shift = [v+d for v,d in zip(self.shift, delta)]
            if self.last_xy is not None and not self.simulated:
                # A corrected map origin is not physical travel.
                self.last_xy = tuple(v+d for v,d in zip(self.last_xy, delta))
                self.new_leg = True
        elif event in ("robot_ready", "move_sent", "odometry", "move_done"):
            self.carrying = values.get("carrying", self.carrying)
            if self.simulated and "true_pose" in values:
                xy = tuple(values["true_pose"][:2])
            else:
                xy = tuple(v+d for v,d in zip(values["pose"][:2], self.shift))
            if self.last_xy is not None and math.dist(self.last_xy, xy) > 0.0001:
                key = self.active_rack, self.carrying
                if self.new_leg or self.legs[-1][:2] != key:
                    self.legs.append((*key, [self.last_xy]))
                self.legs[-1][2].append(xy)
                self.new_leg = False
            self.last_xy = xy
        elif event == "delivered":
            self.drops[values["rack"]] = (tuple(values["center"]), values["pose"][2])
        if self.live_map is not None:
            self.live_map.update(event, values, self.shift)
        message = None
        if event == "station_verified":
            self.scans[values["station"]] = self.last_xy if self.simulated and self.last_xy is not None else tuple(values["pose"][:2])
            lo, hi = values["range_interval_m"]
            message = f"已确认 {values['station']} 木桩，柱心约 {lo:.2f}～{hi:.2f} m"
        elif event == "plan":
            message = "任务 " + " → ".join(self.order)
        elif event == "stage" and (self.dock_debug or values["stage"] in ("前往货架", "完成")):
            message = values["stage"]
            if "rack" in values:
                message += " " + values["rack"]
            if "remaining_m" in values:
                message += f"（距举升位 {100*values['remaining_m']:.1f} cm）"
        elif event == "delivered":
            message = f"{values['rack']} 已送到 {values['slot']} 号位"
        elif event == "dock_error" and (self.dock_debug or "vehicle_gap_cm" in values):
            message = (f"{values['text']} 距举升位 {100*values['forward_m']:.1f} cm，"
                       f"向左修正 {100*values['left_m']:+.1f} cm")
            if "vehicle_gap_cm" in values:
                message += f"，车头至码面 {values['vehicle_gap_cm']:.1f} cm"
        elif event == "range_model_skipped":
            message = f"跳过卷尺测距复核：{values['reason']}"
        elif event == "failed":
            message = f"{values['stage']} 停止：{values['reason']}"
        elif event == "cancel_unconfirmed":
            message = "未确认底盘已取消动作，请检查现场"
        elif event == "qr_view_blocked":
            message = f"{values['rack']} 架净空不足，跳过 {values['relative_deg']:+d}°"
        elif event == "qr_search_view" and values["relative_deg"]:
            message = f"{values['rack']} 架转 {values['relative_deg']:+d}° 搜码"
        elif event == "inspect":
            message = values["text"]
            if values["x"] is not None:
                message += f" 前 {values['x']:.3f} / 左 {values['y']:.3f} / 高 {values['z']:.3f} m"
            if "post_color_check" in values:
                message += "，桩色" + ("匹配" if values["post_color_check"]["accepted"] else "不匹配")
        elif event == "calibration":
            message = f"标定已保存 {values['result']}"
            if values.get("overrides"):
                message += "，沿用单架偏移 " + "、".join(values["overrides"])
        if message:
            print(message, flush=True)

    def map_svg(self, field):
        import xml.etree.ElementTree as ET

        order = self.order or list(dict.fromkeys(key for key, _, _ in self.legs if key)) or [""]
        length, width = field.size
        scale, pad, gap = 142., 27., 24.
        map_w, map_h = width*scale, length*scale
        panel_w = map_w
        content_w = len(order)*panel_w + (len(order)-1)*gap
        page_w = max(600., content_w + 2*pad)
        map_y = 144.
        page_h = map_y + map_h + 47
        svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=f"{page_w:.0f}",
                         height=f"{page_h:.0f}", viewBox=f"0 0 {page_w:.1f} {page_h:.1f}",
                         role="img", **{"font-family":"Noto Sans CJK SC, Source Han Sans SC, sans-serif"})
        ET.SubElement(svg, "title").text = "货架搬运路线 " + " → ".join(order)
        ET.SubElement(svg, "desc").text = "每幅图对应一次取货和卸货。蓝色虚线为空车，红色实线为载货，箭头表示移动方向。"

        def draw(parent, name, **attrs):
            return ET.SubElement(parent, name, {k.replace("_","-"): str(v) for k,v in attrs.items()})

        def label(parent, x, y, text, size=12, color="#253349", **style):
            draw(parent, "text", x=x, y=y, font_size=size, fill=color, **style).text = text

        def screen(p):
            return ((width-p[1])*scale, (length-p[0])*scale)

        def box(parent, bounds, **style):
            x0,x1,y0,y1 = bounds
            sx,sy = screen((x1,y1))
            return draw(parent, "rect", x=sx, y=sy, width=(y1-y0)*scale, height=(x1-x0)*scale, **style)

        def coordinate_pairs(points):
            return " ".join(f"{x:.2f},{y:.2f}" for x,y in points)

        empty, loaded = "#1767a0", "#BD412D"
        def trace(parent, path, carrying):
            pixels = [screen(p) for p in path]
            style = {} if carrying else {"stroke_dasharray":"6 5"}
            draw(parent, "polyline", points=coordinate_pairs(pixels), fill="none",
                 stroke=loaded if carrying else empty, stroke_width=3.8 if carrying else 2.8,
                 stroke_linecap="round", stroke_linejoin="round", **style)
            # Sample arrows by travel distance so their density is independent of ROS frequency.
            distances = [math.dist(a,b) for a,b in zip(pixels, pixels[1:])]
            total = sum(distances)
            if total < 8:
                return []
            n = max(1, round(total/86))
            targets = [(i + (.64 if carrying else .36))*total/n for i in range(n)]
            before, index, arrows = 0., 0, []
            for (x,y), (xx,yy), distance in zip(pixels, pixels[1:], distances):
                while index < n and targets[index] <= before+distance and distance > 0:
                    t = (targets[index]-before)/distance
                    cx, cy = x+(xx-x)*t, y+(yy-y)*t
                    ux, uy = (xx-x)/distance, (yy-y)/distance
                    arrows.append([(cx+4.6*ux, cy+4.6*uy),
                                   (cx-3.8*ux+3.5*uy, cy-3.8*uy-3.5*ux),
                                   (cx-3.8*ux-3.5*uy, cy-3.8*uy+3.5*ux)])
                    index += 1
                before += distance
            return arrows

        def draw_rack(group, xy, yaw, active=False, delivered=False):
            a,b = field.half_depth, field.half_width
            corners = [rotated(dx,dy,yaw) for dx,dy in ((a,b),(a,-b),(-a,-b),(-a,b))]
            world = [(xy[0]+dx, xy[1]+dy) for dx,dy in corners]
            color = "#956320" if active else "#82908a" if delivered else "#9da5ad"
            fill = "#ffe9b6" if active else "#d7e4db" if delivered else "#e6e9eb"
            draw(group, "polygon", points=coordinate_pairs(map(screen, world)), fill=fill, stroke=color,
                 stroke_width=1.6 if active else 1)
            return screen(xy)

        draw(svg, "rect", x=0, y=0, width=page_w, height=page_h, fill="white")
        label(svg, pad, 42, "货架搬运路线", 28, font_weight=700)
        caption = "模拟轨迹" if self.simulated else "里程计轨迹"
        if order[0]:
            caption += "  ·  " + " → ".join(order)
        if self.failed_stage:
            caption += "  ·  中断于" + self.failed_stage
        label(svg, pad, 70, caption, 15)
        for legend_x, carrying, text in ((pad,False,"空车"),(pad+115,True,"载货")):
            color = loaded if carrying else empty
            draw(svg, "line", x1=legend_x, x2=legend_x+32, y1=91, y2=91, stroke=color,
                 stroke_width=3.5, **({} if carrying else {"stroke_dasharray":"6 4"}))
            draw(svg, "polygon", points=coordinate_pairs([(legend_x+34,91),(legend_x+26,87),(legend_x+26,95)]),
                 fill=color)
            label(svg, legend_x+42, 96, text, 13)
        draw(svg, "circle", cx=pad+250, cy=91, r=4.7, fill="white", stroke="#152b44", stroke_width=2)
        label(svg, pad+261, 96, "扫码停车位", 13)

        for index, key in enumerate(order):
            left = (page_w-content_w)/2 + index*(panel_w+gap)
            group = draw(svg, "g", transform=f"translate({left:.2f} {map_y:.2f})")
            label(group, 0, -10, f"{index+1}  货架 {key}" if key else "任务轨迹", 16, font_weight=700)
            draw(group, "rect", x=0, y=0, width=map_w, height=map_h, fill="#f6f7f7", stroke="#9ca8af")
            box(group, self.field_cfg["start_zone_m"], fill="#e4eef4")
            box(group, field.destination, fill="#e1ece2")
            if index == 0:
                zone = self.field_cfg["start_zone_m"]
                sx, sy = screen((zone[0], zone[3]))
                label(group, sx+5, sy-5, "起点区", 10, "#526971")
                sx, sy = screen((field.destination[1], field.destination[3]))
                label(group, sx+5, sy+13, "卸货区", 10, "#526971")
            for name, post in field.posts.items():
                px,py,hx,hy = post
                color = "#365f9d" if name=="START" else "#c87937"
                box(group, (px-hx,px+hx,py-hy,py+hy), fill=color)
                sx,sy = screen((px,py))
                label(group,sx,sy+3.5,"S" if name=="START" else "E",10,"white",text_anchor="middle",
                      font_weight=700)
            prior = set(order[:index])
            names = []
            for letter, pose in field.racks.items():
                previously_dropped = letter in prior and letter in self.drops
                xy, yaw = pose, field.rack_yaws[letter]
                if previously_dropped:
                    xy, chassis_yaw = self.drops[letter]
                    yaw += chassis_yaw - field.entry_yaws[letter]
                anchor = draw_rack(group, xy, yaw, active=letter==key, delivered=previously_dropped)
                names.append((letter,anchor,letter==key))
            if key in self.drops:
                dest, chassis_yaw = self.drops[key]
                anchor = draw_rack(group,dest,chassis_yaw+field.rack_yaws[key]-field.entry_yaws[key],
                                   delivered=True)
                names.append((key,anchor,True))

            legs = [(carrying,path) for rack,carrying,path in self.legs
                    if rack==key or (index==0 and rack is None)]
            arrows, distances = [], {False:0., True:0.}
            # Draw empty dashes over the wider continuous load path so coincident trips remain visible.
            for carrying,path in sorted(legs, key=lambda leg: not leg[0]):
                color = loaded if carrying else empty
                arrows.extend((points,color) for points in trace(group,path,carrying))
                distances[carrying] += sum(math.dist(a,b) for a,b in zip(path,path[1:]))
            for points, color in arrows:
                draw(group,"polygon",points=coordinate_pairs(points),fill=color,stroke="white",
                     stroke_width=.65,stroke_linejoin="round")
            for name,(x,y),active in names:
                label(group,x,y-4,name,13 if active else 11,"#49320c" if active else "#606974",
                      text_anchor="middle",font_weight=700,stroke="white",stroke_width=2.8,paint_order="stroke")
            for name, pos in self.scans.items():
                if (name=="START" and index==0) or (name=="END" and index==len(order)-1):
                    sx,sy = screen(pos)
                    draw(group,"circle",cx=sx,cy=sy,r=5,fill="white",stroke="#152b44",stroke_width=2)
            summary = (f"空车 {distances[False]:.2f} m   ·   载货 {distances[True]:.2f} m"
                       if legs else "尚无运动记录")
            label(group,0,map_h+24,summary,13)
        ET.ElementTree(svg).write(self.directory/"route.svg", encoding="utf-8", xml_declaration=True)


def load_config(path, *, no_lidar=False):
    import copy
    base = copy.deepcopy({"field": DEFAULT_FIELD, "robot": DEFAULT_ROBOT, "wall_fix": DEFAULT_WALL_FIX,
                          "stations": DEFAULT_POSTS,
                          "vision": DEFAULT_VISION, "task": DEFAULT_TASK})
    def overlay(target, other, parent=""):
        if not isinstance(other, dict):
            raise ValueError(f"{parent} 配置须为 JSON 对象")
        for key, value in other.items():
            if key not in target:
                raise ValueError(f"未知配置项 {parent}{key}")
            if isinstance(target[key], dict) and target[key]:
                overlay(target[key], value, parent+key+".")
            else:
                target[key] = value
    if path:
        saved = json.loads(path.read_text(encoding="utf-8"))
        # Earlier exported configurations contained schematic perimeter lanes.
        # Bring only that route layout forward, retaining measured rig parameters.
        field = saved.get("field", {}) if isinstance(saved, dict) else {}
        if isinstance(field, dict) and any(k in field for k in
                                           ("perimeter_lanes_y_m", "end_sections_x_m", "center_no_go_m")):
            for k in ("perimeter_lanes_y_m", "end_sections_x_m", "center_no_go_m"):
                field.pop(k, None)
            if field.get("drop_centers_m") == [[2.67,.51], [2.67,1.245], [2.36,.51], [2.36,1.245]]:
                field.pop("drop_centers_m")
            end = saved.get("stations", {}).get("END", {})
            if end.get("alternative_poses") == [[2.235,1.270,1.310]]:
                end.pop("alternative_poses")
            if end.get("observe_pose") == [1.75, 1.64, 0.0]:
                end.pop("observe_pose")
        # Rack scanning now uses the fixed front/left 30°/right 30° sequence.
        if isinstance(saved, dict) and isinstance(saved.get("task"), dict):
            saved["task"].pop("search_yaw_deg", None)
        overlay(base, saved)
    # The full course always starts at the blue rectangle's centre. Keep the
    # surveyed zone and heading from the Pi, including older exported configs.
    xmin, xmax, ymin, ymax = _field_vector(base["field"]["start_zone_m"], 4, "start_zone_m")
    if xmin >= xmax or ymin >= ymax:
        raise ValueError("蓝色起始区尺寸无效")
    yaw = _field_vector(base["field"]["start_pose"], 3, "start_pose")[2]
    base["field"]["start_pose"] = [(xmin+xmax)/2, (ymin+ymax)/2, yaw]
    if no_lidar:
        base["wall_fix"]["enabled"] = False
    return base


def save_shared_dock(path, offset, calibrated_cfg):
    """Patch only the measured value in the field file, including older partial configurations."""
    path = path.resolve(strict=True)
    before = path.read_bytes()
    if load_config(path) != calibrated_cfg:
        raise ValueError("测量期间场地配置已更改，请按当前配置重新标定")
    saved = json.loads(before)
    saved.setdefault("task", {})["tag_at_pickup_m"] = offset
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        staged = Path(tmp.name)
    try:
        staged.write_text(json.dumps(saved, ensure_ascii=False, indent=2, allow_nan=False)+"\n",
                          encoding="utf-8")
        staged.chmod(path.stat().st_mode)
        if path.read_bytes() != before:
            raise ValueError("测量期间场地配置已更改，请按当前配置重新标定")
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)


def validate_task(cfg, letters, simulate):
    t = cfg["task"]
    for name in ("time_limit_s", "qr_timeout_s", "dock_tolerance_m", "handoff_m",
                 "max_visual_step_m", "max_map_correction_m"):
        if type(t[name]) not in (int,float) or not math.isfinite(t[name]) or t[name] <= 0:
            raise ValueError(f"task.{name} 须为正数")
    if (type(t["max_iterations"]) is not int or t["max_iterations"] < 1
            or not 0.008 < t["dock_tolerance_m"] <= 0.03
            or not t["handoff_m"]+t["dock_tolerance_m"] <= cfg["robot"]["dock_max_m"]
            or not t["handoff_m"] < cfg["field"]["staging_distance_m"]):
        raise ValueError("检查对接容差、最终盲行距离和最大动作距离")
    if not 0.5 <= t["axis_deadband_deg"] <= 2.5 < t["axis_max_realign_deg"] <= 10.:
        raise ValueError("请检查停车修正的航向死区与最大允许误差")
    if not isinstance(t["rack_tag_at_pickup_m"], dict) or set(t["rack_tag_at_pickup_m"])-set("ABCD"):
        raise ValueError("rack_tag_at_pickup_m 只接受 A/B/C/D 货架编号")
    if simulate and t["tag_at_pickup_m"] is None:
        t["tag_at_pickup_m"] = [0.07, 0.0]  # simulated rig only; never copied to live config
    for key in letters:
        offset = t["rack_tag_at_pickup_m"].get(key, t["tag_at_pickup_m"])
        if offset is None:
            raise ValueError(f"缺少货架 {key} 的对接偏移，请先运行 calibrate-dock")
        _field_vector(offset, 2, "tag_at_pickup_m")
    validate_robot(cfg["robot"])
    if not cfg["robot"]["imu_heading"]:
        raise ValueError("二维码闭环对接需要开启 robot.imu_heading")
    wall_fix(cfg["field"]["start_pose"], [], cfg["field"]["size_m"], cfg["wall_fix"])
    for key in letters:
        if t["handoff_m"] >= (cfg["field"]["rack_staging_m"].get(key) or cfg["field"]["staging_distance_m"]):
            raise ValueError(f"货架 {key} 的视觉交接距离必须小于接近距离")


class CameraWait:
    def __init__(self, node):
        self.node = node

    def wait(self, seconds):
        import rclpy
        if not rclpy.ok():
            raise RuntimeError("ROS 已关闭")
        rclpy.spin_once(self.node, timeout_sec=seconds)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.set_defaults(no_lidar=False)
    subs = parser.add_subparsers(dest="mode", required=True)
    init = subs.add_parser("init", help="生成可编辑的实车配置")
    init.add_argument("output", type=Path)
    for mode in ("plan", "simulate", "run", "inspect", "calibrate-dock", "calibrate-camera"):
        p = subs.add_parser(mode)
        p.add_argument("--config", type=Path, required=mode in ("run","calibrate-dock"))
        p.add_argument("--output", type=Path, default=Path("mission_runs"), help="每次创建独立日志目录")
        if mode in ("simulate","run"):
            p.add_argument("--no-lidar", action="store_true", help="使用已清空的已知场地地图，关闭激光避障和墙面校正")
        if mode == "run":
            p.add_argument("--web", action="store_true", help="启动本机实车导航网页")
        if mode in ("plan","simulate","run"):
            p.add_argument("--racks", default=RACK_ORDER, help="参与的货架，默认按 A、C、D、B 搬运")
            p.add_argument("--fixed-order", action="store_true", help="按 --racks 的顺序执行")
        if mode in ("inspect","calibrate-dock"):
            p.add_argument("--target", default="RACK", help="默认识别画面中唯一的货架码，可指定 B、RACKB 或完整码文")
            p.add_argument("--timeout", type=float, default=10.)
        if mode == "inspect":
            p.add_argument("--metric", action="store_true", help="用已标定的相机输出车体坐标")
        if mode == "calibrate-dock":
            p.add_argument("--save-shared", action="store_true",
                           help="将测量结果写入配置，供码安装位置一致的 A/B/C/D 共用")
            remaining = p.add_mutually_exclusive_group(required=True)
            remaining.add_argument("--remaining-cm", type=float, help="当前位置到理想举升位置还需直行的厘米数")
            remaining.add_argument("--remaining-m", type=float, help="当前位置到理想举升位置还需直行的米数")
        if mode == "calibrate-camera":
            p.add_argument("--cols", type=int, required=True, help="棋盘每行内角点数")
            p.add_argument("--rows", type=int, required=True, help="棋盘每列内角点数")
            p.add_argument("--square-m", type=float, required=True)
            p.add_argument("images", nargs="+", type=Path)
    args = parser.parse_args()
    if args.mode == "calibrate-dock" and args.remaining_cm is not None:
        args.remaining_m = args.remaining_cm / 100
    if args.mode == "init":
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(load_config(None), stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
        print(f"实车配置：{args.output}")
        return 0
    cfg = load_config(args.config, no_lidar=args.no_lidar)
    field = Field(cfg["field"], cfg["robot"])
    args.output.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix=time.strftime("%Y%m%d_%H%M%S_")+args.mode+"_", dir=args.output))
    print(f"本次调试目录：{directory.resolve()}", flush=True)
    log = RunLog(directory)
    log.field_cfg = cfg["field"]
    node = robot = mission = server = None
    try:
        # Preserve the supplied config even if preflight fails. Simulator-only
        # dimensions never become calibration measurements in this file.
        (directory/"config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2,
                                                        allow_nan=False), encoding="utf-8")
        if args.mode == "calibrate-camera":
            fragment = calibrate_camera(args.images, args.cols, args.rows, args.square_m, directory)
            log("calibration", result=str(directory/"camera_intrinsics.json"), **fragment)
            return 0
        simulate = args.mode == "simulate"
        if args.mode in ("plan","simulate","run"):
            letters = args.racks.upper()
            if not letters or set(letters)-set("ABCD") or len(letters) != len(set(letters)):
                raise ValueError("--racks 须为不重复的 A/B/C/D")
            if len(field.drop_slots) < len(letters):
                raise ValueError("卸货位数量不足")
            if args.mode != "plan":
                validate_task(cfg, letters, simulate)
            start_view = station_geometry(cfg, field, "START")[2]
            end_views = [station_geometry(cfg, field, "END")[2]]
            for candidate in cfg["stations"]["END"]["alternative_poses"]:
                try:
                    view = station_geometry(cfg, field, "END", view=candidate)[2]
                except ValueError as exc:
                    log("station_view_skipped", station="END", view=candidate, reason=str(exc))
                    continue
                if view not in end_views:
                    end_views.append(view)
            legs = []
            distance, order, first_end = delivery_plan(field, letters, args.fixed_order, end_views,
                                                       start_view=start_view, cfg=cfg, legs=legs)
            end_views = [first_end]+[p for p in end_views if p != first_end]
            log("plan", order=order, slots={k:drop_index(field,k,order)+1 for k in order},
                nominal_m=round(distance,3), start_view=start_view, end_view=first_end, simulated=simulate,
                lidar_enabled=None if args.mode=="plan" else not args.no_lidar)
            try:
                from rack_navigation import NavigationMap
                navigation = NavigationMap(directory, field, cfg["field"]["start_zone_m"])
                navigation.write(order, legs, live=args.mode=="run")
                if args.mode == "run":
                    log.live_map = navigation
                    if args.web:
                        server = navigation.serve()
            except (ModuleNotFoundError, FileNotFoundError) as exc:
                if args.mode == "plan":
                    raise
                print(f"导航网页缺少文件：{exc}。请将 rack_navigation.py 和 rack_navigation.html 放入 exmaple/", flush=True)
            if args.mode == "plan":
                return 0
        if simulate:
            robot = SimRobot(cfg, log)
            vision = SimVision(field, cfg, robot, log)
        else:
            import rclpy
            from rclpy.signals import SignalHandlerOptions
            rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
            node = rclpy.create_node("rack_mission" if args.mode=="run" else "rack_camera_check")
            robot = Robot(cfg, log, node, require_lidar=not args.no_lidar) if args.mode=="run" else None
            vision = Vision(cfg, log, node, robot or CameraWait(node), directory)
        if args.mode in ("inspect","calibrate-dock"):
            target = args.target.upper() if "_" not in args.target else args.target
            if re.fullmatch(r"[A-D]", target):
                target = "RACK" + target
            if not re.fullmatch(r"START|END|RACK(?:[A-D](?:_[a-zA-Z0-9]{4})?)?", target):
                raise ValueError("目标码文无效")
            if not math.isfinite(args.timeout) or args.timeout <= 0:
                raise ValueError("--timeout 须为正的有限数")
            if args.mode == "calibrate-dock" and (not target.startswith("RACK")
                    or not math.isfinite(args.remaining_m) or args.remaining_m < 0):
                raise ValueError("对接标定需要货架码和非负的实测剩余距离")
            sample = vision.observe(target, args.timeout, metric=args.mode=="calibrate-dock" or args.metric)
            if args.mode == "inspect" and target in ("START", "END"):
                color_name = "blue" if target == "START" else "orange"
                check, marked = station_color(sample["_image"], sample["corners"], cfg["stations"][target], color_name)
                sample.update(post_color_check=check, _image=marked)
            vision.evidence(sample)
            if args.mode == "calibrate-dock":
                offset = [round(sample["x"]-args.remaining_m, 5), round(sample["y"], 5)]
                rack = sample["text"][4]
                if args.save_shared:
                    patch = {"task": {"tag_at_pickup_m": offset}}
                else:
                    patch = {"task": {"rack_tag_at_pickup_m": {rack: offset}}}
                fragment = directory/"dock_offset.json"
                fragment.write_text(json.dumps(patch, indent=2), encoding="utf-8")
                if args.save_shared:
                    save_shared_dock(args.config, offset, cfg)
                log("calibration", text=sample["text"], merge_into_config=patch,
                    result=str(args.config if args.save_shared else fragment),
                    overrides=sorted(cfg["task"]["rack_tag_at_pickup_m"]) if args.save_shared else [])
            else:
                log("inspect", **{k:v for k,v in sample.items() if not k.startswith("_")})
        else:
            mission = Mission(cfg, field, robot, vision, log)
            mission.run(order, end_views)
        return 0
    except (KeyboardInterrupt, Exception) as exc:
        log("failed", stage=mission.stage if mission else args.mode, error_type=type(exc).__name__,
            reason=str(exc) or type(exc).__name__,
            delivered=mission.delivered if mission else [], carrying=bool(robot and robot.carrying))
        return 130 if isinstance(exc, KeyboardInterrupt) else 1
    finally:
        try:
            if robot is not None:
                robot.stop()
        finally:
            if server is not None:
                server.shutdown()
                server.server_close()
            if node is not None:
                node.destroy_node()
                rclpy.try_shutdown()
            log.stream.close()
            if mission is not None:
                log.map_svg(field)


def interrupt_mission(_signum, _frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt_mission)
    if hasattr(signal, "SIGHUP"):
        signal.signal(signal.SIGHUP, interrupt_mission)
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(str(error)) from None

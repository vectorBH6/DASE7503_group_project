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
import os
import re
import select
import signal
import sys
import tempfile
import time
from collections.abc import Mapping
from pathlib import Path
from statistics import median

# Keep the camera helpers available to calibration tools importing rack_mission.
from rack_qr_scan import (DEFAULT_VISION, POST_STRAFE_HEADING_RACKS, Vision, VisionCalibrationError, VisionTimeout, observe_target,
                          decode_finders, pixel_dock_for, pixel_handoff_moves, rack_front_gap,
                          rotated, scan_and_approach, station_metric_enabled, validate_scan_view)


CHASSIS_MAX_YAW_RAD_S = 3.14
TRANSIT_TOLERANCE_M = 0.020
PRECISION_TOLERANCE_M = 0.012
DIAGONAL_SLOPE_LIMIT = math.tan(math.radians(20))


def shallow_translation(dx, dy):
    """Limit a diagonal to 20° from the nearer longitudinal or lateral axis."""
    minor, major = sorted((abs(dx), abs(dy)))
    return minor <= major * DIAGONAL_SLOPE_LIMIT + 1e-9


def check_move(dx, dy, dyaw, *, docking, turnaround):
    if not all(math.isfinite(v) for v in (dx, dy, dyaw)):
        raise ValueError("底盘动作含非有限数")
    if docking and (dy or dyaw):
        raise ValueError("对接仅允许纵向直线运动")
    if turnaround:
        if not dyaw or not (dx or dy):
            raise ValueError("移动掉头须同时指定平移和转角")
    elif dyaw and (dx or dy):
        raise ValueError("平移时转向须使用已检查通道的移动掉头动作")
    elif not shallow_translation(dx, dy):
        raise ValueError("普通斜移相对最近行驶轴不能超过 20°")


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
    "b_pass_c_left_offset_m": 0.08,
    "fixed_posts_m": {"START": [0.52, 1.34, 0.065, 0.065],
                      "END": [2.26, 1.64, 0.065, 0.065]},  # x,y,half-length,half-width
    "post_uncertainty_m": 0.025,
    "start_post_extra_clearance_m": 0.03,
    "rack_staging_m": {"A": None, "B": None, "C": None, "D": None},
    "drop_staging_m": 0.26,
    "drop_withdrawal_extra_m": 0.08,
    "rack_depth_m": 0.15,
    "rack_width_m": 0.37,
    "rack_yaw_rad": {"A": 0, "B": 0, "C": 0, "D": 0},
    "entry_yaw_rad": {"A": 0, "B": 0, "C": 0, "D": math.pi},
    "d_pickup_turn_trim_deg": 3.0,
    # Centre of engaged rack relative to robot centre in body axes [forward, left].
    "lift_center_offset_m": [0.0, 0.0],
    "staging_distance_m": 0.30,  # additional travel from staging to engagement
    "robot_radius_m": 0.163,    # circumscribed radius of the 23 cm square chassis
    "loaded_radius_m": 0.218,   # centred 23 × 37 cm combined footprint
    "tracking_margin_m": 0.030,  # extra clearance on every segment for positioning error
    "corner_margin_m": 0.02,     # room beyond inflated corners at direction changes
    "drop_centers_m": [[2.75, 1.19], [2.75, 0.72], [2.46, 1.19], [2.46, 0.72]],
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


class NoRouteError(ValueError):
    """The current start and goal have no traversable map route."""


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
        trim = data["d_pickup_turn_trim_deg"]
        if type(trim) not in (int, float) or not 0 <= trim < 90:
            raise ValueError("field.d_pickup_turn_trim_deg 须为 0 到 90 度之间的小角度（不含 90 度）")
        self.d_pickup_trim = math.radians(trim)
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
        self.b_pass_c_left = float(data["b_pass_c_left_offset_m"])
        if not math.isfinite(self.b_pass_c_left) or self.b_pass_c_left < 0:
            raise ValueError("B 载货经过 C 时的向左偏移须为非负有限数值")
        self.posts = {k: _field_vector(v, 4, k) for k, v in data["fixed_posts_m"].items()}
        if set(self.posts) != {"START", "END"}:
            raise ValueError("须配置 START 和 END 两个实体柱")
        for key, (x, y, hx, hy) in self.posts.items():
            if min(hx, hy) <= 0 or not (hx <= x <= self.size[0]-hx and hy <= y <= self.size[1]-hy):
                raise ValueError(f"{key} 实体柱尺寸或位置无效")
        self.rack_staging = {k: float(v) for k, v in data["rack_staging_m"].items() if v is not None}
        self.scan_poses = {}
        self.scan_transfers = {}
        self.end_turn_pose = None
        self.drop_staging = float(data["drop_staging_m"])
        withdrawal_extra = float(data["drop_withdrawal_extra_m"])
        if not math.isfinite(withdrawal_extra) or withdrawal_extra < 0:
            raise ValueError("退叉附加距离须为非负有限数值")
        self.drop_withdrawal = self.drop_staging + withdrawal_extra
        self.post_uncertainty = float(data["post_uncertainty_m"])
        self.start_post_extra = float(data["start_post_extra_clearance_m"])
        if not math.isfinite(self.start_post_extra) or self.start_post_extra < 0:
            raise ValueError("START 木桩附加净空须为非负的有限数")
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

    def has_pickup_turn(self, letter):
        return letter == "D" and abs(abs(wrap(self.entry_yaws[letter]-self.start[2]))-math.pi) <= 1e-7

    def pickup_yaw(self, letter):
        """IMU fork heading; surveyed rack and tag coordinates stay on their map axis."""
        entry = self.entry_yaws[letter]
        if self.d_pickup_trim and self.has_pickup_turn(letter):
            return wrap(entry + self.d_pickup_trim)
        return entry

    def fork_pose(self, letter):
        return (*self.pickup(letter)[:2], self.pickup_yaw(letter))

    def approach(self, letter):
        if letter in self.scan_poses:
            return self.scan_poses[letter]
        return _field_shift(self.fork_pose(letter), -self.rack_staging.get(letter, self.staging))

    def drop(self, index):
        return self._engaged_pose(self.drop_slots[index], self.drop_yaw)

    def drop_approach(self, index):
        return _field_shift(self.drop(index), -self.drop_staging)

    def dropped_obstacle(self, letter, index, chassis_pose=None, *, confirm_override=None):
        """Check the whole oriented rack at the planned or measured release pose."""
        cx, cy, heading = self.drop(index) if chassis_pose is None else chassis_pose
        ox, oy = rotated(*self.lift_offset, heading)
        x, y = cx + ox, cy + oy
        yaw = heading + self.rack_yaws[letter] - self.entry_yaws[letter]
        dx = abs(math.cos(yaw)) * self.half_depth + abs(math.sin(yaw)) * self.half_width
        dy = abs(math.sin(yaw)) * self.half_depth + abs(math.cos(yaw)) * self.half_width
        xmin, xmax, ymin, ymax = self.destination
        if x - dx < xmin or x + dx > xmax or y - dy < ymin or y + dy > ymax:
            reason = f"货架 {letter} 在卸货点 {index + 1} 将超出卸货区"
            if confirm_override is None:
                raise ValueError(reason)
            confirm_override(reason, f"在当前位置降下 {letter} 架，记录实测放架位置")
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
        for name, (x, y, hx, hy) in self.posts.items():
            margin = radius + self.post_uncertainty + (self.start_post_extra if name == "START" else 0.)
            boxes.append((x, y, 1.0, 0.0, hx+margin, hy+margin))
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

    def rotation_clear(self, pose, obstacles, carrying=False, *, extra_m=0.):
        radius = (self.loaded_radius if carrying else self.radius) + self.tracking_margin + extra_m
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

    def segment_clear(self, a, b, obstacles, carrying=False, ignore=None, yaw=0., *, extra_m=0.):
        return self._travel_clear(tuple(a[:2]), tuple(b[:2]),
                                  self._travel_boxes(obstacles, carrying, yaw, ignore, extra_m=extra_m))

    def insertion_clear(self, a, b, obstacles, target, carrying=False, yaw=None):
        if yaw is None:
            yaw = b[2] if len(b)>2 else (a[2] if len(a)>2 else 0.)
        return self.segment_clear(a, b, obstacles, carrying, target, yaw)

    def withdrawal_clear(self, start, end, obstacles, released):
        # Start underneath the released rack, finish outside its footprint.
        return (self.insertion_clear(start, end, obstacles, released, yaw=start[2])
                and self.segment_clear(end, end, obstacles, yaw=start[2]))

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
            raise NoRouteError(f"起点或终点与货架、木桩或墙体的净空不足：{start} → {goal}")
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
        raise NoRouteError(f"没有满足车身净空的 X/Y 平移路径：{start} → {goal}")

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

    def _transit_path(self, start, goal, geometry):
        """Shorten an open corner using a shallow, swept-clear translation."""
        def clear_leg(a, b):
            return (shallow_translation(b[0]-a[0], b[1]-a[1])
                    and self._travel_clear(a, b, geometry))

        if start == goal:
            return []
        if clear_leg(start, goal):
            return [goal]
        path = self._clear_path(start, goal, geometry)
        # Bypassing a grid bend is valid only when the entire replacement
        # segment clears the same swept footprint used to plan the detour.
        compact, anchor = [], start
        while path:
            last = next(i for i in reversed(range(len(path))) if clear_leg(anchor, path[i]))
            anchor = path[last]
            compact.append(anchor)
            path = path[last+1:]
        path = compact
        if len(path) != 2:
            return path
        best_length = route_length(start, path)
        for elbow in ((start[0], goal[1]), (goal[0], start[1])):
            for end in (start, goal):
                for fraction in (.875, .75, .625, .50, .375, .25, .125):
                    corner = tuple(v + fraction*(w-v) for v, w in zip(elbow, end))
                    length = math.dist(start, corner) + math.dist(corner, goal)
                    if length < best_length and clear_leg(start, corner) and clear_leg(corner, goal):
                        path, best_length = [corner, goal], length
        return path

    def route(self, start_xy, goal_xy, obstacles, carrying=False, heading=0.0, rack=None):
        """Select a swept-clear transit path for the current footprint and map."""
        start = _field_vector(start_xy[:2], 2, "起点")
        goal = _field_vector(goal_xy[:2], 2, "终点")
        if not math.isfinite(heading):
            raise ValueError("行驶航向须为有限数")
        if rack is not None and rack not in self.racks:
            raise ValueError(f"未知货架编号：{rack}")
        geometry = self._travel_boxes(obstacles, carrying, heading)
        c_center = self.racks.get("C")
        if (carrying and rack == "B" and self.b_pass_c_left and c_center is not None
                and c_center == tuple(obstacles.get("C", ())[:2]) and start[0] < c_center[0] < goal[0]):
            # Hold the passing lane until the complete load has cleared C.
            # +field Y is left looking from START toward the drop slots.
            cs, sn = abs(math.cos(self.rack_yaws["C"])), abs(math.sin(self.rack_yaws["C"]))
            c_half_x = cs*self.half_depth + sn*self.half_width
            c_half_y = sn*self.half_depth + cs*self.half_width
            loaded_x, loaded_y = geometry[0]  # includes tracking margin
            flank = c_half_x + loaded_x + self.corner_margin
            lane_y = max(goal[1], c_center[1] + c_half_y + loaded_y) + self.b_pass_c_left
            before_c = (max(start[0], c_center[0] - flank), lane_y)
            # Wait until the forward clearance also covers the 8 cm allowance
            # before leaving the passing lane and sliding back towards C.
            past_c = (min(goal[0], c_center[0] + flank + self.b_pass_c_left), lane_y)
            if not self._travel_clear(before_c, past_c, geometry):
                raise NoRouteError("B 架载货绕过 C 架的左侧通道净空不足")
            # After clearing C, regain the unload line during the trip to slot 2.
            approach = [*self._clear_path(start, before_c, geometry), past_c]
            if (shallow_translation(goal[0]-past_c[0], goal[1]-past_c[1])
                    and self._travel_clear(past_c, goal, geometry)):
                return self._compress(start, [*approach, goal])
            back_on_line = (past_c[0], goal[1])
            if (self._travel_clear(past_c, back_on_line, geometry)
                    and self._travel_clear(back_on_line, goal, geometry)):
                return self._compress(start, [*approach, back_on_line, goal])
            return self._compress(start, [*approach, *self._clear_path(past_c, goal, geometry)])
        if carrying and rack in ("A", "C", "D"):
            # Clear END on the pickup side before transporting A. A diagonal
            # skimming END can split into two consecutive strafes on the robot.
            # C advances along its unload line; D reverses along its turning lane.
            aligned = (start[0], goal[1])
            if self._travel_clear(start, aligned, geometry) and self._travel_clear(aligned, goal, geometry):
                return self._compress(start, (aligned, goal))
            if rack != "A":
                return self._clear_path(start, goal, geometry)
        if carrying:
            return self._transit_path(start, goal, geometry)
        # A clear shallow approach can bypass the two stops at the centre aisle.
        # Reserve extra room for actual yaw and the position tolerance at a bend.
        roomy = self._travel_boxes(obstacles, False, heading, extra_m=self.corner_margin)
        try:
            return self._transit_path(start, goal, roomy)
        except NoRouteError:
            return self._transit_path(start, goal, geometry)


# Example envelope and mount dimensions, all measured from the chassis centre.
DEFAULT_ROBOT = {
    "imu_heading": True, "imu_max_disagreement_deg": 20.0,
    "laser_topic": "/scan", "laser_x_m": 0.0, "laser_y_m": 0.0, "laser_yaw_deg": 0.0,
    "laser_timeout_s": 0.5, "status_timeout_s": 1.0, "laser_max_gap_deg": 30.0,
    "half_length_m": 0.115, "half_width_m": 0.115,
    "loaded_half_length_m": 0.115, "loaded_half_width_m": 0.185,
    "loaded_echo_boxes_m": [],  # measured payload returns [xmin, xmax, ymin, ymax] in body frame
    "clearance_m": 0.025, "linear_mps": 0.34, "angular_deg_s": 50.0,
    "turnaround_deg_s": 65.0,
    "precision_mps": 0.16, "dock_mps": 0.18, "dock_max_m": 0.45,
    "withdrawal_mps": 0.22, "loaded_turn_mps": 0.22,
    "translation_scale_x": 1.05, "translation_scale_y": 1.1,  # encoder metres per floor metre in body axes
    "dock_half_width_m": 0.065, "dock_tolerance_m": 0.025,
    "servo_id": 2, "up_angle_deg": 0, "down_angle_deg": 145,
    "servo_deg_s": 90.0, "servo_raise_speed_scale": 1.2, "servo_settle_s": 0.20,
}


def servo_speed(settings, up):
    speed = settings["servo_deg_s"]
    if up:
        speed *= settings["servo_raise_speed_scale"]
    return max(1., min(speed, 180.))  # ESP32 smooth-motion command limits, degrees/s.


def move_limits(settings, *, docking, precision, turnaround, carrying, withdrawal=False):
    if docking:
        linear = settings["dock_mps"]
    elif turnaround and carrying:
        linear = min(settings["loaded_turn_mps"], settings["linear_mps"])
    elif withdrawal:
        linear = min(settings["withdrawal_mps"], settings["linear_mps"])
    elif precision:
        linear = settings["precision_mps"]
    else:
        linear = settings["linear_mps"]
    angular = settings["turnaround_deg_s" if turnaround and not carrying else "angular_deg_s"]
    return linear, math.radians(angular)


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
            and max(settings["dock_mps"], settings["precision_mps"]) <= settings["linear_mps"] <= 1.0
            and max(settings["withdrawal_mps"], settings["loaded_turn_mps"]) <= 1.0
            and math.radians(settings["angular_deg_s"]) <= CHASSIS_MAX_YAW_RAD_S
            and math.radians(settings["turnaround_deg_s"]) <= CHASSIS_MAX_YAW_RAD_S
            and settings["laser_max_gap_deg"] <= 90
            and settings["half_width_m"] <= settings["loaded_half_width_m"]
            and settings["half_length_m"] <= settings["loaded_half_length_m"]
            and settings["dock_half_width_m"] < settings["half_width_m"]
            and settings["dock_tolerance_m"] < settings["half_length_m"]):
        raise ValueError("请检查底盘限速、激光覆盖角以及车身与对接尺寸")


class StoppedTranslationTimeout(RuntimeError):
    """A terminal translation report with a measured, stopped chassis pose."""
    def __init__(self, message, request_id, position_error_m, yaw_error_rad):
        super().__init__(message)
        self.request_id = request_id
        self.position_error_m = position_error_m
        self.yaw_error_rad = yaw_error_rad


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
        self.carrying = False
        self._owned, self._last_id = None, 0
        self._parked_timeout_id = None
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
        timeout = self.cfg["status_timeout_s"]
        if status is None or now - self.status_at >= timeout:
            age = now - self.status_at if status is not None else None
            # This single-threaded node may spend a second planning, writing a
            # replay or decoding a QR while parked. A depth-one subscription
            # can hold one old frame; require a second report from the same
            # stopped action before relying on odometry or sending another goal.
            refreshed = 0
            if (self._owned is None and status is not None
                    and (status.action_state in (status.ACTION_IDLE, status.ACTION_SUCCEEDED)
                         or (status.action_state == status.ACTION_TIMED_OUT
                             and status.last_command_id == status.action_id == self._parked_timeout_id))
                    and not status.fault and not status.emergency_stopped
                    and math.hypot(status.vx_mps, status.vy_mps) <= 0.012
                    and abs(status.wz_rad_s) <= 0.06):
                previous = status
                deadline = now + timeout
                while refreshed < 2 and time.monotonic() < deadline:
                    self._spin(min(0.04, max(0., deadline - time.monotonic())))
                    if self.status is previous:
                        continue
                    previous = self.status
                    if previous.fault or previous.emergency_stopped:
                        raise RuntimeError(f"底盘急停或故障，fault={previous.fault}")
                    if (previous.last_command_id != status.last_command_id
                            or previous.action_id != status.action_id
                            or previous.action_state != status.action_state
                            or math.hypot(previous.vx_mps, previous.vy_mps) > 0.012
                            or abs(previous.wz_rad_s) > 0.06):
                        raise RuntimeError("底盘反馈恢复时动作或停车状态已改变，请重新定位")
                    refreshed += 1
            if refreshed < 2:
                age_text = "尚未收到首帧" if age is None else f"检查时已有 {age:.2f} s 未收到反馈"
                states = {0: "空闲", 1: "运行中", 2: "已完成", 3: "已取消", 4: "超时", 5: "故障"}
                last = (f"最近动作 {status.action_id} {states.get(status.action_state, status.action_state)}"
                        if status is not None else "无动作记录")
                self.log("chassis_status_timeout", age_s=age, pending_request=self._owned,
                         last_action_id=status.action_id if status is not None else None,
                         last_action_state=status.action_state if status is not None else None,
                         new_reports=refreshed)
                raise RuntimeError(f"底盘状态超时（{age_text}，{last}），请检查 ESP32 串口和 mission_runs/agent.log")
            self.log("chassis_status_resumed", gap_s=age, action_id=status.action_id)
            now, status = time.monotonic(), self.status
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
            self.poll(0.04)
            if time.monotonic() >= end:
                raise RuntimeError("未发现 /chassis/imu_heading 服务")
        while True:
            s = self.status
            while math.hypot(s.vx_mps, s.vy_mps) > 0.012 or abs(s.wz_rad_s) > 0.06:
                self.poll(0.02)
                s = self.status
                if time.monotonic() >= end:
                    raise RuntimeError("采集 IMU 航向时底盘未停稳")
            if s.action_state == s.ACTION_RUNNING:
                raise RuntimeError("采集 IMU 航向时底盘动作仍在运行")
            sent = time.monotonic()
            future = self.imu_service.call_async(self.imu_request(data=enabled))
            try:
                while not future.done():
                    self.poll(0.01)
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
        self.field_anchor_xy = tuple(self.start[:2])
        self.imu_epoch, self.imu_gyro = epoch, gyro
        self.imu_map_yaw, self.imu_odom_yaw = self.start[2], s.yaw_rad
        self.imu_sample_at = time.monotonic()
        self.log("heading_anchor", enabled=self.cfg["imu_heading"], epoch=epoch,
                 gyro_rad=gyro, map_yaw_rad=self.imu_map_yaw, odom_yaw_rad=s.yaw_rad)

    def _body_floor_travel(self, status, anchor):
        """Convert encoder displacement since the anchor to body-frame floor metres."""
        x, y, encoder_yaw = anchor
        wheel_forward, wheel_left = rotated(status.x_m - x, status.y_m - y, -encoder_yaw)
        return wheel_forward / self.cfg["translation_scale_x"], wheel_left / self.cfg["translation_scale_y"]

    def _field_xy(self, status):
        forward, left = self._body_floor_travel(status, self.anchor)
        dx, dy = rotated(forward, left, self.imu_map_yaw)
        return self.field_anchor_xy[0] + dx, self.field_anchor_xy[1] + dy

    def _finish_odom_segment(self, status, field_yaw):
        # Use the old axes for the completed segment before anchoring the next.
        self.field_anchor_xy = self._field_xy(status)
        self.anchor = status.x_m, status.y_m, status.yaw_rad
        self.imu_map_yaw, self.imu_odom_yaw = field_yaw, status.yaw_rad

    def sync_heading(self, force=False):
        """Return gyro-referenced field yaw while stopped; reuse consecutive reads at one stop."""
        self._health()
        if self.anchor is None:
            raise RuntimeError("尚未在起点建立航向基准")
        if not self.cfg["imu_heading"]:
            status = self.status
            field_yaw = self.imu_map_yaw + (status.yaw_rad - self.imu_odom_yaw)
            self._finish_odom_segment(status, field_yaw)
            return field_yaw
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
        status = self.status  # The IMU service wait can also receive newer odometry.
        odom = status.yaw_rad
        odom_delta, gyro_delta = odom - self.imu_odom_yaw, gyro - self.imu_gyro
        # Production firmware exports continuous gyro yaw. Accept signed-angle
        # firmware at its ±180° boundary while preserving commanded turn direction.
        if (abs(self.imu_gyro) <= math.pi and abs(gyro) <= math.pi and abs(gyro_delta) >= math.pi):
            gyro_delta = min((gyro_delta, gyro_delta - math.tau, gyro_delta + math.tau),
                             key=lambda change: abs(change - odom_delta))
        # Allow a full-rate turn plus message latency and gyro quantization.
        elapsed = time.monotonic() - self.imu_sample_at
        if abs(gyro_delta) > CHASSIS_MAX_YAW_RAD_S * (elapsed + 0.1) + math.radians(2):
            raise RuntimeError("IMU 航向在两次测量间发生不合理跳变")
        disagreement = gyro_delta - odom_delta
        if abs(disagreement) > math.radians(self.cfg["imu_max_disagreement_deg"]):
            raise RuntimeError(f"IMU 与本段里程计航向变化相差 {math.degrees(disagreement):+.1f}°，请核对定位")
        self._finish_odom_segment(status, self.imu_map_yaw + gyro_delta)
        self.imu_gyro = gyro
        self.imu_sample_at = time.monotonic()
        self.log("imu_heading", epoch=epoch, gyro_rad=gyro, map_yaw_rad=self.imu_map_yaw,
                 odom_yaw_rad=odom, discrepancy_rad=disagreement)
        return self.imu_map_yaw

    def pose(self):
        self._health()
        if self.anchor is None:
            raise RuntimeError("尚未在起点建立坐标基准")
        if self._owned is None:
            heading = self.sync_heading()
        else:
            # Moving status at 10 Hz propagates the last stopped heading.
            heading = self.imu_map_yaw + self.status.yaw_rad - self.imu_odom_yaw
        x, y = self._field_xy(self.status)
        return x, y, heading

    def poll(self, timeout):
        """Process the next ROS callback, then check chassis health."""
        # A queued callback would otherwise overwrite status_at and hide a gap
        # during which this node had no opportunity to supervise the chassis.
        if self.status is not None and time.monotonic() - self.status_at >= self.cfg["status_timeout_s"]:
            self._health()
        self._spin(timeout)
        self._health()

    def wait(self, seconds):
        if not math.isfinite(seconds) or seconds < 0:
            raise ValueError("等待时间无效")
        end = time.monotonic() + seconds
        while True:
            self.poll(max(0, min(0.04, end - time.monotonic())))
            if time.monotonic() >= end:
                return

    def stationary_scan(self):
        if not self.require_lidar:
            raise RuntimeError("无雷达模式下无法采集激光扫描")
        stopped_at = time.monotonic()
        while time.monotonic() - stopped_at < self.cfg["laser_timeout_s"] + 0.2:
            self.poll(0.02)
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
        yaw0 = start[2]
        forward, left = self._body_floor_travel(s, start)
        wx, wy = rotated(dx-forward, dy-left, yaw0)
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

    def move(self, dx, dy, dyaw, *, docking=False, precision=False, turnaround=False, verify_heading=False, withdrawal=False):
        check_move(dx, dy, dyaw, docking=docking, turnaround=turnaround)
        self.wait(0)
        if not any((dx, dy, dyaw)):
            return
        self.sync_heading()
        s, c = self.status, self.cfg
        if self._owned is not None:
            raise RuntimeError("上一步底盘动作尚未结束")
        start = s.x_m, s.y_m, s.yaw_rad
        wheel_dx = dx * c["translation_scale_x"]
        wheel_dy = dy * c["translation_scale_y"]
        speed, angular = move_limits(c, docking=docking, precision=precision, turnaround=turnaround,
                                     carrying=self.carrying, withdrawal=withdrawal)
        self._guard(dx, dy, dyaw, start, speed, docking)
        request = max(self._last_id, s.last_command_id, s.action_id) + 1
        if request > 0xFFFFFFFF:
            raise RuntimeError("底盘请求号已用尽，需要重启 ESP32")
        timeout = 8 + max(math.hypot(wheel_dx, wheel_dy) / speed, abs(dyaw) / angular)
        msg = self.move_type(request_id=request, dx_m=float(wheel_dx), dy_m=float(wheel_dy),
                             dyaw_rad=float(dyaw), max_linear_speed_mps=float(speed),
                             max_angular_speed_rad_s=angular, timeout_ms=int(timeout * 1000))
        self._owned = self._last_id = request
        self._parked_timeout_id = None
        try:
            self.move_pub.publish(msg)
            self.log("move_sent", request_id=request, dx_m=wheel_dx, dy_m=wheel_dy,
                     target_forward_m=dx, target_left_m=dy, dyaw_rad=dyaw,
                     docking=docking, carrying=self.carrying, pose=list(self.pose()),
                     max_linear_mps=speed, max_angular_rad_s=angular, timeout_ms=msg.timeout_ms)
            began, accepted, next_sample = time.monotonic(), False, 0.0
            while True:
                self.poll(0.02)
                s = self.status
                if s.last_command_id == request and s.last_command_result == s.COMMAND_REJECTED:
                    self._owned = None
                    raise RuntimeError(f"底盘拒绝动作 {request}，错误码 {s.last_command_error}")
                if s.last_command_id == request and s.last_command_result == s.COMMAND_ACCEPTED:
                    accepted = True
                if s.last_command_id > request:
                    raise RuntimeError("其他客户端在任务中发出了底盘动作")
                if accepted and s.action_id == request:
                    if time.monotonic() >= next_sample or s.action_state != s.ACTION_RUNNING:
                        status_pose = self.pose()
                        self.log("odometry", request_id=request, action_state=s.action_state,
                                 pose=list(status_pose), carrying=self.carrying,
                                 yaw_source="gyro_anchor_and_onboard_delta" if c["imu_heading"] else "encoder",
                                 remaining_x_m=s.remaining_x_m, remaining_y_m=s.remaining_y_m,
                                 remaining_yaw_rad=s.remaining_yaw_rad, vx_mps=s.vx_mps,
                                 vy_mps=s.vy_mps, wz_rad_s=s.wz_rad_s)
                        next_sample = time.monotonic() + 0.5
                    if s.action_state == s.ACTION_SUCCEEDED:
                        self._owned = None
                        if docking:
                            # This receipt already includes the stopped position and the
                            # onboard heading for the insertion. Check the fork endpoint
                            # now; recheck absolute IMU heading during the lift.
                            self.log("move_done", request_id=request, pose=list(status_pose))
                            return status_pose
                        # Read the stopped gyro after turns and rack offsets that
                        # need an independent heading check before insertion.
                        self.sync_heading(force=verify_heading or dyaw != 0.)
                        self.log("move_done", request_id=request, pose=list(self.pose()))
                        return
                    if s.action_state in (s.ACTION_CANCELLED, s.ACTION_FAULT, s.ACTION_TIMED_OUT):
                        self._owned = None
                        if s.action_state == s.ACTION_TIMED_OUT:
                            reason = f"执行超时（限时 {msg.timeout_ms / 1000:.1f} s）"
                        else:
                            reason = "已取消" if s.action_state == s.ACTION_CANCELLED else "故障"
                        remaining_mm = 1000 * math.hypot(s.remaining_x_m, s.remaining_y_m)
                        message = (f"ESP32 动作 {request} {reason}，底盘里程计距目标 "
                                   f"{remaining_mm:.1f} mm，航向余差 {math.degrees(s.remaining_yaw_rad):+.1f}°")
                        if (s.action_state == s.ACTION_TIMED_OUT and dyaw == 0.
                                and s.last_command_id == request and s.last_command_result == s.COMMAND_ACCEPTED
                                and time.monotonic() - self.status_at < c["status_timeout_s"]
                                and not s.fault and not s.emergency_stopped
                                and math.hypot(s.vx_mps, s.vy_mps) <= 0.012 and abs(s.wz_rad_s) <= 0.06
                                and math.isfinite(remaining_mm) and math.isfinite(s.remaining_yaw_rad)):
                            forward, left = self._body_floor_travel(s, start)
                            error_m = math.hypot(dx-forward, dy-left)
                            if math.isfinite(error_m):
                                self._parked_timeout_id = request
                                raise StoppedTranslationTimeout(message, request, error_m, s.remaining_yaw_rad)
                        raise RuntimeError(message)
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
        speed = servo_speed(c, up)
        msg = self.servo_type(request_id=self._servo_id, servo_id=c["servo_id"],
                              angle_deg=angle, speed_deg_s=speed)
        self.servo_pub.publish(msg)
        end = time.monotonic() + 3
        while self._servo_reply is None:
            self.poll(0.02)
            if time.monotonic() >= end and self._servo_reply is None:
                raise RuntimeError("未收到举升舵机回执")
        if not self._servo_reply.accepted or self._servo_reply.angle_deg != angle:
            raise RuntimeError(f"举升舵机目标未确认，错误码 {self._servo_reply.error_code}")
        travel = (max(angle, 180 - angle) if self._last_angle is None else abs(self._last_angle - angle))
        settle = travel / speed + speed / 180.0 + c["servo_settle_s"]
        ready_at = time.monotonic() + settle
        # An accepted sweep may continue if communication fails. Until it
        # finishes, its angle is unknown and a raising fork may carry the load.
        self._last_angle = None
        self.carrying = self.carrying or bool(up)
        self.log("servo_accepted", servo_id=c["servo_id"], angle_deg=angle, speed_deg_s=speed, wait_s=settle)
        if up:
            self.sync_heading(force=True)
        self.wait(max(0., ready_at - time.monotonic()))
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
        "map_tolerance_m": 0.07, "height_tolerance_m": 0.05,
        "view_tolerance_m": 0.06, "view_yaw_tolerance_deg": 8.0,
    } for name in ("START", "END")
}

START_SCAN_TURN = math.radians(50)
END_SCAN_TURN = math.radians(45)
# Chassis position at the surveyed END view relative to the centre of its post.
END_VIEW_OFFSET_M = (-0.35, -0.215)


def station_face_normal(field, name):
    # Use the same physical face for every view of this post, including test runs.
    if name == "END":
        return (0., -1.)  # The printed face points towards decreasing field Y.
    x, y, hx, hy = field.posts[name]
    dx, dy = field.start[0]-x, field.start[1]-y
    return ((math.copysign(1., dx), 0.) if abs(dx)/hx > abs(dy)/hy
            else (0., math.copysign(1., dy)))


def station_tag_point(cfg, field, name):
    """Fixed field XYZ of a surveyed tag, or an estimate at the centre of the facing side."""
    x, y, hx, hy = field.posts[name]
    offset = cfg["stations"][name]["tag_offset_m"]
    if offset is not None:
        dx, dy, height = _field_vector(offset, 3, f"stations.{name}.tag_offset_m")
        return x+dx, y+dy, height
    nx, ny = station_face_normal(field, name)
    return x+hx*nx, y+hy*ny, planning_camera_mount(cfg)["height_m"]


def station_lens_position(mount, view):
    dx, dy = rotated(mount["forward_m"], mount["left_m"], view[2])
    return view[0]+dx, view[1]+dy, mount["height_m"]


def planning_camera_intrinsics(cfg):
    return cfg["vision"]["intrinsics"] or dict(width=640, height=480, fx=416., fy=416.,
                                                cx=320., cy=240., distortion=[])


def body_to_optical(point_body, mount):
    from rack_qr_scan import camera_to_body_rotation
    relative = tuple(value-mount[key] for value,key in zip(point_body, ("forward_m", "left_m", "height_m")))
    return [sum(a*b for a,b in zip(relative, axis)) for axis in zip(*camera_to_body_rotation(mount))]


def project_camera_point(camera, optical):
    x, y, z = optical
    if z <= 0:
        raise VisionTimeout("目标位于镜头后方")
    if any(camera["distortion"]):
        import cv2
        import numpy as np
        matrix = np.array([[camera["fx"], 0., camera["cx"]], [0., camera["fy"], camera["cy"]], [0., 0., 1.]])
        pixel = cv2.projectPoints(np.array([optical], dtype=float), np.zeros(3), np.zeros(3), matrix,
                                  np.array(camera["distortion"], dtype=float))[0]
        return pixel.reshape(2).tolist()
    return camera["cx"] + camera["fx"]*x/z, camera["cy"] + camera["fy"]*y/z


def end_view_at_range(cfg, field, bearing, off_axis=0.):
    mount = planning_camera_mount(cfg)
    x, y, z = station_tag_point(cfg, field, "END")
    distance = cfg["vision"]["qr_scan_distance_m"]
    dz = z - mount["height_m"]
    if abs(dz) >= distance:
        raise ValueError("END 码与镜头的高度差已达到识别距离，请核对标定")
    horizontal = math.sqrt(distance**2 - dz**2)
    yaw = bearing - math.radians(mount["yaw_left_deg"]) + off_axis
    dx, dy = rotated(mount["forward_m"], mount["left_m"], yaw)
    return x-horizontal*math.cos(bearing)-dx, y-horizontal*math.sin(bearing)-dy, yaw


def station_pose(cfg, field, name):
    if name == "START":
        return (*field.start[:2], field.start[2] + START_SCAN_TURN)
    spec = cfg["stations"][name]
    if spec["observe_pose"] is not None:
        return _field_vector(spec["observe_pose"], 3, f"stations.{name}.observe_pose")
    nx, ny = station_face_normal(field, name)
    return end_view_at_range(cfg, field, math.atan2(-ny, -nx))


def station_view_candidates(cfg, field, log):
    """Alternative END observations for partial routes and other unloading lanes."""
    spec = cfg["stations"]["END"]
    configured = ([spec["observe_pose"]] if spec["observe_pose"] is not None else []) + list(spec["alternative_poses"])
    views = []
    for view in configured:
        try:
            views.append(station_geometry(cfg, field, "END", view, frontal=True)[2])
        except ValueError as exc:
            log("station_view_skipped", station="END", view=view, reason=str(exc))
    nx, ny = station_face_normal(field, "END")
    normal = math.atan2(-ny, -nx)
    for bearing_offset in (0, -5, 5, -10, 10, -25, 25, -45, 45):
        for yaw_offset in (0, -10, 10, -20, 20, -30, 30):
            view = end_view_at_range(cfg, field, normal+math.radians(bearing_offset), math.radians(yaw_offset))
            try:
                station_geometry(cfg, field, "END", view)
            except ValueError:
                continue
            if view not in views:
                views.append(view)
    if not views:
        raise ValueError("在设定的镜头识别距离内找不到 END 观察位")
    return views


def station_geometry(cfg, field, name, view=None, *, frontal=False):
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
    for key in ("range_min_m", "range_max_m", "map_tolerance_m", "height_tolerance_m",
                "view_tolerance_m", "view_yaw_tolerance_deg"):
        value = spec[key]
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"stations.{name}.{key} 须为正的有限数")
    if spec["range_min_m"] >= spec["range_max_m"] or spec["view_yaw_tolerance_deg"] > 180:
        raise ValueError(f"stations.{name} 的柱距范围或观察朝向容差无效")
    view = (station_pose(cfg, field, name) if view is None
            else _field_vector(view, 3, f"stations.{name} 观察位姿"))
    mount = planning_camera_mount(cfg)
    tag = station_tag_point(cfg, field, name)
    lens = station_lens_position(mount, view)
    scan_distance = math.dist(lens, tag)
    if abs(scan_distance - cfg["vision"]["qr_scan_distance_m"]) > cfg["vision"]["qr_scan_tolerance_m"] + 1e-8:
        raise ValueError(f"{name} 观察位预计镜头至码中心 {scan_distance*100:.1f} cm，超出识别距离范围")
    if frontal:
        angle = math.atan2(tag[1]-lens[1], tag[0]-lens[0])
        if abs(wrap(view[2]+math.radians(mount["yaw_left_deg"])-angle)) > math.radians(spec["view_yaw_tolerance_deg"]):
            raise ValueError(f"{name} 正面观察位的相机朝向未对准二维码")
    if not spec["range_min_m"] <= math.hypot(view[0]-cx, view[1]-cy) <= spec["range_max_m"]:
        raise ValueError(f"{name} 标定观察位到柱脚中心的水平距离超出配置范围")
    if math.hypot(max(abs(view[0]-cx)-hx, 0), max(abs(view[1]-cy)-hy, 0)) <= field.radius:
        raise ValueError(f"{name} 观察位置距固定柱体不足以容纳车体外廓")
    return tuple(post), target, view


def station_sight_clear(field, name, view, obstacles, *, tag_xy=None, camera_offset=(0., 0.),
                        tag_width=0., camera_yaw=0.):
    """Check sight from the camera to the centre and both edges of the printed code."""
    off_x, off_y = rotated(*camera_offset, view[2])
    origin = view[0]+off_x, view[1]+off_y
    tx, ty = field.posts[name][:2] if tag_xy is None else tag_xy
    dx, dy = tx-origin[0], ty-origin[1]
    distance = math.hypot(dx, dy)
    heading = view[2] + camera_yaw
    if distance <= 0 or dx*math.cos(heading) + dy*math.sin(heading) <= 0:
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
    tx, ty, tz = station_tag_point(cfg, field, name)
    mount = planning_camera_mount(cfg)
    camera = mount["forward_m"], mount["left_m"]
    if cfg["stations"][name]["tag_offset_m"] is None:
        nx, ny = station_face_normal(field, name)
        x, y, _ = station_lens_position(mount, view)
        if nx*(x-tx) + ny*(y-ty) <= 0:
            return False
    side = cfg["vision"]["qr_side_overrides_m"].get(name, cfg["vision"]["qr_side_m"])
    # Allow space for the whole printed code around its projected centre.
    x, y = rotated(tx-view[0], ty-view[1], -view[2])
    optical = body_to_optical((x,y,tz), mount)
    intrinsics = planning_camera_intrinsics(cfg)
    if optical[2] <= 0:
        return False
    for dx in (-side/2, side/2):
        for dy in (-side/2, side/2):
            u, v = project_camera_point(intrinsics, (optical[0]+dx, optical[1]+dy, optical[2]))
            if not (0 <= u < intrinsics["width"] and 0 <= v < intrinsics["height"]):
                return False
    return station_sight_clear(field, name, view, obstacles, tag_xy=(tx,ty), camera_offset=camera,
                               tag_width=side, camera_yaw=math.radians(mount["yaw_left_deg"]))


def _metric_station_check(cfg, field, name, pose, sample, post, target):
    """Check the observed 3-D tag and post against the surveyed fixture."""
    spec = cfg["stations"][name]
    optical = _field_vector(sample["camera_xyz_m"], 3, f"{name} 镜头坐标")
    lens_distance = math.hypot(*optical)
    range_ok = (optical[2] > 0 and abs(lens_distance - cfg["vision"]["qr_scan_distance_m"])
                <= cfg["vision"]["qr_scan_tolerance_m"] + 1e-8)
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
    details = dict(expected_qr_m=target, planned_qr_m=station_tag_point(cfg, field, name),
                   qr_position_source="surveyed" if target is not None else "estimated_post_face",
                   lens_distance_m=lens_distance, measured_qr_m=observed, post_center_m=post[:2],
                   measured_post_m=measured, range_m=range_m, range_interval_m=[near,far],
                   footprint_clearance_m=body_gap, xy_error_m=xy_error, height_error_m=height_error)
    height_ok = (height_error <= spec["height_tolerance_m"] if target is not None
                 else zmin <= z <= zmax)
    if (xy_error > tol or not height_ok or not spec["range_min_m"]-1e-8 <= near <= far <= spec["range_max_m"]+1e-8
            or not range_ok or body_gap <= 0):
        return details, (f"镜头至码中心 {lens_distance*100:.1f} cm，水平误差 {xy_error:.3f} m，"
                         f"高度误差 {height_error:.3f} m，柱心距范围 {near:.3f}～{far:.3f} m")
    return details, None


def observe_station(mission, name, view=None, *, parking_reason=None):
    """Verify the registered post's QR after parking. Issues no chassis commands."""
    cfg, field = mission.cfg, mission.field
    spec = cfg["stations"][name]
    post, target, view = station_geometry(cfg, field, name, view)
    metric = station_metric_enabled(cfg)

    def parking_issues(pose):
        issues = []
        if (math.dist(pose[:2], view[:2]) > spec["view_tolerance_m"] or
                abs(wrap(pose[2] - view[2])) > math.radians(spec["view_yaw_tolerance_deg"])):
            issues.append(f"未到达 {name} 观察位姿")
        if not field.segment_clear(pose, pose, mission.obstacles, yaw=pose[2]):
            issues.append(f"{name} 实际停车点净空不足")
        if metric and not station_visible(cfg, field, name, pose, mission.obstacles):
            issues.append(f"{name} 木桩二维码预计被遮挡")
        return issues

    parked_pose = mission.pose()
    initial = parking_issues(parked_pose)
    if parking_reason:
        initial.insert(0, parking_reason)
    if initial:
        mission.confirm_override("，".join(initial), f"在当前停车位置读取 {name} 二维码")
    while True:
        sample = observe_target(mission, name, metric=metric)
        if metric:
            break
        corners = sample["corners"]
        width, height = sample["width"], sample["height"]
        if len(corners) == 4 and all(0 <= x < width and 0 <= y < height for x, y in corners):
            break
        mission.confirm_retry(f"{name} 木桩二维码四角未完整入画", f"保持停车，重新读取 {name} 二维码")
    pose = mission.pose()
    if pose != parked_pose:
        new_issues = [reason for reason in parking_issues(pose) if reason not in initial]
        if new_issues:
            mission.confirm_override("，".join(new_issues), f"在当前停车位置采用刚读到的 {name} 二维码")
    if metric:
        details, reason = _metric_station_check(cfg, field, name, pose, sample, post, target)
    else:
        # Distances here come only from the map and the stopped chassis pose.
        cx, cy, hx, hy = post
        distance = math.dist(pose[:2], post[:2])
        body_gap = math.hypot(max(abs(pose[0]-cx)-hx, 0.), max(abs(pose[1]-cy)-hy, 0.)) - field.radius
        details = dict(verification="qr_at_map_pose", map_post_distance_m=distance,
                       footprint_clearance_m=body_gap, qr_center_x_fraction=sum(x for x, _ in corners)/(4*width))
        reason = None
    details.update(station=name, pose=pose)
    if reason is not None:
        if "_image" in sample:
            import cv2
            path = mission.vision.run_dir / "diagnostics" / f"{name}_station_{time.time_ns()}.png"
            path.parent.mkdir(parents=True, exist_ok=True)
            if cv2.imwrite(str(path), sample["_image"]):
                details["image"] = str(path)
        mission.log("station_check_failed", reason=reason, **details)
        mission.confirm_override(f"{name} 柱站验证失败：{reason}", f"接受刚读到的 {name} 二维码")
        details["operator_override"] = True
    mission.log("station_verified", **details)
    return dict(sample, station_check=details)

RACK_ORDER = "ABCD"
RACKS_BY_SLOT = "ABDC"  # Slot 1 to 4, independent of pickup order.

DEFAULT_TASK = {
    "qr_timeout_s": 6.0,
    # Observed QR centre in chassis coordinates when correctly under the rack.
    "tag_at_pickup_m": None, "rack_tag_at_pickup_m": {},
    # Ruler gap and remaining fork travel at the reference pose, plus the camera-to-fork strafe.
    "pixel_dock": {"gap_m": 0.2808, "remaining_m": 0.49, "right_m": 0.035},
    "fork_extra_m": 0.01,
    "dock_tolerance_m": 0.012, "max_visual_step_m": 0.10,
    "max_map_correction_m": 0.16, "rack_relocalization_tolerance_m": 0.25, "max_iterations": 8,
    "axis_deadband_deg": 1.8, "axis_max_realign_deg": 6.0,
}


def wrap(yaw):
    return math.atan2(math.sin(yaw), math.cos(yaw))


def route_length(start, points):
    return sum(math.dist(a[:2], b[:2]) for a, b in zip([start, *points], points))


def check_turn(field, pose, yaw, obstacles, carrying=False):
    if abs(wrap(pose[2]-yaw)) > math.radians(1) and not field.turn_clear(pose, yaw, obstacles, carrying):
        raise ValueError("观察位或航点没有航向修正净空")


def feasible_leg(field, start, goal, obstacles, carrying=False, rack=None, *, hold_yaw=None):
    heading = field.start[2] if hold_yaw is None else hold_yaw
    check_turn(field, start, heading, obstacles, carrying)
    check_turn(field, (*goal[:2], heading), goal[2], obstacles, carrying)
    return field.route(start, goal, obstacles, carrying, heading=heading, rack=rack)


def end_approach_from_aisle(cfg, field, start, obstacles):
    """Face END in the clear aisle before entering a view too narrow for turning."""
    nx, ny = station_face_normal(field, "END")
    heading = math.atan2(-ny, -nx)
    camera_yaw = math.radians(planning_camera_mount(cfg)["yaw_left_deg"])
    for x in (start[0], start[0]-field.empty_half[0], start[0]+field.empty_half[0]):
        turn = (x, field.aisle_y, heading)
        try:
            aisle_path = feasible_leg(field, start, turn, obstacles)
        except ValueError:
            continue
        for deg in (0, -10, 10, -20, 20, -25, 25, -30, 30):
            off = math.radians(deg)
            view = end_view_at_range(cfg, field, heading+camera_yaw+off, -off)
            if not field.segment_clear(view, view, obstacles, yaw=heading, extra_m=field.corner_margin):
                continue
            try:
                station_geometry(cfg, field, "END", view)
                if station_visible(cfg, field, "END", view, obstacles):
                    path = feasible_leg(field, turn, view, obstacles, hold_yaw=heading)
                    return turn, aisle_path, view, path
            except ValueError:
                continue
    raise ValueError("END 木桩前方没有兼具行驶净空和可见视线的停车位")


def reverse_delivery_exit(field, key, pickup_pose):
    """Back out on the insertion line to the turnaround point before moving laterally."""
    marker = d_turnaround_pose(field, key)
    if marker is None:
        return None
    heading = field.pickup_yaw(key)
    forward, _ = rotated(marker[0]-pickup_pose[0], marker[1]-pickup_pose[1], -heading)
    return _field_shift((*pickup_pose[:2], heading), min(forward, 0.))


def loaded_turn_position(field, pre, drop, heading, obstacles):
    # An uncollected rack can cover the usual turnaround during a partial run.
    # Choose the closest clear position so the slow final entry is short.
    fallback = None
    for fraction in (0.75, 0.5, 0.25, 0., -1., 1.):
        pose = _field_shift(pre, fraction*field.drop_staging)
        if (field.turn_clear((*pose[:2], heading), drop[2], obstacles, carrying=True)
                and field.segment_clear(pose, drop, obstacles, carrying=True, yaw=drop[2])):
            if field.rotation_clear(pose, obstacles, True, extra_m=field.corner_margin):
                return pose
            if fallback is None:
                fallback = pose
    if fallback is not None:
        return fallback
    raise ValueError("卸货进位线上没有载货掉头净空")


def loaded_turn_sweep_clear(cfg, field, start, goal, obstacles):
    """Allow either field axis to arrive first, and any yaw along the turn."""
    x1, y1 = start[:2]
    x2, y2 = goal[:2]
    gains = [cfg["robot"][key] for key in ("translation_scale_x", "translation_scale_y")]
    # The relative encoder goal is scaled in the starting body axes. As those
    # axes rotate, the same encoder travel can cover a different floor distance.
    scale_margin = math.hypot(x2-x1, y2-y1) * (max(gains)/min(gains)-1.)
    radius = field.loaded_radius + field.tracking_margin + field.corner_margin + scale_margin
    xmin, xmax = sorted((x1, x2))
    ymin, ymax = sorted((y1, y2))
    if not (radius <= xmin <= xmax <= field.size[0]-radius
            and radius <= ymin <= ymax <= field.size[1]-radius):
        return False
    # Check the whole rectangle of possible centre positions, not just the
    # diagonal between its corners. The inflated boxes include the loaded
    # turning circle and post survey allowance, independent of rotation phase.
    for x, y, c, s, hx, hy in field._boxes(obstacles, radius):
        ex, ey = abs(c)*hx + abs(s)*hy, abs(s)*hx + abs(c)*hy
        if x+ex >= xmin and x-ex <= xmax and y+ey >= ymin and y-ey <= ymax:
            return False
    return True


def loaded_diagonal_turn(cfg, field, start, drop, obstacles):
    """Find a loaded half-turn ending on the forward approach to D's slot."""
    if abs(math.pi-abs(wrap(drop[2]-start[2]))) > math.radians(cfg["task"]["axis_max_realign_deg"]):
        return None
    forward, side = rotated(drop[0]-start[0], drop[1]-start[1], -drop[2])
    margin = max(field.corner_margin, TRANSIT_TOLERANCE_M)
    if forward <= 2*margin or abs(side) <= margin:
        return None
    # Search along the unload line from the slot back towards the reverse
    # exit. Keep a final straight entry and make progress on both axes.
    steps = math.ceil(forward/margin)
    for i in range(1, steps):
        remaining = max(margin, forward*i/steps)
        if forward-remaining < margin:
            break
        target = _field_shift(drop, -remaining)
        if (loaded_turn_sweep_clear(cfg, field, start, target, obstacles)
                and field.segment_clear(target, drop, obstacles, carrying=True, yaw=drop[2],
                                        extra_m=field.corner_margin)):
            return target
    return None


PREVIEW_MOUNT = dict(forward_m=0.10, left_m=-0.019, height_m=0.16, yaw_left_deg=0.,
                     pitch_down_deg=0., roll_deg=0.)

def planning_rack_tag(cfg, key):
    task = cfg["task"]
    measured = task["rack_tag_at_pickup_m"].get(key, task["tag_at_pickup_m"])
    if measured is not None:
        return measured
    # Gamefield p.3 shows the label on the approach-side beam. Model its centre
    # on the most front-facing side of the surveyed rack. Height is an estimate.
    field = cfg["field"]
    angle = field["rack_yaw_rad"][key] - field["entry_yaw_rad"][key]
    c, s = math.cos(angle), math.sin(angle)
    if abs(c) >= abs(s):
        x, y = -math.copysign(field["rack_depth_m"]/2, c), 0.
    else:
        x, y = 0., math.copysign(field["rack_width_m"]/2, s)
    dx, dy = rotated(x, y, angle)
    forward, left = field["lift_center_offset_m"]
    return (forward+dx, left+dy, 0.12)


def planning_camera_mount(cfg):
    mount = {k: default if cfg["vision"]["mount"][k] is None else cfg["vision"]["mount"][k]
             for k, default in PREVIEW_MOUNT.items()}
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in mount.values()):
        raise ValueError("vision.mount 的位置和角度必须是有限数")
    return mount


def rack_scan_geometry(cfg, field, key, pose):
    mount, camera = planning_camera_mount(cfg), planning_camera_intrinsics(cfg)
    tag = planning_rack_tag(cfg, key)
    pick = field.pickup(key)
    tag_dx, tag_dy = rotated(*tag[:2], pick[2])
    qr_xy = (pick[0]+tag_dx, pick[1]+tag_dy)
    tag_x, tag_y = rotated(qr_xy[0]-pose[0], qr_xy[1]-pose[1], -pose[2])
    optical = body_to_optical((tag_x, tag_y, tag[2] if len(tag)==3 else mount["height_m"]), mount)
    u, v = project_camera_point(camera, optical)
    dx, dy = pick[0]-pose[0], pick[1]-pose[1]
    forward, _ = rotated(dx, dy, -pick[2])
    gap = rack_front_gap(field, key, forward, pose[2])
    _, heading_error = rotated(dx, dy, -pose[2])
    # Draw the same edge-to-edge dimension that is used by the clearance check.
    delta = wrap(pose[2]-pick[2])
    nose_x = math.copysign(field.empty_half[0], math.cos(delta))
    nose_y = 0. if abs(math.sin(delta)) < 1e-9 else -math.copysign(field.empty_half[1], math.sin(delta))
    corner_x, corner_y = rotated(nose_x, nose_y, pose[2])
    bumper = (pose[0]+corner_x, pose[1]+corner_y)
    edge = _field_shift((*bumper, pick[2]), gap)
    return dict(front_gap_m=gap, lens_range_m=math.hypot(*optical),
                gap_limits_m=[cfg["vision"]["rack_front_gap_min_m"], cfg["vision"]["rack_front_gap_max_m"]],
                image_x_fraction=u/camera["width"], image_y_fraction=v/camera["height"],
                heading_error_m=heading_error, lens_xy=station_lens_position(mount, pose)[:2], qr_xy=qr_xy,
                bumper_xy=bumper, rack_edge_xy=edge[:2])


def rack_scan_transfer(field, key, scan, distance, lateral, obstacles, max_insert):
    """Move forward clear of a nearby obstacle, then strafe onto the fork axis."""
    pick = field.fork_pose(key)
    axis = pick[2]
    if not field.turn_clear(scan, axis, obstacles):
        return None
    dx, dy = rotated(0., lateral, axis)
    # Look for a cross-over while the whole chassis still clears the target rack.
    for step in range(1, 10):
        remaining = distance*(1-step/10)
        if remaining + field.tracking_margin > max_insert:
            continue
        approach = _field_shift(pick, -remaining)
        before_strafe = (approach[0]+dx, approach[1]+dy, axis)
        if (field.segment_clear(scan, before_strafe, obstacles, yaw=axis, extra_m=field.corner_margin)
                and field.segment_clear(before_strafe, approach, obstacles, yaw=axis, extra_m=field.corner_margin)
                and field.insertion_clear(approach, pick, obstacles, key, yaw=axis)):
            return (before_strafe, approach) if lateral else (approach,)
    return None


def pixel_transfer_path(field, key, scan, transfer, right):
    pick = field.pickup(key)
    axis = field.pickup_yaw(key)
    forward, left = rotated(pick[0]-scan[0], pick[1]-scan[1], -axis)
    dx, dy = rotated(0., left+right, axis)
    cursor = (scan[0]+dx, scan[1]+dy, axis)
    points = [("按码心横移至画面中央", cursor)]
    moves = pixel_handoff_moves(cursor, forward, right, transfer)
    for advance, strafe in moves:
        if abs(advance) + abs(strafe) <= 1e-8:
            continue
        dx, dy = rotated(advance, strafe, axis)
        cursor = (cursor[0]+dx, cursor[1]+dy, axis)
        name = f"车身右移 {right*100:g} cm" if strafe else "向前移至进叉准备位"
        points.append((name, cursor))
    return points


def d_turnaround_pose(field, key):
    """Mark the loaded reverse exit on D's fork line for its opposite-facing entry."""
    if not field.has_pickup_turn(key):
        return None
    x, y, _ = _field_shift(field.pickup(key), -0.345)
    return x, y, field.start[2]


def moving_turn_clear(cfg, field, start, goal, obstacles, extra_m=0.):
    """Sweep the entire chassis disk, independent of when the yaw reaches its target."""
    length = math.dist(start[:2], goal[:2])
    robot = cfg["robot"]
    gains = (robot["translation_scale_x"], robot["translation_scale_y"])
    # In older ESP32 firmware, clipping both body-axis components independently
    # can steer up to 45° off the remaining displacement. At radius r from the
    # goal this bounds the cross-track by r*log(length/r), at most length/e.
    # Clipping ceases within v_max / position_gain of the goal. Include the
    # differing ground-travel scales as the body rotates relative to its start.
    unsaturated = robot["linear_mps"] / (1.8 * max(gains))
    path_margin = min(length/math.e, max(0., length-unsaturated))
    path_margin += length * (max(gains)/min(gains)-1.)
    radius = field.radius + field.tracking_margin + path_margin + extra_m
    return field._clear(start[:2], goal[:2], field._boxes(obstacles, radius), radius)


def moving_turn_entry(cfg, field, start, view, obstacles):
    """Find an open point from which a single moving half-turn reaches the scan pose."""
    heading = field.start[2]
    route = [start[:2], *feasible_leg(field, start, (*view[:2], heading), obstacles)]
    for a, b in zip(route, route[1:]):
        count = max(1, math.ceil(math.dist(a, b)/field.corner_margin))
        for i in range(count):
            x = a[0] + (b[0]-a[0])*i/count
            y = a[1] + (b[1]-a[1])*i/count
            dx, dy = view[0]-x, view[1]-y
            if math.hypot(dx, dy) < field.corner_margin or not shallow_translation(dx, dy):
                continue
            entry = (x, y, heading)
            if moving_turn_clear(cfg, field, entry, view, obstacles, field.corner_margin):
                return entry
    raise NoRouteError("D 架扫码位前没有可边移动边掉头的空载通道")


def select_rack_scan_pose(cfg, field, key, obstacles, start=None):
    """Find a reachable view with the required optical range, front clearance and image aim."""
    settings = cfg["vision"]
    mount = planning_camera_mount(cfg)
    offset = planning_rack_tag(cfg, key)
    pick = field.pickup(key)
    axis = field.pickup_yaw(key)
    tag_forward, tag_left = rotated(*offset[:2], pick[2]-axis)
    height = offset[2] if len(offset) == 3 else mount["height_m"]
    perpendicular = math.hypot(height-mount["height_m"], tag_left-mount["left_m"])
    target, tolerance = settings["qr_scan_distance_m"], settings["qr_scan_tolerance_m"]
    min_gap, max_gap = settings["rack_front_gap_min_m"], settings["rack_front_gap_max_m"]
    # Leave the field's tracking allowance on the near side: the odometric
    # approach can stop nearer than predicted, before visual correction is possible.
    guard = min(field.tracking_margin, (max_gap-min_gap)/2, tolerance)
    dock = pixel_dock_for(cfg, key)
    max_insert = cfg["robot"]["dock_max_m"] if dock is None else math.inf
    distances = []
    configured = cfg["field"]["rack_staging_m"].get(key)
    if configured is not None:
        distances.append(configured)
    if dock is not None:
        # Centre the observed ruler gap in the calibrated interval before falling
        # back to candidates based on the approximate camera mount.
        distances.append(dock["remaining_m"] + (min_gap+max_gap)/2 - dock["gap_m"])
    for i in range(9):
        for r in ((target,) if i == 0 else (target-tolerance*i/8, target+tolerance*i/8)):
            if r > perpendicular:
                distances.append(math.sqrt(r*r-perpendicular**2) + mount["forward_m"] - tag_forward)
    # Try the fork axis first. Close to a post, the view can move to one side
    # while still aiming at the same printed face. The fork itself stays square.
    spacing = field.corner_margin
    offsets = (0., 2*spacing, -2*spacing, 3*spacing, -3*spacing, spacing, -spacing)
    turn = d_turnaround_pose(field, key)
    if turn is not None:
        offsets = (0.,)  # Finish the moving turn on the fork centreline.
    sight_obstacles = field._boxes(obstacles, 0., ignore=key)
    for lateral in offsets:
        for distance in distances:
            if distance <= 0:
                continue
            # Place the view back along the commanded fork line through the
            # surveyed lift centre. The printed tag stays fixed on the rack.
            dx, dy = rotated(-distance, lateral, axis)
            nominal_bearing = math.atan2(tag_left, distance+tag_forward)
            bearing = math.atan2(tag_left-lateral, distance+tag_forward)
            yaw = axis+wrap(bearing-nominal_bearing)
            pose = (pick[0]+dx, pick[1]+dy, yaw)
            if not field.segment_clear(pose, pose, obstacles, yaw=yaw, extra_m=spacing):
                continue
            try:
                sight = rack_scan_geometry(cfg, field, key, pose)
            except VisionTimeout:
                continue
            if (not min_gap+guard <= sight["front_gap_m"] <= max_gap
                    or sight["lens_range_m"] < target-tolerance+guard
                    or abs(sight["lens_range_m"]-target) > tolerance+1e-8
                    or abs(sight["image_x_fraction"]-settings["rack_target_x_fraction"]) > settings["rack_target_x_tolerance"]
                    or not 0 <= sight["image_y_fraction"] <= 1
                    or not field._clear(sight["lens_xy"], sight["qr_xy"], sight_obstacles, 0.)):
                continue
            if lateral or distance + field.tracking_margin > max_insert:
                transfer = rack_scan_transfer(field, key, pose, distance, lateral, obstacles, max_insert)
                if transfer is None:
                    continue
            else:
                if not field.insertion_clear(pose, pick, obstacles, key, yaw=yaw):
                    continue
                transfer = ()
            if dock is not None:
                try:
                    steps = pixel_transfer_path(field, key, pose, transfer, dock["right_m"])
                except ValueError:
                    continue
                path = [pose] + [point for _, point in steps]
                if (any(not field.segment_clear(a, b, obstacles, yaw=axis) for a, b in zip(path, path[1:]))
                        or not field.insertion_clear(path[-1], pick, obstacles, key, yaw=axis)):
                    continue
            if start is not None:
                try:
                    if turn is None:
                        feasible_leg(field, start, pose, obstacles, rack=key)
                    else:
                        moving_turn_entry(cfg, field, start, pose, obstacles)
                except ValueError:
                    continue
            field.rack_staging[key] = distance
            field.scan_poses[key] = pose
            field.scan_transfers[key] = transfer
            return pose
    detail = "请核对货架位置"
    if dock is not None and key == "C" and obstacles.get("B") == field.racks.get("B"):
        detail = "B 架仍在原位，请先搬走 B 架，再搬 C 架"
    raise ValueError(f"{key} 架没有同时满足架前净距、镜头距离 {target*100:.1f} ± {tolerance*100:.1f} cm "
                     f"和后续横移进叉净空的可达扫码位，{detail}")


def drop_index(field, key, order):
    # A shorter, deliberately configured list of slots is filled in task order.
    return RACKS_BY_SLOT.index(key) if len(field.drop_slots) >= len(RACKS_BY_SLOT) else order.index(key)


def end_sidestep(field, index):
    """Keep the observed END lane fixed to the post when unloading slots move."""
    post_x, post_y = field.posts["END"][:2]
    drop_x, drop_y, heading = field.drop(index)
    _, left = rotated(post_x + END_VIEW_OFFSET_M[0] - drop_x,
                      post_y + END_VIEW_OFFSET_M[1] - drop_y, -heading)
    return left


def end_scan_pose(withdrawn, sidestep):
    dx, dy = rotated(0., sidestep, withdrawn[2])
    return withdrawn[0] + dx, withdrawn[1] + dy, withdrawn[2] + END_SCAN_TURN


def end_motion_clear(field, withdrawn, obstacles, sidestep):
    view = end_scan_pose(withdrawn, sidestep)
    return (field.segment_clear(withdrawn, view, obstacles, yaw=withdrawn[2])
            and field.turn_clear((*view[:2], withdrawn[2]), view[2], obstacles))


def combined_withdrawal(field, key, released, withdrawal, obstacles):
    """Project an END approach on the fork axis if one uninterrupted reverse fits."""
    if withdrawal is None:
        return None
    forward, left = rotated(withdrawal[0]-released[0], withdrawal[1]-released[1], -released[2])
    if -forward < field.drop_withdrawal or abs(left) > TRANSIT_TOLERANCE_M:
        return None
    exit_pose = _field_shift(released, -field.drop_withdrawal)
    projected = _field_shift(released, forward)
    sidestep = end_sidestep(field, RACKS_BY_SLOT.index(key))
    if (field.withdrawal_clear(released, exit_pose, obstacles, key)
            and field.segment_clear(exit_pose, projected, obstacles, yaw=released[2])
            and end_motion_clear(field, projected, obstacles, sidestep)):
        return -forward
    return None


def c_approach_withdrawal(field, released, c_view, obstacles):
    """Continue B's straight withdrawal to the cross aisle serving C, when clear."""
    forward, _ = rotated(c_view[0]-released[0], c_view[1]-released[1], -released[2])
    if -forward <= field.drop_withdrawal:
        return None
    fork_exit = _field_shift(released, -field.drop_withdrawal)
    bend = _field_shift(released, forward)
    axis = field.start[2]
    to_c = rotated(c_view[0]-bend[0], c_view[1]-bend[1], -axis)
    if (shallow_translation(*to_c)
            and field.withdrawal_clear(released, fork_exit, obstacles, "B")
            and field.segment_clear(fork_exit, bend, obstacles, yaw=released[2], extra_m=field.corner_margin)
            and field.turn_clear(bend, axis, obstacles)
            and field.segment_clear(bend, c_view, obstacles, yaw=axis, extra_m=field.corner_margin)):
        return -forward
    return None


def end_withdrawal(field, cfg, key, drop, pre, obstacles, sidestep):
    # Search back along the fork axis. Among clear views prefer the target
    # QR distance; at equal distance error prefer the shorter withdrawal.
    reason = "退叉、左移或转向净空不足"
    best, best_error = None, math.inf
    tag = station_tag_point(cfg, field, "END")
    mount = planning_camera_mount(cfg)
    for cm in range(math.ceil(math.hypot(*field.size)*100)):
        withdrawn = _field_shift(pre, -cm/100)
        if not field.insertion_clear(drop, withdrawn, obstacles, key, yaw=drop[2]):
            break
        view = end_scan_pose(withdrawn, sidestep)
        distance = math.dist(station_lens_position(mount, view), tag)
        error = abs(distance - cfg["vision"]["qr_scan_distance_m"])
        if error >= best_error:
            continue
        try:
            station_geometry(cfg, field, "END", view)
        except ValueError as exc:
            reason = str(exc)
            continue
        if not end_motion_clear(field, withdrawn, obstacles, sidestep):
            reason = "退叉、横移或转向净空不足"
            continue
        if station_visible(cfg, field, "END", view, obstacles):
            best, best_error = withdrawn, error
        else:
            reason = "END 二维码被遮挡或未完整进入相机视野"
    if best is not None:
        return best
    raise ValueError(f"{key} 架退叉后无法横移 {sidestep*100:g} cm 并左转 45° 扫 END：{reason}")


def delivery_plan(field, order, end_views, *, start_view, cfg, legs=None):
    """Preflight the exact pickup, transport, withdrawal and station legs used on the robot."""
    for yaw in (field.start[2], field.drop_yaw, *(field.entry_yaws[key] for key in order)):
        if abs(math.remainder(yaw, math.pi/2)) > 1e-7:
            raise ValueError("初始车头、进叉和卸货朝向须平行于场地 X 或 Y 轴")
    obstacles = dict(field.racks)
    itinerary = []
    pos = field.start
    final_withdrawal = None
    next_scan = None
    field.end_turn_pose = None

    def leg(name, points, *, rack=None, carrying=False, yaw_to=None, **details):
        path = [tuple(pos[:2])]
        for point in points:
            x, y = point[:2]
            dx, dy = x - path[-1][0], y - path[-1][1]
            if details.get("action") != "turnaround" and not shallow_translation(dx, dy):
                raise ValueError(f"{name} 的平移偏离主轴超过允许角度")
            if max(abs(dx), abs(dy)) > 1e-9:
                path.append((x, y))
        itinerary.append(dict(name=name, rack=rack, carrying=carrying, points=path,
                              yaw_start_deg=math.degrees(pos[2]),
                              yaw_end_deg=math.degrees(pos[2] if yaw_to is None else yaw_to), **details))

    if not station_visible(cfg, field, "START", start_view, obstacles):
        raise ValueError("START 木桩正面视线被遮挡")
    check_turn(field, pos, start_view[2], obstacles)
    check_turn(field, start_view, field.start[2], obstacles)
    leg("起点原地左转 50°", [], yaw_to=start_view[2])
    pos = start_view
    leg("停车识别 START", [])
    leg("原地右转 50° 回正", [], yaw_to=field.start[2])
    pos = field.start
    for step, key in enumerate(order):
        index = drop_index(field, key, order)
        pre = next_scan or select_rack_scan_pose(cfg, field, key, obstacles, pos)
        next_scan = None
        pick = field.fork_pose(key)
        drop_pre, drop = field.drop_approach(index), field.drop(index)
        turn = d_turnaround_pose(field, key)
        if turn is not None:
            entry = moving_turn_entry(cfg, field, pos, pre, obstacles)
            if math.dist(pos[:2], entry[:2]) > 1e-8:
                leg("前往 D 架掉头通道", feasible_leg(field, pos, entry, obstacles), rack=key)
            pos = entry
            leg("移动掉头至 D 架扫码位", [pre], rack=key, yaw_to=pre[2], action="turnaround",
                linear_mps=cfg["robot"]["linear_mps"], angular_deg_s=cfg["robot"]["turnaround_deg_s"])
        else:
            leg(f"前往 {key} 架", feasible_leg(field, pos, pre, obstacles, rack=key), rack=key)
            pos = (*pre[:2], field.start[2])
            if abs(wrap(pre[2]-pos[2])) > 1e-8:
                leg(f"{key} 架转向观察", [], rack=key, yaw_to=pre[2])
        pos = pre
        pixel_dock = pixel_dock_for(cfg, key)
        if pixel_dock is not None and abs(wrap(pos[2]-pick[2])) > 1e-8:
            check_turn(field, pos, pick[2], obstacles)
            leg("沿进叉方向回正", [], rack=key, yaw_to=pick[2])
            pos = (*pre[:2], pick[2])
        leg(f"停车识别 {key} 架", [], rack=key, action="scan", scan=rack_scan_geometry(cfg, field, key, pos))
        if pixel_dock is None and field.scan_transfers.get(key):
            check_turn(field, pos, pick[2], obstacles)
            if abs(wrap(pos[2]-pick[2])) > 1e-8:
                leg("扫码完成，回正车头", [], rack=key, yaw_to=pick[2])
            pos = (*pre[:2], pick[2])
        if pixel_dock is not None:
            points = pixel_transfer_path(field, key, pre, field.scan_transfers[key], pixel_dock["right_m"])
        else:
            points = [("移至进叉中心线", p) for p in field.scan_transfers.get(key, ())]
        for name, point in points:
            if not field.segment_clear(pos, point, obstacles, yaw=pick[2]):
                raise ValueError(f"{key} 架扫码后的对正通道被挡住")
            leg(name, [point], rack=key)
            pos = point
        if pixel_dock and pixel_dock["right_m"] and key in POST_STRAFE_HEADING_RACKS:
            leg("进叉前复核 IMU 航向", [], rack=key, yaw_to=pick[2])
        lift_pose = _field_shift(pick, cfg["task"]["fork_extra_m"])
        if not field.insertion_clear(pos, lift_pose, obstacles, key, yaw=pick[2]):
            raise ValueError(f"{key} 的进叉通道被挡住")
        leg(f"{key} 架沿中心线进叉", [lift_pose], rack=key)
        pos = lift_pose
        leg(f"举升 {key} 架", [], rack=key, action="pickup")
        del obstacles[key]
        exit_pose = reverse_delivery_exit(field, key, pos)
        reverse_yaw = None
        turn_goal = None
        arrival = drop if abs(wrap(field.start[2]-drop[2])) < 1e-8 else drop_pre
        if exit_pose is not None:
            reverse_yaw = exit_pose[2]
            turn_goal = loaded_diagonal_turn(cfg, field, pos, drop, obstacles)
            if turn_goal is None:
                if not field.segment_clear(pos, exit_pose, obstacles, carrying=True, yaw=reverse_yaw):
                    raise ValueError(f"{key} 架举升后无法沿进叉线倒回红点")
                leg(f"{key} 架沿进叉线倒回红点", [exit_pose], rack=key, carrying=True)
                pos = exit_pose
                turn_goal = loaded_diagonal_turn(cfg, field, pos, drop, obstacles)
        if turn_goal is not None:
            arrival = turn_goal
            speed, angular = move_limits(cfg["robot"], docking=False, precision=False, turnaround=True, carrying=True)
            leg("D 架斜移掉头至卸货线", [arrival], rack=key, carrying=True, yaw_to=arrival[2],
                action="turnaround", linear_mps=speed, angular_deg_s=math.degrees(angular))
        else:
            if reverse_yaw is not None:
                arrival = loaded_turn_position(field, drop_pre, drop, reverse_yaw, obstacles)
            name = f"倒车运送 {key} 架至卸货预备位" if reverse_yaw is not None else f"运送 {key} 架"
            leg(name, feasible_leg(field, pos, arrival, obstacles, True, rack=key, hold_yaw=reverse_yaw),
                rack=key, carrying=True)
            transport_yaw = field.start[2] if reverse_yaw is None else reverse_yaw
            pos = (*arrival[:2], transport_yaw)
            if abs(wrap(transport_yaw-drop[2])) > 1e-8:
                leg(f"{key} 架在卸货预备位转向卸货方向", [], rack=key, carrying=True, yaw_to=drop[2])
        pos = arrival
        if arrival[:2] != drop[:2]:
            if not field.segment_clear(arrival, drop, obstacles, carrying=True, yaw=drop[2]):
                raise ValueError(f"卸货位 {index+1} 被挡住")
            leg(f"进入卸货位 {index+1}", [drop], rack=key, carrying=True)
        pos = drop
        leg(f"放下 {key} 架", [], rack=key, action="drop", slot=str(index+1))
        obstacles[key] = field.dropped_obstacle(key, index)
        exit_pose = _field_shift(drop, -field.drop_withdrawal)
        if not field.withdrawal_clear(drop, exit_pose, obstacles, key):
            raise ValueError(f"卸货位 {index+1} 无法退叉")
        if len(field.drop_slots) >= 4 and index in (2, 3) and key == order[-1]:
            try:
                sidestep = end_sidestep(field, index)
                final_withdrawal = end_withdrawal(field, cfg, key, drop, exit_pose, obstacles, sidestep)
            except ValueError:
                # In a partial run an uncollected rack may block the contest finish.
                if len(order) == len(RACK_ORDER):
                    raise
        combined = combined_withdrawal(field, key, drop, final_withdrawal, obstacles)
        if combined is not None:
            exit_pose = final_withdrawal
        elif key == "B" and step+1 < len(order) and order[step+1] == "C":
            next_scan = select_rack_scan_pose(cfg, field, "C", obstacles, exit_pose)
            retreat = c_approach_withdrawal(field, drop, next_scan, obstacles)
            if retreat is not None:
                exit_pose = _field_shift(drop, -retreat)
        leg(f"{key} 架退叉", [exit_pose], rack=key)
        pos = exit_pose
        if final_withdrawal is not None and final_withdrawal != exit_pose:
            if not field.segment_clear(exit_pose, final_withdrawal, obstacles, yaw=drop[2]):
                raise ValueError(f"卸货位 {index+1} 退叉后无法到达横移起点")
            leg("后退至 END 横移起点", [final_withdrawal], rack=key)
            pos = final_withdrawal
    if final_withdrawal is not None:
        view = end_scan_pose(pos, sidestep)
        leg(f"{order[-1]} 架退叉后横移 {sidestep*100:g} cm（左为正）", [view], rack=order[-1])
        pos = (*view[:2], pos[2])
        leg("原地左转 45°", [], yaw_to=view[2])
        pos = view
        leg("停车识别 END", [])
    else:
        for view in end_views:
            if not station_visible(cfg, field, "END", view, obstacles):
                continue
            try:
                path = feasible_leg(field, pos, view, obstacles)
            except ValueError:
                continue
            leg("前往 END 观察位", path)
            pos = (*view[:2], field.start[2])
            leg("转向 END 二维码", [], yaw_to=view[2])
            pos = view
            leg("停车识别 END", [])
            break
        else:
            turn, aisle_path, view, path = end_approach_from_aisle(cfg, field, pos, obstacles)
            field.end_turn_pose = turn
            leg("前往通道内的 END 转向位", aisle_path)
            pos = (*turn[:2], field.start[2])
            leg("在通道内转向 END", [], yaw_to=turn[2])
            pos = turn
            leg("保持朝向驶至 END 观察位", path)
            pos = view
            leg("停车识别 END", [])
    if legs is not None:
        legs.extend(itinerary)
    distance = sum(route_length(item["points"][0], item["points"][1:]) for item in itinerary)
    return distance, final_withdrawal, view


def read_offset_line(robot):
    """Read one terminal line and keep processing chassis feedback until Enter."""
    fd = sys.stdin.fileno()
    line = bytearray()
    while True:
        if not select.select([fd], [], [], 0.02)[0]:
            robot.wait(0.02)
            continue
        robot.wait(0)
        char = os.read(fd, 1)
        if not char:
            raise EOFError("终端输入已关闭，任务停止")
        if char == b"\n":
            return line.decode(errors="replace").strip()
        line.extend(char)


class Mission:
    def __init__(self, cfg, field, robot, vision, log, *, prompt_offset=False):
        self.cfg, self.field = cfg, field
        self.task, self.robot, self.vision, self.log = cfg["task"], robot, vision, log
        self.obstacles = dict(field.racks)
        self.shift = [0.0, 0.0]
        self.commanded_yaw = field.start[2]
        self.delivered = []
        self.stage = "准备"
        self.prompt_offset = prompt_offset

    def _read_operator(self, prompt, wait_event, **details):
        self.robot.wait(0)
        self.log(wait_event, **details)
        print(prompt, end="", flush=True)
        return read_offset_line(self.robot).strip().lower()

    def _decision(self, reason, action, *, retry):
        if not self.prompt_offset:
            raise RuntimeError(reason)
        details = dict(stage=self.stage, reason=reason, action=action)
        self.log("operator_prompt", **details)
        print(f"当前阶段：{self.stage}\n停车原因：{reason}\n待确认：{action}", flush=True)
        key, label = ("r", "原地重试") if retry else ("c", "强行继续本步")
        while True:
            answer = self._read_operator(f"[{key}] {label} / [q 或回车] 终止：", "operator_wait", **details)
            if answer in (key, "重试" if retry else "继续"):
                self.robot.wait(0)
                self.log("operator_decision", decision="retry" if retry else "continue", **details)
                return
            if answer in ("", "q", "终止"):
                self.log("operator_decision", decision="abort", **details)
                raise RuntimeError(f"操作员终止任务：{reason}")
            print(f"请输入 {key} 或 q。", flush=True)

    def confirm_override(self, reason, action):
        self._decision(reason, action, retry=False)

    def confirm_retry(self, reason, action):
        self._decision(reason, action, retry=True)

    def translate(self, forward, left, *, tolerance_m=PRECISION_TOLERANCE_M,
                  precision=False, verify_heading=False, withdrawal=False):
        """Return false when the operator explicitly ends a translation off target."""
        try:
            self.robot.move(forward, left, 0., precision=precision, verify_heading=verify_heading,
                            withdrawal=withdrawal)
            return True
        except StoppedTranslationTimeout as stopped:
            # Small visual offsets must make measurable progress before they
            # can be accepted automatically, even if the goal itself is tiny.
            limit = min(tolerance_m, math.hypot(forward, left)/2)
            close = (stopped.position_error_m <= limit
                     and abs(stopped.yaw_error_rad) <= math.radians(self.task["axis_deadband_deg"]))
            if not close:
                self.confirm_override(str(stopped), "以实测停车位置结束本步平移，继续下一步")
            self.log("translation_timeout_accepted", request_id=stopped.request_id, stage=self.stage,
                     position_error_m=stopped.position_error_m, yaw_error_rad=stopped.yaw_error_rad,
                     tolerance_m=limit, operator_confirmed=not close, pose=self.pose())
            return close

    def pose(self, odometry=None):
        x, y, yaw = self.robot.pose() if odometry is None else odometry
        return x + self.shift[0], y + self.shift[1], yaw

    def stage_at(self, stage, *, pose=None, **values):
        self.stage = stage
        self.log("stage", stage=stage, delivered=list(self.delivered), carrying=self.robot.carrying,
                 pose=self.pose() if pose is None else pose, **values)

    def scan_start(self, view):
        spec = self.cfg["stations"]["START"]
        initial = self.pose()
        if (math.dist(initial[:2], self.field.start[:2]) > spec["view_tolerance_m"]
                or abs(wrap(initial[2]-self.field.start[2])) > math.radians(spec["view_yaw_tolerance_deg"])
                or not self.field.segment_clear(initial, initial, self.obstacles, yaw=initial[2])):
            self.confirm_override("起步位姿与标定起点不符或车身净空不足", "从当前停车位开始转向 START")
        self.stage_at("起点原地左转 50°")
        self.face(view[2])
        self.stage_at("停车识别 START", view=view)
        return observe_station(self, "START", view)

    def scan_end(self, views, final_rack):
        parking_reason = None
        if final_rack is not None:
            start = self.pose()
            index = drop_index(self.field, final_rack, self.delivered)
            sidestep = end_sidestep(self.field, index)
            target = end_scan_pose(start, sidestep)
            self.stage_at("退叉后横移至 END 观察位", rack=final_rack, left_m=sidestep)
            if not self.prompt_offset and not end_motion_clear(self.field, start, self.obstacles, sidestep):
                raise RuntimeError(f"{index+1} 号位退叉后横移并左转 45° 的净空不足")
            if self.prompt_offset and not self.field.segment_clear(start, target, self.obstacles, yaw=start[2]):
                self.confirm_override(f"{index+1} 号位退叉后横移净空不足", f"沿车身横移 {100*sidestep:+g} cm（左为正）")
            self.log("path", stage=self.stage, rack=final_rack, start=start, waypoints=[target[:2]],
                     carrying=False, hold_yaw_rad=start[2])
            within_tolerance = self.translate(0., sidestep, tolerance_m=TRANSIT_TOLERANCE_M)
            arrived = self.pose()
            if within_tolerance and math.dist(arrived[:2], target[:2]) > TRANSIT_TOLERANCE_M:
                self.confirm_override(f"{index+1} 号位退叉后横移未到位", "接受实测停车位置，开始左转 45°")
            self.stage_at("原地左转 45°")
            self.face(arrived[2] + END_SCAN_TURN)
            view = views[0]
        elif self.field.end_turn_pose is not None:
            turn = self.field.end_turn_pose
            self.stage_at("前往通道内的 END 转向位")
            self.navigate(turn)
            view = views[0]
            self.stage_at("保持朝向驶至 END 观察位", view=view)
            self.navigate(view, hold_yaw=turn[2])
        else:
            for view in views:
                if not station_visible(self.cfg, self.field, "END", view, self.obstacles):
                    continue
                try:
                    feasible_leg(self.field, self.pose(), view, self.obstacles)
                except ValueError:
                    continue
                self.stage_at("平移至 END 木桩前方", view=view)
                self.navigate((*view[:2], self.field.start[2]))
                parked = self.pose()
                if not self.field.turn_clear(parked, view[2], self.obstacles):
                    # The ordinary waypoint tolerance can stop us short of a
                    # clear turn. Make one guarded fine adjustment toward the
                    # surveyed waypoint, then check the actual footprint again.
                    forward, left = rotated(view[0]-parked[0], view[1]-parked[1], -parked[2])
                    step = (forward, 0.) if abs(forward) >= abs(left) else (0., left)
                    dx, dy = rotated(*step, parked[2])
                    goal = parked[0]+dx, parked[1]+dy
                    if max(map(abs, step)) > 0.001 and self.field.segment_clear(
                            parked, goal, self.obstacles, yaw=parked[2]):
                        self.translate(*step, precision=True)
                    if not self.field.turn_clear(self.pose(), view[2], self.obstacles):
                        self.log("station_view_skipped", station="END", view=view, reason="实测停车点转向净空不足")
                        continue
                self.face(view[2])
                break
            else:
                parking_reason = "END 木桩没有路径净空和二维码视线均满足要求的观察位"
                if not self.prompt_offset or not views:
                    raise RuntimeError(parking_reason)
                view = views[0]
        self.stage_at("停车识别 END", view=view)
        return observe_station(self, "END", view, parking_reason=parking_reason)

    def move_to(self, goal, *, precision=False, hold_yaw=0., transit=False, straight_finish=False):
        # Zero commanded yaw keeps the ESP32's heading hold active on diagonals too.
        tolerance = TRANSIT_TOLERANCE_M if transit else PRECISION_TOLERANCE_M
        for _ in range(6):
            x, y, yaw = self.pose()
            if math.hypot(goal[0]-x, goal[1]-y) <= tolerance:
                return
            self.face(hold_yaw, correction=True)
            x, y, yaw = self.pose()
            remaining = (goal[0]-x, goal[1]-y)
            forward, left = rotated(*remaining, -yaw)
            if straight_finish:
                # Center the lane before longitudinal travel, including the
                # small side offset caused by the measured chassis heading.
                # Leave room in the 2 cm endpoint tolerance for encoder error.
                step = (0., left) if abs(left) > tolerance*0.9 else (forward, 0.)
                dx, dy = rotated(*step, yaw)
                if not self.field.segment_clear((x,y), (x+dx,y+dy), self.obstacles, self.robot.carrying, yaw=yaw):
                    self.confirm_override("载货对齐通道后的直线路径净空不足", "按当前车身轴单向平移")
                fine_adjustment = not transit and (step[1] != 0. or abs(step[0]) < self.field.drop_staging)
                if not self.translate(*step, tolerance_m=tolerance, precision=precision or fine_adjustment):
                    return
                continue
            # Small body components compensate a measured yaw offset on a long
            # field-axis leg. Dropping them can require a second, opposite jog.
            if ((transit or min(abs(forward), abs(left)) > 0.012) and shallow_translation(forward, left)
                    and self.field.segment_clear((x, y), goal, self.obstacles, self.robot.carrying, yaw=yaw)):
                if not self.translate(forward, left, tolerance_m=tolerance, precision=precision):
                    return
                continue
            basis = ((math.cos(yaw), math.sin(yaw)), (-math.sin(yaw), math.cos(yaw)))
            candidates = []
            for axis in sorted((0, 1), key=lambda i: -abs(remaining[i])):
                if abs(remaining[axis]) < 0.001:
                    continue
                body = max((0, 1), key=lambda i: abs(basis[i][axis]))
                length = remaining[axis] / basis[body][axis]
                end = (x+length*basis[body][0], y+length*basis[body][1])
                step = (length, 0.) if body == 0 else (0., length)
                candidates.append(step)
                if self.field.segment_clear((x,y), end, self.obstacles, self.robot.carrying, yaw=yaw):
                    break
            else:
                if not candidates:
                    return  # Already at the waypoint after correcting the heading.
                step = candidates[0]
                self.confirm_override(f"单轴运动段净空不足 {(x,y)} → {goal[:2]}",
                                      f"沿车身{'纵向' if step[0] else '横向'}移动 {100*sum(step):+.1f} cm"
                                      f"（{'前' if step[0] else '左'}为正）")
            if not self.translate(*step, tolerance_m=tolerance, precision=precision):
                return
        if math.dist(self.pose()[:2], goal[:2]) > tolerance:
            self.confirm_override("底盘回报完成，但里程计未到达航点", "以当前停车位置结束这个航点")

    def face(self, yaw, *, correction=False, at_rack=False, max_residual_deg=2.5):
        correction = correction or abs(wrap(yaw - self.commanded_yaw)) < math.radians(0.1)
        self.commanded_yaw = yaw
        for _ in range(2):
            pose = self.pose()
            delta = wrap(yaw - pose[2])
            if abs(delta) <= math.radians(min(self.task["axis_deadband_deg"], max_residual_deg)):
                return
            warnings = []
            if correction and abs(delta) > math.radians(self.task["axis_max_realign_deg"]):
                warnings.append(f"IMU 航向偏离行驶轴 {math.degrees(delta):+.1f}°")
            if not self.field.turn_clear(pose, yaw, self.obstacles, self.robot.carrying):
                # At the rack mouth a small residual is safer held by the gyro.
                # The final visual alignment is computed in the actual body axes.
                if at_rack and abs(delta) <= math.radians(2.5):
                    self.log("heading_held_at_rack", error_deg=math.degrees(delta))
                    return
                warnings.append("当前点没有足够的航向修正净空")
            if warnings:
                self.confirm_override("，".join(warnings),
                                      f"原地向{'左' if delta > 0 else '右'}转 {abs(math.degrees(delta)):.1f}°")
            self.log("heading_correction" if correction else "heading_turn",
                     target_deg=math.degrees(yaw), measured_deg=math.degrees(pose[2]),
                     command_deg=math.degrees(delta))
            self.robot.move(0., 0., delta)
        if abs(wrap(yaw-self.pose()[2])) > math.radians(max_residual_deg):
            self.confirm_override("航向修正后仍未对准货架轴线", "接受实测航向，结束本次转向")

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

    def navigate(self, goal, *, rack=None, hold_yaw=None):
        axis = self.field.start[2] if hold_yaw is None else hold_yaw
        while True:
            if not self.robot.carrying:
                self.fix_from_walls()
            if not self.prompt_offset:
                path = feasible_leg(self.field, self.pose(), goal, self.obstacles, self.robot.carrying,
                                    rack=rack, hold_yaw=axis)
                break
            # In interactive runs face() checks each turn at its actual location.
            try:
                path = self.field.route(self.pose(), goal, self.obstacles, self.robot.carrying, heading=axis, rack=rack)
                break
            except NoRouteError as exc:
                self.confirm_retry(str(exc), "按当前里程计位置重新规划到本段终点的路线")
        self.face(axis)
        start = self.pose()
        previous = path[-2] if len(path) > 1 else start
        _, final_left = rotated(goal[0]-previous[0], goal[1]-previous[1], -axis)
        straight_finish = rack in ("C", "D") and self.robot.carrying and abs(final_left) < 1e-8
        if rack == "C" and straight_finish and len(path) == 2:
            # End the strafe on the line through slot 4 parallel to the actual
            # chassis. A 1° yaw offset over 76 cm shifts this bend by 1.3 cm.
            yaw = start[2]
            forward, _ = rotated(goal[0]-path[0][0], goal[1]-path[0][1], -yaw)
            bend = _field_shift((*goal[:2], yaw), -forward)[:2]
            to_bend = rotated(bend[0]-start[0], bend[1]-start[1], -yaw)
            if (shallow_translation(*to_bend)
                    and self.field.segment_clear(start, bend, self.obstacles, True, yaw=yaw)
                    and self.field.segment_clear(bend, goal, self.obstacles, True, yaw=yaw)):
                path = [bend, path[-1]]
        self.log("path", stage=self.stage, rack=rack, start=self.pose(), waypoints=path,
                 carrying=self.robot.carrying, hold_yaw_rad=axis)
        for i, point in enumerate(path):
            self.move_to(point, hold_yaw=axis, transit=True, straight_finish=straight_finish and i == len(path)-1)
        self.face(goal[2])

    def transfer_after_scan(self, key, pinned):
        """Use the stopped QR fix to reach the prechecked, straight insertion line."""
        pick = self.field.pickup(key)
        axis = self.field.pickup_yaw(key)
        self.stage_at("扫码后回正并对准进叉线", rack=key, text=pinned)
        self.face(axis)
        for waypoint in self.field.scan_transfers[key]:
            self.move_to(waypoint, precision=True, hold_yaw=axis)
        x, y, yaw = self.pose()
        forward, left = rotated(pick[0]-x, pick[1]-y, -yaw)
        # A waypoint may finish up to 12 mm short. Include the measured yaw
        # in the final lateral correction so the ensuing single-axis drive
        # passes through the pickup centre.
        if abs(left) > self.task["dock_tolerance_m"]:
            dx, dy = rotated(0., left, yaw)
            if not self.field.segment_clear((x, y), (x+dx, y+dy), self.obstacles, yaw=yaw):
                self.confirm_override(f"{key} 架扫码后横向对中路径净空不足",
                                      f"向{'左' if left > 0 else '右'}横移 {100*abs(left):.1f} cm")
            self.translate(0., left, precision=True)
            x, y, yaw = self.pose()
            forward, left = rotated(pick[0]-x, pick[1]-y, -yaw)
        if forward <= 0:
            raise RuntimeError(f"{key} 架举升位不在车头前方")
        self.log("fork_line_ready", rack=key, text=pinned, pose=self.pose(),
                 remaining_m=forward, lateral_error_m=left)
        return forward

    def manual_offset(self, key):
        self.stage_at("等待架前横移输入", rack=key)
        prompt = f"{key} 架前横移多少厘米？正数向右，负数向左，回车跳过："
        blocked = None
        while True:
            question = prompt if blocked is None else f"[c] {action} / 改填厘米数 / 回车跳过 / [q] 终止："
            answer = self._read_operator(question, "manual_offset_wait", rack=key)
            before = self.pose()
            if answer in ("q", "终止"):
                self.log("operator_decision", stage=self.stage, rack=key, decision="abort",
                         reason="架前人工横移", action="终止任务")
                raise RuntimeError(f"操作员在 {key} 架前终止任务")
            if blocked is not None and answer in ("c", "继续"):
                right_cm = blocked
                self.log("operator_decision", stage=self.stage, rack=key, decision="continue", reason=reason, action=action)
                break
            blocked = None
            try:
                right_cm = float(answer or "0")
                if not math.isfinite(right_cm):
                    raise ValueError
            except ValueError:
                reason = "请输入有限的厘米数，例如 3 或 -2.5"
            else:
                dx, dy = rotated(0., -right_cm/100, before[2])
                end = (before[0]+dx, before[1]+dy)
                if not right_cm or self.field.segment_clear(before, end, self.obstacles, yaw=before[2]):
                    break
                blocked = right_cm
                reason = "地图判断横移路径净空不足"
                action = f"强行向{'右' if right_cm > 0 else '左'}横移 {abs(right_cm):g} cm"
                self.log("operator_prompt", stage=self.stage, rack=key, reason=reason, action=action)
            self.log("manual_offset_rejected", rack=key, entered=answer, reason=reason)
            print(reason, flush=True)
        request = dict(rack=key, requested_right_cm=right_cm, pose_before=before,
                       chassis_right_cm=right_cm*self.cfg["robot"]["translation_scale_y"])
        self.log("manual_offset_requested", **request)
        if right_cm:
            self.stage_at("执行架前人工横移", rack=key, requested_right_cm=right_cm)
            self.translate(0., -right_cm/100, precision=True)
        after = self.pose()
        _, actual_left = rotated(after[0]-before[0], after[1]-before[1], -before[2])
        self.log("manual_offset_applied", **request, pose_after=after, actual_right_cm=-100*actual_left)

    def move_turn(self, start, target):
        """Turn while translating to a map point checked against the obstacles."""
        dx, dy = rotated(target[0]-start[0], target[1]-start[1], -start[2])
        turn = wrap(target[2]-start[2])
        self.log("path", stage=self.stage, rack="D", start=start, waypoints=[target[:2]],
                 carrying=self.robot.carrying, target_yaw_rad=target[2])
        self.robot.move(dx, dy, turn, turnaround=True)
        arrived = self.pose()  # The completed turn includes a stopped IMU reading.
        self.face(target[2], max_residual_deg=1.2)
        checked = self.pose()
        self.log("turnaround_heading", carrying=self.robot.carrying, target_deg=math.degrees(target[2]),
                 command_deg=math.degrees(turn), measured_turn_deg=math.degrees(arrived[2]-start[2]),
                 total_turn_deg=math.degrees(checked[2]-start[2]),
                 initial_residual_deg=math.degrees(wrap(target[2]-arrived[2])),
                 residual_deg=math.degrees(wrap(target[2]-checked[2])), pose=checked)
        return checked

    def pickup(self, key):
        self.stage_at("前往货架", rack=key)
        pre = self.field.approach(key)
        turn = d_turnaround_pose(self.field, key)
        if turn is not None:
            entry = moving_turn_entry(self.cfg, self.field, self.pose(), pre, self.obstacles)
            self.navigate(entry)
            start = self.pose()
            self.stage_at("移动掉头至 D 架扫码位", rack=key)
            if not moving_turn_clear(self.cfg, self.field, start, pre, self.obstacles):
                self.confirm_override("D 架实测掉头通道净空不足", "移动掉头至 D 架扫码位")
            checked = self.move_turn(start, pre)
            if math.dist(checked[:2], pre[:2]) > 0.012:
                self.move_to(pre, precision=True, hold_yaw=pre[2])
        else:
            self.navigate(pre, rack=key)
        if self.prompt_offset:
            self.manual_offset(key)
        self.stage_at("扫码对接", rack=key)
        remaining = scan_and_approach(self, key)
        extra = self.task["fork_extra_m"]
        forward = remaining + extra
        self.stage_at("直线进叉", rack=key, remaining_m=forward, fork_extra_m=extra)
        x, y, current_yaw = self.pose()
        dx, dy = rotated(forward, 0., current_yaw)
        end = (x+dx, y+dy)
        warnings = []
        if pixel_dock_for(self.cfg, key) is None:
            tolerance = self.task["dock_tolerance_m"] if self.field.scan_transfers.get(key) else 0.055
            target = _field_shift(self.field.fork_pose(key), extra)
            if forward > self.cfg["robot"]["dock_max_m"] or math.dist(end, target[:2]) > tolerance:
                warnings.append("预测的举升中心或进叉距离超出标定范围")
        if not self.field.insertion_clear((x,y), end, self.obstacles, key, yaw=current_yaw):
            warnings.append(f"{key} 架直线进叉通道被挡住")
        if warnings:
            self.confirm_override("，".join(warnings), f"向前直线进叉 {100*forward:.1f} cm")
        try:
            receipt = self.robot.move(forward, 0., 0., docking=True)
            fork_timeout = None
        except StoppedTranslationTimeout as stopped:
            # The stopped pose can go through the same endpoint and loaded
            # footprint checks as a successful insertion before lifting.
            receipt = None
            fork_timeout = stopped
        arrived = self.pose(receipt)
        actual_forward, actual_left = rotated(arrived[0]-x, arrived[1]-y, -current_yaw)
        error = math.dist(arrived[:2], end)
        self.log("fork_travel", rack=key, requested_forward_m=forward,
                 chassis_forward_m=forward*self.cfg["robot"]["translation_scale_x"],
                 fork_extra_m=extra, actual_forward_m=actual_forward,
                 actual_right_m=-actual_left, endpoint_error_m=error)
        warnings = []
        if fork_timeout is not None and abs(fork_timeout.yaw_error_rad) > math.radians(self.task["axis_deadband_deg"]):
            warnings.append(str(fork_timeout))
        fork_tolerance = 0.02 if fork_timeout is None else min(0.02, abs(forward)/2)
        if error > fork_tolerance:
            warnings.append(f"{key} 架进叉里程计终点误差 {100*error:.2f} cm 超过 {100*fork_tolerance:g} cm")
        if not self.field.insertion_clear(arrived, arrived, self.obstacles, key, carrying=True, yaw=arrived[2]):
            warnings.append("载货外廓与墙体或其他货架净空不足")
        if warnings:
            self.confirm_override("，".join(warnings) + "，默认取消举升", f"在当前位置举升 {key} 架")
        if fork_timeout is not None:
            self.log("translation_timeout_accepted", request_id=fork_timeout.request_id, stage=self.stage,
                     position_error_m=error, yaw_error_rad=fork_timeout.yaw_error_rad, tolerance_m=fork_tolerance,
                     operator_confirmed=bool(warnings), pose=arrived)
        self.stage_at("举升", rack=key, pose=arrived)
        self.robot.servo(True)
        del self.obstacles[key]

    def deliver(self, key, index, withdrawal=None, *, next_key=None):
        pre, drop = self.field.drop_approach(index), self.field.drop(index)
        start = self.pose()
        exit_pose = reverse_delivery_exit(self.field, key, start)
        reverse_yaw = None
        turn_goal = None
        transport_goal = drop if abs(wrap(self.field.start[2]-drop[2])) < 1e-8 else pre
        if exit_pose is not None:
            reverse_yaw = exit_pose[2]
            turn_goal = loaded_diagonal_turn(self.cfg, self.field, start, drop, self.obstacles)
            if turn_goal is None:
                self.stage_at("沿进叉线倒回红点", rack=key)
                self.move_to(exit_pose, hold_yaw=reverse_yaw)
                start = self.pose()
                turn_goal = loaded_diagonal_turn(self.cfg, self.field, start, drop, self.obstacles)
        if turn_goal is not None:
            transport_goal = turn_goal
            self.stage_at("D 架斜移掉头至卸货线", rack=key, slot=index+1)
            self.move_turn(start, turn_goal)
        else:
            if reverse_yaw is not None:
                pre = loaded_turn_position(self.field, pre, drop, reverse_yaw, self.obstacles)
                transport_goal = (*pre[:2], reverse_yaw)
            self.stage_at("倒车运往卸货预备位" if reverse_yaw is not None else "运往卸货位", rack=key, slot=index+1)
            self.navigate(transport_goal, rack=key, hold_yaw=reverse_yaw)
            if reverse_yaw is not None:
                self.stage_at("卸货预备位转向卸货方向", rack=key)
                self.face(drop[2])
        if transport_goal[:2] != drop[:2]:
            self.stage_at("进入卸货位", rack=key, slot=index+1)
        if transport_goal[:2] != drop[:2] or self.cfg["wall_fix"]["enabled"]:
            self.fix_from_walls()
            self.move_to(drop, precision=turn_goal is None, hold_yaw=drop[2], straight_finish=turn_goal is not None)
        self.stage_at("放下", rack=key, slot=index+1)
        placed = self.field.dropped_obstacle(key, index, self.pose(), confirm_override=self.confirm_override)
        self.robot.servo(False)
        self.obstacles[key] = placed
        self.delivered.append(key)
        self.log("delivered", rack=key, slot=index+1, load_sensor_confirmed=False, center=self.obstacles[key][:2],
                 pose=self.pose(), count=len(self.delivered))
        released = self.pose()
        combined = combined_withdrawal(self.field, key, released, withdrawal, self.obstacles)
        retreat = self.field.drop_withdrawal if combined is None else combined
        c_transfer = None
        if key == "B" and next_key == "C" and withdrawal is None:
            c_transfer = c_approach_withdrawal(self.field, released, self.field.approach("C"), self.obstacles)
            if c_transfer is not None:
                retreat = c_transfer
        self.stage_at("退叉", rack=key, reverse_m=retreat)
        exit_pose = _field_shift(released, -retreat)
        if not self.field.withdrawal_clear(released, exit_pose, self.obstacles, key):
            self.confirm_override(f"{key} 架直退通道或退出位置净空不足",
                                  f"沿当前车身方向直退 {100*retreat:.1f} cm")
        if c_transfer is not None:
            self.translate(-retreat, 0., tolerance_m=TRANSIT_TOLERANCE_M)
        else:
            self.translate(-retreat, 0., tolerance_m=TRANSIT_TOLERANCE_M, withdrawal=True)
        parked = self.pose()
        if not self.field.segment_clear(parked, parked, self.obstacles, yaw=parked[2]):
            self.confirm_override(f"{key} 架退叉后里程计仍在障碍物范围内", "接受当前停车位置为已退出，结束退叉")
        if withdrawal is not None and (combined is None
                or math.dist(parked[:2], withdrawal[:2]) > TRANSIT_TOLERANCE_M
                or not end_motion_clear(self.field, parked, self.obstacles, end_sidestep(self.field, index))):
            self.stage_at("后退至 END 横移起点", rack=key)
            self.face(drop[2], correction=True)
            yaw = self.pose()[2]
            sidestep = end_sidestep(self.field, index)
            if not end_motion_clear(self.field, (*withdrawal[:2], yaw), self.obstacles, sidestep):
                # An IMU residual within the driving deadband shifts the far end
                # of a body-left slide. Compensate along the withdrawal axis.
                offset = sidestep * math.sin(yaw - drop[2])
                adjusted = _field_shift(withdrawal, offset)
                if end_motion_clear(self.field, (*adjusted[:2], yaw), self.obstacles, sidestep):
                    withdrawal = adjusted
                else:
                    self.confirm_override("预计从横移起点左移或转向的净空不足",
                                          "按原计划驶至 END 横移起点，在实际停车位置重新检查横移和转向")
            self.move_to(withdrawal, precision=True, hold_yaw=drop[2])

    def run(self, order, start_view, end_views, final_withdrawal):
        self.robot.ready()
        self.robot.servo(False)
        self.vision.evidence(self.scan_start(start_view))
        self.log("started", order=order)
        self.stage_at("原地右转 50° 回正")
        self.face(self.field.start[2])
        for step, key in enumerate(order):
            self.pickup(key)
            next_key = order[step+1] if step+1 < len(order) else None
            self.deliver(key, drop_index(self.field, key, order), final_withdrawal if next_key is None else None,
                         next_key=next_key)
        self.vision.evidence(self.scan_end(end_views, order[-1] if final_withdrawal is not None else None))
        self.robot.wait(0)
        self.stage_at("完成")


class SimRobot:
    """A holonomic kinematic fixture. Tracks ideal encoder motion and a slipping chassis separately."""
    def __init__(self, cfg, log):
        self.cfg, self.log = cfg["robot"], log
        self.odom = list(cfg["field"]["start_pose"])
        self.size = cfg["field"]["size_m"]
        self.actual = list(self.odom)
        self.elapsed, self.carrying = 0., False

    def ready(self, require_servo=True):
        self.log("robot_ready", pose=self.odom, simulated=True)
        self.log("heading_anchor", enabled=self.cfg["imu_heading"], map_yaw_rad=self.actual[2], simulated=True)

    def wait(self, seconds):
        self.elapsed += seconds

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

    def move(self, dx, dy, dyaw, *, docking=False, precision=False, turnaround=False, verify_heading=False, withdrawal=False):
        check_move(dx, dy, dyaw, docking=docking, turnaround=turnaround)
        speed, angular = move_limits(self.cfg, docking=docking, precision=precision, turnaround=turnaround,
                                     carrying=self.carrying, withdrawal=withdrawal)
        wheel_dx = dx*self.cfg["translation_scale_x"]
        wheel_dy = dy*self.cfg["translation_scale_y"]
        self.log("move_sent", dx_m=wheel_dx, dy_m=wheel_dy, target_forward_m=dx, target_left_m=dy, dyaw_rad=dyaw, docking=docking,
                 carrying=self.carrying, pose=self.pose(), true_pose=tuple(self.actual),
                 max_linear_mps=speed, max_angular_rad_s=angular)
        self.wait(0.18 + max(math.hypot(wheel_dx, wheel_dy)/speed, abs(dyaw)/angular))
        # The virtual floor uses the nominal calibration, independent of the run's field.json.
        actual_forward = 0.988 * wheel_dx / DEFAULT_ROBOT["translation_scale_x"]
        actual_left = 0.988 * wheel_dy / DEFAULT_ROBOT["translation_scale_y"]
        for pose, forward, left in ((self.odom, dx, dy), (self.actual, actual_forward, actual_left)):
            heading = self.pose()[2] if pose is self.odom else pose[2]
            wx, wy = rotated(forward, left, heading)
            pose[:] = [pose[0]+wx, pose[1]+wy, pose[2]+dyaw]
        # Small residual slip after board heading hold. Only the simulated gyro sees it.
        self.actual[2] += math.radians(0.09) * math.hypot(dx,dy)
        self.log("odometry", pose=self.pose(), true_pose=self.actual, carrying=self.carrying, simulated_s=self.elapsed)
        if docking:
            return self.pose()

    def servo(self, up):
        speed = servo_speed(self.cfg, up)
        self.wait(abs(self.cfg["up_angle_deg"]-self.cfg["down_angle_deg"])/speed
                  + speed/180. + self.cfg["servo_settle_s"])
        self.carrying = bool(up)

    def stop(self):
        pass


class SimVision:
    """Synthetic landmarks exercise the same docking controller without generating competition evidence."""
    def __init__(self, field, cfg, robot, log):
        from rack_qr_scan import camera_to_body_rotation

        self.field, self.task, self.robot, self.log = field, cfg["task"], robot, log
        self.cfg, self.config = cfg, cfg["vision"]
        self.mount = planning_camera_mount(cfg)
        self.rotation = camera_to_body_rotation(self.mount)
        self.camera = planning_camera_intrinsics(cfg)
        self.range_model = None

    def ready_metric(self):
        pass

    def _rack_pixels(self, expected):
        from qr_distance import DEFAULT_MODEL, load_model, tag_side_m

        key = expected[4]
        text = f"RACK{key}_SIM1"
        if expected not in ("RACK" + key, text):
            raise VisionTimeout("模拟码文不符")
        if self.range_model is None:
            self.range_model = load_model(DEFAULT_MODEL)
        model, reference = self.range_model, self.task["pixel_dock"]
        width, height = model["width"], model["height"]
        printed_side = tag_side_m(self.config, text)
        # For a front-facing square, 1 / pixel span is linear in bumper distance.
        # The two end marks define an ideal camera; the controller still estimates
        # range independently, using all four marks and the projected corners.
        def pixels_per_metre(curve, gap):
            anchors = model.get(curve, model["anchors"])
            (near_cm, near_px), (far_cm, far_px) = anchors[0], anchors[-1]
            fraction = (100*gap - near_cm) / (far_cm - near_cm)
            inverse_span = 1/near_px + fraction*(1/far_px - 1/near_px)
            if inverse_span <= 0:
                raise VisionTimeout(f"模拟 {expected} 位于镜头后方")
            return 1 / (model["qr_side_m"] * inverse_span)

        px, py, entry = self.field.pickup(key)
        x, y, yaw = self.robot.actual
        nose = self.field.empty_half[0]
        tag_from_pick = nose + reference["gap_m"] - reference["remaining_m"]
        half = printed_side/2
        corners = []
        for side, down in ((half, -half), (-half, -half), (-half, half), (half, half)):
            dx, dy = rotated(tag_from_pick, side, entry)
            forward, left = rotated(px + dx - x, py + dy - y, -yaw)
            if forward <= 0:
                raise VisionTimeout(f"模拟 {expected} 位于镜头后方")
            gap = forward - nose
            # The lens is to the right of the lift axis. Once the QR is centred,
            # a chassis movement to the right brings the lift onto the rack axis.
            u = width/2 - (left + reference["right_m"]) * pixels_per_metre("width_anchors", gap)
            v = height/2 + down * pixels_per_metre("height_anchors", gap)
            if not (1 <= u < width-1 and 1 <= v < height-1):
                raise VisionTimeout(f"模拟 {expected} 四角超出相机视野")
            corners.append((u, v))
        return dict(text=text, width=width, height=height, frame_id=model["frame_id"],
                    corners=corners, simulated=True)

    def observe(self, expected, timeout=4., metric=True):
        self.robot.wait(0.22)
        station = expected in ("START", "END")
        if not metric and not station:
            if (expected.startswith("RACK") and len(expected) > 4
                    and pixel_dock_for(self.cfg, expected[4]) is not None):
                return self._rack_pixels(expected)
            return {"text": expected, "simulated": True}
        if station:
            text = expected
            tx, ty, z = station_tag_point(self.cfg, self.field, expected)
        else:
            key = expected[4]
            text = f"RACK{key}_SIM1"
            if expected not in ("RACK"+key, text):
                raise VisionTimeout("模拟码文不符")
            offset = self.task["rack_tag_at_pickup_m"].get(key, self.task["tag_at_pickup_m"])
            px, py, yaw = self.field.pickup(key)
            mx, my = rotated(*offset[:2], yaw)
            tx, ty = px+mx, py+my
            z = offset[2] if len(offset) == 3 else self.mount["height_m"]
        actual = self.robot.actual
        x, y = rotated(tx-actual[0], ty-actual[1], -actual[2])
        # Invert the same rigid transform used to recover body coordinates from live PnP.
        optical = body_to_optical((x,y,z), self.mount)
        u, v = project_camera_point(self.camera, optical)
        width, height = self.camera["width"], self.camera["height"]
        if not (0 <= u < width and 0 <= v < height):
            raise VisionTimeout(f"模拟 {expected} 超出相机视野")
        if not metric:
            # Project the four corners of the tag on the post's vertical face
            # from the physical (slipping) chassis pose, as seen by the decoder.
            half = self.config["qr_side_overrides_m"].get(expected, self.config["qr_side_m"])/2
            nx, ny = station_face_normal(self.field, expected)
            corners = []
            for across, up in ((-half, half), (half, half), (half, -half), (-half, -half)):
                bx, by = rotated(tx - ny*across - actual[0], ty + nx*across - actual[1], -actual[2])
                point = project_camera_point(self.camera, body_to_optical((bx, by, z+up), self.mount))
                if not (0 <= point[0] < width and 0 <= point[1] < height):
                    raise VisionTimeout(f"模拟 {expected} 四角超出相机视野")
                corners.append(point)
            return dict(text=text, width=width, height=height, corners=corners, simulated=True)
        shifted = [p - 0.001*axis for p,axis in zip(optical, self.rotation[1])]
        du = project_camera_point(self.camera, shifted)[0] - u
        sample = dict(text=text, x=x, y=y, z=z, camera_xyz_m=optical, camera_to_tag_forward_m=x-self.mount["forward_m"],
                      qr_center_x_fraction=u/width, image_dx_per_left_m=du/(0.001*width),
                      fx=self.camera["fx"], width=width, height=height, simulated=True)
        return sample

    def evidence(self, sample):
        self.log("simulated_qr", **sample)


class RunLog:
    def __init__(self, directory, *, dock_debug=False):
        self.directory = directory
        self.live_map = None
        self.dock_debug = dock_debug
        self.stream = (directory/"events.jsonl").open("x", encoding="utf-8", buffering=1)
        self.started = time.monotonic()
        self.start_scan_s = None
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
        if event == "station_verified" and not self.simulated:
            if values["station"] == "START":
                self.start_scan_s = row["t_s"]
            elif values["station"] == "END" and self.start_scan_s is not None:
                row["start_to_end_s"] = round(row["t_s"] - self.start_scan_s, 3)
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
            scan_xy = self.last_xy if self.simulated and self.last_xy is not None else values["pose"][:2]
            self.scans[values["station"]] = (*scan_xy, values["pose"][2])
            message = f"已确认 {values['station']} 二维码"
            if "start_to_end_s" in row:
                message += f"，START → END 实测 {row['start_to_end_s']:.3f} 秒"
            if "lens_distance_m" in values:
                lo, hi = values["range_interval_m"]
                message += (f"，镜头至码心 {100*values['lens_distance_m']:.1f} cm，"
                            f"车体中心至柱心约 {lo:.2f}～{hi:.2f} m")
        elif event == "turnaround_heading":
            direction = "左转" if values["measured_turn_deg"] >= 0 else "右转"
            operation = "D 架载货斜移掉头" if values.get("carrying") else "前往 D 架移动掉头"
            message = (f"{operation}，IMU 实测{direction} {abs(values['measured_turn_deg']):.1f}°，"
                       f"复核场地航向 {values['target_deg']:.1f}°，剩余角差 {values['residual_deg']:+.1f}°")
        elif event == "translation_timeout_accepted":
            basis = "已现场确认" if values["operator_confirmed"] else "在本步容差内"
            message = (f"{values['stage']}：动作 {values['request_id']} 已停稳，"
                       f"估算地面余差 {100*values['position_error_m']:.1f} cm，{basis}，继续")
        elif event == "pre_fork_heading":
            message = (f"{values['rack']} 架右移后复核 IMU，目标 {values['target_deg']:.1f}°，"
                       f"校正前角差 {values['initial_residual_deg']:+.1f}°，进叉前余差 {values['residual_deg']:+.1f}°")
        elif event == "plan":
            message = "任务 " + " → ".join(self.order)
        elif event == "stage" and (self.dock_debug or values["stage"] in
                                  ("起点原地左转 50°", "原地右转 50° 回正", "前往货架", "前移至避柱拐点", "车身右移补偿",
                                   "移动掉头至 D 架扫码位", "D 架斜移掉头至卸货线", "进入卸货位", "直线进叉",
                                   "沿进叉线倒回红点", "倒车运往卸货预备位", "卸货预备位转向卸货方向", "退叉",
                                   "退叉后横移至 END 观察位", "原地左转 45°", "完成")):
            message = values["stage"]
            if "rack" in values and values["stage"] != "D 架斜移掉头至卸货线":
                message += " " + values["rack"]
            if "left_m" in values:
                message += f"（横移 {100*values['left_m']:+g} cm，左为正）"
            if "right_m" in values:
                message += f"（向右 {100*values['right_m']:g} cm）"
            if "reverse_m" in values:
                message += f"（沿当前车身直退 {100*values['reverse_m']:.1f} cm）"
            if "remaining_m" in values:
                message += f"（距举升位 {100*values['remaining_m']:.1f} cm）"
            if values.get("fork_extra_m"):
                message += f"（已含进叉补偿 {100*values['fork_extra_m']:g} cm）"
        elif event == "delivered":
            message = f"{values['rack']} 已送到 {values['slot']} 号位"
        elif event == "fork_travel":
            message = (f"{values['rack']} 架末段进叉目标 {100*values['requested_forward_m']:.1f} cm，"
                       f"底盘指令 {100*values['chassis_forward_m']:.1f} cm，"
                       f"里程计估算地面前进 {100*values['actual_forward_m']:.1f} cm，"
                       f"横移 {100*values['actual_right_m']:+.1f} cm（右为正），"
                       f"终点误差 {100*values['endpoint_error_m']:.2f} cm")
        elif event == "manual_offset_applied":
            if values["requested_right_cm"]:
                message = (f"{values['rack']} 架横移记录：输入 {values['requested_right_cm']:+g} cm，"
                           f"底盘指令 {values['chassis_right_cm']:+g} cm，"
                           f"里程计估算地面横移 {values['actual_right_cm']:+.1f} cm（右为正），开始自动对码")
            else:
                message = f"{values['rack']} 架跳过人工横移，开始自动对码"
        elif event in ("simulated_qr", "vision_evidence") and values.get("rack_alignment"):
            scan = values["rack_alignment"]
            message = f"{values['text']} 已停车扫码，码心位于图宽 {scan['image_x_fraction']:.1%}"
            if "lens_range_m" in scan:
                message += (f"，车头至货架近边 {100*scan['front_gap_m']:.1f} cm，"
                            f"镜头至码心 {100*scan['lens_range_m']:.1f} cm")
            elif "vehicle_gap_cm" in scan:
                message += f"，车头至码面 {scan['vehicle_gap_cm']:.1f} cm"
                if scan.get("extrapolated"):
                    message += "（外推估距）"
        elif event == "dock_error" and (self.dock_debug or "vehicle_gap_cm" in values):
            lateral = values["scan_lateral_error_m"]
            lift_distance = values["forward_m"] + values["fork_extra_m"]
            message = (f"{values['text']} 距举升位 {100*lift_distance:.1f} cm，"
                       f"码心位于图宽 {values['image_x_fraction']:.1%}，需向{'左' if lateral >= 0 else '右'}修正 "
                       f"{100*abs(lateral):.1f} cm")
            if "lens_range_m" in values:
                message += (f"，车头至货架近边 {100*values['front_gap_m']:.1f} cm，"
                            f"镜头至码心 {100*values['lens_range_m']:.1f} cm")
            if "vehicle_gap_cm" in values:
                message += f"，车头至码面 {values['vehicle_gap_cm']:.1f} cm"
                if values.get("extrapolated"):
                    message += "（外推估距）"
        elif event == "camera_centered":
            residual_cm = 100 * abs(values["residual_left_m"])
            message = (f"{values['rack']} 架对码结束，已横移 {values['corrections']} 次，"
                       f"剩余横差 {residual_cm:.1f} cm")
        elif event == "range_model_skipped":
            message = f"跳过卷尺测距复核：{values['reason']}"
        elif event == "failed":
            message = f"{values['stage']} 停止：{values['reason']}"
        elif event == "cancel_unconfirmed":
            message = "未确认底盘已取消动作，请检查现场"
        elif event == "qr_stationary_retry":
            message = (f"{values['expected']} 原地补扫 {values['retry']}/2，"
                       f"本轮最多 {values['timeout_s']:g} 秒")
        elif event == "qr_view_blocked":
            message = f"{values['rack']} 架净空不足，跳过 {values['relative_deg']:+d}°"
        elif event == "qr_search_view" and values["relative_deg"]:
            message = f"{values['rack']} 架转 {values['relative_deg']:+d}° 搜码"
        elif event == "inspect":
            message = values["text"]
            if values["x"] is not None:
                message += f" 前 {values['x']:.3f} / 左 {values['y']:.3f} / 高 {values['z']:.3f} m"
        elif event == "calibration":
            message = f"标定已保存 {values['result']}"
            if "qr_center_x_fraction" in values:
                message += (f"，镜头至码心 {100*values['lens_distance_m']:.1f} cm，"
                            f"码心位于图宽 {values['qr_center_x_fraction']:.1%}")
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
        label(svg, pad+261, 96, "扫码停车位及车头朝向", 13)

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
                    draw(group,"line",x1=sx,y1=sy,x2=sx-13*math.sin(pos[2]),y2=sy-13*math.cos(pos[2]),
                         stroke="#152b44",stroke_width=2.5,stroke_linecap="round")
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
            if parent == "robot." and key == "strafe_distance_scale":
                continue  # Replaced by independent body X and Y compensation.
            # Previous Pi releases stored post colour thresholds in each station.
            if parent in ("stations.START.", "stations.END.") and key in ("color_hsv", "color_min_fraction"):
                continue
            if key not in target:
                raise ValueError(f"未知配置项 {parent}{key}")
            if parent == "task." and key == "pixel_dock" and value is None:
                target[key] = None
            elif isinstance(target[key], dict) and target[key]:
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
            task = saved["task"]
            if "max_map_correction_m" in task and "rack_relocalization_tolerance_m" not in task:
                # Older field files used one setting for both the QR pose fix
                # and the visual approach limits. Retain a tuned legacy value.
                if task["max_map_correction_m"] != 0.16:
                    task["rack_relocalization_tolerance_m"] = task["max_map_correction_m"]
                if task.get("qr_timeout_s") == 4.0:
                    task["qr_timeout_s"] = DEFAULT_TASK["qr_timeout_s"]
            task.pop("search_yaw_deg", None)
            task.pop("time_limit_s", None)
            task.pop("handoff_m", None)  # superseded by the calibrated optical working range
            task.pop("return_reverse_extra_m", None)  # retired fixed return-leg compensation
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


def ready_pixel_dock(vision, cfg, racks):
    from qr_distance import DEFAULT_MODEL, load_model

    try:
        model = getattr(vision, "range_model", None) or load_model(DEFAULT_MODEL)
    except FileNotFoundError as exc:
        raise ValueError(f"找不到卷尺测距模型 {DEFAULT_MODEL}，请安装更新包或重新标定尺距") from exc
    settings = cfg["vision"]
    for key in racks:
        side = settings["qr_side_overrides_m"].get("RACK"+key, settings["qr_side_m"])
        if not math.isclose(side, model["qr_side_m"]):
            raise ValueError(f"{key} 架的码边长与测距模型不一致")
    vision.range_model = model
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        msg = vision.image
        if msg is not None:
            stamp = msg.header.stamp
            age = (vision.node.get_clock().now().nanoseconds - (stamp.sec*10**9 + stamp.nanosec)) / 1e9
            if 0 <= age <= settings["max_age_s"]:
                if (msg.width, msg.height, msg.header.frame_id) != (model["width"], model["height"], model["frame_id"]):
                    raise ValueError("当前画幅或相机坐标系与卷尺测距模型不符")
                return
        vision.robot.wait(0.02)
    raise VisionCalibrationError("相机没有可用的新画面，请保持 bash lab.sh up 运行")


def save_shared_dock(path, offset, calibrated_cfg, *, key="tag_at_pickup_m"):
    """Patch only the measured value in the field file, including older partial configurations."""
    path = path.resolve(strict=True)
    before = path.read_bytes()
    if load_config(path) != calibrated_cfg:
        raise ValueError("测量期间场地配置已更改，请按当前配置重新标定")
    saved = json.loads(before)
    saved.setdefault("task", {})[key] = offset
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
    validate_scan_view(cfg["vision"])
    missing_mount = not station_metric_enabled(cfg)
    for name in ("qr_timeout_s", "dock_tolerance_m",
                 "max_visual_step_m", "max_map_correction_m", "rack_relocalization_tolerance_m"):
        if type(t[name]) not in (int,float) or not math.isfinite(t[name]) or t[name] <= 0:
            raise ValueError(f"task.{name} 须为正数")
    if type(t["fork_extra_m"]) not in (int, float) or not math.isfinite(t["fork_extra_m"]) or t["fork_extra_m"] < 0:
        raise ValueError("task.fork_extra_m 须为非负有限数")
    if (type(t["max_iterations"]) is not int or t["max_iterations"] < 1
            or not 0.008 < t["dock_tolerance_m"] <= 0.03):
        raise ValueError("检查对接容差与对正次数")
    if not 0.5 <= t["axis_deadband_deg"] <= 2.5 < t["axis_max_realign_deg"] <= 10.:
        raise ValueError("请检查停车修正的航向死区与最大允许误差")
    if not isinstance(t["rack_tag_at_pickup_m"], dict) or set(t["rack_tag_at_pickup_m"])-set("ABCD"):
        raise ValueError("rack_tag_at_pickup_m 只接受 A/B/C/D 货架编号")
    for key in letters:
        reference = pixel_dock_for(cfg, key)
        if reference is not None:
            if (not isinstance(reference, dict)
                    or any(type(reference.get(k)) not in (int, float) or not math.isfinite(reference[k])
                           for k in ("gap_m", "remaining_m", "right_m"))
                    or reference["gap_m"] <= 0 or reference["remaining_m"] < 0):
                raise ValueError("task.pixel_dock 需要有效的参考尺距、进叉距离和右移补偿（米）")
            continue
        if not simulate and missing_mount:
            raise ValueError(f"{key} 架缺少像素对接参考，请先运行 bash lab.sh offset")
        offset = t["rack_tag_at_pickup_m"].get(key, t["tag_at_pickup_m"])
        if offset is None and simulate:
            offset = t["rack_tag_at_pickup_m"][key] = planning_rack_tag(cfg, key)
        if offset is None:
            raise ValueError(f"缺少货架 {key} 的对接偏移，请先运行 calibrate-dock")
        if len(offset) not in (2, 3):
            raise ValueError("对接偏移需要前、左两个坐标，可选第三个坐标为码中心高度")
        _field_vector(offset, len(offset), "tag_at_pickup_m")
    validate_robot(cfg["robot"])
    if not cfg["robot"]["imu_heading"]:
        raise ValueError("二维码闭环对接需要开启 robot.imu_heading")
    wall_fix(cfg["field"]["start_pose"], [], cfg["field"]["size_m"], cfg["wall_fix"])


class CameraWait:
    def __init__(self, node):
        self.node = node

    def wait(self, seconds):
        import rclpy
        if not rclpy.ok():
            raise RuntimeError("ROS 已关闭")
        rclpy.spin_once(self.node, timeout_sec=seconds)

    poll = wait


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
            p.add_argument("--prompt-offset", action="store_true", help="半交互：架前输入横移，软件检查异常时停车等候决定")
        if mode == "run":
            p.add_argument("--web", action="store_true", help="启动本机实车导航网页")
        if mode in ("plan","simulate","run"):
            p.add_argument("--racks", default=RACK_ORDER, help="参与的货架，默认按 A、B、C、D 搬运")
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
            if args.mode == "plan":
                validate_scan_view(cfg["vision"])
            else:
                validate_task(cfg, letters, simulate)
        if args.mode not in ("plan", "simulate"):
            import rclpy
            from rclpy.signals import SignalHandlerOptions
            rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
            node = rclpy.create_node("rack_mission" if args.mode=="run" else "rack_camera_check")
            vision = Vision(cfg, log, node, CameraWait(node), directory)
            if args.mode == "run":
                if station_metric_enabled(cfg):
                    cfg["vision"]["intrinsics"] = vision.ready_metric()
                    log("planning_camera", intrinsics=cfg["vision"]["intrinsics"])
                pixel_racks = [key for key in letters if pixel_dock_for(cfg, key) is not None]
                if pixel_racks:
                    ready_pixel_dock(vision, cfg, pixel_racks)
        if args.mode in ("plan","simulate","run"):
            order = tuple(letters if args.fixed_order else (key for key in RACK_ORDER if key in letters))
            start_view = station_geometry(cfg, field, "START")[2]
            end_views = ([] if len(order) == len(RACK_ORDER) and drop_index(field, order[-1], order) in (2, 3)
                         else station_view_candidates(cfg, field, log))
            legs = []
            distance, final_withdrawal, first_end = delivery_plan(field, order, end_views,
                                                                  start_view=start_view, cfg=cfg, legs=legs)
            end_views = [first_end]+[p for p in end_views if p != first_end]
            log("plan", order=order, slots={k:drop_index(field,k,order)+1 for k in order},
                rack_scan_poses={k:field.approach(k) for k in order},
                nominal_m=round(distance,3), start_view=start_view, end_view=first_end, simulated=simulate,
                end_maneuver="sidestep_turn" if final_withdrawal is not None else "alternate_view",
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
        elif args.mode == "run":
            robot = Robot(cfg, log, node, require_lidar=not args.no_lidar)
            vision.robot = robot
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
            calibrating = args.mode == "calibrate-dock"
            pixel_calibration = calibrating and not station_metric_enabled(cfg)
            if pixel_calibration:
                from qr_distance import capture_stationary, estimate_sample_cm

                sample = capture_stationary(vision, target, args.timeout)
                ready_pixel_dock(vision, cfg, sample["text"][4])
                gap_m = estimate_sample_cm(vision.range_model, sample, cfg["vision"]) / 100
            else:
                sample = vision.observe(target, args.timeout, metric=calibrating or args.metric)
            vision.evidence(sample)
            if calibrating:
                rack = sample["text"][4]
                if pixel_calibration:
                    field_name = "pixel_dock"
                    reference = cfg["task"]["pixel_dock"] or DEFAULT_TASK["pixel_dock"]
                    offset = dict(gap_m=gap_m, remaining_m=args.remaining_m, right_m=reference["right_m"])
                    patch = {"task": {field_name: offset}}
                    detail = dict(vehicle_gap_cm=100*gap_m, remaining_m=args.remaining_m, right_cm=offset["right_m"]*100)
                else:
                    field_name = "tag_at_pickup_m"
                    offset = [round(sample["x"]-args.remaining_m, 5), round(sample["y"], 5), round(sample["z"], 5)]
                    patch = {"task": {field_name: offset} if args.save_shared else {"rack_tag_at_pickup_m": {rack: offset}}}
                    detail = dict(lens_distance_m=math.hypot(*sample["camera_xyz_m"]),
                                  qr_center_x_fraction=sample["qr_center_x_fraction"])
                fragment = directory/"dock_offset.json"
                fragment.write_text(json.dumps(patch, indent=2), encoding="utf-8")
                if args.save_shared:
                    save_shared_dock(args.config, offset, cfg, key=field_name)
                log("calibration", text=sample["text"], merge_into_config=patch,
                    result=str(args.config if args.save_shared else fragment),
                    overrides=sorted(cfg["task"]["rack_tag_at_pickup_m"]) if args.save_shared and not pixel_calibration else [],
                    **detail)
            else:
                log("inspect", **{k:v for k,v in sample.items() if not k.startswith("_")})
        else:
            mission = Mission(cfg, field, robot, vision, log, prompt_offset=args.prompt_offset)
            mission.run(order, start_view, end_views, final_withdrawal)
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

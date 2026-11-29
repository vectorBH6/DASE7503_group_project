#!/usr/bin/env python3
"""货架二维码闭环对接。在架前摆正车头，运行 rack_qr_scan.py simulate 或 run --help。"""

import importlib.util
import itertools
import json
import math
import re
import tempfile
import time
import uuid
from pathlib import Path


POST_STRAFE_HEADING_RACKS = ("C", "D")


class VisionTimeout(RuntimeError):
    """The camera did not return a stable matching observation in time."""

    def __init__(self, message, *, can_search=True, has_fresh_frames=False):
        super().__init__(message)
        self.can_search = can_search
        self.has_fresh_frames = has_fresh_frames


def rotated(x, y, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return c*x - s*y, s*x + c*y


def observe_target(mission, expected, *, metric):
    """Read the expected code at the current stop; a retry never repeats a move."""
    timeout = mission.cfg["task"]["qr_timeout_s"]
    retries = 0
    while True:
        try:
            sample = mission.vision.observe(expected, timeout=timeout, metric=metric)
        except VisionTimeout as exc:
            if exc.has_fresh_frames and expected.startswith("RACK") and not mission.prompt_offset and retries < 2:
                retries += 1
                timeout = min(2., timeout)
                mission.log("qr_stationary_retry", expected=expected, retry=retries, timeout_s=timeout)
                continue
            reason = str(exc)
        else:
            if Vision._matches(expected, sample["text"]):
                return sample
            reason = f"{expected} 码文不符，实际为 {sample['text']}"
        mission.confirm_retry(reason, f"保持停车，重新读取 {expected} 二维码")


def camera_to_body_rotation(mount):
    """Map optical right/down/forward to body forward/left/up for the measured mount."""
    yaw, pitch, roll = (math.radians(mount[k]) for k in ("yaw_left_deg", "pitch_down_deg", "roll_deg"))
    columns = []
    for x, y, z in ((0., -1., 0.), (0., 0., -1.), (1., 0., 0.)):
        y, z = rotated(y, z, roll)
        x, z = rotated(x, z, -pitch)
        x, y = rotated(x, y, yaw)
        columns.append((x, y, z))
    return tuple(zip(*columns))


def rack_front_gap(field, key, pick_forward_m, body_yaw):
    """Signed gap along the entry axis from the chassis nose to the near rack edge."""
    entry = field.entry_yaws[key]
    rack_angle, body_angle = field.rack_yaws[key] - entry, body_yaw - entry
    rack_extent = abs(math.cos(rack_angle))*field.half_depth + abs(math.sin(rack_angle))*field.half_width
    body_extent = abs(math.cos(body_angle))*field.empty_half[0] + abs(math.sin(body_angle))*field.empty_half[1]
    return pick_forward_m + field.lift_offset[0] - rack_extent - body_extent


def _can_search_at(mission, key, pick, offset, pose):
    settings = mission.cfg["vision"]
    mount = getattr(mission.vision, "mount", settings["mount"])
    pick_forward, pick_left = rotated(pick[0]-pose[0], pick[1]-pose[1], -pick[2])
    gap = rack_front_gap(mission.field, key, pick_forward, pose[2])
    tx, ty = rotated(pick_forward+offset[0], pick_left+offset[1], pick[2]-pose[2])
    dz = offset[2]-mount["height_m"] if len(offset) == 3 else 0.
    lens_range = math.hypot(tx-mount["forward_m"], ty-mount["left_m"], dz)
    return (gap >= settings["rack_front_gap_min_m"]-1e-7 and
            lens_range >= settings["qr_scan_distance_m"]-settings["qr_scan_tolerance_m"]-1e-7)


def _find_rack(mission, key, pick, offset, *, fixed_yaw=None):
    expected = "RACK" + key
    x, y, initial = mission.pose()
    if not _can_search_at(mission, key, pick, offset, (x, y, initial)):
        raise RuntimeError(f"{key} 当前车头净距或镜头距离不足，请从规划扫码位开始")
    blocked = []
    for degrees in ((0,) if fixed_yaw is not None else (0, 30, -30)):
        yaw = fixed_yaw if fixed_yaw is not None else initial + math.radians(degrees)
        if abs(math.remainder(yaw-initial, math.tau)) > 1e-7:
            if (not _can_search_at(mission, key, pick, offset, (x, y, yaw)) or
                    not mission.field.turn_clear(mission.pose(), yaw, mission.obstacles, mission.robot.carrying)):
                blocked.append(degrees)
                mission.log("qr_view_blocked", rack=key, relative_deg=degrees)
                continue
            mission.face(yaw)
        mission.log("qr_search_view", rack=key, relative_deg=degrees)
        try:
            sample = mission.vision.observe(expected, timeout=mission.task["qr_timeout_s"], metric=True)
        except VisionTimeout as exc:
            if not exc.can_search:
                raise
            if degrees:
                mission.face(initial)
            continue
        if not re.fullmatch(expected + r"_[A-Za-z0-9]{4}", sample["text"]):
            raise RuntimeError(f"期望 {expected}，实际读到 {sample['text']}")
        return sample, mission.pose()
    detail = f"，净空不足跳过的角度 {blocked}" if blocked else ""
    raise RuntimeError(f"搜索结束，仍未读到 {expected}{detail}")


def _rack_error(sample, observed_yaw, rack_yaw, offset):
    # Rotate the observed tag vector first. The calibrated offset is in the
    # aligned rack frame, even when the camera observed the tag from the side.
    x, y = rotated(sample["x"], sample["y"], observed_yaw - rack_yaw)
    error = x - offset[0], y - offset[1]
    if not all(math.isfinite(v) for v in error):
        raise ValueError("二维码定位坐标无效")
    return error


def _fix_rack_pose(mission, key, text, pick, pose, error):
    dx, dy = rotated(*error, pick[2])
    correction = (pick[0]-pose[0]-dx, pick[1]-pose[1]-dy)
    if math.hypot(*correction) > mission.task["rack_relocalization_tolerance_m"]:
        mission.confirm_override(f"{key} 架视觉位置与地图相差 {100*math.hypot(*correction):.1f} cm",
                                 f"采用 {text} 的视觉位置更新地图定位")
    mission.shift[0] += correction[0]
    mission.shift[1] += correction[1]
    mission.log("qr_map_fix", text=text, correction_m=correction, pose=mission.pose())


def _step(mission, key, forward, left):
    limit = mission.task["max_visual_step_m"]
    forward, left = (max(-limit, min(limit, v)) for v in (forward, left))
    x, y, yaw = mission.pose()
    dx, dy = rotated(forward, left, yaw)
    if not mission.field.segment_clear((x, y), (x+dx, y+dy), mission.obstacles,
                                       mission.robot.carrying, yaw=yaw):
        mission.confirm_override(f"{key} 架前修正路径净空不足",
                                 f"执行本次微调，前向 {100*forward:+.1f} cm、左向 {100*left:+.1f} cm")
    mission.translate(forward, left, precision=True)


def validate_scan_view(settings):
    for key in ("qr_scan_distance_m", "qr_scan_tolerance_m", "rack_target_x_fraction",
                "rack_target_x_tolerance", "rack_front_gap_min_m", "rack_front_gap_max_m"):
        if type(settings[key]) not in (int, float) or not math.isfinite(settings[key]):
            raise ValueError(f"vision.{key} 须为有限数")
    if not 0 < settings["qr_scan_tolerance_m"] < settings["qr_scan_distance_m"]:
        raise ValueError("扫码距离和距离容差须为正数，容差须小于目标距离")
    if not 0 < settings["rack_front_gap_min_m"] < settings["rack_front_gap_max_m"]:
        raise ValueError("货架扫码的车头净距范围须满足 0 < 最小距离 < 最大距离")
    target, tolerance = settings["rack_target_x_fraction"], settings["rack_target_x_tolerance"]
    if not (0 < target < 1 and 0 < tolerance < min(target, 1-target)):
        raise ValueError("货架瞄准位置及容差须在图像宽度内，以 0 至 1 的比例表示")


def _scan_range_step(settings, camera_range, camera_forward, gap, yaw_error, min_advance=-math.inf):
    """Choose a body-forward correction satisfying both independent working ranges."""
    target, tol = settings["qr_scan_distance_m"], settings["qr_scan_tolerance_m"]
    crossed = max(0., camera_range**2-camera_forward**2)
    along = math.cos(yaw_error)
    if (not math.isfinite(camera_forward) or not 0 < camera_forward <= camera_range+1e-7
            or along <= 0 or crossed >= (target+tol)**2):
        raise ValueError("当前车头方向或镜头与码心的位置不允许沿车头调整到扫码位")
    # Advancing by s changes the forward camera component by -s and the
    # near-edge gap by -s*cos(yaw_error), including for an oblique scan.
    lower = max(camera_forward - math.sqrt((target+tol)**2-crossed),
                (gap-settings["rack_front_gap_max_m"])/along, min_advance)
    upper = min(camera_forward - math.sqrt(max(0., (target-tol)**2-crossed)),
                (gap-settings["rack_front_gap_min_m"])/along)
    if lower > upper+1e-8:
        raise VisionCalibrationError("镜头距离与车头到货架近边的距离没有共同可达的扫码位，请核对码的位置")
    nominal = camera_forward-math.sqrt(max(0., target**2-crossed))
    padding = min(0.006, max(0., (upper-lower)/2))
    return max(lower+padding, min(upper-padding, nominal))


def pixel_handoff_moves(pose, forward, right, transfer):
    """Body-axis moves from the centred camera line to the final insertion."""
    x, y, yaw = pose
    # Beside START the planned elbow is the first place where it is safe to
    # cross onto the fork line. Keep the centred camera line up to that elbow.
    before_right = 0.
    if len(transfer) > 1:  # Side-view plans have an elbow before crossing to the fork line.
        elbow = transfer[0]
        before_right = max(0., rotated(elbow[0]-x, elbow[1]-y, -yaw)[0])
    if before_right >= forward:
        raise ValueError("扫码后的对中通道超过举升位")
    return ((before_right, 0.), (0., -right))


def _pixel_handoff(mission, key, forward, right):
    """Return the QR-measured travel still to drive after the camera compensation."""
    field = mission.field
    scan_pose = mission.pose()
    for dx, dy in pixel_handoff_moves(scan_pose, forward, right, field.scan_transfers[key]):
        if not (dx or dy):
            continue
        x, y, yaw = mission.pose()
        vx, vy = rotated(dx, dy, yaw)
        if dy:
            mission.stage_at("车身右移补偿", rack=key, right_m=right)
            action = f"向右补偿 {100*right:g} cm"
        else:
            mission.stage_at("前移至避柱拐点", rack=key)
            action = f"直行 {100*dx:.1f} cm 到避柱拐点"
        if not field.segment_clear((x, y), (x+vx, y+vy), mission.obstacles, yaw=yaw):
            mission.confirm_override(f"{key} 架扫码后实测路径净空不足", action)
        check_heading = bool(dy) and key in POST_STRAFE_HEADING_RACKS
        mission.translate(dx, dy, precision=True, verify_heading=check_heading)
        if check_heading:
            axis = field.pickup_yaw(key)
            before = mission.pose()
            mission.stage_at("进叉前复核 IMU 航向", rack=key, pose=before)
            mission.face(axis, correction=True, max_residual_deg=mission.task["axis_deadband_deg"])
            after = mission.pose()
            mission.log("pre_fork_heading", rack=key, target_deg=math.degrees(axis),
                        initial_residual_deg=math.degrees(math.remainder(axis-before[2], math.tau)),
                        residual_deg=math.degrees(math.remainder(axis-after[2], math.tau)))
    pose = mission.pose()
    advanced, _ = rotated(pose[0]-scan_pose[0], pose[1]-scan_pose[1], -scan_pose[2])
    remaining = forward - advanced
    if remaining <= 0:
        raise RuntimeError(f"{key} 架已走完扫码测得的前进距离，请核对举升位")
    mission.log("fork_line_ready", rack=key, pose=pose, qr_forward_m=forward,
                advanced_m=advanced, remaining_m=remaining)
    return remaining


def _scan_pixel_dock(mission, key, dock, scan_only):
    from qr_distance import apparent_dimensions, estimate_sample, rack_far_margin_cm, tag_side_m

    settings, task = mission.cfg["vision"], mission.task
    pick = mission.field.pickup(key)
    axis = mission.field.pickup_yaw(key)
    pinned = "RACK" + key
    max_moves = min(5, task["max_iterations"])
    for moves in range(max_moves+1):
        mission.face(axis, correction=moves > 0, at_rack=True)
        while True:
            sample = observe_target(mission, pinned, metric=False)
            text = pinned = sample["text"]
            model = getattr(mission.vision, "range_model", None)
            if model is None:
                raise VisionCalibrationError("请先部署 qr_distance_runs/model.json")
            try:
                far_margin_cm = rack_far_margin_cm(model)
                gap_cm, extrapolated = estimate_sample(model, sample, settings, far_margin_cm=far_margin_cm)
            except ValueError as exc:
                mission.confirm_retry(str(exc), f"保持停车，重新读取 {text} 并估距")
                continue
            break
        gap = gap_cm / 100
        if not settings["rack_front_gap_min_m"]-1e-8 <= gap <= settings["rack_front_gap_max_m"]+far_margin_cm/100+1e-8:
            mission.confirm_override(f"{key} 架车头至码面 {gap_cm:.2f} cm 超出配置的扫码范围",
                                     f"按本次测得的 {gap_cm:.2f} cm 继续计算对接位置")
        forward = dock["remaining_m"] + gap - dock["gap_m"]
        tag_width, _, _ = apparent_dimensions(sample)
        metres_per_px = tag_side_m(settings, text) / tag_width
        center_px = sum(point[0] for point in sample["corners"]) / 4
        image_x = center_px / sample["width"]
        center_left = (sample["width"]/2 - center_px) * metres_per_px
        if not math.isfinite(forward) or forward <= 0:
            raise RuntimeError(f"{key} 架缺少有效的前向进叉距离")
        if abs(center_left) > task["max_map_correction_m"]:
            mission.confirm_override(f"{key} 架对中横差 {100*center_left:+.1f} cm 超出可修正范围",
                                     "采用本次码心观测计算下一步")
        # At camera centre the chassis is still right_m to the left of the fork line.
        left = center_left - dock["right_m"]
        pose = mission.pose()
        _fix_rack_pose(mission, key, text, pick, pose, rotated(forward, left, pose[2]-pick[2]))
        alignment = dict(vehicle_gap_cm=gap_cm, extrapolated=extrapolated, image_x_fraction=image_x, target_x_fraction=0.5,
                         scan_lateral_error_m=center_left, remaining_m=forward,
                         right_compensation_m=dock["right_m"], scan_yaw_rad=pose[2])
        mission.log("dock_error", text=text, forward_m=forward, fork_extra_m=task["fork_extra_m"],
                    left_m=left, pose=mission.pose(), **alignment)
        if abs(center_left) > task["dock_tolerance_m"]:
            if moves < max_moves:
                _step(mission, key, 0., center_left)
                continue
            mission.confirm_override(f"{key} 架已修正 {moves} 次，剩余横差 {100*center_left:+.1f} cm 超过进叉容差",
                                     "接受本次对码结果" if scan_only else "结束对码，按目前横差继续车身补偿和进叉")
        mission.log("camera_centered", rack=key, corrections=moves, residual_left_m=center_left,
                    within_image_tolerance=abs(image_x-0.5) <= settings["rack_target_x_tolerance"])
        sample["rack_alignment"] = alignment
        mission.vision.evidence(sample)
        if scan_only:
            return forward
        return _pixel_handoff(mission, key, forward, dock["right_m"])


def station_metric_enabled(cfg):
    return all(cfg["vision"]["mount"].get(key) is not None for key in DEFAULT_VISION["mount"])


def pixel_dock_for(cfg, key):
    task = cfg["task"]
    offset = task["rack_tag_at_pickup_m"].get(key, task["tag_at_pickup_m"])
    if offset is not None and station_metric_enabled(cfg):
        return None
    return task["pixel_dock"]


def scan_and_approach(mission, key, *, scan_only=False):
    """Scan from rest. Return the measured remaining travel at the visual handoff."""
    task = mission.task
    settings = mission.cfg["vision"]
    target_range = settings["qr_scan_distance_m"]
    target_x = settings["rack_target_x_fraction"]
    if not mission.cfg["robot"]["imu_heading"]:
        raise ValueError("二维码闭环对接需要开启 robot.imu_heading")
    pixel_dock = pixel_dock_for(mission.cfg, key)
    if pixel_dock is not None:
        return _scan_pixel_dock(mission, key, pixel_dock, scan_only)
    pick = mission.field.pickup(key)
    axis = pick[2]
    transfer = bool(mission.field.scan_transfers.get(key))
    pickup_yaw = mission.field.pickup_yaw(key)
    scan_yaw, nominal_left = pickup_yaw, 0.
    if transfer:
        scan_x, scan_y, scan_yaw = mission.field.approach(key)
        # At the oblique observation pose the nose points toward the front tag.
        # The lift centre is farther into the rack, so its lateral offset is nonzero.
        _, nominal_left = rotated(pick[0]-scan_x, pick[1]-scan_y, -scan_yaw)
    offset = task["rack_tag_at_pickup_m"].get(key, task["tag_at_pickup_m"])
    if offset is None:
        raise ValueError(f"缺少货架 {key} 的实测对接偏移，请先运行 calibrate-dock")
    sample, observed = _find_rack(mission, key, pick, offset, fixed_yaw=scan_yaw if transfer else None)
    pinned = sample["text"]
    error = _rack_error(sample, observed[2], axis, offset)
    _fix_rack_pose(mission, key, pinned, pick, observed, error)

    observed_angle = math.remainder(observed[2] - scan_yaw, math.tau)
    side_view = abs(observed_angle) > math.radians(task["axis_deadband_deg"])
    mission.face(scan_yaw, at_rack=True)
    tol = task["dock_tolerance_m"]
    for iteration in range(task["max_iterations"]+1):
        mission.face(scan_yaw, correction=True, at_rack=True)
        if iteration and not side_view:
            # Reacquire at rest after a correction; use the initial stable sighting
            # immediately if it reports a position too close to keep scanning.
            if not _can_search_at(mission, key, pick, offset, mission.pose()):
                raise RuntimeError(f"{key} 预测车头净距或镜头距离不足，停车结束寻码")
            sample = mission.vision.observe(pinned, timeout=task["qr_timeout_s"], metric=True)
            if sample["text"] != pinned:
                raise RuntimeError(f"已锁定 {pinned}，实际读到 {sample['text']}")
            error = _rack_error(sample, mission.pose()[2], axis, offset)
        pose = mission.pose()
        forward, left = rotated(*error, axis-pose[2])
        lateral_correction = left - nominal_left
        gap = rack_front_gap(mission.field, key, error[0], pose[2])
        measured = {}
        frontal = abs(math.remainder(pose[2]-pickup_yaw, math.tau)) <= math.radians(task["axis_deadband_deg"])
        if not side_view and frontal and "corners" in sample and getattr(mission.vision, "range_model", None) is not None:
            from qr_distance import estimate_sample, rack_far_margin_cm
            model = mission.vision.range_model
            try:
                gap_cm, extrapolated = estimate_sample(model, sample, mission.vision.config,
                                                       far_margin_cm=rack_far_margin_cm(model))
                measured.update(vehicle_gap_cm=gap_cm, extrapolated=extrapolated)
            except ValueError:
                pass  # No comparable ruler sample for this view.
        camera_range = math.hypot(*sample["camera_xyz_m"])
        image_x = sample["qr_center_x_fraction"]
        if not (math.isfinite(camera_range) and camera_range > 0 and 0 <= image_x <= 1):
            raise ValueError("货架二维码的镜头距离或画面位置无效")
        mission.log("dock_error", text=pinned, forward_m=forward, fork_extra_m=task["fork_extra_m"], left_m=left, pose=pose,
                    target_left_m=nominal_left, scan_lateral_error_m=lateral_correction, front_gap_m=gap,
                    lens_range_m=camera_range, target_range_m=target_range,
                    image_x_fraction=image_x, target_x_fraction=target_x, **measured)
        staging = mission.field.rack_staging.get(key, mission.field.staging)
        if (forward <= 0 or forward > staging+task["max_map_correction_m"]
                or abs(left) > task["max_map_correction_m"]):
            raise RuntimeError("视觉对接超出已标定的接近范围")
        too_close = (camera_range < target_range-settings["qr_scan_tolerance_m"]-1e-8 or
                     gap < settings["rack_front_gap_min_m"]-1e-8)
        if not side_view and too_close:
            retreat = _scan_range_step(settings, camera_range, sample["camera_to_tag_forward_m"],
                                       gap, pose[2]-axis)
            if retreat >= 0:
                raise RuntimeError(f"{key} 当前距离过近且没有可行的退让扫码位")
            steps = math.ceil(-retreat / task["max_visual_step_m"])
            for _ in range(steps):
                _step(mission, key, retreat/steps, 0.)
            continue
        if abs(lateral_correction) > tol:
            _step(mission, key, 0., lateral_correction)
            side_view = False
            continue
        # After using a side view, restore the rack heading and reacquire the
        # locked tag before advancing or authorising insertion.
        if side_view:
            side_view = False
            continue
        # An aligned rack can be inserted directly from a verified scan within
        # the configured metric docking distance. An oblique view has a separate transfer.
        min_advance = -math.inf if transfer or scan_only else forward-mission.cfg["robot"]["dock_max_m"]
        in_range = (abs(camera_range-target_range) <= settings["qr_scan_tolerance_m"]+1e-8 and
                    settings["rack_front_gap_min_m"]-1e-8 <= gap <= settings["rack_front_gap_max_m"]+1e-8
                    and min_advance <= 0)
        if in_range:
            if abs(image_x-target_x) <= settings["rack_target_x_tolerance"]:
                if not iteration:
                    continue  # Confirm with a fresh set of stable frames at the final pose.
                sample["rack_alignment"] = dict(lens_range_m=camera_range, target_range_m=target_range,
                                                front_gap_m=gap, scan_yaw_rad=pose[2],
                                                image_x_fraction=image_x, target_x_fraction=target_x,
                                                remaining_m=forward, left_error_m=left,
                                                target_left_m=nominal_left, scan_lateral_error_m=lateral_correction,
                                                **measured)
                _fix_rack_pose(mission, key, pinned, pick, pose, error)
                mission.vision.evidence(sample)
                if transfer and not scan_only:
                    return mission.transfer_after_scan(key, pinned)
                return forward
            # The mount has already transformed the tag into body coordinates.
            # Strafe to the surveyed scan line only when this also puts the
            # image in the target band. The range affects parallax, so refine
            # it before declaring the two calibrations incompatible.
            if "image_dx_per_left_m" in sample:
                slope = sample["image_dx_per_left_m"]
            else:
                slope = sample["fx"] / (sample["width"] * sample["camera_xyz_m"][2])
            aligned_x = image_x + slope * lateral_correction
            if abs(aligned_x-target_x) <= settings["rack_target_x_tolerance"]:
                _step(mission, key, 0., lateral_correction)
                continue
            if abs(camera_range-target_range) <= tol:
                raise VisionCalibrationError(
                    f"{key} 架对准车头时码心约在图宽 {aligned_x:.1%}，目标为 {target_x:.1%}。"
                    "请在约定扫码距离复测画面目标、相机外参和货架对接偏移")
        advance = _scan_range_step(settings, camera_range, sample["camera_to_tag_forward_m"],
                                   gap, pose[2]-axis, min_advance)
        if in_range and abs(advance) <= tol:
            raise VisionCalibrationError(f"{key} 架车头已对准，允许的扫码距离内无法达到配置的画面瞄准点")
        if advance >= forward:
            raise RuntimeError("到达目标扫码距离会越过举升中心，请核对相机和货架标定")
        _step(mission, key, advance, 0.)
    raise RuntimeError("二维码对接未在限定步数内收敛")


DEFAULT_VISION = {
    "image_topic": "/camera/image_raw",
    "info_topic": "/camera/camera_info",
    "qr_side_m": 0.040,  # Printed code (outside edges of the black modules), excluding the white margin.
    "qr_side_overrides_m": {},
    "qr_scan_distance_m": 0.28,
    "qr_scan_tolerance_m": 0.05,
    "rack_front_gap_min_m": 0.23,
    "rack_front_gap_max_m": 0.33,
    "rack_target_x_fraction": 0.45,
    "rack_target_x_tolerance": 0.025,
    "intrinsics": None,  # width, height, fx, fy, cx, cy, distortion_model, distortion
    "mount": {"forward_m": None, "left_m": None, "height_m": None,
              "yaw_left_deg": None, "pitch_down_deg": None, "roll_deg": None},
    "stable_frames": 3,
    "max_age_s": 0.75,
    "min_span_px": 16.0,
    "max_reprojection_px": 1.5,
    "stability_m": 0.015,
}


class VisionCalibrationError(RuntimeError):
    """No calibrated metric transform is available for this image."""


def decode_finders(gray, cv, np, detector, wechat=None):
    """Use the three measured 5-module finder rings when the surrounding quiet zone is clipped."""
    # Bright ring candidates. Each white 5x5 square encloses a dark 3x3 square.
    block = max(9, min(101, (min(gray.shape) // 12) | 1))
    binary = cv.adaptiveThreshold(gray, 255, cv.ADAPTIVE_THRESH_MEAN_C, cv.THRESH_BINARY, block, 8)
    contours, hierarchy = cv.findContours(binary, cv.RETR_TREE, cv.CHAIN_APPROX_SIMPLE)
    if hierarchy is None:
        return []
    rings = []
    for contour, links in zip(contours, hierarchy[0]):
        area = -cv.contourArea(contour, oriented=True)
        child = links[2]
        if child < 0 or area < 55 or not 0.21 < cv.contourArea(contours[child]) / area < 0.54:
            continue
        quad = cv.approxPolyDP(contour, .025 * cv.arcLength(contour, True), True)
        if len(quad) == 4 and cv.isContourConvex(quad):
            rings.append((area, quad.reshape(4, 2).astype(float)))
    rings.sort(key=lambda entry: -entry[0])
    signs = np.array([[-1., -1.], [1., -1.], [1., 1.], [-1., 1.]])
    labels = []
    for group in itertools.combinations(rings[:14], 3):
        if group[0][0] > 3.5 * group[-1][0]:
            continue
        polygons = np.array([item[1] for item in group])
        centers = polygons.mean(axis=1)
        opposite = [np.linalg.norm(centers[(i+1)%3] - centers[(i+2)%3]) for i in range(3)]
        tl = int(np.argmax(opposite))
        tr, bl = (tl+1)%3, (tl+2)%3
        ab, ac = centers[tr] - centers[tl], centers[bl] - centers[tl]
        cross = ab[0]*ac[1] - ab[1]*ac[0]
        if abs(cross) < 4 or np.dot(ab, ac) ** 2 > .35 * np.dot(ab, ab) * np.dot(ac, ac):
            continue
        if cross < 0:
            tr, bl, ab, ac = bl, tr, ac, ab
        basis = np.stack((ab, ac), axis=1)
        local = (polygons - centers[:, None, :]) @ np.linalg.inv(basis).T
        order = (local @ signs.T).argmax(axis=1)
        if any(len(set(row)) != 4 for row in order):
            continue
        observed = np.concatenate([polygons[i, order[i]] for i in (tl,tr,bl)])
        sx = np.ptp(local[[tl,tr],:,0], axis=1).mean()
        sy = np.ptp(local[[tl,bl],:,1], axis=1).mean()
        dim_est = 7 + 2.5 * (1/sx + 1/sy)
        dim = max(21, 21 + 4 * round((dim_est-21)/4))
        if dim > 177 or abs(dim - dim_est) > 2.2:
            continue
        ideal = np.concatenate([np.array(center) + 2.5*signs for center in
                               ((3.5,3.5), (dim-3.5,3.5), (3.5,dim-3.5))])
        transform, _ = cv.findHomography(ideal, observed, 0)
        if transform is None:
            continue
        fitted = cv.perspectiveTransform(ideal[None], transform)[0]
        module_px = np.sqrt(group[-1][0]) / 5.
        if np.sqrt(np.mean(np.sum((fitted - observed)**2, axis=1))) > max(1., .23*module_px):
            continue
        outer = np.float32([[[0,0], [dim,0], [dim,dim], [0,dim]]])
        corners = cv.perspectiveTransform(outer, transform)
        if not np.isfinite(corners).all() or not cv.isContourConvex(corners[0]):
            continue
        if np.any(corners[0] < 0) or np.any(corners[0] >= [gray.shape[1], gray.shape[0]]):
            continue
        try:
            text, _ = detector.decode(gray, corners)
        except cv.error:
            continue
        if not text and wechat is not None:
            # Some OpenCV builds include the WeChat decoder. Decode just this
            # rectified candidate; the full-frame decoder does not localize corners.
            side = dim * 8
            target = np.float32([[0, 0], [side, 0], [side, side], [0, side]])
            warp = cv.getPerspectiveTransform(corners[0], target)
            roi = cv.warpPerspective(gray, warp, (side, side))
            roi = cv.copyMakeBorder(roi, 32, 32, 32, 32, cv.BORDER_CONSTANT, value=255)
            payloads, _ = wechat.detectAndDecode(roi)
            if len(payloads) == 1:
                text = payloads[0]
        if text:
            labels.append((text, corners[0]))
    return labels


class Vision:
    def __init__(self, config, log, node, robot, run_dir):
        import cv2
        import numpy as np
        from cv_bridge import CvBridge, CvBridgeError
        from rclpy.qos import QoSProfile, ReliabilityPolicy
        from sensor_msgs.msg import CameraInfo, Image

        self.config = {**DEFAULT_VISION, **config["vision"]}
        self.cv, self.np, self.bridge = cv2, np, CvBridge()
        self.bridge_error = CvBridgeError
        self.log, self.node, self.robot = log, node, robot
        self.run_dir = Path(run_dir)
        self.image = self.info = None
        qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        node.create_subscription(Image, self.config["image_topic"], self._image, qos)
        node.create_subscription(CameraInfo, self.config["info_topic"], self._info, qos)
        self.project_reader = None
        reader_path = (Path(__file__).resolve().parent.parent.parent / "QR_scan_picture" /
                       "DASE7503_QR_Vision_single" / "qr_reader.py")
        if reader_path.is_file():
            spec = importlib.util.spec_from_file_location("mission_qr_reader", reader_path)
            reader = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(reader)
            except ImportError:
                pass
            else:
                self.project_reader = reader.read_labels
        self.detector = cv2.QRCodeDetector() if self.project_reader is None else None
        wechat = getattr(cv2, "wechat_qrcode_WeChatQRCode", None)
        self.wechat = wechat() if wechat is not None and self.detector is not None else None
        self.contrast = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(12, 12))
        for param in ("qr_side_m", "max_age_s", "min_span_px", "max_reprojection_px", "stability_m"):
            value = self.config[param]
            if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
                raise ValueError(f"vision.{param} 须为正的有限数")
        if type(self.config["stable_frames"]) is not int or self.config["stable_frames"] < 2:
            raise ValueError("vision.stable_frames 至少为 2")
        overrides = self.config["qr_side_overrides_m"]
        if (not isinstance(overrides, dict) or
                any(not re.fullmatch(r"START|END|RACK[A-D]", key) or type(side) not in (int,float)
                    or not math.isfinite(side) or side <= 0 for key,side in overrides.items())):
            raise ValueError("qr_side_overrides_m 需要有效的木桩或货架编号及实测码边长（米）")
        self.log("vision_ready", decoder="zxing-cpp" if self.project_reader else "OpenCV")

    def _image(self, msg):
        self.image = msg

    def _info(self, msg):
        self.info = msg

    def _labels(self, gray):
        if self.project_reader is not None:
            labels, _ = self.project_reader(gray)
            return [(item.text, item.corners) for item in labels]
        ok, texts, groups, _ = self.detector.detectAndDecodeMulti(gray)
        if ok and any(texts):
            return [(text, corners) for text, corners in zip(texts, groups) if text]
        text, corners, _ = self.detector.detectAndDecode(gray)
        if text and corners is not None:
            return [(text, corners.reshape(4, 2))]
        return decode_finders(gray, self.cv, self.np, self.detector, self.wechat)

    def _frame_labels(self, gray, expected):
        labels = self._labels(gray)
        if not any(self._matches(expected, text) for text, _ in labels):
            labels.extend(self._labels(self.contrast.apply(gray)))
        if not any(self._matches(expected, text) for text, _ in labels):
            if self.project_reader is not None:
                # A softly focused rack label can still decode after local thresholding.
                # Keep its four corners on the original pixel grid for monocular range.
                binary = self.cv.adaptiveThreshold(gray, 255, self.cv.ADAPTIVE_THRESH_GAUSSIAN_C,
                                                   self.cv.THRESH_BINARY, 15, 3)
                labels.extend(self._labels(binary))
            else:
                # A 4 cm tag near 30 cm can cover only ~55 pixels at 640×480.
                enlarged = self.cv.resize(gray, None, fx=2, fy=2, interpolation=self.cv.INTER_CUBIC)
                labels.extend((text, (corners + 0.5) / 2 - 0.5) for text, corners in self._labels(enlarged))
        return labels

    @staticmethod
    def _matches(expected, text):
        if not re.fullmatch(r"START|END|RACK[A-D]_[A-Za-z0-9]{4}", text):
            return False
        if expected == "RACK":
            return text.startswith("RACK")
        if re.fullmatch(r"RACK[A-D]", expected):
            return text.startswith(expected + "_")
        return text == expected

    def _mount(self):
        np = self.np
        mount = self.config.get("mount") or {}
        fields = ("forward_m", "left_m", "height_m", "yaw_left_deg", "pitch_down_deg", "roll_deg")
        missing = [key for key in fields if type(mount.get(key)) not in (int, float)
                   or not math.isfinite(mount[key])]
        if missing:
            raise VisionCalibrationError("请实测并填写 vision.mount." + " / ".join(missing))
        translation = np.array([mount[key] for key in fields[:3]], dtype=float)
        return translation, np.array(camera_to_body_rotation(mount))

    def _intrinsics(self, msg):
        np = self.np
        cal = self.config.get("intrinsics")
        if cal is None:
            info = self.info
            if info is None or info.k[0] <= 0:
                raise VisionCalibrationError("等待已标定的 CameraInfo，或填写 vision.intrinsics")
            if info.header.frame_id != msg.header.frame_id or max(info.binning_x, info.binning_y) > 1:
                raise VisionCalibrationError("CameraInfo 的光学坐标系或分箱与原图不匹配")
            roi = info.roi
            if (roi.x_offset or roi.y_offset or roi.width not in (0, msg.width)
                    or roi.height not in (0, msg.height)):
                raise VisionCalibrationError("裁剪的 CameraInfo 需要当前画幅的内参")
            size = (info.width, info.height)
            matrix = np.array(info.k, dtype=float).reshape(3, 3)
            distortion, model = info.d, info.distortion_model
        else:
            try:
                size = (cal["width"], cal["height"])
                matrix = np.array([[cal["fx"], 0.0, cal["cx"]], [0.0, cal["fy"], cal["cy"]],
                                   [0.0, 0.0, 1.0]], dtype=float)
                distortion, model = cal["distortion"], cal["distortion_model"]
            except (TypeError, KeyError, ValueError) as exc:
                raise VisionCalibrationError(f"vision.intrinsics 参数无效：{exc}") from exc
        if size != (msg.width, msg.height):
            raise VisionCalibrationError(f"标定分辨率 {size} 与原图 {msg.width}×{msg.height} 不同")
        try:
            dist = np.asarray(distortion, dtype=float).reshape(-1)
        except (TypeError, ValueError) as exc:
            raise VisionCalibrationError("畸变参数无效") from exc
        if (model not in ("plumb_bob", "rational_polynomial")
                or len(dist) not in (0, 4, 5, 8, 12, 14)
                or not np.isfinite(dist).all() or not np.isfinite(matrix).all()
                or min(matrix[0, 0], matrix[1, 1]) <= 0
                or not np.allclose(matrix[2], [0, 0, 1])):
            raise VisionCalibrationError("需要有效的针孔内参与 OpenCV 支持的畸变系数")
        return matrix, dist if len(dist) else None

    def _pose(self, corners, msg, mount, side_m=None):
        np, cv = self.np, self.cv
        matrix, dist = self._intrinsics(msg)
        polygon = corners.astype(np.float32)
        lengths = np.linalg.norm(corners - np.roll(corners, 1, axis=0), axis=1)
        span = abs(cv.contourArea(polygon)) / max(1.0, lengths.max())
        if not cv.isContourConvex(polygon) or span < self.config["min_span_px"]:
            raise ValueError("二维码过小或投影过扁")
        half = 0.5 * (self.config["qr_side_m"] if side_m is None else side_m)
        # Code-local axes right/down. Generic IPPE returns both planar pose hypotheses.
        square = np.array([[-half, -half, 0], [half, -half, 0], [half, half, 0], [-half, half, 0]])
        _, rvecs, tvecs, _ = cv.solvePnPGeneric(square, corners, matrix, dist, flags=cv.SOLVEPNP_IPPE)
        poses = []
        for rv, tv in zip(rvecs, tvecs):
            rotation, _ = cv.Rodrigues(rv)
            if not np.isfinite(tv).all() or np.min((square @ rotation.T + tv.ravel())[:, 2]) <= 0:
                continue
            projected = cv.projectPoints(square, rv, tv, matrix, dist)[0].reshape(4, 2)
            residual = float(np.sqrt(np.mean(np.sum((projected - corners)**2, axis=1))))
            if math.isfinite(residual) and residual <= self.config["max_reprojection_px"]:
                poses.append((residual, tv.reshape(3)))
        if not poses:
            raise ValueError("没有通过正深度与重投影检查的二维码位姿")
        poses.sort(key=lambda p: p[0])
        err, center = poses[0]
        # A symmetric square can have two plausible tilts. Use its center only when
        # both plausible answers agree in translation to within our stability budget.
        if len(poses) > 1 and poses[1][0] - err < 0.5:
            if np.linalg.norm(center - poses[1][1]) > self.config["stability_m"]:
                raise ValueError("平面位姿有歧义，两个候选中心不一致")
        offset, rotation = mount
        x, y, z = (offset + rotation @ center).tolist()
        # Project the fitted tag centre instead of averaging corners on a tilted
        # tag. A 1 mm virtual body-left translation estimates the image response,
        # including the measured mount yaw/roll and the lens distortion.
        shifted = center - 0.001 * rotation[1, :]
        projected = cv.projectPoints(np.array([center, shifted]), np.zeros(3), np.zeros(3),
                                     matrix, dist)[0].reshape(2, 2)
        image_x, shifted_x = (projected[:, 0] / msg.width).tolist()
        return {"x": x, "y": y, "z": z, "bearing_rad": math.atan2(y, x),
                "camera_xyz_m": center.tolist(), "reprojection_px": err, "span_px": float(span),
                "camera_to_tag_forward_m": x - float(offset[0]), "qr_center_x_fraction": image_x,
                "image_dx_per_left_m": (shifted_x - image_x) / 0.001,
                "fx": float(matrix[0, 0]), "fy": float(matrix[1, 1])}

    def ready_metric(self):
        """Check actual image resolution and calibration while the chassis is still at START."""
        self._mount()
        self.range_model = None
        try:
            from qr_distance import DEFAULT_MODEL, load_model
        except ImportError:
            pass  # The optional ruler calibration is deployed separately.
        else:
            if DEFAULT_MODEL.is_file():
                try:
                    self.range_model = load_model(DEFAULT_MODEL)
                except (OSError, TypeError, ValueError, KeyError) as exc:
                    self.log("range_model_skipped", reason=str(exc))
        start = self.node.get_clock().now().nanoseconds
        deadline = time.monotonic() + 5
        reason = "没有收到新图像"
        while time.monotonic() < deadline:
            self.robot.poll(0.02)
            if self.image is None:
                continue
            stamp = self.image.header.stamp
            if stamp.sec * 1_000_000_000 + stamp.nanosec <= start:
                continue
            try:
                matrix, dist = self._intrinsics(self.image)
                if self.config["intrinsics"] is not None:
                    return self.config["intrinsics"]
                return dict(width=self.image.width, height=self.image.height,
                            fx=float(matrix[0, 0]), fy=float(matrix[1, 1]),
                            cx=float(matrix[0, 2]), cy=float(matrix[1, 2]),
                            distortion_model=self.info.distortion_model,
                            distortion=[] if dist is None else dist.tolist())
            except VisionCalibrationError as exc:
                reason = str(exc)
        raise VisionCalibrationError(f"相机未就绪：{reason}")

    def observe(self, expected, timeout=8.0, metric=True):
        """Observe only frames exposed after entry. Caller stops the vehicle before calling."""
        frames = 1 if expected in ("START", "END") and not metric else self.config["stable_frames"]
        return self._observe(expected, timeout, metric, frames)

    def read_label(self, expected, timeout):
        """Read one fresh decoded frame for the stationary ruler's own multi-frame check."""
        return self._observe(expected, timeout, False, 1)

    def _observe(self, expected, timeout, metric, required_frames):
        np = self.np
        start_ns = self.node.get_clock().now().nanoseconds
        deadline = time.monotonic() + timeout
        mount = self._mount() if metric else None
        last_stamp = start_ns
        last_decoded_ns = None
        streak, frames, seen = [], 0, set()
        matches_seen = 0
        reason, calibration_error = "未收到新图像", None
        frame = None
        while time.monotonic() < deadline:
            self.robot.poll(0.02)
            msg = self.image
            if msg is None:
                continue
            stamp = msg.header.stamp
            ns = stamp.sec * 1_000_000_000 + stamp.nanosec
            age = (self.node.get_clock().now().nanoseconds - ns) * 1e-9
            if ns <= last_stamp or not 0 <= age <= self.config["max_age_s"]:
                continue
            last_stamp = ns
            frames += 1
            try:
                frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
                gray = self.cv.cvtColor(frame, self.cv.COLOR_BGR2GRAY)
                labels = self._frame_labels(gray, expected)
                last_decoded_ns = ns
                seen.update(text for text, _ in labels if self._matches(text, text))
                matches = [(text, pts) for text, pts in labels if self._matches(expected, text)]
                if len(matches) != 1:
                    raise ValueError("未读到目标" if not matches else "同一目标有多个二维码")
                text, points = matches[0]
                matches_seen += 1
                corners = np.asarray(points, dtype=float).reshape(4, 2)
                if not np.isfinite(corners).all():
                    raise ValueError("无效二维码角点")
                sample = {"text": text, "corners": corners.tolist(), "width": msg.width,
                          "height": msg.height, "stamp": [stamp.sec, stamp.nanosec],
                          "frame_id": msg.header.frame_id, "x": None, "y": None, "z": None,
                          "bearing_rad": None, "reprojection_px": None}
                if metric:
                    side = self.config["qr_side_overrides_m"].get(text.split("_")[0], self.config["qr_side_m"])
                    sample.update(self._pose(corners, msg, mount, side))
                    sample["qr_side_m"] = side
                    calibration_error = None
            except VisionCalibrationError as exc:
                if self.config.get("intrinsics") is not None:
                    raise
                reason, calibration_error = str(exc), exc
                streak.clear()
                continue
            except (ValueError, self.bridge_error, self.cv.error, RuntimeError) as exc:
                reason = str(exc)
                streak.clear()
                continue
            still_fresh = (self.node.get_clock().now().nanoseconds - ns) * 1e-9 <= self.config["max_age_s"]
            if not still_fresh or time.monotonic() >= deadline:
                reason = "解码后图像已超时"
                streak.clear()
                continue
            center = corners.mean(axis=0)
            disagreement = any(prev["text"] != text or
                               np.linalg.norm(center - np.mean(prev["corners"], axis=0)) > 15
                               for prev in streak)
            if metric:
                disagreement |= any(math.dist([prev[k] for k in ("x", "y", "z")],
                                              [sample[k] for k in ("x", "y", "z")])
                                    > self.config["stability_m"] for prev in streak)
            if disagreement:
                streak.clear()
            streak.append(sample)
            reason = "等待连续、位置一致的目标帧"
            if len(streak) >= required_frames:
                sample["stable_count"] = len(streak)
                sample["observations"] = [{"stamp": s["stamp"], "x": s["x"], "y": s["y"],
                                           "z": s["z"], "reprojection_px": s["reprojection_px"]} for s in streak]
                self.log("vision_observation", expected=expected, frames=frames, **sample)
                sample["_image"] = frame.copy()
                return sample
        has_fresh_frames = (last_decoded_ns is not None and
                            (self.node.get_clock().now().nanoseconds - last_decoded_ns) * 1e-9 <= self.config["max_age_s"])
        reason = f"{expected}：{reason}；新图 {frames} 帧，唯一匹配 {matches_seen} 帧，已见 {', '.join(sorted(seen)) or '无'}"
        if frame is not None:
            path = self.run_dir / "diagnostics" / f"{expected}_{time.time_ns()}.png"
            path.parent.mkdir(parents=True, exist_ok=True)
            if self.cv.imwrite(str(path), frame):
                reason += f"，诊断图 {path}"
            else:
                self.log("vision_diagnostic_write_failed", path=str(path))
        self.log("vision_timeout", expected=expected, frames=frames, seen=sorted(seen), reason=reason)
        if calibration_error is not None:
            raise VisionCalibrationError(reason)
        if not has_fresh_frames:
            raise VisionTimeout(f"相机没有可用的新画面。{reason}", can_search=False)
        if any(self._matches(expected, label) for label in seen):
            raise VisionTimeout(f"目标已出现，但未取得稳定观测。{reason}", can_search=False, has_fresh_frames=True)
        raise VisionTimeout(reason, has_fresh_frames=True)

    def evidence(self, sample):
        """Save paired competition evidence, plus numeric diagnostics for its exact source frame."""
        cv, np = self.cv, self.np
        text = sample["text"]
        if not self._matches(text, text) or "_image" not in sample:
            raise ValueError("缺少有效的码文或原图")
        frame = sample["_image"].copy()
        points = np.rint(sample["corners"]).astype(np.int32)
        cv.polylines(frame, [points], True, (20, 210, 65), 2, cv.LINE_AA)
        if "rack_alignment" in sample:
            target_px = round(sample["rack_alignment"]["target_x_fraction"] * sample["width"])
            for edge, sign in ((int(points[:, 1].min()), -1), (int(points[:, 1].max()), 1)):
                cv.line(frame, (target_px, edge + sign*5), (target_px, edge + sign*18),
                        (0, 170, 255), 2, cv.LINE_AA)
        frame = cv.copyMakeBorder(frame, 44, 0, 0, 0, cv.BORDER_CONSTANT, value=(250, 250, 250))
        cv.putText(frame, text, (12, 31), cv.FONT_HERSHEY_SIMPLEX, 0.95, (25, 25, 25), 2, cv.LINE_AA)
        directory = self.run_dir / "evidence"
        directory.mkdir(parents=True, exist_ok=True)
        stem = f"{time.time_ns()}_{text}_{uuid.uuid4().hex[:8]}"
        paths = [directory / (stem + ext) for ext in (".png", ".json", ".txt")]
        metadata = {key: value for key, value in sample.items() if key != "_image"}
        with tempfile.TemporaryDirectory(dir=directory) as tmp:
            stage = [Path(tmp) / path.name for path in paths]
            if not cv.imwrite(str(stage[0]), frame):
                raise OSError(f"二维码截图写入失败 {paths[0]}")
            stage[1].write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
            stage[2].write_text(text + "\n", encoding="ascii")
            published = []
            try:
                for source, target in zip(stage, paths):
                    source.replace(target)
                    published.append(target)
            except OSError:
                for target in published:
                    target.unlink(missing_ok=True)
                raise
        self.log("vision_evidence", text=text, image=str(paths[0]), metadata=str(paths[1]),
                 text_file=str(paths[2]), rack_alignment=sample.get("rack_alignment"))
        return str(paths[0]), str(paths[2])


def main(argv=None):
    import argparse
    import signal

    import rack_mission as rm

    parser = argparse.ArgumentParser(
        description="在架前测试扫码，或从蓝区按地图导航到指定货架并举升。")
    commands = parser.add_subparsers(dest="mode", required=True)
    for mode in ("run", "simulate"):
        command = commands.add_parser(mode, help="实车对接" if mode == "run" else "离线模拟")
        command.add_argument("--target", required=True, help="选择 A/B/C/D，例如 B 或 RACKB")
        command.add_argument("--pickup", action="store_true", help="从蓝区起点导航到货架，对正进叉并举升")
        command.add_argument("--config", type=Path, required=mode == "run", help="场地与相机标定 JSON")
        command.add_argument("--no-lidar", action="store_true", help="在已清空的架前区域使用地图、IMU 和二维码对接")
        command.add_argument("--output", type=Path, default=Path("mission_runs"), help="调试日志的上级目录")
        command.add_argument("--pose", type=float, nargs=3, metavar=("X_M", "Y_M", "YAW_DEG"),
                             help="实测车体中心的场地坐标和朝向（度），默认使用指定货架的架前接近位")
    args = parser.parse_args(argv)
    if args.pickup and args.pose is not None:
        parser.error("--pickup 从地图起点出发，请把小车摆在蓝区起点")
    key = args.target.upper().removeprefix("RACK")
    if key not in ("A", "B", "C", "D"):
        parser.error("--target 应为 A/B/C/D 中的一个或 RACKA～RACKD")
    simulate = args.mode == "simulate"
    signal.signal(signal.SIGTERM, rm.interrupt_mission)
    if hasattr(signal, "SIGHUP"):
        signal.signal(signal.SIGHUP, rm.interrupt_mission)
    cfg = rm.load_config(args.config, no_lidar=args.no_lidar)
    field = rm.Field(cfg["field"], cfg["robot"])
    args.output.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix=time.strftime("%Y%m%d_%H%M%S_")+"rack_qr_"+args.mode+"_",
                                      dir=args.output))
    print(f"本次调试目录：{directory.resolve()}", flush=True)
    log = rm.RunLog(directory, dock_debug=True)
    log.field_cfg = cfg["field"]
    robot = mission = node = ros = None
    try:
        # Simulation-only tag offsets are injected by validation. Retain the
        # supplied configuration in the run log before using those fixtures.
        (directory/"config.json").write_text(
            json.dumps(cfg, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
        rm.validate_task(cfg, key, simulate)
        if not simulate:
            import rclpy
            from rclpy.signals import SignalHandlerOptions

            rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
            ros = rclpy
            node = ros.create_node("rack_qr_scan")
            vision = rm.Vision(cfg, log, node, rm.CameraWait(node), directory)
            if rm.pixel_dock_for(cfg, key) is not None:
                rm.ready_pixel_dock(vision, cfg, key)
            else:
                cfg["vision"]["intrinsics"] = vision.ready_metric()
        scan_pose = rm.select_rack_scan_pose(cfg, field, key, field.racks,
                                            field.start if args.pickup else None)
        if args.pose is None:
            pose = field.start if args.pickup else scan_pose
        else:
            x, y, deg = args.pose
            pose = rm._field_vector((x, y, math.radians(deg)), 3, "--pose")
        field.start = pose
        cfg["field"]["start_pose"] = list(pose)
        placement = "蓝区起点" if args.pickup else ("目标架前默认位" if args.pose is None else "指定摆车位")
        print(f"按{placement}建立 IMU 基准："
              f"x={pose[0]:.3f} m，y={pose[1]:.3f} m，车头={math.degrees(pose[2]):.1f}°",
              flush=True)
        if not field.segment_clear(pose, pose, field.racks, yaw=pose[2]):
            raise ValueError("摆车位与场界、木桩或货架的净空不足，请核对 --pose")
        log("plan", order=[key], simulated=simulate, start_pose=pose, lidar_enabled=not args.no_lidar)
        if simulate:
            robot = rm.SimRobot(cfg, log)
            vision = rm.SimVision(field, cfg, robot, log)
        else:
            robot = rm.Robot(cfg, log, node, require_lidar=not args.no_lidar)
            vision.robot = robot
        mission = rm.Mission(cfg, field, robot, vision, log)
        robot.ready(require_servo=args.pickup)
        if args.pickup:
            robot.servo(False)
            mission.pickup(key)
            mission.stage_at("单架举升完成", rack=key)
            return 0
        mission.stage_at("扫码对接", rack=key)
        remaining = rm.scan_and_approach(mission, key, scan_only=True)
        extra = cfg["task"]["fork_extra_m"]
        mission.stage_at("已在扫码位确认货架，停车", rack=key, remaining_m=remaining+extra, fork_extra_m=extra)
        return 0
    except (KeyboardInterrupt, Exception) as exc:
        log("failed", stage=mission.stage if mission else "准备", error_type=type(exc).__name__,
            reason=str(exc) or type(exc).__name__)
        return 130 if isinstance(exc, KeyboardInterrupt) else 1
    finally:
        try:
            if robot is not None:
                robot.stop()
        finally:
            if node is not None:
                node.destroy_node()
            if ros is not None:
                ros.try_shutdown()
            log.stream.close()
            if mission is not None:
                log.map_svg(field)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(str(exc)) from None

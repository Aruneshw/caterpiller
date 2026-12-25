#!/usr/bin/env python3
"""Experimental frame-by-frame depth visualization; not a navigation safety system."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "packages"))
import cv2
import numpy as np
import pyrealsense2 as rs


def ground_plane(points, rng):
    """Fit a provisional plane to the lower central image, or return None."""
    h, w, _ = points.shape
    roi = points[int(h * .55):int(h * .95), int(w * .25):int(w * .75)].reshape(-1, 3)
    roi = roi[np.isfinite(roi).all(axis=1) & (roi[:, 2] > .25) & (roi[:, 2] < 4)]
    if len(roi) < 500:
        return None
    sample = roi[rng.choice(len(roi), min(3000, len(roi)), replace=False)]
    best = None
    for _ in range(100):
        a, b, c = sample[rng.choice(len(sample), 3, replace=False)]
        normal = np.cross(b - a, c - a)
        length = np.linalg.norm(normal)
        if length < 1e-6:
            continue
        normal /= length
        # Camera Y points down. A ground normal should be roughly vertical.
        if abs(normal[1]) < .75:
            continue
        if normal[1] > 0:
            normal = -normal
        offset = -normal @ a
        inliers = np.abs(sample @ normal + offset) < .035
        count = np.count_nonzero(inliers)
        if best is None or count > best[0]:
            best = (count, normal, offset)
    if best is None or best[0] < max(300, int(len(sample) * .45)):
        return None
    return best[1], best[2]


def terrain_map(points, valid, plane, threshold):
    """Display measured camera-space points in a 4 m by 4 m local grid."""
    size = 400
    result = np.full((size, size, 3), 45, dtype=np.uint8)
    if plane is None:
        cv2.putText(result, "GROUND UNKNOWN", (45, 200),
                    cv2.FONT_HERSHEY_SIMPLEX, .8, (255, 255, 255), 2)
        return result
    normal, offset = plane
    # Camera-relative X/Z only: camera mounting and pitch are not compensated.
    p = points[::2, ::2].reshape(-1, 3)
    v = valid[::2, ::2].reshape(-1)
    p = p[v]
    if not len(p):
        return result
    height = p @ normal + offset
    x = np.floor((p[:, 0] + 2) * 100).astype(np.int32)
    y = np.floor((4 - p[:, 2]) * 100).astype(np.int32)
    inside = (x >= 0) & (x < size) & (y >= 0) & (y < size)
    x, y, height = x[inside], y[inside], height[inside]
    # Ground first, then hazards, so a hazard wins when pixels overlap.
    for mask, color in ((np.abs(height) <= threshold, (110, 110, 110)),
                        (height < -threshold, (0, 165, 255)),
                        (height > threshold, (0, 0, 255))):
        result[y[mask], x[mask]] = color
    cv2.putText(result, "camera-relative X/Z, 4m x 4m", (5, 18),
                cv2.FONT_HERSHEY_SIMPLEX, .4, (255, 255, 255), 1)
    cv2.putText(result, "dark = unknown; grey != safe", (5, 36),
                cv2.FONT_HERSHEY_SIMPLEX, .4, (255, 255, 255), 1)
    cv2.circle(result, (200, 395), 4, (255, 255, 255), -1)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--headless", action="store_true", help="print results instead of showing a window")
    parser.add_argument("--frames", type=int, default=0, help="stop after N frames; 0 means unlimited")
    parser.add_argument("--threshold", type=float, default=.08, help="height difference in metres (default: 0.08)")
    args = parser.parse_args()
    pipeline = rs.pipeline()
    cfg = rs.config()
    cfg.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
    cfg.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
    started = False
    try:
        profile = pipeline.start(cfg)
        started = True
        scale = profile.get_device().first_depth_sensor().get_depth_scale()
        align = rs.align(rs.stream.color)
        rng = np.random.default_rng(7)
        count = 0
        while not args.frames or count < args.frames:
            frames = align.process(pipeline.wait_for_frames(5000))
            depth, color = frames.get_depth_frame(), frames.get_color_frame()
            if not depth or not color:
                continue
            count += 1
            d = np.asanyarray(depth.get_data()).astype(np.float32) * scale
            image = np.asanyarray(color.get_data()).copy()
            intr = depth.profile.as_video_stream_profile().intrinsics
            yy, xx = np.indices(d.shape, dtype=np.float32)
            points = np.dstack(((xx-intr.ppx)*d/intr.fx, (yy-intr.ppy)*d/intr.fy, d))
            valid = (d > .25) & (d < 4)
            plane = ground_plane(points, rng)
            overlay = image.copy()
            overlay[~valid] = (180, 0, 180)
            status = "NO GROUND PLANE: ALL TERRAIN UNKNOWN"
            raised = depressed = 0
            if plane is not None:
                normal, offset = plane
                height = points @ normal + offset
                above = valid & (height > args.threshold)
                below = valid & (height < -args.threshold)
                raised, depressed = int(above.sum()), int(below.sum())
                overlay[above] = (0, 0, 255)
                overlay[below] = (0, 165, 255)
                status = "PROVISIONAL PLANE - NOT SAFE FOR NAVIGATION"
            image = cv2.addWeighted(overlay, .48, image, .52, 0)
            cv2.putText(image, status, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, .48, (255, 255, 255), 1)
            cv2.putText(image, "RED raised  ORANGE depression  PURPLE unknown", (10, 48),
                        cv2.FONT_HERSHEY_SIMPLEX, .48, (255, 255, 255), 1)
            if args.headless:
                print(f"frame={count} plane={'yes' if plane is not None else 'no'} "
                      f"raised_pixels={raised} depression_pixels={depressed} "
                      f"unknown_pixels={(~valid).sum()}", flush=True)
            else:
                cv2.imshow("D435 experimental terrain analysis - Q to quit", image)
                cv2.imshow("Experimental local terrain map", terrain_map(points, valid, plane, args.threshold))
                if cv2.waitKey(1) & 0xff == ord("q"):
                    break
    except (RuntimeError, OSError) as exc:
        print(f"Camera error: {exc}", file=sys.stderr)
        return 1
    finally:
        if started:
            pipeline.stop()
        if not args.headless:
            cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

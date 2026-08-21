"""Post a day's generated assets to Instagram + LinkedIn via Upload-Post.

Usage:
  python post_day.py <day_number> [--video-title "..."] [--image-title "..."]

Mirrors dashboard/server.js's three-step flow exactly:
  1. video.mp4      -> Instagram, as a Reel
  2. image1 + image2 -> Instagram, as a Carousel
  3. image1          -> LinkedIn, single image

Requires day N's folder to already contain image1_0.png, image2_0.png and
video.mp4 (run generate_day.py first, or use an already-generated day like
"day 1").
"""
import argparse
import os
import sys

import common


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("day", type=int, help="Day number, e.g. 1")
    parser.add_argument("--video-title", default=None)
    parser.add_argument("--image-title", default=None)
    args = parser.parse_args()

    common.load_env()

    day_dir = common.day_dir(args.day)
    image1 = os.path.join(day_dir, "image1_0.png")
    image2 = os.path.join(day_dir, "image2_0.png")
    video = os.path.join(day_dir, "video.mp4")

    missing = [p for p in (image1, image2, video) if not os.path.exists(p)]
    if missing:
        sys.exit(
            f"Missing asset(s) in {day_dir}: {missing}\n"
            f"Run generate_day.py {args.day} first, or check the folder name "
            f'(expects "day {args.day}" alongside "day 1").'
        )

    video_title = args.video_title or f"MOFI AI — Day {args.day} reel"
    image_title = args.image_title or f"MOFI AI — Day {args.day}"

    steps_result = {}

    print(f"[day {args.day}] posting video to Instagram (Reel)...")
    r = common.post_video(video, "instagram", video_title, media_type="REELS")
    steps_result["ig_video"] = r
    print(f"  {'OK' if r['ok'] else 'FAILED'} (HTTP {r['status']}) {r['data']}")

    print(f"[day {args.day}] posting 2 images to Instagram (Carousel)...")
    r = common.post_photos([image1, image2], "instagram", image_title, media_type="CAROUSEL")
    steps_result["ig_images"] = r
    print(f"  {'OK' if r['ok'] else 'FAILED'} (HTTP {r['status']}) {r['data']}")

    print(f"[day {args.day}] posting 1 image to LinkedIn...")
    r = common.post_photos([image1], "linkedin", image_title)
    steps_result["li_image"] = r
    print(f"  {'OK' if r['ok'] else 'FAILED'} (HTTP {r['status']}) {r['data']}")

    failed = [k for k, v in steps_result.items() if not v["ok"]]
    if failed:
        sys.exit(f"[day {args.day}] finished with failures: {failed}")
    print(f"[day {args.day}] all 3 posts succeeded.")


if __name__ == "__main__":
    main()

"""Generate a day's 2 images + 1 video via fal.ai and save into "day N/".

Usage:
  python generate_day.py <day_number> --img1 "<topic>" --img2 "<topic>" --video "<topic>"

Each topic is a short description of what that asset should be about. This
script wraps it in the same corporate-visual-identity prompt scaffolding used
for Day 1 (navy/charcoal background, electric blue + violet accents, the
reference headshot kept identity-locked) so the output stays on-brand without
the caller having to restate the whole style guide every time.
"""
import argparse
import base64
import os
import sys

import common


IMAGE_MODEL = "fal-ai/nano-banana-pro/edit"
VIDEO_MODEL = "fal-ai/ltx-2.3-22b/text-to-video"

# LTX video_size only accepts these — NOT "portrait_9_16" (that 400s).
VIDEO_SIZE = "portrait_16_9"


def build_image_prompt(topic):
    return (
        "Professional corporate promotional graphic for MOFI AI. Keep the person's "
        "face and identity exactly the same as the reference photo. Show him in a "
        "modern, minimal tech-consulting office setting, wearing the same black suit "
        "and white shirt, softly lit with a deep navy background and subtle electric "
        f"blue and violet glowing accent lighting. Topic/message for this graphic: {topic}. "
        "Add clean bold white text overlay conveying that message, minimalist corporate "
        "design, 4K quality, professional photography look, no cartoonish elements."
    )


def build_video_prompt(topic):
    return (
        "A modern minimal dark tech studio background with soft blue and violet "
        "glowing light strips, subtle floating holographic UI elements. Cinematic "
        f"cool color grade, 4K, abstract explainer motion-graphics style, no people. "
        f"The video should visually explain: {topic}. Bold minimal on-screen text "
        "appears near the end summarizing the topic, fading into a MOFI AI logo reveal."
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("day", type=int, help="Day number, e.g. 2")
    parser.add_argument("--img1", required=True, help="Topic for image 1")
    parser.add_argument("--img2", required=True, help="Topic for image 2")
    parser.add_argument("--video", required=True, help="Topic for the video")
    args = parser.parse_args()

    common.load_env()

    if not os.path.exists(common.REFERENCE_HEADSHOT):
        sys.exit(f"Reference headshot not found at {common.REFERENCE_HEADSHOT}")

    out_dir = common.day_dir(args.day)
    os.makedirs(out_dir, exist_ok=True)

    with open(common.REFERENCE_HEADSHOT, "rb") as f:
        headshot_b64 = base64.b64encode(f.read()).decode()
    image_data_uri = f"data:image/jpeg;base64,{headshot_b64}"

    print(f"[day {args.day}] submitting 3 generation jobs to fal.ai...")

    jobs = {
        "image1": common.fal_submit(IMAGE_MODEL, {
            "prompt": build_image_prompt(args.img1),
            "image_urls": [image_data_uri],
            "aspect_ratio": "4:5",
            "resolution": "2K",
            "output_format": "png",
        }),
        "image2": common.fal_submit(IMAGE_MODEL, {
            "prompt": build_image_prompt(args.img2),
            "image_urls": [image_data_uri],
            "aspect_ratio": "4:5",
            "resolution": "2K",
            "output_format": "png",
        }),
        "video": common.fal_submit(VIDEO_MODEL, {
            "prompt": build_video_prompt(args.video),
            "video_size": VIDEO_SIZE,
        }),
    }
    for name, job in jobs.items():
        print(f"  {name}: request_id={job['request_id']}")

    def on_update(label, state):
        print(f"  [{label}] {state}")

    for name in ("image1", "image2"):
        job = jobs[name]
        result = common.fal_poll(job["status_url"], job["response_url"], name, on_update=on_update)
        url = result["images"][0]["url"]
        out_path = os.path.join(out_dir, f"{name}_0.png")
        common.fal_download(url, out_path)
        print(f"  saved {out_path}")

    video_job = jobs["video"]
    video_result = common.fal_poll(
        video_job["status_url"], video_job["response_url"], "video", on_update=on_update
    )
    video_url = video_result["video"]["url"]
    video_path = os.path.join(out_dir, "video.mp4")
    common.fal_download(video_url, video_path)
    print(f"  saved {video_path}")

    print(f"[day {args.day}] done — assets in {out_dir}")


if __name__ == "__main__":
    main()

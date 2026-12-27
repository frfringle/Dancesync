
import argparse
from app.cv import pose
from app.cv.pipeline import trim, analyze, mirror
from app.cv.overlay import render_overlay, stitch, add_audio
import numpy as np
import tempfile


def main():
    parser = argparse.ArgumentParser(description='compare a practice video versus a reference video')
    parser.add_argument("ref", type=str, help="path to reference video")
    parser.add_argument("practice", type=str, help="path to practice video")

    parser.add_argument("--ref-end", type=float, default=None,  help="where to stop the reference (in seconds)")
    parser.add_argument("--prac-end", type=float, default=None, help="where to stop the practice (in seconds)")
    parser.add_argument("--model", type=str, default="models/pose_landmarker_full.task",  help="path to model")
    parser.add_argument("--overlay", type=str, default=None,  help="create overlay video")
    parser.add_argument("--side-by-side", type=str, default=None, help="path to side-by-side video")
    parser.add_argument("--mirror", action="store_true", help="flip the reference left to right")


    args = parser.parse_args()

    if args.side_by_side and not args.overlay:
        parser.error("--side-by-side needs --overlay")

    extracted_ref = pose.extract_landmarks(video_path=args.ref, model_path=args.model)
    extracted_prac = pose.extract_landmarks(video_path=args.practice, model_path=args.model)
    trimmed_ref = trim(extracted_ref, args.ref_end)
    if args.mirror:
        trimmed_ref = mirror(trimmed_ref)
    trimmed_prac = trim(extracted_prac, args.prac_end)

    analyzed = analyze(trimmed_ref, trimmed_prac)
    scores = analyzed["scores"]
    print(f"{'Overall':<8} {scores['overall']:.1f}  {scores['grade']}")
    print(f"{'Arms':<8} {scores['arms']:.1f}")
    print(f"{'Legs':<8} {scores['legs']:.1f}")
    print(f"{'Core':<8} {scores['core']:.1f}")
    print()

    if not analyzed["feedback"]:
        print("No big mistakes found")
    for note in analyzed["feedback"]:
        print(note["message"])

    if args.overlay:
        render_overlay(args.practice, args.overlay, extracted_prac["landmarks"], analyzed["frame_errors"])
        if args.side_by_side:
            first = analyzed["matched_frames"][:30]
            ref_times = first / extracted_ref["fps"]
            prac_times = np.arange(len(first)) / extracted_prac["fps"]
            offset = max(0, float(np.median(ref_times - prac_times)))
            with tempfile.TemporaryDirectory() as tmp:
                silent = f"{tmp}/silent.mp4"
                stitch(args.ref, args.overlay, silent, offset, args.mirror)
                add_audio(silent, args.practice, args.side_by_side)


if __name__ == "__main__":
    main()
from pathlib import Path
from app.cv import pose
import argparse
import numpy as np


def main():
    parser = argparse.ArgumentParser(description='Extract frames')
    parser.add_argument("video", type=str, help="path to video")
    parser.add_argument("--model", type=str, default="models/pose_landmarker_full.task",  help="path to model")
    parser.add_argument("--out-dir", type=str, default="data", help="folder to save the .npz in")

    args = parser.parse_args()
    extracted = pose.extract_landmarks(video_path=args.video, model_path=args.model)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)  # make data/ if it doesn't exist
    out_path = out_dir / f"{Path(args.video).stem}.npz"  # ref.mov -> data/ref.npz

    np.savez_compressed(out_path, landmarks=extracted["landmarks"],
                        fps=extracted["fps"], timestamps_ms=extracted["timestamps_ms"], width = extracted["width"], height = extracted["height"])

    print(extracted["landmarks"].shape[0])
    print(extracted["landmarks"].shape[0] / extracted["fps"])
    print((~np.isnan(extracted["landmarks"][:, 0, 0])).mean() * 100)


if __name__ == "__main__":
    main()

import argparse
from app.cv import pose
from app.cv.pipeline import trim, analyze


def main():
    parser = argparse.ArgumentParser(description='compare a practice video versus a reference video')
    parser.add_argument("ref", type=str, help="path to reference video")
    parser.add_argument("practice", type=str, help="path to practice video")

    parser.add_argument("--ref-end", type=float, default=None,  help="where to stop the reference (in seconds)")
    parser.add_argument("--prac-end", type=float, default=None, help="where to stop the practice (in seconds)")
    parser.add_argument("--model", type=str, default="models/pose_landmarker_full.task",  help="path to model")


    args = parser.parse_args()
    extracted_ref = pose.extract_landmarks(video_path=args.ref, model_path=args.model)
    extracted_prac = pose.extract_landmarks(video_path=args.practice, model_path=args.model)
    trimmed_ref = trim(extracted_ref, args.ref_end)
    trimmed_prac = trim(extracted_prac, args.prac_end)

    analyzed = analyze(trimmed_ref, trimmed_prac)
    scores = analyzed["scores"]
    print(f"""
    Overall: {scores["overall"]:.1f} {scores["grade"]}
    Arms: {scores["arms"]:.1f} 
    Legs: {scores["legs"]:.1f} 
    Core: {scores["core"]:.1f} 
    
    """)
    for feedback in analyzed["feedback"]:
        print(feedback["message"])



if __name__ == "__main__":
    main()
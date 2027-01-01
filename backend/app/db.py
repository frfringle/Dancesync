import os
from uuid import uuid4

import psycopg
from psycopg.rows import dict_row

DEMO_USER_ID = 1  # until there's a login

def connect():
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)

def save_video(conn, clip):
    row = conn.execute("INSERT INTO videos (user_id, source, storage_key, duration_s) VALUES (%s, %s, %s, %s) RETURNING id",(DEMO_USER_ID, "upload", f"not-stored/{uuid4()}", clip["duration"])).fetchone()
    return row["id"]

def save_analysis(result, ref_end = None, ref_start = None, prac_start = None):
    with connect() as conn:
        ref_id = save_video(conn, result["ref"])
        prac_id = save_video(conn, result["prac"])
        row = conn.execute("INSERT INTO analysis_sessions (user_id, reference_video_id, practice_video_id, status, ref_start_s, practice_start_s, ref_end_s, overall_score, arms_score, legs_score, core_score, grade, completed_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, now()) RETURNING id", (DEMO_USER_ID, ref_id, prac_id, "done", ref_start or 0, prac_start or 0, ref_end, result["scores"]["overall"], result["scores"]["arms"], result["scores"]["legs"], result["scores"]["core"], result["scores"]["grade"])).fetchone()
        for note in result["feedback"]:
            conn.execute("INSERT INTO feedback_notes (session_id, second, joint, error, message) VALUES (%s, %s, %s, %s, %s)", (row["id"], note["second"], note["joint"], note["error"], note["message"]))
        return row["id"]

def get_analysis(analysis_id):
    with connect() as conn:
        row = conn.execute("SELECT id, status, overall_score, arms_score, legs_score, core_score, grade, created_at FROM analysis_sessions WHERE id = %s",(analysis_id,)).fetchone()
        if not row: return None
        feedback = conn.execute("SELECT second, joint, error, message FROM feedback_notes WHERE session_id = %s ORDER BY second",(analysis_id,)).fetchall()
        return {**row, "feedback": feedback}

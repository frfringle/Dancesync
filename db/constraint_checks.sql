-- ===== Valid setup data (each should print INSERT 0 1) =====
INSERT INTO users (email, display_name) VALUES ('bingle@a.com', 'frfringle');
INSERT INTO videos (user_id, source, storage_key, duration_s) VALUES (1, 'upload', 'videos/ref.mp4', 1);
INSERT INTO videos (user_id, source, source_url, storage_key, duration_s) VALUES (1, 'youtube', 'https://youtube.com/watch?v=abc', 'videos/practice.mp4', 1);

-- ===== Bad inserts (each should print ERROR) =====
INSERT INTO users (email, display_name) VALUES ('BINGLE@a.com', 'frfringle again'); -- same email, different caps
INSERT INTO videos (user_id, source, storage_key, duration_s) VALUES (1, 'youtube', 'videos/bad1.mp4', 1); -- youtube with no source url
INSERT INTO videos (user_id, source, storage_key, duration_s) VALUES (1, 'upload', 'videos/bad2.mp4', 0); -- zero duration
INSERT INTO analysis_sessions (user_id, reference_video_id, practice_video_id) VALUES (1, 1, 1); -- same practice & reference
INSERT INTO analysis_sessions (user_id, status, reference_video_id, practice_video_id) VALUES (1, 'done', 1, 2); -- done without a score
INSERT INTO analysis_sessions (user_id, grade, reference_video_id, practice_video_id) VALUES (1, 'Z', 1, 2); -- grade Z
INSERT INTO analysis_sessions (user_id, reference_video_id, practice_video_id) VALUES (1, 9999, 2); -- reference video doesn't exist (foreign key)

-- ===== Valid session (should print INSERT 0 1) =====
INSERT INTO analysis_sessions (user_id, reference_video_id, practice_video_id) VALUES (1, 1, 2); -- valid session

-- ===== History page query =====
SELECT id, status, overall_score, grade, created_at FROM analysis_sessions WHERE user_id = 1 ORDER BY created_at DESC;
EXPLAIN SELECT id, status, overall_score, grade, created_at FROM analysis_sessions WHERE user_id = 1 ORDER BY created_at DESC;

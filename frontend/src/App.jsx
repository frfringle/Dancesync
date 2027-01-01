import { useRef, useState } from "react";
import { analyzeVideos } from "./api.js";
import Results from "./Results.jsx";
import VideoPicker from "./VideoPicker.jsx";

const EMPTY = {
  reference: null,
  practice: null,
  referenceStart: "",
  referenceEnd: "",
  practiceStart: "",
  practiceEnd: "",
  mirror: false,
};

export default function App() {
  const [input, setInput] = useState(EMPTY);
  const [status, setStatus] = useState("idle"); // idle, loading, done or error
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [playing, setPlaying] = useState(false);
  const referenceVideo = useRef(null);
  const practiceVideo = useRef(null);

  const loading = status === "loading";
  const ready = input.reference && input.practice;

  // Any change makes the old score out of date, so clear it.
  function change(changes) {
    setInput((current) => ({ ...current, ...changes }));
    setStatus("idle");
    setResult(null);
    setError("");
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setStatus("loading");
    setResult(null);
    setError("");
    try {
      setResult(await analyzeVideos(input));
      setStatus("done");
    } catch (problem) {
      setError(problem.message);
      setStatus("error");
    }
  }

  function eachVideo(action) {
    [referenceVideo.current, practiceVideo.current].filter(Boolean).forEach(action);
  }

  // Put both videos on the same moment of the dance. `second` is a time in the
  // practice video. The dance can start at a different time in each video, so
  // the reference usually needs a different time.
  function seekBoth(second) {
    const practiceStart = Number(input.practiceStart);
    const referenceStart = Number(input.referenceStart);
    const intoDance = Math.max(0, second - practiceStart);
    if (practiceVideo.current) practiceVideo.current.currentTime = practiceStart + intoDance;
    if (referenceVideo.current) referenceVideo.current.currentTime = referenceStart + intoDance;
  }

  function showNote(second) {
    eachVideo((video) => video.pause());
    seekBoth(second);
  }

  function togglePlayBoth() {
    if (playing) return eachVideo((video) => video.pause());
    const start = practiceVideo.current?.ended ? 0 : (practiceVideo.current?.currentTime ?? 0);
    if (referenceVideo.current) referenceVideo.current.muted = true; // one soundtrack is enough
    seekBoth(start);
    eachVideo((video) => video.play().catch(() => {}));
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6 lg:py-8">
      <header className="mb-6">
        <h1 className="text-2xl font-bold">Dancesync</h1>
        <p className="mt-1 text-muted">See how closely your dancing matches a reference video.</p>
      </header>

      <form onSubmit={handleSubmit} className="grid items-start gap-8 lg:grid-cols-[minmax(0,1fr)_22rem]">
        <div>
          <div className="grid grid-cols-2 gap-4">
            <VideoPicker
              title="Reference"
              hint="The dance you want to match"
              file={input.reference}
              onFile={(reference) => change({ reference, referenceStart: "", referenceEnd: "" })}
              start={input.referenceStart}
              onStart={(referenceStart) => change({ referenceStart })}
              end={input.referenceEnd}
              onEnd={(referenceEnd) => change({ referenceEnd })}
              videoRef={referenceVideo}
              disabled={loading}
            />
            <VideoPicker
              title="Practice"
              hint="Your own take of the same dance"
              file={input.practice}
              onFile={(practice) => change({ practice, practiceStart: "", practiceEnd: "" })}
              start={input.practiceStart}
              onStart={(practiceStart) => change({ practiceStart })}
              end={input.practiceEnd}
              onEnd={(practiceEnd) => change({ practiceEnd })}
              videoRef={practiceVideo}
              disabled={loading}
              onPlay={() => setPlaying(true)}
              onPause={() => setPlaying(false)}
              onEnded={() => referenceVideo.current?.pause()}
            />
          </div>
          {ready && (
            <button
              type="button"
              onClick={togglePlayBoth}
              className="mt-5 rounded-md border border-muted bg-panel px-4 py-2 font-medium transition-colors duration-150 hover:bg-accent-soft"
            >
              {playing ? "Pause both" : "Play both"}
            </button>
          )}
        </div>

        <div className="rounded-lg border border-line bg-panel p-5 lg:sticky lg:top-6">
          <label className="flex items-start gap-3">
            <input
              type="checkbox"
              checked={input.mirror}
              disabled={loading}
              onChange={(event) => change({ mirror: event.target.checked })}
              className="mt-1 size-4 shrink-0"
            />
            <span>
              Flip the reference
              <span className="block text-sm text-muted">Turn this on if you dance it as a mirror image.</span>
            </span>
          </label>

          <button
            type="submit"
            disabled={!ready || loading}
            className="mt-5 w-full rounded-md bg-accent px-4 py-2.5 font-semibold text-white transition-colors duration-150 hover:bg-accent-dark disabled:bg-line disabled:text-muted"
          >
            {loading ? "Analyzing…" : "Analyze"}
          </button>

          <div aria-live="polite" className="mt-5">
            {status === "idle" && (
              <p className="text-sm text-muted">
                {ready
                  ? "Set each video to start and stop at the same points in the dance, so walking into place doesn't count."
                  : "Add both videos to get a grade, a score for your arms, legs and core, and the moments to work on."}
              </p>
            )}
            {loading && (
              <div>
                <p className="text-sm text-muted">Finding your pose in every frame. Short clips usually take under a minute.</p>
                <div className="mt-5 space-y-3 motion-safe:animate-pulse" aria-hidden="true">
                  <div className="h-14 w-40 rounded-md bg-line" />
                  <div className="h-4 rounded bg-line" />
                  <div className="h-4 rounded bg-line" />
                  <div className="h-4 rounded bg-line" />
                </div>
              </div>
            )}
            {status === "error" && (
              <p role="alert" className="rounded-md bg-danger-soft px-3 py-2.5 text-danger">
                {error}
              </p>
            )}
            {status === "done" && <Results result={result} onSeek={showNote} />}
          </div>
        </div>
      </form>
    </div>
  );
}

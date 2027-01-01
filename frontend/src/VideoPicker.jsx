import { useEffect, useState } from "react";

function TimeField({ label, min, placeholder, value, onChange, onUseCurrent, canUseCurrent, disabled }) {
  return (
    <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-sm">
      <label className="flex items-center gap-2 whitespace-nowrap">
        <span className="w-14">{label}</span>
        <input
          type="number"
          min={min}
          step="0.1"
          inputMode="decimal"
          placeholder={placeholder}
          value={value}
          disabled={disabled}
          onChange={(event) => onChange(event.target.value)}
          className="w-16 rounded-md border border-muted bg-panel px-2 py-1 tabular-nums placeholder:text-muted"
        />
        sec
      </label>
      {canUseCurrent && (
        <button
          type="button"
          onClick={() => onChange(onUseCurrent())}
          disabled={disabled}
          aria-label={`${label} the current time`}
          className="rounded text-accent underline underline-offset-4 hover:text-accent-dark disabled:opacity-50"
        >
          Use current time
        </button>
      )}
    </div>
  );
}

export default function VideoPicker({
  title,
  hint,
  file,
  onFile,
  start,
  onStart,
  end,
  onEnd,
  videoRef,
  disabled,
  ...videoEvents
}) {
  const [url, setUrl] = useState(null);
  const [cantPreview, setCantPreview] = useState(false);
  const [dragging, setDragging] = useState(false);

  // Give the browser a temporary address for the chosen file so <video> can play
  // it, and free it again when the file changes.
  useEffect(() => {
    setCantPreview(false);
    if (!file) return setUrl(null);
    const address = URL.createObjectURL(file);
    setUrl(address);
    return () => URL.revokeObjectURL(address);
  }, [file]);

  function choose(files) {
    if (files[0] && !disabled) onFile(files[0]);
  }

  function currentTime() {
    return (videoRef.current?.currentTime ?? 0).toFixed(1);
  }

  const fileInput = (
    <input
      type="file"
      accept="video/*,.mov"
      className="sr-only"
      disabled={disabled}
      aria-label={`${title} video`}
      onChange={(event) => {
        choose(event.target.files);
        event.target.value = ""; // lets the same file be picked again
      }}
    />
  );

  return (
    <section
      aria-label={title}
      className="min-w-0"
      onDragOver={(event) => {
        event.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(event) => {
        event.preventDefault();
        setDragging(false);
        choose(event.dataTransfer.files);
      }}
    >
      <div className="mb-2 flex items-baseline justify-between gap-3">
        <h2 className="font-semibold">{title}</h2>
        {file && (
          <label className="cursor-pointer rounded text-sm text-accent underline underline-offset-4 hover:text-accent-dark has-focus-visible:outline-2 has-focus-visible:outline-accent has-disabled:cursor-default has-disabled:opacity-50">
            Change
            {fileInput}
          </label>
        )}
      </div>

      {!file ? (
        <label
          className={`flex aspect-9/16 max-h-[68vh] w-full cursor-pointer flex-col items-center justify-center gap-3 rounded-lg border border-dashed px-4 text-center transition-colors duration-150 hover:border-accent hover:bg-accent-soft has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-accent ${
            dragging ? "border-accent bg-accent-soft" : "border-muted bg-panel"
          }`}
        >
          <svg viewBox="0 0 24 24" className="size-7 text-accent" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M12 16V4m0 0L7 9m5-5 5 5M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3" />
          </svg>
          <span className="font-medium">Choose a video</span>
          <span className="max-w-[24ch] text-sm text-muted">{hint}</span>
          {fileInput}
        </label>
      ) : cantPreview ? (
        <div className="flex aspect-9/16 max-h-[68vh] w-full items-center justify-center rounded-lg bg-stage px-5 text-center text-sm text-white">
          Your browser can't play this file. You can still try to analyze it.
        </div>
      ) : (
        <video
          ref={videoRef}
          src={url ?? undefined}
          controls
          playsInline
          preload="auto"
          onError={() => url && setCantPreview(true)}
          className={`aspect-9/16 max-h-[68vh] w-full rounded-lg bg-stage object-contain ${dragging ? "outline-2 outline-accent" : ""}`}
          {...videoEvents}
        />
      )}

      {file && (
        <>
          <p className="mt-2 truncate text-sm text-muted" title={file.name}>
            {file.name}
          </p>
          <div className="mt-2 space-y-2">
            <TimeField label="Start at" min="0" placeholder="0" value={start} onChange={onStart} onUseCurrent={currentTime} canUseCurrent={!cantPreview} disabled={disabled} />
            <TimeField label="Stop at" min="0.1" placeholder="end" value={end} onChange={onEnd} onUseCurrent={currentTime} canUseCurrent={!cantPreview} disabled={disabled} />
          </div>
        </>
      )}
    </section>
  );
}

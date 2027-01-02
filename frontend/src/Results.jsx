const PARTS = [
  ["arms", "Arms"],
  ["legs", "Legs"],
  ["core", "Core"],
];

// "0:04 Bend your left knee less (43° off)" -> ["0:04", "Bend your left knee less", "(43° off)"]
function splitMessage(message) {
  const space = message.indexOf(" ");
  const angle = message.lastIndexOf(" (");
  return [message.slice(0, space), message.slice(space + 1, angle), message.slice(angle + 1)];
}

export default function Results({ result, onSeek }) {
  const { scores, feedback } = result;

  return (
    <div>
      <div className="flex items-center gap-4">
        <p className="text-6xl leading-none font-bold">
          <span className="sr-only">Grade </span>
          {scores.grade}
        </p>
        <p className="text-lg">
          <span className="font-semibold tabular-nums">{scores.overall.toFixed(1)}</span>
          <span className="text-muted"> out of 100</span>
        </p>
      </div>

      <dl className="mt-5 space-y-3">
        {PARTS.map(([key, label]) => (
          <div key={key} className="grid grid-cols-[3rem_1fr_2.75rem] items-center gap-3">
            <dt>{label}</dt>
            <dd className="order-last text-right tabular-nums">{scores[key].toFixed(1)}</dd>
            <div className="h-2 overflow-hidden rounded-full bg-line" aria-hidden="true">
              <div className="h-full rounded-full bg-accent" style={{ width: `${scores[key]}%` }} />
            </div>
          </div>
        ))}
      </dl>

      <h3 className="mt-7 font-semibold">What to fix</h3>
      {feedback.length === 0 ? (
        <p className="mt-1 text-muted">No big mistakes found.</p>
      ) : (
        <>
          <p className="mt-1 text-sm text-muted">Select a note to see that moment in both videos.</p>
          <ul className="mt-2 divide-y divide-line border-y border-line">
            {feedback.map((note) => {
              const [time, text, angle] = splitMessage(note.message);
              return (
                <li key={note.second}>
                  <button
                    type="button"
                    onClick={() => onSeek(note.second)}
                    className="flex w-full gap-3 px-2 py-2.5 text-left transition-colors duration-150 hover:bg-accent-soft"
                  >
                    <span className="font-medium text-accent tabular-nums">{time}</span>
                    <span>
                      {text} <span className="text-sm whitespace-nowrap text-muted">{angle}</span>
                    </span>
                  </button>
                </li>
              );
            })}
          </ul>
        </>
      )}
      <p className="mt-4 text-sm text-muted">Saved as analysis {result.id}.</p>
    </div>
  );
}

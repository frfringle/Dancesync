// The API's own messages are short, so add what to do about each one.
const ADVICE = {
  "no dancer found in some frames":
    "We lost the dancer in part of a video. Use a clip with one dancer, good light and the whole body in frame.",
  "torso length is missing or is zero":
    "We couldn't find a full body in one of the videos. Check that the shoulders and hips are visible, and that the end times are right.",
  "Could not open video source":
    "One of those files couldn't be read as a video. Try exporting it as an MP4.",
};

const SERVER_PROBLEM =
  "The server couldn't finish this. Check that the API and the database are both running, then try again.";

export async function analyzeVideos({ reference, practice, referenceEnd, practiceEnd, mirror }) {
  const form = new FormData();
  form.append("ref", reference);
  form.append("practice", practice);
  form.append("mirror_ref", mirror);
  // An empty end time means "use the whole video", so it isn't sent at all.
  if (referenceEnd) form.append("ref_end", referenceEnd);
  if (practiceEnd) form.append("prac_end", practiceEnd);

  let response;
  try {
    response = await fetch("/api/analyses", { method: "POST", body: form });
  } catch {
    throw new Error(SERVER_PROBLEM);
  }
  if (response.ok) return response.json();

  const body = await response.json().catch(() => null);
  // `detail` is text for our own errors, but a list when FastAPI rejects a field.
  if (response.status === 422 && typeof body?.detail === "string") {
    const known = Object.keys(ADVICE).find((message) => body.detail.startsWith(message));
    throw new Error(known ? ADVICE[known] : body.detail);
  }
  if (response.status === 422) {
    throw new Error("Check the end times. They need to be numbers above 0.");
  }
  throw new Error(SERVER_PROBLEM);
}

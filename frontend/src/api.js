// The API's own messages are short, so add what to do about each one.
const ADVICE = {
  "no dancer found in some frames":
    "We lost the dancer in part of a video. Use a clip with one dancer, good light and the whole body in frame.",
  "torso length is missing or is zero":
    "We couldn't find a full body in one of the videos. Check that the shoulders and hips are visible, and that the start and stop times are right.",
  "nothing left after trimming":
    "One of the start times is past the stop time or the end of the video. Check both videos.",
  "Could not open video source":
    "One of those files couldn't be read as a video. Try exporting it as an MP4.",
  "video is over 5 minutes": "Videos can be up to 5 minutes long. Cut the clip down and try again.",
  "video is over 500 MB": "Videos can be up to 500 MB. Export a smaller version and try again.",
  "could not store the videos":
    "The videos were analyzed but couldn't be saved to S3. Sign in to AWS again or check the bucket name, then retry.",
};

const SERVER_PROBLEM =
  "The server couldn't finish this. Check that the API and the database are both running, then try again.";

export async function analyzeVideos(input) {
  const { reference, practice, referenceStart, referenceEnd, practiceStart, practiceEnd, mirror } = input;
  const form = new FormData();
  form.append("ref", reference);
  form.append("practice", practice);
  form.append("mirror_ref", mirror);
  // An empty time means "from the beginning" or "to the end", so it isn't sent at all.
  if (referenceStart) form.append("ref_start", referenceStart);
  if (practiceStart) form.append("prac_start", practiceStart);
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
  if (typeof body?.detail === "string") {
    const known = Object.keys(ADVICE).find((message) => body.detail.startsWith(message));
    if (known) throw new Error(ADVICE[known]);
    if (response.status === 422) throw new Error(body.detail);
  }
  if (response.status === 422) {
    throw new Error("Check the times. Starts can't be below 0, and stops must be above 0.");
  }
  throw new Error(SERVER_PROBLEM);
}

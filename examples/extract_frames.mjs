// Extract evenly spaced frames from video files by URL. Node 18+, no dependencies.
//   APIFY_TOKEN=... node extract_frames.mjs https://media.w3.org/2010/05/sintel/trailer.mp4
const ACTOR = 'picdev~video-frame-extractor-mp4-to-jpg';
const videoUrls = process.argv.slice(2);

const res = await fetch(`https://api.apify.com/v2/acts/${ACTOR}/run-sync-get-dataset-items`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${process.env.APIFY_TOKEN}`,
  },
  body: JSON.stringify({ videoUrls, mode: 'count', frameCount: 8, maxWidth: 1280 }),
});
if (!res.ok) throw new Error(`${res.status} ${await res.text()}`);

for (const item of await res.json()) {
  if (item.type === 'frame') {
    console.log(`${item.timestamp}  ${item.imageUrl}`);
  } else if (item.status === 'error') {
    console.error(`FAILED ${item.videoUrl}: ${item.error}`);
  } else {
    console.log(`# ${item.videoUrl}: ${item.framesExtracted} frames, contact sheet ${item.contactSheetUrl}`);
  }
}

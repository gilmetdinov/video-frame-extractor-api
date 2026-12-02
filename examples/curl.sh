#!/bin/sh
# One frame per scene change from one video, as JSON rows with image links.
curl -s -X POST \
  "https://api.apify.com/v2/acts/picdev~video-frame-extractor-mp4-to-jpg/run-sync-get-dataset-items" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"videoUrls": ["https://media.w3.org/2010/05/sintel/trailer.mp4"], "mode": "scenes", "maxFramesPerVideo": 30}'

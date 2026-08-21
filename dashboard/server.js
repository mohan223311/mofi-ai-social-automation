const fs = require("fs");
const path = require("path");
const express = require("express");

function loadEnv(filePath) {
  const raw = fs.readFileSync(filePath, "utf8");
  for (const line of raw.split("\n")) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#")) continue;
    const idx = trimmed.indexOf("=");
    if (idx === -1) continue;
    const key = trimmed.slice(0, idx).trim();
    const value = trimmed.slice(idx + 1).trim();
    if (!(key in process.env)) process.env[key] = value;
  }
}
loadEnv(path.join(__dirname, ".env"));

const API_KEY = process.env.UPLOAD_POST_API_KEY;
const PROFILE = process.env.UPLOAD_POST_PROFILE || "ai";
const PORT = process.env.PORT || 5177;
const UPLOAD_BASE = "https://api.upload-post.com/api";

const DAY1_DIR = path.join(__dirname, "..", "day 1");
const IMAGE1 = path.join(DAY1_DIR, "image1_0.png");
const IMAGE2 = path.join(DAY1_DIR, "image2_0.png");
const VIDEO = path.join(DAY1_DIR, "video.mp4");

const app = express();
app.use(express.static(path.join(__dirname, "public")));
app.use("/assets/day1", express.static(DAY1_DIR));

app.get("/api/day1-status", (req, res) => {
  res.json({
    image1: fs.existsSync(IMAGE1),
    image2: fs.existsSync(IMAGE2),
    video: fs.existsSync(VIDEO),
    apiKeyConfigured: Boolean(API_KEY),
  });
});

function fileToBlob(filePath, mime) {
  const buf = fs.readFileSync(filePath);
  return new Blob([buf], { type: mime });
}

async function callUploadPost(endpoint, form) {
  const res = await fetch(`${UPLOAD_BASE}/${endpoint}`, {
    method: "POST",
    headers: { Authorization: `Apikey ${API_KEY}` },
    body: form,
  });
  let data;
  try {
    data = await res.json();
  } catch {
    data = { raw: await res.text().catch(() => "") };
  }
  return { ok: res.ok, status: res.status, data };
}

async function postVideoToInstagram() {
  const form = new FormData();
  form.append("video", fileToBlob(VIDEO, "video/mp4"), "video.mp4");
  form.append("user", PROFILE);
  form.append("platform[]", "instagram");
  form.append("title", "What is an AI Agent? — MOFI AI");
  form.append("media_type", "REELS");
  return callUploadPost("upload", form);
}

async function postImagesToInstagram() {
  const form = new FormData();
  form.append("photos[]", fileToBlob(IMAGE1, "image/png"), "image1.png");
  form.append("photos[]", fileToBlob(IMAGE2, "image/png"), "image2.png");
  form.append("user", PROFILE);
  form.append("platform[]", "instagram");
  form.append("title", "MOFI AI — Book a Demo. AI Consulting & Training for Business Owners.");
  form.append("media_type", "CAROUSEL");
  return callUploadPost("upload_photos", form);
}

async function postImageToLinkedIn() {
  const form = new FormData();
  form.append("photos[]", fileToBlob(IMAGE1, "image/png"), "image1.png");
  form.append("user", PROFILE);
  form.append("platform[]", "linkedin");
  form.append("title", "AI won't replace you. Someone using AI will. — MOFI AI");
  return callUploadPost("upload_photos", form);
}

app.get("/api/post/day1", async (req, res) => {
  res.setHeader("Content-Type", "text/event-stream");
  res.setHeader("Cache-Control", "no-cache");
  res.setHeader("Connection", "keep-alive");
  res.flushHeaders();

  const send = (event) => res.write(`data: ${JSON.stringify(event)}\n\n`);

  if (!API_KEY) {
    send({ step: "config", status: "error", message: "UPLOAD_POST_API_KEY is not set on the server." });
    return res.end();
  }

  const steps = [
    { key: "ig-video", label: "Posting video to Instagram (Reel)", run: postVideoToInstagram },
    { key: "ig-images", label: "Posting 2 images to Instagram (Carousel)", run: postImagesToInstagram },
    { key: "li-image", label: "Posting 1 image to LinkedIn", run: postImageToLinkedIn },
  ];

  for (const step of steps) {
    send({ step: step.key, status: "running", message: step.label });
    try {
      const result = await step.run();
      send({
        step: step.key,
        status: result.ok ? "success" : "error",
        message: result.ok
          ? `Done — ${step.label}`
          : `Failed (HTTP ${result.status}): ${JSON.stringify(result.data)}`,
        data: result.data,
      });
    } catch (err) {
      send({ step: step.key, status: "error", message: `Error: ${err.message}` });
    }
  }

  send({ step: "done", status: "done", message: "All posting steps finished." });
  res.end();
});

app.listen(PORT, () => {
  console.log(`MOFI AI dashboard running at http://localhost:${PORT}`);
});

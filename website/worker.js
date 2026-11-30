import indexHtml from "./index.html";

const REPO = "Andacbasaran/LocalVoice";
const RELEASE_BASE = `https://github.com/${REPO}/releases/latest/download`;

const DOWNLOAD_MAP = {
  "/downloads/LocalVoice-Windows.zip": `${RELEASE_BASE}/LocalVoice-Portable-v1.0.0-Windows-x64.zip`,
  "/downloads/LocalVoice-macOS.dmg": `${RELEASE_BASE}/LocalVoice-v1.0.0-macOS-arm64.dmg`,
  "/downloads/LocalVoice-Linux.tar.gz": `${RELEASE_BASE}/LocalVoice-v1.0.0-Linux-x86_64.tar.gz`,
};

export default {
  async fetch(request) {
    const url = new URL(request.url);
    if (DOWNLOAD_MAP[url.pathname]) {
      return Response.redirect(DOWNLOAD_MAP[url.pathname], 302);
    }
    return new Response(indexHtml, {
      headers: {
        "content-type": "text/html; charset=UTF-8",
        "cache-control": "public, max-age=300",
        "x-content-type-options": "nosniff",
      },
    });
  },
};

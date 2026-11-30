import INDEX_HTML from "./index.html";

const SITE_ORIGIN = "https://localvoice.andacbasaran.com";
const GITHUB_REPO = "Andacbasaran/LocalVoice";
const GITHUB_BRANCH = "main";
const RELEASES_FALLBACK_URL = `https://github.com/${GITHUB_REPO}/releases/latest`;
const APP_VERSION = "1.1.0";

let cachedReleaseAssets = null;
let cachedReleaseAtMs = 0;
const RELEASE_CACHE_TTL_MS = 5 * 60 * 1000;

function githubApiHeaders(env, accept) {
  const headers = {
    Accept: accept,
    "User-Agent": "LocalVoice-Cloudflare-Worker",
  };
  if (env && typeof env.GITHUB_TOKEN === "string" && env.GITHUB_TOKEN.trim()) {
    headers.Authorization = `Bearer ${env.GITHUB_TOKEN.trim()}`;
  }
  return headers;
}

function versionedDownloadFallbacks() {
  const base = `https://github.com/${GITHUB_REPO}/releases/download/v${APP_VERSION}`;
  return {
    windowsExeUrl: `${base}/LocalVoice-Setup-v${APP_VERSION}-Windows-x64.exe`,
    windowsZipUrl: `${base}/LocalVoice-Portable-v${APP_VERSION}-Windows-x64.zip`,
    macosUrl: `${base}/LocalVoice-v${APP_VERSION}-macOS-arm64.dmg`,
    linuxUrl: `${base}/LocalVoice-v${APP_VERSION}-Linux-x86_64.tar.gz`,
  };
}

async function getLatestReleaseAssetUrls(env) {
  const now = Date.now();
  if (cachedReleaseAssets && now - cachedReleaseAtMs < RELEASE_CACHE_TTL_MS) {
    return cachedReleaseAssets;
  }
  const result = versionedDownloadFallbacks();
  try {
    const resp = await fetch(`https://api.github.com/repos/${GITHUB_REPO}/releases/latest`, {
      headers: githubApiHeaders(env, "application/vnd.github+json"),
      cf: { cacheEverything: true, cacheTtl: 300 },
    });
    if (resp.ok) {
      const release = await resp.json();
      const assets = Array.isArray(release?.assets) ? release.assets : [];
      const winExe =
        assets.find((a) => /^LocalVoice-Setup-.*\.exe$/i.test(a?.name || "")) ||
        assets.find((a) => /\.exe$/i.test(a?.name || ""));
      const winZip = assets.find((a) => /LocalVoice.*Windows.*\.zip$/i.test(a?.name || ""));
      const macDmg =
        assets.find((a) => /LocalVoice.*macOS.*\.dmg$/i.test(a?.name || "")) ||
        assets.find((a) => /\.dmg$/i.test(a?.name || ""));
      const linuxTar =
        assets.find((a) => /LocalVoice.*Linux.*\.tar\.gz$/i.test(a?.name || "")) ||
        assets.find((a) => /\.tar\.gz$/i.test(a?.name || ""));

      if (winExe?.browser_download_url) result.windowsExeUrl = winExe.browser_download_url;
      if (winZip?.browser_download_url) result.windowsZipUrl = winZip.browser_download_url;
      if (macDmg?.browser_download_url) result.macosUrl = macDmg.browser_download_url;
      if (linuxTar?.browser_download_url) result.linuxUrl = linuxTar.browser_download_url;
      cachedReleaseAssets = result;
      cachedReleaseAtMs = now;
    }
  } catch (_) {
    // Fallback to deterministic versioned URLs
  }
  return result;
}

const STATIC_ROUTES = {
  "/assets/ui_preview.png": { repoPath: "/assets/ui_preview.png", contentType: "image/png" },
  "/assets/ui_preview_audiobook.png": { repoPath: "/assets/ui_preview_audiobook.png", contentType: "image/png" },
  "/assets/ui_preview_settings.png": { repoPath: "/assets/ui_preview_settings.png", contentType: "image/png" },
  "/assets/benchmark_chart.png": { repoPath: "/assets/benchmark_chart.png", contentType: "image/png" },
  "/assets/app_icon.png": { repoPath: "/assets/app_icon.png", contentType: "image/png" },
  "/assets/app_icon.ico": { repoPath: "/assets/app_icon.ico", contentType: "image/x-icon" },
  "/favicon.ico": { repoPath: "/assets/app_icon.ico", contentType: "image/x-icon" },
};

function withSecurityHeaders(headersInit = {}) {
  const headers = new Headers(headersInit);
  headers.set("X-Content-Type-Options", "nosniff");
  headers.set("Referrer-Policy", "strict-origin-when-cross-origin");
  headers.set("X-Frame-Options", "SAMEORIGIN");
  headers.set("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
  return headers;
}

function redirectWithSecurity(targetUrl) {
  return new Response(null, {
    status: 302,
    headers: withSecurityHeaders({ Location: targetUrl, "Cache-Control": "no-store" }),
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const pathname = url.pathname;

    if (pathname === "/downloads/LocalVoice.exe" || pathname === "/LocalVoice.exe") {
      const { windowsExeUrl } = await getLatestReleaseAssetUrls(env);
      return redirectWithSecurity(windowsExeUrl || RELEASES_FALLBACK_URL);
    }
    if (pathname === "/downloads/LocalVoice-Windows.zip") {
      const { windowsZipUrl } = await getLatestReleaseAssetUrls(env);
      return redirectWithSecurity(windowsZipUrl || RELEASES_FALLBACK_URL);
    }
    if (pathname === "/downloads/LocalVoice-macOS.dmg") {
      const { macosUrl } = await getLatestReleaseAssetUrls(env);
      return redirectWithSecurity(macosUrl || RELEASES_FALLBACK_URL);
    }
    if (pathname === "/downloads/LocalVoice-Linux.tar.gz") {
      const { linuxUrl } = await getLatestReleaseAssetUrls(env);
      return redirectWithSecurity(linuxUrl || RELEASES_FALLBACK_URL);
    }

    if (pathname === "/robots.txt") {
      return new Response(`User-agent: *\nAllow: /\nSitemap: ${SITE_ORIGIN}/sitemap.xml\n`, {
        status: 200,
        headers: withSecurityHeaders({ "Content-Type": "text/plain; charset=utf-8" }),
      });
    }

    if (pathname === "/sitemap.xml") {
      const today = new Date().toISOString().slice(0, 10);
      const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>${SITE_ORIGIN}/</loc><lastmod>${today}</lastmod><priority>1.0</priority></url>\n</urlset>\n`;
      return new Response(xml, {
        status: 200,
        headers: withSecurityHeaders({ "Content-Type": "application/xml; charset=utf-8" }),
      });
    }

    const route = STATIC_ROUTES[pathname];
    if (route) {
      const upstreamUrl = `https://raw.githubusercontent.com/${GITHUB_REPO}/${GITHUB_BRANCH}${route.repoPath}`;
      const upstream = await fetch(upstreamUrl, { cf: { cacheEverything: true, cacheTtl: 300 } });
      if (!upstream.ok) {
        return new Response("Asset unavailable", { status: 502, headers: withSecurityHeaders() });
      }
      return new Response(upstream.body, {
        status: 200,
        headers: withSecurityHeaders({
          "Content-Type": route.contentType,
          "Cache-Control": "public, max-age=300",
        }),
      });
    }

    return new Response(INDEX_HTML, {
      status: 200,
      headers: withSecurityHeaders({
        "Content-Type": "text/html; charset=UTF-8",
        "Cache-Control": "public, max-age=300",
      }),
    });
  },
};

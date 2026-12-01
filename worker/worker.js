// Cloudflare Worker: يستقبل ضغطة الزر من الموقع ويشغّل GitHub Action.
// المتغيرات (Settings → Variables and Secrets):
//   GITHUB_TOKEN  (Secret)  توكن بصلاحية Actions: Read and write على هذا المستودع فقط
//   RADAR_KEY     (Secret)  كلمة سر تختارها، تدخلها في نافذة الزر
//   REPO          (Text)    "USER/REPO"
//   ALLOW_ORIGIN  (Text)    رابط موقعك، مثال https://radar.pages.dev
//   COOLDOWN_MIN  (Text)    اختياري، الافتراضي 30 دقيقة بين تشغيلين
const WORKFLOW = "update-data.yml";

function cors(env) {
  return {
    "Access-Control-Allow-Origin": env.ALLOW_ORIGIN || "*",
    "Access-Control-Allow-Headers": "X-Radar-Key, Content-Type",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Vary": "Origin",
  };
}
function json(env, obj, status = 200) {
  return new Response(JSON.stringify(obj), { status, headers: { "Content-Type": "application/json", ...cors(env) } });
}
function gh(env, path, init = {}) {
  return fetch(`https://api.github.com/repos/${env.REPO}${path}`, {
    ...init,
    headers: {
      Authorization: `Bearer ${env.GITHUB_TOKEN}`,
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "radar-trigger",
      ...(init.headers || {}),
    },
  });
}
function sameKey(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}
async function latestRun(env) {
  const r = await gh(env, `/actions/workflows/${WORKFLOW}/runs?per_page=1`);
  if (!r.ok) throw new Error("github " + r.status);
  const j = await r.json();
  return (j.workflow_runs || [])[0] || null;
}

export default {
  async fetch(req, env) {
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(env) });
    const url = new URL(req.url);
    if (!sameKey(req.headers.get("X-Radar-Key") || "", env.RADAR_KEY || "")) return json(env, { error: "مفتاح غير صحيح" }, 401);
    try {
      if (url.pathname === "/status" && req.method === "GET") {
        const run = await latestRun(env);
        return json(env, run ? { status: run.status, conclusion: run.conclusion, url: run.html_url, created: run.created_at } : { status: "none" });
      }
      if (url.pathname === "/trigger" && req.method === "POST") {
        const run = await latestRun(env);
        if (run && run.status !== "completed") return json(env, { error: "يوجد تحديث يعمل الآن" }, 429);
        const cool = (parseInt(env.COOLDOWN_MIN, 10) || 30) * 60000;
        if (run && Date.now() - new Date(run.created_at).getTime() < cool) {
          return json(env, { error: "انتظر قليلًا قبل تحديث جديد (حماية من استهلاك الرصيد)" }, 429);
        }
        const r = await gh(env, `/actions/workflows/${WORKFLOW}/dispatches`, {
          method: "POST",
          body: JSON.stringify({ ref: "main", inputs: { mode: "pr", focus: "" } }),
        });
        if (r.status !== 204) return json(env, { error: "رفض GitHub الطلب (" + r.status + ")" }, 502);
        return json(env, { ok: true });
      }
      return json(env, { error: "غير موجود" }, 404);
    } catch (e) {
      return json(env, { error: "خطأ في الاتصال بـ GitHub" }, 502);
    }
  },
};

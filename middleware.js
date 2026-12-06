// ページを見る前にパスワードを聞く（Basic認証）。
// パスワードは Vercel の環境変数 SITE_PASSWORD にだけ置く（ここには書かない）。
// SITE_PASSWORD が未設定のときは、誰も見られないようにする。
export const config = { matcher: "/:path*" };

function same(a, b) {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

export default function middleware(request) {
  const expected = process.env.SITE_PASSWORD;
  if (!expected) {
    return new Response("パスワードがまだ設定されていません。", {
      status: 503,
      headers: { "content-type": "text/plain; charset=utf-8" },
    });
  }
  const auth = request.headers.get("authorization") || "";
  if (auth.startsWith("Basic ")) {
    try {
      const raw = new TextDecoder().decode(
        Uint8Array.from(atob(auth.slice(6)), (c) => c.charCodeAt(0)),
      );
      const pass = raw.slice(raw.indexOf(":") + 1);
      if (same(pass, expected)) return; // 通す
    } catch {}
  }
  return new Response("パスワードが必要です。", {
    status: 401,
    headers: {
      "WWW-Authenticate": 'Basic realm="water-quality", charset="UTF-8"',
      "content-type": "text/plain; charset=utf-8",
    },
  });
}

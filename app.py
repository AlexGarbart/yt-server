from flask import Flask, request, jsonify
import yt_dlp

app = Flask(__name__)

def pick_best_audio(formats):
    best = None
    for f in formats or []:
        if f.get("vcodec") == "none" and f.get("acodec") != "none":
            if not best or (f.get("abr") or 0) > (best.get("abr") or 0):
                best = f
    return best

@app.get("/healthz")
def healthz():
    return "ok", 200

@app.get("/direct")
def direct():
    url = request.args.get("url")
    if not url:
        return jsonify({"error": "missing 'url'"}), 400
    ydl_opts = {"quiet": True, "noplaylist": True, "nocheckcertificate": True}
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
        f = pick_best_audio(info.get("formats"))
        return jsonify({
            "title": info.get("title"),
            "duration": info.get("duration"),
            "direct_url": (f or info).get("url")
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)

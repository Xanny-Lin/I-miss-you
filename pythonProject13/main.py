from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote


HOST = "127.0.0.1"
PORT = 8000
BASE_DIR = Path(__file__).resolve().parent

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>For You</title>
    <style>
        :root {
            --panel: rgba(19, 15, 24, 0.72);
            --panel-border: rgba(255, 255, 255, 0.14);
            --text: #fff8f4;
            --muted: #d8c7c1;
            --accent-strong: #ffd36e;
            --shadow: 0 24px 80px rgba(0, 0, 0, 0.45);
        }

        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            min-height: 100vh;
            color: var(--text);
            font-family: Georgia, "Times New Roman", serif;
            background:
                radial-gradient(circle at top, rgba(255, 142, 161, 0.18), transparent 35%),
                radial-gradient(circle at bottom right, rgba(255, 211, 110, 0.16), transparent 30%),
                linear-gradient(160deg, #09070b, #19101a 45%, #0b0910);
        }

        .page {
            width: min(1100px, calc(100% - 32px));
            margin: 0 auto;
            padding: 32px 0 56px;
        }

        .hero {
            display: grid;
            grid-template-columns: 1.2fr 0.8fr;
            gap: 24px;
            align-items: stretch;
        }

        .hero-card,
        .message-card,
        .memory-card,
        .note-card {
            background: var(--panel);
            border: 1px solid var(--panel-border);
            border-radius: 28px;
            box-shadow: var(--shadow);
            backdrop-filter: blur(16px);
        }

        .hero-card {
            overflow: hidden;
            position: relative;
            min-height: 70vh;
        }

        .hero-card video {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }

        .hero-overlay {
            position: absolute;
            inset: 0;
            background: linear-gradient(to top, rgba(5, 3, 7, 0.86), rgba(5, 3, 7, 0.18) 45%, rgba(5, 3, 7, 0.05));
            display: flex;
            flex-direction: column;
            justify-content: flex-end;
            padding: 28px;
        }

        .eyebrow {
            letter-spacing: 0.25em;
            text-transform: uppercase;
            font-size: 0.72rem;
            color: var(--accent-strong);
            margin-bottom: 12px;
        }

        h1 {
            font-size: clamp(2.5rem, 6vw, 5rem);
            line-height: 0.95;
            margin: 0 0 16px;
        }

        .hero-copy {
            width: min(560px, 100%);
            color: var(--muted);
            font-size: 1rem;
            line-height: 1.6;
            margin-bottom: 18px;
        }

        .meta {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
        }

        .pill {
            padding: 10px 14px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.09);
            border: 1px solid rgba(255, 255, 255, 0.08);
            font-size: 0.92rem;
        }

        .message-card {
            padding: 28px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            gap: 24px;
        }

        .message-card h2,
        .memories h2,
        .note-card h2 {
            margin: 0 0 12px;
            font-size: 1.45rem;
        }

        .type-text {
            min-height: 140px;
            font-size: 1.08rem;
            line-height: 1.85;
            color: var(--text);
            white-space: pre-wrap;
            border-right: 2px solid rgba(255, 255, 255, 0.8);
            padding-right: 6px;
            animation: caret 0.9s steps(1) infinite;
        }

        @keyframes caret {
            50% {
                border-color: transparent;
            }
        }

        .message-card p,
        .note-card p {
            margin: 0;
            color: var(--muted);
            line-height: 1.7;
        }

        .memories {
            margin-top: 24px;
        }

        .memory-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 18px;
        }

        .memory-card {
            overflow: hidden;
            min-height: 330px;
            position: relative;
        }

        .memory-card img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }

        .memory-copy {
            position: absolute;
            inset: auto 0 0 0;
            padding: 20px;
            background: linear-gradient(to top, rgba(9, 7, 11, 0.94), rgba(9, 7, 11, 0.2));
        }

        .memory-copy h3 {
            margin: 0 0 8px;
            font-size: 1.12rem;
        }

        .memory-copy p {
            margin: 0;
            color: var(--muted);
            line-height: 1.55;
            font-size: 0.95rem;
        }

        .note-card {
            margin-top: 24px;
            padding: 28px;
        }

        .fallback {
            display: grid;
            place-items: center;
            height: 100%;
            text-align: center;
            padding: 24px;
            color: var(--muted);
            background:
                linear-gradient(160deg, rgba(255, 142, 161, 0.15), rgba(255, 211, 110, 0.12)),
                rgba(255, 255, 255, 0.04);
        }

        .fallback strong {
            color: var(--text);
            display: block;
            margin-bottom: 10px;
            font-size: 1.1rem;
        }

        .footer {
            margin-top: 18px;
            text-align: center;
            color: rgba(255, 248, 244, 0.65);
            font-size: 0.92rem;
        }

        .audio-note {
            margin-top: 10px;
            color: rgba(255, 248, 244, 0.72);
            font-size: 0.88rem;
        }

        @media (max-width: 900px) {
            .hero {
                grid-template-columns: 1fr;
            }

            .hero-card {
                min-height: 54vh;
            }

            .memory-grid {
                grid-template-columns: 1fr;
            }

            .memory-card {
                min-height: 280px;
            }
        }
    </style>
</head>
<body>
    <audio id="bgMusic" autoplay loop controls style="display:none;">
        <source src="/scott-street.mp3" type="audio/mpeg">
    </audio>

    <div class="page">
        <section class="hero">
            <div class="hero-card">
                <video autoplay muted loop playsinline controls id="mainVideo">
                    <source src="/video1.mp4" type="video/mp4">
                </video>
                <div class="hero-overlay">
                    <div class="eyebrow">A Real Message</div>
                    <h1>From My Heart, Not Pressure.</h1>
                    <p class="hero-copy">
                        This page is here to say what matters clearly: I still care about you, I value what we had,
                        and I wanted to share the memories that still mean a lot to me.
                    </p>
                    <div class="meta">
                        <div class="pill" id="counter">Thinking of you.</div>
                        <div class="pill">Scott Street ready if the audio file is added</div>
                    </div>
                </div>
            </div>

            <aside class="message-card">
                <div>
                    <h2>What I Want You To Know</h2>
                    <div class="type-text" id="typing"></div>
                </div>
                <p>
                    Put <code>video1.mp4</code> and your photo files in the same folder as this Python file.
                </p>
                <p class="audio-note">
                    For music, add your own <code>scott-street.mp3</code> file in this folder and the page will try to
                    play it automatically.
                </p>
            </aside>
        </section>

        <section class="memories">
            <h2>Our Memories</h2>
            <div class="memory-grid">
                <article class="memory-card">
                    <img src="/photo1.png" alt="Memory one" onerror="showFallback(this)">
                    <div class="memory-copy">
                        <h3>The Flowers</h3>
                        <p>One of those moments that feels too special to forget.</p>
                    </div>
                </article>

                <article class="memory-card">
                    <img src="/photo2.png" alt="Memory two" onerror="showFallback(this)">
                    <div class="memory-copy">
                        <h3>The Cute Little Things</h3>
                        <p>Even the playful memories still make me smile.</p>
                    </div>
                </article>

                <article class="memory-card">
                    <img src="/photo3.jpg" alt="Memory three" onerror="showFallback(this)">
                    <div class="memory-copy">
                        <h3>Us</h3>
                        <p>A memory that still feels warm every time I look at it.</p>
                    </div>
                </article>

                <article class="memory-card">
                    <img src="/photo4.jpg" alt="Memory four" onerror="showFallback(this)">
                    <div class="memory-copy">
                        <h3>One More Smile</h3>
                        <p>The kind of picture that makes the whole page feel more personal.</p>
                    </div>
                </article>
            </div>
        </section>

        <section class="note-card">
            <h2>One Last Thing</h2>
            <p>
                If this reaches you, I just hope you can feel that it came from love, reflection, and respect. No
                matter what happens, what we shared meant something real to me.
            </p>
        </section>

        <div class="footer">Made with your video and room for your photos.</div>
    </div>

    <script>
        const breakupDate = new Date("2026-04-01");
        const today = new Date();
        const days = Math.max(0, Math.ceil((today - breakupDate) / (1000 * 60 * 60 * 24)));
        document.getElementById("counter").textContent = days + " days since we broke up";

        const message = [
            "I know we broke up, and I know feelings cannot be forced.",
            "",
            "I just wanted to be honest that I still care about you deeply.",
            "",
            "If there is still room for a conversation, I would love that.",
            "If not, I will still be grateful for what we had.",
            "I don't expect anything from you.",
            "I just couldn't keep pretending that I was okay with how things ended, like it didn't matter.",
            "Because it did.",
            "You did.",
            "I think about you more than I should.",
            "Not in a way that's loud or dramatic.",
            "Just in quiet moments.",
            "Random things that remind me of you, and I don't really know what to do with that.",
            "I'm not asking you to come back or to feel the same way.",
            "I know it's not that simple.",
            "I just didn't want to leave things unsaid, like I never cared enough to try.",
            "But in truth,",
            "I care so much that I'm learning how to code just so I can do this for you.",
            "And you know how much I hate CS.",
            "If this is really the end, then I'll accept it.",
            "Not really.",
            "But I guess a part of me is still hoping.",
            "Maybe there's something left worth talking about.",
            "Please, I spent way too long making this."
        ].join("\\n");

        const typingEl = document.getElementById("typing");
        let index = 0;

        function typeMessage() {
            if (index < message.length) {
                typingEl.textContent += message.charAt(index);
                index += 1;
                setTimeout(typeMessage, 28);
            }
        }

        function showFallback(img) {
            const card = img.closest(".memory-card");
            if (!card || card.querySelector(".fallback")) {
                return;
            }

            img.style.display = "none";
            const fallback = document.createElement("div");
            fallback.className = "fallback";
            fallback.innerHTML = "<div><strong>Add a photo here</strong>Put photo1.png, photo2.png, photo3.jpg, and photo4.jpg next to this Python file.</div>";
            card.prepend(fallback);
        }

        function startMusic() {
            const music = document.getElementById("bgMusic");
            if (!music) {
                return;
            }

            music.play().catch(() => {
                document.body.addEventListener("click", () => {
                    music.play().catch(() => {});
                }, { once: true });
            });
        }

        typeMessage();
        startMusic();
    </script>
</body>
</html>
"""


class RomanticPageHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = unquote(self.path.split("?", 1)[0])

        if path in {"/", "/index.html"}:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML.encode("utf-8"))
            return

        file_name = path.lstrip("/")
        allowed_files = {"video1.mp4", "photo1.png", "photo2.png", "photo3.jpg", "photo4.jpg", "scott-street.mp3"}

        if file_name in allowed_files:
            file_path = BASE_DIR / file_name
            if file_path.exists() and file_path.is_file():
                content_type = self._content_type(file_path.suffix.lower())
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(file_path.stat().st_size))
                self.end_headers()
                self.wfile.write(file_path.read_bytes())
                return

        self.send_response(404)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"Not found")

    @staticmethod
    def _content_type(extension: str) -> str:
        if extension == ".mp4":
            return "video/mp4"
        if extension == ".mp3":
            return "audio/mpeg"
        if extension in {".jpg", ".jpeg"}:
            return "image/jpeg"
        if extension == ".png":
            return "image/png"
        return "application/octet-stream"


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), RomanticPageHandler)
    print(f"Serving from: {BASE_DIR}")
    print(f"Open: http://{HOST}:{PORT}")
    print("Make sure video1.mp4 is in this same folder.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\\nStopping server...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import app


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit("Usage: python tools/render_page_snapshot.py <url_path> <scroll_y> <output.html>")

    url_path = sys.argv[1]
    scroll_y = int(sys.argv[2])
    out_path = Path(sys.argv[3])

    with app.test_client() as client:
        response = client.get(url_path)
        html = response.get_data(as_text=True)

    html = html.replace('href="/static/', 'href="http://127.0.0.1:5000/static/')
    html = html.replace('src="/static/', 'src="http://127.0.0.1:5000/static/')
    html = html.replace(
        "</body>",
        f"<script>setTimeout(() => window.scrollTo(0, {scroll_y}), 100);</script></body>",
    )
    out_path.write_text(html, encoding="utf-8")
    print(out_path.resolve())


if __name__ == "__main__":
    main()

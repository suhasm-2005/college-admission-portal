import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import app


def main() -> None:
    out_path = Path("report_review/admin_snapshot.html")

    with app.test_client() as client:
        with client.session_transaction() as session:
            session["admin_logged_in"] = True
        response = client.get("/admin")
        response.raise_for_status = lambda: None
        html = response.get_data(as_text=True)

    html = html.replace('href="/static/', 'href="http://127.0.0.1:5000/static/')
    html = html.replace('src="/static/', 'src="http://127.0.0.1:5000/static/')
    out_path.write_text(html, encoding="utf-8")
    print(out_path.resolve())


if __name__ == "__main__":
    main()

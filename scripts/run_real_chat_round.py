from pathlib import Path
import sys

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.main import app


def main() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/chat/round",
        json={
            "message": "I very like this kind of small cafe. It makes me feel calm."
        },
    )
    print(response.status_code)
    print(response.json())


if __name__ == "__main__":
    main()

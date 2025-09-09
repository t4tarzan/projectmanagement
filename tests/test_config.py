import os
import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

# Set test environment variables
os.environ["ENV_STATE"] = "test"
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test.db"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["ALGORITHM"] = "HS256"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "30"
os.environ["FIRST_SUPERUSER_EMAIL"] = "admin@example.com"
os.environ["FIRST_SUPERUSER_PASSWORD"] = "testpassword"

# Import the app after setting environment variables
from app.core.config import settings  # noqa: E402

def test_settings():
    """Test that the test settings are loaded correctly."""
    assert settings.ENV_STATE == "test"
    assert "test.db" in settings.DATABASE_URL
    assert settings.SECRET_KEY == "test-secret-key"
    assert settings.ALGORITHM == "HS256"
    assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 30

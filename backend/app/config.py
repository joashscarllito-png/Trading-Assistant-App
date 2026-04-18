import os
from pathlib import Path

from dotenv import load_dotenv

root = Path(__file__).resolve().parent.parent
dotenv_path = root / '.env'
if dotenv_path.exists():
    load_dotenv(dotenv_path)

MT5_ENABLED = os.getenv('MT5_ENABLED', 'false').lower() in ('1', 'true', 'yes')
DEFAULT_HISTORY_LIMIT = int(os.getenv('DEFAULT_HISTORY_LIMIT', '100'))
ALLOWED_HISTORY_INTERVALS = os.getenv('ALLOWED_HISTORY_INTERVALS', '1m,3m,5m,15m,30m,1h,2h,4h,6h,8h,12h,1d').split(',')

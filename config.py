from pathlib import Path

#--------------------------------------------------------------------------------#
#Path
#--------------------------------------------------------------------------------#
BASE_DIR: Path = Path(__file__).parent

DATA_DIR: Path = BASE_DIR / "Data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

TRANSACTION_FILE:Path = DATA_DIR / "transactions.json"
BUDGET_FILE:     Path = DATA_DIR / "budgets.json"


APP_NAME:        str = "Finance CLI"
VERSION:         str = "1.0.0"
CURRENCY_SYMBOL: str = "₦"
DATE_FORMAT:     str = "%Y-%m-%d"
DECIMAL_PLACES:  int = 2


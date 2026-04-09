import sys
from pathlib import Path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(Path(__file__).parent.parent))
from models.transaction import Category, Transaction, TransactionType

transact = Transaction( 
    amount = 5000, 
    category = Category.FOOD,
    transaction_type = TransactionType.EXPENSE, 
    description = "Launch in chicken republic"
    )

print(transact)
print(transact.to_dict())
print(transact.is_expense())

data = transact.to_dict()

transaction_obj = Transaction.from_dict(data)
print(transact == transaction_obj)
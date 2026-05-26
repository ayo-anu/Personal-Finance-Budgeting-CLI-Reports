from __future__ import annotations

import logging
import sys
from dataclasses import dataclass
from logging import getLogger

from services.budget_service import BudgetService
from services.transaction_service import TransactionService
from storage.repository import BudgetRepository, TransactionRepository
from cli import commands


#---------------------------------------------------------------------------------#
#logging
#---------------------------------------------------------------------------------#

logging.basicConfig(
    level   = logging.WARNING,
    format  = "%(asctime)s %(levelname)-8s %(name)s %(message)s",
    datefmt = "%Y-%m-%d %H:%M:%S",
)
logger = getLogger(__name__)

@dataclass
class Services:
    transaction:TransactionService
    budget:BudgetService

def build_services() -> Services:
    transaction_repo    = TransactionRepository()
    budget_repo         = BudgetRepository()
    transaction_service = TransactionService(repo = transaction_repo)

    budget_service = BudgetService(
        budget_repo         = budget_repo,
        transaction_service = transaction_service
    )
    return Services(
        transaction=transaction_service, 
        budget=budget_service
        )

def run(argv:list[str]|None = None) -> int:
    parser = commands.build_parser()
    args   = parser.parse_args(argv)
    
    services = build_services()

    dispatch = {
        "add":   lambda:commands.handle_add(args, services.transaction),
        "list":  lambda:commands.handle_list(args, services.transaction),
        "report":lambda:commands.handle_report(args, services.transaction),
        "budget":lambda:commands.handle_budgets(args, services.budget),
        "search":lambda:commands.handle_search(args,services.transaction),
        "delete":lambda:commands.handle_delete(args, services.transaction),
    }

    handle = dispatch.get(args.command)

    if handle is None:
        parser.print_help()
        return 1

    try:
        return handle()
    except KeyboardInterrupt:
        print("\nInterrupted\n")
        return 130
    except Exception as exc:
        logger.exception("\nUnhandled Error: %s", exc)
        print(f"\n  Unexpected error: {exc}\n", file=sys.stderr)
        return 1


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #    

if __name__ == "__main__":
    sys.exit(run())
    


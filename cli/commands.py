from __future__ import annotations

import argparse
import sys
from datetime import datetime

from config import APP_NAME, VERSION, CURRENCY_SYMBOL, DATE_FORMAT
from models import Category, TransactionType
from services.transaction_service import TransactionService
from services.budget_service import BudgetService


#----------------------------------------------------------------------------------#
#Formatters - Pure Functions No Side Effects
#----------------------------------------------------------------------------------#

def _format_amount(amount:float) -> str:
    return(f"{CURRENCY_SYMBOL}{amount:,.2f}")

def _format_transaction_row(t) -> str:
    transaction_type_label = "EXP "if t.is_expense() else "INC"
    
    return(

        f"{t.date.strftime(DATE_FORMAT)}"
        f"{[transaction_type_label]}"
        f"{t.category.value:<12}"
        f"{_format_amount(t.amount):>14}"
        f"{t.description}"
    )

def _print_divider(char: str = "─", width: int = 64) -> None:
    print(char * width)

def _print_header(title:str):
    _print_divider()
    print(f"  {title}")
    _print_divider()

# ------------------------------------------------------------------------------------- #
# Subcommand Handlers
# ------------------------------------------------------------------------------------- #

def handle_add(args:argparse.Namespace, service:TransactionService) -> int:

    try:
        category         = Category(args.category)
        transaction_type = TransactionType(args.transaction_type)

        transaction = service.add_transaction(
            amount = args.amount,
            category = category,
            transaction_type = transaction_type,
            description = args.description,
            tags = args.tags or [],
            note = args.note,
        )
        
        print(f"\n  Added: {_format_transaction_row(transaction)}")
        return 0

    except ValueError as exc:
        print(f"\nError: {exc} \n", file=sys.stderr)
        return 1


def handle_list(args:argparse.Namespace, service:TransactionService) -> int:
    if args.month:
        year, month = args.month
        transactions = service.get_by_month(year, month)
        title = f"Transactions - {year}-{month:02d}"

    elif args.category:
        category = Category(args.category)
        transactions = service.get_by_category(category)
        title = f"Transactions - {args.category}"
    
    else:
        transactions = service.get_all()
        title = "All Transactions"



    if not transactions:
        print("No transaction found")
        return 0
    
    _print_header(title)
    for t in transactions:
        print( _format_transaction_row(t) )

    _print_divider()
    print(f"  {len(transactions)} record(s)\n")
    return 0


def handle_report(args:argparse.Namespace, service:TransactionService) -> int:
    year, month = args.month
    summary = service.get_monthly_summary(year, month)

    print(f"Income          {_format_amount(summary.total_income):>14}")
    print(f"Expenses        {_format_amount(summary.total_expenses):>14}")
    print(f"Net             {_format_amount(summary.net):>14}")
    _print_divider()

    breakdown = service.get_category_breakdown(year, month)
    
    if breakdown:
        print("Category Breakdown\n")
        for b in breakdown:
            bar = "█" * int(b.percentage / 5)
            print(
                f"{b.category.value:<12}"
                f"{_format_amount(b.total):>12}"
                f"{b.percentage:>5.1f}% {bar}"
                )

    _print_divider()
    return 0

def handle_budgets(args:argparse.Namespace, service:BudgetService) -> int:
    if args.budget_command == "set":
        budget = service.set_budget(
            monthly_limit = args.monthly_limit,
            category      = Category(args.category)
        )

        print(f"\n Budget Set : {budget.category} -> {_format_amount(budget.monthly_limit)}")

        return 0

    if args.budget_command == "status":
        now = datetime.now()
        statuses = service.get_all_statuses(now.year, now.month)
        if not statuses:
            print("No Budget Found")
            return 0
        
        for s in statuses:
            flag = "EXCEEDED" if s.is_exceeded else "WARNING" if s.is_warning else "OK"

            print(
                f"  {s.budget.category.value:<12}"
                f"  {_format_amount(s.spent):>12}"
                f"  {_format_amount(s.budget.monthly_limit):>12}"
                f"  {[flag]}"
            )

        _print_divider()
        return 0
    
    return 1

def handle_search(args:argparse.Namespace, service:TransactionService) -> int:
    transactions = service.search(args.query)
    title = f"{args.query} - Search Results"

    if not transactions:
        print("\nNo Results Found\n")
        return 0
    
    _print_header(title)
    for t in transactions:
        print( _format_transaction_row(t) )

    _print_divider()
    print(f"  {len(transactions)} record(s)\n")
    return 0

def handle_delete(args:argparse.Namespace, service:TransactionService) -> int:
    deleted = service.delete_transaction(args.id)
    
    if not deleted:
        print(f"\n  Error: transaction '{args.id}' not found.\n", file=sys.stderr)
        return 1
    
    print(f"\nDeleted transaction {args.id}\n ")
    return 0

#-------------------------------------------------------------------------------------------------#
#Parser Factory
#-------------------------------------------------------------------------------------------------#

def build_parser():
    parser = argparse.ArgumentParser(
        prog        = APP_NAME,
        description = f"{APP_NAME} v{VERSION}"
    )

    subparsers = parser.add_subparsers(dest="command", metavar="command")
    subparsers.required = True

    #-------------------------------------Add-------------------------------------------------#
    add_parser = subparsers.add_parser("add", help="Add a transaction")
    add_parser.add_argument("--amount", type=float, required=True, help="Amount of money" )
    add_parser.add_argument("--category", type=str, required=True, help="category of transaction", choices=[c.value for c in Category])
    add_parser.add_argument("--transaction_type", type=str, required=True, help="Type of transaction", choices=[t.value for t in TransactionType])
    add_parser.add_argument("--description", type=str, required =True, help="Description")
    add_parser.add_argument("--tags", type=str, nargs="*", help="Optional tags")
    add_parser.add_argument("--note", type=str,default=None, help="Optional note")

    #-------------------------------------List-------------------------------------------------#
    list_parser = subparsers.add_parser("list", help="List transactions")
    list_parser.add_argument("--month", type=int, nargs=2, metavar=("YEAR", "MONTH"))
    list_parser.add_argument("--category", type=str, required=True, help="category of transaction", choices=[c.value for c in Category])

    #-------------------------------------Report-------------------------------------------------#
    report_parser = subparsers.add_parser("report", help="Transaction report")
    report_parser.add_argument("--month", type=int, nargs=2, metavar=("YEAR", "MONTH"), required=True)

    #-------------------------------------Search-------------------------------------------------#
    search_parser = subparsers.add_parser("search", help="Search Transactions")
    search_parser.add_argument("--query", type=str, required=True, help="Search" )

    #--------------------------------------Delete------------------------------------------------#
    delete_parser = subparsers.add_parser("delete", help="Delete a transaction")
    delete_parser.add_argument("--id", type=str, required=True, help="Transaction ID")    

    #-------------------------------------Budget-------------------------------------------------#
    budget_parser = subparsers.add_parser("budget", help="Manage Budget")
    budget_subparser = budget_parser.add_subparsers(dest="budget_command", metavar="command")
    budget_subparser.required = True

    set_parser = budget_subparser.add_parser("set", help="Set a Budget")
    set_parser.add_argument("--monthly_limit", type=float, required=True, help="Monthly Limit")
    set_parser.add_argument("--category", type=str, required=True, choices=[c.value for c in Category])

    budget_subparser.add_parser("status", help="Show budget status")


    return parser
   
    









            

    

    
    

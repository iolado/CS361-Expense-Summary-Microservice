"""Expense summary service (ZeroMQ REQ/REP), port 5475."""
from collections import defaultdict
from decimal import Decimal, InvalidOperation
import zmq

def handle(request):
    if request.get('action') != 'summarize':
        raise ValueError('Unknown action')
    month = request.get('month', '')
    if len(month) != 7 or month[4] != '-' or not month[:4].isdigit() or not month[5:].isdigit() or not 1 <= int(month[5:]) <= 12:
        raise ValueError('Month must be YYYY-MM')
    expenses = request.get('expenses', [])
    if not isinstance(expenses, list):
        raise ValueError('Expenses must be a list')
    by_category = defaultdict(lambda: Decimal('0'))
    count = 0
    for expense in expenses:
        if str(expense.get('date', '')).startswith(month):
            try:
                amount = Decimal(str(expense['amount']))
            except (InvalidOperation, KeyError, TypeError):
                raise ValueError('Invalid expense amount') from None
            if not amount.is_finite() or amount < 0:
                raise ValueError('Invalid expense amount')
            by_category[str(expense.get('category', 'Other'))] += amount
            count += 1
    return {'month': month, 'count': count,
            'total': float(sum(by_category.values(), Decimal('0'))),
            'by_category': {k: float(v) for k, v in sorted(by_category.items())}}

def serve():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind('tcp://127.0.0.1:5475')
    print('Expense summary service running on 5475', flush=True)
    try:
        while True:
            try:
                result = handle(socket.recv_json())
            except (ValueError, TypeError, KeyError) as error:
                result = {'error': str(error)}
            socket.send_json(result)
    finally:
        socket.close()
        context.term()

if __name__ == '__main__':
    serve()

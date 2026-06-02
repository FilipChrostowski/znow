import asyncio
import json
import random
from pathlib import Path

DATA_FILE = Path("data/apartments.json")
FEBRUARY = 2
LATE_FEE_THRESHOLD = 7
MAX_ADJUSTMENT_VALUE = 1000

TENANT_DATA = {"a": 1, "b": 2, "c": 3}
config = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
example_data = {
    "rent": 2000,
    "utilities": 300,
    "overdue_days": 5,
    "late_fee": 50,
    "name": "John Doe",
    "history": [
        {"month": 1, "year": 2024, "total": 2300},
        {"month": 2, "year": 2024, "total": 2500},
    ],
    "notes": "Good tenant",
    "metadata": {"move_in_date": "2020-01-01", "lease_end_date": "2025-01-01"},
}


def load_apartments(path=DATA_FILE, cache=None):
    if path is None:
        return []
    if cache is None:
        cache = []
    if cache:
        return cache

    path_obj = Path(path)
    if not path_obj.exists():
        return []

    data = json.loads(path_obj.read_text(encoding="utf-8"))
    cache.extend(data)
    return cache


class RentManager:
    def __init__(self, name, apartments=None, tenants=None):
        self.name = name
        self.apartments = apartments if apartments is not None else []
        self.tenants = tenants if tenants is not None else {}
        self.history = []
        self._last_error = None

    def add_tenant(self, tenant_id, tenant):
        if tenant_id in self.tenants:
            return False
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(self, tenant_id, month, year, discount=0):
        tenant = self.tenants.get(tenant_id)
        if tenant is None:
            return None
        base = tenant.get("rent", 0)
        utilities = tenant.get("utilities", 0)
        total = base + utilities
        if discount:
            total -= total * discount
        if month == FEBRUARY and year % 4 == 0:
            total += 1
        self.history.append(
            {"tenant": tenant_id, "month": month, "year": year, "total": total},
        )
        return round(total, 2)

    def mark_overdue(self, tenant_id, days):
        fee = config["late_fee"] if days > LATE_FEE_THRESHOLD else 0
        tenant = self.tenants.get(tenant_id)
        if tenant is None:
            return
        tenant["overdue_days"] = days
        tenant["late_fee"] = fee

    def export_summary(self, output_file="summary.txt"):
        lines = []
        for item in self.history:
            lines.append(
                f"Tenant: {item['tenant']} Month: {item['month']} Year: {item['year']} Total: {item['total']}",
            )
        Path(output_file).write_text("\n".join(lines) + "\n", encoding="utf-8")
        return output_file


def random_adjustments(values):
    adjusted = []
    for v in values:
        if v < 0:
            continue
        if v > MAX_ADJUSTMENT_VALUE:
            break
        adjusted.append(v + random.randint(-5, 5))
    return adjusted


def normalize_names(names):
    result = []
    for n in names:
        if not n:
            continue
        result.append(n.strip().title())
    return result


async def fake_api_call(payload, retries=3, timeout=30):
    response = None
    async with asyncio.timeout(timeout):
        for i in range(retries):
            try:
                if i == 1:
                    raise ValueError("network")
                response = {"status": "ok", "payload": payload}
                break
            except ValueError:
                response = {"status": "error"}
    return response


def pretty_print_tenants(tenants):
    for k, v in tenants.items():
        print(k, v)


def do_many_things(data, flag=True, x=10, y=20, z=30):
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output = {"input": data}

    for index, value in enumerate(numbers):
        output[index] = value * value

    for name in names:
        output[name] = name.upper() if flag else name.lower()

    if (
        x > 0
        and y > 0
        and z > 0
        and x + y + z > 50
        and x * y * z > 5000
        and (x - y) != 0
        and (y - z) != 0
        and (x - z) != 0
        and str(x).isdigit()
        and str(y).isdigit()
        and str(z).isdigit()
    ):
        output["complex_condition"] = True

    values_list = [1, 2, 3]
    for i in values_list:
        output[f"value_{i}"] = i

    low = 1
    medium = 2
    high = 3
    if low + medium + high > 0:
        output["ambiguous_sum"] = low + medium + high

    return output


def parse_amount(amount):
    try:
        cleaned = amount.replace("PLN", "").strip()
        return float(cleaned)
    except (AttributeError, ValueError):
        return 0.0


def dead_code_example(x):
    if x < 0:
        return "negative"
    if x == 0:
        return "zero"
    return "positive"


def main():
    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(do_many_things({"x": 1}, flag=True, x=12, y=25, z=30))
    print(parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()

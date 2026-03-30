from src.models import Apartment, Bill, Parameters, Tenant, Transfer, ApartmentSettlement, TenantSettlement


class Manager:
    def __init__(self, parameters: Parameters):
        self.parameters = parameters 

        self.apartments = {}
        self.tenants = {}
        self.transfers = []
        self.bills = []
       
        self.load_data()

    def load_data(self):
        self.apartments = Apartment.from_json_file(self.parameters.apartments_json_path)
        self.tenants = Tenant.from_json_file(self.parameters.tenants_json_path)
        self.transfers = Transfer.from_json_file(self.parameters.transfers_json_path)
        self.bills = Bill.from_json_file(self.parameters.bills_json_path)

    def check_tenants_apartment_keys(self) -> bool:
        for tenant in self.tenants.values():
            if tenant.apartment not in self.apartments:
                return False
        return True
    
    def get_apartment_costs(self, apartment_key, year, month):
        if apartment_key not in self.apartments:
            return None

        return sum(
            bill.amount_pln
            for bill in self.bills
            if bill.apartment == apartment_key
            and bill.settlement_year == year
            and bill.settlement_month == month
        )
    def payout_for_apartment(self, apartment_key, year, month):
        if apartment_key not in self.apartments:
            return None

        total_bills = 0.0
        total_rent = 0.0

        # bills
        for bill in self.bills:
            if (
                bill.apartment == apartment_key and
                bill.settlement_year == year and
                bill.settlement_month == month
            ):
                total_bills += bill.amount_pln
                
        for transfer in self.transfers:
            if (
                transfer.tenant in self.tenants and
                self.tenants[transfer.tenant].apartment == apartment_key and
                transfer.settlement_year == year and
                transfer.settlement_month == month
            ):
                total_rent += transfer.amount_pln

        total_due = total_rent - total_bills

        return ApartmentSettlement(
            apartment=apartment_key,
            year=year,
            month=month,
            total_bills_pln=total_bills,
            total_rent_pln=total_rent,
            total_due_pln=total_due
        )
    def payout_for_tenants(self, apartment_key, year, month):
        # ❗ brak mieszkania
        if apartment_key not in self.apartments:
            return None

        # 🔹 znajdź najemców w tym mieszkaniu
        tenants_in_apartment = [
            tenant_key for tenant_key, tenant in self.tenants.items()
            if tenant.apartment == apartment_key
        ]

        # ❗ brak najemców
        if not tenants_in_apartment:
            return []

        # 🔹 policz rachunki dla mieszkania
        total_bills = 0.0
        for bill in self.bills:
            if (
                bill.apartment == apartment_key and
                bill.settlement_year == year and
                bill.settlement_month == month
            ):
                total_bills += bill.amount_pln

        # 🔹 podział kosztów
        cost_per_tenant = total_bills / len(tenants_in_apartment)

        # 🔹 twórz rozliczenia
        settlements = []

        for tenant_key in tenants_in_apartment:
            settlement = TenantSettlement(
                tenant=tenant_key,
                apartment_settlement=apartment_key,
                year=year,
                month=month,
                rent_pln=0.0,        # na razie pomijamy
                bills_pln=cost_per_tenant,
                total_due_pln=cost_per_tenant,
                balance_pln=0.0      # na razie pomijamy
            )
            settlements.append(settlement)

        return settlements
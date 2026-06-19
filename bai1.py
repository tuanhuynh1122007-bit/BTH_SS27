from abc import ABC, abstractmethod
import os

# ==========================================
# 1. CLASS DEFINITIONS & ARCHITECTURE
# ==========================================

class BaseAccount(ABC):
    """
    Abstract Base Class acting as the foundation for all account types.
    Demonstrates encapsulation, abstract methods, and operator overloading.
    """
    bank_name = "Vietcombank"

    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0):
        # Validate account number via static method during initialization
        if not self.validate_account_number(account_number):
            raise ValueError("Invalid account number! Must be exactly 10 digits.")
        
        self._account_number = account_number
        # Use property setter to normalize the name automatically
        self.account_holder = account_holder
        # Private attribute encapsulating strict balance management
        self.__balance = float(initial_balance)

    @property
    def account_number(self) -> str:
        return self._account_number

    @property
    def account_holder(self) -> str:
        return self._account_holder

    @account_holder.setter
    def account_holder(self, name: str):
        # Edge Case handling: Normalize name (UPPERCASE, strip whitespaces)
        self._account_holder = " ".join(name.strip().split()).upper()

    @property
    def balance(self) -> float:
        """Property getter for balance. No setter is provided to enforce business logic via deposit/withdraw."""
        return self.__balance

    @balance.setter
    def _set_balance(self, amount: float):
        """Internal helper to modify private balance within subclasses safely."""
        self.__balance = float(amount)

    @abstractmethod
    def deposit(self, amount: float) -> None:
        """Abstract method to inject customized deposit logic in subclasses."""
        pass

    @abstractmethod
    def withdraw(self, amount: float) -> None:
        """Abstract method to inject customized withdraw logic in subclasses."""
        pass

    # --- Operator Overloading ---
    
    def __add__(self, other):
        """Overloads '+' operator to sum the balance of two BaseAccount entities."""
        # Edge Case 3: Type validation checking
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        """Overloads '<' operator to compare balances between two BaseAccount entities."""
        # Edge Case 3: Type validation checking
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    # --- Class & Static Methods ---

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        """Validates if the account number is exactly 10 digits."""
        return isinstance(account_number, str) and account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name: str) -> None:
        """Updates the bank name across the entire core banking simulator."""
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    """
    Subclass for savings accounts. Incorporates annual interest rate 
    and penalty fee for early withdrawal.
    """
    def __init__(self, account_number: str, account_holder: str, interest_rate: float, initial_balance: float = 0.0):
        super().__init__(account_number, account_holder, initial_balance)
        self.interest_rate = float(interest_rate) # E.g., 0.05 for 5%

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self._set_balance = self.balance + amount

    def withdraw(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        
        # Calculate 2% early withdrawal penalty fee
        penalty_fee = amount * 0.02
        total_deduction = amount + penalty_fee
        
        if self.balance - total_deduction < 0:
            raise ValueError(f"Insufficient funds! Amount: {amount:,.0f} VND + 2% Penalty Fee: {penalty_fee:,.0f} VND exceeds balance.")
        
        self._set_balance = self.balance - total_deduction
        return penalty_fee

    def apply_interest(self) -> float:
        """Calculates and updates balance with earned interest."""
        interest_earned = self.balance * self.interest_rate
        self._set_balance = self.balance + interest_earned
        return interest_earned


class CreditAccount(BaseAccount):
    """
    Subclass for credit card/overdraft accounts. 
    Allows negative balance up to a strict credit limit.
    """
    def __init__(self, account_number: str, account_holder: str, credit_limit: float, initial_balance: float = 0.0):
        super().__init__(account_number, account_holder, initial_balance)
        self.credit_limit = float(credit_limit)

    def deposit(self, amount: float) -> None:
        """Overridden method to handle debt repayment logic."""
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self._set_balance = self.balance + amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        
        # Edge Case 2: Negative balance cannot exceed credit limit
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Transaction declined! Exceeds allowed credit limit overdraft.")
        
        self._set_balance = self.balance - amount


class DigitalPremiumMixin:
    """
    Standalone Mixin class offering high-end digital rewards.
    Does not inherit from BaseAccount.
    """
    def cashback_reward(self, amount: float) -> float:
        """Applies 1% cashback reward for online transactions larger than 5,000,000 VND."""
        if amount > 5000000:
            return amount * 0.01
        return 0.0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    """
    Multi-functional hybrid account that combines interest earnings 
    and premium cashback via multiple inheritance. Complies with MRO.
    """
    def __init__(self, account_number: str, account_holder: str, interest_rate: float, initial_balance: float = 0.0):
        # MRO path ensures super() routes properly to SavingsAccount
        super().__init__(account_number, account_holder, interest_rate, initial_balance)


# ==========================================
# 2. DUCK TYPING GATEWAYS
# ==========================================

class VNPayGateway:
    def execute_pay(self, account: BaseAccount, amount: float) -> None:
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)


class ViettelMoneyGateway:
    def execute_pay(self, account: BaseAccount, amount: float) -> None:
        print(f"[Hệ thống Viettel Money]: Đang xử lý giao dịch cho khách hàng {account.account_holder}...")
        account.withdraw(amount)


def process_payment(payment_gateway, account: BaseAccount, amount: float) -> None:
    """
    Global stand-alone function demonstrating Duck Typing.
    Accepts any gateway object as long as it has an 'execute_pay' method.
    """
    # Edge Case 4: Missing required payment method validation
    if not hasattr(payment_gateway, "execute_pay") or not callable(getattr(payment_gateway, "execute_pay")):
        raise AttributeError("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp phương thức 'execute_pay'.")
    payment_gateway.execute_pay(account, amount)


# ==========================================
# 3. INTERACTIVE CLI MENU SYSTEM
# ==========================================

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main():
    accounts = []
    current_account = None

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        if current_account:
            print(f"[ ĐANG ACTIVE: {current_account.account_holder} ({current_account.__class__.__name__}) | Số dư: {current_account.balance:,.0f} VND ]")
        else:
            print("[ CHƯA CHỌN TÀI KHOẢN HOẠT ĐỘNG ]")
        print("1. Mở tài khoản mới (Chọn loại tài khoản)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
        print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")
        
        choice = input("Chọn chức năng (1-7): ").strip()

        try:
            # --- CHỨC NĂNG 1: MỞ TÀI KHOẢN MỚI ---
            if choice == "1":
                print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
                print("1. Savings Account (Tài khoản Tiết kiệm)")
                print("2. Credit Account (Tài khoản Tín dụng)")
                print("3. Hybrid Account (Tài khoản Đa năng)")
                acc_type = input("Chọn loại tài khoản (1-3): ").strip()
                
                acc_num = input("Nhập số tài khoản 10 chữ số: ").strip()
                if not BaseAccount.validate_account_number(acc_num):
                    print("❌ Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                    continue
                    
                name = input("Nhập tên chủ tài khoản: ").strip()
                init_bal = float(input("Nhập số dư khởi tạo (VND): ") or 0)

                if acc_type == "1":
                    rate = float(input("Nhập lãi suất năm (ví dụ 0.06 cho 6%): "))
                    new_acc = SavingsAccount(acc_num, name, rate, init_bal)
                    print(f"\nMở tài khoản Tiết kiệm thành công!")
                elif acc_type == "2
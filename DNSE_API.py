import requests, os
from dotenv import load_dotenv

# Phải có 1 file .env trong cùng thư mục với file python này chứa mục "usernameDNSE" và "password"

load_dotenv()
username = os.getenv("usernameDNSE") # Email hoặc số điện thoại đăng kí tài khoản
password = os.getenv("password") # Mật khẩu đăng nhập tài khoản

class DNSEClient:
    def __init__(self, environment="demo"):
        self.token = None
        self.trading_token = None
        self.environment = environment
        self.base_url = "https://api.dnse.com.vn"

    def authenticate(self, email, password):
        url = f"{self.base_url}/auth-service/login"

        _json = {
            "username": email,
            "password": password
        }
        response = requests.post(url, json=_json)
        response.raise_for_status()
        self.token = response.json().get("token")
        print("Authentication successful!\n")

    def get_otp(self):
        url = f"{self.base_url}/auth-service/api/email-otp"
        _headers = {
            "authorization": f"Bearer {self.token}"
        }
        response = requests.get(url, headers=_headers)
        response.raise_for_status()

    def get_trading_token(self, otp):
        url = f"{self.base_url}/order-service/trading-token"
        headers = {
            "authorization": f"Bearer {self.token}",
            "otp": otp
        }
        response = requests.post(url, headers=headers)
        response.raise_for_status()
        self.trading_token = response.json().get("tradingToken")
        print(response.json()) # Expected: {"status": "ok"}

    def get_account_info(self):
        url = f"{self.base_url}/user-service/api/me"
        headers = {
            "authorization": f"Bearer {self.token}"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        investor_info = response.json()
        print("Investor info:", investor_info, "\n")
        return investor_info

    def get_investor_account_info(self):
        url = f"{self.base_url}/order-service/accounts"
        headers = {
            "authorization": f"Bearer {self.token}"
        }

        response = requests.get(url, headers=headers)
        response.raise_for_status()
        print("Lấy thông tin tiểu khoản thành công: ", response.json(), '\n')
        return response.json()["accounts"]

    def get_account_balance_info(self, investor_account_id):
        url = f"{self.base_url}/order-service/account-balances/{investor_account_id}"
        _headers = {
            "authorization": f"Bearer {self.token}"
        }

        response = requests.get(url, headers=_headers)
        response.raise_for_status()
        print("Lấy thông tin tiền thành công: ", response.json(), '\n')
        return response.json()

    def GetDeals(self, investor_account_id):
        url = f"{self.base_url}/deal-service/deals"
        _param = {
            "accountNo": investor_account_id
        }

        headers = {
            "authorization": f"Bearer {self.token}"
        }

        response = requests.get(url=url, param=_param, headers=headers)
        response.raise_for_status()
        print("Lấy danh sách Deals thành công:", response.json(),'\n')
        return response.json()

    def CloseDeal(self, deal_id, investor_account_id):
        url = f"{self.base_url}/order-service/v2/orders/{deal_id}"
        _params = {
            "accountNo": investor_account_id
        }

        _headers = {
            "authorization": f"Bearer {self.token}",
            "trading-token": self.trading_token
        }

        response = requests.post(url=url, headers=_headers, params=_params)
        response.raise_for_status()
        print("Gửi lệnh đóng deal thành công:", response.json(), '\n')
        return response.json()

    def GetDealInfos(self, deal_id, investor_account_id):
        url = f"{self.base_url}/order-service/v2/orders/{deal_id}"
        _params = {
            "accountNo": investor_account_id
        }

        _headers = {
            "authorization": f"Bearer {self.token}"
        }

        response = requests.get(url=url, headers=_headers, params=_params)
        response.raise_for_status()
        print("Lấy thông tin deal thành công:", response.json(),'\n')
        return response.json()

    def DepositDerivative(self, deal_account_id, source_account_id, amount, via, loan_package_id):
        url = f"{self.base_url}/derivative-asset-service/deposit"
        _headers = {
            "authorization": f"Bearer {self.token}",
            "trading-token": self.trading_token
        }

        _json = {
            "accountNo": deal_account_id,
            "sourceAccountNo": source_account_id,
            "loanPackageId": loan_package_id,
            "amount": amount,
            "via": via
        }

        response = requests.post(url=url, headers=_headers, json=_json)
        response.raise_for_status()
        print("Nộp tiền ký qũy thành công:", response.json(), '\n')
        return response.json()

    def WithdrawDerivative(self, deal_account_id, source_account_id, amount, via, loan_package_id):
        url = f"{self.base_url}/derivative-asset-service/withdraw"
        _headers = {
            "authorization": f"Bearer {self.token}",
            "trading-token": self.trading_token
        }
        _json = {
            "accountNo": deal_account_id,
            "sourceAccountNo": source_account_id,
            "loanPackageId": loan_package_id,
            "amount": amount,
            "via": via
        }

        response = requests.post(url=url, headers=_headers, json=_json)
        response.raise_for_status()
        print("Rút tiền ký qũy thành công:", response.json(), '\n')
        return response.json()

if __name__ == "__main__":
    client = DNSEClient()
    client.authenticate(username, password)

    client.token = ""
    client.trading_token = ""

    print(client.token)

    otp_code = None
    if client.trading_token is None and client.token:
        client.get_otp()
        otp_code = input("Enter OTP: ")
        client.get_trading_token(otp_code)

    print(client.trading_token)

    investor_info = client.get_account_info()
    investor_id = investor_info["investorId"]